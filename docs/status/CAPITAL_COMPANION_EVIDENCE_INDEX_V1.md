# Capital companion evidence index v1

This [JSON index](CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) is non-normative,
read-only discovery metadata for `kix-capital`. It associates 59
consumer pack families and 12 supporting entries across two observer fixtures. It defines no
protocol interface, client, command, endpoint or execution authority. The
[existing field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md) and unchanged
[F04 contract](../contracts/CREDIT_ADVANCE_F04.md) retain their original scope.

## Coverage inventory recorded before adding tests

Replay paths in this table are relative to `reference/credit_advance_f04/`.

| Acceptance requirement | Existing coverage | Before this index |
| --- | --- | --- |
| Settlement-credit boundary behavior | `test_settlement_credit_boundary.py::SettlementCreditBoundaryTests.test_vector_pack_replays_exactly` | Sufficient |
| Economics-credit composition | `test_economics_credit_consumer_vectors.py::EconomicsCreditConsumerTests.test_public_snapshot_bytes_and_pins` | Sufficient |
| Observer refusals | `test_capital_refusal_vectors.py::CapitalRefusalVectorTests.test_rejections_match_and_preserve_inputs` | Sufficient |
| Operation replay | `test_capital_operation_replay_vectors.py::CapitalOperationReplayVectorTests.test_complete_history_vectors` | Sufficient |
| Terminal capacity | `test_capital_terminal_capacity_vectors.py::CapitalTerminalCapacityVectorTests.test_complete_history_vectors` | Sufficient |
| Cross-claim history | `test_capital_cross_claim_history_vectors.py::CapitalCrossClaimHistoryVectorTests.test_complete_history_vectors` | Sufficient |
| Refund composition | `test_capital_refund_composition_vectors.py::CapitalRefundCompositionVectorTests.test_complete_history_vectors` | Sufficient |
| Supporting variance/shared-exposure arithmetic | `test_settlement_variance_contract.py::SettlementVarianceContractTests.test_all_scenarios_replay_to_expected`, `test_shared_exposure_contract.py::SharedExposureContractTests.test_all_scenarios_replay_to_expected` | Sufficient |
| Exact seven-family membership and artifact pins | Individual replay suites pin artifacts; consolidated inventory absent | Partial |
| Scenario/case and ordered-step associations | Individual replays preserve order; central navigation absent | Partial |
| Replay symbols and guide sections | No consolidated resolver | Not covered |
| Missing/duplicate/reordered entries; crossed same-operation references | No companion index controls | Not covered |
| Stale pins and false qualification claims | Existing per-pack pins; no index claim validator | Not covered centrally |
| Original bytes and document discovery | Existing source-pin tests and document/discovery checkers | Partial; before/after manifest required |

The new standard-library `test_capital_companion_evidence_index.py` validates
associations and detached negative controls. It does not duplicate economic
replays or import existing `TestCase` classes. Existing replay suites continue
to establish their own behavior predicates. Actual commands and preservation
checks are in the [builder record](../../validation/2026-11-18-plan-plan-capital-companion-evidence-index/README.md).

## Metadata and associations

The record has exactly `record_schema_version`, `record_kind`, `normative`,
`consumer`, `qualification`, `nonClaims`, `packs` and `supporting_evidence`.
Version is `kix-capital-companion-evidence-index/1`; kind is
`NON_NORMATIVE_COMPANION_EVIDENCE_INDEX`; `normative` is false.
Paths are repository-relative. Each artifact pin has `path`, raw-byte `sha256`
and `gitBlob` (SHA-1 over the Git blob header and raw bytes). No self-hash is
used. Digests identify bytes and do not authenticate them.

| Family | Shape | Entries | Supplemental observations |
| --- | --- | ---: | ---: |
| settlement_credit_boundary | ordered_steps | 98 | 0 |
| economics_credit_consumer | scenario_inputs | 54 | 0 |
| capital_refusal | self_contained_refusals | 51 | 0 |
| capital_operation_replay | setup_and_history | 53 | 31 |
| capital_terminal_capacity | setup_and_history | 63 | 37 |
| capital_cross_claim_history | setup_and_history | 27 | 8 |
| capital_refund_composition | setup_and_history | 33 | 11 |
| capital_refund_identity | setup_and_history | 24 | 13 |
| capital_reconcile_freshness | setup_and_history | 15 | 8 |
| capital_predraw_terminal | setup_and_history | 20 | 14 |
| capital_later_statement | setup_and_history | 13 | 6 |
| capital_mixed_checkpoint_views | self_contained_comparisons | 4 | 0 |
| capital_omitted_exposure_members | self_contained_comparisons | 4 | 0 |
| capital_payee_order_recovery | self_contained_comparisons | 2 | 0 |
| capital_offsetting_claim_gaps | self_contained_comparisons | 2 | 0 |
| capital_commerce_refund_checkpoints | self_contained_comparisons | 3 | 0 |
| capital_overlapping_exposure_groups | self_contained_comparisons | 4 | 0 |
| capital_resale_distribution_checkpoints | self_contained_comparisons | 3 | 0 |
| capital_group_sum_boundary | self_contained_comparisons | 3 | 2 |
| capital_draw_refusal_after_restore | self_contained_comparisons | 2 | 0 |
| capital_equal_gross_claim_binding | self_contained_comparisons | 2 | 0 |
| capital_refund_versus_repayment | self_contained_comparisons | 2 | 0 |
| capital_statement_component_identity | self_contained_comparisons | 2 | 2 |
| capital_split_capture_claim | self_contained_comparisons | 2 | 0 |
| capital_payout_exposure | self_contained_comparisons | 2 | 14 |
| capital_asset_claim_isolation | self_contained_comparisons | 2 | 0 |
| capital_refund_effect_checkpoints | self_contained_comparisons | 2 | 10 |
| capital_discounted_line_refund | self_contained_comparisons | 5 | 0 |
| capital_draw_restore_checkpoints | self_contained_comparisons | 3 | 0 |
| capital_free_paid_claim_boundary | self_contained_comparisons | 4 | 0 |
| capital_fully_held_statement | self_contained_comparisons | 2 | 0 |
| capital_split_refund_movements | self_contained_comparisons | 1 | 7 |
| capital_refund_movement_identity | self_contained_comparisons | 2 | 12 |
| capital_payout_conflict_exposure | self_contained_comparisons | 2 | 14 |
| capital_cross_payee_movement | self_contained_comparisons | 2 | 22 |
| capital_overlapping_line_refunds | self_contained_comparisons | 2 | 10 |
| capital_refund_by_asset_group | self_contained_comparisons | 2 | 10 |
| capital_competing_draw_order | self_contained_comparisons | 2 | 14 |
| capital_reobserved_commit_movement | self_contained_comparisons | 3 | 14 |
| capital_distribution_receipt_replay | self_contained_comparisons | 2 | 8 |
| capital_offer_distribution_cut | self_contained_comparisons | 2 | 10 |
| capital_frozen_face_after_close | self_contained_comparisons | 2 | 8 |
| capital_paid_group_claim_source | self_contained_comparisons | 2 | 8 |
| capital_cross_group_capture_id | self_contained_comparisons | 1 | 10 |
| capital_statement_movement_scope | self_contained_comparisons | 2 | 22 |
| capital_sibling_draw_reads | self_contained_comparisons | 2 | 10 |
| capital_payout_distribution_gate | self_contained_comparisons | 2 | 12 |
| capital_refund_reserved_cash | self_contained_comparisons | 2 | 22 |
| capital_refund_leg_order | self_contained_comparisons | 2 | 18 |
| capital_refund_evidence_gate | self_contained_comparisons | 6 | 60 |
| capital_refund_beneficiary_conflict | self_contained_comparisons | 2 | 10 |
| capital_refund_movement_overage | self_contained_comparisons | 2 | 22 |
| capital_refund_after_paid_payout | self_contained_comparisons | 2 | 26 |
| capital_shared_exposure_reconcile_completeness | self_contained_comparisons | 3 | 13 |
| capital_refund_after_resale_exposure | self_contained_comparisons | 1 | 0 |
| capital_default_sibling_reads | self_contained_comparisons | 3 | 15 |
| capital_default_repayment_order | setup_and_history | 44 | 18 |
| capital_equal_member_substitution | self_contained_comparisons | 3 | 0 |
| capital_sibling_draw_identity | setup_and_history | 28 | 10 |
| **Total** | | **635** | **561** |

The eighth family pairs refund and cancellation-acceptance inputs with their
receipts, errors and current snapshots. For the coverage map and an example of
a historical receipt, see the [refund identity field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-and-cancellation-acceptance-identity-histories).

The ninth family pairs eight setup calls and seven history calls with their
complete envelopes. Its eight snapshots let readers compare the historical
reconcile receipts with fresh local matches and the current variance after a
full-gross refund. [Reconcile freshness field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-reconcile-freshness-vectors)

Each pack has `id`, `shape`, `input`, `output`, `replay_test`, `guide_refs`,
`limitations`, ordered `entries` and `observations`. Replay references contain
`path` and `symbol` (`Class.method`, checked by Python AST without importing the
replay suite). Guide references contain `path` and an exact existing `heading`.
Membership, keys and JSON scalar types are checked against fixed expectations.

Paired entries contain `scenario_id`, `section`, `step_id`, `input_ref` and
`result_ref`, plus `operation`/`target` only where the source defines them.
References are `path#/JSON/pointer`; results point to the complete `result`
envelope, including refusals. Identity uses family, scenario, section and
position, so two valid same-operation pointers are not interchangeable.

Boundary entries pair `scenarios[i].steps[j]` with the corresponding output
step's `result`. Economics inputs have no steps array: every entry points to
`scenarios[i].inputs` and declares `input_granularity: scenario`. Its expected
ordering follows the existing replay recipe: create, capture confirmation,
settle, each advance's offer/approve/bind/draw, frozen checkpoint, then each
history action and its checkpoint. P/F/FD keep their distinct order.

