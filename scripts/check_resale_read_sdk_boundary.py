#!/usr/bin/env python3
"""Check the non-normative SDK-boundary characterization for resale reads.

This is a read-only, standard-library-only checker.  It re-derives the six
dedicated resale read routes from the live integration-gate OpenAPI document
and the ten generated SDK read actions from ``sdk/generated/catalogue.ts``,
then refuses any consumer claim that a generated SDK action, a
``READ_COMMAND_MACHINES`` key, or a contract-only catalogue entry binds one of
the six routes.

The human-authored record
``docs/status/RESALE_READ_SDK_BOUNDARY_V1.json`` is a compared derived
snapshot, never an authority: it pins every source byte it names, and the
checker recomputes every pin and every derived set on each run.  The four
suffixes shared with the point-query catalogue (``get_listing``, ``get_right``,
``get_presentation``, ``get_settlement``) are resolved by transport tuple,
never by bare name: the local-call point query and the resale route are
distinct bindings, and only the local-call row is an SDK action.

The checker refuses, at minimum:

- a promotion of the recorded boundary beyond ``TRANSPORT_BOUND_ONLY``;
- any route row claimed as SDK-bound or as anything other than transport-only;
- an exclusive route name appearing as an SDK action or catalogue entry;
- a grant change on either published profile or the record;
- a ``NOT_BOUND`` substitution, rename, drop or add;
- source-pin drift, route-set drift or vector drift.

Exit status is 0 on agreement, 1 on diagnostics, and 2 on invalid arguments.
``--self-test`` mutates deep-copied live inputs in memory only, requires each
negative control to emit its specific diagnostic marker, and re-validates the
untouched originals at the end.
"""
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RECORD_PATH = 'docs/status/RESALE_READ_SDK_BOUNDARY_V1.json'
RECORD_DOC_PATH = 'docs/status/RESALE_READ_SDK_BOUNDARY_V1.md'
VECTOR_PATH = 'sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json'

GATE_PATH = 'docs/contracts/openapi/kix-protocol.integration-gate.openapi.json'
CONTRACT_ONLY_PATH = (
    'docs/contracts/openapi/kix-protocol.contract-only.openapi.json')
CATALOGUE_PATH = 'sdk/generated/catalogue.ts'
SDK_PIN_PATH = 'sdk/sdk-pin.json'
TRANSPORT_INDEX_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
READ_NAME_COVERAGE_PATH = 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json'
READ_MODEL_MANIFEST_PATH = (
    'sdk/compat/manifests/manifest.read-model-reference-1.json')
RESALE_MANIFEST_PATH = (
    'sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json')
READ_MODEL_PROFILE_PATH = (
    'sdk/compat/profiles/read-model-reference-1.profile.json')
RESALE_PROFILE_PATH = (
    'sdk/compat/profiles/commerce-resale-read-transport-1.profile.json')

SCHEMA_VERSION = 'kix-resale-read-sdk-boundary/1'
VECTOR_SCHEMA_VERSION = 'kix-resale-read-sdk-boundary-vector/1'
RECORD_KIND = 'NON_NORMATIVE_SDK_BOUNDARY_CHARACTERIZATION'
RECORD_DATE = '2026-12-09'
EXPECTED_TASK = 'plan-plan-producer-resale-read-sdk-boundary'
EXPECTED_DEPENDENCIES = [
    'plan-sdk-point-query-invocation-conformance',
    'plan-producer-resale-point-responses',
]

ROUTE_PREFIX = '/x-kix-contract-only/read/'
LOCAL_CALL_PATH = '/x-kix-contract-only/local-call'
READ_MODEL_REVISION = 'read-model-reference-1'
RESALE_REVISION = 'commerce-resale-read-transport-1'
EXPECTED_GRANTS = {
    READ_MODEL_REVISION: 'none',
    RESALE_REVISION: 'local fixture resale reads only',
}
READ_MODEL_SEMANTIC_STATUS = 'HOLD_SEMANTIC'
RECORDED_KIND = 'RECORDED_CHARACTERIZATION'
BOUNDARY_STATUS = 'TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION'
ROUTE_BOUNDARY = 'TRANSPORT_BOUND_ONLY'
READ_ACTION_SOURCE = 'sdk/generated/catalogue.ts READ_COMMAND_MACHINES'

EXPECTED_COUNTS = {
    'command_count': 94,
    'core_command_count': 40,
    'fsm_command_count': 44,
    'read_action_count': 10,
}
EXPECTED_ROUTE_COUNT = 6
EXPECTED_SHARED_NAMES = [
    'get_listing', 'get_right', 'get_presentation', 'get_settlement']
EXPECTED_EXCLUSIVE_NAMES = ['list_open_listings', 'get_operation_recovery']
EXPECTED_TRANSPORT_BINDING_COUNT = 16

