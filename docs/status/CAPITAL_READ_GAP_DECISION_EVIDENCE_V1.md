# Capital read-gap decision evidence — non-normative preparation

**Consumer:** `kix-capital` · **Record date:** `2026-12-09` · **Schema:** `kix-capital-read-gap-decision-evidence/1` · **Kind:** `NON_NORMATIVE_DECISION_EVIDENCE_PACK` · **Normative:** no · **Evidence class:** B

This Markdown mirror accompanies `docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json`. The pack prepares, without deciding, the evidence the three blocked Capital published-read gaps need. It records no option, numeric limit, tolerance, netting rule, waterfall, priority or visibility value, and it adds no read, route, command, grant, binding, fallback or contract. All three gaps remain `NOT_BOUND` with `repair: "NONE"`. The checker `scripts/check_capital_read_gap_decision_evidence.py` re-derives the gaps from the pinned matrices and refuses any recorded option or value.

## Basis

- Observed `origin/main` and base commit: `02fe77a02f235b586cf56193073e4d4164a2c2cd`.
- Task: `plan-plan-capital-read-gap-decision-evidence`.
- Dependencies: `plan-plan-capital-fact-binding-matrix`, `plan-capital-adverse-outcome-consumer-index`.
- Source records: `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json`, `docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json`, `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`.
- Pins: 11 merged files, each recomputed by raw-byte `sha256` and Git blob id. Every citation resolves by strict RFC 6901 into a pinned or companion-indexed path.

## Summary

| Gap (matrix fact) | Existing owner | Existing blocker | Evidence cells | Supporting refs | Adverse outcomes | Owner questions |
|---|---|---|---:|---:|---:|---:|
| `shared_exposure_group_membership_and_sum` (`#/facts/5`) | `Astra` | `real pool membership and group sum limit` | 11 | 1 | 33 | 2 |
| `payout_effect` (`#/facts/6`) | `payment provider` | `payout completion and cash movement` | 8 | 0 | 0 | 3 |
| `reconciliation_status` (`#/facts/7`) | `payment provider`, `Astra` | `reconciliation tolerance and repair policy`, `external cash reconciliation status` | 8 | 1 | 8 | 3 |

Total: 27 matrix evidence cells across the three facts, 2 supporting observer fixtures, 41 adverse outcomes that already cite the same matrix blocker rows, and 8 owner questions. No gap has a published read, request subject, binding, route, fallback or command.

## Gap 1 — shared-exposure group membership and sum

- **Matrix fact:** `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/5`.
- **Existing owner:** `Astra`.
- **Existing blocker:** `real pool membership and group sum limit` (`#/facts/5/undetermined/0`).
- **Status:** `read_status: "NOT_BOUND"`, `repair: "NONE"`.

Indexed companions that already carry the underlying observations:

| Family | Anchor | Artifact reference |
|---|---|---|
| `settlement_credit_boundary` | `result_ref` | `reference/credit_advance_f04/fixtures/settlement_credit_boundary_vectors_v1.json#/scenarios/0/steps/7/result` |
| `capital_refusal` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/18/expected_error` |
| `capital_cross_claim_history` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_cross_claim_history_vectors_v1.json#/scenarios/0/setup_results/11/result` |
| `capital_omitted_exposure_members` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_omitted_exposure_members_vectors_v1.json#/cases/0/expected_result` |
| `capital_overlapping_exposure_groups` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_overlapping_exposure_groups_vectors_v1.json#/cases/0/expected_result` |
| `capital_group_sum_boundary` | `observation` | `reference/credit_advance_f04/fixtures/capital_group_sum_boundary_vectors_v1.json#/credit_views/0` |
| `capital_shared_exposure_reconcile_completeness` | `observation` | `reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/2/expected_result/ok` |
| `capital_refund_after_resale_exposure` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_refund_after_resale_exposure_vectors_v1.json#/cases/0/expected_result` |
| `capital_default_repayment_order` | `observation` | `reference/credit_advance_f04/fixtures/capital_default_repayment_order_vectors_v1.json#/scenarios/1/history/5/snapshot` |
| `capital_equal_member_substitution` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_equal_member_substitution_vectors_v1.json#/cases/0/expected_result` |
| `capital_sibling_draw_identity` | `observation` | `reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_vectors_v1.json#/scenarios/0/history/1/snapshot` |

