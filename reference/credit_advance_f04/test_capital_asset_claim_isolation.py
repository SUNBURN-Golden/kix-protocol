"""Replay one mixed-asset order through the settlement and F04 fixture APIs."""

import copy
from contextlib import contextmanager
import hashlib
from pathlib import Path
import unittest

from credit_fixture import decode_json
from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from shared_exposure import observe_shared_exposure
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_asset_claim_isolation_vectors_v1.json'
ORDER_FIXTURE = 'reference/economics/fixtures/multi_asset_order.json'
CREDIT_INPUT = 'reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json'
SOURCE_PINS = [
    {'path': ORDER_FIXTURE, 'sha256': '8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2'},
    {'path': CREDIT_INPUT, 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
]
CAPTURE_IDS = {'group-krw': 'cap-krw', 'group-token': 'cap-tok'}
SETTLEMENT_ATTEMPTS = {
    'group-krw': {'movement_id': 'mv-asset-krw', 'idempotency_key': 'settle-asset-krw'},
    'group-token': {'movement_id': 'mv-asset-token', 'idempotency_key': 'settle-asset-token'},
}


@contextmanager
def _mixed_asset_draw():
    """Open a fresh mixed-asset session through the committed KRW draw."""
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    fixture = support.load_fixture(Path(ORDER_FIXTURE).name)
    source = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    order_id, now_ms = fixture['orderId'], fixture['nowMs']
    advance = source['advances'][0]
    advance_id = advance['advance_id']
    inputs = {
        'order_source': ORDER_FIXTURE,
        'order_id': order_id,
        'advance_ref': CREDIT_INPUT + '#/scenarios/0/inputs/advances/0',
        'advance': advance,
        'beneficiary_role': source['beneficiary_role'],
        'exposure_group_id': source['exposure_group_id'],
        'limit': source['limit'],
        'settlement_attempts': SETTLEMENT_ATTEMPTS,
    }

    capture_steps = []
    assets = support.make_assets(*fixture['assets'])
    with support.make_session(assets=assets) as session:
        session.create_order(
            order_id, order_version=fixture['orderVersion'], scope=fixture['scope'],
            groups=fixture['groups'], now_ms=now_ms)
        for group in fixture['groups']:
            group_id = group['groupId']
            leg, = group['legs']
            leg_id, capture_id = leg['legId'], CAPTURE_IDS[group_id]
            admission = support.capture_and_confirm(
                session, order_id, group_id, leg_id, capture_id,
                int(leg['amount']['atoms']), now_ms=now_ms, buyer=group['buyer'])
            snapshot = session.view(order_id)
            captures = snapshot['captures']
            group_view = snapshot['orders'][order_id]['groups'][group_id]
            capture_steps.append({
                'order_id': order_id, 'group_id': group_id, 'leg_id': leg_id,
                'capture_id': capture_id, 'asset': group_view['quote']['asset'],
                'admission': admission, 'capture': captures['captures'][capture_id],
                'completion': captures['completions'][capture_id],
            })

        krw_attempt = SETTLEMENT_ATTEMPTS['group-krw']
        settlement = support.settle(
            session, order_id, 'group-krw', movement_id=krw_attempt['movement_id'],
            key=krw_attempt['idempotency_key'])['settlement']
        settlement_id, claim = settlement['settlement_id'], settlement['claim']
        reader = _CapturedSettlementReader({settlement_id: settlement})
        credit = CreditMachine(settlement_source=reader)
        offer = credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=claim,
                             amount=advance['amount'], beneficiary_role=inputs['beneficiary_role'])
        approve = credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        bind = credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind',
                                      settlement_id=settlement_id)
        draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])
        yield session, assets, credit, {
            'inputs': inputs,
            'capture_steps': capture_steps,
            'settlement': settlement,
            'credit_receipts': {'offer': offer, 'approve': approve, 'bind_settlement': bind, 'draw': draw},
        }


