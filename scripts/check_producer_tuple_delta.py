#!/usr/bin/env python3
"""Recompute the non-normative live producer read-tuple delta identity.

The record at ``docs/status/PRODUCER_TUPLE_DELTA_V1.json`` pins the live
producer bytes on the observed ``origin/main`` that the historical
``PRODUCER_QUALIFICATION_TUPLE_V1`` (archived ``bootstrap-2``, 84 actions) does
not cover: the live ``read-model-reference-1`` catalogue (94 actions: 40 core,
44 FSM and 10 point queries) and the six ``commerce-resale-read-transport-1``
dedicated resale routes, together with both profiles/manifests/sidecars, the
archived gate input, the generators, the toolchain, ``sdk/sdk-pin.json`` and the
read vectors.

The record is a delta: the historical record pins archived bytes at the same
paths and is itself pinned here without being edited. This checker recomputes
every cited SHA-256 and Git-blob identity from raw file bytes, re-derives
94/40/44/10 and the six route names from the pinned contracts, and refuses any
attempt to promote ::

    HOLD_SEMANTIC -> a binding
    a point-query grant -> anything but "none"
    a resale route grant -> anything but "local fixture resale reads only"
    the two owner-decided or seven product NOT_BOUND reads -> BOUND
    a NOT_BOUND name into a route, binding or fallback
    either profile's manifest, sidecar or integration-gate input
    the transport index's HOLD_SEMANTIC / grants dispositions
    SD1's OPEN / User owner or external acceptance's UNVERIFIED

This checker asserts identity only. It never qualifies a surface semantically,
for N/N-1, for production, for audit or for User approval; it resolves no
product policy value and starts no ``p-sdk-1`` manifest work. Standard library
only; the released ``integration_gate.catalogue`` helper is reused for the
command set and the Git-blob formula. Wired into the ``Stdlib offline document
checks`` step of ``.github/workflows/protocol.yml``.

Exit status is 0 when every recorded digest and structural pin matches, 1
otherwise. ``--self-test`` mutates in-memory copies and requires each negative
control to report its own specific diagnostic. The original inputs must remain
unchanged and still pass after the controls.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from integration_gate.catalogue import git_blob_id, load_catalogue

RECORD_PATH = 'docs/status/PRODUCER_TUPLE_DELTA_V1.json'
SCHEMA_VERSION = 'kix-producer-tuple-delta/1'
RECORD_KIND = 'NON_NORMATIVE_PRODUCER_TUPLE_DELTA'
STATUS_ENUM = ('HOLD_SEMANTIC', 'LOCAL_FIXTURE_READ_ONLY', 'NOT_BOUND')

LOCAL_CALL_PATH = '/x-kix-contract-only/local-call'
READ_ROUTE_PREFIX = '/x-kix-contract-only/read/'
READ_MODEL_REVISION = 'read-model-reference-1'
RESALE_REVISION = 'commerce-resale-read-transport-1'
READ_MODEL_GRANT = 'none'
RESALE_GRANT = 'local fixture resale reads only'
READ_MODEL_STATUS = 'HOLD_SEMANTIC'
RESALE_STATUS = 'LOCAL_FIXTURE_READ_ONLY'

EXPECTED_ACTION_COUNT = 94
EXPECTED_CORE_COUNT = 40
EXPECTED_FSM_COUNT = 44
EXPECTED_READ_COUNT = 10
EXPECTED_MACHINE_COUNT = 5
EXPECTED_ROUTE_COUNT = 6
HISTORICAL_ACTION_COUNT = 84
HISTORICAL_READ_COUNT = 13

READ_MODEL_PROFILE_PATH = (
    'sdk/compat/profiles/read-model-reference-1.profile.json')
READ_MODEL_MANIFEST_PATH = (
    'sdk/compat/manifests/manifest.read-model-reference-1.json')
READ_MODEL_SIDECAR_PATH = (
    'sdk/compat/manifests/manifest.read-model-reference-1.json.sha256')
RESALE_PROFILE_PATH = (
    'sdk/compat/profiles/commerce-resale-read-transport-1.profile.json')
RESALE_MANIFEST_PATH = (
    'sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json')
RESALE_SIDECAR_PATH = (
    'sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json.sha256')
ARCHIVED_GATE_INPUT_PATH = (
    'sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json')
LIVE_GATE_PATH = (
    'docs/contracts/openapi/kix-protocol.integration-gate.openapi.json')
CONTRACT_ONLY_PATH = (
    'docs/contracts/openapi/kix-protocol.contract-only.openapi.json')
FSM_PATH = 'docs/contracts/openapi/fsm-command-contract.json'
CORE_SOURCE_PATH = 'reference/v0.3-rc1/protocol_contract.json'
CATALOGUE_PATH = 'sdk/generated/catalogue.ts'
GENERATOR_PATH = 'sdk/generate/generate_client.mjs'
TOOLCHAINS_PATH = 'toolchains.json'
SDK_PIN_PATH = 'sdk/sdk-pin.json'
TRANSPORT_INDEX_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
READ_NAME_COVERAGE_PATH = 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json'
SD1_RECORD = 'docs/status/OPEN_USER_DECISIONS_20261026_SDK_COMPAT_ADDENDUM.md'
SD1_CONTRACT = 'docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md'

OWNER_DECIDED_NOT_BOUND = ('list_shows', 'list_bookings')
PRODUCT_SCREEN_NEEDS = (
    'Product search',
    'Product detail',
    'Variant selector',
    'Bid and ask quotes',
    'Offers',
    'Trade history',
    'Price series',
)
# A published resale binding outside the 13 owner-decided names. It is pinned
# as a route but is never counted as an owner-decided read.
ROUTE_OUTSIDE_OWNER_DECIDED = 'get_operation_recovery'

PROFILE_EXPECTATIONS = {
    READ_MODEL_REVISION: {
        'profile_path': READ_MODEL_PROFILE_PATH,
        'manifest_path': READ_MODEL_MANIFEST_PATH,
        'sidecar_path': READ_MODEL_SIDECAR_PATH,
        'gate_input_path': ARCHIVED_GATE_INPUT_PATH,
        'grants': READ_MODEL_GRANT,
        'status': READ_MODEL_STATUS,
    },
    RESALE_REVISION: {
        'profile_path': RESALE_PROFILE_PATH,
        'manifest_path': RESALE_MANIFEST_PATH,
        'sidecar_path': RESALE_SIDECAR_PATH,
        'gate_input_path': LIVE_GATE_PATH,
        'grants': RESALE_GRANT,
        'status': RESALE_STATUS,
    },
}

REQUIRED_ARTIFACT_IDS = {
    'contract_only_openapi',
    'integration_gate_openapi',
    'fsm_command_contract',
    'generated_sdk_catalogue',
    'sdk_generator',
    'manifest_generator',
    'resale_manifest_generator',
    'toolchains',
    'sdk_pin',
    'compat_profile_read_model',
    'compat_manifest_read_model',
    'manifest_sidecar_read_model',
    'compat_profile_resale',
    'compat_manifest_resale',
    'manifest_sidecar_resale',
    'archived_gate_input',
    'sdk_conformance_canonical',
    'sdk_conformance_mixed',
    'resale_read_transport',
    'commerce_fixture_tuple',
    'commerce_journey_conformance',
    'core_source',
    'historical_producer_tuple',
    'transport_index',
    'read_name_coverage',
}

REQUIRED_NON_CLAIMS = (
    'This record is non-normative identity evidence only.',
    'No semantic qualification is made.',
    'No N/N-1 qualification is made.',
    'No production qualification is made.',
    'No audit approval or User approval is made.',
    'No read query, resale route or consumer acceptance is promoted.',
    'No fallback or substitute route is added.',
    'No SD1 resolution, waiver or verifier order is chosen.',
    'No p-sdk-1 manifest work is started.',
    'External consumer acceptance remains UNVERIFIED.',
    'Visibility, limit, cursor lifetime, sort key, open phases, retention '
    'and product policy values remain UNDETERMINED.',
)

SD1_FORBIDDEN_KEYS = (
    'selected_option',
    'option',
    'options',
    'waiver',
    'verifier_order',
    'resolution',
    'resolved',
)

# Keys that would turn a NOT_BOUND name into a binding, fallback or command
# substitution. Ordinary identity fields (name/screen_need/status/owner) stay.
NOT_BOUND_FORBIDDEN_KEYS = (
    'binding',
    'fallback',
    'substitute',
    'substitution',
    'replacement',
    'alias',
    'route',
    'routes',
    'path',
    'method',
    'grants',
    'query',
    'command',
    'commands',
    'profile_revision',
    'manifest',
)

_CATALOGUE_CACHE = {}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _is_hex(value, length):
    if not isinstance(value, str) or len(value) != length:
        return False
    return all(char in '0123456789abcdef' for char in value)


def _json(data):
    return json.loads(data.decode('utf-8'))


def _canonical_stringify(value):
    """Mirror the SDK's strict canonical stringify (code-point key order)."""
    if value is None:
        return 'null'
    if value is True:
        return 'true'
    if value is False:
        return 'false'
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, int):
        return json.dumps(value)
    if isinstance(value, float):
        if value != int(value):
            raise ValueError('non-integer')
        return json.dumps(int(value))
    if isinstance(value, list):
        return '[' + ','.join(_canonical_stringify(item) for item in value) + ']'
    if isinstance(value, dict):
        return '{' + ','.join(
            json.dumps(key, ensure_ascii=False) + ':'
            + _canonical_stringify(value[key])
            for key in sorted(value)
        ) + '}'
    raise ValueError('unsupported-value')


