"""Matched synthetic histories isolate a refused capture before settlement."""

from copy import deepcopy
import hashlib
from pathlib import Path
import unittest

import capital_exposure_mutation_provenance_support as exposure
import capital_frozen_claim_invariant_support as frozen
from credit_fixture import decode_json
from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_split_capture_claim import (
    CREDIT_INPUT, EXPOSURE, GROUP_ID, LEG_ID, ROOT, SOURCE_PINS, _assert_funds_flags, _settlement,
)

PACK = Path(__file__).with_name('fixtures') / 'capital_overcapture_claim_isolation_vectors_v1.json'
PACK_ID = 'capital-overcapture-claim-isolation'
OPS = ['offer', 'approve', 'bind_settlement', 'draw']


def _inputs():
    # Defer Economics imports until F04 discovery has finished.
    from reference.economics import support

    plan = support.load_fixture('capture_plan.json')
    scenario = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    advance = scenario['advances'][0]
    line = support.krw_line('line-1', plan['lineAtoms'])
    leg = support.krw_leg(LEG_ID, plan['legAmount'])
    return {
        'order_id': plan['orderId'], 'order_version': plan['orderVersion'],
        'scope': plan['scope'], 'now_ms': plan['nowMs'],
        'group': support.group([line], [leg], group_id=GROUP_ID),
        'leg_id': LEG_ID, 'captures': plan['captures'], 'excess': plan['overCapture'],
        'nonces': {c['captureId']: 'nonce-' + c['captureId']
                   for c in [*plan['captures'], plan['overCapture']]},
        'sources': {c['captureId']: 'src-' + c['captureId'] for c in plan['captures']},
        'completion_ms': plan['nowMs'] + 1,
        'settlement': {'movement_id': 'movement-split-capture',
                       'idempotency_key': 'settle-split-capture'},
        'advance': advance, 'beneficiary_role': scenario['beneficiary_role'],
        'keys': {op: advance['advance_id'] + ':' + ('bind' if op == 'bind_settlement' else op)
                 for op in OPS},
    }


def _replay(inputs, attempt):
    from reference.economics import EconomicsLocalError, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader, _credit_snapshot

    order, now = inputs['order_id'], inputs['now_ms']
    group = inputs['group']
    group_id = group['groupId']
    steps = []
    with support.make_session() as session:
        created = session.create_order(order, order_version=inputs['order_version'],
                                       scope=inputs['scope'], groups=[group], now_ms=now)
        same(False, created['fundsExecuted'])

        def submit(request):
            cid = request['captureId']
            return session.submit_capture(order, group_id, inputs['leg_id'], cid,
                                          amount=request['amount'], buyer=group['buyer'],
                                          nonce=inputs['nonces'][cid], now_ms=now)

        for capture in inputs['captures']:
            cid = capture['captureId']
            admission = submit(capture)
            completion = session.complete_capture(cid, outcome=capture['outcome'],
                                                  source_id=inputs['sources'][cid],
                                                  now_ms=inputs['completion_ms'])
            steps.append({'admission': admission, 'completion': completion})

        before = session.view(order)
        result = None
        if attempt:
            try:
                submit(inputs['excess'])
            except EconomicsLocalError as error:
                result = {'error': {'type': type(error).__name__, 'code': str(error)}}
            else:
                raise AssertionError('excess capture admitted')
        ready = session.view(order)
        settled = session.settle_group(order, group_id, **inputs['settlement'])
        after = session.view(order)
        settlement = settled['settlement']
        sid = settlement['settlement_id']
        reader = _CapturedSettlementReader({sid: settlement})
        credit = CreditMachine(settlement_source=reader)
        advance, keys = inputs['advance'], inputs['keys']
        aid = advance['advance_id']
        results = [
            credit.offer(aid, idempotency_key=keys['offer'], face=settlement['claim'],
                         amount=advance['amount'], beneficiary_role=inputs['beneficiary_role']),
            credit.approve(aid, idempotency_key=keys['approve']),
            credit.bind_settlement(aid, idempotency_key=keys['bind_settlement'], settlement_id=sid),
            credit.draw(aid, idempotency_key=keys['draw'], draw_id=advance['draw_id']),
        ]
        snapshot = _credit_snapshot(credit, [aid], settlement['claim']['claim_id'])
        same(after, session.view(order))

    return {
        'case_id': 'confirmed_then_over_capture' if attempt else 'confirmed_only',
        'capture_steps': steps, 'before_attempt': before, 'attempt_result': result,
        'before_settle': ready, 'settlement_result': {'ok': settled}, 'after_settle': after,
        'credit_steps': [{'step_id': op, 'result': {'ok': row}}
                         for op, row in zip(OPS, results, strict=True)],
        'after_credit': snapshot,
    }


