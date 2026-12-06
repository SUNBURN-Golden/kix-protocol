"""Trace one synthetic discounted bundle from quote to refund and frozen F04 exposure."""

from contextlib import contextmanager
from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

from credit_fixture import decode_json
from credit_fsm import CreditMachine
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_discounted_line_refund_vectors_v1.json'
BUNDLE = 'reference/economics/fixtures/bundle_order.json'
CREDIT_INPUT = 'reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json'
SOURCE_PINS = [
    {'path': BUNDLE, 'sha256': '48171a8c2a9241c136d6559c0fcc02fd004fe36ad105b802a8950c12463469e6'},
    {'path': CREDIT_INPUT, 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
]
REFUND_CONSERVATION = 'customerRefund + sponsor reversal must equal grossReversed'


@contextmanager
def _drawn_session(bundle_input=None):
    """Keep the discounted bundle session open at the draw checkpoint."""
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader, _credit_snapshot

    fixture = support.load_fixture(Path(BUNDLE).name) if bundle_input is None else bundle_input
    credit_input = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    advance = credit_input['advances'][0]
    order_id, now_ms = fixture['orderId'], fixture['nowMs']
    bundle, = fixture['groups']
    group_id, advance_id = bundle['groupId'], advance['advance_id']
    assets = support.make_assets()

    with support.make_session(assets=assets) as session:
        session.create_order(order_id, order_version=fixture['orderVersion'], scope=fixture['scope'],
                             groups=fixture['groups'], now_ms=now_ms)
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        quote, plan = group['quote'], group['plan']
        quoted = {'quote': quote, 'plan': plan}

        amounts = {leg['legId']: int(leg['amount']['atoms']) for leg in bundle['legs']}
        submissions = [support.capture_and_confirm(
            session, order_id, group_id, leg_id, capture_id, amounts[leg_id],
            buyer=bundle['buyer'], now_ms=now_ms)
            for leg_id, capture_id in (('leg-1', 'cap-1'), ('leg-2', 'cap-2'))]
        captures = session.view(order_id)['captures']
        confirmed = {'submissions': submissions, 'legs': captures['legs'],
                     'completions': captures['completions']}

        committed = support.settle(session, order_id, group_id)
        settlement = session.view(order_id)['orders'][order_id]['groups'][group_id]['settlement']
        same(committed['settlement'], settlement)
        claim = settlement['claim']
        settlement_id, claim_id = settlement['settlement_id'], claim['claim_id']

        credit = CreditMachine(settlement_source=_CapturedSettlementReader({settlement_id: settlement}))
        credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=claim,
                     amount=advance['amount'], beneficiary_role=credit_input['beneficiary_role'])
        credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
        draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])
        drawn = {'receipt': draw, 'credit': _credit_snapshot(credit, [advance_id], claim_id)}
        cases = [{'case_id': case_id, 'expected_result': {'ok': result}} for case_id, result in (
            ('quoted', quoted), ('captures_confirmed', confirmed), ('committed', committed), ('drawn', drawn),
        )]
        yield session, assets, credit, (order_id, group_id), cases


@contextmanager
def _refund_bound_session(bundle_input=None):
    """Keep the discounted bundle session open at the first refund binding."""
    from reference.economics import quotes, support
    from test_economics_credit_consumer_vectors import _credit_snapshot

    with _drawn_session(bundle_input) as (session, assets, credit, (order_id, group_id), cases):
        settlement = cases[2]['expected_result']['ok']['settlement']
        claim_id = settlement['claim']['claim_id']
        advance_id = cases[3]['expected_result']['ok']['receipt']['credit']['advance_id']
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        same(settlement, group['settlement'])
        line_ids = ['line-a']
        proposal = quotes.propose_line_refund(
            assets, group['quote'], group['plan'], line_ids, group['plan']['planHash'])
        receipt = session.refund_lines(
            order_id, group_id, line_ids=line_ids, refund_id='refund-line-a',
            authorization=support.authorization(proposal), refund_policy_ref='refund-1',
            reason='synthetic discounted line refund', idempotency_key='refund-line-a')
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        refund_bound = {
            'proposal': proposal, 'receipt': receipt, 'settlement': group['settlement'],
            'refundedLines': group['refundedLines'], 'refundReserved': group['refundReserved'],
            'credit': _credit_snapshot(credit, [advance_id], claim_id),
        }
        cases.append({'case_id': 'refund_bound', 'expected_result': {'ok': refund_bound}})
        yield session, assets, credit, cases


