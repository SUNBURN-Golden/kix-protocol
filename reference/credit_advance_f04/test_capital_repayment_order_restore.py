"""Source-informed F04 diagnostic. Neither branch grants retry authority."""

import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import replay_scenario_with_state
from test_capital_operation_replay_vectors import (
    FIXTURE, PROVENANCE, ROOT, VECTORS, dispatch, load, same, sha, snapshot,
)

PACK = FIXTURE.with_name('capital_repayment_order_restore_vectors_v1.json')
SCENARIO = 'R2_repayment_sequence_refusals'
REFUSAL = {'error': {'type': 'CreditError', 'code': 'REPAYMENT_ORDER'}}


def replay_pair():
    scenario, golden = (next(s for s in load(path)['scenarios'] if s['scenario_id'] == SCENARIO)
                        for path in (FIXTURE, VECTORS))
    setup, settlement, original = replay_scenario_with_state({'steps': scenario['setup_steps']})
    initial = snapshot(scenario, settlement, original)
    same(golden['setup_results'], setup)
    same(golden['initial_snapshot'], initial)
    history = []
    for step in scenario['steps'][:4]:
        history.append({'step_id': step['step_id'], 'result': dispatch(original, step),
                        'snapshot': snapshot(scenario, settlement, original)})
    same(['skip', 'zero-seq', 'bool-seq', 'repay-1'], [row['step_id'] for row in history])
    same(golden['history'][:4], history)

    request = scenario['steps'][0]
    restored = CreditMachine.restore(original.export_journal(), settlement_source=settlement)
    cases = []
    for name, machine in [('original', original), ('restored', restored)]:
        before = snapshot(scenario, settlement, machine)
        same(history[-1]['snapshot'], before)
        result = dispatch(machine, request)
        after = snapshot(scenario, settlement, machine)
        repeat = dispatch(machine, request)
        after_repeat = snapshot(scenario, settlement, machine)
        reconcile = dispatch(machine, {'operation': 'reconcile', 'arguments': {
            'advance_id': 'adv-1', 'idempotency_key': 'reconcile-' + name}})
        cases.append({
            'case_id': name, 'request': request, 'before': before, 'expected_result': result,
            'after': after, 'journal_append': after['credit']['journal'][len(before['credit']['journal']):],
            'repeat_result': repeat, 'after_repeat': after_repeat, 'reconcile_result': reconcile,
            'after_reconcile': snapshot(scenario, settlement, machine),
        })
    same(cases[0]['before'], snapshot(scenario, settlement, original))
    return {
        'fixture_version': 'capital-repayment-order-restore/1',
        'fixture_kind': 'SYNTHETIC_REPAYMENT_ORDER_RESTORE', 'synthetic_only': True,
        'provenance': PROVENANCE,
        'source_pins': [{'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
                        for path in (FIXTURE, VECTORS)],
        'scenario_id': SCENARIO, 'through_step_id': 'repay-1', 'diagnostic_step_id': 'skip',
        'group_id': scenario['group_id'], 'limit': scenario['limit'], 'setup_results': setup,
        'initial_snapshot': initial, 'history': history, 'cases': cases,
    }


def check_exposure(initial, checkpoint, payments):
    """Use only the synthetic face, drawn amount and expected accepted notes."""
    repaid = sum(payments)
    credit = checkpoint['credit']
    view, = credit['views']
    same(initial['settlement'], checkpoint['settlement'])
    same(initial['credit']['claim'], credit['claim'])
    same(initial['credit']['journal'], credit['journal'][:4])
    same(initial['settlement']['view']['claim'], credit['journal'][0]['body']['face'])
    amounts = dict(open_face=100000, reserved_open=50000, residual_unreserved=100000 - 50000,
                   drawn_exposure=50000, repaid_exposure=repaid, outstanding_exposure=50000 - repaid)
    same(amounts, {key: view[key] for key in amounts})
    same(['DRAWN', True, 4 + len(payments), 1 + len(payments)],
         [view['phase'], view['snapshot_frozen'], len(credit['journal']), view['next_repayment_sequence']])
    report = checkpoint['shared_exposure']
    same({'group_' + key: amount for key, amount in amounts.items()}, report['observable'])
    same(['synthetic-pool', 50000, 1, 1, False, 'NOT_BOUND', 'NONE'],
         [report['group_id'], report['limit'], report['advance_count'], report['claim_count'],
          report['authorizes_exposure'], report['mapping']['contract_status'], report['mapping']['repair']])


def verify_histories(pack):
    initial = pack['initial_snapshot']
    check_exposure(initial, initial, [])
    same(REFUSAL, pack['history'][0]['result'])
    for row in pack['history'][:3]:
        same(initial, row['snapshot'])
    checkpoint = pack['history'][3]['snapshot']
    check_exposure(initial, checkpoint, [20000])
    original, restored = pack['cases']
    same(REFUSAL, original['expected_result'])
    same(REFUSAL, original['repeat_result'])
    same([], original['journal_append'])
    same(checkpoint, original['after'])

    body = {'amount': 1, 'sequence': 2, 'repay_id': 'repay-2'}
    identity = {'advance_id': 'adv-1', 'idempotency_key': 'skip'}
    append = [dict(identity, op='repay', body=body)]
    same(append, restored['journal_append'])
    same(checkpoint['credit']['journal'] + append, restored['after']['credit']['journal'])
    receipt = restored['expected_result']['ok']
    same([False, 'repay'], [receipt['duplicate'], receipt['applied']])
    same({'ok': dict(receipt, duplicate=True, applied=None)}, restored['repeat_result'])
    for case, payments in [(original, [20000]), (restored, [20000, 1])]:
        same({'operation': 'repay', 'step_id': 'skip', 'arguments': {**identity, **body}}, case['request'])
        same(checkpoint, case['before'])
        after = case['after']
        check_exposure(initial, after, payments)
        same(after, case['after_repeat'])
        same(after, case['after_reconcile'])
        match = case['reconcile_result']['ok']
        same([True, False, 4 + len(payments), after['credit']['state_digest']],
             [match['matched'], match['duplicate'], match['entry_count'], match['state_digest']])


class CapitalRepaymentOrderRestoreTests(unittest.TestCase):
    def test_repayment_order_restore_pair(self):
        pack = load(PACK)
        same(pack, replay_pair())
        verify_histories(pack)

    def test_crossed_histories_rejected(self):
        for field in ('expected_result', 'after', 'reconcile_result'):
            with self.subTest(field=field):
                pack = load(PACK)
                original, restored = pack['cases']
                original[field], restored[field] = restored[field], original[field]
                with self.assertRaises(AssertionError):
                    verify_histories(pack)