SOURCE_PATHS = {
    'integration_gate_openapi': GATE_PATH,
    'contract_only_openapi': CONTRACT_ONLY_PATH,
    'generated_catalogue': CATALOGUE_PATH,
    'sdk_pin': SDK_PIN_PATH,
    'transport_index': TRANSPORT_INDEX_PATH,
    'read_name_coverage': READ_NAME_COVERAGE_PATH,
    'read_model_manifest': READ_MODEL_MANIFEST_PATH,
    'resale_manifest': RESALE_MANIFEST_PATH,
    'read_model_profile': READ_MODEL_PROFILE_PATH,
    'resale_profile': RESALE_PROFILE_PATH,
}
MANIFEST_PATHS = {
    'read_model': READ_MODEL_MANIFEST_PATH,
    'resale': RESALE_MANIFEST_PATH,
}
PROFILE_PATHS = {
    'read_model': READ_MODEL_PROFILE_PATH,
    'resale': RESALE_PROFILE_PATH,
}

TOP_KEYS = frozenset({
    'record_schema_version',
    'record_kind',
    'normative',
    'record_date',
    'basis',
    'sources',
    'sdk_catalogue',
    'resale_read_routes',
    'recorded_boundary',
    'sdk_boundary_invariants',
    'grants',
    'not_bound',
    'non_claims',
})
BASIS_KEYS = frozenset({
    'observed_origin_main',
    'base_commit',
    'task',
    'dependencies',
    'note',
})
PIN_KEYS = frozenset({'path', 'sha256', 'gitBlob'})
CATALOGUE_KEYS = frozenset({
    'command_count',
    'core_command_count',
    'fsm_command_count',
    'read_action_count',
    'read_actions',
    'read_action_source',
})
ROUTES_KEYS = frozenset({
    'route_prefix',
    'route_count',
    'transport_revision',
    'manifest_sha256',
    'grant',
    'routes',
})
ROUTE_KEYS = frozenset({
    'name',
    'path',
    'operation_id',
    'transport_only',
    'route_bound_by_sdk_action',
    'shared_name_with_point_query',
    'boundary',
})
BOUNDARY_KEYS = frozenset({
    'kind',
    'status',
    'generated_client_exposes_routes',
    'promotion',
    'rule',
})
INVARIANT_KEYS = frozenset({
    'read_action_set_equals_ten_point_queries',
    'no_resale_route_bound_by_sdk_action',
    'no_exclusive_route_name_is_catalogue_action',
    'no_resale_route_claimed_sdk_bound',
    'no_resale_route_in_contract_only_catalogue',
})
GRANT_KEYS = frozenset({
    READ_MODEL_REVISION,
    RESALE_REVISION,
    'read_model_semantic_status',
})
NOT_BOUND_KEYS = frozenset({
    'owner_decided_reads',
    'product_reads',
    'unchanged',
})
NOT_BOUND_ROW_KEYS = frozenset({'name', 'status', 'owner', 'blocker'})
PRODUCT_ROW_KEYS = frozenset({
    'screen_need', 'status', 'owner', 'blocker'})
VECTOR_TOP_KEYS = frozenset({
    'record_schema_version',
    'normative',
    'status_record',
    'integration_gate',
    'generated_catalogue',
    'transport_index',
    'route_prefix',
    'transport_revision',
    'manifest_sha256',
    'grant',
    'routes',
    'sdk_read_actions',
    'shared_names',
    'exclusive_names',
    'negative_claims',
    'non_claims',
})
VECTOR_ROUTE_KEYS = frozenset({
    'name',
    'path',
    'operation_id',
    'shared_name_with_point_query',
})
NEGATIVE_CLAIM_KEYS = frozenset({'id', 'claim', 'expected'})
EXPECTED_NEGATIVE_CLAIM_IDS = [
    'sdk-action-binds-resale-route',
    'read-command-machines-binds-resale-route',
    'contract-only-catalogue-entry-binds-resale-route',
    'exclusive-route-name-is-sdk-action',
]

SHA1_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def _is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _check_keys(obj, expected, label, problems):
    if not isinstance(obj, dict):
        problems.append('%s must be an object' % label)
        return False
    missing = sorted(expected - set(obj))
    extra = sorted(set(obj) - expected)
    if missing:
        problems.append('%s missing keys: %s' % (label, ', '.join(missing)))
    if extra:
        problems.append('%s unexpected keys: %s' % (label, ', '.join(extra)))
    return not missing and not extra


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_id(data):
    header = b'blob ' + str(len(data)).encode('ascii') + b'\0'
    return hashlib.sha1(header + data).hexdigest()


def _catalogue_block(text, name):
    match = re.search(
        r'export const %s = \{(.*?)\n\} as const;' % re.escape(name),
        text, re.S)
    if not match:
        raise ValueError('generated catalogue block missing: ' + name)
    return match.group(1)


def _catalogue_array(text, name):
    match = re.search(
        r'export const %s = \[(.*?)\] as const;' % re.escape(name),
        text, re.S)
    if not match:
        raise ValueError('generated catalogue array missing: ' + name)
    return match.group(1)


