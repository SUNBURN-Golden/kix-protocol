# plan-capital-sibling-draw-identity

Supervisor-supplied node brief, no issue or repository task document.
Local origin/main, base and unchanged branch HEAD were
`901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. Supervisor prohibited fetch,
network access and publication. Implementation is an uncommitted worktree
delta. No final commit, exact-head KTX/KIX run, A2 review or merge is claimed.

## Coverage before implementation

Paths below are relative to `reference/credit_advance_f04`.

| Requirement | Existing evidence | Coverage |
|---|---|---|
| Same-advance replay | test_credit_fsm.py · CreditFsmTests.test_same_draw_and_repay_notes_do_not_apply_twice | Sufficient |
| Portable histories, immutable receipts and synthetic flags | test_capital_operation_replay_vectors.py · CapitalOperationReplayVectorTests.test_complete_history_vectors, test_historical_receipts_after_later_repayment and test_observation_boundaries | Partial for siblings |
| Sibling claim attribution | test_capital_sibling_draw_reads.py · CapitalSiblingDrawReadTests.test_socket_free_replay | Partial |
| Per-advance totals and once-per-claim capacity | test_shared_exposure_contract.py · SharedExposureContractTests.test_aggregation_formulas_over_exposed_values_only | Sufficient |
| Consumer navigation | test_capital_companion_evidence_index.py · CapitalCompanionEvidenceIndexTests.test_complete_index | Partial |
| Cross-advance collision, control and collapsed identities | No paired history | Uncovered |

## Evidence

[Consumer guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-sibling-draw-identity)
and [F04](../../docs/contracts/CREDIT_ADVANCE_F04.md) §§2–3, 7.2–7.5 and 7.12.
The additive pack preserves R1–R3. Two fresh histories share the R1 setup
with both approvals and bindings before draw one. Only the second note and
its replay vary. The seven tests in test_capital_sibling_draw_identity.py
compare canonical inputs and complete outputs, isolate that change, account
from offer amounts by advance, check historical receipts and unchanged
replay snapshots, constrain synthetic flags and reject missing or duplicated
members with unchanged totals.

Initial credit claim lookup returns UNKNOWN_CLAIM. The fixture records a
null observer with reason NO_DRAWN_ADVANCES. Both histories reserve 40,000
then 70,000 KRW on one frozen 100,000 face with 97,000 confirmed cash.
First-wins note grouping loses 30,000 in R4 and zero in R5. Cross-advance
uniqueness is class B, policy UNDETERMINED, decision owner JunTae (User),
design owner Astra. No class C discrepancy found. This source-informed mock
evidence establishes no durable identity guarantee, production behavior,
real payments, exposure authority or external acceptance.

The index adds 28 requests and 10 checkpoints. The frozen map checks all 38.
Provenance checks both initial snapshots, eight approval/binding receipts
and eight history results. It skips eight settlement results without credit
fields, four offers without predecessors and eight duplicate snapshot
references. No new map findings. Direct replay comparisons cover non-mutation
where I3/I4 lack an observation pair. The shared-exposure cell also updates
the read-gap Markdown mirror. No published binding changes.

## Local commands and results

Run from repository root with F=reference/credit_advance_f04.
Python 3.13.5. Reviewed .github/workflows/protocol.yml and ktx-kernel.yml.

| Command | Result |
|---|---|
| `git status -sb`, `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Initially clean, refs above, tree a6ecb124dc2b2267ca6be19e39fbe2aef143074b |
| `PYTHONPATH=$F python3 -B -m unittest test_capital_sibling_draw_identity` | 7 passed |
| `python3 -B $F/capital_frozen_claim_invariant_support.py`, `python3 -B $F/capital_exposure_mutation_provenance_support.py` | Both maps regenerated |
| `PYTHONPATH=$F python3 -B -m unittest test_capital_frozen_claim_invariants test_capital_exposure_mutation_provenance` | Initial run had two stale C7/C8 skip counts. Updated to 637 and 1029 and reran both suites below |
| `python3 -B -m unittest discover -s "$F" -t "$F" -p "test_${suite}.py"` | Passed capital_sibling_draw_identity 7, capital_operation_replay_vectors 10, capital_sibling_draw_reads 3, credit_fsm 14, shared_exposure_contract 19, capital_companion_evidence_index 57, capital_frozen_claim_invariants 55, capital_exposure_mutation_provenance 44 |
| `python3 -B -m unittest discover -s "$F" -t "$F"` | 549 passed |
| In runtime, `cargo fmt --all -- --check` | Passed |
| In runtime, `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | All blocked before build by missing offline duckdb for kix-analytics-audit |
| `python3 -B "scripts/check_${check}.py"` and again with `--self-test` | Passed docs_index, credit_evidence_map, class_b_index, ci_test_discovery, capital_fact_binding_matrix, capital_adverse_outcome_index, capital_read_gap_decision_evidence and capital_exposure_mutation_provenance |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched 69564b166f0c27f9af5d8422f0a466b18d74c20f and b607996c83a119c349f1cc90469ac1ba82764e20 |
| `git diff --check`, `git diff --exit-code HEAD -- reference/v0.3-rc1 runtime .aiops docs/tasks .github` | Clean |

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
- `docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_v1.json`
- `reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`
- `reference/credit_advance_f04/test_capital_sibling_draw_identity.py`
- `scripts/check_capital_fact_binding_matrix.py`
- `validation/2026-12-27-plan-capital-sibling-draw-identity/README.md`
