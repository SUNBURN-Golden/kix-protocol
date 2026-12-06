# Commerce admission authorization expiry cutoff

Task `plan-plan-commerce-admission-expiry-cutoff` uses the supervisor-supplied
node brief and design based on planner run `1796550886`. The task input is
the supplied brief. There is no issue or task file under `docs/tasks/`.
The worktree branch `agent/kix-plan-plan-commerce-admission-expiry-cutoff`
and cached `origin/main` both resolved to
`4d699f1cfeedfe61ea1aad43233f69634088f05f` at startup.

## Coverage

| Requirement | Coverage at the base | Evidence added |
|---|---|---|
| Common payment, issuance and original authorization | The temporal suite sufficiently pins the individual receipts. Comparing a common prefix across a clock fork was uncovered. | Two fresh gates compare all nine setup receipts to the same golden receipts. Every new index row resolves the original payment, issuance and authorization. |
| One millisecond before expiry | `AdmissionFsmTests.test_issued_credential_is_consumed_once_and_replay_does_not_bump_version` and `CommerceGateDispatchTests.test_cross_ticket_consume` cover successful consumption in other histories. | The socket-free replay submits the common envelope at 1,119,999 ms, compares the full `CONSUMED_ONCE` receipt and checks a matching append in each bound machine. Reservation and admission watermarks advance from 9 and 4 to 10 and 5. |
| Exactly at expiry | `CommerceTemporalVectorTests.test_expired_authorization_replacement` and its golden coverage already cover the refusal. The paired routed views were uncovered. | At 1,120,000 ms the identical envelope yields HTTP 422 `ADMISSION_EXPIRED`. Both views show an expired authorization at version 1 with a null consume ID. The refusal preserves all five machine states and journals, and both complete read responses are identical across the call. |
| Qualified, isolated reads | `CommerceGateDispatchTests.test_replacement_admission_reads` covers the same bindings and isolation in the replacement history. | Eight full local-call responses match the published route, the corresponding machine view, the query digest and the clock and journal watermark. Each read preserves all five canonical states and journals. The bindings carry `read-model-reference-1`, `HOLD_SEMANTIC` and `grants: "none"`. |
| Swapped outcome references | This pair was uncovered. | `test_admission_expiry_cutoff_rejects_swapped_outcome_refs` exchanges the two resolvable after-consume outcomes in the detached index and fixture, recomputes the fixture pins and rejects the branch association. |

