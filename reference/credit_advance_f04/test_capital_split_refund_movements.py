"""Replay a fully accepted F03 refund with two synthetic cash movements."""

import copy
import hashlib
import unittest

from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load
from test_capital_refund_effect_checkpoints import (
    FIXTURES,
    PACK as PREDECESSOR,
    ROOT,
    SOURCE_PINS as PREDECESSOR_SOURCE_PINS,
    _checkpoints,
    _effect_amounts,
    _inputs,
    _refund_amounts,
    _replay,
)


PACK = ROOT / FIXTURES / 'capital_split_refund_movements_vectors_v1.json'
SOURCE_PINS = [
    *PREDECESSOR_SOURCE_PINS,
    {'path': PREDECESSOR.relative_to(ROOT).as_posix(),
     'sha256': '35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2'},
]
CASE_ID = 'acceptance_first_split'
ORDER = ['accept', 'status_4000', 'funds_4000', 'status_10000', 'funds_6000']


def _split_inputs():
    inputs = _inputs()
    inputs['observations'] = {
        'status_4000': {'phase': 'STATUS', 'status': 'SUCCESS', 'amount': 4000,
                        'source_id': 'synthetic-refund-status-f-1'},
        'funds_4000': {'phase': 'FUNDS', 'amount': 4000,
                       'source_id': 'synthetic-refund-funds-f-1',
                       'movement_id': 'synthetic-return-movement-f-1'},
        'status_10000': {'phase': 'STATUS', 'status': 'SUCCESS', 'amount': 10000,
                         'source_id': 'synthetic-refund-status-f-2'},
        'funds_6000': {'phase': 'FUNDS', 'amount': 6000,
                       'source_id': 'synthetic-refund-funds-f-2',
                       'movement_id': 'synthetic-return-movement-f-2'},
    }
    return inputs


class CapitalSplitRefundMovementsTests(unittest.TestCase):
    def test_split_refund_movements(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        inputs = _split_inputs()
        case = _replay(inputs, CASE_ID, ORDER)
        self._assert_checkpoint_semantics(case)

        predecessor = load(PREDECESSOR)['cases'][0]
        self.assertEqual(predecessor['case_id'], 'acceptance_first')
        self.assertEqual(canonical(_checkpoints(case)[:3]), canonical(_checkpoints(predecessor)[:3]))
        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-split-refund-movements/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_SPLIT_REFUND_MOVEMENTS',
            'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': [case],
        }))

    def _assert_checkpoint_semantics(self, case):
        self.assertEqual(case['case_id'], CASE_ID)
        self.assertEqual(case['observation_order'], ORDER)
        history = _checkpoints(case)
        self.assertEqual([row['step_id'] for row in history], ['drawn', 'refund_intent', *ORDER])
        self.assertEqual([row['group_phase'] for row in history], ['SETTLED', *(['REFUNDED'] * 6)])
        drawn, intent, accepted = history[:3]
        self.assertIsNone(drawn['effect'])
        self.assertEqual(_refund_amounts(drawn), (0, 0, 0, 0))
        self.assertEqual(_refund_amounts(intent), (10000, 0, 10000, 0))
        self.assertEqual(accepted['receipt']['applied'], 'observe_mock_cancel_acceptance')
        self.assertEqual(accepted['receipt']['settlement'], accepted['settlement'])

        # Amounts are independent of the replay and of the recorded fixture.
        expected_effects = (
            ('OUTCOME_UNKNOWN', 0, 0, 0),
            ('OUTCOME_UNKNOWN', 0, 0, 0),
            ('OUTCOME_UNKNOWN', 4000, 0, 0),
            ('OUTCOME_UNKNOWN', 4000, 4000, 4000),
            ('OUTCOME_UNKNOWN', 10000, 4000, 4000),
            ('DONE', 10000, 10000, 10000),
        )
        for row, expected in zip(history[1:], expected_effects, strict=True):
            effect = row['effect']
            self.assertEqual((effect['state'], *_effect_amounts(row)), expected,
                             f'cash effect amounts at {row["step_id"]}')
            self.assertEqual((effect['routeProfile'], effect['currency'], effect['amount']),
                             ('CASH_REFUND_FIXTURE', 'KRW', 10000))
            self.assertEqual(effect['request']['effectId'], 'effect-refund-f')
            self.assertEqual(effect['requestHash'], intent['effect']['requestHash'])

        for row in history[2:]:
            self.assertEqual(_refund_amounts(row), (10000, 10000, 0, 10000), row['step_id'])
            self.assertEqual(row['settlement'], accepted['settlement'], row['step_id'])
        for row in history[3:]:
            effect = row['effect']
            self.assertEqual(effect['providerOperationId'], 'synthetic-provider-refund-f')
            self.assertEqual(row['receipt'], {
                'state': effect['state'], 'confirmed': effect['confirmedAmount'] == 10000,
                'fundsObserved': effect['fundsAmount'] == 10000, 'review': False,
            }, row['step_id'])

        views = drawn['credit']['views']
        self.assertEqual([(v['advance_id'], v['outstanding_exposure'], v['repaid_exposure']) for v in views],
                         [('advance-f-1', 6000, 0), ('advance-f-2', 4000, 0)])
        self.assertTrue(all(v['snapshot_frozen'] for v in [drawn['credit']['claim'], *views]))
        self.assertEqual([entry['op'] for entry in drawn['credit']['journal']],
                         ['offer', 'approve', 'bind_settlement', 'draw'] * 2)
        exposure = drawn['shared_exposure']
        self.assertEqual(exposure['claim_count'], 1)
        self.assertEqual(exposure['observable']['group_outstanding_exposure'], 10000)
        self.assertEqual(exposure['observable']['group_repaid_exposure'], 0)
        self.assertEqual((exposure['refund_component'], exposure['mapping']['repair']), ('NOT_BOUND', 'NONE'))

        for row in history:
            settlement = row['settlement']
            self.assertEqual(settlement['claim']['confirmed_cash'], 10000, row['step_id'])
            for view in (settlement, settlement['claim']):
                self.assertIs(view['external_return_closed'], False, row['step_id'])
                self.assertIs(view['funds_executed'], False, row['step_id'])
            for key in ('credit', 'shared_exposure'):
                self.assertEqual(canonical(row[key]), canonical(drawn[key]), f'{key} at {row["step_id"]}')

    def test_full_status_as_cash_completion_fails(self):
        case = copy.deepcopy(load(PACK)['cases'][0])
        status = next(row for row in _checkpoints(case) if row['step_id'] == 'status_10000')
        self.assertEqual(status['effect']['fundsAmount'], 4000)
        status['effect'].update(state='DONE', appliedAmount=10000)
        with self.assertRaisesRegex(AssertionError, 'cash effect amounts at status_10000'):
            self._assert_checkpoint_semantics(case)


if __name__ == '__main__':
    unittest.main()