def parse_catalogue(text):
    """Parse the four generated declarations the boundary depends on."""
    commands = re.findall(r'"([^"]+)"', _catalogue_array(text, 'COMMANDS'))
    machines_block = _catalogue_block(text, 'READ_COMMAND_MACHINES')
    body_block = _catalogue_block(text, 'ACTION_BODY_MAP')
    pin = json.loads('{' + _catalogue_block(text, 'OPENAPI_PIN') + '}')
    return {
        'commands': commands,
        'read_actions': re.findall(
            r'^\s*"([^"]+)":', machines_block, re.M),
        'action_body_map': re.findall(
            r'^\s*"([^"]+)":', body_block, re.M),
        'pin': pin,
    }


def derive_routes(gate, problems):
    """Re-derive the dedicated resale read routes from the live gate bytes."""
    routes = []
    paths = gate.get('paths')
    if not isinstance(paths, dict):
        problems.append('route set drift: gate paths is not an object')
        return routes
    for path, operation in paths.items():
        if not isinstance(path, str) or not path.startswith(ROUTE_PREFIX):
            continue
        name = path[len(ROUTE_PREFIX):]
        post = operation.get('post') if isinstance(operation, dict) else None
        if not isinstance(post, dict):
            problems.append(
                'route set drift: %s has no POST operation' % path)
            continue
        operation_id = post.get('operationId')
        if operation_id != name:
            problems.append(
                'route set drift: operationId %r != route suffix %r'
                % (operation_id, name))
        routes.append({
            'name': name,
            'path': path,
            'operation_id': operation_id,
        })
    if len(routes) != EXPECTED_ROUTE_COUNT:
        problems.append(
            'route set drift: gate declares %d dedicated read routes, '
            'expected %d' % (len(routes), EXPECTED_ROUTE_COUNT))
    return routes


def _validate_basis(record, problems):
    basis = record.get('basis')
    _check_keys(basis, BASIS_KEYS, 'record.basis', problems)
    if not isinstance(basis, dict):
        return
    for key in ('observed_origin_main', 'base_commit'):
        value = basis.get(key)
        if not (isinstance(value, str) and SHA1_RE.fullmatch(value)):
            problems.append('basis %s is not a 40-hex commit: %r'
                            % (key, value))
    if basis.get('observed_origin_main') != basis.get('base_commit'):
        problems.append('basis observed_origin_main and base_commit differ')
    if basis.get('task') != EXPECTED_TASK:
        problems.append('basis task drift: %r' % (basis.get('task'),))
    if basis.get('dependencies') != EXPECTED_DEPENDENCIES:
        problems.append('basis dependencies drift')
    if not _is_nonempty_str(basis.get('note')):
        problems.append('basis note is empty')


def _validate_sources(record, raw, problems):
    sources = record.get('sources')
    if not _check_keys(sources, set(SOURCE_PATHS), 'record.sources',
                       problems):
        if not isinstance(sources, dict):
            return
    for key, expected_path in SOURCE_PATHS.items():
        pin = sources.get(key)
        if not isinstance(pin, dict):
            problems.append('record.sources.%s must be an object' % key)
            continue
        _check_keys(pin, PIN_KEYS, 'record.sources.%s' % key, problems)
        if pin.get('path') != expected_path:
            problems.append(
                'source pin drift: sources.%s path %r != %r'
                % (key, pin.get('path'), expected_path))
        data = raw.get(key)
        if data is None:
            problems.append('source pin drift: no live bytes for ' + key)
            continue
        if pin.get('sha256') != sha256_hex(data):
            problems.append('source pin drift: sources.%s sha256' % key)
        if pin.get('gitBlob') != git_blob_id(data):
            problems.append('source pin drift: sources.%s gitBlob' % key)


def _validate_catalogue(record, live, problems):
    catalogue = record.get('sdk_catalogue')
    _check_keys(catalogue, CATALOGUE_KEYS, 'record.sdk_catalogue', problems)
    if not isinstance(catalogue, dict):
        return
    generated = live['catalogue']
    pin = generated['pin']
    if catalogue.get('command_count') != len(generated['commands']):
        problems.append('catalogue count drift: command_count')
    if catalogue.get('core_command_count') != pin.get('coreCommandCount'):
        problems.append('catalogue count drift: core_command_count')
    if catalogue.get('fsm_command_count') != pin.get('fsmCommandCount'):
        problems.append('catalogue count drift: fsm_command_count')
    if catalogue.get('read_action_count') != len(generated['read_actions']):
        problems.append('catalogue count drift: read_action_count')
    for key, expected in EXPECTED_COUNTS.items():
        if catalogue.get(key) != expected:
            problems.append('catalogue count drift: %s != %d'
                            % (key, expected))
    if catalogue.get('read_actions') != generated['read_actions']:
        problems.append('catalogue read action drift')
    if catalogue.get('read_action_source') != READ_ACTION_SOURCE:
        problems.append('catalogue read action source drift')
    sdk_pin = live['sdk_pin']
    for record_key, pin_key in (
            ('command_count', 'commandCount'),
            ('core_command_count', 'coreCommandCount'),
            ('fsm_command_count', 'fsmCommandCount'),
            ('read_action_count', 'readCommandCount')):
        if sdk_pin.get(pin_key) != EXPECTED_COUNTS[record_key]:
            problems.append('sdk pin drift: ' + pin_key)


