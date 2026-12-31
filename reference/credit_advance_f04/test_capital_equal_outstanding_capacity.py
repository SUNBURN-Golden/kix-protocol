"""Source-informed R1 branches. Golden evidence is read only during tests."""
from copy import deepcopy

from integration_gate import test_offline_limits as offline
from integration_gate.catalogue import load_catalogue
from reference.booking_resale_admission import commerce_tuple_assertions as commerce

import capital_frozen_claim_invariant_support as frozen
import test_capital_operation_replay_vectors as replay
import test_capital_sibling_draw_reads as sibling
from shared_exposure import observe_shared_exposure
from test_capital_operation_replay_vectors import same, sha

VECTORS = replay.FIXTURE.with_name('capital_equal_outstanding_capacity_vectors_v1.json')
SOURCES = (
    (replay.FIXTURE.relative_to(offline.ROOT).as_posix(), replay.FIXTURE_SHA256),
    (replay.VECTORS.relative_to(offline.ROOT).as_posix(), replay.VECTORS_SHA256),
    *sibling.SOURCES[2:],
)
VERSION = 'capital-equal-outstanding-capacity/1'
BRANCHES = (
    ('smaller_draw', 'adv-2', range(8, 12), 4),
    ('larger_draw_partial_repay', 'adv-1', range(4, 8), 5),
)
CAPACITY = ('open_face', 'reserved_open', 'residual_unreserved')
ACTOR = 'capital-r1-fixture'


def history(source, branch):
    name, advance, indices, _ = branch
    selected = [('setup_steps', i) for i in (*range(4), *indices)]
    if name == 'larger_draw_partial_repay':
        selected.append(('steps', 4))
    steps = [{'target': 'credit'} | source[key][i] for key, i in selected]
    receipts, settlement, credit = replay.replay_scenario_with_state({'steps': steps[:8]})
    for payment in steps[8:]:
        receipts.append({'result': replay.dispatch(credit, payment)})
    snapshot = replay.snapshot(dict(source, advance_ids=[advance]), settlement, credit)
    return dict(case_id=name, advance_id=advance, claim_id=source['claim_id'],
                group_id=source['group_id'], limit=source['limit'],
                source_step_refs=[f'{SOURCES[0][0]}#/scenarios/0/{key}/{i}' for key, i in selected],
                steps=[dict(step, result=row['result'])
                       for step, row in zip(steps, receipts, strict=True)]), snapshot


def projection(snapshot):
    view, = snapshot['credit']['views']
    claim = snapshot['credit']['claim']
    totals = {k: view[k] for k in sibling.EXPOSURE_FIELDS}
    return dict(caller_supplied_membership=dict(group_id=snapshot['shared_exposure']['group_id'],
                                                advance_ids=[view['advance_id']]),
                currency=claim['currency'], totals=totals,
                exposure_by_advance={view['advance_id']: dict(draw_id=view['draw_id'], **totals)},
                claim={k: claim[k] for k in sibling.CLAIM_FIELDS},
                claim_count=1, drawn_advance_count=1, reserved_open=claim['reserved_open'])


