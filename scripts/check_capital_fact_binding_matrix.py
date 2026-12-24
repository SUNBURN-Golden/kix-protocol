#!/usr/bin/env python3
"""Check the non-normative Capital consumer fact binding matrix.

The record at ``docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json`` keys the
eight integration-step-3 consumer facts (settlement obligation, refund
obligation, mock refund acceptance, frozen claim face, reserved/outstanding
exposure, shared-exposure group membership and sum, payout effect,
reconciliation status) to the 57 indexed Capital companion families and to
the three published point reads under ``read-model-reference-1``.

This checker is standard library only and imports no repository module. It
recomputes every pinned sha256 and Git-blob digest, requires the union of cell
families to equal the 57 companion pack ids, requires every pointer to be an
exact companion ``input_ref``/``result_ref``/observation reference that
resolves and matches its pinned bytes, cross-checks the transport index,
manifest, profile and contract-only OpenAPI for the three published reads,
and refuses a ``NOT_BOUND`` cell without a named existing owner and
``repair: "NONE"``. It also refuses a semantic, consumer or production
qualification claim.

The record is non-normative navigation. ``read_status: "BOUND"`` records only
that a published point read structurally returns the field carrying the fact;
it is not a semantic observation mapping, consumer acceptance, durable
exchange or production readiness.

Exit status is 0 when the record and every pinned artefact agree, 1 otherwise.
``--self-test`` mutates in-memory copies only and requires detection of each
negative control listed in ``self_test``.
"""
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = 'docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json'
INDEX_PATH = 'docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json'
TRANSPORT_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
MANIFEST_PATH = 'sdk/compat/manifests/manifest.read-model-reference-1.json'
PROFILE_PATH = 'sdk/compat/profiles/read-model-reference-1.profile.json'
OPENAPI_PATH = 'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'
READ_QUERIES_PATH = 'docs/contracts/READ_MODEL_QUERIES.md'
RESPONSE_REF = OPENAPI_PATH + '#/x-kix-read-response-observed'

SCHEMA_VERSION = 'kix-capital-fact-binding-matrix/1'
RECORD_KIND = 'NON_NORMATIVE_CONSUMER_FACT_BINDING_MATRIX'
RECORD_DATE = '2026-12-08'
CONSUMER = 'kix-capital'
TASK = 'plan-plan-capital-fact-binding-matrix'
DEPENDENCIES = [
    'plan-plan-capital-companion-evidence-index',
    'plan-capital-refund-after-paid-payout',
    'read-model-reference',
]
TRANSPORT = 'POST /x-kix-contract-only/local-call'
PROFILE_REVISION = 'read-model-reference-1'
GRANTS = 'none'
SEMANTIC_STATUS = 'HOLD_SEMANTIC'
READ_SUBJECTS = {
    'get_settlement': 'body.settlement_id',
    'get_credit_advance': 'body.advance_id',
    'get_credit_claim': 'body.claim_id',
}
READ_ORDER = ['get_settlement', 'get_credit_advance', 'get_credit_claim']
FACT_IDS = [
    'settlement_obligation',
    'refund_obligation',
    'mock_refund_acceptance',
    'frozen_claim_face',
    'reserved_outstanding_exposure',
    'shared_exposure_group_membership_and_sum',
    'payout_effect',
    'reconciliation_status',
]
FACT_COUNT = 8
FAMILY_COUNT = 57
READ_COUNT = 3
OWNERS = frozenset({'Astra', 'User/legal', 'payment provider'})
ANCHOR_KINDS = frozenset({'input_ref', 'result_ref', 'observation', 'supporting_ref'})
NOT_BOUND = 'NOT_BOUND'
BOUND = 'BOUND'

PIN_IDS = (
    ('capital_companion_evidence_index', INDEX_PATH),
    ('credit_advance_f04_contract', 'docs/contracts/CREDIT_ADVANCE_F04.md'),
    ('settlement_distribution_contract', 'docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md'),
    ('read_model_queries', READ_QUERIES_PATH),
    ('read_binding_by_transport', TRANSPORT_PATH),
    ('read_model_reference_profile', PROFILE_PATH),
    ('read_model_reference_manifest', MANIFEST_PATH),
    ('contract_only_openapi', OPENAPI_PATH),
)

