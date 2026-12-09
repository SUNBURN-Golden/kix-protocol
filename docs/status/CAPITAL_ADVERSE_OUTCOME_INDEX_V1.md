# Capital adverse-outcome consumer index — non-normative navigation

**Consumer:** `kix-capital` · **Record date:** `2026-12-09` · **Schema:** `kix-capital-adverse-outcome-index/1` · **Kind:** `NON_NORMATIVE_ADVERSE_OUTCOME_INDEX` · **Normative:** no

This Markdown file mirrors `docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json`. The JSON record and this mirror are non-normative navigation over evidence that is already merged. They add no read, route, command, fixture or policy value and change no existing record's status.

## Basis

- Observed `origin/main` and base commit: `a427d3013fb1c716b4076352eeb34d7ef9659c11`.
- Task: `plan-capital-adverse-outcome-consumer-index`.
- Dependencies: `plan-plan-capital-companion-evidence-index`, `plan-capital-refusal-vectors`, `plan-plan-capital-fact-binding-matrix`.
- Source pins: 27 files, each pinned by raw-byte `sha256` and Git blob id. Every pin is recomputed by the checker.

## Summary

| Measure | Count |
|---|---:|
| Families | 8 |
| Outcomes | 95 |
| Refusal outcomes | 87 |
| Reconcile-gap outcomes | 8 |
| Distinct refusal codes | 20 |
| `NOT_BOUND` outcomes | 95 |
| `BOUND` outcomes | 0 |

Every enumerated outcome is `NOT_BOUND`. No published point read returns a refusal code or a reconcile gap, and no published Capital recovery route exists. `get_operation_recovery` is a Commerce resale read, not a Capital credit recovery and not a substitute. The existing owner and blocker are cited and `repair` remains `NONE`.

## Outcome contract

- **`outcome_kind`**: `REFUSAL` (an error envelope with `type` and `code`) or `RECONCILE_GAP` (a variance observation with `within_tolerance: false` and a non-zero `variance`; no caller error code).
- **`predicate`**: the first-result/no-mutation predicate the existing replay test establishes.

| Predicate | Meaning |
|---|---|
| `INPUT_UNCHANGED` | The family replay asserts that the literal observer arguments and keywords are unchanged after the capital_refusal rejection. |
| `NO_MUTATION` | The family replay asserts that the public settlement, credit and claim snapshot preceding the refusal is unchanged by the refused operation. |
| `OBSERVATION_ONLY` | The family replay asserts that the variance observation is read-only: mutates_state is false and authorizes_exposure is false. |

- **`recovery`**: `NOT_BOUND` records the existing owner, blocker, `repair: "NONE"` and reason. A `NOT_BOUND` outcome may not carry a read, route, binding, binding reference, fallback, replacement, substitute or command.

Same-key accepted replays in the operation-replay, terminal-capacity, pre-draw-terminal and refund-identity packs retain the first receipt with `duplicate: true` and `applied: null`. Those success rows are not adverse outcomes and are not enumerated.

## Refusal code set

The checker derives this exact set from the pinned fixtures. Codes are listed once regardless of the number of refusals that carry them.

| Error code | Families | Refusal outcomes |
|---|---|---:|
| `ACCEPTANCE_BINDING_CONFLICT` | `capital_refund_identity` | 1 |
| `ADVANCE_EXCEEDS_OPEN_FACE` | `capital_terminal_capacity` | 4 |
| `DEFAULT_REQUIRES_EXPOSURE` | `capital_terminal_capacity` | 1 |
| `DUPLICATE_DRAW` | `capital_operation_replay` | 1 |
| `IDEMPOTENCY_CONFLICT` | `capital_operation_replay`, `capital_refund_identity` | 4 |
| `ILLEGAL_TRANSITION` | `capital_predraw_terminal` | 1 |
| `LIMIT_INVALID` | `capital_refusal` | 7 |
| `LIMIT_REQUIRED` | `capital_refusal` | 1 |
| `OUTSTANDING_REMAINS` | `capital_terminal_capacity` | 2 |
| `REFUND_ACCEPTANCE_EXCEEDS_OBLIGATION` | `capital_refund_identity` | 1 |
| `REFUND_BINDING_CONFLICT` | `capital_refund_identity` | 1 |
| `REPAYMENT_EXCEEDS_OUTSTANDING` | `capital_operation_replay` | 2 |
| `REPAYMENT_ORDER` | `capital_operation_replay` | 4 |
| `REPAY_BINDING_CONFLICT` | `capital_operation_replay` | 1 |
| `TERMINAL_IMMUTABLE` | `capital_predraw_terminal`, `capital_terminal_capacity` | 13 |
| `TOLERANCE_INVALID` | `capital_refusal` | 7 |
| `TOLERANCE_REQUIRED` | `capital_refusal` | 1 |
| `VIEW_BINDING_CONFLICT` | `capital_refusal` | 7 |
| `VIEW_INVALID` | `capital_refusal` | 25 |
| `VIEW_NOT_FROZEN` | `capital_refusal` | 3 |