def _canonical_digests(contract_bytes):
    """Return ``(command_set_sha256, {name: schema_sha256})`` for the catalogue."""
    key = sha256_bytes(contract_bytes)
    cached = _CATALOGUE_CACHE.get(key)
    if cached is not None:
        return cached
    contract = _json(contract_bytes)
    schemas = contract['components']['schemas']
    names = sorted(name for name in schemas if name != 'LocalCallEnvelope')
    command_set = sha256_bytes(_canonical_stringify(names).encode('utf-8'))
    digests = {
        name: sha256_bytes(_canonical_stringify(schemas[name]).encode('utf-8'))
        for name in names
    }
    cached = (command_set, digests)
    _CATALOGUE_CACHE[key] = cached
    return cached


def load_record(root=ROOT):
    path = Path(root) / RECORD_PATH
    return json.loads(path.read_text(encoding='utf-8')), path


def load_artifacts(record, root=ROOT):
    """Return ``{path: bytes}`` for every recorded artifact path."""
    root = Path(root)
    loaded = {}
    for entry in record.get('artifacts') or []:
        path = entry.get('path')
        if not isinstance(path, str):
            continue
        try:
            loaded[path] = (root / path).read_bytes()
        except OSError:
            continue
    return loaded


def present_paths(root=ROOT):
    root = Path(root)
    return {
        path for path in (SD1_RECORD, SD1_CONTRACT) if (root / path).is_file()
    }


def _artifact_index(records, problems):
    by_id = {}
    by_path = {}
    for entry in records:
        if not isinstance(entry, dict):
            problems.append('artifact entry is not an object')
            continue
        artifact_id = entry.get('id')
        path = entry.get('path')
        if not isinstance(artifact_id, str) or not artifact_id:
            problems.append('artifact id missing')
            continue
        if artifact_id in by_id:
            problems.append('duplicate artifact id: ' + artifact_id)
        if not isinstance(path, str) or not path:
            problems.append('artifact path missing: ' + artifact_id)
            continue
        if path in by_path:
            problems.append('duplicate artifact path: ' + path)
        by_id[artifact_id] = entry
        by_path[path] = entry
        if not isinstance(entry.get('role'), str) or not entry['role']:
            problems.append('artifact role missing: ' + artifact_id)
        if not _is_hex(entry.get('sha256'), 64):
            problems.append('artifact sha256 malformed: ' + artifact_id)
        if not _is_hex(entry.get('gitBlob'), 40):
            problems.append('artifact gitBlob malformed: ' + artifact_id)
    return by_id, by_path


def _check_artifact_digests(records, artifacts, problems):
    for entry in records:
        if not isinstance(entry, dict):
            continue
        artifact_id = entry.get('id')
        path = entry.get('path')
        if not isinstance(path, str):
            continue
        data = artifacts.get(path)
        if data is None:
            problems.append('missing artifact bytes: %s (%s)'
                            % (artifact_id, path))
            continue
        if sha256_bytes(data) != entry.get('sha256'):
            problems.append('sha256 drift: %s (%s)' % (artifact_id, path))
        if git_blob_id(data) != entry.get('gitBlob'):
            problems.append('gitBlob drift: %s (%s)' % (artifact_id, path))


def _artifact_bytes(record, by_id, artifacts, artifact_id, problems, label):
    entry = by_id.get(artifact_id)
    if entry is None:
        problems.append('missing artifact id: ' + artifact_id)
        return None, None
    path = entry.get('path')
    if not isinstance(path, str) or path not in artifacts:
        problems.append('%s: artifact bytes unavailable: %s'
                        % (label, artifact_id))
        return None, None
    return path, artifacts[path]


def _check_meta(record, problems):
    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append('record schema version drift')
    if record.get('record_kind') != RECORD_KIND:
        problems.append('record kind drift')
    if record.get('normative') is not False:
        problems.append('record must declare normative false')
    if list(record.get('status_enum') or []) != list(STATUS_ENUM):
        problems.append('status enum drift')
    definitions = record.get('status_definitions') or {}
    if set(definitions) != set(STATUS_ENUM):
        problems.append('status definitions drift')
    for status in STATUS_ENUM:
        if not isinstance(definitions.get(status), str) or not definitions[status]:
            problems.append('status definition missing: ' + status)
    if 'sha256' in record or 'gitBlob' in record:
        problems.append('record must not carry a self-referential digest')
    for entry in record.get('artifacts') or []:
        if isinstance(entry, dict) and entry.get('path') == RECORD_PATH:
            problems.append('record must not carry a self-referential digest')


def _check_basis(record, by_id, problems):
    basis = record.get('basis') or {}
    for key in ('observed_origin_main', 'base_commit'):
        if not _is_hex(basis.get(key), 40):
            problems.append('basis commit malformed: ' + key)
    if basis.get('observed_origin_main') != basis.get('base_commit'):
        problems.append('basis observed main and base commit differ')
    if not isinstance(basis.get('fetch_status'), str) or not basis['fetch_status']:
        problems.append('basis fetch status missing')
    if not isinstance(basis.get('note'), str) or not basis['note']:
        problems.append('basis note missing')
    historical_path = (by_id.get('historical_producer_tuple') or {}).get('path')
    if basis.get('historical_record') != historical_path:
        problems.append('basis historical record drift')
    registers = record.get('source_registers') or {}
    if registers.get('historical_record') != historical_path:
        problems.append('source register historical record drift')


