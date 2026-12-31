"""Offline companion navigation checks; existing suites own economic replay.

No fixture writes, subprocesses, consumer calls, or imported TestCase classes.
Detached byte readers exercise pin and association validation independently.
"""
from __future__ import annotations

import ast
import copy
import hashlib
from pathlib import Path
import re
import sys
import unittest

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from credit_fixture import decode_json, exact_fields, FixtureError
from settlement_credit_boundary_vectors import canonical

ROOT = Path(__file__).resolve().parents[2]
INDEX = 'docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json'
GUIDE = 'docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md'
CONTRACT = 'docs/contracts/CREDIT_ADVANCE_F04.md'
BASE = 'reference/credit_advance_f04/'
FIXTURES = BASE + 'fixtures/'
COMMERCE_RECEIPTS = 'reference/booking_resale_admission/fixtures/commerce_linked_refund_receipts_v1.json'
COMMERCE_RECEIPTS_SHA256 = '7181761ec5533cf1a9aab450f4a7f3d32ed6c467713c8d532ceff24a89908839'
RESALE_SDK_VECTORS = 'sdk/conformance/vectors/commerce-fixture-tuple.vectors.json'
RESALE_JOURNEY_RECEIPTS = 'reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json'
RESALE_JOURNEY_INPUT = 'reference/booking_resale_admission/fixtures/commerce_journey_conformance_v1.json'
RESALE_SOURCE_PINS = (
    (RESALE_SDK_VECTORS, 'c9fbeee6a04da371dd054a325c9435a401b9694a1619ac9939de38f257495e22'),
    (RESALE_JOURNEY_RECEIPTS, '6819d46a7b86e1a16bae83be90666560bb45aa66d3d6f0d5e050e03e7a952998'),
    (RESALE_JOURNEY_INPUT, 'f9555d84790b91eafe74c71453a2dbd301fae43566a5f0a3a47e19059151e9cc'),
)
DRAW_RESTORE_FAMILY = 'capital_draw_restore_checkpoints'
L1_VECTORS = FIXTURES + 'capital_later_statement_vectors_v1.json'
L1_SOURCE_PINS = (
    (FIXTURES + 'capital_later_statement_v1.json', '1d0e7e806258b3bdaca08da0d4486fcdaf119fdb41470ac48f4df4602821ae4b'),
    (L1_VECTORS, '8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317'),
)
DRAW_RESTORE_CHECKPOINTS = {
    'capture': '/setup_results/2',
    'commit': '/setup_results/3',
    'statement-later': '/history/2',
}
FREE_PAID_FAMILY = 'capital_free_paid_claim_boundary'
REFUND_MOVEMENT_FAMILY = 'capital_refund_movement_identity'
REFUND_OVERAGE_FAMILY = 'capital_refund_movement_overage'
REFUND_OVERAGE_VECTORS = 'capital_refund_movement_overage_vectors_v1.json'
CROSS_PAYEE_FAMILY = 'capital_cross_payee_movement'
OVERLAPPING_REFUNDS_FAMILY = 'capital_overlapping_line_refunds'
REFUND_LEG_ORDER_FAMILY = 'capital_refund_leg_order'
REFUND_LEG_ORDER_VECTORS = 'capital_refund_leg_order_vectors_v1.json'
REFUND_EVIDENCE_GATE_FAMILY = 'capital_refund_evidence_gate'
REFUND_EVIDENCE_GATE_VECTORS = 'capital_refund_evidence_gate_vectors_v1.json'
REFUND_EVIDENCE_GATE_CASES = (
    'omit_CONFIRMED_ORIGINAL_PAYMENTS', 'omit_CURRENT_LINE_RIGHT_STATE', 'omit_REFUND_POLICY_AUTHORITY',
    'omit_UNRESOLVED_REFUND_RESERVATIONS', 'omit_CURRENT_PROVIDER_REFUNDABLE_CAPACITY', 'complete',
)
REFUND_BENEFICIARY_CONFLICT_FAMILY = 'capital_refund_beneficiary_conflict'
REFUND_BENEFICIARY_CONFLICT_VECTORS = 'capital_refund_beneficiary_conflict_vectors_v1.json'
COMPETING_DRAW_FAMILY = 'capital_competing_draw_order'
REOBSERVED_COMMIT_FAMILY = 'capital_reobserved_commit_movement'
REOBSERVED_COMMIT_VECTORS = 'capital_reobserved_commit_movement_vectors_v1.json'
STATEMENT_MOVEMENT_SCOPE_FAMILY = 'capital_statement_movement_scope'
STATEMENT_MOVEMENT_SCOPE_VECTORS = 'capital_statement_movement_scope_vectors_v1.json'
STATEMENT_MOVEMENT_SCOPE_SOURCE_PINS = (
    (FIXTURES + 'capital_cross_claim_history_v1.json', '60d6625b602743f0d4ee6a6a3f0bc7b7d9ed33f9604fdca69af51d45190e5d41'),
    (FIXTURES + REOBSERVED_COMMIT_VECTORS, '93c923fbd2798a9be0eeaf2a95d3188cb011993b5d5542c891f91a994bf0ac44'),
)
DEFAULT_ORDER_FAMILY = 'capital_default_repayment_order'
DEFAULT_SIBLING_FAMILY = 'capital_default_sibling_reads'
DEFAULT_SIBLING_VECTORS = 'capital_default_sibling_reads_vectors_v1.json'
SIBLING_DRAW_FAMILY = 'capital_sibling_draw_reads'
SIBLING_DRAW_VECTORS = 'capital_sibling_draw_reads_vectors_v1.json'
PAYOUT_DISTRIBUTION_GATE_FAMILY = 'capital_payout_distribution_gate'
PAYOUT_DISTRIBUTION_GATE_VECTORS = 'capital_payout_distribution_gate_vectors_v1.json'
PAYOUT_EXPOSURE_VECTORS = FIXTURES + 'capital_payout_exposure_vectors_v1.json'
PAYOUT_DISTRIBUTION_GATE_SOURCE_PINS = (
    (PAYOUT_EXPOSURE_VECTORS, '72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05'),
)
PAYOUT_DRAW_CHECKPOINT = PAYOUT_EXPOSURE_VECTORS + '#/cases/0/expected_result/ok/checkpoints/0'
REFUND_RESERVED_CASH_FAMILY = 'capital_refund_reserved_cash'
REFUND_RESERVED_CASH_VECTORS = 'capital_refund_reserved_cash_vectors_v1.json'
PAYOUT_DISTRIBUTION_VECTORS = FIXTURES + PAYOUT_DISTRIBUTION_GATE_VECTORS
REFUND_EFFECT_VECTORS = FIXTURES + 'capital_refund_effect_checkpoints_vectors_v1.json'
REFUND_RESERVED_CASH_SOURCE_PINS = (
    (PAYOUT_DISTRIBUTION_VECTORS, '5ba6f454aaf7113d319d4ced0d97a769e57effc6c9d0f3424d262b367135943e'),
    *PAYOUT_DISTRIBUTION_GATE_SOURCE_PINS,
    (REFUND_EFFECT_VECTORS, '35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2'),
)
REFUND_RESERVED_CASH_CHECKPOINTS = {
    'distributed_completion': PAYOUT_DISTRIBUTION_VECTORS + '#/cases/1',
    'drawn': PAYOUT_DRAW_CHECKPOINT,
    'refund_intent': REFUND_EFFECT_VECTORS + '#/cases/0/expected_result/ok/checkpoints/1',
}
REFUND_AFTER_PAID_PAYOUT_FAMILY = 'capital_refund_after_paid_payout'
REFUND_AFTER_PAID_PAYOUT_VECTORS = 'capital_refund_after_paid_payout_vectors_v1.json'
REFUND_RESERVED_CASH_PATH = FIXTURES + REFUND_RESERVED_CASH_VECTORS
REFUND_AFTER_PAID_PAYOUT_SOURCE_PINS = (
    (REFUND_RESERVED_CASH_PATH, 'ae7c2bad6d8c899b371a1c8055b4e846ab3c56d9177c47ba788f01083200334d'),
    *PAYOUT_DISTRIBUTION_GATE_SOURCE_PINS,
)
REFUND_AFTER_PAID_PAYOUT_CHECKPOINTS = {
    'prepared_control': REFUND_RESERVED_CASH_PATH + '#/cases/1',
    'drawn': PAYOUT_DRAW_CHECKPOINT,
    'payout_done': PAYOUT_EXPOSURE_VECTORS + '#/cases/0/expected_result/ok/checkpoints/6',
}
SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY = 'capital_shared_exposure_reconcile_completeness'
SHARED_EXPOSURE_RECONCILE_COMPLETENESS_VECTORS = (
    'capital_shared_exposure_reconcile_completeness_vectors_v1.json'
)
SHARED_EXPOSURE_RECONCILE_COMPLETENESS_SOURCE_PINS = (
    (FIXTURES + 'capital_operation_replay_v1.json',
     '831125251e5e0b1767cda4dba444f2c6d391403ba975ef05f17b475eeb124599'),
    (FIXTURES + 'capital_reconcile_freshness_v1.json',
     'f5a59872cb5c5a72028df4803666b990e86eb615f853db37c4a2267530b1d035'),
    (FIXTURES + 'settlement_variance_v1.json',
     'f2db31f337bc44d5931e97f0e5c57d529e8f1f444339366b50178c304df38b76'),
    (FIXTURES + 'shared_exposure_v1.json',
     'cdb001701376c02cd3515bcdd939193922c960bdcaebf80ca8d3f0d7732c1c03'),
    (BASE + 'settlement_variance.py',
     'af5db942825f8268bde42142d343454bca3e0bb43ca417fdfb86d590e347005d'),
    (BASE + 'shared_exposure.py',
     'd2cb1411d1d8e68dcde7d70eec8891b64e6e999ae98228fc017625bf8a07e955'),
    ('reference/settlement_f01_f03/settlement_fsm.py',
     '94576ce74cf7b31e23d04beaee43e3749b959913d4f9fd4055420eff32c98b47'),
    (BASE + 'credit_fsm.py',
     'e8c0a76ff92131f7760f759009c4df622678743f073996818a8822b7657cb3e7'),
)
REFUND_AFTER_RESALE_EXPOSURE_FAMILY = 'capital_refund_after_resale_exposure'
REFUND_AFTER_RESALE_EXPOSURE_VECTORS = (
    'capital_refund_after_resale_exposure_vectors_v1.json'
)
RART_RECEIPTS = 'reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_receipts_v1.json'
RART_INPUTS = 'reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_inputs_v1.json'
REFUND_AFTER_RESALE_EXPOSURE_SOURCE_PINS = (
    (RART_RECEIPTS, '8b956b94cafdb46baf9dea4354eb06a97ee1ca7c00ad368af284d0f765dfa9cc'),
    (RART_INPUTS, 'fcc3d7b4db796e221a32efff09001bd7c0c8eec4201564d69639f75ae449d425'),
    (RESALE_JOURNEY_RECEIPTS, '6819d46a7b86e1a16bae83be90666560bb45aa66d3d6f0d5e050e03e7a952998'),
    (RESALE_JOURNEY_INPUT, 'f9555d84790b91eafe74c71453a2dbd301fae43566a5f0a3a47e19059151e9cc'),
    (RESALE_SDK_VECTORS, 'c9fbeee6a04da371dd054a325c9435a401b9694a1619ac9939de38f257495e22'),
)
REFUND_AFTER_RESALE_EXPOSURE_RECEIPT_REFS = {
    'original_commit': RART_RECEIPTS + '#/cases/0/steps/9/receipt',
    'ownership_transfer': RART_RECEIPTS + '#/cases/0/steps/17/receipt',
    'original_bind_refund': RART_RECEIPTS + '#/cases/0/steps/18/receipt',
    'original_mock_acceptance': RART_RECEIPTS + '#/cases/0/steps/19/receipt',
    'resale_commit': RESALE_JOURNEY_RECEIPTS + '#/steps/23/receipt',
    'resale_distribute': RESALE_JOURNEY_RECEIPTS + '#/steps/25/receipt',
}
REFUND_AFTER_RESALE_EXPOSURE_STEPS = (
    'offer', 'approve', 'bind_settlement', 'draw', 'commit', 'accept',
    'distribute', 'bind_refund', 'observe_mock_cancel_acceptance',
)
DISTRIBUTION_REPLAY_FAMILY = 'capital_distribution_receipt_replay'
DISTRIBUTION_REPLAY_VECTORS = 'capital_distribution_receipt_replay_vectors_v1.json'
OFFER_CUT_FAMILY = 'capital_offer_distribution_cut'
OFFER_CUT_VECTORS = 'capital_offer_distribution_cut_vectors_v1.json'
FROZEN_FACE_FAMILY = 'capital_frozen_face_after_close'
FROZEN_FACE_VECTORS = 'capital_frozen_face_after_close_vectors_v1.json'
FROZEN_FACE_SOURCE_PINS = (
    (FIXTURES + OFFER_CUT_VECTORS, '5fb44a042161ccc37428964b35f6491b221befbfaadd5e7adcc1c9c31c560516'),
    *L1_SOURCE_PINS,
)
FROZEN_FACE_CHECKPOINT = FIXTURES + OFFER_CUT_VECTORS + '#/cases/0/after'
FROZEN_FACE_RECEIPTS = {
    'original_commit_face': L1_VECTORS + '#/scenarios/0/setup_results/3/result/ok',
    'later_distribution_face': L1_VECTORS + '#/scenarios/0/history/0/result/ok',
}
PAID_GROUP_CLAIM_FAMILY = 'capital_paid_group_claim_source'
PAID_GROUP_CLAIM_VECTORS = 'capital_paid_group_claim_source_vectors_v1.json'
PAID_GROUP_CLAIM_CASES = (('commit_group_a', 'group-a'), ('commit_group_b', 'group-b'))
PAID_GROUP_ORDER_ID = 'order-capital-paid-groups'
CROSS_GROUP_CAPTURE_FAMILY = 'capital_cross_group_capture_id'
CROSS_GROUP_CAPTURE_VECTORS = 'capital_cross_group_capture_id_vectors_v1.json'
CROSS_GROUP_CAPTURE_CASE = 'reuse_capture_id_across_groups'
CROSS_GROUP_CAPTURE_SOURCE_PINS = (
    (FIXTURES + PAID_GROUP_CLAIM_VECTORS, '00f80709707adc83dc802ef2c1e71ebaa26077c07068ec94ca92e38d8cd236e1'),
)
DISCOUNTED_LINE_VECTORS = FIXTURES + 'capital_discounted_line_refund_vectors_v1.json'
DISCOUNTED_LINE_SOURCE_PINS = (
    ('reference/economics/fixtures/bundle_order.json', '48171a8c2a9241c136d6559c0fcc02fd004fe36ad105b802a8950c12463469e6'),
    (FIXTURES + 'economics_credit_consumer_v1.json', '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'),
    (DISCOUNTED_LINE_VECTORS, '230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8'),
)
FREE_ORDER_INPUT = 'reference/economics/fixtures/free_order.json'
PAID_ORDER_INPUT = 'reference/economics/fixtures/multi_asset_order.json'
FREE_PAID_SOURCE_PINS = (
    (FREE_ORDER_INPUT, '42746ec51145f79f245af76be42090af92e3c632dcb5fc39ca366b9d2520b999'),
    (PAID_ORDER_INPUT, '8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2'),
    (FIXTURES + 'economics_credit_consumer_v1.json', '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'),
)
PAID_GROUP_CLAIM_SOURCE_PINS = (
    (PAID_ORDER_INPUT, '8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2'),
    (FIXTURES + 'economics_credit_consumer_v1.json', '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'),
)
FREE_PAID_GROUPS = {
    'free_created': (FREE_ORDER_INPUT, 'group-1'),
    'paid_drawn': (PAID_ORDER_INPUT, 'group-krw'),
    'free_settlement_refused': (FREE_ORDER_INPUT, 'group-1'),
    'free_refund_refused': (FREE_ORDER_INPUT, 'group-1'),
}
ASSET_GROUP_REFUND_FAMILY = 'capital_refund_by_asset_group'
ASSET_CLAIM_VECTORS = FIXTURES + 'capital_asset_claim_isolation_vectors_v1.json'
ASSET_GROUP_REFUND_SOURCE_PINS = (
    (PAID_ORDER_INPUT, '8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2'),
    (FIXTURES + 'economics_credit_consumer_v1.json', '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'),
    (ASSET_CLAIM_VECTORS, 'feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2'),
    (FIXTURES + 'capital_refund_effect_checkpoints_vectors_v1.json',
     '35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2'),
)
SELF_CONTAINED_SHAPES = {'self_contained_refusals', 'self_contained_comparisons'}
# Independent fixed family/path, scenario/case identity and section-count inventory.
PACKS = (
    ('settlement_credit_boundary', 'ordered_steps', 'settlement_credit_boundary_v1.json', 'settlement_credit_boundary_vectors_v1.json',
     'test_settlement_credit_boundary.py', 'SettlementCreditBoundaryTests.test_vector_pack_replays_exactly',
     'Existing coverage mapped before adding tests (AGENTS.md §7)',
     ('S1_captured_face_no_derivation', 'S2_committed_face_no_derivation', 'S3_face_snapshot_frozen_and_stable_view_claim', 'S4_refund_obligation_partial_acceptance', 'S5_shared_exposure_two_advances', 'S6_reconciliation_gap_reported_no_repair'), ((0, 14), (0, 12), (0, 18), (0, 14), (0, 23), (0, 17))),
    ('economics_credit_consumer', 'scenario_inputs', 'economics_credit_consumer_v1.json', 'economics_credit_consumer_vectors_v1.json',
     'test_economics_credit_consumer_vectors.py', 'EconomicsCreditConsumerTests.test_public_snapshot_bytes_and_pins',
     'Histories and consumer example',
     ('P_partial_requester', 'F_full_before_distribution', 'FD_full_after_distribution'), ((0, 0), (0, 0), (0, 0))),
    ('capital_refusal', 'self_contained_refusals', 'capital_refusal_vectors_v1.json', 'capital_refusal_vectors_v1.json',
     'test_capital_refusal_vectors.py', 'CapitalRefusalVectorTests.test_rejections_match_and_preserve_inputs',
     'Capital companion rejection vectors',
     ('V01_tolerance_omitted', 'V02_tolerance_true', 'V03_tolerance_false', 'V04_tolerance_negative', 'V05_tolerance_integer_float', 'V06_tolerance_fraction', 'V07_tolerance_string', 'V08_tolerance_null', 'V09_claim_mismatch', 'V10_trade_mismatch', 'V11_currency_mismatch', 'V12_unfrozen', 'V13_missing_obligations', 'V14_settlement_provenance', 'V15_cash_float', 'V16_outstanding_bool', 'V17_credit_provenance', 'V18_negative_face', 'E01_limit_omitted', 'E02_limit_true', 'E03_limit_false', 'E04_limit_negative', 'E05_limit_integer_float', 'E06_limit_fraction', 'E07_limit_string', 'E08_limit_null', 'E09_reserved_conflict', 'E10_trade_conflict', 'E11_face_conflict', 'E12_currency_conflict', 'E13_unfrozen', 'E14_pre_draw', 'E15_missing_outstanding', 'E16_provenance', 'E17_ledger', 'E18_outstanding_bool', 'E19_negative_drawn', 'E20_repaid_float', 'E21_face_overflow', 'E22_exposure_arithmetic', 'E23_capacity_arithmetic', 'E24_phase', 'E25_advance_label', 'E26_duplicate_advance', 'E27_empty_views', 'E28_group_empty', 'E29_group_space', 'E30_group_integer', 'E31_group_bool', 'E32_group_null', 'E33_non_list'), ()),
    ('capital_operation_replay', 'setup_and_history', 'capital_operation_replay_v1.json', 'capital_operation_replay_vectors_v1.json',
     'test_capital_operation_replay_vectors.py', 'CapitalOperationReplayVectorTests.test_complete_history_vectors',
     'Capital operation replay vectors',
     ('R1_note_identity_and_historical_receipts', 'R2_repayment_sequence_refusals', 'R3_reconcile_restore_replay'), ((12, 13), (8, 9), (8, 3))),
    ('capital_terminal_capacity', 'setup_and_history', 'capital_terminal_capacity_v1.json', 'capital_terminal_capacity_vectors_v1.json',
     'test_capital_terminal_capacity_vectors.py', 'CapitalTerminalCapacityVectorTests.test_complete_history_vectors',
     'Companion terminal-capacity histories (plan-capital-terminal-capacity-vectors)',
     ('T1_repay_close_capacity_reuse', 'T2_default_retains_capacity'), ((15, 20), (15, 13))),
    ('capital_cross_claim_history', 'setup_and_history', 'capital_cross_claim_history_v1.json', 'capital_cross_claim_history_vectors_v1.json',
     'test_capital_cross_claim_history_vectors.py', 'CapitalCrossClaimHistoryVectorTests.test_complete_history_vectors',
     '2026-11-16 — ordered cross-claim Capital companion history',
     ('H1_two_claims_refund_default',), ((20, 7),)),
    ('capital_refund_composition', 'setup_and_history', 'capital_refund_composition_v1.json', 'capital_refund_composition_vectors_v1.json',
     'test_capital_refund_composition_vectors.py', 'CapitalRefundCompositionVectorTests.test_complete_history_vectors',
     'Refund composition companion (plan-capital-refund-composition-vectors)',
     ('R1_full_refund_after_partial_distribution', 'R2_partial_refunds_summing_to_gross'), ((12, 3), (12, 6))),
    ('capital_refund_identity', 'setup_and_history', 'capital_refund_identity_v1.json', 'capital_refund_identity_vectors_v1.json',
     'test_capital_refund_identity_vectors.py', 'CapitalRefundIdentityVectorTests.test_complete_history_vectors',
     'Capital refund and cancellation-acceptance identity histories',
     ('I1_refund_acceptance_identity',), ((12, 12),)),
    ('capital_reconcile_freshness', 'setup_and_history', 'capital_reconcile_freshness_v1.json', 'capital_reconcile_freshness_vectors_v1.json',
     'test_capital_reconcile_freshness_vectors.py', 'CapitalReconcileFreshnessVectorTests.test_complete_history_vectors',
     'Capital reconcile freshness vectors',
     ('F1_historical_reconcile_current_gap',), ((8, 7),)),
    ('capital_predraw_terminal', 'setup_and_history', 'capital_predraw_terminal_v1.json', 'capital_predraw_terminal_vectors_v1.json',
     'test_capital_predraw_terminal_vectors.py', 'CapitalPredrawTerminalVectorTests.test_complete_history_vectors',
     'Capital pre-draw rejection and cancellation companion (P1)',
     ('P1_reject_cancel_before_draw',), ((7, 13),)),
    ('capital_later_statement', 'setup_and_history', 'capital_later_statement_v1.json', 'capital_later_statement_vectors_v1.json',
     'test_capital_later_statement_vectors.py', 'CapitalLaterStatementVectorTests.test_complete_history_vectors',
     'Capital later settlement statement vectors',
     ('L1_later_statement_after_requester_refund',), ((8, 5),)),
    ('capital_mixed_checkpoint_views', 'self_contained_comparisons',
     'capital_mixed_checkpoint_views_vectors_v1.json', 'capital_mixed_checkpoint_views_vectors_v1.json',
     'test_capital_mixed_checkpoint_views.py', 'CapitalMixedCheckpointViewsTests.test_checkpoint_pairs',
     'Capital mixed-checkpoint views', ('repay_mixed', 'repay_same', 'close_mixed', 'close_same'), ()),
    ('capital_omitted_exposure_members', 'self_contained_comparisons',
     'capital_omitted_exposure_members_vectors_v1.json', 'capital_omitted_exposure_members_vectors_v1.json',
     'test_capital_omitted_exposure_members.py', 'CapitalOmittedExposureMembersTests.test_membership_pairs',
     'Capital omitted exposure members', ('e1_full', 'e1_omit_second', 'e2_full', 'e2_omit_second'), ()),
    ('capital_payee_order_recovery', 'self_contained_comparisons',
     'capital_payee_order_recovery_vectors_v1.json', 'capital_payee_order_recovery_vectors_v1.json',
     'test_capital_payee_order_recovery.py', 'CapitalPayeeOrderRecoveryTests.test_order_pair',
     'Capital payee order recovery', ('r1_fee_first', 'r1_residual_first'), ()),
    ('capital_offsetting_claim_gaps', 'self_contained_comparisons',
     'capital_offsetting_claim_gaps_vectors_v1.json', 'capital_offsetting_claim_gaps_vectors_v1.json',
     'test_capital_offsetting_claim_gaps.py', 'CapitalOffsettingClaimGapsTests.test_claim_pair',
     'Capital offsetting claim gaps', ('v4_claim_gap', 'v6_claim_gap'), ()),
    ('capital_commerce_refund_checkpoints', 'self_contained_comparisons',
     'capital_commerce_refund_checkpoints_vectors_v1.json', 'capital_commerce_refund_checkpoints_vectors_v1.json',
     'test_capital_commerce_refund_checkpoints.py', 'CapitalCommerceRefundCheckpointTests.test_checkpoint_replay',
     'Capital commerce refund checkpoints', ('commit', 'bind-refund', 'observe-mock-acceptance'), ()),
    ('capital_overlapping_exposure_groups', 'self_contained_comparisons',
     'capital_overlapping_exposure_groups_vectors_v1.json', 'capital_overlapping_exposure_groups_vectors_v1.json',
     'test_capital_overlapping_exposure_groups.py', 'CapitalOverlappingExposureGroupsTests.test_overlapping_groups',
     'Capital overlapping exposure groups', ('e3_ab', 'e3_bc', 'e3_abc', 'e3_duplicate_b'), ()),
    ('capital_resale_distribution_checkpoints', 'self_contained_comparisons',
     'capital_resale_distribution_checkpoints_vectors_v1.json', 'capital_resale_distribution_checkpoints_vectors_v1.json',
     'test_capital_resale_distribution_checkpoints.py', 'CapitalResaleDistributionCheckpointTests.test_checkpoint_replay',
     'Capital resale distribution checkpoints', ('settle-resale-commit', 'accept-A', 'distribute-resale'), ()),
    ('capital_group_sum_boundary', 'self_contained_comparisons',
     'capital_group_sum_boundary_vectors_v1.json', 'capital_group_sum_boundary_vectors_v1.json',
     'test_capital_group_sum_boundary.py', 'CapitalGroupSumBoundaryTests.test_group_sum_boundary',
     'Capital group sum boundary', ('at_total', 'one_below', 'single_view_overflow'), ()),
    ('capital_draw_refusal_after_restore', 'self_contained_comparisons',
     'capital_draw_refusal_after_restore_vectors_v1.json', 'capital_draw_refusal_after_restore_vectors_v1.json',
     'test_capital_draw_refusal_after_restore.py', 'CapitalDrawRefusalAfterRestoreTests.test_draw_refusal_pair',
     'Capital draw refusal after restore', ('original', 'restored'), ()),
    ('capital_equal_gross_claim_binding', 'self_contained_comparisons',
     'capital_equal_gross_claim_binding_vectors_v1.json', 'capital_equal_gross_claim_binding_vectors_v1.json',
     'test_capital_equal_gross_claim_binding.py', 'CapitalEqualGrossClaimBindingTests.test_equal_gross_claim_binding',
     'Capital equal-gross claim binding', ('matching', 'crossed'), ()),
    ('capital_refund_versus_repayment', 'self_contained_comparisons',
     'capital_refund_versus_repayment_vectors_v1.json', 'capital_refund_versus_repayment_vectors_v1.json',
     'test_capital_refund_versus_repayment.py', 'CapitalRefundVersusRepaymentTests.test_refund_versus_repayment',
     'Capital refund versus repayment', ('mock_acceptance', 'repayment_note'), ()),
    ('capital_statement_component_identity', 'self_contained_comparisons',
     'capital_statement_component_identity_vectors_v1.json', 'capital_statement_component_identity_vectors_v1.json',
     'test_capital_statement_component_identity.py', 'CapitalStatementComponentIdentityTests.test_statement_component_identity',
     'Capital statement component identity', ('fee', 'held'), ()),
    ('capital_split_capture_claim', 'self_contained_comparisons',
     'capital_split_capture_claim_vectors_v1.json', 'capital_split_capture_claim_vectors_v1.json',
     'test_capital_split_capture_claim.py', 'CapitalSplitCaptureClaimTests.test_split_capture_claim',
     'Capital split capture claim', ('second_unknown', 'second_confirmed'), ()),
    ('capital_payout_exposure', 'self_contained_comparisons',
     'capital_payout_exposure_vectors_v1.json', 'capital_payout_exposure_vectors_v1.json',
     'test_capital_payout_exposure.py', 'CapitalPayoutExposureTests.test_payout_exposure',
     'Capital payout exposure', ('status_first', 'funds_first'), ()),
    ('capital_asset_claim_isolation', 'self_contained_comparisons',
     'capital_asset_claim_isolation_vectors_v1.json', 'capital_asset_claim_isolation_vectors_v1.json',
     'test_capital_asset_claim_isolation.py', 'CapitalAssetClaimIsolationTests.test_asset_claim_isolation',
     'Capital asset claim isolation', ('krw_drawn', 'token_settlement_refused'), ()),
    ('capital_refund_effect_checkpoints', 'self_contained_comparisons',
     'capital_refund_effect_checkpoints_vectors_v1.json', 'capital_refund_effect_checkpoints_vectors_v1.json',
     'test_capital_refund_effect_checkpoints.py', 'CapitalRefundEffectCheckpointTests.test_refund_effect_checkpoints',
     'Capital refund effect checkpoints', ('acceptance_first', 'effect_first'), ()),
    ('capital_discounted_line_refund', 'self_contained_comparisons',
     'capital_discounted_line_refund_vectors_v1.json', 'capital_discounted_line_refund_vectors_v1.json',
     'test_capital_discounted_line_refund.py', 'CapitalDiscountedLineRefundTests.test_discounted_line_refund',
     'Capital discounted line refund', ('quoted', 'captures_confirmed', 'committed', 'drawn', 'refund_bound'), ()),
    (DRAW_RESTORE_FAMILY, 'self_contained_comparisons',
     'capital_draw_restore_checkpoints_vectors_v1.json', 'capital_draw_restore_checkpoints_vectors_v1.json',
     'test_capital_draw_restore_checkpoints.py', 'CapitalDrawRestoreCheckpointTests.test_draw_restore_checkpoints',
     'Capital draw restore checkpoints', ('capture', 'commit', 'statement-later'), ()),
    (FREE_PAID_FAMILY, 'self_contained_comparisons',
     'capital_free_paid_claim_boundary_vectors_v1.json', 'capital_free_paid_claim_boundary_vectors_v1.json',
     'test_capital_free_paid_claim_boundary.py', 'CapitalFreePaidClaimBoundaryTests.test_free_paid_claim_boundary',
     'Capital free/paid claim boundary',
     ('free_created', 'paid_drawn', 'free_settlement_refused', 'free_refund_refused'), ()),
    ('capital_fully_held_statement', 'self_contained_comparisons',
     'capital_fully_held_statement_vectors_v1.json', 'capital_fully_held_statement_vectors_v1.json',
     'test_capital_fully_held_statement.py', 'CapitalFullyHeldStatementTests.test_fully_held_statement',
     'Capital fully held statement', ('all_cash', 'fully_held'), ()),
    ('capital_split_refund_movements', 'self_contained_comparisons',
     'capital_split_refund_movements_vectors_v1.json', 'capital_split_refund_movements_vectors_v1.json',
     'test_capital_split_refund_movements.py', 'CapitalSplitRefundMovementsTests.test_split_refund_movements',
     'Capital split refund movements', ('acceptance_first_split',), ()),
    (REFUND_MOVEMENT_FAMILY, 'self_contained_comparisons',
     'capital_refund_movement_identity_vectors_v1.json', 'capital_refund_movement_identity_vectors_v1.json',
     'test_capital_refund_movement_identity.py', 'CapitalRefundMovementIdentityTests.test_refund_movement_identity',
     'Capital refund movement identity', ('reused_movement', 'distinct_movement'), ()),
    ('capital_payout_conflict_exposure', 'self_contained_comparisons',
     'capital_payout_conflict_exposure_vectors_v1.json', 'capital_payout_conflict_exposure_vectors_v1.json',
     'test_capital_payout_conflict_exposure.py', 'CapitalPayoutConflictExposureTests.test_payout_conflict_exposure',
     'Capital payout conflict exposure', ('funds_first', 'fence_first'), ()),
    (CROSS_PAYEE_FAMILY, 'self_contained_comparisons',
     'capital_cross_payee_movement_vectors_v1.json', 'capital_cross_payee_movement_vectors_v1.json',
     'test_capital_cross_payee_movement.py', 'CapitalCrossPayeeMovementTests.test_cross_payee_movement',
     'Capital cross-payee movement', ('reused_movement', 'distinct_movement'), ()),
    (OVERLAPPING_REFUNDS_FAMILY, 'self_contained_comparisons',
     'capital_overlapping_line_refunds_vectors_v1.json', 'capital_overlapping_line_refunds_vectors_v1.json',
     'test_capital_overlapping_line_refunds.py', 'CapitalOverlappingLineRefundTests.test_overlapping_line_refunds',
     'Capital overlapping line refunds', ('overlap_refused', 'line_b_bound'), ()),
    (ASSET_GROUP_REFUND_FAMILY, 'self_contained_comparisons',
     'capital_refund_by_asset_group_vectors_v1.json', 'capital_refund_by_asset_group_vectors_v1.json',
     'test_capital_refund_by_asset_group.py', 'CapitalRefundByAssetGroupTests.test_refund_by_asset_group',
     'Capital refund by asset group', ('token_refund_refused', 'krw_refund_bound'), ()),
    (COMPETING_DRAW_FAMILY, 'self_contained_comparisons',
     'capital_competing_draw_order_vectors_v1.json', 'capital_competing_draw_order_vectors_v1.json',
     'test_capital_competing_draw_order.py', 'CapitalCompetingDrawOrderTests.test_competing_draw_order',
     'Capital competing draw order', ('a_then_b', 'b_then_a'), ()),
    (REOBSERVED_COMMIT_FAMILY, 'self_contained_comparisons',
     REOBSERVED_COMMIT_VECTORS, REOBSERVED_COMMIT_VECTORS,
     'test_capital_reobserved_commit_movement.py', 'CapitalReobservedCommitMovementTests.test_reobserved_commit_movement',
     'Capital reobserved commit movement', ('commit_replay', 'observe_same_movement', 'observe_new_movement'), ()),
    (DISTRIBUTION_REPLAY_FAMILY, 'self_contained_comparisons',
     DISTRIBUTION_REPLAY_VECTORS, DISTRIBUTION_REPLAY_VECTORS,
     'test_capital_distribution_receipt_replay.py', 'CapitalDistributionReceiptReplayTests.test_distribution_receipt_replay',
     'Capital distribution receipt replay', ('dist_1_replay', 'dist_2_new'), ()),
    (OFFER_CUT_FAMILY, 'self_contained_comparisons', OFFER_CUT_VECTORS, OFFER_CUT_VECTORS,
     'test_capital_offer_distribution_cut.py', 'CapitalOfferDistributionCutTests.test_offer_distribution_cut',
     'Capital offer distribution cut', ('offer_before_distribution', 'offer_after_distribution'), ()),
    (FROZEN_FACE_FAMILY, 'self_contained_comparisons', FROZEN_FACE_VECTORS, FROZEN_FACE_VECTORS,
     'test_capital_frozen_face_after_close.py', 'CapitalFrozenFaceAfterCloseTests.test_frozen_face_after_close',
     'Capital frozen face after close', tuple(FROZEN_FACE_RECEIPTS), ()),
    (PAID_GROUP_CLAIM_FAMILY, 'self_contained_comparisons', PAID_GROUP_CLAIM_VECTORS, PAID_GROUP_CLAIM_VECTORS,
     'test_capital_paid_group_claim_source.py', 'CapitalPaidGroupClaimSourceTests.test_paid_group_claim_source',
     'Capital paid group claim source', tuple(case_id for case_id, _ in PAID_GROUP_CLAIM_CASES), ()),
    (CROSS_GROUP_CAPTURE_FAMILY, 'self_contained_comparisons', CROSS_GROUP_CAPTURE_VECTORS, CROSS_GROUP_CAPTURE_VECTORS,
     'test_capital_cross_group_capture_id.py', 'CapitalCrossGroupCaptureIdTests.test_cross_group_capture_id',
     'Capital cross-group capture ID', (CROSS_GROUP_CAPTURE_CASE,), ()),
    (STATEMENT_MOVEMENT_SCOPE_FAMILY, 'self_contained_comparisons',
     STATEMENT_MOVEMENT_SCOPE_VECTORS, STATEMENT_MOVEMENT_SCOPE_VECTORS,
     'test_capital_statement_movement_scope.py', 'CapitalStatementMovementScopeTests.test_paired_histories',
     'Capital statement movement scope', ('shared_movement_id', 'distinct_movement_ids'), ()),
    (SIBLING_DRAW_FAMILY, 'self_contained_comparisons', SIBLING_DRAW_VECTORS, SIBLING_DRAW_VECTORS,
     'test_capital_sibling_draw_reads.py', 'CapitalSiblingDrawReadTests.test_socket_free_replay',
     'Capital sibling draw reads', ('before_draw_c', 'after_draw_c'), ()),
    (PAYOUT_DISTRIBUTION_GATE_FAMILY, 'self_contained_comparisons',
     PAYOUT_DISTRIBUTION_GATE_VECTORS, PAYOUT_DISTRIBUTION_GATE_VECTORS,
     'test_capital_payout_distribution_gate.py', 'CapitalPayoutDistributionGateTests.test_paired_replay',
     'Capital payout distribution gate', ('direct_completion', 'distributed_completion'), ()),
    (REFUND_RESERVED_CASH_FAMILY, 'self_contained_comparisons',
     REFUND_RESERVED_CASH_VECTORS, REFUND_RESERVED_CASH_VECTORS,
     'test_capital_refund_reserved_cash.py', 'CapitalRefundReservedCashTests.test_paired_replay',
     'Capital refund reserved cash', ('no_payout', 'payout_prepared'), ()),
    (REFUND_LEG_ORDER_FAMILY, 'self_contained_comparisons',
     REFUND_LEG_ORDER_VECTORS, REFUND_LEG_ORDER_VECTORS,
     'test_capital_refund_leg_order.py', 'CapitalRefundLegOrderTests.test_paired_replay',
     'Capital refund leg order', ('leg_1_first', 'leg_2_first'), ()),
    (REFUND_EVIDENCE_GATE_FAMILY, 'self_contained_comparisons',
     REFUND_EVIDENCE_GATE_VECTORS, REFUND_EVIDENCE_GATE_VECTORS,
     'test_capital_refund_evidence_gate.py', 'CapitalRefundEvidenceGateTests.test_refund_evidence_gate',
     'Capital refund evidence gate', REFUND_EVIDENCE_GATE_CASES, ()),
    (REFUND_BENEFICIARY_CONFLICT_FAMILY, 'self_contained_comparisons',
     REFUND_BENEFICIARY_CONFLICT_VECTORS, REFUND_BENEFICIARY_CONFLICT_VECTORS,
     'test_capital_refund_beneficiary_conflict.py', 'CapitalRefundBeneficiaryConflictTests.test_paired_replay',
     'Capital refund beneficiary conflict', ('original_beneficiary', 'changed_beneficiary'), ()),
    (REFUND_OVERAGE_FAMILY, 'self_contained_comparisons', REFUND_OVERAGE_VECTORS, REFUND_OVERAGE_VECTORS,
     'test_capital_refund_movement_overage.py', 'CapitalRefundMovementOverageTests.test_refund_movement_overage',
     'Capital refund movement overage', ('exact_remainder', 'one_krw_over'), ()),
    (REFUND_AFTER_PAID_PAYOUT_FAMILY, 'self_contained_comparisons',
     REFUND_AFTER_PAID_PAYOUT_VECTORS, REFUND_AFTER_PAID_PAYOUT_VECTORS,
     'test_capital_refund_after_paid_payout.py', 'CapitalRefundAfterPaidPayoutTests.test_paired_replay',
     'Capital refund after paid payout', ('payout_prepared', 'payout_done'), ()),
    (SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY, 'self_contained_comparisons',
     SHARED_EXPOSURE_RECONCILE_COMPLETENESS_VECTORS, SHARED_EXPOSURE_RECONCILE_COMPLETENESS_VECTORS,
     'test_capital_shared_exposure_reconcile_completeness.py',
     'CapitalSharedExposureReconcileCompletenessTests.test_complete_replay',
     'Capital shared-exposure reconcile completeness gap',
     ('fresh_matched_zero_variance', 'stale_matched_receipt_gap', 'group_counts_both_claims_once'), ()),
    (REFUND_AFTER_RESALE_EXPOSURE_FAMILY, 'self_contained_comparisons',
     REFUND_AFTER_RESALE_EXPOSURE_VECTORS, REFUND_AFTER_RESALE_EXPOSURE_VECTORS,
     'test_capital_refund_after_resale_exposure.py',
     'CapitalRefundAfterResaleExposureTests.test_checkpoint_replay',
     'Capital refund after resale exposure',
     ('post-resale-refund',), ()),
    (DEFAULT_SIBLING_FAMILY, 'self_contained_comparisons', DEFAULT_SIBLING_VECTORS, DEFAULT_SIBLING_VECTORS,
     'test_capital_default_sibling_reads.py', 'CapitalDefaultSiblingReadTests.test_socket_free_replay',
     'Capital default sibling reads', ('before_default', 'after_default', 'after_sibling_repay'), ()),
    (DEFAULT_ORDER_FAMILY, 'setup_and_history', 'capital_default_repayment_order_v1.json',
     'capital_default_repayment_order_vectors_v1.json', 'test_capital_default_repayment_order.py',
     'CapitalDefaultRepaymentOrderTests.test_complete_history_vectors',
     'Capital default and partial repayment order',
     ('D1_repayment_before_default', 'D2_default_before_repayment'), ((15, 7), (15, 7))),
    ('capital_equal_member_substitution', 'self_contained_comparisons',
     'capital_equal_member_substitution_vectors_v1.json', 'capital_equal_member_substitution_vectors_v1.json',
     'test_capital_equal_member_substitution.py', 'CapitalEqualMemberSubstitutionTests.test_equal_member_substitution',
     'Capital equal member substitution', ('first_only', 'second_only', 'full'), ()),
    ('capital_sibling_draw_identity', 'setup_and_history', 'capital_sibling_draw_identity_v1.json',
     'capital_sibling_draw_identity_vectors_v1.json', 'test_capital_sibling_draw_identity.py',
     'CapitalSiblingDrawIdentityTests.test_complete_history_vectors', 'Capital sibling draw identity',
     ('R4_same_draw_id_across_advances', 'R5_distinct_draw_ids_control'), ((10, 4), (10, 4))),
)
ORDERED_CHECKPOINTS = {
    'capital_payout_exposure': (
        'payout', ['drawn', 'distributed', 'completed', 'prepared', 'sent'],
        (['STATUS', 'FUNDS'], ['FUNDS', 'STATUS']),
    ),
    'capital_refund_effect_checkpoints': (
        'refund_effect', ['drawn', 'refund_intent'],
        (['accept', 'STATUS', 'FUNDS'], ['STATUS', 'FUNDS', 'accept']),
    ),
    'capital_split_refund_movements': (
        'split_refund', ['drawn', 'refund_intent'],
        (['accept', 'status_4000', 'funds_4000', 'status_10000', 'funds_6000'],),
    ),
    REFUND_MOVEMENT_FAMILY: (
        'refund_movement_identity', ['drawn', 'refund_intent'],
        (['accept', 'status_10000', 'funds_first', 'funds_reused'],
         ['accept', 'status_10000', 'funds_first', 'funds_distinct']),
    ),
    REFUND_OVERAGE_FAMILY: (
        'refund_movement_overage', ['drawn', 'refund_intent'],
        (['accept', 'status_10000', 'funds_first', 'funds_distinct'],
         ['accept', 'status_10000', 'funds_first', 'funds_over']),
    ),
    'capital_payout_conflict_exposure': (
        'payout_conflict', ['drawn', 'distributed', 'completed', 'prepared', 'sent'],
        (['FUNDS', 'FENCED_FAILURE'], ['FENCED_FAILURE', 'FUNDS']),
    ),
    CROSS_PAYEE_FAMILY: (
        'cross_payee_movement', ['drawn', 'distributed', 'completed', 'organizer_prepared',
                                 'organizer_sent', 'platform_prepared', 'platform_sent'],
        (['organizer_status', 'platform_status', 'organizer_funds', 'platform_funds_reused'],
         ['organizer_status', 'platform_status', 'organizer_funds', 'platform_funds_distinct']),
    ),
}
QUALIFICATION = {
    'externalConsumerAcceptance': 'UNVERIFIED',
    'productLimits': {'status': 'UNDETERMINED', 'owner': 'Astra'},
    'legalResponsibility': {'status': 'UNDETERMINED', 'owner': 'User/legal'},
    'observationMapping': 'NOT_BOUND', 'refundComponent': 'NOT_BOUND',
    'repair': 'NONE', 'authorizesExposure': False, 'mutatesState': False,
    'failClosed': True, 'evidenceClass': 'B',
}
NON_CLAIMS = [
    'Non-normative discovery only; no protocol interface, client or execution authority.',
    'Source-informed Class B synthetic evidence is not clean-room verification or A2 non-author review.',
    'External kix-capital acceptance remains UNVERIFIED; no consumer was invoked.',
    'Product limits remain UNDETERMINED—Astra; legal responsibility UNDETERMINED—User/legal.',
    'Frozen faces are not revalued by later settlement refunds, distribution or acceptance.',
    'Refund obligations, recovery, PG adjustment and credit repayment remain separate; no netting is defined.',
    'Shared exposure counts capacity once per distinct claim, checks same-claim binding agreement and requires an explicit synthetic limit. Callers select the checkpoints.',
    'Within tolerance or limit is not acceptance, reconciliation completion or exposure authority.',
    'Observations and refund components remain NOT_BOUND; repair=NONE; all execution flags remain false.',
    'Snapshots and restore checks are supplemental observations, not published reads or new input commands.',
    'Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.',
    'No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.',
    'Local checks do not establish exact-head hosted KTX/KIX CI, independent review or production readiness.',
]
LIMITATIONS = {
    DEFAULT_ORDER_FAMILY: ['Synthetic retained exposure only. No automatic collection, repair or product limit.'],
    'capital_equal_member_substitution': [
        'Equal totals cannot identify caller-supplied members. Reconciliation completeness remains NOT_BOUND. '
        'The synthetic limit grants no authority. Astra product limits and tolerance remain UNDETERMINED.',
    ],
    'capital_sibling_draw_identity': ['Cross-advance draw_id uniqueness is UNDETERMINED (JunTae). Synthetic replay counts each advance and each distinct claim at its own level.'],
    'settlement_credit_boundary': ['Literal settlement claim copied into F04; frozen face, separate refund obligation and reconciliation gap provide no repair or authority.'],
    'economics_credit_consumer': ['P, F and FD are distinct synthetic histories; economics distribution refusal and settlement phase are separate facts; acceptance does not repay credit.'],
    'capital_refusal': ['51 source-cited reference-only observer refusals; omitted keywords, nulls, booleans and floating numbers retain their original meanings; no new error precedence.'],
    'capital_operation_replay': ['Historical first receipts differ from current state; draw/repayment identity and restore are process-local evidence, not durable exactly-once execution.'],
    'capital_terminal_capacity': ['Repay preserves reservations; close at zero exposure releases capacity; default retains reservations and exposure. No new terminal or release behavior.'],
    'capital_cross_claim_history': ['Two distinct claims share a caller label, not a legal debtor; same-claim capacity is counted once and default exposure remains aggregated.'],
    'capital_refund_composition': ['One full-gross refund and successive partial refunds remain distinct; partial refunds summing to gross do not reclassify faces. Recovery, acceptance and credit obligations stay separate.'],
    'capital_refund_identity': ['Fresh command keys can journal an existing business binding once more. Original-key replay returns its historical receipt. Mock acceptance leaves confirmed cash, external return status and drawn credit unchanged.'],
    'capital_reconcile_freshness': ['Original keys replay their first reconcile receipts. Fresh local matches can coexist with a current variance outside the synthetic tolerance. The observation grants no exposure authority.'],
    'capital_predraw_terminal': [
        'In this synthetic, process-local history, rejection and cancellation precede the first credit note. '
        'Replays preserve historical outcomes. The separate full-capacity draw is mock evidence. '
        'Pre-draw shared-exposure grouping remains contract-undefined. A null shared_exposure records that the observer was skipped.',
    ],
    'capital_later_statement': [
        'The original statement key replays its first receipt without adding cash. '
        'The next distribution uses only new confirmed cash in the original fixture order. '
        'The requester refund and frozen credit remain separate. Cash delta is diagnostic and does not enter variance.',
    ],
    'capital_mixed_checkpoint_views': [
        'Mixing the initial and partial-repayment checkpoints can preserve same-claim binding agreement and report stale exposure. '
        'Mixing the initial and close checkpoints conflicts on reservation. Callers select the checkpoints.',
    ],
    'capital_omitted_exposure_members': [
        'Callers supply group membership. Complete means all views in the fixture scenario. '
        'The observer cannot certify real pool membership, and within_limit grants no exposure authority.',
    ],
    'capital_payee_order_recovery': [
        'The two R1 orders are caller-supplied synthetic inputs. Product waterfall priority remains '
        'UNDETERMINED with Astra. Recovery due records a fixture obligation. '
        'Collection and credit repayment are outside this comparison.',
    ],
    'capital_offsetting_claim_gaps': [
        'The zero sum is diagnostic arithmetic. Each claim remains outside its original synthetic '
        'tolerance with NOT_BOUND, repair=NONE and no exposure authority. '
        'Product thresholds remain UNDETERMINED with Astra.',
    ],
    'capital_commerce_refund_checkpoints': [
        'Three receipts for one purchase share the same frozen F04 face and zero variance. '
        'Requester refund outstanding and mock acceptance stay separate from F04 exposure and repayment. '
        'Receipt identity determines the checkpoint. The refund component remains NOT_BOUND.',
    ],
    'capital_overlapping_exposure_groups': [
        'Separate caller groups count the same defaulted advance. The distinct-member union counts '
        'it once, and a repeated advance within a single call returns VIEW_INVALID. '
        'The 90,000 KRW limit is fixture-only. Product limits remain UNDETERMINED with Astra.',
    ],
    'capital_resale_distribution_checkpoints': [
        'Commit and distribution supply settlement obligations for two observations of one frozen F04 face. '
        'The intervening resale receipt supplies mock ownership evidence only. '
        'The zero tolerance is fixture-only. Both observations retain NOT_BOUND and repair=NONE.',
    ],
    'capital_group_sum_boundary': [
        'The group sum can exceed the per-view ceiling. Both limits are synthetic caller inputs. '
        'Product limits remain UNDETERMINED with Astra. Within-limit status grants no exposure authority '
        'and the refund component remains NOT_BOUND.',
    ],
    'capital_draw_refusal_after_restore': [
        'Refused calls leave no accepted journal entry. Equal journals and state digests cannot establish '
        'whether the original received a refused call. The restored draw is an offline mock diagnostic only.',
    ],
    'capital_equal_gross_claim_binding': [
        'The F04 mock draw requires the committed settlement to match the offered claim identity '
        'even when currency and gross agree. Both settlement journals are preserved.',
    ],
    'capital_refund_versus_repayment': [
        'Equal fixture amounts affect separate balances and journals. Both outcomes preserve the committed '
        'offer face. Shared exposure uses the credit view from each branch and a caller-supplied fixture limit.',
    ],
    'capital_statement_component_identity': [
        'Equal claim totals and F04 observations can come from distinct statement component splits. '
        'Each observation identifies its own accepted settlement journal entry. '
        'The fixture limit and tolerance grant no exposure authority.',
    ],
    'capital_split_capture_claim': [
        'The UNKNOWN completion retains the 6,000 KRW reservation in this independent fixture history. '
        'The confirmed history supplies a committed mock claim after explicit settlement. '
        'The bound draw records fixture exposure only.',
    ],
    'capital_payout_exposure': [
        'Two synthetic observation orders complete the same organizer payout after both STATUS and FUNDS. '
        'Every checkpoint preserves the frozen F04 advance, its journal and shared exposure. '
        'The payout records a local intent and fixture observations only.',
    ],
    'capital_asset_claim_isolation': [
        'The mixed-asset order confirms each capture in its quoted unit. '
        'Only its committed KRW claim enters the mock advance and shared exposure. '
        'The token settlement refusal preserves the KRW claim and the credit journal.',
    ],
    'capital_refund_effect_checkpoints': [
        'F03 mock refund acceptance and synthetic cash return observations can arrive in either sequence shown. '
        'Every checkpoint preserves the frozen F04 claim, credit journal and shared exposure. '
        'Cash effect completion and mock acceptance leave external return closure false.',
    ],
    'capital_discounted_line_refund': [
        'The synthetic bundle binds a 4,375 KRW requester refund after a draw on its 8,900 KRW claim. '
        'The frozen F04 face, 6,000 KRW outstanding exposure and credit journal are identical at both checkpoints. '
        'Refund acceptance, funds movement and credit repayment are outside this trace.',
    ],
    DRAW_RESTORE_FAMILY: [
        'One accepted F04 journal is replayed against three pinned L1 settlement checkpoints. '
        'Capture refuses the draw. Both commits restore the same frozen face and exposure. '
        'Each replay preserves its settlement source and the original credit state.',
    ],
    FREE_PAID_FAMILY: [
        'The paid KRW group supplies the sole committed claim. '
        'The free group completes at creation and both refusals preserve the frozen face, '
        'outstanding exposure and accepted settlement and credit journals.',
    ],
    'capital_fully_held_statement': [
        'Both synthetic statements close the receivable before distribution and support the same mock draw. '
        'Only the cash statement contributes confirmed cash. Both draws preserve funds_executed=false.',
    ],
    'capital_split_refund_movements': [
        'Full cumulative status leaves the effect OUTCOME_UNKNOWN with 4,000 KRW applied. '
        'The second synthetic movement completes the effect. F03 external return closure stays false '
        'and both F04 advances retain their full outstanding exposure with zero repaid.',
    ],
    REFUND_MOVEMENT_FAMILY: [
        'A fresh source reporting the same synthetic movement leaves 5,000 KRW applied and the effect OUTCOME_UNKNOWN. '
        'A distinct movement of the same amount brings the effect to DONE. '
        'Both histories preserve F03 mock acceptance, the frozen F04 claim and 10,000 KRW outstanding with zero repaid.',
    ],
    REFUND_OVERAGE_FAMILY: [
        'A fresh 5,000 KRW movement completes the synthetic refund. A 5,001 KRW report returns '
        'SECOND_FUNDS_MOVEMENT_REQUIRES_REVIEW and leaves 5,000 KRW observed and applied in OUTCOME_UNKNOWN. '
        'Both histories retain the full F03 mock acceptance, external_return_closed=false and frozen F04 snapshots.',
        'Refund-credit netting remains UNDETERMINED with Astra. The refund component is NOT_BOUND and repair=NONE. '
        'External Capital acceptance remains UNVERIFIED.',
    ],
    'capital_payout_conflict_exposure': [
        'Both synthetic observation orders require review and leave zero applied. '
        'Funds-first retains 9,700 KRW in fundsAmount. Fence-first retains the late movement in conflictingFacts. '
        'The settlement claim, frozen F04 journal and shared exposure match the send checkpoint in both histories.',
    ],
    CROSS_PAYEE_FAMILY: [
        'Reusing the organizer movement for the platform returns SOURCE_EVIDENCE_CONFLICT '
        'and leaves 300 KRW applied to the organizer and zero to the platform. '
        'A distinct movement applies 300 KRW to each. Both histories preserve the frozen F04 claim, '
        'four-entry journal and 6,000 KRW outstanding with zero repaid.',
    ],
    OVERLAPPING_REFUNDS_FAMILY: [
        'The overlapping selection is refused as a whole. The line-b-only selection binds a separate requester '
        'obligation and raises cumulative refund face to 7,000 KRW. Both histories preserve the frozen '
        '8,900 KRW F04 face and original journal. The trace ends at obligation binding.',
        'Product netting and limit recalculation remain UNDETERMINED with Astra. Legal debtor identity remains '
        'UNDETERMINED with the User and legal counsel. External Capital acceptance remains UNVERIFIED.',
    ],
    ASSET_GROUP_REFUND_FAMILY: [
        'The token refund is refused and preserves the mixed order. The KRW refund binds a 10,000 KRW F03 '
        'obligation and records a local intent with zero observed cash return. Both replays preserve the '
        '500 synthetic-token atoms, the 10,000 KRW frozen face and 6,000 KRW outstanding with zero repaid.',
        'Product limits remain UNDETERMINED with Astra. Legal liability remains UNDETERMINED with the User '
        'and legal counsel. External Capital acceptance remains UNVERIFIED.',
    ],
    COMPETING_DRAW_FAMILY: [
        'Two sequential local histories share one committed synthetic face. The first draw takes 70,000 KRW '
        'and the second is refused. Both advance views show the same claim reservation. The receipt, '
        'draw journal entry and shared-exposure membership identify the drawn advance.',
        'The 70,000 KRW observer limit is a synthetic fixture input. Product limits remain UNDETERMINED with '
        'Astra. Legal responsibility remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    REOBSERVED_COMMIT_FAMILY: [
        'At the first frozen L1 checkpoint, original-key replay returns the first receipt with zero appends. '
        'A fresh key carrying the same part-1 movement appends one accepted command with no cash or exposure change. '
        'The fresh-key append characterizes the existing mock. The new movement ID is refused with zero accepted appends.',
    ],
    DISTRIBUTION_REPLAY_FAMILY: [
        'The dist-1 replay preserves the original 60,000 KRW organizer effect and leaves 37,000 KRW undistributed. '
        'The distinct dist-2 allocates 35,000 KRW to the organizer and 2,000 KRW to the platform. '
        'Both current claims preserve the 10,000 KRW requester refund obligation and frozen F04 exposure.',
        'The payee order, limit and tolerance are synthetic L1 inputs. Product waterfall, limits, tolerance and netting '
        'remain UNDETERMINED with Astra. Legal responsibility remains UNDETERMINED with the User and legal counsel. '
        'External Capital acceptance remains UNVERIFIED.',
    ],
    OFFER_CUT_FAMILY: [
        'Both histories distribute the same 60,000 KRW before drawing 15,000 KRW. The pinned commit and '
        'distribution receipts supply the two literal offer faces. Observers remain NOT_BOUND.',
        'Limit and tolerance are synthetic L1 inputs. Product waterfall, limits, tolerance and recalculation '
        'remain UNDETERMINED with Astra. Legal responsibility remains UNDETERMINED with the User and legal counsel. '
        'External Capital acceptance remains UNVERIFIED.',
    ],
    FROZEN_FACE_FAMILY: [
        'Class B evidence follows both draws from one closed synthetic advance with zero reserved capacity. '
        'The original commit claim supports a new draw. The later distribution claim reaches APPROVED and '
        'draw returns FACE_SNAPSHOT_FROZEN with zero new exposure.',
        'Shared exposure remains NOT_BOUND with repair=NONE and no exposure authority. '
        'Product revaluation remains UNDETERMINED with Astra. External Capital acceptance remains UNVERIFIED.',
    ],
    PAID_GROUP_CLAIM_FAMILY: [
        'Both Class B histories capture 20,000 KRW. Only the selected group commits and its receipt supplies '
        'the frozen F04 face. Shared exposure reports one claim and 6,000 KRW outstanding in each history.',
        'The limit is a synthetic fixture input. Product limits remain UNDETERMINED with Astra. Legal responsibility '
        'remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    CROSS_GROUP_CAPTURE_FAMILY: [
        'Class B evidence retains the second submission as a conflict at equal requested amounts. '
        'Only group A confirms and commits. Its frozen claim supports the 6,000 KRW synthetic draw.',
        'The observer limit is synthetic. Product limits remain UNDETERMINED with Astra. '
        'Legal responsibility remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    STATEMENT_MOVEMENT_SCOPE_FAMILY: [
        'Class B synthetic evidence attributes each lookup, commit and frozen advance to its own settlement. '
        'Both histories report 90,000 KRW outstanding in the same synthetic group.',
        'External cash reconciliation remains UNDETERMINED pending provider evidence. '
        'The observer limit is a fixture input. Product limits remain UNDETERMINED with Astra. '
        'External Capital acceptance remains UNVERIFIED.',
    ],
    DEFAULT_SIBLING_FAMILY: [
        'Synthetic caller supplies membership. Group membership and sum remain NOT_BOUND with repair NONE.',
        'Pool membership, limits, netting and visibility remain UNDETERMINED with Astra. '
        'Legal responsibility remains UNDETERMINED with User/legal.',
        'The read-model-reference-1 profile retains HOLD_SEMANTIC. External Capital acceptance remains UNVERIFIED.',
    ],
    SIBLING_DRAW_FAMILY: [
        'Class B synthetic evidence attributes the 100,000 KRW draw to adv-p1-c and counts the claim reservation once.',
        'The read-model-reference-1 profile retains HOLD_SEMANTIC. External Capital acceptance remains UNVERIFIED.',
        'Product limits and netting remain UNDETERMINED with Astra. Legal responsibility remains UNDETERMINED with User/legal.',
    ],
    PAYOUT_DISTRIBUTION_GATE_FAMILY: [
        'Both groups complete from the same frozen synthetic draw. Direct completion refuses payout preparation. '
        'Distribution before completion supports an unsent organizer intent with zero applied and 6,000 KRW still outstanding in F04.',
        'The payee order and observer limit are fixture inputs. Product priority and limits remain UNDETERMINED with Astra. '
        'Legal responsibility remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    REFUND_RESERVED_CASH_FAMILY: [
        'Class B evidence ends at one refund call per case. The payout reservation leaves 300 KRW available. '
        'The refusal retains the 10,000 KRW F03 obligation and the prepared payout and requires manual reconciliation.',
        'Both cases retain 6,000 KRW outstanding in F04. Product priority, repayment policy and limits are '
        'UNDETERMINED with Astra. Legal responsibility is UNDETERMINED with User/legal. '
        'External Capital acceptance remains UNVERIFIED.',
    ],
    REFUND_LEG_ORDER_FAMILY: [
        'Class B synthetic evidence ends at binding the 4,375 KRW requester obligation. The first plan leg '
        'reserves 2,188 KRW, the second reserves 2,187 KRW, and F04 retains 6,000 KRW outstanding.',
        'Refund-credit netting, limit recalculation and product terms remain UNDETERMINED with Astra. '
        'Legal debtor identity remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    REFUND_EVIDENCE_GATE_FAMILY: [
        'Class B synthetic evidence ends at the refund evidence gate or binding. Each omission preserves the '
        'committed settlement and both refund bookkeeping views. The complete case binds 4,375 KRW with zero '
        'mock acceptance. F04 retains 6,000 KRW outstanding in every case.',
        'Refund-credit netting, limit recalculation and product terms remain UNDETERMINED with Astra. '
        'Legal debtor identity remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    REFUND_BENEFICIARY_CONFLICT_FAMILY: [
        'Class B synthetic evidence ends at accept-70. Both branches end with zero refund outstanding and '
        'external return open. Mock acceptance and PG adjustment are 100,000 KRW in the original branch '
        'and 30,000 KRW in the changed branch.',
        'Refund-credit netting and product limits remain UNDETERMINED with Astra. '
        'Legal responsibility remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    REFUND_AFTER_PAID_PAYOUT_FAMILY: [
        'Class B evidence compares the indexed PREPARED organizer payout (10,000/9,700/300 KRW pool/reserved/available) '
        'against the same payout completed to DONE via synthetic STATUS and FUNDS observations (300/0/300 KRW). '
        'Both refund calls return REFUND_INSUFFICIENT_CONFIRMED_FUNDS after binding the 10,000 KRW F03 obligation '
        'with zero mock acceptance, no refund effect and manual reconciliation required.',
        'Both cases retain frozen F04 exposure of 6,000 KRW outstanding and zero repaid. '
        'Refund-versus-payout priority, reconciliation, repayment policy and product limits remain UNDETERMINED with Astra. '
        'Legal responsibility remains UNDETERMINED with User/legal. External Capital acceptance remains UNVERIFIED.',
    ],
    SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY: [
        'Class B synthetic comparison places claim-fresh (fresh matched reconcile, 0 KRW current variance) and '
        'claim-stale (pre-refund matched reconcile followed by a full-gross bind_refund, -100,000 KRW current variance) '
        'in one caller-supplied shared-exposure group (synthetic-completeness-pool, explicit limit 100,000 KRW). '
        'Both claims carry matched=true process-local receipts and unchanged frozen F04 faces (100,000 KRW open, '
        '15,000 KRW reserved each); the group report counts both claims once (200,000 KRW open face, 30,000 KRW '
        'reserved and outstanding exposure). A diagnostic sum taken only over matched rows (0) is not evidence of '
        'group reconciliation completeness.',
        'No completeness predicate, closed total, tolerance default, product limit, netting rule or new authority is '
        'introduced. Currentness and refund-component variance remain NOT_BOUND with repair=NONE. Product limits and '
        'tolerance remain UNDETERMINED with Astra; external cash reconciliation remains UNDETERMINED with the payment '
        'provider; legal responsibility remains UNDETERMINED with User/legal; external Capital acceptance remains UNVERIFIED.',
    ],
    REFUND_AFTER_RESALE_EXPOSURE_FAMILY: [
        'Class B synthetic composition pairs two distinct pinned mock histories: original settlement claim-1 (10,001 KRW, '
        'undistributed, backing a 10,000 KRW F04 draw, then binding a 4,000 KRW REQUESTER refund and 1,500 KRW mock '
        'cancellation acceptance after resale transfer-1 moves issue-1 to buyer-2) and separate resale settlement '
        'settle-resale (12,000 KRW committed and distributed 11,880/120). The transfer receipt carries '
        'listing.settlement_id=null and settlement_gate=UNBOUND; no contract binds settle-resale to claim-1 or list-1.',
        'Pre-draw checkpoints record UNKNOWN_CLAIM and null observers; post-draw checkpoints preserve frozen '
        'open_face=10,001, reserved/outstanding=10,000, repaid=0, shared exposure (1 claim, explicit synthetic limit '
        '100,000 KRW) and zero variance on claim-1 only (tolerance=0). Resale-settlement linkage, '
        'refund-versus-ownership, resale-distribution-versus-original-refund and refund-credit netting remain Class B '
        'NOT_BOUND with repair=NONE. Product limits, tolerance, waterfall and netting remain UNDETERMINED with Astra; '
        'legal responsibility remains UNDETERMINED with User/legal; external Capital acceptance remains UNVERIFIED.',
    ],
}
SUPPORTING = (
    ('settlement_variance', 'SettlementVarianceContractTests', '7.11 정산 잔차(settlement variance)'),
    ('shared_exposure', 'SharedExposureContractTests', '7.12 공유 노출(shared exposure)'),
)