## Family navigation

| Family | Shape | Refusals | Gaps | Predicate | Existing owner / blocker |
|---|---|---:|---:|---|---|
| `capital_refusal` | `self_contained_refusals` | 51 | 0 | `INPUT_UNCHANGED` | Astra — credit limits, tolerance and revaluation policy; Astra — real pool membership and group sum limit |
| `capital_operation_replay` | `setup_and_history` | 10 | 0 | `NO_MUTATION` | Astra — product exposure limit and netting |
| `capital_terminal_capacity` | `setup_and_history` | 15 | 0 | `NO_MUTATION` | Astra — product exposure limit and netting |
| `capital_predraw_terminal` | `setup_and_history` | 6 | 0 | `NO_MUTATION` | Astra — credit limits, tolerance and revaluation policy |
| `capital_refund_identity` | `setup_and_history` | 5 | 0 | `NO_MUTATION` | Astra — refund netting and priority |
| `capital_reconcile_freshness` | `setup_and_history` | 0 | 5 | `OBSERVATION_ONLY` | Astra — reconciliation tolerance and repair policy |
| `capital_offsetting_claim_gaps` | `self_contained_comparisons` | 0 | 2 | `OBSERVATION_ONLY` | Astra — reconciliation tolerance and repair policy |
| `capital_shared_exposure_reconcile_completeness` | `self_contained_comparisons` | 0 | 1 | `OBSERVATION_ONLY` | Astra — reconciliation tolerance and repair policy |

## Outcome detail