def _check_catalogue(record, artifacts, by_id, problems):
    """Re-derive 94/40/44/10 and the six route names from pinned bytes."""
    derived = {}
    paths = {
        'contract_only': CONTRACT_ONLY_PATH,
        'gate': LIVE_GATE_PATH,
        'fsm': FSM_PATH,
        'core': CORE_SOURCE_PATH,
        'sdk_pin': SDK_PIN_PATH,
    }
    for label, path in paths.items():
        data = artifacts.get(path)
        if data is None:
            problems.append('pinned %s is unreadable: missing bytes' % label)
            return None
        try:
            derived[label] = _json(data)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            problems.append('pinned %s is unreadable: %s'
                            % (label, type(exc).__name__))
            return None

    contract_only = derived['contract_only']
    gate = derived['gate']
    fsm = derived['fsm']
    core = derived['core']
    sdk_pin = derived['sdk_pin']

    core_names = list(core.get('commands') or {})
    fsm_names = list(fsm.get('commands') or {})
    query_names = list(fsm.get('queries') or {})
    machines = list(fsm.get('machines') or {})
    total = len(core_names) + len(fsm_names) + len(query_names)

    def need(condition, message):
        if not condition:
            problems.append(message)

    need(len(core_names) == EXPECTED_CORE_COUNT,
         'core command count drift: derived=%d' % len(core_names))
    need(len(fsm_names) == EXPECTED_FSM_COUNT,
         'fsm command count drift: derived=%d' % len(fsm_names))
    need(len(query_names) == EXPECTED_READ_COUNT,
         'read query count drift: derived=%d' % len(query_names))
    need(total == EXPECTED_ACTION_COUNT,
         'command count drift: derived=%d' % total)
    need(len(machines) == EXPECTED_MACHINE_COUNT,
         'fsm machine count drift')
    need(len(set(core_names)) == len(core_names), 'duplicate core command')
    need(len(set(fsm_names)) == len(fsm_names), 'duplicate fsm command')
    need(len(set(query_names)) == len(query_names), 'duplicate read query')

    catalogue = record.get('catalogue') or {}
    rows = (
        ('contract_only', catalogue.get('contract_only') or {}),
        ('fsm', catalogue.get('fsm') or {}),
        ('sdk_pin', catalogue.get('sdk_pin') or {}),
    )
    for label, row in rows:
        artifact_id = row.get('artifact')
        expected_id = {
            'contract_only': 'contract_only_openapi',
            'fsm': 'fsm_command_contract',
            'sdk_pin': 'sdk_pin',
        }[label]
        if artifact_id != expected_id:
            problems.append('catalogue artifact reference drift: ' + label)

    contract_row = catalogue.get('contract_only') or {}
    for field, expected in (
            ('actionCount', EXPECTED_ACTION_COUNT),
            ('coreCommandCount', EXPECTED_CORE_COUNT),
            ('fsmCommandCount', EXPECTED_FSM_COUNT),
            ('readCommandCount', EXPECTED_READ_COUNT)):
        if contract_row.get(field) != expected:
            problems.append('command count drift: %s recorded=%r derived=%d'
                            % (field, contract_row.get(field), expected))

    fsm_row = catalogue.get('fsm') or {}
    for field, expected in (
            ('machineCount', EXPECTED_MACHINE_COUNT),
            ('commandCount', EXPECTED_FSM_COUNT),
            ('queryCount', EXPECTED_READ_COUNT)):
        if fsm_row.get(field) != expected:
            problems.append('fsm count drift: %s recorded=%r derived=%d'
                            % (field, fsm_row.get(field), expected))

    sdk_row = catalogue.get('sdk_pin') or {}
    for field, expected in (
            ('commandCount', EXPECTED_ACTION_COUNT),
            ('coreCommandCount', EXPECTED_CORE_COUNT),
            ('fsmCommandCount', EXPECTED_FSM_COUNT),
            ('readCommandCount', EXPECTED_READ_COUNT)):
        if sdk_row.get(field) != expected:
            problems.append('sdk pin count drift: %s recorded=%r derived=%d'
                            % (field, sdk_row.get(field), expected))

    source = contract_only.get('x-kix-source') or {}
    fsm_source = source.get('fsmSource') or {}
    need(contract_only.get('openapi') == '3.1.0',
         'contract-only OpenAPI version drift')
    need(list(contract_only.get('paths') or {}) == [LOCAL_CALL_PATH],
         'contract-only path set drift')
    operations = [item.get('operationId')
                  for item in contract_only.get('x-kix-local-call-operations') or []]
    expected_ops = core_names + fsm_names + query_names
    need(len(operations) == EXPECTED_ACTION_COUNT,
         'contract-only operation count mismatch: %d' % len(operations))
    need(operations == expected_ops, 'contract-only operation set drift')
    need(source.get('path') == CORE_SOURCE_PATH,
         'contract-only pin mismatch: source path')
    need(source.get('commandCount') == EXPECTED_ACTION_COUNT,
         'contract-only pin mismatch: commandCount')
    need(source.get('coreCommandCount') == EXPECTED_CORE_COUNT,
         'contract-only pin mismatch: coreCommandCount')
    need(source.get('readCommandCount') == EXPECTED_READ_COUNT,
         'contract-only pin mismatch: readCommandCount')
    need(fsm_source.get('path') == FSM_PATH,
         'contract-only pin mismatch: fsm path')
    need(fsm_source.get('commandCount') == EXPECTED_FSM_COUNT,
         'contract-only pin mismatch: fsm commandCount')

    gate_source = gate.get('x-kix-source') or {}
    gate_fsm = gate_source.get('fsmSource') or {}
    need(gate.get('openapi') == '3.1.0',
         'integration-gate OpenAPI version drift')
    need(gate_source.get('commandCount') == EXPECTED_ACTION_COUNT,
         'integration-gate pin mismatch: commandCount')
    need(gate_source.get('coreCommandCount') == EXPECTED_CORE_COUNT,
         'integration-gate pin mismatch: coreCommandCount')
    need(gate_source.get('fsmCommandCount') == EXPECTED_FSM_COUNT,
         'integration-gate pin mismatch: fsmCommandCount')
    need(gate_source.get('readCommandCount') == EXPECTED_READ_COUNT,
         'integration-gate pin mismatch: readCommandCount')
    need(gate_fsm.get('commandCount') == EXPECTED_FSM_COUNT,
         'integration-gate pin mismatch: fsm commandCount')
    need(gate_source.get('contractCatalogue') == CONTRACT_ONLY_PATH,
         'integration-gate pin mismatch: contract catalogue path')

    need(sdk_pin.get('commandCount') == EXPECTED_ACTION_COUNT,
         'sdk pin command count drift')
    need(sdk_pin.get('coreCommandCount') == EXPECTED_CORE_COUNT,
         'sdk pin core count drift')
    need(sdk_pin.get('fsmCommandCount') == EXPECTED_FSM_COUNT,
         'sdk pin fsm count drift')
    need(sdk_pin.get('readCommandCount') == EXPECTED_READ_COUNT,
         'sdk pin read count drift')
    need(sdk_pin.get('domain') == core.get('domain'),
         'sdk pin domain drift')
    pin_source = sdk_pin.get('source') or {}
    need(pin_source.get('path') == CORE_SOURCE_PATH,
         'sdk pin source path drift')
    need(pin_source.get('sha256') == sha256_bytes(artifacts[CORE_SOURCE_PATH]),
         'sdk pin source sha256 drift')
    need(pin_source.get('gitBlob') == git_blob_id(artifacts[CORE_SOURCE_PATH]),
         'sdk pin source gitBlob drift')
    pin_openapi = sdk_pin.get('openapi') or {}
    need(pin_openapi.get('path') == CONTRACT_ONLY_PATH,
         'sdk pin openapi path drift')
    need(pin_openapi.get('sha256') == sha256_bytes(artifacts[CONTRACT_ONLY_PATH]),
         'sdk pin openapi sha256 drift')
    need(pin_openapi.get('gitBlob') == git_blob_id(artifacts[CONTRACT_ONLY_PATH]),
         'sdk pin openapi gitBlob drift')
    pin_fsm = sdk_pin.get('fsmSource') or {}
    need(pin_fsm.get('path') == FSM_PATH, 'sdk pin fsm path drift')
    need(pin_fsm.get('sha256') == sha256_bytes(artifacts[FSM_PATH]),
         'sdk pin fsm sha256 drift')
    need(pin_fsm.get('gitBlob') == git_blob_id(artifacts[FSM_PATH]),
         'sdk pin fsm gitBlob drift')
    need(sdk_pin.get('generatedCatalogue') == CATALOGUE_PATH,
         'sdk pin generated catalogue path drift')
    need(sdk_pin.get('generator') == GENERATOR_PATH,
         'sdk pin generator path drift')

    routes = []
    for path, item in (gate.get('paths') or {}).items():
        if not path.startswith(READ_ROUTE_PREFIX):
            continue
        if not isinstance(item, dict) or set(item) != {'post'}:
            problems.append('unexpected resale route method: ' + path)
            continue
        operation_id = (item.get('post') or {}).get('operationId')
        routes.append({
            'query': operation_id,
            'method': 'POST',
            'path': path,
        })

    derived.update({
        'core_names': core_names,
        'fsm_names': fsm_names,
        'query_names': query_names,
        'total': total,
        'machine_count': len(machines),
        'routes': routes,
        'fsm': fsm,
        'gate': gate,
    })
    return derived