TOP_KEYS = {
    'record_schema_version', 'record_kind', 'normative', 'record_date',
    'consumer', 'basis', 'qualification', 'pins', 'readBindings', 'facts',
    'summary', 'nonClaims',
}
BASIS_KEYS = {'observed_origin_main', 'base_commit', 'task', 'dependencies', 'note'}
QUALIFICATION_KEYS = {
    'externalConsumerAcceptance', 'productLimits', 'legalResponsibility',
    'observationMapping', 'refundComponent', 'repair', 'authorizesExposure',
    'mutatesState', 'failClosed', 'evidenceClass',
}
QUALIFICATION = {
    'externalConsumerAcceptance': 'UNVERIFIED',
    'productLimits': {'status': 'UNDETERMINED', 'owner': 'Astra'},
    'legalResponsibility': {'status': 'UNDETERMINED', 'owner': 'User/legal'},
    'observationMapping': 'NOT_BOUND',
    'refundComponent': 'NOT_BOUND',
    'repair': 'NONE',
    'authorizesExposure': False,
    'mutatesState': False,
    'failClosed': True,
    'evidenceClass': 'B',
}
PIN_KEYS = {'id', 'path', 'sha256', 'gitBlob'}
READ_BINDING_KEYS = {
    'transport', 'profile_revision', 'manifest_sha256', 'grants',
    'semantic_status', 'reads',
}
READ_KEYS = {'name', 'request_subject', 'request_schema_ref', 'response_ref'}
FACT_KEYS = {'id', 'label', 'description', 'contract_refs', 'cells', 'undetermined'}
FACT_OPTIONAL_KEYS = {'supporting_refs'}
CELL_KEYS = {'family_id', 'pointer', 'anchor_kind', 'read', 'read_status'}
CELL_OPTIONAL_KEYS = {'owner', 'repair', 'reason'}
NOT_BOUND_KEYS = {'family_id', 'pointer', 'anchor_kind', 'read', 'read_status',
                  'owner', 'repair'}
UNDETERMINED_KEYS = {'value', 'status', 'owner'}
SUPPORTING_KEYS = {'id', 'pointer', 'artifact_sha256'}
SUMMARY_KEYS = {'family_count', 'fact_count', 'read_count', 'cell_count',
                'not_bound_cell_count'}

FORBIDDEN_CLAIM_KEYS = frozenset({
    'semanticConformance', 'semantic_conformance', 'semanticQualification',
    'semantic_qualification', 'consumerAcceptance', 'consumer_acceptance',
    'consumerQualified', 'consumer_qualified', 'consumerVerified',
    'consumer_verified', 'productionReady', 'production_ready',
    'operationalApproval', 'operational_approval', 'nMinusOne', 'n_minus_one',
    'qualified', 'verified', 'approved', 'semanticQualified',
})
FORBIDDEN_CLAIM_VALUES = frozenset({
    'QUALIFIED', 'SEMANTIC_CONFORMANCE', 'SEMANTIC_QUALIFIED',
    'CONSUMER_ACCEPTED', 'CONSUMER_QUALIFIED', 'PRODUCTION_READY', 'VERIFIED',
    'APPROVED', 'N_MINUS_ONE_QUALIFIED',
})
REQUIRED_NON_CLAIMS = (
    'Group sum, payout effect and reconciliation remain NOT_BOUND, repair=NONE.',
    'Only the three published grants (`none`, `HOLD_SEMANTIC`) are claimed.',
    'No read, command, pointer, fixture or policy value is invented.',
)
POINTER = re.compile(r'^(?P<path>[^#]+)#(?P<pointer>/[^\s]*)$')
HEADING = re.compile(r'^###\s+2\.(1[123])\s+`?(get_[a-z_]+)`?\s*$', re.M)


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


