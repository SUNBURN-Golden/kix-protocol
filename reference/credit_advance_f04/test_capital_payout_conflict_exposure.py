"""Replay contradictory synthetic organizer payout facts against frozen F04 credit."""

import copy
import hashlib
from pathlib import Path
import unittest

from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_payout_exposure import _inputs, _replay


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_payout_conflict_exposure_vectors_v1.json'
PARENT = 'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json'
SOURCE_PINS = [
    {'path': PARENT, 'sha256': '72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05'},
]
CASES = (('funds_first', ['FUNDS', 'FENCED_FAILURE']), ('fence_first', ['FENCED_FAILURE', 'FUNDS']))


def _replay_pack():
    inputs = _inputs()
    inputs['observations'] = {
        'FUNDS': inputs['observations']['FUNDS'],
        'FENCED_FAILURE': {
            'source_id': 'fence-1', 'fence_ref': 'provider-final-record',
            'fence_provenance': 'synthetic_final_provider_fence',
        },
    }
    return {
        'fixture_version': 'capital-payout-conflict-exposure/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_PAYOUT_CONFLICT_EXPOSURE',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'inputs': inputs,
        'cases': [_replay(inputs, *case) for case in CASES],
    }


class CapitalPayoutConflictExposureTests(unittest.TestCase):
    def _assert_conflict(self, inputs, case_id, first, final):
        payout = inputs['payout']
        observations = inputs['observations']
        if case_id == 'funds_first':
            first_receipt = {'state': 'OUTCOME_UNKNOWN', 'confirmed': False,
                             'fundsObserved': True, 'review': False}
            funds_amount = 9700
            final_receipt = {'state': 'EVIDENCE_CONFLICT', 'review': True, 'reservationReleased': False}
            reason = 'FINAL_FAILURE_CONTRADICTS_POSITIVE_FACT'
            phase = 'FENCED_FAILURE'
            body_fields = {'fenceRef': observations[phase]['fence_ref'],
                           'fenceProvenance': observations[phase]['fence_provenance']}
        else:
            first_receipt = {'state': 'FAILED_FENCED'}
            funds_amount = 0
            final_receipt = {'state': 'EVIDENCE_CONFLICT', 'review': True, 'financialApplication': False}
            reason = 'POSITIVE_FACT_AFTER_FINAL_FAILURE'
            phase = 'FUNDS'
            body_fields = {'movementId': observations[phase]['movement_id']}

        same(first_receipt, first['receipt'])
        same([first_receipt['state'], False, funds_amount, 0, payout['provider_operation_id']],
             [first['effect'][key] for key in ('state', 'conflict', 'fundsAmount', 'appliedAmount',
                                               'providerOperationId')])

        effect = final['effect']
        self.assertEqual(canonical(funds_amount), canonical(effect['fundsAmount']), 'final payout fundsAmount')
        same(final_receipt, final['receipt'])
        same(['EVIDENCE_CONFLICT', True, 0, payout['provider_operation_id']],
             [effect[key] for key in ('state', 'conflict', 'appliedAmount', 'providerOperationId')])
        fact, = effect['conflictingFacts']
        same(reason, fact['reason'])
        body_fields.update(phase=phase, sourceId=observations[phase]['source_id'], effectId=payout['effect_id'],
                           providerOperationId=payout['provider_operation_id'], amount=payout['amount'])
        same(body_fields, {key: fact['body'][key] for key in body_fields})

    def test_payout_conflict_exposure(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])
        parent = load(ROOT / PARENT)
        parent_prefix = parent['cases'][0]['expected_result']['ok']['checkpoints'][:5]
        actual = _replay_pack()

        for case in actual['cases']:
            with self.subTest(case=case['case_id']):
                history = case['expected_result']['ok']['checkpoints']
                same(['drawn', 'distributed', 'completed', 'prepared', 'sent', *case['observation_order']],
                     [row['step_id'] for row in history])
                same(parent_prefix, history[:5])
                sent, first, final = history[4:]
                same('FIRST_SEND_INTENT', sent['receipt']['dispatchDecision'])
                self._assert_conflict(actual['inputs'], case['case_id'], first, final)

                journal = sent['credit']['journal']
                same(['offer', 'approve', 'bind_settlement', 'draw'], [row['op'] for row in journal])
                face = journal[0]['body']['face']
                self.assertIs(sent['credit']['claim']['snapshot_frozen'], True)
                same(history[0]['settlement']['claim'], face)
                same(['KRW', 10000, 0, 10000], [face[key] for key in (
                    'currency', 'confirmed_cash', 'distributed_cash', 'undistributed_cash')])
                same([['organizer-1', 9700], ['platform', 300]],
                     [[row['payee'], row['distributed']] for row in sent['settlement']['claim']['obligations']])
                same({'group_drawn_exposure': 6000, 'group_outstanding_exposure': 6000,
                      'group_repaid_exposure': 0, 'group_open_face': 10000,
                      'group_reserved_open': 6000, 'group_residual_unreserved': 4000},
                     sent['shared_exposure']['observable'])
                for row in (first, final):
                    for field in ('settlement', 'credit', 'shared_exposure'):
                        self.assertEqual(canonical(sent[field]), canonical(row[field]),
                                         f'{row["step_id"]} changed {field} after send')

        self.assertEqual(PACK.read_bytes(), canonical(actual))

    def test_swapped_final_checkpoints_fail(self):
        actual = _replay_pack()
        detached = copy.deepcopy(actual['cases'])
        funds, fence = (case['expected_result']['ok']['checkpoints'] for case in detached)
        funds[-1], fence[-1] = fence[-1], funds[-1]
        for case, history in zip(detached, (funds, fence), strict=True):
            with self.subTest(case=case['case_id']):
                with self.assertRaisesRegex(AssertionError, 'final payout fundsAmount'):
                    self._assert_conflict(actual['inputs'], case['case_id'], *history[-2:])


if __name__ == '__main__':
    unittest.main()
