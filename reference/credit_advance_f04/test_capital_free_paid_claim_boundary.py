"""Replay the sole paid claim in a synthetic order with a free KRW group."""

import hashlib
from pathlib import Path
import unittest
from unittest.mock import patch

from credit_fixture import decode_json
from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_free_paid_claim_boundary_vectors_v1.json'
FREE_INPUT = 'reference/economics/fixtures/free_order.json'
PAID_INPUT = 'reference/economics/fixtures/multi_asset_order.json'
CREDIT_INPUT = 'reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json'
FREE_GROUP_REF = FREE_INPUT + '#/groups/0'
PAID_GROUP_REF = PAID_INPUT + '#/groups/0'
SOURCE_PINS = [
    {'path': FREE_INPUT, 'sha256': '42746ec51145f79f245af76be42090af92e3c632dcb5fc39ca366b9d2520b999'},
    {'path': PAID_INPUT, 'sha256': '8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2'},
    {'path': CREDIT_INPUT, 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
]


def _replay():
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, session as economics_session, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader, _credit_snapshot

    free_source = support.load_fixture(Path(FREE_INPUT).name)
    paid_source = support.load_fixture(Path(PAID_INPUT).name)
    for field in ('orderVersion', 'scope', 'nowMs'):
        same(free_source[field], paid_source[field])
    free_group, paid_group = free_source['groups'][0], paid_source['groups'][0]
    free_id, paid_id = free_group['groupId'], paid_group['groupId']
    credit_input = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    advance = credit_input['advances'][0]
    advance_id = advance['advance_id']
    order_id = 'order-capital-free-paid'
    order_fields = {
        'order_version': free_source['orderVersion'],
        'scope': free_source['scope'],
        'now_ms': free_source['nowMs'],
        'groups': [free_group, paid_group],
    }
    capture_id = 'cap-free-paid-krw'
    leg, = paid_group['legs']
    capture_args = {
        'order_id': order_id, 'group_id': paid_id, 'leg_id': leg['legId'],
        'capture_id': capture_id, 'amount': int(leg['amount']['atoms']),
        'now_ms': order_fields['now_ms'], 'buyer': paid_group['buyer'],
    }
    settlement_args = {
        'order_id': order_id, 'group_id': paid_id,
        'movement_id': 'mv-free-paid-krw', 'key': 'settle-free-paid-krw',
    }

    # Retain the real instance so checkpoints can export the accepted journal.
    settlement_machine = economics_session.SettlementMachine()
    with patch.object(economics_session, 'SettlementMachine', return_value=settlement_machine):
        session = support.make_session()
    with session:
        created = session.create_order(order_id, **order_fields)
        admission = support.capture_and_confirm(session, **capture_args)
        captures = session.view(order_id)['captures']
        settlement = support.settle(session, **settlement_args)['settlement']
        settlement_id, claim = settlement['settlement_id'], settlement['claim']
        reader = _CapturedSettlementReader({settlement_id: settlement})
        credit = CreditMachine(settlement_source=reader)
        offer = credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=claim,
                             amount=advance['amount'], beneficiary_role=credit_input['beneficiary_role'])
        approve = credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        bind = credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind',
                                      settlement_id=settlement_id)
        draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])

        def checkpoint():
            return {
                'economics': session.view(order_id),
                'settlement_journal': settlement_machine.export_journal(),
                'credit': _credit_snapshot(credit, [advance_id], claim['claim_id']),
            }

        cases = [
            {'case_id': 'free_created', 'source_group_ref': FREE_GROUP_REF,
             'expected_result': {'ok': created}},
            {'case_id': 'paid_drawn', 'source_group_ref': PAID_GROUP_REF, 'expected_result': {'ok': {
                'capture_admission': admission,
                'capture': captures['captures'][capture_id],
                'capture_completion': captures['completions'][capture_id],
                'settlement': settlement,
                'credit_receipts': {'offer': offer, 'approve': approve, 'bind_settlement': bind, 'draw': draw},
                'checkpoint': checkpoint(),
            }}},
        ]
        for case_id, method, args in (
            ('free_settlement_refused', session.settle_group, {
                'movement_id': 'mv-refused-free', 'idempotency_key': 'settle-refused-free',
            }),
            ('free_refund_refused', session.refund_lines, {
                'line_ids': [free_group['lines'][0]['lineId']], 'refund_id': 'refund-refused-free',
                'authorization': {}, 'refund_policy_ref': 'refund-1', 'reason': 'fixture-free-group',
                'idempotency_key': 'refund-refused-free',
            }),
        ):
            arguments = {'order_id': order_id, 'group_id': free_id, **args}
            before = checkpoint()
            try:
                method(**arguments)
            except EconomicsLocalError as error:
                refusal = {'type': type(error).__name__, 'code': str(error)}
            else:
                raise AssertionError(f'{method.__name__} accepted the free group')
            cases.append({
                'case_id': case_id, 'source_group_ref': FREE_GROUP_REF,
                'request': {'operation': method.__name__, 'arguments': arguments},
                'expected_result': {'error': refusal}, 'before': before, 'after': checkpoint(),
            })

    return {
        'fixture_version': 'capital-free-paid-claim-boundary/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_FREE_PAID_CLAIM_BOUNDARY',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'inputs': {
            'order_id': order_id,
            'order': order_fields,
            'advance_ref': CREDIT_INPUT + '#/scenarios/0/inputs/advances/0',
            'advance': advance,
            'beneficiary_role': credit_input['beneficiary_role'],
            'capture': capture_args,
            'settlement': settlement_args,
        },
        'cases': cases,
    }


