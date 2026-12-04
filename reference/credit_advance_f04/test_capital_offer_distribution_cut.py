"""Compare literal F04 offer faces at the two sides of one synthetic distribution."""
from __future__ import annotations

from copy import deepcopy
import unittest

from credit_fixture import exact_fields
from settlement_credit_boundary_vectors import canonical, replay_scenario_with_state
from test_capital_companion_evidence_index import L1_SOURCE_PINS, L1_VECTORS, ROOT, _resolve
from test_capital_later_statement_vectors import HERE, check_execution_flags, validate_fixture
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha
from test_capital_refund_composition_vectors import snapshot

VECTORS = HERE / 'fixtures/capital_offer_distribution_cut_vectors_v1.json'
VERSION = 'capital-offer-distribution-cut/1'
KIND = 'SYNTHETIC_OFFER_DISTRIBUTION_CUT_VECTORS'
SOURCE_PINS = [{'path': path, 'sha256': digest} for path, digest in L1_SOURCE_PINS]
CASE_CUTS = (
    ('offer_before_distribution', 'setup_results/3', 4),
    ('offer_after_distribution', 'history/0', 5),
)


class CapitalOfferDistributionCutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        vectors = load(VECTORS)
        exact_fields(vectors, {'fixture_version', 'fixture_kind', 'synthetic_only',
                               'provenance', 'source_pins', 'cases'}, 'vectors')
        same([VERSION, KIND, True, PROVENANCE, SOURCE_PINS],
             [vectors[k] for k in ('fixture_version', 'fixture_kind', 'synthetic_only',
                                   'provenance', 'source_pins')])
        for path, digest in L1_SOURCE_PINS:
            same(digest, sha((ROOT / path).read_bytes()))
        cls.inputs = validate_fixture(load(ROOT / L1_SOURCE_PINS[0][0]))
        cls.documents = {L1_VECTORS: load(ROOT / L1_VECTORS)}
        cls.l1 = cls.documents[L1_VECTORS]['scenarios'][0]
        cls.cases = vectors['cases']
        same([case_id for case_id, _, _ in CASE_CUTS], [case['case_id'] for case in cls.cases])
        for case, (_, checkpoint, _) in zip(cls.cases, CASE_CUTS, strict=True):
            exact_fields(case, {'case_id', 'receipt_ref', 'offer_result', 'expected_result', 'after'}, 'case')
            same(f'{L1_VECTORS}#/scenarios/0/{checkpoint}/result/ok', case['receipt_ref'])

    def replay_case(self, accepted_at_offer):
        setup = self.inputs['setup_steps']
        results, settlement, credit = replay_scenario_with_state({'steps': setup[:4]})
        same(self.l1['setup_results'][:4], results)
        commit = results[-1]['result']['ok']
        same(['COMMITTED', 'part-1', 4], [commit['settlement'][key] for key in
                                         ('phase', 'commit_movement_id', 'accepted_entries')])
        initial_distribution = self.inputs['steps'][0]['arguments']
        published_distribution = self.l1['history'][0]
        same(['dist-1', ['organizer', 'platform']],
             [initial_distribution[k] for k in ('idempotency_key', 'order')])

        def distribute():
            receipt = settlement.distribute(**initial_distribution)
            same(published_distribution['result'], {'ok': receipt})
            same({'organizer': 60_000, 'platform': 0}, receipt['effect'])
            return receipt

        source_receipt = distribute() if accepted_at_offer == 5 else commit
        live = settlement.view(self.inputs['claim_id'])
        same(source_receipt['settlement'], live)
        same(accepted_at_offer, live['accepted_entries'])
        self.assertEqual(len(settlement.export_journal()), accepted_at_offer)
        face = deepcopy(live['claim'])
        offer, approve, bind, draw = (step['arguments'] for step in setup[4:])
        offer_result = {'ok': credit.offer(**dict(offer, face=face))}

        if accepted_at_offer == 4:
            distribute()
        journal_before_draw = settlement.export_journal()
        self.assertEqual(len(journal_before_draw), 5)
        same(published_distribution['snapshot']['settlement']['journal'], journal_before_draw)
        credit.approve(**approve)
        credit.bind_settlement(**bind)
        same(['draw-1', 'draw-1'], [draw[k] for k in ('draw_id', 'idempotency_key')])
        draw_result = {'ok': credit.draw(**draw)}
        after = snapshot(self.inputs, settlement, credit)
        same(journal_before_draw, after['settlement']['journal'])
        return source_receipt, face, offer_result, draw_result, after

    def assert_offer_face(self, case, face):
        receipt = _resolve(self.documents, case['receipt_ref'])
        self.assertEqual(canonical(receipt['settlement']['claim']), canonical(face),
                         'offer face differs from source receipt: ' + case['case_id'])
        return receipt

    def test_offer_distribution_cut(self):
        journals = []
        expected = (
            (100_000, 85_000, -60_000, 'NEGATIVE', False),
            (40_000, 25_000, 0, 'ZERO', True),
        )
        for case, (_, _, accepted_at_offer), arithmetic in zip(self.cases, CASE_CUTS, expected, strict=True):
            with self.subTest(case=case['case_id']):
                receipt, face, offer_result, draw_result, after = self.replay_case(accepted_at_offer)
                same(case['offer_result'], offer_result)
                same(case['expected_result'], draw_result)
                same(case['after'], after)
                same(receipt, self.assert_offer_face(case, face))

                settlement = after['settlement']
                journals.append(canonical(settlement['journal']))
                self.assertEqual([entry['op'] for entry in settlement['journal']],
                                 ['initiate', 'authorize', 'capture', 'commit', 'distribute'])
                claim = settlement['view']['claim']
                same(60_000, claim['distributed_cash'])
                same([('organizer', 35_000), ('platform', 5_000)],
                     [(row['payee'], row['outstanding']) for row in claim['obligations']])
                outstanding = sum(row['outstanding'] for row in claim['obligations'])
                self.assertEqual(outstanding, 40_000)

                credit = after['credit']
                self.assertEqual([entry['op'] for entry in credit['journal']],
                                 ['offer', 'approve', 'bind_settlement', 'draw'])
                same(face, credit['journal'][0]['body']['face'])
                advance, = credit['views']
                same(['adv-1', 'DRAWN', True, 15_000, 0, 15_000, 15_000],
                     [advance[k] for k in ('advance_id', 'phase', 'snapshot_frozen', 'drawn_exposure',
                                          'repaid_exposure', 'outstanding_exposure', 'reserved_open')])
                same([False, 'offer'], [offer_result['ok'][k] for k in ('duplicate', 'applied')])
                same([False, 'draw'], [draw_result['ok'][k] for k in ('duplicate', 'applied')])
                same(advance, draw_result['ok']['credit'])

                open_face, residual, gap, sign, within_tolerance = arithmetic
                self.assertEqual(sum(row['outstanding'] for row in face['obligations']), open_face)
                self.assertEqual(open_face - advance['reserved_open'], residual)
                same([True, open_face, 15_000, residual],
                     [credit['claim'][k] for k in ('snapshot_frozen', 'open_face', 'reserved_open',
                                                   'residual_unreserved')])
                exposure = after['shared_exposure']
                same({'group_drawn_exposure': 15_000, 'group_repaid_exposure': 0,
                      'group_outstanding_exposure': 15_000, 'group_open_face': open_face,
                      'group_reserved_open': 15_000, 'group_residual_unreserved': residual},
                     exposure['observable'])
                same([1, 1, self.inputs['group_id'], 100_000, True],
                     [exposure[k] for k in ('advance_count', 'claim_count', 'group_id', 'limit', 'within_limit')])
                variance = after['variance']
                self.assertEqual(outstanding - open_face, gap)
                same({'settlement_outstanding': outstanding, 'credit_open_face': open_face},
                     variance['observable'])
                same([gap, sign, 0, within_tolerance],
                     [variance[k] for k in ('variance', 'sign', 'tolerance', 'within_tolerance')])
                for observed, code in ((variance, 'SETTLEMENT_VARIANCE_NOT_BOUND'),
                                       (exposure, 'SHARED_EXPOSURE_NOT_BOUND')):
                    same({'code': code, 'contract_status': 'NOT_BOUND', 'repair': 'NONE'}, observed['mapping'])
                    same([True, False, False, 'NOT_BOUND'], [observed[k] for k in
                         ('fail_closed', 'mutates_state', 'authorizes_exposure', 'refund_component')])
                check_execution_flags(self, [receipt, offer_result, draw_result, after])
        self.assertEqual(journals, [canonical(self.l1['history'][0]['snapshot']['settlement']['journal'])] * 2)

    def test_swapped_source_receipts(self):
        early, late = deepcopy(self.cases)
        early['receipt_ref'], late['receipt_ref'] = late['receipt_ref'], early['receipt_ref']
        for case in (early, late):
            with self.subTest(case=case['case_id']):
                face = case['after']['credit']['journal'][0]['body']['face']
                with self.assertRaisesRegex(AssertionError, 'offer face differs from source receipt: ' + case['case_id']):
                    self.assert_offer_face(case, face)
