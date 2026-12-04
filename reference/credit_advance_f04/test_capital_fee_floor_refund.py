"""Replay the first whole synthetic platform fee through F03 recovery."""
import copy
import unittest

from credit_fixture import exact_fields
from settlement_credit_boundary_vectors import FIXTURE_PATH, PROVENANCE, canonical, replay_scenario_with_state
from test_capital_operation_replay_vectors import ROOT, load, same, sha
from test_capital_payee_order_recovery import assert_conservation, assert_payee_rows

PACK = FIXTURE_PATH.with_name('capital_fee_floor_refund_vectors_v1.json')
SOURCE_PATH = 'reference/economics/support.py'
SOURCE_SHA256 = 'f65319deba81ed5b5216b6995d18547448e0762369142ea449a3e84205ec4c69'
SETTLEMENT_SETUP = ('initiate', 'authorize', 'capture', 'commit')
CREDIT_OPERATIONS = ('offer', 'approve', 'bind_settlement', 'draw')
SETTLEMENT_TAIL = ('distribute', 'bind_refund')
ORGANIZER_ROW = {'payee': 'organizer-1', 'face': 33, 'distributed': 33,
                 'cancelled_unpaid': 0, 'recovery_due': 33, 'outstanding': 0}
PLATFORM_ROW = {'payee': 'platform', 'face': 1, 'distributed': 1,
                'cancelled_unpaid': 0, 'recovery_due': 1, 'outstanding': 0}


class CapitalFeeFloorRefundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load(PACK)

    def test_fee_floor_refund(self):
        # Economics prepends sibling reference paths. Import it after F04 discovery.
        from reference.economics import support

        exact_fields(self.pack, {'fixture_version', 'fixture_kind', 'synthetic_only',
                                 'provenance', 'source_pins', 'cases'}, 'pack')
        same(['capital-fee-floor-refund/1', 'SYNTHETIC_CAPITAL_FEE_FLOOR_REFUND', True, PROVENANCE],
             [self.pack[key] for key in ('fixture_version', 'fixture_kind', 'synthetic_only', 'provenance')])
        same([{'path': SOURCE_PATH, 'sha256': SOURCE_SHA256}], self.pack['source_pins'])
        self.assertEqual(sha((ROOT / SOURCE_PATH).read_bytes()), SOURCE_SHA256)
        policy = support.make_policies().authenticate('fee-1', 'PRIMARY_FEE_BPS')
        same({'kind': 'PRIMARY_FEE_BPS', 'fee_bps': 300, 'residual_payee': 'organizer-1',
              'fee_payee': 'platform'}, policy)
        same(['gross_33', 'gross_34'], [case['case_id'] for case in self.pack['cases']])
        for case, gross, expected_rows in zip(self.pack['cases'], (33, 34),
                                             ([ORGANIZER_ROW], [ORGANIZER_ROW, PLATFORM_ROW])):
            with self.subTest(case=case['case_id']):
                self._check_case(case, gross, policy, expected_rows)

    def _check_case(self, case, gross, policy, expected_rows):
        exact_fields(case, {'case_id', 'steps', 'prior_results', 'expected_result',
                            'credit_checkpoints'}, case['case_id'])
        for step in case['steps']:
            exact_fields(step, {'step_id', 'target', 'operation', 'arguments'}, case['case_id'])
        same([*[['settlement', op] for op in SETTLEMENT_SETUP],
              *[['credit', op] for op in CREDIT_OPERATIONS],
              *[['settlement', op] for op in SETTLEMENT_TAIL]],
             [[step['target'], step['operation']] for step in case['steps']])
        args = {step['operation']: step['arguments'] for step in case['steps']}
        settlement_id = args['initiate']['settlement_id']
        advance_id = args['offer']['advance_id']
        same(policy, args['initiate']['policy'])
        same([gross, gross, 0, 0, 0, 0],
             [args['commit'][key] for key in ('gross', 'amount', 'fee', 'tax', 'held', 'adjustment')])
        same([1, settlement_id], [args['offer']['amount'], args['bind_settlement']['settlement_id']])
        same([row['payee'] for row in expected_rows], args['distribute']['order'])
        same(gross, args['bind_refund']['amount'])

        checkpoints = {}

        def capture_checkpoint(label, credit):
            checkpoints[label] = {
                'credit': credit.view(advance_id),
                'claim': credit.view_claim(settlement_id),
                'journal': credit.export_journal(),
            }

        def observe(step, settlement, credit):
            operation = step['operation']
            if operation == 'offer':
                live_claim = settlement.view(settlement_id)['claim']
                self.assertEqual(canonical(step['arguments']['face']), canonical(live_claim))
            elif operation == 'distribute':
                capture_checkpoint('after_draw', credit)
            elif operation == 'bind_refund':
                capture_checkpoint('after_distribution', credit)

        rows, settlement, credit = replay_scenario_with_state(case, observe)
        capture_checkpoint('after_refund', credit)
        same(case['prior_results'], rows[:-1])
        same(case['expected_result'], rows[-1]['result'])
        same(case['credit_checkpoints'], checkpoints)
        receipts = {row['operation']: row['result']['ok'] for row in rows}
        for receipt in receipts.values():
            self.assertIs(receipt['duplicate'], False)
            self.assertIs(receipt['funds_executed'], False)

        commit = receipts['commit']['settlement']
        face = commit['claim']
        self.assertEqual(commit['phase'], 'COMMITTED')
        same([settlement_id, 'KRW', gross, gross, 0, 0],
             [face[key] for key in ('claim_id', 'currency', 'gross', 'confirmed_cash',
                                    'distributed_cash', 'refund_face')])
        same(face, args['offer']['face'])
        same({row['payee']: row['distributed'] for row in expected_rows},
             receipts['distribute']['effect'])

        refund = receipts['bind_refund']['settlement']['claim']
        assert_payee_rows(expected_rows, refund['obligations'])
        assert_conservation(refund['obligations'])
        same([gross, gross, gross, gross, 0, 'FIXTURE_FULL_GROSS_RECLASS', True],
             [refund[key] for key in ('distributed_cash', 'refund_face', 'refund_outstanding',
                                      'recovery_due', 'refund_accepted', 'refund_bearer_policy',
                                      'fixture_reclassified')])
        same([*SETTLEMENT_SETUP, *SETTLEMENT_TAIL],
             [entry['op'] for entry in settlement.export_journal()])

        drawn = checkpoints['after_draw']
        same(list(CREDIT_OPERATIONS), [entry['op'] for entry in drawn['journal']])
        for checkpoint in checkpoints.values():
            same(drawn, checkpoint)
            same(face, checkpoint['journal'][0]['body']['face'])
            for view in (checkpoint['credit'], checkpoint['claim']):
                same([settlement_id, True, gross, False],
                     [view[key] for key in ('claim_id', 'snapshot_frozen', 'open_face', 'funds_executed')])
            advance = checkpoint['credit']
            same(['DRAWN', settlement_id, 1, 0, 1],
                 [advance[key] for key in ('phase', 'settlement_id', 'drawn_exposure',
                                           'repaid_exposure', 'outstanding_exposure')])

    def test_extra_krw_assigned_to_organizer(self):
        case = next(case for case in self.pack['cases'] if case['case_id'] == 'gross_34')
        rows, _, _ = replay_scenario_with_state(case)
        actual = rows[-1]['result']['ok']['settlement']['claim']['obligations']
        expected = [ORGANIZER_ROW, PLATFORM_ROW]
        assert_payee_rows(expected, actual)
        shifted = copy.deepcopy(actual)
        payees = {row['payee']: row for row in shifted}
        payees['organizer-1']['recovery_due'] = 34
        payees['platform']['recovery_due'] = 0
        self.assertEqual(sum(row['recovery_due'] for row in shifted), 34)
        assert_conservation(shifted)
        with self.assertRaisesRegex(AssertionError, 'complete canonical value mismatch'):
            assert_payee_rows(expected, shifted)
