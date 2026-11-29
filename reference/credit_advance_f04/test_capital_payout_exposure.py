"""Replay synthetic organizer payout evidence against a frozen F04 advance."""

import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from shared_exposure import observe_shared_exposure
from test_capital_operation_replay_vectors import load, same


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_payout_exposure_vectors_v1.json'
CREDIT_INPUT = 'reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json'
SOURCE_PINS = [
    {'path': CREDIT_INPUT, 'sha256': '19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098'},
    {'path': 'reference/economics/test_payouts.py',
     'sha256': 'b85843bf113a934be8ef69a0f88b5f646668552f5b3658a228752f1ea3061e10'},
    {'path': 'reference/economics/support.py',
     'sha256': 'f65319deba81ed5b5216b6995d18547448e0762369142ea449a3e84205ec4c69'},
]
CASES = (('status_first', ['STATUS', 'FUNDS']), ('funds_first', ['FUNDS', 'STATUS']))


def _inputs():
    source = load(ROOT / CREDIT_INPUT)['scenarios'][0]['inputs']
    return {
        'order_id': 'order-1', 'group_id': 'group-1', 'leg_id': 'leg-1',
        'capture_id': 'cap-1', 'gross': 10000, 'currency': 'KRW',
        'settlement_movement_id': 'mv-1', 'settlement_key': 'settle-1',
        'advance_ref': CREDIT_INPUT + '#/scenarios/0/inputs/advances/0',
        'advance': source['advances'][0], 'beneficiary_role': source['beneficiary_role'],
        'exposure_group_id': source['exposure_group_id'], 'limit': source['limit'],
        'distribution_order': ['organizer-1', 'platform'], 'distribution_key': 'dist-1',
        'payout': {'effect_id': 'eff-1', 'payee': 'organizer-1', 'amount': 9700,
                   'route_profile': 'BANK_PAYOUT_FIXTURE', 'provider_operation_id': 'provider-eff-1'},
        'observations': {'STATUS': {'source_id': 'st-1', 'status': 'SUCCESS'},
                         'FUNDS': {'source_id': 'fn-1', 'movement_id': 'mv-out-1'}},
    }


def _credit_evidence(credit, inputs, claim_id):
    from test_economics_credit_consumer_vectors import _credit_snapshot

    snapshot = _credit_snapshot(credit, [inputs['advance']['advance_id']], claim_id)
    exposure = observe_shared_exposure(
        inputs['exposure_group_id'], snapshot['views'], limit=inputs['limit'])
    return {'credit': snapshot, 'shared_exposure': exposure}