The ten families with setup and history associate `setup_steps` with
`setup_results`, and `steps` with `history`. `observations` contain
`scenario_id`, `kind`, `ref`, and `step_id` for `step_snapshot` observations.
They reference existing initial/per-step snapshots and, where present,
`restore_checks`. They are supplemental observations, never input commands.

The refusal pack's input and output pins name the same self-contained file.
Its entries have `case_id`, `observer`, `input_ref` (whole case),
`arguments_ref`, `keywords_ref`, and `result_ref` (`expected_error`). Omitted
keywords remain `{}`; null, booleans and JSON floating values stay distinct.

Each comparison pack uses one file for both pins. Its entries have
`case_id`, `input_ref` (whole case) and `result_ref` (complete
`expected_result` envelope). The exposure comparison cases use ordered
`view_refs` to identify individual snapshots. The payee order comparison
uses shared `input_ref` and `baseline_ref` fields within its fixture to
identify the R1 input and fee-first result in the two pinned source files.

The two supporting records pin `settlement_variance_v1.json` and
`shared_exposure_v1.json`. Each associates six scenario identities with whole
input scenarios and `/expected` results, existing contract-test symbols,
F04 §§7.11–7.12 headings and the guide's limitations section. They are supporting
evidence, outside the consumer pack families.

### P1 pre-draw rejection and cancellation

`capital_predraw_terminal` indexes `P1_reject_cancel_before_draw`. This
synthetic, process-local history captures rejection and cancellation before the
first credit note, replays of the original outcomes, and a separate mock draw
that uses the full available capacity.

| Pin under `reference/credit_advance_f04/fixtures/` | SHA-256 | Git blob |
| --- | --- | --- |
| [Input `capital_predraw_terminal_v1.json`](../../reference/credit_advance_f04/fixtures/capital_predraw_terminal_v1.json) | `538f9cb0123b518c34f2a5ff3916433ac69acd093c961943d04f314178f1e58d` | `908c358e10a644769ca659de1dd1531741d47fd6` |
| [Output `capital_predraw_terminal_vectors_v1.json`](../../reference/credit_advance_f04/fixtures/capital_predraw_terminal_vectors_v1.json) | `2f08fc5d4d066c3a6dd5b774799fdcaddcd9b2e947d643b6d5eba7a4d6e7fb98` | `e86897b912054b2e7f7d392e1da0c8a9df116d0a` |

The setup entries come first, followed by the history entries. Each range
uses ascending `{j}` and each result selects the full success or error envelope.

| Entries | Input fragment | Result fragment |
| --- | --- | --- |
| Setup (`j = 0…6`) | `#/scenarios/0/setup_steps/{j}` | `#/scenarios/0/setup_results/{j}/result` |
| History (`j = 0…12`) | `#/scenarios/0/steps/{j}` | `#/scenarios/0/history/{j}/result` |

The output observations list `#/scenarios/0/history/{j}/snapshot` for
`j = 0…12` in history order, then `#/scenarios/0/initial_snapshot`.
Pre-draw shared-exposure grouping remains contract-undefined. A
`shared_exposure` value of `null` records that the observer was skipped.

Replay symbol `CapitalPredrawTerminalVectorTests.test_complete_history_vectors`
in [`test_capital_predraw_terminal_vectors.py`](../../reference/credit_advance_f04/test_capital_predraw_terminal_vectors.py).
[P1 field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-pre-draw-rejection-and-cancellation-companion-p1)

### L1 later settlement statement after a requester refund

`capital_later_statement` indexes `L1_later_statement_after_requester_refund`.
The history follows the later statement and its original-key replay through the
next distribution against the same frozen credit claim.

| Pin under `reference/credit_advance_f04/fixtures/` | SHA-256 | Git blob |
| --- | --- | --- |
| [Input `capital_later_statement_v1.json`](../../reference/credit_advance_f04/fixtures/capital_later_statement_v1.json) | `1d0e7e806258b3bdaca08da0d4486fcdaf119fdb41470ac48f4df4602821ae4b` | `5cd80de37aad4c4ed8aca10208606f79e7856e49` |
| [Output `capital_later_statement_vectors_v1.json`](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json) | `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` | `bbbd19e8ba7db7f7617a5fe0742e1663aa336cff` |

| Entries | Input fragment | Complete result fragment |
| --- | --- | --- |
| Setup (`j = 0…7`) | `#/scenarios/0/setup_steps/{j}` | `#/scenarios/0/setup_results/{j}/result` |
| History (`j = 0…4`) | `#/scenarios/0/steps/{j}` | `#/scenarios/0/history/{j}/result` |

The six observations point to `#/scenarios/0/history/{j}/snapshot` in history
order, followed by `#/scenarios/0/initial_snapshot`. The index validator checks
position even when the statement and replay arguments or snapshots are equal.
Replay symbol `CapitalLaterStatementVectorTests.test_complete_history_vectors`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_later_statement_vectors.py) · [L1 field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-later-settlement-statement-vectors)

### Mixed-checkpoint comparisons

`capital_mixed_checkpoint_views` indexes `repay_mixed`, `repay_same`,
`close_mixed` and `close_same` in that order. The mixed repayment pair reports
70,000 KRW outstanding and its same-checkpoint control reports 55,000 KRW.
The mixed close pair returns `VIEW_BINDING_CONFLICT` and its control reports
30,000 KRW. Read `#/cases/{i}` for each case and
`#/cases/{i}/expected_result` for the complete outcome. The replay verifies
the underlying source digests and exact view pointers.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_mixed_checkpoint_views_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_mixed_checkpoint_views.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-mixed-checkpoint-views)

### Omitted exposure member comparisons

`capital_omitted_exposure_members` indexes `e1_full`, `e1_omit_second`,
`e2_full` and `e2_omit_second` in that order. The pairs hold the fixture
checkpoint, group label and limit fixed. The case and complete result are at
`#/cases/{i}` and `#/cases/{i}/expected_result`. Each case points to the
group label, limit and selected frozen views in the pinned shared-exposure
fixture. Callers supply group membership. Completeness applies to the fixture
scenario and cannot be certified for a real pool by the observer.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_omitted_exposure_members_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_omitted_exposure_members.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-omitted-exposure-members)

### Payee order recovery comparison

`capital_payee_order_recovery` indexes `r1_fee_first` and `r1_residual_first`
in that order. Each case at `#/cases/{i}` declares its distribution order.
Its result at `#/cases/{i}/expected_result` records both the full-refund and
mock-acceptance checkpoints. Each order produces 10,000 KRW of recovery due,
with different payee attribution. The validator rejects cross-wired result
pointers even though both resolve to complete envelopes.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_payee_order_recovery_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_payee_order_recovery.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payee-order-recovery)

### Offsetting claim gap comparison

`capital_offsetting_claim_gaps` indexes two complete F04 §7.11 observations
from the pinned settlement-variance fixture. The input and result fragments
below are relative to the comparison pack.

| Case | Claim / trade | Source scenario | Input fragment | Complete result fragment |
| --- | --- | --- | --- | --- |
| `v4_claim_gap` | `claim-v4` / `trade-v4` | `V4_positive_observation_sign` | `#/cases/0` | `#/cases/0/expected_result` |
| `v6_claim_gap` | `claim-v2` / `trade-v2` | `V6_boundary_plus_one_out_of_tolerance` | `#/cases/1` | `#/cases/1/expected_result` |

The two cases report +40,000 and −40,000 KRW. Each is outside its own
synthetic tolerance. `#/diagnostic_sum_krw` records their arithmetic sum.
`CapitalOffsettingClaimGapsTests.test_claim_pair` verifies the pinned views,
original tolerances and complete attributed results. The index validator
rejects an exchange of the two resolvable result pointers.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_offsetting_claim_gaps_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_offsetting_claim_gaps.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-offsetting-claim-gaps)

### Commerce refund checkpoints

`capital_commerce_refund_checkpoints` links one frozen F04 claim to three
Commerce receipts. The input and result fragments are relative to the
comparison pack. Each `receipt_ref` points into the raw-byte-pinned Commerce
receipt file.

| Case | Input fragment | Complete result fragment | Commerce receipt fragment |
| --- | --- | --- | --- |
| `commit` | `#/cases/0` | `#/cases/0/expected_result` | `#/cases/0/steps/9/receipt` |
| `bind-refund` | `#/cases/1` | `#/cases/1/expected_result` | `#/cases/0/steps/14/receipt` |
| `observe-mock-acceptance` | `#/cases/2` | `#/cases/2/expected_result` | `#/cases/0/steps/15/receipt` |

The validator rejects swapped receipt pointers even though both resolve to
the same claim and produce zero variance. The refund component remains
`NOT_BOUND`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_commerce_refund_checkpoints_vectors_v1.json) · [Commerce receipts](../../reference/booking_resale_admission/fixtures/commerce_linked_refund_receipts_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_commerce_refund_checkpoints.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-commerce-refund-checkpoints)

### Overlapping exposure group comparisons

`capital_overlapping_exposure_groups` indexes four complete outcomes at the
same E3 checkpoint. Both artifact pins identify the comparison pack. Each
case points to ordered views, the group label and the limit in the pinned E3
fixture. The fragments below are relative to the comparison pack.

| Case | Input fragment | Complete result fragment |
| --- | --- | --- |
| `e3_ab` | `#/cases/0` | `#/cases/0/expected_result` |
| `e3_bc` | `#/cases/1` | `#/cases/1/expected_result` |
| `e3_abc` | `#/cases/2` | `#/cases/2/expected_result` |
| `e3_duplicate_b` | `#/cases/3` | `#/cases/3/expected_result` |

