#!/usr/bin/env python3
"""Check the non-normative Capital read-gap decision-evidence pack.

The record at ``docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json``
prepares, without deciding, the evidence the three blocked Capital published
reads need: shared-exposure group membership and sum (owner Astra), payout
effect (owner payment provider) and reconciliation status (owner payment
provider and Astra). For each matrix fact it inventories the merged companion
families and fixture observations that already carry the underlying data,
names the field names and relations a future published read would have to
expose, lists one-reply owner questions, and records a per-axis impact
inventory with the candidate and the value left unset.

This checker is standard library only and imports no repository module. It
does not trust the record: it re-derives the three gaps from the pinned
fact-binding matrix, recomputes every pin's raw-byte sha256 and Git blob id,
requires every citation to resolve by strict RFC 6901 into a pinned or
companion-indexed merged path, and refuses any recorded option, numeric limit,
tolerance, netting rule, waterfall, priority or visibility value, invented
owner or blocker, promoted read status, or binding/route/fallback/command on a
``NOT_BOUND`` gap.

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
RECORD_PATH = 'docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json'
RECORD_MIRROR_PATH = 'docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.md'
MATRIX_PATH = 'docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json'
INDEX_PATH = 'docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json'
ADVERSE_PATH = 'docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json'
OPENAPI_PATH = 'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'
PROFILE_PATH = 'sdk/compat/profiles/read-model-reference-1.profile.json'
MANIFEST_PATH = 'sdk/compat/manifests/manifest.read-model-reference-1.json'
READ_QUERIES_PATH = 'docs/contracts/READ_MODEL_QUERIES.md'

SCHEMA_VERSION = 'kix-capital-read-gap-decision-evidence/1'
RECORD_KIND = 'NON_NORMATIVE_DECISION_EVIDENCE_PACK'
RECORD_DATE = '2026-12-09'
CONSUMER = 'kix-capital'
TASK = 'plan-plan-capital-read-gap-decision-evidence'
EVIDENCE_CLASS = 'B'
DEPENDENCIES = [
    'plan-plan-capital-fact-binding-matrix',
    'plan-capital-adverse-outcome-consumer-index',
]
SOURCE_RECORDS = [MATRIX_PATH, ADVERSE_PATH, INDEX_PATH]

GAP_IDS = [
    'shared_exposure_group_membership_and_sum',
    'payout_effect',
    'reconciliation_status',
]
FACT_INDEX = {
    'shared_exposure_group_membership_and_sum': 5,
    'payout_effect': 6,
    'reconciliation_status': 7,
}
NOT_BOUND = 'NOT_BOUND'
REPAIR_NONE = 'NONE'
OWNERS = frozenset({'Astra', 'User/legal', 'payment provider'})
ANCHOR_KINDS = frozenset({'input_ref', 'result_ref', 'observation', 'supporting_ref'})
REPLY_FORMAT = 'question_id / answer / scope_version / evidence_location_date / responder_role'

READ_ORDER = ['get_settlement', 'get_credit_advance', 'get_credit_claim']
TRANSPORT = 'POST /x-kix-contract-only/local-call'
PROFILE_REVISION = 'read-model-reference-1'
GRANTS = 'none'
SEMANTIC_STATUS = 'HOLD_SEMANTIC'
RESPONSE_REF = OPENAPI_PATH + '#/x-kix-read-response-observed'
PUBLISHED_NOTE = (
    'Only the three merged point reads are in scope. Each request schema is '
    'id-only and none is group-keyed; none returns a group sum, payout-effect '
    'state or reconciliation status. Transport, profile, grants and semantic '
    'status are repeated unchanged.'
)

PIN_IDS = (
    ('capital_fact_binding_matrix', MATRIX_PATH),
    ('capital_companion_evidence_index', INDEX_PATH),
    ('capital_adverse_outcome_index', ADVERSE_PATH),
    ('credit_advance_f04_contract', 'docs/contracts/CREDIT_ADVANCE_F04.md'),
    ('settlement_distribution_contract', 'docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md'),
    ('read_model_queries', READ_QUERIES_PATH),
    ('contract_only_openapi', OPENAPI_PATH),
    ('read_model_reference_profile', PROFILE_PATH),
    ('read_model_reference_manifest', MANIFEST_PATH),
    ('shared_exposure_supporting_fixture',
     'reference/credit_advance_f04/fixtures/shared_exposure_v1.json'),
    ('settlement_variance_supporting_fixture',
     'reference/credit_advance_f04/fixtures/settlement_variance_v1.json'),
)

GAP_FIELDS = {
    'shared_exposure_group_membership_and_sum': [
        'group_id',
        'claims[].claim_id',
        'claims[].advance_ids[]',
        'observable.group_outstanding_exposure',
        'observable.group_reserved_open',
        'observable.group_open_face',
        'observable.group_repaid_exposure',
        'observable.group_residual_unreserved',
        'limit',
        'within_limit',
    ],
    'payout_effect': [
        'payout_effect.state',
        'payout_effect.sent',
        'payout_effect.confirmed',
        'payout_effect.confirmedAmount',
        'payout_effect.fundsObserved',
        'payout_effect.fundsAmount',
        'payout_effect.appliedAmount',
        'payout_effect.returned',
        'payout_effect.providerOperationId',
        'payout_effect.paymentId',
        'payout_effect.attemptId',
        'observations.STATUS.source_id',
        'observations.STATUS.status',
        'observations.FUNDS.source_id',
        'observations.FUNDS.movement_id',
        'observations.*.phase (STATUS or FUNDS)',
        'observations.*.effect_id',
    ],
    'reconciliation_status': [
        'variance = sum(settlement obligations[].outstanding) - frozen credit open_face',
        'variance',
        'sign (ZERO, POSITIVE or NEGATIVE)',
        'tolerance',
        'within_tolerance',
        'observable.settlement_outstanding',
        'observable.credit_open_face',
        'restore_checks',
        'handoff.manual_reconciliation_required',
    ],
}
GAP_SOURCE_REFS = {
    'shared_exposure_group_membership_and_sum': [
        'reference/credit_advance_f04/fixtures/shared_exposure_v1.json#/scenarios/0/group_id',
        'reference/credit_advance_f04/fixtures/shared_exposure_v1.json#/scenarios/0/credit_views/0/claim_id',
        'reference/credit_advance_f04/fixtures/shared_exposure_v1.json#/scenarios/0/credit_views/0/advance_id',
        'reference/credit_advance_f04/fixtures/capital_group_sum_boundary_vectors_v1.json#/cases/0/expected_result/ok/claims/0/advance_ids/0',
        'reference/credit_advance_f04/fixtures/capital_group_sum_boundary_vectors_v1.json#/cases/0/expected_result/ok/observable',
        'reference/credit_advance_f04/fixtures/capital_group_sum_boundary_vectors_v1.json#/cases/0/expected_result/ok/limit',
        'reference/credit_advance_f04/fixtures/capital_group_sum_boundary_vectors_v1.json#/cases/0/expected_result/ok/within_limit',
    ],
    'payout_effect': [
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/inputs/payout/effect_id',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/inputs/observations/STATUS/source_id',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/inputs/observations/STATUS/status',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/inputs/observations/FUNDS/source_id',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/inputs/observations/FUNDS/movement_id',
        'reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json#/inputs/observations/organizer_status/phase',
        'reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json#/inputs/observations/organizer_funds/phase',
        'reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json#/inputs/observations/organizer_funds/effect_id',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/state',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/sent',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/confirmed',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/confirmedAmount',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/fundsObserved',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/fundsAmount',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/appliedAmount',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/returned',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/providerOperationId',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/paymentId',
        'reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json#/cases/0/expected_result/ok/checkpoints/6/effect/attemptId',
    ],
    'reconciliation_status': [
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/settlement_view/obligations/0/outstanding',
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/credit_view/open_face',
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/expected/variance',
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/expected/sign',
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/expected/within_tolerance',
        'reference/credit_advance_f04/fixtures/settlement_variance_v1.json#/scenarios/0/tolerance',
        'reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/0/expected_result/ok/variance/observable/settlement_outstanding',
        'reference/credit_advance_f04/fixtures/capital_shared_exposure_reconcile_completeness_vectors_v1.json#/cases/0/expected_result/ok/variance/observable/credit_open_face',
        'reference/credit_advance_f04/fixtures/capital_operation_replay_vectors_v1.json#/scenarios/0/restore_checks',
        'reference/credit_advance_f04/fixtures/capital_refund_after_paid_payout_vectors_v1.json#/cases/0/handoff/manual_reconciliation_required',
    ],
}
IMPACT_AXES = (
    ('shared_exposure_group_membership_and_sum', 'membership_source'),
    ('shared_exposure_group_membership_and_sum', 'sum_scope'),
    ('shared_exposure_group_membership_and_sum', 'visibility_and_grant'),
    ('payout_effect', 'provider_evidence_source'),
    ('payout_effect', 'visibility_and_grant'),
    ('reconciliation_status', 'variance_source'),
    ('reconciliation_status', 'tolerance_policy'),
    ('reconciliation_status', 'repair_and_handoff'),
    ('reconciliation_status', 'visibility_and_grant'),
)
REQUIRED_NON_CLAIMS = (
    'This pack is non-normative decision evidence only; no decision, owner answer or policy value is recorded.',
    'No published read, route, command, grant, binding, fallback or contract is added, changed or promoted; all three gaps remain NOT_BOUND with repair=NONE.',
    'No numeric limit, tolerance, netting rule, waterfall, priority or visibility value is selected or implied.',
    'External kix-capital acceptance remains UNVERIFIED; no consumer was invoked.',
    'Product limits remain UNDETERMINED—Astra; legal responsibility UNDETERMINED—User/legal.',
    'Source-informed Class B synthetic evidence is not clean-room verification or A2 non-author review.',
    'Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.',
    'No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.',
    'Local checks do not establish exact-head hosted KTX/KIX CI, independent review or production readiness.',
    'The existing owner and blocker are cited; no owner is invented and no repair is performed.',
)

TOP_KEYS = {
    'record_schema_version', 'record_kind', 'normative', 'record_date',
    'consumer', 'task', 'evidence_class', 'basis', 'qualification', 'pins',
    'gaps', 'optionImpactInventory', 'ownerRegister', 'published_read_scope',
    'nonClaims',
}
BASIS_KEYS = {'observed_origin_main', 'base_commit', 'dependencies',
              'source_records', 'note'}
QUALIFICATION_KEYS = {
    'decisionStatus', 'ownerAnswersReceived', 'externalConsumerAcceptance',
    'observationMapping', 'repair', 'authorizesRead', 'authorizesExposure',
    'mutatesState', 'failClosed', 'evidenceClass',
}
QUALIFICATION = {
    'decisionStatus': 'UNDETERMINED',
    'ownerAnswersReceived': 'NONE',
    'externalConsumerAcceptance': 'UNVERIFIED',
    'observationMapping': 'NOT_BOUND',
    'repair': 'NONE',
    'authorizesRead': False,
    'authorizesExposure': False,
    'mutatesState': False,
    'failClosed': True,
    'evidenceClass': 'B',
}
PIN_KEYS = {'id', 'path', 'sha256', 'gitBlob'}
GAP_KEYS = {
    'id', 'label', 'matrix_fact_ref', 'owner', 'blocker', 'owner_row_refs',
    'read_status', 'repair', 'published_read', 'binding', 'route', 'fallback',
    'command', 'required_read_exposure', 'existing_evidence',
    'supporting_evidence', 'adverse_outcome_refs', 'owner_questions',
}
EXPOSURE_KEYS = {'request_subject', 'fields_or_relations', 'source_observation_refs'}
EVIDENCE_KEYS = {'family_id', 'matrix_cell_ref', 'artifact_ref', 'anchor_kind',
                 'owner', 'repair'}
SUPPORTING_KEYS = {'id', 'pointer', 'artifact_sha256'}
QUESTION_KEYS = {'id', 'owner', 'question', 'reply_format', 'status', 'answer'}
IMPACT_KEYS = {'gap_id', 'axis_id', 'candidate', 'value', 'would_touch',
               'existing_read_scope'}
REGISTER_KEYS = {'owner', 'gap_ids', 'blockers', 'matrix_row_refs'}
PUBLISHED_KEYS = {'transport', 'profile_revision', 'grants', 'semantic_status',
                  'reads', 'note'}
PUBLISHED_READ_KEYS = {'name', 'request_subject', 'request_schema_ref',
                       'response_ref'}

FORBIDDEN_GAP_KEYS = frozenset({
    'read', 'reads', 'binding_ref', 'grants', 'manifest_sha256', 'method',
    'path', 'profile_revision', 'query', 'replacement', 'substitute',
})
FORBIDDEN_VALUE_KEYS = frozenset({
    'option', 'options', 'selected_option', 'chosen_option', 'tolerance',
    'limit', 'netting', 'netting_rule', 'waterfall', 'priority', 'visibility',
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
ALLOWED_BOOLEAN_PATHS = frozenset({
    'record.normative',
    'record.qualification.authorizesRead',
    'record.qualification.authorizesExposure',
    'record.qualification.mutatesState',
    'record.qualification.failClosed',
})

POINTER = re.compile(r'^(?P<path>[^#]+)#(?P<pointer>/[^\s]*)$')
DIGITS = re.compile(r'\d')


class DerivationError(Exception):
    """The pinned live inputs cannot be derived into a consistent pack."""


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
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0'
                        + raw).hexdigest()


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


def pack_references(pack):
    """Map every exact companion reference to its anchor kind."""
    refs = {}
    for entry in pack.get('entries') or []:
        if isinstance(entry.get('input_ref'), str):
            refs[entry['input_ref']] = 'input_ref'
        if isinstance(entry.get('result_ref'), str):
            refs[entry['result_ref']] = 'result_ref'
    for observation in pack.get('observations') or []:
        if isinstance(observation.get('ref'), str):
            refs[observation['ref']] = 'observation'
    return refs


class Live(object):
    """Pinned live inputs plus everything re-derived from them."""

    def __init__(self, read=None):
        self.read = read
        self.matrix = load_json(MATRIX_PATH, read)
        self.index = load_json(INDEX_PATH, read)
        self.adverse = load_json(ADVERSE_PATH, read)
        self.openapi = load_json(OPENAPI_PATH, read)
        self.profile = load_json(PROFILE_PATH, read)
        self.manifest = load_json(MANIFEST_PATH, read)
        self.documents = {}
        self.packs = {}
        self.pack_order = []
        self.supporting = {}
        self.pins = []
        self.allowed_paths = set()
        self.gaps = []
        self.owner_register = []
        self.published = {}
        self._load_packs()
        self._load_supporting()
        self._derive_pins()
        self._derive_allowed_paths()
        self._derive_gaps()
        self._derive_owner_register()
        self._derive_published()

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
        for position, pack in enumerate(packs):
            if not isinstance(pack, dict) or not isinstance(pack.get('id'), str):
                raise DerivationError('companion pack %d has no id' % position)
            if pack['id'] in self.packs:
                raise DerivationError('duplicate companion family: ' + pack['id'])
            self.packs[pack['id']] = pack
            self.pack_order.append(pack['id'])

    def _load_supporting(self):
        supporting = self.index.get('supporting_evidence')
        if not isinstance(supporting, list):
            raise DerivationError('companion supporting evidence is malformed')
        for entry in supporting:
            if not isinstance(entry, dict) or not isinstance(entry.get('id'), str):
                raise DerivationError('companion supporting evidence has no id')
            self.supporting[entry['id']] = entry

    def _derive_pins(self):
        for pin_id, path in PIN_IDS:
            raw = read_bytes(path, self.read)
            self.pins.append({
                'id': pin_id,
                'path': path,
                'sha256': sha256_bytes(raw),
                'gitBlob': git_blob_id(raw),
            })

    def _derive_allowed_paths(self):
        self.allowed_paths = {path for _, path in PIN_IDS}
        for pack in self.packs.values():
            for key in ('input', 'output'):
                block = pack.get(key)
                if isinstance(block, dict) and isinstance(block.get('path'), str):
                    self.allowed_paths.add(block['path'])
        for entry in self.supporting.values():
            artifact = entry.get('artifact')
            if isinstance(artifact, dict) and isinstance(artifact.get('path'), str):
                self.allowed_paths.add(artifact['path'])

    def fact(self, gap_id):
        return self.matrix['facts'][FACT_INDEX[gap_id]]

    def _derive_gaps(self):
        for gap_id in GAP_IDS:
            fact = self.fact(gap_id)
            owners = []
            for cell in fact['cells']:
                if cell['owner'] not in owners:
                    owners.append(cell['owner'])
            rows = [(position, row)
                    for position, row in enumerate(fact['undetermined'])
                    if row['owner'] in owners]
            row_refs = ['%s#/facts/%d/undetermined/%d'
                        % (MATRIX_PATH, FACT_INDEX[gap_id], position)
                        for position, _ in rows]
            blockers = [row['value'] for _, row in rows]
            existing = []
            for position, cell in enumerate(fact['cells']):
                existing.append({
                    'family_id': cell['family_id'],
                    'matrix_cell_ref': '%s#/facts/%d/cells/%d'
                                        % (MATRIX_PATH, FACT_INDEX[gap_id], position),
                    'artifact_ref': cell['pointer'],
                    'anchor_kind': cell['anchor_kind'],
                    'owner': cell['owner'],
                    'repair': cell['repair'],
                })
            adverse_refs = []
            for family_position, family in enumerate(self.adverse['families']):
                for outcome_position, outcome in enumerate(family['outcomes']):
                    recovery = outcome.get('recovery') or {}
                    if recovery.get('blocker_ref') in row_refs:
                        adverse_refs.append('%s#/families/%d/outcomes/%d'
                                            % (ADVERSE_PATH, family_position,
                                               outcome_position))
            self.gaps.append({
                'id': gap_id,
                'label': fact['label'],
                'matrix_fact_ref': '%s#/facts/%d' % (MATRIX_PATH,
                                                     FACT_INDEX[gap_id]),
                'owner': owners,
                'blocker': blockers,
                'owner_row_refs': row_refs,
                'existing_evidence': existing,
                'supporting_evidence': fact.get('supporting_refs', []),
                'adverse_outcome_refs': adverse_refs,
            })

    def gap(self, gap_id):
        for gap in self.gaps:
            if gap['id'] == gap_id:
                return gap
        raise KeyError(gap_id)

    def _derive_owner_register(self):
        register = {}
        order = []
        for gap in self.gaps:
            for owner in gap['owner']:
                if owner not in register:
                    register[owner] = {'owner': owner, 'gap_ids': [],
                                       'blockers': [], 'matrix_row_refs': []}
                    order.append(owner)
                row = register[owner]
                row['gap_ids'].append(gap['id'])
                for ref, value in zip(gap['owner_row_refs'], gap['blocker']):
                    fact_index = int(ref.split('/facts/')[1].split('/')[0])
                    row_index = int(ref.rsplit('/', 1)[1])
                    owner_of_row = self.matrix['facts'][fact_index][
                        'undetermined'][row_index]['owner']
                    if owner_of_row == owner:
                        row['blockers'].append(value)
                        row['matrix_row_refs'].append(ref)
        self.owner_register = [register[owner] for owner in order]

    def _derive_published(self):
        bindings = self.matrix.get('readBindings')
        if not isinstance(bindings, dict):
            raise DerivationError('matrix readBindings are malformed')
        self.published = {
            'transport': bindings.get('transport'),
            'profile_revision': bindings.get('profile_revision'),
            'grants': bindings.get('grants'),
            'semantic_status': bindings.get('semantic_status'),
            'reads': bindings.get('reads'),
            'note': PUBLISHED_NOTE,
        }


def check_top(record, problems):
    if not isinstance(record, dict):
        problems.append('record is not an object')
        return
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
    if record.get('task') != TASK:
        problems.append('record task drift')
    if record.get('evidence_class') != EVIDENCE_CLASS:
        problems.append('evidence class drift')


def check_basis(record, problems):
    basis = record.get('basis')
    if not isinstance(basis, dict):
        problems.append('basis block is missing')
        return
    extras(problems, 'basis', basis, BASIS_KEYS)
    for key in ('observed_origin_main', 'base_commit'):
        if not is_hex(basis.get(key), 40):
            problems.append('basis commit malformed: ' + key)
    if basis.get('observed_origin_main') != basis.get('base_commit'):
        problems.append('basis observed origin/main and base commit differ')
    if basis.get('dependencies') != DEPENDENCIES:
        problems.append('basis dependencies drift')
    if basis.get('source_records') != SOURCE_RECORDS:
        problems.append('basis source records drift')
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
    recorded = []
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
            problems.append('pin sha256 drift: %s (%s)' % (pin['id'], pin['path']))
        if git_blob_id(raw) != pin['gitBlob']:
            problems.append('pin gitBlob drift: %s (%s)' % (pin['id'], pin['path']))
        if entry.get('sha256') != pin['sha256']:
            problems.append('pin sha256 drift: %s (%s)' % (pin['id'], pin['path']))
        if entry.get('gitBlob') != pin['gitBlob']:
            problems.append('pin gitBlob drift: %s (%s)' % (pin['id'], pin['path']))


def check_citation(ref, live, problems, label):
    """Resolve a citation and require its path to be a pinned/merged artifact."""
    try:
        path, pointer, _ = live.resolve_ref(ref)
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
        problems.append('%s does not resolve: %s (%s)' % (label, ref, error))
        return None
    if path not in live.allowed_paths:
        problems.append('%s path is not a pinned or companion-indexed artifact: %s'
                        % (label, path))
        return None
    return path, pointer


def check_gaps(record, live, problems):
    gaps = record.get('gaps')
    if not isinstance(gaps, list):
        problems.append('gaps are missing')
        return
    recorded_ids = [gap.get('id') if isinstance(gap, dict) else None
                    for gap in gaps]
    if recorded_ids != GAP_IDS:
        problems.append('gap membership/order drift: recorded=%r derived=%r'
                        % (recorded_ids, GAP_IDS))
        return
    for gap in gaps:
        check_gap(gap, live, problems)


def check_gap(gap, live, problems):
    gap_id = gap.get('id')
    label = 'gap %s' % gap_id
    extras(problems, label, gap, GAP_KEYS)
    derived = live.gap(gap_id)
    for forbidden in sorted(FORBIDDEN_GAP_KEYS & set(gap)):
        problems.append('gap has forbidden key %s: %s' % (forbidden, gap_id))

    if gap.get('label') != derived['label']:
        problems.append('gap label drift: ' + gap_id)
    if gap.get('matrix_fact_ref') != derived['matrix_fact_ref']:
        problems.append('matrix fact reference drift: ' + gap_id)
    try:
        path, _, fact = live.resolve_ref(gap.get('matrix_fact_ref'))
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
        problems.append('matrix fact reference does not resolve: %s (%s)'
                        % (gap_id, error))
    else:
        if path != MATRIX_PATH or not isinstance(fact, dict) \
                or fact.get('id') != gap_id:
            problems.append('matrix fact reference does not name the gap: ' + gap_id)

    if gap.get('owner') != derived['owner']:
        problems.append('gap owner drift: %s (recorded=%r derived=%r)'
                        % (gap_id, gap.get('owner'), derived['owner']))
    for owner in gap.get('owner') or []:
        if owner not in OWNERS:
            problems.append('unknown owner: %s (%s)' % (gap_id, owner))
    if not gap.get('owner'):
        problems.append('missing owner: ' + gap_id)

    blockers = gap.get('blocker')
    if not isinstance(blockers, list) or not blockers \
            or blockers != derived['blocker']:
        problems.append('gap blocker drift: %s (recorded=%r derived=%r)'
                        % (gap_id, blockers, derived['blocker']))
    if gap.get('owner_row_refs') != derived['owner_row_refs']:
        problems.append('owner row reference drift: ' + gap_id)
    for ref in gap.get('owner_row_refs') or []:
        try:
            path, _, row = live.resolve_ref(ref)
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
            problems.append('owner row reference does not resolve: %s (%s)'
                            % (gap_id, error))
            continue
        if path != MATRIX_PATH or not isinstance(row, dict):
            problems.append('owner row reference is not a matrix row: ' + gap_id)
            continue
        if row.get('status') != 'UNDETERMINED':
            problems.append('owner row is not UNDETERMINED: ' + gap_id)
        if row.get('owner') not in (gap.get('owner') or []):
            problems.append('owner row owner is not a gap owner: ' + gap_id)

    if gap.get('read_status') != NOT_BOUND:
        problems.append('read_status drift: %s (must remain NOT_BOUND)' % gap_id)
    if gap.get('repair') != REPAIR_NONE:
        problems.append('repair drift: %s (must remain NONE)' % gap_id)
    for key in ('published_read', 'binding', 'route', 'fallback', 'command'):
        if gap.get(key) is not None:
            problems.append('NOT_BOUND gap carries %s: %s' % (key, gap_id))

    check_exposure(gap, live, problems)
    check_existing_evidence(gap, live, problems)
    check_supporting_evidence(gap, live, problems)
    check_adverse_refs(gap, live, problems)
    check_questions(gap, problems)


def check_exposure(gap, live, problems):
    gap_id = gap['id']
    exposure = gap.get('required_read_exposure')
    if not isinstance(exposure, dict):
        problems.append('required read exposure is missing: ' + gap_id)
        return
    extras(problems, 'required read exposure %s' % gap_id, exposure,
           EXPOSURE_KEYS)
    if exposure.get('request_subject') is not None:
        problems.append('required read exposure declares a request subject: '
                        + gap_id)
    fields = exposure.get('fields_or_relations')
    if not isinstance(fields, list) or fields != GAP_FIELDS[gap_id]:
        problems.append('field/relation inventory drift: ' + gap_id)
    refs = exposure.get('source_observation_refs')
    if not isinstance(refs, list):
        problems.append('source observation reference drift: ' + gap_id)
        return
    for ref in refs:
        check_citation(ref, live, problems, 'source observation reference')
    if refs != GAP_SOURCE_REFS[gap_id]:
        problems.append('source observation reference drift: ' + gap_id)


def check_existing_evidence(gap, live, problems):
    gap_id = gap['id']
    recorded = gap.get('existing_evidence')
    if not isinstance(recorded, list):
        problems.append('existing evidence is missing: ' + gap_id)
        return
    derived = live.gap(gap_id)['existing_evidence']
    if len(recorded) != len(derived):
        problems.append('existing evidence count drift: %s (recorded=%d derived=%d)'
                        % (gap_id, len(recorded), len(derived)))
    for position, entry in enumerate(recorded):
        label = 'existing evidence %s[%d]' % (gap_id, position)
        if not isinstance(entry, dict):
            problems.append(label + ' is not an object')
            continue
        extras(problems, label, entry, EVIDENCE_KEYS)
        family_id = entry.get('family_id')
        if family_id not in live.packs:
            problems.append('unknown evidence family: %s (%s)'
                            % (gap_id, family_id))
            continue
        pack = live.packs[family_id]
        if entry.get('anchor_kind') not in ANCHOR_KINDS:
            problems.append('anchor kind malformed: %s (%s)'
                            % (gap_id, family_id))
        try:
            cell_path, _, cell = live.resolve_ref(entry.get('matrix_cell_ref'))
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
            problems.append('matrix cell reference does not resolve: %s/%s (%s)'
                            % (gap_id, family_id, error))
        else:
            if cell_path != MATRIX_PATH or not isinstance(cell, dict):
                problems.append('matrix cell reference is not a matrix cell: %s/%s'
                                % (gap_id, family_id))
        try:
            path, pointer, _ = live.resolve_ref(entry.get('artifact_ref'))
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
            problems.append('evidence artifact does not resolve: %s/%s (%s)'
                            % (gap_id, family_id, error))
            continue
        allowed = {pack.get('input', {}).get('path'),
                   pack.get('output', {}).get('path')}
        if path not in allowed:
            problems.append('evidence artifact is not the family artifact: %s/%s'
                            % (gap_id, family_id))
            continue
        pin = pack['input'] if path == pack['input']['path'] else pack['output']
        try:
            raw = read_bytes(path)
        except OSError:
            problems.append('evidence artifact missing: ' + path)
            continue
        if sha256_bytes(raw) != pin.get('sha256'):
            problems.append('evidence artifact sha256 drift: ' + path)
        if git_blob_id(raw) != pin.get('gitBlob'):
            problems.append('evidence artifact gitBlob drift: ' + path)
        refs = pack_references(pack)
        if entry.get('artifact_ref') not in refs:
            problems.append('evidence artifact is not a companion reference: %s/%s'
                            % (gap_id, family_id))
        elif refs[entry['artifact_ref']] != entry.get('anchor_kind'):
            problems.append('anchor kind does not match pointer origin: %s/%s'
                            % (gap_id, family_id))
    if recorded != derived:
        problems.append('existing evidence drift: ' + gap_id)


def check_supporting_evidence(gap, live, problems):
    gap_id = gap['id']
    recorded = gap.get('supporting_evidence')
    derived = live.gap(gap_id)['supporting_evidence']
    if recorded != derived:
        problems.append('supporting evidence drift: ' + gap_id)
        return
    for entry in recorded:
        label = 'supporting evidence %s' % gap_id
        if not isinstance(entry, dict):
            problems.append(label + ' is not an object')
            continue
        extras(problems, label, entry, SUPPORTING_KEYS)
        try:
            path, _, _ = live.resolve_ref(entry.get('pointer'))
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
            problems.append('supporting artifact does not resolve: %s (%s)'
                            % (gap_id, error))
            continue
        if path not in live.allowed_paths:
            problems.append('supporting artifact path is not merged: ' + path)
            continue
        try:
            raw = read_bytes(path)
        except OSError:
            problems.append('supporting artifact missing: ' + path)
            continue
        if sha256_bytes(raw) != entry.get('artifact_sha256'):
            problems.append('supporting artifact sha256 drift: ' + path)
        supporting = live.supporting.get(entry.get('id'))
        if supporting is None:
            problems.append('supporting evidence id is not in the companion index: '
                            + str(entry.get('id')))
        elif supporting.get('artifact', {}).get('sha256') != entry.get('artifact_sha256'):
            problems.append('supporting artifact disagrees with the companion pin: '
                            + path)


def check_adverse_refs(gap, live, problems):
    gap_id = gap['id']
    recorded = gap.get('adverse_outcome_refs')
    derived = live.gap(gap_id)['adverse_outcome_refs']
    if recorded != derived:
        problems.append('adverse outcome reference drift: ' + gap_id)
        return
    for ref in recorded:
        try:
            path, _, outcome = live.resolve_ref(ref)
        except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
            problems.append('adverse outcome reference does not resolve: %s (%s)'
                            % (gap_id, error))
            continue
        if path != ADVERSE_PATH or not isinstance(outcome, dict):
            problems.append('adverse outcome reference is not an adverse outcome: '
                            + gap_id)
            continue
        recovery = outcome.get('recovery') or {}
        if recovery.get('status') != NOT_BOUND:
            problems.append('adverse outcome is not NOT_BOUND: ' + gap_id)
        if recovery.get('repair') != REPAIR_NONE:
            problems.append('adverse outcome does not keep repair=NONE: ' + gap_id)
        if recovery.get('blocker_ref') not in (gap.get('owner_row_refs') or []):
            problems.append('adverse outcome cites a different blocker: ' + gap_id)


def check_questions(gap, problems):
    gap_id = gap['id']
    questions = gap.get('owner_questions')
    if not isinstance(questions, list) or not 2 <= len(questions) <= 3:
        problems.append('owner questions must number two or three: ' + gap_id)
        return
    seen = set()
    for position, question in enumerate(questions):
        label = 'owner question %s[%d]' % (gap_id, position)
        if not isinstance(question, dict):
            problems.append(label + ' is not an object')
            continue
        extras(problems, label, question, QUESTION_KEYS)
        question_id = question.get('id')
        if not isinstance(question_id, str) or not question_id:
            problems.append('owner question id missing: ' + gap_id)
        elif question_id in seen:
            problems.append('duplicate owner question id: ' + question_id)
        else:
            seen.add(question_id)
        if question.get('owner') not in (gap.get('owner') or []):
            problems.append('owner question names a non-gap owner: %s (%s)'
                            % (gap_id, question.get('owner')))
        text = question.get('question')
        if not isinstance(text, str) or not text.strip():
            problems.append('owner question text missing: ' + gap_id)
        elif DIGITS.search(text):
            problems.append('owner question records a numeric value: ' + gap_id)
        if question.get('reply_format') != REPLY_FORMAT:
            problems.append('owner question reply format drift: ' + gap_id)
        if question.get('status') != 'OPEN':
            problems.append('owner question is not OPEN: ' + gap_id)
        if question.get('answer') is not None:
            problems.append('owner question records an answer: ' + gap_id)


def check_impact(record, live, problems):
    inventory = record.get('optionImpactInventory')
    if not isinstance(inventory, list):
        problems.append('option impact inventory is missing')
        return
    recorded = [(row.get('gap_id'), row.get('axis_id'))
                if isinstance(row, dict) else (None, None)
                for row in inventory]
    if recorded != list(IMPACT_AXES):
        problems.append('option impact axis membership/order drift: recorded=%r '
                        'derived=%r' % (recorded, list(IMPACT_AXES)))
    for position, row in enumerate(inventory):
        label = 'option impact row %d' % position
        if not isinstance(row, dict):
            problems.append(label + ' is not an object')
            continue
        extras(problems, label, row, IMPACT_KEYS)
        for key in ('candidate', 'value'):
            if row.get(key) is not None:
                problems.append('option impact %s must remain unset: %s'
                                % (key, label))
        touches = row.get('would_touch')
        if not isinstance(touches, list) or not touches:
            problems.append('option impact would_touch is missing: ' + label)
        else:
            seen = set()
            for ref in touches:
                if ref in seen:
                    problems.append('duplicate would_touch citation: ' + label)
                seen.add(ref)
                check_citation(ref, live, problems, 'would_touch citation')
        reads = row.get('existing_read_scope')
        if not isinstance(reads, list) or not reads:
            problems.append('option impact existing_read_scope is missing: ' + label)
        else:
            if len(set(reads)) != len(reads):
                problems.append('duplicate existing_read_scope name: ' + label)
            for name in reads:
                if name not in READ_ORDER:
                    problems.append('existing_read_scope names an unpublished read: '
                                    '%s (%s)' % (label, name))


def check_owner_register(record, live, problems):
    register = record.get('ownerRegister')
    if not isinstance(register, list):
        problems.append('owner register is missing')
        return
    for position, row in enumerate(register):
        if not isinstance(row, dict):
            problems.append('owner register row %d is not an object' % position)
            continue
        extras(problems, 'owner register row %d' % position, row, REGISTER_KEYS)
        for key in ('gap_ids', 'blockers', 'matrix_row_refs'):
            if not isinstance(row.get(key), list) or not row.get(key):
                problems.append('owner register %s is empty: %s'
                                % (key, row.get('owner')))
    if register != live.owner_register:
        problems.append('owner register drift: recorded=%r derived=%r'
                        % (register, live.owner_register))


def check_published_scope(record, live, problems):
    scope = record.get('published_read_scope')
    if not isinstance(scope, dict):
        problems.append('published read scope is missing')
        return
    extras(problems, 'published read scope', scope, PUBLISHED_KEYS)
    if scope != live.published:
        problems.append('published read scope drift')
        return
    if scope.get('transport') != TRANSPORT:
        problems.append('published read transport drift')
    if scope.get('profile_revision') != PROFILE_REVISION:
        problems.append('published read profile drift')
    if scope.get('grants') != GRANTS:
        problems.append('published read grants drift')
    if scope.get('semantic_status') != SEMANTIC_STATUS:
        problems.append('published read semantic status drift')
    reads = scope.get('reads')
    if not isinstance(reads, list):
        problems.append('published reads are missing')
        return
    if [entry.get('name') for entry in reads if isinstance(entry, dict)] \
            != READ_ORDER:
        problems.append('published read membership/order drift')
    if live.manifest.get('profile_revision') != PROFILE_REVISION:
        problems.append('manifest profile revision drift')
    if sha256_bytes(read_bytes(MANIFEST_PATH)) != \
            live.matrix['readBindings'].get('manifest_sha256'):
        problems.append('manifest sha256 drift')
    if live.profile.get('profile_revision') != PROFILE_REVISION:
        problems.append('profile revision drift')
    if live.profile.get('grants') != GRANTS:
        problems.append('profile grants drift')
    for entry in reads:
        if not isinstance(entry, dict):
            problems.append('published read entry is not an object')
            continue
        extras(problems, 'published read %s' % entry.get('name'),
               entry, PUBLISHED_READ_KEYS)
        name = entry.get('name')
        if name not in READ_ORDER:
            problems.append('published read is not one of the three merged reads: '
                            + str(name))
            continue
        subject = entry.get('request_subject')
        if not isinstance(subject, str) or not subject.startswith('body.'):
            problems.append('published read request subject drift: ' + name)
            continue
        field = subject[len('body.'):]
        if entry.get('request_schema_ref') != \
                '%s#/components/schemas/%s' % (OPENAPI_PATH, name):
            problems.append('published read request schema drift: ' + name)
        if entry.get('response_ref') != RESPONSE_REF:
            problems.append('published read response reference drift: ' + name)
        schema = live.openapi.get('components', {}).get('schemas', {}).get(name)
        if not isinstance(schema, dict):
            problems.append('published read schema is missing: ' + name)
            continue
        if schema.get('type') != 'object' \
                or schema.get('additionalProperties') is not False:
            problems.append('published read schema is not closed: ' + name)
        if schema.get('required') != [field]:
            problems.append('published read schema required field drift: ' + name)
        if list((schema.get('properties') or {}).keys()) != [field]:
            problems.append('published read schema is not id-only: ' + name)


def check_non_claims(record, problems):
    non_claims = record.get('nonClaims')
    if not isinstance(non_claims, list):
        problems.append('non-claims are missing')
        return
    if tuple(non_claims) != REQUIRED_NON_CLAIMS:
        problems.append('non-claims drift')
    for claim in non_claims:
        if not isinstance(claim, str) or not claim:
            problems.append('non-claim is not a non-empty string')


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


def scan_decision_free(value, path, problems):
    """Reject recorded numbers, booleans and option/value keys outside the
    fixed metadata paths."""
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = path + '.' + str(key)
            if key in FORBIDDEN_VALUE_KEYS and child is not None:
                problems.append('recorded option/value key: %s' % child_path)
            scan_decision_free(child, child_path, problems)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            scan_decision_free(child, '%s[%d]' % (path, index), problems)
    elif isinstance(value, bool):
        if path not in ALLOWED_BOOLEAN_PATHS:
            problems.append('recorded boolean outside decision-free paths: %s'
                            % path)
    elif isinstance(value, (int, float)):
        problems.append('recorded number outside decision-free paths: %s' % path)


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
    check_top(record, problems)
    if not isinstance(record, dict):
        return problems
    check_basis(record, problems)
    check_qualification(record, problems)
    check_pins(record, live, problems)
    check_gaps(record, live, problems)
    check_impact(record, live, problems)
    check_owner_register(record, live, problems)
    check_published_scope(record, live, problems)
    check_non_claims(record, problems)
    scan_claims(record, 'record', problems)
    scan_decision_free(record, 'record', problems)
    return problems


def load_record(read=None):
    return load_json(RECORD_PATH, read)


def first_gap(record):
    return record['gaps'][0]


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

    def injected_candidate(mutated):
        mutated['optionImpactInventory'][0]['candidate'] = 'selftest'

    def injected_value(mutated):
        mutated['optionImpactInventory'][0]['value'] = 0

    def injected_tolerance_key(mutated):
        mutated['gaps'][0]['tolerance'] = 0

    def invented_owner(mutated):
        mutated['gaps'][0]['owner'][0] = 'selftest owner'

    def promoted_status(mutated):
        mutated['gaps'][0]['read_status'] = 'BOUND'

    def carried_binding(mutated):
        mutated['gaps'][0]['binding'] = {'selftest': True}

    def carried_route(mutated):
        mutated['gaps'][0]['route'] = 'selftest route'

    def carried_fallback(mutated):
        mutated['gaps'][0]['fallback'] = 'get_selftest'

    def carried_command(mutated):
        mutated['gaps'][0]['command'] = 'selftest_command'

    def stale_sha(mutated):
        mutated['pins'][0]['sha256'] = '0' * 64

    def stale_blob(mutated):
        mutated['pins'][0]['gitBlob'] = '0' * 40

    def unresolved_pointer(mutated):
        mutated['gaps'][0]['required_read_exposure'][
            'source_observation_refs'][0] = \
            'reference/credit_advance_f04/fixtures/shared_exposure_v1.json#/selftest/missing'

    def cross_wired_cell(mutated):
        entry = mutated['gaps'][0]['existing_evidence'][0]
        other = next(family for family in live.packs
                     if family != entry['family_id'])
        entry['family_id'] = other

    def unknown_family(mutated):
        mutated['gaps'][0]['existing_evidence'][0]['family_id'] = \
            'selftest_unknown_family'

    def missing_owner(mutated):
        del mutated['gaps'][0]['owner']

    def missing_blocker(mutated):
        del mutated['gaps'][0]['blocker']

    def wrong_repair(mutated):
        mutated['gaps'][0]['repair'] = 'SELFTEST'

    def recorded_answer(mutated):
        mutated['gaps'][0]['owner_questions'][0]['answer'] = 'selftest'

    def dropped_gap(mutated):
        mutated['gaps'].pop()

    def injected_claim(mutated):
        mutated['semanticConformance'] = True

    def non_claim_drift(mutated):
        mutated['nonClaims'] = mutated['nonClaims'][:-1]

    def published_extra_read(mutated):
        mutated['published_read_scope']['reads'].append(
            copy.deepcopy(mutated['published_read_scope']['reads'][0]))

    controls = (
        ('injected candidate', injected_candidate,
         'option impact candidate must remain unset'),
        ('injected value', injected_value,
         'recorded number outside decision-free paths'),
        ('injected tolerance key', injected_tolerance_key,
         'recorded option/value key'),
        ('invented owner', invented_owner, 'gap owner drift:'),
        ('promoted read status', promoted_status, 'read_status drift:'),
        ('carried binding', carried_binding,
         'NOT_BOUND gap carries binding:'),
        ('carried route', carried_route,
         'NOT_BOUND gap carries route:'),
        ('carried fallback', carried_fallback,
         'NOT_BOUND gap carries fallback:'),
        ('carried command', carried_command,
         'NOT_BOUND gap carries command:'),
        ('stale pin sha256', stale_sha, 'pin sha256 drift:'),
        ('stale pin gitBlob', stale_blob, 'pin gitBlob drift:'),
        ('unresolved pointer', unresolved_pointer,
         'source observation reference does not resolve:'),
        ('cross-wired cell/family', cross_wired_cell,
         'existing evidence drift:'),
        ('unknown family', unknown_family,
         'unknown evidence family:'),
        ('missing owner', missing_owner, 'missing key gap '),
        ('missing blocker', missing_blocker, 'gap blocker drift:'),
        ('wrong repair', wrong_repair, 'repair drift:'),
        ('recorded answer', recorded_answer,
         'owner question records an answer:'),
        ('dropped gap', dropped_gap, 'gap membership/order drift:'),
        ('injected semantic claim', injected_claim,
         'forbidden semantic claim key:'),
        ('non-claim drift', non_claim_drift, 'non-claims drift'),
        ('published extra read', published_extra_read,
         'published read scope drift'),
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
        print('usage: check_capital_read_gap_decision_evidence.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        live = Live()
    except (OSError, UnicodeError, json.JSONDecodeError, DerivationError) as error:
        print('capital read-gap decision evidence check failed:', file=sys.stderr)
        print('- cannot derive live inputs: %s' % error, file=sys.stderr)
        return 1
    try:
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('capital read-gap decision evidence check failed:', file=sys.stderr)
        print('- cannot read record: %s' % error, file=sys.stderr)
        return 1
    problems = validate(record, live)
    if problems:
        print('capital read-gap decision evidence check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    counts = [len(gap['existing_evidence']) for gap in live.gaps]
    adverse = [len(gap['adverse_outcome_refs']) for gap in live.gaps]
    print('capital read-gap decision evidence ok: gaps=%d cells=%d adverse=%d '
          'pins=%d impact_axes=%d owners=%d reads=%d'
          % (len(live.gaps), sum(counts), sum(adverse), len(live.pins),
             len(IMPACT_AXES), len(live.owner_register), len(READ_ORDER)))
    print('non-normative evidence preparation only; every gap is NOT_BOUND '
          'with repair=NONE and no option or value is recorded')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