def _read(path):
    return (ROOT / path).read_bytes()


def _check(condition, message):
    if not condition:
        raise AssertionError(message)


def _same(left, right):
    # Canonical serialization preserves bool/int/float and omitted/null distinctions.
    return canonical(left) == canonical(right)


def _fields(value, fields, context):
    try:
        exact_fields(value, set(fields.split()), context)
    except FixtureError as error:
        raise AssertionError(str(error)) from error


def _pin(path, raw):
    return {'path': path, 'sha256': hashlib.sha256(raw).hexdigest(),
            'gitBlob': hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()}


def _pin_check(pin, path, read):
    _fields(pin, 'path sha256 gitBlob', 'pin')
    _check(pin['path'] == path, 'pin path association')
    raw = read(path)
    _check(_same(pin, _pin(path, raw)), 'pin digest drift: ' + path)
    return decode_json(raw.decode('utf-8'))


def _pinned_sources(pins, expected_pins, label, read):
    expected = [{'path': path, 'sha256': digest} for path, digest in expected_pins]
    _check(_same(pins, expected), f'{label} source pins')
    raw_sources = {}
    for path, digest in expected_pins:
        raw = read(path)
        _check(hashlib.sha256(raw).hexdigest() == digest, f'{label} source digest drift: ' + path)
        raw_sources[path] = raw
    return {path: decode_json(raw.decode('utf-8')) for path, raw in raw_sources.items()}


