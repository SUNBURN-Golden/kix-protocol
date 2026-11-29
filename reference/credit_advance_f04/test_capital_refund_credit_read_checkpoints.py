"""Replay the three published local-call queries on both refund/credit forks."""

from copy import deepcopy
from hashlib import sha256
import unittest

from integration_gate.catalogue import load_catalogue
from integration_gate.fsm_host import FsmHost
from integration_gate.schema import parse_envelope

from credit_fixture import decode_json, exact_fields
from settlement_credit_boundary_vectors import PROVENANCE, canonical
from test_capital_companion_evidence_index import FIXTURES, ROOT, _resolve
from test_capital_operation_replay_vectors import load, same, snapshot
from test_capital_refund_versus_repayment import ADVANCE, CLAIM_ID, PACK as SOURCE


PACK = FIXTURES + 'capital_refund_credit_read_checkpoints_vectors_v1.json'
SOURCE_SHA256 = '72b637b7e7209e36303fe4faa890c2339263ef3ae02e256d7e7c6410aef2a5e4'
BINDINGS = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
ENVELOPE_FIELDS = {'read_schema_version', 'query', 'query_digest', 'fixture_mode',
                   'accepted_through', 'result'}
QUERIES = (
    ('get_settlement', 'settlement', 'settlement_id', CLAIM_ID, '/settlement/view'),
    ('get_credit_claim', 'credit', 'claim_id', CLAIM_ID, '/credit/claim'),
    ('get_credit_advance', 'credit', 'advance_id', ADVANCE['advance_id'], '/credit/views/0'),
)
CHECKPOINTS = (
    ('common', '#/before', (4000, 10000, 5, 4)),
    ('mock_acceptance', '#/cases/0/after', (2500, 10000, 6, 4)),
    ('repayment_note', '#/cases/1/after', (4000, 8500, 5, 5)),
)


def machine_state(host):
    # Capture detached bytes so in-place edits to an exported value are visible.
    return canonical({name: (machine.canonical_state(), machine.export_journal())
                      for name, machine in host.machines.items()})


class CapitalRefundCreditReadCheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load(ROOT / PACK)
        cls.source = load(ROOT / SOURCE)
        cls.commands = load_catalogue().commands

    def _check_metadata(self):
        pack = self.pack
        exact_fields(pack, {'fixture_version', 'fixture_kind', 'synthetic_only', 'provenance',
                            'source_pins', 'profile_revision', 'grants', 'semantic_consumer_status',
                            'method', 'path', 'cases'}, 'pack')
        same(('capital-refund-credit-read-checkpoints/1', 'SYNTHETIC_LOCAL_CALL_READ_CHECKPOINTS',
              True, PROVENANCE),
             (pack['fixture_version'], pack['fixture_kind'], pack['synthetic_only'], pack['provenance']))
        same([{'path': SOURCE, 'sha256': SOURCE_SHA256}], pack['source_pins'])
        self.assertEqual(sha256((ROOT / SOURCE).read_bytes()).hexdigest(), SOURCE_SHA256)

        published = decode_json((ROOT / BINDINGS).read_text(encoding='utf-8'))
        profile, = (p for p in published['profiles'] if p['profile_revision'] == 'read-model-reference-1')
        same(('read-model-reference-1', 'none', 'HOLD_SEMANTIC'),
             (pack['profile_revision'], pack['grants'], pack['semantic_consumer_status']))
        same((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
             (pack['profile_revision'], pack['grants'], pack['semantic_consumer_status']))
        same(('POST', '/x-kix-contract-only/local-call'), (pack['method'], pack['path']))
        for action, _, subject_field, _, _ in QUERIES:
            binding, = (row for row in published['bindings'] if row['query'] == action
                        and row['manifest_sha256'] == profile['manifest_sha256'])
            same((pack['method'], pack['path'], f'body.{subject_field}', pack['grants']),
                 (binding['method'], binding['path'], binding['request_subject'], binding['grants']))
            envelope, = binding['response_envelope']
            self.assertEqual(set(envelope['keys']), ENVELOPE_FIELDS)

    def _replay_setup(self, host):
        before = self.source['before']
        # Draw from the committed claim before applying the live refund binding.
        batches = (
            ('settlement', 'settlement_id', before['settlement']['journal'][:4]),
            ('credit', 'advance_id', before['credit']['journal']),
            ('settlement', 'settlement_id', before['settlement']['journal'][4:]),
        )
        for machine, subject_field, entries in batches:
            for entry in entries:
                host.call(f"{machine}_{entry['op']}", {
                    subject_field: entry[subject_field],
                    'idempotency_key': entry['idempotency_key'],
                    **entry['body'],
                })

    def _check_reads(self, host, rows, spec):
        label, checkpoint, amounts = spec
        checkpoint_ref = SOURCE + checkpoint
        source = {SOURCE: self.source}
        responses = []
        for case, (action, machine, subject_field, subject, view) in zip(rows, QUERIES, strict=True):
            case_id = f'{label}_{action}'
            exact_fields(case, {'case_id', 'checkpoint_ref', 'machine', 'request', 'expected_result'}, case_id)
            same((case_id, checkpoint_ref, machine),
                 (case['case_id'], case['checkpoint_ref'], case['machine']))
            request = case['request']
            exact_fields(request, {'operationId', 'actor', 'action', 'body'}, case_id)
            same((f'capital-read-{case_id}', 'fixture-actor', action, {subject_field: subject}),
                 parse_envelope(request, self.commands))

            owning_machine = host.machines[machine]
            position = {'journal_entries': len(owning_machine.export_journal())}
            before = machine_state(host)
            response = host.read(request['action'], request['body'])
            self.assertEqual(machine_state(host), before, case_id)
            exact_fields(response, ENVELOPE_FIELDS, case_id)
            digest = sha256(canonical({'action': action, 'body': request['body']})[:-1]).hexdigest()
            same(('0.1', action, digest, 'REFERENCE_IN_MEMORY', position),
                 (response['read_schema_version'], response['query'], response['query_digest'],
                  response['fixture_mode'], response['accepted_through']))
            same(_resolve(source, checkpoint_ref + view), response['result'])
            self.assertEqual(canonical(case['expected_result']), canonical(response),
                             f'{case_id}: complete read response')
            responses.append(response)

        settlement, claim, advance = responses
        same(amounts, (settlement['result']['claim']['refund_outstanding'],
                       advance['result']['outstanding_exposure'],
                       settlement['accepted_through']['journal_entries'],
                       claim['accepted_through']['journal_entries']))
        same(self.source['before']['credit']['claim'], claim['result'])
        self.assertIs(claim['result']['snapshot_frozen'], True)
        self.assertIs(advance['result']['snapshot_frozen'], True)
        same(_resolve(source, SOURCE + '#/before/credit/journal/0/body/face'),
             host.machines['credit'].export_journal()[0]['body']['face'])

    def _replay(self, rows):
        width = len(QUERIES)
        self.assertEqual(len(rows), len(CHECKPOINTS) * width)
        scenario = {'claim_id': CLAIM_ID, 'advance_ids': [ADVANCE['advance_id']],
                    'group_id': self.source['group_id'], 'limit': self.source['limit']}
        for i, (branch, checkpoint) in enumerate(zip(self.source['cases'], CHECKPOINTS[1:], strict=True), 1):
            host = FsmHost()
            settlement, credit = host.machines['settlement'], host.machines['credit']
            self._replay_setup(host)
            same(self.source['before'], snapshot(scenario, settlement, credit))
            self._check_reads(host, rows[:width], CHECKPOINTS[0])

            self.assertEqual(branch['case_id'], checkpoint[0])
            action = f"{branch['target']}_{branch['operation']}"
            same(branch['expected_result'], {'ok': host.call(action, branch['arguments'])})
            same(branch['after'], snapshot(scenario, settlement, credit))
            self._check_reads(host, rows[i * width:(i + 1) * width], checkpoint)

    def test_complete_read_envelopes(self):
        self._check_metadata()
        self._replay(self.pack['cases'])

    def test_swapped_branch_responses(self):
        width = len(QUERIES)
        for i, (action, *_) in enumerate(QUERIES):
            with self.subTest(action=action):
                rows = deepcopy(self.pack['cases'])
                acceptance, repayment = rows[width + i], rows[2 * width + i]
                acceptance['expected_result'], repayment['expected_result'] = (
                    repayment['expected_result'], acceptance['expected_result'])
                # Even the identical frozen claim bodies have different credit positions.
                diagnostic = f'mock_acceptance_{action}: complete read response'
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    self._replay(rows)
