# Capital consumer fact binding matrix V1 (non-normative)

**Record:** [`CAPITAL_FACT_BINDING_MATRIX_V1.json`](CAPITAL_FACT_BINDING_MATRIX_V1.json) ·
**Consumer:** `kix-capital` · **Date:** 2026-12-08 · **Evidence class:** B

This is a non-normative, machine-readable navigation record for integration
step 3. It keys the eight consumer facts to the 59 indexed Capital companion
families and to the three published point reads under
`read-model-reference-1`. It is **not** a review, an acceptance, a grade, a
semantic qualification or an authority to expose, mutate or execute anything.

## Read bindings

All three reads are published on `POST /x-kix-contract-only/local-call` under
the `read-model-reference-1` manifest with `grants: "none"` and
`semanticConsumerStatus: "HOLD_SEMANTIC"`.

| Read | Request subject | Request schema | Response envelope |
|---|---|---|---|
| `get_settlement` | `body.settlement_id` | `#/components/schemas/get_settlement` | `#/x-kix-read-response-observed` |
| `get_credit_advance` | `body.advance_id` | `#/components/schemas/get_credit_advance` | `#/x-kix-read-response-observed` |
| `get_credit_claim` | `body.claim_id` | `#/components/schemas/get_credit_claim` | `#/x-kix-read-response-observed` |

`read_status: "BOUND"` in the record means only that the named published point
read structurally returns the field carrying the fact. It is not a semantic
observation mapping, consumer acceptance or production readiness. The record
qualification therefore keeps `observationMapping: "NOT_BOUND"` and
`refundComponent: "NOT_BOUND"` with `repair: "NONE"`.

`get_settlement` nests the settlement claim, which structurally carries
`refund_face`, `refund_outstanding`, `refund_accepted` and
`refund_bearer_policy`. The refund obligation and mock refund acceptance facts
are therefore structurally retrievable inside that read. The companion index's
`refundComponent: "NOT_BOUND"` remains: there is no separately published refund
component or refund read.

## Facts

| Fact | Cells | Bound | Not bound | Observing read | Why no bound read |
|---|---|---|---|---|---|
| `settlement_obligation` | 26 | 26 | 0 | `get_settlement` | — |
| `refund_obligation` | 16 | 16 | 0 | `get_settlement` (nested claim) | — |
| `mock_refund_acceptance` | 10 | 10 | 0 | `get_settlement` (nested claim) | — |
| `frozen_claim_face` | 39 | 39 | 0 | `get_credit_claim` | — |
| `reserved_outstanding_exposure` | 24 | 24 | 0 | `get_credit_advance` | — |
| `shared_exposure_group_membership_and_sum` | 11 | 0 | 11 | — | No published read exposes membership or group sum; owner Astra. |
| `payout_effect` | 8 | 0 | 8 | — | Payout completion is provider cash; owner payment provider. |
| `reconciliation_status` | 8 | 0 | 8 | — | Reconciliation and tolerance are not published; owner payment provider and Astra. |

Totals: `families=59 facts=8 reads=3 cells=142 not_bound=27`.

## Family coverage

Every indexed companion family maps to at least one fact. A family may appear
in more than one fact; `BOUND, NOT_BOUND` means it supplies both structurally
readable facts and facts with no published observation.

