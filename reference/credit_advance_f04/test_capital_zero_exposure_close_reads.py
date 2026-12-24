"""T1 point reads on one socket-free gate, with caller-supplied grouping."""
from copy import deepcopy

from integration_gate import test_offline_limits as offline
from integration_gate.catalogue import load_catalogue
from reference.booking_resale_admission import commerce_tuple_assertions as commerce

import test_capital_sibling_draw_reads as sibling
import test_capital_terminal_capacity_vectors as terminal
from shared_exposure import EXPOSURE_PHASES, observe_shared_exposure
from test_capital_operation_replay_vectors import canonical, load, sha

VECTORS = terminal.FIXTURE.with_name('capital_zero_exposure_close_reads_vectors_v1.json')
SOURCES = (
    (terminal.FIXTURE.relative_to(offline.ROOT).as_posix(), terminal.FIXTURE_SHA256),
    (terminal.VECTORS.relative_to(offline.ROOT).as_posix(), terminal.VECTORS_SHA256),
    *sibling.SOURCES[2:],
)
SCENARIO = 'T1_repay_close_capacity_reuse'
ACTOR = 'capital-t1-fixture'
CUTS = {
    3: ('repay-rest', 'after_full_repay', 13),
    7: ('close-fresh', 'after_close', 14),
    9: ('draw-c-fresh', 'after_capacity_reuse', 15),
}