def _resale_checkpoint_sources(pins, read):
    return _pinned_sources(pins, RESALE_SOURCE_PINS, 'resale checkpoint', read)


def _resolve(documents, ref):
    """Strict repository-file#JSON-pointer lookup, including RFC 6901 escapes."""
    _check(type(ref) is str and ref.count('#') == 1, 'reference syntax')
    path, pointer = ref.split('#')
    _check(path in documents and pointer.startswith('/'), 'reference document/pointer')
    node = documents[path]
    try:
        for token in pointer[1:].split('/'):
            _check(re.search(r'~(?![01])', token) is None, 'reference escape')
            token = token.replace('~1', '/').replace('~0', '~')
            if type(node) is list:
                _check(re.fullmatch(r'0|[1-9][0-9]*', token) is not None, 'reference array index')
                node = node[int(token)]
            else:
                _check(type(node) is dict, 'reference container')
                node = node[token]
        return node
    except (KeyError, IndexError, ValueError, TypeError) as error:
        raise AssertionError('unresolvable reference: ' + ref) from error


def _symbol_check(value, path, symbol, read):
    _check(_same(value, {'path': path, 'symbol': symbol}), 'replay location')
    class_name, method = symbol.split('.')
    tree = ast.parse(read(path), filename=path)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name]
    _check(len(classes) == 1 and sum(isinstance(n, ast.FunctionDef) and n.name == method
                                    for n in classes[0].body) == 1, 'replay symbol absent')