### `capital_refusal`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/2`.
- Replay test: `reference/credit_advance_f04/test_capital_refusal_vectors.py::CapitalRefusalVectorTests.test_rejections_match_and_preserve_inputs`.
- Derivation rule: `REFUSAL_CONTRACT_EXPECTED_ERROR`; predicate: `INPUT_UNCHANGED`.
- Existing owner/blocker: `Astra` / `credit limits, tolerance and revaluation policy` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/3/undetermined/0`).

| Outcome | Scenario / case | Step / section | Error | Code | Result reference |
|---|---|---|---|---|---|
| `capital_refusal/V01_tolerance_omitted` | V01_tolerance_omitted | — / — | `VarianceObservationError` | `TOLERANCE_REQUIRED` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/0/expected_error` |
| `capital_refusal/V02_tolerance_true` | V02_tolerance_true | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/1/expected_error` |
| `capital_refusal/V03_tolerance_false` | V03_tolerance_false | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/2/expected_error` |
| `capital_refusal/V04_tolerance_negative` | V04_tolerance_negative | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/3/expected_error` |
| `capital_refusal/V05_tolerance_integer_float` | V05_tolerance_integer_float | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/4/expected_error` |
| `capital_refusal/V06_tolerance_fraction` | V06_tolerance_fraction | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/5/expected_error` |
| `capital_refusal/V07_tolerance_string` | V07_tolerance_string | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/6/expected_error` |
| `capital_refusal/V08_tolerance_null` | V08_tolerance_null | — / — | `VarianceObservationError` | `TOLERANCE_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/7/expected_error` |
| `capital_refusal/V09_claim_mismatch` | V09_claim_mismatch | — / — | `VarianceObservationError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/8/expected_error` |
| `capital_refusal/V10_trade_mismatch` | V10_trade_mismatch | — / — | `VarianceObservationError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/9/expected_error` |
| `capital_refusal/V11_currency_mismatch` | V11_currency_mismatch | — / — | `VarianceObservationError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/10/expected_error` |
| `capital_refusal/V12_unfrozen` | V12_unfrozen | — / — | `VarianceObservationError` | `VIEW_NOT_FROZEN` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/11/expected_error` |
| `capital_refusal/V13_missing_obligations` | V13_missing_obligations | — / — | `VarianceObservationError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/12/expected_error` |
| `capital_refusal/V14_settlement_provenance` | V14_settlement_provenance | — / — | `VarianceObservationError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/13/expected_error` |
| `capital_refusal/V15_cash_float` | V15_cash_float | — / — | `VarianceObservationError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/14/expected_error` |
| `capital_refusal/V16_outstanding_bool` | V16_outstanding_bool | — / — | `VarianceObservationError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/15/expected_error` |
| `capital_refusal/V17_credit_provenance` | V17_credit_provenance | — / — | `VarianceObservationError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/16/expected_error` |
| `capital_refusal/V18_negative_face` | V18_negative_face | — / — | `VarianceObservationError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/17/expected_error` |
| `capital_refusal/E01_limit_omitted` | E01_limit_omitted | — / — | `SharedExposureError` | `LIMIT_REQUIRED` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/18/expected_error` |
| `capital_refusal/E02_limit_true` | E02_limit_true | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/19/expected_error` |
| `capital_refusal/E03_limit_false` | E03_limit_false | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/20/expected_error` |
| `capital_refusal/E04_limit_negative` | E04_limit_negative | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/21/expected_error` |
| `capital_refusal/E05_limit_integer_float` | E05_limit_integer_float | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/22/expected_error` |
| `capital_refusal/E06_limit_fraction` | E06_limit_fraction | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/23/expected_error` |
| `capital_refusal/E07_limit_string` | E07_limit_string | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/24/expected_error` |
| `capital_refusal/E08_limit_null` | E08_limit_null | — / — | `SharedExposureError` | `LIMIT_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/25/expected_error` |
| `capital_refusal/E09_reserved_conflict` | E09_reserved_conflict | — / — | `SharedExposureError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/26/expected_error` |
| `capital_refusal/E10_trade_conflict` | E10_trade_conflict | — / — | `SharedExposureError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/27/expected_error` |
| `capital_refusal/E11_face_conflict` | E11_face_conflict | — / — | `SharedExposureError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/28/expected_error` |
| `capital_refusal/E12_currency_conflict` | E12_currency_conflict | — / — | `SharedExposureError` | `VIEW_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/29/expected_error` |
| `capital_refusal/E13_unfrozen` | E13_unfrozen | — / — | `SharedExposureError` | `VIEW_NOT_FROZEN` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/30/expected_error` |
| `capital_refusal/E14_pre_draw` | E14_pre_draw | — / — | `SharedExposureError` | `VIEW_NOT_FROZEN` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/31/expected_error` |
| `capital_refusal/E15_missing_outstanding` | E15_missing_outstanding | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/32/expected_error` |
| `capital_refusal/E16_provenance` | E16_provenance | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/33/expected_error` |
| `capital_refusal/E17_ledger` | E17_ledger | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/34/expected_error` |
| `capital_refusal/E18_outstanding_bool` | E18_outstanding_bool | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/35/expected_error` |
| `capital_refusal/E19_negative_drawn` | E19_negative_drawn | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/36/expected_error` |
| `capital_refusal/E20_repaid_float` | E20_repaid_float | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/37/expected_error` |
| `capital_refusal/E21_face_overflow` | E21_face_overflow | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/38/expected_error` |
| `capital_refusal/E22_exposure_arithmetic` | E22_exposure_arithmetic | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/39/expected_error` |
| `capital_refusal/E23_capacity_arithmetic` | E23_capacity_arithmetic | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/40/expected_error` |
| `capital_refusal/E24_phase` | E24_phase | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/41/expected_error` |
| `capital_refusal/E25_advance_label` | E25_advance_label | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/42/expected_error` |
| `capital_refusal/E26_duplicate_advance` | E26_duplicate_advance | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/43/expected_error` |
| `capital_refusal/E27_empty_views` | E27_empty_views | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/44/expected_error` |
| `capital_refusal/E28_group_empty` | E28_group_empty | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/45/expected_error` |
| `capital_refusal/E29_group_space` | E29_group_space | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/46/expected_error` |
| `capital_refusal/E30_group_integer` | E30_group_integer | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/47/expected_error` |
| `capital_refusal/E31_group_bool` | E31_group_bool | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/48/expected_error` |
| `capital_refusal/E32_group_null` | E32_group_null | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/49/expected_error` |
| `capital_refusal/E33_non_list` | E33_non_list | — / — | `SharedExposureError` | `VIEW_INVALID` | `reference/credit_advance_f04/fixtures/capital_refusal_vectors_v1.json#/cases/50/expected_error` |

