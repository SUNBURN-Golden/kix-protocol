# Capital frozen-claim and shared-exposure invariant map V1 (non-normative)

**Record:** [`CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`](CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json) ·
**Companion index:** [`CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`](CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) ·
**Checker:** [`reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`](../../reference/credit_advance_f04/test_capital_frozen_claim_invariants.py) ·
**Date:** 2026-12-08 · **Evidence class:** A2 regression over non-normative companions

This is a non-normative, stdlib-only assertion map. It walks every published
reference declared by the 53 merged Capital companion families and asserts only
the relations the F04 and F01–F03 contracts already state for fields a pack
actually carries. It is **not** a review, an acceptance, a semantic
qualification, a product decision or an authority to expose, mutate or execute
anything.

## Counts

`Counts: units_total=1058 units_checked=800 units_skipped=258 findings=0 class_b=0 packs=53`

| Metric | Value |
|---|---:|
| Companion packs | 53 |
| Published units walked (result refs + observation refs) | 1058 |
| Units with at least one checked invariant | 800 |
| Units with every applied invariant skipped | 258 |
| Findings (class C candidates) | 0 |
| Class B observations | 0 |

A unit is one published reference from the companion index (an entry
`result_ref` or an observation `ref`). A **skipped** unit carries no field the
six assertions can read; a missing field is never counted as a pass.

## Assertions

| ID | Assertion | Field group | Contract |
|---|---|---|---|
| C1 | `residual_unreserved == open_face - reserved_open`; each amount is a non-bool int in `0..10**12` | `open_face`, `reserved_open`, `residual_unreserved` | F04 §7.12 |
| C2 | For a complete replayable F04 journal beside a claim view, the sum of accepted reserve notes (offer amount for advances with a draw and no later close) equals `reserved_open` | `journal`, `reserved_open` | F04 §2, §7.12 |
| C3 | `snapshot_frozen` is true on every claim-scope view, and every advance view in `DRAWN`/`CLOSED`/`DEFAULTED` is frozen | `snapshot_frozen`, `phase`, `drawn_exposure` | F04 §2, §7.11, §7.12 |
| C4 | `open_face` for one claim id is constant across the scenario's published observations, so a refund, distribution or acceptance checkpoint does not revalue the frozen face | `claim_id`, `open_face` | F04 §7.9, §7.12 |
| C5 | Every always-false flag present in a credit or settlement view is `False` | 21 always-false flags | F04 §1, §7.9; F01–F03 §1 |
| C6 | A shared-exposure report counts each distinct `claim_id` once under a caller-supplied explicit `limit`, with `within_limit == (group_outstanding_exposure <= limit)` | `claims`, `observable`, `limit`, `within_limit` | F04 §7.12 |

### Per-invariant units

| Invariant | checked | skipped_missing_field | skipped_single_snapshot | skipped_unfrozen_pre_draw | skipped_no_complete_note_journal | class_b_undefined |
|---|---:|---:|---:|---:|---:|---:|
| C1 | 605 | 453 | 0 | 0 | 0 | 0 |
| C2 | 258 | 800 | 0 | 0 | 0 | 0 |
| C3 | 474 | 495 | 0 | 89 | 0 | 0 |
| C4 | 547 | 495 | 16 | 0 | 0 | 0 |
| C5 | 799 | 259 | 0 | 0 | 0 | 0 |
| C6 | 280 | 778 | 0 | 0 | 0 | 0 |

`skipped_unfrozen_pre_draw` is explicit, not a pass: an advance view before its
first accepted note (including `REJECTED`/`CANCELLED` before a draw) has no
frozen claim. `skipped_single_snapshot` means only one observation of that
claim exists in the scenario, so constancy has nothing to compare. The full
section-level map, including exact per-section statuses and per-pack status
histograms, is in the JSON record.

## Family map

`ok` = the assertion ran on at least one unit in the pack; `skip:*` = no unit
carried the required field (or only a pre-draw/single-snapshot case).
`Fields` counts the invariant-bearing field names the pack contributes.

