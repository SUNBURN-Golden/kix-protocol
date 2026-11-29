"""Replay the synthetic split capture through the public settlement and F04 APIs."""

import hashlib
from pathlib import Path
import unittest

from credit_fixture import decode_json
from credit_fsm import CreditMachine
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_split_capture_claim_vectors_v1.json'
CAPTURE_PLAN = 'reference/economics/fixtures/capture_plan.json'
CREDIT_INPUT = 'reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json'
SOURCE_PINS = [
    {'path': CAPTURE_PLAN, 'sha256': 'b22a68b126d176af881d31d79816b98f41da2aceb66981e6f97bddf748bb93b2'},
    {'path': CREDIT_INPUT, 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
]
CASES = (('second_unknown', 'UNKNOWN'), ('second_confirmed', 'CONFIRMED'))
GROUP_ID = 'group-1'
LEG_ID = 'leg-1'
EXPOSURE = ('drawn_exposure', 'repaid_exposure', 'outstanding_exposure')


def _settlement(snapshot, order_id):
    return snapshot['orders'][order_id]['groups'][GROUP_ID]['settlement']


def _replay(case_id, second_outcome, fixture, credit_input):
    from reference.economics import EconomicsLocalError, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, now_ms = fixture['orderId'], fixture['nowMs']
    first, second = fixture['captures']
    capture_steps, credit_steps = [], []
    with support.make_session() as session:
        line = support.krw_line('line-1', fixture['lineAtoms'])
        leg = support.krw_leg(LEG_ID, fixture['legAmount'])
        created = session.create_order(
            order_id, order_version=fixture['orderVersion'], scope=fixture['scope'],
            groups=[support.group([line], [leg], group_id=GROUP_ID)], now_ms=now_ms)
        same(False, created['fundsExecuted'])
        for capture, outcome in ((first, first['outcome']), (second, second_outcome)):
            capture_id = capture['captureId']
            admission = session.submit_capture(
                order_id, GROUP_ID, LEG_ID, capture_id, amount=capture['amount'],
                buyer=support.BUYER, nonce='nonce-' + capture_id, now_ms=now_ms)
            completion = session.complete_capture(
                capture_id, outcome=outcome, source_id='src-' + capture_id, now_ms=now_ms + 1)
            capture_steps.append({'admission': admission, 'completion': completion})

        credit = CreditMachine()
        same([], credit.export_journal())
        before_settle = session.view(order_id)
        try:
            settled = session.settle_group(
                order_id, GROUP_ID, movement_id='movement-split-capture',
                idempotency_key='settle-split-capture')
        except EconomicsLocalError as error:
            expected_result = {'error': {'type': type(error).__name__, 'code': str(error)}}
        else:
            expected_result = {'ok': settled}

        after_settle = session.view(order_id)
        if 'ok' in expected_result:
            settlement = _settlement(after_settle, order_id)
            settlement_id = settlement['settlement_id']
            reader = _CapturedSettlementReader({settlement_id: settlement})
            credit = CreditMachine(settlement_source=reader)
            advance = credit_input['advances'][0]
            advance_id = advance['advance_id']
            offer = credit.offer(
                advance_id, idempotency_key=advance_id + ':offer', face=settlement['claim'],
                amount=advance['amount'], beneficiary_role=credit_input['beneficiary_role'])
            approve = credit.approve(advance_id, idempotency_key=advance_id + ':approve')
            bind = credit.bind_settlement(
                advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
            draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])
            credit_steps = [{'step_id': op, 'result': {'ok': result}} for op, result in (
                ('offer', offer), ('approve', approve), ('bind_settlement', bind), ('draw', draw))]
            same(after_settle, session.view(order_id))
        credit_journal = credit.export_journal()

    return {'case_id': case_id, 'second_outcome': second_outcome, 'capture_steps': capture_steps,
            'before_settle': before_settle, 'expected_result': expected_result, 'after_settle': after_settle,
            'credit_steps': credit_steps, 'credit_journal': credit_journal}


