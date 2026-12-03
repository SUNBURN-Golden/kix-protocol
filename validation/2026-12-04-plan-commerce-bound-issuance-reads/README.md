# Bound issuance reads · builder validation

The task input is the supplied `plan-commerce-bound-issuance-reads` node and
design plan from planner run `1796335236`. The task has no issue or
`docs/tasks/` document. The branch is `agent/kix-plan-commerce-bound-issuance-reads`.
Its starting HEAD and cached `origin/main` both resolve to
`59c23dab9f660653a7ad9ad0a962bddb70bd1e14`, matching the plan. The supervisor's
network restriction supersedes the initial fetch in `AGENTS.md` §1. Remote
freshness is unverified. Implementation is delivered in the worktree. The
supervisor owns the delivery commit and final task head.

## Coverage

| Requirement | Prior coverage | Added evidence |
|---|---|---|
| Both write histories, retained refusal after commit, fresh-key issuance, committed amount mismatch and admission separation | Sufficient in `CommerceBoundIssuanceVectorTests`, including `test_complete_output_bytes_and_references`, `test_commit_is_separate_from_explicit_fresh_key_issuance`, `test_committed_mismatch_preserves_paid_reservation` and `test_payment_issuance_and_admission_remain_separate`. | `CommerceGateDispatchTests.test_bound_issuance_reads` replays all 25 writes against their pinned outcomes and snapshots to establish the source for the reads. |
| Booking by reservation ID and settlement by settlement ID with their source watermarks and zero journal growth | Partial in `CommerceGateDispatchTests.test_paid_expiry_reads` and `.test_refund_receipt_recovery`. | The fixture publishes ten complete responses after the five issuance attempts. The replay verifies each exact route, response, digest, source watermark and before/after state across five machines. |
| Response and write outcome association for all five pairs | The existing `bound_issuance` pack indexes the writes. The paired reads were uncovered. | The companion index resolves each pair's input, write outcome and responses. `CommerceCompanionEvidenceIndexTests.test_bound_issuance_rejects_swapped_checkpoint` rejects interchanging two references with the same refusal code. |

The fixture envelopes were assembled from the pinned write snapshots. The
replay compares actual HTTP-handler output with those envelopes and checks
the journal lengths and booking and settlement outcomes at each checkpoint.
[Checkpoint table](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-settlement-reads-at-bound-issuance)

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_bound_issuance_reads_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-04-plan-commerce-bound-issuance-reads/README.md`

## Verification

Python checks ran with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=.` from the
repository root unless noted. `$bra` is `reference/booking_resale_admission`
and `$gate` is `integration_gate.test_offline_limits.CommerceGateDispatchTests`.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD origin/main` | The branch started clean and both refs matched the recorded base. |
| `python3.12 -B -` to assemble envelopes and source pins from the pinned outcome snapshots, then append index entries | Wrote five checkpoint pairs and appended five index entries. The authoring scripts are outside the delivery. |
| `python3.12 -B -m unittest "$gate.test_bound_issuance_reads"` | 1 passed across 25 writes and ten reads. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_bound_issuance_vectors.py` | 12 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 36 passed, including the swapped-checkpoint control. |
| `PYTHONPATH=.:reference/booking_resale_admission python3.12 -B -m unittest -v test_commerce_companion_evidence_index.CommerceCompanionEvidenceIndexTests.test_bound_issuance_rejects_swapped_checkpoint` | 1 passed. The swapped refusal references were rejected and the original index validated. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 51 passed. |
| `python3.12 -B -` using `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` with the two narrow modules and the loopback smoke test filtered out | 1,081 of 1,130 discovered tests passed in the filtered run. The two narrow runs covered another 48. A process audit hook rejected socket binds, connections and address resolution. |
| `python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed. |
| `python3.12 -B scripts/check_docs_index.py` and repeat with `--self-test` | Both passed. 537 paths scanned, 502 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and repeat with `--self-test` | Both passed. Nine reference suites, eight Node tests and four Python modules reached. All 18 negative controls passed. |
| `python3.12 -B scripts/check_read_model_source_map.py` and repeat with `--self-test` | Both passed. Verified 13 queries and 147 citations. |
| `python3.12 -B scripts/check_openapi_contract.py` and repeat with `--self-test` | Both passed. Checked 94 commands, including ten reads. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and repeat with `--self-test` | Both passed. Checked 94 commands and the local endpoint constraints. |
| `node --test --test-name-pattern='published read binding lookup' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | The architecture check and all 7 architecture tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache held 16 of 378 locked registry archives. |

### Rust workflow equivalents

The pinned toolchain was Rust 1.98.1. The temporary mirror contained
byte-identical copies of `kix-types`, `kix-feature-semantics`, `kix-feature-ir`,
`kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`. The mirror's
`cargo generate-lockfile --offline` passed and all six package records matched
the repository lock. The repository workspace remains the basis for hosted CI.

| Command | Repository workspace | Six-crate mirror |
|---|---|---|
| `cargo fmt --all -- --check` | Passed. | Passed. |
| `cargo test --offline --locked -p kix-kernel` | Exit 101 before compilation. `kix-analytics-audit` requires `duckdb`, which was absent from the offline index. | 139 passed. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` | Same offline resolution failure. | Passed. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` | Same offline resolution failure. | Passed. `kix-types` is the sole normal dependency. |
| `cargo test --offline --locked --workspace` | Same offline resolution failure. | Passed. |
| `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` | Same offline resolution failure. | Passed. |

### Preservation

| Command | Observed result |
|---|---|
| `git ls-tree HEAD` and `git hash-object` scoped to the kernel locks | Before and after, `src/lib.rs` matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `tests/quarantine_capacity.rs` matched `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git ls-tree`, `git hash-object --no-filters --stdin-paths`, `git diff --exit-code HEAD` and `git status --porcelain=v1 --untracked-files=all` scoped to protected paths | All 108 tracked `reference/v0.3-rc1/` files matched the frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` byte for byte. The protected and workflow paths had no diffs or untracked files. |
| `python3.12 -B -` comparing the index with `git show HEAD:<index path>` | The 438 write entries and first 45 read pairs match the existing index. The new index contains 50 pairs. |
| `git diff --check` and `git status --short --branch` | Whitespace check passed. The worktree has the seven task files listed above. |

## Deviations

- The broad booking discovery run reused the two narrow module results and
  excluded `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`
  under the supervisor's network restriction. The dedicated HTTP/readiness,
  Move and ZK workflow jobs were outside the local touched-path checks.
- The six-crate mirror excludes `kix-analytics-audit` and `kix-bcs1`. Full
  repository Cargo test, Clippy and dependency-tree verification awaits a
  complete registry cache or the hosted workflow.

## Delivery boundary

The evidence covers synthetic in-memory execution. `read-model-reference-1`
retains grant `none` and `HOLD_SEMANTIC`. External Commerce acceptance is
`UNVERIFIED`. Product visibility policy, provider facts, privacy, legal and
accounting treatment, and economic finality remain `UNDETERMINED` with their
existing owners. Live providers, real funds, chain execution, durability, and
production behavior are outside the evidence. The replay showed no explicit
contract violation or new contract-undefined behavior. Rejected-key retention
is process-local under the existing contract.

The A2 non-author exact-head audit and both hosted workflows, KTX kernel
verification and KIX protocol verification, await the supervisor's delivery
head. Both workflows have no run ID, status or conclusion for this worktree
delivery. No merge SHA or post-merge workflow applies.
