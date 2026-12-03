"""Replay each group-qualified refund from its own frozen mixed-asset draw."""

import hashlib
import unittest

from settlement_credit_boundary_vectors import canonical
from shared_exposure import observe_shared_exposure
from test_capital_asset_claim_isolation import ORDER_FIXTURE, ROOT, SOURCE_PINS as DRAW_INPUT_PINS, _mixed_asset_draw
from test_capital_operation_replay_vectors import load, same


FIXTURES = 'reference/credit_advance_f04/fixtures/'
DRAW_PACK = FIXTURES + 'capital_asset_claim_isolation_vectors_v1.json'
EFFECT_PACK = FIXTURES + 'capital_refund_effect_checkpoints_vectors_v1.json'
PACK = ROOT / FIXTURES / 'capital_refund_by_asset_group_vectors_v1.json'
CHECKPOINT_REF = DRAW_PACK + '#/cases/0/expected_result/ok'
SOURCE_PINS = [
    *DRAW_INPUT_PINS,
    {'path': DRAW_PACK, 'sha256': 'feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2'},
    {'path': EFFECT_PACK, 'sha256': '35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2'},
]
CASES = (
    ('token_refund_refused', 'group-token', 1),
    ('krw_refund_bound', 'group-krw', 0),
)


def _snapshot(session, credit, inputs, claim_id):
    from test_economics_credit_consumer_vectors import _credit_snapshot

    snapshot = _credit_snapshot(credit, [inputs['advance']['advance_id']], claim_id)
    return {
        'economics': session.view(inputs['order_id']),
        'credit': snapshot,
        'shared_exposure': observe_shared_exposure(
            inputs['exposure_group_id'], snapshot['views'], limit=inputs['limit']),
    }


def _replay_case(case_id, group_id, source_group_index):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, quotes, support

    with _mixed_asset_draw() as (session, assets, credit, checkpoint):
        inputs = checkpoint['inputs']
        claim_id = checkpoint['settlement']['claim']['claim_id']
        order_id = inputs['order_id']
        before = _snapshot(session, credit, inputs, claim_id)
        group = before['economics']['orders'][order_id]['groups'][group_id]
        line_ids = ['line-1']
        proposal = quotes.propose_line_refund(
            assets, group['quote'], group['plan'], line_ids, group['plan']['planHash'])
        arguments = {
            'order_id': order_id,
            'group_id': group_id,
            'line_ids': line_ids,
            'refund_id': 'refund-asset-line-1',
            'authorization': support.authorization(proposal),
            'refund_policy_ref': 'refund-1',
            'reason': 'synthetic-line-refund',
            'idempotency_key': 'refund-by-asset-group',
            'route_profile': 'CASH_REFUND_FIXTURE',
            'effect_id': 'effect-refund-asset-line-1',
        }
        try:
            result = {'ok': session.refund_lines(**arguments)}
        except EconomicsLocalError as error:
            result = {'error': {'type': type(error).__name__, 'code': str(error)}}
        after = _snapshot(session, credit, inputs, claim_id)

    return {
        'case_id': case_id,
        'checkpoint_ref': CHECKPOINT_REF,
        'source_group_ref': f'{ORDER_FIXTURE}#/groups/{source_group_index}',
        'request': {'operation': 'refund_lines', 'arguments': arguments},
        'expected_result': result,
        'before': before,
        'after': after,
    }


def _replay():
    return {
        'fixture_version': 'capital-refund-by-asset-group/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_BY_ASSET_GROUP',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'cases': [_replay_case(*case) for case in CASES],
    }


def _quoted_lines(economics):
    return {
        (order_id, group_id, line['lineId']): line
        for order_id, order in economics['orders'].items()
        for group_id, group in order['groups'].items()
        for line in group['quote']['lines']
    }