Supporting observer fixture: `reference/credit_advance_f04/fixtures/shared_exposure_v1.json#/scenarios/0/expected` (`sha256 cdb001701376c02cd3515bcdd939193922c960bdcaebf80ca8d3f0d7732c1c03`).

**Fields and relations a published read would have to expose (observed names, not a proposal):** `group_id`; the membership relation `claims[].claim_id` ↔ `claims[].advance_ids[]`; `observable.group_outstanding_exposure`, `observable.group_reserved_open`, `observable.group_open_face`, `observable.group_repaid_exposure`, `observable.group_residual_unreserved`; the caller-supplied `limit` and `within_limit`. None of `get_settlement`, `get_credit_advance` or `get_credit_claim` carries `group_id`, group membership or a group sum, and none of their request subjects is group-keyed.

**Owner questions (one reply per question: `question_id / answer / scope_version / evidence_location_date / responder_role`):**

| Question | Owner | Question | Status |
|---|---|---|---|
| `shared_exposure_group_membership_and_sum/Q1` | `Astra` | Which merged record establishes the authoritative membership relation between a shared-exposure `group_id` and the distinct claims or `advance_ids` counted in that group? | `OPEN` |
| `shared_exposure_group_membership_and_sum/Q2` | `Astra` | Which of the recorded group observations must a published read expose so its sum scope is reproducible without accepting a caller-supplied membership? | `OPEN` |

## Gap 2 — payout effect

- **Matrix fact:** `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/6`.
- **Existing owner:** `payment provider`.
- **Existing blocker:** `payout completion and cash movement` (`#/facts/6/undetermined/0`).
- **Status:** `read_status: "NOT_BOUND"`, `repair: "NONE"`. Cash settlement is not observed.

Indexed companions that already carry the underlying observations:

| Family | Anchor | Artifact reference |
|---|---|---|
| `capital_payee_order_recovery` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_payee_order_recovery_vectors_v1.json#/cases/0/expected_result` |
| `capital_payout_exposure` | `observation` | `reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/0` |
| `capital_payout_conflict_exposure` | `observation` | `reference/credit_advance_f04/fixtures/capital_payout_conflict_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/0` |
| `capital_cross_payee_movement` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json#/cases/0/expected_result` |
| `capital_distribution_receipt_replay` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_distribution_receipt_replay_vectors_v1.json#/cases/0/expected_result` |
| `capital_payout_distribution_gate` | `observation` | `reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/settlement_receipt/allocations` |
| `capital_refund_reserved_cash` | `observation` | `reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json#/cases/0/after/cash` |
| `capital_refund_after_paid_payout` | `observation` | `reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json#/cases/0/payout_send_receipt` |

No adverse-outcome row cites this fact's owner row; the gap's evidence is the companion families above.

**Fields and relations a published read would have to expose (observed names, not a proposal):** `payout_effect.state`, `.sent`, `.confirmed`, `.confirmedAmount`, `.fundsObserved`, `.fundsAmount`, `.appliedAmount`, `.returned`, `.providerOperationId`, `.paymentId`, `.attemptId`; and the `STATUS`/`FUNDS` observation receipts `observations.STATUS.source_id`, `observations.STATUS.status`, `observations.FUNDS.source_id`, `observations.FUNDS.movement_id`, `observations.*.phase` and `observations.*.effect_id`. The fixture key for the effect object is `checkpoints[].effect`; the matrix fact name is `payout_effect`.

**Owner questions:**

| Question | Owner | Question | Status |
|---|---|---|---|
| `payout_effect/Q1` | `payment provider` | Which merged provider observation (`STATUS` or `FUNDS`) establishes payout completion for an `effect_id`, and which recorded field marks that completion? | `OPEN` |
| `payout_effect/Q2` | `payment provider` | Which recorded payout-effect fields must a published read expose so the local payout effect can be reported without claiming observed cash settlement? | `OPEN` |
| `payout_effect/Q3` | `payment provider` | Which recorded identifiers tie a local payout effect to its provider operation, payment and attempt across the merged vectors? | `OPEN` |

