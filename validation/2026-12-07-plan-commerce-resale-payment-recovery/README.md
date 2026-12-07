# Resale payment recovery fixture validation

The `plan-commerce-resale-payment-recovery` fixture forks `payment-ref-scope`
after the `reuse-primary` refusal and ends both histories before transfer.
Before dispatch, recovery returns `UNKNOWN` and the listing stays `LISTED`
with a null payment reference. After acceptance, the writer recovers the
first payment receipt at the live cut and the listing reads `PAYMENT_NOTED`.
The seller holds `issue-1` at version 1 in both branches.
[Fixture and replay links](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-payment-receipt-recovery-before-transfer)

## Coverage

| Acceptance item | Existing coverage | Evidence for this node |
|---|---|---|
| Same-show payment refusal preserves state, then accepted payment changes the listing phase | Sufficient for the existing history in `test_commerce_payment_ref_scope_vectors.py` and `CommerceGateDispatchTests.test_resale_payment_checkpoints`. | The new replay uses the pinned steps and leaves the existing checkpoint test intact. It compares all five machine snapshots at the refusal. |
| One attempt, two lost replies, original writer recovery, and exact first receipt | Partial. `CommerceGateDispatchTests.test_transfer_recovery_and_holder` covers reply loss and cut-based receipt recovery for a transfer. | `CommerceGateDispatchTests.test_resale_payment_recovery` asserts one attempt, zero or one target dispatch, identical `UNKNOWN` caller records and the writer's recovery replies. The accepted lookup uses the full live cut and matches both the canonical withheld receipt and the pinned payment receipt. |
| Listing and holder reads before transfer, with no new admission entry | Partial. `test_resale_payment_checkpoints` covers the listing transition and `test_transfer_recovery_and_holder` covers holder reads around transfer. | Both seller responses are matched to the complete pinned listing and right at the applicable step. Both branches leave `buyer-1` holding version 1, with a null transfer ID, zero admission entries, and zero writes from each of the seven reads. Only the accepted payment adds a resale entry, from 3 to 4. |
| Discovery and wrong receipt rejection | Uncovered for the lost resale payment reply. | The original index validates both new read pairs against the existing write pack. `test_resale_payment_recovery_rejects_swapped_receipt` changes the receipt link to the genuine later transfer receipt, repins the detached fixture for both pairs and requires a payment receipt association failure. |

## Provenance and delivery

- Task input is the supplied node brief and design plan. The saved planner
  summary is `/workspace/kix-run/logs/planner_1796609282_codex0.last.md`.
  There is no task issue or node-specific document under `docs/tasks/`.
- The starting branch `agent/kix-plan-commerce-resale-payment-recovery`
  and cached `origin/main` both resolved to
  `697d2ba89a5eb9f0fa42f833ba8258184fc0c473`, matching the design base.
  The supervisor's network restriction precluded fetching remote main.
- The deliverable is the uncommitted worktree. The implementation and final
  task commit SHAs are pending supervisor publication. A2 non-author
  review and exact-head KTX kernel and KIX protocol verification are
  pending. Both workflows have no run ID, status or conclusion available
  for this worktree. Merge and post-merge verification are pending.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-07-plan-commerce-resale-payment-recovery/README.md`

## Protected identities

| Path | Git identity before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The final comparison hashes all 108 frozen files and checks their modes.
It also verifies the 19 existing write packs, 438 write entries, the first
85 read pairs, and the two new fixture pins and documentation links.

## Local commands and results

Python verification used `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1` and
`-B`. `$bra` denotes `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git rev-parse refs/remotes/origin/main HEAD`, `git ls-tree HEAD reference/v0.3-rc1`, `git hash-object` on both locked files and `git diff HEAD --exit-code -- reference/v0.3-rc1` | Clean initial worktree. Cached refs matched the design base. Both locked blobs and the frozen tree matched the expected IDs. |
| Inline `python3.12 -B -` reading the pinned checkpoint sources, receipt snapshots and transport bindings | Wrote the new fixture, computed its SHA-256 and Git blob ID, and appended indices 85 and 86 to the companion index. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_payment_recovery` | 1 passed, covering both branches and all seven routed reads. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 51 passed, including `test_complete_index` and the swapped-receipt control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 76 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce*.py'` | 254 passed. |
| Inline `python3.12 -B -` using `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` and a socket audit guard | 890 additional tests passed. Omitted the already-run Commerce modules and `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`. |
| `python3.12 -B scripts/<check>.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_read_model_source_map`, `check_bra_evidence_map`, `check_integration_gate_contract_evidence_map` and `check_ci_checker_wiring` | All 16 invocations passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed and all 7 tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary-directory>/commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| From `runtime/`, `cargo fmt --all -- --check` | Passed. |
| From `runtime/`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | All five exited 101 during workspace resolution. The crates.io cache lacks `duckdb`, required by `kix-analytics-audit`. |
| Inline `python3.12 -B -` with `diff -qr` and `cargo generate-lockfile --offline` for temporary kernel and types copies, then the kernel test, Clippy and tree commands above | Source copies and lockfile package records matched. All 139 kernel tests passed, Clippy passed with warnings denied, and the kernel's only normal dependency was `kix-types`. |
| `git diff --check`, `git diff HEAD --exit-code -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1`, `git status --short --branch --untracked-files=all`, ref and locked-file Git checks, and inline `python3.12 -B -` preservation checks | Seven task paths, both locked blobs, 108 frozen files, prior index content, new fixture pins and evidence links verified. |

## Deviations and limits

Python 3.12 matches the protocol workflow. The replay uses the published
integration-gate binding and the module's existing socket guard. The
supervisor's network restriction excludes the remote freshness check,
loopback HTTP tests and dependency downloads.
The isolated kernel verification substitutes for the kernel checks blocked
by workspace resolution. Full workspace test and Clippy results remain
unverified.

The evidence is source-informed, sequential and in-memory. Product policy,
provider facts, legal and accounting effects, and economic finality remain
`UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`.
Provider or banking calls, real funds, KYC, chain execution or finality,
public endpoints, production behavior and distributed durability are
outside this verification. No contract violation or contract-undefined
behavior surfaced in the replay.
