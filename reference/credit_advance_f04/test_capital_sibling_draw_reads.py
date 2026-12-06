"""Socket-free Capital observations at the two P1 draw cuts."""
from copy import deepcopy

from integration_gate import test_offline_limits as offline
from integration_gate.catalogue import load_catalogue
from reference.booking_resale_admission import commerce_tuple_assertions as commerce

from test_capital_operation_replay_vectors import canonical, load, sha
from test_capital_predraw_terminal_vectors import (
    ADVANCES, CLAIM, FIXTURE as P1_INPUT, FIXTURE_SHA256 as P1_INPUT_SHA256,
    SCENARIO, VECTORS as P1_VECTORS, VECTORS_SHA256 as P1_VECTORS_SHA256,
)

ROOT = offline.ROOT
VECTORS = P1_INPUT.with_name('capital_sibling_draw_reads_vectors_v1.json')
TRANSPORT = offline.COMMERCE_READ_TRANSPORT
PROFILE = 'read-model-reference-1'
MANIFEST = f'sdk/compat/manifests/manifest.{PROFILE}.json'
METHOD = 'POST'
PATH = '/x-kix-contract-only/local-call'
ACTOR = 'capital-p1-fixture'
SOURCES = (
    (P1_INPUT.relative_to(ROOT).as_posix(), P1_INPUT_SHA256),
    (P1_VECTORS.relative_to(ROOT).as_posix(), P1_VECTORS_SHA256),
    (TRANSPORT, '53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280'),
    (MANIFEST, offline.READ_MODEL_REFERENCE_MANIFEST_SHA256),
)
CUTS = {
    'approve-c': ('before_draw_c', 10, 7),
    'draw-c': ('after_draw_c', 11, 8),
}
READ_SUBJECTS = (
    *(('get_credit_advance', 'advance_id', advance) for advance in ADVANCES),
    ('get_credit_claim', 'claim_id', CLAIM),
)
READ_KEYS = ('read_schema_version', 'query', 'query_digest', 'fixture_mode',
             'accepted_through', 'result')
EXPOSURE_FIELDS = ('drawn_exposure', 'repaid_exposure', 'outstanding_exposure')
CLAIM_FIELDS = ('claim_id', 'open_face', 'reserved_open', 'residual_unreserved')
MACHINES = {'admission', 'credit', 'reservation', 'resale', 'settlement'}


