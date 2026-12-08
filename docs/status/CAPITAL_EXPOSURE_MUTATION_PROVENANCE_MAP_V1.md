# Capital exposure-mutation provenance map V1 (non-normative)

**Record:** [`CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json`](CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json) ·
**Companion index:** [`CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`](CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) ·
**Checker:** [`scripts/check_capital_exposure_mutation_provenance.py`](../../scripts/check_capital_exposure_mutation_provenance.py) ·
**Tests:** [`reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`](../../reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py) ·
**Date:** 2026-12-08 · **Evidence class:** A2 regression over non-normative companions

This is a non-normative, stdlib-only assertion map with invariant IDs **I1–I5** (separate from the merged C1–C8 frozen-claim map). It walks every published reference declared by the 55 merged Capital companion families, decodes JSON-encoded `canonical_state` strings in place, excludes historical duplicate receipts (F04 §7.3), and checks that refund acceptance/movement, payout/effect, distribution and reconcile/restore observations do not mutate frozen F04 exposure or claim capacity. It is **not** a review, an acceptance, a semantic qualification, a product decision or an authority to expose, mutate or execute anything.

## Counts

`Counts: units_total=1075 units_checked=292 units_skipped=783 findings=0 class_b=0 packs=55`

| Metric | Value |
|---|---:|
| Companion packs | 55 |
| Published units walked (result refs + observation refs) | 1075 |
| Units with at least one checked invariant (I1–I4) | 292 |
| Units with every applied invariant skipped | 783 |
| Findings (class C candidates) | 0 |
| Class B observations | 0 |
| Skipped (unit, invariant) records | 4333 |

A unit is one published reference from the companion index (an entry `result_ref` or an observation `ref`). Every skipped unit is labelled explicitly by reason in `skipped_units` of the JSON record and is never counted as a pass.

## Assertions (I1–I5)

| ID | Assertion | Field group | Contract |
|---|---|---|---|
| I1 | outstanding_exposure changes only across an accepted, non-duplicate draw, repay or close step in the same scenario; each carried amount is a non-bool int in 0..10**12. | `advance_id`, `outstanding_exposure` | CREDIT_ADVANCE_F04.md §7.1, §7.2, §7.9 |
| I2 | repaid_exposure is monotone non-decreasing across consecutive checkpoints in the same scenario and increases only on an accepted, non-duplicate repay step; each carried amount is a non-bool int in 0..10**12. | `advance_id`, `repaid_exposure` | CREDIT_ADVANCE_F04.md §7.1, §7.2, §7.9 |
| I3 | Refund acceptance/movement, payout/effect, distribution and reconcile/restore observations leave outstanding_exposure and repaid_exposure equal to the preceding checkpoint for the same advance_id in the same scenario. | `advance_id`, `outstanding_exposure`, `repaid_exposure` | CREDIT_ADVANCE_F04.md §7.9, §7.11, §7.12; SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5, §9.2 |
| I4 | Refund acceptance/movement, payout/effect, distribution and reconcile/restore observations leave frozen open_face and reserved_open equal to the preceding checkpoint for the same claim_id in the same scenario. | `claim_id`, `open_face`, `reserved_open` | CREDIT_ADVANCE_F04.md §7.9, §7.11, §7.12; SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5, §9.2 |
| I5 | A unit missing a required exposure/face field, identifier, preceding checkpoint, observation pair or explicit step classification is skipped explicitly with a named reason and never counted as a pass. | `advance_id`, `claim_id`, `outstanding_exposure`, `repaid_exposure`, `open_face`, `reserved_open` | AGENTS.md §7, §8 |

### Per-invariant units

| Invariant | checked | skipped_missing_field | skipped_missing_identifier | skipped_no_preceding_checkpoint | skipped_no_observation_pair | skipped_unclassified_step | skipped_duplicate_checkpoint | class_b_undefined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I1 | 290 | 462 | 0 | 73 | 0 | 0 | 250 | 0 |
| I2 | 290 | 462 | 0 | 73 | 0 | 0 | 250 | 0 |
| I3 | 84 | 462 | 0 | 73 | 206 | 0 | 250 | 0 |
| I4 | 86 | 479 | 0 | 97 | 150 | 0 | 263 | 0 |
| I5 | 292 | 383 | 0 | 99 | 23 | 0 | 278 | 0 |