def _check_point_queries(record, derived, problems):
    section = record.get('point_queries') or {}
    expected_names = derived['query_names']
    items = section.get('items')
    if not isinstance(items, list):
        problems.append('point query items are not a list')
        items = []
    if section.get('count') != EXPECTED_READ_COUNT:
        problems.append('read query count drift: recorded=%r derived=%d'
                        % (section.get('count'), EXPECTED_READ_COUNT))
    if section.get('count') != len(items):
        problems.append('read query count drift: recorded=%r items=%d'
                        % (section.get('count'), len(items)))
    if len(items) != EXPECTED_READ_COUNT:
        problems.append('read query count drift: items=%d derived=%d'
                        % (len(items), EXPECTED_READ_COUNT))
    if section.get('source') != FSM_PATH + '#/queries':
        problems.append('point query source drift')
    if section.get('profile_revision') != READ_MODEL_REVISION:
        problems.append('point query profile revision drift')
    if section.get('method') != 'POST':
        problems.append('point query method drift')
    if section.get('path') != LOCAL_CALL_PATH:
        problems.append('point query path drift')
    if section.get('grants') != READ_MODEL_GRANT:
        for name in expected_names:
            problems.append('local-call grant promotion refused: ' + name)
    if section.get('status') != READ_MODEL_STATUS:
        for name in expected_names:
            problems.append('semantic hold promotion refused: ' + name)

    recorded = [item.get('name') if isinstance(item, dict) else None
                for item in items]
    for name in expected_names:
        if name not in recorded:
            problems.append('missing point query: ' + name)
    for name in recorded:
        if name not in expected_names:
            problems.append('unexpected point query: ' + str(name))
    if recorded != expected_names and set(recorded) == set(expected_names):
        problems.append('point query order drift')
    for name in recorded:
        if name in OWNER_DECIDED_NOT_BOUND or name in PRODUCT_SCREEN_NEEDS:
            problems.append('not-bound fallback or substitute refused: '
                            + str(name))
    return expected_names


def _check_resale_routes(record, derived, problems):
    section = record.get('resale_routes') or {}
    expected = derived['routes']
    expected_names = [route['query'] for route in expected]
    items = section.get('items')
    if not isinstance(items, list):
        problems.append('resale route items are not a list')
        items = []
    if section.get('count') != EXPECTED_ROUTE_COUNT:
        problems.append('resale route count drift: recorded=%r derived=%d'
                        % (section.get('count'), EXPECTED_ROUTE_COUNT))
    if section.get('count') != len(items):
        problems.append('resale route count drift: recorded=%r items=%d'
                        % (section.get('count'), len(items)))
    if len(expected) != EXPECTED_ROUTE_COUNT:
        problems.append('resale route count drift: derived=%d'
                        % len(expected))
    if section.get('source') != LIVE_GATE_PATH + '#/paths':
        problems.append('resale route source drift')
    if section.get('profile_revision') != RESALE_REVISION:
        problems.append('resale route profile revision drift')
    if section.get('grant') != RESALE_GRANT:
        for name in expected_names:
            problems.append('resale route grant promotion refused: ' + name)
    if section.get('status') != RESALE_STATUS:
        for name in expected_names:
            problems.append('resale route status promotion refused: ' + name)

    expected_by_name = {route['query']: route for route in expected}
    recorded = []
    for item in items:
        if not isinstance(item, dict):
            problems.append('resale route entry is not an object')
            continue
        name = item.get('query')
        recorded.append(name)
        if name in OWNER_DECIDED_NOT_BOUND or name in PRODUCT_SCREEN_NEEDS:
            problems.append('not-bound fallback or substitute refused: '
                            + str(name))
            continue
        if name not in expected_by_name:
            problems.append('unexpected resale route: ' + str(name))
            continue
        route = expected_by_name[name]
        if item.get('method') != route['method']:
            problems.append('resale route method drift: ' + str(name))
        if item.get('path') != route['path']:
            problems.append('resale route path drift: ' + str(name))
    for name in expected_names:
        if name not in recorded:
            problems.append('missing resale route: ' + name)
    if recorded != expected_names and set(recorded) == set(expected_names):
        problems.append('resale route order drift')
    return expected_names


def _check_not_bound(record, problems):
    section = record.get('not_bound')
    if not isinstance(section, dict):
        problems.append('not-bound section is not an object')
        return set()
    if section.get('fallback_allowed') is not False:
        problems.append('not-bound fallback or substitute refused')
    names = set()

    owner_rows = section.get('owner_decided')
    if not isinstance(owner_rows, list):
        problems.append('not-bound owner_decided items are not a list')
        owner_rows = []
    recorded = []
    for item in owner_rows:
        if not isinstance(item, dict):
            problems.append('not-bound owner_decided entry is not an object')
            continue
        name = item.get('name')
        recorded.append(name)
        if name not in OWNER_DECIDED_NOT_BOUND:
            problems.append('unexpected not-bound name: ' + str(name))
            continue
        names.add(name)
        if item.get('status') != 'NOT_BOUND':
            problems.append('not-bound promotion refused: ' + name)
        if item.get('owner') != 'Astra':
            problems.append('not-bound owner drift: ' + name)
        for key in NOT_BOUND_FORBIDDEN_KEYS:
            if key in item:
                problems.append('not-bound fallback or substitute refused: '
                                + name)
                break
    for name in OWNER_DECIDED_NOT_BOUND:
        if name not in recorded:
            problems.append('missing not-bound name: ' + name)

    product_rows = section.get('product_reads')
    if not isinstance(product_rows, list):
        problems.append('not-bound product_reads are not a list')
        product_rows = []
    recorded_products = []
    for item in product_rows:
        if not isinstance(item, dict):
            problems.append('not-bound product read entry is not an object')
            continue
        need = item.get('screen_need')
        recorded_products.append(need)
        if need not in PRODUCT_SCREEN_NEEDS:
            problems.append('unexpected product read: ' + str(need))
            continue
        names.add(need)
        if item.get('status') != 'NOT_BOUND':
            problems.append('not-bound promotion refused: ' + str(need))
        if item.get('owner') != 'Product/Protocol':
            problems.append('product read owner drift: ' + str(need))
        for key in NOT_BOUND_FORBIDDEN_KEYS:
            if key in item:
                problems.append('not-bound fallback or substitute refused: '
                                + str(need))
                break
    for need in PRODUCT_SCREEN_NEEDS:
        if need not in recorded_products:
            problems.append('missing product read: ' + need)
    return names