def _validate_routes(record, live, raw, problems):
    derived = derive_routes(live['gate'], problems)
    derived_names = [route['name'] for route in derived]
    actions = list(live['catalogue']['read_actions'])
    action_set = set(actions)
    command_set = set(live['catalogue']['commands'])
    body_set = set(live['catalogue']['action_body_map'])
    contract_only = live['contract_only']
    schemas = {}
    if isinstance(contract_only, dict):
        components = contract_only.get('components')
        if isinstance(components, dict) and isinstance(
                components.get('schemas'), dict):
            schemas = components['schemas']
    local_ops = []
    if isinstance(contract_only, dict) and isinstance(
            contract_only.get('x-kix-local-call-operations'), list):
        local_ops = contract_only['x-kix-local-call-operations']
    local_actions = {
        item.get('action') for item in local_ops if isinstance(item, dict)}
    contract_paths = set()
    if isinstance(contract_only, dict) and isinstance(
            contract_only.get('paths'), dict):
        contract_paths = set(contract_only['paths'])

    shared = [name for name in derived_names if name in action_set]
    exclusive = [name for name in derived_names if name not in action_set]
    if sorted(shared) != sorted(EXPECTED_SHARED_NAMES):
        problems.append(
            'route set drift: shared route/SDK names %s != %s'
            % (sorted(shared), sorted(EXPECTED_SHARED_NAMES)))
    if sorted(exclusive) != sorted(EXPECTED_EXCLUSIVE_NAMES):
        problems.append(
            'route set drift: exclusive route names %s != %s'
            % (sorted(exclusive), sorted(EXPECTED_EXCLUSIVE_NAMES)))

    # Only the four expected shared suffixes may appear in the SDK catalogue,
    # and only as the local-call point query. Every other route name is
    # transport-only by definition.
    for name in derived_names:
        if name in EXPECTED_SHARED_NAMES:
            continue
        if name in action_set or name in command_set or name in body_set:
            problems.append('route name is an SDK action: ' + name)
        if name in schemas or name in local_actions:
            problems.append('contract-only catalogue entry binds route: '
                            + name)
    for route in derived:
        if route['path'] in contract_paths:
            problems.append(
                'contract-only catalogue entry binds route path: '
                + route['path'])

    section = record.get('resale_read_routes')
    _check_keys(section, ROUTES_KEYS, 'record.resale_read_routes',
                problems)
    if not isinstance(section, dict):
        return
    resale_sha = sha256_hex(raw['resale_manifest'])
    if section.get('route_prefix') != ROUTE_PREFIX:
        problems.append('route prefix drift')
    if section.get('route_count') != EXPECTED_ROUTE_COUNT:
        problems.append('route set drift: route_count')
    if section.get('transport_revision') != RESALE_REVISION:
        problems.append('transport revision drift')
    if section.get('manifest_sha256') != resale_sha:
        problems.append('transport manifest drift')
    if section.get('grant') != EXPECTED_GRANTS[RESALE_REVISION]:
        problems.append('grant change refused: resale route section')

    rows = section.get('routes')
    if not isinstance(rows, list):
        problems.append('route set drift: record routes is not a list')
        return
    if len(rows) != len(derived):
        problems.append('route set drift: record has %d route rows, '
                        'derived %d' % (len(rows), len(derived)))
    record_names = [row.get('name') for row in rows
                    if isinstance(row, dict)]
    if record_names != derived_names:
        problems.append('route set drift: route names/order differ')
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            problems.append('route set drift: route row %d is not an object'
                            % index)
            continue
        _check_keys(row, ROUTE_KEYS, 'record.resale_read_routes.routes[%d]'
                    % index, problems)
        name = row.get('name')
        expected = next(
            (route for route in derived if route['name'] == name), None)
        if expected is None:
            problems.append('route set drift: unknown route %r' % (name,))
            continue
        if row.get('path') != expected['path']:
            problems.append('route set drift: %s path' % name)
        if row.get('operation_id') != expected['operation_id']:
            problems.append('route set drift: %s operationId' % name)
        if row.get('transport_only') is not True:
            problems.append('route transport_only drift: ' + str(name))
        if row.get('route_bound_by_sdk_action') is not False:
            problems.append('route claimed SDK-bound: ' + str(name))
        if row.get('shared_name_with_point_query') != (name in action_set):
            problems.append('route set drift: %s shared-name flag' % name)
        if row.get('boundary') != ROUTE_BOUNDARY:
            problems.append('route boundary drift: ' + str(name))