The replay verifies the 30,000 KRW overlap and the `VIEW_INVALID` refusal.
The index validator rejects exchanges of valid case or result pointers.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_overlapping_exposure_groups_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_overlapping_exposure_groups.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-overlapping-exposure-groups)

### Resale distribution checkpoints

`capital_resale_distribution_checkpoints` pairs three ordered Commerce
receipts with complete results. The input and result fragments are relative
to the same pinned comparison pack. Receipt fragments point into the pinned
booking-resale journey receipts.

| Case | Input fragment | Complete result fragment | Commerce receipt fragment |
| --- | --- | --- | --- |
| `settle-resale-commit` | `#/cases/0` | `#/cases/0/expected_result` | `#/steps/23/receipt` |
| `accept-A` | `#/cases/1` | `#/cases/1/expected_result` | `#/steps/24/receipt` |
| `distribute-resale` | `#/cases/2` | `#/cases/2/expected_result` | `#/steps/25/receipt` |

The two settlement receipts supply outstanding obligations for the same
frozen F04 claim. The middle receipt records ownership. The index rejects
an exchange of the commit and distribution receipt pointers even when both
resolve and the detached pack has matching new digests.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_resale_distribution_checkpoints_vectors_v1.json) · [Commerce receipts](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_resale_distribution_checkpoints.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-resale-distribution-checkpoints)

### Group sum boundary

`capital_group_sum_boundary` uses the same pinned file for input and output.
Its ordered `source_credit_view` observations point to the complete frozen
views at `#/credit_views/0` (1,000,000,000,000 fixture KRW drawn) and
`#/credit_views/1` (1 fixture KRW drawn).

| Case | Input fragment | Complete result fragment |
| --- | --- | --- |
| `at_total` | `#/cases/0` | `#/cases/0/expected_result` |
| `one_below` | `#/cases/1` | `#/cases/1/expected_result` |
| `single_view_overflow` | `#/cases/2` | `#/cases/2/expected_result` |

Both success cases reference the same views in the same order and record
1,000,000,000,001 fixture KRW drawn and outstanding. The refusal references
the first view and supplies the overrides for a detached copy. The validator
rejects exchanged success-result pointers and exchanged source-view pointers.
Replay symbol `CapitalGroupSumBoundaryTests.test_group_sum_boundary`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_group_sum_boundary_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_group_sum_boundary.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-group-sum-boundary)

### Draw refusal after restore

`capital_draw_refusal_after_restore` uses the same pinned file for input and
output. Both cases start at `#/before`, with identical accepted journals and
zero exposure after S1's `s1-commit`.

| Case | Input fragment | Complete result fragment | Outcome |
| --- | --- | --- | --- |
| `original` | `#/cases/0` | `#/cases/0/expected_result` | `CreditError` with `SETTLEMENT_NOT_COMMITTED`, zero appends |
| `restored` | `#/cases/1` | `#/cases/1/expected_result` | New mock draw of 10,000 fixture KRW, one append |

Refused calls leave no accepted journal entry. Equal journals and state
digests cannot establish whether the original received a refused call.
The validator rejects exchanged result pointers even when both resolve.
Replay symbol `CapitalDrawRefusalAfterRestoreTests.test_draw_refusal_pair`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_draw_refusal_after_restore_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_draw_refusal_after_restore.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-draw-refusal-after-restore)

### Equal-gross claim binding

`capital_equal_gross_claim_binding` pins the same comparison pack as input
and output. Both branches offer the full S2 claim and submit the same draw
request. F04 §7.5 checks claim identity even when the committed settlements
share currency and gross.

| Case | Settlement binding | Case fragment | Complete result fragment | Outcome |
| --- | --- | --- | --- | --- |
| `matching` | `stl-s2` | `#/cases/0` | `#/cases/0/expected_result` | One mock draw, 10,000 fixture KRW outstanding |
| `crossed` | `stl-s1` | `#/cases/1` | `#/cases/1/expected_result` | `SETTLEMENT_BINDING_CONFLICT`, zero outstanding and zero appends |

The replay compares the complete advance views, credit journals, original
offer faces and both settlement journals. The index validator rejects
exchanged result pointers even when both resolve.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_equal_gross_claim_binding_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_equal_gross_claim_binding.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-equal-gross-claim-binding)

### Refund versus repayment

`capital_refund_versus_repayment` pins the same comparison pack for input and
output. Both cases start at the pack's `before` snapshot, with a 4,000 KRW
requester refund bound to `claim-1` and a 10,000 KRW mock advance drawn.

| Case | Case fragment | Complete result fragment | Refund outstanding (fixture KRW) | Credit outstanding (fixture KRW) |
| --- | --- | --- | ---: | ---: |
| `mock_acceptance` | `#/cases/0` | `#/cases/0/expected_result` | 2,500 | 10,000 |
| `repayment_note` | `#/cases/1` | `#/cases/1/expected_result` | 4,000 | 8,500 |

Each result reference resolves to the complete accepted command envelope.
Each case also includes an `after` snapshot with that branch's shared-exposure
observation and both journals. The index rejects an exchange of the two result
references even when both resolve to valid envelopes.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_versus_repayment_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_refund_versus_repayment.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-versus-repayment)

### Statement component identity

The `capital_statement_component_identity` input and output pins identify the same
[vector pack](../../reference/credit_advance_f04/fixtures/capital_statement_component_identity_vectors_v1.json).
Its SHA-256 is `cae9854cc5da29bb1d45bb2c9adf620821c822fafac09e838a1b05bce403a79e`
and its Git blob is `01e86fe9731f00e5b5ff145f425394437e65cd13`.

| Case | Input fragment | Complete result fragment | Observation fragment | Accepted journal fragment |
| --- | --- | --- | --- | --- |
| `fee` | `#/cases/0` | `#/cases/0/expected_result` | `#/cases/0/after` | `#/cases/0/after/settlement/journal/6` |
| `held` | `#/cases/1` | `#/cases/1/expected_result` | `#/cases/1/after` | `#/cases/1/after/settlement/journal/6` |

Each `statement_observation` binds its case to the accepted `part-2` journal
entry. The index rejects an exchange of the two `journal_ref` values even
though both entries resolve and both branches report equal claim totals.
Replay symbol `CapitalStatementComponentIdentityTests.test_statement_component_identity`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_statement_component_identity.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-statement-component-identity)

### Split capture claim

The `capital_split_capture_claim` input and output pins identify the same
[vector pack](../../reference/credit_advance_f04/fixtures/capital_split_capture_claim_vectors_v1.json).
Its SHA-256 is `70f2cfd9a4d8bedf4890dbfdddfc3a66a9b90509219eca1805c9e6c3d22f3161`
and its Git blob is `56cd205cf01477f6c9097b52044fe4b040e28508`.

| Case | Input fragment | Complete settlement result fragment |
| --- | --- | --- |
| `second_unknown` | `#/cases/0` | `#/cases/0/expected_result` |
| `second_confirmed` | `#/cases/1` | `#/cases/1/expected_result` |

The first result records `CAPTURES_INCOMPLETE`. The second records the
committed claim passed to F04. Swapping the two resolvable result pointers
fails index validation. Each case stores its F04 receipts and journal under
`credit_steps` and `credit_journal`.

Replay symbol `CapitalSplitCaptureClaimTests.test_split_capture_claim`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_split_capture_claim.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-split-capture-claim)

## Payout exposure

Both `capital_payout_exposure` pins identify the same vector pack. Its
SHA-256 is `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05`
and its Git blob is `f210fea518c779cc5457862856f3466aef57ac26`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json)

| Case | Complete result | Step IDs at checkpoint positions 0–6 |
| --- | --- | --- |
| `status_first` | `#/cases/0/expected_result` | `drawn`, `distributed`, `completed`, `prepared`, `sent`, `STATUS`, `FUNDS` |
| `funds_first` | `#/cases/1/expected_result` | `drawn`, `distributed`, `completed`, `prepared`, `sent`, `FUNDS`, `STATUS` |

Each supplemental `payout_checkpoint` reference appends
`/ok/checkpoints/{position}` to its case result pointer. The resolver checks
case, step and position. Swapping the two first-observation pointers fails
validation even though both resolve.

Replay symbol `CapitalPayoutExposureTests.test_payout_exposure`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_payout_exposure.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-exposure)

## Asset claim isolation

Both `capital_asset_claim_isolation` pins identify the same vector. Its
SHA-256 is `feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2`
and its Git blob is `2c749018b7c19f2bc8684ed0b845a2208a5e66be`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_asset_claim_isolation_vectors_v1.json)

| Case | Input fragment | Result fragment |
| --- | --- | --- |
| `krw_drawn` | `#/cases/0` | `#/cases/0/expected_result` |
| `token_settlement_refused` | `#/cases/1` | `#/cases/1/expected_result` |

Both cases come from one replay. The first result includes the committed
KRW settlement, F04 receipts, credit snapshot and shared-exposure report.
The second result records `FIXTURE_MONEY_KRW_ONLY` and its case carries
the identical before and after checkpoints. Swapping the result pointers
fails validation even though each pointer still resolves.

Replay symbol `CapitalAssetClaimIsolationTests.test_asset_claim_isolation`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_asset_claim_isolation.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-asset-claim-isolation)

## Refund effect checkpoints

Both `capital_refund_effect_checkpoints` pins identify the same vector pack.
Its SHA-256 is `35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2`
and its Git blob is `2c1aff57841fc0486af24aaa4a9f9c7e65dc0530`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_effect_checkpoints_vectors_v1.json)

| Case | Input fragment | Result fragment | Step IDs at checkpoint positions 0–4 |
| --- | --- | --- | --- |
| `acceptance_first` | `#/cases/0` | `#/cases/0/expected_result` | `drawn`, `refund_intent`, `accept`, `STATUS`, `FUNDS` |
| `effect_first` | `#/cases/1` | `#/cases/1/expected_result` | `drawn`, `refund_intent`, `STATUS`, `FUNDS`, `accept` |

