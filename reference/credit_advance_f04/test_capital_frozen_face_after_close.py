"""Replay two receipt-sourced draws from one synthetic F04 close."""
from __future__ import annotations

from copy import deepcopy
import unittest

from credit_fixture import exact_fields
from credit_fsm import CreditError, CreditMachine
from settlement_credit_boundary_vectors import canonical, SettlementMachine
from test_capital_companion_evidence_index import (
    FIXTURES, FROZEN_FACE_CHECKPOINT, FROZEN_FACE_RECEIPTS, FROZEN_FACE_SOURCE_PINS,
    FROZEN_FACE_VECTORS, L1_SOURCE_PINS, ROOT, _resolve,
)
from test_capital_later_statement_vectors import check_execution_flags, validate_fixture
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha, snapshot
from test_capital_refund_composition_vectors import snapshot as offer_cut_snapshot

VECTORS = ROOT / FIXTURES / FROZEN_FACE_VECTORS
VERSION = 'capital-frozen-face-after-close/1'
KIND = 'SYNTHETIC_FROZEN_FACE_AFTER_CLOSE_VECTORS'
SOURCE_PINS = [{'path': path, 'sha256': digest} for path, digest in FROZEN_FACE_SOURCE_PINS]
REPAYMENT = 15_000
ORIGINAL_ADVANCE = 'adv-1'
CLAIM = 'claim-1'


def restore(checkpoint):
    settlement = SettlementMachine.restore(checkpoint['settlement']['journal'])
    credit = CreditMachine.restore(checkpoint['credit']['journal'], settlement_source=settlement)
    return settlement, credit


def replay_close(inputs, checkpoint):
    settlement, credit = restore(checkpoint)
    same(checkpoint, offer_cut_snapshot(inputs, settlement, credit))
    repay = credit.repay(ORIGINAL_ADVANCE, idempotency_key='repay-before-redraw',
                         repay_id='repay-before-redraw', sequence=1, amount=REPAYMENT)
    close = credit.close(ORIGINAL_ADVANCE, idempotency_key='close-before-redraw')
    return {'repay_result': {'ok': repay}, 'close_result': {'ok': close},
            'after_close': snapshot(inputs, settlement, credit)}


def replay_draw(inputs, after_close, case_id, receipt_ref, receipt):
    settlement, credit = restore(after_close)
    same(after_close, snapshot(inputs, settlement, credit))
    advance_id = f'adv-{case_id}'
    draw_id = f'draw-{case_id}'
    beneficiary_role = after_close['credit']['views'][0]['beneficiary_role']
    offer = credit.offer(advance_id, idempotency_key=f'offer-{case_id}',
                         face=deepcopy(receipt['settlement']['claim']), amount=REPAYMENT,
                         beneficiary_role=beneficiary_role)
    approve = credit.approve(advance_id, idempotency_key=f'approve-{case_id}')
    bind = credit.bind_settlement(advance_id, idempotency_key=f'bind-{case_id}', settlement_id=CLAIM)
    branch_inputs = dict(inputs, advance_ids=[ORIGINAL_ADVANCE, advance_id])
    before_draw = snapshot(branch_inputs, settlement, credit)
    try:
        result = {'ok': credit.draw(advance_id, idempotency_key=draw_id, draw_id=draw_id)}
    except CreditError as error:
        result = {'error': {'type': type(error).__name__, 'code': error.code}}
    return ({'case_id': case_id, 'receipt_ref': receipt_ref, 'offer_result': {'ok': offer},
             'approve_result': {'ok': approve}, 'bind_result': {'ok': bind}, 'expected_result': result,
             'after': snapshot(branch_inputs, settlement, credit)}, before_draw)


class CapitalFrozenFaceAfterCloseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = load(VECTORS)
        exact_fields(cls.vectors, {'fixture_version', 'fixture_kind', 'synthetic_only', 'provenance',
                                   'source_pins', 'checkpoint_ref', 'repay_result', 'close_result',
                                   'after_close', 'cases'}, 'vectors')
        same([VERSION, KIND, True, PROVENANCE, SOURCE_PINS, FROZEN_FACE_CHECKPOINT],
             [cls.vectors[key] for key in ('fixture_version', 'fixture_kind', 'synthetic_only',
                                           'provenance', 'source_pins', 'checkpoint_ref')])
        cls.documents = {}
        for path, digest in FROZEN_FACE_SOURCE_PINS:
            same(digest, sha((ROOT / path).read_bytes()))
            cls.documents[path] = load(ROOT / path)
        offer_cut = cls.documents[FROZEN_FACE_SOURCE_PINS[0][0]]
        same('offer_before_distribution', offer_cut['cases'][0]['case_id'])
        cls.checkpoint = _resolve(cls.documents, cls.vectors['checkpoint_ref'])
        cls.inputs = validate_fixture(cls.documents[L1_SOURCE_PINS[0][0]])
        same([CLAIM, [ORIGINAL_ADVANCE], 'synthetic-later-statement-pool', 100_000],
             [cls.inputs[key] for key in ('claim_id', 'advance_ids', 'group_id', 'limit')])
        cls.cases = cls.vectors['cases']
        same(list(FROZEN_FACE_RECEIPTS.items()), [(row['case_id'], row['receipt_ref']) for row in cls.cases])

    def assert_offer_face(self, case, offer):
        receipt = _resolve(self.documents, case['receipt_ref'])
        self.assertEqual(canonical(receipt['settlement']['claim']), canonical(offer['body']['face']),
                         'offer face differs from source receipt: ' + case['case_id'])

    def assert_exposure(self, checkpoint, *, drawn, repaid, outstanding, reserved, residual, advances):
        claim = checkpoint['credit']['claim']
        same([True, 100_000, reserved, residual],
             [claim[key] for key in ('snapshot_frozen', 'open_face', 'reserved_open', 'residual_unreserved')])
        exposure = checkpoint['shared_exposure']
        same({'group_drawn_exposure': drawn, 'group_repaid_exposure': repaid,
              'group_outstanding_exposure': outstanding, 'group_open_face': 100_000,
              'group_reserved_open': reserved, 'group_residual_unreserved': residual}, exposure['observable'])
        same([advances, 1, 'synthetic-later-statement-pool', 100_000, True],
             [exposure[key] for key in ('advance_count', 'claim_count', 'group_id', 'limit', 'within_limit')])
        same({'code': 'SHARED_EXPOSURE_NOT_BOUND', 'contract_status': 'NOT_BOUND', 'repair': 'NONE'},
             exposure['mapping'])
        same([True, False, False, 'NOT_BOUND'], [exposure[key] for key in
             ('fail_closed', 'mutates_state', 'authorizes_exposure', 'refund_component')])
        for view in checkpoint['credit']['views']:
            terms = view['open_terms']['terms']['limit-recalculation']
            same(['UNDETERMINED', None], [terms['policy_number_status'], terms['decided_value']])

    def test_frozen_face_after_close(self):
        self.assertEqual(len(self.checkpoint['settlement']['journal']), 5)
        self.assertEqual(len(self.checkpoint['credit']['journal']), 4)
        closed = replay_close(self.inputs, self.checkpoint)
        for key, value in closed.items():
            same(self.vectors[key], value)
        repay = closed['repay_result']['ok']
        same([False, 'repay'], [repay['duplicate'], repay['applied']])
        same([15_000, 15_000, 0, 15_000], [repay['credit'][key] for key in
             ('drawn_exposure', 'repaid_exposure', 'outstanding_exposure', 'reserved_open')])
        after_close = closed['after_close']
        closed_advance, = after_close['credit']['views']
        close = closed['close_result']['ok']
        same([False, 'close', closed_advance], [close['duplicate'], close['applied'], close['credit']])
        same(['CLOSED', 'RELEASED', True, 0, 0], [closed_advance[key] for key in
             ('phase', 'note_status', 'snapshot_frozen', 'outstanding_exposure', 'reserved_open')])
        same(self.checkpoint['settlement'], after_close['settlement'])
        same(self.checkpoint['credit']['journal'], after_close['credit']['journal'][:-2])
        same(['repay', 'close'], [row['op'] for row in after_close['credit']['journal'][-2:]])
        self.assert_exposure(after_close, drawn=15_000, repaid=15_000, outstanding=0,
                             reserved=0, residual=100_000, advances=1)
        check_execution_flags(self, closed)

        for expected, (receipt_operation, face_amount) in zip(self.cases, (('commit', 100_000),
                                                                           ('distribute', 40_000)), strict=True):
            case_id, receipt_ref = expected['case_id'], expected['receipt_ref']
            with self.subTest(case=case_id):
                receipt = _resolve(self.documents, receipt_ref)
                same(receipt_operation, receipt['applied'])
                same(face_amount, sum(row['outstanding'] for row in receipt['settlement']['claim']['obligations']))
                actual, before_draw = replay_draw(self.inputs, after_close, case_id, receipt_ref, receipt)
                same(expected, actual)
                after = actual['after']
                same(after_close['settlement'], after['settlement'])
                journal = after['credit']['journal']
                closed_journal = after_close['credit']['journal']
                same(closed_journal, journal[:len(closed_journal)])
                new_entries = journal[len(closed_journal):]
                advance = after['credit']['views'][1]
                self.assert_offer_face(actual, new_entries[0])
                same([advance['advance_id']] * len(new_entries), [entry['advance_id'] for entry in new_entries])
                same([15_000, CLAIM, closed_advance['beneficiary_role']],
                     [advance[key] for key in ('amount', 'settlement_id', 'beneficiary_role')])
                for field, op, phase in (('offer_result', 'offer', 'OFFERED'),
                                         ('approve_result', 'approve', 'APPROVED'),
                                         ('bind_result', 'bind_settlement', 'APPROVED')):
                    result = actual[field]['ok']
                    same([False, op, phase], [result['duplicate'], result['applied'], result['credit']['phase']])
                same(before_draw['credit']['views'][1], actual['bind_result']['ok']['credit'])

                if case_id == 'original_commit_face':
                    same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in new_entries])
                    result = actual['expected_result']['ok']
                    same([False, 'draw', advance], [result['duplicate'], result['applied'], result['credit']])
                    same(['DRAWN', 'NOTED', True, True, f'draw-{case_id}', 15_000, 0, 15_000],
                         [advance[key] for key in ('phase', 'note_status', 'snapshot_frozen',
                          'mock_settlement_commit_observed', 'draw_id', 'drawn_exposure',
                          'repaid_exposure', 'outstanding_exposure')])
                    self.assert_exposure(after, drawn=30_000, repaid=15_000, outstanding=15_000,
                                         reserved=15_000, residual=85_000, advances=2)
                else:
                    same({'error': {'type': 'CreditError', 'code': 'FACE_SNAPSHOT_FROZEN'}},
                         actual['expected_result'])
                    same(['offer', 'approve', 'bind_settlement'], [entry['op'] for entry in new_entries])
                    same(before_draw, after)
                    same(['APPROVED', None, 0, 0, 0], [advance[key] for key in
                         ('phase', 'draw_id', 'drawn_exposure', 'repaid_exposure', 'outstanding_exposure')])
                    same(after_close['shared_exposure'], after['shared_exposure'])
                    self.assert_exposure(after, drawn=15_000, repaid=15_000, outstanding=0,
                                         reserved=0, residual=100_000, advances=1)
                check_execution_flags(self, [receipt, actual])

    def test_swapped_source_receipts(self):
        commit, distribution = deepcopy(self.cases)
        commit['receipt_ref'], distribution['receipt_ref'] = distribution['receipt_ref'], commit['receipt_ref']
        offer_index = len(self.vectors['after_close']['credit']['journal'])
        for case in (commit, distribution):
            with self.subTest(case=case['case_id']):
                offer = case['after']['credit']['journal'][offer_index]
                with self.assertRaisesRegex(AssertionError, 'offer face differs from source receipt: ' + case['case_id']):
                    self.assert_offer_face(case, offer)
