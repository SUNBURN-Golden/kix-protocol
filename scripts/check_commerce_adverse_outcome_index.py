#!/usr/bin/env python3
"""Check the non-normative Commerce adverse-outcome consumer index.

The record at ``docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json`` navigates
every caller-visible refusal envelope already present in four pinned Commerce
families:

- the 44-step journey conformance pack,
- the bound-issuance refusal history,
- the bound-resale refusal history,
- the one delivered refusal of the withdrawal/delivery pack.

This checker is standard library only and imports no repository module. It
re-derives the ordered refusal set, the exact error type/code, the source and
result pointers, the first-result/no-mutation predicate of the existing replay
test, and one published retained-state observation per outcome. Every pin is
recomputed (raw-byte sha256 and Git blob id).

The record is non-normative navigation. A recovery cell is either ``BOUND`` to
exactly one published transport binding resolved by the exact
``(manifest_sha256, method, path, query)`` tuple and joined to the read-name
coverage register, or ``NOT_BOUND`` with an existing owner/blocker and
``repair: "NONE"``. A ``NOT_BOUND`` cell may not carry a binding, fallback,
route, command or replacement, and no read, route or recovery is invented. The
checker refuses promotion of a register ``NOT_BOUND`` read, an unknown read
name, an ambiguous or missing transport tuple and a cross-transport swap.

Exit status is 0 when the record and every pinned artefact agree, 1 otherwise,
2 on bad arguments. ``--self-test`` mutates in-memory copies only, requires a
detached negative control for every rejection class, and finally re-validates
the untouched original record and inputs.
"""
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = 'docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json'
RECORD_MIRROR_PATH = 'docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.md'

JOURNEY_INPUT = 'reference/booking_resale_admission/fixtures/commerce_journey_conformance_v1.json'
JOURNEY_OUTPUT = 'reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json'
JOURNEY_TEST = 'reference/booking_resale_admission/test_commerce_journey_conformance.py'
BOUND_ISSUANCE_INPUT = 'reference/booking_resale_admission/fixtures/commerce_bound_issuance_inputs_v1.json'
BOUND_ISSUANCE_OUTPUT = 'reference/booking_resale_admission/fixtures/commerce_bound_issuance_receipts_v1.json'
BOUND_ISSUANCE_TEST = 'reference/booking_resale_admission/test_commerce_bound_issuance_vectors.py'
BOUND_RESALE_INPUT = 'reference/booking_resale_admission/fixtures/commerce_bound_resale_inputs_v1.json'
BOUND_RESALE_OUTPUT = 'reference/booking_resale_admission/fixtures/commerce_bound_resale_receipts_v1.json'
BOUND_RESALE_TEST = 'reference/booking_resale_admission/test_commerce_bound_resale_vectors.py'
WITHHELD_FIXTURE = 'reference/booking_resale_admission/fixtures/commerce_withheld_resale_refusal_v1.json'
WITHHELD_TEST = 'reference/booking_resale_admission/test_commerce_withheld_resale_refusal.py'
TUPLE_VECTORS = 'sdk/conformance/vectors/commerce-fixture-tuple.vectors.json'
TRANSPORT_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
REGISTER_PATH = 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json'
MATRIX_PATH = 'docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json'
READ_QUERIES_PATH = 'docs/contracts/READ_MODEL_QUERIES.md'
DELIVERY_PATH = 'docs/status/COMMERCE_DELIVERY_EVIDENCE_INDEX_V1.json'
LOSS_PATH = 'docs/status/COMMERCE_LOSS_RECOVERY_INDEX_V1.json'
COMPANION_PATH = 'docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json'

SCHEMA_VERSION = 'kix-commerce-adverse-outcome-index/1'
RECORD_KIND = 'NON_NORMATIVE_ADVERSE_OUTCOME_INDEX'
RECORD_DATE = '2026-12-09'
CONSUMER = 'kix-commerce-apps'
TASK = 'plan-plan-commerce-adverse-outcome-consumer-i'
DEPENDENCIES = [
    'plan-commerce-companion-evidence-index',
    'plan-plan-commerce-loss-recovery-index',
    'plan-commerce-journey-read-coverage-matrix',
]

REFUSAL = 'REFUSAL'
NO_JOURNAL_APPEND = 'NO_JOURNAL_APPEND'
NO_STATE_MUTATION = 'NO_STATE_MUTATION'
NOT_BOUND = 'NOT_BOUND'
BOUND = 'BOUND'
REPAIR_NONE = 'NONE'
UNDETERMINED = 'UNDETERMINED'
BUSINESS_REJECT = 'business-reject'

JOURNEY = 'journey_conformance'
BOUND_ISSUANCE = 'bound_issuance'
BOUND_RESALE = 'bound_resale'
WITHHELD = 'withheld_resale_refusal'
FAMILY_ORDER = [JOURNEY, BOUND_ISSUANCE, BOUND_RESALE, WITHHELD]

JOURNEY_READ = {
    'accept-A-before-commit': 'get_listing',
    'hold-over-capacity': 'get_show',
    'hold-occupied-slot': 'get_show',
    'issue-cancelled': 'get_booking',
    'double-consume': 'get_credential',
}
BOUND_READ = {BOUND_ISSUANCE: 'get_booking', BOUND_RESALE: 'get_listing'}
WITHHELD_READ = 'get_listing'

# The exact published bindings, resolved by (manifest_sha256, method, path,
# query). get_listing is the dual-tuple resale-context route; the register's
# owner-decided binding for the name stays the local point query.
READ_ORDER = ['get_show', 'get_booking', 'get_credential', 'get_listing']
READ_TUPLES = {
    'get_show': (
        '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8',
        'POST', '/x-kix-contract-only/local-call', 'get_show'),
    'get_booking': (
        '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8',
        'POST', '/x-kix-contract-only/local-call', 'get_booking'),
    'get_credential': (
        '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8',
        'POST', '/x-kix-contract-only/local-call', 'get_credential'),
    'get_listing': (
        'a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe',
        'POST', '/x-kix-contract-only/read/get_listing', 'get_listing'),
}
DUAL_TUPLE_READS = frozenset(
    {'get_listing', 'get_right', 'get_presentation', 'get_settlement'})
RESALE_PROFILE = 'commerce-resale-read-transport-1'
LOCAL_PROFILE = 'read-model-reference-1'

OBSERVES = {
    'get_show': 'ReservationMachine.view_show capacity and slots[] (state, '
                'reservation_id, right_id) remain as accepted; the refused '
                'hold appended no reservation.',
    'get_booking': 'ReservationMachine.view reservation phase, terminal, '
                   'settlement_gate, issuance_id, admission_id, accepted_entries '
                   'and slot state remain as accepted; the refused issue '
                   'appended nothing.',
    'get_credential': 'AdmissionMachine.view_credential credential state, '
                      'consume_id, version_after, admission_id and '
                      'accepted_entries remain as accepted; the second consume '
                      'appended nothing.',
    'get_listing': 'ResaleMachine.view listing phase, transfer_id, '
                   'ownership_transferred, holder_role and current_version '
                   'remain as accepted; the refused transfer appended nothing.',
}
READ_NOTES = {
    'get_show': 'Published point query over ReservationMachine.view_show; '
                'transport resolution only, not a recovery action.',
    'get_booking': 'Published point query over ReservationMachine.view; '
                   'transport resolution only, not a recovery action.',
    'get_credential': 'Published point query over '
                      'AdmissionMachine.view_credential; transport resolution '
                      'only, not a recovery action.',
    'get_listing': 'Published commerce-resale-read-transport-1 route over '
                   'ResaleMachine.view for the resale context; transport '
                   'resolution only, not a recovery action.',
}

PREDICATE_DEFINITIONS = {
    NO_JOURNAL_APPEND: 'The journey conformance replay catches every expected '
                       'FsmRejected and asserts that each of the five machine '
                       'journal lengths is unchanged before and after the '
                       'refused step; the refusal appends no journal entry and '
                       'creates no first result.',
    NO_STATE_MUTATION: 'The bound-pack and delivery-boundary replays compare '
                       'canonical machine snapshots, digests, journals and '
                       'diagnostic views before and after each expected refusal '
                       'and require them identical; the refused operation '
                       'mutates no state and creates no first result.',
}
FIRST_RESULT_RULE = {
    'rule': 'Accepted same-key replays keep the first receipt with '
            'duplicate=true and applied=null and are not enumerated as adverse '
            'outcomes. Same-key refused replays (replay-issue-early, '
            'replay-transfer-early) reproduce the recorded rejection and append '
            'no journal entry.',
    'applies_to': [JOURNEY, BOUND_ISSUANCE, BOUND_RESALE],
    'replay_markers': {
        'duplicate': True,
        'applied': None,
        'rejection_reproduced': True,
    },
    'success_rows_enumerated': False,
}
MISSING_READ_RULE = {
    'rule': 'A NOT_BOUND outcome carries no read, route, binding, binding '
            'reference, fallback, replacement, substitute, command or action. '
            'It cites an existing owner and blocker from the read-name coverage '
            'register and keeps repair=NONE; no read or route is invented.',
    'applies_to': ['families[].outcomes[]'],
    'forbidden_keys': [],
}
REQUIRED_NON_CLAIMS = (
    'Non-normative navigation only; no protocol interface, client or execution authority.',
    'Semantic consumption remains HOLD_SEMANTIC; this index is TRANSPORT_RESOLUTION_ONLY navigation, not a conformance or acceptance claim.',
    'External kix-commerce-apps acceptance remains UNVERIFIED; no consumer was invoked.',
    'Product policy and legal responsibility remain UNDETERMINED with their existing owners (Astra; User/legal).',
    'BOUND records exact transport resolution for retained-state observation only; it is not a recovery action, retry grant, semantic conformance, fixture execution, substitution or substitute read.',
    'Every enumeration is navigation only; repair remains NONE and no retry is granted.',
    'The UNKNOWN/loss outcomes in the delivery/loss packs belong to COMMERCE_LOSS_RECOVERY_INDEX_V1 and are not enumerated as refusals.',
    'No read, route, command, fallback, replacement, substitute, fixture, contract, client or policy value is added and no existing record status changes.',
    'Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.',
    'No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.',
    'No production, durability, chain-finality, funds or legal-compliance claim.',
    'Local checks do not establish exact-head hosted KTX/KIX CI, non-author review or production readiness.',
)

