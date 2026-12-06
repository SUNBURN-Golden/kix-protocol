"""Replay settlement-qualified statement records through two frozen F04 claims."""
from copy import deepcopy
from pathlib import Path
import unittest

from credit_fsm import CreditMachine
from settlement_credit_boundary_vectors import canonical
from fake_statement_source import FakeStatementSource
from settlement_fsm import SettlementMachine
from shared_exposure import observe_shared_exposure
from statement_adapter import StatementAdapter
from statement_source import StatementRecord
from test_capital_companion_evidence_index import (
    STATEMENT_MOVEMENT_SCOPE_SOURCE_PINS, STATEMENT_MOVEMENT_SCOPE_VECTORS,
)
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha

ROOT = Path(__file__).resolve().parents[2]
VECTORS = Path(__file__).with_name('fixtures') / STATEMENT_MOVEMENT_SCOPE_VECTORS
HEADER = {
    'fixture_version': 'capital-statement-movement-scope/1',
    'fixture_kind': 'SYNTHETIC_STATEMENT_MOVEMENT_SCOPE_VECTORS',
    'synthetic_only': True,
    'provenance': PROVENANCE,
    'source_pins': [{'path': path, 'sha256': digest} for path, digest in STATEMENT_MOVEMENT_SCOPE_SOURCE_PINS],
}


def history_inputs():
    inputs = []
    for path, digest in STATEMENT_MOVEMENT_SCOPE_SOURCE_PINS:
        pinned = ROOT / path
        same(digest, sha(pinned.read_bytes()))
        inputs.append(load(pinned))
    cross_claim, reobserved = inputs
    h1 = cross_claim['scenarios'][0]
    setup = {step['step_id']: step['arguments'] for step in h1['setup_steps']}
    first, _, new = reobserved['cases']
    gross = setup['initiate-a']['gross']
    cases = []
    for case_id, second in (('shared_movement_id', first), ('distinct_movement_ids', new)):
        members, records = [], []
        for letter, source_case in zip(('a', 'b'), (first, second), strict=True):
            initiate = dict(setup[f'initiate-{letter}'], gross=gross)
            settlement_id = initiate['settlement_id']
            record: StatementRecord = dict(source_case['record'], settlement_id=settlement_id)
            offer = {key: value for key, value in setup[f'offer-{letter}1'].items() if key != 'face'}
            members.append({
                'initiate': initiate,
                'authorize': setup[f'authorize-{letter}'],
                'capture': setup[f'capture-{letter}'],
                'commit': {
                    'operation': 'commit',
                    'settlement_id': settlement_id,
                    'movement_id': record['movement_id'],
                    'idempotency_key': setup[f'commit-{letter}']['idempotency_key'],
                },
                'offer': offer,
                'approve': setup[f'approve-{letter}1'],
                'bind_settlement': setup[f'bind_settlement-{letter}1'],
                'draw': setup[f'draw-{letter}1'],
            })
            records.append(record)
        cases.append({
            'case_id': case_id,
            'requests': {'members': members, 'group_id': h1['group_id'], 'limit': h1['limit']},
            'records': records,
        })
    return cases


def replay(case):
    settlement = SettlementMachine()
    credit = CreditMachine(settlement_source=settlement)
    source = FakeStatementSource(recordings={
        (record['settlement_id'], record['movement_id']): canonical(record).decode('utf-8')
        for record in case['records']
    })
    adapter = StatementAdapter(settlement, source)
    requests = case['requests']
    members = requests['members']
    commits, draws = [], []
    for member in members:
        settlement.initiate(**member['initiate'])
        settlement.authorize(**member['authorize'])
        settlement.capture(**member['capture'])
        commits.append(adapter.apply(**member['commit']))
    for member, commit in zip(members, commits, strict=True):
        face = commit['settlement']['claim']
        credit.offer(**member['offer'], face=face)
        credit.approve(**member['approve'])
        credit.bind_settlement(**member['bind_settlement'])
        draws.append(credit.draw(**member['draw']))
    claims = [credit.view_claim(member['initiate']['settlement_id']) for member in members]
    views = [credit.view(member['draw']['advance_id']) for member in members]
    return {'ok': {
        'source_calls': [list(pair) for pair in source.calls],
        'commit_receipts': commits,
        'draw_receipts': draws,
        'settlement_journal': settlement.export_journal(),
        'credit_journal': credit.export_journal(),
        'frozen_claims': claims,
        'advance_views': views,
        'shared_exposure': observe_shared_exposure(requests['group_id'], views, limit=requests['limit']),
    }}


