"""Replay full-cash and fully held statements before any distribution."""

import unittest

from credit_fixture import exact_fields
from settlement_credit_boundary_vectors import FIXTURE_PATH, PROVENANCE, replay_scenario_with_state
from test_capital_operation_replay_vectors import load, same, sha

PACK = FIXTURE_PATH.with_name('capital_fully_held_statement_vectors_v1.json')
SOURCE_PATH = 'reference/credit_advance_f04/fixtures/settlement_credit_boundary_v1.json'
SOURCE_SHA256 = '16088b7f1170d322c0a0441e159c44151e68a31a24c46cad6c5fd0ded70b0803'
GROSS = 100_000
ADVANCE = 10_000
AVAILABLE_CASH = {'all_cash': 100_000, 'fully_held': 0}


class CapitalFullyHeldStatementTests(unittest.TestCase):
    def test_fully_held_statement(self):
        pack = load(PACK)
        exact_fields(pack, {'fixture_version', 'fixture_kind', 'synthetic_only',
                            'provenance', 'source_pins', 'cases'}, 'pack')
        same(['capital-fully-held-statement/1', 'SYNTHETIC_FULLY_HELD_STATEMENT',
              True, PROVENANCE],
             [pack[key] for key in ('fixture_version', 'fixture_kind', 'synthetic_only', 'provenance')])
        same([{'path': SOURCE_PATH, 'sha256': SOURCE_SHA256}], pack['source_pins'])
        self.assertEqual(sha(FIXTURE_PATH.read_bytes()), SOURCE_SHA256)
        template = next(scenario['steps'] for scenario in load(FIXTURE_PATH)['scenarios']
                        if scenario['scenario_id'] == 'S2_committed_face_no_derivation')
        same(list(AVAILABLE_CASH), [case['case_id'] for case in pack['cases']])

        obligations = []
        for case in pack['cases']:
            case_id = case['case_id']
            cash = AVAILABLE_CASH[case_id]
            with self.subTest(case=case_id):
                exact_fields(case, {'case_id', 'steps', 'prior_results', 'expected_result',
                                    'frozen_claim'}, case_id)
                rows, settlement, credit = replay_scenario_with_state(case)
                same(case['prior_results'], rows[:7])
                self.assertEqual(len(rows), 8)
                same(case['expected_result'], rows[7]['result'])
                receipts = [row['result']['ok'] for row in rows]
                commit = receipts[3]['settlement']
                claim = commit['claim']
                advance = receipts[7]['credit']

                statement = dict(template[3]['arguments'], gross=GROSS, amount=cash,
                                 held=GROSS - cash, fee=0, tax=0, adjustment=0)
                offer = dict(template[5]['arguments'], face=claim)
                same([*template[:3], dict(template[3], arguments=statement),
                      dict(template[5], arguments=offer), *template[6:9]], case['steps'])
                same(['initiate', 'authorize', 'capture', 'commit'],
                     [entry['op'] for entry in settlement.export_journal()])
                journal = credit.export_journal()
                same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
                same(claim, journal[0]['body']['face'])
                same(commit, settlement.view(claim['claim_id']))

                same(['COMMITTED', 'KRW', GROSS, ADVANCE],
                     [commit['phase'], claim['currency'], claim['gross'], offer['amount']])
                same([0, 0, None, cash, cash, GROSS - cash],
                     [claim[key] for key in ('receivable_open', 'distributed_cash', 'distribution_order',
                                             'confirmed_cash', 'undistributed_cash', 'non_cash_accounted')])
                same([['organizer', 95_000], ['platform', 5_000]],
                     [[line['payee'], line['outstanding']] for line in claim['obligations']])
                obligations.append(claim['obligations'])

                frozen = credit.view_claim(claim['claim_id'])
                same(case['frozen_claim'], frozen)
                face = sum(line['outstanding'] for line in claim['obligations'])
                same(GROSS, face)
                for view in (frozen, advance):
                    same([claim['claim_id'], claim['trade_id'], claim['currency'], face,
                          claim['confirmed_cash'], claim['recovery_due'], True],
                         [view[key] for key in ('claim_id', 'trade_id', 'currency', 'open_face',
                                                'confirmed_cash_on_face', 'recovery_due_on_face', 'snapshot_frozen')])
                same(['DRAWN', True, ADVANCE, 'MOCK_EXPOSURE'],
                     [advance[key] for key in ('phase', 'mock_settlement_commit_observed',
                                               'outstanding_exposure', 'exposure_ledger')])
                for observation in (*receipts, commit, claim, frozen, advance):
                    self.assertIs(observation['funds_executed'], False)

        if len(obligations) == 2:
            same(*obligations)

    def test_gross_as_available_cash(self):
        def assert_available_cash(case_id, amount):
            expected = AVAILABLE_CASH[case_id]
            self.assertEqual(amount, expected, f'{case_id}: available cash {amount} != {expected}')

        for case in load(PACK)['cases']:
            case_id = case['case_id']
            with self.subTest(case=case_id):
                claim = case['prior_results'][3]['result']['ok']['settlement']['claim']
                assert_available_cash(case_id, claim['undistributed_cash'])
                if case_id == 'fully_held':
                    with self.assertRaisesRegex(AssertionError, 'fully_held: available cash 100000 != 0'):
                        assert_available_cash(case_id, claim['gross'])
                else:
                    assert_available_cash(case_id, claim['gross'])