def _assert_funds_flags(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in ('fundsExecuted', 'funds_executed'):
                same(False, child)
            else:
                _assert_funds_flags(child)
    elif isinstance(value, list):
        for item in value:
            _assert_funds_flags(item)


class CapitalSplitCaptureClaimTests(unittest.TestCase):
    def test_split_capture_claim(self):
        # Economics prepends sibling reference paths. Import it after F04 discovery.
        from reference.economics import support

        pack = load(PACK)
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])
        fixture = support.load_fixture('capture_plan.json')
        credit_input = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
        order_id = fixture['orderId']
        unknown, confirmed = cases = [_replay(*case, fixture, credit_input) for case in CASES]

        for case, totals in zip(cases, ([4000, 6000, 0], [10000, 0, 0]), strict=True):
            with self.subTest(case=case['case_id']):
                before, after = case['before_settle'], case['after_settle']
                captures = before['captures']
                same(captures, after['captures'])
                leg, = captures['legs']
                same([order_id, GROUP_ID, LEG_ID, 10000],
                     [leg[key] for key in ('orderId', 'groupId', 'legId', 'amount')])
                same(totals, [leg[key] for key in ('confirmed', 'open', 'remaining')])
                same(['cap-1', 'cap-2'], sorted(captures['captures']))
                same(['cap-1', 'cap-2'], sorted(captures['completions']))
                for row, capture_id, amount, outcome in zip(
                    case['capture_steps'], ('cap-1', 'cap-2'), (4000, 6000),
                    ('CONFIRMED', case['second_outcome']), strict=True,
                ):
                    admission, completion = row['admission'], row['completion']
                    stored = captures['captures'][capture_id]
                    same(['new_success', capture_id, 'intent-' + capture_id],
                         [admission[key] for key in ('outcome', 'captureId', 'intent_id')])
                    same(amount, stored['amount'])
                    same(admission['first_result'], stored['first_result'])
                    first = decode_json(stored['first_result'])
                    same([capture_id, str(amount), admission['intent_id'], False],
                         [first[key] for key in ('commandId', 'orderAmountU128', 'externalIntentId', 'fundsExecuted')])
                    same('completed', completion['outcome'])
                    same({'captureId': capture_id, 'outcome': outcome,
                          'sourceId': 'src-' + capture_id, 'nowMs': fixture['nowMs'] + 1},
                         completion['completion'])
                    same(completion['completion'], captures['completions'][capture_id])
                    same('SYNTHETIC_REFERENCE', admission['evidenceClass'])
                    same('SYNTHETIC_REFERENCE', completion['evidenceClass'])

                same('SYNTHETIC_REFERENCE', before['evidenceClass'])
                settlement = _settlement(before, order_id)
                same(['MOCK_SETTLEMENT_ONLY', 'AUTHORIZED', None],
                     [settlement[key] for key in ('provenance', 'phase', 'claim')])
                _assert_funds_flags(case)

        same(unknown['capture_steps'][0], confirmed['capture_steps'][0])
        same(unknown['capture_steps'][1]['admission'], confirmed['capture_steps'][1]['admission'])
        same(unknown['before_settle']['captures']['captures'], confirmed['before_settle']['captures']['captures'])
        same({'error': {'type': 'EconomicsLocalError', 'code': 'CAPTURES_INCOMPLETE'}}, unknown['expected_result'])
        same(unknown['before_settle'], unknown['after_settle'])
        same([], unknown['credit_steps'])
        same([], unknown['credit_journal'])

        settlement = _settlement(confirmed['after_settle'], order_id)
        same(settlement, confirmed['expected_result']['ok']['settlement'])
        claim = settlement['claim']
        same(['COMMITTED', 'KRW', 10000], [settlement[key] for key in ('phase', 'currency', 'gross')])
        same(['MOCK_SETTLEMENT_ONLY', settlement['settlement_id'], 'KRW', 10000],
             [claim[key] for key in ('provenance', 'claim_id', 'currency', 'gross')])
        journal = confirmed['credit_journal']
        operations = ['offer', 'approve', 'bind_settlement', 'draw']
        same(operations, [entry['op'] for entry in journal])
        same(claim, journal[0]['body']['face'])
        same(settlement['settlement_id'], journal[2]['body']['settlement_id'])
        same(operations, [step['step_id'] for step in confirmed['credit_steps']])
        offer, approve, bind, draw = [step['result']['ok']['credit'] for step in confirmed['credit_steps']]
        for view in (offer, approve, bind):
            same([False, None, False], [view[key] for key in (
                'snapshot_frozen', 'note_status', 'mock_settlement_commit_observed')])
            same([0, 0, 0], [view[key] for key in EXPOSURE])
        same(settlement['settlement_id'], bind['settlement_id'])
        same(['MOCK_CREDIT_F04_ONLY', 'DRAWN', 'NOTED', True, True, 'MOCK_COMMIT_OBSERVED'],
             [draw[key] for key in ('provenance', 'phase', 'note_status', 'snapshot_frozen',
                                    'mock_settlement_commit_observed', 'settlement_gate')])
        same([6000, 0, 6000], [draw[key] for key in EXPOSURE])
        same({
            'fixture_version': 'capital-split-capture-claim/1',
            'fixture_kind': 'SYNTHETIC_SPLIT_CAPTURE_CLAIM',
            'synthetic_only': True,
            'provenance': {'economics': 'SYNTHETIC_REFERENCE', 'settlement': 'MOCK_SETTLEMENT_ONLY',
                           'credit': 'MOCK_CREDIT_F04_ONLY'},
            'source_pins': SOURCE_PINS,
            'cases': cases,
        }, pack)


if __name__ == '__main__':
    unittest.main()