### `capital_operation_replay`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/3`.
- Replay test: `reference/credit_advance_f04/test_capital_operation_replay_vectors.py::CapitalOperationReplayVectorTests.test_complete_history_vectors`.
- Derivation rule: `REFUSAL_RESULT_ERROR_ENVELOPE`; predicate: `NO_MUTATION`.
- Existing owner/blocker: `Astra` / `product exposure limit and netting` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/4/undetermined/0`).

| Outcome | Scenario / case | Step / section | Error | Code | Result reference |
|---|---|---|---|---|---|
| `capital_operation_replay/R1_note_identity_and_historical_receipts/steps/draw-key-conflict` | R1_note_identity_and_historical_receipts | draw-key-conflict / steps | `CreditError` | `IDEMPOTENCY_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/0/history/2/result` |
| `capital_operation_replay/R1_note_identity_and_historical_receipts/steps/different-draw` | R1_note_identity_and_historical_receipts | different-draw / steps | `CreditError` | `DUPLICATE_DRAW` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/0/history/3/result` |
| `capital_operation_replay/R1_note_identity_and_historical_receipts/steps/repay-binding-conflict` | R1_note_identity_and_historical_receipts | repay-binding-conflict / steps | `CreditError` | `REPAY_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/0/history/7/result` |
| `capital_operation_replay/R1_note_identity_and_historical_receipts/steps/repay-key-conflict` | R1_note_identity_and_historical_receipts | repay-key-conflict / steps | `CreditError` | `IDEMPOTENCY_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/0/history/8/result` |
| `capital_operation_replay/R2_repayment_sequence_refusals/steps/skip` | R2_repayment_sequence_refusals | skip / steps | `CreditError` | `REPAYMENT_ORDER` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/1/history/0/result` |
| `capital_operation_replay/R2_repayment_sequence_refusals/steps/zero-seq` | R2_repayment_sequence_refusals | zero-seq / steps | `CreditError` | `REPAYMENT_ORDER` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/1/history/1/result` |
| `capital_operation_replay/R2_repayment_sequence_refusals/steps/bool-seq` | R2_repayment_sequence_refusals | bool-seq / steps | `CreditError` | `REPAYMENT_ORDER` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/1/history/2/result` |
| `capital_operation_replay/R2_repayment_sequence_refusals/steps/reused-seq` | R2_repayment_sequence_refusals | reused-seq / steps | `CreditError` | `REPAYMENT_ORDER` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/1/history/4/result` |
| `capital_operation_replay/R2_repayment_sequence_refusals/steps/too-much` | R2_repayment_sequence_refusals | too-much / steps | `CreditError` | `REPAYMENT_EXCEEDS_OUTSTANDING` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/1/history/5/result` |
| `capital_operation_replay/R2_repayment_sequence_refusals/steps/after-completion` | R2_repayment_sequence_refusals | after-completion / steps | `CreditError` | `REPAYMENT_EXCEEDS_OUTSTANDING` | `reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/1/history/7/result` |

### `capital_terminal_capacity`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/4`.
- Replay test: `reference/credit_advance_f04/test_capital_terminal_capacity_vectors.py::CapitalTerminalCapacityVectorTests.test_complete_history_vectors`.
- Derivation rule: `REFUSAL_RESULT_ERROR_ENVELOPE`; predicate: `NO_MUTATION`.
- Existing owner/blocker: `Astra` / `product exposure limit and netting` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/4/undetermined/0`).

| Outcome | Scenario / case | Step / section | Error | Code | Result reference |
|---|---|---|---|---|---|
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/draw-c-blocked` | T1_repay_close_capacity_reuse | draw-c-blocked / steps | `CreditError` | `ADVANCE_EXCEEDS_OPEN_FACE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/0/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/close-early` | T1_repay_close_capacity_reuse | close-early / steps | `CreditError` | `OUTSTANDING_REMAINS` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/2/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/draw-c-still-blocked` | T1_repay_close_capacity_reuse | draw-c-still-blocked / steps | `CreditError` | `ADVANCE_EXCEEDS_OPEN_FACE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/4/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/default-zero` | T1_repay_close_capacity_reuse | default-zero / steps | `CreditError` | `DEFAULT_REQUIRES_EXPOSURE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/5/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/close-early-replay` | T1_repay_close_capacity_reuse | close-early-replay / steps | `CreditError` | `OUTSTANDING_REMAINS` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/6/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/draw-c-rejected-replay` | T1_repay_close_capacity_reuse | draw-c-rejected-replay / steps | `CreditError` | `ADVANCE_EXCEEDS_OPEN_FACE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/8/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/close-terminal` | T1_repay_close_capacity_reuse | close-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/10/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/repay-terminal` | T1_repay_close_capacity_reuse | repay-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/11/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/draw-terminal` | T1_repay_close_capacity_reuse | draw-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/12/result` |
| `capital_terminal_capacity/T1_repay_close_capacity_reuse/steps/default-terminal` | T1_repay_close_capacity_reuse | default-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/0/history/13/result` |
| `capital_terminal_capacity/T2_default_retains_capacity/steps/draw-c-blocked` | T2_default_retains_capacity | draw-c-blocked / steps | `CreditError` | `ADVANCE_EXCEEDS_OPEN_FACE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/2/result` |
| `capital_terminal_capacity/T2_default_retains_capacity/steps/close-terminal` | T2_default_retains_capacity | close-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/3/result` |
| `capital_terminal_capacity/T2_default_retains_capacity/steps/repay-terminal` | T2_default_retains_capacity | repay-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/4/result` |
| `capital_terminal_capacity/T2_default_retains_capacity/steps/draw-terminal` | T2_default_retains_capacity | draw-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/5/result` |
| `capital_terminal_capacity/T2_default_retains_capacity/steps/default-terminal` | T2_default_retains_capacity | default-terminal / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/6/result` |

