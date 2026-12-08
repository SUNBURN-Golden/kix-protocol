"""Compare full cash refund refusal under reserved versus paid organizer cash."""

import copy
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import same
from test_capital_payout_exposure import _credit_evidence
from test_capital_refund_reserved_cash import (
    EFFECT_AMOUNTS,
    GROUP_FIELDS,
    REFUND_AMOUNTS,
    _core_snapshot,
    _load_pinned,
)


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = 'reference/credit_advance_f04/fixtures/'
PACK = ROOT / FIXTURES / 'capital_refund_after_paid_payout_vectors_v1.json'
RESERVED_CASH = FIXTURES + 'capital_refund_reserved_cash_vectors_v1.json'
PAYOUT_EXPOSURE = FIXTURES + 'capital_payout_exposure_vectors_v1.json'
RESERVED_CASH_PIN = {
    'path': RESERVED_CASH,
    'sha256': 'ae7c2bad6d8c899b371a1c8055b4e846ab3c56d9177c47ba788f01083200334d',
}
PAYOUT_EXPOSURE_PIN = {
    'path': PAYOUT_EXPOSURE,
    'sha256': '72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05',
}
SOURCE_PINS = [RESERVED_CASH_PIN, PAYOUT_EXPOSURE_PIN]
CHECKPOINT_REFS = {
    'prepared_control': RESERVED_CASH + '#/cases/1',
    'drawn': PAYOUT_EXPOSURE + '#/cases/0/expected_result/ok/checkpoints/0',
    'payout_done': PAYOUT_EXPOSURE + '#/cases/0/expected_result/ok/checkpoints/6',
}
CASH_FIELDS = ('pool_cash', 'reserved_cash', 'available_cash')
PAYOUT_OBSERVATION_ORDER = ['STATUS', 'FUNDS']
EXPECTED_REFUSAL = {
    'error': {'type': 'EconomicsLocalError', 'code': 'REFUND_INSUFFICIENT_CONFIRMED_FUNDS'},
}
SHARED_INPUT_KEYS = (
    'order_id', 'group_id', 'leg_id', 'capture_id', 'gross', 'currency',
    'settlement_movement_id', 'settlement_key', 'advance',
    'exposure_group_id', 'limit', 'distribution_order', 'distribution_key',
)


def _pinned_inputs():
    reserved = _load_pinned(RESERVED_CASH_PIN)
    exposure = _load_pinned(PAYOUT_EXPOSURE_PIN)
    prepared_control = reserved['cases'][1]
    same('payout_prepared', prepared_control['case_id'])
    status_first = exposure['cases'][0]
    same(('status_first', PAYOUT_OBSERVATION_ORDER),
         (status_first['case_id'], status_first['observation_order']))
    checkpoints = status_first['expected_result']['ok']['checkpoints']
    same(['drawn', 'distributed', 'completed', 'prepared', 'sent', 'STATUS', 'FUNDS'],
         [row['step_id'] for row in checkpoints])
    drawn = checkpoints[0]
    same({key: reserved['inputs'][key] for key in SHARED_INPUT_KEYS},
         {key: exposure['inputs'][key] for key in SHARED_INPUT_KEYS})
    same(reserved['inputs']['payout'],
         {key: exposure['inputs']['payout'][key] for key in ('effect_id', 'payee', 'amount')})
    inputs = {
        **{key: reserved['inputs'][key] for key in SHARED_INPUT_KEYS},
        'payout': exposure['inputs']['payout'],
        'payout_observations': exposure['inputs']['observations'],
        'payout_observation_order': list(PAYOUT_OBSERVATION_ORDER),
        'refund': reserved['inputs']['refund'],
    }
    return inputs, prepared_control, drawn, checkpoints


