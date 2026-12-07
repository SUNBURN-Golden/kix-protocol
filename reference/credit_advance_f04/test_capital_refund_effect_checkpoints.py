"""Replay the F scenario with mock acceptance before or after cash observations."""

import copy
import hashlib
import json
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from shared_exposure import observe_shared_exposure
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path('reference/credit_advance_f04/fixtures')
PACK = ROOT / FIXTURES / 'capital_refund_effect_checkpoints_vectors_v1.json'
CREDIT_INPUT = FIXTURES / 'economics_credit_consumer_v1.json'
CREDIT_VECTORS = FIXTURES / 'economics_credit_consumer_vectors_v1.json'
ORDER_INPUT = Path('reference/economics/fixtures/partial_refund.json')
SCENARIO_ID = 'F_full_before_distribution'
SCENARIO_INDEX = 1
SOURCE_PINS = [
    {'path': CREDIT_INPUT.as_posix(), 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
    {'path': CREDIT_VECTORS.as_posix(), 'sha256': '7f452e69347e9fab0b0197f6636eb765d6d85a4c9d230bd829a6fe214e894904'},
    {'path': ORDER_INPUT.as_posix(), 'sha256': '74ebb18a0d65b558ed5b96ab4c1e7ef911c4f62bfbe4f8769c0570682fdabdcc'},
]
CASES = (
    ('acceptance_first', ['accept', 'STATUS', 'FUNDS']),
    ('effect_first', ['STATUS', 'FUNDS', 'accept']),
)


def _inputs():
    scenario = load(ROOT / CREDIT_INPUT)['scenarios'][SCENARIO_INDEX]
    same(SCENARIO_ID, scenario['scenario_id'])
    source = scenario['inputs']
    base = json.loads((ROOT / ORDER_INPUT).read_bytes())
    return {
        'scenario_ref': f'{CREDIT_INPUT.as_posix()}#/scenarios/{SCENARIO_INDEX}',
        'scenario_id': SCENARIO_ID,
        'order_id': source['order_id'],
        'group_id': source['group_id'],
        'order_version': base['orderVersion'],
        'scope': base['scope'],
        'now_ms': base['nowMs'],
        'lines': base['lines'],
        'leg_id': 'leg-1',
        'gross': base['legAmount'],
        'currency': 'KRW',
        'capture_id': source['capture_id'],
        'movement_id': source['movement_id'],
        'settle_key': source['settle_key'],
        'advances': source['advances'],
        'beneficiary_role': source['beneficiary_role'],
        'exposure_group_id': source['exposure_group_id'],
        'limit': source['limit'],
        'refund': {
            'line_ids': source['refund_lines'], 'refund_id': source['refund_id'],
            'refund_policy_ref': base['refund']['refundPolicyRef'], 'reason': source['refund_reason'],
            'idempotency_key': source['refund_key'], 'route_profile': source['route_profile'],
            'effect_id': source['effect_id'],
        },
        'acceptance': {
            'source_id': source['acceptance_source_id'], 'amount': source['acceptance_amount'],
            'idempotency_key': source['acceptance_key'],
        },
        'cash_effect': {'provider_operation_id': 'synthetic-provider-refund-f', 'amount': base['legAmount']},
        'observations': {
            'STATUS': {'source_id': 'synthetic-refund-status-f', 'status': 'SUCCESS'},
            'FUNDS': {'source_id': 'synthetic-refund-funds-f', 'movement_id': 'synthetic-return-movement-f'},
        },
    }


def _credit_evidence(credit, inputs, claim_id):
    from test_economics_credit_consumer_vectors import _credit_snapshot

    snapshot = _credit_snapshot(credit, [advance['advance_id'] for advance in inputs['advances']], claim_id)
    exposure = observe_shared_exposure(inputs['exposure_group_id'], snapshot['views'], limit=inputs['limit'])
    return {'credit': snapshot, 'shared_exposure': exposure}


def _replay(inputs, case_id, observation_order, *, expected_final_refusal=None):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import quotes, support
    from common import Rejected
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    effect_id = inputs['refund']['effect_id']
    checkpoints = []
    with support.make_session() as session:
        lines = [support.krw_line(line['lineId'], line['atoms']) for line in inputs['lines']]
        legs = [support.krw_leg(inputs['leg_id'], inputs['gross'])]
        session.create_order(
            order_id, order_version=inputs['order_version'], scope=inputs['scope'],
            groups=[support.group(lines, legs, group_id=group_id)], now_ms=inputs['now_ms'])
        support.capture_and_confirm(session, order_id, group_id, inputs['leg_id'],
                                    inputs['capture_id'], inputs['gross'])
        support.settle(session, order_id, group_id, movement_id=inputs['movement_id'],
                       key=inputs['settle_key'])

        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        committed = group['settlement']
        settlement_id = committed['settlement_id']
        face = committed['claim']
        reader = _CapturedSettlementReader({settlement_id: committed})
        credit = CreditMachine(settlement_source=reader)

        def record(step_id, **result):
            view = session.view(order_id)
            group = view['orders'][order_id]['groups'][group_id]
            for flag in ('protocolTruth', 'productionConformance', 'productionReadiness',
                         'productionEndpoint', 'fundsExecuted', 'chainWriter', 'fsmDurable',
                         'localDurableData'):
                same(False, view[flag])
            checkpoints.append({
                'step_id': step_id, **result, 'group_phase': group['phase'],
                'settlement': group['settlement'], 'effect': view['effects'].get(effect_id),
                **_credit_evidence(credit, inputs, face['claim_id']),
            })

        draws = []
        for advance in inputs['advances']:
            advance_id = advance['advance_id']
            credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=face,
                         amount=advance['amount'], beneficiary_role=inputs['beneficiary_role'])
            credit.approve(advance_id, idempotency_key=advance_id + ':approve')
            credit.bind_settlement(advance_id, idempotency_key=advance_id + ':bind',
                                   settlement_id=settlement_id)
            draws.append(credit.draw(advance_id, idempotency_key=advance_id + ':draw',
                                     draw_id=advance['draw_id']))
        record('drawn', receipt=draws)

        proposal = quotes.propose_line_refund(
            support.make_assets(), group['quote'], group['plan'], inputs['refund']['line_ids'],
            group['plan']['planHash'])
        record('refund_intent', receipt=session.refund_lines(
            order_id, group_id, authorization=support.authorization(proposal), **inputs['refund']))
        for i, step_id in enumerate(observation_order):
            if step_id == 'accept':
                receipt = session.observe_refund_acceptance(order_id, group_id, **inputs['acceptance'])
                record(step_id, receipt=receipt)
                continue
            observation = {'phase': step_id, **inputs['cash_effect'], **inputs['observations'][step_id]}
            if expected_final_refusal is None or i != len(observation_order) - 1:
                record(step_id, receipt=session.observe_effect(effect_id, **observation))
                continue
            try:
                receipt = session.observe_effect(effect_id, **observation)
            except Rejected as error:
                if str(error) != expected_final_refusal:
                    raise
                record(step_id, error={'code': str(error)})
            else:
                raise AssertionError(f'expected {expected_final_refusal}, got {receipt!r}')

    return {'case_id': case_id, 'observation_order': observation_order,
            'expected_result': {'ok': {'checkpoints': checkpoints}}}


