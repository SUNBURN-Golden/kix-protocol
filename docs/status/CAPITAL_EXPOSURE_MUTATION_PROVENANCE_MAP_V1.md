# Capital exposure-mutation provenance map V1 (non-normative)

**Record:** [`CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json`](CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json) ·
**Companion index:** [`CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`](CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) ·
**Checker:** [`scripts/check_capital_exposure_mutation_provenance.py`](../../scripts/check_capital_exposure_mutation_provenance.py) ·
**Tests:** [`reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`](../../reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py) ·
**Date:** 2026-12-24 · **Evidence class:** A2 regression over non-normative companions

This is a non-normative, stdlib-only assertion map with invariant IDs **I1–I5** (separate from the merged C1–C8 frozen-claim map). It walks every published reference declared by the 56 merged Capital companion families, decodes JSON-encoded `canonical_state` strings in place, excludes historical duplicate receipts (F04 §7.3), and checks that refund acceptance/movement, payout/effect, distribution and reconcile/restore observations do not mutate frozen F04 exposure or claim capacity. It is **not** a review, an acceptance, a semantic qualification, a product decision or an authority to expose, mutate or execute anything.

## Counts

`Counts: units_total=1093 units_checked=295 units_skipped=798 findings=0 class_b=0 packs=56`

| Metric | Value |
|---|---:|
| Companion packs | 56 |
| Published units walked (result refs + observation refs) | 1093 |
| Units with at least one checked invariant (I1–I4) | 295 |
| Units with every applied invariant skipped | 798 |
| Findings (class C candidates) | 0 |
| Class B observations | 0 |
| Skipped (unit, invariant) records | 4414 |

A unit is one published reference from the companion index (an entry `result_ref` or an observation `ref`). Every skipped unit is labelled explicitly by reason in `skipped_units` of the JSON record and is never counted as a pass.

`Cross-pack: links=12 packs=5 linked_units_total=55 linked_units_checked=7 linked_units_retained_skip=48 link_target_units=2`

## Assertions (I1–I5)

| ID | Assertion | Field group | Contract |
|---|---|---|---|
| I1 | outstanding_exposure changes only across an accepted, non-duplicate draw, repay or close step in the same scenario; each carried amount is a non-bool int in 0..10**12. | `advance_id`, `outstanding_exposure` | CREDIT_ADVANCE_F04.md §7.1, §7.2, §7.9 |
| I2 | repaid_exposure is monotone non-decreasing across consecutive checkpoints in the same scenario and increases only on an accepted, non-duplicate repay step; each carried amount is a non-bool int in 0..10**12. | `advance_id`, `repaid_exposure` | CREDIT_ADVANCE_F04.md §7.1, §7.2, §7.9 |
| I3 | Refund acceptance/movement, payout/effect, distribution and reconcile/restore observations leave outstanding_exposure and repaid_exposure equal to the preceding checkpoint for the same advance_id in the same scenario. | `advance_id`, `outstanding_exposure`, `repaid_exposure` | CREDIT_ADVANCE_F04.md §7.9, §7.11, §7.12; SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5, §9.2 |
| I4 | Refund acceptance/movement, payout/effect, distribution and reconcile/restore observations leave frozen open_face and reserved_open equal to the preceding checkpoint for the same claim_id in the same scenario. | `claim_id`, `open_face`, `reserved_open` | CREDIT_ADVANCE_F04.md §7.9, §7.11, §7.12; SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5, §9.2 |
| I5 | A unit missing a required exposure/face field, identifier, preceding checkpoint, observation pair or explicit step classification is skipped explicitly with a named reason and never counted as a pass. | `advance_id`, `claim_id`, `outstanding_exposure`, `repaid_exposure`, `open_face`, `reserved_open` | AGENTS.md §7, §8 |

### Per-invariant units

| Invariant | checked | skipped_missing_field | skipped_missing_identifier | skipped_no_preceding_checkpoint | skipped_no_observation_pair | skipped_unclassified_step | skipped_duplicate_checkpoint | skipped_link_target | skipped_linked_predecessor_mismatch | class_b_undefined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| I1 | 293 | 463 | 0 | 69 | 0 | 0 | 262 | 2 | 4 | 0 |
| I2 | 293 | 463 | 0 | 69 | 0 | 0 | 262 | 2 | 4 | 0 |
| I3 | 84 | 463 | 0 | 69 | 209 | 0 | 262 | 2 | 4 | 0 |
| I4 | 86 | 479 | 0 | 89 | 157 | 0 | 278 | 2 | 2 | 0 |
| I5 | 295 | 383 | 0 | 91 | 25 | 0 | 293 | 2 | 4 | 0 |