QUALIFICATION = {
    'externalConsumerAcceptance': 'UNVERIFIED',
    'semanticConsumption': 'HOLD_SEMANTIC',
    'observationBasis': 'TRANSPORT_RESOLUTION_ONLY',
    'productPolicy': {'status': UNDETERMINED, 'owner': 'Astra'},
    'legalResponsibility': {'status': UNDETERMINED, 'owner': 'User/legal'},
    'recoveryAction': REPAIR_NONE,
    'mutatesState': False,
    'evidenceClass': 'B',
}

TOP_KEYS = {
    'record_schema_version', 'record_kind', 'normative', 'record_date',
    'consumer', 'basis', 'qualification', 'pins', 'summary', 'error_code_set',
    'families', 'recovery_universe', 'not_bound_owner_universe',
    'predicate_definitions', 'first_result_rule', 'missing_read_rule',
    'loss_exclusion', 'non_claims',
}
BASIS_KEYS = {'observed_origin_main', 'base_commit', 'task', 'dependencies', 'note'}
QUALIFICATION_KEYS = set(QUALIFICATION)
PIN_KEYS = {'id', 'path', 'sha256', 'gitBlob'}
FAMILY_KEYS = {'family_id', 'shape', 'input', 'output', 'replay_test',
               'predicate', 'predicate_definition', 'outcomes'}
FAMILY_OPTIONAL_KEYS = {'error_type_source'}
ARTIFACT_KEYS = {'path', 'sha256', 'gitBlob'}
REPLAY_KEYS = {'path', 'symbol'}
OUTCOME_KEYS = {
    'outcome_id', 'outcome_kind', 'error_type', 'error_type_ref', 'error_code',
    'source_ref', 'result_ref', 'predicate', 'predicate_ref', 'recovery',
}
PREDICATE_REF_KEYS = {'path', 'symbol'}
BOUND_RECOVERY_KEYS = {
    'status', 'kind', 'read_name', 'profile_revision', 'manifest_sha256',
    'method', 'path', 'query', 'binding_ref', 'grants', 'observes',
    'retry_granted', 'repair', 'mutates_state',
}
NOT_BOUND_RECOVERY_KEYS = {
    'status', 'owner', 'blocker', 'blocker_ref', 'repair', 'reason',
}
SUMMARY_KEYS = {
    'family_count', 'outcome_count', 'refusal_outcome_count',
    'distinct_error_code_count', 'error_code_counts', 'error_type_counts',
    'read_use_counts', 'bound_count', 'not_bound_count', 'pin_count',
}
READ_UNIVERSE_KEYS = {
    'read_name', 'binding_ref', 'profile_revision', 'manifest_sha256',
    'method', 'path', 'query', 'grants', 'semantic_status', 'observes',
    'retry_granted', 'mutates_state', 'note',
}
NOT_BOUND_UNIVERSE_KEYS = {
    'source_ref', 'read_name', 'owner', 'blocker', 'repair',
}
NOT_BOUND_PRODUCT_KEYS = {
    'source_ref', 'screen_need', 'owner', 'blocker', 'repair',
}
FIRST_RESULT_KEYS = {'rule', 'applies_to', 'replay_markers',
                     'success_rows_enumerated'}
REPLAY_MARKER_KEYS = {'duplicate', 'applied', 'rejection_reproduced'}
MISSING_READ_RULE_KEYS = {'rule', 'applies_to', 'forbidden_keys'}
LOSS_EXCLUSION_KEYS = {
    'rule', 'loss_fixture_paths', 'loss_business_reject_count',
    'withheld_fixture_path', 'withheld_business_reject_count',
    'journey_receipts_excluded',
}

FORBIDDEN_BOUND_KEYS = frozenset({
    'action', 'command', 'fallback', 'read', 'reads', 'replacement', 'route',
    'substitute',
})
FORBIDDEN_NOT_BOUND_KEYS = frozenset({
    'action', 'binding', 'binding_ref', 'command', 'fallback', 'grants', 'kind',
    'manifest_sha256', 'method', 'mutates_state', 'observes', 'path',
    'profile_revision', 'query', 'read', 'reads', 'replacement',
    'retry_granted', 'route', 'substitute',
})
FORBIDDEN_CLAIM_KEYS = frozenset({
    'semanticConformance', 'semantic_conformance', 'semanticQualification',
    'semantic_qualification', 'consumerAcceptance', 'consumer_acceptance',
    'consumerQualified', 'consumer_qualified', 'consumerVerified',
    'consumer_verified', 'productionReady', 'production_ready',
    'operationalApproval', 'operational_approval', 'nMinusOne', 'n_minus_one',
    'qualified', 'verified', 'approved',
})
FORBIDDEN_CLAIM_VALUES = frozenset({
    'QUALIFIED', 'SEMANTIC_CONFORMANCE', 'SEMANTIC_QUALIFIED',
    'CONSUMER_ACCEPTED', 'CONSUMER_QUALIFIED', 'PRODUCTION_READY', 'VERIFIED',
    'APPROVED', 'N_MINUS_ONE_QUALIFIED',
})

PIN_SPECS = (
    ('journey_conformance_input', JOURNEY_INPUT),
    ('journey_conformance_receipts', JOURNEY_OUTPUT),
    ('journey_conformance_replay_test', JOURNEY_TEST),
    ('bound_issuance_input', BOUND_ISSUANCE_INPUT),
    ('bound_issuance_receipts', BOUND_ISSUANCE_OUTPUT),
    ('bound_issuance_replay_test', BOUND_ISSUANCE_TEST),
    ('bound_resale_input', BOUND_RESALE_INPUT),
    ('bound_resale_receipts', BOUND_RESALE_OUTPUT),
    ('bound_resale_replay_test', BOUND_RESALE_TEST),
    ('withheld_resale_refusal', WITHHELD_FIXTURE),
    ('withheld_resale_refusal_replay_test', WITHHELD_TEST),
    ('commerce_fixture_tuple_vectors', TUPLE_VECTORS),
    ('read_binding_by_transport', TRANSPORT_PATH),
    ('read_name_coverage', REGISTER_PATH),
    ('journey_read_coverage_matrix', MATRIX_PATH),
    ('read_model_queries', READ_QUERIES_PATH),
    ('commerce_delivery_evidence_index', DELIVERY_PATH),
    ('commerce_loss_recovery_index', LOSS_PATH),
    ('commerce_companion_evidence_index', COMPANION_PATH),
)
JSON_DOCUMENTS = (
    JOURNEY_INPUT, JOURNEY_OUTPUT, BOUND_ISSUANCE_INPUT, BOUND_ISSUANCE_OUTPUT,
    BOUND_RESALE_INPUT, BOUND_RESALE_OUTPUT, WITHHELD_FIXTURE, TUPLE_VECTORS,
    TRANSPORT_PATH, REGISTER_PATH, MATRIX_PATH, DELIVERY_PATH, LOSS_PATH,
)

POINTER_RE = re.compile(r'^(?P<path>[^#]+)#(?P<pointer>/[^\s]*)$')
HEX40 = re.compile(r'^[0-9a-f]{40}$')
HEX64 = re.compile(r'^[0-9a-f]{64}$')


class DerivationError(Exception):
    """The pinned live inputs cannot be derived into a consistent index."""


def read_bytes(path, read=None):
    return read(path) if read is not None else (ROOT / path).read_bytes()


