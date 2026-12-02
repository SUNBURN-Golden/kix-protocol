"""Replay two payees' synthetic payout reports against one frozen F04 claim."""

import copy
import hashlib
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_payout_exposure import PACK as PAYOUT_PARENT, ROOT, _credit_evidence
from test_capital_payout_exposure import _inputs as _payout_inputs
from test_capital_refund_movement_identity import PACK as REFUND_PARENT


PACK = PAYOUT_PARENT.with_name('capital_cross_payee_movement_vectors_v1.json')
SOURCE_PINS = [
    {'path': PAYOUT_PARENT.relative_to(ROOT).as_posix(),
     'sha256': '72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05'},
    {'path': REFUND_PARENT.relative_to(ROOT).as_posix(),
     'sha256': '41eb8250950bd3dd93f198db6ca60653feff6da46777c5358a46c02fcb188144'},
]
SETUP = ['drawn', 'distributed', 'completed', 'organizer_prepared', 'organizer_sent',
         'platform_prepared', 'platform_sent']
COMMON_ORDER = ['organizer_status', 'platform_status', 'organizer_funds']
CASES = (('reused_movement', 'platform_funds_reused'),
         ('distinct_movement', 'platform_funds_distinct'))
CONFLICT = 'SOURCE_EVIDENCE_CONFLICT'


def _inputs():
    inputs = _payout_inputs()
    organizer = dict(inputs.pop('payout'), amount=300)
    platform = dict(organizer, effect_id='eff-2', payee='platform',
                    provider_operation_id='provider-eff-2')
    inputs['payouts'] = {'organizer': organizer, 'platform': platform}
    organizer_report = {'effect_id': organizer['effect_id'], 'amount': organizer['amount'],
                        'provider_operation_id': organizer['provider_operation_id']}
    platform_report = {'effect_id': platform['effect_id'], 'amount': platform['amount'],
                       'provider_operation_id': platform['provider_operation_id']}
    inputs['observations'] = {
        'organizer_status': dict(organizer_report, phase='STATUS', source_id='st-1', status='SUCCESS'),
        'platform_status': dict(platform_report, phase='STATUS', source_id='st-2', status='SUCCESS'),
        'organizer_funds': dict(organizer_report, phase='FUNDS', source_id='fn-1', movement_id='mv-out-1'),
        'platform_funds_reused': dict(platform_report, phase='FUNDS', source_id='fn-2', movement_id='mv-out-1'),
        'platform_funds_distinct': dict(platform_report, phase='FUNDS', source_id='fn-2', movement_id='mv-out-2'),
    }
    return inputs


def _checkpoints(case):
    return case['expected_result']['ok']['checkpoints']


def _replay(inputs, case_id, final_step):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import support
    from common import Rejected
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    advance = inputs['advance']
    advance_id = advance['advance_id']
    checkpoints = []
    with support.make_session() as session:
        support.primary_order(session, order_id=order_id, group_id=group_id)
        support.capture_and_confirm(
            session, order_id, group_id, inputs['leg_id'], inputs['capture_id'], inputs['gross'])
        settled = support.settle(session, order_id, group_id,
                                 movement_id=inputs['settlement_movement_id'], key=inputs['settlement_key'])
        committed = session.view(order_id)['orders'][order_id]['groups'][group_id]['settlement']
        settlement_id = committed['settlement_id']
        face = committed['claim']
        credit = CreditMachine(settlement_source=_CapturedSettlementReader({settlement_id: committed}))

        def record(step_id, **result):
            view = session.view(order_id)
            group = view['orders'][order_id]['groups'][group_id]
            for flag in ('protocolTruth', 'productionConformance', 'productionReadiness',
                         'productionEndpoint', 'fundsExecuted', 'chainWriter', 'fsmDurable',
                         'localDurableData'):
                same(False, view[flag])
            checkpoints.append({
                'step_id': step_id, 'group_phase': group['phase'], 'settlement': group['settlement'],
                'effects': view['effects'], **_credit_evidence(credit, inputs, face['claim_id']), **result,
            })

        credit.offer(advance_id, idempotency_key=advance_id + ':offer', face=face,
                     amount=advance['amount'], beneficiary_role=inputs['beneficiary_role'])
        credit.approve(advance_id, idempotency_key=advance_id + ':approve')
        credit.bind_settlement(
            advance_id, idempotency_key=advance_id + ':bind', settlement_id=settlement_id)
        record('drawn', receipt=credit.draw(
            advance_id, idempotency_key=advance_id + ':draw', draw_id=advance['draw_id']))
        record('distributed', receipt=session.distribute_group(
            order_id, group_id, order=inputs['distribution_order'], idempotency_key=inputs['distribution_key']))
        record('completed', receipt=session.complete_group(order_id, group_id))

        allocations = {row['payee']: row for row in settled['allocations']}
        same({'organizer-1': 9700, 'platform': 300},
             {payee: row['amount'] for payee, row in allocations.items()})
        for role, payout in inputs['payouts'].items():
            effect_id, payee = payout['effect_id'], payout['payee']
            prepared = session.prepare_payout(
                order_id, group_id, effect_id=effect_id, payee=payee, amount=payout['amount'])
            same([effect_id, allocations[payee]['id'], payee, 300],
                 [prepared[key] for key in ('effectId', 'allocationId', 'payee', 'amount')])
            record(role + '_prepared', receipt=prepared)
            record(role + '_sent', receipt=session.send_effect(effect_id))

        for step_id in COMMON_ORDER:
            record(step_id, receipt=session.observe_effect(**inputs['observations'][step_id]))
        report = inputs['observations'][final_step]
        if case_id == 'reused_movement':
            try:
                receipt = session.observe_effect(**report)
            except Rejected as error:
                if str(error) != CONFLICT:
                    raise
                record(final_step, error={'code': str(error)})
            else:
                raise AssertionError(f'expected {CONFLICT}, got {receipt!r}')
        else:
            record(final_step, receipt=session.observe_effect(**report))

    return {'case_id': case_id, 'observation_order': [*COMMON_ORDER, final_step],
            'expected_result': {'ok': {'checkpoints': checkpoints}}}


