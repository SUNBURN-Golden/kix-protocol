"""S6 singleton substitution at one frozen checkpoint. Membership is caller-supplied."""
import copy
import hashlib
from pathlib import Path
import unittest

from credit_fixture import decode_json
from settlement_credit_boundary_vectors import replay_scenario_with_state
from shared_exposure import canonical, observe_shared_exposure
from test_capital_companion_evidence_index import _resolve

ROOT = Path(__file__).resolve().parents[2]
BASE = 'reference/credit_advance_f04/fixtures/'
PACK = BASE + 'capital_equal_member_substitution_vectors_v1.json'
SOURCE = BASE + 'settlement_credit_boundary_v1.json'
VECTORS = BASE + 'settlement_credit_boundary_vectors_v1.json'
PINS = {
    SOURCE: '16088b7f1170d322c0a0441e159c44151e68a31a24c46cad6c5fd0ded70b0803',
    VECTORS: 'f4e44f4a2f54c53de63f9fc7f94933c35453f9826992aadcd912a45fef0f26ce',
}
SCENARIO = 'S6_reconciliation_gap_reported_no_repair'
IDS = ['adv-gap-1', 'adv-gap-2']
MEMBERS = {'first_only': [0], 'second_only': [1], 'full': [0, 1]}
PREFIX = PACK + '#/checkpoint/'


def live_views(credit):
    return [credit.view(key) for key in IDS], credit.view_claim('stl-s6')


def replay():
    documents = {}
    for path, digest in PINS.items():
        raw = (ROOT / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise AssertionError(path)
        documents[path] = decode_json(raw.decode())
    scenario = _resolve(documents, SOURCE + '#/scenarios/5')
    steps, settlement, credit = replay_scenario_with_state(scenario)
    views, claim = live_views(credit)
    checkpoint = dict(scenario_id=SCENARIO, scenario_ref=SOURCE + '#/scenarios/5',
                      final_step_ref=VECTORS + '#/scenarios/5/steps/16',
                      group_id='synthetic-s6-pool', limit=20_000, credit_views=views, claim=claim)
    return documents, steps, settlement, credit, checkpoint


def comparison(checkpoint):
    cases = []
    for name, members in MEMBERS.items():
        views = [checkpoint['credit_views'][i] for i in members]
        result = observe_shared_exposure(checkpoint['group_id'], views, limit=checkpoint['limit'])
        cases.append(dict(case_id=name, group_id_ref=PREFIX + 'group_id', limit_ref=PREFIX + 'limit',
                          view_refs=[PREFIX + f'credit_views/{i}' for i in members],
                          expected_result={'ok': result}))
    return dict(fixture_version='capital-equal-member-substitution/1',
                fixture_kind='SYNTHETIC_EQUAL_MEMBER_SUBSTITUTION', synthetic_only=True,
                contract='docs/contracts/CREDIT_ADVANCE_F04.md#7.12',
                source_pins=[dict(path=p, sha256=h) for p, h in PINS.items()],
                checkpoint=checkpoint, cases=cases)


def without_ids(result):
    normalized = copy.deepcopy(result)
    normalized['ok']['claims'][0].pop('advance_ids')
    return canonical(normalized)


class CapitalEqualMemberSubstitutionTests(unittest.TestCase):
    def setUp(self):
        self.documents, self.steps, self.settlement, self.credit, self.checkpoint = replay()
        self.raw = (ROOT / PACK).read_bytes()
        self.pack = decode_json(self.raw.decode())

    def test_source_pins_and_checkpoint(self):
        source = _resolve(self.documents, self.checkpoint['scenario_ref'])
        self.assertEqual(source['scenario_id'], SCENARIO)
        self.assertEqual(canonical(dict(scenario_id=SCENARIO, steps=self.steps)),
                         canonical(_resolve(self.documents, VECTORS + '#/scenarios/5')))
        self.assertEqual(len(self.steps), 17)
        self.assertEqual([s['step_id'] for s in self.steps[13:]], [
            's6-draw-2', 's6-view-claim', 's6-settlement-reconcile', 's6-credit-reconcile'])
        self.assertEqual(canonical(self.steps[-1]),
                         canonical(_resolve(self.documents, self.checkpoint['final_step_ref'])))
        self.assertEqual(self.raw, canonical(comparison(self.checkpoint)))
        for view in self.checkpoint['credit_views']:
            self.assertEqual(view['phase'], 'DRAWN')
            self.assertIs(view['snapshot_frozen'], True)
            self.assertEqual(view['claim_id'], 'stl-s6')

    def verify_case(self, case):
        members = MEMBERS[case['case_id']]
        self.assertEqual(case['view_refs'], [PREFIX + f'credit_views/{i}' for i in members],
                         'member reference')
        docs = {PACK: self.pack}
        views = [_resolve(docs, ref) for ref in case['view_refs']]
        group = _resolve(docs, case['group_id_ref'])
        limit = _resolve(docs, case['limit_ref'])

        def snapshot():
            return canonical([self.settlement.canonical_state(), self.settlement.export_journal(),
                              self.credit.canonical_state(), self.credit.export_journal(),
                              live_views(self.credit), views])

        before = snapshot()
        result = observe_shared_exposure(group, views, limit=limit)
        self.assertEqual(before, snapshot())
        report = result
        result = {'ok': report}
        n = len(members)
        self.assertEqual(len(report['claims']), 1)
        self.assertEqual(report['claims'][0]['advance_ids'], [IDS[i] for i in members])
        self.assertEqual(canonical(case['expected_result']), canonical(result), 'member report')
        expected = dict(advance_count=n, claim_count=1, limit=20_000, within_limit=True,
                        fail_closed=True, legal_debtor_bound=False, mutates_state=False,
                        authorizes_exposure=False, refund_component='NOT_BOUND',
                        mapping=dict(code='SHARED_EXPOSURE_NOT_BOUND', contract_status='NOT_BOUND',
                                     repair='NONE'),
                        observable=dict(group_drawn_exposure=n * 10_000, group_repaid_exposure=0,
                                        group_outstanding_exposure=n * 10_000, group_open_face=100_000,
                                        group_reserved_open=20_000, group_residual_unreserved=80_000))
        self.assertEqual(canonical({k: report[k] for k in expected}), canonical(expected))
        return result

    def test_equal_member_substitution(self):
        first, second, full = [self.verify_case(case) for case in self.pack['cases']]
        self.assertNotEqual(first, second)
        self.assertEqual(without_ids(first), without_ids(second))
        for field in ('open_face', 'reserved_open', 'residual_unreserved'):
            self.assertEqual(full['ok']['observable']['group_' + field], self.checkpoint['claim'][field])

    def test_detached_member_substitution_is_rejected(self):
        first, second = copy.deepcopy(self.pack['cases'][:2])
        self.assertEqual(without_ids(first['expected_result']), without_ids(second['expected_result']))
        crossed = dict(first, view_refs=second['view_refs'])
        with self.assertRaisesRegex(AssertionError, 'member reference'):
            self.verify_case(crossed)
        first['expected_result']['ok']['claims'][0]['advance_ids'] = [IDS[1]]
        with self.assertRaisesRegex(AssertionError, 'member report'):
            self.verify_case(first)
