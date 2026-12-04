# Cross-ticket consume ID

Task `plan-commerce-cross-ticket-consume` uses the supplied node brief and
design from planner run `1796392716`. The node has no task issue or repository
task document. The planner cited `a1539013ea07b9f19c66a5dd530e3c7637dd0cc7`.
The supplied checkout is two commits ahead of that planner source and matches
the design checkout.

| Revision or gate | Evidence |
|---|---|
| Observed cached `origin/main`, task base and branch HEAD | `8c93ab43559cd3d19c4ca77b8a74ac38975041a8` on `agent/kix-plan-commerce-cross-ticket-consume`. |
| Implementation and final task SHA | Worktree delivery on the base SHA. The supervisor owns the commit. |
| KTX kernel verification | Exact-head run ID, status and conclusion pending the supervisor commit and hosted CI. |
| KIX protocol verification | Exact-head run ID, status and conclusion pending the supervisor commit and hosted CI. |
| A2 non-author review | Pending the final task SHA. |
| Merge commit and post-merge main CI | Pending any authorized merge. |

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Consume conflict and fresh-ID control | Partial. `ReservationRejectionAtomicityTests.test_consume_binding_conflict_leaves_no_trace` checks the reservation machine. `CommerceTwoGateAdmissionVectorTests.test_complete_output_bytes_and_references` covers sequential scans of one right. | `CommerceGateDispatchTests.test_cross_ticket_consume` replays two independently authorized tickets. It checks the exact HTTP 422 rejection and zero journal or state changes in all five machines. The isolated fresh-ID control appends one B-bound consume per reservation and admission journal with their prefixes intact. |
| Ticket-specific version, phase and identity | Partial. `CommerceGateDispatchTests.test_cross_ticket_admission_id` checks distinct paid and issued tickets under an authorization-ID conflict. | A consumes with `consume-A` at version 2. B stays authorized with `admit-B-gate-2`, version 1 and no consume ID. All four complete replies, including query digests and source watermarks, match across the refusal. The fresh-ID replay shows B at version 2 with `consume-B` and A's original result. |
| Per-ticket receipt linkage | Partial. The predecessor fixture pins both tickets through A's authorization. | Four read pairs link both tickets to their own payment, issuance and adoption receipts and resolve the authorization, consumption and rejection evidence by pointer. The index checks the observed holder, order, right and slot against the associated receipts. |
| Swapped-ticket control | Uncovered for a consume-ID conflict. The predecessor has a swap control for its own sequence. | `test_cross_ticket_consume_rejects_swapped_ticket_results` swaps only the post-refusal admission result objects, re-pins all four affected rows and checks that the valid consumed count cannot hide an issuance identity mismatch. |
| Scope of the point reads | Sufficient. The read-binding index defines the local-call bindings for both queries. | Sixteen complete responses resolve those bindings, preserve the source journals and use `read-model-reference-1` with grant `none` and `HOLD_SEMANTIC`. The seven pending transport reads retain `NOT_BOUND`. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-05-plan-commerce-cross-ticket-consume/README.md`

## Protected identities

| Path | Before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 file hashes and modes matched the committed tree before and after work. |

## Commands and results

Python 3.12.15 ran from the repository root. The tests and CI checkers used
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. In the commands below, `$bra`
stands for `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git merge-base --is-ancestor a1539013ea07b9f19c66a5dd530e3c7637dd0cc7 HEAD`, and `git rev-list --count a1539013ea07b9f19c66a5dd530e3c7637dd0cc7..HEAD` | Clean checkout at startup. Both refs matched the design SHA. The planner source is an ancestor two commits behind. |
| `python3.12 -` with the socket-free gate fixture capture and append-only index generator | Replayed fourteen pinned writes in each branch, matched their complete receipts and captured four checkpoints with sixteen point reads. The conflict returned HTTP 422 with zero state or journal changes. The fresh-ID control returned HTTP 200 and `CONSUMED_ONCE`. |
| `python3.12 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_ticket_consume integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_ticket_admission_id` | 2 passed. |
| `python3.12 -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 40 passed, including the swapped-result rejection and validation of the original index. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 58 passed. |
| `python3.12 -` with `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` and a socket bind, connect, send and address lookup audit guard | 1,133 passed from 1,134 discovered tests. Excluded `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` because it needs a listener. |
| `python3.12 scripts/check_docs_index.py` and `python3.12 scripts/check_ci_test_discovery.py`, each with and without `--self-test` | All four passed. The docs index scanned 547 paths. The protocol workflow reaches the booking/resale/admission suite and the offline gate module. |
| `python3.12 scripts/check_openapi_contract.py`, `python3.12 scripts/check_integration_gate_openapi.py`, `python3.12 scripts/check_read_model_source_map.py`, and `python3.12 scripts/check_contract_error_codes.py`, each with and without `--self-test` | All eight passed. |
| `python3.12 scripts/check_bra_evidence_map.py`, `python3.12 scripts/check_integration_gate_contract_evidence_map.py`, `python3.12 scripts/check_sdk_compat_manifest_evidence_map.py`, and `python3.12 scripts/check_ci_checker_wiring.py`, each with and without `--self-test` | All eight passed. |
| `python3.12 validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, with and without `--self-test` | Both passed. The thirteen historical read rows retain `NOT_BOUND`. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture check and all 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed with toolchain 1.98.1. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings`, from `runtime/` | Each exited 101 during dependency resolution because the offline index lacks `duckdb`, a dependency of `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` with a Python summary of the JSON output | Exit 1. The cache has 16 of 378 locked archives. Missing archives include `duckdb` 1.20000.1, `bcs` 0.2.1 and `sha2` 0.11.0. |
| `cargo generate-lockfile --offline` and the five test, Clippy and dependency commands above in a temporary six-crate workspace | All passed. Six copied packages matched their repository lockfile records. The targeted kernel run passed 139 tests, and `kix-types` was its sole normal dependency. The six-crate workspace run passed 332 tests. Both Clippy runs passed. |
| `python3.12 -` comparing the companion index against `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` and resolving the new documentation's JSON pointers | Preserved the bytes of the existing index through all 438 write associations and 53 read-pair rows. Four appended rows link sixteen responses. The first command counted one fewer pointer than the section contained. The corrected check resolved all 31 pointers. |
| `git hash-object` on both locked paths, `git rev-parse HEAD:reference/v0.3-rc1`, and `python3.12 -` comparing the frozen worktree paths and hashes with `git ls-tree -rz HEAD` | Both locked blobs and all 108 frozen files matched before and after. |
| `git diff --exit-code HEAD --` scoped to the protected paths, `git diff --check`, and `git status --short --branch` | Protected path and whitespace checks passed. Status showed the seven paths listed above on the supplied branch. |

## Deviations and remaining verification

- The supervisor prohibits network actions. The checkout's cached main ref
  supplies the base evidence. Remote freshness, the listener-based admission
  test and the separate HTTP/readiness workflow step remain unverified.
- The offline dependency cache prevented the full Rust workspace runs. The
  temporary workspace used unchanged copies of `kix-types`, `kix-kernel`,
  `kix-kernel-v5`, `kix-delegated-exec`, `kix-feature-semantics` and
  `kix-feature-ir`. Exact-head hosted CI and A2 independent review are pending.
- The sequence showed zero contract violations and zero contract-undefined
  behaviors. This evidence covers sequential in-memory mocks. Live money and
  providers, chain finality, durability, distributed fencing, and production
  admission were outside the verification scope, as were unrelated Move, ZK
  and storage jobs. Product TTLs, fees, compensation and external legal and
  provider effects remain `UNDETERMINED`. External Commerce acceptance remains
  `UNVERIFIED`.