[Checkpoint observations and receipts](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#admission-authorization-expiry-cutoff) ·
[Admission contract](../../docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md#5-p03--검표-1회) ·
[Read contract](../../docs/contracts/READ_MODEL_QUERIES.md)

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-06-plan-commerce-admission-expiry-cutoff/README.md`

## Local verification

Focused replay from the repository root with Python 3.12.15.

```bash
PYTHONPATH=. python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_admission_expiry_cutoff
```

The Python checks used `PYTHONDONTWRITEBYTECODE=1`. The focused module runs
used `PYTHONPATH=.:reference/booking_resale_admission`.

| Command | Actual result |
|---|---|
| `PYTHONPATH=. python3.12 -B /tmp/kix_capture_admission_expiry_cutoff.py` | Exit 0. Captured eight routed reads with sockets disabled, wrote the fixture and appended four index rows. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_admission_expiry_cutoff` | Exit 0. One paired replay test passed. |
| `python3.12 -B -m unittest test_commerce_temporal_vectors test_commerce_companion_evidence_index` | Exit 0. All 57 tests passed, including the detached outcome swap. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. All 72 tests passed. |
| `python3.12 -B /tmp/kix_admission_expiry_cutoff_discover.py` | The first discovery exited 1 because the focused `PYTHONPATH` caused a same-named settlement test module to take precedence. With CI's `PYTHONPATH=.`, the rerun exited 0 and all 1,141 selected tests passed. The runner uses ordinary discovery from `reference/booking_resale_admission` and excludes only `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`. |
| `PYTHONPATH=. python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03`, `credit_advance_f04`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | All exited 0. Passed 225, 412, 182, 397, 86, 28 and 99 tests respectively. |
| `python3.12 -B scripts/check_docs_index.py` | The initial check identified a missing direct index link to this report. After adding the link, exit 0 with 567 documents scanned, 532 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` | Exit 0. Detected nine reference suites, eight Node tests and four integration modules. |
| `python3.12 -B scripts/check_read_model_source_map.py`, `check_openapi_contract.py` and `check_integration_gate_openapi.py`, each also run with `--self-test` | All exited 0. The source map verified 13 queries and 147 citations, and the OpenAPI checks verified 94 commands including 10 reads. |
| The 68 socket-free commands in the [workflow's stdlib offline document check block](../../.github/workflows/protocol.yml), run as `python3.12 -B` | All exited 0. This includes the docs and discovery checks and their self-tests, the booking/resale/admission evidence map and the Cargo cache inventory. The cache contained 16 of the 378 locked registry archives. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Both exited 0. The declared dependency boundary and all seven architecture tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-admission-expiry-cutoff-verification.xd8HS8/commerce.json` | Exit 0, calculation-only `PASS`, with zero external calls. |

### Rust workflow equivalents

The repository commands ran from `runtime/` with Rust 1.98.1 and Cargo offline.
The repository workspace resolves `duckdb` through `kix-analytics-audit`,
which the cache could not supply. The mirror command
`bash /tmp/kix_admission_expiry_cutoff_rust_mirror.sh` exited 0.
It verified byte-identical copies of six crate trees with `diff -qr`, ran
`cargo generate-lockfile --offline --manifest-path "$manifest"` and checked
all six package records against `runtime/Cargo.lock` with `tomllib`.
The mirror covered `kix-types`, `kix-feature-semantics`, `kix-feature-ir`,
`kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`. The full
workspace build remains unverified, including `kix-analytics-audit` and
`kix-bcs1`.

| Command | Repository result | Temporary mirror result |
|---|---|---|
| `cargo fmt --all -- --check` | Exit 0 | Exit 0 |
| `cargo test --offline -p kix-kernel --locked` | Exit 101 before compilation, missing `duckdb`. The standalone check and the workflow-equivalent run returned the same error. | Exit 0, 139 tests passed |
| `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings` | Exit 101 before compilation, missing `duckdb` | Exit 0 |
| `cargo tree --offline -p kix-kernel --edges normal --locked` | Exit 101 during resolution, missing `duckdb` | Exit 0, sole normal dependency `kix-types` |
| `cargo test --offline --workspace --locked` | Exit 101 before compilation, missing `duckdb` | Exit 0, 332 tests passed within the mirror |
| `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` | Exit 101 before compilation, missing `duckdb` | Exit 0 |
| `sha256sum Cargo.lock crates/kix-kernel/src/lib.rs crates/kix-kernel/tests/transitions.rs` | Exit 0, recorded the three KTX inputs |  |

The mirror invocations used `--manifest-path "$manifest"` with
`/tmp/kix-admission-expiry-cutoff-rust.Mrh70g/runtime/Cargo.toml`.

## Preservation and delivery

| Command | Actual result |
|---|---|
| `git rev-parse HEAD refs/remotes/origin/main` before and after | Both resolved to `4d699f1cfeedfe61ea1aad43233f69634088f05f`. The supervisor's network restriction required using the cached ref for startup. Remote freshness is unverified. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` before and after | Both matched their required blobs, `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git rev-parse HEAD:reference/v0.3-rc1 refs/remotes/origin/main:reference/v0.3-rc1` | Both trees matched `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `python3.12 -B /tmp/kix_admission_expiry_cutoff_preservation.py` | Exit 0. All 108 frozen reference files matched HEAD byte for byte. All 73 prior read pairs, 19 packs and 438 write entries were byte-identical. The new fixture's SHA-256 is `1211e0e760ba6656c87a816e7829e6fdbf0680c61bd6e7328965c00af255b3f2` and Git blob is `ff214347e647f7ac11d03f974f67d5a3e14c0739`. |
| `git diff --exit-code HEAD -- runtime reference/v0.3-rc1 .aiops docs/tasks .github docs/contracts sdk`, `git ls-files --others --exclude-standard` over the same paths, `git diff --check` and `git status --short --branch --untracked-files=all` | All exited 0. The protected paths had no differences or new files. The status listed the seven changed paths above. |

No contract violation or contract-undefined behavior surfaced in the replays.
The evidence applies to synthetic, in-memory fixture execution. Production
authorization TTL, clock policy, provider terms and legal and accounting
effects remain `UNDETERMINED`. External Commerce acceptance remains
`UNVERIFIED`. Live funds, providers, chain execution and production
services were outside the verification scope.

The implementation is an uncommitted worktree patch. Implementation and
final task commit SHAs, both exact-head hosted workflow run IDs, statuses
and conclusions, and A2 non-author review are pending supervisor delivery.
Merge SHA and post-merge CI do not apply to this builder run. The no-network
restriction excludes the real loopback probe, the separate HTTP gate CI
step and its loopback smoke case in reference discovery. Hosted SDK, Move,
local-chain and ZK steps fall outside the local checks for the touched paths.
