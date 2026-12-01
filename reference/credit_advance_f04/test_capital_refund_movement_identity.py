"""Compare two equal refund reports in independent synthetic sessions."""

import copy
import hashlib
import unittest

from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load
from test_capital_refund_effect_checkpoints import (
    FIXTURES,
    ROOT,
    _checkpoints,
    _effect_amounts,
    _inputs,
    _refund_amounts,
    _replay,
)
from test_capital_split_refund_movements import PACK as PREDECESSOR, SOURCE_PINS as PREDECESSOR_SOURCE_PINS


PACK = ROOT / FIXTURES / 'capital_refund_movement_identity_vectors_v1.json'
SOURCE_PINS = [
    *PREDECESSOR_SOURCE_PINS,
    {'path': PREDECESSOR.relative_to(ROOT).as_posix(),
     'sha256': '5fcc038e3723778d1f043474d695c405a918a331c419790d7027df66cfd540bd'},
]
COMMON_ORDER = ['accept', 'status_10000', 'funds_first']
CASES = (
    ('reused_movement', 'funds_reused'),
    ('distinct_movement', 'funds_distinct'),
)


def _identity_inputs():
    inputs = _inputs()
    inputs['observations'] = {
        'status_10000': {'phase': 'STATUS', 'status': 'SUCCESS', 'amount': 10000,
                         'source_id': 'synthetic-refund-status-f-2'},
        'funds_first': {'phase': 'FUNDS', 'amount': 5000,
                        'source_id': 'synthetic-refund-funds-f-1',
                        'movement_id': 'synthetic-return-movement-f-1'},
        'funds_reused': {'phase': 'FUNDS', 'amount': 5000,
                         'source_id': 'synthetic-refund-funds-f-2',
                         'movement_id': 'synthetic-return-movement-f-1'},
        'funds_distinct': {'phase': 'FUNDS', 'amount': 5000,
                           'source_id': 'synthetic-refund-funds-f-2',
                           'movement_id': 'synthetic-return-movement-f-2'},
    }
    return inputs


class CapitalRefundMovementIdentityTests(unittest.TestCase):
    def test_refund_movement_identity(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        inputs = _identity_inputs()
        observations = inputs['observations']
        first, reused, distinct = (observations[step] for step in ('funds_first', 'funds_reused', 'funds_distinct'))
        self.assertNotIn(reused['source_id'], {observations['status_10000']['source_id'], first['source_id']})
        self.assertEqual(reused, dict(first, source_id=reused['source_id']))
        self.assertNotEqual(reused['movement_id'], distinct['movement_id'])
        self.assertEqual(distinct, dict(reused, movement_id=distinct['movement_id']))

        cases = [_replay(inputs, case_id, [*COMMON_ORDER, final_step]) for case_id, final_step in CASES]
        for case in cases:
            with self.subTest(case=case['case_id']):
                self._assert_checkpoint_semantics(case)

        reused_history, distinct_history = map(_checkpoints, cases)
        self.assertEqual(canonical(reused_history[:5]), canonical(distinct_history[:5]))
        predecessor = load(PREDECESSOR)['cases'][0]
        self.assertEqual(predecessor['case_id'], 'acceptance_first_split')
        self.assertEqual(canonical(reused_history[:3]), canonical(_checkpoints(predecessor)[:3]))
        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-refund-movement-identity/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_MOVEMENT_IDENTITY',
            'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': cases,
        }))

    def _assert_checkpoint_semantics(self, case):
        final_step = dict(CASES)[case['case_id']]
        self.assertEqual(case['observation_order'], [*COMMON_ORDER, final_step])
        history = _checkpoints(case)
        self.assertEqual([row['step_id'] for row in history], ['drawn', 'refund_intent', *COMMON_ORDER, final_step])
        drawn, intent, accepted, status, first, final = history
        self.assertEqual(accepted['receipt']['applied'], 'observe_mock_cancel_acceptance')
        self.assertEqual(accepted['receipt']['settlement'], accepted['settlement'])

        partial = ('OUTCOME_UNKNOWN', 10000, 5000, 5000)
        self._assert_effect(status, ('OUTCOME_UNKNOWN', 10000, 0, 0))
        self._assert_effect(first, partial)
        if final_step == 'funds_reused':
            self.assertEqual(canonical(final['receipt']), canonical({'duplicate': True}))
            self._assert_effect(final, partial)
        else:
            self.assertEqual(canonical(final['receipt']), canonical({
                'state': 'DONE', 'confirmed': True, 'fundsObserved': True, 'review': False,
            }))
            self._assert_effect(final, ('DONE', 10000, 10000, 10000))

        for row in (status, first, final):
            effect = row['effect']
            self.assertEqual((effect['routeProfile'], effect['currency'], effect['amount']),
                             ('CASH_REFUND_FIXTURE', 'KRW', 10000))
            self.assertEqual(effect['request']['effectId'], 'effect-refund-f')
            self.assertEqual(effect['requestHash'], intent['effect']['requestHash'])
            self.assertEqual(effect['providerOperationId'], 'synthetic-provider-refund-f')

        for row in history[2:]:
            self.assertEqual(_refund_amounts(row), (10000, 10000, 0, 10000), row['step_id'])
            self.assertEqual(canonical(row['settlement']), canonical(accepted['settlement']), row['step_id'])
            self.assertIs(row['settlement']['external_return_closed'], False, row['step_id'])
            self.assertIs(row['settlement']['claim']['external_return_closed'], False, row['step_id'])

        claim = drawn['credit']['claim']
        views = drawn['credit']['views']
        self.assertEqual([(v['advance_id'], v['outstanding_exposure'], v['repaid_exposure']) for v in views],
                         [('advance-f-1', 6000, 0), ('advance-f-2', 4000, 0)])
        self.assertEqual([v['claim_id'] for v in views], [claim['claim_id']] * 2)
        for view in (claim, *views):
            self.assertIs(view['snapshot_frozen'], True)
        exposure = drawn['shared_exposure']
        self.assertEqual(exposure['claim_count'], 1)
        self.assertEqual(exposure['observable']['group_outstanding_exposure'], 10000)
        self.assertEqual(exposure['observable']['group_repaid_exposure'], 0)
        for row in history:
            for key in ('credit', 'shared_exposure'):
                self.assertEqual(canonical(row[key]), canonical(drawn[key]), f'{key} at {row["step_id"]}')

    def _assert_effect(self, row, expected):
        self.assertEqual((row['effect']['state'], *_effect_amounts(row)), expected,
                         f'cash effect amounts at {row["step_id"]}')

    def test_counting_duplicate_twice_fails(self):
        case = copy.deepcopy(load(PACK)['cases'][0])
        final = _checkpoints(case)[-1]
        self.assertEqual(final['step_id'], 'funds_reused')
        final['effect'].update(state='DONE', fundsAmount=10000, appliedAmount=10000)
        with self.assertRaisesRegex(AssertionError, 'cash effect amounts at funds_reused'):
            self._assert_checkpoint_semantics(case)


if __name__ == '__main__':
    unittest.main()
