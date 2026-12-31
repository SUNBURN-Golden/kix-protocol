# Capital frozen-claim and shared-exposure invariant map V1 (non-normative)

**Record:** [`CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`](CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json) ·
**Companion index:** [`CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`](CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) ·
**Checker:** [`reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`](../../reference/credit_advance_f04/test_capital_frozen_claim_invariants.py) ·
**Date:** 2026-12-08 · **Evidence class:** A2 regression over non-normative companions

This is a non-normative, stdlib-only assertion map. It walks every published
reference declared by the 59 merged Capital companion families and asserts only
the relations the F04 and F01–F03 contracts already state for fields a pack
actually carries. JSON-encoded `canonical_state` strings are decoded and walked
in place. It is **not** a review, an acceptance, a semantic
qualification, a product decision or an authority to expose, mutate or execute
anything.

## Counts

`Counts: units_total=1196 units_checked=968 units_skipped=228 findings=0 class_b=0 packs=59`

| Metric | Value |
|---|---:|
| Companion packs | 59 |
| Published units walked (result refs + observation refs) | 1196 |
| Units with at least one checked invariant | 968 |
| Units with every applied invariant skipped | 228 |
| Findings (class C candidates) | 0 |
| Class B observations | 0 |

A unit is one published reference from the companion index (an entry
`result_ref` or an observation `ref`). A **skipped** unit carries no field
the eight assertions can read; a missing field is never counted as a pass.

## Assertions

| ID | Assertion | Field group | Contract |
|---|---|---|---|
| C1 | residual_unreserved == open_face - reserved_open for every carried claim or advance capacity triple; each amount is a non-bool int in 0..10**12. | `open_face`, `reserved_open`, `residual_unreserved` | CREDIT_ADVANCE_F04.md §7.12 |
| C2 | For a unit carrying a complete replayable F04 journal and a claim view, the sum of accepted reserve notes (offer.amount for advances with a draw and no later close) equals reserved_open. | `journal`, `reserved_open` | CREDIT_ADVANCE_F04.md §2, §7.12 |
| C3 | Every claim-scope view with snapshot_frozen is frozen, and every advance view in DRAWN/CLOSED/DEFAULTED is frozen.  A pre-draw advance view is explicitly skipped, not passed. | `snapshot_frozen`, `phase`, `drawn_exposure` | CREDIT_ADVANCE_F04.md §2, §7.11, §7.12 |
| C4 | open_face for one claim_id is constant across every published observation in the pack, including refund, distribution and acceptance checkpoints. | `claim_id`, `open_face` | CREDIT_ADVANCE_F04.md §7.9, §7.12 |
| C5 | Every always-false flag present in a credit or settlement view is False. | `always-false flags` | CREDIT_ADVANCE_F04.md §1, §7.9; SETTLEMENT_DISTRIBUTION_F01_F03.md §1 |
| C6 | A shared-exposure report counts each distinct claim_id once under a caller-supplied explicit limit, and within_limit == (group_outstanding_exposure <= limit). | `claims`, `observable`, `limit`, `within_limit`, `claim_count`, `advance_count` | CREDIT_ADVANCE_F04.md §7.12 |
| C7 | For every carried settlement obligation line, outstanding == face - distributed - cancelled_unpaid; each amount is a non-bool int in 0..10**12; when the parent also carries gross, the obligation face sum equals gross. | `obligations`, `gross` | CREDIT_ADVANCE_F04.md §2 (mirrored by SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5) |
| C8 | For a settlement-variance observation carrying variance, tolerance, within_tolerance and observable credit_open_face / settlement_outstanding, variance == settlement_outstanding - credit_open_face and within_tolerance == (abs(variance) <= tolerance); the §7.11 sign label, mapping and read-only flags stay as stated. | `variance`, `tolerance`, `within_tolerance`, `observable` | CREDIT_ADVANCE_F04.md §7.11 |

### Per-invariant units