def _guide_check(refs, expected, read):
    _check(_same(refs, expected), 'guide association')
    for ref in refs:
        headings = [line.lstrip('#').strip() for line in read(ref['path']).decode('utf-8').splitlines()
                    if re.match(r'^#{1,6} ', line)]
        _check(ref['heading'] in headings, 'guide heading absent')


def _check_free_paid_groups(source, entries, documents):
    order_id = source['inputs']['order_id']
    groups = {group['groupId']: group for group in source['inputs']['order']['groups']}
    for entry in entries:
        case_id = entry['case_id']
        _, group_id = FREE_PAID_GROUPS[case_id]
        group = _resolve(documents, entry['source_group_ref'])
        _check(group['groupId'] == group_id and _same(group, groups[group_id]),
               'free/paid source group association: ' + case_id)
        if case_id == 'paid_drawn':
            result = _resolve(documents, entry['result_ref'])['ok']
            checkpoint = result['checkpoint']
            paid_group = checkpoint['economics']['orders'][order_id]['groups'][group_id]
            face = checkpoint['credit']['journal'][0]['body']['face']
            _check(_same(paid_group['settlement'], result['settlement'])
                   and _same(face, result['settlement']['claim'])
                   and _same([paid_group['settlementId'], paid_group['tradeId']],
                             [face['claim_id'], face['trade_id']]),
                   'offered claim source group association: ' + case_id)


def _check_paid_group_claim_receipts(entries, documents):
    for entry, (case_id, group_id) in zip(entries, PAID_GROUP_CLAIM_CASES, strict=True):
        source_group = _resolve(documents, entry['source_group_ref'])
        after = _resolve(documents, entry['input_ref'] + '/after')
        group = after['economics']['orders'][PAID_GROUP_ORDER_ID]['groups'][group_id]
        settlement = _resolve(documents, entry['receipt_ref'])['settlement']
        claim = settlement['claim']
        _check(source_group['groupId'] == group['groupId'] == group_id
               and _same(settlement, group['settlement'])
               and _same([settlement['settlement_id'], claim['claim_id'], claim['trade_id']],
                         [group['settlementId'], group['settlementId'], group['tradeId']]),
               'paid group receipt association: ' + case_id)
        offer = after['credit']['journal'][0]
        _check(offer['op'] == 'offer' and _same(claim, offer['body']['face']),
               'paid group journaled offer association: ' + case_id)


def _check_cross_group_capture(source, entry, documents):
    inputs = source['inputs']
    setup_ref = FIXTURES + PAID_GROUP_CLAIM_VECTORS + '#/inputs'
    _check(inputs['setup_ref'] == setup_ref, 'cross-group capture setup reference')
    setup = _resolve(documents, setup_ref)
    _check(inputs['order_id'] == setup['order_id'] == PAID_GROUP_ORDER_ID
           and _same(inputs['order'], setup['order']), 'cross-group capture setup order')
    request_a, request_b = inputs['captures']
    _check(_same(request_a, setup['captures'][0])
           and _same(request_b, dict(setup['captures'][1], capture_id=request_a['capture_id'],
                                     now_ms=request_a['now_ms'] + 2)),
           'cross-group capture requests')

    case = _resolve(documents, entry['input_ref'])
    steps, after = case['capture_steps'], case['after']
    capture_id = request_a['capture_id']
    ledger = after['economics']['captures']
    source_group = _resolve(documents, entry['source_group_ref'])
    group_id = source_group['groupId']
    first = steps['group-a']['admission']
    second = steps['group-b']['admission']
    _check(group_id == request_a['group_id'] == 'group-a'
           and _same([first['captureId'], second['captureId'], second['outcome']],
                     [capture_id, capture_id, 'conflict_retained'])
           and _same(list(ledger['captures']), [capture_id])
           and _same(ledger['captures'][capture_id]['key'], [PAID_GROUP_ORDER_ID, group_id, request_a['leg_id']])
           and _same(list(ledger['completions']), [capture_id])
           and _same(ledger['completions'][capture_id], steps['group-a']['completion']['completion']),
           'cross-group capture attribution')

    groups = after['economics']['orders'][PAID_GROUP_ORDER_ID]['groups']
    winning_group = groups[group_id]
    sibling = groups['group-b']
    receipt = _resolve(documents, entry['receipt_ref'])['settlement']
    _check(winning_group['groupId'] == group_id and _same(receipt, winning_group['settlement'])
           and sibling['groupId'] == request_b['group_id']
           and sibling['settlement']['claim'] is None, 'cross-group settlement association')
    credit = after['credit']
    view, = credit['views']
    exposed, = after['shared_exposure']['claims']
    face = receipt['claim']
    claim_binding = [winning_group['settlementId'], winning_group['tradeId']]
    _check(_same(receipt['settlement_id'], claim_binding[0])
           and _same(view['settlement_id'], claim_binding[0])
           and _same(credit['journal'][0]['body']['face'], face)
           and _same(_resolve(documents, entry['result_ref'])['ok']['credit'], view)
           and _same(exposed['advance_ids'], [view['advance_id']])
           and all(_same([row['claim_id'], row['trade_id']], claim_binding)
                   for row in (face, credit['claim'], view, exposed)),
           'cross-group frozen claim association')


def _competing_draw_observations(case, prefix, order):
    case_id = case['case_id']
    winner, refused = order
    _check(_same(case['draw_order'], order), 'competing draw order: ' + case_id)
    result = case['expected_result']['ok']
    history, after = result['history'], result['after']
    _check(_same([row['advance_id'] for row in history], order), 'competing draw request identity: ' + case_id)
    first, second = [row['result'] for row in history]
    _check(set(first) == {'ok'} and first['ok']['credit']['advance_id'] == winner,
           'competing draw receipt identity: ' + case_id)
    _check(set(second) == {'error'}, 'competing draw refusal envelope: ' + case_id)
    credit = after['credit']
    _check(_same([view['advance_id'] for view in credit['views']], ['adv-a', 'adv-b']),
           'competing draw credit view order: ' + case_id)
    _check(credit['journal'][-1]['op'] == 'draw' and credit['journal'][-1]['advance_id'] == winner,
           'competing draw accepted journal identity: ' + case_id)
    _check(_same([claim['advance_ids'] for claim in after['shared_exposure']['claims']], [[winner]]),
           'competing draw shared exposure identity: ' + case_id)
    observations = []
    for kind, pointer, advance_id in (
        ('draw_receipt', 'history/0/result', winner),
        ('draw_refusal', 'history/1/result', refused),
        ('credit_view', 'after/credit/views/0', 'adv-a'),
        ('credit_view', 'after/credit/views/1', 'adv-b'),
        ('frozen_claim', 'after/credit/claim', None),
        ('credit_journal', 'after/credit/journal', winner),
        ('shared_exposure', 'after/shared_exposure', winner),
    ):
        observation = {'case_id': case_id, 'kind': kind, 'ref': f'{prefix}/expected_result/ok/{pointer}'}
        if advance_id is not None:
            observation['advance_id'] = advance_id
        observations.append(observation)
    return observations


def _sibling_observations(case, prefix, scenario, position):
    case_id = case['case_id']
    if scenario == 't2':
        label = 'default sibling'
        advances = ('adv-1', 'adv-2', 'adv-3')
        history = 'capital_terminal_capacity_vectors_v1.json#/scenarios/1/history'
        cut_index = (0, 1, 9)[position]
    else:
        label = 'sibling draw'
        advances = ('adv-p1-a', 'adv-p1-b', 'adv-p1-c')
        history = 'capital_predraw_terminal_vectors_v1.json#/scenarios/0/history'
        cut_index = (10, 11)[position]
    snapshot_ref = f'{FIXTURES}{history}/{cut_index}/snapshot'
    _check(case['snapshot_ref'] == snapshot_ref, label + ' source cut: ' + case_id)
    result = case['expected_result']['ok']
    reads = result['reads']
    subjects = [('advance_id', advance) for advance in advances] + [('claim_id', 'claim-1')]
    if scenario == 't2':
        _check(result['projection']['shared_exposure_ref'] == snapshot_ref + '/shared_exposure',
               'default sibling observer cut: ' + case_id)
        _check(all(row['http_status'] == 200 and row['response']['accepted_through'] ==
                   {'journal_entries': (12, 13, 14)[position]} for row in reads),
               'default sibling watermark: ' + case_id)
    _check(len(reads) == len(subjects), label + ' read count: ' + case_id)
    observations = []
    for i, (read, (field, subject)) in enumerate(zip(reads, subjects, strict=True)):
        kind = 'advance_read' if field == 'advance_id' else 'claim_read'
        query = 'get_credit_' + field.removesuffix('_id')
        request = read['request']
        _check(request['action'] == read['binding_key']['query'] == query
               and request['body'] == {field: subject}
               and request['operationId'] == f'{scenario}-{case_id}-{subject}',
               f'{label} read identity: {case_id}/{subject}')
        if read['http_status'] == 200:
            _check(read['response']['query'] == query and read['response']['result'][field] == subject,
                   f'{label} response identity: {case_id}/{subject}')
        observations.append({'case_id': case_id, 'kind': kind, 'query': query, 'subject': subject,
                             'ref': f'{prefix}/expected_result/ok/reads/{i}'})
    observations.append({'case_id': case_id, 'kind': 'projection',
                         'ref': f'{prefix}/expected_result/ok/projection'})
    return observations


def _refund_leg_order_observations(case, prefix):
    case_id = case['case_id']
    result = case['expected_result']['ok']
    plan_legs = result['quoted']['plan']['legs']
    routes = result['refund_bound']['proposal']['originalRoutes']
    order = ('leg-1', 'leg-2') if case_id == 'leg_1_first' else ('leg-2', 'leg-1')
    _check([leg['legId'] for leg in case['legs']] == list(order)
           and [leg['legId'] for leg in plan_legs] == list(order),
           'refund leg plan order: ' + case_id)
    _check([route['legId'] for route in routes] == list(order), 'refund original route order: ' + case_id)

    base = prefix + '/expected_result/ok'
    observations = []
    for j, leg in enumerate(plan_legs):
        leg_id = leg['legId']
        for kind, pointer in (
            ('line_a_allocation', f'quoted/plan/legs/{j}/allocations/line-a'),
            ('original_route', f'refund_bound/proposal/originalRoutes/{j}'),
            ('refund_reserved', f'refund_bound/refundReserved/{leg_id}'),
        ):
            observations.append({'case_id': case_id, 'leg_id': leg_id, 'kind': kind, 'ref': f'{base}/{pointer}'})
    for kind, pointer in (
        ('settlement_claim', 'refund_bound/settlement/claim'),
        ('drawn_credit', 'drawn/credit'),
        ('refund_bound_credit', 'refund_bound/credit'),
    ):
        observations.append({'case_id': case_id, 'kind': kind, 'ref': f'{base}/{pointer}'})
    return observations


