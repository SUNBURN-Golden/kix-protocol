"""Observe a full cash refund with and without an existing payout reservation."""

import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_payout_distribution_gate import (
    CHECKPOINT_REF as DRAW_CHECKPOINT_REF,
    SOURCE_PINS as DRAW_SOURCE_PINS,
    _pinned_draw,
)
from test_capital_payout_exposure import _credit_evidence


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = 'reference/credit_advance_f04/fixtures/'
PACK = ROOT / FIXTURES / 'capital_refund_reserved_cash_vectors_v1.json'
DISTRIBUTION = FIXTURES + 'capital_payout_distribution_gate_vectors_v1.json'
REFUND = FIXTURES + 'capital_refund_effect_checkpoints_vectors_v1.json'
DISTRIBUTION_PIN = {'path': DISTRIBUTION,
                    'sha256': '5ba6f454aaf7113d319d4ced0d97a769e57effc6c9d0f3424d262b367135943e'}
REFUND_PIN = {'path': REFUND,
              'sha256': '35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2'}
SOURCE_PINS = [DISTRIBUTION_PIN, *DRAW_SOURCE_PINS, REFUND_PIN]
CHECKPOINT_REFS = {
    'distributed_completion': DISTRIBUTION + '#/cases/1',
    'drawn': DRAW_CHECKPOINT_REF,
    'refund_intent': REFUND + '#/cases/0/expected_result/ok/checkpoints/1',
}
REFUND_INPUT = {
    'line_ids': ['line-1'], 'refund_id': 'r', 'refund_policy_ref': 'refund-1',
    'reason': 'full', 'idempotency_key': 'ref', 'effect_id': 'eff-refund',
    'route_profile': 'CASH_REFUND_FIXTURE',
}
GROUP_FIELDS = ('phase', 'refundedLines', 'refundReserved', 'payoutsPrepared')
EFFECT_AMOUNTS = ('confirmedAmount', 'fundsAmount', 'appliedAmount')
REFUND_AMOUNTS = ('refund_face', 'refund_outstanding', 'refund_accepted', 'pg_adjustment_outstanding')


def _load_pinned(pin):
    path = ROOT / pin['path']
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin['sha256']:
        raise AssertionError('reserved cash source digest drift: ' + pin['path'])
    return load(path)


def _core_snapshot(session, group):
    from finance import cash_reservation

    snapshot = session._core.snapshot()
    pool = snapshot['trades'][group['tradeId']]['pool']
    pool_cash = snapshot['balances'].get('funds:' + pool, 0)
    reserved = sum(cash_reservation(effect) for effect in snapshot['effects'].values()
                   if effect['pool'] == pool)
    return {
        'cash': {'pool': pool, 'pool_cash': pool_cash, 'reserved_cash': reserved,
                 'available_cash': pool_cash - reserved},
        'core_effect_ids': sorted(snapshot['effects']),
        'core_event_status': snapshot['events'][group['eventId']]['status'],
    }


def _replay(inputs, drawn, distributed, case_id, *, prepare_payout):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, quotes, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    payout = inputs['payout']
    refund = inputs['refund']
    with support.make_session() as session:
        support.primary_order(session, order_id=order_id, group_id=group_id)
        support.capture_and_confirm(
            session, order_id, group_id, inputs['leg_id'], inputs['capture_id'], inputs['gross'])
        settled = support.settle(session, order_id, group_id,
                                 movement_id=inputs['settlement_movement_id'],
                                 key=inputs['settlement_key'])
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        committed = group['settlement']
        same(distributed['settlement_receipt'], settled)
        same((drawn['settlement'], drawn['group_phase']), (committed, group['phase']))
        reader = _CapturedSettlementReader({committed['settlement_id']: committed})
        credit = CreditMachine.restore(drawn['credit']['journal'], settlement_source=reader)
        claim_id = committed['claim']['claim_id']
        restored = _credit_evidence(credit, inputs, claim_id)
        same({key: drawn[key] for key in restored}, restored)

        distribution_receipt = session.distribute_group(
            order_id, group_id, order=inputs['distribution_order'],
            idempotency_key=inputs['distribution_key'])
        same(distributed['distribution_receipt'], distribution_receipt)
        same(distributed['completion_receipt'], session.complete_group(order_id, group_id))
        payout_receipt = None
        if prepare_payout:
            payout_receipt = session.prepare_payout(order_id, group_id, **payout)
            same(distributed['expected_result']['ok'], payout_receipt)

        view = session.view(order_id)
        group = view['orders'][order_id]['groups'][group_id]
        same(distributed['after']['settlement'], group['settlement'])
        before = {
            'settlement': group['settlement'],
            'payout_effect': view['effects'].get(payout['effect_id']),
            **_core_snapshot(session, group),
        }
        proposal = quotes.propose_line_refund(
            support.make_assets(), group['quote'], group['plan'], refund['line_ids'],
            group['plan']['planHash'])
        request = {'order_id': order_id, 'group_id': group_id,
                   'authorization': support.authorization(proposal), **refund}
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
            'payout_effect': view['effects'].get(payout['effect_id']),
            'effectBindings': view['effectBindings'],
            'group': {key: group[key] for key in GROUP_FIELDS},
            **_core_snapshot(session, group),
            **_credit_evidence(credit, inputs, claim_id),
        }
    return {
        'case_id': case_id, 'request': request, 'payout_receipt': payout_receipt,
        'before': before, 'expected_result': result, 'after': after,
        'handoff': {'refund_calls': 1, 'retries': 0,
                    'manual_reconciliation_required': 'error' in result},
    }