Skip reasons are explicit and never count as passes: `skipped_missing_field` (required field absent), `skipped_missing_identifier` (exposure/face amount without `advance_id`/`claim_id`), `skipped_no_preceding_checkpoint` (isolated or first checkpoint in scenario and no documented cross-pack link), `skipped_no_observation_pair` (credit/settlement transition outside the I3/I4 observation categories), `skipped_unclassified_step` (operation/step token outside the frozen classification sets), `skipped_duplicate_checkpoint` (observation unit already consumed by a joined or enclosing entry checkpoint), `skipped_link_target` (unit is itself the documented predecessor target), and `skipped_linked_predecessor_mismatch` (the documented target resolved but carried no sample for the unit `advance_id`/`claim_id`).

## Family map

`ok` = the assertion ran on at least one unit in the pack; `skip:dup` / `skip:no-obs` / `skip:no-prev` / `skip:no-id` / `skip:unclass` / `skip:missing` / `skip:link-target` / `skip:link-mismatch` = most specific skip reason when no unit checked that invariant. `Fields` counts the provenance-relevant field names the pack contributes.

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
| 29 | `capital_draw_restore_checkpoints` | 3 | 0 | 3 | 9 | skip:link-mismatch | skip:link-mismatch | skip:link-mismatch | skip:link-mismatch | skip:link-mismatch |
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
| 42 | `capital_frozen_face_after_close` | 10 | 0 | 10 | 8 | skip:link-mismatch | skip:link-mismatch | skip:link-mismatch | skip:no-obs | skip:link-mismatch |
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
| 56 | `capital_default_sibling_reads` | 18 | 3 | 15 | 8 | ok | ok | skip:no-obs | skip:no-obs | ok |

## Cross-pack checkpoint links

T2 snapshot_ref identifies the matching read. Its separate predecessor, input and result establish the transition. The four point reads and projection per case are retained as consumed descendants. I3 and I4 lack an observation pair for these operations.

Each link pins a source pack unit pointer and a target companion path and pointer, with both file digests. A linked unit is checked against its documented predecessor, or retained with an explicit named reason and that pointer; it is never silently passed.