## Gap 3 — reconciliation status

- **Matrix fact:** `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/7`.
- **Existing owners:** `payment provider`, `Astra`.
- **Existing blockers:** `reconciliation tolerance and repair policy` (`#/facts/7/undetermined/0`, `Astra`) and `external cash reconciliation status` (`#/facts/7/undetermined/1`, `payment provider`).
- **Status:** `read_status: "NOT_BOUND"`, `repair: "NONE"`.

Indexed companions that already carry the underlying observations:

| Family | Anchor | Artifact reference |
|---|---|---|
| `settlement_credit_boundary` | `result_ref` | `reference/credit_advance_f04/fixtures/settlement_credit_boundary_vectors_v1.json#/scenarios/5/steps/15/result` |
| `capital_operation_replay` | `observation` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/0/restore_checks` |
| `capital_reconcile_freshness` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json#/scenarios/0/history/5/result` |
| `capital_offsetting_claim_gaps` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_offsetting_claim_gaps_vectors_v1.json#/cases/0/expected_result` |
| `capital_refund_after_paid_payout` | `observation` | `reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json#/cases/0/handoff` |
| `capital_shared_exposure_reconcile_completeness` | `observation` | `reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/1/expected_result/ok/variance` |
| `capital_refund_after_resale_exposure` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_refund_after_resale_exposure_vectors_v1.json#/cases/0/expected_result` |
| `capital_default_repayment_order` | `result_ref` | `reference/credit_advance_f04/fixtures/capital_default_repayment_order_vectors_v1.json#/scenarios/1/history/5/result` |

Supporting observer fixture: `reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/expected` (`sha256 f2db31f337bc44d5931e97f0e5c57d529e8f1f444339366b50178c304df38b76`).

**Fields and relations a published read would have to expose (observed names, not a proposal):** the variance relation `variance = sum(settlement obligations[].outstanding) − frozen credit open_face` with the fixture's recorded sign convention; `variance`, `sign` (`ZERO`, `POSITIVE` or `NEGATIVE`), `tolerance`, `within_tolerance`, `observable.settlement_outstanding`, `observable.credit_open_face`, `restore_checks` and `handoff.manual_reconciliation_required`. No numeric tolerance is recorded here.

**Owner questions:**

| Question | Owner | Question | Status |
|---|---|---|---|
| `reconciliation_status/Q1` | `payment provider` | Which merged observation establishes external cash reconciliation status, and which recorded field carries that status? | `OPEN` |
| `reconciliation_status/Q2` | `Astra` | Which existing policy source governs the tolerance and repair posture used by `within_tolerance` and `handoff.manual_reconciliation_required`? | `OPEN` |
| `reconciliation_status/Q3` | `Astra` | Which merged record carries the variance relation between `settlement obligations[].outstanding` and the frozen credit `open_face` that a published read would expose? | `OPEN` |

## Owner register

| Owner | Gaps | Existing blockers | Matrix rows |
|---|---|---|---|
| `Astra` | `shared_exposure_group_membership_and_sum`, `reconciliation_status` | `real pool membership and group sum limit`, `reconciliation tolerance and repair policy` | `#/facts/5/undetermined/0`, `#/facts/7/undetermined/0` |
| `payment provider` | `payout_effect`, `reconciliation_status` | `payout completion and cash movement`, `external cash reconciliation status` | `#/facts/6/undetermined/0`, `#/facts/7/undetermined/1` |

Owners are derived from the matrix evidence cells; every listed owner row is the matrix's existing `UNDETERMINED` row for that blocker.

## Option impact inventory (per decision axis; option unset)

The acceptance forbids recording an option, so the inventory is per decision axis with `candidate: null` and `value: null`. Each row lists the existing merged records or reads that would be touched if an owner later chose an option.