| # | Companion family | Fact(s) | Read status |
|---|---|---|---|
| 1 | `capital_asset_claim_isolation` | frozen_claim_face, settlement_obligation | BOUND |
| 2 | `capital_commerce_refund_checkpoints` | frozen_claim_face, mock_refund_acceptance, refund_obligation | BOUND |
| 3 | `capital_competing_draw_order` | frozen_claim_face, reserved_outstanding_exposure | BOUND |
| 4 | `capital_cross_claim_history` | refund_obligation, reserved_outstanding_exposure, settlement_obligation, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |
| 5 | `capital_cross_group_capture_id` | frozen_claim_face, settlement_obligation | BOUND |
| 6 | `capital_cross_payee_movement` | frozen_claim_face, payout_effect | BOUND, NOT_BOUND |
| 7 | `capital_default_repayment_order` | frozen_claim_face, reconciliation_status, reserved_outstanding_exposure, settlement_obligation, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |
| 8 | `capital_default_sibling_reads` | frozen_claim_face, reserved_outstanding_exposure | BOUND |
| 9 | `capital_discounted_line_refund` | frozen_claim_face, refund_obligation, reserved_outstanding_exposure | BOUND |
| 10 | `capital_distribution_receipt_replay` | frozen_claim_face, payout_effect | BOUND, NOT_BOUND |
| 11 | `capital_draw_refusal_after_restore` | reserved_outstanding_exposure, settlement_obligation | BOUND |
| 12 | `capital_draw_restore_checkpoints` | frozen_claim_face, reserved_outstanding_exposure | BOUND |
| 13 | `capital_equal_gross_claim_binding` | settlement_obligation | BOUND |
| 14 | `capital_equal_member_substitution` | shared_exposure_group_membership_and_sum | NOT_BOUND |
| 15 | `capital_free_paid_claim_boundary` | frozen_claim_face, reserved_outstanding_exposure, settlement_obligation | BOUND |
| 16 | `capital_frozen_face_after_close` | frozen_claim_face, settlement_obligation | BOUND |
| 17 | `capital_fully_held_statement` | frozen_claim_face, settlement_obligation | BOUND |
| 18 | `capital_group_sum_boundary` | shared_exposure_group_membership_and_sum | NOT_BOUND |
| 19 | `capital_later_statement` | frozen_claim_face, settlement_obligation | BOUND |
| 20 | `capital_mixed_checkpoint_views` | frozen_claim_face, reserved_outstanding_exposure | BOUND |
| 21 | `capital_offer_distribution_cut` | frozen_claim_face, settlement_obligation | BOUND |
| 22 | `capital_offsetting_claim_gaps` | reconciliation_status, reserved_outstanding_exposure | BOUND, NOT_BOUND |
| 23 | `capital_omitted_exposure_members` | shared_exposure_group_membership_and_sum | NOT_BOUND |
| 24 | `capital_operation_replay` | reconciliation_status, reserved_outstanding_exposure, settlement_obligation | BOUND, NOT_BOUND |
| 25 | `capital_overlapping_exposure_groups` | shared_exposure_group_membership_and_sum | NOT_BOUND |
| 26 | `capital_overlapping_line_refunds` | frozen_claim_face, refund_obligation | BOUND |
| 27 | `capital_paid_group_claim_source` | frozen_claim_face, settlement_obligation | BOUND |
| 28 | `capital_payee_order_recovery` | payout_effect | NOT_BOUND |
| 29 | `capital_payout_conflict_exposure` | frozen_claim_face, payout_effect | BOUND, NOT_BOUND |
| 30 | `capital_payout_distribution_gate` | frozen_claim_face, payout_effect, settlement_obligation | BOUND, NOT_BOUND |
| 31 | `capital_payout_exposure` | frozen_claim_face, payout_effect | BOUND, NOT_BOUND |
| 32 | `capital_predraw_terminal` | reserved_outstanding_exposure, settlement_obligation | BOUND |
| 33 | `capital_reconcile_freshness` | reconciliation_status | NOT_BOUND |
| 34 | `capital_refund_after_paid_payout` | frozen_claim_face, mock_refund_acceptance, payout_effect, reconciliation_status, refund_obligation | BOUND, NOT_BOUND |
| 35 | `capital_refund_after_resale_exposure` | frozen_claim_face, mock_refund_acceptance, reconciliation_status, refund_obligation, reserved_outstanding_exposure, settlement_obligation, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |
| 36 | `capital_refund_beneficiary_conflict` | frozen_claim_face, mock_refund_acceptance, refund_obligation | BOUND |
| 37 | `capital_refund_by_asset_group` | frozen_claim_face, refund_obligation, settlement_obligation | BOUND |
| 38 | `capital_refund_composition` | frozen_claim_face, refund_obligation | BOUND |
| 39 | `capital_refund_effect_checkpoints` | frozen_claim_face, mock_refund_acceptance | BOUND |
| 40 | `capital_refund_evidence_gate` | frozen_claim_face, refund_obligation, reserved_outstanding_exposure | BOUND |
| 41 | `capital_refund_identity` | mock_refund_acceptance, refund_obligation | BOUND |
| 42 | `capital_refund_leg_order` | refund_obligation, reserved_outstanding_exposure, settlement_obligation | BOUND |
| 43 | `capital_refund_movement_identity` | frozen_claim_face, mock_refund_acceptance | BOUND |
| 44 | `capital_refund_movement_overage` | frozen_claim_face, mock_refund_acceptance | BOUND |
| 45 | `capital_refund_reserved_cash` | frozen_claim_face, mock_refund_acceptance, payout_effect, refund_obligation | BOUND, NOT_BOUND |
| 46 | `capital_refund_versus_repayment` | frozen_claim_face, refund_obligation, reserved_outstanding_exposure | BOUND |
| 47 | `capital_refusal` | settlement_obligation, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |
| 48 | `capital_reobserved_commit_movement` | frozen_claim_face, settlement_obligation | BOUND |
| 49 | `capital_resale_distribution_checkpoints` | settlement_obligation | BOUND |
| 50 | `capital_shared_exposure_reconcile_completeness` | frozen_claim_face, reconciliation_status, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |
| 51 | `capital_sibling_draw_identity` | frozen_claim_face, reserved_outstanding_exposure, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |
| 52 | `capital_sibling_draw_reads` | frozen_claim_face, reserved_outstanding_exposure | BOUND |
| 53 | `capital_split_capture_claim` | reserved_outstanding_exposure, settlement_obligation | BOUND |
| 54 | `capital_split_refund_movements` | mock_refund_acceptance, refund_obligation, reserved_outstanding_exposure | BOUND |
| 55 | `capital_statement_component_identity` | frozen_claim_face, settlement_obligation | BOUND |
| 56 | `capital_statement_movement_scope` | frozen_claim_face, reserved_outstanding_exposure, settlement_obligation | BOUND |
| 57 | `capital_terminal_capacity` | reserved_outstanding_exposure | BOUND |
| 58 | `economics_credit_consumer` | frozen_claim_face, reserved_outstanding_exposure, settlement_obligation | BOUND |
| 59 | `settlement_credit_boundary` | reconciliation_status, refund_obligation, reserved_outstanding_exposure, settlement_obligation, shared_exposure_group_membership_and_sum | BOUND, NOT_BOUND |