| # | Family | Units | Checked | Skipped | Fields | C1 | C2 | C3 | C4 | C5 | C6 |
|---:|---|---:|---:|---:|---:|---|---|---|---|---|---|---|
| 1 | `settlement_credit_boundary` | 98 | 95 | 3 | 25 | ok | skip:missing | ok | ok | ok | skip:missing |
| 2 | `economics_credit_consumer` | 54 | 47 | 7 | 27 | ok | ok | ok | ok | ok | ok |
| 3 | `capital_refusal` | 51 | 0 | 51 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 4 | `capital_operation_replay` | 84 | 74 | 10 | 27 | ok | ok | ok | ok | ok | ok |
| 5 | `capital_terminal_capacity` | 100 | 85 | 15 | 27 | ok | ok | ok | ok | ok | ok |
| 6 | `capital_cross_claim_history` | 35 | 35 | 0 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 7 | `capital_refund_composition` | 44 | 44 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 8 | `capital_refund_identity` | 37 | 32 | 5 | 27 | ok | ok | ok | ok | ok | ok |
| 9 | `capital_reconcile_freshness` | 23 | 23 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 10 | `capital_predraw_terminal` | 34 | 28 | 6 | 27 | ok | ok | ok | ok | ok | ok |
| 11 | `capital_later_statement` | 19 | 19 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 12 | `capital_mixed_checkpoint_views` | 4 | 3 | 1 | 5 | ok | skip:missing | skip:missing | skip:missing | ok | ok |
| 13 | `capital_omitted_exposure_members` | 4 | 4 | 0 | 5 | ok | skip:missing | skip:missing | skip:missing | ok | ok |
| 14 | `capital_payee_order_recovery` | 2 | 0 | 2 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 15 | `capital_offsetting_claim_gaps` | 2 | 0 | 2 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 16 | `capital_commerce_refund_checkpoints` | 3 | 0 | 3 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 17 | `capital_overlapping_exposure_groups` | 4 | 3 | 1 | 5 | ok | skip:missing | skip:missing | skip:missing | ok | ok |
| 18 | `capital_resale_distribution_checkpoints` | 3 | 0 | 3 | 0 | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing | skip:missing |
| 19 | `capital_group_sum_boundary` | 5 | 4 | 1 | 24 | ok | skip:missing | ok | skip:single | ok | ok |
| 20 | `capital_draw_refusal_after_restore` | 2 | 1 | 1 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing |
| 21 | `capital_equal_gross_claim_binding` | 2 | 1 | 1 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing |
| 22 | `capital_refund_versus_repayment` | 2 | 2 | 0 | 25 | ok | skip:missing | ok | skip:single | ok | skip:missing |
| 23 | `capital_statement_component_identity` | 4 | 4 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 24 | `capital_split_capture_claim` | 2 | 1 | 1 | 7 | skip:missing | skip:missing | skip:missing | skip:missing | ok | skip:missing |
| 25 | `capital_payout_exposure` | 16 | 16 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 26 | `capital_asset_claim_isolation` | 2 | 1 | 1 | 27 | ok | ok | ok | ok | ok | ok |
| 27 | `capital_refund_effect_checkpoints` | 12 | 12 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 28 | `capital_discounted_line_refund` | 5 | 3 | 2 | 26 | ok | ok | ok | ok | ok | skip:missing |
| 29 | `capital_draw_restore_checkpoints` | 3 | 2 | 1 | 26 | ok | ok | ok | ok | ok | skip:missing |
| 30 | `capital_free_paid_claim_boundary` | 4 | 2 | 2 | 26 | ok | ok | ok | ok | ok | skip:missing |
| 31 | `capital_fully_held_statement` | 2 | 2 | 0 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing |
| 32 | `capital_split_refund_movements` | 8 | 8 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 33 | `capital_refund_movement_identity` | 14 | 14 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 34 | `capital_payout_conflict_exposure` | 16 | 16 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 35 | `capital_cross_payee_movement` | 24 | 24 | 0 | 27 | ok | ok | ok | ok | ok | ok |
| 36 | `capital_overlapping_line_refunds` | 12 | 4 | 8 | 26 | ok | ok | ok | ok | ok | skip:missing |
| 37 | `capital_refund_by_asset_group` | 12 | 6 | 6 | 27 | ok | ok | ok | ok | ok | ok |
| 38 | `capital_competing_draw_order` | 16 | 14 | 2 | 27 | ok | ok | ok | ok | ok | ok |
| 39 | `capital_reobserved_commit_movement` | 17 | 14 | 3 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 40 | `capital_distribution_receipt_replay` | 10 | 10 | 0 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 41 | `capital_offer_distribution_cut` | 12 | 10 | 2 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 42 | `capital_frozen_face_after_close` | 10 | 9 | 1 | 24 | ok | skip:missing | ok | ok | ok | ok |
| 43 | `capital_paid_group_claim_source` | 10 | 10 | 0 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 44 | `capital_cross_group_capture_id` | 11 | 6 | 5 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 45 | `capital_statement_movement_scope` | 24 | 16 | 8 | 26 | ok | skip:missing | ok | ok | ok | ok |
| 46 | `capital_sibling_draw_reads` | 12 | 10 | 2 | 23 | ok | skip:missing | ok | skip:single | ok | skip:missing |
| 47 | `capital_payout_distribution_gate` | 14 | 8 | 6 | 21 | ok | skip:missing | ok | skip:single | ok | ok |
| 48 | `capital_refund_reserved_cash` | 24 | 8 | 16 | 21 | ok | skip:missing | ok | skip:single | ok | ok |
| 49 | `capital_refund_leg_order` | 20 | 8 | 12 | 26 | ok | ok | ok | ok | ok | skip:missing |
| 50 | `capital_refund_evidence_gate` | 66 | 24 | 42 | 26 | ok | ok | ok | ok | ok | skip:missing |
| 51 | `capital_refund_beneficiary_conflict` | 12 | 10 | 2 | 21 | ok | skip:missing | ok | skip:single | ok | ok |
| 52 | `capital_refund_movement_overage` | 24 | 20 | 4 | 27 | ok | ok | ok | ok | ok | ok |
| 53 | `capital_refund_after_paid_payout` | 28 | 8 | 20 | 21 | ok | skip:missing | ok | skip:single | ok | ok |