def _check_profiles(record, artifacts, by_id, problems):
    profiles = record.get('profiles')
    if not isinstance(profiles, list) or not profiles:
        problems.append('profiles are missing')
        return {}
    by_revision = {}
    for entry in profiles:
        if not isinstance(entry, dict):
            problems.append('profile entry is not an object')
            continue
        revision = entry.get('profile_revision')
        if not isinstance(revision, str) or not revision:
            problems.append('profile revision missing')
            continue
        if revision in by_revision:
            problems.append('duplicate profile: ' + revision)
        by_revision[revision] = entry
    if set(by_revision) != set(PROFILE_EXPECTATIONS):
        for revision in sorted(set(PROFILE_EXPECTATIONS) - set(by_revision)):
            problems.append('missing profile: ' + revision)
        for revision in sorted(set(by_revision) - set(PROFILE_EXPECTATIONS)):
            problems.append('unexpected profile: ' + revision)

    resolved = {}
    for revision, expected in PROFILE_EXPECTATIONS.items():
        entry = by_revision.get(revision)
        if entry is None:
            continue
        profile_path, profile_bytes = _artifact_bytes(
            record, by_id, artifacts, entry.get('profile'), problems,
            'profile ' + revision)
        manifest_path, manifest_bytes = _artifact_bytes(
            record, by_id, artifacts, entry.get('manifest'), problems,
            'manifest ' + revision)
        sidecar_path, sidecar_bytes = _artifact_bytes(
            record, by_id, artifacts, entry.get('sidecar'), problems,
            'sidecar ' + revision)
        gate_path, gate_bytes = _artifact_bytes(
            record, by_id, artifacts, entry.get('integration_gate_input'),
            problems, 'gate input ' + revision)
        if None in (profile_path, manifest_path, sidecar_path, gate_path):
            continue

        if profile_path != expected['profile_path']:
            problems.append('profile path drift: ' + revision)
        if manifest_path != expected['manifest_path']:
            problems.append('manifest swap refused: ' + revision)
        if sidecar_path != expected['sidecar_path']:
            problems.append('manifest sidecar drift: ' + revision)
        if gate_path != expected['gate_input_path']:
            problems.append('integration gate input drift: ' + revision)

        try:
            profile = _json(profile_bytes)
            manifest = _json(manifest_bytes)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            problems.append('profile or manifest unreadable: %s (%s)'
                            % (revision, type(exc).__name__))
            continue

        def need(condition, message):
            if not condition:
                problems.append(message)

        if entry.get('profile_kind') != 'SEMANTIC_CONFORMANCE':
            problems.append('profile kind drift: ' + revision)
        if entry.get('grants') != expected['grants']:
            problems.append('profile grants drift: ' + revision)
        if entry.get('status') != expected['status']:
            problems.append('profile status promotion refused: ' + revision)
        if profile.get('profile_revision') != revision:
            problems.append('profile revision drift: ' + revision)
        if profile.get('profile_kind') != 'SEMANTIC_CONFORMANCE':
            problems.append('profile kind drift: ' + revision)
        if profile.get('grants') != expected['grants']:
            problems.append('profile grants drift: ' + revision)
        if manifest.get('profile_revision') != revision:
            problems.append('manifest swap refused: ' + revision)
        if manifest.get('profile_kind') != 'SEMANTIC_CONFORMANCE':
            problems.append('manifest profile kind drift: ' + revision)
        if manifest.get('profile_sha256') != sha256_bytes(profile_bytes):
            problems.append('manifest profile digest drift: ' + revision)
        if manifest.get('manifest_schema_version') != profile.get(
                'manifest_schema_version'):
            problems.append('manifest schema version drift: ' + revision)
        if sidecar_bytes.decode('ascii', 'replace').strip() != \
                sha256_bytes(manifest_bytes):
            problems.append('manifest sidecar drift: ' + revision)

        contract = manifest.get('contract') or {}
        contract_only = contract.get('contract_only') or {}
        gate_pin = contract.get('integration_gate') or {}
        need(contract_only.get('path') == CONTRACT_ONLY_PATH
             and contract_only.get('sha256')
             == sha256_bytes(artifacts[CONTRACT_ONLY_PATH])
             and contract_only.get('gitBlob')
             == git_blob_id(artifacts[CONTRACT_ONLY_PATH]),
             'manifest contract-only pin mismatch: ' + revision)
        need(gate_pin.get('path') == LIVE_GATE_PATH
             and gate_pin.get('sha256') == sha256_bytes(gate_bytes)
             and gate_pin.get('gitBlob') == git_blob_id(gate_bytes),
             'integration gate input drift: ' + revision)

        generator = manifest.get('generator') or {}
        need(generator.get('path') == GENERATOR_PATH
             and generator.get('sha256')
             == sha256_bytes(artifacts[GENERATOR_PATH]),
             'manifest generator pin mismatch: ' + revision)
        sdk_output = manifest.get('sdk_output') or {}
        need(sdk_output.get('path') == CATALOGUE_PATH
             and sdk_output.get('sha256')
             == sha256_bytes(artifacts[CATALOGUE_PATH]),
             'manifest sdk output pin mismatch: ' + revision)
        references = manifest.get('source_references') or {}
        extension = references.get('extension_profile') or {}
        need(extension.get('path') == FSM_PATH
             and extension.get('sha256') == sha256_bytes(artifacts[FSM_PATH])
             and extension.get('gitBlob') == git_blob_id(artifacts[FSM_PATH]),
             'manifest extension pin mismatch: ' + revision)
        need(references.get('fixture_profile') == CORE_SOURCE_PATH,
             'manifest fixture profile drift: ' + revision)

        catalogue = profile.get('catalogue') or {}
        need(catalogue.get('openapi_path') == CONTRACT_ONLY_PATH
             and catalogue.get('openapi_sha256')
             == sha256_bytes(artifacts[CONTRACT_ONLY_PATH]),
             'profile catalogue binding drift: ' + revision)
        try:
            command_set, digests = _canonical_digests(
                artifacts[CONTRACT_ONLY_PATH])
        except (KeyError, ValueError, json.JSONDecodeError):
            problems.append('profile catalogue unreadable: ' + revision)
            command_set, digests = None, {}
        if command_set is not None:
            need(catalogue.get('command_set_sha256') == command_set,
                 'profile command set drift: ' + revision)
        recorded_digests = catalogue.get('schema_digests') or {}
        if set(recorded_digests) != set(digests):
            problems.append('profile schema digest map drift: ' + revision)
        for name, digest in digests.items():
            if recorded_digests.get(name) != digest:
                problems.append('profile schema digest drift: %s (%s)'
                                % (name, revision))

        vector_ids = entry.get('vectors')
        if not isinstance(vector_ids, list):
            problems.append('profile vector list missing: ' + revision)
            vector_ids = []
        vector_paths = {}
        for artifact_id in vector_ids:
            path, data = _artifact_bytes(record, by_id, artifacts, artifact_id,
                                         problems,
                                         'vector ' + revision)
            if path is not None:
                vector_paths[path] = sha256_bytes(data)
        profile_vectors = profile.get('vectors') or []
        profile_by_path = {
            item.get('path'): item.get('sha256')
            for item in profile_vectors if isinstance(item, dict)
        }
        if set(profile_by_path) != set(vector_paths):
            problems.append('profile vector list drift: ' + revision)
        for path, digest in vector_paths.items():
            if profile_by_path.get(path) != digest:
                problems.append('profile vector pin mismatch: %s (%s)'
                                % (path, revision))
        manifest_vectors = manifest.get('vectors') or []
        manifest_by_path = {
            item.get('path'): item.get('sha256')
            for item in manifest_vectors if isinstance(item, dict)
        }
        if set(manifest_by_path) != set(vector_paths):
            problems.append('manifest vector list drift: ' + revision)
        for path, digest in vector_paths.items():
            if manifest_by_path.get(path) != digest:
                problems.append('manifest vector pin mismatch: %s (%s)'
                                % (path, revision))

        resolved[revision] = {
            'profile': profile,
            'manifest': manifest,
            'profile_path': profile_path,
            'manifest_path': manifest_path,
            'sidecar_path': sidecar_path,
            'gate_path': gate_path,
            'gate_bytes': gate_bytes,
            'manifest_sha256': sha256_bytes(manifest_bytes),
            'profile_sha256': sha256_bytes(profile_bytes),
            'vector_paths': vector_paths,
        }

    return resolved


def _transport_profiles(transport, problems):
    rows = transport.get('profiles')
    if not isinstance(rows, list):
        problems.append('transport index profiles are not a list')
        return {}
    by_revision = {}
    for item in rows:
        if not isinstance(item, dict):
            problems.append('transport index profile entry is not an object')
            continue
        revision = item.get('profile_revision')
        if not isinstance(revision, str) or not revision:
            problems.append('transport index profile revision missing')
            continue
        if revision in by_revision:
            problems.append('transport index profile duplicate: ' + revision)
        by_revision[revision] = item
    for revision in PROFILE_EXPECTATIONS:
        if revision not in by_revision:
            problems.append('transport index profile missing: ' + revision)
    for revision in set(by_revision) - set(PROFILE_EXPECTATIONS):
        problems.append('transport index unexpected profile: ' + revision)
    return by_revision