def _validate_transport_bindings(live, raw, problems):
    index = live['transport_index']
    bindings = index.get('bindings') if isinstance(index, dict) else None
    if not isinstance(bindings, list):
        problems.append('transport binding drift: bindings is not a list')
        return
    if len(bindings) != EXPECTED_TRANSPORT_BINDING_COUNT:
        problems.append(
            'transport binding drift: %d rows, expected %d'
            % (len(bindings), EXPECTED_TRANSPORT_BINDING_COUNT))
    resale_sha = sha256_hex(raw['resale_manifest'])
    read_model_sha = sha256_hex(raw['read_model_manifest'])
    actions = set(live['catalogue']['read_actions'])
    derived = derive_routes(live['gate'], [])
    grant = EXPECTED_GRANTS[RESALE_REVISION]
    for route in derived:
        name = route['name']
        path_rows = [row for row in bindings
                     if isinstance(row, dict) and row.get('path') == route[
                         'path']]
        if len(path_rows) != 1:
            problems.append('transport binding drift: %s has %d rows'
                            % (name, len(path_rows)))
        else:
            row = path_rows[0]
            if row.get('manifest_sha256') != resale_sha:
                problems.append('transport manifest drift: route ' + name)
            if row.get('query') != name:
                problems.append('transport binding drift: %s query' % name)
            if row.get('grants') != grant:
                problems.append('grant change refused: route ' + name)
        foreign = [row for row in bindings
                   if isinstance(row, dict)
                   and row.get('path') == route['path']
                   and row.get('manifest_sha256') != resale_sha]
        if foreign:
            problems.append('route path bound outside resale transport: '
                            + name)
        local_rows = [row for row in bindings
                      if isinstance(row, dict)
                      and row.get('path') == LOCAL_CALL_PATH
                      and row.get('query') == name]
        if name in actions:
            if len(local_rows) != 1:
                problems.append(
                    'SDK action route binding drift: %s local-call rows %d'
                    % (name, len(local_rows)))
            elif local_rows[0].get('manifest_sha256') != read_model_sha:
                problems.append(
                    'SDK action route binding drift: %s local manifest'
                    % name)
            name_rows = [row for row in bindings
                         if isinstance(row, dict)
                         and row.get('query') == name]
            if len(name_rows) != 2:
                problems.append(
                    'dual-tuple binding drift: %s has %d rows'
                    % (name, len(name_rows)))
        else:
            if local_rows:
                problems.append('route name is an SDK action: %s has a '
                                'local-call binding' % name)
            name_rows = [row for row in bindings
                         if isinstance(row, dict)
                         and row.get('query') == name]
            if len(name_rows) != 1:
                problems.append(
                    'transport binding drift: exclusive %s has %d rows'
                    % (name, len(name_rows)))

    profiles = index.get('profiles') if isinstance(index, dict) else None
    if not isinstance(profiles, list):
        problems.append('transport binding drift: profiles is not a list')
        return
    by_revision = {}
    for row in profiles:
        if isinstance(row, dict) and _is_nonempty_str(
                row.get('profile_revision')):
            by_revision.setdefault(row['profile_revision'], []).append(row)
    for revision in (READ_MODEL_REVISION, RESALE_REVISION):
        rows = by_revision.get(revision, [])
        if len(rows) != 1:
            problems.append('transport binding drift: %s profile rows %d'
                            % (revision, len(rows)))
            continue
        if rows[0].get('grants') != EXPECTED_GRANTS[revision]:
            problems.append('grant change refused: %s index profile'
                            % revision)
    read_model_profiles = by_revision.get(READ_MODEL_REVISION, [])
    if len(read_model_profiles) == 1 and read_model_profiles[0].get(
            'semanticConsumerStatus') != READ_MODEL_SEMANTIC_STATUS:
        problems.append('grant change refused: read-model semantic status')


def _validate_grants(record, live, problems):
    grants = record.get('grants')
    _check_keys(grants, GRANT_KEYS, 'record.grants', problems)
    if isinstance(grants, dict):
        for revision in (READ_MODEL_REVISION, RESALE_REVISION):
            if grants.get(revision) != EXPECTED_GRANTS[revision]:
                problems.append('grant change refused: record grants.%s'
                                % revision)
        if grants.get('read_model_semantic_status') != \
                READ_MODEL_SEMANTIC_STATUS:
            problems.append('grant change refused: record semantic status')
    for key, revision in (('read_model', READ_MODEL_REVISION),
                          ('resale', RESALE_REVISION)):
        profile = live['profiles'].get(key, {})
        if profile.get('grants') != EXPECTED_GRANTS[revision]:
            problems.append('grant change refused: %s profile' % key)


def _validate_boundary(record, problems):
    boundary = record.get('recorded_boundary')
    _check_keys(boundary, BOUNDARY_KEYS, 'record.recorded_boundary',
                problems)
    if not isinstance(boundary, dict):
        return
    if boundary.get('kind') != RECORDED_KIND:
        problems.append('boundary kind promotion refused')
    if boundary.get('status') != BOUNDARY_STATUS:
        problems.append('boundary status promotion refused')
    if boundary.get('generated_client_exposes_routes') is not False:
        problems.append('generated client exposes routes')
    if boundary.get('promotion') != 'REFUSED':
        problems.append('promotion refused')
    if not _is_nonempty_str(boundary.get('rule')):
        problems.append('boundary rule is empty')

    invariants = record.get('sdk_boundary_invariants')
    _check_keys(invariants, INVARIANT_KEYS,
                'record.sdk_boundary_invariants', problems)
    if isinstance(invariants, dict):
        for key in sorted(INVARIANT_KEYS):
            if invariants.get(key) is not True:
                problems.append('boundary invariant weakened: ' + key)


