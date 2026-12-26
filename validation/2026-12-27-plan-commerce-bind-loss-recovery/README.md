# Settlement binding loss replay

## Scope and baseline

The supervisor supplied `plan-commerce-bind-loss-recovery` inline. There is no issue or task file.
The local `origin/main`, starting branch HEAD and final uncommitted worktree parent all resolve to
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited fetch, publication and commits.
There is no implementation commit, final CI head, KTX or KIX workflow result or merge.
A2 non-author review and both exact-head workflows remain outstanding.

## Coverage and observations

| Requirement | Prior coverage | Added evidence |
|---|---|---|
| Settlement visibility by both identifiers | Sufficient in `integration_gate/test_offline_limits.py::SettlementReadPhaseTests.test_paired_settlement_read_phases` | Shared checkpoint, schema, digest, watermark and snapshot checks |
| Missing reply and first receipt recovery | Partial in the same module's `CommerceGateDispatchTests.test_resale_payment_recovery` and `test_buyer_hold_recovery` | `test_bind_loss_recovery` uses the live cut for the accepted operation and no receipt lookup for the undispatched one |
| Binding before capture or transfer | Partial in `reference/booking_resale_admission/test_commerce_bound_resale_vectors.py` and the phase test | Two fresh gates after market payment and initiation, one attempted bind per gate |
| Paired discovery and swapped evidence | Missing | Companion pairs 93 and 94, loss entry 4, `test_bind_loss_rejects_crossed_evidence` and `test_bind_loss_index_crossed_evidence` |

Both calls time out with zero follow-up calls. Before dispatch, recovery remains UNKNOWN,
the unbound listing lookup returns 404 and no journal changes. After acceptance, one resale
entry is appended, recovery returns the original receipt and the listing resolves to the same
INITIATED settlement with null claim. The ID read alone cannot distinguish the branches.
The holder remains buyer-1 at version 1. No capture, commit, transfer, retry authority or
read-side mutation was observed. The companion now has 95 pairs across 34 fixtures and
20 write families. Five loss histories contain zero business refusals. HOLD_SEMANTIC,
NOT_BOUND and transport grants are unchanged.

No explicit contract violation or new undefined behavior was found. Evidence is source-informed,
local and non-normative. Product policy, privacy, provider facts, legal and accounting effects
and economic finality remain undetermined. External Commerce acceptance is unverified.
No durability, production, live funds, chain or distributed guarantees were tested.

## Commands and results

Commands ran from the root with `PYTHONDONTWRITEBYTECODE=1` and
`b=reference/booking_resale_admission`, except Cargo commands as indicated.

| Command | Result |
|---|---|
| `git status -sb`, `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Clean start on the assigned branch, local SHAs above, frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `python3 -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_bind_loss_recovery integration_gate.test_offline_limits.SettlementReadPhaseTests` | 5 passed |
| `python3 -m unittest discover -s "$b" -t "$b" -p "test_commerce_${suite}_evidence_index.py"` | companion 56 passed, delivery 19 passed |
| `python3 -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3 -m unittest discover -s "$b" -t "$b"` | 1,192 passed, includes all Commerce suites |
| `python3 -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed |
| `python3 scripts/$check.py` and `python3 scripts/$check.py --self-test` for each checker below | All passed. The docs check initially reported a missing validation link and passed after adding it to docs/README.md |
| `npm --offline --prefix sdk run conformance` and `npm --offline --prefix sdk run verify-compat` | 72 passed and compatibility verified |
| `python3 scripts/verify_commerce.py --report .local/verification/commerce.json` | Calculation only, passed, zero external calls |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Architecture gate passed, 7 tests passed |
| `cargo fmt --all -- --check` in runtime | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` in runtime | Each exited 101 before building because the offline index lacks duckdb for kix-analytics-audit |
| `cargo test --offline --locked --workspace`, `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in runtime | Same dependency limitation, exit 101 |
| `cargo generate-lockfile --offline` and the three kernel commands above in a temporary two-crate workspace | All passed using unchanged copies of kix-kernel and kix-types with resolver 3. Only normal dependency was kix-types. Full workspace verification remains outstanding |
| `git diff --check`, `git diff --exit-code HEAD -- reference/v0.3-rc1` | Passed |

The checker names were `check_docs_index`, `check_ci_test_discovery`,
`check_commerce_consumer_interface_map`, `check_commerce_journey_read_coverage`,
`check_consumer_read_registry_consistency`, `check_commerce_adverse_outcome_index`,
`check_integration_gate_openapi`, `check_openapi_contract`,
`check_integration_gate_contract_evidence_map` and `check_sdk_client`.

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
reference/booking_resale_admission/test_commerce_companion_evidence_index.py
reference/booking_resale_admission/test_commerce_delivery_evidence_index.py
scripts/check_commerce_adverse_outcome_index.py
scripts/check_commerce_consumer_interface_map.py
reference/booking_resale_admission/fixtures/commerce_bind_loss_recovery_v1.json
validation/2026-12-27-plan-commerce-bind-loss-recovery/README.md
```
