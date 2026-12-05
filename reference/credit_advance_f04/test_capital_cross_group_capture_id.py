"""Replay a capture ID submitted for two equal-value synthetic KRW groups."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from shared_exposure import observe_shared_exposure
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_cross_group_capture_id_vectors_v1.json'
PAID_GROUP_SOURCE = PACK.with_name('capital_paid_group_claim_source_vectors_v1.json')
SOURCE_PINS = [{
    'path': PAID_GROUP_SOURCE.relative_to(ROOT).as_posix(),
    'sha256': '00f80709707adc83dc802ef2c1e71ebaa26077c07068ec94ca92e38d8cd236e1',
}]
CASE_ID = 'reuse_capture_id_across_groups'
INCOMPLETE = {'error': {'type': 'EconomicsLocalError', 'code': 'CAPTURES_INCOMPLETE'}}


def _replay():
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader, _credit_snapshot

    inputs = deepcopy(load(PAID_GROUP_SOURCE)['inputs'])
    inputs['setup_ref'] = SOURCE_PINS[0]['path'] + '#/inputs'
    first, second = inputs['captures']
    capture_id = first['capture_id']
    second['capture_id'] = capture_id
    second['now_ms'] = first['now_ms'] + 2
    group_a, group_b = first['group_id'], second['group_id']
    nonce = 'nonce-' + capture_id
    order_id = inputs['order_id']
    advance = inputs['advance']
    advance_id = advance['advance_id']

    with support.make_session() as session:
        session.create_order(order_id, **inputs['order'])
        admitted = session.submit_capture(order_id, **first, nonce=nonce)
        confirmed = session.complete_capture(
            capture_id, outcome='CONFIRMED', source_id='src-' + capture_id,
            now_ms=first['now_ms'] + 1)
        conflict = session.submit_capture(order_id, **second, nonce=nonce)
        captured = session.view(order_id)

        try:
            support.settle(session, order_id, group_b, **inputs['settlement'])
        except EconomicsLocalError as error:
            refused = {'error': {'type': type(error).__name__, 'code': str(error)}}
        else:
            raise AssertionError('Group B settled with a reused capture ID')
        same(captured, session.view(order_id))

        receipt = support.settle(session, order_id, group_a, **inputs['settlement'])
        settled = session.view(order_id)
        same(captured['captures'], settled['captures'])
        same(captured['orders'][order_id]['groups'][group_b],
             settled['orders'][order_id]['groups'][group_b])

    settlement = receipt['settlement']
    settlement_id, face = settlement['settlement_id'], settlement['claim']
    credit = CreditMachine(settlement_source=_CapturedSettlementReader({settlement_id: settlement}))
    credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=face,
                 amount=advance['amount'], beneficiary_role=inputs['beneficiary_role'])
    credit.approve(advance_id, idempotency_key=advance_id + ':approve')
    credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
    draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])
    frozen = _credit_snapshot(credit, [advance_id], face['claim_id'])
    exposure = observe_shared_exposure(inputs['exposure_group_id'], frozen['views'], limit=inputs['limit'])

    return {
        'fixture_version': 'capital-cross-group-capture-id/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_CROSS_GROUP_CAPTURE_ID',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'inputs': {**inputs, 'capture_nonce': nonce},
        'cases': [{
            'case_id': CASE_ID,
            'capture_steps': {
                group_a: {'admission': admitted, 'completion': confirmed},
                group_b: {'admission': conflict},
            },
            'settlement_results': {group_a: {'ok': receipt}, group_b: refused},
            'expected_result': {'ok': draw},
            'after': {'economics': settled, 'credit': frozen, 'shared_exposure': exposure},
        }],
    }


class CapitalCrossGroupCaptureIdTests(unittest.TestCase):
    def test_cross_group_capture_id(self):
        from durable.model import Command, payload_sha256

        same(SOURCE_PINS[0]['sha256'], hashlib.sha256(PAID_GROUP_SOURCE.read_bytes()).hexdigest())
        pack = _replay()
        inputs = pack['inputs']
        case, = pack['cases']
        order_id = inputs['order_id']
        request_a, request_b = inputs['captures']
        same(dict(request_a, group_id='group-b', now_ms=request_a['now_ms'] + 2), request_b)
        same(['group-a', 10000], [request_a['group_id'], request_a['amount']])
        capture_id = request_a['capture_id']
        steps = case['capture_steps']
        admission, completion = steps['group-a']['admission'], steps['group-a']['completion']
        conflict = steps['group-b']['admission']
        same(['new_success', capture_id], [admission['outcome'], admission['captureId']])
        same(['conflict_retained', capture_id], [conflict['outcome'], conflict['captureId']])
        same([admission['first_result'], None], [conflict['first_result'], conflict['intent_id']])

        after = case['after']
        ledger = after['economics']['captures']
        same([capture_id], list(ledger['captures']))
        capture = ledger['captures'][capture_id]
        same([order_id, 'group-a', request_a['leg_id']], list(capture['key']))
        same(10000, capture['amount'])
        same(admission['first_result'], capture['first_result'])
        same('completed', completion['outcome'])
        same({'captureId': capture_id, 'outcome': 'CONFIRMED', 'sourceId': 'src-' + capture_id,
              'nowMs': request_a['now_ms'] + 1}, completion['completion'])
        same({capture_id: completion['completion']}, ledger['completions'])

        retained, = ledger['conflicts']
        same(capture_id, retained['captureId'])
        # The ledger retains a digest for a conflict, so bind it to the actual B request.
        command_b = Command(command_id=capture_id, slot=capture_id, buyer=request_b['buyer'],
                            show_id=':'.join((order_id, 'group-b', request_b['leg_id'])),
                            amount_u128=str(request_b['amount']), payload_nonce=inputs['capture_nonce'])
        same(payload_sha256(command_b), retained['payloadSha256'])
        self.assertNotEqual(capture['payload_sha256'], retained['payloadSha256'])
        same([['group-a', 10000, 10000, 0, 0], ['group-b', 10000, 0, 0, 10000]],
             [[leg[key] for key in ('groupId', 'amount', 'confirmed', 'open', 'remaining')]
              for leg in ledger['legs']])

        groups = after['economics']['orders'][order_id]['groups']
        group_a, group_b = groups['group-a'], groups['group-b']
        same(['group-b', 10000, 'CREATED', 'AUTHORIZED', 'KRW', None],
             [group_b['groupId'], group_b['payable'], group_b['phase'],
              group_b['settlement']['phase'], group_b['settlement']['currency'], group_b['settlement']['claim']])
        same(INCOMPLETE, case['settlement_results']['group-b'])
        settlement = case['settlement_results']['group-a']['ok']['settlement']
        same(settlement, group_a['settlement'])
        settlement_id, trade_id = group_a['settlementId'], group_a['tradeId']
        self.assertNotEqual(settlement_id, group_b['settlementId'])
        self.assertNotEqual(trade_id, group_b['tradeId'])
        same(['group-a', 'SETTLED', 'COMMITTED', settlement_id, 'KRW', 10000],
             [group_a['groupId'], group_a['phase'], settlement['phase'], settlement['settlement_id'],
              settlement['currency'], settlement['gross']])

        face = settlement['claim']
        same([settlement_id, trade_id, 'KRW', 10000],
             [face[key] for key in ('claim_id', 'trade_id', 'currency', 'gross')])
        credit = after['credit']
        journal = credit['journal']
        same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
        same(face, journal[0]['body']['face'])
        same(settlement_id, journal[2]['body']['settlement_id'])
        view, = credit['views']
        same(view, case['expected_result']['ok']['credit'])
        same(['advance-p-1', 'draw-p-1', 'DRAWN', 'MOCK_COMMIT_OBSERVED', True, settlement_id, 6000, 6000],
             [view[key] for key in ('advance_id', 'draw_id', 'phase', 'settlement_gate', 'snapshot_frozen',
                                    'settlement_id', 'drawn_exposure', 'outstanding_exposure')])
        for frozen in (credit['claim'], view):
            same([settlement_id, trade_id, 10000, True],
                 [frozen[key] for key in ('claim_id', 'trade_id', 'open_face', 'snapshot_frozen')])
        same(False, view['funds_executed'])

        exposure = after['shared_exposure']
        same([1, 1, inputs['exposure_group_id'], inputs['limit']],
             [exposure[key] for key in ('advance_count', 'claim_count', 'group_id', 'limit')])
        same([{'claim_id': settlement_id, 'trade_id': trade_id, 'advance_ids': ['advance-p-1'],
               'open_face': 10000, 'reserved_open': 6000, 'residual_unreserved': 4000}], exposure['claims'])
        same(6000, exposure['observable']['group_outstanding_exposure'])
        same(['NOT_BOUND', 'NONE', False],
             [exposure['mapping']['contract_status'], exposure['mapping']['repair'], exposure['authorizes_exposure']])
        self.assertEqual(canonical(pack), PACK.read_bytes())
