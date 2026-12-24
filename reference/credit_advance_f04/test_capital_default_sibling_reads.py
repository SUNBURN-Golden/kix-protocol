"""T2 point reads on one socket-free gate, with caller-supplied grouping."""
from copy import deepcopy

from integration_gate import test_offline_limits as offline
from integration_gate.catalogue import load_catalogue
from reference.booking_resale_admission import commerce_tuple_assertions as commerce

import test_capital_sibling_draw_reads as sibling
import test_capital_terminal_capacity_vectors as terminal
from shared_exposure import EXPOSURE_PHASES, observe_shared_exposure
from test_capital_operation_replay_vectors import canonical, load, sha

VECTORS = terminal.FIXTURE.with_name('capital_default_sibling_reads_vectors_v1.json')
SOURCES = (
    (terminal.FIXTURE.relative_to(offline.ROOT).as_posix(), terminal.FIXTURE_SHA256),
    (terminal.VECTORS.relative_to(offline.ROOT).as_posix(), terminal.VECTORS_SHA256),
    *sibling.SOURCES[2:],
)
SCENARIO = 'T2_default_retains_capacity'
ACTOR = 'capital-t2-fixture'
CUTS = {
    0: ('repay-part', 'before_default', 12),
    1: ('default-a', 'after_default', 13),
    9: ('repay-b-later', 'after_sibling_repay', 14),
}