class CapitalCrossPayeeMovementTests(unittest.TestCase):
    def test_cross_payee_movement(self):
        for pin in SOURCE_PINS:
            self.assertEqual(hashlib.sha256((ROOT / pin['path']).read_bytes()).hexdigest(), pin['sha256'])
        inputs = _inputs()
        observations = inputs['observations']
        organizer, reused, distinct = (observations[step] for step in (
            'organizer_funds', 'platform_funds_reused', 'platform_funds_distinct'))
        self.assertEqual(organizer['movement_id'], reused['movement_id'])
        self.assertNotEqual(reused['movement_id'], distinct['movement_id'])
        self.assertEqual(distinct, dict(reused, movement_id=distinct['movement_id']))
        self.assertEqual([report['source_id'] for report in observations.values()],
                         ['st-1', 'st-2', 'fn-1', 'fn-2', 'fn-2'])

        cases = [_replay(inputs, *case) for case in CASES]
        reused_history, distinct_history = map(_checkpoints, cases)
        self.assertEqual(canonical(reused_history[:-1]), canonical(distinct_history[:-1]))
        parent = _checkpoints(load(PAYOUT_PARENT)['cases'][0])
        for case in cases:
            with self.subTest(case=case['case_id']):
                self._assert_checkpoint_semantics(case)
                for expected, observed in zip(parent[:3], _checkpoints(case)[:3], strict=True):
                    for field in ('settlement', 'credit', 'shared_exposure'):
                        self.assertEqual(canonical(expected[field]), canonical(observed[field]),
                                         f'{field} at {observed["step_id"]}')

        self.assertEqual(PACK.read_bytes(), canonical({
            'fixture_version': 'capital-cross-payee-movement/1',
            'fixture_kind': 'SYNTHETIC_CAPITAL_CROSS_PAYEE_MOVEMENT',
            'synthetic_only': True, 'source_pins': SOURCE_PINS, 'inputs': inputs, 'cases': cases,
        }))

    def _assert_checkpoint_semantics(self, case):
        final_step = dict(CASES)[case['case_id']]
        self.assertEqual(case['observation_order'], [*COMMON_ORDER, final_step])
        history = _checkpoints(case)
        self.assertEqual([row['step_id'] for row in history], [*SETUP, *COMMON_ORDER, final_step])
        (drawn, distributed, completed, organizer_prepared, organizer_sent, platform_prepared,
         platform_sent, organizer_status, platform_status, organizer_funds, final) = history
        self.assertEqual([row['group_phase'] for row in history],
                         ['SETTLED', 'DISTRIBUTED'] + ['COMPLETED'] * 9)
        self.assertEqual([row['effects'] for row in (drawn, distributed, completed)], [{}, {}, {}])

        for prepared, sent, effect_id, payee in (
            (organizer_prepared, organizer_sent, 'eff-1', 'organizer-1'),
            (platform_prepared, platform_sent, 'eff-2', 'platform'),
        ):
            effect = prepared['effects'][effect_id]
            self.assertEqual([effect[key] for key in ('kind', 'routeProfile', 'beneficiary', 'currency', 'amount', 'allocation')],
                             ['PAYOUT', 'BANK_PAYOUT_FIXTURE', payee, 'KRW', 300, prepared['receipt']['allocationId']])
            self.assertEqual(sent['receipt']['effectId'], effect_id)
            self.assertEqual(sent['receipt']['dispatchDecision'], 'FIRST_SEND_INTENT')
            self._assert_effect(prepared, effect_id, ('PREPARED', 0, 0, 0))
            self._assert_effect(sent, effect_id, ('OUTCOME_UNKNOWN', 0, 0, 0))

        waiting = ('OUTCOME_UNKNOWN', 300, 0, 0)
        done = ('DONE', 300, 300, 300)
        self._assert_effect(organizer_status, 'eff-1', waiting)
        self._assert_effect(organizer_status, 'eff-2', ('OUTCOME_UNKNOWN', 0, 0, 0))
        self._assert_effect(platform_status, 'eff-1', waiting)
        self._assert_effect(platform_status, 'eff-2', waiting)
        self._assert_effect(organizer_funds, 'eff-1', done)
        self._assert_effect(organizer_funds, 'eff-2', waiting)
        for row, effect_id, funded in ((organizer_status, 'eff-1', False),
                                       (platform_status, 'eff-2', False), (organizer_funds, 'eff-1', True)):
            self.assertEqual(row['receipt'], {'state': row['effects'][effect_id]['state'], 'confirmed': True,
                                              'fundsObserved': funded, 'review': False})
        for row in (platform_status, organizer_funds, final):
            self.assertEqual([row['effects'][eid]['providerOperationId'] for eid in ('eff-1', 'eff-2')],
                             ['provider-eff-1', 'provider-eff-2'])

        self._assert_effect(final, 'eff-1', done)
        if case['case_id'] == 'reused_movement':
            self.assertEqual(final['error'], {'code': CONFLICT})
            self.assertNotIn('receipt', final)
            self._assert_effect(final, 'eff-2', waiting)
            self.assertEqual(canonical(final['effects']), canonical(organizer_funds['effects']))
        else:
            self._assert_effect(final, 'eff-2', done)
            self.assertEqual(final['receipt'], {'state': 'DONE', 'confirmed': True,
                                                'fundsObserved': True, 'review': False})
            self.assertEqual(canonical(final['effects']['eff-1']), canonical(organizer_funds['effects']['eff-1']))

        self.assertEqual((drawn['settlement']['gross'], drawn['settlement']['currency']), (10000, 'KRW'))
        credit = drawn['credit']
        journal = credit['journal']
        self.assertEqual([row['op'] for row in journal], ['offer', 'approve', 'bind_settlement', 'draw'])
        self.assertEqual(canonical(journal[0]['body']['face']), canonical(drawn['settlement']['claim']))
        view, = credit['views']
        self.assertEqual((view['advance_id'], view['outstanding_exposure'], view['repaid_exposure']),
                         ('advance-p-1', 6000, 0))
        for frozen in (credit['claim'], view):
            self.assertIs(frozen['snapshot_frozen'], True)
        amounts = drawn['shared_exposure']['observable']
        self.assertEqual((amounts['group_outstanding_exposure'], amounts['group_repaid_exposure']), (6000, 0))
        for row in history:
            for field in ('credit', 'shared_exposure'):
                self.assertEqual(canonical(row[field]), canonical(drawn[field]), f'{field} at {row["step_id"]}')
        for row in history[2:]:
            self.assertEqual(canonical(row['settlement']), canonical(distributed['settlement']), row['step_id'])

    def _assert_effect(self, row, effect_id, expected):
        effect = row['effects'][effect_id]
        label = f'{effect["beneficiary"]} at {row["step_id"]}'
        self.assertEqual(effect['appliedAmount'], expected[3], f'applied amount for {label}')
        self.assertEqual(tuple(effect[key] for key in ('state', 'confirmedAmount', 'fundsAmount')),
                         expected[:3], label)

    def test_one_movement_cannot_credit_both_payees(self):
        pack = load(PACK)
        reports = pack['inputs']['observations']
        self.assertEqual(reports['organizer_funds']['movement_id'], reports['platform_funds_reused']['movement_id'])
        case = copy.deepcopy(pack['cases'][0])
        self._assert_checkpoint_semantics(case)
        _checkpoints(case)[-1]['effects']['eff-2']['appliedAmount'] = 300
        with self.assertRaisesRegex(AssertionError, 'applied amount for platform at platform_funds_reused'):
            self._assert_checkpoint_semantics(case)


if __name__ == '__main__':
    unittest.main()