def load_json(path, read=None):
    return json.loads(read_bytes(path, read).decode('utf-8'))


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob_id(raw):
    return hashlib.sha1(
        b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def is_hex(value, length):
    return isinstance(value, str) and len(value) == length \
        and all(char in '0123456789abcdef' for char in value)


def check_keys(problems, label, actual, required, optional=()):
    if not isinstance(actual, dict):
        problems.append(label + ' is not an object')
        return False
    allowed = set(required) | set(optional)
    for key in sorted(set(actual) - allowed):
        problems.append('unexpected key %s: %s' % (label, key))
    for key in sorted(set(required) - set(actual)):
        problems.append('missing key %s: %s' % (label, key))
    return True


def resolve(document, pointer):
    """Strict RFC 6901 lookup; raises ValueError on any malformed step."""
    if pointer == '':
        return document
    if not pointer.startswith('/'):
        raise ValueError('pointer does not start with /')
    node = document
    for token in pointer.split('/')[1:]:
        if re.search(r'~(?![01])', token):
            raise ValueError('bad pointer escape')
        token = token.replace('~1', '/').replace('~0', '~')
        if isinstance(node, list):
            if re.fullmatch(r'0|[1-9][0-9]*', token) is None:
                raise ValueError('bad array index')
            index = int(token)
            if index >= len(node):
                raise ValueError('array index out of range')
            node = node[index]
        elif isinstance(node, dict):
            if token not in node:
                raise ValueError('missing object member')
            node = node[token]
        else:
            raise ValueError('pointer descends into a scalar')
    return node


def split_ref(ref):
    match = POINTER_RE.match(ref) if isinstance(ref, str) else None
    if match is None:
        raise ValueError('reference is not path#/pointer')
    return match.group('path'), match.group('pointer')


def flatten_outcomes(families):
    return [outcome for family in families for outcome in family['outcomes']]


class Live(object):
    """Pinned live inputs plus everything re-derived from them."""

    def __init__(self, read=None):
        self.read = read
        self.documents = {path: load_json(path, read) for path in JSON_DOCUMENTS}
        self.transport = self.documents[TRANSPORT_PATH]
        self.register = self.documents[REGISTER_PATH]
        self.matrix = self.documents[MATRIX_PATH]
        self.tuple = self.documents[TUPLE_VECTORS]
        self.loss = self.documents[LOSS_PATH]
        self.delivery = self.documents[DELIVERY_PATH]
        self._derive_profiles()
        self._derive_register()
        self.reads = self._derive_reads()
        self.families = self._derive_families()
        self.error_codes = sorted({
            outcome['error_code'] for outcome in flatten_outcomes(self.families)})
        self.not_bound_universe = self._derive_not_bound_universe()
        self.loss_exclusion = self._derive_loss_exclusion()
        self.pins = self._derive_pins()
        self.summary = self._derive_summary()

    def document(self, path):
        if path not in self.documents:
            raise DerivationError('unpinned document: ' + path)
        return self.documents[path]

    def resolve_ref(self, ref):
        path, pointer = split_ref(ref)
        return path, pointer, resolve(self.document(path), pointer)

    # -- transport profiles and exact tuples -----------------------------
    def _derive_profiles(self):
        profiles = self.transport.get('profiles')
        if not isinstance(profiles, list):
            raise DerivationError('transport profiles are malformed')
        self.profile_by_manifest = {}
        self.profile_by_revision = {}
        for profile in profiles:
            if not isinstance(profile, dict):
                raise DerivationError('transport profile is not an object')
            manifest = profile.get('manifest_sha256')
            revision = profile.get('profile_revision')
            if not is_hex(manifest, 64) or not isinstance(revision, str):
                raise DerivationError('transport profile identity is malformed')
            if manifest in self.profile_by_manifest \
                    or revision in self.profile_by_revision:
                raise DerivationError('duplicate transport profile')
            self.profile_by_manifest[manifest] = profile
            self.profile_by_revision[revision] = profile
        bindings = self.transport.get('bindings')
        if not isinstance(bindings, list):
            raise DerivationError('transport bindings are malformed')
        self.bindings = bindings

    @staticmethod
    def binding_tuple(row):
        return (row.get('manifest_sha256'), row.get('method'), row.get('path'),
                row.get('query'))

    def locate_binding(self, manifest, method, path, query):
        rows = [(index, row) for index, row in enumerate(self.bindings)
                if isinstance(row, dict)
                and self.binding_tuple(row) == (manifest, method, path, query)]
        if len(rows) != 1:
            raise DerivationError(
                'exact transport tuple is not unique: (%s, %s, %s, %s) matches=%d'
                % (manifest, method, path, query, len(rows)))
        return rows[0]

    def profile_for(self, manifest):
        profile = self.profile_by_manifest.get(manifest)
        if profile is None:
            raise DerivationError('no published profile for manifest ' + manifest)
        return profile

    # -- read-name coverage register -------------------------------------
    def _derive_register(self):
        owner_reads = self.register.get('owner_decided_reads')
        product_reads = self.register.get('product_reads')
        if not isinstance(owner_reads, list) or not isinstance(product_reads, list):
            raise DerivationError('read-name coverage register is malformed')
        self.owner_reads = owner_reads
        self.product_reads = product_reads
        self.register_by_name = {}
        self.register_bound = set()
        self.register_not_bound = set()
        for index, entry in enumerate(owner_reads):
            if not isinstance(entry, dict) or not isinstance(entry.get('name'), str):
                raise DerivationError('register owner row is malformed')
            self.register_by_name.setdefault(entry['name'], []).append(
                (index, entry))
            if entry.get('status') == BOUND:
                self.register_bound.add(entry['name'])
            elif entry.get('status') == NOT_BOUND:
                self.register_not_bound.add(entry['name'])
            else:
                raise DerivationError('register owner row has unknown status')

    def register_entry(self, read_name):
        entries = self.register_by_name.get(read_name, [])
        if len(entries) != 1:
            raise DerivationError(
                'read name does not resolve to exactly one register row: %s (%d)'
                % (read_name, len(entries)))
        return entries[0]

    # -- read universe ----------------------------------------------------
    def _derive_reads(self):
        reads = {}
        for read_name in READ_ORDER:
            manifest, method, path, query = READ_TUPLES[read_name]
            index, row = self.locate_binding(manifest, method, path, query)
            profile = self.profile_for(manifest)
            if row.get('grants') != profile.get('grants'):
                raise DerivationError('transport grants disagree with profile: '
                                      + read_name)
            if row.get('query') != read_name:
                raise DerivationError('transport query is not the read name: '
                                      + read_name)
            register_index, register_entry = self.register_entry(read_name)
            if register_entry.get('status') != BOUND:
                raise DerivationError('read name is not register BOUND: '
                                      + read_name)
            self._check_register_binding(read_name, manifest, method, path,
                                         query, profile)
            reads[read_name] = {
                'read_name': read_name,
                'binding_ref': '%s#/bindings/%d' % (TRANSPORT_PATH, index),
                'profile_revision': profile['profile_revision'],
                'manifest_sha256': manifest,
                'method': method,
                'path': path,
                'query': query,
                'grants': row.get('grants'),
                'semantic_status': profile.get('semanticConsumerStatus'),
                'observes': OBSERVES[read_name],
                'retry_granted': False,
                'mutates_state': False,
                'note': READ_NOTES[read_name],
            }
        return reads

    def _check_register_binding(self, read_name, manifest, method, path, query,
                                profile):
        """Join one exact transport tuple to the read-name coverage register."""
        if read_name in self.register_not_bound:
            raise DerivationError('promoted NOT_BOUND read: ' + read_name)
        if read_name not in self.register_bound:
            raise DerivationError('unknown read name (invented recovery): '
                                  + read_name)
        _, entry = self.register_entry(read_name)
        binding = entry.get('binding')
        if not isinstance(binding, dict):
            raise DerivationError('register binding is malformed: ' + read_name)
        if binding.get('query') != read_name or binding.get('method') != method:
            raise DerivationError('register binding method/query drift: '
                                  + read_name)
        if (binding.get('manifest_sha256') == manifest
                and binding.get('path') == path
                and binding.get('profile_revision') == profile['profile_revision']
                and binding.get('grants') == profile.get('grants')):
            return
        rule = self.matrix.get('binding_selection_rule')
        if (read_name in DUAL_TUPLE_READS
                and profile['profile_revision'] == RESALE_PROFILE
                and binding.get('profile_revision') == LOCAL_PROFILE
                and isinstance(rule, str)
                and RESALE_PROFILE in rule
                and 'dual-tuple' in rule.lower()):
            return
        raise DerivationError(
            'register binding does not match transport tuple: ' + read_name)

    def recovery_for(self, read_name):
        read = self.reads[read_name]
        return {
            'status': BOUND,
            'kind': 'RETAINED_STATE_OBSERVATION',
            'read_name': read_name,
            'profile_revision': read['profile_revision'],
            'manifest_sha256': read['manifest_sha256'],
            'method': read['method'],
            'path': read['path'],
            'query': read['query'],
            'binding_ref': read['binding_ref'],
            'grants': read['grants'],
            'observes': read['observes'],
            'retry_granted': False,
            'repair': REPAIR_NONE,
            'mutates_state': False,
        }

    # -- derivation -------------------------------------------------------
    def _artifact(self, path):
        raw = read_bytes(path, self.read)
        return {'path': path, 'sha256': sha256_bytes(raw),
                'gitBlob': git_blob_id(raw)}

    def _tuple_kind(self, step_id, code):
        matches = [(index, vector) for index, vector in
                   enumerate(self.tuple.get('vectors') or [])
                   if isinstance(vector, dict)
                   and vector.get('commerce_step') == step_id]
        if len(matches) != 1:
            raise DerivationError(
                'commerce step does not resolve to one tuple vector: %s (%d)'
                % (step_id, len(matches)))
        index, vector = matches[0]
        expected = vector.get('expected')
        if not isinstance(expected, dict) or expected.get('code') != code \
                or expected.get('kind') != BUSINESS_REJECT:
            raise DerivationError(
                'tuple vector kind/code does not match the refusal: ' + step_id)
        return BUSINESS_REJECT, '%s#/vectors/%d/expected/kind' % (
            TUPLE_VECTORS, index)

    def _tuple_kind_by_vector_id(self, vector_id, code):
        matches = [(index, vector) for index, vector in
                   enumerate(self.tuple.get('vectors') or [])
                   if isinstance(vector, dict) and vector.get('id') == vector_id]
        if len(matches) != 1:
            raise DerivationError(
                'vector id does not resolve to one tuple vector: %s (%d)'
                % (vector_id, len(matches)))
        index, vector = matches[0]
        expected = vector.get('expected')
        if not isinstance(expected, dict) or expected.get('code') != code \
                or expected.get('kind') != BUSINESS_REJECT:
            raise DerivationError(
                'tuple vector kind/code does not match the withheld refusal')
        return BUSINESS_REJECT, '%s#/vectors/%d/expected/kind' % (
            TUPLE_VECTORS, index)

    def _derive_families(self):
        return [
            self._journey_family(),
            self._bound_family(
                BOUND_ISSUANCE, BOUND_ISSUANCE_INPUT, BOUND_ISSUANCE_OUTPUT,
                BOUND_ISSUANCE_TEST,
                'CommerceBoundIssuanceVectorTests.'
                'test_all_refusals_preserve_detached_snapshots'),
            self._bound_family(
                BOUND_RESALE, BOUND_RESALE_INPUT, BOUND_RESALE_OUTPUT,
                BOUND_RESALE_TEST,
                'CommerceBoundResaleVectorTests.'
                'test_refusals_preserve_all_machines'),
            self._withheld_family(),
        ]

    def _journey_family(self):
        conformance = self.document(JOURNEY_INPUT)
        receipts = self.document(JOURNEY_OUTPUT)
        conf_steps = conformance.get('steps')
        rec_steps = receipts.get('steps')
        if not isinstance(conf_steps, list) or not isinstance(rec_steps, list):
            raise DerivationError('journey steps are malformed')
        if len(conf_steps) != 44 or len(rec_steps) != 44:
            raise DerivationError('journey step count is not 44')
        outcomes = []
        for index, (step, receipt) in enumerate(zip(conf_steps, rec_steps)):
            if not isinstance(step, dict) or not isinstance(receipt, dict):
                raise DerivationError('journey step is not an object')
            if step.get('id') != receipt.get('id') \
                    or step.get('action') != receipt.get('action'):
                raise DerivationError('journey input/receipt step drift: %d'
                                      % index)
            if 'expect_error' not in step:
                if 'rejection_code' in receipt:
                    raise DerivationError(
                        'journey receipt step carries a rejection: %d' % index)
                continue
            code = step.get('expect_error')
            if not isinstance(code, str):
                raise DerivationError('journey expect_error is not a string: %d'
                                      % index)
            if receipt.get('rejection_code') != code:
                raise DerivationError(
                    'journey receipt rejection_code drift: %d' % index)
            if 'receipt' in receipt:
                raise DerivationError('journey refusal carries a receipt: %d'
                                      % index)
            step_id = step.get('id')
            if step_id not in JOURNEY_READ:
                raise DerivationError(
                    'journey refusal has no published retained-state read: '
                    + str(step_id))
            error_type, error_type_ref = self._tuple_kind(step_id, code)
            outcomes.append({
                'outcome_id': '%s/%s' % (JOURNEY, step_id),
                'outcome_kind': REFUSAL,
                'error_type': error_type,
                'error_type_ref': error_type_ref,
                'error_code': code,
                'source_ref': '%s#/steps/%d/expect_error' % (JOURNEY_INPUT, index),
                'result_ref': '%s#/steps/%d/rejection_code' % (
                    JOURNEY_OUTPUT, index),
                'predicate': NO_JOURNAL_APPEND,
                'predicate_ref': {
                    'path': JOURNEY_TEST,
                    'symbol': 'CommerceJourneyConformanceTests.'
                              'test_one_show_covers_the_whole_published_journey',
                },
                'recovery': self.recovery_for(JOURNEY_READ[step_id]),
            })
        if not outcomes:
            raise DerivationError('journey family has no refusal')
        return {
            'family_id': JOURNEY,
            'shape': 'self_contained_refusals',
            'input': self._artifact(JOURNEY_INPUT),
            'output': self._artifact(JOURNEY_OUTPUT),
            'replay_test': {
                'path': JOURNEY_TEST,
                'symbol': 'CommerceJourneyConformanceTests.'
                          'test_one_show_covers_the_whole_published_journey',
            },
            'predicate': NO_JOURNAL_APPEND,
            'predicate_definition': PREDICATE_DEFINITIONS[NO_JOURNAL_APPEND],
            'error_type_source': self._artifact(TUPLE_VECTORS),
            'outcomes': outcomes,
        }

    def _bound_family(self, family_id, input_path, output_path, test_path,
                      symbol):
        source = self.document(input_path)
        receipts = self.document(output_path)
        in_cases = source.get('cases')
        out_cases = receipts.get('cases')
        if not isinstance(in_cases, list) or not isinstance(out_cases, list):
            raise DerivationError('bound cases are malformed: ' + family_id)
        if len(in_cases) != len(out_cases):
            raise DerivationError('bound case count drift: ' + family_id)
        outcomes = []
        read_name = BOUND_READ[family_id]
        for case_index, (case, receipt_case) in enumerate(
                zip(in_cases, out_cases)):
            if not isinstance(case, dict) or not isinstance(receipt_case, dict):
                raise DerivationError('bound case is not an object: ' + family_id)
            case_id = case.get('id')
            if not isinstance(case_id, str) or receipt_case.get('id') != case_id:
                raise DerivationError('bound case id drift: ' + family_id)
            in_steps = case.get('steps')
            out_steps = receipt_case.get('steps')
            if not isinstance(in_steps, list) or not isinstance(out_steps, list):
                raise DerivationError('bound steps are malformed: ' + family_id)
            if len(in_steps) != len(out_steps):
                raise DerivationError('bound step count drift: ' + family_id)
            for step_index, (step, receipt) in enumerate(
                    zip(in_steps, out_steps)):
                if not isinstance(step, dict) or not isinstance(receipt, dict):
                    raise DerivationError('bound step is not an object: '
                                          + family_id)
                step_id = step.get('id')
                if not isinstance(step_id, str) \
                        or receipt.get('id') != step_id \
                        or receipt.get('action') != step.get('action'):
                    raise DerivationError('bound step identity drift: '
                                          + family_id)
                if 'expect_error' not in step:
                    if 'rejection_code' in receipt:
                        raise DerivationError(
                            'bound receipt step carries a rejection: %s/%s'
                            % (family_id, step_id))
                    continue
                code = step.get('expect_error')
                if not isinstance(code, str):
                    raise DerivationError(
                        'bound expect_error is not a string: %s/%s'
                        % (family_id, step_id))
                if receipt.get('rejection_code') != code:
                    raise DerivationError(
                        'bound rejection_code drift: %s/%s'
                        % (family_id, step_id))
                if 'receipt' in receipt:
                    raise DerivationError(
                        'bound refusal carries a receipt: %s/%s'
                        % (family_id, step_id))
                outcomes.append({
                    'outcome_id': '%s/%s/%s' % (family_id, case_id, step_id),
                    'outcome_kind': REFUSAL,
                    'error_type': UNDETERMINED,
                    'error_type_ref': None,
                    'error_code': code,
                    'source_ref': '%s#/cases/%d/steps/%d/expect_error' % (
                        input_path, case_index, step_index),
                    'result_ref': '%s#/cases/%d/steps/%d/rejection_code' % (
                        output_path, case_index, step_index),
                    'predicate': NO_STATE_MUTATION,
                    'predicate_ref': {'path': test_path, 'symbol': symbol},
                    'recovery': self.recovery_for(read_name),
                })
        if not outcomes:
            raise DerivationError('bound family has no refusal: ' + family_id)
        return {
            'family_id': family_id,
            'shape': 'setup_and_history',
            'input': self._artifact(input_path),
            'output': self._artifact(output_path),
            'replay_test': {'path': test_path, 'symbol': symbol},
            'predicate': NO_STATE_MUTATION,
            'predicate_definition': PREDICATE_DEFINITIONS[NO_STATE_MUTATION],
            'outcomes': outcomes,
        }

    def _withheld_family(self):
        fixture = self.document(WITHHELD_FIXTURE)
        source_vector = fixture.get('source_vector')
        if not isinstance(source_vector, dict):
            raise DerivationError('withheld source_vector is missing')
        if source_vector.get('path') != TUPLE_VECTORS:
            raise DerivationError('withheld source_vector path drift')
        raw = read_bytes(TUPLE_VECTORS, self.read)
        if source_vector.get('sha256') != sha256_bytes(raw) \
                or source_vector.get('gitBlob') != git_blob_id(raw):
            raise DerivationError('withheld source_vector pin drift')
        if source_vector.get('id') and fixture.get('recovery_lookup') != NOT_BOUND:
            raise DerivationError('withheld recovery lookup drift')
        cases = fixture.get('cases')
        if not isinstance(cases, list):
            raise DerivationError('withheld cases are malformed')
        outcomes = []
        for case_index, case in enumerate(cases):
            if not isinstance(case, dict):
                raise DerivationError('withheld case is not an object')
            caller = case.get('expected_caller')
            evidence = case.get('producer_evidence')
            if not isinstance(caller, dict) or not isinstance(evidence, dict):
                raise DerivationError('withheld case is malformed')
            outcome = caller.get('outcome')
            if outcome == BUSINESS_REJECT:
                code = caller.get('rejection_code')
                if not isinstance(code, str):
                    raise DerivationError('withheld refusal has no code')
                codes = evidence.get('refusal_codes')
                if codes != [code]:
                    raise DerivationError(
                        'withheld producer refusal codes drift')
                error_type, error_type_ref = self._tuple_kind_by_vector_id(
                    source_vector.get('id'), code)
                outcomes.append({
                    'outcome_id': '%s/%s' % (WITHHELD, case.get('id')),
                    'outcome_kind': REFUSAL,
                    'error_type': error_type,
                    'error_type_ref': error_type_ref,
                    'error_code': code,
                    'source_ref': '%s#/cases/%d/expected_caller/'
                                  'rejection_code' % (WITHHELD_FIXTURE,
                                                      case_index),
                    'result_ref': '%s#/cases/%d/producer_evidence/'
                                  'refusal_codes/0' % (WITHHELD_FIXTURE,
                                                       case_index),
                    'predicate': NO_STATE_MUTATION,
                    'predicate_ref': {
                        'path': WITHHELD_TEST,
                        'symbol': 'CommerceWithheldResaleRefusalTests.'
                                  'test_delivery_controls_the_caller_observation',
                    },
                    'recovery': self.recovery_for(WITHHELD_READ),
                })
            elif outcome == 'UNKNOWN':
                if 'rejection_code' in caller:
                    raise DerivationError(
                        'withheld UNKNOWN caller carries a rejection code')
            else:
                raise DerivationError(
                    'withheld caller outcome is neither business-reject nor '
                    'UNKNOWN: %r' % (outcome,))
        if len(outcomes) != 1:
            raise DerivationError(
                'withheld family must contain exactly one delivered refusal: %d'
                % len(outcomes))
        return {
            'family_id': WITHHELD,
            'shape': 'self_contained_refusals',
            'input': self._artifact(WITHHELD_FIXTURE),
            'output': self._artifact(WITHHELD_FIXTURE),
            'replay_test': {
                'path': WITHHELD_TEST,
                'symbol': 'CommerceWithheldResaleRefusalTests.'
                          'test_delivery_controls_the_caller_observation',
            },
            'predicate': NO_STATE_MUTATION,
            'predicate_definition': PREDICATE_DEFINITIONS[NO_STATE_MUTATION],
            'error_type_source': self._artifact(TUPLE_VECTORS),
            'outcomes': outcomes,
        }

    # -- NOT_BOUND owner universe and loss exclusion ----------------------
    def _register_not_bound_row(self, index, entry, product=False):
        if product:
            return {
                'source_ref': '%s#/product_reads/%d' % (REGISTER_PATH, index),
                'screen_need': entry.get('screen_need'),
                'owner': entry.get('owner'),
                'blocker': entry.get('blocker'),
                'repair': REPAIR_NONE,
            }
        return {
            'source_ref': '%s#/owner_decided_reads/%d' % (REGISTER_PATH, index),
            'read_name': entry.get('name'),
            'owner': entry.get('owner'),
            'blocker': entry.get('blocker'),
            'repair': REPAIR_NONE,
        }

    def _derive_not_bound_universe(self):
        rows = []
        for index, entry in enumerate(self.owner_reads):
            if isinstance(entry, dict) and entry.get('status') == NOT_BOUND:
                rows.append(self._register_not_bound_row(index, entry))
        for index, entry in enumerate(self.product_reads):
            if isinstance(entry, dict) and entry.get('status') == NOT_BOUND:
                rows.append(self._register_not_bound_row(index, entry,
                                                         product=True))
        return rows

    def _derive_loss_exclusion(self):
        entries = self.loss.get('entries')
        if not isinstance(entries, list):
            raise DerivationError('loss recovery entries are malformed')
        paths = []
        for entry in entries:
            path = entry.get('fixture_path') if isinstance(entry, dict) else None
            if not isinstance(path, str):
                raise DerivationError('loss recovery entry has no fixture_path')
            paths.append(path)
        if JOURNEY_OUTPUT in paths:
            raise DerivationError('loss scan must exclude journey receipts')
        for path in paths:
            fixture = load_json(path, self.read)
            text = json.dumps(fixture, sort_keys=True)
            if BUSINESS_REJECT in text or 'rejection_code' in text:
                raise DerivationError(
                    'loss fixture contains a caller-visible refusal: ' + path)
        withheld = self.document(WITHHELD_FIXTURE)
        delivered = [case for case in withheld.get('cases') or []
                     if isinstance(case, dict)
                     and isinstance(case.get('expected_caller'), dict)
                     and case['expected_caller'].get('outcome') == BUSINESS_REJECT]
        if len(delivered) != 1:
            raise DerivationError(
                'withheld fixture delivered refusal count is not one')
        return {
            'rule': 'The UNKNOWN/loss outcomes in the delivery/loss packs '
                    'belong to COMMERCE_LOSS_RECOVERY_INDEX_V1 and are not '
                    'adverse refusals. The loss-zero scan covers exactly the '
                    'three entry fixture paths and excludes '
                    'commerce_journey_receipts_v1.json.',
            'loss_fixture_paths': paths,
            'loss_business_reject_count': 0,
            'withheld_fixture_path': WITHHELD_FIXTURE,
            'withheld_business_reject_count': len(delivered),
            'journey_receipts_excluded': True,
        }

    # -- pins and summary -------------------------------------------------
    def _derive_pins(self):
        pins = []
        for pin_id, path in PIN_SPECS:
            raw = read_bytes(path, self.read)
            pins.append({'id': pin_id, 'path': path,
                         'sha256': sha256_bytes(raw),
                         'gitBlob': git_blob_id(raw)})
        return pins

    def _derive_summary(self):
        outcomes = flatten_outcomes(self.families)
        codes = {}
        types = {}
        reads = {}
        for outcome in outcomes:
            codes[outcome['error_code']] = codes.get(outcome['error_code'], 0) + 1
            types[outcome['error_type']] = types.get(
                outcome['error_type'], 0) + 1
            read_name = outcome['recovery']['read_name']
            reads[read_name] = reads.get(read_name, 0) + 1
        return {
            'family_count': len(self.families),
            'outcome_count': len(outcomes),
            'refusal_outcome_count': len(outcomes),
            'distinct_error_code_count': len(self.error_codes),
            'error_code_counts': dict(sorted(codes.items())),
            'error_type_counts': dict(sorted(types.items())),
            'read_use_counts': dict(sorted(reads.items())),
            'bound_count': sum(1 for outcome in outcomes
                               if outcome['recovery']['status'] == BOUND),
            'not_bound_count': sum(1 for outcome in outcomes
                                   if outcome['recovery']['status'] == NOT_BOUND),
            'pin_count': len(self.pins),
        }


def validate(record, live=None):
    """Return every recorded-identity problem; empty means the record passes."""
    if live is None:
        try:
            live = Live()
        except (OSError, UnicodeError, json.JSONDecodeError,
                DerivationError) as error:
            return ['cannot derive live inputs: %s' % error]
    problems = []
    if not isinstance(record, dict):
        return ['record is not an object']
    check_keys(problems, 'record', record, TOP_KEYS)
    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append('record schema version drift')
    if record.get('record_kind') != RECORD_KIND:
        problems.append('record kind drift')
    if record.get('normative') is not False:
        problems.append('record must declare normative false')
    if record.get('record_date') != RECORD_DATE:
        problems.append('record date drift')
    if record.get('consumer') != CONSUMER:
        problems.append('consumer drift')

    check_basis(record, problems)
    check_qualification(record, problems)
    check_pins(record, live, problems)
    check_families(record, live, problems)
    check_error_code_set(record, live, problems)
    check_summary(record, live, problems)
    check_predicate_definitions(record, problems)
    check_first_result_rule(record, problems)
    check_recovery_universe(record, live, problems)
    check_not_bound_owner_universe(record, live, problems)
    check_missing_read_rule(record, problems)
    check_loss_exclusion(record, live, problems)
    check_non_claims(record, problems)
    scan_claims(record, 'record', problems)
    return problems


def check_basis(record, problems):
    basis = record.get('basis')
    if not isinstance(basis, dict):
        problems.append('basis block is missing')
        return
    check_keys(problems, 'basis', basis, BASIS_KEYS)
    for key in ('observed_origin_main', 'base_commit'):
        if not is_hex(basis.get(key), 40):
            problems.append('basis commit malformed: ' + key)
    if basis.get('task') != TASK:
        problems.append('basis task drift')
    if basis.get('dependencies') != DEPENDENCIES:
        problems.append('basis dependencies drift')
    if not isinstance(basis.get('note'), str) or not basis['note']:
        problems.append('basis note is missing')


def check_qualification(record, problems):
    qualification = record.get('qualification')
    if not isinstance(qualification, dict):
        problems.append('qualification block is missing')
        return
    check_keys(problems, 'qualification', qualification, QUALIFICATION_KEYS)
    if qualification != QUALIFICATION:
        problems.append('qualification drift')


def check_pins(record, live, problems):
    pins = record.get('pins')
    if not isinstance(pins, list):
        problems.append('pins are missing')
        return
    expected = [(pin['id'], pin['path']) for pin in live.pins]
    recorded = []
    by_id = {}
    by_path = {}
    for entry in pins:
        if not isinstance(entry, dict):
            problems.append('pin entry is not an object')
            continue
        check_keys(problems, 'pin', entry, PIN_KEYS)
        pin_id = entry.get('id')
        path = entry.get('path')
        if not isinstance(pin_id, str) or not pin_id:
            problems.append('pin id missing')
            continue
        if pin_id in by_id:
            problems.append('duplicate pin id: ' + pin_id)
        if not isinstance(path, str) or not path:
            problems.append('pin path missing: ' + pin_id)
            continue
        if path in (RECORD_PATH, RECORD_MIRROR_PATH):
            problems.append('pin must not point at the record itself: ' + pin_id)
        if path in by_path:
            problems.append('duplicate pin path: ' + path)
        if not is_hex(entry.get('sha256'), 64):
            problems.append('pin sha256 malformed: ' + pin_id)
        if not is_hex(entry.get('gitBlob'), 40):
            problems.append('pin gitBlob malformed: ' + pin_id)
        by_id[pin_id] = entry
        by_path[path] = entry
        recorded.append(pin_id)
    if [(pin_id, by_id[pin_id].get('path')) for pin_id in recorded] != expected:
        problems.append('pin membership/order drift: recorded=%r derived=%r'
                        % (recorded, [pin_id for pin_id, _ in expected]))
    for pin in live.pins:
        entry = by_id.get(pin['id'])
        if entry is None:
            problems.append('missing pin id: ' + pin['id'])
            continue
        if entry.get('path') != pin['path']:
            problems.append('pin path drift: %s (%s)'
                            % (pin['id'], entry.get('path')))
            continue
        try:
            raw = read_bytes(pin['path'])
        except OSError:
            problems.append('missing pinned bytes: ' + pin['path'])
            continue
        if sha256_bytes(raw) != pin['sha256']:
            problems.append('pin sha256 drift: %s (%s)'
                            % (pin['id'], pin['path']))
        if git_blob_id(raw) != pin['gitBlob']:
            problems.append('pin gitBlob drift: %s (%s)'
                            % (pin['id'], pin['path']))
        if entry.get('sha256') != pin['sha256']:
            problems.append('pin sha256 drift: %s (%s)'
                            % (pin['id'], pin['path']))
        if entry.get('gitBlob') != pin['gitBlob']:
            problems.append('pin gitBlob drift: %s (%s)'
                            % (pin['id'], pin['path']))


def check_families(record, live, problems):
    families = record.get('families')
    if not isinstance(families, list):
        problems.append('families are missing')
        return
    recorded_families = [family.get('family_id') if isinstance(family, dict)
                         else None for family in families]
    if recorded_families != FAMILY_ORDER:
        problems.append('family membership/order drift: recorded=%r derived=%r'
                        % (recorded_families, FAMILY_ORDER))
    derived_by_id = {family['family_id']: family for family in live.families}
    for family in families:
        if not isinstance(family, dict):
            problems.append('family is not an object')
            continue
        family_id = family.get('family_id')
        if family_id not in derived_by_id:
            problems.append('unknown family: ' + str(family_id))
            continue
        check_family(family_id, family, derived_by_id[family_id], live,
                     problems)


def check_family(family_id, family, derived, live, problems):
    check_keys(problems, 'family %s' % family_id, family, FAMILY_KEYS,
               FAMILY_OPTIONAL_KEYS)
    for key in ('shape', 'input', 'output', 'replay_test', 'predicate',
                'predicate_definition'):
        if family.get(key) != derived.get(key):
            problems.append('family %s drift: %s' % (family_id, key))
    if ('error_type_source' in derived) != ('error_type_source' in family):
        problems.append('family %s error_type_source presence drift'
                        % family_id)
    elif 'error_type_source' in derived \
            and family.get('error_type_source') != derived['error_type_source']:
        problems.append('family %s error_type_source drift' % family_id)

    outcomes = family.get('outcomes')
    if not isinstance(outcomes, list) or not outcomes:
        problems.append('family outcomes missing: ' + family_id)
        return
    derived_ids = [outcome['outcome_id'] for outcome in derived['outcomes']]
    derived_by_id = {outcome['outcome_id']: outcome
                     for outcome in derived['outcomes']}
    recorded_ids = []
    seen = set()
    for position, outcome in enumerate(outcomes):
        outcome_id = outcome.get('outcome_id') if isinstance(outcome, dict) \
            else None
        recorded_ids.append(outcome_id)
        if not isinstance(outcome_id, str) or not outcome_id:
            problems.append('outcome_id missing: %s[%d]'
                            % (family_id, position))
            continue
        if outcome_id in seen:
            problems.append('duplicate outcome id: ' + outcome_id)
        seen.add(outcome_id)
        if outcome_id not in derived_by_id:
            problems.append('unknown outcome: ' + outcome_id)
            continue
        check_outcome(family_id, position, outcome, derived_by_id[outcome_id],
                      live, problems)
    for outcome_id in derived_ids:
        if outcome_id not in seen:
            problems.append('outcome missing from index: ' + outcome_id)
    for position, outcome_id in enumerate(recorded_ids):
        if position < len(derived_ids) and outcome_id != derived_ids[position] \
                and outcome_id in derived_by_id \
                and outcome_id not in recorded_ids[:position]:
            problems.append('reordered outcome: ' + str(outcome_id))


def check_outcome(family_id, position, outcome, derived, live, problems):
    label = '%s[%d]' % (family_id, position)
    if not isinstance(outcome, dict):
        problems.append('outcome is not an object: ' + label)
        return
    check_keys(problems, 'outcome %s' % label, outcome, OUTCOME_KEYS)
    outcome_id = outcome.get('outcome_id')
    for key in ('outcome_kind', 'error_type', 'error_type_ref', 'error_code',
                'source_ref', 'result_ref', 'predicate', 'predicate_ref'):
        if outcome.get(key) != derived.get(key):
            problems.append('outcome metadata drift: %s (%s)'
                            % (outcome_id, key))
    if outcome.get('outcome_kind') != REFUSAL:
        problems.append('outcome kind malformed: ' + str(outcome_id))
    predicate_ref = outcome.get('predicate_ref')
    if isinstance(predicate_ref, dict):
        check_keys(problems, 'predicate_ref %s' % outcome_id, predicate_ref,
                   PREDICATE_REF_KEYS)
    else:
        problems.append('predicate_ref malformed: ' + str(outcome_id))

    check_source_ref(outcome, live, problems)
    check_result_ref(outcome, live, problems)
    check_error_type_ref(outcome, live, problems)
    check_recovery(outcome, derived, live, problems)

    identity = (
        outcome.get('outcome_kind'),
        outcome.get('error_type'),
        outcome.get('error_type_ref'),
        outcome.get('error_code'),
        outcome.get('source_ref'),
        outcome.get('result_ref'),
        outcome.get('predicate'),
        outcome.get('predicate_ref'),
        outcome.get('recovery'),
    )
    expected_identity = (
        derived['outcome_kind'], derived['error_type'],
        derived['error_type_ref'], derived['error_code'],
        derived['source_ref'], derived['result_ref'], derived['predicate'],
        derived['predicate_ref'], derived['recovery'])
    if identity != expected_identity:
        if isinstance(outcome.get('recovery'), dict) \
                and outcome['recovery'] != derived['recovery']:
            problems.append('outcome metadata drift: %s (recovery)'
                            % outcome_id)
        elif outcome.get('source_ref') != derived['source_ref'] \
                or outcome.get('result_ref') != derived['result_ref']:
            problems.append('outcome metadata drift: %s (pointer)'
                            % outcome_id)
        else:
            problems.append('outcome metadata drift: ' + str(outcome_id))


def _resolve_declaration(outcome, key, live, problems):
    outcome_id = outcome.get('outcome_id')
    ref = outcome.get(key)
    if not isinstance(ref, str):
        problems.append('%s is not a reference: %s' % (key, outcome_id))
        return None
    try:
        _, _, value = live.resolve_ref(ref)
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
        problems.append('%s does not resolve: %s (%s)'
                        % (key, outcome_id, error))
        return None
    return value


def check_source_ref(outcome, live, problems):
    outcome_id = outcome.get('outcome_id')
    value = _resolve_declaration(outcome, 'source_ref', live, problems)
    if value is None:
        return
    if not isinstance(value, str):
        problems.append('source_ref does not resolve to a string refusal '
                        'declaration: ' + str(outcome_id))
        return
    if value != outcome.get('error_code'):
        problems.append('source_ref does not equal the error code: '
                        + str(outcome_id))


def check_result_ref(outcome, live, problems):
    outcome_id = outcome.get('outcome_id')
    value = _resolve_declaration(outcome, 'result_ref', live, problems)
    if value is None:
        return
    if not isinstance(value, str):
        problems.append('result_ref does not resolve to a refusal code: '
                        + str(outcome_id))
        return
    if value != outcome.get('error_code'):
        problems.append('result_ref does not equal the refusal code: '
                        + str(outcome_id))


def check_error_type_ref(outcome, live, problems):
    outcome_id = outcome.get('outcome_id')
    ref = outcome.get('error_type_ref')
    if ref is None:
        if outcome.get('error_type') != UNDETERMINED:
            problems.append('error type is not UNDETERMINED without a source: '
                            + str(outcome_id))
        return
    value = _resolve_declaration(outcome, 'error_type_ref', live, problems)
    if value is None:
        return
    if not isinstance(value, str) or value != outcome.get('error_type'):
        problems.append('error_type_ref does not equal the error type: '
                        + str(outcome_id))


def check_recovery(outcome, derived, live, problems):
    outcome_id = outcome.get('outcome_id')
    recovery = outcome.get('recovery')
    if not isinstance(recovery, dict):
        problems.append('recovery block missing: ' + str(outcome_id))
        return
    status = recovery.get('status')
    derived_status = derived['recovery']['status']
    if status == BOUND:
        check_keys(problems, 'recovery %s' % outcome_id, recovery,
                   BOUND_RECOVERY_KEYS)
        for forbidden in sorted(FORBIDDEN_BOUND_KEYS & set(recovery)):
            problems.append('BOUND recovery has forbidden key %s: %s'
                            % (forbidden, outcome_id))
        check_bound_recovery(outcome, recovery, live, problems)
        if recovery != derived['recovery']:
            problems.append('BOUND recovery drift: ' + str(outcome_id))
    elif status == NOT_BOUND:
        check_keys(problems, 'recovery %s' % outcome_id, recovery,
                   NOT_BOUND_RECOVERY_KEYS)
        for forbidden in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(recovery)):
            problems.append('NOT_BOUND recovery has forbidden key %s: %s'
                            % (forbidden, outcome_id))
        check_not_bound_recovery(outcome, recovery, live, problems)
        if derived_status != NOT_BOUND:
            problems.append('recovery status drift: %s (recorded=%s derived=%s)'
                            % (outcome_id, status, derived_status))
    else:
        problems.append('recovery status malformed: ' + str(outcome_id))


