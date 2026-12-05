"""Replay two equal KRW captures with a different committed claim in each history."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from shared_exposure import observe_shared_exposure
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_paid_group_claim_source_vectors_v1.json'
PAID_INPUT = 'reference/economics/fixtures/multi_asset_order.json'
CREDIT_INPUT = 'reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json'
SOURCE_PINS = [
    {'path': PAID_INPUT, 'sha256': '8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2'},
    {'path': CREDIT_INPUT, 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
]
CASES = (('commit_group_a', 'group-a'), ('commit_group_b', 'group-b'))


def _replay():
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader, _credit_snapshot

    paid_source = support.load_fixture(Path(PAID_INPUT).name)
    credit_input = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    advance = credit_input['advances'][0]
    advance_id = advance['advance_id']
    order_id = 'order-capital-paid-groups'
    groups, captures = [], []
    for _, group_id in CASES:
        group = deepcopy(paid_source['groups'][0])
        group.update(groupId=group_id, paymentId='pay-' + group_id)
        groups.append(group)
        leg, = group['legs']
        captures.append({
            'group_id': group_id, 'leg_id': leg['legId'], 'capture_id': 'cap-' + group_id,
            'amount': int(leg['amount']['atoms']), 'now_ms': paid_source['nowMs'], 'buyer': group['buyer'],
        })
    order = {'order_version': paid_source['orderVersion'], 'scope': paid_source['scope'],
             'now_ms': paid_source['nowMs'], 'groups': groups}
    settlement_args = {'movement_id': 'mv-capital-paid-group', 'key': 'settle-capital-paid-group'}

    captured = None
    cases = []
    for index, (case_id, group_id) in enumerate(CASES):
        with support.make_session() as session:
            session.create_order(order_id, **order)
            for capture in captures:
                support.capture_and_confirm(session, order_id, **capture)
            post_capture = session.view(order_id)
            if captured is None:
                captured = post_capture
            else:
                same(captured, post_capture)
            receipt = support.settle(session, order_id, group_id, **settlement_args)
            settlement = receipt['settlement']
            settlement_id, face = settlement['settlement_id'], settlement['claim']
            credit = CreditMachine(settlement_source=_CapturedSettlementReader({settlement_id: settlement}))
            credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=face,
                         amount=advance['amount'], beneficiary_role=credit_input['beneficiary_role'])
            credit.approve(advance_id, idempotency_key=advance_id + ':approve')
            credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
            draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])
            frozen = _credit_snapshot(credit, [advance_id], face['claim_id'])
            exposure = observe_shared_exposure(credit_input['exposure_group_id'], frozen['views'],
                                               limit=credit_input['limit'])
            cases.append({
                'case_id': case_id,
                'selected_group_id': group_id,
                'settlement_receipt': receipt,
                'receipt_ref': f'{PACK.relative_to(ROOT).as_posix()}#/cases/{index}/settlement_receipt',
                'expected_result': {'ok': draw},
                'after': {'economics': session.view(order_id), 'credit': frozen, 'shared_exposure': exposure},
            })

    return {
        'fixture_version': 'capital-paid-group-claim-source/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_PAID_GROUP_CLAIM_SOURCE',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'inputs': {
            'paid_group_ref': PAID_INPUT + '#/groups/0',
            'credit_input_ref': CREDIT_INPUT + '#/scenarios/0/inputs',
            'order_id': order_id, 'order': order, 'captures': captures, 'settlement': settlement_args,
            'advance': advance, 'beneficiary_role': credit_input['beneficiary_role'],
            'exposure_group_id': credit_input['exposure_group_id'], 'limit': credit_input['limit'],
        },
        'captured': captured,
        'cases': cases,
    }


class CapitalPaidGroupClaimSourceTests(unittest.TestCase):
    def test_paid_group_claim_source(self):
        for pin in SOURCE_PINS:
            with self.subTest(source=pin['path']):
                self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        pack = _replay()
        inputs, captured = pack['inputs'], pack['captured']
        order_id = inputs['order_id']
        same({'advance_id': 'advance-p-1', 'draw_id': 'draw-p-1', 'amount': 6000}, inputs['advance'])
        groups = captured['orders'][order_id]['groups']
        self.assertEqual(set(groups), {'group-a', 'group-b'})
        for field in ('paymentId', 'tradeId', 'settlementId'):
            self.assertNotEqual(groups['group-a'][field], groups['group-b'][field], field)

        captures = captured['captures']
        self.assertEqual(set(captures['captures']), {'cap-group-a', 'cap-group-b'})
        self.assertEqual(set(captures['completions']), {'cap-group-a', 'cap-group-b'})
        legs = captures['legs']
        same([[order_id, group_id, 'leg-1', 10000, 10000, 0, 0] for _, group_id in CASES],
             [[leg[field] for field in ('orderId', 'groupId', 'legId', 'amount', 'confirmed', 'open', 'remaining')]
              for leg in legs])
        same(20000, sum(leg['confirmed'] for leg in legs))
        for _, group_id in CASES:
            capture_id = 'cap-' + group_id
            capture = captures['captures'][capture_id]
            completion = captures['completions'][capture_id]
            same([[order_id, group_id, 'leg-1'], 10000], [capture['key'], capture['amount']])
            same([capture_id, 'CONFIRMED', 'src-' + capture_id],
                 [completion['captureId'], completion['outcome'], completion['sourceId']])
            group = groups[group_id]
            same([group_id, 'CREATED', 10000, False],
                 [group[field] for field in ('groupId', 'phase', 'payable', 'free')])
            same(['AUTHORIZED', None], [group['settlement']['phase'], group['settlement']['claim']])

        for case, (case_id, group_id), (_, sibling_id) in zip(pack['cases'], CASES, reversed(CASES), strict=True):
            with self.subTest(case=case_id):
                same([case_id, group_id], [case['case_id'], case['selected_group_id']])
                after = case['after']
                economics = after['economics']
                same(captures, economics['captures'])
                after_groups = economics['orders'][order_id]['groups']
                self.assertEqual(set(after_groups), set(groups))
                same(groups[sibling_id], after_groups[sibling_id])
                selected = after_groups[group_id]
                settlement = case['settlement_receipt']['settlement']
                same(settlement, selected['settlement'])
                same([group_id, 'SETTLED', groups[group_id]['settlementId'], groups[group_id]['tradeId']],
                     [selected[field] for field in ('groupId', 'phase', 'settlementId', 'tradeId')])
                settlement_id, trade_id = selected['settlementId'], selected['tradeId']
                same(['COMMITTED', settlement_id, 'KRW', 10000],
                     [settlement[field] for field in ('phase', 'settlement_id', 'currency', 'gross')])

                face = settlement['claim']
                credit = after['credit']
                journal = credit['journal']
                same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
                same(face, journal[0]['body']['face'])
                same(settlement_id, journal[2]['body']['settlement_id'])
                same([settlement_id, trade_id, 'KRW', 10000],
                     [face[field] for field in ('claim_id', 'trade_id', 'currency', 'gross')])
                same([settlement_id, trade_id, 10000, True],
                     [credit['claim'][field] for field in ('claim_id', 'trade_id', 'open_face', 'snapshot_frozen')])
                view, = credit['views']
                same(view, case['expected_result']['ok']['credit'])
                same(['advance-p-1', 'draw-p-1', 'DRAWN', 'MOCK_COMMIT_OBSERVED', True,
                      settlement_id, settlement_id, trade_id],
                     [view[field] for field in ('advance_id', 'draw_id', 'phase', 'settlement_gate', 'snapshot_frozen',
                                                'settlement_id', 'claim_id', 'trade_id')])

                exposure = after['shared_exposure']
                same([1, 1, inputs['exposure_group_id'], inputs['limit']],
                     [exposure[field] for field in ('advance_count', 'claim_count', 'group_id', 'limit')])
                same([{'claim_id': settlement_id, 'trade_id': trade_id, 'advance_ids': ['advance-p-1'],
                       'open_face': 10000, 'reserved_open': 6000, 'residual_unreserved': 4000}], exposure['claims'])
                same({'group_open_face': 10000, 'group_reserved_open': 6000, 'group_residual_unreserved': 4000,
                      'group_drawn_exposure': 6000, 'group_outstanding_exposure': 6000, 'group_repaid_exposure': 0},
                     exposure['observable'])
                same(['NOT_BOUND', 'NONE', False],
                     [exposure['mapping']['contract_status'], exposure['mapping']['repair'], exposure['authorizes_exposure']])
        self.assertEqual(canonical(pack), PACK.read_bytes())
