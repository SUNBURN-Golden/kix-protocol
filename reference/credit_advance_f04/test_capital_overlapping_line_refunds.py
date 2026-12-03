"""Replay two synthetic line selections against one frozen F04 checkpoint."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_discounted_line_refund import PACK as DISCOUNTED_PACK
from test_capital_discounted_line_refund import ROOT, SOURCE_PINS, _refund_bound_session
from test_capital_operation_replay_vectors import load, same


PACK = Path(__file__).with_name('fixtures') / 'capital_overlapping_line_refunds_vectors_v1.json'
CHECKPOINT_PIN = {
    'path': DISCOUNTED_PACK.relative_to(ROOT).as_posix(),
    'sha256': '230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8',
}
CHECKPOINT_REF = CHECKPOINT_PIN['path'] + '#/cases/4/expected_result/ok'
REQUESTS = {
    'overlap_refused': (['line-a', 'line-b'], 'refund-overlap-ab', 'bind-overlap-ab'),
    'line_b_bound': (['line-b'], 'refund-line-b', 'bind-line-b'),
}
REFUSAL_ATOMICITY = 'refused overlap must preserve settlement, refunded lines, reservations and F04 state'


def _predecessor():
    same(CHECKPOINT_PIN['sha256'], hashlib.sha256(DISCOUNTED_PACK.read_bytes()).hexdigest())
    return load(DISCOUNTED_PACK)


def _state(group, credit, advance_id, claim_id):
    from test_economics_credit_consumer_vectors import _credit_snapshot

    return {
        'settlement': group['settlement'],
        'refundedLines': group['refundedLines'],
        'refundReserved': group['refundReserved'],
        'credit': _credit_snapshot(credit, [advance_id], claim_id),
    }


def _refund_arguments(assets, group, order_id, group_id, case_id):
    from reference.economics import quotes, support

    line_ids, refund_id, idempotency_key = REQUESTS[case_id]
    proposal = quotes.propose_line_refund(
        assets, group['quote'], group['plan'], line_ids, group['plan']['planHash'])
    return {
        'order_id': order_id,
        'group_id': group_id,
        'line_ids': list(line_ids),
        'refund_id': refund_id,
        'authorization': support.authorization(proposal),
        'refund_policy_ref': 'refund-1',
        'reason': 'synthetic overlapping line refund comparison',
        'idempotency_key': idempotency_key,
    }


def _replay_case(case_id, checkpoint):
    # Keep economics imports out of F04 test discovery.
    from reference.economics import EconomicsLocalError
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader, _credit_snapshot

    order_id, group_id = 'order-bundle', 'group-1'
    with _refund_bound_session() as (session, assets, credit, cases):
        same('refund_bound', cases[4]['case_id'])
        same(checkpoint, cases[4]['expected_result']['ok'])
        committed = cases[2]['expected_result']['ok']['settlement']
        claim_id = committed['claim']['claim_id']
        advance_id = checkpoint['credit']['views'][0]['advance_id']
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        before = _state(group, credit, advance_id, claim_id)
        same({key: checkpoint[key] for key in before}, before)

        arguments = _refund_arguments(assets, group, order_id, group_id, case_id)
        try:
            receipt = session.refund_lines(**arguments)
        except EconomicsLocalError as error:
            result = {'error': {'type': type(error).__name__, 'code': str(error)}}
        else:
            result = {'ok': receipt}

        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        after = _state(group, credit, advance_id, claim_id)
        restored = CreditMachine.restore(
            after['credit']['journal'],
            settlement_source=_CapturedSettlementReader({committed['settlement_id']: committed}),
        )
        same(after['credit'], _credit_snapshot(restored, [advance_id], claim_id))

        if case_id == 'overlap_refused' and 'error' in result:
            # Exercise eligibility in this session after capturing the refusal snapshot.
            follow_up = session.refund_lines(
                **_refund_arguments(assets, group, order_id, group_id, 'line_b_bound'))
            proposal = follow_up['proposal']
            same(['refund-line-b', 'PARTIAL', 'REQUESTER', ['line-b'], '2625'],
                 [follow_up['refundId'], follow_up['kind'], follow_up['bearer'],
                  proposal['lineIds'], proposal['customerRefund']['atoms']])

    return {
        'case_id': case_id,
        'checkpoint_ref': CHECKPOINT_REF,
        'request': {'operation': 'refund_lines', 'arguments': arguments},
        'expected_result': result,
        'before': before,
        'after': after,
    }


def _replay():
    predecessor = _predecessor()
    checkpoint = predecessor['cases'][4]['expected_result']['ok']
    return {
        'fixture_version': 'capital-overlapping-line-refunds/1',
        'fixture_kind': 'SYNTHETIC_OVERLAPPING_LINE_REFUNDS',
        'synthetic_only': True,
        'provenance': predecessor['provenance'],
        'source_pins': [*SOURCE_PINS, CHECKPOINT_PIN],
        'cases': [_replay_case(case_id, checkpoint) for case_id in REQUESTS],
    }


class CapitalOverlappingLineRefundTests(unittest.TestCase):
    def _assert_refusal(self, case):
        same({'error': {'type': 'EconomicsLocalError', 'code': 'LINE_ALREADY_REFUNDED:line-a'}},
             case['expected_result'])
        self.assertEqual(canonical(case['before']), canonical(case['after']), REFUSAL_ATOMICITY)
        after = case['after']
        claim = after['settlement']['claim']
        same(['line-a'], after['refundedLines'])
        same({'leg-1': 2409, 'leg-2': 1966}, after['refundReserved'])
        same(['REQUESTER', 4375, 4375, 0],
             [claim[key] for key in ('refund_bearer_policy', 'refund_face', 'refund_outstanding', 'refund_accepted')])

    def _assert_binding(self, case):
        receipt = case['expected_result']['ok']
        same(['refund-line-b', 'PARTIAL', 'REQUESTER', None, None, False, False],
             [receipt[key] for key in ('refundId', 'kind', 'bearer', 'effectId', 'reversal',
                                       'distributionBlocked', 'fundsExecuted')])
        proposal = receipt['proposal']
        same(['line-b'], proposal['lineIds'])
        same(['3000', {'sponsor-1': '375'}, '2625'],
             [proposal['grossReversed']['atoms'], proposal['discountBurdenReversal'],
              proposal['customerRefund']['atoms']])
        routes = {route['legId']: route['amount']['atoms'] for route in proposal['originalRoutes']}
        same({'leg-1': '1445', 'leg-2': '1180'}, routes)

        before, after = case['before'], case['after']
        before_claim, claim = before['settlement']['claim'], after['settlement']['claim']
        same(['REQUESTER', 7000, 7000, 0, False],
             [claim[key] for key in ('refund_bearer_policy', 'refund_face', 'refund_outstanding',
                                     'refund_accepted', 'fixture_reclassified')])
        same(int(proposal['customerRefund']['atoms']), claim['refund_face'] - before_claim['refund_face'])
        same(before_claim['obligations'], claim['obligations'])
        same(['line-a', 'line-b'], after['refundedLines'])
        same({'leg-1': 3854, 'leg-2': 3146}, after['refundReserved'])
        same({leg: int(atoms) for leg, atoms in routes.items()},
             {leg: total - before['refundReserved'][leg] for leg, total in after['refundReserved'].items()})

    def test_overlapping_line_refunds(self):
        actual = _replay()
        refused, bound = actual['cases']
        self._assert_refusal(refused)
        self._assert_binding(bound)
        for case in (refused, bound):
            with self.subTest(case=case['case_id']):
                credit = case['after']['credit']
                same(case['before']['credit'], credit)
                view, = credit['views']
                same([True, 8900, 6000, 0],
                     [view[key] for key in ('snapshot_frozen', 'open_face', 'outstanding_exposure', 'repaid_exposure')])
                same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in credit['journal']])
        same(actual, load(PACK))

    def test_refused_line_b_booking_fails(self):
        checkpoint = _predecessor()['cases'][4]['expected_result']['ok']
        genuine = _replay_case('overlap_refused', checkpoint)
        self._assert_refusal(genuine)
        altered = deepcopy(genuine)
        after = altered['after']
        after['refundedLines'].append('line-b')
        after['refundReserved']['leg-1'] += 1445
        after['refundReserved']['leg-2'] += 1180
        claim = after['settlement']['claim']
        claim['refund_face'] += 2625
        claim['refund_outstanding'] += 2625
        with self.assertRaisesRegex(AssertionError, REFUSAL_ATOMICITY):
            self._assert_refusal(altered)


if __name__ == '__main__':
    unittest.main()