def check_bound_recovery(outcome, recovery, live, problems):
    outcome_id = outcome.get('outcome_id')
    read_name = recovery.get('read_name')
    if not isinstance(read_name, str):
        problems.append('BOUND read_name malformed: ' + str(outcome_id))
        return
    if read_name in live.register_not_bound:
        problems.append('promoted NOT_BOUND read: ' + str(read_name))
    elif read_name not in live.register_bound:
        problems.append('unknown read name (invented recovery): '
                        + str(read_name))

    tuple_key = (recovery.get('manifest_sha256'), recovery.get('method'),
                 recovery.get('path'), recovery.get('query'))
    if tuple_key not in READ_TUPLES.values():
        problems.append('BOUND exact transport tuple is not an assigned read '
                        'tuple: ' + str(outcome_id))
    try:
        index, row = live.locate_binding(*tuple_key)
    except (DerivationError, TypeError):
        problems.append('BOUND exact transport tuple resolution failed: '
                        + str(outcome_id))
        row = None
        index = None
    if row is not None:
        if recovery.get('query') != read_name:
            problems.append('BOUND read_name/query mismatch: ' + str(outcome_id))
        if recovery.get('binding_ref') != '%s#/bindings/%d' % (
                TRANSPORT_PATH, index):
            problems.append('BOUND binding_ref drift: ' + str(outcome_id))
        profile = live.profile_for(recovery.get('manifest_sha256'))
        if recovery.get('profile_revision') != profile.get('profile_revision'):
            problems.append('BOUND profile drift: ' + str(outcome_id))
        if recovery.get('grants') != row.get('grants'):
            problems.append('BOUND grants drift: ' + str(outcome_id))
        if recovery.get('retry_granted') is not False:
            problems.append('BOUND retries are not granted: ' + str(outcome_id))
        if recovery.get('mutates_state') is not False:
            problems.append('BOUND observation must not mutate state: '
                            + str(outcome_id))
        if recovery.get('kind') != 'RETAINED_STATE_OBSERVATION':
            problems.append('BOUND recovery kind drift: ' + str(outcome_id))
        if not isinstance(recovery.get('observes'), str) \
                or not recovery['observes']:
            problems.append('BOUND observes text is missing: '
                            + str(outcome_id))
        if isinstance(read_name, str):
            try:
                live._check_register_binding(
                    read_name, recovery.get('manifest_sha256'),
                    recovery.get('method'), recovery.get('path'),
                    recovery.get('query'), profile)
            except DerivationError as error:
                problems.append('BOUND register join failed: %s (%s)'
                                % (outcome_id, error))
    binding_ref = recovery.get('binding_ref')
    if isinstance(binding_ref, str):
        try:
            path, _, value = live.resolve_ref(binding_ref)
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError):
            problems.append('BOUND binding_ref does not resolve: '
                            + str(outcome_id))
            return
        if path != TRANSPORT_PATH or not isinstance(value, dict):
            problems.append('BOUND binding_ref is not a transport row: '
                            + str(outcome_id))
        elif tuple_key != live.binding_tuple(value):
            problems.append('BOUND binding_ref row disagrees: '
                            + str(outcome_id))
    else:
        problems.append('BOUND binding_ref missing: ' + str(outcome_id))
    if recovery.get('repair') != REPAIR_NONE:
        problems.append('missing repair=NONE: ' + str(outcome_id))