### `capital_predraw_terminal`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/9`.
- Replay test: `reference/credit_advance_f04/test_capital_predraw_terminal_vectors.py::CapitalPredrawTerminalVectorTests.test_complete_history_vectors`.
- Derivation rule: `REFUSAL_RESULT_ERROR_ENVELOPE`; predicate: `NO_MUTATION`.
- Existing owner/blocker: `Astra` / `credit limits, tolerance and revaluation policy` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/3/undetermined/0`).

| Outcome | Scenario / case | Step / section | Error | Code | Result reference |
|---|---|---|---|---|---|
| `capital_predraw_terminal/P1_reject_cancel_before_draw/steps/approve-a-late` | P1_reject_cancel_before_draw | approve-a-late / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json#/scenarios/0/history/1/result` |
| `capital_predraw_terminal/P1_reject_cancel_before_draw/steps/draw-a-late` | P1_reject_cancel_before_draw | draw-a-late / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json#/scenarios/0/history/2/result` |
| `capital_predraw_terminal/P1_reject_cancel_before_draw/steps/approve-b-late` | P1_reject_cancel_before_draw | approve-b-late / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json#/scenarios/0/history/5/result` |
| `capital_predraw_terminal/P1_reject_cancel_before_draw/steps/draw-b-late` | P1_reject_cancel_before_draw | draw-b-late / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json#/scenarios/0/history/6/result` |
| `capital_predraw_terminal/P1_reject_cancel_before_draw/steps/repeat-draw-b` | P1_reject_cancel_before_draw | repeat-draw-b / steps | `CreditError` | `TERMINAL_IMMUTABLE` | `reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json#/scenarios/0/history/9/result` |
| `capital_predraw_terminal/P1_reject_cancel_before_draw/steps/cancel-c-late` | P1_reject_cancel_before_draw | cancel-c-late / steps | `CreditError` | `ILLEGAL_TRANSITION` | `reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json#/scenarios/0/history/12/result` |

