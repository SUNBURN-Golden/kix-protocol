# Confirmation reply loss

Task `plan-commerce-confirmation-loss-reads` uses the supervisor's node brief
and design from planner run `1796582029`. The input has no issue or repository
task-document path. At session start, the cached `origin/main` and
`agent/kix-plan-commerce-confirmation-loss-reads` HEAD both pointed to
`95184fc273ec2de75b6e9270f8c31ba9752eb609`, with zero delta from the design
base. Final Git HEAD is the same starting commit. The implementation is in the
uncommitted worktree for supervisor delivery.

## Coverage

| Requirement | Existing coverage | Evidence added |
|---|---|---|
| Pinned first receipts for the hold and confirmation | Sufficient. `CommerceFixtureTupleTests.test_all_first_acceptances_resolve` checks the direct journey and booking-branch receipts against replay. | The new replay checks the shared hold during setup and the complete accepted confirmation before withholding its reply. |
| One attempt, `UNKNOWN`, null receipt and zero retries | Partial. `CommerceGateDispatchTests.test_initial_hold_loss` checks the caller and dispatch counts for an initial hold. | `test_confirmation_loss_reads` checks the confirmation with the same caller record before and after the reads in each history. |
| Held versus confirmed booking, same reserved slot, pre-payment state | Uncovered for the two confirmation-loss histories. | The socket-free replay compares the two setup snapshots, exact confirmation journal delta and full booking and show envelopes. |
| Published bindings, recovery and read isolation | Partial. `RecoverySourceCoverageTests.test_published_recovery_source_coverage` checks recovery by source. `test_initial_hold_loss` checks booking and show bindings and read isolation. | The new fixture pins all six reads. The replay checks bare `UNKNOWN` with `retry_granted=false` for the original order subject and compares all five states and journals around each read. |
| Swapped booking results with refreshed fixture hashes | Uncovered. The initial hold control swaps slot contents. | `test_confirmation_loss_rejects_swapped_booking` swaps the booking result bodies in a detached fixture, repins both rows, and requires rejection on the branch association. The pristine index then passes. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_confirmation_loss_reads_v1.json`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-07-plan-commerce-confirmation-loss-reads/README.md`

## Protected paths

| Path | Starting and final Git object |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

## Local verification

Python commands ran with `PYTHONDONTWRITEBYTECODE=1`. Cargo checks ran offline.

| Command | Result |
|---|---|
| `python3.12 -` with a socket-guarded replay to capture the fixture and append the two index rows | Exit 0. Both histories returned HTTP 200 for all reads. Booking phases were `HELD` and `CONFIRMED` at reservation watermarks 3 and 4. Both recovery replies were `UNKNOWN`. Each snapshot comparison passed. |
| `python3.12 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_confirmation_loss_reads` | Passed 1 test covering both histories. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -m unittest test_commerce_companion_evidence_index.CommerceCompanionEvidenceIndexTests.test_confirmation_loss_rejects_swapped_booking` | Passed 1 test. The repinned swap failed on the expected booking association and the pristine index passed. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | Passed 74 tests. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -m unittest test_commerce_companion_evidence_index test_commerce_fixture_tuple_conformance` | Passed 60 tests. |
| `python3.12` for each invocation in the Protocol workflow's **Stdlib offline document checks** block except the live loopback preflight, plus `scripts/check_openapi_contract.py` and `scripts/check_integration_gate_openapi.py` plain and with `--self-test` | Passed all 72 invocations, including the docs index and CI test discovery checks in both forms. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture and dependency gate passed. All 7 architecture checker tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | All three exited 101 before compilation or inspection. The offline index lacks `duckdb`, required by the unchanged `kix-analytics-audit` workspace member. |
| `diff -qr`, `cargo +1.98.1 generate-lockfile --offline` and `python3.12 -` with a `tomllib` lockfile comparison | The temporary workspace used byte-identical copies of `kix-kernel` and `kix-types` before and after checks. Both package entries and the lockfile format matched the repository lockfile. |
| `cargo +1.98.1 test --offline --locked -p kix-kernel`, `cargo +1.98.1 clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo +1.98.1 tree --offline --locked -p kix-kernel --edges normal` in the temporary workspace | All passed. 139 tests passed, Clippy reported zero warnings, and the normal dependency tree contained only `kix-types` beneath `kix-kernel`. |
| `git diff --check`, `git status --short --untracked-files=all`, `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object` and `python3.12 -` with `git ls-tree` and `git show` comparisons | All seven changed paths match the delivery list. Both kernel blobs match and all 108 frozen files are byte-identical with zero extra files. The original 79 index rows and all other index content, including 19 packs covering 438 steps, are preserved byte-for-byte. |

## Deviations and evidence limits

- Remote freshness is unverified. The supervisor required a local-only
  session, so base verification used cached `origin/main`. The planner log
  directory was absent locally. The supplied brief and design served as input.
- The Rust tests, Clippy and dependency tree used the temporary workspace
  after the repository workspace failed offline resolution. Repository
  formatting and architecture checks ran in the original worktree.
- The Python suite runs covered the changed test modules and their fixture
  dependencies. Live loopback checks and unrelated chain, Move and ZK
  workflow jobs were outside the local verification.

The replay covers the source-informed in-memory Protocol producer up to
payment. No contract violations or undefined behaviors surfaced in the
tested observations. External Commerce acceptance remains `UNVERIFIED`.
Product TTLs, fees, compensation and provider terms remain
`UNDETERMINED`. Provider calls, real funds, production, chain execution,
durability and finality are outside the evidence scope.

| Delivery gate | State |
|---|---|
| A2 non-author review | Pending supervisor delivery. |
| Exact-head KTX kernel verification | Run ID, status and conclusion unavailable before supervisor delivery. |
| Exact-head KIX protocol verification | Run ID, status and conclusion unavailable before supervisor delivery. |
| Merge SHA and post-merge main CI | Inapplicable to the uncommitted patch. |