def _live_not_bound(coverage):
    owner_rows = []
    items = coverage.get('owner_decided_reads') if isinstance(
        coverage, dict) else None
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict) and item.get('status') == 'NOT_BOUND':
                owner_rows.append({
                    'name': item.get('name'),
                    'status': item.get('status'),
                    'owner': item.get('owner'),
                    'blocker': item.get('blocker'),
                })
    product_rows = []
    items = coverage.get('product_reads') if isinstance(
        coverage, dict) else None
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                product_rows.append({
                    'screen_need': item.get('screen_need'),
                    'status': item.get('status'),
                    'owner': item.get('owner'),
                    'blocker': item.get('blocker'),
                })
    return owner_rows, product_rows


def _validate_not_bound(record, live, problems):
    section = record.get('not_bound')
    _check_keys(section, NOT_BOUND_KEYS, 'record.not_bound', problems)
    if not isinstance(section, dict):
        return
    live_owner, live_product = _live_not_bound(live['coverage'])
    if section.get('unchanged') is not True:
        problems.append('NOT_BOUND substitution refused: unchanged flag')
    owner_rows = section.get('owner_decided_reads')
    if not isinstance(owner_rows, list):
        problems.append('NOT_BOUND substitution refused: owner_decided_reads')
        owner_rows = []
    for index, row in enumerate(owner_rows):
        if not isinstance(row, dict):
            problems.append('NOT_BOUND substitution refused: row %d' % index)
            continue
        _check_keys(row, NOT_BOUND_ROW_KEYS,
                    'record.not_bound.owner_decided_reads[%d]' % index,
                    problems)
        if row.get('status') != 'NOT_BOUND':
            problems.append('NOT_BOUND substitution refused: promotion of %r'
                            % (row.get('name'),))
    if owner_rows != live_owner:
        problems.append('NOT_BOUND substitution refused: owner_decided_reads '
                        'rename/drop/add')
    product_rows = section.get('product_reads')
    if not isinstance(product_rows, list):
        problems.append('NOT_BOUND substitution refused: product_reads')
        product_rows = []
    for index, row in enumerate(product_rows):
        if not isinstance(row, dict):
            problems.append('NOT_BOUND substitution refused: product %d'
                            % index)
            continue
        _check_keys(row, PRODUCT_ROW_KEYS,
                    'record.not_bound.product_reads[%d]' % index, problems)
        if row.get('status') != 'NOT_BOUND':
            problems.append('NOT_BOUND substitution refused: product '
                            'promotion of %r' % (row.get('screen_need'),))
    if product_rows != live_product:
        problems.append('NOT_BOUND substitution refused: product_reads '
                        'rename/drop/add')

    forbidden = {row.get('name') for row in owner_rows if isinstance(
        row, dict)}
    route_names = {route['name'] for route in derive_routes(
        live['gate'], [])}
    action_names = set(live['catalogue']['read_actions'])
    for name in sorted((route_names | action_names) & forbidden):
        problems.append('NOT_BOUND substitution refused: route or SDK '
                        'action named NOT_BOUND: ' + str(name))


def _validate_markdown(live, problems):
    document = live.get('record_doc')
    if not _is_nonempty_str(document):
        problems.append('markdown mirror missing')
        return
    if BOUNDARY_STATUS not in document:
        problems.append('markdown mirror missing status token: '
                        + BOUNDARY_STATUS)
    for route in derive_routes(live['gate'], []):
        if route['name'] not in document:
            problems.append('markdown mirror missing route: '
                            + route['name'])