class CapitalStatementMovementScopeTests(unittest.TestCase):
    def assert_attribution(self, case, result):
        members = case['requests']['members']
        records = {(row['settlement_id'], row['movement_id']): row for row in case['records']}
        same([2, 2], [len(members), len(result['source_calls'])])
        commit_entries = [e for e in result['settlement_journal'] if e['op'] == 'commit']
        offer_entries = [e for e in result['credit_journal'] if e['op'] == 'offer']
        for i, (member, lookup, commit_entry, offer_entry) in enumerate(zip(
            members, result['source_calls'], commit_entries, offer_entries, strict=True,
        )):
            request = member['commit']
            sid, movement_id = request['settlement_id'], request['movement_id']
            trade_id = member['initiate']['trade_id']
            advance_id, draw_id = member['draw']['advance_id'], member['draw']['draw_id']
            same([sid, movement_id], lookup)
            self.assertIn((sid, movement_id), records, f'missing settlement-qualified record: {sid}')
            body = {key: value for key, value in records[sid, movement_id].items() if key != 'settlement_id'}
            same({'op': 'commit', 'settlement_id': sid, 'idempotency_key': request['idempotency_key'],
                  'body': body}, commit_entry)

            receipt = result['commit_receipts'][i]
            settlement = receipt['settlement']
            face = settlement['claim']
            same(['commit', False, 'COMMITTED', sid, movement_id, trade_id, 100_000, 'KRW'],
                 [receipt['applied'], receipt['duplicate'], settlement['phase'], settlement['settlement_id'],
                  settlement['commit_movement_id'], settlement['trade_id'], settlement['gross'],
                  settlement['currency']])
            same([sid, trade_id, 100_000, 60_000, 'KRW'],
                 [face['claim_id'], face['trade_id'], face['gross'], face['confirmed_cash'], face['currency']])
            same([advance_id, member['offer']['idempotency_key'], face],
                 [offer_entry['advance_id'], offer_entry['idempotency_key'], offer_entry['body']['face']])

            draw = result['draw_receipts'][i]
            claim = result['frozen_claims'][i]
            view = result['advance_views'][i]
            same(['draw', False, view], [draw['applied'], draw['duplicate'], draw['credit']])
            same(draw_id, draw['effect']['draw_id'])
            same([sid, trade_id, 100_000, 60_000],
                 [claim['claim_id'], claim['trade_id'], claim['open_face'], claim['confirmed_cash_on_face']])
            same([sid, sid, trade_id, advance_id, draw_id, 'DRAWN', 'MOCK_COMMIT_OBSERVED', True, 100_000, 60_000],
                 [view['settlement_id'], view['claim_id'], view['trade_id'], view['advance_id'], view['draw_id'],
                  view['phase'], view['settlement_gate'], view['snapshot_frozen'],
                  view['open_face'], view['confirmed_cash_on_face']])
        same(len(members), len(case['records']))

    def assert_exposure(self, result):
        outstanding, membership = [], []
        for view, drawn in zip(result['advance_views'], (40_000, 50_000), strict=True):
            same([drawn, 0], [view['drawn_exposure'], view['repaid_exposure']])
            amount = view['drawn_exposure'] - view['repaid_exposure']
            same(amount, view['outstanding_exposure'])
            outstanding.append(amount)
            membership.append({
                'claim_id': view['claim_id'], 'trade_id': view['trade_id'],
                'advance_ids': [view['advance_id']], 'open_face': 100_000,
                'reserved_open': drawn, 'residual_unreserved': 100_000 - drawn,
            })
        group = result['shared_exposure']
        same(['synthetic-h1-pool', 120_000, 2, 2, membership],
             [group['group_id'], group['limit'], group['claim_count'], group['advance_count'], group['claims']])
        same(90_000, sum(outstanding))
        same(sum(outstanding), group['observable']['group_outstanding_exposure'])

    def test_paired_histories(self):
        fixture = load(VECTORS)
        actual_cases = []
        for case, pinned in zip(history_inputs(), fixture['cases'], strict=True):
            with self.subTest(case=case['case_id']):
                same(case, {key: pinned[key] for key in case})
                actual = replay(pinned)
                self.assert_attribution(pinned, actual['ok'])
                self.assert_exposure(actual['ok'])
                actual_cases.append(dict(case, expected_result=actual))
        self.assertEqual(VECTORS.read_bytes(), canonical(dict(HEADER, cases=actual_cases)))

        shared, distinct = (case['expected_result']['ok'] for case in actual_cases)
        same([['claim-h1-a', 'part-1'], ['claim-h1-b', 'part-1']], shared['source_calls'])
        same([['claim-h1-a', 'part-1'], ['claim-h1-b', 'part-1-new']], distinct['source_calls'])
        # The observer sees the same advance views in both histories.
        same(shared['advance_views'], distinct['advance_views'])
        same(shared['shared_exposure'], distinct['shared_exposure'])

    def test_movement_only_collapse_fails(self):
        shared, distinct = deepcopy(load(VECTORS)['cases'])
        for case in (shared, distinct):
            by_movement = {row['movement_id']: row for row in case['records']}
            case['records'] = list(by_movement.values())
            self.assert_exposure(case['expected_result']['ok'])
        with self.assertRaisesRegex(AssertionError, 'missing settlement-qualified record: claim-h1-a'):
            self.assert_attribution(shared, shared['expected_result']['ok'])
        self.assert_attribution(distinct, distinct['expected_result']['ok'])