def check_not_bound_recovery(outcome, recovery, live, problems):
    outcome_id = outcome.get('outcome_id')
    if recovery.get('repair') != REPAIR_NONE:
        problems.append('missing repair=NONE: ' + str(outcome_id))
    if not isinstance(recovery.get('reason'), str) or not recovery['reason']:
        problems.append('NOT_BOUND reason is missing: ' + str(outcome_id))
    blocker_ref = recovery.get('blocker_ref')
    if not isinstance(blocker_ref, str):
        problems.append('NOT_BOUND blocker_ref missing: ' + str(outcome_id))
        return
    try:
        path, _, row = live.resolve_ref(blocker_ref)
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError):
        problems.append('NOT_BOUND blocker_ref does not resolve: '
                        + str(outcome_id))
        return
    if path != REGISTER_PATH or not isinstance(row, dict):
        problems.append('NOT_BOUND blocker_ref is not a register row: '
                        + str(outcome_id))
        return
    expected_owner = row.get('owner')
    expected_blocker = row.get('blocker')
    if recovery.get('owner') != expected_owner:
        problems.append('NOT_BOUND owner mismatch: %s (recorded=%r derived=%r)'
                        % (outcome_id, recovery.get('owner'), expected_owner))
    if recovery.get('blocker') != expected_blocker:
        problems.append('NOT_BOUND blocker mismatch: %s (recorded=%r derived=%r)'
                        % (outcome_id, recovery.get('blocker'),
                           expected_blocker))