def _replay():
    with _refund_bound_session() as (_, _, _, cases):
        return cases


class CapitalDiscountedLineRefundTests(unittest.TestCase):
    def _assert_refund_arithmetic(self, checkpoint):
        proposal = checkpoint['proposal']
        customer = int(proposal['customerRefund']['atoms'])
        sponsor = int(proposal['discountBurdenReversal']['sponsor-1'])
        self.assertEqual(customer + sponsor, int(proposal['grossReversed']['atoms']), REFUND_CONSERVATION)

    def test_discounted_line_refund(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])
        cases = _replay()
        quoted, confirmed, committed, drawn, bound = [case['expected_result']['ok'] for case in cases]
        self._assert_refund_arithmetic(bound)

        quote, plan = quoted['quote'], quoted['plan']
        totals = quote['totals']
        same({'grossAtoms': '10000', 'discountAtoms': '1100', 'payableAtoms': '8900'}, totals)
        self.assertEqual(int(totals['grossAtoms']) - int(totals['discountAtoms']), int(totals['payableAtoms']))
        same(quote['quoteHash'], plan['quoteHash'])

        same(['cap-1', 'cap-2'], sorted(confirmed['completions']))
        for leg, submission, leg_id, capture_id, amount in zip(
            confirmed['legs'], confirmed['submissions'], ('leg-1', 'leg-2'), ('cap-1', 'cap-2'),
            (4900, 4000), strict=True,
        ):
            same(['order-bundle', 'group-1', leg_id, amount, amount, 0, 0],
                 [leg[key] for key in ('orderId', 'groupId', 'legId', 'amount', 'confirmed', 'open', 'remaining')])
            same(['new_success', capture_id, False],
                 [submission[key] for key in ('outcome', 'captureId', 'fundsExecuted')])
            first = decode_json(submission['first_result'])
            same([capture_id, str(amount), 'order-bundle:group-1:' + leg_id],
                 [first[key] for key in ('commandId', 'orderAmountU128', 'showId')])
            same({'captureId': capture_id, 'outcome': 'CONFIRMED', 'sourceId': 'src-' + capture_id, 'nowMs': 1001},
                 confirmed['completions'][capture_id])

        settlement = committed['settlement']
        claim = settlement['claim']
        same(['MOCK_SETTLEMENT_ONLY', 'COMMITTED', 'KRW', 8900, False],
             [settlement[key] for key in ('provenance', 'phase', 'currency', 'gross', 'funds_executed')])
        same([settlement['settlement_id'], settlement['trade_id'], 'KRW', 8900, 8900, 0, 0],
             [claim[key] for key in ('claim_id', 'trade_id', 'currency', 'gross', 'confirmed_cash',
                                     'distributed_cash', 'refund_face')])
        same(int(totals['payableAtoms']), claim['gross'])
        same(sum(leg['confirmed'] for leg in confirmed['legs']), claim['gross'])
        allocations = {row['payee']: row['amount'] for row in committed['allocations']}
        same({'organizer-1': 8633, 'platform': 267}, allocations)
        same(allocations, {row['payee']: row['face'] for row in claim['obligations']})
        same(claim['gross'], sum(allocations.values()))

        proposal = bound['proposal']
        same(['line-a'], proposal['lineIds'])
        line_a, = [line for line in quote['lines'] if line['lineId'] == 'line-a']
        same(['5000', '625', '4375'], [line_a[key] for key in ('grossAtoms', 'discountAtoms', 'payableAtoms')])
        same([line_a['grossAtoms'], {'sponsor-1': line_a['discountAtoms']}, line_a['payableAtoms']],
             [proposal['grossReversed']['atoms'], proposal['discountBurdenReversal'],
              proposal['customerRefund']['atoms']])
        same([quote['quoteHash'], plan['planHash']], [proposal['quoteHash'], proposal['planHash']])
        same(quote['asset'], proposal['customerRefund']['asset'])
        same(quote['asset'], proposal['grossReversed']['asset'])
        routes = {route['legId']: route['amount']['atoms'] for route in proposal['originalRoutes']}
        same({'leg-1': '2409', 'leg-2': '1966'}, routes)
        same({leg_id: int(atoms) for leg_id, atoms in routes.items()}, bound['refundReserved'])
        same(int(proposal['customerRefund']['atoms']), sum(bound['refundReserved'].values()))
        same(['line-a'], bound['refundedLines'])
        same([proposal, 'PARTIAL', 'REQUESTER', False, None, False],
             [bound['receipt'][key] for key in ('proposal', 'kind', 'bearer', 'distributionBlocked',
                                                'effectId', 'fundsExecuted')])
        same([settlement[key] for key in ('settlement_id', 'trade_id', 'currency', 'phase')],
             [bound['settlement'][key] for key in ('settlement_id', 'trade_id', 'currency', 'phase')])
        fresh_claim = bound['settlement']['claim']
        for key in ('claim_id', 'trade_id', 'currency', 'gross', 'confirmed_cash', 'obligations'):
            same(claim[key], fresh_claim[key])
        same(['REQUESTER', 4375, 4375, 0, False, False],
             [fresh_claim[key] for key in ('refund_bearer_policy', 'refund_face', 'refund_outstanding',
                                           'refund_accepted', 'distribution_blocked', 'fixture_reclassified')])

        self._assert_frozen_credit(drawn, bound, settlement)
        same({
            'fixture_version': 'capital-discounted-line-refund/1',
            'fixture_kind': 'SYNTHETIC_DISCOUNTED_LINE_REFUND',
            'synthetic_only': True,
            'provenance': {'economics': 'SYNTHETIC_REFERENCE', 'settlement': 'MOCK_SETTLEMENT_ONLY',
                           'credit': 'MOCK_CREDIT_F04_ONLY'},
            'source_pins': SOURCE_PINS,
            'cases': cases,
        }, load(PACK))

    def _assert_frozen_credit(self, drawn, bound, settlement):
        claim = settlement['claim']
        same(drawn['credit'], bound['credit'])
        for snapshot in (drawn['credit'], bound['credit']):
            view, = snapshot['views']
            for row in (view, snapshot['claim']):
                same([claim['claim_id'], claim['trade_id'], 'KRW', True, 8900, 6000, 2900],
                     [row[key] for key in ('claim_id', 'trade_id', 'currency', 'snapshot_frozen',
                                           'open_face', 'reserved_open', 'residual_unreserved')])
            same(['advance-p-1', 'draw-p-1', settlement['settlement_id'], 'DRAWN', True, 6000, 0, 6000, False],
                 [view[key] for key in ('advance_id', 'draw_id', 'settlement_id', 'phase',
                                        'mock_settlement_commit_observed', 'drawn_exposure',
                                        'repaid_exposure', 'outstanding_exposure', 'funds_executed')])
        same(drawn['credit']['views'][0], drawn['receipt']['credit'])
        journal = drawn['credit']['journal']
        same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
        same(claim, journal[0]['body']['face'])
        same(settlement['settlement_id'], journal[2]['body']['settlement_id'])

    def test_gross_substitution_fails(self):
        genuine = _replay()[-1]['expected_result']['ok']
        self._assert_refund_arithmetic(genuine)
        altered = deepcopy(genuine)
        altered['proposal']['customerRefund']['atoms'] = '5000'
        with self.assertRaisesRegex(AssertionError, r'customerRefund \+ sponsor reversal must equal grossReversed'):
            self._assert_refund_arithmetic(altered)


if __name__ == '__main__':
    unittest.main()
