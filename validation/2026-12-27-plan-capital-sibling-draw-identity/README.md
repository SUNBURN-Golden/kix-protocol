# plan-capital-sibling-draw-identity

Supervisor-supplied node brief, no issue or repository task document.
PR #700 base (`origin/main`) is `5369a15ddae430bec22f4404ecbfd6806d2d41b5`
and the post-rebase implementation head verified here is
`406241974fcf16ddc6fe12e8362d2c98afc06fe7`. This validation record refresh
is an uncommitted worktree delta on top of that head; `git`, `gh`, network
access, commit and push were prohibited in this session. No final task
commit SHA, exact-head KTX/KIX CI run, A2 review or merge is claimed.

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

The companion index now covers 58 packs, 632 entries (+28 requests) and 561
observations (+10 checkpoints). The frozen-claim map covers 58 packs and 1193
units (965 checked, 228 skipped; C7 skipped 677, C8 skipped 1091; 0 findings)
and checks all 38 units of `capital_sibling_draw_identity`. The provenance
map covers 58 packs and 1193 units (344 checked, 849 skipped; 0 findings);
for `capital_sibling_draw_identity` it checks 18 units (both initial
snapshots, eight approval/binding receipts and eight history results) and
skips 20 (eight settlement results without credit fields, four offers without
predecessors and eight duplicate snapshot references). Direct replay
comparisons cover non-mutation where I3/I4 lack an observation pair. The
fact-binding matrix covers 58 families, 141 cells and 26 `NOT_BOUND`; the
shared-exposure cell updates `CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.{json,md}`,
and `CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json` updates the matrix SHA-256
pin. No published binding changes.

## Local commands and results

Run from repository root with `F=reference/credit_advance_f04` on post-rebase
implementation head `406241974fcf16ddc6fe12e8362d2c98afc06fe7` (PR base
`5369a15ddae430bec22f4404ecbfd6806d2d41b5`). Python 3.13.5. Reviewed
`.github/workflows/protocol.yml` and `.github/workflows/ktx-kernel.yml`.

| Command | Result |
|---|---|
| `python3 -B -m unittest discover -s "$F" -t "$F" -p "test_${suite}.py"` | Passed: `capital_sibling_draw_identity` 7, `capital_operation_replay_vectors` 10, `capital_sibling_draw_reads` 3, `credit_fsm` 14, `shared_exposure_contract` 19, `capital_companion_evidence_index` 58, `capital_frozen_claim_invariants` 56 (C7 skipped 677, C8 skipped 1091, including `test_recovery_index_order_and_identity`, committed JSON/MD map parity verified), `capital_exposure_mutation_provenance` 45 (including `test_recovery_index_order_and_identity`, committed JSON/MD map parity verified) |
| `python3 -B -m unittest discover -s "$F" -t "$F"` | 560 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| All 47 stdlib offline checks in `.github/workflows/protocol.yml` (plain + `--self-test`, plus `scripts/check_stage5_host.py --self-test`), including `docs_index`, `credit_evidence_map`, `class_b_index`, `ci_test_discovery`, `capital_fact_binding_matrix`, `capital_adverse_outcome_index`, `capital_read_gap_decision_evidence`, `capital_exposure_mutation_provenance` and `consumer_read_registry_consistency` | All 47 passed |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Passed (7 tests) |
| In `runtime/`, `cargo fmt --all -- --check` | Passed |
| In `runtime/`, `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | All blocked before build by missing offline `polars` for `kix-analytics-audit` |
| Python SHA-1 Git-blob verification of `runtime/crates/kix-kernel/src/lib.rs` and `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` (without invoking `git`) | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |

## Changed paths (22 files)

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
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_v1.json`
- `reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`
- `reference/credit_advance_f04/test_capital_sibling_draw_identity.py`
- `scripts/check_capital_fact_binding_matrix.py`
- `validation/2026-12-27-plan-capital-sibling-draw-identity/README.md`
