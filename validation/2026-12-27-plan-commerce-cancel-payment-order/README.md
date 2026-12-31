# Seller cancellation and payment order · integration step 2

The supervisor supplied node `plan-commerce-cancel-payment-order` inline, with audit floor A2 and no issue or task file. Local `origin/main` and `agent/kix-plan-commerce-cancel-payment-order` HEAD both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The network prohibition precluded a fetch, so remote freshness is unverified. This patch is uncommitted. Implementation and final delivery SHAs, KTX/KIX workflow runs, merge and post-merge checks are unavailable in this builder session.

## Coverage and results

| Requirement | Existing coverage | Additional evidence |
|---|---|---|
| Ordering | Sufficient in `test_resale_fsm.py::test_buy_hold_is_optional_and_cancel_order_decides_the_race` for the FSM | `CommerceGateDispatchTests.test_cancel_payment_order` checks complete HTTP 200 receipts and HTTP 422 refusals from identical BUY_HELD snapshots |
| Seller and market | Partial in `test_buyer_hold_recovery` and `test_resale_payment_checkpoints` | Empty open pages in both branches. Cancellation clears the hold, detaches list-1 and rejects payment with TERMINAL_IMMUTABLE. Payment keeps hold-1 and list-1 attached and rejects cancellation with COMPENSATION_UNDEFINED |
| Venue and refusal atomicity | Partial in `test_entry_after_delisting` and `test_commerce_credential_read_after_resale_vectors.py` | Four checkpoints, five reads each. Seller buyer-1 retains issue-1 version 1. ELIGIBLE persists, fresh after cancellation and LISTING_LOCKED after payment. No admission, consumption or transfer. Each refusal and read preserves five machine snapshots and journals |
| Navigation and swaps | Uncovered for the paired histories | Companion pairs 93–96 and `test_cancel_payment_order_rejects_swapped_branches` reject repinned crossed receipts, outcome references, presentations and credentials |

The combined read helper extracted from the closed-resale test already handles all five reads, schema checks, live watermarks and journal hashes. The credential contract publishes an observed response envelope. Only resale generation and token are normalized after checking the live cut. A Python comparison against `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` confirmed unchanged first 93 pairs and counted 97 pairs across 34 fixtures.

No contract discrepancy or new undefined behavior surfaced. This source-informed, in-memory evidence grants no retry, compensation, refund, seller payout, admission or production authority. External acceptance remains UNVERIFIED. Local-call status remains HOLD_SEMANTIC and seven product reads remain NOT_BOUND. Provider facts, privacy, production visibility, economic finality and legal, compensation and accounting policy remain UNDETERMINED.

## Local commands

Python commands used `PYTHONPATH=.`, bytecode disabled and `b=reference/booking_resale_admission` from the repository root. Cargo and the direct Rust fallback ran from `runtime/`.

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Base above, frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after, `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `python3 -B -m unittest discover -s "$b" -t "$b" -p test_resale_fsm.py` | 9 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_{cancel_payment_order,closed_resale_ticket}` | 2 passed |
| `python3 -B -m unittest discover -s "$b" -t "$b" -p test_commerce_companion_evidence_index.py` | 56 passed. Also passed separately with `-k test_complete_index` and `-k cancel_payment_order` |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3 -B -` with `unittest.defaultTestLoader.discover(b, top_level_dir=b)` flattened into companion, remaining Commerce and remaining BRA groups | 56 and 220 passed. Of 914 other tests, 913 passed and one CLI subprocess timed out. Excluded only `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` for offline scope |
| `python3 -B -m unittest discover -s "$b" -t "$b" -p test_shared_ticket_console.py -k test_payment_transcripts_as_cli_subprocess` | Timed-out test passed unchanged in isolation |
| `env npm_config_offline=true npm --prefix sdk run conformance` | Passed |
| `python3 -B scripts/verify_runtime_architecture.py`, `python3 -B scripts/test_runtime_architecture.py` | Passed, 7 architecture tests |
| `cargo fmt --all -- --check` | Passed |
| `cargo test -p kix-kernel --locked --offline`, `cargo test --workspace --locked --offline` | Both blocked during resolution |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | Both blocked during resolution |
| `cargo tree -p kix-kernel --edges normal --locked --offline` | Blocked during resolution |
| `python3 -B -` invoking `rustc --edition=2024` with temporary output under runtime, building kix_types and kix_kernel as libraries, then `--test` on kernel src/lib.rs and each tests/*.rs with local --extern paths and running each binary with `--quiet` | 139 passed across seven integration binaries, zero library tests |

The offline cache lacks duckdb required by kix-analytics-audit. Workspace resolution, Cargo tests, Clippy and dependency tree remain unverified. No Rust sources changed.

## Changed paths

```text
docs/README.md
docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json
docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json
docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md
docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json
docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.md
docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json
docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md
docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json
integration_gate/test_offline_limits.py
reference/booking_resale_admission/test_commerce_companion_evidence_index.py
scripts/check_commerce_consumer_interface_map.py
reference/booking_resale_admission/fixtures/commerce_cancel_payment_order_v1.json
validation/2026-12-27-plan-commerce-cancel-payment-order/README.md
```

## Final verification

The same `python3 -B -` discovery filtered to the 914 non-Commerce tests, with the same loopback exclusion, passed on rerun. Together with the 276 Commerce tests this covers 1,190 offline tests.

Each of the following ran with `python3 -B scripts/$check.py` and `python3 -B scripts/$check.py --self-test`. All 22 invocations passed.

```text
check_commerce_consumer_interface_map
check_commerce_journey_read_coverage
check_consumer_read_registry_consistency
check_commerce_adverse_outcome_index
check_openapi_contract
check_integration_gate_openapi
check_bra_evidence_map
check_integration_gate_contract_evidence_map
check_docs_index
check_ci_test_discovery
check_ci_checker_wiring
```

`git diff --check` and `git diff --exit-code HEAD -- reference/v0.3-rc1` were clean. The supervisor retains publication and GitHub verification.