### `capital_refund_identity`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/7`.
- Replay test: `reference/credit_advance_f04/test_capital_refund_identity_vectors.py::CapitalRefundIdentityVectorTests.test_complete_history_vectors`.
- Derivation rule: `REFUSAL_RESULT_ERROR_ENVELOPE`; predicate: `NO_MUTATION`.
- Existing owner/blocker: `Astra` / `refund netting and priority` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/1/undetermined/1`).

| Outcome | Scenario / case | Step / section | Error | Code | Result reference |
|---|---|---|---|---|---|
| `capital_refund_identity/I1_refund_acceptance_identity/steps/refund-conflict` | I1_refund_acceptance_identity | refund-conflict / steps | `SettlementError` | `REFUND_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refund_identity_vectors_v1.json#/scenarios/0/history/4/result` |
| `capital_refund_identity/I1_refund_acceptance_identity/steps/acceptance-conflict` | I1_refund_acceptance_identity | acceptance-conflict / steps | `SettlementError` | `ACCEPTANCE_BINDING_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refund_identity_vectors_v1.json#/scenarios/0/history/5/result` |
| `capital_refund_identity/I1_refund_acceptance_identity/steps/refund-key-conflict` | I1_refund_acceptance_identity | refund-key-conflict / steps | `SettlementError` | `IDEMPOTENCY_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refund_identity_vectors_v1.json#/scenarios/0/history/6/result` |
| `capital_refund_identity/I1_refund_acceptance_identity/steps/acceptance-key-conflict` | I1_refund_acceptance_identity | acceptance-key-conflict / steps | `SettlementError` | `IDEMPOTENCY_CONFLICT` | `reference/credit_advance_f04/fixtures/capital_refund_identity_vectors_v1.json#/scenarios/0/history/7/result` |
| `capital_refund_identity/I1_refund_acceptance_identity/steps/above-ceiling` | I1_refund_acceptance_identity | above-ceiling / steps | `SettlementError` | `REFUND_ACCEPTANCE_EXCEEDS_OBLIGATION` | `reference/credit_advance_f04/fixtures/capital_refund_identity_vectors_v1.json#/scenarios/0/history/8/result` |

### `capital_reconcile_freshness`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/8`.
- Replay test: `reference/credit_advance_f04/test_capital_reconcile_freshness_vectors.py::CapitalReconcileFreshnessVectorTests.test_complete_history_vectors`.
- Derivation rule: `RECONCILE_GAP_WITHIN_TOLERANCE_FALSE`; predicate: `OBSERVATION_ONLY`.
- Existing owner/blocker: `Astra` / `reconciliation tolerance and repair policy` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/7/undetermined/0`).

| Outcome | Scenario / case | Step | Variance | Tolerance | Result reference |
|---|---|---|---:|---:|---|
| `capital_reconcile_freshness/observations/2:/scenarios/0/history/2/snapshot/variance` | F1_historical_reconcile_current_gap | refund-full | -100000 | 0 | `reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json#/scenarios/0/history/2/snapshot/variance` |
| `capital_reconcile_freshness/observations/3:/scenarios/0/history/3/snapshot/variance` | F1_historical_reconcile_current_gap | settlement-replay | -100000 | 0 | `reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json#/scenarios/0/history/3/snapshot/variance` |
| `capital_reconcile_freshness/observations/4:/scenarios/0/history/4/snapshot/variance` | F1_historical_reconcile_current_gap | credit-replay | -100000 | 0 | `reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json#/scenarios/0/history/4/snapshot/variance` |
| `capital_reconcile_freshness/observations/5:/scenarios/0/history/5/snapshot/variance` | F1_historical_reconcile_current_gap | settlement-fresh | -100000 | 0 | `reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json#/scenarios/0/history/5/snapshot/variance` |
| `capital_reconcile_freshness/observations/6:/scenarios/0/history/6/snapshot/variance` | F1_historical_reconcile_current_gap | credit-fresh | -100000 | 0 | `reference/credit_advance_f04/fixtures/capital_reconcile_freshness_vectors_v1.json#/scenarios/0/history/6/snapshot/variance` |

Companion observations that resolve to the same nested variance object as an entries reference are enumerated once at the first recorded companion reference; the checker derives that de-duplication.

### `capital_offsetting_claim_gaps`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/14`.
- Replay test: `reference/credit_advance_f04/test_capital_offsetting_claim_gaps.py::CapitalOffsettingClaimGapsTests.test_claim_pair`.
- Derivation rule: `RECONCILE_GAP_WITHIN_TOLERANCE_FALSE`; predicate: `OBSERVATION_ONLY`.
- Existing owner/blocker: `Astra` / `reconciliation tolerance and repair policy` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/7/undetermined/0`).

| Outcome | Scenario / case | Step | Variance | Tolerance | Result reference |
|---|---|---|---:|---:|---|
| `capital_offsetting_claim_gaps/entries/0:/cases/0/expected_result/ok` | v4_claim_gap | — | 40000 | 0 | `reference/credit_advance_f04/fixtures/capital_offsetting_claim_gaps_vectors_v1.json#/cases/0/expected_result/ok` |
| `capital_offsetting_claim_gaps/entries/1:/cases/1/expected_result/ok` | v6_claim_gap | — | -40000 | 39999 | `reference/credit_advance_f04/fixtures/capital_offsetting_claim_gaps_vectors_v1.json#/cases/1/expected_result/ok` |