def _replay():
    from reference.economics import EconomicsLocalError
    from test_economics_credit_consumer_vectors import _credit_snapshot

    with _mixed_asset_draw() as (session, _assets, credit, checkpoint):
        inputs, settlement = checkpoint['inputs'], checkpoint['settlement']
        order_id, advance_id = inputs['order_id'], inputs['advance']['advance_id']
        claim = settlement['claim']
        exposure = observe_shared_exposure(
            inputs['exposure_group_id'], [credit.view(advance_id)], limit=inputs['limit'])
        before = {'economics': session.view(order_id),
                  'credit': _credit_snapshot(credit, [advance_id], claim['claim_id'])}
        try:
            session.settle_group(order_id, 'group-token', **SETTLEMENT_ATTEMPTS['group-token'])
        except EconomicsLocalError as error:
            refusal = {'type': type(error).__name__, 'code': str(error)}
        else:
            raise AssertionError('token settlement succeeded')
        after = {'economics': session.view(order_id),
                 'credit': _credit_snapshot(credit, [advance_id], claim['claim_id'])}

    return {
        'fixture_version': 'capital-asset-claim-isolation/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_ASSET_CLAIM_ISOLATION',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'inputs': inputs,
        'capture_steps': checkpoint['capture_steps'],
        'cases': [
            {'case_id': 'krw_drawn', 'expected_result': {'ok': {
                'settlement': settlement,
                'credit_receipts': checkpoint['credit_receipts'],
                'credit': before['credit'], 'shared_exposure': exposure,
            }}},
            {'case_id': 'token_settlement_refused', 'expected_result': {'error': refusal},
             'before': before, 'after': after},
        ],
    }