Each `refund_effect_checkpoint` reference appends `/ok/checkpoints/{position}`
to its case result pointer. The validator checks case, step and position.
Exchanged case or checkpoint pointers fail even when each pointer resolves.
A rehashed pack with reordered checkpoints also fails.

Replay symbol `CapitalRefundEffectCheckpointTests.test_refund_effect_checkpoints`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_effect_checkpoints.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-effect-checkpoints)

## Discounted line refund

Both `capital_discounted_line_refund` pins identify the same five-checkpoint vector.
Its SHA-256 is `230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8`
and its Git blob is `04e1ffc17e01be64f795a96b9c762f2a8a81b531`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json)

| Checkpoint | Input fragment | Result fragment |
| --- | --- | --- |
| `quoted` | `#/cases/0` | `#/cases/0/expected_result` |
| `captures_confirmed` | `#/cases/1` | `#/cases/1/expected_result` |
| `committed` | `#/cases/2` | `#/cases/2/expected_result` |
| `drawn` | `#/cases/3` | `#/cases/3/expected_result` |
| `refund_bound` | `#/cases/4` | `#/cases/4/expected_result` |

The last two checkpoints show a 4,375 KRW requester refund opening against
the same 8,900 KRW claim that backed a 6,000 KRW fixture draw. The validator
rejects exchanging their result pointers even though both resolve.
Replay symbol `CapitalDiscountedLineRefundTests.test_discounted_line_refund`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_discounted_line_refund.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-discounted-line-refund)

## Draw restore checkpoints

Both `capital_draw_restore_checkpoints` pins identify the same three-case vector.
Its SHA-256 is `0a467d90bf63a81f6935c9638f4ce705a05703e9e275fd7ff2efc41129184e1b`
and its Git blob is `0b4584cfc7ea1504a1b27b979f2a94baa0b974dc`.
The shared journal is `#/scenarios/0/initial_snapshot/credit/journal` in the
pinned L1 output. [Vector pack](../../reference/credit_advance_f04/fixtures/capital_draw_restore_checkpoints_vectors_v1.json) · [L1 output](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json)

| Case | L1 settlement fragment | Vector result fragment | Replay outcome |
| --- | --- | --- | --- |
| `capture` | `#/scenarios/0/setup_results/2/result/ok/settlement` | `#/cases/0/expected_result` | `SETTLEMENT_NOT_COMMITTED` |
| `commit` | `#/scenarios/0/setup_results/3/result/ok/settlement` | `#/cases/1/expected_result` | Original journal and state digest |
| `statement-later` | `#/scenarios/0/history/2/result/ok/settlement` | `#/cases/2/expected_result` | Original journal and state digest |

The index validator rejects exchanging the two `COMMITTED` source pointers.
Replay symbol `CapitalDrawRestoreCheckpointTests.test_draw_restore_checkpoints`.
[F04 §7.4](../contracts/CREDIT_ADVANCE_F04.md#74-재생) · [F04 §7.5](../contracts/CREDIT_ADVANCE_F04.md#75-정산-게이트) · [Replay verifier](../../reference/credit_advance_f04/test_capital_draw_restore_checkpoints.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-draw-restore-checkpoints)

## Free/paid claim boundary

Both `capital_free_paid_claim_boundary` pins identify the same vector. Its
SHA-256 is `13ea307b09593670a86a23fd59022485caf9b62760007b7dbc747165c080d2ae`
and its Git blob is `0a3d2af47626f0f376bad1a6a9e951637f578fd7`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_free_paid_claim_boundary_vectors_v1.json)

The source pointers below are relative to `reference/economics/fixtures/`.
The input and result fragments are relative to the vector.

| Case | Source group | Input fragment | Result fragment |
| --- | --- | --- | --- |
| `free_created` | `free_order.json#/groups/0` | `#/cases/0` | `#/cases/0/expected_result` |
| `paid_drawn` | `multi_asset_order.json#/groups/0` | `#/cases/1` | `#/cases/1/expected_result` |
| `free_settlement_refused` | `free_order.json#/groups/0` | `#/cases/2` | `#/cases/2/expected_result` |
| `free_refund_refused` | `free_order.json#/groups/0` | `#/cases/3` | `#/cases/3/expected_result` |

The paid entry resolves to `group-krw`. Its replayed settlement and trade
IDs match the face in the F04 offer journal. The two free requests return
`FREE_ORDER_NO_SETTLEMENT` and `FREE_ORDER_NO_REFUND`. Each refusal case
contains `before` and `after` checkpoints showing the same 10,000 KRW frozen
face, 6,000 KRW outstanding and four entries in each accepted journal.
The resolver rejects swapped free and paid source references even when
both still resolve.

Replay symbol `CapitalFreePaidClaimBoundaryTests.test_free_paid_claim_boundary`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_free_paid_claim_boundary.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-freepaid-claim-boundary)

## Fully held statement

Both `capital_fully_held_statement` pins identify the same canonical vector.
Its SHA-256 is `addd7b913c41c9a592cab9529a819977bdda47e309d387116ad6c848badb1af8`
and its Git blob is `6c19829d7ec9c3098702d90a2940a9dd8ed015d1`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_fully_held_statement_vectors_v1.json)

| Case | Input fragment | Commit receipt envelope | Draw receipt envelope | Frozen claim |
| --- | --- | --- | --- | --- |
| `all_cash` | `#/cases/0` | `#/cases/0/prior_results/3/result` | `#/cases/0/expected_result` | `#/cases/0/frozen_claim` |
| `fully_held` | `#/cases/1` | `#/cases/1/prior_results/3/result` | `#/cases/1/expected_result` | `#/cases/1/frozen_claim` |

Each F04 offer copies the claim from its own commit receipt. Both draw receipts
record 10,000 KRW of mock outstanding exposure. The crossed-pointer control
resolves two valid `DRAWN` receipts and rejects the swapped case associations.

Replay symbol `CapitalFullyHeldStatementTests.test_fully_held_statement`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_fully_held_statement.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-fully-held-statement)

## Split refund movements

Both `capital_split_refund_movements` pins identify the same vector bytes.
SHA-256 is `5fcc038e3723778d1f043474d695c405a918a331c419790d7027df66cfd540bd`
and Git blob is `355c0cf1757a8af93604f683820e26c1e53de913`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_split_refund_movements_vectors_v1.json)

The entry pairs `acceptance_first_split` at `#/cases/0` with
`#/cases/0/expected_result`. Its observations point to these fragments under
that result.

| Checkpoint | Result suffix |
| --- | --- |
| `drawn` | `/ok/checkpoints/0` |
| `refund_intent` | `/ok/checkpoints/1` |
| `accept` | `/ok/checkpoints/2` |
| `status_4000` | `/ok/checkpoints/3` |
| `funds_4000` | `/ok/checkpoints/4` |
| `status_10000` | `/ok/checkpoints/5` |
| `funds_6000` | `/ok/checkpoints/6` |

The crossed-pointer control resolves both the final status and final movement
checkpoints and rejects their swapped associations.

Replay symbol `CapitalSplitRefundMovementsTests.test_split_refund_movements`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_split_refund_movements.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-split-refund-movements)

## Refund movement identity

Both `capital_refund_movement_identity` pins identify the same vector bytes.
SHA-256 is `41eb8250950bd3dd93f198db6ca60653feff6da46777c5358a46c02fcb188144`
and Git blob is `12872cfc955251522fb41e0ec7d530ddb505007f`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_movement_identity_vectors_v1.json)

The two entries pair `#/cases/0` and `#/cases/1` with their respective
`expected_result` envelopes. Each has six ordered checkpoints. The four
`FUNDS` rows carry `source_id` and `movement_id` from `observation_ref`.
Filter the rows by both IDs and use `case_id` to select a history when the
same first report appears in both. Follow `ref` to read the actual observation
receipt and the separately read effect.

| Case | Source ID | Movement ID | Input fragment | Checkpoint fragment |
| --- | --- | --- | --- | --- |
| `reused_movement` | `synthetic-refund-funds-f-1` | `synthetic-return-movement-f-1` | `#/inputs/observations/funds_first` | `#/cases/0/expected_result/ok/checkpoints/4` |
| `reused_movement` | `synthetic-refund-funds-f-2` | `synthetic-return-movement-f-1` | `#/inputs/observations/funds_reused` | `#/cases/0/expected_result/ok/checkpoints/5` |
| `distinct_movement` | `synthetic-refund-funds-f-1` | `synthetic-return-movement-f-1` | `#/inputs/observations/funds_first` | `#/cases/1/expected_result/ok/checkpoints/4` |
| `distinct_movement` | `synthetic-refund-funds-f-2` | `synthetic-return-movement-f-2` | `#/inputs/observations/funds_distinct` | `#/cases/1/expected_result/ok/checkpoints/5` |

The index validator rejects swapping the two final checkpoint pointers
or labeling the reused report with the distinct movement ID.

Replay symbol `CapitalRefundMovementIdentityTests.test_refund_movement_identity`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_movement_identity.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-movement-identity)

## Payout conflict exposure

Both `capital_payout_conflict_exposure` pins identify the same vector pack.
SHA-256 is `2afb867091ab817f64d7a2e8051f4dd5414b7928aa7bea6a716a2ec75cf70172`
and Git blob is `c1984b1601a361ee090cf96a031bcc5ea26e5ff4`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_payout_conflict_exposure_vectors_v1.json)

Checkpoints 0–4 are `drawn`, `distributed`, `completed`, `prepared` and
`sent` in both cases. Each final checkpoint contains the receipt, effect,
settlement claim, F04 journal and shared exposure.