| Invariant | checked | skipped_missing_field | skipped_expected_negative_input | skipped_no_complete_note_journal | skipped_unfrozen_pre_draw | skipped_single_snapshot | class_b_undefined |
|---|---:|---:|---:|---:|---:|---:|---:|
| C1 | 738 | 430 | 28 | 0 | 0 | 0 | 0 |
| C2 | 287 | 909 | 0 | 0 | 0 | 0 | 0 |
| C3 | 579 | 480 | 28 | 0 | 109 | 0 | 0 |
| C4 | 649 | 531 | 0 | 0 | 0 | 16 | 0 |
| C5 | 951 | 217 | 28 | 0 | 0 | 0 | 0 |
| C6 | 312 | 884 | 0 | 0 | 0 | 0 | 0 |
| C7 | 488 | 680 | 28 | 0 | 0 | 0 | 0 |
| C8 | 74 | 1094 | 28 | 0 | 0 | 0 | 0 |

`skipped_unfrozen_pre_draw` is explicit, not a pass: an advance view before its
first accepted note (including `REJECTED`/`CANCELLED` before a draw) has no
frozen claim. `skipped_single_snapshot` means only one observation of that
claim exists in the scenario, so constancy has nothing to compare. `skipped_expected_negative_input` is an expected refusal whose declared code
says the supplied view is invalid or unfrozen; the walker never counts it as
a pass. The full section-level map, including exact per-section statuses and
per-pack status histograms, is in the JSON record.

## Family map

`ok` = the assertion ran on at least one unit in the pack; `skip:*` = no unit
carried the required field (or only a pre-draw/single-snapshot case). `skip:negative` = only expected-negative refusal inputs were
present. `Fields` counts the invariant-bearing field names the pack contributes.

