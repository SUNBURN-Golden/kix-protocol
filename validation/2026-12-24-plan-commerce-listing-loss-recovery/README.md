# Seller listing reply loss verification

Node `plan-commerce-listing-loss-recovery` uses the supervisor's inline node and design plan. There is no task issue or separate task file.
Branch `agent/kix-plan-commerce-listing-loss-recovery` started clean. Cached `origin/main`, base and unchanged HEAD were `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited network actions, so no fetch or remote freshness check ran.
This report covers uncommitted work. The supervisor owns publication. There is no implementation commit, final delivery SHA, KTX or KIX workflow run, merge or post-merge evidence.

## Coverage

| Requirement | Prior coverage | Added evidence |
|---|---|---|
| One attempt and a withheld first result | Partial in `integration_gate/test_offline_limits.py` methods `test_buyer_hold_recovery` and `test_lost_delisting_receipt` | `test_listing_loss_recovery` checks one send, zero or one listing dispatch, five journal deltas and the same caller uncertainty. It compares the canonical receipt with the withheld result and pinned step 8. |
| Initial listing absent versus visible | Uncovered | The [fixture](../../reference/booking_resale_admission/fixtures/commerce_listing_loss_recovery_v1.json) replays steps 0–7, 9 and 10 on each fresh gate before step 8. Every setup receipt matched. Bare UNKNOWN, an empty market and a 404 contrast with a live cut, ACCEPTED and matching LISTED observations. Neither grants a retry. |
| Holder, primary payment, issuance, presentation and consumption | Partial in `test_entry_after_delisting` | Both histories preserve the issued reservation, payment, holder and version. The credential stays eligible with no admission or consumption even when the venue sees LISTING_LOCKED. |
| Read nonmutation | Existing snapshot helpers sufficient for each read | Applied to this sequence including UNKNOWN and 404. The acceptance cut matches the live lookup, market, listing and right cuts. Resale positions are 2 and 3. Admission stays at 2. |
| Crossed evidence and consumer links | Uncovered for listing loss | `test_listing_loss_rejects_repinned_evidence` and `test_listing_loss_crossed_evidence` reject mismatched receipts, reads and cuts. Companion pairs 93–94 and loss entry 4 preserve existing grants and unsupported reads. The adverse index still counts 14 outcomes and zero loss business refusals. |

## Local evidence

Commands ran from the repository root with `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1` and `b=reference/booking_resale_admission`. Cargo ran from `runtime/` except for the isolated check below.

| Command | Result |
|---|---|
| `git status -sb`, `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Baseline above. Frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `python3 -B -` inline gate replay | Checked reordered receipts and captured normalized reads from fresh in-memory gates |
| `python3 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_{listing_loss_recovery,buyer_hold_recovery,lost_delisting_receipt,entry_after_delisting}` | 4 passed on both runs |
| `python3 -B -m unittest discover -s "$b" -t "$b" -p 'test_commerce_*evidence_index.py'` | 75 passed before final tightening. Full discovery below covered the final tests |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3 -B -m unittest discover -s "$b" -t "$b"` | 1,192 passed including all Commerce modules |
| `python3 -B "$check"` and `python3 -B "$check" --self-test` for each path below | 24 passed. An earlier consumer map run detected a stale nested count of 93. Corrected it to 95 and refreshed its dependent pin. The docs check flagged the new report after creation. Added the direct index link and reran both modes |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture gate passed and 7 tests passed |
| `npm_config_offline=true npm --prefix sdk run conformance` | 72 passed |
| `cargo fmt --all -- --check` | Passed |
| `cargo test -p kix-kernel --locked --offline` | Workspace exit 101 during resolution. Isolated run passed 139 tests |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` | Workspace exit 101 during resolution. Isolated run passed |
| `cargo tree -p kix-kernel --edges normal --locked --offline` | Workspace exit 101 during resolution. Isolated run showed only kix-types |
| `git diff --exit-code HEAD -- runtime reference/v0.3-rc1 .aiops docs/tasks .github` and `git diff --check` | Passed |
| `python3 -B -` comparing `git ls-tree -r HEAD reference/v0.3-rc1` to individual `git hash-object` results and JSON prefixes against `git show HEAD:<path>` | Every tracked frozen blob matched. All 93 prior pairs and four prior entries matched. Now 95 pairs across 34 fixtures and five loss entries |

Checker paths run in both modes

```text
scripts/check_docs_index.py
scripts/check_ci_test_discovery.py
scripts/check_openapi_contract.py
scripts/check_integration_gate_openapi.py
scripts/check_integration_gate_contract_evidence_map.py
scripts/check_bra_evidence_map.py
scripts/check_commerce_consumer_interface_map.py
scripts/check_commerce_journey_read_coverage.py
scripts/check_consumer_read_registry_consistency.py
scripts/check_commerce_adverse_outcome_index.py
scripts/check_ci_checker_wiring.py
validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py
```

The offline Cargo index lacks `duckdb` required by `kix-analytics-audit`. A temporary workspace under `.local/` used unchanged copies of kix-kernel and kix-types with resolver 3. After `cargo generate-lockfile --offline`, the three commands above passed there. Verification against the full repository lock remains outstanding.

No contract violation or undefined behavior surfaced. This source-informed replay is synthetic and process-local. An absent listing cannot establish write rejection. Unsupported reads remain NOT_BOUND. External Commerce acceptance remains UNVERIFIED. Product policy, provider facts, privacy, legal and accounting effects and economic finality remain UNDETERMINED. No durability, live execution or production readiness is claimed.

## Changed paths

```text
docs/README.md
docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json
docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.md
docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json
docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md
docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json
docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.md
docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json
docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md
docs/status/COMMERCE_LOSS_RECOVERY_INDEX_V1.json
docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json
integration_gate/test_offline_limits.py
reference/booking_resale_admission/fixtures/commerce_listing_loss_recovery_v1.json
reference/booking_resale_admission/test_commerce_companion_evidence_index.py
reference/booking_resale_admission/test_commerce_delivery_evidence_index.py
scripts/check_commerce_adverse_outcome_index.py
scripts/check_commerce_consumer_interface_map.py
validation/2026-12-24-plan-commerce-listing-loss-recovery/README.md
```