class CapitalSiblingDrawReadTests(offline._CommerceDispatchCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = load(VECTORS)

    def _bindings(self, sources):
        manifest = sources[MANIFEST]
        manifest_digest = sha((ROOT / MANIFEST).read_bytes())
        self.assertEqual(manifest['profile_revision'], PROFILE)
        index = sources[TRANSPORT]
        (profile_index, published), = [(i, row) for i, row in enumerate(index['profiles'])
                                       if row['manifest_sha256'] == manifest_digest]
        self.assertEqual((published['profile_revision'], published['manifest_path'],
                          published['grants'], published['semanticConsumerStatus']),
                         (PROFILE, MANIFEST, 'none', 'HOLD_SEMANTIC'))
        self.assertEqual(self.vectors['profile_ref'], f'{TRANSPORT}#/profiles/{profile_index}')
        pin = manifest['contract']['contract_only']
        document = self._pinned_json(pin['path'], pin['sha256'])
        bindings = {}
        for query, field, _ in (READ_SUBJECTS[0], READ_SUBJECTS[-1]):
            key = dict(manifest_sha256=manifest_digest, method=METHOD, path=PATH, query=query)
            (i, row), = [(i, row) for i, row in enumerate(index['bindings'])
                         if all(row[k] == value for k, value in key.items())]
            self.assertEqual((row['request_subject'], row['grants']), (f'body.{field}', 'none'))
            request_path, request_pointer = row['request_schema_ref'].split('#')
            response_path, response_pointer = row['response_ref'].split('#')
            self.assertEqual((request_path, response_path), (pin['path'], pin['path']))
            schema = self._pointer_value(document, request_pointer)
            self.assertEqual(schema['required'], [field])
            keys = self._pointer_value(document, response_pointer)['keys']
            self.assertEqual(list(READ_KEYS), keys)
            self.assertEqual(row['response_envelope'], [{'keys': keys}])
            bindings[query] = (key, f'{TRANSPORT}#/bindings/{i}', schema)
        return document, bindings

    def _observe_cut(self, gate, case, history, document, bindings):
        snapshot_ref, snapshot_pointer = case['snapshot_ref'].split('#')
        self.assertEqual(snapshot_ref, P1_VECTORS.relative_to(ROOT).as_posix())
        case_id, index, watermark = CUTS[history['step_id']]
        self.assertEqual(case['case_id'], case_id)
        self.assertEqual(snapshot_pointer, f'/scenarios/0/history/{index}/snapshot')
        credit = history['snapshot']['credit']
        cut = commerce.snapshot(gate.fsm)
        self.assertEqual(cut['credit'], (credit['canonical_state'], credit['journal']))
        self.assertEqual(len(credit['journal']), watermark)
        claim, = credit['claim'].values()
        expected_reads = case['expected_result']['ok']['reads']
        reads = []
        for (query, field, subject), view, expected in zip(
                READ_SUBJECTS, [*credit['views'], claim], expected_reads, strict=True):
            with self.subTest(cut=case_id, query=query, subject=subject):
                key, ref, schema = bindings[query]
                body = {field: subject}
                self.assertTrue(self._matches_schema(schema, body, document))
                request = dict(operationId=f'p1-{case_id}-{subject}', actor=ACTOR,
                               action=query, body=body)
                before = commerce.snapshot(gate.fsm)
                self.assertEqual(canonical(cut), canonical(before))
                status, reply, observation = self._route_read(gate, METHOD, PATH, request)
                after = commerce.snapshot(gate.fsm)
                self.assertEqual(canonical(before), canonical(after))
                self.assertEqual(set(after), MACHINES)
                self.assertEqual(observation['journalDecision'], 'inactive')
                if query == 'get_credit_claim' and case_id == 'before_draw_c':
                    self.assertEqual(view, {'type': 'CreditError', 'code': 'UNKNOWN_CLAIM'})
                    self.assertEqual((status, reply), (422, {'error': 'UNKNOWN_CLAIM', 'rejected': True}))
                else:
                    self.assertEqual(status, 200)
                    self.assertEqual(set(reply), set(READ_KEYS))
                    digest = sha(commerce.canonical({'action': query, 'body': body}).encode('utf-8'))
                    self.assertEqual(canonical(reply), canonical({
                        'read_schema_version': '0.1',
                        'query': query,
                        'query_digest': digest,
                        'fixture_mode': 'REFERENCE_IN_MEMORY',
                        'accepted_through': {'journal_entries': watermark},
                        'result': view,
                    }))
                read = dict(binding_key=key, binding_ref=ref, request=request, http_status=status,
                            response=reply, journal={
                                'journalDecision': observation['journalDecision'],
                                'entries_before': {name: len(pair[1]) for name, pair in before.items()},
                                'entries_after': {name: len(pair[1]) for name, pair in after.items()},
                            })
                self.assertEqual(canonical(read), canonical(expected))
                reads.append(read)
        self._assert_cut_views(case_id, [row['response']['result'] for row in reads[:3]])
        self._assert_projection(reads, case['expected_result']['ok']['projection'])
        return cut

    def _assert_cut_views(self, case_id, views):
        drawn = case_id == 'after_draw_c'
        self.assertEqual([view['phase'] for view in views],
                         ['REJECTED', 'CANCELLED', 'DRAWN' if drawn else 'APPROVED'])
        for advance, view in zip(ADVANCES, views, strict=True):
            owns_draw = drawn and advance == 'adv-p1-c'
            amount = 100_000 if owns_draw else 0
            self.assertEqual(canonical([
                view['advance_id'], view['claim_id'], view['currency'], view['snapshot_frozen'],
                view['draw_id'], view['note_status'], *(view[field] for field in EXPOSURE_FIELDS),
            ]), canonical([
                advance, CLAIM, 'KRW', drawn, 'draw-p1-c' if owns_draw else None,
                'NOTED' if owns_draw else None, amount, 0, amount,
            ]))

    def _assert_projection(self, reads, projection):
        *advances, claim_read = reads
        views = [row['response']['result'] for row in advances]
        claim = claim_read['response'].get('result')
        exposure_by_advance = {view['advance_id']: {key: view[key] for key in ('draw_id', *EXPOSURE_FIELDS)}
                               for view in views}
        self.assertEqual(canonical(projection['exposure_by_advance']), canonical(exposure_by_advance),
                         'advance exposure')
        claim_once = {field: claim[field] for field in CLAIM_FIELDS} if claim is not None else None
        self.assertEqual(canonical(projection['reserved_open']),
                         canonical(claim['reserved_open'] if claim is not None else 0),
                         'claim reservation')
        self.assertEqual(canonical(projection), canonical({
            'currency': 'KRW',
            'exposure_by_advance': exposure_by_advance,
            'totals': {field: sum(view[field] for view in views) for field in EXPOSURE_FIELDS},
            'claim': claim_once,
            'claim_count': int(claim is not None),
            'drawn_advance_count': sum(view['draw_id'] is not None for view in views),
            'reserved_open': claim['reserved_open'] if claim is not None else 0,
        }))
        if claim is not None:
            self.assertEqual(canonical(claim_once), canonical(dict(
                claim_id=CLAIM, open_face=100_000, reserved_open=100_000, residual_unreserved=0,
            )))

    def test_socket_free_replay(self):
        offline.setUpModule()
        self.addCleanup(offline.tearDownModule)
        self.catalogue = load_catalogue()
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        self.assertEqual(self.vectors['source_pins'], [dict(path=path, sha256=digest) for path, digest in SOURCES])
        sources = {path: self._pinned_json(path, digest) for path, digest in SOURCES}
        document, bindings = self._bindings(sources)
        scenario, = sources[SOURCES[0][0]]['scenarios']
        golden, = sources[SOURCES[1][0]]['scenarios']
        self.assertEqual((self.vectors['scenario_id'], scenario['scenario_id'], golden['scenario_id']),
                         (SCENARIO, SCENARIO, SCENARIO))
        self.assertEqual(self.vectors['fixture_version'], 'capital-sibling-draw-reads/1')
        self.assertIs(self.vectors['synthetic_only'], True)
        self.assertEqual([case['case_id'] for case in self.vectors['cases']],
                         ['before_draw_c', 'after_draw_c'])
        cases = iter(self.vectors['cases'])
        cuts = {}
        for steps, outcomes in ((scenario['setup_steps'], golden['setup_results']),
                                (scenario['steps'], golden['history'])):
            for position, (step, outcome) in enumerate(zip(steps, outcomes, strict=True)):
                step_id = step['step_id']
                with self.subTest(step=step_id):
                    self.assertEqual(step_id, outcome['step_id'])
                    status, reply, _ = self._route_read(gate, METHOD, PATH, {
                        'operationId': f'p1-write-{step_id}', 'actor': ACTOR,
                        'action': f"{step['target']}_{step['operation']}", 'body': step['arguments'],
                    })
                    result = outcome['result']
                    expected = (200, result['ok']) if 'ok' in result else (
                        422, {'error': result['error']['code'], 'rejected': True},
                    )
                    self.assertEqual(canonical(expected), canonical((status, reply)))
                if step_id in CUTS:
                    self.assertEqual(position, CUTS[step_id][1])
                    cuts[step_id] = self._observe_cut(gate, next(cases), outcome, document, bindings)
        before, after = cuts['approve-c'], cuts['draw-c']
        self.assertEqual({name: before[name] for name in MACHINES - {'credit'}},
                         {name: after[name] for name in MACHINES - {'credit'}})
        self.assertEqual(canonical(after['credit'][1]), canonical([
            *before['credit'][1],
            {'op': 'draw', 'advance_id': 'adv-p1-c', 'idempotency_key': 'draw-c-p1',
             'body': {'draw_id': 'draw-p1-c'}},
        ]))

    def test_rejects_frozen_sibling_exposure(self):
        result = self.vectors['cases'][1]['expected_result']['ok']
        projection = deepcopy(result['projection'])
        for exposure in projection['exposure_by_advance'].values():
            exposure.update(drawn_exposure=100_000, outstanding_exposure=100_000)
        projection['totals'].update(drawn_exposure=300_000, outstanding_exposure=300_000)
        with self.assertRaisesRegex(AssertionError, 'advance exposure'):
            self._assert_projection(result['reads'], projection)

    def test_rejects_triple_counted_claim_reservation(self):
        result = self.vectors['cases'][1]['expected_result']['ok']
        projection = deepcopy(result['projection'])
        projection['reserved_open'] = 300_000
        with self.assertRaisesRegex(AssertionError, 'claim reservation'):
            self._assert_projection(result['reads'], projection)