Skip reasons are explicit and never count as passes: `skipped_missing_field` (required field absent), `skipped_missing_identifier` (exposure/face amount without `advance_id`/`claim_id`), `skipped_no_preceding_checkpoint` (isolated or first checkpoint in scenario), `skipped_no_observation_pair` (credit/settlement transition outside the I3/I4 observation categories), `skipped_unclassified_step` (operation/step token outside the frozen classification sets), and `skipped_duplicate_checkpoint` (observation unit already consumed by a joined or enclosing entry checkpoint).

## Family map

`ok` = the assertion ran on at least one unit in the pack; `skip:dup` / `skip:no-obs` / `skip:no-prev` / `skip:no-id` / `skip:unclass` / `skip:missing` = most specific skip reason when no unit checked that invariant. `Fields` counts the provenance-relevant field names the pack contributes.

| # | Family | Units | Checked | Skipped | Fields | I1 | I2 | I3 | I4 | I5 |
|---:|---|---:|---:|---:|---:|---|---|---|---|---|
| 1 | `settlement_credit_boundary` | 98 | 40 | 58 | 8 | ok | ok | ok | ok | ok |
| 2 | `economics_credit_consumer` | 54 | 30 | 24 | 8 | ok | ok | ok | ok | ok |
| 3 | `capital_refusal` | 51 | 0 | 51 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 4 | `capital_operation_replay` | 84 | 43 | 41 | 9 | ok | ok | ok | ok | ok |
| 5 | `capital_terminal_capacity` | 100 | 53 | 47 | 9 | ok | ok | ok | ok | ok |
| 6 | `capital_cross_claim_history` | 35 | 17 | 18 | 9 | ok | ok | ok | ok | ok |
| 7 | `capital_refund_composition` | 44 | 23 | 21 | 9 | ok | ok | ok | ok | ok |
| 8 | `capital_refund_identity` | 37 | 19 | 18 | 9 | ok | ok | ok | ok | ok |
| 9 | `capital_reconcile_freshness` | 23 | 11 | 12 | 9 | ok | ok | ok | ok | ok |
| 10 | `capital_predraw_terminal` | 34 | 14 | 20 | 9 | ok | ok | skip:no-obs | skip:no-obs | ok |
| 11 | `capital_later_statement` | 19 | 9 | 10 | 9 | ok | ok | ok | ok | ok |
| 12 | `capital_mixed_checkpoint_views` | 4 | 0 | 4 | 3 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 13 | `capital_omitted_exposure_members` | 4 | 0 | 4 | 3 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 14 | `capital_payee_order_recovery` | 2 | 0 | 2 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 15 | `capital_offsetting_claim_gaps` | 2 | 0 | 2 | 1 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 16 | `capital_commerce_refund_checkpoints` | 3 | 0 | 3 | 1 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 17 | `capital_overlapping_exposure_groups` | 4 | 0 | 4 | 3 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 18 | `capital_resale_distribution_checkpoints` | 3 | 0 | 3 | 1 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 19 | `capital_group_sum_boundary` | 5 | 0 | 5 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 20 | `capital_draw_refusal_after_restore` | 2 | 0 | 2 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 21 | `capital_equal_gross_claim_binding` | 2 | 2 | 0 | 8 | ok | ok | skip:no-obs | skip:no-prev | ok |
| 22 | `capital_refund_versus_repayment` | 2 | 0 | 2 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 23 | `capital_statement_component_identity` | 4 | 0 | 4 | 9 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 24 | `capital_split_capture_claim` | 2 | 0 | 2 | 1 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 25 | `capital_payout_exposure` | 16 | 2 | 14 | 8 | ok | ok | ok | ok | ok |
| 26 | `capital_asset_claim_isolation` | 2 | 1 | 1 | 8 | ok | ok | skip:no-obs | skip:no-obs | ok |
| 27 | `capital_refund_effect_checkpoints` | 12 | 2 | 10 | 8 | ok | ok | ok | ok | ok |
| 28 | `capital_discounted_line_refund` | 5 | 0 | 5 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 29 | `capital_draw_restore_checkpoints` | 3 | 0 | 3 | 9 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 30 | `capital_free_paid_claim_boundary` | 4 | 2 | 2 | 8 | ok | ok | ok | ok | ok |
| 31 | `capital_fully_held_statement` | 2 | 0 | 2 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 32 | `capital_split_refund_movements` | 8 | 1 | 7 | 8 | ok | ok | ok | ok | ok |
| 33 | `capital_refund_movement_identity` | 14 | 2 | 12 | 8 | ok | ok | ok | ok | ok |
| 34 | `capital_payout_conflict_exposure` | 16 | 2 | 14 | 8 | ok | ok | ok | ok | ok |
| 35 | `capital_cross_payee_movement` | 24 | 2 | 22 | 8 | ok | ok | ok | ok | ok |
| 36 | `capital_overlapping_line_refunds` | 12 | 2 | 10 | 8 | ok | ok | ok | ok | ok |
| 37 | `capital_refund_by_asset_group` | 12 | 2 | 10 | 8 | ok | ok | ok | ok | ok |
| 38 | `capital_competing_draw_order` | 16 | 0 | 16 | 9 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 39 | `capital_reobserved_commit_movement` | 17 | 0 | 17 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 40 | `capital_distribution_receipt_replay` | 10 | 0 | 10 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 41 | `capital_offer_distribution_cut` | 12 | 0 | 12 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 42 | `capital_frozen_face_after_close` | 10 | 0 | 10 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 43 | `capital_paid_group_claim_source` | 10 | 0 | 10 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 44 | `capital_cross_group_capture_id` | 11 | 0 | 11 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 45 | `capital_statement_movement_scope` | 24 | 0 | 24 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 46 | `capital_sibling_draw_reads` | 12 | 0 | 12 | 8 | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev | skip:no-prev |
| 47 | `capital_payout_distribution_gate` | 14 | 0 | 14 | 5 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 48 | `capital_refund_reserved_cash` | 24 | 0 | 24 | 5 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 49 | `capital_refund_leg_order` | 20 | 2 | 18 | 8 | ok | ok | ok | ok | ok |
| 50 | `capital_refund_evidence_gate` | 66 | 6 | 60 | 8 | ok | ok | ok | ok | ok |
| 51 | `capital_refund_beneficiary_conflict` | 12 | 0 | 12 | 4 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 52 | `capital_refund_movement_overage` | 24 | 2 | 22 | 8 | ok | ok | ok | ok | ok |
| 53 | `capital_refund_after_paid_payout` | 28 | 0 | 28 | 5 | skip:missing | skip:missing | skip:missing | skip:no-prev | skip:no-prev |
| 54 | `capital_shared_exposure_reconcile_completeness` | 16 | 2 | 14 | 9 | ok | ok | ok | ok | ok |
| 55 | `capital_refund_after_resale_exposure` | 1 | 1 | 0 | 8 | ok | ok | ok | ok | ok |