def validate(record, read=None):
    """Return every recorded-identity problem; empty means the record passes."""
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

    basis = record.get('basis')
    if not isinstance(basis, dict):
        problems.append('basis block is missing')
    else:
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

    qualification = record.get('qualification')
    if not isinstance(qualification, dict):
        problems.append('qualification block is missing')
    else:
        extras(problems, 'qualification', qualification, QUALIFICATION_KEYS)
        if qualification != QUALIFICATION:
            problems.append('qualification drift')

    index = load_json(INDEX_PATH, read)
    packs = {}
    packs_list = []
    if not isinstance(index, dict) or not isinstance(index.get('packs'), list):
        problems.append('companion index packs are malformed')
    else:
        packs_list = index['packs']
        for pack in packs_list:
            if isinstance(pack, dict) and isinstance(pack.get('id'), str):
                if pack['id'] in packs:
                    problems.append('duplicate companion family: ' + pack['id'])
                packs[pack['id']] = pack
    if len(packs) != FAMILY_COUNT:
        problems.append('companion family count drift: recorded=%d derived=%d'
                        % (FAMILY_COUNT, len(packs)))
    if len(packs_list) != len(packs):
        problems.append('companion packs contain duplicate ids')

    pin_paths = check_pins(record, problems, read)
    check_read_bindings(record, problems, read)
    check_facts(record, packs, pin_paths, index, problems, read)
    scan_claims(record, 'record', problems)
    check_non_claims(record, problems)
    return problems


def check_pins(record, problems, read):
    pins = record.get('pins')
    if not isinstance(pins, list):
        problems.append('pins are missing')
        return {}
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
        if path == RECORD_PATH:
            problems.append('pin must not point at the record itself: ' + pin_id)
        if not is_hex(entry.get('sha256'), 64):
            problems.append('pin sha256 malformed: ' + pin_id)
        if not is_hex(entry.get('gitBlob'), 40):
            problems.append('pin gitBlob malformed: ' + pin_id)
        by_id[pin_id] = entry
        by_path[path] = entry
    expected_ids = [item[0] for item in PIN_IDS]
    if list(by_id) != expected_ids:
        problems.append('pin membership/order drift')
    for pin_id, path in PIN_IDS:
        entry = by_id.get(pin_id)
        if entry is None:
            problems.append('missing pin id: ' + pin_id)
            continue
        if entry.get('path') != path:
            problems.append('pin path drift: %s (%s)' % (pin_id, entry.get('path')))
    for pin_id, entry in sorted(by_id.items()):
        path = entry.get('path')
        if not isinstance(path, str):
            continue
        try:
            raw = read_bytes(path, read)
        except OSError:
            problems.append('missing pinned bytes: %s (%s)' % (pin_id, path))
            continue
        if sha256_bytes(raw) != entry.get('sha256'):
            problems.append('pin sha256 drift: %s (%s)' % (pin_id, path))
        if git_blob_id(raw) != entry.get('gitBlob'):
            problems.append('pin gitBlob drift: %s (%s)' % (pin_id, path))
    return by_path