## Class B and class C observations

No contract-stated relation was violated in this walk and no field semantics
were found undefined for a carried shape. The class B registry in the JSON
record is empty, so `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` gains no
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
  `limit` is the caller-supplied synthetic literal already in the report;
  there is no default and no product number. Product limits remain
  `UNDETERMINED` with Astra.
- **Opaque serialized state.** JSON-encoded `canonical_state` strings and
  `state_digest` values are treated as opaque. Their embedded claim fields
  are not parsed, so a pack whose only claim evidence sits inside a string is
  counted skipped rather than passed.
- **Scenario scope.** C4 compares one claim id inside one scenario
  (`scenario_id`/`case_id`). Two independent self-contained comparisons may
  reuse a claim label with different faces; that is not one frozen claim
  revalued.
- **Pre-draw views.** An advance view before its first accepted note
  (including a pre-draw `REJECTED`/`CANCELLED`) reports
  `snapshot_frozen: false` and is recorded `skipped_unfrozen_pre_draw`. It is
  not a frozen claim and is not counted as a pass.
- **No external effects.** No real funds, real PG/bank/KYC call, public
  endpoint, Sui testnet/mainnet, storage engine or production runtime is
  touched. No fixture, contract, index, SDK or policy byte is edited.
- **Evidence boundary.** Class A2 regression over non-normative companions.
  Non-author exact-head review and the exact-head KTX/KIX CI runs remain
  separate delivery gates.