| Case | Steps 5–6 | Final checkpoint | Final receipt |
| --- | --- | --- | --- |
| `funds_first` | `FUNDS`, `FENCED_FAILURE` | `#/cases/0/expected_result/ok/checkpoints/6` | `{"state":"EVIDENCE_CONFLICT","review":true,"reservationReleased":false}` |
| `fence_first` | `FENCED_FAILURE`, `FUNDS` | `#/cases/1/expected_result/ok/checkpoints/6` | `{"state":"EVIDENCE_CONFLICT","review":true,"financialApplication":false}` |

The 14 `payout_conflict_checkpoint` references are bound to their case,
step and position. Both final references still resolve when exchanged, and
the validator rejects the mismatched associations.

Replay symbol `CapitalPayoutConflictExposureTests.test_payout_conflict_exposure`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_payout_conflict_exposure.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-conflict-exposure)

## Cross-payee movement

The `capital_cross_payee_movement` family pins the same vector bytes for input
and output. The two cases each contain 11 ordered checkpoints. The four
`FUNDS` checkpoints link to their input reports through `observation_ref`
and carry the reports' `source_id` and `movement_id`. The organizer report is
`fn-1` / `mv-out-1` in both cases. The platform report is `fn-2` in both cases.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json)

| Case | Platform movement | Platform result | Organizer applied | Platform applied | Final checkpoint |
| --- | --- | --- | ---: | ---: | --- |
| `reused_movement` | `mv-out-1` | `SOURCE_EVIDENCE_CONFLICT` | 300 KRW | 0 KRW | [`#/cases/0/expected_result/ok/checkpoints/10`](../../reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/10) |
| `distinct_movement` | `mv-out-2` | `DONE` | 300 KRW | 300 KRW | [`#/cases/1/expected_result/ok/checkpoints/10`](../../reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json#/cases/1/expected_result/ok/checkpoints/10) |

The validator rejects exchanging the two final checkpoint references even
though both resolve. Each final checkpoint carries the public views of both
effects, the unchanged settlement and the frozen F04 exposure.
[Replay verifier](../../reference/credit_advance_f04/test_capital_cross_payee_movement.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-cross-payee-movement)

## Overlapping line refunds

The `capital_overlapping_line_refunds` family uses one `self_contained_comparisons`
vector for both input and output. Its SHA-256 is
`b631afd8e6a25a0d9c37cc127ac45c9dd7f913516d9da6f2d6bbab787ce1be09` and its Git blob is
`f8e6ba33c87d9faf7f97a8f9d23ebbd580d76380`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_overlapping_line_refunds_vectors_v1.json)

Both cases link to `#/cases/4/expected_result/ok` in the predecessor vector.
Its raw SHA-256 is `230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8`.
[Pinned `refund_bound` checkpoint](../../reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json#/cases/4/expected_result/ok)

| Case | `input_ref` fragment | `result_ref` fragment |
| --- | --- | --- |
| `overlap_refused` | `#/cases/0` | `#/cases/0/expected_result` |
| `line_b_bound` | `#/cases/1` | `#/cases/1/expected_result` |

Each case indexes `after/settlement/claim`, `after/refundedLines`,
`after/refundReserved/leg-1`, `after/refundReserved/leg-2` and `after/credit`.
The validator rejects exchanged result references even though both resolve.
The replay symbol is `CapitalOverlappingLineRefundTests.test_overlapping_line_refunds`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_overlapping_line_refunds.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-overlapping-line-refunds)

The trace ends at synthetic obligation binding. Product netting and limit
recalculation are `UNDETERMINED` with Astra. Legal debtor identity is
`UNDETERMINED` with the User and legal counsel. External Capital acceptance
is `UNVERIFIED`.

## Refund by asset group

The `capital_refund_by_asset_group` family uses the same self-contained vector
for input and output. Its raw SHA-256 is
`8fc98f28e568bd652d021d17ac7cc5ed3636c18301eea73b9073daff0c25736a` and its
Git blob is `44d3c521e901c0a9ae61f6c15eac84d0b7b604e0`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_by_asset_group_vectors_v1.json)

| Case | `input_ref` fragment | `arguments_ref` fragment | `result_ref` fragment | `source_group_ref` fragment in the mixed order |
| --- | --- | --- | --- | --- |
| `token_refund_refused` | `#/cases/0` | `#/cases/0/request/arguments` | `#/cases/0/expected_result` | `#/groups/1` (`group-token`) |
| `krw_refund_bound` | `#/cases/1` | `#/cases/1/request/arguments` | `#/cases/1/expected_result` | `#/groups/0` (`group-krw`) |

Both cases use `#/cases/0/expected_result/ok` in the asset-claim-isolation
vector as `checkpoint_ref`. The pack pins raw bytes for the mixed order, the
credit input, the draw vector and the refund-effect checkpoint vector. The
last supplies the cash-route intent predicates. [Mixed order](../../reference/economics/fixtures/multi_asset_order.json) · [Credit input](../../reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json) · [Draw checkpoint](../../reference/credit_advance_f04/fixtures/capital_asset_claim_isolation_vectors_v1.json#/cases/0/expected_result/ok) · [Refund-effect checkpoints](../../reference/credit_advance_f04/fixtures/capital_refund_effect_checkpoints_vectors_v1.json)

Each case publishes five observations under `after`.

- `economics/orders/order-multi/groups/group-krw/settlement/claim`
- `economics/effectBindings`
- `economics/effects`
- `credit`
- `shared_exposure`

The replay symbol is `CapitalRefundByAssetGroupTests.test_refund_by_asset_group`.
The index check rejects exchanged source-group references even when both
resolve. [Replay verifier](../../reference/credit_advance_f04/test_capital_refund_by_asset_group.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-by-asset-group)

## Competing draw order

Both histories start from the same committed `stl-s2` claim and the same
two 70,000 KRW approved, settlement-bound advances. The receipt, accepted
journal and shared-exposure observation identify which advance drew against
the claim.

| Case | Accepted draw | Refused draw | Reserved | Outstanding | Residual |
| --- | --- | --- | ---: | ---: | ---: |
| `a_then_b` (`#/cases/0`) | `adv-a` | `adv-b` · `ADVANCE_EXCEEDS_OPEN_FACE` | 70,000 KRW | 70,000 KRW | 30,000 KRW |
| `b_then_a` (`#/cases/1`) | `adv-b` | `adv-a` · `ADVANCE_EXCEEDS_OPEN_FACE` | 70,000 KRW | 70,000 KRW | 30,000 KRW |

Read `history/0/result` for the draw receipt and `history/1/result` for
the refusal under each case's `expected_result/ok`. Under `after`, read
`credit/views` in `adv-a`, `adv-b` order, `credit/claim` for the frozen face,
`credit/journal` for the accepted draw, and `shared_exposure` for membership.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_competing_draw_order_vectors_v1.json) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-competing-draw-order)

## Reobserved commit movement

The pack pins the first frozen L1 checkpoint. Each case links its complete
`expected_result` to the settlement claim, frozen F04 claim, `adv-1` view
and shared exposure in `after`.

| Case | Result | Linked accepted journal position |
| --- | --- | --- |
| `commit_replay` (`#/cases/0`) | First commit receipt with `duplicate=true` and `applied=null` | `after/settlement/journal/3` |
| `observe_same_movement` (`#/cases/1`) | `observe_statement` receipt with `duplicate=false` and `effect=null` | `after/settlement/journal/4` |
| `observe_new_movement` (`#/cases/2`) | `SETTLEMENT_EXCEEDS_OPEN_RECEIVABLE` | No accepted append |

The fresh-key append for the same movement is a Class B characterization of
the existing mock. The replay verifier checks the complete journal prefix and
the index check rejects exchanging the two resolvable journal pointers.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_reobserved_commit_movement_vectors_v1.json) · [Replay verifier](../../reference/credit_advance_f04/test_capital_reobserved_commit_movement.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-reobserved-commit-movement)

## Distribution receipt replay