def _checkpoints(case):
    return case['expected_result']['ok']['checkpoints']


def _refund_amounts(row):
    return tuple(row['settlement']['claim'][key] for key in
                 ('refund_face', 'refund_accepted', 'refund_outstanding', 'pg_adjustment_outstanding'))


def _effect_amounts(row):
    return tuple(row['effect'][key] for key in ('confirmedAmount', 'fundsAmount', 'appliedAmount'))


class CapitalRefundEffectCheckpointTests(unittest.TestCase):
    def test_refund_effect_checkpoints(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])
        inputs = _inputs()
        cases = [_replay(inputs, *case) for case in CASES]
        for case in cases:
            with self.subTest(case=case['case_id']):
                self._assert_checkpoint_semantics(case)
        acceptance_first, effect_first = map(_checkpoints, cases)
        self.assertEqual(canonical(acceptance_first[:2]), canonical(effect_first[:2]))
        self.assertEqual(
            (_refund_amounts(acceptance_first[-1]), _effect_amounts(acceptance_first[-1])),
            (_refund_amounts(effect_first[-1]), _effect_amounts(effect_first[-1])))
        self._assert_economics_source(cases)
        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-refund-effect-checkpoints/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_REFUND_EFFECT_CHECKPOINTS',
            'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': cases,
        }))

    def _assert_checkpoint_semantics(self, case):
        order = dict(CASES)[case['case_id']]
        same(order, case['observation_order'])
        history = _checkpoints(case)
        same(['drawn', 'refund_intent', *order], [row['step_id'] for row in history])
        same(['SETTLED', *(['REFUNDED'] * 4)], [row['group_phase'] for row in history])
        drawn, intent = history[:2]
        same(None, drawn['effect'])
        receipt = intent['receipt']
        same(['FULL', 'FIXTURE_FULL_GROSS_RECLASS', 'effect-refund-f'],
             [receipt[key] for key in ('kind', 'bearer', 'effectId')])
        same(['line-1', 'line-2'], receipt['proposal']['lineIds'])
        same('10000', receipt['proposal']['customerRefund']['atoms'])
        dispatch = receipt['reversal']['dispatch']
        same(['FIRST_SEND_INTENT', True], [dispatch['dispatchDecision'], dispatch['requiresWorkerClaim']])

        # Fixture arithmetic is stated independently of the replayed receipts.
        pending = (10000, 0, 10000, 0)
        accepted = (10000, 10000, 0, 10000)
        unknown = ('OUTCOME_UNKNOWN', 0, 0, 0)
        status_only = ('OUTCOME_UNKNOWN', 10000, 0, 0)
        done = ('DONE', 10000, 10000, 10000)
        if case['case_id'] == 'acceptance_first':
            expected = [(accepted, unknown), (accepted, status_only), (accepted, done)]
        else:
            expected = [(pending, status_only), (pending, done), (accepted, done)]
        self.assertEqual(_refund_amounts(drawn), (0, 0, 0, 0))
        for row, (refund, effect) in zip(history[1:], [(pending, unknown), *expected], strict=True):
            self.assertEqual(_refund_amounts(row), refund, f'F03 refund amounts at {row["step_id"]}')
            self.assertEqual((row['effect']['state'], *_effect_amounts(row)), effect,
                             f'cash effect amounts at {row["step_id"]}')
            same(['CASH_REFUND_FIXTURE', 'KRW', 10000],
                 [row['effect'][key] for key in ('routeProfile', 'currency', 'amount')])
            same('effect-refund-f', row['effect']['request']['effectId'])
            same([dispatch['requestHash'], dispatch['idempotencyKey'], True, 0, []],
                 [row['effect']['requestHash'], row['effect']['idempotencyKey'], row['effect']['sent'],
                  row['effect']['dispatch']['attempts'], row['effect']['dispatch']['permits']])

        for previous, current in zip(history[1:], history[2:]):
            if current['step_id'] == 'accept':
                same(previous['effect'], current['effect'])
                same('observe_mock_cancel_acceptance', current['receipt']['applied'])
                same(current['settlement'], current['receipt']['settlement'])
            else:
                same(previous['settlement'], current['settlement'])
                effect = current['effect']
                same('synthetic-provider-refund-f', effect['providerOperationId'])
                same({'state': effect['state'], 'confirmed': True, 'review': False,
                      'fundsObserved': current['step_id'] == 'FUNDS'}, current['receipt'])
        self._assert_exposure(drawn)
        for row in history:
            self._assert_frozen_credit(drawn, row)
            settlement = row['settlement']
            same(['COMMITTED', 'KRW', 10000],
                 [settlement[key] for key in ('phase', 'currency', 'gross')])
            same(10000, settlement['claim']['confirmed_cash'])
            for view in (settlement, settlement['claim']):
                self.assertIs(view['external_return_closed'], False)
                self.assertIs(view['funds_executed'], False)

    def _assert_economics_source(self, cases):
        scenario = load(ROOT / CREDIT_VECTORS)['scenarios'][SCENARIO_INDEX]
        same(SCENARIO_ID, scenario['scenario_id'])
        draw_one, draw_two, frozen, refund, after_refund = (
            scenario['steps'][i] for i in (6, 10, 11, 12, 13))
        same(['advance-f-1:draw', 'advance-f-2:draw', 'frozen', 'refund', 'after_refund'],
             [step['step_id'] for step in (draw_one, draw_two, frozen, refund, after_refund)])
        original = frozen['result']['ok']
        for case in cases:
            drawn, intent = _checkpoints(case)[:2]
            same([step['result']['ok'] for step in (draw_one, draw_two)], drawn['receipt'])
            for key in ('credit', 'shared_exposure'):
                same(original[key], drawn[key])
            same(original['group']['settlement'], drawn['settlement'])
            same(refund['result']['ok'], intent['receipt'])
            same(after_refund['result']['ok']['group']['settlement'], intent['settlement'])

    def _assert_exposure(self, drawn):
        credit, exposure = drawn['credit'], drawn['shared_exposure']
        claim = credit['claim']
        same(['offer', 'approve', 'bind_settlement', 'draw'] * 2,
             [entry['op'] for entry in credit['journal']])
        for view, advance_id, draw_id, amount in zip(
            credit['views'], ('advance-f-1', 'advance-f-2'), ('draw-f-1', 'draw-f-2'),
            (6000, 4000), strict=True,
        ):
            same([advance_id, draw_id, 'DRAWN', 'MOCK_COMMIT_OBSERVED', amount, amount, 0, []],
                 [view[key] for key in ('advance_id', 'draw_id', 'phase', 'settlement_gate',
                                       'drawn_exposure', 'outstanding_exposure', 'repaid_exposure', 'repayments')])
        for view in [claim, *credit['views']]:
            same([drawn['settlement']['claim']['claim_id'], True, 10000, 10000, 0],
                 [view[key] for key in ('claim_id', 'snapshot_frozen', 'open_face',
                                       'reserved_open', 'residual_unreserved')])
            self.assertIs(view['repayment_observed'], False)
            self.assertIs(view['funds_executed'], False)
        same(['synthetic-pool-f', 2, 1, 10000, True, True, 'NOT_BOUND'],
             [exposure[key] for key in ('group_id', 'advance_count', 'claim_count', 'limit',
                                         'within_limit', 'fail_closed', 'refund_component')])
        same({'group_drawn_exposure': 10000, 'group_outstanding_exposure': 10000,
              'group_repaid_exposure': 0, 'group_open_face': 10000,
              'group_reserved_open': 10000, 'group_residual_unreserved': 0}, exposure['observable'])
        same(['NOT_BOUND', 'NONE'], [exposure['mapping'][key] for key in ('contract_status', 'repair')])
        for flag in ('authorizes_exposure', 'mutates_state', 'legal_debtor_bound'):
            self.assertIs(exposure[flag], False)

    def _assert_frozen_credit(self, drawn, current):
        for key in ('credit', 'shared_exposure'):
            self.assertEqual(canonical(drawn[key]), canonical(current[key]),
                             f'frozen credit or shared exposure changed at {key}')

    def test_swapped_checkpoint_payloads_fail(self):
        acceptance, effect = copy.deepcopy(load(PACK)['cases'])
        first, second = _checkpoints(acceptance)[2], _checkpoints(effect)[3]
        for key in first.keys() - {'step_id'}:
            first[key], second[key] = second[key], first[key]
        for case in (acceptance, effect):
            with self.subTest(case=case['case_id']):
                with self.assertRaisesRegex(AssertionError, 'F03 refund amounts'):
                    self._assert_checkpoint_semantics(case)

    def test_cash_effect_booked_as_repayment_fails(self):
        from test_economics_credit_consumer_vectors import _CapturedSettlementReader

        pack = load(PACK)
        history = _checkpoints(pack['cases'][1])
        drawn, done = history[0], history[3]
        same('DONE', done['effect']['state'])
        self._assert_frozen_credit(drawn, done)
        settlement = drawn['settlement']
        reader = _CapturedSettlementReader({settlement['settlement_id']: settlement})
        credit = CreditMachine.restore(drawn['credit']['journal'], settlement_source=reader)
        claim_id = settlement['claim']['claim_id']
        self._assert_frozen_credit(drawn, _credit_evidence(credit, pack['inputs'], claim_id))
        view = done['credit']['views'][0]
        result = credit.repay(
            'advance-f-1', idempotency_key='false-refund-repayment', repay_id='effect-refund-f-as-repayment',
            sequence=view['next_repayment_sequence'], amount=6000)
        same('repay', result['applied'])
        changed = _credit_evidence(credit, pack['inputs'], claim_id)
        journal = changed['credit']['journal']
        same([*drawn['credit']['journal'], journal[-1]], journal)
        same('repay', journal[-1]['op'])
        balances = changed['shared_exposure']['observable']
        same((4000, 6000), (balances['group_outstanding_exposure'], balances['group_repaid_exposure']))
        with self.assertRaisesRegex(AssertionError, 'frozen credit or shared exposure changed'):
            self._assert_frozen_credit(drawn, {**done, **changed})


if __name__ == '__main__':
    unittest.main()
