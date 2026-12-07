"""Replay a second synthetic refund movement at and above the remainder."""

import copy
import hashlib
import unittest

from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load
from test_capital_refund_effect_checkpoints import ROOT, _checkpoints, _effect_amounts, _refund_amounts, _replay
from test_capital_refund_movement_identity import COMMON_ORDER, PACK as PREDECESSOR, _identity_inputs


PACK = PREDECESSOR.with_name('capital_refund_movement_overage_vectors_v1.json')
PREDECESSOR_PIN = {
    'path': PREDECESSOR.relative_to(ROOT).as_posix(),
    'sha256': '41eb8250950bd3dd93f198db6ca60653feff6da46777c5358a46c02fcb188144',
}
REFUSAL = 'SECOND_FUNDS_MOVEMENT_REQUIRES_REVIEW'
CASES = (
    ('exact_remainder', 'funds_distinct', None),
    ('one_krw_over', 'funds_over', REFUSAL),
)


class CapitalRefundMovementOverageTests(unittest.TestCase):
    def test_refund_movement_overage(self):
        self.assertEqual(hashlib.sha256(PREDECESSOR.read_bytes()).hexdigest(), PREDECESSOR_PIN['sha256'])
        predecessor = load(PREDECESSOR)
        source_pins = [*predecessor['source_pins'], PREDECESSOR_PIN]
        for pin in source_pins[:-1]:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        inputs = _identity_inputs()
        self.assertEqual(canonical(inputs), canonical(predecessor['inputs']))
        observations = inputs['observations']
        del observations['funds_reused']
        distinct = observations['funds_distinct']
        observations['funds_over'] = dict(distinct, amount=5001)
        self.assertEqual(distinct, {
            'phase': 'FUNDS', 'source_id': 'synthetic-refund-funds-f-2',
            'movement_id': 'synthetic-return-movement-f-2', 'amount': 5000,
        })
        self.assertNotIn(distinct['source_id'], {
            inputs['acceptance']['source_id'], observations['status_10000']['source_id'],
            observations['funds_first']['source_id'],
        })
        self.assertNotEqual(distinct['movement_id'], observations['funds_first']['movement_id'])

        parent_case = next(case for case in predecessor['cases'] if case['case_id'] == 'distinct_movement')
        parent_history = _checkpoints(parent_case)
        cases = []
        for case_id, final_step, refusal in CASES:
            with self.subTest(case=case_id):
                case = _replay(inputs, case_id, [*COMMON_ORDER, final_step], expected_final_refusal=refusal)
                self._assert_checkpoint_semantics(case, final_step)
                history = _checkpoints(case)
                self.assertEqual(canonical(history[:5]), canonical(parent_history[:5]))
                if final_step == 'funds_distinct':
                    self.assertEqual(canonical(history[-1]), canonical(parent_history[-1]))
                cases.append(case)

        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-refund-movement-overage/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_MOVEMENT_OVERAGE',
            'synthetic_only': True, 'source_pins': source_pins, 'inputs': inputs, 'cases': cases,
        }))

    def _assert_checkpoint_semantics(self, case, final_step):
        order = [*COMMON_ORDER, final_step]
        self.assertEqual(case['observation_order'], order)
        history = _checkpoints(case)
        self.assertEqual([row['step_id'] for row in history], ['drawn', 'refund_intent', *order])
        drawn, intent, accepted, status, first, final = history
        partial = ('OUTCOME_UNKNOWN', 10000, 5000, 5000)
        self._assert_effect(status, ('OUTCOME_UNKNOWN', 10000, 0, 0))
        self._assert_effect(first, partial)
        if final_step == 'funds_over':
            self.assertEqual(final['error'], {'code': REFUSAL})
            self.assertNotIn('receipt', final)
            self._assert_effect(final, partial)
            self.assertEqual(canonical(final['effect']), canonical(first['effect']))
        else:
            self.assertEqual(final['receipt'], {
                'state': 'DONE', 'confirmed': True, 'fundsObserved': True, 'review': False,
            })
            self.assertNotIn('error', final)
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

        claim, views = drawn['credit']['claim'], drawn['credit']['views']
        self.assertEqual([(v['advance_id'], v['outstanding_exposure'], v['repaid_exposure']) for v in views],
                         [('advance-f-1', 6000, 0), ('advance-f-2', 4000, 0)])
        self.assertEqual([v['claim_id'] for v in views], [claim['claim_id']] * 2)
        for view in (claim, *views):
            self.assertIs(view['snapshot_frozen'], True)
        exposure = drawn['shared_exposure']
        self.assertEqual(exposure['claim_count'], 1)
        self.assertEqual([member['claim_id'] for member in exposure['claims']], [claim['claim_id']])
        self.assertEqual(exposure['observable']['group_open_face'], 10000)
        self.assertEqual(exposure['observable']['group_outstanding_exposure'], 10000)
        self.assertEqual(exposure['observable']['group_repaid_exposure'], 0)
        self.assertEqual(exposure['refund_component'], 'NOT_BOUND')
        self.assertEqual(exposure['mapping']['repair'], 'NONE')
        for row in history:
            for key in ('credit', 'shared_exposure'):
                self.assertEqual(canonical(row[key]), canonical(drawn[key]), f'{key} at {row["step_id"]}')

    def _assert_effect(self, row, expected):
        self.assertEqual((row['effect']['state'], *_effect_amounts(row)), expected,
                         f'cash effect amounts at {row["step_id"]}')

    def test_booking_refused_movement_fails(self):
        pack = load(PACK)
        case = copy.deepcopy(next(case for case in pack['cases'] if case['case_id'] == 'one_krw_over'))
        first, final = _checkpoints(case)[-2:]
        amount = pack['inputs']['observations']['funds_over']['amount']
        for key in ('fundsAmount', 'appliedAmount'):
            final['effect'][key] = first['effect'][key] + amount
        with self.assertRaisesRegex(AssertionError, 'cash effect amounts at funds_over'):
            self._assert_checkpoint_semantics(case, 'funds_over')


if __name__ == '__main__':
    unittest.main()