def check_read_bindings(record, problems, read):
    block = record.get('readBindings')
    if not isinstance(block, dict):
        problems.append('readBindings block is missing')
        return
    extras(problems, 'readBindings', block, READ_BINDING_KEYS)
    if block.get('transport') != TRANSPORT:
        problems.append('transport drift')
    if block.get('profile_revision') != PROFILE_REVISION:
        problems.append('profile revision drift')
    if block.get('grants') != GRANTS:
        problems.append('grants drift')
    if block.get('semantic_status') != SEMANTIC_STATUS:
        problems.append('semantic status drift')

    try:
        manifest_raw = read_bytes(MANIFEST_PATH, read)
        manifest = json.loads(manifest_raw.decode('utf-8'))
        profile_raw = read_bytes(PROFILE_PATH, read)
        profile = json.loads(profile_raw.decode('utf-8'))
        transport = load_json(TRANSPORT_PATH, read)
        openapi = load_json(OPENAPI_PATH, read)
        queries_text = read_text(READ_QUERIES_PATH, read)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        problems.append('read binding artefact unreadable: %s' % error)
        return
    manifest_sha = sha256_bytes(manifest_raw)
    if block.get('manifest_sha256') != manifest_sha:
        problems.append('manifest sha256 drift')
    if manifest.get('profile_revision') != PROFILE_REVISION:
        problems.append('manifest profile revision drift')
    if manifest.get('profile_sha256') != sha256_bytes(profile_raw):
        problems.append('manifest profile sha256 drift')
    if profile.get('profile_revision') != PROFILE_REVISION:
        problems.append('profile revision drift')
    if profile.get('grants') != GRANTS:
        problems.append('profile grants drift')
    non_claims = profile.get('non_claims')
    if not isinstance(non_claims, list) \
            or 'no semantic qualification' not in non_claims \
            or 'consumers remain on HOLD' not in non_claims:
        problems.append('profile non-claims drift')

    profile_rows = [row for row in transport.get('profiles') or []
                    if isinstance(row, dict)
                    and row.get('profile_revision') == PROFILE_REVISION]
    if len(profile_rows) != 1:
        problems.append('transport profile row drift')
    else:
        row = profile_rows[0]
        if row.get('manifest_path') != MANIFEST_PATH \
                or row.get('manifest_sha256') != manifest_sha \
                or row.get('profile_path') != PROFILE_PATH \
                or row.get('grants') != GRANTS:
            problems.append('transport profile association drift')
        if row.get('semanticConsumerStatus') != SEMANTIC_STATUS:
            problems.append('transport semantic status drift')

    headings = {match.group(1): match.group(2) for match in HEADING.finditer(queries_text)}
    if headings.get('11') != 'get_settlement' \
            or headings.get('12') != 'get_credit_advance' \
            or headings.get('13') != 'get_credit_claim':
        problems.append('read-model query headings drift')

    reads = block.get('reads')
    if not isinstance(reads, list) or len(reads) != READ_COUNT:
        problems.append('read binding count drift')
        return
    recorded = [item.get('name') if isinstance(item, dict) else None for item in reads]
    if recorded != READ_ORDER:
        problems.append('read name order drift')
    schemas = ((openapi.get('components') or {}).get('schemas') or {})
    for item in reads:
        if not isinstance(item, dict):
            problems.append('read binding item is not an object')
            continue
        extras(problems, 'read %s' % item.get('name'), item, READ_KEYS)
        name = item.get('name')
        if name not in READ_SUBJECTS:
            problems.append('unknown published read: ' + str(name))
            continue
        if item.get('request_subject') != READ_SUBJECTS[name]:
            problems.append('read subject drift: ' + name)
        expected_schema = OPENAPI_PATH + '#/components/schemas/' + name
        if item.get('request_schema_ref') != expected_schema:
            problems.append('read request schema drift: ' + name)
        if item.get('response_ref') != RESPONSE_REF:
            problems.append('read response ref drift: ' + name)
        if name not in schemas:
            problems.append('read schema absent from contract-only OpenAPI: ' + name)
        for ref in (item.get('request_schema_ref'), item.get('response_ref')):
            if not isinstance(ref, str):
                problems.append('read pointer malformed: ' + name)
                continue
            try:
                path, pointer = split_ref(ref)
                document = load_json(path, read)
                resolve(document, pointer)
            except (ValueError, OSError, json.JSONDecodeError) as error:
                problems.append('read pointer does not resolve: %s (%s)' % (name, error))
        rows = [row for row in transport.get('bindings') or []
                if isinstance(row, dict)
                and row.get('query') == name
                and row.get('method') == 'POST'
                and row.get('path') == '/x-kix-contract-only/local-call'
                and row.get('manifest_sha256') == manifest_sha]
        if len(rows) != 1:
            problems.append('published binding row drift: ' + name)
            continue
        row = rows[0]
        if row.get('grants') != GRANTS:
            problems.append('published binding grant drift: ' + name)
        if row.get('request_subject') != READ_SUBJECTS[name]:
            problems.append('published binding subject drift: ' + name)
        if row.get('request_schema_ref') != expected_schema:
            problems.append('published binding schema drift: ' + name)
        if row.get('response_ref') != RESPONSE_REF:
            problems.append('published binding response drift: ' + name)