class CapitalAssetClaimIsolationTests(unittest.TestCase):
    def _assert_report_face(self, exposure, settlement_claim):
        self.assertEqual(exposure['observable']['group_open_face'], settlement_claim['gross'],
                         'shared exposure face must match the committed KRW claim')

    def test_asset_claim_isolation(self):
        for pin in SOURCE_PINS:
            with self.subTest(source=pin['path']):
                self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        pack = _replay()
        drawn, refused = pack['cases']
        result = drawn['expected_result']['ok']
        before, after = refused['before'], refused['after']
        economics = before['economics']
        self.assertEqual(list(economics['orders']), ['order-multi'])
        groups = economics['orders']['order-multi']['groups']
        self.assertEqual(set(groups), {'group-krw', 'group-token'})
        captures = economics['captures']
        self.assertEqual(set(captures['captures']), {'cap-krw', 'cap-tok'})
        self.assertEqual(set(captures['completions']), {'cap-krw', 'cap-tok'})
        legs = {(row['orderId'], row['groupId'], row['legId']): row for row in captures['legs']}
        self.assertEqual(len(captures['legs']), 2)
        for step, (group_id, capture_id, namespace, reference, amount) in zip(
            pack['capture_steps'],
            [('group-krw', 'cap-krw', 'fiat', 'KRW', 10000),
             ('group-token', 'cap-tok', 'synthetic', 'fixture-token', 500)],
            strict=True,
        ):
            with self.subTest(capture=capture_id):
                key = ('order-multi', group_id, 'leg-1')
                self.assertEqual((step['order_id'], step['group_id'], step['leg_id']), key)
                self.assertEqual(step['capture_id'], capture_id)
                self.assertEqual((step['asset']['namespace'], step['asset']['reference']), (namespace, reference))
                same(groups[group_id]['quote']['asset'], step['asset'])
                same([amount, amount, 0, 0],
                     [legs[key][field] for field in ('amount', 'confirmed', 'open', 'remaining')])
                stored = step['capture']
                same(captures['captures'][capture_id], stored)
                same(key, stored['key'])
                same(amount, stored['amount'])
                admission = step['admission']
                same(['new_success', capture_id, 'intent-' + capture_id],
                     [admission[field] for field in ('outcome', 'captureId', 'intent_id')])
                same(admission['first_result'], stored['first_result'])
                first = decode_json(stored['first_result'])
                same([capture_id, str(amount), admission['intent_id'], False],
                     [first[field] for field in ('commandId', 'orderAmountU128', 'externalIntentId', 'fundsExecuted')])
                same(captures['completions'][capture_id], step['completion'])
                same({'captureId': capture_id, 'outcome': 'CONFIRMED', 'sourceId': 'src-' + capture_id,
                      'nowMs': 1001}, step['completion'])

        settlement = result['settlement']
        same(groups['group-krw']['settlement'], settlement)
        claim = settlement['claim']
        same(['COMMITTED', 'KRW', 10000], [settlement[field] for field in ('phase', 'currency', 'gross')])
        same(['MOCK_SETTLEMENT_ONLY', settlement['settlement_id'], 'KRW', 10000],
             [claim[field] for field in ('provenance', 'claim_id', 'currency', 'gross')])
        snapshot = result['credit']
        journal = snapshot['journal']
        same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
        same(claim, journal[0]['body']['face'])
        same(settlement['settlement_id'], journal[2]['body']['settlement_id'])
        same(10000, snapshot['claim']['open_face'])
        view, = snapshot['views']
        same(result['credit_receipts']['draw']['credit'], view)
        expected_view = {
            'advance_id': 'advance-p-1', 'draw_id': 'draw-p-1', 'claim_id': claim['claim_id'],
            'settlement_id': settlement['settlement_id'], 'currency': 'KRW', 'phase': 'DRAWN',
            'note_status': 'NOTED', 'settlement_gate': 'MOCK_COMMIT_OBSERVED',
            'mock_settlement_commit_observed': True, 'snapshot_frozen': True,
            'open_face': 10000, 'drawn_exposure': 6000, 'repaid_exposure': 0,
            'outstanding_exposure': 6000, 'reserved_open': 6000, 'residual_unreserved': 4000,
        }
        same(expected_view, {field: view[field] for field in expected_view})
        for field in ('funds_executed', 'bank_debit_observed', 'legal_debtor_bound', 'admission_granted', 'durable'):
            self.assertIs(settlement[field], False, field)
            self.assertIs(view[field], False, field)
        self.assertIs(settlement.get('economic_finality_claimed', False), False)
        self.assertIs(view['economic_finality_claimed'], False)
        self.assertIs(economics['fundsExecuted'], False)

        exposure = result['shared_exposure']
        self._assert_report_face(exposure, claim)
        same({'group_open_face': 10000, 'group_drawn_exposure': 6000, 'group_repaid_exposure': 0,
              'group_outstanding_exposure': 6000, 'group_reserved_open': 6000,
              'group_residual_unreserved': 4000}, exposure['observable'])
        same([{'claim_id': claim['claim_id'], 'trade_id': claim['trade_id'], 'advance_ids': ['advance-p-1'],
               'open_face': 10000, 'reserved_open': 6000, 'residual_unreserved': 4000}], exposure['claims'])
        same([1, 1, 'synthetic-pool-p', 10000, True, True, 'NOT_BOUND'],
             [exposure[field] for field in ('claim_count', 'advance_count', 'group_id', 'limit',
                                            'within_limit', 'fail_closed', 'refund_component')])
        same({'code': 'SHARED_EXPOSURE_NOT_BOUND', 'contract_status': 'NOT_BOUND', 'repair': 'NONE'},
             exposure['mapping'])
        for field in ('legal_debtor_bound', 'mutates_state', 'authorizes_exposure'):
            self.assertIs(exposure[field], False, field)

        same({'error': {'type': 'EconomicsLocalError', 'code': 'FIXTURE_MONEY_KRW_ONLY'}},
             refused['expected_result'])
        for checkpoint in (before, after):
            observed = checkpoint['economics']['orders']['order-multi']['groups']
            self.assertIsNone(observed['group-token']['settlementId'])
            same(claim, observed['group-krw']['settlement']['claim'])
            same(journal, checkpoint['credit']['journal'])
        same(before, after)
        self.assertEqual(canonical(pack), PACK.read_bytes())

    def test_mixed_units_face_control(self):
        pack = _replay()
        result = pack['cases'][0]['expected_result']['ok']
        claim, exposure = result['settlement']['claim'], result['shared_exposure']
        self._assert_report_face(exposure, claim)

        bad_exposure = copy.deepcopy(exposure)
        legs = pack['cases'][1]['before']['economics']['captures']['legs']
        bad_exposure['observable']['group_open_face'] = sum(leg['confirmed'] for leg in legs)
        with self.assertRaisesRegex(AssertionError, '10500 != 10000.*shared exposure face'):
            self._assert_report_face(bad_exposure, claim)


if __name__ == '__main__':
    unittest.main()
