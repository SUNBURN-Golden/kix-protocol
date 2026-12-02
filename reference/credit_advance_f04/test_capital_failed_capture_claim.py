"""Replay a retained FAILED capture through replacement, settlement and F04."""

import copy
import hashlib
import unittest

from credit_fixture import decode_json
from credit_fsm import CreditMachine
from test_capital_operation_replay_vectors import load, same
from test_capital_split_capture_claim import (
    CREDIT_INPUT, EXPOSURE, GROUP_ID, LEG_ID, ROOT,
    PACK as SPLIT_PACK, SOURCE_PINS as SPLIT_SOURCE_PINS,
    _assert_funds_flags, _settlement,
)


PACK = SPLIT_PACK.with_name('capital_failed_capture_claim_vectors_v1.json')
PARENT = SPLIT_PACK.relative_to(ROOT).as_posix()
UNKNOWN_REF = PARENT + '#/cases/0'
SOURCE_PINS = [
    *SPLIT_SOURCE_PINS,
    {'path': PARENT, 'sha256': '70f2cfd9a4d8bedf4890dbfdddfc3a66a9b90509219eca1805c9e6c3d22f3161'},
]
REPLACEMENT = 'cap-2-replacement'


def _replay():
    # Defer the sibling reference imports until after F04 test discovery.
    from reference.economics import EconomicsLocalError, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    fixture = support.load_fixture('capture_plan.json')
    credit_input = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    order_id, now_ms = fixture['orderId'], fixture['nowMs']
    first, second = fixture['captures']

    with support.make_session() as session:
        def record_capture(capture_id, amount, outcome, submitted_ms):
            admission = session.submit_capture(
                order_id, GROUP_ID, LEG_ID, capture_id, amount=amount,
                buyer=support.BUYER, nonce='nonce-' + capture_id, now_ms=submitted_ms)
            completion = session.complete_capture(
                capture_id, outcome=outcome, source_id='src-' + capture_id, now_ms=submitted_ms + 1)
            return {'admission': admission, 'completion': completion}

        line = support.krw_line('line-1', fixture['lineAtoms'])
        leg = support.krw_leg(LEG_ID, fixture['legAmount'])
        created = session.create_order(
            order_id, order_version=fixture['orderVersion'], scope=fixture['scope'],
            groups=[support.group([line], [leg], group_id=GROUP_ID)], now_ms=now_ms)
        same(False, created['fundsExecuted'])
        initial_steps = [
            record_capture(first['captureId'], first['amount'], first['outcome'], now_ms),
            record_capture(second['captureId'], second['amount'], 'FAILED', now_ms),
        ]
        before_failure = session.view(order_id)
        try:
            session.settle_group(order_id, GROUP_ID, movement_id='movement-split-capture',
                                 idempotency_key='settle-split-capture')
        except EconomicsLocalError as error:
            refusal = {'error': {'type': type(error).__name__, 'code': str(error)}}
        else:
            raise AssertionError('settlement accepted an incomplete capture leg')
        failed = {
            'case_id': 'second_failed', 'capture_steps': initial_steps,
            'before_settle': before_failure, 'expected_result': refusal,
            'after_settle': session.view(order_id),
            'credit_steps': [], 'credit_journal': CreditMachine().export_journal(),
        }
        _assert_incomplete(failed, order_id)

        replacement = record_capture(REPLACEMENT, second['amount'], 'CONFIRMED', now_ms + 2)
        before_settle = session.view(order_id)
        settled = session.settle_group(order_id, GROUP_ID, movement_id='movement-split-capture',
                                       idempotency_key='settle-split-capture')
        after_settle = session.view(order_id)
        settlement = _settlement(after_settle, order_id)
        settlement_id = settlement['settlement_id']
        credit = CreditMachine(settlement_source=_CapturedSettlementReader({settlement_id: settlement}))
        advance = credit_input['advances'][0]
        advance_id = advance['advance_id']
        offer = credit.offer(
            advance_id, idempotency_key=advance_id + ':offer', face=settlement['claim'],
            amount=advance['amount'], beneficiary_role=credit_input['beneficiary_role'])
        approve = credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        bind = credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind',
                                      settlement_id=settlement_id)
        draw = credit.draw(advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id'])
        same(after_settle, session.view(order_id))
        confirmed = {
            'case_id': 'replacement_confirmed', 'capture_steps': [*initial_steps, replacement],
            'before_settle': before_settle, 'expected_result': {'ok': settled}, 'after_settle': after_settle,
            'credit_steps': [{'step_id': op, 'result': {'ok': result}} for op, result in (
                ('offer', offer), ('approve', approve), ('bind_settlement', bind), ('draw', draw))],
            'credit_journal': credit.export_journal(),
        }

    return [failed, confirmed]


def _assert_confirmed_from_completions(captures):
    """Check the single public leg against its admitted, confirmed captures."""
    leg, = captures['legs']
    admitted = captures['captures']
    confirmed = sum(admitted[capture_id]['amount'] for capture_id, record in captures['completions'].items()
                    if record['outcome'] == 'CONFIRMED' and admitted[capture_id]['outcome'] == 'new_success')
    if leg['confirmed'] != confirmed:
        raise AssertionError(f'confirmed amount {leg["confirmed"]} differs from CONFIRMED completions {confirmed}')


def _assert_incomplete(case, order_id):
    same({'error': {'type': 'EconomicsLocalError', 'code': 'CAPTURES_INCOMPLETE'}}, case['expected_result'])
    same(case['before_settle'], case['after_settle'])
    same([], case['credit_steps'])
    same([], case['credit_journal'])
    settlement = _settlement(case['before_settle'], order_id)
    same(['MOCK_SETTLEMENT_ONLY', 'AUTHORIZED', None],
         [settlement[key] for key in ('provenance', 'phase', 'claim')])


class CapitalFailedCaptureClaimTests(unittest.TestCase):
    def test_failed_capture_claim(self):
        pack = load(PACK)
        same(SOURCE_PINS, pack['source_pins'])
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'], pin['path'])

        source, position = pack['unknown_ref'].split('#/cases/')
        same([PARENT, '0'], [source, position])
        unknown = load(ROOT / source)['cases'][int(position)]
        same('second_unknown', unknown['case_id'])
        failed, confirmed = cases = _replay()
        order_id = 'order-capture'

        for case, totals in ((failed, [4000, 0, 6000]), (unknown, [4000, 6000, 0]),
                             (confirmed, [10000, 0, 0])):
            with self.subTest(case=case['case_id']):
                before, after = case['before_settle'], case['after_settle']
                captures = before['captures']
                _assert_confirmed_from_completions(captures)
                same(captures, after['captures'])
                leg, = captures['legs']
                same([order_id, GROUP_ID, LEG_ID, 10000],
                     [leg[key] for key in ('orderId', 'groupId', 'legId', 'amount')])
                same(totals, [leg[key] for key in ('confirmed', 'open', 'remaining')])
                same('SYNTHETIC_REFERENCE', before['evidenceClass'])
                _assert_funds_flags(case)

        _assert_incomplete(unknown, order_id)
        failed_view = failed['before_settle']['captures']
        unknown_view = unknown['before_settle']['captures']
        same(unknown['capture_steps'][0], failed['capture_steps'][0])
        same(unknown['capture_steps'][1]['admission'], failed['capture_steps'][1]['admission'])
        same(['cap-1', 'cap-2'], sorted(failed_view['captures']))
        same(unknown_view['captures'], failed_view['captures'])
        unknown_completion = unknown_view['completions']['cap-2']
        same({'captureId': 'cap-2', 'outcome': 'UNKNOWN', 'sourceId': 'src-cap-2', 'nowMs': 1001},
             unknown_completion)
        failure = {**unknown_completion, 'outcome': 'FAILED'}
        same({**unknown_view['completions'], 'cap-2': failure}, failed_view['completions'])
        failed_receipt = failed['capture_steps'][1]['completion']
        same(['completed', failure], [failed_receipt['outcome'], failed_receipt['completion']])

        before = confirmed['before_settle']
        same(_settlement(failed['after_settle'], order_id), _settlement(before, order_id))
        same(failed['capture_steps'], confirmed['capture_steps'][:2])
        replacement = confirmed['capture_steps'][2]
        admission, completion = replacement['admission'], replacement['completion']
        same(['new_success', REPLACEMENT, 'intent-' + REPLACEMENT],
             [admission[key] for key in ('outcome', 'captureId', 'intent_id')])
        self.assertNotEqual(failed['capture_steps'][1]['admission']['intent_id'], admission['intent_id'])
        first_result = decode_json(admission['first_result'])
        same([REPLACEMENT, '6000', admission['intent_id'], False],
             [first_result[key] for key in ('commandId', 'orderAmountU128', 'externalIntentId', 'fundsExecuted')])
        replacement_record = {'captureId': REPLACEMENT, 'outcome': 'CONFIRMED',
                              'sourceId': 'src-' + REPLACEMENT, 'nowMs': 1003}
        same(['completed', replacement_record], [completion['outcome'], completion['completion']])
        captures = before['captures']
        stored_replacement = captures['captures'][REPLACEMENT]
        same([6000, admission['first_result']], [stored_replacement['amount'], stored_replacement['first_result']])
        same({**failed_view['captures'], REPLACEMENT: stored_replacement}, captures['captures'])
        same({**failed_view['completions'], REPLACEMENT: replacement_record}, captures['completions'])

        after = confirmed['after_settle']
        settlement = _settlement(after, order_id)
        same(settlement, confirmed['expected_result']['ok']['settlement'])
        claim = settlement['claim']
        claims = [group['settlement']['claim'] for order in after['orders'].values()
                  for group in order['groups'].values() if group['settlement']['claim'] is not None]
        same([claim], claims)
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
        same(['MOCK_CREDIT_F04_ONLY', 'advance-p-1', 'draw-p-1', 'DRAWN', 'NOTED', True, True,
              'MOCK_COMMIT_OBSERVED', claim['claim_id'], settlement['settlement_id'], 10000, False],
             [draw[key] for key in ('provenance', 'advance_id', 'draw_id', 'phase', 'note_status', 'snapshot_frozen',
                                    'mock_settlement_commit_observed', 'settlement_gate', 'claim_id',
                                    'settlement_id', 'open_face', 'funds_executed')])
        same([6000, 0, 6000], [draw[key] for key in EXPOSURE])
        same({
            'fixture_version': 'capital-failed-capture-claim/1',
            'fixture_kind': 'SYNTHETIC_FAILED_CAPTURE_CLAIM', 'synthetic_only': True,
            'provenance': {'economics': 'SYNTHETIC_REFERENCE', 'settlement': 'MOCK_SETTLEMENT_ONLY',
                           'credit': 'MOCK_CREDIT_F04_ONLY'},
            'source_pins': SOURCE_PINS, 'unknown_ref': UNKNOWN_REF, 'cases': cases,
        }, pack)

    def test_counting_failed_capture_is_rejected(self):
        failed = copy.deepcopy(load(PACK)['cases'][0])
        captures = failed['before_settle']['captures']
        _assert_confirmed_from_completions(captures)
        leg, = captures['legs']
        failed_amount = captures['captures']['cap-2']['amount']
        leg['confirmed'] += failed_amount
        leg['remaining'] -= failed_amount
        with self.assertRaisesRegex(AssertionError, 'confirmed amount 10000 differs from CONFIRMED completions 4000'):
            _assert_confirmed_from_completions(captures)


if __name__ == '__main__':
    unittest.main()