class CapitalZeroExposureCloseReadTests(offline._CommerceDispatchCase):
    def setUp(self):
        self.vectors = load(VECTORS)
        self.scenario, self.golden = [
            self._pinned_json(path, digest)['scenarios'][0] for path, digest in SOURCES[:2]
        ]

    def _check_cut(self, position, case):
        step, name, watermark = CUTS[position]
        history = self.golden['history'][position]
        self.assertEqual((history['step_id'], case['case_id']), (step, name))
        ref = f'{SOURCES[1][0]}#/scenarios/0/history/{position}/snapshot'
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
            query = 'get_credit_' + field.removesuffix('_id')
            body = {field: expected[field]}
            self.assertEqual(read['request']['body'], body, 'request subject')
            self.assertEqual(response['query_digest'],
                             sha(commerce.canonical(dict(action=query, body=body)).encode()), 'query digest')
            views.append(view)
        claim = views.pop()
        closed, reused = position >= 7, position == 9
        reserved = 30_000 if position == 7 else 70_000
        original = self.golden['history'][0]['snapshot']['credit']['claim']
        self.assertEqual(claim, dict(original, reserved_open=reserved, residual_unreserved=100_000 - reserved))
        frozen = ('claim_id', 'trade_id', 'currency', 'snapshot_frozen', 'open_face',
                  'confirmed_cash_on_face', 'recovery_due_on_face')
        for view in [claim, *views]:
            self.assertEqual(tuple(view[k] for k in frozen),
                             ('claim-1', 'trade-claim-1', 'KRW', True, 100_000, 97_000, 0))
        first, second, third = views
        self.assertEqual([v['phase'] for v in views],
                         ['CLOSED' if closed else 'DRAWN', 'DRAWN', 'DRAWN' if reused else 'APPROVED'])
        self.assertIs(first['terminal'], closed)
        self.assertEqual(first['note_status'], 'RELEASED' if closed else 'NOTED')
        self.assertEqual(third['draw_id'], 'draw-3' if reused else None)
        self.assertEqual([first[k] for k in sibling.EXPOSURE_FIELDS], [40_000, 40_000, 0])
        self.assertEqual([second[k] for k in sibling.EXPOSURE_FIELDS], [30_000, 0, 30_000])
        self.assertEqual([third[k] for k in sibling.EXPOSURE_FIELDS], [40_000, 0, 40_000] if reused else [0, 0, 0])

        eligible = [v for v in views if v['phase'] in EXPOSURE_PHASES]
        members = [v['advance_id'] for v in eligible]
        self.assertEqual(members, ['adv-1', 'adv-2', 'adv-3'] if reused else ['adv-1', 'adv-2'])
        group = self.scenario['group_id']
        self.assertEqual((group, self.scenario['limit']), ('fixture-terminal-pool-1', 70_000))
        observed = observe_shared_exposure(group, eligible, limit=self.scenario['limit'])
        self.assertEqual(canonical(observed), canonical(snapshot['shared_exposure']))
        totals = {k: sum(v[k] for v in eligible) for k in sibling.EXPOSURE_FIELDS}
        self.assertEqual(list(totals.values()), [110_000, 40_000, 70_000] if reused else [70_000, 40_000, 30_000])
        capacity = {k: claim[k] for k in ('open_face', 'reserved_open', 'residual_unreserved')}
        self.assertEqual(observed['observable'], {'group_' + k: v for k, v in (capacity | totals).items()})
        self.assertEqual((observed['claim_count'], observed['advance_count']), (1, len(members)))
        projection = result['projection']
        self.assertEqual(projection['reserved_open'], claim['reserved_open'], 'claim reservation')
        self.assertEqual(canonical(projection), canonical({
            'caller_supplied_membership': {'group_id': group, 'advance_ids': members},
            'shared_exposure_ref': ref + '/shared_exposure',
            'currency': claim['currency'], 'claim': {'claim_id': claim['claim_id'], **capacity},
            'claim_count': 1, 'drawn_advance_count': len(members), 'reserved_open': claim['reserved_open'],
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
            request = dict(operationId=f"t1-{case['case_id']}-{subject}", actor=ACTOR,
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
        self.assertEqual(self.vectors['fixture_version'], 'capital-zero-exposure-close-reads/1')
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
                        operationId='t1-write-' + name, actor=ACTOR, action=action, body=step['arguments']))
                    expected = (200, result['ok']) if 'ok' in result else (
                        422, {'error': result['error']['code'], 'rejected': True})
                    self.assertEqual(canonical((status, reply)), canonical(expected), name)
                if outcomes != 'history':
                    continue
                credit = outcome['snapshot']['credit']
                self.assertEqual(canonical(commerce.snapshot(gate.fsm)['credit']),
                                 canonical((credit['canonical_state'], credit['journal'])), name)
                if name == 'draw-c-still-blocked':
                    self.assertEqual(reply['error'], 'ADVANCE_EXCEEDS_OPEN_FACE')
                    self.assertEqual(credit, self.golden['history'][3]['snapshot']['credit'])
                if i in cases:
                    self._check_cut(i, cases[i])
                    self._read_cut(gate, cases[i], document, bindings)

    def test_detached_substitutions(self):
        repaid, closed, reused = self.vectors['cases']
        for change, diagnostic in [('swap', 'subject identity'), ('stale', 'checkpoint view'),
                                   ('receipt', 'checkpoint view'), ('cut', 'checkpoint reference'),
                                   ('digest', 'query digest'), ('journal', 'watermark'),
                                   ('premature release', 'claim reservation'), ('double', 'claim reservation')]:
            early = change == 'premature release'
            case = deepcopy(repaid if early else reused)
            result = case['expected_result']['ok']
            a, b, c, _ = result['reads']
            old = repaid['expected_result']['ok']['reads']
            if change == 'swap':
                a['response'], b['response'] = b['response'], a['response']
            elif change == 'stale':
                c['response']['result'] = old[2]['response']['result']
            elif change == 'receipt':
                a['response']['result'] = self.golden['history'][16]['result']['ok']['credit']
            elif change == 'cut':
                case['snapshot_ref'] = repaid['snapshot_ref']
            elif change == 'digest':
                a['response']['query_digest'] = b['response']['query_digest']
            elif change == 'journal':
                a['response']['accepted_through'] = old[0]['response']['accepted_through']
            elif early:
                result['projection'] = closed['expected_result']['ok']['projection']
            else:
                result['projection']['reserved_open'] *= 2
            with self.subTest(change=change), self.assertRaisesRegex(AssertionError, diagnostic):
                self._check_cut(3 if early else 9, case)