def _paired_replay():
    payout_gate = _load_pinned(DISTRIBUTION_PIN)
    distributed = payout_gate['cases'][1]
    same('distributed_completion', distributed['case_id'])
    inputs, drawn = _pinned_draw()
    same(CHECKPOINT_REFS['drawn'], payout_gate['checkpoint_ref'])
    same(inputs, payout_gate['inputs'])
    refund_intent = _load_pinned(REFUND_PIN)['cases'][0]['expected_result']['ok']['checkpoints'][1]
    same('refund_intent', refund_intent['step_id'])
    inputs['refund'] = REFUND_INPUT
    return {
        'fixture_version': 'capital-refund-reserved-cash/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_RESERVED_CASH',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'checkpoint_refs': CHECKPOINT_REFS,
        'inputs': inputs,
        'cases': [
            _replay(inputs, drawn, distributed, 'no_payout', prepare_payout=False),
            _replay(inputs, drawn, distributed, 'payout_prepared', prepare_payout=True),
        ],
    }, drawn, distributed, refund_intent


class CapitalRefundReservedCashTests(unittest.TestCase):
    def test_paired_replay(self):
        replay, drawn, distributed, refund_intent = _paired_replay()
        control, refused = replay['cases']
        same(control['request'], refused['request'])
        same({'order_id': 'order-1', 'group_id': 'group-1', **REFUND_INPUT},
             {key: value for key, value in control['request'].items() if key != 'authorization'})
        same(control['after']['settlement'], refused['after']['settlement'])
        for case in replay['cases']:
            with self.subTest(case=case['case_id']):
                before, after = case['before'], case['after']
                same((0, 0, 0, 0), tuple(before['settlement']['claim'][key] for key in REFUND_AMOUNTS))
                claim = after['settlement']['claim']
                same((10000, 10000, 0, 0), tuple(claim[key] for key in REFUND_AMOUNTS))
                same(('KRW', 10000, 'FIXTURE_FULL_GROSS_RECLASS', False),
                     tuple(claim[key] for key in ('currency', 'confirmed_cash',
                                                  'refund_bearer_policy', 'external_return_closed')))
                same({'organizer-1': 9700, 'platform': 300},
                     {row['payee']: row['recovery_due'] for row in claim['obligations']})
                same(tuple(refund_intent['settlement']['claim'][key] for key in REFUND_AMOUNTS),
                     tuple(claim[key] for key in REFUND_AMOUNTS))
                for key in ('credit', 'shared_exposure'):
                    self.assertEqual(canonical(after[key]), canonical(drawn[key]), key)
                same(['offer', 'approve', 'bind_settlement', 'draw'],
                     [row['op'] for row in after['credit']['journal']])
                exposure = after['shared_exposure']['observable']
                same((6000, 0, 4000), tuple(exposure[key] for key in
                     ('group_outstanding_exposure', 'group_repaid_exposure', 'group_residual_unreserved')))
                self.assertIs(after['credit']['claim']['snapshot_frozen'], True)
                self.assertEqual(before['core_event_status'], 'COMPLETED')
                self.assertEqual(case['handoff']['refund_calls'], 1)
                self.assertEqual(case['handoff']['retries'], 0)

        self._assert_control(control, refund_intent)
        self._assert_refusal(refused, distributed)
        self.assertEqual(PACK.read_bytes(), canonical(replay))

    def _assert_control(self, case, refund_intent):
        before, after = case['before'], case['after']
        cash_fields = ('pool_cash', 'reserved_cash', 'available_cash')
        same((10000, 0, 10000), tuple(before['cash'][key] for key in cash_fields))
        same((10000, 10000, 0), tuple(after['cash'][key] for key in cash_fields))
        self.assertEqual(after['core_event_status'], 'CANCELLED')
        self.assertIsNone(case['payout_receipt'])
        self.assertIsNone(before['payout_effect'])
        self.assertIsNone(after['payout_effect'])
        same([], before['core_effect_ids'])
        same(['eff-refund'], after['core_effect_ids'])
        receipt = case['expected_result']['ok']
        same(('FULL', 'r', 'eff-refund', '10000', ['line-1']),
             (receipt['kind'], receipt['refundId'], receipt['effectId'],
              receipt['proposal']['customerRefund']['atoms'], receipt['proposal']['lineIds']))
        dispatch = receipt['reversal']['dispatch']
        dispatch_fields = ('dispatchDecision', 'requiresWorkerClaim')
        same(('FIRST_SEND_INTENT', True), tuple(dispatch[key] for key in dispatch_fields))
        same(tuple(refund_intent['receipt']['reversal']['dispatch'][key] for key in dispatch_fields),
             tuple(dispatch[key] for key in dispatch_fields))
        effect = after['refund_effect']
        effect_fields = ('kind', 'routeProfile', 'currency', 'amount', 'state', 'sent', *EFFECT_AMOUNTS)
        same(('REFUND', 'CASH_REFUND_FIXTURE', 'KRW', 10000, 'OUTCOME_UNKNOWN', True, 0, 0, 0),
             tuple(effect[key] for key in effect_fields))
        same(tuple(refund_intent['effect'][key] for key in effect_fields),
             tuple(effect[key] for key in effect_fields))
        same((0, [], None), (effect['dispatch']['attempts'], effect['dispatch']['permits'],
                              effect['providerOperationId']))
        same({'eff-refund': {'orderId': 'order-1', 'groupId': 'group-1',
                             'kind': 'REFUND', 'payee': effect['beneficiary']}}, after['effectBindings'])
        same({'phase': 'REFUNDED', 'refundedLines': ['line-1'], 'refundReserved': {'leg-1': 10000},
              'payoutsPrepared': {}}, after['group'])
        self.assertIs(case['handoff']['manual_reconciliation_required'], False)

    def _assert_refusal(self, case, distributed):
        before, after = case['before'], case['after']
        same((10000, 9700, 300), tuple(before['cash'][key] for key in
             ('pool_cash', 'reserved_cash', 'available_cash')))
        same(before['cash'], after['cash'])
        same({'error': {'type': 'EconomicsLocalError', 'code': 'REFUND_INSUFFICIENT_CONFIRMED_FUNDS'}},
             case['expected_result'])
        self.assertIsNone(after['refund_effect'])
        same((['eff-1'], ['eff-1']), (before['core_effect_ids'], after['core_effect_ids']))
        self.assertEqual(before['core_event_status'], after['core_event_status'])
        effect = after['payout_effect']
        same(distributed['after']['effect'], effect)
        same(before['payout_effect'], effect)
        receipt = case['payout_receipt']
        same(('PAYOUT', 'PREPARED', 'organizer-1', 9700, receipt['allocationId'], False, 0, 0, 0),
             tuple(effect[key] for key in ('kind', 'state', 'beneficiary', 'amount',
                                           'allocation', 'sent', *EFFECT_AMOUNTS)))
        same({'eff-1': {'orderId': 'order-1', 'groupId': 'group-1',
                        'kind': 'PAYOUT', 'payee': 'organizer-1'}}, after['effectBindings'])
        same({'phase': 'COMPLETED', 'refundedLines': [], 'refundReserved': {},
              'payoutsPrepared': {'organizer-1': 9700}}, after['group'])
        self.assertIs(case['handoff']['manual_reconciliation_required'], True)


if __name__ == '__main__':
    unittest.main()