def _expected_associations(spec, source, output):
    """Derive navigation from original shapes, never from index-supplied references."""
    family, shape, input_name, output_name, *_rest, ids, counts = spec
    ipath, opath = FIXTURES + input_name, FIXTURES + output_name
    entries, observations = [], []
    if shape in SELF_CONTAINED_SHAPES:
        _check(tuple(c['case_id'] for c in source['cases']) == ids, 'case membership/order')
        if family == FROZEN_FACE_FAMILY:
            observations.extend([
                {'checkpoint_id': 'after_close', 'kind': 'credit_claim', 'ref': ipath + '#/after_close/credit/claim'},
                {'checkpoint_id': 'after_close', 'kind': 'shared_exposure', 'ref': ipath + '#/after_close/shared_exposure'},
            ])
        for i, case in enumerate(source['cases']):
            prefix = ipath + '#/cases/' + str(i)
            entry = {'case_id': case['case_id'], 'input_ref': prefix}
            if shape == 'self_contained_refusals':
                entry.update(observer=case['observer'], arguments_ref=prefix + '/arguments',
                             keywords_ref=prefix + '/keywords', result_ref=prefix + '/expected_error')
            else:
                entry['result_ref'] = prefix + '/expected_result'
            if family == 'capital_equal_member_substitution':
                members = ((0,), (1,), (0, 1))[i]
                refs = [ipath + f'#/checkpoint/credit_views/{j}' for j in members]
                _check(case['view_refs'] == refs, 'S6 member references')
                expected_ids = [f'adv-gap-{j + 1}' for j in members]
                _check([_resolve({ipath: source}, ref)['advance_id'] for ref in refs] == expected_ids
                       and case['expected_result']['ok']['claims'][0]['advance_ids'] == expected_ids,
                       'S6 member identities')
            if family == COMPETING_DRAW_FAMILY:
                order = (('adv-a', 'adv-b'), ('adv-b', 'adv-a'))[i]
                observations.extend(_competing_draw_observations(case, prefix, order))
            if family == SIBLING_DRAW_FAMILY:
                observations.extend(_sibling_observations(case, prefix, 'p1', i))
            if family == DEFAULT_SIBLING_FAMILY:
                observations.extend(_sibling_observations(case, prefix, 't2', i))
            if family == REFUND_LEG_ORDER_FAMILY:
                observations.extend(_refund_leg_order_observations(case, prefix))
            if family == REFUND_BENEFICIARY_CONFLICT_FAMILY:
                for kind, pointer in (
                    ('bind_result', 'bind_result'),
                    ('accept_30_result', 'accept_30_result'),
                    ('settlement_claim', 'after/settlement/view/claim'),
                    ('credit_claim', 'after/credit/claim'),
                    ('shared_exposure', 'after/shared_exposure'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/{pointer}'})
            if family == REFUND_EVIDENCE_GATE_FAMILY:
                outcome = ('refund_receipt', 'expected_result/ok') if case['case_id'] == 'complete' else (
                    'refund_refusal', 'expected_result/error')
                observations.extend({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/{pointer}'}
                                    for kind, pointer in (('refund_proposal', 'proposal'), outcome))
                for cut in ('before', 'after'):
                    for kind, pointer in (
                        ('settlement_claim', 'settlement/claim'),
                        ('refunded_lines', 'refundedLines'),
                        ('refund_reserved', 'refundReserved'),
                        ('credit', 'credit'),
                    ):
                        observations.append({'case_id': case['case_id'], 'kind': f'{kind}_{cut}',
                                             'ref': f'{prefix}/{cut}/{pointer}'})
            if family == PAYOUT_DISTRIBUTION_GATE_FAMILY:
                for kind, pointer in (
                    ('allocations', 'settlement_receipt/allocations'),
                    ('settlement_claim', 'after/settlement/claim'),
                    ('payout_effect', 'after/effect'),
                    ('credit_claim', 'after/credit/claim'),
                    ('credit_journal', 'after/credit/journal'),
                    ('shared_exposure', 'after/shared_exposure'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/{pointer}'})
            if family == REFUND_RESERVED_CASH_FAMILY:
                for kind, pointer in (
                    ('cash_before', 'before/cash'),
                    ('cash_after', 'after/cash'),
                    ('settlement_claim', 'after/settlement/claim'),
                    ('refund_effect', 'after/refund_effect'),
                    ('payout_effect', 'after/payout_effect'),
                    ('effect_bindings', 'after/effectBindings'),
                    ('group_bookkeeping', 'after/group'),
                    ('credit_claim', 'after/credit/claim'),
                    ('credit_journal', 'after/credit/journal'),
                    ('shared_exposure', 'after/shared_exposure'),
                    ('handoff', 'handoff'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/{pointer}'})
            if family == REFUND_AFTER_PAID_PAYOUT_FAMILY:
                for kind, pointer in (
                    ('payout_send_receipt', 'payout_send_receipt'),
                    ('payout_observations', 'payout_observations'),
                    ('cash_before', 'before/cash'),
                    ('cash_after', 'after/cash'),
                    ('settlement_claim', 'after/settlement/claim'),
                    ('refund_effect', 'after/refund_effect'),
                    ('payout_effect', 'after/payout_effect'),
                    ('effect_bindings', 'after/effectBindings'),
                    ('group_bookkeeping', 'after/group'),
                    ('credit_claim', 'after/credit/claim'),
                    ('credit_journal', 'after/credit/journal'),
                    ('shared_exposure', 'after/shared_exposure'),
                    ('handoff', 'handoff'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/{pointer}'})
            if family == SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY:
                case_id = case['case_id']
                result_base = f'{prefix}/expected_result/ok'
                if case_id in ('fresh_matched_zero_variance', 'stale_matched_receipt_gap'):
                    for kind, pointer in (
                        ('settlement_receipt', 'settlement_receipt'),
                        ('credit_receipt', 'credit_receipt'),
                        ('settlement_variance', 'variance'),
                        ('settlement_claim', 'snapshot/settlement/view/claim'),
                        ('credit_claim', 'snapshot/credit/claim'),
                        ('credit_journal', 'snapshot/credit/journal'),
                    ):
                        observations.append({'case_id': case_id, 'kind': kind, 'ref': f'{result_base}/{pointer}'})
                else:
                    observations.append({'case_id': case_id, 'kind': 'shared_exposure', 'ref': result_base})
            if family == STATEMENT_MOVEMENT_SCOPE_FAMILY:
                case_id = case['case_id']
                members = case['requests']['members']
                _check(len(members) == 2, 'statement movement member count: ' + case_id)
                result = entry['result_ref'] + '/ok'
                for j, member in enumerate(members):
                    for kind, ref in (
                        ('source_lookup', f'{result}/source_calls/{j}'),
                        ('statement_record', f'{prefix}/records/{j}'),
                        ('commit_receipt', f'{result}/commit_receipts/{j}'),
                        ('frozen_claim', f'{result}/frozen_claims/{j}'),
                        ('advance_view', f'{result}/advance_views/{j}'),
                    ):
                        observations.append({
                            'case_id': case_id, 'settlement_id': member['initiate']['settlement_id'],
                            'kind': kind, 'ref': ref,
                        })
                observations.append({'case_id': case_id, 'kind': 'shared_exposure',
                                     'ref': result + '/shared_exposure'})
            if family in (REOBSERVED_COMMIT_FAMILY, DISTRIBUTION_REPLAY_FAMILY, OFFER_CUT_FAMILY):
                for kind, pointer in (
                    ('settlement_claim', 'settlement/view/claim'),
                    ('credit_claim', 'credit/claim'),
                    ('advance_view', 'credit/views/0'),
                    ('shared_exposure', 'shared_exposure'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/after/{pointer}'})
            if family == OFFER_CUT_FAMILY:
                checkpoint = ('setup_results/3', 'history/0')[i]
                ref = f'{L1_VECTORS}#/scenarios/0/{checkpoint}/result/ok'
                _check(case['receipt_ref'] == ref, 'offer cut source receipt association: ' + case['case_id'])
                entry['receipt_ref'] = ref
                observations.append({'case_id': case['case_id'], 'kind': 'settlement_variance',
                                     'ref': f'{prefix}/after/variance'})
            if family == FROZEN_FACE_FAMILY:
                ref = FROZEN_FACE_RECEIPTS[case['case_id']]
                _check(case['receipt_ref'] == ref,
                       'frozen face source receipt association: ' + case['case_id'])
                entry.update(receipt_ref=ref, checkpoint_ref=ipath + '#/after_close')
                for kind, pointer in (('credit_claim', 'credit/claim'), ('advance_view', 'credit/views/1'),
                                      ('shared_exposure', 'shared_exposure')):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/after/{pointer}'})
            if family == PAID_GROUP_CLAIM_FAMILY:
                case_id, group_id = PAID_GROUP_CLAIM_CASES[i]
                _, sibling_id = PAID_GROUP_CLAIM_CASES[1 - i]
                receipt_ref = prefix + '/settlement_receipt'
                _check(case['selected_group_id'] == group_id and case['receipt_ref'] == receipt_ref,
                       'paid group case source association: ' + case_id)
                entry.update(source_group_ref=f'{ipath}#/inputs/order/groups/{i}', receipt_ref=receipt_ref)
                for kind, pointer in (
                    ('sibling_settlement', f'economics/orders/{PAID_GROUP_ORDER_ID}/groups/{sibling_id}/settlement'),
                    ('offer_face', 'credit/journal/0/body/face'),
                    ('advance_view', 'credit/views/0'),
                    ('shared_exposure', 'shared_exposure'),
                ):
                    observations.append({'case_id': case_id, 'kind': kind, 'ref': f'{prefix}/after/{pointer}'})
            if family == CROSS_GROUP_CAPTURE_FAMILY:
                entry.update(source_group_ref=ipath + '#/inputs/order/groups/0',
                             receipt_ref=prefix + '/settlement_results/group-a/ok')
                for kind, pointer in (
                    ('capture_admission', 'capture_steps/group-a/admission'),
                    ('capture_confirmation', 'capture_steps/group-a/completion'),
                    ('capture_conflict', 'capture_steps/group-b/admission'),
                    ('capture_ledger', 'after/economics/captures'),
                    ('group_b_settlement_refusal', 'settlement_results/group-b'),
                    ('group_b_settlement', f'after/economics/orders/{PAID_GROUP_ORDER_ID}/groups/group-b/settlement'),
                    ('offer_face', 'after/credit/journal/0/body/face'),
                    ('frozen_claim', 'after/credit/claim'),
                    ('advance_view', 'after/credit/views/0'),
                    ('shared_exposure', 'after/shared_exposure'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/{pointer}'})
            if family == REOBSERVED_COMMIT_FAMILY and i < 2:
                observations.append({'case_id': case['case_id'], 'kind': 'settlement_journal_entry',
                                     'ref': f'{prefix}/after/settlement/journal/{3 + i}'})
            if family == 'capital_commerce_refund_checkpoints':
                step = (9, 14, 15)[i]
                ref = f'{COMMERCE_RECEIPTS}#/cases/0/steps/{step}/receipt'
                _check(case['receipt_ref'] == ref, 'checkpoint receipt association: ' + case['case_id'])
                entry['receipt_ref'] = ref
            if family == 'capital_resale_distribution_checkpoints':
                step = (23, 24, 25)[i]
                ref = f'{RESALE_JOURNEY_RECEIPTS}#/steps/{step}/receipt'
                _check(case['receipt_ref'] == ref, 'checkpoint receipt association: ' + case['case_id'])
                entry['receipt_ref'] = ref
            if family == DRAW_RESTORE_FAMILY:
                case_id = case['case_id']
                ref = f'{L1_VECTORS}#/scenarios/0{DRAW_RESTORE_CHECKPOINTS[case_id]}/result/ok/settlement'
                _check(case['checkpoint_ref'] == ref, 'draw restore checkpoint association: ' + case_id)
                entry['checkpoint_ref'] = ref
            if family == FREE_PAID_FAMILY:
                case_id = case['case_id']
                path, _ = FREE_PAID_GROUPS[case_id]
                ref = path + '#/groups/0'
                _check(case['source_group_ref'] == ref, 'free/paid case source group association: ' + case_id)
                entry['source_group_ref'] = ref
            if family == OVERLAPPING_REFUNDS_FAMILY:
                ref = DISCOUNTED_LINE_VECTORS + '#/cases/4/expected_result/ok'
                _check(case['checkpoint_ref'] == ref, 'overlapping refund checkpoint association: ' + case['case_id'])
                entry['checkpoint_ref'] = ref
                for kind, pointer in (
                    ('settlement_claim', 'settlement/claim'),
                    ('refunded_lines', 'refundedLines'),
                    ('refund_reserved_leg_1', 'refundReserved/leg-1'),
                    ('refund_reserved_leg_2', 'refundReserved/leg-2'),
                    ('credit', 'credit'),
                ):
                    observations.append({'case_id': case['case_id'], 'kind': kind, 'ref': f'{prefix}/after/{pointer}'})
            if family == ASSET_GROUP_REFUND_FAMILY:
                case_id = case['case_id']
                checkpoint_ref = ASSET_CLAIM_VECTORS + '#/cases/0/expected_result/ok'
                source_group_ref = f'{PAID_ORDER_INPUT}#/groups/{(1, 0)[i]}'
                _check(case['checkpoint_ref'] == checkpoint_ref, 'asset refund checkpoint association: ' + case_id)
                _check(case['source_group_ref'] == source_group_ref, 'asset refund source group association: ' + case_id)
                request = case['request']
                arguments = request['arguments']
                group_id = ('group-token', 'group-krw')[i]
                _check(_same([request['operation'], arguments['order_id'], arguments['group_id'], arguments['line_ids']],
                             ['refund_lines', 'order-multi', group_id, ['line-1']]),
                       'asset refund request association: ' + case_id)
                entry.update(arguments_ref=prefix + '/request/arguments', checkpoint_ref=checkpoint_ref,
                             source_group_ref=source_group_ref)
                for kind, pointer in (
                    ('settlement_claim', 'economics/orders/order-multi/groups/group-krw/settlement/claim'),
                    ('effect_bindings', 'economics/effectBindings'),
                    ('effects', 'economics/effects'),
                    ('credit', 'credit'),
                    ('shared_exposure', 'shared_exposure'),
                ):
                    observations.append({'case_id': case_id, 'kind': kind, 'ref': f'{prefix}/after/{pointer}'})
            if family == 'capital_statement_component_identity':
                after_ref = prefix + '/after'
                # The L1 checkpoint has six accepted settlement entries in both branches.
                journal_ref = after_ref + '/settlement/journal/6'
                _check(case['journal_ref'] == journal_ref, 'statement journal association: ' + case['case_id'])
                observations.append({'case_id': case['case_id'], 'kind': 'statement_observation',
                                     'ref': after_ref, 'journal_ref': journal_ref})
            if family in ORDERED_CHECKPOINTS:
                label, setup, orders = ORDERED_CHECKPOINTS[family]
                order = orders[i]
                _check(_same(case['observation_order'], order),
                       f'{label} observation order: ' + case['case_id'])
                checkpoints = case['expected_result']['ok']['checkpoints']
                steps = [*setup, *order]
                _check(_same([row['step_id'] for row in checkpoints], steps),
                       f'{label} checkpoint identity/order: ' + case['case_id'])
                for j, step_id in enumerate(steps):
                    observation = {
                        'case_id': case['case_id'], 'step_id': step_id, 'kind': f'{label}_checkpoint',
                        'ref': f'{prefix}/expected_result/ok/checkpoints/{j}',
                    }
                    if (family in (REFUND_MOVEMENT_FAMILY, REFUND_OVERAGE_FAMILY, CROSS_PAYEE_FAMILY)
                            and step_id in order and step_id != 'accept'):
                        observation_ref = f'{ipath}#/inputs/observations/{step_id}'
                        report = _resolve({ipath: source}, observation_ref)
                        if report['phase'] == 'FUNDS':
                            observation.update(source_id=report['source_id'], movement_id=report['movement_id'],
                                               observation_ref=observation_ref)
                    observations.append(observation)
                if family == REFUND_OVERAGE_FAMILY:
                    step_id = order[-1]
                    final_ref = f'{prefix}/expected_result/ok/checkpoints/{len(steps) - 1}'
                    outcome = 'error' if step_id == 'funds_over' else 'receipt'
                    for kind in (outcome, 'effect', 'settlement', 'credit', 'shared_exposure'):
                        observations.append({'case_id': case['case_id'], 'step_id': step_id,
                                             'kind': kind, 'ref': f'{final_ref}/{kind}'})
            entries.append(entry)
        if family == 'capital_group_sum_boundary':
            views = source['credit_views']
            _check(type(views) is list and len(views) == 2, 'source credit-view membership')
            refs = [f'{ipath}#/credit_views/{i}' for i in range(len(views))]
            for case, expected_refs in zip(source['cases'], (refs, refs, refs[:1]), strict=True):
                _check(_same(case['view_refs'], expected_refs), 'group sum case view association: ' + case['case_id'])
            observations = [{'kind': 'source_credit_view', 'ref': ref} for ref in refs]
        return entries, observations
    _check(tuple(s['scenario_id'] for s in source['scenarios']) == ids, 'scenario membership/order')
    _check(tuple(s['scenario_id'] for s in output['scenarios']) == ids, 'output scenario membership/order')
    for i, (scenario, result_scenario) in enumerate(zip(source['scenarios'], output['scenarios'])):
        prefix = '/scenarios/' + str(i)
        sid = scenario['scenario_id']
        if shape == 'scenario_inputs':
            inputs = scenario['inputs']
            # Mirror only the existing recipe's identities, never its economic calculations.
            step_ids = ['create', 'capture_confirm', 'settle']
            step_ids += [a['advance_id'] + ':' + op for a in inputs['advances']
                         for op in ('offer', 'approve', 'bind', 'draw')]
            step_ids += ['frozen']
            step_ids += [s for action in inputs['history'] for s in (action, 'after_' + action)]
            _check([s['step_id'] for s in result_scenario['steps']] == step_ids,
                   'economics recipe/order')
            for j, step_id in enumerate(step_ids):
                entries.append({'scenario_id': sid, 'section': 'steps', 'step_id': step_id,
                                'input_granularity': 'scenario', 'input_ref': ipath + '#' + prefix + '/inputs',
                                'result_ref': opath + '#' + prefix + '/steps/' + str(j) + '/result'})
            continue
        _check((len(scenario.get('setup_steps', [])), len(scenario['steps'])) == counts[i],
               'source section membership')
        sections = [('steps', 'steps')] if shape == 'ordered_steps' else [
            ('setup_steps', 'setup_results'), ('steps', 'history')]
        for section, result_section in sections:
            steps, results = scenario[section], result_scenario[result_section]
            step_ids = [s['step_id'] for s in steps]
            _check(len(step_ids) == len(set(step_ids)), 'duplicate source step')
            _check([s['step_id'] for s in results] == step_ids, 'output step identity/order')
            for j, (step, result) in enumerate(zip(steps, results)):
                entry = {'scenario_id': sid, 'section': section, 'step_id': step['step_id'],
                         'input_ref': ipath + '#' + prefix + '/' + section + '/' + str(j),
                         'result_ref': opath + '#' + prefix + '/' + result_section + '/' + str(j) + '/result'}
                if family == DEFAULT_ORDER_FAMILY:
                    entry['arguments_ref'] = entry['input_ref'] + '/arguments'
                for key in ('operation', 'target'):
                    if key in step:
                        entry[key] = step[key]
                    # Operation/target absent from some original history result shapes.
                    if key in result:
                        _check(result[key] == step.get(key), 'output ' + key + ' association')
                entries.append(entry)
                if 'snapshot' in result:
                    observations.append({'scenario_id': sid, 'kind': 'step_snapshot', 'step_id': step['step_id'],
                                         'ref': opath + '#' + prefix + '/' + result_section + '/' + str(j) + '/snapshot'})
        if shape == 'setup_and_history':
            observations.append({'scenario_id': sid, 'kind': 'initial_snapshot',
                                 'ref': opath + '#' + prefix + '/initial_snapshot'})
            if 'restore_checks' in result_scenario:
                observations.append({'scenario_id': sid, 'kind': 'restore_checks',
                                     'ref': opath + '#' + prefix + '/restore_checks'})
    return entries, observations


def _check_statement_movement_receipts(observations, entries, documents):
    for entry in entries:
        case_id = entry['case_id']
        case = _resolve(documents, entry['input_ref'])
        rows = [row for row in observations if row.get('kind') == 'commit_receipt' and row.get('case_id') == case_id]
        _check(len(rows) == 2, 'statement movement commit observation count: ' + case_id)
        for row, member in zip(rows, case['requests']['members'], strict=True):
            sid = member['initiate']['settlement_id']
            trade_id = member['initiate']['trade_id']
            movement_id = member['commit']['movement_id']
            commit = _resolve(documents, row['ref'])
            settlement = commit['settlement']
            claim = settlement['claim']
            _check(_same([sid, trade_id, movement_id, sid, trade_id],
                         [settlement['settlement_id'], settlement['trade_id'],
                          settlement['commit_movement_id'], claim['claim_id'], claim['trade_id']]),
                   f'statement movement commit settlement/claim association: {case_id}/{sid}')


def _check_refund_after_paid_payout(source, entries, observations, documents):
    _check(_same(source['checkpoint_refs'], REFUND_AFTER_PAID_PAYOUT_CHECKPOINTS),
           'refund after paid payout checkpoint association')
    prepared_control = _resolve(documents, REFUND_AFTER_PAID_PAYOUT_CHECKPOINTS['prepared_control'])
    drawn = _resolve(documents, REFUND_AFTER_PAID_PAYOUT_CHECKPOINTS['drawn'])
    payout_done = _resolve(documents, REFUND_AFTER_PAID_PAYOUT_CHECKPOINTS['payout_done'])
    refusal = {'error': {'type': 'EconomicsLocalError', 'code': 'REFUND_INSUFFICIENT_CONFIRMED_FUNDS'}}
    obs = {(row['case_id'], row['kind']): _resolve(documents, row['ref']) for row in observations}
    for entry, case in zip(entries, source['cases'], strict=True):
        case_id = entry['case_id']
        _check(_same(_resolve(documents, entry['result_ref']), refusal),
               'refund after paid payout refusal result: ' + case_id)
        claim = obs[(case_id, 'settlement_claim')]
        _check(type(claim) is dict and _same(
            [claim.get(key) for key in ('refund_face', 'refund_outstanding', 'refund_accepted',
                                        'pg_adjustment_outstanding', 'refund_bearer_policy',
                                        'external_return_closed')],
            [10000, 10000, 0, 0, 'FIXTURE_FULL_GROSS_RECLASS', False],
        ), 'refund after paid payout must retain the full F03 obligation: ' + case_id)
        _check(obs[(case_id, 'refund_effect')] is None, 'refund after paid payout refund effect: ' + case_id)
        _check(_same(obs[(case_id, 'credit_claim')], drawn['credit']['claim'])
               and _same(obs[(case_id, 'credit_journal')], drawn['credit']['journal'])
               and _same(obs[(case_id, 'shared_exposure')], drawn['shared_exposure']),
               'refund after paid payout frozen F04 exposure: ' + case_id)
        cash_before = obs[(case_id, 'cash_before')]
        cash_after = obs[(case_id, 'cash_after')]
        _check(_same(cash_before, cash_after), 'refund after paid payout cash stability: ' + case_id)
        effect = obs[(case_id, 'payout_effect')]
        cash_tuple = [cash_before.get(key) for key in ('pool_cash', 'reserved_cash', 'available_cash')]
        if case_id == 'payout_prepared':
            _check(_same(case.get('payout_steps'), ['prepared'])
                   and obs[(case_id, 'payout_send_receipt')] is None
                   and _same(obs[(case_id, 'payout_observations')], []),
                   'refund after paid payout prepared history: ' + case_id)
            _check(_same(cash_tuple, [10000, 9700, 300]),
                   'refund after paid payout prepared cash breakdown: ' + case_id)
            _check(type(effect) is dict and _same(
                [effect.get(key) for key in ('state', 'sent', 'confirmedAmount', 'fundsAmount',
                                             'appliedAmount', 'providerOperationId')],
                ['PREPARED', False, 0, 0, 0, None],
            ), 'refund after paid payout prepared effect: ' + case_id)
            _check(_same(prepared_control, {key: case.get(key) for key in prepared_control}),
                   'refund after paid payout prepared control parity')
        else:
            _check(_same(case.get('payout_steps'), ['prepared', 'sent', 'STATUS', 'FUNDS'])
                   and type(obs[(case_id, 'payout_send_receipt')]) is dict
                   and obs[(case_id, 'payout_send_receipt')].get('dispatchDecision') == 'FIRST_SEND_INTENT',
                   'refund after paid payout paid history: ' + case_id)
            payout_obs = obs[(case_id, 'payout_observations')]
            _check(type(payout_obs) is list and len(payout_obs) == 2
                   and [row.get('phase') for row in payout_obs] == ['STATUS', 'FUNDS']
                   and [row.get('source_id') for row in payout_obs] == ['st-1', 'fn-1']
                   and payout_obs[1].get('movement_id') == 'mv-out-1',
                   'refund after paid payout observation history: ' + case_id)
            _check(_same(cash_tuple, [300, 0, 300]),
                   'refund after paid payout paid cash breakdown: ' + case_id)
            _check(type(effect) is dict and _same(
                [effect.get(key) for key in ('state', 'sent', 'confirmedAmount', 'fundsAmount',
                                             'appliedAmount', 'providerOperationId')],
                ['DONE', True, 9700, 9700, 9700, 'provider-eff-1'],
            ) and _same(effect, payout_done['effect']),
                'refund after paid payout paid effect: ' + case_id)


def _check_shared_exposure_reconcile_completeness(source, entries, observations, documents, read):
    expected_pins = [{'path': path, 'sha256': digest}
                     for path, digest in SHARED_EXPOSURE_RECONCILE_COMPLETENESS_SOURCE_PINS]
    _check(_same(source['source_pins'], expected_pins),
           'shared exposure reconcile completeness source pins')
    for path, digest in SHARED_EXPOSURE_RECONCILE_COMPLETENESS_SOURCE_PINS:
        _check(hashlib.sha256(read(path)).hexdigest() == digest,
               'shared exposure reconcile completeness source digest drift: ' + path)

    obs = {(row['case_id'], row['kind']): _resolve(documents, row['ref']) for row in observations}
    fresh_case, stale_case, group_case = source['cases']
    _check(fresh_case['claim_id'] == 'claim-fresh' and stale_case['claim_id'] == 'claim-stale'
           and _same(group_case['claim_ids'], ['claim-fresh', 'claim-stale']),
           'shared exposure reconcile completeness claim attribution')

    fresh_res = _resolve(documents, entries[0]['result_ref'])['ok']
    stale_res = _resolve(documents, entries[1]['result_ref'])['ok']
    group_res = _resolve(documents, entries[2]['result_ref'])['ok']

    for case_id, res, claim_id, expected_var, expected_sign, expected_within, expected_fresh in (
        ('fresh_matched_zero_variance', fresh_res, 'claim-fresh', 0, 'ZERO', True, True),
        ('stale_matched_receipt_gap', stale_res, 'claim-stale', -100_000, 'NEGATIVE', False, False),
    ):
        s_rec = obs[(case_id, 'settlement_receipt')]
        c_rec = obs[(case_id, 'credit_receipt')]
        var = obs[(case_id, 'settlement_variance')]
        s_claim = obs[(case_id, 'settlement_claim')]
        c_claim = obs[(case_id, 'credit_claim')]
        _check(s_rec['matched'] is True and c_rec['matched'] is True
               and s_rec['entry_count'] == 4 and c_rec['entry_count'] == 4,
               'shared exposure reconcile completeness receipt flags: ' + case_id)
        digest_same = s_rec['state_digest'] == res['snapshot']['settlement']['state_digest']
        _check(digest_same is expected_fresh,
               'shared exposure reconcile completeness freshness attribution: ' + case_id)
        _check(var['claim_id'] == claim_id and s_claim['claim_id'] == claim_id
               and c_claim['claim_id'] == claim_id,
               'shared exposure reconcile completeness claim binding: ' + case_id)
        _check(_same([var['variance'], var['sign'], var['within_tolerance']],
                     [expected_var, expected_sign, expected_within]),
               'shared exposure reconcile completeness variance attribution: ' + case_id)
        _check(_same([c_claim['open_face'], c_claim['reserved_open'], c_claim['residual_unreserved'],
                      c_claim['snapshot_frozen']], [100_000, 15_000, 85_000, True]),
               'shared exposure reconcile completeness frozen claim: ' + case_id)
        if expected_fresh:
            _check(s_claim['refund_face'] == 0 and s_claim['fixture_reclassified'] is False
                   and len(res['snapshot']['settlement']['journal']) == 4,
                   'shared exposure reconcile completeness fresh settlement: ' + case_id)
        else:
            _check(s_claim['refund_face'] == 100_000 and s_claim['fixture_reclassified'] is True
                   and len(res['snapshot']['settlement']['journal']) == 5,
                   'shared exposure reconcile completeness stale settlement: ' + case_id)

    shared_obs = obs[('group_counts_both_claims_once', 'shared_exposure')]
    _check(_same(group_res, shared_obs)
           and _same([c['claim_id'] for c in shared_obs['claims']], ['claim-fresh', 'claim-stale'])
           and _same([shared_obs['claim_count'], shared_obs['advance_count'],
                      shared_obs['limit'], shared_obs['within_limit']], [2, 2, 100_000, True])
           and _same(shared_obs['observable'], {
               'group_drawn_exposure': 30_000, 'group_repaid_exposure': 0,
               'group_outstanding_exposure': 30_000, 'group_open_face': 200_000,
               'group_reserved_open': 30_000, 'group_residual_unreserved': 170_000,
           }),
           'shared exposure reconcile completeness group report')


def _check_refund_after_resale_exposure(source, entries, documents, read):
    documents.update(_pinned_sources(
        source['source_pins'], REFUND_AFTER_RESALE_EXPOSURE_SOURCE_PINS,
        'refund after resale exposure', read,
    ))
    receipt_refs = source['inputs']['receipt_refs']
    _check(_same(receipt_refs, REFUND_AFTER_RESALE_EXPOSURE_RECEIPT_REFS),
           'refund after resale exposure receipt refs')
    pinned = {key: _resolve(documents, ref) for key, ref in receipt_refs.items()}
    ok = _resolve(documents, entries[0]['result_ref'])['ok']
    checkpoints = ok['checkpoints']
    _check(tuple(cp['step_id'] for cp in checkpoints) == REFUND_AFTER_RESALE_EXPOSURE_STEPS,
           'refund after resale exposure checkpoint order')
    by_step = {cp['step_id']: cp for cp in checkpoints}

    # Original settlement claim-1 matches RART steps 9, 18 and 19 and is never distributed.
    for step_id, pin_key in (
        ('draw', 'original_commit'),
        ('bind_refund', 'original_bind_refund'),
        ('observe_mock_cancel_acceptance', 'original_mock_acceptance'),
    ):
        view = by_step[step_id]['settlement_original']['view']
        _check(_same(view, pinned[pin_key]['settlement'])
               and view['claim']['distributed_cash'] == 0
               and view['claim']['obligations'][0]['outstanding'] == 10001,
               'refund after resale exposure original settlement association: ' + step_id)

    # Resale settlement settle-resale matches journey steps 23 and 25.
    for step_id, pin_key, expected_dist in (
        ('commit', 'resale_commit', 0),
        ('distribute', 'resale_distribute', 12000),
    ):
        view = by_step[step_id]['settlement_resale']['view']
        _check(_same(view, pinned[pin_key]['settlement'])
               and view['claim']['distributed_cash'] == expected_dist,
               'refund after resale exposure resale settlement association: ' + step_id)

    # Ownership matches step-17 receipt {listing, evidence, right} (never diagnostic_snapshot).
    expected_ownership = {
        key: pinned['ownership_transfer'][key] for key in ('listing', 'evidence', 'right')
    }
    _check(_same(ok['ownership'], expected_ownership)
           and ok['ownership']['listing']['listing_id'] == 'list-1'
           and ok['ownership']['listing']['settlement_id'] is None,
           'refund after resale exposure ownership association')

    # Class B NOT_BOUND status for settlement_link and all characterizations.
    link = ok['settlement_link']
    _check(link['contract_status'] == 'NOT_BOUND'
           and link['original_settlement_id'] == 'claim-1'
           and link['resale_settlement_id'] == 'settle-resale'
           and link['listing_id'] == 'list-1'
           and link['transfer_id'] == 'transfer-1',
           'refund after resale exposure settlement link association')
    chars = ok['characterizations']
    _check(len(chars) == 3 and all(item.get('contract_status') == 'NOT_BOUND' for item in chars),
           'refund after resale exposure class B characterizations')


def _check_refund_evidence_gate(source, documents):
    predecessor = DISCOUNTED_LINE_VECTORS + '#/cases/'
    committed = _resolve(documents, predecessor + '2/expected_result/ok/settlement')
    drawn_ref = predecessor + '3/expected_result/ok'
    drawn = _resolve(documents, drawn_ref)
    bound = _resolve(documents, predecessor + '4/expected_result/ok')
    before = dict(settlement=committed, refundedLines=[], refundReserved={}, credit=drawn['credit'])
    bound_views = {key: bound[key] for key in before}
    for case in source['cases']:
        case_id = case['case_id']
        _check(case['checkpoint_ref'] == drawn_ref, 'refund evidence drawn checkpoint: ' + case_id)
        _check(_same(case['proposal'], bound['proposal']), 'refund evidence proposal: ' + case_id)
        _check(_same(case['before'], before), 'refund evidence committed views: ' + case_id)
        after = case['after']
        if case_id == 'complete':
            _check(_same(case['expected_result'], {'ok': bound['receipt']}) and _same(after, bound_views),
                   'refund evidence complete receipt and views')
        else:
            _check(_same(case['expected_result'], {
                'error': {'type': 'EconomicsLocalError', 'code': 'REFUND_EVIDENCE_FIELDS'},
            }), 'refund evidence refusal result: ' + case_id)
            _check(_same(after['settlement']['claim'], case['before']['settlement']['claim']),
                   'refund evidence refusal must preserve the committed claim: ' + case_id)
            _check(_same(after, before), 'refund evidence refusal must preserve the committed views: ' + case_id)


def validate_index(document, read=_read):
    """Validate associations without executing consumers or re-running economic models."""
    _fields(document, 'record_schema_version record_kind normative consumer qualification nonClaims packs supporting_evidence', 'record')
    _check(document['record_schema_version'] == 'kix-capital-companion-evidence-index/1', 'record version')
    _check(document['record_kind'] == 'NON_NORMATIVE_COMPANION_EVIDENCE_INDEX', 'record kind')
    _check(document['normative'] is False and document['consumer'] == 'kix-capital', 'normative/consumer claim')
    _check(_same(document['qualification'], QUALIFICATION), 'qualification claim/type')
    _check(_same(document['nonClaims'], NON_CLAIMS), 'nonClaims claim/type')
    packs = document['packs']
    _check(type(packs) is list and [p.get('id') for p in packs] == [s[0] for s in PACKS], 'pack membership/order')
    total = 0
    for pack, spec in zip(packs, PACKS):
        family, shape, input_name, output_name, test, symbol, heading, _ids, _counts = spec
        _fields(pack, 'id shape input output replay_test guide_refs limitations entries observations', 'pack')
        _check(pack['shape'] == shape, 'pack shape')
        _check(_same(pack['limitations'], LIMITATIONS[family]), 'pack limitations claim/type')
        source = _pin_check(pack['input'], FIXTURES + input_name, read)
        output = _pin_check(pack['output'], FIXTURES + output_name, read)
        if shape in SELF_CONTAINED_SHAPES:
            _check(_same(pack['input'], pack['output']), 'self-contained artifact association')
        else:
            _check(output['fixture_sha256'] == pack['input']['sha256'], 'output fixture association')
        _symbol_check(pack['replay_test'], BASE + test, symbol, read)
        _guide_check(pack['guide_refs'], [{'path': GUIDE, 'heading': heading}], read)
        expected, observations = _expected_associations(spec, source, output)
        _check(_same(pack['entries'], expected), 'entry membership/association/order/type: ' + family)
        documents = {pack['input']['path']: source, pack['output']['path']: output}
        if family == STATEMENT_MOVEMENT_SCOPE_FAMILY:
            _pinned_sources(source['source_pins'], STATEMENT_MOVEMENT_SCOPE_SOURCE_PINS, 'statement movement', read)
            _check_statement_movement_receipts(pack['observations'], expected, documents)
        if family == PAYOUT_DISTRIBUTION_GATE_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], PAYOUT_DISTRIBUTION_GATE_SOURCE_PINS,
                                             'payout distribution gate', read))
            _check(source['checkpoint_ref'] == PAYOUT_DRAW_CHECKPOINT, 'payout draw checkpoint association')
            _check(_resolve(documents, PAYOUT_DRAW_CHECKPOINT)['step_id'] == 'drawn', 'payout drawn step identity')
        _check(_same(pack['observations'], observations), 'supplemental observation association')
        if family == REFUND_RESERVED_CASH_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], REFUND_RESERVED_CASH_SOURCE_PINS,
                                             'refund reserved cash', read))
            _check(_same(source['checkpoint_refs'], REFUND_RESERVED_CASH_CHECKPOINTS),
                   'refund reserved cash checkpoint association')
            for ref in REFUND_RESERVED_CASH_CHECKPOINTS.values():
                _resolve(documents, ref)
            refusal = _resolve(documents, expected[1]['result_ref'])
            _check(_same(refusal, {'error': {'type': 'EconomicsLocalError',
                                             'code': 'REFUND_INSUFFICIENT_CONFIRMED_FUNDS'}}),
                   'reserved cash refusal result')
            claim_ref, = (row['ref'] for row in observations
                          if row['case_id'] == 'payout_prepared' and row['kind'] == 'settlement_claim')
            claim = _resolve(documents, claim_ref)
            _check(type(claim) is dict and _same(
                [claim.get(key) for key in ('refund_face', 'refund_outstanding', 'refund_accepted',
                                            'pg_adjustment_outstanding', 'refund_bearer_policy')],
                [10000, 10000, 0, 0, 'FIXTURE_FULL_GROSS_RECLASS'],
            ), 'reserved cash refusal must retain the full F03 obligation')
        if family == REFUND_AFTER_PAID_PAYOUT_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], REFUND_AFTER_PAID_PAYOUT_SOURCE_PINS,
                                             'refund after paid payout', read))
            _check_refund_after_paid_payout(source, expected, observations, documents)
        if family == SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY:
            _check_shared_exposure_reconcile_completeness(source, expected, observations, documents, read)
        if family == REFUND_AFTER_RESALE_EXPOSURE_FAMILY:
            _check_refund_after_resale_exposure(source, expected, documents, read)
        if family == 'capital_commerce_refund_checkpoints':
            pin = {'path': COMMERCE_RECEIPTS, 'sha256': COMMERCE_RECEIPTS_SHA256}
            _check(_same(source['source_pins'], [pin]), 'Commerce receipt source pin')
            raw = read(COMMERCE_RECEIPTS)
            _check(hashlib.sha256(raw).hexdigest() == pin['sha256'], 'Commerce receipt digest drift')
            documents[COMMERCE_RECEIPTS] = decode_json(raw.decode('utf-8'))
        if family == 'capital_resale_distribution_checkpoints':
            documents.update(_resale_checkpoint_sources(source['source_pins'], read))
        if family == FREE_PAID_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], FREE_PAID_SOURCE_PINS, 'free/paid group', read))
            _check_free_paid_groups(source, pack['entries'], documents)
        if family == PAID_GROUP_CLAIM_FAMILY:
            _pinned_sources(source['source_pins'], PAID_GROUP_CLAIM_SOURCE_PINS, 'paid group claim', read)
            _check_paid_group_claim_receipts(pack['entries'], documents)
        if family == CROSS_GROUP_CAPTURE_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], CROSS_GROUP_CAPTURE_SOURCE_PINS,
                                             'cross-group capture', read))
            _check_cross_group_capture(source, pack['entries'][0], documents)
        if family == OVERLAPPING_REFUNDS_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], DISCOUNTED_LINE_SOURCE_PINS,
                                             'overlapping refund', read))
        if family == REFUND_LEG_ORDER_FAMILY:
            _pinned_sources(source['source_pins'], DISCOUNTED_LINE_SOURCE_PINS, 'refund leg order', read)
        if family == REFUND_EVIDENCE_GATE_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], DISCOUNTED_LINE_SOURCE_PINS,
                                             'refund evidence gate', read))
            _check_refund_evidence_gate(source, documents)
        if family == ASSET_GROUP_REFUND_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], ASSET_GROUP_REFUND_SOURCE_PINS,
                                             'asset refund', read))
            for entry in pack['entries']:
                arguments = _resolve(documents, entry['arguments_ref'])
                group = _resolve(documents, entry['source_group_ref'])
                _check(documents[PAID_ORDER_INPUT]['orderId'] == arguments['order_id']
                       and group['groupId'] == arguments['group_id']
                       and set(arguments['line_ids']) <= {line['lineId'] for line in group['lines']},
                       'asset refund qualified source group: ' + entry['case_id'])
        if family == DRAW_RESTORE_FAMILY:
            pins = [{'path': path, 'sha256': digest} for path, digest in L1_SOURCE_PINS]
            _check(_same(source['source_pins'], pins), 'draw restore L1 source pins')
            for path, digest in L1_SOURCE_PINS:
                raw = read(path)
                _check(hashlib.sha256(raw).hexdigest() == digest, 'draw restore L1 source digest drift: ' + path)
                if path == L1_VECTORS:
                    documents[path] = decode_json(raw.decode('utf-8'))
            journal_ref = L1_VECTORS + '#/scenarios/0/initial_snapshot/credit/journal'
            _check(source['journal_ref'] == journal_ref, 'draw restore journal association')
            _resolve(documents, journal_ref)
        if family == REOBSERVED_COMMIT_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], L1_SOURCE_PINS, 'reobserved commit L1', read))
            checkpoint_ref = L1_VECTORS + '#/scenarios/0/initial_snapshot'
            _check(source['checkpoint_ref'] == checkpoint_ref, 'reobserved commit checkpoint association')
            original = _resolve(documents, checkpoint_ref + '/settlement/journal/3')
            repeated = dict(original, op='observe_statement', idempotency_key='observe-part-1-again')
            journal_rows = [row for row in observations if row['kind'] == 'settlement_journal_entry']
            for row, expected_entry in zip(journal_rows, (original, repeated), strict=True):
                _check(_same(_resolve(documents, row['ref']), expected_entry),
                       'reobserved commit journal identity: ' + row['case_id'])
        if family == DISTRIBUTION_REPLAY_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], L1_SOURCE_PINS, 'distribution replay L1', read))
            checkpoint_ref = L1_VECTORS + '#/scenarios/0/history/3/snapshot'
            _check(source['checkpoint_ref'] == checkpoint_ref, 'distribution replay checkpoint association')
            _resolve(documents, checkpoint_ref)
        if family == OFFER_CUT_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], L1_SOURCE_PINS, 'offer cut L1', read))
            for entry in pack['entries']:
                receipt = _resolve(documents, entry['receipt_ref'])
                offered_face = _resolve(documents, entry['input_ref'] + '/after/credit/journal/0/body/face')
                _check(_same(receipt['settlement']['claim'], offered_face),
                       'offer cut face association: ' + entry['case_id'])
        if family == FROZEN_FACE_FAMILY:
            documents.update(_pinned_sources(source['source_pins'], FROZEN_FACE_SOURCE_PINS, 'frozen face', read))
            _check(source['checkpoint_ref'] == FROZEN_FACE_CHECKPOINT, 'frozen face checkpoint association')
            _resolve(documents, FROZEN_FACE_CHECKPOINT)
            closed_journal = source['after_close']['credit']['journal']
            for entry in pack['entries']:
                receipt = _resolve(documents, entry['receipt_ref'])
                journal = _resolve(documents, entry['input_ref'] + '/after/credit/journal')
                offer_index = len(closed_journal)
                _check(_same(journal[:offer_index], closed_journal),
                       'frozen face closed journal association: ' + entry['case_id'])
                offer = journal[offer_index]
                advance = _resolve(documents, entry['input_ref'] + '/after/credit/views/1')
                _check(offer['op'] == 'offer' and offer['advance_id'] == advance['advance_id']
                       and _same(receipt['settlement']['claim'], offer['body']['face']),
                       'frozen face journaled offer association: ' + entry['case_id'])
        for entry in pack['entries']:
            for key, ref in entry.items():
                if key.endswith('_ref'):
                    _resolve(documents, ref)
            if shape != 'self_contained_refusals':
                result = _resolve(documents, entry['result_ref'])
                _check(type(result) is dict and set(result) in ({'ok'}, {'error'}), 'complete result envelope')
                if family == REFUND_BENEFICIARY_CONFLICT_FAMILY:
                    case_id = entry['case_id']
                    if case_id == 'original_beneficiary':
                        view = _resolve(documents, entry['input_ref'] + '/after/settlement/view')
                        receipt = result.get('ok')
                        matches = type(receipt) is dict and _same(
                            [receipt.get('applied'), receipt.get('duplicate'), receipt.get('settlement')],
                            ['observe_mock_cancel_acceptance', False, view],
                        )
                    else:
                        matches = _same(result, {'error': {'type': 'SettlementError',
                                                           'code': 'REFUND_ACCEPTANCE_EXCEEDS_OBLIGATION'}})
                    _check(matches, 'refund beneficiary branch outcome: ' + case_id)
        for observation in observations:
            _resolve(documents, observation['ref'])
            if 'journal_ref' in observation:
                journal_entry = _resolve(documents, observation['journal_ref'])
                case_id = observation['case_id']
                fee, held = (3_000, 0) if case_id == 'fee' else (0, 3_000)
                _check(_same(journal_entry, {
                    'op': 'observe_statement', 'settlement_id': 'claim-1', 'idempotency_key': 'stmt-2',
                    'body': {'movement_id': 'part-2', 'gross': 40_000, 'amount': 37_000,
                             'fee': fee, 'held': held, 'tax': 0, 'adjustment': 0, 'adjustment_reason': None},
                }), 'statement journal body association: ' + case_id)
        total += len(expected)
    supporting = document['supporting_evidence']
    _check(type(supporting) is list and [e.get('id') for e in supporting] == [s[0] for s in SUPPORTING],
           'supporting membership/order')
    for item, (family, cls, heading) in zip(supporting, SUPPORTING):
        _fields(item, 'id artifact replay_test contract_refs guide_refs entries', 'supporting')
        path = FIXTURES + family + '_v1.json'
        source = _pin_check(item['artifact'], path, read)
        _symbol_check(item['replay_test'], BASE + 'test_' + family + '_contract.py',
                      cls + '.test_all_scenarios_replay_to_expected', read)
        _guide_check(item['contract_refs'], [{'path': CONTRACT, 'heading': heading}], read)
        _guide_check(item['guide_refs'], [{'path': GUIDE, 'heading': 'Owners and limitations'}], read)
        ids = ('V1_face_snapshot_zero', 'V2_distribution_after_snapshot_negative', 'V3_refund_not_reflected_not_bound',
               'V4_positive_observation_sign', 'V5_exact_tolerance_boundary_within', 'V6_boundary_plus_one_out_of_tolerance') if family == 'settlement_variance' else (
                   'E1_two_advances_one_claim_exact_limit', 'E2_two_claims_one_debtor_label_over_limit',
                   'E3_pool_three_claims_default_still_aggregates', 'E4_refund_after_freeze_face_unchanged',
                   'E5_exact_limit_boundary_within', 'E6_repay_then_close_reservation_released')
        _check(tuple(s['id'] for s in source['scenarios']) == ids, 'supporting scenario membership/order')
        expected = [{'scenario_id': sid, 'input_ref': path + '#/scenarios/' + str(i),
                     'result_ref': path + '#/scenarios/' + str(i) + '/expected'} for i, sid in enumerate(ids)]
        _check(_same(item['entries'], expected), 'supporting entry association')
        for entry in expected:
            _resolve({path: source}, entry['input_ref'])
            _resolve({path: source}, entry['result_ref'])
    return total


class CapitalCompanionEvidenceIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = decode_json(_read(INDEX).decode('utf-8'))

    def _reject(self, mutate, diagnostic, read=_read):
        document = copy.deepcopy(self.document)
        mutate(document)
        with self.assertRaisesRegex(AssertionError, diagnostic):
            validate_index(document, read)

    def _detached(self, pack_index, side, mutate, diagnostic):
        """Rehash altered detached JSON so a digest failure cannot mask the association check."""
        document = copy.deepcopy(self.document)
        pack = document['packs'][pack_index]
        path = pack[side]['path']
        source = decode_json(_read(path).decode('utf-8'))
        mutate(source)
        raw = canonical(source)
        for pin_side in ('input', 'output'):
            if pack[pin_side]['path'] == path:
                pack[pin_side] = _pin(path, raw)
        with self.assertRaisesRegex(AssertionError, diagnostic):
            validate_index(document, lambda p: raw if p == path else _read(p))

    def test_complete_index(self):
        self.assertEqual(validate_index(self.document), 635)
        self.assertEqual(len(self.document['packs']), 59)
        self.assertEqual([len(p['entries']) for p in self.document['packs']],
                         [98, 54, 51, 53, 63, 27, 33, 24, 15, 20, 13, 4, 4, 2, 2, 3, 4, 3, 3, 2, 2, 2, 2, 2, 2,
                          2, 2, 5, 3, 4, 2, 1, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 6, 2, 2, 2, 3, 1, 3, 44, 3, 28])
        self.assertEqual(sum(len(p['observations']) for p in self.document['packs']), 561)
        self.assertEqual(sum(len(p['entries']) for p in self.document['supporting_evidence']), 12)

    def test_refused_claim_substitution(self):
        def substitute_claim(source):
            refused, *_, complete = source['cases']
            refused['after']['settlement']['claim'] = copy.deepcopy(complete['after']['settlement']['claim'])

        pack_index = next(i for i, pack in enumerate(self.document['packs'])
                          if pack['id'] == REFUND_EVIDENCE_GATE_FAMILY)
        self._detached(pack_index, 'output', substitute_claim,
                       'refund evidence refusal must preserve the committed claim: omit_CONFIRMED_ORIGINAL_PAYMENTS')

    def test_membership_controls(self):
        for mutate in (
            lambda d: d['packs'].pop(),
            lambda d: d['packs'].append(copy.deepcopy(d['packs'][0])),
            lambda d: d['packs'].reverse(),
            lambda d: d['packs'].__setitem__(1, copy.deepcopy(d['packs'][0])),
        ):
            self._reject(mutate, 'pack membership')
        # Every family tests missing and duplicate entries. Multi-entry families also test reordering.
        for i, original in enumerate(self.document['packs']):
            positions = [0]
            if original['shape'] == 'setup_and_history':
                positions.append(next(j for j, e in enumerate(original['entries']) if e['section'] == 'steps'))
            for position in positions:
                actions = ['remove', 'duplicate']
                if position + 1 < len(original['entries']):
                    actions.append('reorder')
                for action in actions:
                    with self.subTest(pack=original['id'], position=position, action=action):
                        def mutate(d):
                            entries = d['packs'][i]['entries']
                            if action == 'remove':
                                entries.pop(position)
                            elif action == 'duplicate':
                                entries.insert(position, copy.deepcopy(entries[position]))
                            else:
                                entries[position], entries[position + 1] = entries[position + 1], entries[position]
                        self._reject(mutate, 'entry membership')
            if original['shape'] not in SELF_CONTAINED_SHAPES:
                def remove_scenario(d):
                    entries = d['packs'][i]['entries']
                    sid = entries[0]['scenario_id']
                    d['packs'][i]['entries'] = [e for e in entries if e['scenario_id'] != sid]
                self._reject(remove_scenario, 'entry membership')
        for i in range(2):
            self._reject(lambda d: d['supporting_evidence'][i]['entries'].pop(), 'supporting entry')
        self._reject(lambda d: d['supporting_evidence'].pop(), 'supporting membership')
        self._reject(lambda d: d['supporting_evidence'].append(copy.deepcopy(d['supporting_evidence'][0])),
                     'supporting membership')

    def test_association_controls(self):
        # Two valid pointers, same operation, different scenarios: resolvability
        # and the operation name alone cannot establish the correct association.
        entries = self.document['packs'][0]['entries']
        first = entries[0]
        other = next(e for e in entries if e['scenario_id'] != first['scenario_id']
                     and e['operation'] == first['operation'])
        docs = {p['path']: decode_json(_read(p['path']).decode())
                for p in (self.document['packs'][0]['input'], self.document['packs'][0]['output'])}
        self.assertIsInstance(_resolve(docs, other['result_ref']), dict)
        self._reject(lambda d: d['packs'][0]['entries'][0].__setitem__('result_ref', other['result_ref']),
                     'entry membership/association')
        self._reject(lambda d: d['packs'][0]['entries'][0].__setitem__('input_ref', other['input_ref']),
                     'entry membership/association')
        self._reject(lambda d: d['packs'][0].__setitem__('output', copy.deepcopy(d['packs'][3]['output'])),
                     'pin path association')
        self._reject(lambda d: d['packs'][1]['entries'][0].__setitem__('input_granularity', 'step'),
                     'entry membership')
        self._reject(lambda d: d['packs'][2]['entries'][0].__setitem__(
            'arguments_ref', d['packs'][2]['entries'][1]['arguments_ref']), 'entry membership')
        histories = [i for i, spec in enumerate(PACKS) if spec[1] == 'setup_and_history']
        for i in histories:
            self._reject(lambda d: d['packs'][i]['observations'].pop(), 'supplemental observation')
            self._reject(lambda d: d['packs'][i]['entries'][0].__setitem__('section', 'steps'), 'entry membership')
        self._reject(lambda d: d['supporting_evidence'][0]['entries'][0].__setitem__(
            'result_ref', d['supporting_evidence'][0]['entries'][1]['result_ref']), 'supporting entry')
        # Detached output bytes have matching fresh SHA-256 and Git blob pins.
        # Identity/order must still fail independently of those hashes.
        self._detached(0, 'output', lambda d: d['scenarios'].reverse(), 'output scenario membership')
        self._detached(0, 'output', lambda d: d['scenarios'][0]['steps'].reverse(), 'output step identity')
        self._detached(0, 'output', lambda d: d['scenarios'][0]['steps'][0].__setitem__('operation', 'capture'),
                       'output operation association')
        self._detached(0, 'output', lambda d: d['scenarios'][0]['steps'][0].__setitem__('target', 'credit'),
                       'output target association')
        self._detached(0, 'output', lambda d: d['scenarios'][0]['steps'][0].__setitem__('result', {'ok': {}, 'error': {}}),
                       'complete result envelope')
        self._detached(1, 'output', lambda d: d['scenarios'][2]['steps'].reverse(), 'economics recipe/order')
        for i in histories:
            self._detached(i, 'output', lambda d: d['scenarios'][0]['setup_results'].pop(), 'output step identity')
            self._detached(i, 'output', lambda d: d['scenarios'][0]['history'].reverse(), 'output step identity')
        # Refusal file is genuinely self-contained: update both pins, then require
        # exact case identity, rather than accepting rehashed missing/duplicate cases.
        for change in ('remove', 'duplicate', 'reorder'):
            d = copy.deepcopy(self.document)
            path = d['packs'][2]['input']['path']
            source = decode_json(_read(path).decode())
            if change == 'remove':
                source['cases'].pop()
            elif change == 'duplicate':
                source['cases'].append(copy.deepcopy(source['cases'][0]))
            else:
                source['cases'].reverse()
            raw = canonical(source)
            d['packs'][2]['input'] = d['packs'][2]['output'] = _pin(path, raw)
            with self.assertRaisesRegex(AssertionError, 'case membership'):
                validate_index(d, lambda p: raw if p == path else _read(p))

    def test_refund_identity_crossed_references(self):
        # These acceptance rows share an operation, source, amount and settlement.
        # Swapping valid pointers must still break their command/receipt association.
        def swap(document, field):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_refund_identity')
            rows = {entry['step_id']: entry for entry in pack['entries']}
            fresh, replay = rows['fresh-acceptance'], rows['replay-acceptance']
            fresh[field], replay[field] = replay[field], fresh[field]

        for field in ('input_ref', 'result_ref'):
            with self.subTest(field=field):
                self._reject(lambda d: swap(d, field), 'entry membership/association')

    def test_commerce_refund_checkpoints_crossed_references(self):
        index = next(i for i, pack in enumerate(self.document['packs'])
                     if pack['id'] == 'capital_commerce_refund_checkpoints')

        def swap(rows, field):
            bind, acceptance = rows[1:]
            bind[field], acceptance[field] = acceptance[field], bind[field]

        for field in ('input_ref', 'result_ref', 'receipt_ref'):
            with self.subTest(field=field):
                self._reject(lambda d: swap(d['packs'][index]['entries'], field),
                             'entry membership/association/order/type: capital_commerce_refund_checkpoints')
        self._detached(index, 'input', lambda d: swap(d['cases'], 'receipt_ref'),
                       'checkpoint receipt association: bind-refund')
        with self.assertRaisesRegex(AssertionError, 'Commerce receipt digest drift'):
            validate_index(self.document, lambda p: _read(p) + b'\n' if p == COMMERCE_RECEIPTS else _read(p))

    def test_resale_distribution_crossed_receipt_references(self):
        family = 'capital_resale_distribution_checkpoints'
        index = next(i for i, pack in enumerate(self.document['packs']) if pack['id'] == family)

        def swap(rows):
            commit, _, distribution = rows
            commit['receipt_ref'], distribution['receipt_ref'] = distribution['receipt_ref'], commit['receipt_ref']

        self._reject(lambda d: swap(d['packs'][index]['entries']),
                     'entry membership/association/order/type: ' + family)
        self._detached(index, 'input', lambda d: swap(d['cases']),
                       'checkpoint receipt association: settle-resale-commit')

    def test_mixed_checkpoint_crossed_references(self):
        index = next(i for i, pack in enumerate(self.document['packs'])
                     if pack['id'] == 'capital_mixed_checkpoint_views')

        def swap(document, case_id, field):
            entries = {entry['case_id']: entry for entry in document['packs'][index]['entries']}
            mixed, same = entries[case_id + '_mixed'], entries[case_id + '_same']
            mixed[field], same[field] = same[field], mixed[field]

        for case_id in ('repay', 'close'):
            for field in ('input_ref', 'result_ref'):
                with self.subTest(case=case_id, field=field):
                    self._reject(lambda d: swap(d, case_id, field), 'entry membership/association')
        self._detached(index, 'input', lambda d: d['cases'].reverse(), 'case membership/order')
        self._detached(index, 'input', lambda d: d['cases'][0].__setitem__('expected_result', {}),
                       'complete result envelope')

    def test_equal_member_crossed_references(self):
        family = 'capital_equal_member_substitution'
        pos = next(i for i, p in enumerate(self.document['packs']) if p['id'] == family)

        def cross(document):
            first, second = document['packs'][pos]['entries'][:2]
            first[field], second[field] = second[field], first[field]

        for field in ('input_ref', 'result_ref'):
            self._reject(cross, 'entry membership/association/order/type: ' + family)

        def substitute(source):
            first, second = source['cases'][:2]
            first[field] = second[field]

        for field, error in [('view_refs', 'S6 member references'), ('expected_result', 'S6 member identities')]:
            self._detached(pos, 'input', substitute, error)

    def test_omitted_exposure_members_crossed_references(self):
        def swap(document, prefix, field):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_omitted_exposure_members')
            entries = {entry['case_id']: entry for entry in pack['entries']}
            full, subset = entries[prefix + '_full'], entries[prefix + '_omit_second']
            full[field], subset[field] = subset[field], full[field]

        for prefix in ('e1', 'e2'):
            for field in ('input_ref', 'result_ref'):
                with self.subTest(pair=prefix, field=field):
                    self._reject(lambda d: swap(d, prefix, field),
                                 'entry membership/association/order/type: capital_omitted_exposure_members')

    def test_overlapping_exposure_groups_crossed_references(self):
        family = 'capital_overlapping_exposure_groups'

        def swap(document, field):
            pack = next(p for p in document['packs'] if p['id'] == family)
            ab, bc = pack['entries'][:2]
            ab[field], bc[field] = bc[field], ab[field]

        for field in ('input_ref', 'result_ref'):
            with self.subTest(field=field):
                self._reject(lambda d: swap(d, field), f'entry membership/association/order/type: {family}')

    def test_reconcile_freshness_crossed_references(self):
        def swap(document, target, collection, field):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_reconcile_freshness')
            rows = {row.get('step_id'): row for row in pack[collection]}
            replayed, fresh = rows[target + '-replay'], rows[target + '-fresh']
            replayed[field], fresh[field] = fresh[field], replayed[field]

        for target in ('settlement', 'credit'):
            for collection, field, diagnostic in (
                ('entries', 'input_ref', 'entry membership/association'),
                ('entries', 'result_ref', 'entry membership/association'),
                ('observations', 'ref', 'supplemental observation association'),
            ):
                with self.subTest(target=target, field=field):
                    self._reject(lambda d: swap(d, target, collection, field), diagnostic)

    def test_predraw_terminal_crossed_references(self):
        def swap(document, step_id, collection, field):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_predraw_terminal')
            rows = {row.get('step_id'): row for row in pack[collection]}
            original, replay = rows[step_id], rows['replay-' + step_id]
            original[field], replay[field] = replay[field], original[field]

        for step_id in ('reject-a', 'cancel-b'):
            for collection, field, diagnostic in (
                ('entries', 'input_ref', 'entry membership/association'),
                ('entries', 'result_ref', 'entry membership/association'),
                ('observations', 'ref', 'supplemental observation association'),
            ):
                with self.subTest(step_id=step_id, field=field):
                    self._reject(lambda d: swap(d, step_id, collection, field), diagnostic)

    def test_later_statement_crossed_references(self):
        # Both snapshots and both call argument sets are equal. Position still
        # distinguishes the first accepted observation from its replay.
        def swap(document, collection, field):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_later_statement')
            rows = {row.get('step_id'): row for row in pack[collection]}
            first, replayed = rows['statement-later'], rows['statement-replay']
            first[field], replayed[field] = replayed[field], first[field]

        for collection, field, diagnostic in (
            ('entries', 'input_ref', 'entry membership/association'),
            ('entries', 'result_ref', 'entry membership/association'),
            ('observations', 'ref', 'supplemental observation association'),
        ):
            with self.subTest(field=field):
                self._reject(lambda d: swap(d, collection, field), diagnostic)

    def test_payee_order_crossed_result_references(self):
        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_payee_order_recovery')
            fee_first, residual_first = pack['entries']
            fee_first['result_ref'], residual_first['result_ref'] = (
                residual_first['result_ref'], fee_first['result_ref'])

        self._reject(swap_results, 'entry membership/association/order/type: capital_payee_order_recovery')

    def test_split_capture_claim_crossed_result_references(self):
        family = 'capital_split_capture_claim'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            source_path = pack['output']['path']
            source = {source_path: decode_json(_read(source_path).decode('utf-8'))}
            unknown, confirmed = pack['entries']
            unknown['result_ref'], confirmed['result_ref'] = confirmed['result_ref'], unknown['result_ref']
            self.assertIn('ok', _resolve(source, unknown['result_ref']))
            self.assertIn('error', _resolve(source, confirmed['result_ref']))

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_fully_held_statement_crossed_result_references(self):
        family = 'capital_fully_held_statement'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            cash, held = pack['entries']
            cash['result_ref'], held['result_ref'] = held['result_ref'], cash['result_ref']
            for entry, confirmed_cash in ((cash, 0), (held, 100_000)):
                advance = _resolve(documents, entry['result_ref'])['ok']['credit']
                self.assertEqual(advance['phase'], 'DRAWN')
                self.assertEqual(advance['confirmed_cash_on_face'], confirmed_cash)

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_statement_component_identity_swapped_journal_refs(self):
        family = 'capital_statement_component_identity'
        i = next(i for i, pack in enumerate(self.document['packs']) if pack['id'] == family)
        path = self.document['packs'][i]['input']['path']
        documents = {path: decode_json(_read(path).decode('utf-8'))}

        def swap_refs(rows):
            fee, held = rows
            fee['journal_ref'], held['journal_ref'] = held['journal_ref'], fee['journal_ref']

        def swap_index_refs(document):
            observations = document['packs'][i]['observations']
            swap_refs(observations)
            for observation, held in zip(observations, (3_000, 0), strict=True):
                self.assertEqual(_resolve(documents, observation['journal_ref'])['body']['held'], held)

        def swap_bodies(source):
            fee, held = (case['after']['settlement']['journal'][6] for case in source['cases'])
            fee['body'], held['body'] = held['body'], fee['body']

        self._reject(swap_index_refs, 'supplemental observation association')
        self._detached(i, 'input', lambda source: swap_refs(source['cases']), 'statement journal association')
        self._detached(i, 'output', swap_bodies, 'statement journal body association')

    def test_offsetting_claim_gaps_crossed_result_references(self):
        family = 'capital_offsetting_claim_gaps'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            v4, v6 = pack['entries']
            v4['result_ref'], v6['result_ref'] = v6['result_ref'], v4['result_ref']
            self.assertEqual(_resolve(documents, v4['result_ref'])['ok']['claim_id'], 'claim-v2')
            self.assertEqual(_resolve(documents, v6['result_ref'])['ok']['claim_id'], 'claim-v4')

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_group_sum_boundary_crossed_references(self):
        family = 'capital_group_sum_boundary'
        i = next(i for i, pack in enumerate(self.document['packs']) if pack['id'] == family)
        path = self.document['packs'][i]['input']['path']
        documents = {path: decode_json(_read(path).decode('utf-8'))}

        def swap_refs(document, section, key):
            first, second = document['packs'][i][section][:2]
            first[key], second[key] = second[key], first[key]
            return _resolve(documents, first[key]), _resolve(documents, second[key])

        def swap_results(document):
            first, second = swap_refs(document, 'entries', 'result_ref')
            self.assertIs(first['ok']['within_limit'], False)
            self.assertIs(second['ok']['within_limit'], True)

        def swap_observations(document):
            first, second = swap_refs(document, 'observations', 'ref')
            self.assertEqual([first['amount'], second['amount']], [1, 1_000_000_000_000])

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)
        self._reject(swap_observations, 'supplemental observation association')
        self._detached(i, 'input', lambda pack: pack['cases'][0]['view_refs'].reverse(),
                       'group sum case view association: at_total')

    def test_draw_refusal_after_restore_crossed_result_references(self):
        family = 'capital_draw_refusal_after_restore'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            original, restored = pack['entries']
            original['result_ref'], restored['result_ref'] = restored['result_ref'], original['result_ref']
            self.assertEqual(_resolve(documents, original['result_ref'])['ok']['applied'], 'draw')
            self.assertEqual(_resolve(documents, restored['result_ref'])['error']['code'],
                             'SETTLEMENT_NOT_COMMITTED')

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_equal_gross_claim_binding_crossed_result_references(self):
        family = 'capital_equal_gross_claim_binding'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            matching, crossed = pack['entries']
            matching['result_ref'], crossed['result_ref'] = crossed['result_ref'], matching['result_ref']
            self.assertEqual(_resolve(documents, matching['result_ref'])['error']['code'],
                             'SETTLEMENT_BINDING_CONFLICT')
            self.assertEqual(_resolve(documents, crossed['result_ref'])['ok']['applied'], 'draw')

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_refund_versus_repayment_crossed_result_references(self):
        family = 'capital_refund_versus_repayment'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            acceptance, repayment = pack['entries']
            acceptance['result_ref'], repayment['result_ref'] = repayment['result_ref'], acceptance['result_ref']
            self.assertEqual(_resolve(documents, acceptance['result_ref'])['ok']['applied'], 'repay')
            self.assertEqual(_resolve(documents, repayment['result_ref'])['ok']['applied'],
                             'observe_mock_cancel_acceptance')

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_payout_exposure_crossed_checkpoint_references(self):
        family = 'capital_payout_exposure'

        def swap_checkpoints(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            status, funds = (pack['observations'][position] for position in (5, 12))
            status['ref'], funds['ref'] = funds['ref'], status['ref']
            self.assertEqual(_resolve(documents, status['ref'])['step_id'], 'FUNDS')
            self.assertEqual(_resolve(documents, funds['ref'])['step_id'], 'STATUS')

        self._reject(swap_checkpoints, 'supplemental observation association')

        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == family)
        self._detached(pack_index, 'output',
                       lambda d: d['cases'][0]['expected_result']['ok']['checkpoints'].reverse(),
                       'payout checkpoint identity/order')

    def test_payout_conflict_crossed_final_checkpoint_references(self):
        def swap_final_checkpoints(document):
            pack = next(p for p in document['packs'] if p['id'] == 'capital_payout_conflict_exposure')
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            funds, fence = (row for row in pack['observations'] if row['ref'].endswith('/checkpoints/6'))
            funds['ref'], fence['ref'] = fence['ref'], funds['ref']
            self.assertEqual(_resolve(documents, funds['ref'])['step_id'], 'FUNDS')
            self.assertEqual(_resolve(documents, fence['ref'])['step_id'], 'FENCED_FAILURE')

        self._reject(swap_final_checkpoints, 'supplemental observation association')

    def test_payout_distribution_gate_crossed_effect_references(self):
        def swap_effects(document):
            pack = next(p for p in document['packs'] if p['id'] == PAYOUT_DISTRIBUTION_GATE_FAMILY)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            direct, distributed = (row for row in pack['observations'] if row['kind'] == 'payout_effect')
            self.assertIsNone(_resolve(documents, direct['ref']))
            self.assertEqual(_resolve(documents, distributed['ref'])['state'], 'PREPARED')
            direct['ref'], distributed['ref'] = distributed['ref'], direct['ref']

        self._reject(swap_effects, 'supplemental observation association')

    def test_payout_distribution_gate_source_controls(self):
        document = copy.deepcopy(self.document)
        parent = next(p for p in document['packs'] if p['id'] == 'capital_payout_exposure')
        drifted = _read(PAYOUT_EXPOSURE_VECTORS) + b' '
        parent['input'] = parent['output'] = _pin(PAYOUT_EXPOSURE_VECTORS, drifted)
        with self.assertRaisesRegex(AssertionError, 'payout distribution gate source digest drift'):
            validate_index(document, lambda path: drifted if path == PAYOUT_EXPOSURE_VECTORS else _read(path))

        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == PAYOUT_DISTRIBUTION_GATE_FAMILY)
        distributed_ref = PAYOUT_DRAW_CHECKPOINT.rsplit('/', 1)[0] + '/1'
        self._detached(
            pack_index, 'input',
            lambda d: d.__setitem__('checkpoint_ref', distributed_ref),
            'payout draw checkpoint association',
        )

    def test_reserved_cash_refusal_erased_obligation(self):
        def erase_obligation(source):
            refused = source['cases'][1]
            refused['after']['settlement']['claim'] = refused['before']['settlement']['claim']

        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == REFUND_RESERVED_CASH_FAMILY)
        self._detached(pack_index, 'output', erase_obligation,
                       'reserved cash refusal must retain the full F03 obligation')

    def test_refund_after_paid_payout_swapped_histories(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == REFUND_AFTER_PAID_PAYOUT_FAMILY)

        def swap_observation_refs(document, kind):
            pack = document['packs'][pack_index]
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            prepared, paid = (row for row in pack['observations'] if row['kind'] == kind)
            self.assertNotEqual(prepared['ref'], paid['ref'])
            prepared['ref'], paid['ref'] = paid['ref'], prepared['ref']
            if kind in ('cash_before', 'cash_after'):
                self.assertEqual([_resolve(documents, row['ref'])['available_cash'] for row in (prepared, paid)],
                                 [300, 300])

        for kind in ('cash_before', 'cash_after', 'payout_effect', 'payout_observations'):
            with self.subTest(observation=kind):
                self._reject(lambda d, k=kind: swap_observation_refs(d, k),
                             'supplemental observation association')

        def swap_payout_histories(source):
            prepared, paid = source['cases']
            for field in ('payout_steps', 'payout_send_receipt', 'payout_observations', 'before'):
                prepared[field], paid[field] = paid[field], prepared[field]
            for field in ('cash', 'payout_effect'):
                prepared['after'][field], paid['after'][field] = paid['after'][field], prepared['after'][field]
            for case in (prepared, paid):
                self.assertEqual(case['before']['cash']['available_cash'], 300)
                self.assertEqual(case['expected_result']['error']['code'],
                                 'REFUND_INSUFFICIENT_CONFIRMED_FUNDS')

        def swap_cash_only(source):
            prepared, paid = source['cases']
            for cut in ('before', 'after'):
                prepared[cut]['cash'], paid[cut]['cash'] = paid[cut]['cash'], prepared[cut]['cash']
            self.assertEqual([case['before']['cash']['available_cash'] for case in (prepared, paid)], [300, 300])

        def erase_paid_obligation(source):
            paid = source['cases'][1]
            paid['after']['settlement']['claim'] = paid['before']['settlement']['claim']

        self._detached(pack_index, 'output', swap_payout_histories,
                       'refund after paid payout prepared history: payout_prepared')
        self._detached(pack_index, 'output', swap_cash_only,
                       'refund after paid payout prepared cash breakdown: payout_prepared')
        self._detached(pack_index, 'output', erase_paid_obligation,
                       'refund after paid payout must retain the full F03 obligation: payout_done')

    def test_shared_exposure_reconcile_completeness_crossed_references(self):
        pack_index = next(i for i, spec in enumerate(PACKS)
                          if spec[0] == SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY)

        def swap_result_refs(document):
            fresh, stale, _ = document['packs'][pack_index]['entries']
            fresh['result_ref'], stale['result_ref'] = stale['result_ref'], fresh['result_ref']

        def swap_variance_refs(document):
            fresh, stale = (row for row in document['packs'][pack_index]['observations']
                            if row['kind'] == 'settlement_variance')
            fresh['ref'], stale['ref'] = stale['ref'], fresh['ref']

        def substitute_matched_for_stale(source):
            fresh_ok = copy.deepcopy(source['cases'][0]['expected_result']['ok'])
            stale_ok = source['cases'][1]['expected_result']['ok']
            fresh_ok['variance']['claim_id'] = 'claim-stale'
            fresh_ok['variance']['trade_id'] = 'trade-claim-stale'
            stale_ok['variance'] = fresh_ok['variance']

        def substitute_fresh_settlement_for_stale(source):
            stale_ok = source['cases'][1]['expected_result']['ok']
            stale_ok['snapshot']['settlement']['view'] = copy.deepcopy(
                stale_ok['settlement_receipt']['settlement'])
            stale_ok['snapshot']['settlement']['state_digest'] = (
                stale_ok['settlement_receipt']['state_digest'])

        self._reject(swap_result_refs,
                     'entry membership/association/order/type: '
                     + SHARED_EXPOSURE_RECONCILE_COMPLETENESS_FAMILY)
        self._reject(swap_variance_refs, 'supplemental observation association')
        self._detached(pack_index, 'output', substitute_matched_for_stale,
                       'shared exposure reconcile completeness variance attribution: stale_matched_receipt_gap')
        self._detached(pack_index, 'output', substitute_fresh_settlement_for_stale,
                       'shared exposure reconcile completeness freshness attribution: stale_matched_receipt_gap')

    def test_refund_after_resale_exposure_associations(self):
        pack_index = next(i for i, spec in enumerate(PACKS)
                          if spec[0] == REFUND_AFTER_RESALE_EXPOSURE_FAMILY)

        def swap_resale_refs(source):
            refs = source['inputs']['receipt_refs']
            refs['resale_commit'], refs['resale_distribute'] = (
                refs['resale_distribute'], refs['resale_commit'])

        def point_ownership_at_diagnostic(source):
            source['inputs']['receipt_refs']['ownership_transfer'] = (
                RART_RECEIPTS + '#/cases/0/steps/17/diagnostic_snapshot/views')

        def distribute_original_claim(source):
            claim = source['cases'][0]['expected_result']['ok']['checkpoints'][3][
                'settlement_original']['view']['claim']
            claim['distributed_cash'] = 10001
            claim['obligations'][0]['distributed'] = 10001
            claim['obligations'][0]['outstanding'] = 0

        def bind_settlement_link(source):
            source['cases'][0]['expected_result']['ok']['settlement_link']['contract_status'] = 'BOUND'

        self._detached(pack_index, 'input', swap_resale_refs,
                       'refund after resale exposure receipt refs')
        self._detached(pack_index, 'input', point_ownership_at_diagnostic,
                       'refund after resale exposure receipt refs')
        self._detached(pack_index, 'output', distribute_original_claim,
                       'refund after resale exposure original settlement association: draw')
        self._detached(pack_index, 'output', bind_settlement_link,
                       'refund after resale exposure settlement link association')
        with self.assertRaisesRegex(AssertionError, 'refund after resale exposure source digest drift'):
            validate_index(self.document, lambda p: _read(p) + b'\n' if p == RART_RECEIPTS else _read(p))

    def test_asset_claim_isolation_crossed_result_references(self):
        family = 'capital_asset_claim_isolation'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            drawn, refused = pack['entries']
            drawn['result_ref'], refused['result_ref'] = refused['result_ref'], drawn['result_ref']
            self.assertEqual(_resolve(documents, drawn['result_ref'])['error']['code'], 'FIXTURE_MONEY_KRW_ONLY')
            self.assertEqual(_resolve(documents, refused['result_ref'])['ok']['settlement']['phase'], 'COMMITTED')

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_free_paid_claim_boundary_crossed_source_group_references(self):
        def swap_groups(document):
            pack = next(p for p in document['packs'] if p['id'] == FREE_PAID_FAMILY)
            free, paid, *_ = pack['entries']
            path = pack['input']['path']
            source = decode_json(_read(path).decode('utf-8'))
            documents = _pinned_sources(source['source_pins'], FREE_PAID_SOURCE_PINS, 'free/paid group', _read)
            self.assertEqual(_resolve(documents, paid['source_group_ref'])['groupId'], 'group-krw')
            free['source_group_ref'], paid['source_group_ref'] = paid['source_group_ref'], free['source_group_ref']
            self.assertEqual(_resolve(documents, free['source_group_ref'])['groupId'], 'group-krw')
            self.assertEqual(_resolve(documents, paid['source_group_ref'])['groupId'], 'group-1')

        self._reject(swap_groups, 'entry membership/association/order/type: ' + FREE_PAID_FAMILY)

    def test_asset_group_refund_crossed_source_group_references(self):
        documents = {PAID_ORDER_INPUT: decode_json(_read(PAID_ORDER_INPUT).decode('utf-8'))}
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == ASSET_GROUP_REFUND_FAMILY)

        def swap_groups(rows):
            token, krw = rows
            token['source_group_ref'], krw['source_group_ref'] = krw['source_group_ref'], token['source_group_ref']
            self.assertEqual([_resolve(documents, row['source_group_ref'])['groupId'] for row in rows],
                             ['group-krw', 'group-token'])

        self._reject(lambda d: swap_groups(d['packs'][pack_index]['entries']),
                     'entry membership/association/order/type: ' + ASSET_GROUP_REFUND_FAMILY)
        self._detached(pack_index, 'input', lambda d: swap_groups(d['cases']), 'asset refund source group association')

    def test_refund_effect_crossed_case_and_checkpoint_references(self):
        family = 'capital_refund_effect_checkpoints'
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == family)

        def swap_refs(document, section, positions, field, pointer, identities):
            pack = document['packs'][pack_index]
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            first, second = (pack[section][i] for i in positions)
            first[field], second[field] = second[field], first[field]
            self.assertEqual(tuple(pointer(_resolve(documents, row[field])) for row in (first, second)),
                             identities)

        self._reject(
            lambda d: swap_refs(d, 'entries', (0, 1), 'input_ref', lambda row: row['case_id'],
                                ('effect_first', 'acceptance_first')),
            'entry membership/association/order/type: ' + family)
        self._reject(
            lambda d: swap_refs(d, 'entries', (0, 1), 'result_ref',
                                lambda row: row['ok']['checkpoints'][2]['step_id'], ('STATUS', 'accept')),
            'entry membership/association/order/type: ' + family)
        self._reject(
            lambda d: swap_refs(d, 'observations', (2, 8), 'ref', lambda row: row['step_id'], ('FUNDS', 'accept')),
            'supplemental observation association')
        self._detached(pack_index, 'output',
                       lambda d: d['cases'][1]['expected_result']['ok']['checkpoints'].reverse(),
                       'refund_effect checkpoint identity/order')

    def test_split_refund_crossed_status_and_movement_references(self):
        family = 'capital_split_refund_movements'
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == family)

        def mutate(document):
            pack = document['packs'][pack_index]
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            status, funds = pack['observations'][-2:]
            status['ref'], funds['ref'] = funds['ref'], status['ref']
            self.assertEqual(_resolve(documents, status['ref'])['step_id'], 'funds_6000')
            self.assertEqual(_resolve(documents, funds['ref'])['step_id'], 'status_10000')

        self._reject(mutate, 'supplemental observation association')

    def test_refund_movement_identity_associations(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == REFUND_MOVEMENT_FAMILY)

        def final_reports(document):
            rows = document['packs'][pack_index]['observations']
            return [row for row in rows if row.get('source_id') == 'synthetic-refund-funds-f-2']

        def swap_results(document):
            path = document['packs'][pack_index]['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            reused, distinct = final_reports(document)
            reused['ref'], distinct['ref'] = distinct['ref'], reused['ref']
            self.assertEqual(_resolve(documents, reused['ref'])['step_id'], 'funds_distinct')
            self.assertEqual(_resolve(documents, distinct['ref'])['step_id'], 'funds_reused')

        def mislabel_movement(document):
            reused, distinct = final_reports(document)
            reused['movement_id'] = distinct['movement_id']

        self._reject(swap_results, 'supplemental observation association')
        self._reject(mislabel_movement, 'supplemental observation association')

    def test_refund_overage_crossed_final_snapshot_references(self):
        def swap_snapshots(document):
            pack = next(p for p in document['packs'] if p['id'] == REFUND_OVERAGE_FAMILY)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            exact, over = (row for row in pack['observations'] if row['kind'] == kind)
            self.assertNotEqual(exact['ref'], over['ref'])
            self.assertTrue(_same(_resolve(documents, exact['ref']), _resolve(documents, over['ref'])))
            exact['ref'], over['ref'] = over['ref'], exact['ref']

        for kind in ('settlement', 'credit', 'shared_exposure'):
            with self.subTest(snapshot=kind):
                self._reject(swap_snapshots, 'supplemental observation association')

    def test_cross_payee_movement_crossed_final_checkpoint_references(self):
        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == CROSS_PAYEE_FAMILY)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            reused, distinct = (row for row in pack['observations'] if row.get('source_id') == 'fn-2')
            reused['ref'], distinct['ref'] = distinct['ref'], reused['ref']
            self.assertEqual(_resolve(documents, reused['ref'])['step_id'], 'platform_funds_distinct')
            self.assertEqual(_resolve(documents, distinct['ref'])['step_id'], 'platform_funds_reused')

        self._reject(swap_results, 'supplemental observation association')

    def test_discounted_line_refund_crossed_result_references(self):
        family = 'capital_discounted_line_refund'

        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == family)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            drawn, bound = pack['entries'][3:]
            drawn['result_ref'], bound['result_ref'] = bound['result_ref'], drawn['result_ref']
            self.assertEqual(_resolve(documents, drawn['result_ref'])['ok']['receipt']['kind'], 'PARTIAL')
            self.assertEqual(_resolve(documents, bound['result_ref'])['ok']['receipt']['applied'], 'draw')

        self._reject(swap_results, 'entry membership/association/order/type: ' + family)

    def test_overlapping_line_refunds_crossed_result_references(self):
        def swap_results(document):
            pack = next(p for p in document['packs'] if p['id'] == OVERLAPPING_REFUNDS_FAMILY)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            refused, bound = pack['entries']
            refused['result_ref'], bound['result_ref'] = bound['result_ref'], refused['result_ref']
            self.assertEqual(_resolve(documents, refused['result_ref'])['ok']['refundId'], 'refund-line-b')
            self.assertEqual(_resolve(documents, bound['result_ref'])['error']['code'], 'LINE_ALREADY_REFUNDED:line-a')

        self._reject(swap_results, 'entry membership/association/order/type: ' + OVERLAPPING_REFUNDS_FAMILY)

    def test_refund_leg_order_crossed_route_references(self):
        def swap_routes(document):
            pack = next(p for p in document['packs'] if p['id'] == REFUND_LEG_ORDER_FAMILY)
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            first, second = (row for row in pack['observations']
                             if row['case_id'] == 'leg_2_first' and row['kind'] == 'original_route')
            first['ref'], second['ref'] = second['ref'], first['ref']
            self.assertEqual(_resolve(documents, first['ref'])['legId'], second['leg_id'])
            self.assertEqual(_resolve(documents, second['ref'])['legId'], first['leg_id'])

        self._reject(swap_routes, 'supplemental observation association')

    def test_refund_beneficiary_conflict_crossed_results(self):
        family = REFUND_BENEFICIARY_CONFLICT_FAMILY
        pack_index = next(i for i, pack in enumerate(self.document['packs']) if pack['id'] == family)

        def swap_refs(document):
            original, changed = document['packs'][pack_index]['entries']
            original['result_ref'], changed['result_ref'] = changed['result_ref'], original['result_ref']

        def swap_payloads(source):
            original, changed = source['cases']
            for case in (original, changed):
                self.assertEqual(case['after']['settlement']['view']['claim']['refund_outstanding'], 0)
            original['expected_result'], changed['expected_result'] = changed['expected_result'], original['expected_result']

        self._reject(swap_refs, 'entry membership/association/order/type: ' + family)
        self._detached(pack_index, 'output', swap_payloads, 'refund beneficiary branch outcome: original_beneficiary')

    def test_draw_restore_checkpoints_crossed_references(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == DRAW_RESTORE_FAMILY)
        documents = {L1_VECTORS: decode_json(_read(L1_VECTORS).decode('utf-8'))}

        def swap_checkpoints(rows):
            commit, later = rows[1:]
            self.assertEqual((commit['case_id'], later['case_id']), ('commit', 'statement-later'))
            commit['checkpoint_ref'], later['checkpoint_ref'] = later['checkpoint_ref'], commit['checkpoint_ref']
            views = [_resolve(documents, row['checkpoint_ref']) for row in (commit, later)]
            self.assertEqual([view['phase'] for view in views], ['COMMITTED', 'COMMITTED'])
            self.assertEqual([view['claim']['confirmed_cash'] for view in views], [97_000, 60_000])

        self._reject(lambda d: swap_checkpoints(d['packs'][pack_index]['entries']),
                     'entry membership/association/order/type: ' + DRAW_RESTORE_FAMILY)
        self._detached(pack_index, 'output', lambda d: swap_checkpoints(d['cases']),
                       'draw restore checkpoint association: commit')

    def test_competing_draw_crossed_winner_receipts(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == COMPETING_DRAW_FAMILY)

        def swap_refs(document):
            pack = document['packs'][pack_index]
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            left, right = [row for row in pack['observations'] if row['kind'] == 'draw_receipt']
            left['ref'], right['ref'] = right['ref'], left['ref']
            views = [_resolve(documents, row['ref'])['ok']['credit'] for row in (left, right)]
            self.assertEqual([view['advance_id'] for view in views], ['adv-b', 'adv-a'])
            self.assertEqual([view['outstanding_exposure'] for view in views], [70_000, 70_000])

        def swap_receipt_ids(source):
            left, right = [case['expected_result']['ok']['history'][0]['result']['ok']['credit']
                           for case in source['cases']]
            left['advance_id'], right['advance_id'] = right['advance_id'], left['advance_id']

        self._reject(swap_refs, 'supplemental observation association')
        self._detached(pack_index, 'output', swap_receipt_ids, 'competing draw receipt identity: a_then_b')

    def test_reobserved_commit_crossed_journal_refs(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == REOBSERVED_COMMIT_FAMILY)

        def swap_refs(document):
            pack = document['packs'][pack_index]
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            replay, repeated = [row for row in pack['observations'] if row['kind'] == 'settlement_journal_entry']
            replay['ref'], repeated['ref'] = repeated['ref'], replay['ref']
            entries = [_resolve(documents, row['ref']) for row in (replay, repeated)]
            self.assertEqual([entry['op'] for entry in entries], ['observe_statement', 'commit'])
            self.assertEqual(entries[0]['body'], entries[1]['body'])

        def substitute_commit_key(source):
            journal = source['cases'][1]['after']['settlement']['journal']
            journal[4]['idempotency_key'] = journal[3]['idempotency_key']

        self._reject(swap_refs, 'supplemental observation association')
        self._detached(pack_index, 'output', substitute_commit_key,
                       'reobserved commit journal identity: observe_same_movement')

    def test_statement_movement_scope_crossed_commit_receipts(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == STATEMENT_MOVEMENT_SCOPE_FAMILY)

        def swap_refs(document):
            pack = document['packs'][pack_index]
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            left, right = [row for row in pack['observations']
                           if row['case_id'] == 'shared_movement_id' and row['kind'] == 'commit_receipt']
            left['ref'], right['ref'] = right['ref'], left['ref']
            receipts = [_resolve(documents, row['ref']) for row in (left, right)]
            self.assertEqual([r['applied'] for r in receipts], ['commit', 'commit'])
            views = [r['settlement'] for r in receipts]
            self.assertEqual([v['claim']['claim_id'] for v in views], ['claim-h1-b', 'claim-h1-a'])
            self.assertEqual([v['gross'] for v in views], [100_000, 100_000])
            self.assertEqual([v['commit_movement_id'] for v in views], ['part-1', 'part-1'])

        def swap_receipts(source):
            receipts = source['cases'][0]['expected_result']['ok']['commit_receipts']
            receipts[0], receipts[1] = receipts[1], receipts[0]

        diagnostic = 'statement movement commit settlement/claim association: shared_movement_id/claim-h1-a'
        self._reject(swap_refs, diagnostic)
        self._detached(pack_index, 'output', swap_receipts, diagnostic)

    def test_default_order_crossed_snapshots(self):
        def swap(document):
            pack = next(p for p in document['packs'] if p['id'] == DEFAULT_ORDER_FAMILY)
            left, right = [o for o in pack['observations'] if o.get('step_id') == 'repay-part']
            left['ref'], right['ref'] = right['ref'], left['ref']

        self._reject(swap, 'supplemental observation association')

    def test_default_sibling_crossed_reads(self):
        index = next(i for i, spec in enumerate(PACKS) if spec[0] == DEFAULT_SIBLING_FAMILY)

        def cross_cut(source):
            source['cases'][2]['snapshot_ref'] = source['cases'][1]['snapshot_ref']

        def swap(source):
            reads = source['cases'][1]['expected_result']['ok']['reads']
            reads[0]['response'], reads[1]['response'] = reads[1]['response'], reads[0]['response']

        self._detached(index, 'output', cross_cut, 'default sibling source cut')
        self._detached(index, 'output', swap, 'default sibling response identity')

    def test_sibling_draw_reads_crossed_observations(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == SIBLING_DRAW_FAMILY)

        def swap_refs(document):
            pack = document['packs'][pack_index]
            left, right = [row for row in pack['observations']
                           if row['case_id'] == 'after_draw_c'
                           and row.get('subject') in {'adv-p1-a', 'adv-p1-b'}]
            left['ref'], right['ref'] = right['ref'], left['ref']
            path = pack['output']['path']
            documents = {path: decode_json(_read(path).decode('utf-8'))}
            views = [_resolve(documents, row['ref'])['response']['result'] for row in (left, right)]
            self.assertEqual([view['advance_id'] for view in views], ['adv-p1-b', 'adv-p1-a'])
            self.assertEqual([view['outstanding_exposure'] for view in views], [0, 0])

        def swap_reads(source):
            reads = source['cases'][1]['expected_result']['ok']['reads']
            reads[0], reads[1] = reads[1], reads[0]

        self._reject(swap_refs, 'supplemental observation association')
        self._detached(pack_index, 'output', swap_reads, 'sibling draw read identity: after_draw_c/adv-p1-a')

    def test_distribution_receipt_replay_crossed_references(self):
        path = FIXTURES + DISTRIBUTION_REPLAY_VECTORS
        documents = {path: decode_json(_read(path).decode('utf-8'))}

        def swap(document, section, field):
            pack = next(p for p in document['packs'] if p['id'] == DISTRIBUTION_REPLAY_FAMILY)
            rows = pack[section]
            if section == 'observations':
                rows = [row for row in rows if row['kind'] == 'settlement_claim']
            replay, new = rows
            replay[field], new[field] = new[field], replay[field]
            self.assertNotEqual(_resolve(documents, replay[field]), _resolve(documents, new[field]))

        self._reject(lambda document: swap(document, 'entries', 'result_ref'),
                     'entry membership/association/order/type: ' + DISTRIBUTION_REPLAY_FAMILY)
        self._reject(lambda document: swap(document, 'observations', 'ref'),
                     'supplemental observation association')

    def test_offer_cut_crossed_source_receipts(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == OFFER_CUT_FAMILY)
        documents = {L1_VECTORS: decode_json(_read(L1_VECTORS).decode('utf-8'))}

        def swap(rows):
            early, late = rows
            early['receipt_ref'], late['receipt_ref'] = late['receipt_ref'], early['receipt_ref']
            self.assertEqual(
                [_resolve(documents, row['receipt_ref'])['applied'] for row in rows],
                ['distribute', 'commit'],
            )

        def swap_faces(source):
            early, late = (case['after']['credit']['journal'][0]['body'] for case in source['cases'])
            early['face'], late['face'] = late['face'], early['face']

        self._reject(lambda d: swap(d['packs'][pack_index]['entries']),
                     'entry membership/association/order/type: ' + OFFER_CUT_FAMILY)
        self._detached(pack_index, 'input', lambda d: swap(d['cases']),
                       'offer cut source receipt association: offer_before_distribution')
        self._detached(pack_index, 'input', swap_faces,
                       'offer cut face association: offer_before_distribution')

    def test_frozen_face_after_close_crossed_source_receipts(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == FROZEN_FACE_FAMILY)
        documents = {L1_VECTORS: decode_json(_read(L1_VECTORS).decode('utf-8'))}

        def swap(rows):
            commit, distribution = rows
            commit['receipt_ref'], distribution['receipt_ref'] = distribution['receipt_ref'], commit['receipt_ref']
            self.assertEqual([_resolve(documents, row['receipt_ref'])['applied'] for row in rows],
                             ['distribute', 'commit'])

        def swap_faces(source):
            offer_index = len(source['after_close']['credit']['journal'])
            commit, distribution = (case['after']['credit']['journal'][offer_index]['body']
                                    for case in source['cases'])
            commit['face'], distribution['face'] = distribution['face'], commit['face']

        self._reject(lambda d: swap(d['packs'][pack_index]['entries']),
                     'entry membership/association/order/type: ' + FROZEN_FACE_FAMILY)
        self._detached(pack_index, 'input', lambda d: swap(d['cases']),
                       'frozen face source receipt association: original_commit_face')
        self._detached(pack_index, 'input', swap_faces,
                       'frozen face journaled offer association: original_commit_face')

    def test_paid_group_claim_source_crossed_receipts(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == PAID_GROUP_CLAIM_FAMILY)
        path = FIXTURES + PAID_GROUP_CLAIM_VECTORS
        documents = {path: decode_json(_read(path).decode('utf-8'))}

        def swap_refs(document):
            first, second = document['packs'][pack_index]['entries']
            first['receipt_ref'], second['receipt_ref'] = second['receipt_ref'], first['receipt_ref']
            receipts = [_resolve(documents, entry['receipt_ref'])['settlement'] for entry in (first, second)]
            self.assertEqual([receipt['gross'] for receipt in receipts], [10000, 10000])
            self.assertNotEqual(receipts[0]['settlement_id'], receipts[1]['settlement_id'])

        def swap_receipts(source):
            first, second = source['cases']
            first['settlement_receipt'], second['settlement_receipt'] = (
                second['settlement_receipt'], first['settlement_receipt'])
            for case in (first, second):
                after = case['after']
                self.assertEqual(case['settlement_receipt']['settlement']['gross'], 10000)
                self.assertEqual(sum(leg['confirmed'] for leg in after['economics']['captures']['legs']), 20000)
            first_exposure, second_exposure = (case['after']['shared_exposure']['observable'] for case in (first, second))
            self.assertTrue(_same(first_exposure, second_exposure))
            self.assertEqual(first_exposure['group_outstanding_exposure'], 6000)

        self._reject(swap_refs, 'entry membership/association/order/type: ' + PAID_GROUP_CLAIM_FAMILY)
        self._detached(pack_index, 'input', swap_receipts, 'paid group receipt association: commit_group_a')

    def test_cross_group_capture_id_swapped_attribution(self):
        pack_index = next(i for i, spec in enumerate(PACKS) if spec[0] == CROSS_GROUP_CAPTURE_FAMILY)

        def swap_capture_owner(source):
            request_a, request_b = source['inputs']['captures']
            self.assertEqual(request_a['amount'], request_b['amount'])
            case, = source['cases']
            ledger = case['after']['economics']['captures']
            capture = ledger['captures'][request_a['capture_id']]
            capture['key'][1] = request_b['group_id']
            leg_a, leg_b = ledger['legs']
            for field in ('confirmed', 'remaining'):
                leg_a[field], leg_b[field] = leg_b[field], leg_a[field]
            self.assertEqual(sum(leg['confirmed'] for leg in ledger['legs']), request_a['amount'])
            self.assertEqual(case['after']['shared_exposure']['observable']['group_outstanding_exposure'], 6000)

        self._detached(pack_index, 'input', swap_capture_owner, 'cross-group capture attribution')

    def test_pin_controls(self):
        for i in range(len(PACKS)):
            for side in ('input', 'output'):
                for field in ('sha256', 'gitBlob'):
                    with self.subTest(pack=i, side=side, field=field):
                        self._reject(lambda d: d['packs'][i][side].__setitem__(field, '0' * (64 if field == 'sha256' else 40)),
                                     'pin digest drift')
                path = self.document['packs'][i][side]['path']
                with self.assertRaisesRegex(AssertionError, 'pin digest drift'):
                    validate_index(self.document, lambda p: _read(p) + b' ' if p == path else _read(p))
        for i in range(2):
            self._reject(lambda d: d['supporting_evidence'][i]['artifact'].__setitem__('gitBlob', '0' * 40),
                         'pin digest drift')
        self._detached(0, 'output', lambda d: d.__setitem__('fixture_sha256', '0' * 64), 'output fixture association')
        self._reject(lambda d: d['packs'][0]['input'].__setitem__('extra', None), 'pin requires')

    def test_reference_controls(self):
        for pack in self.document['packs'] + self.document['supporting_evidence']:
            path, symbol = pack['replay_test']['path'], pack['replay_test']['symbol']
            for name in symbol.split('.'):
                raw = _read(path).replace(name.encode(), (name + '_removed').encode())
                with self.subTest(path=path, name=name):
                    with self.assertRaisesRegex(AssertionError, 'replay symbol absent'):
                        validate_index(self.document, lambda p: raw if p == path else _read(p))
        self._reject(lambda d: d['packs'][0]['replay_test'].__setitem__('symbol', 'Other.test_missing'), 'replay location')
        self._reject(lambda d: d['packs'][0]['guide_refs'][0].__setitem__('heading', 'invented'), 'guide association')
        for path in (GUIDE, CONTRACT):
            with self.assertRaisesRegex(AssertionError, 'guide heading absent'):
                validate_index(self.document, lambda p: b'# no cited headings\n' if p == path else _read(p))

    def test_qualification_controls(self):
        for key, value in (
            ('externalConsumerAcceptance', 'VERIFIED'), ('evidenceClass', 'A'),
            ('observationMapping', 'BOUND'), ('repair', 'AUTOMATIC'),
            ('refundComponent', 'BOUND'), ('authorizesExposure', True),
            ('authorizesExposure', 0), ('mutatesState', True), ('failClosed', 1),
            ('productLimits', {'status': 'DETERMINED', 'owner': 'Astra'}),
            ('legalResponsibility', {'status': 'UNDETERMINED', 'owner': 'Astra'}),
        ):
            with self.subTest(key=key, value=value):
                self._reject(lambda d: d['qualification'].__setitem__(key, value), 'qualification claim/type')
        for key in QUALIFICATION:
            self._reject(lambda d: d['qualification'].pop(key), 'qualification claim/type')
        for i in range(len(NON_CLAIMS)):
            self._reject(lambda d: d['nonClaims'].pop(i), 'nonClaims')
        for i in range(len(PACKS)):
            self._reject(lambda d: d['packs'][i]['limitations'].clear(), 'limitations')
        self._reject(lambda d: d.__setitem__('normative', 0), 'normative/consumer')
        self._reject(lambda d: d.__setitem__('extra', True), 'record requires')

    def test_json_and_pointer_controls(self):
        for raw in ('{"packs": [], "packs": []}', '{"x": NaN}', '{"x": Infinity}'):
            with self.assertRaises(FixtureError):
                decode_json(raw)
        docs = {'p.json': {'a/b': {'~name': [None, False, 1.0]}}}
        self.assertIsNone(_resolve(docs, 'p.json#/a~1b/~0name/0'))
        self.assertIs(_resolve(docs, 'p.json#/a~1b/~0name/1'), False)
        self.assertIs(type(_resolve(docs, 'p.json#/a~1b/~0name/2')), float)
        for ref in ('p.json', 'p.json#', 'p.json#/a~2b', 'p.json#/a~1b/~0name/-1',
                    'p.json#/a~1b/~0name/01', 'p.json#/a~1b/~0name/3',
                    'p.json#/a~1b/~0name/-', 'p.json#/missing', '../p.json#/a', 'p.json#/a#b'):
            with self.subTest(ref=ref):
                with self.assertRaises(AssertionError):
                    _resolve(docs, ref)
        # Omission, null, booleans and floating values survive strict decoding.
        refusal = decode_json(_read(self.document['packs'][2]['input']['path']).decode())
        cases = {c['case_id']: c for c in refusal['cases']}
        self.assertEqual(cases['V01_tolerance_omitted']['keywords'], {})
        self.assertIsNone(cases['V08_tolerance_null']['keywords']['tolerance'])
        self.assertIs(cases['V02_tolerance_true']['keywords']['tolerance'], True)
        self.assertIs(type(cases['V05_tolerance_integer_float']['keywords']['tolerance']), float)