def _check_transport(record, transport, resolved, point_names, route_names,
                     not_bound_names, problems):
    profiles = _transport_profiles(transport, problems)
    for revision, expected in PROFILE_EXPECTATIONS.items():
        row = profiles.get(revision)
        runtime = resolved.get(revision)
        if row is None or runtime is None:
            continue
        if row.get('manifest_path') != expected['manifest_path']:
            problems.append('transport index manifest swap refused: ' + revision)
        if row.get('manifest_sha256') != runtime['manifest_sha256']:
            problems.append('transport index manifest sha256 drift: ' + revision)
        if row.get('profile_path') != expected['profile_path']:
            problems.append('transport index profile path drift: ' + revision)
        if row.get('integration_gate_input') != expected['gate_input_path']:
            problems.append('transport index integration gate input drift: '
                            + revision)
        if row.get('grants') != expected['grants']:
            problems.append('transport index grants drift: ' + revision)
        if revision == READ_MODEL_REVISION:
            if row.get('semanticConsumerStatus') != READ_MODEL_STATUS:
                problems.append(
                    'transport index semantic status promotion refused')

    bindings = transport.get('bindings')
    if not isinstance(bindings, list):
        problems.append('transport index bindings are not a list')
        bindings = []
    by_key = {}
    for item in bindings:
        if not isinstance(item, dict):
            problems.append('transport binding entry is not an object')
            continue
        query = item.get('query')
        path = item.get('path')
        if not isinstance(query, str) or not query:
            problems.append('transport binding query missing')
            continue
        if not isinstance(path, str) or not path:
            problems.append('transport binding path missing: ' + query)
            continue
        by_key.setdefault((query, path), []).append(item)

    expected = {}
    for name in point_names:
        expected[(name, LOCAL_CALL_PATH)] = {
            'method': 'POST',
            'grants': READ_MODEL_GRANT,
            'revision': READ_MODEL_REVISION,
        }
    for name in route_names:
        expected[(name, READ_ROUTE_PREFIX + name)] = {
            'method': 'POST',
            'grants': RESALE_GRANT,
            'revision': RESALE_REVISION,
        }

    for (name, path), spec in expected.items():
        rows = by_key.get((name, path)) or []
        if not rows:
            problems.append('missing transport binding: ' + name)
            continue
        if len(rows) > 1:
            problems.append('duplicate transport binding: ' + name)
        row = rows[0]
        if row.get('method') != spec['method']:
            problems.append('transport binding method drift: ' + name)
        if row.get('grants') != spec['grants']:
            if spec['grants'] == READ_MODEL_GRANT:
                problems.append('local-call grant promotion refused: ' + name)
            else:
                problems.append('resale route grant promotion refused: ' + name)
        runtime = resolved.get(spec['revision'])
        if runtime is not None and \
                row.get('manifest_sha256') != runtime['manifest_sha256']:
            problems.append('transport binding manifest drift: ' + name)

    for (name, path) in by_key:
        if (name, path) in expected:
            continue
        if name in not_bound_names or name in OWNER_DECIDED_NOT_BOUND \
                or name in PRODUCT_SCREEN_NEEDS:
            problems.append('not-bound fallback or substitute refused: ' + name)
        elif path.startswith(READ_ROUTE_PREFIX):
            problems.append('unexpected resale route: ' + name)
        else:
            problems.append('unexpected transport binding: ' + name)

    pending = transport.get('pending_product_reads')
    if not isinstance(pending, list):
        problems.append('transport index pending_product_reads is not a list')
        pending = []
    pending_names = []
    for item in pending:
        if not isinstance(item, dict):
            problems.append('transport index pending product read is not an object')
            continue
        need = item.get('screen_need')
        pending_names.append(need)
        if item.get('status') != 'NOT_BOUND':
            problems.append('transport index pending read promotion refused: '
                            + str(need))
    if set(pending_names) != set(PRODUCT_SCREEN_NEEDS):
        problems.append('transport index pending product reads drift')


def _check_coverage(record, coverage, point_names, route_names, problems):
    if not isinstance(coverage, dict):
        problems.append('read name coverage is not an object')
        return
    rows = coverage.get('owner_decided_reads')
    if not isinstance(rows, list):
        problems.append('read name coverage owner_decided_reads is not a list')
        rows = []
    by_name = {}
    for item in rows:
        if not isinstance(item, dict):
            problems.append('read name coverage entry is not an object')
            continue
        name = item.get('name')
        if not isinstance(name, str) or not name:
            problems.append('read name coverage name missing')
            continue
        if name in by_name:
            problems.append('read name coverage duplicate: ' + name)
        by_name[name] = item
    expected_names = set(point_names) | set(OWNER_DECIDED_NOT_BOUND) | {
        'list_open_listings'}
    if set(by_name) != expected_names:
        problems.append('read name coverage owner_decided drift')

    for name in point_names:
        row = by_name.get(name)
        if row is None:
            problems.append('read name coverage binding drift: ' + name)
            continue
        binding = row.get('binding') or {}
        if row.get('status') != 'BOUND' \
                or binding.get('profile_revision') != READ_MODEL_REVISION \
                or binding.get('method') != 'POST' \
                or binding.get('path') != LOCAL_CALL_PATH \
                or binding.get('query') != name \
                or binding.get('grants') != READ_MODEL_GRANT:
            problems.append('read name coverage binding drift: ' + name)

    listing = by_name.get('list_open_listings')
    if listing is not None:
        binding = listing.get('binding') or {}
        if listing.get('status') != 'BOUND' \
                or binding.get('profile_revision') != RESALE_REVISION \
                or binding.get('path') != READ_ROUTE_PREFIX + 'list_open_listings' \
                or binding.get('grants') != RESALE_GRANT:
            problems.append('read name coverage binding drift: list_open_listings')

    for name in OWNER_DECIDED_NOT_BOUND:
        row = by_name.get(name)
        if row is None:
            problems.append('read name coverage not-bound promotion: ' + name)
            continue
        if row.get('status') != 'NOT_BOUND':
            problems.append('read name coverage not-bound promotion: ' + name)
        if row.get('owner') != 'Astra':
            problems.append('read name coverage not-bound owner drift: ' + name)
        if 'binding' in row or any(key in row for key in NOT_BOUND_FORBIDDEN_KEYS):
            problems.append('not-bound fallback or substitute refused: ' + name)

    product_rows = coverage.get('product_reads')
    if not isinstance(product_rows, list):
        problems.append('read name coverage product_reads is not a list')
        product_rows = []
    product_by_need = {}
    for item in product_rows:
        if not isinstance(item, dict):
            problems.append('read name coverage product read is not an object')
            continue
        product_by_need[item.get('screen_need')] = item
    if set(product_by_need) != set(PRODUCT_SCREEN_NEEDS):
        problems.append('read name coverage product read drift')
    for need, row in product_by_need.items():
        if row.get('status') != 'NOT_BOUND':
            problems.append('read name coverage not-bound promotion: '
                            + str(need))
        if row.get('owner') != 'Product/Protocol':
            problems.append('read name coverage product owner drift: '
                            + str(need))
        if any(key in row for key in NOT_BOUND_FORBIDDEN_KEYS):
            problems.append('not-bound fallback or substitute refused: '
                            + str(need))

    owner_total = set(by_name)
    expected_owner_total = set(point_names) | set(OWNER_DECIDED_NOT_BOUND) | {
        'list_open_listings'}
    bound = {name for name in owner_total
             if (by_name.get(name) or {}).get('status') == 'BOUND'}
    not_bound = {name for name in owner_total
                 if (by_name.get(name) or {}).get('status') == 'NOT_BOUND'}
    product_not_bound = {
        need for need, row in product_by_need.items()
        if row.get('status') == 'NOT_BOUND'}
    summary = coverage.get('summary') or {}
    if owner_total != expected_owner_total \
            or summary.get('owner_decided_total') != len(expected_owner_total) \
            or summary.get('bound') != EXPECTED_READ_COUNT + 1 \
            or summary.get('not_bound') != len(OWNER_DECIDED_NOT_BOUND) \
            or summary.get('product_reads_total') != len(PRODUCT_SCREEN_NEEDS) \
            or summary.get('product_reads_not_bound') \
            != len(PRODUCT_SCREEN_NEEDS) \
            or len(bound) != EXPECTED_READ_COUNT + 1 \
            or len(not_bound) != len(OWNER_DECIDED_NOT_BOUND) \
            or product_not_bound != set(PRODUCT_SCREEN_NEEDS):
        problems.append('read name coverage summary drift')

    outside = coverage.get('outside_owner_decided_reads')
    if not isinstance(outside, list):
        problems.append('read name coverage outside reads is not a list')
        outside = []
    outside_names = [item.get('name') for item in outside
                     if isinstance(item, dict)]
    if ROUTE_OUTSIDE_OWNER_DECIDED not in outside_names:
        problems.append('read name coverage outside route missing')
    for name in outside_names:
        if name in expected_owner_total:
            problems.append('read name coverage outside/owner-decision overlap: '
                            + str(name))