def check_facts(record, packs, pin_paths, index, problems, read):
    facts = record.get('facts')
    if not isinstance(facts, list):
        problems.append('facts are missing')
        return
    if [item.get('id') if isinstance(item, dict) else None for item in facts] != FACT_IDS:
        problems.append('fact membership/order drift')
    recorded_ids = [item.get('id') for item in facts if isinstance(item, dict)]
    if recorded_ids != list(dict.fromkeys(recorded_ids)):
        problems.append('duplicate fact id')
    if len(facts) != FACT_COUNT:
        problems.append('fact count drift: recorded=%d derived=%d'
                        % (FACT_COUNT, len(facts)))

    supporting_ids = {}
    for item in index.get('supporting_evidence') or []:
        if isinstance(item, dict) and isinstance(item.get('id'), str):
            supporting_ids[item['id']] = item

    union = set()
    cell_total = 0
    not_bound_total = 0
    for fact in facts:
        if not isinstance(fact, dict):
            problems.append('fact is not an object')
            continue
        fact_id = fact.get('id')
        extras(problems, 'fact %s' % fact_id, fact, FACT_KEYS, FACT_OPTIONAL_KEYS)
        if not isinstance(fact.get('label'), str) or not fact['label']:
            problems.append('fact label missing: ' + str(fact_id))
        if not isinstance(fact.get('description'), str) or not fact['description']:
            problems.append('fact description missing: ' + str(fact_id))
        contract_refs = fact.get('contract_refs')
        if not isinstance(contract_refs, list) or not contract_refs:
            problems.append('fact contract_refs missing: ' + str(fact_id))
        else:
            for ref in contract_refs:
                if not isinstance(ref, str) or ref not in pin_paths:
                    problems.append('fact contract_ref is not a pinned document: %s (%s)'
                                    % (fact_id, ref))
        undetermined = check_undetermined(fact, fact_id, problems)
        check_supporting_refs(fact, supporting_ids, problems, read)

        cells = fact.get('cells')
        if not isinstance(cells, list) or not cells:
            problems.append('fact cells missing: ' + str(fact_id))
            continue
        seen_families = set()
        for cell in cells:
            if not isinstance(cell, dict):
                problems.append('cell is not an object: ' + str(fact_id))
                continue
            family = cell.get('family_id')
            if not isinstance(family, str):
                problems.append('cell family_id missing: ' + str(fact_id))
                continue
            if family in seen_families:
                problems.append('duplicate family in fact: %s (%s)' % (fact_id, family))
            seen_families.add(family)
            cell_total += 1
            if family not in packs:
                problems.append('unknown family: ' + family)
                continue
            union.add(family)
            check_cell(cell, fact_id, packs[family], undetermined, problems, read)
            if cell.get('read_status') == NOT_BOUND:
                not_bound_total += 1

    expected = set(packs)
    for family in sorted(expected - union):
        problems.append('family not mapped to any fact: ' + family)
    for family in sorted(union - expected):
        problems.append('unknown family: ' + family)

    summary = record.get('summary')
    if not isinstance(summary, dict):
        problems.append('summary is missing')
        return
    extras(problems, 'summary', summary, SUMMARY_KEYS)
    derived = {
        'family_count': len(union),
        'fact_count': len(facts),
        'read_count': len(record.get('readBindings', {}).get('reads') or []),
        'cell_count': cell_total,
        'not_bound_cell_count': not_bound_total,
    }
    for key in sorted(SUMMARY_KEYS):
        if summary.get(key) != derived[key]:
            problems.append('summary drift: %s recorded=%r derived=%r'
                            % (key, summary.get(key), derived[key]))
    if summary.get('family_count') != FAMILY_COUNT:
        problems.append(f'summary family count is not {FAMILY_COUNT}')