def _replay(inputs, case_id, observation_order):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    advance, payout = inputs['advance'], inputs['payout']
    advance_id, effect_id = advance['advance_id'], payout['effect_id']
    checkpoints = []
    with support.make_session() as session:
        support.primary_order(session, order_id=order_id, group_id=group_id)
        support.capture_and_confirm(
            session, order_id, group_id, inputs['leg_id'], inputs['capture_id'], inputs['gross'])
        settled = support.settle(
            session, order_id, group_id, movement_id=inputs['settlement_movement_id'],
            key=inputs['settlement_key'])
        committed = session.view(order_id)['orders'][order_id]['groups'][group_id]['settlement']
        settlement_id = committed['settlement_id']
        reader = _CapturedSettlementReader({settlement_id: committed})
        credit = CreditMachine(settlement_source=reader)

        def record(step_id, receipt):
            view = session.view(order_id)
            group = view['orders'][order_id]['groups'][group_id]
            for flag in ('protocolTruth', 'productionConformance', 'productionReadiness',
                         'productionEndpoint', 'fundsExecuted', 'chainWriter', 'fsmDurable',
                         'localDurableData'):
                same(False, view[flag])
            checkpoints.append({
                'step_id': step_id, 'receipt': receipt, 'group_phase': group['phase'],
                'settlement': group['settlement'], 'effect': view['effects'].get(effect_id),
                **_credit_evidence(credit, inputs, committed['claim']['claim_id']),
            })

        credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=committed['claim'],
                     amount=advance['amount'], beneficiary_role=inputs['beneficiary_role'])
        credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        credit.bind_settlement(
            advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
        record('drawn', credit.draw(
            advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id']))

        record('distributed', session.distribute_group(
            order_id, group_id, order=inputs['distribution_order'],
            idempotency_key=inputs['distribution_key']))
        record('completed', session.complete_group(order_id, group_id))
        prepared = session.prepare_payout(
            order_id, group_id, effect_id=effect_id, payee=payout['payee'], amount=payout['amount'])
        allocation, = [row for row in settled['allocations'] if row['payee'] == 'organizer-1']
        same([allocation['id'], 'organizer-1', 9700],
             [prepared['allocationId'], prepared['payee'], prepared['amount']])
        record('prepared', prepared)
        record('sent', session.send_effect(effect_id))
        for phase in observation_order:
            record(phase, session.observe_effect(
                effect_id, phase=phase, amount=payout['amount'],
                provider_operation_id=payout['provider_operation_id'], **inputs['observations'][phase]))

    return {'case_id': case_id, 'observation_order': observation_order,
            'expected_result': {'ok': {'checkpoints': checkpoints}}}


class CapitalPayoutExposureTests(unittest.TestCase):
    def _assert_frozen_credit(self, drawn, current):
        self.assertEqual(
            (canonical(drawn['credit']), canonical(drawn['shared_exposure'])),
            (canonical(current['credit']), canonical(current['shared_exposure'])),
            'frozen credit or shared exposure changed')

    def test_payout_exposure(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])
        inputs = _inputs()
        same({'advance_id': 'advance-p-1', 'draw_id': 'draw-p-1', 'amount': 6000}, inputs['advance'])
        cases = [_replay(inputs, *case) for case in CASES]
        histories = [case['expected_result']['ok']['checkpoints'] for case in cases]
        same(histories[0][:5], histories[1][:5])
        same(histories[0][-1]['effect'], histories[1][-1]['effect'])

        for case, history in zip(cases, histories, strict=True):
            with self.subTest(case=case['case_id']):
                drawn, distributed, completed, prepared, sent, first, second = history
                same(['drawn', 'distributed', 'completed', 'prepared', 'sent', *case['observation_order']],
                     [row['step_id'] for row in history])
                same(['SETTLED', 'DISTRIBUTED', *(['COMPLETED'] * 5)],
                     [row['group_phase'] for row in history])
                same([None, None, None], [row['effect'] for row in (drawn, distributed, completed)])

                settlement = drawn['settlement']
                face = settlement['claim']
                same(['COMMITTED', 'KRW', 10000],
                     [settlement[key] for key in ('phase', 'currency', 'gross')])
                same([10000, 0, 10000],
                     [face[key] for key in ('confirmed_cash', 'distributed_cash', 'undistributed_cash')])
                same([('organizer-1', 9700, 0, 9700), ('platform', 300, 0, 300)],
                     self._obligations(face))
                after_distribution = distributed['settlement']['claim']
                same([10000, 10000, 0, ['organizer-1', 'platform']],
                     [after_distribution[key] for key in ('confirmed_cash', 'distributed_cash',
                                                          'undistributed_cash', 'distribution_order')])
                same([('organizer-1', 9700, 9700, 0), ('platform', 300, 300, 0)],
                     self._obligations(after_distribution))
                for row in history[2:]:
                    same(distributed['settlement'], row['settlement'])

                receipt = prepared['receipt']
                effect = prepared['effect']
                same(['PAYOUT', 'BANK_PAYOUT_FIXTURE', 'organizer-1', 'KRW', 9700, receipt['allocationId']],
                     [effect[key] for key in ('kind', 'routeProfile', 'beneficiary',
                                              'currency', 'amount', 'allocation')])
                same(['eff-1', receipt['idempotencyKey'], effect['requestHash'], 'FIRST_SEND_INTENT', True],
                     [sent['receipt'][key] for key in ('effectId', 'idempotencyKey', 'requestHash',
                                                       'dispatchDecision', 'requiresWorkerClaim')])
                single_amounts = (9700, 0, 0) if first['step_id'] == 'STATUS' else (0, 9700, 0)
                for row, state, amounts in (
                    (prepared, 'PREPARED', (0, 0, 0)),
                    (sent, 'OUTCOME_UNKNOWN', (0, 0, 0)),
                    (first, 'OUTCOME_UNKNOWN', single_amounts),
                    (second, 'DONE', (9700, 9700, 9700)),
                ):
                    observed = row['effect']
                    same((state, *amounts), tuple(observed[key] for key in (
                        'state', 'confirmedAmount', 'fundsAmount', 'appliedAmount')))
                    same([receipt['idempotencyKey'], 0, []],
                         [observed['idempotencyKey'], observed['dispatch']['attempts'],
                          observed['dispatch']['permits']])
                for row in (first, second):
                    observed = row['effect']
                    same('provider-eff-1', observed['providerOperationId'])
                    same({'state': observed['state'], 'confirmed': observed['confirmed'],
                          'fundsObserved': observed['fundsObserved'], 'review': False}, row['receipt'])

                journal = drawn['credit']['journal']
                same(['offer', 'approve', 'bind_settlement', 'draw'], [row['op'] for row in journal])
                same(face, journal[0]['body']['face'])
                same(settlement['settlement_id'], journal[2]['body']['settlement_id'])
                for row in history:
                    with self.subTest(step=row['step_id']):
                        self._assert_frozen_credit(drawn, row)
                        self._assert_exposure(row, face['claim_id'])
                        self.assertIs(row['settlement']['funds_executed'], False)
                        self.assertIs(row['settlement']['provider_authorization_executed'], False)

        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-payout-exposure/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_PAYOUT_EXPOSURE',
            'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': cases,
        }))

    @staticmethod
    def _obligations(claim):
        return [tuple(row[key] for key in ('payee', 'face', 'distributed', 'outstanding'))
                for row in claim['obligations']]

    def _assert_exposure(self, row, claim_id):
        view, = row['credit']['views']
        claim = row['credit']['claim']
        exposure = row['shared_exposure']
        same(['advance-p-1', 'draw-p-1', 'DRAWN', 'MOCK_COMMIT_OBSERVED', 6000, 6000, 0, []],
             [view[key] for key in ('advance_id', 'draw_id', 'phase', 'settlement_gate', 'drawn_exposure',
                                    'outstanding_exposure', 'repaid_exposure', 'repayments')])
        for credit_view in (claim, view):
            same([claim_id, True, 10000, 6000, 4000],
                 [credit_view[key] for key in ('claim_id', 'snapshot_frozen', 'open_face',
                                               'reserved_open', 'residual_unreserved')])
            for flag in ('funds_executed', 'bank_debit_observed', 'repayment_observed',
                         'legal_debtor_bound', 'admission_granted', 'durable'):
                self.assertIs(credit_view[flag], False, flag)
        same(['synthetic-pool-p', 1, 1, 10000, True, True, 'NOT_BOUND'],
             [exposure[key] for key in ('group_id', 'advance_count', 'claim_count', 'limit',
                                         'within_limit', 'fail_closed', 'refund_component')])
        same({'group_drawn_exposure': 6000, 'group_outstanding_exposure': 6000,
              'group_repaid_exposure': 0, 'group_open_face': 10000,
              'group_reserved_open': 6000, 'group_residual_unreserved': 4000}, exposure['observable'])
        same(['NOT_BOUND', 'NONE'],
             [exposure['mapping'][key] for key in ('contract_status', 'repair')])
        for flag in ('authorizes_exposure', 'mutates_state', 'legal_debtor_bound'):
            self.assertIs(exposure[flag], False, flag)

    def test_payout_completion_booked_as_repayment_fails(self):
        from test_economics_credit_consumer_vectors import _CapturedSettlementReader

        inputs = _inputs()
        checkpoints = _replay(inputs, *CASES[0])['expected_result']['ok']['checkpoints']
        drawn, done = checkpoints[0], checkpoints[-1]
        same('DONE', done['effect']['state'])
        self._assert_frozen_credit(drawn, done)

        settlement = drawn['settlement']
        reader = _CapturedSettlementReader({settlement['settlement_id']: settlement})
        control = CreditMachine.restore(drawn['credit']['journal'], settlement_source=reader)
        claim_id = settlement['claim']['claim_id']
        self._assert_frozen_credit(drawn, _credit_evidence(control, inputs, claim_id))
        view, = done['credit']['views']
        result = control.repay(
            view['advance_id'], idempotency_key='false-payout-repayment', repay_id='eff-1-as-repayment',
            sequence=view['next_repayment_sequence'], amount=view['outstanding_exposure'])
        same('repay', result['applied'])
        changed = _credit_evidence(control, inputs, claim_id)
        same(['offer', 'approve', 'bind_settlement', 'draw', 'repay'],
             [row['op'] for row in changed['credit']['journal']])
        balances = changed['shared_exposure']['observable']
        same((0, 6000), (balances['group_outstanding_exposure'], balances['group_repaid_exposure']))
        with self.assertRaisesRegex(AssertionError, 'frozen credit or shared exposure changed'):
            self._assert_frozen_credit(drawn, changed)


if __name__ == '__main__':
    unittest.main()