Companion observations that resolve to the same nested variance object as an entries reference are enumerated once at the first recorded companion reference; the checker derives that de-duplication.

### `capital_shared_exposure_reconcile_completeness`

- Companion pack: `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json#/packs/53`.
- Replay test: `reference/credit_advance_f04/test_capital_shared_exposure_reconcile_completeness.py::CapitalSharedExposureReconcileCompletenessTests.test_complete_replay`.
- Derivation rule: `RECONCILE_GAP_WITHIN_TOLERANCE_FALSE`; predicate: `OBSERVATION_ONLY`.
- Existing owner/blocker: `Astra` / `reconciliation tolerance and repair policy` (`docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/7/undetermined/0`).

| Outcome | Scenario / case | Step | Variance | Tolerance | Result reference |
|---|---|---|---:|---:|---|
| `capital_shared_exposure_reconcile_completeness/entries/1:/cases/1/expected_result/ok/variance` | stale_matched_receipt_gap | — | -100000 | 0 | `reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/1/expected_result/ok/variance` |

Companion observations that resolve to the same nested variance object as an entries reference are enumerated once at the first recorded companion reference; the checker derives that de-duplication.

## Recovery route universe

| Route | Binding | Profile | Method | Path | Grants | Retry granted | Capital substitute |
|---|---|---|---|---|---|---|---|
| `get_settlement` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/7` | `read-model-reference-1` | `POST` | `/x-kix-contract-only/local-call` | `none` | — | no |
| `get_credit_advance` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/8` | `read-model-reference-1` | `POST` | `/x-kix-contract-only/local-call` | `none` | — | no |
| `get_credit_claim` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/9` | `read-model-reference-1` | `POST` | `/x-kix-contract-only/local-call` | `none` | — | no |
| `get_operation_recovery` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15` | `commerce-resale-read-transport-1` | `POST` | `/x-kix-contract-only/read/get_operation_recovery` | `local fixture resale reads only` | False | no |

The three point reads expose Capital **state**, not these **outcomes**. `get_operation_recovery` is a Commerce resale read with `retry_granted: false` for `ACCEPTED`, `CUT_AVAILABLE` and `UNKNOWN`. None of these routes is a Capital recovery substitute.

## Owner register

| Owner row (fact-binding matrix) | Owner | Blocker |
|---|---|---|
| `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/3/undetermined/0` | Astra | credit limits, tolerance and revaluation policy |
| `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/5/undetermined/0` | Astra | real pool membership and group sum limit |
| `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/4/undetermined/0` | Astra | product exposure limit and netting |
| `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/1/undetermined/1` | Astra | refund netting and priority |
| `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json#/facts/7/undetermined/0` | Astra | reconciliation tolerance and repair policy |

## Verification

- `python3 -B scripts/check_capital_adverse_outcome_index.py` recomputes every pin, re-derives the exact outcome set and refusal-code set, and rejects missing, duplicate or crossed pointers, a refusal mapped to a success or a write command, a `NOT_BOUND` recovery carrying a binding or fallback, and any invented read or route.
- `python3 -B scripts/check_capital_adverse_outcome_index.py --self-test` runs a detached negative control per rejection class and re-validates the original record and pinned inputs.
- Both invocations are wired into the `Stdlib offline document checks` step of `.github/workflows/protocol.yml`.

## Non-claims

- Non-normative discovery only; no protocol interface, client or execution authority.
- Source-informed Class B synthetic evidence is not clean-room verification or A2 non-author review.
- External kix-capital acceptance remains UNVERIFIED; no consumer was invoked.
- Product limits remain UNDETERMINED—Astra; legal responsibility UNDETERMINED—User/legal.
- Every enumerated outcome is NOT_BOUND with repair=NONE; the existing owner and blocker are cited and no substitute is claimed.
- The only published recovery route, get_operation_recovery, is a Commerce resale read, not a Capital credit recovery and not a substitute.
- No read, route, command, fixture or policy value is added and no existing record status changes.
- Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.
- No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.
- Local checks do not establish exact-head hosted KTX/KIX CI, independent review or production readiness.

The validation record is `validation/2026-12-09-plan-capital-adverse-outcome-consumer-index/README.md`.