def check_undetermined(fact, fact_id, problems):
    rows = fact.get('undetermined')
    if not isinstance(rows, list):
        problems.append('fact undetermined is missing: ' + str(fact_id))
        return []
    for row in rows:
        if not isinstance(row, dict):
            problems.append('undetermined entry is not an object: ' + str(fact_id))
            continue
        extras(problems, 'undetermined %s' % fact_id, row, UNDETERMINED_KEYS)
        if not isinstance(row.get('value'), str) or not row['value']:
            problems.append('undetermined value missing: ' + str(fact_id))
        if row.get('status') != 'UNDETERMINED':
            problems.append('undetermined status drift: ' + str(fact_id))
        if row.get('owner') not in OWNERS:
            problems.append('undetermined owner unknown: %s (%s)'
                            % (fact_id, row.get('owner')))
    return rows


def check_supporting_refs(fact, supporting_ids, problems, read):
    refs = fact.get('supporting_refs')
    if refs is None:
        return
    fact_id = fact.get('id')
    if not isinstance(refs, list) or not refs:
        problems.append('supporting_refs malformed: ' + str(fact_id))
        return
    for ref in refs:
        if not isinstance(ref, dict):
            problems.append('supporting_ref is not an object: ' + str(fact_id))
            continue
        extras(problems, 'supporting_ref %s' % fact_id, ref, SUPPORTING_KEYS)
        item = supporting_ids.get(ref.get('id'))
        if item is None:
            problems.append('unknown supporting evidence: %s' % ref.get('id'))
            continue
        artifact = item.get('artifact') or {}
        try:
            path, pointer = split_ref(ref.get('pointer'))
        except ValueError:
            problems.append('supporting pointer malformed: %s' % ref.get('pointer'))
            continue
        if path != artifact.get('path'):
            problems.append('supporting pointer path drift: ' + str(ref.get('id')))
        try:
            raw = read_bytes(path, read)
        except OSError:
            problems.append('supporting artifact missing: ' + path)
            continue
        if sha256_bytes(raw) != ref.get('artifact_sha256'):
            problems.append('supporting artifact digest drift: ' + path)
        if sha256_bytes(raw) != artifact.get('sha256'):
            problems.append('supporting artifact disagrees with companion pin: ' + path)
        try:
            resolve(json.loads(raw.decode('utf-8')), pointer)
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as error:
            problems.append('supporting pointer does not resolve: %s (%s)'
                            % (ref.get('pointer'), error))