def check_error_code_set(record, live, problems):
    recorded = record.get('error_code_set')
    if not isinstance(recorded, list) \
            or not all(isinstance(code, str) for code in recorded):
        problems.append('error_code_set is not a list of strings')
        return
    if recorded != sorted(set(recorded)):
        problems.append('error_code_set is not sorted and distinct')
    if recorded != live.error_codes:
        problems.append('error code set drift: recorded=%r derived=%r'
                        % (recorded, live.error_codes))


def check_summary(record, live, problems):
    summary = record.get('summary')
    if not isinstance(summary, dict):
        problems.append('summary is missing')
        return
    check_keys(problems, 'summary', summary, SUMMARY_KEYS)
    for key in sorted(SUMMARY_KEYS):
        if summary.get(key) != live.summary[key]:
            problems.append('summary drift: %s recorded=%r derived=%r'
                            % (key, summary.get(key), live.summary[key]))


def check_predicate_definitions(record, problems):
    definitions = record.get('predicate_definitions')
    if not isinstance(definitions, dict):
        problems.append('predicate_definitions is missing')
        return
    if set(definitions) != set(PREDICATE_DEFINITIONS):
        problems.append('predicate_definitions membership drift')
        return
    if definitions != PREDICATE_DEFINITIONS:
        problems.append('predicate_definitions drift')


