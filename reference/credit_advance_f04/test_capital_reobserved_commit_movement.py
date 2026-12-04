"""Compare command replay and movement reuse at the frozen L1 checkpoint."""
from pathlib import Path
import unittest

from credit_fixture import exact_fields
from settlement_credit_boundary_vectors import canonical, replay_scenario_with_state
from fake_statement_source import FakeStatementSource
from settlement_fsm import SettlementError
from statement_adapter import StatementAdapter
from statement_source import StatementRecord
from test_capital_companion_evidence_index import L1_SOURCE_PINS, L1_VECTORS
from test_capital_later_statement_vectors import SCENARIO_ID
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha
from test_capital_refund_composition_vectors import snapshot

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VECTORS = HERE / 'fixtures/capital_reobserved_commit_movement_vectors_v1.json'
HEADER = {
    'fixture_version': 'capital-reobserved-commit-movement/1',
    'fixture_kind': 'SYNTHETIC_REOBSERVED_COMMIT_MOVEMENT_VECTORS',
    'synthetic_only': True,
    'provenance': PROVENANCE,
    'source_pins': [{'path': path, 'sha256': digest} for path, digest in L1_SOURCE_PINS],
    'checkpoint_ref': L1_VECTORS + '#/scenarios/0/initial_snapshot',
}


def replay_comparison():
    for path, digest in L1_SOURCE_PINS:
        same(digest, sha((ROOT / path).read_bytes()))
    inputs = load(ROOT / L1_SOURCE_PINS[0][0])['scenarios'][0]
    pinned = load(ROOT / L1_VECTORS)['scenarios'][0]
    same([SCENARIO_ID, SCENARIO_ID, 8],
         [inputs['scenario_id'], pinned['scenario_id'], len(inputs['setup_steps'])])
    setup, settlement, credit = replay_scenario_with_state({'steps': inputs['setup_steps']})
    same(pinned['setup_results'], setup)
    initial = snapshot(inputs, settlement, credit)
    same(pinned['initial_snapshot'], initial)

    commit = initial['settlement']['journal'][3]
    record = StatementRecord(settlement_id=commit['settlement_id'], **commit['body'])
    new_record: StatementRecord = {**record, 'movement_id': 'part-1-new'}
    source = FakeStatementSource(recordings={
        (item['settlement_id'], item['movement_id']): canonical(item).decode('utf-8')
        for item in (record, new_record)
    })
    adapter = StatementAdapter(settlement, source)
    cases, calls = [], []
    for case_id, operation, key, item in (
        ('commit_replay', 'commit', commit['idempotency_key'], record),
        ('observe_same_movement', 'observe_statement', 'observe-part-1-again', record),
        ('observe_new_movement', 'observe_statement', 'observe-new-60000', new_record),
    ):
        request = {
            'operation': operation,
            'idempotency_key': key,
            'settlement_id': item['settlement_id'],
            'movement_id': item['movement_id'],
        }
        try:
            result = {'ok': adapter.apply(**request)}
        except SettlementError as error:
            result = {'error': {'type': type(error).__name__, 'code': error.code}}
        calls.append((item['settlement_id'], item['movement_id']))
        same(calls, source.calls)
        cases.append({
            'case_id': case_id,
            'request': request,
            'record': item,
            'expected_result': result,
            'after': snapshot(inputs, settlement, credit),
        })
    return initial, pinned['setup_results'][3]['result']['ok'], cases


class CapitalReobservedCommitMovementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.initial, cls.first_receipt, cls.cases = replay_comparison()

    def assert_confirmed_cash(self, claim):
        self.assertIs(type(claim['confirmed_cash']), int, 'confirmed_cash')
        self.assertEqual(60_000, claim['confirmed_cash'], 'confirmed_cash')

    def test_reobserved_commit_movement(self):
        vectors = load(VECTORS)
        exact_fields(vectors, {*HEADER, 'cases'}, 'reobserved movement vector')
        same(HEADER, {key: vectors[key] for key in HEADER})
        same(self.cases, vectors['cases'])

        replay, repeated, new_movement = self.cases
        same({'ok': dict(self.first_receipt, duplicate=True, applied=None)}, replay['expected_result'])
        same(self.initial, replay['after'])

        before = self.initial['settlement']
        original_journal = before['journal']
        same(4, len(original_journal))
        same({'op': 'commit', 'idempotency_key': 'commit-claim-1', 'settlement_id': 'claim-1',
              'body': {'movement_id': 'part-1', 'gross': 60_000, 'amount': 60_000,
                       'fee': 0, 'tax': 0, 'held': 0, 'adjustment': 0, 'adjustment_reason': None}},
             original_journal[3])
        same(replay['record'], repeated['record'])
        same(dict(replay['record'], movement_id='part-1-new'), new_movement['record'])

        after = repeated['after']['settlement']
        appended = dict(original_journal[3], op='observe_statement', idempotency_key='observe-part-1-again')
        same(original_journal + [appended], after['journal'])
        same(dict(before['view'], accepted_entries=5), after['view'])
        same({'ok': dict(self.first_receipt, duplicate=False, applied='observe_statement',
                         effect=None, settlement=after['view'])}, repeated['expected_result'])
        same({'error': {'type': 'SettlementError', 'code': 'SETTLEMENT_EXCEEDS_OPEN_RECEIVABLE'}},
             new_movement['expected_result'])
        same(repeated['after'], new_movement['after'])

        for label, state in [('initial', self.initial)] + [(c['case_id'], c['after']) for c in self.cases]:
            with self.subTest(checkpoint=label):
                claim = state['settlement']['view']['claim']
                same(before['view']['claim'], claim)
                self.assert_confirmed_cash(claim)
                same(40_000, claim['receivable_open'])
                same(self.initial['credit'], state['credit'])
                same(self.initial['shared_exposure'], state['shared_exposure'])
                credit_claim = state['credit']['claim']
                same([True, 100_000], [credit_claim['snapshot_frozen'], credit_claim['open_face']])
                advance = state['credit']['views'][0]
                same(['adv-1', 15_000], [advance['advance_id'], advance['outstanding_exposure']])
                same(15_000, state['shared_exposure']['observable']['group_outstanding_exposure'])
                same(4, len(state['credit']['journal']))

    def test_repeated_movement_as_cash_fails(self):
        repeated = self.cases[1]['after']['settlement']
        claim = repeated['view']['claim']
        self.assert_confirmed_cash(claim)
        counted_cash = sum(entry['body']['amount'] for entry in repeated['journal']
                           if entry['settlement_id'] == 'claim-1' and entry['body'].get('movement_id') == 'part-1')
        same(120_000, counted_cash)
        with self.assertRaisesRegex(AssertionError, r'60000 != 120000 : confirmed_cash'):
            self.assert_confirmed_cash(dict(claim, confirmed_cash=counted_cash))
