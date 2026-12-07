"""Replay an offline R2 fork with one changed refund beneficiary."""
from copy import deepcopy
from pathlib import Path
import unittest

from test_capital_operation_replay_vectors import load, same, sha
from test_capital_refund_composition_vectors import (
    FIXTURE as COMPOSITION_INPUT,
    FIXTURE_SHA256,
    VECTORS as COMPOSITION_OUTPUT,
    VECTORS_SHA256,
)
from test_capital_refund_identity_vectors import AMOUNTS, replay

HERE = Path(__file__).resolve().parent
VECTORS = HERE / 'fixtures/capital_refund_beneficiary_conflict_vectors_v1.json'
SOURCE_PINS = [
    {'path': path.relative_to(HERE).as_posix(), 'sha256': digest}
    for path, digest in ((COMPOSITION_INPUT, FIXTURE_SHA256), (COMPOSITION_OUTPUT, VECTORS_SHA256))
]
SCENARIO = 'R2_partial_refunds_summing_to_gross'
CHECKPOINT_REF = SOURCE_PINS[1]['path'] + '#/scenarios/1/history/1/snapshot'
FORK_AMOUNTS = (30_000, 0, 30_000, 0)
ORIGINAL_AMOUNTS = ((100_000, 0, 100_000, 0), (100_000, 30_000, 70_000, 30_000),
                    (100_000, 100_000, 0, 100_000))
CHANGED_AMOUNTS = (FORK_AMOUNTS, (30_000, 30_000, 0, 30_000), (30_000, 30_000, 0, 30_000))


def check_checkpoint(current, fork, amounts):
    view = current['settlement']['view']
    claim = view['claim']
    same(list(amounts), [claim[field] for field in AMOUNTS])
    same(['buyer', 'REQUESTER'], [claim['refund_beneficiary'], claim['refund_bearer_policy']])
    for public_view in (view, claim):
        same([False, False], [public_view['external_return_closed'], public_view['bank_debit_observed']])

    credit = current['credit']
    same(fork['credit'], credit)
    same([True, 100_000, 100_000, 0], [credit['claim'][key] for key in (
        'snapshot_frozen', 'open_face', 'reserved_open', 'residual_unreserved')])
    same([['adv-r2-1', 'DRAWN', 60_000], ['adv-r2-2', 'DRAWN', 40_000]],
         [[advance[key] for key in ('advance_id', 'phase', 'drawn_exposure')]
          for advance in credit['views']])

    exposure = current['shared_exposure']
    same(fork['shared_exposure'], exposure)
    same(['synthetic-r2-pool', 1, 2],
         [exposure[key] for key in ('group_id', 'claim_count', 'advance_count')])
    same({'group_drawn_exposure': 100_000, 'group_repaid_exposure': 0,
          'group_outstanding_exposure': 100_000, 'group_open_face': 100_000,
          'group_reserved_open': 100_000, 'group_residual_unreserved': 0}, exposure['observable'])


class CapitalRefundBeneficiaryConflictTests(unittest.TestCase):
    def test_paired_replay(self):
        for pin in SOURCE_PINS:
            self.assertEqual(sha((HERE / pin['path']).read_bytes()), pin['sha256'])
        source = load(COMPOSITION_INPUT)
        inputs = source['scenarios'][1]
        baseline = load(COMPOSITION_OUTPUT)['scenarios'][1]
        same([SCENARIO, SCENARIO], [inputs['scenario_id'], baseline['scenario_id']])
        step_ids = ['distribute', 'refund-30', 'refund-70', 'accept-30', 'accept-70', 'redistribute']
        same(step_ids, [step['step_id'] for step in inputs['steps']])
        same(step_ids, [row['step_id'] for row in baseline['history']])
        fork = baseline['history'][1]['snapshot']
        check_checkpoint(fork, fork, FORK_AMOUNTS)

        vectors = load(VECTORS)
        original, changed = vectors['cases']
        requests = deepcopy(inputs['steps'][2:5])
        same(requests, original['requests'])
        same('buyer', requests[0]['arguments']['beneficiary_role'])
        same('seller', changed['requests'][0]['arguments']['beneficiary_role'])
        restored = deepcopy(changed['requests'])
        restored[0]['arguments']['beneficiary_role'] = 'buyer'
        same(requests, restored)
        for request in requests[1:]:
            self.assertEqual(set(request['arguments']), {'amount', 'idempotency_key', 'settlement_id', 'source_id'})

        actual_cases = []
        for case, case_id, checkpoints in (
            (original, 'original_beneficiary', ORIGINAL_AMOUNTS),
            (changed, 'changed_beneficiary', CHANGED_AMOUNTS),
        ):
            with self.subTest(case=case_id):
                replay_input = dict(inputs, setup_steps=inputs['setup_steps'] + inputs['steps'][:2],
                                    steps=deepcopy(case['requests']))
                actual = replay(replay_input)
                same(fork, actual['initial_snapshot'])
                history = actual['history']
                for row, amounts in zip(history, checkpoints, strict=True):
                    with self.subTest(step=row['step_id']):
                        check_checkpoint(row['snapshot'], fork, amounts)
                bind, accept_30, accept_70 = history

                if case_id == 'original_beneficiary':
                    same(baseline['history'][2:5], history)
                else:
                    same({'error': {'type': 'SettlementError', 'code': 'REFUND_BENEFICIARY_CONFLICT'}},
                         bind['result'])
                    same(fork, bind['snapshot'])
                    same({'error': {'type': 'SettlementError', 'code': 'REFUND_ACCEPTANCE_EXCEEDS_OBLIGATION'}},
                         accept_70['result'])
                    same(accept_30['snapshot'], accept_70['snapshot'])
                    settlement = accept_30['snapshot']['settlement']
                    receipt = accept_30['result']['ok']
                    same([False, 'observe_mock_cancel_acceptance', settlement['view']],
                         [receipt[key] for key in ('duplicate', 'applied', 'settlement')])
                    original_journal = baseline['history'][3]['snapshot']['settlement']['journal']
                    same(fork['settlement']['journal'] + original_journal[-1:], settlement['journal'])

                actual_cases.append({
                    'case_id': case_id, 'requests': replay_input['steps'], 'bind_result': bind['result'],
                    'accept_30_result': accept_30['result'], 'expected_result': accept_70['result'],
                    'after': accept_70['snapshot'],
                })
        same({
            'fixture_version': 'capital-refund-beneficiary-conflict/1',
            'fixture_kind': 'SYNTHETIC_REFUND_BENEFICIARY_CONFLICT_VECTORS',
            'synthetic_only': True,
            'provenance': source['provenance'],
            'source_pins': SOURCE_PINS,
            'checkpoint_ref': CHECKPOINT_REF,
            'cases': actual_cases,
        }, vectors)
