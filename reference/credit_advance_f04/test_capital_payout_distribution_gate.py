"""Compare payout preparation on two completed groups at the same frozen F04 draw."""

import hashlib
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from test_capital_operation_replay_vectors import load, same
from test_capital_payout_exposure import _credit_evidence


ROOT = Path(__file__).resolve().parents[2]
PACK = Path(__file__).with_name('fixtures') / 'capital_payout_distribution_gate_vectors_v1.json'
PARENT = 'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json'
SOURCE_PINS = [{
    'path': PARENT,
    'sha256': '72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05',
}]
CHECKPOINT_REF = PARENT + '#/cases/0/expected_result/ok/checkpoints/0'


def _pinned_draw():
    path = ROOT / PARENT
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_PINS[0]['sha256']:
        raise AssertionError('payout exposure source digest drift')
    parent = load(path)
    drawn = parent['cases'][0]['expected_result']['ok']['checkpoints'][0]
    if drawn['step_id'] != 'drawn':
        raise AssertionError('payout exposure checkpoint is not the frozen draw')
    source = parent['inputs']
    inputs = {key: source[key] for key in (
        'order_id', 'group_id', 'leg_id', 'capture_id', 'gross', 'currency',
        'settlement_movement_id', 'settlement_key', 'advance',
        'exposure_group_id', 'limit', 'distribution_order', 'distribution_key',
    )}
    inputs['payout'] = {key: source['payout'][key] for key in ('effect_id', 'payee', 'amount')}
    return inputs, drawn


def _replay(inputs, drawn, case_id, *, distribute):
    # Economics prepends sibling reference paths. Import it after F04 discovery.
    from reference.economics import EconomicsLocalError, support
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    order_id, group_id = inputs['order_id'], inputs['group_id']
    payout = inputs['payout']
    with support.make_session() as session:
        support.primary_order(session, order_id=order_id, group_id=group_id)
        support.capture_and_confirm(
            session, order_id, group_id, inputs['leg_id'], inputs['capture_id'], inputs['gross'])
        settled = support.settle(session, order_id, group_id,
                                 movement_id=inputs['settlement_movement_id'],
                                 key=inputs['settlement_key'])
        group = session.view(order_id)['orders'][order_id]['groups'][group_id]
        committed = group['settlement']
        if canonical((committed, group['phase'])) != canonical((drawn['settlement'], drawn['group_phase'])):
            raise AssertionError('committed settlement or group phase differs from the pinned draw')
        same(committed, settled['settlement'])
        settlement_id, claim_id = committed['settlement_id'], committed['claim']['claim_id']
        reader = _CapturedSettlementReader({settlement_id: committed})
        credit = CreditMachine.restore(drawn['credit']['journal'], settlement_source=reader)
        restored = _credit_evidence(credit, inputs, claim_id)
        if canonical(restored) != canonical({key: drawn[key] for key in restored}):
            raise AssertionError('restored credit or shared exposure differs from the pinned draw')

        distribution = None
        if distribute:
            distribution = session.distribute_group(
                order_id, group_id, order=inputs['distribution_order'],
                idempotency_key=inputs['distribution_key'])
        completed = session.complete_group(order_id, group_id)
        before = session.view(order_id)
        group_before = before['orders'][order_id]['groups'][group_id]
        same(({}, {}, {}), (before['effects'], before['effectBindings'], group_before['payoutsPrepared']))

        try:
            prepared = session.prepare_payout(order_id, group_id, **payout)
        except EconomicsLocalError as error:
            result = {'error': {'type': type(error).__name__, 'code': str(error)}}
        else:
            result = {'ok': prepared}

        view = session.view(order_id)
        group = view['orders'][order_id]['groups'][group_id]
        effect_id = payout['effect_id']
        same(group_before['settlement'], group['settlement'])
        if 'error' in result:
            same(before, view)
            # The order view only exposes effects that have a binding.
            if session._core.snapshot()['effects']:
                raise AssertionError('refused payout left effects in the Core snapshot')
        else:
            same([effect_id], list(view['effects']))
            same({effect_id: {'orderId': order_id, 'groupId': group_id,
                              'kind': 'PAYOUT', 'payee': payout['payee']}}, view['effectBindings'])
            same({payout['payee']: payout['amount']}, group['payoutsPrepared'])
        same((False, False), (view['fundsExecuted'], group['settlement']['funds_executed']))
        after = {
            'group_phase': group['phase'],
            'settlement': group['settlement'],
            'effect': view['effects'].get(effect_id),
            **_credit_evidence(credit, inputs, claim_id),
        }
    return {
        'case_id': case_id,
        'settlement_receipt': settled,
        'distribution_receipt': distribution,
        'completion_receipt': completed,
        'expected_result': result,
        'after': after,
    }


