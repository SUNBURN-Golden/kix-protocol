# Buyer hold reply loss · integration step 2

Node `plan-plan-commerce-buyer-hold-recovery`, audit floor A2. The supervisor supplied the task and design inline. There is no issue or task file. Local `origin/main` and branch `agent/kix-plan-plan-commerce-buyer-hold-recovery` both resolved to `af9809ba0873e4d396830f294415ddecd1efcc30` before and after work. The supervisor forbade network actions, so remote freshness is unverified. Changes are uncommitted. No implementation commit, final delivery SHA, KTX or KIX workflow run, merge or post-merge result exists for this patch in this session.

## Coverage

| Requirement | Prior evidence | New evidence |
|---|---|---|
| One lost attempt and no follow-up write | Partial in `CommerceGateDispatchTests.test_lost_delisting_receipt` | Shared loss helper and `test_buyer_hold_recovery` cover both fault points with the same caller record |
| Cut and first receipt | Partial in `test_resale_payment_recovery` | Typed hold identity, bare UNKNOWN or live cut echoed with the exact first receipt, no retry |
| Market, seller, payment and admission | Partial in `test_competing_resale_buyer` and `test_release_replay_market_reads` | Fresh gates replay through listing and recipient mismatch. Only the accepted hold appends a resale entry. LISTED is visible at 3 entries and BUY_HELD absent from the open page at 4. Both preserve buyer-1 version 1, primary payment and no admission |
| Read nonmutation | Existing snapshot and schema helper sufficient for individual enveloped reads, partial across hold loss | Nine reads across both histories preserve journals and state, including the bare UNKNOWN response |
| Crossed branch rejection and navigation | Uncovered for this operation | Companion pairs 91–92 and loss entry 3. Repinned companion mutations and detached loss-index substitutions reject crossed market, listing, right, producer and receipt evidence |
| Unbound surfaces | Existing delivery and registry checks sufficient | Initial hold recovery, proposed recovery command and seven pending product reads stay NOT_BOUND |

No contract violation or new undefined behavior was identified. These are source-informed local mock observations under HOLD_SEMANTIC. Recovery is process-local. No durable, distributed, live provider, production visibility, consumer acceptance, economic finality or legal conclusion follows. External acceptance remains UNVERIFIED. Product policy, privacy, provider facts, legal and accounting effects and economic finality remain UNDETERMINED.

## Local verification

Commands ran from the repository root with Python 3.13.5, `PYTHONPATH=.`, bytecode disabled and `b=reference/booking_resale_admission`, except Cargo in `runtime/`. Grouped names below denote individual runs.

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Same base above, frozen tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after, respectively `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `git diff --exit-code HEAD -- reference/v0.3-rc1`, `git diff --check` | Clean |
| `python3 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_{buyer_hold_recovery,lost_delisting_receipt}` | 2 passed |
| `python3 -B -m unittest discover -s "$b" -t "$b" -p "$suite"` for `test_commerce_companion_evidence_index.py`, `test_commerce_delivery_evidence_index.py`, `test_commerce_resale_buyer_release_vectors.py`, `test_resale_fsm.py` | 55, 18, 3 and 9 passed respectively |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `PYTHONPATH=. python3 -B -` using `unittest.defaultTestLoader.discover(b, top_level_dir=b)` and a flattened suite excluding exactly `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` | 1,189 passed including all 275 Commerce tests. Loopback excluded for offline scope |
| `python3 -B scripts/$check.py` and `python3 -B scripts/$check.py --self-test` for each checker below | All 22 passed. A later docs check flagged the new validation file. Added its link to docs/README.md and reran the check and self-test |
| `env npm_config_offline=true npm --prefix sdk run conformance` | Passed |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Both passed |
| `cargo fmt --all -- --check` | Passed |
| `cargo test -p kix-kernel --locked --offline`, `cargo test --workspace --locked --offline` | Both exited 101 during dependency resolution |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | Both exited 101 during dependency resolution |
| `cargo tree -p kix-kernel --edges normal --locked --offline` | Exited 101 during dependency resolution |

The offline crates.io cache lacks `duckdb` required by `kix-analytics-audit`. Cargo tests, Clippy and dependency tree remain unverified. No Rust files changed.

```text
check_docs_index
check_ci_test_discovery
check_openapi_contract
check_integration_gate_openapi
check_bra_evidence_map
check_integration_gate_contract_evidence_map
check_commerce_consumer_interface_map
check_commerce_journey_read_coverage
check_consumer_read_registry_consistency
check_commerce_adverse_outcome_index
check_ci_checker_wiring
```

A Python comparison with `git show HEAD:<path>` confirmed that the first 91 read pairs and first three loss entries are unchanged. The updated indexes contain 93 pairs across 33 fixtures and four loss entries.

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
reference/booking_resale_admission/fixtures/commerce_buyer_hold_recovery_v1.json
reference/booking_resale_admission/test_commerce_companion_evidence_index.py
reference/booking_resale_admission/test_commerce_delivery_evidence_index.py
scripts/check_commerce_adverse_outcome_index.py
scripts/check_commerce_consumer_interface_map.py
validation/2026-12-22-plan-plan-commerce-buyer-hold-recovery/README.md
```