| Gap | Axis | Candidate | Value | Existing read scope | Would touch |
|---|---|---|---|---|---|
| `shared_exposure_group_membership_and_sum` | `membership_source` | unset | unset | `get_credit_advance`, `get_credit_claim` | matrix fact 5 cell 0; `shared_exposure_v1.json#/scenarios/0/credit_views/0/claim_id`; omitted-members claim advances; `get_credit_claim` schema |
| `shared_exposure_group_membership_and_sum` | `sum_scope` | unset | unset | `get_credit_advance`, `get_credit_claim`, `get_settlement` | matrix fact 5 cell 5; group-sum `observable`; `get_credit_advance` schema |
| `shared_exposure_group_membership_and_sum` | `visibility_and_grant` | unset | unset | all three merged reads | matrix fact 5 owner row; three id-only request schemas |
| `payout_effect` | `provider_evidence_source` | unset | unset | `get_settlement` | matrix fact 6 cells 1 and 7; `STATUS`/`FUNDS` observation receipts; final effect checkpoint |
| `payout_effect` | `visibility_and_grant` | unset | unset | all three merged reads | matrix fact 6 owner row; three id-only request schemas |
| `reconciliation_status` | `variance_source` | unset | unset | `get_settlement`, `get_credit_advance` | matrix fact 7 cells 0 and 5; variance obligations and frozen credit face; reconcile `observable` |
| `reconciliation_status` | `tolerance_policy` | unset | unset | `get_settlement`, `get_credit_advance` | matrix fact 7 owner row; settlement-variance `tolerance`; reconcile variance `tolerance` |
| `reconciliation_status` | `repair_and_handoff` | unset | unset | `get_settlement` | matrix fact 7 owner row; `handoff.manual_reconciliation_required`; `restore_checks` |
| `reconciliation_status` | `visibility_and_grant` | unset | unset | all three merged reads | matrix fact 7 owner row; three id-only request schemas |

## Published read scope (unchanged)

Only the three merged point reads are repeated. All are `POST /x-kix-contract-only/local-call` under `read-model-reference-1` with `grants: "none"` and `semantic_status: "HOLD_SEMANTIC"`.

| Read | Request subject | Request schema |
|---|---|---|
| `get_settlement` | `body.settlement_id` | `#/components/schemas/get_settlement` (only `settlement_id`) |
| `get_credit_advance` | `body.advance_id` | `#/components/schemas/get_credit_advance` (only `advance_id`) |
| `get_credit_claim` | `body.claim_id` | `#/components/schemas/get_credit_claim` (only `claim_id`) |

None is group-keyed, and none returns a group sum, payout-effect state or reconciliation status.

## Verification

The stdlib checker re-derives the three gaps from the pinned matrix, recomputes all 11 pin digests, resolves every citation, and refuses a recorded option, numeric value, invented owner, promoted read status, `NOT_BOUND` binding/route/fallback/command or stale pin. It runs plain and with `--self-test` (22 detached negative controls).

```sh
python3 scripts/check_capital_read_gap_decision_evidence.py
python3 scripts/check_capital_read_gap_decision_evidence.py --self-test
python3 scripts/check_docs_index.py
python3 scripts/check_docs_index.py --self-test
python3 scripts/check_ci_checker_wiring.py
python3 scripts/check_ci_checker_wiring.py --self-test
python3 scripts/check_capital_fact_binding_matrix.py
python3 scripts/check_capital_fact_binding_matrix.py --self-test
python3 scripts/check_capital_adverse_outcome_index.py
python3 scripts/check_capital_adverse_outcome_index.py --self-test
```

## Non-claims

- This pack is non-normative decision evidence only; no decision, owner answer or policy value is recorded.
- No published read, route, command, grant, binding, fallback or contract is added, changed or promoted; all three gaps remain `NOT_BOUND` with `repair: "NONE"`.
- No numeric limit, tolerance, netting rule, waterfall, priority or visibility value is selected or implied.
- External `kix-capital` acceptance remains `UNVERIFIED`; no consumer was invoked.
- Product limits remain `UNDETERMINED`—`Astra`; legal responsibility `UNDETERMINED`—`User/legal`.
- Source-informed Class B synthetic evidence is not clean-room verification or A2 non-author review.
- Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.
- No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.
- Local checks do not establish exact-head hosted KTX/KIX CI, independent review or production readiness.
- The existing owner and blocker are cited; no owner is invented and no repair is performed.
