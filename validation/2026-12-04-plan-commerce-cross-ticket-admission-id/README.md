# Cross-ticket admission ID

Task `plan-commerce-cross-ticket-admission-id` uses the supplied node and design
from planner run `1796376160`. The local planner record is
`/workspace/kix-run/logs/planner_1796376160_codex0.last.md`. The node has no task
issue or repository task document.

| Revision or gate | Evidence |
|---|---|
| Cached `origin/main`, task base and starting branch HEAD | `69a2dc63e359773c29f0577fa305a9be5a0c7f88` on `agent/kix-plan-commerce-cross-ticket-admission-id`. The local base matches the plan. |
| Implementation and final task head | Worktree delivery. HEAD still points to the base and the supervisor owns the commit. |
| KTX kernel verification | Exact-head run ID, status and conclusion are pending the supervisor commit and CI. |
| KIX protocol verification | Exact-head run ID, status and conclusion are pending the supervisor commit and CI. |
| A2 non-author review | Pending the final task head. |
| Merge commit and post-merge main CI | Pending any authorized merge. |

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Fresh-key conflict and refusal atomicity | Partial. Admission and reservation rejection-atomicity suites exercise `ADMISSION_BINDING_CONFLICT`. `CommerceTwoGateAdmissionVectorTests.test_complete_output_bytes_and_references` compares sequential presentations of one ticket. | `CommerceGateDispatchTests.test_cross_ticket_admission_id` checks HTTP 422 and the complete conflict response, with equal canonical state and accepted journals across all five machines. |
| Two paid and issued ticket identities | Partial. `test_issuance_collision_reads` ties a booking to its own payment and issuance. `test_replacement_admission_reads` pairs two queries for a single ticket. | The replay checks separate payment, issuance and adoption receipts for A and B. Both observed slot and right identities resolve to their own receipts. |
| Consume isolation | Uncovered for two tickets competing for one admission ID. | A advances to version 2 with its authorization detached and `consume-A` recorded once in both bound journals. B's complete booking and admission results stay equal across A's consume. |
| Detached swapped responses | Uncovered for this pair. | `test_cross_ticket_admission_id_rejects_swapped_admission_responses` swaps both complete admission replies and re-pins all three affected index rows. The consumed count stays one. The validator rejects the swapped ticket against the original issuance receipt, then validates the original index. |
| Transport scope | Sufficient for the published binding and grant. Existing local-call tests and the companion validator resolve the manifest, grant `none` and status `HOLD_SEMANTIC`, with the pending reads still `NOT_BOUND`. | Replay checks every query digest, source watermark, complete response and five-machine read purity. The three index rows resolve all twelve responses through their published binding tuples. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-04-plan-commerce-cross-ticket-admission-id/README.md`

## Commands and results

Python 3.12.15 ran from the repository root with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1` for the suites and CI checkers.
`$bra` stands for `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git branch --show-current`, and `git rev-parse HEAD refs/remotes/origin/main` | Clean task branch at startup. Both refs resolved to the plan base before and after work. |
| `python3.12 -` with the socket-free gate and the fixture generator heredocs | The source journey probe accepted all 11 setup envelopes. Fixture generation captured 16 complete write outcomes and 12 routed reads. It checked the 422 refusal and compared the five machine snapshots before writing the fixture. |
| `python3.12 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_ticket_admission_id` | 1 passed. |
| `python3.12 -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 39 passed, including the detached response swap and validation of the original index. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 56 passed. |
| `python3.12 -` with `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)`, a socket bind/connect/address lookup audit guard, and the existing `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` excluded | 1,132 passed from 1,133 discovered tests. |
| `python3.12 scripts/check_docs_index.py`, with and without `--self-test` | Both passed. Scanned 544 files, indexed 509 and allowlisted 35. |
| `python3.12 scripts/check_ci_test_discovery.py`, with and without `--self-test` | Both passed. The booking/resale/admission suite and socket-free gate module are reached by protocol CI. |
| `python3.12 scripts/check_openapi_contract.py` and `python3.12 scripts/check_integration_gate_openapi.py`, each with and without `--self-test` | All four passed. |
| `python3.12 scripts/check_read_model_source_map.py` and `python3.12 scripts/check_contract_error_codes.py`, each with and without `--self-test` | All four passed. |
| `python3.12 scripts/check_bra_evidence_map.py`, `python3.12 scripts/check_integration_gate_contract_evidence_map.py`, `python3.12 scripts/check_sdk_compat_manifest_evidence_map.py`, and `python3.12 scripts/check_ci_checker_wiring.py`, each with and without `--self-test` | All eight passed. |
| `python3.12 validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, with and without `--self-test` | Both passed. All 13 historical read rows retain `NOT_BOUND`. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture check and all 7 tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed with Cargo 1.98.1. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings`, from `runtime/` | Each exited 101 during Cargo resolution. The offline registry lacks `duckdb` for workspace member `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 locked registry archives and lacked `duckdb`. |
| `cargo generate-lockfile --offline`, `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in a temporary workspace with copies of `kix-kernel` and `kix-types` | All passed. 139 kernel tests passed, Clippy passed and `kix-types` was the sole normal dependency. The Python temporary directory was removed at exit. |
| `git hash-object` on both locked paths, `git rev-parse HEAD:reference/v0.3-rc1`, and `python3.12 -` with `git ls-tree -rz HEAD` and per-file hash comparisons | The two locked blobs and all 108 frozen reference files matched before and after work. The frozen path contained no extra files. See the recorded identities below. |
| `python3.12 -` comparing the companion index bytes to `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | Preserved the bytes of all 438 write associations and 50 prior read-pair rows. Three appended rows reference 12 additional responses. |
| `git diff HEAD --exit-code` scoped to protected paths, `git diff --check`, and `git status --short` | Protected paths and whitespace checks passed. The worktree contains the seven paths listed above. |

| Protected path | Before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, with all 108 worktree file hashes matching |

## Deviations and remaining verification

- The supervisor prohibited network actions. The cached main ref and branch
  match the planner base. Remote freshness and the listener-based admission
  test remain unverified. The separate HTTP/readiness workflow step also uses
  listeners and was outside this local run.
- The full Rust workspace test and Clippy results remain unverified because of
  the offline registry. The isolated checks cover the kernel and its dependency
  boundary. Hosted exact-head CI and A2 review remain delivery gates.
- The replay found zero contract violations and no contract-undefined behavior
  in this sequence. Evidence covers sequential, in-memory mocks. Provider
  execution, chain finality, durability, production admission, and unrelated
  workflow jobs for Move, ZK and storage were outside the verification scope.
  Product TTLs, fees, compensation and legal effects remain `UNDETERMINED`.
  External Commerce acceptance remains `UNVERIFIED`.