## Owner register

Every `NOT_BOUND` / `repair: "NONE"` cell names one existing owner. No owner
is invented and no value is chosen.

| Owner | Undetermined values |
|---|---|
| Astra | product fee, limit and waterfall policy; refund netting and priority; credit limits, tolerance and revaluation; product exposure limit and netting; real pool membership and group sum limit; payout priority and waterfall; reconciliation tolerance and repair policy |
| User/legal | legal debtor responsibility and identity; refund bearer and legal responsibility; legal responsibility for payout and variance |
| payment provider | confirmed cash return status; external provider acceptance; external cash coverage; payout completion and cash movement; external cash reconciliation status |

## Verification

```sh
python3 scripts/check_capital_fact_binding_matrix.py
python3 scripts/check_capital_fact_binding_matrix.py --self-test
```

The checker derives the 59 family ids from the merged companion index,
recomputes every pin, requires every pointer to be an exact companion
reference that resolves and matches its pinned bytes, requires every
`NOT_BOUND` cell to name an existing owner with `repair: "NONE"`, rechecks
the three published read bindings against the transport index, manifest,
profile and contract-only OpenAPI, and rejects a semantic or consumer
qualification claim. `--self-test` mutates in-memory copies only.

## Non-claims

The record reuses the merged companion index non-claims verbatim and adds:

- No read, command, pointer, fixture or policy value is invented.
- Only the three published grants (`none`, `HOLD_SEMANTIC`) are claimed.
- Group sum, payout effect and reconciliation remain `NOT_BOUND`, `repair=NONE`.
- `read_status: "BOUND"` records structural retrievability at a published
  point read; it is not a semantic observation mapping, consumer acceptance or
  qualification. Refund facts are retrievable only inside `get_settlement`'s
  nested claim; the companion `refundComponent` mapping stays `NOT_BOUND`.

External `kix-capital` acceptance remains `UNVERIFIED`. Product limits,
tolerance, netting, waterfall and priority remain `UNDETERMINED` with Astra.
Legal debtor identity and legal responsibility remain `UNDETERMINED` with
User/legal. External cash, provider acceptance and payout completion remain
`UNDETERMINED` with the payment provider. No real funds, real PG/bank/KYC
calls, public endpoints, Sui testnet/mainnet, secrets or production runtime
are involved. Hashes establish byte identity only, not authenticity,
durability, bank exactly-once, chain finality or legal compliance.