def check_cell(cell, fact_id, pack, undetermined, problems, read):
    read_status = cell.get('read_status')
    is_not_bound = read_status == NOT_BOUND
    required = NOT_BOUND_KEYS if is_not_bound else CELL_KEYS
    extras(problems, 'cell %s/%s' % (fact_id, cell.get('family_id')), cell,
           required, CELL_OPTIONAL_KEYS if is_not_bound else ())
    if read_status not in (BOUND, NOT_BOUND):
        problems.append('cell read_status malformed: %s/%s'
                        % (fact_id, cell.get('family_id')))
    anchor = cell.get('anchor_kind')
    if anchor not in ANCHOR_KINDS:
        problems.append('cell anchor_kind malformed: %s/%s'
                        % (fact_id, cell.get('family_id')))
    pointer = cell.get('pointer')
    try:
        path, json_pointer = split_ref(pointer)
    except ValueError:
        problems.append('cell pointer malformed: %s/%s'
                        % (fact_id, cell.get('family_id')))
        return
    allowed_paths = {pack.get('input', {}).get('path'), pack.get('output', {}).get('path')}
    if path not in allowed_paths:
        problems.append('cell pointer path is not the family artifact: %s/%s'
                        % (fact_id, cell.get('family_id')))
        return
    pin = pack['input'] if path == pack['input']['path'] else pack['output']
    try:
        raw = read_bytes(path, read)
    except OSError:
        problems.append('cell artifact missing: ' + path)
        return
    if sha256_bytes(raw) != pin.get('sha256'):
        problems.append('cell artifact sha256 drift: ' + path)
    if git_blob_id(raw) != pin.get('gitBlob'):
        problems.append('cell artifact gitBlob drift: ' + path)
    try:
        document = json.loads(raw.decode('utf-8'))
        resolve(document, json_pointer)
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as error:
        problems.append('cell pointer does not resolve: %s/%s (%s)'
                        % (fact_id, cell.get('family_id'), error))
        return
    refs = pack_references(pack)
    if pointer not in refs:
        problems.append('cell pointer is not a companion reference: %s/%s'
                        % (fact_id, cell.get('family_id')))
        return
    if refs[pointer] != anchor:
        problems.append('cell anchor_kind does not match pointer origin: %s/%s'
                        % (fact_id, cell.get('family_id')))

    if is_not_bound:
        if cell.get('read') is not None:
            problems.append('NOT_BOUND cell carries a read: %s/%s'
                            % (fact_id, cell.get('family_id')))
        if cell.get('repair') != 'NONE':
            problems.append('missing repair=NONE: %s/%s'
                            % (fact_id, cell.get('family_id')))
        owner = cell.get('owner')
        if owner is None:
            problems.append('missing owner: %s/%s' % (fact_id, cell.get('family_id')))
        elif owner not in OWNERS:
            problems.append('unknown owner: %s/%s (%s)'
                            % (fact_id, cell.get('family_id'), owner))
        reason = cell.get('reason')
        if not undetermined and (not isinstance(reason, str) or not reason.strip()):
            problems.append('NOT_BOUND cell has no reason or undetermined entry: %s/%s'
                            % (fact_id, cell.get('family_id')))
    else:
        if read_status == BOUND:
            name = cell.get('read')
            if name not in READ_SUBJECTS:
                problems.append('BOUND cell read is not a published read: %s/%s'
                                % (fact_id, cell.get('family_id')))
            if 'owner' in cell or 'repair' in cell:
                problems.append('BOUND cell carries owner/repair: %s/%s'
                                % (fact_id, cell.get('family_id')))


def scan_claims(value, path, problems):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_CLAIM_KEYS:
                problems.append('forbidden semantic claim key: %s.%s' % (path, key))
            scan_claims(child, path + '.' + str(key), problems)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            scan_claims(child, '%s[%d]' % (path, index), problems)
    elif isinstance(value, str) and value in FORBIDDEN_CLAIM_VALUES:
        problems.append('forbidden semantic claim value: %s=%s' % (path, value))


def check_non_claims(record, problems):
    non_claims = record.get('nonClaims')
    if not isinstance(non_claims, list) or not all(
            isinstance(claim, str) and claim for claim in non_claims):
        problems.append('nonClaims is not a list of strings')
        return
    for claim in REQUIRED_NON_CLAIMS:
        if claim not in non_claims:
            problems.append('missing non-claim: ' + claim)


def load_record(read=None):
    return load_json(RECORD_PATH, read)