class CapitalRefundByAssetGroupTests(unittest.TestCase):
    def _assert_attribution(self, line_key, receipt, economics):
        order_id, group_id, line_id = line_key
        binding = economics['effectBindings'][receipt['effectId']]
        self.assertEqual(binding['orderId'], order_id)
        self.assertEqual(binding['groupId'], group_id, 'refund effect group attribution')
        line = _quoted_lines(economics)[line_key]
        group = economics['orders'][order_id]['groups'][group_id]
        proposal = receipt['proposal']
        same([line_id], proposal['lineIds'])
        same([group['quote']['quoteHash'], group['plan']['planHash']],
             [proposal['quoteHash'], proposal['planHash']])
        same({'asset': group['quote']['asset'], 'atoms': line['payableAtoms']}, proposal['customerRefund'])
        route, = proposal['originalRoutes']
        legs = {(leg['orderId'], leg['groupId'], leg['legId']): leg for leg in economics['captures']['legs']}
        leg = legs[(order_id, group_id, route['legId'])]
        same({'legId': 'leg-1', 'providerRef': 'provider-1', 'routeRef': 'route-card',
              'amount': proposal['customerRefund'], 'allocations': {line_id: '10000'}}, route)
        same(10000, leg['confirmed'])

    def test_refund_by_asset_group(self):
        for pin in SOURCE_PINS:
            with self.subTest(source=pin['path']):
                self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])

        drawn, settlement_refused = load(ROOT / DRAW_PACK)['cases']
        checkpoint = drawn['expected_result']['ok']
        pack = _replay()
        token, krw = pack['cases']
        for case in (token, krw):
            with self.subTest(case=case['case_id']):
                before, after = case['before'], case['after']
                pre, post = before['economics'], after['economics']
                same(settlement_refused['before']['economics'], pre)
                same(checkpoint['settlement'], pre['orders']['order-multi']['groups']['group-krw']['settlement'])
                for field in ('credit', 'shared_exposure'):
                    same(checkpoint[field], before[field])
                    same(before[field], after[field])
                same([{}, {}], [pre['effectBindings'], pre['effects']])
                same(pre['captures'], post['captures'])
                token_group = post['orders']['order-multi']['groups']['group-token']
                same(pre['orders']['order-multi']['groups']['group-token'], token_group)
                self.assertIsNone(token_group['settlementId'])
                same(['synthetic', 'fixture-token'],
                     [token_group['quote']['asset'][key] for key in ('namespace', 'reference')])
                capture = post['captures']['captures']['cap-tok']
                same(['order-multi', 'group-token', 'leg-1'], capture['key'])
                same(500, capture['amount'])
                view, = after['credit']['views']
                same([True, 10000, 6000, 0], [view[key] for key in (
                    'snapshot_frozen', 'open_face', 'outstanding_exposure', 'repaid_exposure')])
                same([10000, 6000, 0], [after['shared_exposure']['observable'][key] for key in (
                    'group_open_face', 'group_outstanding_exposure', 'group_repaid_exposure')])
                self.assertIs(post['fundsExecuted'], False)

        same({'error': {'type': 'EconomicsLocalError', 'code': 'FIXTURE_MONEY_KRW_ONLY'}},
             token['expected_result'])
        same(token['before'], token['after'])

        receipt = krw['expected_result']['ok']
        arguments = krw['request']['arguments']
        economics = krw['after']['economics']
        self._assert_attribution((arguments['order_id'], arguments['group_id'], *arguments['line_ids']),
                                 receipt, economics)
        effect_id = arguments['effect_id']
        same(['FULL', 'FIXTURE_FULL_GROSS_RECLASS', arguments['refund_id'], effect_id],
             [receipt[key] for key in ('kind', 'bearer', 'refundId', 'effectId')])
        group = economics['orders']['order-multi']['groups']['group-krw']
        same(['REFUNDED', ['line-1'], {'leg-1': 10000}],
             [group[key] for key in ('phase', 'refundedLines', 'refundReserved')])
        claim = group['settlement']['claim']
        same([checkpoint['settlement']['claim']['claim_id'], 'KRW', 10000, 10000, 0, False],
             [claim[key] for key in ('claim_id', 'currency', 'refund_face', 'refund_outstanding',
                                    'refund_accepted', 'external_return_closed')])
        same({effect_id: {'orderId': 'order-multi', 'groupId': 'group-krw', 'kind': 'REFUND', 'payee': group['buyer']}},
             economics['effectBindings'])
        self.assertEqual(set(economics['effects']), {effect_id})
        effect = economics['effects'][effect_id]
        dispatch = receipt['reversal']['dispatch']
        same(['FIRST_SEND_INTENT', True], [dispatch['dispatchDecision'], dispatch['requiresWorkerClaim']])
        same(['CASH_REFUND_FIXTURE', 'KRW', 10000, 'OUTCOME_UNKNOWN', False, 0, 0, 0],
             [effect[key] for key in ('routeProfile', 'currency', 'amount', 'state', 'fundsObserved',
                                      'confirmedAmount', 'fundsAmount', 'appliedAmount')])
        same([effect_id, dispatch['requestHash'], dispatch['idempotencyKey'], 0, []],
             [effect['request']['effectId'], effect['requestHash'], effect['idempotencyKey'],
              effect['dispatch']['attempts'], effect['dispatch']['permits']])
        self.assertEqual(canonical(pack), PACK.read_bytes())

    def test_line_id_only_attribution_fails(self):
        case = _replay_case(*CASES[1])
        receipt = case['expected_result']['ok']
        economics = case['after']['economics']
        krw_key = ('order-multi', 'group-krw', 'line-1')
        token_key = ('order-multi', 'group-token', 'line-1')
        lines = _quoted_lines(economics)
        self._assert_attribution(krw_key, receipt, economics)

        # Collapsing the two rows to line ID alone attaches the genuine receipt to the token row.
        by_line_id = {lines[key]['lineId']: key for key in (krw_key, token_key)}
        misattributed_key = by_line_id['line-1']
        self.assertEqual(misattributed_key, token_key)
        with self.assertRaisesRegex(AssertionError, 'refund effect group attribution'):
            self._assert_attribution(misattributed_key, receipt, economics)


if __name__ == '__main__':
    unittest.main()