- **1** `capital_draw_restore_checkpoints` case `capture` → `capital_later_statement` `/scenarios/0/setup_results/2/result/ok/settlement` (`observation` / `restore_checks`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_draw_restore_checkpoints_vectors_v1.json` sha256 `0a467d90bf63a81f6935c9638f4ce705a05703e9e275fd7ff2efc41129184e1b` git-blob `0b4584cfc7ea1504a1b27b979f2a94baa0b974dc`; target `reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json` sha256 `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` git-blob `bbbd19e8ba7db7f7617a5fe0742e1663aa336cff`; units linked=1 target=0.
- **2** `capital_draw_restore_checkpoints` case `commit` → `capital_later_statement` `/scenarios/0/setup_results/3/result/ok/settlement` (`observation` / `restore_checks`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_draw_restore_checkpoints_vectors_v1.json` sha256 `0a467d90bf63a81f6935c9638f4ce705a05703e9e275fd7ff2efc41129184e1b` git-blob `0b4584cfc7ea1504a1b27b979f2a94baa0b974dc`; target `reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json` sha256 `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` git-blob `bbbd19e8ba7db7f7617a5fe0742e1663aa336cff`; units linked=1 target=0.
- **3** `capital_draw_restore_checkpoints` case `statement-later` → `capital_later_statement` `/scenarios/0/history/2/result/ok/settlement` (`observation` / `restore_checks`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_draw_restore_checkpoints_vectors_v1.json` sha256 `0a467d90bf63a81f6935c9638f4ce705a05703e9e275fd7ff2efc41129184e1b` git-blob `0b4584cfc7ea1504a1b27b979f2a94baa0b974dc`; target `reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json` sha256 `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` git-blob `bbbd19e8ba7db7f7617a5fe0742e1663aa336cff`; units linked=1 target=0.
- **4** `capital_overlapping_line_refunds` case `overlap_refused` → `capital_discounted_line_refund` `/cases/4/expected_result/ok` (`observation` / `refund_lines`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_overlapping_line_refunds_vectors_v1.json` sha256 `b631afd8e6a25a0d9c37cc127ac45c9dd7f913516d9da6f2d6bbab787ce1be09` git-blob `f8e6ba33c87d9faf7f97a8f9d23ebbd580d76380`; target `reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json` sha256 `230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8` git-blob `04e1ffc17e01be64f795a96b9c762f2a8a81b531`; units linked=6 target=0.
- **5** `capital_overlapping_line_refunds` case `line_b_bound` → `capital_discounted_line_refund` `/cases/4/expected_result/ok` (`observation` / `refund_lines`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_overlapping_line_refunds_vectors_v1.json` sha256 `b631afd8e6a25a0d9c37cc127ac45c9dd7f913516d9da6f2d6bbab787ce1be09` git-blob `f8e6ba33c87d9faf7f97a8f9d23ebbd580d76380`; target `reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json` sha256 `230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8` git-blob `04e1ffc17e01be64f795a96b9c762f2a8a81b531`; units linked=6 target=0.
- **6** `capital_refund_by_asset_group` case `token_refund_refused` → `capital_asset_claim_isolation` `/cases/0/expected_result/ok` (`observation` / `refund_lines`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_refund_by_asset_group_vectors_v1.json` sha256 `8fc98f28e568bd652d021d17ac7cc5ed3636c18301eea73b9073daff0c25736a` git-blob `44d3c521e901c0a9ae61f6c15eac84d0b7b604e0`; target `reference/credit_advance_f04/fixtures/capital_asset_claim_isolation_vectors_v1.json` sha256 `feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2` git-blob `2c749018b7c19f2bc8684ed0b845a2208a5e66be`; units linked=6 target=0.
- **7** `capital_refund_by_asset_group` case `krw_refund_bound` → `capital_asset_claim_isolation` `/cases/0/expected_result/ok` (`observation` / `refund_lines`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_refund_by_asset_group_vectors_v1.json` sha256 `8fc98f28e568bd652d021d17ac7cc5ed3636c18301eea73b9073daff0c25736a` git-blob `44d3c521e901c0a9ae61f6c15eac84d0b7b604e0`; target `reference/credit_advance_f04/fixtures/capital_asset_claim_isolation_vectors_v1.json` sha256 `feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2` git-blob `2c749018b7c19f2bc8684ed0b845a2208a5e66be`; units linked=6 target=0.
- **8** `capital_frozen_face_after_close` case `original_commit_face` → `capital_frozen_face_after_close` `/after_close` (`credit_mutation` / `draw`), link kind `same_pack`; source `reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json` sha256 `ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902` git-blob `492fce281a413d8d34ed518c71d27f6b5d5e2633`; target `reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json` sha256 `ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902` git-blob `492fce281a413d8d34ed518c71d27f6b5d5e2633`; units linked=4 target=2.
- **9** `capital_frozen_face_after_close` case `later_distribution_face` → `capital_frozen_face_after_close` `/after_close` (`credit_non_mutation` / `draw`), link kind `same_pack`; source `reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json` sha256 `ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902` git-blob `492fce281a413d8d34ed518c71d27f6b5d5e2633`; target `reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json` sha256 `ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902` git-blob `492fce281a413d8d34ed518c71d27f6b5d5e2633`; units linked=4 target=2.
- T2 journal 12 (repay-part, adv-1) from `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/initial_snapshot` via `reference/credit_advance_f04/fixtures/capital_terminal_capacity_v1.json#/scenarios/1/steps/0` and `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/0/result`.
- **10** `capital_default_sibling_reads` case `before_default` → `capital_terminal_capacity` `/scenarios/1/history/0/snapshot` (`credit_mutation` / `repay`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_default_sibling_reads_vectors_v1.json` sha256 `79b35b8170d7686c87946b1042f53852daf5d97c463e26bae84be5151df983ad` git-blob `830c1feccc3032dc48b38ef86d018e9079ab4e5e`; target `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json` sha256 `a2af57887d5fa17679a0634da9e320d6362e7df24c44695791971b97a336bd69` git-blob `521a81028179c0df0ebe37c43f3a43069d90f3dc`; units linked=6 target=1.
- T2 journal 13 (default-a, adv-1) from `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/0/snapshot` via `reference/credit_advance_f04/fixtures/capital_terminal_capacity_v1.json#/scenarios/1/steps/1` and `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/1/result`.
- **11** `capital_default_sibling_reads` case `after_default` → `capital_terminal_capacity` `/scenarios/1/history/1/snapshot` (`credit_non_mutation` / `default`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_default_sibling_reads_vectors_v1.json` sha256 `79b35b8170d7686c87946b1042f53852daf5d97c463e26bae84be5151df983ad` git-blob `830c1feccc3032dc48b38ef86d018e9079ab4e5e`; target `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json` sha256 `a2af57887d5fa17679a0634da9e320d6362e7df24c44695791971b97a336bd69` git-blob `521a81028179c0df0ebe37c43f3a43069d90f3dc`; units linked=6 target=1.
- T2 journal 14 (repay-b-later, adv-2) from `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/8/snapshot` via `reference/credit_advance_f04/fixtures/capital_terminal_capacity_v1.json#/scenarios/1/steps/9` and `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json#/scenarios/1/history/9/result`.
- **12** `capital_default_sibling_reads` case `after_sibling_repay` → `capital_terminal_capacity` `/scenarios/1/history/9/snapshot` (`credit_mutation` / `repay`), link kind `cross_pack`; source `reference/credit_advance_f04/fixtures/capital_default_sibling_reads_vectors_v1.json` sha256 `79b35b8170d7686c87946b1042f53852daf5d97c463e26bae84be5151df983ad` git-blob `830c1feccc3032dc48b38ef86d018e9079ab4e5e`; target `reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json` sha256 `a2af57887d5fa17679a0634da9e320d6362e7df24c44695791971b97a336bd69` git-blob `521a81028179c0df0ebe37c43f3a43069d90f3dc`; units linked=6 target=1.

### Retained linked-unit skips

| Pack | Unit | Reasons | Pointer |
|---|---|---|---|
| `capital_draw_restore_checkpoints` | `/cases/0/expected_result` | `skipped_missing_field` | `/scenarios/0/setup_results/2/result/ok/settlement` |
| `capital_draw_restore_checkpoints` | `/cases/1/expected_result` | `skipped_linked_predecessor_mismatch` | `/scenarios/0/setup_results/3/result/ok/settlement` |
| `capital_draw_restore_checkpoints` | `/cases/2/expected_result` | `skipped_linked_predecessor_mismatch` | `/scenarios/0/history/2/result/ok/settlement` |
| `capital_overlapping_line_refunds` | `/cases/0/after/settlement/claim` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/0/after/refundedLines` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/0/after/refundReserved/leg-1` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/0/after/refundReserved/leg-2` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/0/after/credit` | `skipped_duplicate_checkpoint` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/1/after/settlement/claim` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/1/after/refundedLines` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/1/after/refundReserved/leg-1` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/1/after/refundReserved/leg-2` | `skipped_missing_field` | `/cases/4/expected_result/ok` |
| `capital_overlapping_line_refunds` | `/cases/1/after/credit` | `skipped_duplicate_checkpoint` | `/cases/4/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/0/after/economics/orders/order-multi/groups/group-krw/settlement/claim` | `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/0/after/economics/effectBindings` | `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/0/after/economics/effects` | `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/0/after/credit` | `skipped_duplicate_checkpoint` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/0/after/shared_exposure` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/1/after/economics/orders/order-multi/groups/group-krw/settlement/claim` | `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/1/after/economics/effectBindings` | `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/1/after/economics/effects` | `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/1/after/credit` | `skipped_duplicate_checkpoint` | `/cases/0/expected_result/ok` |
| `capital_refund_by_asset_group` | `/cases/1/after/shared_exposure` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/cases/0/expected_result/ok` |
| `capital_frozen_face_after_close` | `/cases/0/expected_result` | `skipped_linked_predecessor_mismatch`, `skipped_no_observation_pair` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/1/expected_result` | `skipped_missing_field` | `/after_close` |
| `capital_frozen_face_after_close` | `/after_close/credit/claim` | `skipped_link_target` | `/after_close` |
| `capital_frozen_face_after_close` | `/after_close/shared_exposure` | `skipped_link_target` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/0/after/credit/claim` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/0/after/credit/views/1` | `skipped_duplicate_checkpoint` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/0/after/shared_exposure` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/1/after/credit/claim` | `skipped_missing_field`, `skipped_no_observation_pair` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/1/after/credit/views/1` | `skipped_linked_predecessor_mismatch`, `skipped_no_observation_pair` | `/after_close` |
| `capital_frozen_face_after_close` | `/cases/1/after/shared_exposure` | `skipped_missing_field`, `skipped_no_observation_pair` | `/after_close` |
| `capital_default_sibling_reads` | `/cases/0/expected_result/ok/reads/0` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/0/snapshot` |
| `capital_default_sibling_reads` | `/cases/0/expected_result/ok/reads/1` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/0/snapshot` |
| `capital_default_sibling_reads` | `/cases/0/expected_result/ok/reads/2` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/0/snapshot` |
| `capital_default_sibling_reads` | `/cases/0/expected_result/ok/reads/3` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/scenarios/1/history/0/snapshot` |
| `capital_default_sibling_reads` | `/cases/0/expected_result/ok/projection` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/0/snapshot` |
| `capital_default_sibling_reads` | `/cases/1/expected_result/ok/reads/0` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/1/snapshot` |
| `capital_default_sibling_reads` | `/cases/1/expected_result/ok/reads/1` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/1/snapshot` |
| `capital_default_sibling_reads` | `/cases/1/expected_result/ok/reads/2` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/1/snapshot` |
| `capital_default_sibling_reads` | `/cases/1/expected_result/ok/reads/3` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/scenarios/1/history/1/snapshot` |
| `capital_default_sibling_reads` | `/cases/1/expected_result/ok/projection` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/1/snapshot` |
| `capital_default_sibling_reads` | `/cases/2/expected_result/ok/reads/0` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/9/snapshot` |
| `capital_default_sibling_reads` | `/cases/2/expected_result/ok/reads/1` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/9/snapshot` |
| `capital_default_sibling_reads` | `/cases/2/expected_result/ok/reads/2` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/9/snapshot` |
| `capital_default_sibling_reads` | `/cases/2/expected_result/ok/reads/3` | `skipped_duplicate_checkpoint`, `skipped_missing_field` | `/scenarios/1/history/9/snapshot` |
| `capital_default_sibling_reads` | `/cases/2/expected_result/ok/projection` | `skipped_duplicate_checkpoint` | `/scenarios/1/history/9/snapshot` |

## Class B and class C observations

No contract-stated provenance relation was violated in this walk and no undefined observation-exposure semantics were recorded. The `classBObservations` registry in the JSON record is empty, so `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` gains no row. Any future class B finding is recorded with date, pack id, published reference, node pointer, contract clause and owner.

## Limitation note

- T2 grouping is caller-supplied. Group membership and aggregate reads remain NOT_BOUND with repair=NONE. Pool membership, limits, netting and visibility remain UNDETERMINED with Astra.
- Non-normative assertion map only; it is not a review, acceptance, grade, semantic qualification or exposure authorization.
- This walker asserts only I1-I5 exposure-mutation provenance over the published companion references without re-running C1-C8.
- The walker invents no netting rule, waterfall, tolerance, product limit, repayment term, legal responsibility or new protocol command.
- Product limits and tolerance remain UNDETERMINED with Astra; legal debtor identity and responsibility remain UNDETERMINED with User/legal; external kix-capital acceptance remains UNVERIFIED.
- Refund, payout, distribution and reconciliation components remain NOT_BOUND with repair=NONE where the existing contracts say so.
- Historical receipts with duplicate=true or applied=null (F04 §7.3) are excluded from the current-state timeline; consecutive checkpoints come from current-state snapshots and decoded canonical_state nodes.
- JSON-encoded canonical_state strings are decoded and walked in place; strings that fail to parse stay opaque and are never counted as passes.
- A unit missing required fields, identifiers, a preceding checkpoint, an observation pair or an explicit step classification is recorded with a named skipped_* status and never counted as a pass.
- Cross-pack predecessor pointers are documented in one link table keyed by source pack, source unit, target path, target pointer, source and target sha256/git-blob pins. A unit whose target pointer carries no sample for its advance_id/claim_id is retained as skipped_linked_predecessor_mismatch; a unit that is itself a target pointer is retained as skipped_link_target. Neither is a pass and neither reconstructs replay, durability or external acceptance.
- Credits, settlement obligations, frozen faces and exposures are mock observations.  No real funds, real PG/bank/KYC call, public endpoint, Sui testnet/mainnet, storage engine or production runtime is used.
- A pass does not establish durability, bank exactly-once, chain finality, external kix-capital acceptance or production readiness.