class CapitalDefaultSiblingReadTests(offline._CommerceDispatchCase):
    def setUp(self):
        self.vectors = load(VECTORS)
        self.scenario, self.golden = [
            self._pinned_json(path, digest)['scenarios'][1] for path, digest in SOURCES[:2]
        ]

    def _check_cut(self, position, case):
        step, name, watermark = CUTS[position]
        history = self.golden['history'][position]
        self.assertEqual((history['step_id'], case['case_id']), (step, name))
        ref = f'{SOURCES[1][0]}#/scenarios/1/history/{position}/snapshot'
        self.assertEqual(case['snapshot_ref'], ref, 'checkpoint reference')
        snapshot = history['snapshot']
        credit = snapshot['credit']
        result = case['expected_result']['ok']
        views = []
        for read, expected in zip(result['reads'], [*credit['views'], credit['claim']], strict=True):
            response = read['response']
            self.assertEqual(response['accepted_through'], {'journal_entries': watermark}, 'watermark')
            view = response['result']
            field = 'advance_id' if 'advance_id' in expected else 'claim_id'
            self.assertEqual(view.get(field), expected[field], 'subject identity')
            self.assertEqual(canonical(view), canonical(expected), 'checkpoint view')
            views.append(view)
        claim = views.pop()
        self.assertEqual(claim, self.golden['history'][0]['snapshot']['credit']['claim'])
        self.assertEqual([claim[k] for k in ('trade_id', 'currency', 'confirmed_cash_on_face',
                                             'recovery_due_on_face', 'open_face', 'reserved_open',
                                             'residual_unreserved')],
                         ['trade-claim-1', 'KRW', 97_000, 0, 100_000, 100_000, 0])
        first, second, third = views
        self.assertEqual([v['phase'] for v in views],
                         ['DEFAULTED' if position else 'DRAWN', 'DRAWN', 'APPROVED'])
        self.assertEqual((first['terminal'], first['default_reason'], first['note_status']),
                         (bool(position), 'fixture-unpaid' if position else None, 'NOTED'))
        self.assertEqual([first[k] for k in sibling.EXPOSURE_FIELDS], [70_000, 20_000, 50_000])
        self.assertEqual(second['outstanding_exposure'], 20_000 if position == 9 else 30_000)
        self.assertIsNone(third['draw_id'])
        self.assertEqual([third[k] for k in sibling.EXPOSURE_FIELDS], [0, 0, 0])

        eligible = [v for v in views if v['phase'] in EXPOSURE_PHASES]
        members = [v['advance_id'] for v in eligible]
        self.assertEqual(members, ['adv-1', 'adv-2'])
        group = self.scenario['group_id']
        observed = observe_shared_exposure(group, eligible, limit=self.scenario['limit'])
        self.assertEqual(canonical(observed), canonical(snapshot['shared_exposure']))
        totals = {k: sum(v[k] for v in eligible) for k in sibling.EXPOSURE_FIELDS}
        self.assertEqual(totals['outstanding_exposure'], 70_000 if position == 9 else 80_000)
        capacity = {k: claim[k] for k in ('open_face', 'reserved_open', 'residual_unreserved')}
        self.assertEqual(observed['observable'], {'group_' + k: v for k, v in (capacity | totals).items()})
        self.assertEqual((observed['claim_count'], observed['advance_count']), (1, 2))
        projection = result['projection']
        self.assertEqual(projection['reserved_open'], claim['reserved_open'], 'claim reservation')
        self.assertEqual(canonical(projection), canonical({
            'caller_supplied_membership': {'group_id': group, 'advance_ids': members},
            'shared_exposure_ref': ref + '/shared_exposure',
            'currency': claim['currency'], 'claim': {'claim_id': claim['claim_id'], **capacity},
            'claim_count': 1, 'drawn_advance_count': 2, 'reserved_open': claim['reserved_open'],
            'totals': totals,
            'exposure_by_advance': {
                v['advance_id']: {k: v[k] for k in ('draw_id', *sibling.EXPOSURE_FIELDS)} for v in views
            },
        }), 'projection')

    def _read_cut(self, gate, case, document, bindings):
        subjects = [*self.scenario['advance_ids'], self.scenario['claim_id']]
        for subject, expected in zip(subjects, case['expected_result']['ok']['reads'], strict=True):
            field = 'claim_id' if subject == 'claim-1' else 'advance_id'
            query = 'get_credit_' + field.removesuffix('_id')
            key, ref, schema = bindings[query]
            body = {field: subject}
            self.assertTrue(self._matches_schema(schema, body, document))
            request = dict(operationId=f"t2-{case['case_id']}-{subject}", actor=ACTOR,
                           action=query, body=body)
            before = commerce.snapshot(gate.fsm)
            status, reply, audit = self._route_read(gate, sibling.METHOD, sibling.PATH, request)
            after = commerce.snapshot(gate.fsm)
            self.assertEqual(set(before), sibling.MACHINES)
            self.assertEqual(canonical(before), canonical(after))
            self.assertEqual(audit['journalDecision'], 'inactive')
            self.assertEqual(status, 200)
            digest = sha(commerce.canonical(dict(action=query, body=body)).encode())
            self.assertEqual(reply, dict(read_schema_version='0.1', query=query, query_digest=digest,
                                         fixture_mode='REFERENCE_IN_MEMORY', result=reply['result'],
                                         accepted_through={'journal_entries': len(before['credit'][1])}))
            actual = dict(binding_key=key, binding_ref=ref, request=request, http_status=status,
                          response=reply, journal={
                              'journalDecision': audit['journalDecision'],
                              'entries_before': {k: len(v[1]) for k, v in before.items()},
                              'entries_after': {k: len(v[1]) for k, v in after.items()},
                          })
            self.assertEqual(canonical(actual), canonical(expected), subject)

    def test_socket_free_replay(self):
        offline.setUpModule()
        self.addCleanup(offline.tearDownModule)
        self.catalogue = load_catalogue()
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        self.assertEqual(self.vectors['fixture_version'], 'capital-default-sibling-reads/1')
        self.assertIs(self.vectors['synthetic_only'], True)
        for source in (self.vectors, self.scenario, self.golden):
            self.assertEqual(source['scenario_id'], SCENARIO)
        self.assertEqual(self.vectors['source_pins'], [dict(path=p, sha256=h) for p, h in SOURCES])
        sources = {p: self._pinned_json(p, h) for p, h in SOURCES[2:]}
        document, bindings = sibling.CapitalSiblingDrawReadTests._bindings(self, sources)
        cases = dict(zip(CUTS, self.vectors['cases'], strict=True))
        for steps, outcomes in (('setup_steps', 'setup_results'), ('steps', 'history')):
            for i, (step, outcome) in enumerate(zip(self.scenario[steps], self.golden[outcomes], strict=True)):
                name = step['step_id']
                self.assertEqual(name, outcome['step_id'])
                result = outcome['result']
                if name in ('reconcile', 'reconcile-replay'):
                    # Local-only tail. Reconciliation has no published gate command.
                    receipt = terminal.dispatch(gate.fsm.machines['credit'], step)
                    self.assertEqual(canonical(receipt), canonical(result))
                else:
                    action = step.get('target', 'credit') + '_' + step['operation']
                    status, reply, _ = self._route_read(gate, sibling.METHOD, sibling.PATH, dict(
                        operationId='t2-write-' + name, actor=ACTOR, action=action, body=step['arguments']))
                    expected = (200, result['ok']) if 'ok' in result else (
                        422, {'error': result['error']['code'], 'rejected': True})
                    self.assertEqual(canonical((status, reply)), canonical(expected), name)
                if outcomes != 'history':
                    continue
                credit = outcome['snapshot']['credit']
                self.assertEqual(canonical(commerce.snapshot(gate.fsm)['credit']),
                                 canonical((credit['canonical_state'], credit['journal'])), name)
                if 1 < i < 9:
                    # Refusals and historical duplicates cannot shift either sibling.
                    self.assertEqual(credit, self.golden['history'][1]['snapshot']['credit'])
                if i in cases:
                    self._check_cut(i, cases[i])
                    self._read_cut(gate, cases[i], document, bindings)
                if name == 'default-a':
                    original = deepcopy(reply)
                if name == 'late-default-replay':
                    self.assertEqual(i, 10)
                    self.assertEqual(reply, dict(original, duplicate=True, applied=None))
                    self._read_cut(gate, cases[9], document, bindings)

    def test_detached_substitutions(self):
        _, earlier, current = self.vectors['cases']
        old = earlier['expected_result']['ok']['reads']
        for change, diagnostic in [('swap', 'subject identity'), ('stale', 'checkpoint view'),
                                   ('receipt', 'subject identity'), ('cut', 'checkpoint reference'),
                                   ('journal', 'watermark'), ('double', 'claim reservation')]:
            case = deepcopy(current)
            result = case['expected_result']['ok']
            a, b, _, _ = result['reads']
            if change == 'swap':
                a['response'], b['response'] = b['response'], a['response']
            elif change == 'stale':
                b['response']['result'] = old[1]['response']['result']
            elif change == 'receipt':
                b['response']['result'] = self.golden['history'][10]['result']['ok']['credit']
            elif change == 'cut':
                case['snapshot_ref'] = earlier['snapshot_ref']
            elif change == 'journal':
                a['response']['accepted_through'] = old[0]['response']['accepted_through']
            else:
                result['projection']['reserved_open'] *= 2
            with self.subTest(change=change), self.assertRaisesRegex(AssertionError, diagnostic):
                self._check_cut(9, case)
