"""Compare an original distribution receipt with allocation of later synthetic cash."""
from __future__ import annotations

import unittest

from credit_fixture import exact_fields
from settlement_credit_boundary_vectors import replay_scenario_with_state
from test_capital_later_statement_vectors import (
    FIXTURE as L1_INPUT,
    FIXTURE_SHA256 as L1_INPUT_SHA256,
    HERE,
    ROOT,
    VECTORS as L1_OUTPUT,
    VECTORS_SHA256 as L1_OUTPUT_SHA256,
    check_execution_flags,
    validate_fixture,
)
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha
from test_capital_refund_composition_vectors import snapshot

VECTORS = HERE / 'fixtures/capital_distribution_receipt_replay_vectors_v1.json'
SOURCE_PINS = [
    {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest}
    for path, digest in ((L1_INPUT, L1_INPUT_SHA256), (L1_OUTPUT, L1_OUTPUT_SHA256))
]
CHECKPOINT_REF = SOURCE_PINS[1]['path'] + '#/scenarios/0/history/3/snapshot'
CASE_STEPS = (('dist_1_replay', 0), ('dist_2_new', 4))


class CapitalDistributionReceiptReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = load(VECTORS)
        exact_fields(cls.vectors, {'fixture_version', 'fixture_kind', 'synthetic_only',
                                   'provenance', 'source_pins', 'checkpoint_ref', 'cases'}, 'vectors')
        same(['capital-distribution-receipt-replay/1', 'SYNTHETIC_DISTRIBUTION_RECEIPT_REPLAY_VECTORS',
              True, PROVENANCE, SOURCE_PINS, CHECKPOINT_REF],
             [cls.vectors[k] for k in ('fixture_version', 'fixture_kind', 'synthetic_only',
                                      'provenance', 'source_pins', 'checkpoint_ref')])
        for pin in SOURCE_PINS:
            same(pin['sha256'], sha((ROOT / pin['path']).read_bytes()))

        cls.inputs = validate_fixture(load(L1_INPUT))
        cls.l1 = load(L1_OUTPUT)['scenarios'][0]
        cls.checkpoint = cls.l1['history'][3]['snapshot']
        cls.cases = cls.vectors['cases']
        same([case_id for case_id, _ in CASE_STEPS], [case['case_id'] for case in cls.cases])
        for case, (_, step) in zip(cls.cases, CASE_STEPS, strict=True):
            exact_fields(case, {'case_id', 'arguments', 'expected_result', 'after'}, 'case')
            same(cls.inputs['steps'][step]['arguments'], case['arguments'])

    def replay_case(self, case):
        setup = self.l1['setup_results']
        history = [{k: row[k] for k in ('step_id', 'target', 'operation', 'result')}
                   for row in self.l1['history'][:4]]
        steps = self.inputs['setup_steps'] + self.inputs['steps'][:4]
        results, settlement, credit = replay_scenario_with_state({'steps': steps})
        same(setup, results[:len(setup)])
        same(history, results[len(setup):])
        before = snapshot(self.inputs, settlement, credit)
        same(self.checkpoint, before)
        self.assertEqual(len(before['settlement']['journal']), 7)
        self.assertEqual(len(before['credit']['journal']), 4)
        claim = before['settlement']['view']['claim']
        same([97_000, 60_000, 37_000],
             [claim[k] for k in ('confirmed_cash', 'distributed_cash', 'undistributed_cash')])

        result = {'ok': settlement.distribute(**case['arguments'])}
        return result, snapshot(self.inputs, settlement, credit)

    def assert_allocation(self, after, allocation):
        before_rows = self.checkpoint['settlement']['view']['claim']['obligations']
        after_rows = after['settlement']['view']['claim']['obligations']
        before_distributed = {row['payee']: row['distributed'] for row in before_rows}
        self.assertEqual(set(allocation), before_distributed.keys())
        self.assertEqual(set(allocation), {row['payee'] for row in after_rows})
        for row in after_rows:
            payee = row['payee']
            delta = row['distributed'] - before_distributed[payee]
            self.assertEqual(delta, allocation[payee], f'{payee} newly allocated KRW')

    def test_distribution_receipt_replay(self):
        replay_case, new_case = self.cases
        initial = self.l1['history'][0]['result']['ok']
        later = self.l1['history'][4]

        replay_result, replay_after = self.replay_case(replay_case)
        same({'ok': dict(initial, duplicate=True, applied=None)}, replay_result)
        same({'organizer': 60_000, 'platform': 0}, replay_result['ok']['effect'])
        same(5, replay_result['ok']['settlement']['accepted_entries'])
        same(self.checkpoint, replay_after)
        self.assert_allocation(replay_after, {'organizer': 0, 'platform': 0})

        new_result, new_after = self.replay_case(new_case)
        same(later['result'], new_result)
        same(later['snapshot'], new_after)
        new_receipt = new_result['ok']
        same([False, 'distribute'], [new_receipt['duplicate'], new_receipt['applied']])
        same({'organizer': 35_000, 'platform': 2_000}, new_receipt['effect'])
        self.assert_allocation(new_after, new_receipt['effect'])
        new_settlement = new_after['settlement']
        same(self.checkpoint['settlement']['journal'] + [{
            'op': 'distribute', 'settlement_id': 'claim-1', 'idempotency_key': 'dist-2',
            'body': {'order': ['organizer', 'platform']},
        }], new_settlement['journal'])
        new_claim = new_settlement['view']['claim']
        same(0, new_claim['undistributed_cash'])
        same({'organizer': 0, 'platform': 3_000},
             {row['payee']: row['outstanding'] for row in new_claim['obligations']})

        for case, result, after in ((replay_case, replay_result, replay_after),
                                    (new_case, new_result, new_after)):
            with self.subTest(case=case['case_id']):
                same(case['expected_result'], result)
                same(case['after'], after)
                claim = after['settlement']['view']['claim']
                same(['REQUESTER', 10_000, 0],
                     [claim[k] for k in ('refund_bearer_policy', 'refund_outstanding', 'refund_accepted')])
                same(self.checkpoint['credit'], after['credit'])
                same(self.checkpoint['shared_exposure'], after['shared_exposure'])
                credit = after['credit']['claim']
                same([True, 100_000, 60_000],
                     [credit[k] for k in ('snapshot_frozen', 'open_face', 'confirmed_cash_on_face')])
                advance = after['credit']['views'][0]
                same(['adv-1', 15_000, 0, 15_000], [advance[k] for k in (
                    'advance_id', 'drawn_exposure', 'repaid_exposure', 'outstanding_exposure',
                )])
                check_execution_flags(self, [result, after])

    def test_historical_effect_as_new_allocation_fails(self):
        result, after = self.replay_case(self.cases[0])
        with self.assertRaisesRegex(AssertionError, 'organizer newly allocated KRW'):
            self.assert_allocation(after, result['ok']['effect'])
