# Initial hold reply loss

- Task ID `plan-commerce-initial-hold-loss`. The supervisor's node brief and design plan from planner run `1796562714` are the task input. The node has no issue or in-repository task document. Work started on 2026-12-06 and validation continued on 2026-12-07 KST.
- Branch `agent/kix-plan-commerce-initial-hold-loss`. Cached `origin/main`, starting task HEAD and final worktree HEAD resolve to `e036faa2607e7570344d0af3742fbc6570362a4b`. The implementation is in the uncommitted worktree.
- A2 non-author review and both exact-head workflow results are pending supervisor handoff. No implementation, delivery or merge SHA or associated workflow run ID exists for this worktree.

## Coverage

| Requirement | Existing coverage | Evidence added |
|---|---|---|
| Pinned first acceptance of `booking-resale/reserve-A` | Sufficient. `CommerceFixtureTupleTests.test_all_first_acceptances_resolve` in `reference/booking_resale_admission/test_commerce_fixture_tuple_conformance.py` checks the indexed direct first receipt against replay. | The loss replay checks that the accepted dispatch produced that complete receipt before discarding the reply. |
| One write attempt with the same identity, `UNKNOWN`, null receipt and no retry | Partial. `CommerceGateDispatchTests.test_cancel_loss_reads` in `integration_gate/test_offline_limits.py` covers the lost cancellation reply and its reads. | `test_initial_hold_loss` compares both initial-hold callers against the same record before and after the reads, and checks the full dispatch sequence after setup. |
| Unknown booking and free slot before dispatch, then held booking and reserved slot after acceptance | Uncovered as a paired initial hold. | `test_initial_hold_loss` compares the registered-show snapshots, complete read replies, reservation watermarks and exact journal appends. |
| Reads preserve evidence and establish no payment, issuance or admission | Partial. The cancellation loss replay checks the same transport and all five machine snapshots for successful reads. | The new replay checks both 200 and 422, all five state and journal snapshots around each read, `journalDecision=inactive`, the published profile and the lack of downstream references. |
| Swapping just slot 0 fails | Uncovered. The cancellation controls exchange full replies. | `test_initial_hold_loss_rejects_swapped_slot` in `reference/booking_resale_admission/test_commerce_companion_evidence_index.py` repins the detached fixture and fails on the pre-dispatch slot association. It then validates the pristine index. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_initial_hold_loss_v1.json`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `validation/2026-12-06-plan-commerce-initial-hold-loss/README.md`

## Protected paths

| Path | Starting and final Git object |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

## Local verification

| Command | Result |
|---|---|
| `python3.12 -B -` with a socket-guarded probe of the pinned setup and read routes | Exit 0. Before dispatch, booking returned 422 `UNKNOWN_RESERVATION` and the show watermark was 2. After dispatch, both reads returned 200 with watermark 3. All four reads reported `journalDecision=inactive`. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_initial_hold_loss` | Passed 1 test with both fault cases. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_commerce_companion_evidence_index test_commerce_fixture_tuple_conformance` | Passed 59 tests, including the repinned swapped-slot control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Passed 73 tests. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | Passed all eight workflow suites. `settlement_f01_f03` 225, `booking_resale_admission` 1,143, `credit_advance_f04` 414, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, `economics` 99. |
| First `python3.12 -B scripts/check_docs_index.py` in the workflow checker run | Exit 1. The validation record needed a link from `docs/README.md`. Added the direct link. |
| `python3.12 -B` for each invocation in the protocol workflow's **Stdlib offline document checks** block, omitting the plain loopback probe, plus `scripts/check_openapi_contract.py` and `scripts/check_integration_gate_openapi.py` plain and with `--self-test` | All 72 invocations passed on the rerun. Includes `check_docs_index.py`, `check_ci_test_discovery.py` and `check_read_model_source_map.py` plain and with `--self-test`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency gate passed. All 7 architecture checker tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in `runtime/` | Each exited 101 during resolution. The offline registry lacks `duckdb` for the unchanged `kix-analytics-audit` workspace member. |
| `diff -qr` before and after the isolated checks, `cargo +1.98.1 generate-lockfile --offline`, and a `tomllib` comparison with `runtime/Cargo.lock` | The temporary two-crate workspace used byte-identical copies of `kix-kernel` and `kix-types`, and the original lockfile format and package entries for both. The temporary workspace was removed after verification. |
| `cargo +1.98.1 test -p kix-kernel --locked --offline`, `cargo +1.98.1 clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo +1.98.1 tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | All passed. The test suite passed 139 tests and the dependency tree showed `kix-types` as the kernel's sole normal dependency. |
| `git diff --check`, `git status --short --untracked-files=all`, `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object`, and a Python comparison using `git ls-tree`, `git ls-files` and `git show HEAD:<path>` | All seven changed paths matched the delivery list. Both locked blobs and all 108 frozen files matched. The frozen tree had zero extra files. The companion index retained the original 77 read rows and 19 packs covering 438 steps. |

## Deviations

- Added the direct `docs/README.md` entry required by the existing docs index checker.
- Used full reference discovery in place of the Commerce-only discovery filter. The full suite ran its existing admission smoke test on `127.0.0.1`. Discovery also generated five ignored bytecode files under `reference/v0.3-rc1/__pycache__`, which were removed. Tracked frozen bytes matched the starting tree. Later Python checks used `PYTHONDONTWRITEBYTECODE=1` for child processes.
- Used the cached `origin/main` to honor the supervisor's network restriction. The live loopback preflight was omitted from the document checker run and its offline self-test was retained.
- Used isolated kernel evidence after workspace dependency resolution failed offline. Repository formatting and architecture checks ran in the original worktree.

## Scope

The replay covers the source-informed, socket-free, in-memory Protocol producer. External Commerce acceptance remains `UNVERIFIED`. Product TTLs, fees, compensation and provider terms remain `UNDETERMINED`. No contract violation or undefined behavior surfaced in the published observations. The validation scope excludes real providers and funds, production or chain execution, and durability or finality claims. The dedicated HTTP integration and chain, Move and ZK CI jobs were outside this local verification.

| Delivery gate | Local status |
|---|---|
| A2 non-author review | Pending supervisor delivery. |
| KTX kernel verification | Exact-head run ID, status and conclusion pending. |
| KIX protocol verification | Exact-head run ID, status and conclusion pending. |
| Merge SHA and post-merge main CI | Inapplicable to the uncommitted patch. |
