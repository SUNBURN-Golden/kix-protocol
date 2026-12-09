#!/usr/bin/env python3
"""Check the non-normative Capital adverse-outcome consumer index.

The record at ``docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json`` navigates
every caller-visible refusal and adverse outcome already recorded in the merged
Capital companion packs: the ``capital_refusal`` contract refusals plus the
error envelopes of the operation-replay, terminal-capacity, pre-draw-terminal
and refund-identity histories, and the reconcile-gap observations of the
freshness, offsetting-claim-gap and shared-exposure-completeness packs.

This checker is standard library only and imports no repository module. It
re-derives the whole outcome set from the pinned companion index and fixtures.
For each outcome it derives the exact error type/code (or the absence of one
for a reconcile gap), the family/scenario/case/step pointer, the
first-result/no-mutation predicate named by that family's existing replay
test, and the existing owner/blocker row in the pinned fact-binding matrix.
Every pin is recomputed (raw-byte sha256 and Git blob id).

The record is non-normative navigation. Every enumerated outcome is
``NOT_BOUND``: no published point read returns a refusal code or a reconcile
gap, and the only published recovery route (``get_operation_recovery``) is a
Commerce resale read, not a Capital credit recovery and not a substitute. A
``NOT_BOUND`` outcome may not carry a binding, fallback, route, command or
replacement, and no read, route, command, fixture or policy value is invented.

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
RECORD_PATH = 'docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json'
RECORD_MIRROR_PATH = 'docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.md'
INDEX_PATH = 'docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json'
MATRIX_PATH = 'docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json'
TRANSPORT_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
READ_QUERIES_PATH = 'docs/contracts/READ_MODEL_QUERIES.md'
CONTRACT_ONLY_OPENAPI = 'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'
INTEGRATION_GATE_OPENAPI = 'docs/contracts/openapi/kix-protocol.integration-gate.openapi.json'

SCHEMA_VERSION = 'kix-capital-adverse-outcome-index/1'
RECORD_KIND = 'NON_NORMATIVE_ADVERSE_OUTCOME_INDEX'
RECORD_DATE = '2026-12-09'
CONSUMER = 'kix-capital'
TASK = 'plan-capital-adverse-outcome-consumer-index'
DEPENDENCIES = [
    'plan-plan-capital-companion-evidence-index',
    'plan-capital-refusal-vectors',
    'plan-plan-capital-fact-binding-matrix',
]

REFUSAL = 'REFUSAL'
RECONCILE_GAP = 'RECONCILE_GAP'
INPUT_UNCHANGED = 'INPUT_UNCHANGED'
NO_MUTATION = 'NO_MUTATION'
OBSERVATION_ONLY = 'OBSERVATION_ONLY'
NOT_BOUND = 'NOT_BOUND'
BOUND = 'BOUND'
REPAIR_NONE = 'NONE'
OWNERS = frozenset({'Astra', 'User/legal', 'payment provider'})

# family id, derivation rule, predicate. Order is the record's family order.
FAMILY_SPECS = (
    ('capital_refusal', 'REFUSAL_CONTRACT_EXPECTED_ERROR', INPUT_UNCHANGED),
    ('capital_operation_replay', 'REFUSAL_RESULT_ERROR_ENVELOPE', NO_MUTATION),
    ('capital_terminal_capacity', 'REFUSAL_RESULT_ERROR_ENVELOPE', NO_MUTATION),
    ('capital_predraw_terminal', 'REFUSAL_RESULT_ERROR_ENVELOPE', NO_MUTATION),
    ('capital_refund_identity', 'REFUSAL_RESULT_ERROR_ENVELOPE', NO_MUTATION),
    ('capital_reconcile_freshness', 'RECONCILE_GAP_WITHIN_TOLERANCE_FALSE', OBSERVATION_ONLY),
    ('capital_offsetting_claim_gaps', 'RECONCILE_GAP_WITHIN_TOLERANCE_FALSE', OBSERVATION_ONLY),
    ('capital_shared_exposure_reconcile_completeness',
     'RECONCILE_GAP_WITHIN_TOLERANCE_FALSE', OBSERVATION_ONLY),
)
FAMILY_ORDER = [row[0] for row in FAMILY_SPECS]
SPEC_BY_FAMILY = {row[0]: row for row in FAMILY_SPECS}
ERROR_FAMILIES = [row[0] for row in FAMILY_SPECS if row[1].startswith('REFUSAL')]
NON_REFUSAL_ERROR_FAMILIES = [name for name in ERROR_FAMILIES if name != 'capital_refusal']

# Existing fact-binding-matrix undetermined rows, cited as the owner/blocker.
OWNER_ROWS = {
    'capital_operation_replay': (4, 0),
    'capital_terminal_capacity': (4, 0),
    'capital_predraw_terminal': (3, 0),
    'capital_refund_identity': (1, 1),
    'capital_reconcile_freshness': (7, 0),
    'capital_offsetting_claim_gaps': (7, 0),
    'capital_shared_exposure_reconcile_completeness': (7, 0),
}
CAPITAL_REFUSAL_V_ROW = (3, 0)
CAPITAL_REFUSAL_E_ROW = (5, 0)

REASON_BY_KIND = {
    REFUSAL: 'No published read returns this refusal code and no published '
             'Capital recovery route exists; the existing owner and blocker '
             'are cited and repair remains NONE.',
    RECONCILE_GAP: 'No published read returns this reconcile gap and no '
                   'published Capital recovery route exists; the existing '
                   'owner and blocker are cited and repair remains NONE.',
}

PREDICATE_DEFINITIONS = {
    INPUT_UNCHANGED: 'The family replay asserts that the literal observer '
                     'arguments and keywords are unchanged after the '
                     'capital_refusal rejection.',
    NO_MUTATION: 'The family replay asserts that the public settlement, credit '
                 'and claim snapshot preceding the refusal is unchanged by '
                 'the refused operation.',
    OBSERVATION_ONLY: 'The family replay asserts that the variance observation '
                      'is read-only: mutates_state is false and '
                      'authorizes_exposure is false.',
}
FIRST_RESULT_RULE_TEXT = (
    'Same-key accepted replays in the operation-replay, terminal-capacity, '
    'pre-draw-terminal and refund-identity packs retain the first receipt with '
    'duplicate=true and applied=null. Those success rows are not adverse '
    'outcomes and are not enumerated.')
MISSING_READ_RULE_TEXT = (
    'A NOT_BOUND outcome carries no read, route, binding, binding reference, '
    'fallback, replacement, substitute or command. It cites the existing owner '
    'and blocker and keeps repair=NONE; no read or route is invented.')

FORBIDDEN_NOT_BOUND_KEYS = frozenset({
    'action', 'binding', 'binding_ref', 'command', 'fallback', 'grants',
    'manifest_sha256', 'method', 'path', 'profile_revision', 'query', 'reads',
    'replacement', 'route', 'substitute',
})
FORBIDDEN_OUTCOME_KEYS = frozenset({
    'action', 'binding', 'binding_ref', 'command', 'fallback', 'read', 'reads',
    'replacement', 'route', 'substitute',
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

TOP_KEYS = {
    'record_schema_version', 'record_kind', 'normative', 'record_date',
    'consumer', 'basis', 'qualification', 'pins', 'families',
    'refusal_code_set', 'predicate_definitions', 'first_result_rule',
    'recovery_route_universe', 'missing_read_rule', 'counts', 'non_claims',
}
BASIS_KEYS = {'observed_origin_main', 'base_commit', 'task', 'dependencies', 'note'}
QUALIFICATION_KEYS = {
    'externalConsumerAcceptance', 'productLimits', 'legalResponsibility',
    'observationMapping', 'refundComponent', 'recoveryMapping', 'repair',
    'authorizesExposure', 'mutatesState', 'failClosed', 'evidenceClass',
}
QUALIFICATION = {
    'externalConsumerAcceptance': 'UNVERIFIED',
    'productLimits': {'status': 'UNDETERMINED', 'owner': 'Astra'},
    'legalResponsibility': {'status': 'UNDETERMINED', 'owner': 'User/legal'},
    'observationMapping': 'NOT_BOUND',
    'refundComponent': 'NOT_BOUND',
    'recoveryMapping': 'NOT_BOUND',
    'repair': 'NONE',
    'authorizesExposure': False,
    'mutatesState': False,
    'failClosed': True,
    'evidenceClass': 'B',
}
PIN_KEYS = {'id', 'path', 'sha256', 'gitBlob'}
FAMILY_KEYS = {'family_id', 'shape', 'pack_ref', 'replay_test', 'derivation_rule',
               'outcomes'}
REPLAY_KEYS = {'path', 'symbol'}
OUTCOME_KEYS = {
    'outcome_id', 'scenario_id', 'case_id', 'step_id', 'section', 'outcome_kind',
    'error_type', 'error_code', 'result_ref', 'companion_entry_ref', 'predicate',
    'predicate_ref', 'recovery',
}
PREDICATE_REF_KEYS = {'path', 'symbol'}
NOT_BOUND_KEYS = {'status', 'owner', 'blocker', 'blocker_ref', 'repair', 'reason'}
BOUND_KEYS = {'status', 'binding_ref', 'binding_key', 'profile_revision',
              'grants', 'retry_granted', 'bound_fact_ref'}
BINDING_KEY_KEYS = {'manifest_sha256', 'method', 'path', 'query'}
ROUTE_KEYS = {'route_id', 'binding_ref', 'profile_revision', 'method', 'path',
              'grants', 'semantic_status', 'capital_substitute', 'retry_granted',
              'response_variants', 'note'}
MISSING_READ_RULE_KEYS = {'rule', 'applies_to', 'forbidden_keys'}
FIRST_RESULT_KEYS = {'rule', 'applies_to', 'replay_markers', 'success_rows_enumerated'}
REPLAY_MARKER_KEYS = {'duplicate', 'applied'}
COUNT_KEYS = {
    'family_count', 'outcome_count', 'refusal_outcome_count',
    'reconcile_gap_count', 'distinct_refusal_code_count', 'not_bound_count',
    'bound_count', 'pin_count',
}

READ_ORDER = ['get_settlement', 'get_credit_advance', 'get_credit_claim']
READ_PROFILE = 'read-model-reference-1'
READ_GRANTS = 'none'
READ_SEMANTIC = 'HOLD_SEMANTIC'
READ_PATH = '/x-kix-contract-only/local-call'
RECOVERY_QUERY = 'get_operation_recovery'
RECOVERY_PROFILE = 'commerce-resale-read-transport-1'
RECOVERY_PATH = '/x-kix-contract-only/read/get_operation_recovery'
RECOVERY_GRANTS = 'local fixture resale reads only'
RECOVERY_VARIANTS = ['ACCEPTED', 'CUT_AVAILABLE', 'UNKNOWN']
RECOVERY_NOTE = ('Commerce resale read route; not a Capital credit recovery '
                 'and not a substitute for any Capital adverse outcome.')
READ_NOTE = ('Published point read exposing Capital state, not a refusal code '
             'or reconcile gap; not a recovery route.')

EXTRA_PINS = (
    ('capital_companion_evidence_index', INDEX_PATH),
    ('capital_fact_binding_matrix', MATRIX_PATH),
    ('read_binding_by_transport', TRANSPORT_PATH),
    ('read_model_queries', READ_QUERIES_PATH),
    ('contract_only_openapi', CONTRACT_ONLY_OPENAPI),
    ('integration_gate_openapi', INTEGRATION_GATE_OPENAPI),
)

REQUIRED_NON_CLAIMS = (
    'Non-normative discovery only; no protocol interface, client or execution authority.',
    'Source-informed Class B synthetic evidence is not clean-room verification or A2 non-author review.',
    'External kix-capital acceptance remains UNVERIFIED; no consumer was invoked.',
    'Product limits remain UNDETERMINED—Astra; legal responsibility UNDETERMINED—User/legal.',
    'Every enumerated outcome is NOT_BOUND with repair=NONE; the existing owner and blocker are cited and no substitute is claimed.',
    'The only published recovery route, get_operation_recovery, is a Commerce resale read, not a Capital credit recovery and not a substitute.',
    'No read, route, command, fixture or policy value is added and no existing record status changes.',
    'Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.',
    'No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.',
    'Local checks do not establish exact-head hosted KTX/KIX CI, independent review or production readiness.',
)

POINTER = re.compile(r'^(?P<path>[^#]+)#(?P<pointer>/[^\s]*)$')
COMPANION_POINTER = re.compile(
    r'^/packs/(?P<pack>0|[1-9][0-9]*)/(?P<kind>entries|observations)/'
    r'(?P<index>0|[1-9][0-9]*)$')


class DerivationError(Exception):
    """The pinned live inputs cannot be derived into a consistent index."""


def read_bytes(path, read=None):
    if read is not None:
        return read(path)
    return (ROOT / path).read_bytes()


def read_text(path, read=None):
    return read_bytes(path, read).decode('utf-8')


def load_json(path, read=None):
    return json.loads(read_text(path, read))


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob_id(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def is_hex(value, length):
    return isinstance(value, str) and len(value) == length \
        and all(char in '0123456789abcdef' for char in value)


def extras(problems, label, actual, required, optional=()):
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
    match = POINTER.match(ref) if isinstance(ref, str) else None
    if match is None:
        raise ValueError('reference is not path#/pointer')
    return match.group('path'), match.group('pointer')


def join_pointer(base, nested):
    if not nested:
        return base
    return base + (nested if nested.startswith('/') else '/' + nested)


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def find_within_tolerance_false(node, nested=''):
    """Yield (nested pointer, object) for every strict false tolerance flag."""
    found = []
    if isinstance(node, dict):
        for key, child in node.items():
            found.extend(find_within_tolerance_false(child, nested + '/' + key))
        if node.get('within_tolerance') is False:
            found.append((nested, node))
    elif isinstance(node, list):
        for index, child in enumerate(node):
            found.extend(find_within_tolerance_false(
                child, nested + '/' + str(index)))
    return found


class Live(object):
    """Pinned live inputs plus everything re-derived from them."""

    def __init__(self, read=None):
        self.read = read
        self.index = load_json(INDEX_PATH, read)
        self.matrix = load_json(MATRIX_PATH, read)
        self.transport = load_json(TRANSPORT_PATH, read)
        self.documents = {}
        self.packs = []
        self.pack_index = {}
        self.derived = {}
        self.refusal_codes = []
        self.pins = []
        self.routes = []
        self.counts = {}
        self._load_packs()
        self._derive_outcomes()
        self._derive_pins()
        self._derive_routes()
        self._derive_counts()

    def document(self, path):
        if path not in self.documents:
            self.documents[path] = load_json(path, self.read)
        return self.documents[path]

    def resolve_ref(self, ref):
        path, pointer = split_ref(ref)
        return path, pointer, resolve(self.document(path), pointer)

    def _load_packs(self):
        packs = self.index.get('packs') if isinstance(self.index, dict) else None
        if not isinstance(packs, list):
            raise DerivationError('companion index packs are malformed')
        self.packs = packs
        for position, pack in enumerate(packs):
            if not isinstance(pack, dict) or not isinstance(pack.get('id'), str):
                raise DerivationError('companion pack %d has no id' % position)
            if pack['id'] in self.pack_index:
                raise DerivationError('duplicate companion family: ' + pack['id'])
            self.pack_index[pack['id']] = position
        for family_id in FAMILY_ORDER:
            if family_id not in self.pack_index:
                raise DerivationError('missing companion family: ' + family_id)

    def pack(self, family_id):
        return self.packs[self.pack_index[family_id]]

    def pack_ref(self, family_id):
        return '%s#/packs/%d' % (INDEX_PATH, self.pack_index[family_id])

    def owner_row(self, family_id, case_id):
        if family_id == 'capital_refusal':
            fact, undetermined = (CAPITAL_REFUSAL_V_ROW
                                  if isinstance(case_id, str) and case_id.startswith('V')
                                  else CAPITAL_REFUSAL_E_ROW)
        else:
            fact, undetermined = OWNER_ROWS[family_id]
        try:
            row = self.matrix['facts'][fact]['undetermined'][undetermined]
        except (KeyError, IndexError, TypeError):
            raise DerivationError('missing fact-binding undetermined row: %s'
                                  % family_id)
        if row.get('status') != 'UNDETERMINED':
            raise DerivationError('fact-binding row is not UNDETERMINED: %s'
                                  % family_id)
        if row.get('owner') not in OWNERS or not isinstance(row.get('value'), str):
            raise DerivationError('fact-binding row is malformed: %s' % family_id)
        return row['owner'], row['value'], '%s#/facts/%d/undetermined/%d' % (
            MATRIX_PATH, fact, undetermined)

    def _derive_outcomes(self):
        for family_id in FAMILY_ORDER:
            spec = SPEC_BY_FAMILY[family_id]
            pack = self.pack(family_id)
            outcomes = []
            if spec[1] == 'REFUSAL_CONTRACT_EXPECTED_ERROR':
                outcomes = self._derive_contract_refusals(family_id, pack, spec)
            elif spec[1] == 'REFUSAL_RESULT_ERROR_ENVELOPE':
                outcomes = self._derive_envelope_refusals(family_id, pack, spec)
            else:
                outcomes = self._derive_reconcile_gaps(family_id, pack, spec)
            if not outcomes:
                raise DerivationError('family has no derived outcome: ' + family_id)
            self.derived[family_id] = outcomes
        codes = sorted({outcome['error_code'] for outcomes in self.derived.values()
                        for outcome in outcomes
                        if outcome['outcome_kind'] == REFUSAL})
        if not codes:
            raise DerivationError('refusal code set is empty')
        self.refusal_codes = codes

    def _base_outcome(self, family_id, pack, spec, outcome_id, meta, kind,
                      error_type, error_code, result_ref, companion_ref):
        owner, blocker, blocker_ref = self.owner_row(family_id, meta.get('case_id'))
        reason = REASON_BY_KIND[kind]
        return {
            'outcome_id': outcome_id,
            'scenario_id': meta.get('scenario_id'),
            'case_id': meta.get('case_id'),
            'step_id': meta.get('step_id'),
            'section': meta.get('section'),
            'outcome_kind': kind,
            'error_type': error_type,
            'error_code': error_code,
            'result_ref': result_ref,
            'companion_entry_ref': companion_ref,
            'predicate': spec[2],
            'predicate_ref': {'path': pack['replay_test']['path'],
                              'symbol': pack['replay_test']['symbol']},
            'recovery': {
                'status': NOT_BOUND,
                'owner': owner,
                'blocker': blocker,
                'blocker_ref': blocker_ref,
                'repair': REPAIR_NONE,
                'reason': reason,
            },
        }

    def _derive_contract_refusals(self, family_id, pack, spec):
        outcomes = []
        for position, entry in enumerate(pack.get('entries') or []):
            ref = entry.get('result_ref')
            if not isinstance(ref, str):
                raise DerivationError('refusal entry has no result_ref: ' + family_id)
            _, _, value = self.resolve_ref(ref)
            if not (isinstance(value, dict) and set(value) == {'type', 'code'}):
                raise DerivationError('expected_error is not {type, code}: ' + ref)
            case_id = entry.get('case_id')
            if not isinstance(case_id, str):
                raise DerivationError('capital_refusal entry has no case_id')
            outcome_id = '%s/%s' % (family_id, case_id)
            companion = '%s/entries/%d' % (self.pack_ref(family_id), position)
            outcomes.append(self._base_outcome(
                family_id, pack, spec, outcome_id,
                {'scenario_id': None, 'case_id': case_id, 'step_id': None,
                 'section': None},
                REFUSAL, value['type'], value['code'], ref, companion))
        return outcomes

    def _derive_envelope_refusals(self, family_id, pack, spec):
        outcomes = []
        for position, entry in enumerate(pack.get('entries') or []):
            ref = entry.get('result_ref')
            if not isinstance(ref, str):
                raise DerivationError('error entry has no result_ref: ' + family_id)
            _, _, value = self.resolve_ref(ref)
            if not isinstance(value, dict) or 'error' not in value:
                continue
            error = value['error']
            if not (isinstance(error, dict) and set(error) == {'type', 'code'}):
                raise DerivationError('error envelope is not {type, code}: ' + ref)
            scenario = entry.get('scenario_id')
            step = entry.get('step_id')
            section = entry.get('section')
            if not isinstance(scenario, str) or not isinstance(step, str):
                raise DerivationError('error entry has no scenario/step: ' + ref)
            outcome_id = '%s/%s/%s/%s' % (family_id, scenario, section, step)
            companion = '%s/entries/%d' % (self.pack_ref(family_id), position)
            outcomes.append(self._base_outcome(
                family_id, pack, spec, outcome_id,
                {'scenario_id': scenario, 'case_id': None, 'step_id': step,
                 'section': section},
                REFUSAL, error['type'], error['code'], ref, companion))
        return outcomes

    def _derive_reconcile_gaps(self, family_id, pack, spec):
        outcomes = []
        seen = {}
        candidates = []
        for position, entry in enumerate(pack.get('entries') or []):
            ref = entry.get('result_ref')
            if not isinstance(ref, str):
                raise DerivationError('gap entry has no result_ref: ' + family_id)
            candidates.append(('entries', position, ref, entry))
        for position, observation in enumerate(pack.get('observations') or []):
            ref = observation.get('ref')
            if not isinstance(ref, str):
                raise DerivationError('gap observation has no ref: ' + family_id)
            candidates.append(('observations', position, ref, observation))
        for kind, position, ref, source in candidates:
            path, pointer, value = self.resolve_ref(ref)
            for nested, target in find_within_tolerance_false(value):
                target_pointer = join_pointer(pointer, nested)
                key = (path, target_pointer)
                if key in seen:
                    continue
                seen[key] = True
                variance = target.get('variance')
                if not is_number(variance) or variance == 0:
                    raise DerivationError(
                        'within_tolerance false without non-zero variance: ' + ref)
                if target.get('mutates_state') is not False:
                    raise DerivationError(
                        'reconcile gap does not record mutates_state false: ' + ref)
                if target.get('authorizes_exposure') is not False:
                    raise DerivationError(
                        'reconcile gap does not record authorizes_exposure false: '
                        + ref)
                meta = {
                    'scenario_id': source.get('scenario_id'),
                    'case_id': source.get('case_id'),
                    'step_id': source.get('step_id'),
                    'section': source.get('section'),
                }
                outcome_id = '%s/%s/%d:%s' % (family_id, kind, position,
                                              target_pointer)
                companion = '%s/%s/%d' % (self.pack_ref(family_id), kind, position)
                outcomes.append(self._base_outcome(
                    family_id, pack, spec, outcome_id, meta, RECONCILE_GAP,
                    None, None, '%s#%s' % (path, target_pointer), companion))
        return outcomes

    def _derive_pins(self):
        entries = []
        seen = set()
        for pin_id, path in EXTRA_PINS:
            raw = read_bytes(path, self.read)
            entries.append({'id': pin_id, 'path': path,
                            'sha256': sha256_bytes(raw),
                            'gitBlob': git_blob_id(raw)})
            seen.add(path)
        for family_id in FAMILY_ORDER:
            pack = self.pack(family_id)
            roles = (('input', pack.get('input', {}).get('path')),
                     ('output', pack.get('output', {}).get('path')),
                     ('replay_test', pack.get('replay_test', {}).get('path')))
            for role, path in roles:
                if not isinstance(path, str):
                    raise DerivationError('family artifact path missing: %s/%s'
                                          % (family_id, role))
                if path in seen:
                    continue
                seen.add(path)
                raw = read_bytes(path, self.read)
                entries.append({'id': 'family_%s_%s' % (family_id, role),
                                'path': path,
                                'sha256': sha256_bytes(raw),
                                'gitBlob': git_blob_id(raw)})
        self.pins = entries

    def _binding_row(self, query, method, path):
        rows = [row for row in self.transport.get('bindings') or []
                if isinstance(row, dict) and row.get('query') == query
                and row.get('method') == method and row.get('path') == path]
        if len(rows) != 1:
            raise DerivationError('transport binding row is not unique: ' + query)
        row = rows[0]
        for key in ('request_schema_ref', 'response_ref'):
            ref = row.get(key)
            if not isinstance(ref, str):
                raise DerivationError('transport row has no %s: %s' % (key, query))
            try:
                self.resolve_ref(ref)
            except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
                raise DerivationError('transport row %s does not resolve: %s (%s)'
                                      % (key, query, error))
        return row

    def _derive_routes(self):
        routes = []
        for name in READ_ORDER:
            row = self._binding_row(name, 'POST', READ_PATH)
            position = self.transport['bindings'].index(row)
            routes.append({
                'route_id': name,
                'binding_ref': '%s#/bindings/%d' % (TRANSPORT_PATH, position),
                'profile_revision': READ_PROFILE,
                'method': 'POST',
                'path': READ_PATH,
                'grants': row.get('grants'),
                'semantic_status': READ_SEMANTIC,
                'capital_substitute': False,
                'retry_granted': None,
                'response_variants': [],
                'note': READ_NOTE,
            })
        row = self._binding_row(RECOVERY_QUERY, 'POST', RECOVERY_PATH)
        position = self.transport['bindings'].index(row)
        statuses = [item.get('status') for item in row.get('response_envelope') or []
                    if isinstance(item, dict)]
        if statuses != RECOVERY_VARIANTS:
            raise DerivationError('recovery response variants drift')
        if any(item.get('retry_granted') is not False
               for item in row.get('response_envelope') or []):
            raise DerivationError('recovery route grants retry')
        routes.append({
            'route_id': RECOVERY_QUERY,
            'binding_ref': '%s#/bindings/%d' % (TRANSPORT_PATH, position),
            'profile_revision': RECOVERY_PROFILE,
            'method': 'POST',
            'path': RECOVERY_PATH,
            'grants': row.get('grants'),
            'semantic_status': None,
            'capital_substitute': False,
            'retry_granted': False,
            'response_variants': list(RECOVERY_VARIANTS),
            'note': RECOVERY_NOTE,
        })
        self.routes = routes

    def _derive_counts(self):
        outcomes = [outcome for family in FAMILY_ORDER
                    for outcome in self.derived[family]]
        refusals = [outcome for outcome in outcomes
                    if outcome['outcome_kind'] == REFUSAL]
        gaps = [outcome for outcome in outcomes
                if outcome['outcome_kind'] == RECONCILE_GAP]
        not_bound = [outcome for outcome in outcomes
                     if outcome['recovery']['status'] == NOT_BOUND]
        bound = [outcome for outcome in outcomes
                 if outcome['recovery']['status'] == BOUND]
        self.counts = {
            'family_count': len(FAMILY_ORDER),
            'outcome_count': len(outcomes),
            'refusal_outcome_count': len(refusals),
            'reconcile_gap_count': len(gaps),
            'distinct_refusal_code_count': len(self.refusal_codes),
            'not_bound_count': len(not_bound),
            'bound_count': len(bound),
            'pin_count': len(self.pins),
        }


def derive_expected(live):
    """Return the exact derived identities the record must reproduce."""
    identities = {}
    for family_id in FAMILY_ORDER:
        for outcome in live.derived[family_id]:
            identity = (
                family_id,
                outcome['outcome_id'],
                outcome['scenario_id'],
                outcome['case_id'],
                outcome['step_id'],
                outcome['section'],
                outcome['outcome_kind'],
                outcome['error_type'],
                outcome['error_code'],
                outcome['result_ref'],
                outcome['companion_entry_ref'],
                outcome['predicate'],
                outcome['predicate_ref']['path'],
                outcome['predicate_ref']['symbol'],
                outcome['recovery']['status'],
            )
            identities[outcome['outcome_id']] = identity
    return identities


def validate(record, live=None):
    """Return every recorded-identity problem; empty means the record passes."""
    if live is None:
        try:
            live = Live()
        except (OSError, UnicodeError, json.JSONDecodeError, DerivationError) as error:
            return ['cannot derive live inputs: %s' % error]
    problems = []
    if not isinstance(record, dict):
        return ['record is not an object']
    extras(problems, 'record', record, TOP_KEYS)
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
    check_refusal_codes(record, live, problems)
    check_predicate_definitions(record, problems)
    check_first_result_rule(record, problems)
    check_routes(record, live, problems)
    check_missing_read_rule(record, problems)
    check_counts(record, live, problems)
    check_non_claims(record, problems)
    scan_claims(record, 'record', problems)
    return problems


def check_basis(record, problems):
    basis = record.get('basis')
    if not isinstance(basis, dict):
        problems.append('basis block is missing')
        return
    extras(problems, 'basis', basis, BASIS_KEYS)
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
    extras(problems, 'qualification', qualification, QUALIFICATION_KEYS)
    if qualification != QUALIFICATION:
        problems.append('qualification drift')


def check_pins(record, live, problems):
    pins = record.get('pins')
    if not isinstance(pins, list):
        problems.append('pins are missing')
        return
    expected = [(pin['id'], pin['path']) for pin in live.pins]
    recorded_ids = []
    by_id = {}
    by_path = {}
    for entry in pins:
        if not isinstance(entry, dict):
            problems.append('pin entry is not an object')
            continue
        extras(problems, 'pin', entry, PIN_KEYS)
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
        recorded_ids.append(pin_id)
    if [(pin_id, by_id[pin_id].get('path')) for pin_id in recorded_ids] != expected:
        problems.append('pin membership/order drift: recorded=%r derived=%r'
                        % (recorded_ids, [pin_id for pin_id, _ in expected]))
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
            problems.append('pin sha256 drift: %s (%s)' % (pin['id'], pin['path']))
        if git_blob_id(raw) != pin['gitBlob']:
            problems.append('pin gitBlob drift: %s (%s)' % (pin['id'], pin['path']))
        if entry.get('sha256') != pin['sha256']:
            problems.append('pin sha256 drift: %s (%s)' % (pin['id'], pin['path']))
        if entry.get('gitBlob') != pin['gitBlob']:
            problems.append('pin gitBlob drift: %s (%s)' % (pin['id'], pin['path']))


def check_families(record, live, problems):
    families = record.get('families')
    if not isinstance(families, list):
        problems.append('families are missing')
        return
    recorded = [family.get('family_id') if isinstance(family, dict) else None
                for family in families]
    if recorded != FAMILY_ORDER:
        problems.append('family membership/order drift: recorded=%r derived=%r'
                        % (recorded, FAMILY_ORDER))
    expected = derive_expected(live)
    observed = {}
    seen_companion = {}
    seen_result = {}
    total = 0
    for family in families:
        if not isinstance(family, dict):
            problems.append('family is not an object')
            continue
        family_id = family.get('family_id')
        extras(problems, 'family %s' % family_id, family, FAMILY_KEYS)
        if family_id not in SPEC_BY_FAMILY:
            problems.append('unknown family: ' + str(family_id))
            continue
        pack = live.pack(family_id)
        spec = SPEC_BY_FAMILY[family_id]
        if family.get('shape') != pack.get('shape'):
            problems.append('family shape drift: ' + family_id)
        expected_pack_ref = live.pack_ref(family_id)
        if family.get('pack_ref') != expected_pack_ref:
            problems.append('pack reference drift: %s (%s)'
                            % (family_id, family.get('pack_ref')))
        else:
            try:
                _, _, resolved = live.resolve_ref(family['pack_ref'])
            except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
                problems.append('pack reference does not resolve: %s (%s)'
                                % (family_id, error))
            else:
                if not isinstance(resolved, dict) or resolved.get('id') != family_id:
                    problems.append('pack reference does not name the family: '
                                    + family_id)
        if family.get('replay_test') != pack.get('replay_test'):
            problems.append('replay test drift: ' + family_id)
        if family.get('derivation_rule') != spec[1]:
            problems.append('derivation rule drift: ' + family_id)
        outcomes = family.get('outcomes')
        if not isinstance(outcomes, list) or not outcomes:
            problems.append('family outcomes missing: ' + family_id)
            continue
        for position, outcome in enumerate(outcomes):
            total += 1
            check_outcome(family_id, position, outcome, live, expected,
                          observed, seen_companion, seen_result, problems)

    if total != live.counts['outcome_count']:
        problems.append('outcome total drift: recorded=%d derived=%d'
                        % (total, live.counts['outcome_count']))
    for outcome_id in sorted(set(expected) - set(observed)):
        problems.append('outcome missing from index: ' + outcome_id)
    for key, identity in observed.items():
        if key not in expected:
            problems.append('unexpected outcome: ' + key)
            continue
        if identity != expected[key]:
            problems.append('outcome metadata drift: ' + key)


def check_outcome(family_id, position, outcome, live, expected, observed,
                  seen_companion, seen_result, problems):
    label = '%s[%d]' % (family_id, position)
    if not isinstance(outcome, dict):
        problems.append('outcome is not an object: ' + label)
        return
    extras(problems, 'outcome %s' % label, outcome, OUTCOME_KEYS)
    outcome_id = outcome.get('outcome_id')
    if not isinstance(outcome_id, str) or not outcome_id:
        problems.append('outcome_id missing: ' + label)
        return
    if outcome_id in observed:
        problems.append('duplicate outcome id: ' + outcome_id)
        return
    for forbidden in sorted(FORBIDDEN_OUTCOME_KEYS & set(outcome)):
        problems.append('outcome has forbidden key %s: %s' % (forbidden, outcome_id))

    kind = outcome.get('outcome_kind')
    if kind not in (REFUSAL, RECONCILE_GAP):
        problems.append('outcome kind malformed: ' + outcome_id)
    predicate = outcome.get('predicate')
    if predicate not in PREDICATE_DEFINITIONS:
        problems.append('predicate malformed: ' + outcome_id)
    spec = SPEC_BY_FAMILY.get(family_id)
    if spec is not None and predicate != spec[2]:
        problems.append('predicate drift: %s (recorded=%r derived=%r)'
                        % (outcome_id, predicate, spec[2]))
    predicate_ref = outcome.get('predicate_ref')
    if not isinstance(predicate_ref, dict):
        problems.append('predicate_ref malformed: ' + outcome_id)
    else:
        extras(problems, 'predicate_ref %s' % outcome_id, predicate_ref,
               PREDICATE_REF_KEYS)
        pack = live.pack(family_id)
        if predicate_ref != pack.get('replay_test'):
            problems.append('predicate_ref drift: ' + outcome_id)

    for field in ('scenario_id', 'case_id', 'step_id', 'section'):
        value = outcome.get(field)
        if value is not None and not isinstance(value, str):
            problems.append('outcome field malformed: %s.%s' % (outcome_id, field))
    if kind == REFUSAL:
        if not isinstance(outcome.get('error_type'), str) \
                or not isinstance(outcome.get('error_code'), str):
            problems.append('refusal error code missing: ' + outcome_id)
    elif kind == RECONCILE_GAP:
        if outcome.get('error_type') is not None \
                or outcome.get('error_code') is not None:
            problems.append('reconcile gap carries an error code: ' + outcome_id)

    result_ref = outcome.get('result_ref')
    companion_ref = outcome.get('companion_entry_ref')
    try:
        companion_path, companion_pointer = split_ref(companion_ref)
    except ValueError:
        problems.append('companion_entry_ref malformed: ' + outcome_id)
        return
    if companion_path != INDEX_PATH:
        problems.append('companion_entry_ref path drift: ' + outcome_id)
        return
    if companion_ref in seen_companion:
        problems.append('duplicate companion pointer: %s (also %s)'
                        % (companion_ref, seen_companion[companion_ref]))
    else:
        seen_companion[companion_ref] = outcome_id
    if isinstance(result_ref, str):
        if result_ref in seen_result:
            problems.append('duplicate result pointer: %s (also %s)'
                            % (result_ref, seen_result[result_ref]))
        else:
            seen_result[result_ref] = outcome_id

    try:
        check_result_ref(outcome, kind, live, problems)
        check_companion_ref(family_id, outcome, live, companion_pointer,
                            problems)
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
        problems.append('outcome reference unreadable: %s (%s)'
                        % (outcome_id, error))
        return

    check_recovery(family_id, outcome, live, problems)

    identity = (
        family_id,
        outcome_id,
        outcome.get('scenario_id'),
        outcome.get('case_id'),
        outcome.get('step_id'),
        outcome.get('section'),
        outcome.get('outcome_kind'),
        outcome.get('error_type'),
        outcome.get('error_code'),
        result_ref,
        companion_ref,
        outcome.get('predicate'),
        predicate_ref.get('path') if isinstance(predicate_ref, dict) else None,
        predicate_ref.get('symbol') if isinstance(predicate_ref, dict) else None,
        outcome.get('recovery', {}).get('status')
        if isinstance(outcome.get('recovery'), dict) else None,
    )
    observed[outcome_id] = identity
    if identity not in expected.values():
        problems.append('outcome metadata drift: ' + outcome_id)


def check_result_ref(outcome, kind, live, problems):
    outcome_id = outcome['outcome_id']
    ref = outcome.get('result_ref')
    if not isinstance(ref, str):
        problems.append('result_ref missing: ' + outcome_id)
        return
    try:
        _, _, value = live.resolve_ref(ref)
    except ValueError as error:
        problems.append('result_ref does not resolve: %s (%s)'
                        % (outcome_id, error))
        return
    if kind == REFUSAL:
        if isinstance(value, dict) and set(value) == {'type', 'code'}:
            error = value
        elif isinstance(value, dict) and isinstance(value.get('error'), dict) \
                and set(value['error']) == {'type', 'code'}:
            error = value['error']
        else:
            problems.append('refusal does not resolve to an error envelope: '
                            + outcome_id)
            return
        if error.get('type') != outcome.get('error_type') \
                or error.get('code') != outcome.get('error_code'):
            problems.append('refusal error code drift: ' + outcome_id)
    elif kind == RECONCILE_GAP:
        hits = find_within_tolerance_false(value)
        if not hits:
            problems.append('reconcile gap does not resolve to '
                            'within_tolerance false: ' + outcome_id)
            return
        if any(not is_number(target.get('variance')) or target.get('variance') == 0
               for _, target in hits):
            problems.append('reconcile gap has no non-zero variance: '
                            + outcome_id)


def check_companion_ref(family_id, outcome, live, pointer, problems):
    outcome_id = outcome['outcome_id']
    match = COMPANION_POINTER.match(pointer)
    if match is None:
        problems.append('companion_entry_ref is not a pack entry/observation: '
                        + outcome_id)
        return
    pack_position = int(match.group('pack'))
    kind = match.group('kind')
    index = int(match.group('index'))
    if pack_position != live.pack_index[family_id]:
        problems.append('crossed companion pointer: ' + outcome_id)
        return
    pack = live.pack(family_id)
    rows = pack.get(kind) or []
    if index >= len(rows):
        problems.append('companion pointer is out of range: ' + outcome_id)
        return
    source = rows[index]
    expected_ref = source.get('result_ref') if kind == 'entries' else source.get('ref')
    result_ref = outcome.get('result_ref')
    if expected_ref != result_ref and not (
            isinstance(expected_ref, str) and isinstance(result_ref, str)
            and result_ref.startswith(expected_ref + '/')):
        problems.append('result_ref does not match companion reference: '
                        + outcome_id)
        return
    for field in ('scenario_id', 'case_id', 'step_id', 'section'):
        if source.get(field) != outcome.get(field):
            problems.append('outcome metadata drift: %s.%s' % (outcome_id, field))


def check_recovery(family_id, outcome, live, problems):
    outcome_id = outcome['outcome_id']
    recovery = outcome.get('recovery')
    if not isinstance(recovery, dict):
        problems.append('recovery block missing: ' + outcome_id)
        return
    status = recovery.get('status')
    if status == NOT_BOUND:
        extras(problems, 'recovery %s' % outcome_id, recovery, NOT_BOUND_KEYS)
        for forbidden in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(recovery)):
            problems.append('NOT_BOUND recovery has forbidden key %s: %s'
                            % (forbidden, outcome_id))
        if recovery.get('repair') != REPAIR_NONE:
            problems.append('missing repair=NONE: ' + outcome_id)
        owner, blocker, blocker_ref = live.owner_row(
            family_id, outcome.get('case_id'))
        if recovery.get('owner') != owner:
            problems.append('NOT_BOUND owner mismatch: %s (recorded=%r derived=%r)'
                            % (outcome_id, recovery.get('owner'), owner))
        if recovery.get('blocker') != blocker:
            problems.append('NOT_BOUND blocker mismatch: %s (recorded=%r derived=%r)'
                            % (outcome_id, recovery.get('blocker'), blocker))
        if recovery.get('blocker_ref') != blocker_ref:
            problems.append('NOT_BOUND blocker_ref mismatch: ' + outcome_id)
        else:
            try:
                _, _, row = live.resolve_ref(blocker_ref)
            except (ValueError, OSError, UnicodeError, json.JSONDecodeError):
                problems.append('blocker_ref does not resolve: ' + outcome_id)
            else:
                if not isinstance(row, dict) or row.get('owner') != owner \
                        or row.get('value') != blocker:
                    problems.append('blocker_ref disagrees with recovery: '
                                    + outcome_id)
        expected_reason = REASON_BY_KIND.get(outcome.get('outcome_kind'))
        if expected_reason is None or recovery.get('reason') != expected_reason:
            problems.append('recovery reason drift: ' + outcome_id)
    elif status == BOUND:
        extras(problems, 'recovery %s' % outcome_id, recovery, BOUND_KEYS)
        check_bound_recovery(family_id, outcome, live, recovery, problems)
    else:
        problems.append('recovery status malformed: ' + outcome_id)


def check_bound_recovery(family_id, outcome, live, recovery, problems):
    outcome_id = outcome['outcome_id']
    binding_ref = recovery.get('binding_ref')
    route = None
    for candidate in live.routes:
        if candidate['binding_ref'] == binding_ref:
            route = candidate
            break
    if route is None:
        problems.append('BOUND recovery binding is not a published route: '
                        + outcome_id)
        return
    if recovery.get('profile_revision') != route['profile_revision']:
        problems.append('BOUND recovery profile drift: ' + outcome_id)
    if recovery.get('grants') != route['grants']:
        problems.append('BOUND recovery grant drift: ' + outcome_id)
    if recovery.get('retry_granted') != route['retry_granted']:
        problems.append('BOUND recovery retry drift: ' + outcome_id)
    binding_key = recovery.get('binding_key')
    if not isinstance(binding_key, dict):
        problems.append('BOUND binding_key missing: ' + outcome_id)
    else:
        extras(problems, 'binding_key %s' % outcome_id, binding_key,
               BINDING_KEY_KEYS)
        if binding_key.get('method') != route['method'] \
                or binding_key.get('path') != route['path'] \
                or binding_key.get('query') != route['route_id']:
            problems.append('BOUND binding_key drift: ' + outcome_id)
        try:
            row = live._binding_row(route['route_id'], route['method'],
                                    route['path'])
        except DerivationError:
            row = None
        if row is None:
            problems.append('BOUND binding row missing: ' + outcome_id)
        elif binding_key.get('manifest_sha256') != row.get('manifest_sha256'):
            problems.append('BOUND binding manifest drift: ' + outcome_id)
    bound_fact_ref = recovery.get('bound_fact_ref')
    if not isinstance(bound_fact_ref, str):
        problems.append('BOUND bound_fact_ref missing: ' + outcome_id)
        return
    try:
        path, _, cell = live.resolve_ref(bound_fact_ref)
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError):
        problems.append('BOUND bound_fact_ref does not resolve: ' + outcome_id)
        return
    if path != MATRIX_PATH:
        problems.append('BOUND bound_fact_ref path drift: ' + outcome_id)
    elif not isinstance(cell, dict) or cell.get('read_status') != BOUND \
            or cell.get('family_id') != family_id:
        problems.append('BOUND bound_fact_ref is not a BOUND matrix cell: '
                        + outcome_id)


def check_refusal_codes(record, live, problems):
    recorded = record.get('refusal_code_set')
    if not isinstance(recorded, list) or not all(isinstance(code, str)
                                                 for code in recorded):
        problems.append('refusal_code_set is not a list of strings')
        return
    if recorded != sorted(set(recorded)):
        problems.append('refusal_code_set is not sorted and distinct')
    if recorded != live.refusal_codes:
        problems.append('refusal code set drift: recorded=%r derived=%r'
                        % (recorded, live.refusal_codes))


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
    extras(problems, 'first_result_rule', rule, FIRST_RESULT_KEYS)
    markers = rule.get('replay_markers')
    if not isinstance(markers, dict):
        problems.append('first_result_rule replay_markers missing')
    else:
        extras(problems, 'first_result_rule.replay_markers', markers,
               REPLAY_MARKER_KEYS)
    if rule.get('rule') != FIRST_RESULT_RULE_TEXT:
        problems.append('first_result_rule drift')
    if rule.get('applies_to') != NON_REFUSAL_ERROR_FAMILIES:
        problems.append('first_result_rule family drift')
    if markers != {'duplicate': True, 'applied': None}:
        problems.append('first_result_rule marker drift')
    if rule.get('success_rows_enumerated') is not False:
        problems.append('first_result_rule enumerates success rows')


def check_routes(record, live, problems):
    routes = record.get('recovery_route_universe')
    if not isinstance(routes, list):
        problems.append('recovery_route_universe is missing')
        return
    if [route.get('route_id') if isinstance(route, dict) else None
            for route in routes] != [route['route_id'] for route in live.routes]:
        problems.append('recovery route membership/order drift')
    recorded = {}
    for route in routes:
        if not isinstance(route, dict):
            continue
        route_id = route.get('route_id')
        if isinstance(route_id, str):
            recorded[route_id] = route
        else:
            problems.append('recovery route id malformed')
    expected_ids = {route['route_id'] for route in live.routes}
    for route_id in sorted(str(key) for key in recorded):
        if route_id not in expected_ids:
            problems.append('invented published route: ' + route_id)
    for expected in live.routes:
        route = recorded.get(expected['route_id'])
        if route is None:
            problems.append('missing recovery route: ' + expected['route_id'])
            continue
        extras(problems, 'route %s' % expected['route_id'], route, ROUTE_KEYS)
        for key, value in expected.items():
            if route.get(key) != value:
                problems.append('recovery route drift: %s.%s'
                                % (expected['route_id'], key))
        try:
            path, _, row = live.resolve_ref(route.get('binding_ref'))
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError):
            problems.append('recovery route binding_ref does not resolve: '
                            + expected['route_id'])
            continue
        if path != TRANSPORT_PATH or not isinstance(row, dict):
            problems.append('recovery route binding_ref is not a transport row: '
                            + expected['route_id'])
            continue
        if row.get('query') != route.get('route_id'):
            problems.append('invented published route: %s (row query=%r)'
                            % (route.get('route_id'), row.get('query')))
        if row.get('method') != route.get('method') \
                or row.get('path') != route.get('path') \
                or row.get('grants') != route.get('grants'):
            problems.append('recovery route row drift: ' + expected['route_id'])
        if route.get('route_id') == RECOVERY_QUERY:
            statuses = [item.get('status') for item in row.get('response_envelope') or []]
            if statuses != RECOVERY_VARIANTS:
                problems.append('recovery response variant drift')
            if any(item.get('retry_granted') is not False
                   for item in row.get('response_envelope') or []):
                problems.append('recovery route grants retry')
            if route.get('capital_substitute') is not False:
                problems.append('recovery route claims a Capital substitute')
        else:
            if route.get('semantic_status') != READ_SEMANTIC:
                problems.append('read route semantic status drift: '
                                + expected['route_id'])
            if route.get('grants') != READ_GRANTS:
                problems.append('read route grant drift: ' + expected['route_id'])
            if route.get('capital_substitute') is not False:
                problems.append('read route claims a Capital substitute: '
                                + expected['route_id'])


def check_missing_read_rule(record, problems):
    rule = record.get('missing_read_rule')
    if not isinstance(rule, dict):
        problems.append('missing_read_rule is missing')
        return
    extras(problems, 'missing_read_rule', rule, MISSING_READ_RULE_KEYS)
    if rule.get('rule') != MISSING_READ_RULE_TEXT:
        problems.append('missing_read_rule text drift')
    if rule.get('applies_to') != ['families[].outcomes[]']:
        problems.append('missing_read_rule applies_to drift')
    if rule.get('forbidden_keys') != sorted(FORBIDDEN_NOT_BOUND_KEYS):
        problems.append('missing_read_rule forbidden_keys drift')


def check_counts(record, live, problems):
    counts = record.get('counts')
    if not isinstance(counts, dict):
        problems.append('counts are missing')
        return
    extras(problems, 'counts', counts, COUNT_KEYS)
    for key in sorted(COUNT_KEYS):
        if counts.get(key) != live.counts[key]:
            problems.append('counts drift: %s recorded=%r derived=%r'
                            % (key, counts.get(key), live.counts[key]))


def check_non_claims(record, problems):
    non_claims = record.get('non_claims') or record.get('nonClaims')
    if not isinstance(non_claims, list) or not all(
            isinstance(claim, str) and claim for claim in non_claims):
        problems.append('non_claims is not a list of strings')
        return
    for claim in REQUIRED_NON_CLAIMS:
        if claim not in non_claims:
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


def first_outcome(record, kind=None):
    for family in record['families']:
        for outcome in family['outcomes']:
            if kind is None or outcome['outcome_kind'] == kind:
                return family, outcome
    raise KeyError('no outcome')


def all_outcomes(record):
    for family in record['families']:
        for outcome in family['outcomes']:
            yield family, outcome


def self_test():
    try:
        live = Live()
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError, DerivationError) as error:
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

    def duplicated_companion_pointer(mutated):
        family, outcome = first_outcome(mutated)
        second = family['outcomes'][1]
        second['companion_entry_ref'] = outcome['companion_entry_ref']
        second['result_ref'] = outcome['result_ref']

    def crossed_companion_pointer(mutated):
        families = mutated['families']
        families[0]['outcomes'][0]['companion_entry_ref'] = \
            families[1]['outcomes'][0]['companion_entry_ref']

    def crossed_result_ref(mutated):
        family, outcome = first_outcome(mutated, REFUSAL)
        other = next(candidate for candidate in family['outcomes']
                     if candidate is not outcome
                     and candidate['result_ref'] != outcome['result_ref'])
        outcome['result_ref'] = other['result_ref']

    def refusal_to_success(mutated):
        family_id = 'capital_operation_replay'
        pack = live.pack(family_id)
        success = None
        for position, entry in enumerate(pack['entries']):
            _, _, value = live.resolve_ref(entry['result_ref'])
            if not (isinstance(value, dict) and 'error' in value):
                success = (position, entry['result_ref'])
                break
        if success is None:
            raise AssertionError('no success entry to cross')
        position, ref = success
        family = next(row for row in mutated['families']
                      if row['family_id'] == family_id)
        source = pack['entries'][position]
        outcome = family['outcomes'][0]
        outcome['result_ref'] = ref
        outcome['companion_entry_ref'] = '%s/entries/%d' % (
            live.pack_ref(family_id), position)
        outcome['scenario_id'] = source.get('scenario_id')
        outcome['step_id'] = source.get('step_id')
        outcome['section'] = source.get('section')
        outcome['error_type'] = 'CreditError'
        outcome['error_code'] = 'SELFTEST_SUCCESS'

    def refusal_to_write_command(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['command'] = 'draw'

    def not_bound_with_binding(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['binding_ref'] = live.routes[0]['binding_ref']

    def not_bound_with_fallback(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['fallback'] = RECOVERY_QUERY

    def invented_route(mutated):
        mutated['recovery_route_universe'][0]['binding_ref'] = \
            TRANSPORT_PATH + '#/bindings/999'

    def invented_read(mutated):
        mutated['recovery_route_universe'][0]['route_id'] = 'get_selftest'

    def bound_invented_read(mutated):
        _, outcome = first_outcome(mutated)
        route = live.routes[0]
        outcome['recovery'] = {
            'status': BOUND,
            'binding_ref': route['binding_ref'],
            'binding_key': {
                'manifest_sha256': '0' * 64,
                'method': route['method'],
                'path': route['path'],
                'query': 'get_selftest',
            },
            'profile_revision': route['profile_revision'],
            'grants': route['grants'],
            'retry_granted': route['retry_granted'],
            'bound_fact_ref': MATRIX_PATH + '#/facts/0/cells/0',
        }

    def bound_disposition_drift(mutated):
        family = next(row for row in mutated['families']
                      if row['family_id'] == 'capital_refusal')
        outcome = next(row for row in family['outcomes']
                       if row['result_ref'].endswith('#/cases/8/expected_error'))
        cell_ref = None
        for fact_position, fact in enumerate(live.matrix['facts']):
            for cell_position, cell in enumerate(fact.get('cells') or []):
                if cell.get('read_status') == BOUND \
                        and cell.get('family_id') == 'capital_refusal' \
                        and cell.get('pointer') == outcome['result_ref']:
                    cell_ref = '%s#/facts/%d/cells/%d' % (
                        MATRIX_PATH, fact_position, cell_position)
                    break
            if cell_ref is not None:
                break
        if cell_ref is None:
            raise AssertionError('no BOUND matrix cell to cite')
        route = live.routes[0]
        row = live._binding_row(route['route_id'], route['method'], route['path'])
        outcome['recovery'] = {
            'status': BOUND,
            'binding_ref': route['binding_ref'],
            'binding_key': {
                'manifest_sha256': row['manifest_sha256'],
                'method': route['method'],
                'path': route['path'],
                'query': route['route_id'],
            },
            'profile_revision': route['profile_revision'],
            'grants': route['grants'],
            'retry_granted': route['retry_granted'],
            'bound_fact_ref': cell_ref,
        }

    def stale_pin(mutated):
        mutated['pins'][0]['sha256'] = '0' * 64

    def code_set_drift(mutated):
        mutated['refusal_code_set'] = mutated['refusal_code_set'][1:]

    def predicate_drift(mutated):
        family, outcome = first_outcome(mutated)
        outcome['predicate'] = OBSERVATION_ONLY if family['family_id'] != \
            'capital_reconcile_freshness' else NO_MUTATION

    def owner_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['owner'] = 'selftest owner'

    def blocker_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['blocker'] = 'selftest blocker'

    def counts_drift(mutated):
        mutated['counts']['outcome_count'] += 1

    def injected_semantic_claim(mutated):
        mutated['semanticConformance'] = True

    def first_result_drift(mutated):
        mutated['first_result_rule']['replay_markers']['duplicate'] = False

    def pack_reference_drift(mutated):
        mutated['families'][0]['pack_ref'] = '%s#/packs/0' % INDEX_PATH

    def dropped_family(mutated):
        mutated['families'].pop()

    def recovery_status_drift(mutated):
        _, outcome = first_outcome(mutated)
        outcome['recovery']['status'] = 'AVAILABLE'

    def outcome_kind_drift(mutated):
        _, outcome = first_outcome(mutated, RECONCILE_GAP)
        outcome['outcome_kind'] = REFUSAL
        outcome['error_type'] = 'CreditError'
        outcome['error_code'] = 'SELFTEST'

    controls = (
        ('missing outcome', dropped_outcome, 'outcome missing from index:'),
        ('duplicate outcome id', duplicated_outcome, 'duplicate outcome id:'),
        ('duplicate companion pointer', duplicated_companion_pointer,
         'duplicate companion pointer:'),
        ('crossed companion pointer', crossed_companion_pointer,
         'crossed companion pointer:'),
        ('crossed result_ref', crossed_result_ref,
         'result_ref does not match companion reference:'),
        ('refusal mapped to success', refusal_to_success,
         'refusal does not resolve to an error envelope:'),
        ('refusal mapped to write command', refusal_to_write_command,
         'NOT_BOUND recovery has forbidden key command:'),
        ('NOT_BOUND with binding', not_bound_with_binding,
         'NOT_BOUND recovery has forbidden key binding_ref:'),
        ('NOT_BOUND with fallback', not_bound_with_fallback,
         'NOT_BOUND recovery has forbidden key fallback:'),
        ('invented route', invented_route,
         'recovery route binding_ref does not resolve:'),
        ('invented read', invented_read, 'invented published route:'),
        ('BOUND invented read', bound_invented_read,
         'BOUND binding_key drift:'),
        ('BOUND disposition drift', bound_disposition_drift,
         'outcome metadata drift: capital_refusal/V09_claim_mismatch'),
        ('stale pin digest', stale_pin, 'pin sha256 drift:'),
        ('refusal code set drift', code_set_drift, 'refusal code set drift'),
        ('predicate drift', predicate_drift, 'predicate drift:'),
        ('owner drift', owner_drift, 'NOT_BOUND owner mismatch:'),
        ('blocker drift', blocker_drift, 'NOT_BOUND blocker mismatch:'),
        ('counts drift', counts_drift, 'counts drift:'),
        ('injected semantic claim', injected_semantic_claim,
         'forbidden semantic claim key:'),
        ('first-result rule drift', first_result_drift,
         'first_result_rule marker drift'),
        ('pack reference drift', pack_reference_drift,
         'pack reference drift:'),
        ('missing family', dropped_family,
         'family membership/order drift:'),
        ('recovery status drift', recovery_status_drift,
         'recovery status malformed:'),
        ('outcome kind drift', outcome_kind_drift,
         'refusal does not resolve to an error envelope:'),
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

    # Re-validate the untouched originals, including a fresh read of every pin.
    try:
        fresh_live = Live()
        fresh_record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError, DerivationError) as error:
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
        print('usage: check_capital_adverse_outcome_index.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        live = Live()
    except (OSError, UnicodeError, json.JSONDecodeError, DerivationError) as error:
        print('capital adverse outcome index check failed:', file=sys.stderr)
        print('- cannot derive live inputs: %s' % error, file=sys.stderr)
        return 1
    try:
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('capital adverse outcome index check failed:', file=sys.stderr)
        print('- cannot read record: %s' % error, file=sys.stderr)
        return 1
    problems = validate(record, live)
    if problems:
        print('capital adverse outcome index check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    counts = live.counts
    print('capital adverse outcome index ok: families=%d outcomes=%d '
          'refusals=%d gaps=%d codes=%d not_bound=%d bound=%d pins=%d'
          % (counts['family_count'], counts['outcome_count'],
             counts['refusal_outcome_count'], counts['reconcile_gap_count'],
             counts['distinct_refusal_code_count'], counts['not_bound_count'],
             counts['bound_count'], counts['pin_count']))
    print('non-normative navigation only; every outcome is NOT_BOUND and the '
          'get_operation_recovery route is not a Capital substitute')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