def _check_historical(record, artifacts, derived, problems):
    entry = record.get('historical') or {}
    try:
        historical = _json(artifacts[
            'docs/status/PRODUCER_QUALIFICATION_TUPLE_V1.json'])
    except (KeyError, UnicodeDecodeError, json.JSONDecodeError):
        problems.append('historical producer tuple is unreadable')
        return
    commands = historical.get('commands') or {}
    read_queries = historical.get('read_queries') or {}
    if entry.get('artifact') != 'historical_producer_tuple':
        problems.append('historical record artifact reference drift')
    if entry.get('actionCount') != HISTORICAL_ACTION_COUNT \
            or commands.get('count') != HISTORICAL_ACTION_COUNT:
        problems.append('historical record drift: action count')
    if entry.get('coreCommandCount') != EXPECTED_CORE_COUNT \
            or commands.get('coreCount') != EXPECTED_CORE_COUNT:
        problems.append('historical record drift: core count')
    if entry.get('fsmCommandCount') != EXPECTED_FSM_COUNT \
            or commands.get('fsmCount') != EXPECTED_FSM_COUNT:
        problems.append('historical record drift: fsm count')
    if entry.get('readQueryCount') != HISTORICAL_READ_COUNT \
            or read_queries.get('count') != HISTORICAL_READ_COUNT:
        problems.append('historical record drift: read query count')
    for item in read_queries.get('items') or []:
        if isinstance(item, dict) and item.get('status') != 'NOT_BOUND':
            problems.append('historical record drift: read query status')
            break

    delta = entry.get('delta') or {}
    live_total = derived['total']
    expected_delta = live_total - HISTORICAL_ACTION_COUNT
    if delta.get('actionsAdded') != expected_delta:
        problems.append('historical delta drift: actionsAdded')
    if delta.get('pointQueriesAdded') != EXPECTED_READ_COUNT:
        problems.append('historical delta drift: pointQueriesAdded')
    if delta.get('resaleRoutesAdded') != EXPECTED_ROUTE_COUNT:
        problems.append('historical delta drift: resaleRoutesAdded')
    if delta.get('coreCommandsAdded') != 0:
        problems.append('historical delta drift: coreCommandsAdded')
    if delta.get('fsmCommandsAdded') != 0:
        problems.append('historical delta drift: fsmCommandsAdded')


def _check_sd1(record, present, problems):
    sd1 = record.get('sd1') or {}
    if sd1.get('id') != 'SD1':
        problems.append('SD1 id drift')
    if sd1.get('owner') != 'User':
        problems.append('SD1 owner is not User')
    if sd1.get('status') != 'OPEN':
        problems.append('SD1 status is not OPEN')
    if sd1.get('record') != SD1_RECORD:
        problems.append('SD1 record path drift')
    if sd1.get('contract') != SD1_CONTRACT:
        problems.append('SD1 contract path drift')
    if sd1.get('record') not in present:
        problems.append('SD1 record does not exist')
    if sd1.get('contract') not in present:
        problems.append('SD1 contract does not exist')
    for key in SD1_FORBIDDEN_KEYS:
        if key in sd1:
            problems.append('SD1 records a forbidden resolution field: ' + key)


def _check_non_claims(record, problems):
    non_claims = record.get('non_claims') or []
    if not isinstance(non_claims, list):
        problems.append('non_claims is not a list')
        non_claims = []
    for claim in REQUIRED_NON_CLAIMS:
        if claim not in non_claims:
            problems.append('missing non-claim: ' + claim)


def validate(record, artifacts, present):
    """Return identity problems for the supplied record and artifact bytes.

    ``artifacts`` maps recorded path -> bytes; ``present`` is the set of
    recorded non-artifact paths that exist. No file I/O happens here.
    """
    problems = []
    _check_meta(record, problems)
    records = record.get('artifacts')
    if not isinstance(records, list) or not records:
        problems.append('artifacts are missing')
        records = []
    by_id, _by_path = _artifact_index(records, problems)
    for artifact_id in sorted(REQUIRED_ARTIFACT_IDS):
        if artifact_id not in by_id:
            problems.append('missing artifact id: ' + artifact_id)
    _check_artifact_digests(records, artifacts, problems)
    _check_basis(record, by_id, problems)

    derived = _check_catalogue(record, artifacts, by_id, problems)
    if derived is None:
        return problems

    point_names = _check_point_queries(record, derived, problems)
    route_names = _check_resale_routes(record, derived, problems)
    not_bound_names = _check_not_bound(record, problems)
    resolved = _check_profiles(record, artifacts, by_id, problems)

    transport_bytes = artifacts.get(TRANSPORT_INDEX_PATH)
    coverage_bytes = artifacts.get(READ_NAME_COVERAGE_PATH)
    transport = None
    coverage = None
    try:
        transport = _json(transport_bytes) if transport_bytes is not None else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        problems.append('transport index is unreadable')
    try:
        coverage = _json(coverage_bytes) if coverage_bytes is not None else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        problems.append('read name coverage is unreadable')
    if transport is not None:
        _check_transport(record, transport, resolved, point_names, route_names,
                         not_bound_names, problems)
    if coverage is not None:
        _check_coverage(record, coverage, point_names, route_names, problems)

    _check_historical(record, artifacts, derived, problems)

    if record.get('external_consumer_acceptance') != 'UNVERIFIED':
        problems.append('external consumer acceptance is not UNVERIFIED')
    _check_sd1(record, present, problems)
    _check_non_claims(record, problems)
    return problems


def _catalogue_cross_check(artifacts):
    """Reuse the released catalogue helper as an independent command-set check."""
    problems = []
    try:
        catalogue = load_catalogue(ROOT)
    except Exception as exc:  # noqa: BLE001 - refuse closed on any helper error
        return ['catalogue refused: ' + type(exc).__name__]
    try:
        core = _json(artifacts[CORE_SOURCE_PATH])
        fsm = _json(artifacts[FSM_PATH])
    except (KeyError, UnicodeDecodeError, json.JSONDecodeError):
        return ['catalogue cross-check cannot read pinned bytes']
    if catalogue.core_names != list(core.get('commands') or {}):
        problems.append('load_catalogue core command cross-check drift')
    if catalogue.fsm_names != list(fsm.get('commands') or {}):
        problems.append('load_catalogue fsm command cross-check drift')
    if catalogue.read_names != list(fsm.get('queries') or {}):
        problems.append('load_catalogue read query cross-check drift')
    if catalogue.sha256 != sha256_bytes(artifacts[CORE_SOURCE_PATH]):
        problems.append('load_catalogue source digest cross-check drift')
    if catalogue.fsm.get('commands') != fsm.get('commands'):
        problems.append('load_catalogue fsm command surface cross-check drift')
    if catalogue.fsm.get('queries') != fsm.get('queries'):
        problems.append('load_catalogue fsm query surface cross-check drift')
    return problems