def _validate_vector(vector, live, raw, problems):
    _check_keys(vector, VECTOR_TOP_KEYS, 'vector', problems)
    if vector.get('record_schema_version') != VECTOR_SCHEMA_VERSION:
        problems.append('vector schema drift')
    if vector.get('normative') is not False:
        problems.append('vector must stay non-normative')
    for key, expected in (
            ('status_record', RECORD_PATH),
            ('integration_gate', GATE_PATH),
            ('generated_catalogue', CATALOGUE_PATH),
            ('transport_index', TRANSPORT_INDEX_PATH),
            ('route_prefix', ROUTE_PREFIX),
            ('transport_revision', RESALE_REVISION)):
        if vector.get(key) != expected:
            problems.append('vector drift: ' + key)
    resale_sha = sha256_hex(raw['resale_manifest'])
    if vector.get('manifest_sha256') != resale_sha:
        problems.append('vector manifest drift')
    if vector.get('grant') != EXPECTED_GRANTS[RESALE_REVISION]:
        problems.append('grant change refused: vector grant')

    actions = list(live['catalogue']['read_actions'])
    action_set = set(actions)
    derived = derive_routes(live['gate'], [])
    expected_routes = [{
        'name': route['name'],
        'path': route['path'],
        'operation_id': route['operation_id'],
        'shared_name_with_point_query': route['name'] in action_set,
    } for route in derived]
    vector_routes = vector.get('routes')
    if not isinstance(vector_routes, list):
        problems.append('vector route set drift: routes is not a list')
    else:
        for index, row in enumerate(vector_routes):
            if isinstance(row, dict):
                _check_keys(row, VECTOR_ROUTE_KEYS,
                            'vector.routes[%d]' % index, problems)
        if vector_routes != expected_routes:
            problems.append('vector route set drift')
    if vector.get('sdk_read_actions') != actions:
        problems.append('vector SDK read action drift')
    if vector.get('shared_names') != EXPECTED_SHARED_NAMES:
        problems.append('vector shared name drift')
    if vector.get('exclusive_names') != EXPECTED_EXCLUSIVE_NAMES:
        problems.append('vector exclusive name drift')

    claims = vector.get('negative_claims')
    if not isinstance(claims, list):
        problems.append('vector negative claim drift')
    else:
        ids = [row.get('id') for row in claims if isinstance(row, dict)]
        for index, row in enumerate(claims):
            if isinstance(row, dict):
                _check_keys(row, NEGATIVE_CLAIM_KEYS,
                            'vector.negative_claims[%d]' % index, problems)
                if row.get('expected') != 'REFUSED':
                    problems.append('vector negative claim drift: %r'
                                    % (row.get('id'),))
        if ids != EXPECTED_NEGATIVE_CLAIM_IDS:
            problems.append('vector negative claim drift: ids')

    for label, document in (
            ('read_model_manifest', live['manifests']['read_model']),
            ('resale_manifest', live['manifests']['resale']),
            ('read_model_profile', live['profiles']['read_model']),
            ('resale_profile', live['profiles']['resale'])):
        vectors = document.get('vectors') if isinstance(document, dict) else \
            None
        if isinstance(vectors, list) and any(
                isinstance(item, dict) and item.get('path') == VECTOR_PATH
                for item in vectors):
            problems.append('vector is bound by ' + label)


def validate(record, live, raw, vector):
    """Return deterministic diagnostics; empty means the record is pinned."""
    problems = []
    _check_keys(record, TOP_KEYS, 'record', problems)
    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append('record schema drift')
    if record.get('record_kind') != RECORD_KIND:
        problems.append('record kind drift')
    if record.get('normative') is not False:
        problems.append('record must stay non-normative')
    date = record.get('record_date')
    if not (isinstance(date, str) and DATE_RE.fullmatch(date)):
        problems.append('record date is not YYYY-MM-DD: %r' % (date,))
    elif date != RECORD_DATE:
        problems.append('record date drift: %r' % (date,))
    if not isinstance(record.get('non_claims'), list) or not \
            record.get('non_claims'):
        problems.append('record non_claims must be a non-empty list')

    _validate_basis(record, problems)
    _validate_sources(record, raw, problems)
    _validate_catalogue(record, live, problems)
    _validate_routes(record, live, raw, problems)
    _validate_transport_bindings(live, raw, problems)
    _validate_grants(record, live, problems)
    _validate_boundary(record, problems)
    _validate_not_bound(record, live, problems)
    _validate_markdown(live, problems)
    _validate_vector(vector, live, raw, problems)
    return problems


def load_live(root=ROOT):
    """Load the record, vector, and every live input without mutating."""
    record = json.loads((root / RECORD_PATH).read_text(encoding='utf-8'))
    raw = {}
    for key, relative in SOURCE_PATHS.items():
        raw[key] = (root / relative).read_bytes()
    live = {
        'gate': json.loads(raw['integration_gate_openapi'].decode('utf-8')),
        'contract_only': json.loads(
            raw['contract_only_openapi'].decode('utf-8')),
        'catalogue_text': raw['generated_catalogue'].decode('utf-8'),
        'sdk_pin': json.loads(raw['sdk_pin'].decode('utf-8')),
        'transport_index': json.loads(
            raw['transport_index'].decode('utf-8')),
        'coverage': json.loads(raw['read_name_coverage'].decode('utf-8')),
        'manifests': {
            key: json.loads(raw[key + '_manifest'].decode('utf-8'))
            for key in MANIFEST_PATHS
        },
        'profiles': {
            key: json.loads(raw[key + '_profile'].decode('utf-8'))
            for key in PROFILE_PATHS
        },
        'record_doc': (root / RECORD_DOC_PATH).read_text(encoding='utf-8'),
    }
    live['catalogue'] = parse_catalogue(live['catalogue_text'])
    vector = json.loads((root / VECTOR_PATH).read_text(encoding='utf-8'))
    return record, live, raw, vector