| # | Family | Units | Checked | Skipped | Fields | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
|---:|---|---:|---:|---:|---|---|---|---|---|---|---|---|---|
| 1 | `settlement_credit_boundary` | 98 | 95 | 3 | 26 | ok | skip:missing | ok | ok | ok | skip:missing | ok | skip:missing |
| 2 | `economics_credit_consumer` | 54 | 47 | 7 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 3 | `capital_refusal` | 51 | 23 | 28 | 26 | ok | skip:missing | ok | skip:missing | ok | skip:missing | ok | skip:negative |
| 4 | `capital_operation_replay` | 84 | 74 | 10 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 5 | `capital_terminal_capacity` | 100 | 85 | 15 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 6 | `capital_cross_claim_history` | 35 | 35 | 0 | 31 | ok | skip:missing | ok | ok | ok | ok | ok | ok |
| 7 | `capital_refund_composition` | 44 | 44 | 0 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 8 | `capital_refund_identity` | 37 | 32 | 5 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 9 | `capital_reconcile_freshness` | 23 | 23 | 0 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 10 | `capital_predraw_terminal` | 34 | 28 | 6 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 11 | `capital_later_statement` | 19 | 19 | 0 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 12 | `capital_mixed_checkpoint_views` | 4 | 3 | 1 | 6 | ok | skip:missing | skip:missing | skip:missing | ok | ok | skip:missing | skip:missing |
| 13 | `capital_omitted_exposure_members` | 4 | 4 | 0 | 6 | ok | skip:missing | skip:missing | skip:missing | ok | ok | skip:missing | skip:missing |
| 14 | `capital_payee_order_recovery` | 2 | 2 | 0 | 2 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | ok | skip:missing |
| 15 | `capital_offsetting_claim_gaps` | 2 | 2 | 0 | 4 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | ok |
| 16 | `capital_commerce_refund_checkpoints` | 3 | 3 | 0 | 4 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | ok |
| 17 | `capital_overlapping_exposure_groups` | 4 | 3 | 1 | 6 | ok | skip:missing | skip:missing | skip:missing | ok | ok | skip:missing | skip:missing |
| 18 | `capital_resale_distribution_checkpoints` | 3 | 2 | 1 | 4 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | ok |
| 19 | `capital_group_sum_boundary` | 5 | 4 | 1 | 25 | ok | skip:missing | ok | skip:single | ok | ok | skip:missing | skip:missing |
| 20 | `capital_draw_refusal_after_restore` | 2 | 1 | 1 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing | skip:missing | skip:missing |
| 21 | `capital_equal_gross_claim_binding` | 2 | 1 | 1 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing | skip:missing | skip:missing |
| 22 | `capital_refund_versus_repayment` | 2 | 2 | 0 | 26 | ok | skip:missing | ok | skip:single | ok | skip:missing | ok | skip:missing |
| 23 | `capital_statement_component_identity` | 4 | 4 | 0 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 24 | `capital_split_capture_claim` | 2 | 1 | 1 | 8 | skip:missing | skip:missing | skip:missing | skip:missing | ok | skip:missing | ok | skip:missing |
| 25 | `capital_payout_exposure` | 16 | 16 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 26 | `capital_asset_claim_isolation` | 2 | 1 | 1 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 27 | `capital_refund_effect_checkpoints` | 12 | 12 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 28 | `capital_discounted_line_refund` | 5 | 3 | 2 | 27 | ok | ok | ok | ok | ok | skip:missing | ok | skip:missing |
| 29 | `capital_draw_restore_checkpoints` | 3 | 2 | 1 | 27 | ok | ok | ok | ok | ok | skip:missing | ok | skip:missing |
| 30 | `capital_free_paid_claim_boundary` | 4 | 2 | 2 | 27 | ok | ok | ok | ok | ok | skip:missing | ok | skip:missing |
| 31 | `capital_fully_held_statement` | 2 | 2 | 0 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing | skip:missing | skip:missing |
| 32 | `capital_split_refund_movements` | 8 | 8 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 33 | `capital_refund_movement_identity` | 14 | 14 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 34 | `capital_payout_conflict_exposure` | 16 | 16 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 35 | `capital_cross_payee_movement` | 24 | 24 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 36 | `capital_overlapping_line_refunds` | 12 | 4 | 8 | 27 | ok | ok | ok | ok | ok | skip:missing | ok | skip:missing |
| 37 | `capital_refund_by_asset_group` | 12 | 6 | 6 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 38 | `capital_competing_draw_order` | 16 | 14 | 2 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 39 | `capital_reobserved_commit_movement` | 17 | 14 | 3 | 28 | ok | skip:missing | ok | ok | ok | ok | ok | skip:missing |
| 40 | `capital_distribution_receipt_replay` | 10 | 10 | 0 | 28 | ok | skip:missing | ok | ok | ok | ok | ok | skip:missing |
| 41 | `capital_offer_distribution_cut` | 12 | 12 | 0 | 31 | ok | skip:missing | ok | ok | ok | ok | ok | ok |
| 42 | `capital_frozen_face_after_close` | 10 | 9 | 1 | 25 | ok | skip:missing | ok | ok | ok | ok | skip:missing | skip:missing |
| 43 | `capital_paid_group_claim_source` | 10 | 10 | 0 | 28 | ok | skip:missing | ok | ok | ok | ok | ok | skip:missing |
| 44 | `capital_cross_group_capture_id` | 11 | 6 | 5 | 28 | ok | skip:missing | ok | ok | ok | ok | ok | skip:missing |
| 45 | `capital_statement_movement_scope` | 24 | 16 | 8 | 28 | ok | skip:missing | ok | ok | ok | ok | ok | skip:missing |
| 46 | `capital_sibling_draw_reads` | 12 | 10 | 2 | 23 | ok | skip:missing | ok | ok | ok | skip:missing | skip:missing | skip:missing |
| 47 | `capital_payout_distribution_gate` | 14 | 8 | 6 | 23 | ok | skip:missing | ok | skip:single | ok | ok | ok | skip:missing |
| 48 | `capital_refund_reserved_cash` | 24 | 8 | 16 | 23 | ok | skip:missing | ok | skip:single | ok | ok | ok | skip:missing |
| 49 | `capital_refund_leg_order` | 20 | 8 | 12 | 27 | ok | ok | ok | ok | ok | skip:missing | ok | skip:missing |
| 50 | `capital_refund_evidence_gate` | 66 | 24 | 42 | 27 | ok | ok | ok | ok | ok | skip:missing | ok | skip:missing |
| 51 | `capital_refund_beneficiary_conflict` | 12 | 10 | 2 | 23 | ok | skip:missing | ok | skip:single | ok | ok | ok | skip:missing |
| 52 | `capital_refund_movement_overage` | 24 | 20 | 4 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 53 | `capital_refund_after_paid_payout` | 28 | 8 | 20 | 23 | ok | skip:missing | ok | skip:single | ok | ok | ok | skip:missing |
| 54 | `capital_shared_exposure_reconcile_completeness` | 16 | 16 | 0 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 55 | `capital_refund_after_resale_exposure` | 1 | 1 | 0 | 32 | ok | ok | ok | ok | ok | ok | ok | ok |
| 56 | `capital_default_sibling_reads` | 18 | 18 | 0 | 23 | ok | skip:missing | ok | ok | ok | skip:missing | skip:missing | skip:missing |
| 57 | `capital_default_repayment_order` | 62 | 58 | 4 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |
| 58 | `capital_equal_member_substitution` | 3 | 3 | 0 | 6 | ok | skip:missing | skip:missing | skip:missing | ok | ok | skip:missing | skip:missing |
| 59 | `capital_sibling_draw_identity` | 38 | 38 | 0 | 29 | ok | ok | ok | ok | ok | ok | ok | skip:missing |