## Class B and class C observations

No contract-stated provenance relation was violated in this walk and no undefined observation-exposure semantics were recorded. The `classBObservations` registry in the JSON record is empty, so `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` gains no row. Any future class B finding is recorded with date, pack id, published reference, node pointer, contract clause and owner.

## Limitation note

- Non-normative assertion map only; it is not a review, acceptance, grade, semantic qualification or exposure authorization.
- This walker asserts only I1-I5 exposure-mutation provenance over the published companion references without re-running C1-C8.
- The walker invents no netting rule, waterfall, tolerance, product limit, repayment term, legal responsibility or new protocol command.
- Product limits and tolerance remain UNDETERMINED with Astra; legal debtor identity and responsibility remain UNDETERMINED with User/legal; external kix-capital acceptance remains UNVERIFIED.
- Refund, payout, distribution and reconciliation components remain NOT_BOUND with repair=NONE where the existing contracts say so.
- Historical receipts with duplicate=true or applied=null (F04 §7.3) are excluded from the current-state timeline; consecutive checkpoints come from current-state snapshots and decoded canonical_state nodes.
- JSON-encoded canonical_state strings are decoded and walked in place; strings that fail to parse stay opaque and are never counted as passes.
- A unit missing required fields, identifiers, a preceding checkpoint, an observation pair or an explicit step classification is recorded with a named skipped_* status and never counted as a pass.
- Credits, settlement obligations, frozen faces and exposures are mock observations.  No real funds, real PG/bank/KYC call, public endpoint, Sui testnet/mainnet, storage engine or production runtime is used.
- A pass does not establish durability, bank exactly-once, chain finality, external kix-capital acceptance or production readiness.