def _paired_replay():
    inputs, drawn = _pinned_draw()
    return {
        'fixture_version': 'capital-payout-distribution-gate/1',
        'fixture_kind': 'SYNTHETIC_CAPITAL_PAYOUT_DISTRIBUTION_GATE',
        'synthetic_only': True,
        'source_pins': SOURCE_PINS,
        'checkpoint_ref': CHECKPOINT_REF,
        'inputs': inputs,
        'cases': [
            _replay(inputs, drawn, 'direct_completion', distribute=False),
            _replay(inputs, drawn, 'distributed_completion', distribute=True),
        ],
    }, drawn


class CapitalPayoutDistributionGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.replay, cls.drawn = _paired_replay()

    def test_paired_replay(self):
        direct, distributed = self.replay['cases']
        same(('order-1', 'group-1', 'KRW'), tuple(self.replay['inputs'][key] for key in
                                                ('order_id', 'group_id', 'currency')))
        same({'effect_id': 'eff-1', 'payee': 'organizer-1', 'amount': 9700},
             self.replay['inputs']['payout'])
        same((['organizer-1', 'platform'], 'dist-1'),
             (self.replay['inputs']['distribution_order'], self.replay['inputs']['distribution_key']))
        same(direct['settlement_receipt'], distributed['settlement_receipt'])
        allocations = direct['settlement_receipt']['allocations']
        same({'organizer-1': 9700, 'platform': 300}, {row['payee']: row['amount'] for row in allocations})

        for case in (direct, distributed):
            with self.subTest(case=case['case_id']):
                after = case['after']
                same(('COMPLETED', 'COMPLETED'), (case['completion_receipt']['phase'], after['group_phase']))
                same(self.drawn['credit'], after['credit'])
                same(self.drawn['shared_exposure'], after['shared_exposure'])
                journal = after['credit']['journal']
                same(['offer', 'approve', 'bind_settlement', 'draw'], [row['op'] for row in journal])
                same(self.drawn['settlement']['claim'], journal[0]['body']['face'])
                claim = after['credit']['claim']
                same((True, 10000, 6000, 4000), tuple(claim[key] for key in
                     ('snapshot_frozen', 'open_face', 'reserved_open', 'residual_unreserved')))
                exposure = after['shared_exposure']['observable']
                same((6000, 0), (exposure['group_outstanding_exposure'], exposure['group_repaid_exposure']))

        self.assertIsNone(direct['distribution_receipt'])
        self.assertIsNone(direct['after']['effect'])
        same({'error': {'type': 'EconomicsLocalError', 'code': 'PAYOUT_NOT_DISTRIBUTED'}},
             direct['expected_result'])
        same(self.drawn['settlement'], direct['after']['settlement'])
        same(distributed['distribution_receipt']['settlement'], distributed['after']['settlement'])
        direct_claim = direct['after']['settlement']['claim']
        distributed_claim = distributed['after']['settlement']['claim']
        same((None, ['organizer-1', 'platform']),
             (direct_claim['distribution_order'], distributed_claim['distribution_order']))
        for claim, expected in (
            (direct_claim, [('organizer-1', 9700, 0, 9700), ('platform', 300, 0, 300)]),
            (distributed_claim, [('organizer-1', 9700, 9700, 0), ('platform', 300, 300, 0)]),
        ):
            same(expected, [tuple(row[key] for key in ('payee', 'face', 'distributed', 'outstanding'))
                            for row in claim['obligations']])

        organizer, = [row for row in allocations if row['payee'] == 'organizer-1']
        receipt = distributed['expected_result']['ok']
        effect = distributed['after']['effect']
        same(('eff-1', 'organizer-1', 9700, organizer['id']),
             tuple(receipt[key] for key in ('effectId', 'payee', 'amount', 'allocationId')))
        same(('PAYOUT', 'BANK_PAYOUT_FIXTURE', 'PREPARED', 'organizer-1', 'KRW', 9700, organizer['id']),
             tuple(effect[key] for key in ('kind', 'routeProfile', 'state', 'beneficiary',
                                           'currency', 'amount', 'allocation')))
        same((False, 0, 0, 0), tuple(effect[key] for key in
                                    ('sent', 'confirmedAmount', 'fundsAmount', 'appliedAmount')))
        self.assertEqual(PACK.read_bytes(), canonical(self.replay))

    def test_completed_alone_fails(self):
        def assert_eligibility(case, predicted):
            observed = 'ok' in case['expected_result']
            self.assertEqual(predicted, observed, f"payout eligibility mismatch for {case['case_id']}")

        direct, distributed = self.replay['cases']
        for case in (direct, distributed):
            after = case['after']
            assert_eligibility(case, after['group_phase'] == 'COMPLETED' and
                               after['settlement']['claim']['distribution_order'] is not None)
        with self.assertRaisesRegex(AssertionError, 'payout eligibility mismatch for direct_completion'):
            assert_eligibility(direct, direct['after']['group_phase'] == 'COMPLETED')
        assert_eligibility(distributed, distributed['after']['group_phase'] == 'COMPLETED')


if __name__ == '__main__':
    unittest.main()