## Class B and class C observations

No contract-stated relation was violated in this walk and no field
semantics were found undefined for a carried shape. The class B registry
in the JSON record is empty, so `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` gains no
row. A future mismatch is recorded with its date, exact pack id, published
reference and node pointer, and left unfixed; it is never patched by editing a
fixture or a contract.

## Limitation note (one page)

- **What a pass means.** A pass says a published mock envelope satisfies the
  named F04/F01–F03 relation at the pointer walked. It says nothing about
  durability, bank exactly-once, chain finality, accounting treatment,
  external `kix-capital` acceptance or production readiness.
- **Only stated relations.** The walker invents no netting rule, waterfall,
  tolerance, product limit or legal responsibility. The shared-exposure
  `limit` and each variance `tolerance` are the caller-supplied synthetic
  literals already in the report; there is no default and no product number.
  Product limits remain `UNDETERMINED` with Astra.
- **Serialized state.** JSON-encoded `canonical_state` strings are decoded
  and their embedded claim and obligation views are walked; a string that
  does not parse stays opaque and is never counted as a pass. `state_digest`
  values remain opaque; they are hashes, not claim views.
- **Scenario scope.** C4 compares one claim id inside one scenario
  (`scenario_id`/`case_id`). Two independent self-contained comparisons may
  reuse a claim label with different faces; that is not one frozen claim
  revalued.
- **Pre-draw views.** An advance view before its first accepted note
  (including a pre-draw `REJECTED`/`CANCELLED`) reports
  `snapshot_frozen: false` and is recorded `skipped_unfrozen_pre_draw`. It is
  not a frozen claim and is not counted as a pass.
- **Expected-negative refusals.** A refusal whose expected error declares
  `VIEW_INVALID` or `VIEW_NOT_FROZEN` is recorded as
  `skipped_expected_negative_input`, never as a pass.
- **No external effects.** No real funds, real PG/bank/KYC call, public
  endpoint, Sui testnet/mainnet, storage engine or production runtime is
  touched. No fixture, contract, index, SDK or policy byte is edited.
- **Evidence boundary.** Class A2 regression over non-normative companions.
  Non-author exact-head review and the exact-head KTX/KIX CI runs remain
  separate delivery gates.