def check_first_result_rule(record, problems):
    rule = record.get('first_result_rule')
    if not isinstance(rule, dict):
        problems.append('first_result_rule is missing')
        return
    check_keys(problems, 'first_result_rule', rule, FIRST_RESULT_KEYS)
    markers = rule.get('replay_markers')
    if not isinstance(markers, dict):
        problems.append('first_result_rule replay_markers missing')
    else:
        check_keys(problems, 'first_result_rule.replay_markers', markers,
                   REPLAY_MARKER_KEYS)
    if rule != FIRST_RESULT_RULE:
        problems.append('first_result_rule drift')


def check_recovery_universe(record, live, problems):
    universe = record.get('recovery_universe')
    if not isinstance(universe, list):
        problems.append('recovery_universe is missing')
        return
    recorded_ids = [entry.get('read_name') if isinstance(entry, dict) else None
                    for entry in universe]
    if recorded_ids != READ_ORDER:
        problems.append('recovery universe membership/order drift: '
                        'recorded=%r derived=%r' % (recorded_ids, READ_ORDER))
    for entry in universe:
        if not isinstance(entry, dict):
            problems.append('recovery universe entry is not an object')
            continue
        read_name = entry.get('read_name')
        check_keys(problems, 'recovery universe %s' % read_name, entry,
                   READ_UNIVERSE_KEYS)
        for forbidden in sorted(FORBIDDEN_BOUND_KEYS & set(entry)):
            problems.append('recovery universe has forbidden key %s: %s'
                            % (forbidden, read_name))
        if not isinstance(read_name, str):
            problems.append('recovery universe read_name malformed')
            continue
        if read_name in live.register_not_bound:
            problems.append('promoted NOT_BOUND read: ' + str(read_name))
            continue
        if read_name not in live.register_bound:
            problems.append('invented recovery read: ' + str(read_name))
            continue
        if entry != live.reads[read_name]:
            problems.append('recovery universe drift: ' + str(read_name))
        try:
            path, _, row = live.resolve_ref(entry.get('binding_ref'))
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError,
                DerivationError):
            problems.append('recovery universe binding_ref does not resolve: '
                            + str(read_name))
            continue
        if path != TRANSPORT_PATH or not isinstance(row, dict) \
                or live.binding_tuple(row) != READ_TUPLES[read_name]:
            problems.append('recovery universe binding_ref row drift: '
                            + str(read_name))
            continue
        try:
            profile = live.profile_for(READ_TUPLES[read_name][0])
            live._check_register_binding(read_name, *READ_TUPLES[read_name],
                                         profile)
        except DerivationError as error:
            problems.append('recovery universe register join failed: %s (%s)'
                            % (read_name, error))


def check_not_bound_owner_universe(record, live, problems):
    universe = record.get('not_bound_owner_universe')
    if not isinstance(universe, list):
        problems.append('not_bound_owner_universe is missing')
        return
    if universe != live.not_bound_universe:
        problems.append('not_bound_owner_universe drift')
    for position, entry in enumerate(universe):
        if not isinstance(entry, dict):
            problems.append('not_bound_owner_universe[%d] is not an object'
                            % position)
            continue
        keys = NOT_BOUND_PRODUCT_KEYS if 'screen_need' in entry \
            else NOT_BOUND_UNIVERSE_KEYS
        check_keys(problems, 'not_bound_owner_universe[%d]' % position, entry,
                   keys)
        if entry.get('repair') != REPAIR_NONE:
            problems.append('not_bound_owner_universe repair is not NONE: %d'
                            % position)
        try:
            path, _, row = live.resolve_ref(entry.get('source_ref'))
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError):
            problems.append('not_bound_owner_universe source_ref does not '
                            'resolve: %d' % position)
            continue
        if path != REGISTER_PATH or not isinstance(row, dict) \
                or row.get('owner') != entry.get('owner') \
                or row.get('blocker') != entry.get('blocker'):
            problems.append('not_bound_owner_universe source_ref disagrees: %d'
                            % position)


def check_missing_read_rule(record, problems):
    rule = record.get('missing_read_rule')
    if not isinstance(rule, dict):
        problems.append('missing_read_rule is missing')
        return
    check_keys(problems, 'missing_read_rule', rule, MISSING_READ_RULE_KEYS)
    if rule.get('rule') != MISSING_READ_RULE['rule']:
        problems.append('missing_read_rule text drift')
    if rule.get('applies_to') != MISSING_READ_RULE['applies_to']:
        problems.append('missing_read_rule applies_to drift')
    if rule.get('forbidden_keys') != sorted(FORBIDDEN_NOT_BOUND_KEYS):
        problems.append('missing_read_rule forbidden_keys drift')


def check_loss_exclusion(record, live, problems):
    block = record.get('loss_exclusion')
    if not isinstance(block, dict):
        problems.append('loss_exclusion is missing')
        return
    check_keys(problems, 'loss_exclusion', block, LOSS_EXCLUSION_KEYS)
    if block != live.loss_exclusion:
        problems.append('loss exclusion drift')


def check_non_claims(record, problems):
    claims = record.get('non_claims')
    if not isinstance(claims, list) or not all(
            isinstance(claim, str) and claim for claim in claims):
        problems.append('non_claims is not a list of strings')
        return
    for claim in REQUIRED_NON_CLAIMS:
        if claim not in claims:
            problems.append('missing non-claim: ' + claim)


def scan_claims(value, path, problems):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_CLAIM_KEYS:
                problems.append('forbidden semantic claim key: %s.%s'
                                % (path, key))
            scan_claims(child, path + '.' + str(key), problems)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            scan_claims(child, '%s[%d]' % (path, index), problems)
    elif isinstance(value, str) and value in FORBIDDEN_CLAIM_VALUES:
        problems.append('forbidden semantic claim value: %s=%s' % (path, value))


def load_record(read=None):
    return load_json(RECORD_PATH, read)


def first_outcome(record):
    family = record['families'][0]
    return family, family['outcomes'][0]


def all_outcomes(record):
    for family in record['families']:
        for outcome in family['outcomes']:
            yield family, outcome