Both branches start after `statement-replay`, when `claim-1` has 97,000 KRW
confirmed, 60,000 KRW distributed and 37,000 KRW available for distribution.
The JSON index also links each branch's frozen F04 claim, `adv-1` view and
shared exposure. [L1 checkpoint](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json#/scenarios/0/history/3/snapshot)

| Case | Command receipt | Current settlement claim | Newly allocated |
| --- | --- | --- | --- |
| `dist_1_replay` | [`dist-1` original receipt](../../reference/credit_advance_f04/fixtures/capital_distribution_receipt_replay_vectors_v1.json#/cases/0/expected_result) | [37,000 KRW undistributed](../../reference/credit_advance_f04/fixtures/capital_distribution_receipt_replay_vectors_v1.json#/cases/0/after/settlement/view/claim) | 0 KRW |
| `dist_2_new` | [`dist-2` receipt](../../reference/credit_advance_f04/fixtures/capital_distribution_receipt_replay_vectors_v1.json#/cases/1/expected_result) | [0 KRW undistributed](../../reference/credit_advance_f04/fixtures/capital_distribution_receipt_replay_vectors_v1.json#/cases/1/after/settlement/view/claim) | 35,000 KRW organizer, 2,000 KRW platform |

[Replay verifier](../../reference/credit_advance_f04/test_capital_distribution_receipt_replay.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-distribution-receipt-replay)

## Offer distribution cut

Each entry pairs a draw receipt with the pinned L1 receipt that supplied the
offer's literal claim. The JSON index links each final settlement claim,
frozen credit claim, advance view, variance and shared exposure.

| Case | Offer source | Draw receipt |
| --- | --- | --- |
| `offer_before_distribution` | [First commit](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json#/scenarios/0/setup_results/3/result/ok) | [Early-offer draw](../../reference/credit_advance_f04/fixtures/capital_offer_distribution_cut_vectors_v1.json#/cases/0/expected_result) |
| `offer_after_distribution` | [First distribution](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json#/scenarios/0/history/0/result/ok) | [Late-offer draw](../../reference/credit_advance_f04/fixtures/capital_offer_distribution_cut_vectors_v1.json#/cases/1/expected_result) |

The verifier compares each source claim to the journaled offer face and
rejects exchanging the two valid receipt pointers. Both observers retain
`NOT_BOUND` scope. [Replay verifier](../../reference/credit_advance_f04/test_capital_offer_distribution_cut.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-offer-distribution-cut)

## Frozen face after close

Each entry links the complete draw result, the receipt that supplies the literal
offer claim and the common checkpoint. The frozen face is 100,000 KRW at close,
with zero outstanding and reserved. [Close receipt](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/close_result) · [Closed claim](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/after_close/credit/claim) · [Closed shared exposure](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/after_close/shared_exposure)

| Case | Source receipt | Draw result | Frozen claim | Shared exposure |
| --- | --- | --- | --- | --- |
| `original_commit_face` | [First commit](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json#/scenarios/0/setup_results/3/result/ok) | [15,000 KRW drawn](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/cases/0/expected_result) | [15,000 KRW reserved](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/cases/0/after/credit/claim) | [15,000 KRW outstanding](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/cases/0/after/shared_exposure) |
| `later_distribution_face` | [First distribution](../../reference/credit_advance_f04/fixtures/capital_later_statement_vectors_v1.json#/scenarios/0/history/0/result/ok) | [`FACE_SNAPSHOT_FROZEN`](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/cases/1/expected_result) | [Zero reserved](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/cases/1/after/credit/claim) | [Zero outstanding](../../reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json#/cases/1/after/shared_exposure) |

The index checks each receipt pointer against its case and the full claim in
the new advance's accepted `offer` entry. A swap fails even when both pointers
resolve and the detached pack's digests are refreshed. [Replay verifier](../../reference/credit_advance_f04/test_capital_frozen_face_after_close.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-frozen-face-after-close)

## Paid group claim source

`capital_paid_group_claim_source` indexes two branches of `order-capital-paid-groups`.
Both start from the same view with 20,000 KRW confirmed. Each draws 6,000 KRW
against its selected group's 10,000 KRW settlement claim. [Common capture checkpoint](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/captured)

| Case and selected group | Commit receipt | Sibling settlement | Offer journal face | Bound advance | Shared exposure |
| --- | --- | --- | --- | --- | --- |
| `commit_group_a` · [`group-a`](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/inputs/order/groups/0) | [Committed](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/0/settlement_receipt) | [`group-b` authorized, null claim](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/0/after/economics/orders/order-capital-paid-groups/groups/group-b/settlement) | [Frozen face](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/0/after/credit/journal/0/body/face) | [`advance-p-1`](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/0/after/credit/views/0) | [One claim, 6,000 KRW outstanding](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/0/after/shared_exposure) |
| `commit_group_b` · [`group-b`](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/inputs/order/groups/1) | [Committed](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/1/settlement_receipt) | [`group-a` authorized, null claim](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/1/after/economics/orders/order-capital-paid-groups/groups/group-a/settlement) | [Frozen face](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/1/after/credit/journal/0/body/face) | [`advance-p-1`](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/1/after/credit/views/0) | [One claim, 6,000 KRW outstanding](../../reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json#/cases/1/after/shared_exposure) |

The index validates each receipt against the selected group's settlement and
the literal claim in the first F04 journal entry. It rejects crossed receipt
references and exchanged receipt payloads with refreshed pins, even though
the amounts agree. [Replay verifier](../../reference/credit_advance_f04/test_capital_paid_group_claim_source.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-paid-group-claim-source)

## Cross-group capture ID

`capital_cross_group_capture_id` follows a single `cap-group-a` confirmation
on a 10,000 KRW leg. The other 10,000 KRW leg submits the same ID and retains a
conflict. The original capture is still attributed to `group-a`. [Capture ledger](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/after/economics/captures) · [Conflict result](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/capture_steps/group-b/admission)

| Group | Confirmed KRW | Settlement outcome | F04 evidence |
| --- | ---: | --- | --- |
| `group-a` | 10,000 | [Committed](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/settlement_results/group-a/ok) | [Frozen claim](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/after/credit/claim) · [6,000 KRW outstanding](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/after/shared_exposure) |
| `group-b` | 0 | [`CAPTURES_INCOMPLETE`](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/settlement_results/group-b/error) | [Authorized settlement with null claim](../../reference/credit_advance_f04/fixtures/capital_cross_group_capture_id_vectors_v1.json#/cases/0/after/economics/orders/order-capital-paid-groups/groups/group-b/settlement) |

The index checks the capture's group attribution and traces its settlement
and trade IDs to the frozen advance and the observer's sole claim row.
The detached control moves the confirmation to B at equal requested amounts,
keeps totals fixed and fails the attribution check after both artifact pins are
refreshed. [Replay verifier](../../reference/credit_advance_f04/test_capital_cross_group_capture_id.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-cross-group-capture-id)

## Statement movement scope

Both cases use the same pinned vector as input and output. Its SHA-256 is
`dafd6a72e591ed0c8c0e08fd912ef296fc1179210e37a72b1ccac56c6e35a4e7`
and its Git blob is `b597f4d3f4a0903fd677921f6e3f61028f05da9b`. [Vector pack](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json)

| Case and settlement | Source lookup | Record | Commit | Frozen claim | Advance |
| --- | --- | --- | --- | --- | --- |
| Shared · `claim-h1-a` | [`part-1`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/source_calls/0) | [A](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/records/0) | [`commit-a` receipt](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/commit_receipts/0) | [`claim-h1-a`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/frozen_claims/0) | [40,000 KRW](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/advance_views/0) |
| Shared · `claim-h1-b` | [`part-1`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/source_calls/1) | [B](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/records/1) | [`commit-b` receipt](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/commit_receipts/1) | [`claim-h1-b`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/frozen_claims/1) | [50,000 KRW](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/advance_views/1) |
| Distinct · `claim-h1-a` | [`part-1`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/source_calls/0) | [A](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/records/0) | [`commit-a` receipt](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/commit_receipts/0) | [`claim-h1-a`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/frozen_claims/0) | [40,000 KRW](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/advance_views/0) |
| Distinct · `claim-h1-b` | [`part-1-new`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/source_calls/1) | [B](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/records/1) | [`commit-b` receipt](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/commit_receipts/1) | [`claim-h1-b`](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/frozen_claims/1) | [50,000 KRW](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/advance_views/1) |

Both observations report 90,000 KRW outstanding. The index rejects exchanged
commit pointers and receipt payloads even when both movement labels and gross
amounts match. External cash reconciliation is `UNDETERMINED` pending provider
evidence. [Shared labels](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/0/expected_result/ok/shared_exposure) · [Distinct labels](../../reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json#/cases/1/expected_result/ok/shared_exposure) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-statement-movement-scope)

## Sibling draw reads

`capital_sibling_draw_reads` indexes four routed reads and one projection at
each cut of P1. Its self-contained artifact is pinned by SHA-256
`08e1d8fe30bb1fb67d6e7c6f63a1487cfacfb754c91ffdaab611a32a72f0455a`
and Git blob `8e4a4095b5b55294fe624739bda397137258dccb`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json)

| Cut | Advance reads | Claim read | Projection |
| --- | --- | --- | --- |
| `before_draw_c` | [A, B and C](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json#/cases/0/expected_result/ok/reads) all have zero exposure | [`UNKNOWN_CLAIM`](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json#/cases/0/expected_result/ok/reads/3) | [Zero draws and reservations](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json#/cases/0/expected_result/ok/projection) |
| `after_draw_c` | [A, B and C](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json#/cases/1/expected_result/ok/reads) all report a frozen snapshot | [`claim-1`](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json#/cases/1/expected_result/ok/reads/3) | [C alone owns the draw, with 100,000 KRW outstanding and one claim reservation](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_reads_vectors_v1.json#/cases/1/expected_result/ok/projection) |

The index checks each read's cut, query and subject, including the two frozen
siblings with zero exposure. The replay symbol is
`CapitalSiblingDrawReadTests.test_socket_free_replay`.
[Replay verifier](../../reference/credit_advance_f04/test_capital_sibling_draw_reads.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-sibling-draw-reads)

## Payout distribution gate

`capital_payout_distribution_gate` pins one vector pack as both input and
output. Its SHA-256 is
`5ba6f454aaf7113d319d4ced0d97a769e57effc6c9d0f3424d262b367135943e`
and its Git blob is `5e99d79e8888b9493053584cc6e65b63f46c8b7f`.
Both cases start from the same pinned F04 draw and reach `COMPLETED`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json) · [Pinned draw](../../reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/0)

| Case | Prepare result | Settlement observations | F04 observations |
| --- | --- | --- | --- |
| `direct_completion` | [`PAYOUT_NOT_DISTRIBUTED`](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/expected_result) and [null effect](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/after/effect) | [Allocations](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/settlement_receipt/allocations) and [claim with 9,700 / 300 KRW outstanding](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/after/settlement/claim) | [Frozen claim](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/after/credit/claim), [journal](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/after/credit/journal) and [6,000 KRW shared exposure outstanding](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/0/after/shared_exposure) |
| `distributed_completion` | [9,700 KRW organizer allocation receipt](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/expected_result) and [`PREPARED` effect with zero applied](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/after/effect) | [Allocations](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/settlement_receipt/allocations) and [claim with 9,700 / 300 KRW distributed](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/after/settlement/claim) | [Frozen claim](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/after/credit/claim), [journal](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/after/credit/journal) and [6,000 KRW shared exposure outstanding](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json#/cases/1/after/shared_exposure) |

The index rejects exchanged effect pointers even though both pointers resolve.
[Replay verifier](../../reference/credit_advance_f04/test_capital_payout_distribution_gate.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-distribution-gate)

## Refund with reserved cash

`capital_refund_reserved_cash` pins the same vector pack as input and output.
Both cases submit the same full refund once after distribution and completion.
The index exposes pool cash before and after the call, then the F03 claim,
both effect slots, effect bindings, group bookkeeping, the frozen F04 claim
and journal, shared exposure, and the reconciliation handoff.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json)

| Case | Available cash at entry | Result at the refund call | F03 and F04 |
| --- | ---: | --- | --- |
| `no_payout` | 10,000 KRW | `FULL` with a local refund intent in `OUTCOME_UNKNOWN`. Group becomes `REFUNDED`. [Control](../../reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json#/cases/0) | 10,000 KRW refund outstanding, zero mock acceptance, and 6,000 KRW F04 exposure outstanding. |
| `payout_prepared` | 300 KRW | `REFUND_INSUFFICIENT_CONFIRMED_FUNDS`. The 9,700 KRW payout stays `PREPARED` and unsent. The refund effect is absent and the group stays `COMPLETED`. [Refusal](../../reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json#/cases/1) | The same 10,000 KRW refund remains outstanding with zero mock acceptance and the same 6,000 KRW F04 exposure. Manual reconciliation is required with zero retries. |

The validator rejects a detached pack that substitutes the pre-refund claim
for the refused case's post-call claim even after both artifact pins are
recomputed and the claim pointer still resolves.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_reserved_cash.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-reserved-cash)

## Refund leg order

`capital_refund_leg_order` pins the same vector as input and output. Its
SHA-256 is `aa46816bea1aefabd0277c50a271dde1309c439c8bdacc58a43959e7eb44e468`
and its Git blob is `aab7458a0428bea4fbb36bea45f1d313de2d90f0`.
The validator checks the vector's `source_pins` against the raw bytes of the
bundle, the F04 input, and the discounted-line refund predecessor.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json) · [Bundle](../../reference/economics/fixtures/bundle_order.json) · [F04 input](../../reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json) · [Predecessor](../../reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json)

| Case | Ordered input | Complete result | First and second refund reservations |
| --- | --- | --- | --- |
| `leg_1_first` | [`leg-1`, `leg-2`](../../reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json#/cases/0) | [Five checkpoints](../../reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json#/cases/0/expected_result) | 2,188 KRW on `leg-1`, 2,187 KRW on `leg-2` |
| `leg_2_first` | [`leg-2`, `leg-1`](../../reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json#/cases/1) | [Five checkpoints](../../reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json#/cases/1/expected_result) | 2,188 KRW on `leg-2`, 2,187 KRW on `leg-1` |

Each case indexes `line_a_allocation`, `original_route` and `refund_reserved`
for each `leg_id`, plus `settlement_claim`, `drawn_credit` and
`refund_bound_credit`. The plan order selects the allocation and route
positions. The validator checks the route's own leg ID and rejects exchanged
route pointers even when both resolve. Both cases record a 4,375 KRW requester
obligation and the same frozen F04 snapshot with 6,000 KRW outstanding.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_leg_order.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-leg-order)

## Refund evidence gate

`capital_refund_evidence_gate` pins the same vector as input and output.
Its SHA-256 is `5d92f78fddc89fff9c75fb8332e4302baadd6e29ea33a3e1f0927d5ebddfa84d`
and its Git blob is `156e8483a42866ca73a119d4510c76ba9877724f`.
The vector pins the discounted-line refund predecessor, the economics bundle
and the F04 input. Each case starts at the predecessor's draw.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json) · [Draw checkpoint](../../reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json#/cases/3/expected_result/ok)

| Case | Proposal | Result | Views |
| --- | --- | --- | --- |
| `omit_CONFIRMED_ORIGINAL_PAYMENTS` | [Proposal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/0/proposal) | [Refusal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/0/expected_result/error) | [Before](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/0/before) · [After](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/0/after) |
| `omit_CURRENT_LINE_RIGHT_STATE` | [Proposal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/1/proposal) | [Refusal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/1/expected_result/error) | [Before](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/1/before) · [After](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/1/after) |
| `omit_REFUND_POLICY_AUTHORITY` | [Proposal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/2/proposal) | [Refusal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/2/expected_result/error) | [Before](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/2/before) · [After](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/2/after) |
| `omit_UNRESOLVED_REFUND_RESERVATIONS` | [Proposal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/3/proposal) | [Refusal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/3/expected_result/error) | [Before](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/3/before) · [After](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/3/after) |
| `omit_CURRENT_PROVIDER_REFUNDABLE_CAPACITY` | [Proposal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/4/proposal) | [Refusal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/4/expected_result/error) | [Before](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/4/before) · [After](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/4/after) |
| `complete` | [Proposal](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/5/proposal) | [Receipt](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/5/expected_result/ok) | [Before](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/5/before) · [After](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json#/cases/5/after) |

The JSON index identifies the settlement claim, refunded lines, per-leg
reservations and full F04 snapshot on both sides of each call. The validator
rejects a detached vector that replaces a refused case's post-call claim with
the complete case's claim, even after refreshing both artifact pins.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_evidence_gate.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-evidence-gate)

### Refund beneficiary conflict

`capital_refund_beneficiary_conflict` uses one artifact for input and output.
Its SHA-256 is `84c7fc751bd9e90cc1d6f353687412203d684b9fe6e5ee0b89542f3c3ec6f83c`
and its Git blob is `a6a8ee9d32e542533d90587b103a8cfae089dc56`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json)

| Case | Branch input | Final `accept-70` envelope |
| --- | --- | --- |
| `original_beneficiary` | [Original beneficiary](../../reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json#/cases/0) | [Acceptance receipt](../../reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json#/cases/0/expected_result) |
| `changed_beneficiary` | [Changed beneficiary](../../reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json#/cases/1) | [`REFUND_ACCEPTANCE_EXCEEDS_OBLIGATION`](../../reference/credit_advance_f04/fixtures/capital_refund_beneficiary_conflict_vectors_v1.json#/cases/1/expected_result) |

Each case links its binding result, 30,000 KRW acceptance, final F03 claim,
frozen F04 claim and shared exposure. The validator rejects exchanged result
pointers and exchanged result envelopes, including when both pins are
refreshed and both claims have zero refund outstanding.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_beneficiary_conflict.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-beneficiary-conflict)

## Refund movement overage

The `capital_refund_movement_overage` input and output pins identify the same
vector. Its SHA-256 is `5d40d2f3de520e2b2d7ea18bbfaaf7b18e01be76f783880c1ee2cf981e74e206`
and its Git blob is `5eb3e37cd5631212525e367590afce1d29474e94`.
Both cases fork from the pinned `distinct_movement` history after the first
5,000 KRW movement. The final reports share source ID
`synthetic-refund-funds-f-2` and movement ID `synthetic-return-movement-f-2`.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json)

| Case | Second report | Outcome | Final snapshots |
| --- | --- | --- | --- |
| `exact_remainder` | [5,000 KRW](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/inputs/observations/funds_distinct) | [`DONE` receipt](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/5/receipt) | [Effect](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/5/effect) · [F03](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/5/settlement) · [F04](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/5/credit) · [Shared exposure](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/5/shared_exposure) |
| `one_krw_over` | [5,001 KRW](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/inputs/observations/funds_over) | [`SECOND_FUNDS_MOVEMENT_REQUIRES_REVIEW`](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/1/expected_result/ok/checkpoints/5/error) | [Effect](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/1/expected_result/ok/checkpoints/5/effect) · [F03](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/1/expected_result/ok/checkpoints/5/settlement) · [F04](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/1/expected_result/ok/checkpoints/5/credit) · [Shared exposure](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json#/cases/1/expected_result/ok/checkpoints/5/shared_exposure) |

The index records six ordered checkpoints per case. The `FUNDS` entries carry
the source ID, movement ID and input pointer. Use `case_id` to select the
branch because both carry the same IDs. The validator rejects crossed final
snapshot pointers even when the two snapshots have identical bytes.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_movement_overage.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-movement-overage)

## Refund after paid payout

`capital_refund_after_paid_payout` pins one vector pack as both input and
output. Its SHA-256 is
`c03696e65e9d6bfe50dda092a418a90a96f47641994ce60395cc499bfc030b30` and its Git
blob is `397c9672fbb7087f97ef4bbad4a287fc5ddff7e1`. The vector pins the
reserved-cash and payout-exposure predecessors, reuses the indexed `PREPARED`
payout refusal as its control, and compares it against a second history that
takes the 9,700 KRW organizer payout through `FIRST_SEND_INTENT`, `STATUS`
(`st-1`), and `FUNDS` (`fn-1`, `mv-out-1`) to `DONE` before submitting the
same full cash refund once.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json) · [Prepared control](../../reference/credit_advance_f04/fixtures/capital_refund_reserved_cash_vectors_v1.json#/cases/1) · [Payout done checkpoint](../../reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6)

| Case | Pool / reserved / available cash (KRW) | Payout effect before and after refund | Refund outcome, F03 and F04 |
| --- | --- | --- | --- |
| `payout_prepared` | 10,000 / 9,700 / 300 | `PREPARED`, unsent, 0 / 0 / 0 confirmed / funds / applied. [Control](../../reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json#/cases/0) | `REFUND_INSUFFICIENT_CONFIRMED_FUNDS`, 10,000 KRW F03 obligation bound with zero mock acceptance, no refund effect, and frozen 6,000 KRW F04 exposure with zero repaid. |
| `payout_done` | 300 / 0 / 300 | `DONE`, sent, 9,700 / 9,700 / 9,700 confirmed / funds / applied on `provider-eff-1`. [Paid history](../../reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json#/cases/1) | Same `REFUND_INSUFFICIENT_CONFIRMED_FUNDS`, same 10,000 KRW F03 obligation with zero mock acceptance, no refund effect, and the same frozen 6,000 KRW F04 exposure with zero repaid. |

Both cases expose `payout_send_receipt`, `payout_observations`, `cash_before`,
`cash_after`, `settlement_claim`, `refund_effect`, `payout_effect`,
`effect_bindings`, `group_bookkeeping`, `credit_claim`, `credit_journal`,
`shared_exposure`, and `handoff`. The validator rejects exchanged observation
pointers and detached packs that swap the two payout histories or cash
breakdowns even after both artifact pins are refreshed and even though
available cash (300 KRW) and the refusal error match. Refund-versus-payout
priority remains `UNDETERMINED` with Astra.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_after_paid_payout.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-after-paid-payout)

## Shared-exposure reconcile completeness gap

`capital_shared_exposure_reconcile_completeness` pins one self-contained
comparison pack as both input and output. Its SHA-256 is
`08acf40e479acd68d9c8b6069d12127e9041f00c1ca17fae40d74dcf1b6a06fe` and its Git
blob is `e09f6d0d9441a1331ec69f040fa5ccc71b5f43d9`. Both claims reuse the R3
setup recipe and the reconcile-freshness synthetic literals (`100,000` KRW
gross, `15,000` KRW advance, `100,000` KRW full refund, explicit caller limit
`100,000` KRW, tolerance `0`) in one caller-supplied shared-exposure group
(`synthetic-completeness-pool`).
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json)

| Case | Subject | Reconcile receipts | Current observation |
| --- | --- | --- | --- |
| `fresh_matched_zero_variance` | `claim-fresh` / `adv-fresh` | Settlement and credit `matched=true` at 4 entries; receipt digest matches current settlement. [Case 0](../../reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/0) | `0` KRW variance (`ZERO`, `within_tolerance=true`), frozen `100,000` KRW face, `15,000` KRW reserved/outstanding. |
| `stale_matched_receipt_gap` | `claim-stale` / `adv-stale` | Pre-refund settlement and credit `matched=true` at 4 entries; later full-gross `bind_refund` moves settlement to 5 entries and a new digest. [Case 1](../../reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/1) | `-100,000` KRW variance (`NEGATIVE`, `within_tolerance=false`, refund component `NOT_BOUND`), unchanged frozen `100,000` KRW face and `15,000` KRW reserved/outstanding. |
| `group_counts_both_claims_once` | `synthetic-completeness-pool` | Caller-supplied group over both drawn advances under explicit `limit=100,000`. [Case 2](../../reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/2) | `claim_count=2`, `advance_count=2`, `group_open_face=200,000`, `group_reserved_open=30,000`, `group_outstanding_exposure=30,000`, `within_limit=true`. |

Cases 0 and 1 expose `settlement_receipt`, `credit_receipt`,
`settlement_variance`, `settlement_claim`, `credit_claim`, and
`credit_journal`; Case 2 exposes `shared_exposure`. Both claims carry
`matched=true` process-local reconcile receipts, yet a diagnostic sum taken
only over matched rows (`0`) is distinguishable from the full-group
observation and does not establish group reconciliation completeness. The
validator rejects crossed result/variance pointers and a detached pack that
substitutes a matched zero-variance claim for the stale post-refund claim even
after both artifact pins are refreshed. Currentness, completeness and
refund-component semantics remain `NOT_BOUND` with `repair=NONE`; owners
remain Astra / payment provider / User/legal.
[Replay verifier](../../reference/credit_advance_f04/test_capital_shared_exposure_reconcile_completeness.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-shared-exposure-reconcile-completeness-gap)

## Refund after resale exposure

`capital_refund_after_resale_exposure` pins one self-contained comparison pack
as both input and output. Its SHA-256 is
`554552e304cd7e4785619133629f0d095ad1371e5c7a271a72cdeecac0e2379d` and its Git
blob is `5dd1ceb6e43b4fb64845095140044e2b3dd6ab01`. The pack composes two
distinct pinned mock histories: original `claim-1` (`10,001` KRW, undistributed,
backing a `10,000` KRW F04 draw, followed by a `4,000` KRW `REQUESTER` refund
and `1,500` KRW mock cancellation acceptance after resale transfer `transfer-1`
moves `issue-1` to `buyer-2`) and separate resale settlement `settle-resale`
(`12,000` KRW committed and distributed `11,880` / `120`).
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_after_resale_exposure_vectors_v1.json)

| Case | Input fragment | Complete result fragment | Checkpoints (`0`–`8`) |
| --- | --- | --- | --- |
| `post-resale-refund` | `#/cases/0` | `#/cases/0/expected_result` | `offer`, `approve`, `bind_settlement`, `draw`, `commit`, `accept`, `distribute`, `bind_refund`, `observe_mock_cancel_acceptance` |

Ownership evidence is copied from the pinned step-17 transfer receipt
(`commerce_refund_after_resale_transfer_receipts_v1.json#/cases/0/steps/17/receipt`,
`listing.listing_id="list-1"`, `listing.settlement_id=null`,
`listing.settlement_gate="UNBOUND"`), never from the diagnostic snapshot dump.
`settlement_link` and `characterizations` record resale-settlement linkage,
refund-versus-ownership, resale-distribution-versus-original-refund, and
refund-credit netting as Class B `NOT_BOUND` with `repair=NONE` and no chosen
value. The validator verifies all five source pins, all six pinned receipt
associations, undistributed `claim-1` parity, full `settle-resale`
distribution, and `NOT_BOUND` Class B status, rejecting swapped commit/distribute
pointers, diagnostic-snapshot ownership pointers, and distributed `claim-1`
substitutions.
[Replay verifier](../../reference/credit_advance_f04/test_capital_refund_after_resale_exposure.py) · [Field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-after-resale-exposure)

## Read-only consumption

Run this inline Python from the repository root; it reads existing files only.
There is no new CLI, subprocess client, endpoint or runtime:

```python
import hashlib, json
from pathlib import Path

root = Path('.')
index = json.loads((root / 'docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json').read_text())
pack = next(p for p in index['packs'] if p['id'] == 'capital_refusal')
raw = (root / pack['input']['path']).read_bytes()
assert hashlib.sha256(raw).hexdigest() == pack['input']['sha256']
case = json.loads(raw)['cases'][0]
print(case['case_id'], case['keywords'], case['expected_error'])
```

This example identifies pinned evidence; it establishes no consumer acceptance
or execution authority. Run the focused standard-library validator with:

```sh
python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py
```

## Limits and remaining gates

Original source-informed Class B limitations remain. Frozen faces are not
revalued by refunds, distribution or acceptance. Refund obligations, recovery,
PG adjustment and credit repayment are separate; no netting mechanics are
introduced. Shared exposure checks agreement on same-claim binding fields,
counts capacity once per distinct claim, and requires an explicit
caller-supplied synthetic limit. The caller supplies group membership, selects
the checkpoints and establishes their freshness. Caller labels do not bind legal debtors. Tolerance/limit
success grants no authority. Observations and refund components remain
`NOT_BOUND`, `repair=NONE`, fail-closed and non-mutating.

External `kix-capital` acceptance remains **UNVERIFIED**. Product limits remain
**UNDETERMINED—Astra** and legal responsibility **UNDETERMINED—User/legal**.
The refund identity entry extends the original seven-family inventory. The
producer implementations, previous packs and supporting fixtures retain their original bytes.
No new policy, protocol behavior, durable recovery, real
funds/PG/bank/KYC, public endpoints, Sui testnet/mainnet, storage engine,
coin/TIX, secrets or production runtime is introduced or tested.
A2 non-author exact-head review and exact-head KTX/KIX CI remain supervisor
delivery gates. Local validation is not merge authorization.

## Capital default sibling reads

[Three T2 checkpoints](../../reference/credit_advance_f04/fixtures/capital_default_sibling_reads_vectors_v1.json)
each index three advance reads, one claim read and one caller projection.
The [replay verifier](../../reference/credit_advance_f04/test_capital_default_sibling_reads.py)
checks history positions 0, 1 and 9 and repeats the last reads after the
historical default receipt at position 10. See the
[field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-default-sibling-reads)
for the caller-supplied membership and capacity calculation. Group queries remain NOT_BOUND.

## Capital default and partial repayment order

The [replay test](../../reference/credit_advance_f04/test_capital_default_repayment_order.py)
checks the [T2-derived inputs](../../reference/credit_advance_f04/fixtures/capital_default_repayment_order_v1.json)
against [receipts, current snapshots and restore checks](../../reference/credit_advance_f04/fixtures/capital_default_repayment_order_vectors_v1.json).
Both histories retain the full reservation. Only D1 reduces group exposure
by 20,000 KRW. The [field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-default-and-partial-repayment-order)
explains the read boundaries and the synthetic limit.

## Capital equal member substitution

The [comparison pack](../../reference/credit_advance_f04/fixtures/capital_equal_member_substitution_vectors_v1.json)
pairs `first_only` and `second_only` with a `full` control. The
[replay](../../reference/credit_advance_f04/test_capital_equal_member_substitution.py)
checks the S6 checkpoint and each caller-supplied member reference. See the
[field guide](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-equal-member-substitution)
for the identical singleton totals and distinct advance IDs.

## Sibling draw identity

For [R4 and R5](ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-sibling-draw-identity),
follow each [request](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_v1.json)
to its [receipt and checkpoint](../../reference/credit_advance_f04/fixtures/capital_sibling_draw_identity_vectors_v1.json).
Each scenario has ten setup operations, two draws, two replays and five snapshots.
Replay with [CapitalSiblingDrawIdentityTests.test_complete_history_vectors](../../reference/credit_advance_f04/test_capital_sibling_draw_identity.py).
Cross-advance uniqueness remains UNDETERMINED (JunTae).