class EqualOutstandingTests(offline._CommerceDispatchCase):
    def setUp(self):
        self.vectors = replay.load(VECTORS)
        self.cases = self.vectors['cases']

    def test_complete_history_vectors(self):
        sources = [self._pinned_json(p, h) for p, h in SOURCES[:2]]
        source = sources[0]['scenarios'][0]
        for pack in sources:
            self.assertEqual(pack['scenarios'][0]['scenario_id'], 'R1_note_identity_and_historical_receipts')
        same(self.vectors, dict(fixture_version=VERSION, synthetic_only=True,
                                provenance=replay.PROVENANCE, cases=self.cases,
                                source_pins=[dict(path=p, sha256=h) for p, h in SOURCES],
                                profile_ref=self.vectors['profile_ref']))
        for case, branch in zip(self.cases, BRANCHES, strict=True):
            inputs, snapshot = history(source, branch)
            reads = case['expected_result']['ok']['reads']
            same(case, dict(inputs, expected_result={'ok': dict(
                snapshot=snapshot, reads=reads, projection=projection(snapshot))}))

    def test_frozen_face_and_reservation(self):
        first, second = [case['expected_result']['ok']['snapshot'] for case in self.cases]
        same(first['settlement'], second['settlement'])
        committed = first['settlement']['view']
        self.assertEqual(committed['phase'], 'COMMITTED')
        face = committed['claim']
        for case, snap in zip(self.cases, (first, second)):
            same(case['steps'][4]['arguments']['face'], face)
            for row in [*snap['credit']['views'], snap['credit']['claim']]:
                for field in ('trade_id', 'claim_id', 'currency'):
                    self.assertEqual(row[field], face[field])
                self.assertIs(row['snapshot_frozen'], True)
                self.assertEqual((row['open_face'], row['confirmed_cash_on_face']), (100000, 97000))

    def _reconcile(self, case):
        result = case['expected_result']['ok']
        snap = result['snapshot']
        view, = snap['credit']['views']
        self.assertEqual((view['phase'], view['note_status']), ('DRAWN', 'NOTED'))
        offer, _, _, draw, *payments = case['steps'][4:]
        self.assertEqual(draw['result']['ok']['applied'], 'draw')
        self.assertEqual(draw['arguments']['draw_id'], view['draw_id'])
        drawn = offer['arguments']['amount']
        for payment in payments:
            self.assertEqual(payment['result']['ok']['applied'], 'repay')
            self.assertEqual(payment['arguments']['sequence'], 1)
        repaid = sum(p['arguments']['amount'] for p in payments)
        exposure = (drawn, repaid, drawn - repaid)
        # Only one accepted draw note in this history and no release.
        reserved = draw['result']['ok']['credit']['amount']
        face = sum(o['outstanding'] for o in offer['arguments']['face']['obligations'])
        advance, claim = [read['response']['result'] for read in result['reads']]
        group = snap['shared_exposure']
        totals = {k.removeprefix('group_'): v for k, v in group['observable'].items()}
        for row in (view, advance, result['projection']['totals'], totals):
            same([row[k] for k in sibling.EXPOSURE_FIELDS], exposure)
        for row in (view, snap['credit']['claim'], advance, claim, result['projection']['claim'],
                    group['claims'][0], totals):
            self.assertEqual(row['reserved_open'], reserved, 'reservation differs from draw history')
            self.assertEqual((row['open_face'], row['residual_unreserved']), (face, face - reserved))
        self.assertEqual(result['projection']['reserved_open'], reserved)
        return (*exposure, reserved, face - reserved)

    def test_equal_outstanding_different_capacity(self):
        self.assertEqual([self._reconcile(case) for case in self.cases],
                         [(30000, 0, 30000, 30000, 70000), (40000, 10000, 30000, 40000, 60000)])

    def test_rejects_cross_history_capacity(self):
        for original, other in zip(self.cases, reversed(self.cases)):
            case = deepcopy(original)
            result = case['expected_result']['ok']
            donor = other['expected_result']['ok']['projection']
            self.assertEqual(result['projection']['totals']['outstanding_exposure'],
                             donor['totals']['outstanding_exposure'])
            # Substitute only capacity, preserving subject IDs, receipts and exposure.
            snap = result['snapshot']
            group = snap['shared_exposure']
            for row in (snap['credit']['views'][0], snap['credit']['claim'], group['claims'][0],
                        result['projection']['claim'], *(r['response']['result'] for r in result['reads'])):
                for key in ('reserved_open', 'residual_unreserved'):
                    row[key] = donor['claim'][key]
            result['projection']['reserved_open'] = donor['reserved_open']
            for key in ('reserved_open', 'residual_unreserved'):
                group['observable']['group_' + key] = donor['claim'][key]
            with self.subTest(case=case['case_id']), self.assertRaisesRegex(
                    AssertionError, 'reservation differs from draw history'):
                self._reconcile(case)

    def test_shared_exposure_binding(self):
        for case in self.cases:
            snap = case['expected_result']['ok']['snapshot']
            group = snap['shared_exposure']
            same(group, observe_shared_exposure('synthetic-pool', snap['credit']['views'], limit=60000))
            same(group['mapping'], dict(code='SHARED_EXPOSURE_NOT_BOUND',
                                        contract_status='NOT_BOUND', repair='NONE'))
            same([group[k] for k in ('advance_count', 'claim_count', 'within_limit',
                                     'authorizes_exposure', 'mutates_state')], [1, 1, True, False, False])

    def test_frozen_claim_invariants(self):
        observations = []
        for case in self.cases:
            snapshot = case['expected_result']['ok']['snapshot']
            report = frozen.evaluate_unit(VERSION, case['case_id'], snapshot)
            self.assertEqual(report['findings'], [])
            for i in (0, 1, 2, 4, 5, 6):
                self.assertEqual(report['statuses'][frozen.INVARIANTS[i]], 'checked')
            self.assertTrue(report['face_observations'])
            observations.extend(report['face_observations'])
        findings, checked = frozen.evaluate_frozen_face_constancy(VERSION, observations)
        self.assertEqual(findings, [])
        self.assertEqual(checked, {('__unit__', 'claim-1')})

    def _gate_reads(self, case, snapshot, watermark, document, bindings):
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        for step in case['steps']:
            request = dict(operationId='write-' + step['step_id'], actor=ACTOR,
                           action=step['target'] + '_' + step['operation'], body=step['arguments'])
            status, reply, _ = self._route_read(gate, sibling.METHOD, sibling.PATH, request)
            same((status, reply), (200, step['result']['ok']))
        credit = snapshot['credit']
        reads = []
        for field, expected in [('advance_id', credit['views'][0]), ('claim_id', credit['claim'])]:
            query = 'get_credit_' + field.removesuffix('_id')
            key, ref, schema = bindings[query]
            body = {field: case[field]}
            self.assertTrue(self._matches_schema(schema, body, document))
            request = dict(operationId='read-' + case[field], actor=ACTOR, action=query, body=body)
            before = commerce.snapshot(gate.fsm)
            status, reply, audit = self._route_read(gate, sibling.METHOD, sibling.PATH, request)
            after = commerce.snapshot(gate.fsm)
            self.assertEqual(set(before), sibling.MACHINES)
            same(before, after)
            for machine in ('credit', 'settlement'):
                same(before[machine], (snapshot[machine]['canonical_state'], snapshot[machine]['journal']))
            self.assertEqual(len(before['credit'][1]), watermark)
            self.assertEqual((status, audit['journalDecision']), (200, 'inactive'))
            digest = sha(commerce.canonical(dict(action=query, body=body)).encode())
            same(reply, dict(read_schema_version='0.1', query=query, query_digest=digest,
                             fixture_mode='REFERENCE_IN_MEMORY', result=expected,
                             accepted_through={'journal_entries': watermark}))
            reads.append(dict(binding_key=key, binding_ref=ref, request=request, http_status=status,
                              response=reply, journal=dict(journalDecision=audit['journalDecision'],
                                  entries_before={k: len(v[1]) for k, v in before.items()},
                                  entries_after={k: len(v[1]) for k, v in after.items()})))
        return reads

    def test_socket_free_replay(self):
        offline.setUpModule()
        self.addCleanup(offline.tearDownModule)
        self.catalogue = load_catalogue()
        sources = {p: self._pinned_json(p, h) for p, h in SOURCES[2:]}
        bindings = sibling.CapitalSiblingDrawReadTests._bindings(self, sources)
        for case, branch in zip(self.cases, BRANCHES, strict=True):
            result = case['expected_result']['ok']
            same(result['reads'], self._gate_reads(case, result['snapshot'], branch[-1], *bindings))
