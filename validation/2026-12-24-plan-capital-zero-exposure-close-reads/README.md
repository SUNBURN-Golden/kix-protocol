# Capital zero exposure close reads

Task `plan-capital-zero-exposure-close-reads` follows the supervisor's inline
node brief and design. No issue or repository task file was supplied.
Local origin/main and branch HEAD both resolve to
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited fetch,
publication and commits. Remote freshness is unverified. This is an uncommitted
builder result. Final SHA, independent A2 review and both exact-head KTX and KIX
workflow IDs, statuses and conclusions are pending. No merge or post-merge CI.

## Coverage before implementation

Under `reference/credit_advance_f04/`, the following coverage informed the patch.

| Requirement | Coverage | Prior evidence and addition |
|---|---|---|
| T1 history, refusals and duplicates | Sufficient for direct operations | `test_capital_terminal_capacity_vectors.py` tests `test_complete_history_vectors` and `test_historical_receipts_and_restore`. New replay checks routed outcomes on the same gate as the reads. |
| Repayment, release and reuse | Partial | `test_repayment_close_capacity_arithmetic` in the same file and `test_shared_exposure_contract.py` test `test_repay_then_close_moves_exposure_only_via_transitions` cover direct state. New reads show zero exposure while 70,000 stays reserved, then 30,000 reserved after close and 70,000 after reuse. |
| Frozen claim and aggregation | Partial | `test_frozen_faces_and_captured_observations` and `test_aggregation_formulas_over_exposed_values_only` in those respective files. New projections count claim-1 once and retain closed adv-1. |
| Published T1 subjects, digest, source cut and read purity | Missing | P1 and T2 socket-free replays cover different histories. New `test_socket_free_replay` checks all twelve reads against pinned views and compares all five machines around each read. |
| Invalid T1 interpretations | Missing | `test_detached_substitutions` rejects premature release, double counting, crossed subjects, stale views, receipts, wrong cuts, digests and watermarks. `test_zero_exposure_close_crossed_reads` exercises detached index inputs. |

## Local commands and results

Run at repository root with `F=reference/credit_advance_f04`, except Cargo
commands under `runtime/`. Counts for narrower runs overlap full discovery.

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD` and `git status -sb` | Matching local refs above, initially clean |
| `python3 -B -m unittest discover -s "$F" -t "$F" -p "test_${suite}.py"` | Passed in order for capital_zero_exposure_close_reads (2), capital_terminal_capacity_vectors (10), capital_sibling_draw_reads (3), capital_default_sibling_reads (2), shared_exposure_contract (19), capital_shared_exposure_reconcile_completeness (5). capital_companion_evidence_index with `-f` passed 58. |
| `python3 -B "$F/capital_frozen_claim_invariant_support.py"` and `python3 -B "$F/capital_exposure_mutation_provenance_support.py"` | Regenerated both maps and mirrors. Inspected diffs. All 18 new units contribute frozen-claim checks. Provenance skips all 18 without predecessor evidence. Both maps report zero findings. |
| Same discovery pattern for capital_frozen_claim_invariants and capital_exposure_mutation_provenance | Frozen suite initially failed two stale C7/C8 skip counts. Updated to measured 631 and 1009, rerun passed 55. Provenance passed 44. |
| `python3 -B -m unittest discover -s "$F" -t "$F"` | 545 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `python3 -B "scripts/check_${check}.py"` and same with `--self-test` | All 20 passed for capital_fact_binding_matrix, capital_adverse_outcome_index, capital_read_gap_decision_evidence, capital_exposure_mutation_provenance, docs_index, ci_test_discovery, ci_checker_wiring, openapi_contract, integration_gate_openapi and integration_gate_contract_evidence_map |
| `cargo fmt --all -- --check` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | All blocked during workspace resolution by missing cached duckdb for kix-analytics-audit. |
| `cargo generate-lockfile --offline` then same three commands in a temporary resolver-2 workspace under runtime/target with unchanged copies of kix-kernel and kix-types | Passed 139 tests, Clippy clean, only kix-types in normal dependency tree. Separate lockfile limits this evidence to those two crates. |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` before and after | Matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` respectively |
| `git diff --check`, `git diff --exit-code HEAD -- reference/v0.3-rc1` and byte comparison against Git blobs | Clean |

## Limits

Source-informed Class B synthetic evidence only. No contract violation or
new undefined behavior observed. Caller-selected membership and fixture limits
grant no authority. The profile retains grants=none and HOLD_SEMANTIC.
Unsupported mappings stay NOT_BOUND with repair NONE. Policy, visibility,
pool membership and netting remain UNDETERMINED with Astra, legal responsibility
with User/legal. External Capital acceptance is UNVERIFIED. No refund semantics,
repayment attribution, terminal policy, live execution, durability or production
claims. No remote operations.

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json`
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md`
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json`
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.md`
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md`
- `docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`
- `scripts/check_capital_fact_binding_matrix.py`
- `reference/credit_advance_f04/fixtures/capital_zero_exposure_close_reads_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_zero_exposure_close_reads.py`
- `validation/2026-12-24-plan-capital-zero-exposure-close-reads/README.md`