def self_test():
    root = ROOT
    try:
        record, _ = load_record(root)
        artifacts = load_artifacts(record, root)
        present = present_paths(root)
    except (OSError, json.JSONDecodeError) as exc:
        print('self-test: cannot read record: %s' % exc, file=sys.stderr)
        return 1
    problems = validate(record, artifacts, present)
    problems += _catalogue_cross_check(artifacts)
    if problems:
        print('self-test: unmodified record failed validation', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    original_record = copy.deepcopy(record)
    original_artifacts = dict(artifacts)
    original_present = set(present)

    def expect(label, mutated, expected, mutated_artifacts=None):
        actual = validate(mutated,
                          artifacts if mutated_artifacts is None
                          else mutated_artifacts, present)
        if not any(expected in item for item in actual):
            print('self-test: %s: missing diagnostic: %s' % (label, expected),
                  file=sys.stderr)
            print('self-test: actual diagnostics: %r' % actual,
                  file=sys.stderr)
            return False
        print('self-test: detected ' + label)
        return True

    def repin(changed_record, changed_artifacts, path, data):
        """Self-test only: keep byte-identity pins consistent for detached edits."""
        changed_artifacts[path] = data
        pin = next(row for row in changed_record['artifacts']
                   if row['path'] == path)
        pin['sha256'] = sha256_bytes(data)
        pin['gitBlob'] = git_blob_id(data)

    mutated = copy.deepcopy(record)
    pin = next(row for row in mutated['artifacts']
               if row['id'] == 'sdk_pin')
    pin['gitBlob'] = '0' * 40
    if not expect('mutated blob digest', mutated, 'gitBlob drift: sdk_pin'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['catalogue']['contract_only']['actionCount'] = 93
    if not expect('action count drift', mutated, 'command count drift'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['catalogue']['contract_only']['readCommandCount'] = 9
    if not expect('read count drift', mutated, 'command count drift'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['point_queries']['count'] = 9
    if not expect('point query count drift', mutated,
                  'read query count drift'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['resale_routes']['count'] = 5
    if not expect('resale route count drift', mutated,
                  'resale route count drift'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['point_queries']['status'] = 'BOUND'
    if not expect('semantic hold promotion', mutated,
                  'semantic hold promotion refused: get_show'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['point_queries']['grants'] = RESALE_GRANT
    if not expect('local-call grant promotion', mutated,
                  'local-call grant promotion refused: get_show'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['resale_routes']['grant'] = READ_MODEL_GRANT
    if not expect('resale route grant promotion', mutated,
                  'resale route grant promotion refused: list_open_listings'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['resale_routes']['items'].append({
        'query': 'list_shows',
        'method': 'POST',
        'path': READ_ROUTE_PREFIX + 'list_shows',
    })
    mutated['resale_routes']['count'] = len(mutated['resale_routes']['items'])
    if not expect('fallback route', mutated,
                  'not-bound fallback or substitute refused: list_shows'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['resale_routes']['items'].append({
        'query': 'get_booking',
        'method': 'POST',
        'path': READ_ROUTE_PREFIX + 'get_booking',
    })
    mutated['resale_routes']['count'] = len(mutated['resale_routes']['items'])
    if not expect('unexpected resale route', mutated,
                  'unexpected resale route: get_booking'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['not_bound']['owner_decided'][0]['status'] = 'BOUND'
    if not expect('not-bound promotion', mutated,
                  'not-bound promotion refused: list_shows'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['not_bound']['owner_decided'][0]['fallback'] = 'get_show'
    if not expect('not-bound fallback field', mutated,
                  'not-bound fallback or substitute refused: list_shows'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['not_bound']['product_reads'][0]['status'] = 'BOUND'
    if not expect('product read promotion', mutated,
                  'not-bound promotion refused: Product search'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['profiles'][0]['manifest'] = 'compat_manifest_resale'
    if not expect('manifest swap', mutated,
                  'manifest swap refused: read-model-reference-1'):
        return 1

    mutated = copy.deepcopy(record)
    changed_artifacts = dict(artifacts)
    path = READ_MODEL_SIDECAR_PATH
    repin(mutated, changed_artifacts, path,
          artifacts[path] + b'0\n')
    if not expect('manifest sidecar drift', mutated,
                  'manifest sidecar drift: read-model-reference-1',
                  changed_artifacts):
        return 1

    mutated = copy.deepcopy(record)
    changed_artifacts = dict(artifacts)
    path = ARCHIVED_GATE_INPUT_PATH
    repin(mutated, changed_artifacts, path, artifacts[path] + b'\n')
    if not expect('integration gate input drift', mutated,
                  'integration gate input drift: read-model-reference-1',
                  changed_artifacts):
        return 1

    mutated = copy.deepcopy(record)
    changed_artifacts = dict(artifacts)
    transport = _json(artifacts[TRANSPORT_INDEX_PATH])
    next(row for row in transport['profiles']
         if row['profile_revision'] == READ_MODEL_REVISION)[
             'semanticConsumerStatus'] = 'BOUND'
    repin(mutated, changed_artifacts, TRANSPORT_INDEX_PATH,
          json.dumps(transport).encode('utf-8'))
    if not expect('transport semantic promotion', mutated,
                  'transport index semantic status promotion refused',
                  changed_artifacts):
        return 1

    mutated = copy.deepcopy(record)
    changed_artifacts = dict(artifacts)
    transport = _json(artifacts[TRANSPORT_INDEX_PATH])
    next(row for row in transport['bindings']
         if row['query'] == 'get_show')['grants'] = 'BOUND'
    repin(mutated, changed_artifacts, TRANSPORT_INDEX_PATH,
          json.dumps(transport).encode('utf-8'))
    if not expect('transport local-call grant promotion', mutated,
                  'local-call grant promotion refused: get_show',
                  changed_artifacts):
        return 1

    mutated = copy.deepcopy(record)
    changed_artifacts = dict(artifacts)
    coverage = _json(artifacts[READ_NAME_COVERAGE_PATH])
    next(row for row in coverage['owner_decided_reads']
         if row['name'] == 'list_shows')['status'] = 'BOUND'
    repin(mutated, changed_artifacts, READ_NAME_COVERAGE_PATH,
          json.dumps(coverage).encode('utf-8'))
    if not expect('coverage not-bound promotion', mutated,
                  'read name coverage not-bound promotion: list_shows',
                  changed_artifacts):
        return 1

    mutated = copy.deepcopy(record)
    changed_artifacts = dict(artifacts)
    historical = _json(artifacts[
        'docs/status/PRODUCER_QUALIFICATION_TUPLE_V1.json'])
    historical['commands']['count'] = 83
    repin(mutated, changed_artifacts,
          'docs/status/PRODUCER_QUALIFICATION_TUPLE_V1.json',
          json.dumps(historical).encode('utf-8'))
    if not expect('historical action count drift', mutated,
                  'historical record drift: action count', changed_artifacts):
        return 1

    mutated = copy.deepcopy(record)
    mutated['external_consumer_acceptance'] = 'VERIFIED'
    if not expect('external acceptance change', mutated,
                  'external consumer acceptance is not UNVERIFIED'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['sd1']['status'] = 'CLOSED'
    if not expect('SD1 status change', mutated, 'SD1 status is not OPEN'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['sha256'] = '0' * 64
    if not expect('self-referential digest', mutated,
                  'record must not carry a self-referential digest'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['normative'] = True
    if not expect('normative claim', mutated,
                  'record must declare normative false'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['status_enum'] = [STATUS_ENUM[0], STATUS_ENUM[2]]
    if not expect('status enum drift', mutated, 'status enum drift'):
        return 1

    mutated = copy.deepcopy(record)
    mutated['non_claims'].remove(REQUIRED_NON_CLAIMS[0])
    if not expect('missing non-claim', mutated,
                  'missing non-claim: ' + REQUIRED_NON_CLAIMS[0]):
        return 1

    mutated = copy.deepcopy(record)
    mutated['point_queries']['items'][0]['name'] = 'get_unknown'
    if not expect('missing point query', mutated,
                  'missing point query: get_show'):
        return 1

    if record != original_record or artifacts != original_artifacts \
            or present != original_present:
        print('self-test: original inputs mutated by controls', file=sys.stderr)
        return 1
    problems = validate(record, artifacts, present)
    problems += _catalogue_cross_check(artifacts)
    if problems:
        print('self-test: original inputs failed after controls: %r'
              % problems, file=sys.stderr)
        return 1
    print('self-test: original inputs still pass after controls')
    print('self-test: pass')
    return 0


def main(argv):
    if '--self-test' in argv:
        return self_test()
    try:
        record, _ = load_record(ROOT)
        artifacts = load_artifacts(record, ROOT)
    except (OSError, json.JSONDecodeError) as exc:
        print('producer tuple delta check failed:', file=sys.stderr)
        print('- cannot read record/artifacts: %s' % exc, file=sys.stderr)
        return 1
    problems = validate(record, artifacts, present_paths(ROOT))
    problems += _catalogue_cross_check(artifacts)
    if problems:
        print('producer tuple delta check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    catalogue = record['catalogue']
    print('producer tuple delta identity ok: actions=%d core=%d fsm=%d '
          'point_queries=%d resale_routes=%d'
          % (catalogue['contract_only']['actionCount'],
             catalogue['contract_only']['coreCommandCount'],
             catalogue['contract_only']['fsmCommandCount'],
             record['point_queries']['count'],
             record['resale_routes']['count']))
    print('identity only; no semantic, production or consumer qualification')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