def _pack():
    inputs = _inputs()
    return {
        'fixture_version': PACK_ID + '/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_OVERCAPTURE_CLAIM_ISOLATION',
        'synthetic_only': True,
        'provenance': {'economics': 'SYNTHETIC_REFERENCE', 'settlement': 'MOCK_SETTLEMENT_ONLY',
                       'credit': 'MOCK_CREDIT_F04_ONLY'},
        'source_pins': SOURCE_PINS, 'inputs': inputs,
        'cases': [_replay(deepcopy(inputs), attempt) for attempt in (False, True)],
    }


def _check_amounts(case):
    """Compute eligibility from confirmed records, independently of the golden file."""
    ledger = case['before_settle']['captures']
    eligible = sum(ledger['captures'][cid]['amount'] for cid, row in ledger['completions'].items()
                   if row['outcome'] == 'CONFIRMED')
    same(10000, eligible)
    settlement = case['settlement_result']['ok']['settlement']
    same(eligible, settlement['gross'])
    same(eligible, settlement['claim']['gross'])
    snapshot = case['after_credit']
    view, = snapshot['views']
    drawn, repaid, outstanding = [view[key] for key in EXPOSURE]
    same([6000, 0, 6000], [drawn, repaid, outstanding])
    same(drawn - repaid, outstanding)
    for scope in (snapshot['claim'], view):
        same(eligible, scope['open_face'])
        same(drawn, scope['reserved_open'])
        same(eligible - drawn, scope['residual_unreserved'])


class CapitalOvercaptureClaimIsolationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = _pack()
        cls.baseline, cls.refused = cls.pack['cases']

    def test_vector_pack_replays_exactly(self):
        for pin in SOURCE_PINS:
            self.assertEqual(pin['sha256'], hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest())
        self.assertEqual(canonical(self.pack), PACK.read_bytes())
        _assert_funds_flags(self.pack)

    def test_refusal_preserves_capture_state(self):
        same({'captureId': 'cap-3', 'amount': 1}, self.pack['inputs']['excess'])
        same(None, self.baseline['attempt_result'])
        same({'error': {'type': 'EconomicsLocalError', 'code': 'OVER_CAPTURE'}},
             self.refused['attempt_result'])
        for case in self.pack['cases']:
            before = case['before_attempt']
            same('SYNTHETIC_REFERENCE', before['evidenceClass'])
            same(before, case['before_settle'])
            ledger = before['captures']
            same(ledger, case['after_settle']['captures'])
            leg, = ledger['legs']
            same([10000, 10000, 0, 0], [leg[k] for k in ('amount', 'confirmed', 'open', 'remaining')])
            for key in ('captures', 'completions'):
                same(['cap-1', 'cap-2'], sorted(ledger[key]))
            for step, cid, amount in zip(case['capture_steps'], ('cap-1', 'cap-2'), (4000, 6000), strict=True):
                admission, completion = step['admission'], step['completion']
                stored = ledger['captures'][cid]
                same(['new_success', cid, 'intent-' + cid],
                     [admission[k] for k in ('outcome', 'captureId', 'intent_id')])
                same(amount, stored['amount'])
                same(admission['first_result'], stored['first_result'])
                first = decode_json(stored['first_result'])
                _assert_funds_flags(first)
                same([cid, str(amount), admission['intent_id'], False],
                     [first[k] for k in ('commandId', 'orderAmountU128', 'externalIntentId', 'fundsExecuted')])
                same('completed', completion['outcome'])
                same({'captureId': cid, 'outcome': 'CONFIRMED', 'sourceId': 'src-' + cid,
                      'nowMs': self.pack['inputs']['now_ms'] + 1}, completion['completion'])
                same(completion['completion'], ledger['completions'][cid])

    def test_matched_settlement_and_frozen_credit(self):
        for key in ('capture_steps', 'before_attempt', 'before_settle', 'settlement_result',
                    'after_settle', 'credit_steps', 'after_credit'):
            with self.subTest(checkpoint=key):
                same(self.baseline[key], self.refused[key])
        for case in self.pack['cases']:
            _check_amounts(case)
            order = self.pack['inputs']['order_id']
            same('AUTHORIZED', _settlement(case['before_settle'], order)['phase'])
            settlement = _settlement(case['after_settle'], order)
            same(settlement, case['settlement_result']['ok']['settlement'])
            same(['MOCK_SETTLEMENT_ONLY', 'COMMITTED', 'KRW'],
                 [settlement[k] for k in ('provenance', 'phase', 'currency')])
            sid = settlement['settlement_id']
            face = settlement['claim']
            same([sid, 'KRW', 'MOCK_SETTLEMENT_ONLY'], [face[k] for k in ('claim_id', 'currency', 'provenance')])
            snapshot = case['after_credit']
            journal = snapshot['journal']
            same(OPS, [entry['op'] for entry in journal])
            same(face, journal[0]['body']['face'])
            same(sid, journal[2]['body']['settlement_id'])
            view, = snapshot['views']
            same(view, case['credit_steps'][-1]['result']['ok']['credit'])
            same(['MOCK_CREDIT_F04_ONLY', 'DRAWN', 'NOTED', 'MOCK_COMMIT_OBSERVED', True, sid, False],
                 [view[k] for k in ('provenance', 'phase', 'note_status', 'settlement_gate',
                                    'mock_settlement_commit_observed', 'settlement_id', 'funds_executed')])
            for scope in (view, snapshot['claim']):
                same([sid, face['trade_id'], True], [scope[k] for k in ('claim_id', 'trade_id', 'snapshot_frozen')])

    def test_refused_amount_contamination_rejected(self):
        excess = self.pack['inputs']['excess']['amount']
        for target in ('settlement', 'claim', 'advance'):
            with self.subTest(target=target):
                case = deepcopy(self.refused)
                if target == 'settlement':
                    case['settlement_result']['ok']['settlement']['gross'] += excess
                else:
                    snapshot = case['after_credit']
                    scope = snapshot['claim'] if target == 'claim' else snapshot['views'][0]
                    scope['open_face'] += excess
                    scope['residual_unreserved'] += excess
                with self.assertRaises(AssertionError):
                    _check_amounts(case)

    def test_credit_checkpoint_invariants(self):
        for index, case in enumerate(self.pack['cases']):
            prefix = f'{PACK.relative_to(ROOT)}#/cases/{index}'
            advances, claims, observations = {}, {}, []

            def check_frozen(ref, checkpoint, required):
                report = frozen.evaluate_unit(PACK_ID, ref, checkpoint)
                self.assertEqual([], report['findings'], ref)
                for invariant in required:
                    self.assertEqual('checked', report['statuses'][invariant], ref)
                observations.extend(report['face_observations'])

            for i, step in enumerate(case['credit_steps']):
                ref = f'{prefix}/credit_steps/{i}/result/ok'
                result = step['result']['ok']
                op = step['step_id']
                same([OPS[i], False], [result['applied'], result['duplicate']])
                view = result['credit']
                check_frozen(ref, result, (frozen.INVARIANTS[0], frozen.INVARIANTS[4]))
                kind, token = exposure.classify_step(op, accepted=True, duplicate=result['duplicate'])
                if op == 'draw':
                    self.assertEqual('credit_mutation', kind)
                else:
                    self.assertEqual('credit_non_mutation', kind)
                    same(False, view['snapshot_frozen'])
                    same([0, 0, 0], [view[key] for key in EXPOSURE])
                current = exposure.extract_snapshot(view)
                statuses, findings = exposure.evaluate_transition(
                    PACK_ID, ref, advances, claims, current, kind, token)
                self.assertEqual([], findings, ref)
                if i:
                    for j in (0, 1, 4):
                        self.assertEqual('checked', statuses[exposure.INVARIANTS[j]], ref)
                exposure._update_timeline(advances, claims, current)

            check_frozen(prefix + '/after_credit', case['after_credit'], frozen.INVARIANTS[:3])
            findings, checked = frozen.evaluate_frozen_face_constancy(PACK_ID, observations)
            self.assertEqual([], findings)
            self.assertEqual({case['after_credit']['claim']['claim_id']}, {cid for _, cid in checked})


if __name__ == '__main__':
    unittest.main()