def self_test():
    try:
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('self-test: cannot read record: %s' % error, file=sys.stderr)
        return 1
    baseline = validate(record)
    if baseline:
        print('self-test: unmodified record failed validation', file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def unique_family(facts):
        counts = {}
        for fact in facts:
            for cell in fact['cells']:
                counts[cell['family_id']] = counts.get(cell['family_id'], 0) + 1
        return next(family for family, count in counts.items() if count == 1)

    def dropped_family(mutated):
        victim = unique_family(mutated['facts'])
        for fact in mutated['facts']:
            fact['cells'] = [cell for cell in fact['cells']
                             if cell['family_id'] != victim]

    def unknown_family(mutated):
        mutated['facts'][0]['cells'][0]['family_id'] = 'selftest_unknown_family'

    def cross_wired_family(mutated):
        cell = mutated['facts'][0]['cells'][0]
        original = cell['family_id']
        other = next(row['family_id'] for fact in mutated['facts']
                     for row in fact['cells'] if row['family_id'] != original)
        cell['family_id'] = other

    def unresolved_pointer(mutated):
        mutated['facts'][0]['cells'][0]['pointer'] += '/selftest_missing'

    def drifted_digest(mutated):
        mutated['pins'][0]['sha256'] = '0' * 64

    def missing_owner(mutated):
        for fact in mutated['facts']:
            for cell in fact['cells']:
                if cell['read_status'] == NOT_BOUND:
                    del cell['owner']
                    return

    def unknown_owner(mutated):
        for fact in mutated['facts']:
            for cell in fact['cells']:
                if cell['read_status'] == NOT_BOUND:
                    cell['owner'] = 'selftest_owner'
                    return

    def missing_repair(mutated):
        for fact in mutated['facts']:
            for cell in fact['cells']:
                if cell['read_status'] == NOT_BOUND:
                    del cell['repair']
                    return

    def grant_drift(mutated):
        mutated['readBindings']['grants'] = 'local fixture resale reads only'

    def read_name_substitution(mutated):
        mutated['readBindings']['reads'][0]['name'] = 'get_show'

    def injected_semantic_claim(mutated):
        mutated['facts'][0]['semanticConformance'] = True

    def changed_semantic_status(mutated):
        mutated['readBindings']['semantic_status'] = 'QUALIFIED'

    def duplicate_family(mutated):
        cells = mutated['facts'][0]['cells']
        cells.append(copy.deepcopy(cells[0]))

    def not_bound_read(mutated):
        for fact in mutated['facts']:
            for cell in fact['cells']:
                if cell['read_status'] == NOT_BOUND:
                    cell['read'] = 'get_settlement'
                    return

    controls = (
        ('dropped family', dropped_family, 'family not mapped to any fact:'),
        ('unknown family', unknown_family, 'unknown family: selftest_unknown_family'),
        ('cross-wired family', cross_wired_family,
         'cell pointer path is not the family artifact:'),
        ('unresolved pointer', unresolved_pointer,
         'cell pointer does not resolve:'),
        ('drifted pin digest', drifted_digest, 'pin sha256 drift:'),
        ('missing owner', missing_owner, 'missing owner:'),
        ('unknown owner', unknown_owner, 'unknown owner:'),
        ('missing repair', missing_repair, 'missing repair=NONE:'),
        ('grant drift', grant_drift, 'grants drift'),
        ('read name substitution', read_name_substitution, 'unknown published read: get_show'),
        ('injected semantic claim', injected_semantic_claim,
         'forbidden semantic claim key:'),
        ('changed HOLD_SEMANTIC', changed_semantic_status, 'semantic status drift'),
        ('duplicate family', duplicate_family, 'duplicate family in fact:'),
        ('NOT_BOUND cell carrying a read', not_bound_read,
         'NOT_BOUND cell carries a read:'),
    )
    for label, mutate, marker in controls:
        mutated = copy.deepcopy(record)
        mutate(mutated)
        found = validate(mutated)
        if not any(marker in problem for problem in found):
            print('self-test: %s was accepted' % label, file=sys.stderr)
            for problem in found:
                print('- ' + problem, file=sys.stderr)
            return 1
        print('self-test: detected ' + label)
    print('self-test: pass (%d negative controls)' % len(controls))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_capital_fact_binding_matrix.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        record = load_record()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('capital fact binding matrix check failed:', file=sys.stderr)
        print('- cannot read record: %s' % error, file=sys.stderr)
        return 1
    problems = validate(record)
    if problems:
        print('capital fact binding matrix check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    summary = record['summary']
    print('capital fact binding matrix ok: families=%d facts=%d reads=%d cells=%d '
          'not_bound=%d'
          % (summary['family_count'], summary['fact_count'],
             summary['read_count'], summary['cell_count'],
             summary['not_bound_cell_count']))
    print('non-normative navigation only; BOUND is structural retrievability, '
          'not semantic qualification')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
