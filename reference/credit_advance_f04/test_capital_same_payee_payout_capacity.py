"""Replay two synthetic payout requests against one frozen F04 claim."""

import copy
import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_payout_exposure import PACK as PARENT_PACK, ROOT, _credit_evidence
from test_capital_payout_exposure import _inputs as _parent_inputs


PACK = Path(__file__).with_name('fixtures') / 'capital_same_payee_payout_capacity_vectors_v1.json'
SOURCE_PINS = [{
    'path': PARENT_PACK.relative_to(ROOT).as_posix(),
    'sha256': '72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05',
}]
CASES = (('exact_remaining', 3700), ('one_over_remaining', 3701))


def _inputs():
    inputs = _parent_inputs()
    del inputs['observations']
    inputs['payout'] = {'effect_id': 'eff-1', 'payee': 'organizer-1', 'amount': 6000}
    return inputs


def _group(economics, arguments):
    return economics['orders'][arguments['order_id']]['groups'][arguments['group_id']]


def _replay(inputs, parent_checkpoints, case_id, amount):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    advance, payout = inputs['advance'], inputs['payout']
    advance_id, effect_id = advance['advance_id'], payout['effect_id']
    with support.make_session() as session:
        support.primary_order(session, order_id=order_id, group_id=group_id)
        support.capture_and_confirm(
            session, order_id, group_id, inputs['leg_id'], inputs['capture_id'], inputs['gross'])
        settled = support.settle(
            session, order_id, group_id, movement_id=inputs['settlement_movement_id'],
            key=inputs['settlement_key'])
        allocation, = [row for row in settled['allocations'] if row['payee'] == payout['payee']]
        committed = _group(session.view(order_id), inputs)['settlement']
        settlement_id, face = committed['settlement_id'], committed['claim']
        credit = CreditMachine(settlement_source=_CapturedSettlementReader({settlement_id: committed}))

        def snapshot():
            return {'economics': session.view(order_id), **_credit_evidence(credit, inputs, face['claim_id'])}

        def check_checkpoint(expected, receipt):
            observed = snapshot()
            group = _group(observed['economics'], inputs)
            same(expected, {
                'step_id': expected['step_id'], 'receipt': receipt, 'group_phase': group['phase'],
                'settlement': group['settlement'], 'effect': observed['economics']['effects'].get(effect_id),
                'credit': observed['credit'], 'shared_exposure': observed['shared_exposure'],
            })

        credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=face,
                     amount=advance['amount'], beneficiary_role=inputs['beneficiary_role'])
        credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        credit.bind_settlement(
            advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
        drawn, distributed, completed = parent_checkpoints
        check_checkpoint(drawn, credit.draw(
            advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id']))
        check_checkpoint(distributed, session.distribute_group(
            order_id, group_id, order=inputs['distribution_order'],
            idempotency_key=inputs['distribution_key']))
        check_checkpoint(completed, session.complete_group(order_id, group_id))

        first_args = {'order_id': order_id, 'group_id': group_id, **payout}
        first_prepare = {
            'request': {'operation': 'prepare_payout', 'arguments': first_args},
            'receipt': session.prepare_payout(**first_args),
        }
        same(allocation['id'], first_prepare['receipt']['allocationId'])
        same('PREPARED', session.view(order_id)['effects'][effect_id]['state'])
        send_args = {'effect_id': effect_id}
        first_send = {
            'request': {'operation': 'send_effect', 'arguments': send_args},
            'receipt': session.send_effect(**send_args),
        }
        before = snapshot()
        # The public economics view filters effects by binding. Inspect Core for orphans.
        core_effects_before = session._core.snapshot()['effects']
        second_args = {**first_args, 'effect_id': 'eff-2', 'amount': amount}
        try:
            result = {'ok': session.prepare_payout(**second_args)}
        except EconomicsLocalError as error:
            result = {'error': {'type': type(error).__name__, 'code': str(error)}}
            same(core_effects_before, session._core.snapshot()['effects'])
        after = snapshot()

    return {
        'case_id': case_id, 'first_prepare': first_prepare, 'first_send': first_send,
        'before': before, 'request': {'operation': 'prepare_payout', 'arguments': second_args},
        'expected_result': result, 'after': after,
    }


def _remaining_capacity(economics, arguments):
    group = _group(economics, arguments)
    payee = arguments['payee']
    obligation, = [row for row in group['settlement']['claim']['obligations'] if row['payee'] == payee]
    return obligation['distributed'] - group['payoutsPrepared'][payee]


class CapitalSamePayeePayoutCapacityTests(unittest.TestCase):
    def _assert_capacity_result(self, case, remaining):
        amount = case['request']['arguments']['amount']
        result = case['expected_result']
        if amount <= remaining:
            self.assertIn('ok', result, f'{amount} KRW must prepare within {remaining} KRW remaining')
        else:
            same({'error': {'type': 'EconomicsLocalError', 'code': 'PAYOUT_EXCEEDS_DISTRIBUTED'}}, result)

    def test_same_payee_payout_capacity(self):
        self.assertEqual(hashlib.sha256(PARENT_PACK.read_bytes()).hexdigest(), SOURCE_PINS[0]['sha256'])
        parent = load(PARENT_PACK)['cases'][0]['expected_result']['ok']['checkpoints'][:3]
        inputs = _inputs()
        cases = [_replay(inputs, parent, *case) for case in CASES]
        exact, over = cases
        for key in ('first_prepare', 'first_send', 'before'):
            same(exact[key], over[key])
        same({**exact['request']['arguments'], 'amount': 3701}, over['request']['arguments'])

        drawn, _, completed = parent
        for case in cases:
            with self.subTest(case=case['case_id']):
                before, after = case['before'], case['after']
                prepared = case['first_prepare']['receipt']
                sent = case['first_send']['receipt']
                first = before['economics']['effects']['eff-1']
                same(['eff-1', 'organizer-1', 6000],
                     [prepared[key] for key in ('effectId', 'payee', 'amount')])
                same(['PAYOUT', 'BANK_PAYOUT_FIXTURE', 'organizer-1', 'KRW', 6000,
                      prepared['allocationId'], prepared['idempotencyKey']],
                     [first[key] for key in ('kind', 'routeProfile', 'beneficiary', 'currency',
                                              'amount', 'allocation', 'idempotencyKey')])
                same(['eff-1', first['idempotencyKey'], first['requestHash'], 'FIRST_SEND_INTENT', True],
                     [sent[key] for key in ('effectId', 'idempotencyKey', 'requestHash',
                                            'dispatchDecision', 'requiresWorkerClaim')])
                same(['OUTCOME_UNKNOWN', 0, 0, 0, 0, []], [
                    first['state'], first['confirmedAmount'], first['fundsAmount'], first['appliedAmount'],
                    first['dispatch']['attempts'], first['dispatch']['permits'],
                ])
                same(first, after['economics']['effects']['eff-1'])
                same({'organizer-1': 6000}, _group(before['economics'], inputs)['payoutsPrepared'])
                remaining = _remaining_capacity(before['economics'], case['request']['arguments'])
                same(3700, remaining)
                self._assert_capacity_result(case, remaining)

                for checkpoint in (before, after):
                    group = _group(checkpoint['economics'], inputs)
                    same(completed['settlement'], group['settlement'])
                    same(drawn['credit'], checkpoint['credit'])
                    same(drawn['shared_exposure'], checkpoint['shared_exposure'])
                    view, = checkpoint['credit']['views']
                    same([True, 10000, 6000, 0, 4000],
                         [view[key] for key in ('snapshot_frozen', 'open_face', 'outstanding_exposure',
                                                'repaid_exposure', 'residual_unreserved')])
                    journal = checkpoint['credit']['journal']
                    same(['offer', 'approve', 'bind_settlement', 'draw'], [row['op'] for row in journal])
                    same(drawn['settlement']['claim'], journal[0]['body']['face'])

        receipt = exact['expected_result']['ok']
        economy = exact['after']['economics']
        same(['eff-1', 'eff-2'], sorted(economy['effects']))
        first, second = (economy['effects'][effect_id] for effect_id in ('eff-1', 'eff-2'))
        same(['eff-2', first['allocation'], 'organizer-1', 3700, second['idempotencyKey']],
             [receipt[key] for key in ('effectId', 'allocationId', 'payee', 'amount', 'idempotencyKey')])
        same(['PREPARED', first['allocation'], 'organizer-1', 3700],
             [second[key] for key in ('state', 'allocation', 'beneficiary', 'amount')])
        self.assertNotEqual(first['idempotencyKey'], second['idempotencyKey'])
        binding = {'orderId': 'order-1', 'groupId': 'group-1', 'kind': 'PAYOUT', 'payee': 'organizer-1'}
        same({'eff-1': binding}, exact['before']['economics']['effectBindings'])
        same({'eff-1': binding, 'eff-2': binding}, economy['effectBindings'])
        same({'organizer-1': 9700}, _group(economy, inputs)['payoutsPrepared'])
        same(over['before'], over['after'])

        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-same-payee-payout-capacity/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_SAME_PAYEE_PAYOUT_CAPACITY',
            'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': cases,
        }))

    def test_unknown_intent_does_not_free_capacity(self):
        parent = load(PARENT_PACK)['cases'][0]['expected_result']['ok']['checkpoints'][:3]
        case = _replay(_inputs(), parent, *CASES[1])
        arguments = case['request']['arguments']
        economics = case['before']['economics']
        same(3700, _remaining_capacity(economics, arguments))
        self._assert_capacity_result(case, 3700)

        detached = copy.deepcopy(economics)
        first = detached['effects']['eff-1']
        same('OUTCOME_UNKNOWN', first['state'])
        _group(detached, arguments)['payoutsPrepared'][arguments['payee']] -= first['amount']
        false_remaining = _remaining_capacity(detached, arguments)
        same(9700, false_remaining)
        self.assertLessEqual(arguments['amount'], false_remaining)
        with self.assertRaisesRegex(AssertionError, '3701 KRW must prepare within 9700 KRW remaining'):
            self._assert_capacity_result(case, false_remaining)


if __name__ == '__main__':
    unittest.main()