class CapitalFreePaidClaimBoundaryTests(unittest.TestCase):
    def test_free_paid_claim_boundary(self):
        for pin in SOURCE_PINS:
            with self.subTest(source=pin['path']):
                self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        pack = _replay()
        created, drawn, settle_refused, refund_refused = pack['cases']
        order_id = pack['inputs']['order_id']
        initial = created['expected_result']['ok']
        same([order_id], list(initial['orders']))
        groups = initial['orders'][order_id]['groups']
        self.assertEqual(set(groups), {'group-1', 'group-krw'})
        free = groups['group-1']
        same([True, 0, 'COMPLETED', [], None],
             [free['free'], free['payable'], free['phase'], free['plan']['legs'], free['settlementId']])
        same([], [row for row in initial['captures']['legs']
                  if (row['orderId'], row['groupId']) == (order_id, 'group-1')])

        paid = drawn['expected_result']['ok']
        checkpoint = paid['checkpoint']
        captures = checkpoint['economics']['captures']
        capture_id = pack['inputs']['capture']['capture_id']
        leg, = captures['legs']
        same([order_id, 'group-krw', 'leg-1', 10000, 10000, 0, 0],
             [leg[field] for field in ('orderId', 'groupId', 'legId', 'amount', 'confirmed', 'open', 'remaining')])
        same([capture_id], list(captures['captures']))
        same([capture_id], list(captures['completions']))
        same(captures['captures'][capture_id], paid['capture'])
        same([order_id, 'group-krw', 'leg-1'], paid['capture']['key'])
        same(10000, paid['capture']['amount'])
        admission = paid['capture_admission']
        same(['new_success', capture_id], [admission['outcome'], admission['captureId']])
        same(paid['capture']['first_result'], admission['first_result'])
        first = decode_json(admission['first_result'])
        same([capture_id, '10000', admission['intent_id'], False],
             [first[field] for field in ('commandId', 'orderAmountU128', 'externalIntentId', 'fundsExecuted')])
        same(captures['completions'][capture_id], paid['capture_completion'])
        same({'captureId': capture_id, 'outcome': 'CONFIRMED', 'sourceId': 'src-' + capture_id,
              'nowMs': pack['inputs']['order']['now_ms'] + 1}, paid['capture_completion'])

        settlement = paid['settlement']
        claim = settlement['claim']
        settlement_id = settlement['settlement_id']
        same(['COMMITTED', 'KRW', 10000], [settlement[field] for field in ('phase', 'currency', 'gross')])
        same(['MOCK_SETTLEMENT_ONLY', settlement_id, 'KRW', 10000],
             [claim[field] for field in ('provenance', 'claim_id', 'currency', 'gross')])
        post_draw_groups = checkpoint['economics']['orders'][order_id]['groups']
        same(free, post_draw_groups['group-1'])
        paid_group = post_draw_groups['group-krw']
        same([settlement_id, claim['trade_id'], settlement],
             [paid_group['settlementId'], paid_group['tradeId'], paid_group['settlement']])
        same([settlement_id], [group['settlementId'] for group in post_draw_groups.values()
                               if group['settlementId'] is not None])
        journal = checkpoint['settlement_journal']
        same(['initiate', 'authorize', 'capture', 'commit'], [entry['op'] for entry in journal])
        same([settlement_id] * 4, [entry['settlement_id'] for entry in journal])
        same(len(journal), settlement['accepted_entries'])

        credit = checkpoint['credit']
        journal = credit['journal']
        same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
        same(claim, journal[0]['body']['face'])
        same(settlement_id, journal[2]['body']['settlement_id'])
        same(10000, credit['claim']['open_face'])
        view, = credit['views']
        same(paid['credit_receipts']['draw']['credit'], view)
        expected_view = {
            'advance_id': 'advance-p-1', 'draw_id': 'draw-p-1', 'phase': 'DRAWN',
            'settlement_id': settlement_id, 'claim_id': claim['claim_id'], 'trade_id': claim['trade_id'],
            'currency': 'KRW', 'accepted_entries': len(journal),
            'snapshot_frozen': True, 'settlement_gate': 'MOCK_COMMIT_OBSERVED',
            'open_face': 10000, 'drawn_exposure': 6000, 'outstanding_exposure': 6000, 'repaid_exposure': 0,
            'reserved_open': 6000, 'residual_unreserved': 4000,
        }
        same(expected_view, {field: view[field] for field in expected_view})
        for field in ('funds_executed', 'bank_debit_observed', 'legal_debtor_bound', 'admission_granted', 'durable'):
            self.assertIs(settlement[field], False, field)
            self.assertIs(view[field], False, field)
        self.assertIs(view['economic_finality_claimed'], False)
        self.assertIs(checkpoint['economics']['fundsExecuted'], False)

        previous = checkpoint
        for case, code in (
            (settle_refused, 'FREE_ORDER_NO_SETTLEMENT'),
            (refund_refused, 'FREE_ORDER_NO_REFUND'),
        ):
            with self.subTest(case=case['case_id']):
                same({'error': {'type': 'EconomicsLocalError', 'code': code}}, case['expected_result'])
                same(previous, case['before'])
                same(case['before'], case['after'])
                previous = case['after']
        self.assertEqual(canonical(pack), PACK.read_bytes())


if __name__ == '__main__':
    unittest.main()