def self_test():
    try:
        live = Live()
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError,
            DerivationError) as error:
        print('self-test: cannot load inputs: %s' % error, file=sys.stderr)
        return 1
    baseline = validate(record, live)
    if baseline:
        print('self-test: unmodified record failed validation', file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def dropped_outcome(mutated):
        family, outcome = first_outcome(mutated)
        family['outcomes'].remove(outcome)

    def duplicated_outcome(mutated):
        family, outcome = first_outcome(mutated)
        family['outcomes'].append(copy.deepcopy(outcome))

    def reordered_outcomes(mutated):
        family = mutated['families'][0]
        family['outcomes'][0], family['outcomes'][1] = (
            family['outcomes'][1], family['outcomes'][0])

    def unknown_outcome(mutated):
        _, outcome = first_outcome(mutated)
        outcome['outcome_id'] = 'journey_conformance/selftest'

    def crossed_result_ref(mutated):
        family = mutated['families'][0]
        family['outcomes'][0]['result_ref'] = \
            family['outcomes'][1]['result_ref']

    def crossed_source_ref(mutated):
        family = mutated['families'][0]
        family['outcomes'][0]['source_ref'] = \
            family['outcomes'][1]['source_ref']

    def refusal_mapped_to_success(mutated):
        _, outcome = first_outcome(mutated)
        outcome['result_ref'] = JOURNEY_OUTPUT + '#/steps/0/receipt'

    def error_code_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['error_code'] = 'SELFTEST'

    def error_type_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['error_type'] = 'FsmRejected'

    def error_type_ref_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['error_type_ref'] = TUPLE_VECTORS + '#/vectors/0/expected/kind'

    def predicate_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['predicate'] = NO_STATE_MUTATION

    def source_ref_object(mutated):
        _, outcome = first_outcome(mutated)
        outcome['source_ref'] = JOURNEY_INPUT + '#/steps/22'

    def stale_pin(mutated):
        mutated['pins'][0]['sha256'] = '0' * 64

    def dropped_family(mutated):
        mutated['families'].pop()

    def swapped_families(mutated):
        mutated['families'].reverse()

    def summary_drift(mutated):
        mutated['summary']['outcome_count'] += 1

    def code_set_drift(mutated):
        mutated['error_code_set'] = mutated['error_code_set'][1:]

    def promoted_not_bound_read(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['read_name'] = 'list_shows'
        outcome['recovery']['query'] = 'list_shows'

    def invented_read(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['read_name'] = 'get_selftest'
        outcome['recovery']['query'] = 'get_selftest'

    def invented_binding_ref(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['binding_ref'] = TRANSPORT_PATH + '#/bindings/999'

    def bound_tuple_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['manifest_sha256'] = '0' * 64

    def cross_transport_swap(mutated):
        family = next(row for row in mutated['families']
                      if row['family_id'] == BOUND_RESALE)
        outcome = family['outcomes'][0]
        outcome['recovery'].update({
            'manifest_sha256': READ_TUPLES['get_show'][0],
            'method': READ_TUPLES['get_show'][1],
            'path': READ_TUPLES['get_show'][2],
            'query': 'get_listing',
            'read_name': 'get_listing',
            'profile_revision': LOCAL_PROFILE,
            'grants': 'none',
            'binding_ref': TRANSPORT_PATH + '#/bindings/4',
        })

    def not_bound_with_binding(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery'] = {
            'status': NOT_BOUND,
            'owner': 'Astra',
            'blocker': 'x',
            'blocker_ref': REGISTER_PATH + '#/owner_decided_reads/11',
            'repair': REPAIR_NONE,
            'reason': 'selftest',
            'binding_ref': TRANSPORT_PATH + '#/bindings/0',
        }

    def not_bound_with_fallback(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery'] = {
            'status': NOT_BOUND,
            'owner': 'Astra',
            'blocker': 'x',
            'blocker_ref': REGISTER_PATH + '#/owner_decided_reads/11',
            'repair': REPAIR_NONE,
            'reason': 'selftest',
            'fallback': 'get_operation_recovery',
        }

    def not_bound_owner_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery'] = {
            'status': NOT_BOUND,
            'owner': 'selftest owner',
            'blocker': 'summary subset, visibility values, limit/default and '
                       'sort key are UNDETERMINED with Astra',
            'blocker_ref': REGISTER_PATH + '#/owner_decided_reads/11',
            'repair': REPAIR_NONE,
            'reason': 'selftest',
        }

    def bound_with_command(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['command'] = 'resale_accept_resale'

    def invented_universe_read(mutated):
        mutated['recovery_universe'][0]['read_name'] = 'get_selftest'

    def promoted_universe_read(mutated):
        mutated['recovery_universe'][0]['read_name'] = 'list_shows'
        mutated['recovery_universe'][0]['query'] = 'list_shows'

    def loss_exclusion_drift(mutated):
        mutated['loss_exclusion']['loss_business_reject_count'] = 1

    def missing_non_claim(mutated):
        mutated['non_claims'].pop()

    def injected_semantic_claim(mutated):
        mutated['semanticConformance'] = True

    def first_result_drift(mutated):
        mutated['first_result_rule']['replay_markers']['duplicate'] = False

    def recovery_status_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['status'] = 'AVAILABLE'

    def predicate_definitions_drift(mutated):
        mutated['predicate_definitions'][NO_JOURNAL_APPEND] = 'selftest'

    def qualification_drift(mutated):
        mutated['qualification']['externalConsumerAcceptance'] = 'VERIFIED'

    def basis_dependencies_drift(mutated):
        mutated['basis']['dependencies'] = []

    def consumer_drift(mutated):
        mutated['consumer'] = 'selftest'

    def missing_read_rule_drift(mutated):
        mutated['missing_read_rule']['forbidden_keys'] = ['command']

    def withheld_result_ref_drift(mutated):
        family = next(row for row in mutated['families']
                      if row['family_id'] == WITHHELD)
        family['outcomes'][0]['result_ref'] = (
            WITHHELD_FIXTURE + '#/cases/2/producer_evidence/refusal_codes/0')

    controls = (
        ('missing outcome', dropped_outcome,
         'outcome missing from index:'),
        ('duplicate outcome id', duplicated_outcome,
         'duplicate outcome id:'),
        ('reordered outcome', reordered_outcomes, 'reordered outcome:'),
        ('unknown outcome', unknown_outcome, 'unknown outcome:'),
        ('crossed result_ref', crossed_result_ref,
         'result_ref does not equal the refusal code:'),
        ('crossed source_ref', crossed_source_ref,
         'source_ref does not equal the error code:'),
        ('refusal mapped to success', refusal_mapped_to_success,
         'result_ref does not resolve to a refusal code:'),
        ('error code drift', error_code_drift, 'outcome metadata drift:'),
        ('error type drift', error_type_drift, 'outcome metadata drift:'),
        ('error type ref drift', error_type_ref_drift,
         'outcome metadata drift:'),
        ('predicate drift', predicate_drift, 'outcome metadata drift:'),
        ('source_ref is an object', source_ref_object,
         'source_ref does not resolve to a string refusal declaration:'),
        ('stale pin digest', stale_pin, 'pin sha256 drift:'),
        ('missing family', dropped_family,
         'family membership/order drift:'),
        ('swapped families', swapped_families,
         'family membership/order drift:'),
        ('summary drift', summary_drift, 'summary drift:'),
        ('error code set drift', code_set_drift, 'error code set drift'),
        ('promoted NOT_BOUND read', promoted_not_bound_read,
         'promoted NOT_BOUND read:'),
        ('invented recovery read', invented_read,
         'unknown read name (invented recovery):'),
        ('invented binding ref', invented_binding_ref,
         'BOUND binding_ref does not resolve:'),
        ('BOUND tuple drift', bound_tuple_drift,
         'BOUND exact transport tuple resolution failed:'),
        ('cross-transport swap', cross_transport_swap,
         'BOUND recovery drift:'),
        ('NOT_BOUND with binding', not_bound_with_binding,
         'NOT_BOUND recovery has forbidden key binding_ref:'),
        ('NOT_BOUND with fallback', not_bound_with_fallback,
         'NOT_BOUND recovery has forbidden key fallback:'),
        ('NOT_BOUND owner drift', not_bound_owner_drift,
         'NOT_BOUND owner mismatch:'),
        ('BOUND with command', bound_with_command,
         'BOUND recovery has forbidden key command:'),
        ('invented recovery universe read', invented_universe_read,
         'invented recovery read:'),
        ('promoted recovery universe read', promoted_universe_read,
         'promoted NOT_BOUND read:'),
        ('loss exclusion drift', loss_exclusion_drift,
         'loss exclusion drift'),
        ('missing non-claim', missing_non_claim, 'missing non-claim:'),
        ('injected semantic claim', injected_semantic_claim,
         'forbidden semantic claim key:'),
        ('first-result rule drift', first_result_drift,
         'first_result_rule drift'),
        ('recovery status drift', recovery_status_drift,
         'recovery status malformed:'),
        ('predicate definitions drift', predicate_definitions_drift,
         'predicate_definitions drift'),
        ('qualification drift', qualification_drift, 'qualification drift'),
        ('basis dependencies drift', basis_dependencies_drift,
         'basis dependencies drift'),
        ('consumer drift', consumer_drift, 'consumer drift'),
        ('missing-read rule drift', missing_read_rule_drift,
         'missing_read_rule forbidden_keys drift'),
        ('withheld pointer drift', withheld_result_ref_drift,
         'outcome metadata drift:'),
    )
    for label, mutate, marker in controls:
        mutated = copy.deepcopy(record)
        try:
            mutate(mutated)
        except (AssertionError, KeyError, IndexError, StopIteration) as error:
            print('self-test: control cannot run (%s): %s' % (label, error),
                  file=sys.stderr)
            return 1
        found = validate(mutated, live)
        if not any(marker in problem for problem in found):
            print('self-test: %s was accepted' % label, file=sys.stderr)
            for problem in found:
                print('- ' + problem, file=sys.stderr)
            return 1
        caught = next(problem for problem in found if marker in problem)
        print('self-test: detected %s (%s)' % (label, caught))
    print('self-test: pass (%d negative controls)' % len(controls))

    try:
        fresh_live = Live()
        fresh_record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError,
            DerivationError) as error:
        print('self-test: cannot re-read inputs: %s' % error, file=sys.stderr)
        return 1
    residual = validate(fresh_record, fresh_live)
    if residual:
        print('self-test: original inputs failed re-validation', file=sys.stderr)
        for item in residual:
            print('- ' + item, file=sys.stderr)
        return 1
    print('self-test: original record and pinned inputs re-validated')
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_commerce_adverse_outcome_index.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        live = Live()
    except (OSError, UnicodeError, json.JSONDecodeError,
            DerivationError) as error:
        print('commerce adverse outcome index check failed:', file=sys.stderr)
        print('- cannot derive live inputs: %s' % error, file=sys.stderr)
        return 1
    try:
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('commerce adverse outcome index check failed:', file=sys.stderr)
        print('- cannot read record: %s' % error, file=sys.stderr)
        return 1
    problems = validate(record, live)
    if problems:
        print('commerce adverse outcome index check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    summary = live.summary
    print('commerce adverse outcome index ok: families=%d outcomes=%d '
          'codes=%d bound=%d not_bound=%d pins=%d'
          % (summary['family_count'], summary['outcome_count'],
             summary['distinct_error_code_count'], summary['bound_count'],
             summary['not_bound_count'], summary['pin_count']))
    print('non-normative navigation only; every recovery is an exact published '
          'read binding or NOT_BOUND with repair=NONE')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