def self_test():
    """Mutate deep-copied live inputs; require each control's own marker."""
    record, live, raw, vector = load_live()
    baseline = validate(record, live, raw, vector)
    if baseline:
        print('self-test: unmodified live inputs already fail:',
              file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def clone():
        return (copy.deepcopy(record), copy.deepcopy(live), dict(raw),
                copy.deepcopy(vector))

    cases = []

    inputs = clone()
    inputs[0]['recorded_boundary']['promotion'] = 'ALLOWED'
    cases.append(('boundary promotion', inputs, 'promotion refused'))

    inputs = clone()
    inputs[0]['recorded_boundary']['status'] = 'SDK_BOUND'
    cases.append(('boundary status promotion', inputs,
                  'boundary status promotion refused'))

    inputs = clone()
    inputs[0]['recorded_boundary']['generated_client_exposes_routes'] = True
    cases.append(('generated client exposed routes', inputs,
                  'generated client exposes routes'))

    inputs = clone()
    inputs[0]['resale_read_routes']['routes'][0][
        'route_bound_by_sdk_action'] = True
    cases.append(('route claimed SDK-bound', inputs,
                  'route claimed SDK-bound'))

    inputs = clone()
    inputs[1]['catalogue']['read_actions'].append('list_open_listings')
    inputs[1]['catalogue']['commands'].append('list_open_listings')
    cases.append(('route name as SDK action', inputs,
                  'route name is an SDK action: list_open_listings'))

    inputs = clone()
    inputs[0]['grants'][READ_MODEL_REVISION] = 'broadened-grant'
    cases.append(('grant change', inputs,
                  'grant change refused: record grants.'
                  + READ_MODEL_REVISION))

    inputs = clone()
    inputs[0]['not_bound']['owner_decided_reads'][0]['name'] = (
        'list_open_listings')
    cases.append(('NOT_BOUND substitution', inputs,
                  'NOT_BOUND substitution refused'))

    inputs = clone()
    inputs[0]['sources']['integration_gate_openapi']['sha256'] = '0' * 64
    cases.append(('source pin drift', inputs,
                  'source pin drift: sources.integration_gate_openapi'))

    inputs = clone()
    del inputs[0]['resale_read_routes']['routes'][-1]
    cases.append(('route set drift', inputs, 'route set drift'))

    inputs = clone()
    inputs[1]['contract_only']['components']['schemas'][
        'list_open_listings'] = {}
    cases.append(('contract-only route entry', inputs,
                  'contract-only catalogue entry binds route: '
                  'list_open_listings'))

    inputs = clone()
    inputs[0]['sdk_boundary_invariants'][
        'no_resale_route_bound_by_sdk_action'] = False
    cases.append(('boundary invariant weakened', inputs,
                  'boundary invariant weakened'))

    inputs = clone()
    inputs[1]['record_doc'] = inputs[1]['record_doc'].replace(
        'get_operation_recovery', 'omitted-route')
    cases.append(('markdown mirror missing route', inputs,
                  'markdown mirror missing route'))

    inputs = clone()
    inputs[3]['routes'][0]['path'] = '/elsewhere'
    cases.append(('vector route drift', inputs, 'vector route set drift'))

    inputs = clone()
    inputs[1]['manifests']['resale']['vectors'].append(
        {'name': 'boundary', 'path': VECTOR_PATH, 'sha256': '0' * 64})
    cases.append(('vector bound by manifest', inputs,
                  'vector is bound by resale_manifest'))

    inputs = clone()
    inputs[1]['transport_index']['bindings'] = [
        row for row in inputs[1]['transport_index']['bindings']
        if not (row.get('path') == LOCAL_CALL_PATH
                and row.get('query') == 'get_listing')]
    cases.append(('dual-tuple SDK binding removed', inputs,
                  'SDK action route binding drift: get_listing'))

    for label, inputs, marker in cases:
        found = validate(*inputs)
        if not any(marker in item for item in found):
            print(
                'self-test: failed to detect %s (expected %r, got %r)'
                % (label, marker, found),
                file=sys.stderr,
            )
            return 1
        caught = next(item for item in found if marker in item)
        print('self-test: detected %s (%s)' % (label, caught))

    after = validate(record, live, raw, vector)
    if after:
        print('self-test: live inputs mutated during self-test: '
              + repr(after), file=sys.stderr)
        return 1

    print('self-test: pass (%d negative controls)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_resale_read_sdk_boundary.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        record, live, raw, vector = load_live()
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        print('resale read SDK boundary input error: ' + str(error),
              file=sys.stderr)
        return 1
    problems = validate(record, live, raw, vector)
    if problems:
        print('resale read SDK boundary check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    counts = record['sdk_catalogue']
    routes = record['resale_read_routes']
    print(
        'resale read SDK boundary ok: '
        'routes=%d shared=%d exclusive=%d sdk_actions=%d '
        'commands=%d boundary=%s'
        % (
            routes['route_count'],
            len(EXPECTED_SHARED_NAMES),
            len(EXPECTED_EXCLUSIVE_NAMES),
            counts['read_action_count'],
            counts['command_count'],
            record['recorded_boundary']['status'],
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