def _replay(inputs, drawn, checkpoints, case_id, *, pay_out):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, quotes, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    payout = inputs['payout']
    refund = inputs['refund']
    effect_id = payout['effect_id']
    with support.make_session() as session:
        support.primary_order(session, order_id=order_id, group_id=group_id)
        support.capture_and_confirm(
            session, order_id, group_id, inputs['leg_id'], inputs['capture_id'], inputs['gross'])
        support.settle(
            session, order_id, group_id,
            movement_id=inputs['settlement_movement_id'], key=inputs['settlement_key'])
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        committed = group['settlement']
        same((drawn['settlement'], drawn['group_phase']), (committed, group['phase']))
        reader = _CapturedSettlementReader({committed['settlement_id']: committed})
        credit = CreditMachine.restore(drawn['credit']['journal'], settlement_source=reader)
        claim_id = committed['claim']['claim_id']
        restored = _credit_evidence(credit, inputs, claim_id)
        same({key: drawn[key] for key in restored}, restored)

        distributed = session.distribute_group(
            order_id, group_id, order=inputs['distribution_order'],
            idempotency_key=inputs['distribution_key'])
        same(checkpoints[1]['receipt'], distributed)
        same(checkpoints[2]['receipt'], session.complete_group(order_id, group_id))
        payout_receipt = session.prepare_payout(
            order_id, group_id, effect_id=effect_id, payee=payout['payee'], amount=payout['amount'])
        same(checkpoints[3]['receipt'], payout_receipt)

        payout_steps = ['prepared']
        payout_send_receipt = None
        payout_observations = []
        if pay_out:
            payout_send_receipt = session.send_effect(effect_id)
            same(checkpoints[4]['receipt'], payout_send_receipt)
            payout_steps.append('sent')
            for index, phase in enumerate(inputs['payout_observation_order'], start=5):
                report = inputs['payout_observations'][phase]
                receipt = session.observe_effect(
                    effect_id, phase=phase, amount=payout['amount'],
                    provider_operation_id=payout['provider_operation_id'], **report)
                view = session.view(order_id)
                group = view['orders'][order_id]['groups'][group_id]
                effect = view['effects'][effect_id]
                same((checkpoints[index]['receipt'], checkpoints[index]['effect']), (receipt, effect))
                payout_steps.append(phase)
                entry = {
                    'phase': phase, 'source_id': report['source_id'],
                    'receipt': receipt, 'cash': _core_snapshot(session, group)['cash'],
                    'effect': effect,
                }
                if 'movement_id' in report:
                    entry['movement_id'] = report['movement_id']
                payout_observations.append(entry)

        view = session.view(order_id)
        group = view['orders'][order_id]['groups'][group_id]
        before = {
            'settlement': group['settlement'],
            'payout_effect': view['effects'].get(effect_id),
            **_core_snapshot(session, group),
        }
        proposal = quotes.propose_line_refund(
            support.make_assets(), group['quote'], group['plan'], refund['line_ids'],
            group['plan']['planHash'])
        request = {
            'order_id': order_id, 'group_id': group_id,
            'authorization': support.authorization(proposal), **refund,
        }
        try:
            result = {'ok': session.refund_lines(**request)}
        except EconomicsLocalError as error:
            result = {'error': {'type': type(error).__name__, 'code': str(error)}}

        view = session.view(order_id)
        group = view['orders'][order_id]['groups'][group_id]
        same((False, False), (view['fundsExecuted'], group['settlement']['funds_executed']))
        after = {
            'settlement': group['settlement'],
            'refund_effect': view['effects'].get(refund['effect_id']),
            'payout_effect': view['effects'].get(effect_id),
            'effectBindings': view['effectBindings'],
            'group': {key: group[key] for key in GROUP_FIELDS},
            **_core_snapshot(session, group),
            **_credit_evidence(credit, inputs, claim_id),
        }
    return {
        'case_id': case_id,
        'payout_steps': payout_steps,
        'request': request,
        'payout_receipt': payout_receipt,
        'payout_send_receipt': payout_send_receipt,
        'payout_observations': payout_observations,
        'before': before,
        'expected_result': result,
        'after': after,
        'handoff': {
            'refund_calls': 1, 'retries': 0,
            'manual_reconciliation_required': 'error' in result,
        },
    }


def _paired_replay():
    inputs, prepared_control, drawn, checkpoints = _pinned_inputs()
    return {
        'fixture_version': 'capital-refund-after-paid-payout/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_AFTER_PAID_PAYOUT',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'checkpoint_refs': CHECKPOINT_REFS,
        'inputs': inputs,
        'cases': [
            _replay(inputs, drawn, checkpoints, 'payout_prepared', pay_out=False),
            _replay(inputs, drawn, checkpoints, 'payout_done', pay_out=True),
        ],
    }, prepared_control, drawn, checkpoints


class CapitalRefundAfterPaidPayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.replay, cls.prepared_control, cls.drawn, cls.checkpoints = _paired_replay()

    def _assert_shared_refusal(self, case):
        before, after = case['before'], case['after']
        same(EXPECTED_REFUSAL, case['expected_result'])
        same(before['cash'], after['cash'])
        self.assertEqual(before['cash']['available_cash'], 300)
        same((0, 0, 0, 0), tuple(before['settlement']['claim'][key] for key in REFUND_AMOUNTS))
        claim = after['settlement']['claim']
        same((10000, 10000, 0, 0), tuple(claim[key] for key in REFUND_AMOUNTS))
        same(('KRW', 10000, 'FIXTURE_FULL_GROSS_RECLASS', False),
             tuple(claim[key] for key in ('currency', 'confirmed_cash',
                                          'refund_bearer_policy', 'external_return_closed')))
        same({'organizer-1': 9700, 'platform': 300},
             {row['payee']: row['recovery_due'] for row in claim['obligations']})
        self.assertIsNone(after['refund_effect'])
        same((['eff-1'], ['eff-1']), (before['core_effect_ids'], after['core_effect_ids']))
        same(('COMPLETED', 'COMPLETED'), (before['core_event_status'], after['core_event_status']))
        same({'eff-1': {'orderId': 'order-1', 'groupId': 'group-1',
                        'kind': 'PAYOUT', 'payee': 'organizer-1'}}, after['effectBindings'])
        same({'phase': 'COMPLETED', 'refundedLines': [], 'refundReserved': {},
              'payoutsPrepared': {'organizer-1': 9700}}, after['group'])
        same(before['payout_effect'], after['payout_effect'])
        for key in ('credit', 'shared_exposure'):
            self.assertEqual(canonical(after[key]), canonical(self.drawn[key]), key)
        same(['offer', 'approve', 'bind_settlement', 'draw'],
             [row['op'] for row in after['credit']['journal']])
        exposure = after['shared_exposure']['observable']
        same((6000, 0, 4000), tuple(exposure[key] for key in (
            'group_outstanding_exposure', 'group_repaid_exposure', 'group_residual_unreserved')))
        self.assertIs(after['credit']['claim']['snapshot_frozen'], True)
        same({'refund_calls': 1, 'retries': 0, 'manual_reconciliation_required': True},
             case['handoff'])

    def _assert_prepared_control(self, case):
        self._assert_shared_refusal(case)
        before, after = case['before'], case['after']
        self.assertEqual(case['payout_steps'], ['prepared'], 'prepared control payout steps mismatch')
        self.assertIsNone(case['payout_send_receipt'], 'prepared control must stay unsent')
        self.assertEqual(case['payout_observations'], [], 'prepared control must have no payout observations')
        self.assertEqual(tuple(before['cash'][key] for key in CASH_FIELDS), (10000, 9700, 300),
                         'prepared control cash breakdown mismatch')
        self.assertEqual(tuple(after['cash'][key] for key in CASH_FIELDS), (10000, 9700, 300),
                         'prepared control post-refund cash breakdown mismatch')
        effect = after['payout_effect']
        self.assertEqual(
            tuple(effect[key] for key in ('kind', 'state', 'beneficiary', 'amount', 'allocation',
                                          'sent', 'providerOperationId', *EFFECT_AMOUNTS)),
            ('PAYOUT', 'PREPARED', 'organizer-1', 9700, case['payout_receipt']['allocationId'],
             False, None, 0, 0, 0),
            'prepared control payout effect mismatch',
        )
        same(self.prepared_control, {key: case[key] for key in self.prepared_control})

    def _assert_paid_payout(self, case):
        self._assert_shared_refusal(case)
        before, after = case['before'], case['after']
        self.assertEqual(case['payout_steps'], ['prepared', 'sent', 'STATUS', 'FUNDS'],
                         'paid payout steps mismatch')
        self.assertEqual(case['payout_send_receipt'], self.checkpoints[4]['receipt'],
                         'paid payout send receipt mismatch')
        self.assertEqual(len(case['payout_observations']), 2, 'paid payout observations count mismatch')
        status_obs, funds_obs = case['payout_observations']
        self.assertEqual((status_obs['phase'], status_obs['source_id']), ('STATUS', 'st-1'))
        self.assertEqual(tuple(status_obs['cash'][key] for key in CASH_FIELDS), (10000, 9700, 300))
        self.assertEqual(
            (status_obs['effect']['state'],
             *(status_obs['effect'][key] for key in EFFECT_AMOUNTS)),
            ('OUTCOME_UNKNOWN', 9700, 0, 0),
        )
        self.assertEqual((funds_obs['phase'], funds_obs['source_id'], funds_obs['movement_id']),
                         ('FUNDS', 'fn-1', 'mv-out-1'))
        self.assertEqual(tuple(funds_obs['cash'][key] for key in CASH_FIELDS), (300, 0, 300))
        self.assertEqual(
            (funds_obs['effect']['state'],
             *(funds_obs['effect'][key] for key in EFFECT_AMOUNTS)),
            ('DONE', 9700, 9700, 9700),
        )
        self.assertEqual(tuple(before['cash'][key] for key in CASH_FIELDS), (300, 0, 300),
                         'paid payout cash breakdown mismatch')
        self.assertEqual(tuple(after['cash'][key] for key in CASH_FIELDS), (300, 0, 300),
                         'paid payout post-refund cash breakdown mismatch')
        effect = after['payout_effect']
        self.assertEqual(
            tuple(effect[key] for key in ('kind', 'state', 'beneficiary', 'amount', 'allocation',
                                          'sent', 'providerOperationId', *EFFECT_AMOUNTS)),
            ('PAYOUT', 'DONE', 'organizer-1', 9700, case['payout_receipt']['allocationId'],
             True, 'provider-eff-1', 9700, 9700, 9700),
            'paid payout effect mismatch',
        )
        same(self.checkpoints[6]['effect'], effect)

    def test_paired_replay(self):
        control, paid = self.replay['cases']
        same(('payout_prepared', 'payout_done'), (control['case_id'], paid['case_id']))
        same(control['request'], paid['request'])
        same(control['payout_receipt'], paid['payout_receipt'])
        same(control['before']['settlement'], paid['before']['settlement'])
        same(control['after']['settlement'], paid['after']['settlement'])
        same(control['expected_result'], paid['expected_result'])
        self._assert_prepared_control(control)
        self._assert_paid_payout(paid)
        self.assertEqual(PACK.read_bytes(), canonical(self.replay))

    def test_swapped_payout_histories_fail(self):
        # 1. Swap the entire payout history and resulting cash/effect state between the two cases.
        control, paid = copy.deepcopy(self.replay['cases'])
        self.assertEqual(control['before']['cash']['available_cash'], 300)
        self.assertEqual(paid['before']['cash']['available_cash'], 300)
        same(EXPECTED_REFUSAL, control['expected_result'])
        same(EXPECTED_REFUSAL, paid['expected_result'])

        for field in ('payout_steps', 'payout_send_receipt', 'payout_observations', 'before'):
            control[field], paid[field] = paid[field], control[field]
        for field in ('cash', 'payout_effect'):
            control['after'][field], paid['after'][field] = paid['after'][field], control['after'][field]

        # Both swapped cases still satisfy the shared refusal, available-cash, F03, and F04 invariants.
        self._assert_shared_refusal(control)
        self._assert_shared_refusal(paid)

        with self.assertRaisesRegex(AssertionError, 'prepared control'):
            self._assert_prepared_control(control)
        with self.assertRaisesRegex(AssertionError, 'paid payout'):
            self._assert_paid_payout(paid)

        # 2. Swapping only cash breakdowns (both available_cash == 300) must also fail.
        control_cash, paid_cash = copy.deepcopy(self.replay['cases'])
        control_cash['before']['cash'], paid_cash['before']['cash'] = (
            paid_cash['before']['cash'], control_cash['before']['cash'])
        control_cash['after']['cash'], paid_cash['after']['cash'] = (
            paid_cash['after']['cash'], control_cash['after']['cash'])
        self._assert_shared_refusal(control_cash)
        self._assert_shared_refusal(paid_cash)
        with self.assertRaisesRegex(AssertionError, 'prepared control cash breakdown mismatch'):
            self._assert_prepared_control(control_cash)
        with self.assertRaisesRegex(AssertionError, 'paid payout cash breakdown mismatch'):
            self._assert_paid_payout(paid_cash)

        # 3. Swapping only payout effects (PREPARED vs DONE) must also fail.
        control_eff, paid_eff = copy.deepcopy(self.replay['cases'])
        control_eff['before']['payout_effect'], paid_eff['before']['payout_effect'] = (
            paid_eff['before']['payout_effect'], control_eff['before']['payout_effect'])
        control_eff['after']['payout_effect'], paid_eff['after']['payout_effect'] = (
            paid_eff['after']['payout_effect'], control_eff['after']['payout_effect'])
        self._assert_shared_refusal(control_eff)
        self._assert_shared_refusal(paid_eff)
        with self.assertRaisesRegex(AssertionError, 'prepared control payout effect mismatch'):
            self._assert_prepared_control(control_eff)
        with self.assertRaisesRegex(AssertionError, 'paid payout effect mismatch'):
            self._assert_paid_payout(paid_eff)


if __name__ == '__main__':
    unittest.main()
