"""Replay a discounted line refund against both orders of two named payment legs."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

from credit_fixture import decode_json
from settlement_credit_boundary_vectors import canonical
from test_capital_discounted_line_refund import BUNDLE, ROOT, SOURCE_PINS, _refund_bound_session
from test_capital_overlapping_line_refunds import CHECKPOINT_PIN, DISCOUNTED_PACK
from test_capital_operation_replay_vectors import load, same


PACK = Path(__file__).with_name('fixtures') / 'capital_refund_leg_order_vectors_v1.json'
LEG_ORDERS = {
    'leg_1_first': ('leg-1', 'leg-2'),
    'leg_2_first': ('leg-2', 'leg-1'),
}
RESERVATION_IDENTITY = 'refund reservations must match the named original legs'


def _replay_case(bundle, case_id, legs):
    fixture = deepcopy(bundle)
    fixture['groups'][0]['legs'] = deepcopy(legs)
    with _refund_bound_session(fixture) as (_, _, _, checkpoints):
        results = {step['case_id']: step['expected_result']['ok'] for step in checkpoints}
    return {'case_id': case_id, 'legs': legs, 'expected_result': {'ok': results}}


def _replay():
    pins = [*SOURCE_PINS, CHECKPOINT_PIN]
    for pin in pins:
        raw = (ROOT / pin['path']).read_bytes()
        same(pin['sha256'], hashlib.sha256(raw).hexdigest())

    bundle = decode_json((ROOT / BUNDLE).read_text(encoding='utf-8'))
    legs = deepcopy(bundle['groups'][0]['legs'])
    for leg in legs:
        leg['amount']['atoms'] = '4450'
    return {
        'fixture_version': 'capital-refund-leg-order/1',
        'fixture_kind': 'SYNTHETIC_REFUND_LEG_ORDER',
        'synthetic_only': True,
        'provenance': load(DISCOUNTED_PACK)['provenance'],
        'source_pins': pins,
        'cases': [_replay_case(bundle, 'leg_1_first', legs),
                  _replay_case(bundle, 'leg_2_first', list(reversed(legs)))],
    }


class CapitalRefundLegOrderTests(unittest.TestCase):
    def _assert_leg_allocations(self, case):
        results = case['expected_result']['ok']
        plan = results['quoted']['plan']
        bound = results['refund_bound']
        order = LEG_ORDERS[case['case_id']]
        expected = dict(zip(order, (2188, 2187), strict=True))
        self.assertEqual(bound['refundReserved'], expected, RESERVATION_IDENTITY)
        same(list(order), [leg['legId'] for leg in case['legs']])
        for leg_id, input_leg, plan_leg, route in zip(
            order, case['legs'], plan['legs'], bound['proposal']['originalRoutes'], strict=True,
        ):
            atoms = str(expected[leg_id])
            identity = ('legId', 'providerRef', 'routeRef')
            same([input_leg[key] for key in identity], [plan_leg[key] for key in identity])
            same([input_leg[key] for key in identity], [route[key] for key in identity])
            same(input_leg['amount'], plan_leg['amount'])
            same('4450', plan_leg['amount']['atoms'])
            same(atoms, plan_leg['allocations']['line-a'])
            same({'line-a': atoms}, route['allocations'])
            same(dict(plan_leg['amount'], atoms=atoms), route['amount'])
        same(4375, sum(bound['refundReserved'].values()))

    def _assert_capture_and_commit(self, results):
        confirmed = results['captures_confirmed']
        same(['cap-1', 'cap-2'], sorted(confirmed['completions']))
        for leg, submission, leg_id, capture_id in zip(
            confirmed['legs'], confirmed['submissions'], ('leg-1', 'leg-2'), ('cap-1', 'cap-2'), strict=True,
        ):
            same(['order-bundle', 'group-1', leg_id, 4450, 4450, 0, 0],
                 [leg[key] for key in ('orderId', 'groupId', 'legId', 'amount', 'confirmed', 'open', 'remaining')])
            same(['new_success', capture_id, False],
                 [submission[key] for key in ('outcome', 'captureId', 'fundsExecuted')])
            first = decode_json(submission['first_result'])
            same([capture_id, '4450', 'order-bundle:group-1:' + leg_id],
                 [first[key] for key in ('commandId', 'orderAmountU128', 'showId')])
            same({'captureId': capture_id, 'outcome': 'CONFIRMED', 'sourceId': 'src-' + capture_id, 'nowMs': 1001},
                 confirmed['completions'][capture_id])

        settlement = results['committed']['settlement']
        same(['COMMITTED', 'KRW', 8900, False],
             [settlement[key] for key in ('phase', 'currency', 'gross', 'funds_executed')])
        claim = settlement['claim']
        same([8900, 8900, 0], [claim[key] for key in ('gross', 'confirmed_cash', 'refund_face')])
        faces = {'organizer-1': 8633, 'platform': 267}
        same(faces, {row['payee']: row['face'] for row in claim['obligations']})
        same(faces, {row['payee']: row['amount'] for row in results['committed']['allocations']})

    def _assert_refund(self, results):
        quote, plan = (results['quoted'][key] for key in ('quote', 'plan'))
        same(quote['quoteHash'], plan['quoteHash'])
        bound = results['refund_bound']
        proposal = bound['proposal']
        same([quote['quoteHash'], plan['planHash']], [proposal['quoteHash'], proposal['planHash']])
        same(['line-a'], proposal['lineIds'])
        same(['line-a'], bound['refundedLines'])
        line_a, = [line for line in quote['lines'] if line['lineId'] == 'line-a']
        same(['5000', '625', '4375'], [line_a[key] for key in ('grossAtoms', 'discountAtoms', 'payableAtoms')])
        gross, discount, customer = (int(atoms) for atoms in (
            proposal['grossReversed']['atoms'], proposal['discountBurdenReversal']['sponsor-1'],
            proposal['customerRefund']['atoms'],
        ))
        same((5000, 625, 4375), (gross, discount, customer))
        self.assertEqual(gross - discount, customer)
        same([proposal, 'PARTIAL', 'REQUESTER', None, False, False],
             [bound['receipt'][key] for key in ('proposal', 'kind', 'bearer', 'effectId',
                                                'distributionBlocked', 'fundsExecuted')])

        committed = results['committed']['settlement']['claim']
        fresh = bound['settlement']['claim']
        for key in ('claim_id', 'trade_id', 'currency', 'gross', 'confirmed_cash', 'obligations'):
            same(committed[key], fresh[key])
        same(['REQUESTER', 4375, 4375, 0, False, False],
             [fresh[key] for key in ('refund_bearer_policy', 'refund_face', 'refund_outstanding',
                                      'refund_accepted', 'distribution_blocked', 'fixture_reclassified')])

    def _assert_frozen_credit(self, results, expected_credit):
        drawn = results['drawn']
        credit = drawn['credit']
        self.assertEqual(expected_credit, canonical(credit))
        self.assertEqual(expected_credit, canonical(results['refund_bound']['credit']))
        journal = credit['journal']
        same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
        settlement = results['committed']['settlement']
        same(settlement['claim'], journal[0]['body']['face'])
        same(settlement['settlement_id'], journal[2]['body']['settlement_id'])
        view, = credit['views']
        same(view, drawn['receipt']['credit'])
        same(['advance-p-1', 'draw-p-1', settlement['settlement_id'], 'DRAWN', 6000, 0, 6000, False],
             [view[key] for key in ('advance_id', 'draw_id', 'settlement_id', 'phase', 'drawn_exposure',
                                    'repaid_exposure', 'outstanding_exposure', 'funds_executed')])
        for row in (view, credit['claim']):
            same([settlement['claim']['claim_id'], True, 8900, 6000, 2900],
                 [row[key] for key in ('claim_id', 'snapshot_frozen', 'open_face', 'reserved_open',
                                      'residual_unreserved')])

    def test_paired_replay(self):
        actual = _replay()
        forward, reverse = actual['cases']
        same(forward['legs'][::-1], reverse['legs'])
        first, second = (case['expected_result']['ok'] for case in (forward, reverse))
        predecessor = load(DISCOUNTED_PACK)['cases'][0]['expected_result']['ok']
        same(predecessor['quote'], first['quoted']['quote'])
        same(first['quoted']['quote'], second['quoted']['quote'])
        self.assertNotEqual(first['quoted']['plan']['planHash'], second['quoted']['plan']['planHash'])
        same(first['captures_confirmed'], second['captures_confirmed'])
        same(first['committed'], second['committed'])

        expected_credit = canonical(first['drawn']['credit'])
        for case in actual['cases']:
            with self.subTest(case=case['case_id']):
                results = case['expected_result']['ok']
                self._assert_capture_and_commit(results)
                self._assert_refund(results)
                self._assert_leg_allocations(case)
                self._assert_frozen_credit(results, expected_credit)
        same(actual, load(PACK))

    def test_swapped_leg_amounts_fail(self):
        case = _replay()['cases'][0]
        self._assert_leg_allocations(case)
        altered = deepcopy(case)
        reserved = altered['expected_result']['ok']['refund_bound']['refundReserved']
        reserved['leg-1'], reserved['leg-2'] = reserved['leg-2'], reserved['leg-1']
        self.assertEqual(sum(reserved.values()), 4375)
        with self.assertRaisesRegex(AssertionError, RESERVATION_IDENTITY):
            self._assert_leg_allocations(altered)


if __name__ == '__main__':
    unittest.main()
