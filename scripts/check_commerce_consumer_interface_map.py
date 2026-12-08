#!/usr/bin/env python3
"""Check the non-normative Commerce consumer interface map (stdlib only).

Checks ``docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json`` against the live
unmodified repository records:

- ``docs/status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json`` (84 write commands,
  historical bootstrap-2 binding statuses and grants);
- ``docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json`` (28
  ``SEMANTIC_CONFORMANCE`` fixture actions, contexts, and body-schema digests);
- ``sdk/compat/profiles/read-model-reference-1.profile.json`` and live
  ``integration_gate.catalogue.load_catalogue()`` (94 actions: 40 core, 44 FSM,
  10 point queries under ``grants: "none"`` / ``HOLD_SEMANTIC``);
- ``docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`` (10 local-call
  point queries, 6 ``commerce-resale-read-transport-1`` routes including
  ``get_operation_recovery``, and 7 pending product reads);
- ``docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json`` and
  ``docs/contracts/READ_MODEL_QUERIES.md`` (13 owner-decided reads: 11 BOUND,
  2 NOT_BOUND; 7 product reads NOT_BOUND; ``get_operation_recovery`` outside
  the 13);
- ``docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`` (7 product decision pending
  rows);
- ``docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`` (20 write pack
  families and 91 indexed read pairs);
- ``reference/v0.3-rc1/protocol_contract.json``,
  ``docs/contracts/openapi/fsm-command-contract.json``,
  ``docs/contracts/openapi/kix-protocol.contract-only.openapi.json``,
  ``docs/contracts/openapi/kix-protocol.integration-gate.openapi.json``, and
  the three published compatibility manifests/profiles.

Standard library only; reuses ``integration_gate.catalogue.load_catalogue`` and
``git_blob_id``. Wired into the ``Stdlib offline document checks`` step of
``.github/workflows/protocol.yml``.

Exit status is 0 on agreement, 1 on diagnostics, and 2 on invalid arguments.
``--self-test`` mutates deep-copied live inputs in memory only and requires
each negative control to emit its specific diagnostic marker.
"""
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from integration_gate.catalogue import git_blob_id, load_catalogue

MAP_PATH = 'docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json'
MAP_DOC_PATH = 'docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.md'

SCHEMA_VERSION = 'kix-commerce-consumer-interface-map/1'
RECORD_KIND = 'NON_NORMATIVE_CONSUMER_INTERFACE_MAP'
EXPECTED_TASK = 'plan-commerce-consumer-interface-map'

SOURCE_PATHS = {
    'consumer_binding_index': 'docs/status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json',
    'fixture_tuple_conformance': 'docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json',
    'read_model_reference_profile': 'sdk/compat/profiles/read-model-reference-1.profile.json',
    'read_binding_by_transport': 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json',
    'read_name_coverage': 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json',
    'companion_evidence_index': 'docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json',
    'read_model_queries': 'docs/contracts/READ_MODEL_QUERIES.md',
    'resale_read_transport': 'docs/status/COMMERCE_RESALE_READ_TRANSPORT.md',
    'contract_only_openapi': 'docs/contracts/openapi/kix-protocol.contract-only.openapi.json',
    'integration_gate_openapi': 'docs/contracts/openapi/kix-protocol.integration-gate.openapi.json',
    'protocol_contract': 'reference/v0.3-rc1/protocol_contract.json',
    'fsm_command_contract': 'docs/contracts/openapi/fsm-command-contract.json',
}

MANIFEST_PATHS = {
    'semantic': 'sdk/compat/manifests/manifest.commerce-fixture-8ba7f6c-1.json',
    'read_model': 'sdk/compat/manifests/manifest.read-model-reference-1.json',
    'resale': 'sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json',
}
EXTRA_PROFILE_PATHS = {
    'semantic_profile': 'sdk/compat/profiles/commerce-fixture-8ba7f6c-1.profile.json',
    'resale_profile': 'sdk/compat/profiles/commerce-resale-read-transport-1.profile.json',
}

SEMANTIC_PROFILE_REVISION = 'commerce-fixture-8ba7f6c-1'
READ_MODEL_PROFILE_REVISION = 'read-model-reference-1'
RESALE_PROFILE_REVISION = 'commerce-resale-read-transport-1'
LOCAL_CALL_PATH = '/x-kix-contract-only/local-call'
READ_ROUTE_PREFIX = '/x-kix-contract-only/read/'
RECOVERY_QUERY = 'get_operation_recovery'

CORE_RESPONSE_REF = (
    'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'
    '#/x-kix-reference-receipt-observed'
)
FSM_RESPONSE_REF = (
    'docs/contracts/openapi/kix-protocol.integration-gate.openapi.json'
    '#/paths/~1x-kix-contract-only~1local-call/post/responses/200'
)
POINT_QUERY_RESPONSE_REF = (
    'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'
    '#/x-kix-read-response-observed'
)

EXPECTED_COUNTS = {
    'write_commands': 84,
    'write_core': 40,
    'write_fsm': 44,
    'semantic_conformance': 28,
    'hold_semantic': 56,
    'read_model_actions': 94,
    'read_model_core': 40,
    'read_model_fsm': 44,
    'read_model_point_queries': 10,
    'owner_decided_reads': 13,
    'owner_decided_bound': 11,
    'owner_decided_not_bound': 2,
    'resale_routes': 6,
    'resale_recovery_routes': 1,
    'product_reads_not_bound': 7,
    'write_pack_families': 20,
    'indexed_read_pairs': 91,
}

TOP_KEYS = frozenset({
    'record_schema_version',
    'record_kind',
    'normative',
    'record_date',
    'basis',
    'sources',
    'counts',
    'disposition_definitions',
    'write_catalogue',
    'read_model_catalogue',
    'owner_decided_reads',
    'resale_read_routes',
    'product_reads',
    'write_pack_families',
    'indexed_read_pairs',
    'missing_read_rule',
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
DISPOSITION_KEYS = frozenset({
    'SEMANTIC_CONFORMANCE',
    'HOLD_SEMANTIC',
    'BOUND',
    'NOT_BOUND',
})
WRITE_CAT_KEYS = frozenset({
    'profile_revision',
    'semantic_manifest_path',
    'semantic_manifest_sha256',
    'semantic_grants',
    'hold_grants',
    'items',
})
WRITE_ITEM_BASE_KEYS = frozenset({
    'name',
    'source',
    'binding_status',
    'method',
    'path',
    'action',
    'request_subject',
    'request_schema_ref',
    'response_ref',
    'response_schema_status',
    'disposition',
    'grant',
})
WRITE_ITEM_SEMANTIC_EXTRA = frozenset({
    'semantic_contexts',
    'body_schema_sha256',
})
READ_MODEL_CAT_KEYS = frozenset({
    'profile_revision',
    'manifest_path',
    'manifest_sha256',
    'grants',
    'semantic_status',
    'counts',
    'point_queries',
})
READ_MODEL_COUNT_KEYS = frozenset({'total', 'core', 'fsm', 'point_queries'})
POINT_QUERY_KEYS = frozenset({
    'name',
    'method',
    'path',
    'request_subject',
    'request_schema_ref',
    'response_ref',
    'disposition',
    'grant',
})
OWNER_READS_KEYS = frozenset({'count', 'bound', 'not_bound', 'items'})
OWNER_BOUND_KEYS = frozenset({
    'name',
    'disposition',
    'binding',
    'request_subject',
    'request_schema_ref',
    'response_envelope',
    'response_ref',
    'grant',
})
BINDING_KEYS = frozenset({
    'manifest_sha256',
    'method',
    'path',
    'query',
    'profile_revision',
    'grants',
})
OWNER_NOT_BOUND_KEYS = frozenset({'name', 'disposition', 'owner', 'blocker'})
RESALE_ROUTES_KEYS = frozenset({
    'profile_revision',
    'manifest_path',
    'manifest_sha256',
    'grants',
    'route_count',
    'data_route_count',
    'recovery_route_count',
    'items',
    'recovery_route',
})
RESALE_ITEM_KEYS = frozenset({
    'name',
    'method',
    'path',
    'query',
    'request_subject',
    'request_schema_ref',
    'response_envelope',
    'response_ref',
    'disposition',
    'grant',
})
RECOVERY_ROUTE_KEYS = RESALE_ITEM_KEYS | frozenset({
    'outside_owner_decided_reads',
    'response_variants',
    'retry_granted',
})
PRODUCT_READS_KEYS = frozenset({'count', 'not_bound', 'items'})
PRODUCT_ITEM_KEYS = frozenset({'screen_need', 'disposition', 'owner', 'blocker'})
PACK_FAMILIES_KEYS = frozenset({'count', 'source', 'sha256', 'families'})
READ_PAIRS_KEYS = frozenset({'count', 'source', 'sha256'})
MISSING_READ_RULE_KEYS = frozenset({'rule', 'applies_to', 'forbidden_keys'})

FORBIDDEN_NOT_BOUND_KEYS = frozenset({
    'binding',
    'fallback',
    'substitute',
    'command',
    'replacement',
    'action',
    'route',
    'profile_revision',
    'manifest_sha256',
    'method',
    'path',
    'query',
    'grants',
})

SHA1_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
PENDING_ROW_RE = re.compile(
    r'^\| ([^|]+?) \| product decision pending \|',
    re.MULTILINE,
)


def _is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _is_exact_int(value):
    return type(value) is int


def _binding_key(row):
    return (
        row.get('manifest_sha256'),
        row.get('method'),
        row.get('path'),
        row.get('query'),
    )


def _resolve_pointer(pointer_docs, ref):
    if not isinstance(ref, str) or '#' not in ref:
        return False, 'missing # fragment'
    doc_path, pointer = ref.split('#', 1)
    if doc_path not in pointer_docs:
        return False, 'unpinned pointer document: ' + doc_path
    if not pointer.startswith('/'):
        return False, 'pointer must start with /: ' + pointer
    node = pointer_docs[doc_path]
    for raw_part in pointer[1:].split('/'):
        part = raw_part.replace('~1', '/').replace('~0', '~')
        if isinstance(node, list):
            try:
                idx = int(part)
            except ValueError:
                return False, 'non-integer list index %r' % (part,)
            if idx < 0 or idx >= len(node):
                return False, 'list index out of range %d' % idx
            node = node[idx]
        elif isinstance(node, dict):
            if part not in node:
                return False, 'missing key %r' % (part,)
            node = node[part]
        else:
            return False, 'cannot traverse scalar at %r' % (part,)
    return True, node


def _check_keys(obj, expected, label, problems, allow_extra=frozenset()):
    missing = sorted(expected - set(obj))
    extra = sorted(set(obj) - expected - allow_extra)
    if missing:
        problems.append('%s missing keys: %s' % (label, ', '.join(missing)))
    if extra:
        problems.append('%s unexpected keys: %s' % (label, ', '.join(extra)))
    return not missing


def _check_sources(record, raw_bytes, problems):
    sources = record.get('sources')
    if not isinstance(sources, dict):
        problems.append('sources must be an object')
        return
    expected_keys = set(SOURCE_PATHS)
    missing = sorted(expected_keys - set(sources))
    extra = sorted(set(sources) - expected_keys)
    if missing:
        problems.append('missing source entries: ' + ', '.join(missing))
    if extra:
        problems.append('unexpected source entries: ' + ', '.join(extra))
    for key, expected_path in sorted(SOURCE_PATHS.items()):
        entry = sources.get(key)
        if entry is None:
            continue
        if not isinstance(entry, dict):
            problems.append('source %s must be an object' % key)
            continue
        _check_keys(entry, PIN_KEYS, 'source %s' % key, problems)
        path = entry.get('path')
        if path in (MAP_PATH, MAP_DOC_PATH):
            problems.append('source %s must not pin map itself: %s' % (key, path))
            continue
        if path != expected_path:
            problems.append(
                'source path mismatch for %s: got %r, expected %r'
                % (key, path, expected_path))
        digest = entry.get('sha256')
        blob = entry.get('gitBlob')
        if not isinstance(digest, str) or not SHA256_RE.match(digest):
            problems.append('invalid source sha256 for %s: %r' % (key, digest))
        elif key in raw_bytes:
            actual = hashlib.sha256(raw_bytes[key]).hexdigest()
            if digest != actual:
                problems.append(
                    'source sha256 mismatch for %s: declared %s, actual %s'
                    % (key, digest, actual))
        if not isinstance(blob, str) or not SHA1_RE.match(blob):
            problems.append('invalid source gitBlob for %s: %r' % (key, blob))
        elif key in raw_bytes:
            actual_blob = git_blob_id(raw_bytes[key])
            if blob != actual_blob:
                problems.append(
                    'source gitBlob mismatch for %s: declared %s, actual %s'
                    % (key, blob, actual_blob))


def _check_write_catalogue(record, live, pointer_docs, problems):
    wc = record.get('write_catalogue')
    if not isinstance(wc, dict):
        problems.append('write_catalogue must be an object')
        return {'total': 0, 'core': 0, 'fsm': 0, 'semantic': 0, 'hold': 0}

    _check_keys(wc, WRITE_CAT_KEYS, 'write_catalogue', problems)

    semantic_manifest_sha = hashlib.sha256(live['manifest_bytes']['semantic']).hexdigest()
    semantic_grants = live['semantic_profile'].get('grants')
    hold_grants = live['binding_index'].get('profile', {}).get('grants')

    if wc.get('profile_revision') != SEMANTIC_PROFILE_REVISION:
        problems.append(
            'write_catalogue wrong profile_revision: %r'
            % (wc.get('profile_revision'),))
    if wc.get('semantic_manifest_path') != MANIFEST_PATHS['semantic']:
        problems.append(
            'write_catalogue wrong semantic_manifest_path: %r'
            % (wc.get('semantic_manifest_path'),))
    if wc.get('semantic_manifest_sha256') != semantic_manifest_sha:
        problems.append(
            'write_catalogue semantic_manifest_sha256 mismatch: declared %r, actual %s'
            % (wc.get('semantic_manifest_sha256'), semantic_manifest_sha))
    if wc.get('semantic_grants') != semantic_grants:
        problems.append(
            'write_catalogue semantic_grants mismatch: got %r, expected %r'
            % (wc.get('semantic_grants'), semantic_grants))
    if wc.get('hold_grants') != hold_grants:
        problems.append(
            'write_catalogue hold_grants mismatch: got %r, expected %r'
            % (wc.get('hold_grants'), hold_grants))

    core_cmds = live['protocol_contract'].get('commands', {})
    fsm_cmds = live['fsm_contract'].get('commands', {})
    cat = live['catalogue']
    if set(core_cmds) != set(cat.core_names) or set(fsm_cmds) != set(cat.fsm_names):
        problems.append('live catalogue core/fsm mismatch against contracts')

    bi_items = live['binding_index'].get('commands', {}).get('items', [])
    bi_by_name = {item['name']: item for item in bi_items if isinstance(item, dict) and 'name' in item}
    expected_write_names = list(core_cmds) + list(fsm_cmds)
    expected_write_set = set(expected_write_names)
    if set(bi_by_name) != expected_write_set:
        problems.append('consumer_binding_index commands mismatch live 84 commands')

    tuples_by_action = {}
    for tup in live['fixture_conformance'].get('tuples', []):
        if isinstance(tup, dict) and 'action' in tup:
            tuples_by_action[tup['action']] = tup
    cf_digests = live['semantic_profile'].get('catalogue', {}).get('schema_digests', {})

    items = wc.get('items')
    if not isinstance(items, list):
        problems.append('write_catalogue.items must be a list')
        return {'total': 0, 'core': 0, 'fsm': 0, 'semantic': 0, 'hold': 0}

    seen = {}
    core_count = 0
    fsm_count = 0
    semantic_count = 0
    hold_count = 0

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append('write_catalogue.items[%d] must be an object' % idx)
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append('write_catalogue.items[%d] missing name' % idx)
            continue
        seen[name] = seen.get(name, 0) + 1
        if name not in expected_write_set:
            problems.append('extra write command: ' + name)
            continue

        expected_source = 'core' if name in core_cmds else 'fsm'
        if item.get('source') == 'core':
            core_count += 1
        elif item.get('source') == 'fsm':
            fsm_count += 1
        if item.get('source') != expected_source:
            problems.append(
                'write command %s wrong source: got %r, expected %r'
                % (name, item.get('source'), expected_source))

        bitem = bi_by_name.get(name, {})
        if item.get('binding_status') != bitem.get('status'):
            problems.append(
                'write command %s binding_status mismatch: got %r, expected %r'
                % (name, item.get('binding_status'), bitem.get('status')))
        if item.get('method') != 'POST':
            problems.append('write command %s wrong method: %r' % (name, item.get('method')))
        if item.get('path') != LOCAL_CALL_PATH:
            problems.append('write command %s wrong path: %r' % (name, item.get('path')))
        if item.get('action') != name:
            problems.append('write command %s action mismatch: %r' % (name, item.get('action')))

        if expected_source == 'core':
            expected_subject = None
            expected_req_ref = 'reference/v0.3-rc1/protocol_contract.json#/commands/' + name
            expected_resp_ref = CORE_RESPONSE_REF
            expected_resp_status = 'OBSERVED_KEYS_ONLY'
        else:
            subj_field = fsm_cmds[name].get('subject_field')
            expected_subject = 'body.' + subj_field
            expected_req_ref = 'docs/contracts/openapi/fsm-command-contract.json#/commands/%s/schema' % name
            expected_resp_ref = FSM_RESPONSE_REF
            expected_resp_status = 'DESCRIBED_ONLY'

        if item.get('request_subject') != expected_subject:
            problems.append(
                'write command %s request_subject mismatch: got %r, expected %r'
                % (name, item.get('request_subject'), expected_subject))
        if item.get('request_schema_ref') != expected_req_ref:
            problems.append(
                'write command %s request_schema_ref mismatch: got %r, expected %r'
                % (name, item.get('request_schema_ref'), expected_req_ref))
        ok_req, err_req = _resolve_pointer(pointer_docs, item.get('request_schema_ref'))
        if not ok_req:
            problems.append(
                'write command %s unresolvable request_schema_ref (%s): %s'
                % (name, item.get('request_schema_ref'), err_req))

        if item.get('response_ref') != expected_resp_ref:
            problems.append(
                'write command %s response_ref mismatch: got %r, expected %r'
                % (name, item.get('response_ref'), expected_resp_ref))
        ok_resp, err_resp = _resolve_pointer(pointer_docs, item.get('response_ref'))
        if not ok_resp:
            problems.append(
                'write command %s unresolvable response_ref (%s): %s'
                % (name, item.get('response_ref'), err_resp))

        if item.get('response_schema_status') != expected_resp_status:
            problems.append(
                'write command %s response_schema_status mismatch: got %r, expected %r'
                % (name, item.get('response_schema_status'), expected_resp_status))

        tup = tuples_by_action.get(name)
        disp = item.get('disposition')
        if disp == 'SEMANTIC_CONFORMANCE':
            semantic_count += 1
        elif disp == 'HOLD_SEMANTIC':
            hold_count += 1

        if tup is not None:
            _check_keys(
                item,
                WRITE_ITEM_BASE_KEYS | WRITE_ITEM_SEMANTIC_EXTRA,
                'write command %s' % name,
                problems,
            )
            if disp != 'SEMANTIC_CONFORMANCE':
                problems.append(
                    'write command %s disposition mismatch: got %r, expected SEMANTIC_CONFORMANCE'
                    % (name, disp))
            if item.get('grant') != semantic_grants:
                problems.append(
                    'write command %s grant mismatch: got %r, expected %r'
                    % (name, item.get('grant'), semantic_grants))
            if item.get('semantic_contexts') != tup.get('contexts'):
                problems.append('write command %s semantic_contexts mismatch' % name)
            if item.get('body_schema_sha256') != tup.get('body_schema_sha256'):
                problems.append(
                    'write command %s body_schema_sha256 mismatch: got %r, expected %r'
                    % (name, item.get('body_schema_sha256'), tup.get('body_schema_sha256')))
            elif item.get('body_schema_sha256') != cf_digests.get(name):
                problems.append(
                    'write command %s body_schema_sha256 mismatches semantic profile' % name)
            if 'body.' + tup.get('subject_field', '') != item.get('request_subject'):
                problems.append('write command %s tuple subject_field mismatch' % name)
        else:
            _check_keys(item, WRITE_ITEM_BASE_KEYS, 'write command %s' % name, problems)
            if disp == 'SEMANTIC_CONFORMANCE':
                problems.append(
                    'write command status promotion refused (must remain HOLD_SEMANTIC): ' + name)
            elif disp != 'HOLD_SEMANTIC':
                problems.append(
                    'write command %s invalid disposition: %r' % (name, disp))
            if item.get('grant') != hold_grants:
                problems.append(
                    'write command %s grant mismatch: got %r, expected %r'
                    % (name, item.get('grant'), hold_grants))

    for name in expected_write_names:
        count = seen.get(name, 0)
        if count == 0:
            problems.append('missing write command: ' + name)
        elif count > 1:
            problems.append('duplicate write command: %s (%d)' % (name, count))

    return {
        'total': len(items),
        'core': core_count,
        'fsm': fsm_count,
        'semantic': semantic_count,
        'hold': hold_count,
    }


def _check_read_model_catalogue(record, live, pointer_docs, transport_rows, profiles_by_rev, problems):
    rmc = record.get('read_model_catalogue')
    if not isinstance(rmc, dict):
        problems.append('read_model_catalogue must be an object')
        return {'total': 0, 'core': 0, 'fsm': 0, 'point_queries': 0}

    _check_keys(rmc, READ_MODEL_CAT_KEYS, 'read_model_catalogue', problems)

    rm_manifest_sha = hashlib.sha256(live['manifest_bytes']['read_model']).hexdigest()
    rm_prof = live['read_model_profile']
    cat = live['catalogue']
    fsm_queries = live['fsm_contract'].get('queries', {})

    if rmc.get('profile_revision') != READ_MODEL_PROFILE_REVISION:
        problems.append(
            'read_model_catalogue wrong profile_revision: %r'
            % (rmc.get('profile_revision'),))
    if rmc.get('manifest_path') != MANIFEST_PATHS['read_model']:
        problems.append(
            'read_model_catalogue wrong manifest_path: %r'
            % (rmc.get('manifest_path'),))
    if rmc.get('manifest_sha256') != rm_manifest_sha:
        problems.append(
            'read_model_catalogue manifest_sha256 mismatch: declared %r, actual %s'
            % (rmc.get('manifest_sha256'), rm_manifest_sha))
    if rmc.get('grants') != 'none' or rm_prof.get('grants') != 'none':
        problems.append(
            'read_model_catalogue grants promotion refused: map=%r profile=%r'
            % (rmc.get('grants'), rm_prof.get('grants')))
    if rmc.get('semantic_status') != 'HOLD_SEMANTIC':
        problems.append(
            'read_model_catalogue semantic_status promotion refused: %r'
            % (rmc.get('semantic_status'),))

    rm_digests = rm_prof.get('catalogue', {}).get('schema_digests', {})
    if set(rm_digests) != set(cat.names):
        problems.append('read-model-reference-1 profile schema_digests mismatch live catalogue')

    prof_matches = profiles_by_rev.get(READ_MODEL_PROFILE_REVISION, [])
    if len(prof_matches) != 1:
        problems.append(
            'transport index profile resolution failed for %s: matches=%d'
            % (READ_MODEL_PROFILE_REVISION, len(prof_matches)))
    else:
        tprof = prof_matches[0]
        if tprof.get('manifest_sha256') != rm_manifest_sha:
            problems.append('read-model transport profile manifest_sha256 mismatch')
        if tprof.get('grants') != 'none' or tprof.get('semanticConsumerStatus') != 'HOLD_SEMANTIC':
            problems.append('read-model transport profile grants/status mismatch')

    counts = rmc.get('counts')
    derived_counts = {
        'total': len(cat.names),
        'core': len(cat.core_names),
        'fsm': len(cat.fsm_names),
        'point_queries': len(cat.read_names),
    }
    if not isinstance(counts, dict):
        problems.append('read_model_catalogue.counts must be an object')
    else:
        _check_keys(counts, READ_MODEL_COUNT_KEYS, 'read_model_catalogue.counts', problems)
        for k, expected in derived_counts.items():
            val = counts.get(k)
            if not _is_exact_int(val) or val != expected:
                problems.append(
                    'read_model_catalogue.counts.%s mismatch: got %r, expected %d'
                    % (k, val, expected))

    pqs = rmc.get('point_queries')
    if not isinstance(pqs, list):
        problems.append('read_model_catalogue.point_queries must be a list')
        return {'total': len(cat.names), 'core': len(cat.core_names), 'fsm': len(cat.fsm_names), 'point_queries': 0}

    expected_pq_names = list(cat.read_names)
    expected_pq_set = set(expected_pq_names)
    seen = {}

    for idx, item in enumerate(pqs):
        if not isinstance(item, dict):
            problems.append('read_model_catalogue.point_queries[%d] must be an object' % idx)
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append('read_model_catalogue.point_queries[%d] missing name' % idx)
            continue
        seen[name] = seen.get(name, 0) + 1
        if name not in expected_pq_set:
            problems.append('extra point query: ' + name)
            continue

        _check_keys(item, POINT_QUERY_KEYS, 'point query %s' % name, problems)
        if item.get('method') != 'POST':
            problems.append('point query %s wrong method: %r' % (name, item.get('method')))
        if item.get('path') != LOCAL_CALL_PATH:
            problems.append('point query %s wrong path: %r' % (name, item.get('path')))
        if item.get('disposition') != 'HOLD_SEMANTIC':
            problems.append(
                'point query status promotion refused (must remain HOLD_SEMANTIC): %s: %r'
                % (name, item.get('disposition')))
        if item.get('grant') != 'none':
            problems.append(
                'point query grant promotion refused (must remain none): %s: %r'
                % (name, item.get('grant')))

        key = (rm_manifest_sha, 'POST', LOCAL_CALL_PATH, name)
        matches = [row for row in transport_rows if _binding_key(row) == key]
        if len(matches) != 1:
            problems.append(
                'point query %s transport binding resolution failed: matches=%d'
                % (name, len(matches)))
        else:
            row = matches[0]
            expected_subj = 'body.' + fsm_queries[name]['subject_field']
            if item.get('request_subject') != row.get('request_subject') or item.get('request_subject') != expected_subj:
                problems.append(
                    'point query %s request_subject mismatch: got %r, expected %r'
                    % (name, item.get('request_subject'), expected_subj))
            expected_req_ref = (
                'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'
                '#/components/schemas/' + name
            )
            if item.get('request_schema_ref') != row.get('request_schema_ref') or item.get('request_schema_ref') != expected_req_ref:
                problems.append(
                    'point query %s request_schema_ref mismatch: got %r'
                    % (name, item.get('request_schema_ref')))
            if item.get('response_ref') != row.get('response_ref') or item.get('response_ref') != POINT_QUERY_RESPONSE_REF:
                problems.append(
                    'point query %s response_ref mismatch: got %r'
                    % (name, item.get('response_ref')))

        ok_req, err_req = _resolve_pointer(pointer_docs, item.get('request_schema_ref'))
        if not ok_req:
            problems.append('point query %s unresolvable request_schema_ref: %s' % (name, err_req))
        ok_resp, err_resp = _resolve_pointer(pointer_docs, item.get('response_ref'))
        if not ok_resp:
            problems.append('point query %s unresolvable response_ref: %s' % (name, err_resp))

    for name in expected_pq_names:
        count = seen.get(name, 0)
        if count == 0:
            problems.append('missing point query: ' + name)
        elif count > 1:
            problems.append('duplicate point query: %s (%d)' % (name, count))

    return {
        'total': len(cat.names),
        'core': len(cat.core_names),
        'fsm': len(cat.fsm_names),
        'point_queries': len(pqs),
    }


def _check_not_bound_keys(entry, label, name, allowed_keys, problems):
    for fkey in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(entry)):
        if fkey == 'binding':
            problems.append('%s must not have binding: %s' % (label, name))
        elif fkey in ('command', 'action'):
            problems.append(
                '%s write-as-read substitution refused (forbidden key %s): %s'
                % (label, fkey, name))
        elif fkey in ('route', 'path', 'method', 'profile_revision', 'manifest_sha256', 'query', 'grants'):
            problems.append(
                '%s cross-transport/route binding refused (forbidden key %s): %s'
                % (label, fkey, name))
        else:
            problems.append(
                '%s fallback/substitution refused (forbidden key %s): %s'
                % (label, fkey, name))
    extra = sorted(set(entry) - allowed_keys - FORBIDDEN_NOT_BOUND_KEYS)
    if extra:
        problems.append('%s unexpected keys (%s): %s' % (label, name, ', '.join(extra)))


def _check_owner_reads(record, live, pointer_docs, transport_rows, profiles_by_rev, problems):
    section = record.get('owner_decided_reads')
    if not isinstance(section, dict):
        problems.append('owner_decided_reads must be an object')
        return {'total': 0, 'bound': 0, 'not_bound': 0, 'not_bound_names': set()}

    _check_keys(section, OWNER_READS_KEYS, 'owner_decided_reads', problems)

    rnc_items = live['read_name_coverage'].get('owner_decided_reads', [])
    rnc_by_name = {
        item['name']: item for item in rnc_items
        if isinstance(item, dict) and _is_nonempty_str(item.get('name'))
    }
    expected_names = [item['name'] for item in rnc_items if isinstance(item, dict) and 'name' in item]
    expected_set = set(expected_names)

    contract_text = live['read_model_queries_text']
    for name in expected_names:
        if '`%s`' % name not in contract_text:
            problems.append('READ_MODEL_QUERIES.md missing owner-decided read: ' + name)

    items = section.get('items')
    if not isinstance(items, list):
        problems.append('owner_decided_reads.items must be a list')
        return {'total': 0, 'bound': 0, 'not_bound': 0, 'not_bound_names': set()}

    seen = {}
    bound_count = 0
    not_bound_count = 0
    not_bound_names = set()

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append('owner_decided_reads.items[%d] must be an object' % idx)
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append('owner_decided_reads.items[%d] missing name' % idx)
            continue
        seen[name] = seen.get(name, 0) + 1
        if name == RECOVERY_QUERY:
            problems.append('outside recovery route listed in owner_decided_reads: ' + name)
            continue
        if name not in expected_set:
            problems.append('extra owner-decided read: ' + name)
            continue

        src_entry = rnc_by_name[name]
        expected_status = src_entry.get('status')
        disp = item.get('disposition')

        if disp == 'BOUND':
            bound_count += 1
            if expected_status != 'BOUND':
                problems.append(
                    'owner-decided read status promotion refused (must remain NOT_BOUND): ' + name)
                continue
            _check_keys(item, OWNER_BOUND_KEYS, 'owner read %s' % name, problems)
            binding = item.get('binding')
            if not isinstance(binding, dict):
                problems.append('bound owner read missing binding object: ' + name)
                continue
            if not _check_keys(binding, BINDING_KEYS, 'owner read %s binding' % name, problems):
                continue

            src_binding = src_entry.get('binding', {})
            for field in ('profile_revision', 'manifest_sha256', 'method', 'path', 'query', 'grants'):
                if binding.get(field) != src_binding.get(field):
                    problems.append(
                        'bound owner read %s cross-transport or binding mismatch on %s: got %r, expected %r'
                        % (name, field, binding.get(field), src_binding.get(field)))
            if binding.get('query') != name:
                problems.append(
                    'bound owner read %s query mismatch: got %r' % (name, binding.get('query')))

            prof_matches = profiles_by_rev.get(binding['profile_revision'], [])
            if len(prof_matches) != 1:
                problems.append(
                    'owner read %s transport profile resolution failed: profile_revision=%r matches=%d'
                    % (name, binding['profile_revision'], len(prof_matches)))
                profile = None
            else:
                profile = prof_matches[0]
                if profile.get('manifest_sha256') != binding['manifest_sha256']:
                    problems.append(
                        'owner read %s profile manifest_sha256 mismatch: map=%r profile=%r'
                        % (name, binding['manifest_sha256'], profile.get('manifest_sha256')))
                if profile.get('grants') != binding['grants']:
                    problems.append(
                        'owner read %s profile grants mismatch: map=%r profile=%r'
                        % (name, binding['grants'], profile.get('grants')))

            key = _binding_key(binding)
            matches = [row for row in transport_rows if _binding_key(row) == key]
            if len(matches) == 0:
                problems.append('owner read %s transport binding missing: %r' % (name, key))
            elif len(matches) > 1:
                problems.append(
                    'owner read %s transport binding ambiguous: matches=%d'
                    % (name, len(matches)))
            else:
                row = matches[0]
                if row.get('grants') != binding['grants'] or item.get('grant') != row.get('grants'):
                    problems.append(
                        'owner read %s grant mismatch: item=%r binding=%r transport=%r'
                        % (name, item.get('grant'), binding['grants'], row.get('grants')))
                if profile is not None and row.get('grants') != profile.get('grants'):
                    problems.append(
                        'owner read %s transport vs profile grants mismatch' % name)
                if item.get('request_subject') != row.get('request_subject'):
                    problems.append(
                        'owner read %s request_subject mismatch: got %r, expected %r'
                        % (name, item.get('request_subject'), row.get('request_subject')))
                if item.get('request_schema_ref') != row.get('request_schema_ref'):
                    problems.append(
                        'owner read %s request_schema_ref mismatch: got %r, expected %r'
                        % (name, item.get('request_schema_ref'), row.get('request_schema_ref')))
                if item.get('response_envelope') != row.get('response_envelope'):
                    problems.append('owner read %s response_envelope mismatch' % name)
                if item.get('response_ref') != row.get('response_ref'):
                    problems.append(
                        'owner read %s response_ref mismatch: got %r, expected %r'
                        % (name, item.get('response_ref'), row.get('response_ref')))

            ok_req, err_req = _resolve_pointer(pointer_docs, item.get('request_schema_ref'))
            if not ok_req:
                problems.append('owner read %s unresolvable request_schema_ref: %s' % (name, err_req))
            ok_resp, err_resp = _resolve_pointer(pointer_docs, item.get('response_ref'))
            if not ok_resp:
                problems.append('owner read %s unresolvable response_ref: %s' % (name, err_resp))

        elif disp == 'NOT_BOUND':
            not_bound_count += 1
            not_bound_names.add(name)
            if expected_status != 'NOT_BOUND':
                problems.append('bound owner read marked NOT_BOUND: ' + name)
            _check_not_bound_keys(item, 'not-bound owner read', name, OWNER_NOT_BOUND_KEYS, problems)
            if not _is_nonempty_str(item.get('owner')) or item.get('owner') != src_entry.get('owner'):
                problems.append(
                    'not-bound owner read %s owner mismatch: got %r, expected %r'
                    % (name, item.get('owner'), src_entry.get('owner')))
            if not _is_nonempty_str(item.get('blocker')) or item.get('blocker') != src_entry.get('blocker'):
                problems.append(
                    'not-bound owner read %s blocker mismatch' % name)
        else:
            problems.append('owner read %s invalid disposition: %r' % (name, disp))

    for name in expected_names:
        count = seen.get(name, 0)
        if count == 0:
            problems.append('missing owner-decided read: ' + name)
        elif count > 1:
            problems.append('duplicate owner-decided read: %s (%d)' % (name, count))

    for field, actual in (
        ('count', len(items)),
        ('bound', bound_count),
        ('not_bound', not_bound_count),
    ):
        val = section.get(field)
        if not _is_exact_int(val) or val != actual:
            problems.append(
                'owner_decided_reads.%s mismatch: declared %r, actual %d'
                % (field, val, actual))

    return {
        'total': len(items),
        'bound': bound_count,
        'not_bound': not_bound_count,
        'not_bound_names': not_bound_names,
    }


def _check_resale_routes(record, live, pointer_docs, transport_rows, profiles_by_rev, problems):
    section = record.get('resale_read_routes')
    if not isinstance(section, dict):
        problems.append('resale_read_routes must be an object')
        return {'total': 0, 'recovery': 0}

    _check_keys(section, RESALE_ROUTES_KEYS, 'resale_read_routes', problems)

    resale_manifest_sha = hashlib.sha256(live['manifest_bytes']['resale']).hexdigest()
    expected_grant = live['resale_profile'].get('grants')

    if section.get('profile_revision') != RESALE_PROFILE_REVISION:
        problems.append(
            'resale_read_routes wrong profile_revision: %r'
            % (section.get('profile_revision'),))
    if section.get('manifest_path') != MANIFEST_PATHS['resale']:
        problems.append(
            'resale_read_routes wrong manifest_path: %r'
            % (section.get('manifest_path'),))
    if section.get('manifest_sha256') != resale_manifest_sha:
        problems.append(
            'resale_read_routes manifest_sha256 mismatch: declared %r, actual %s'
            % (section.get('manifest_sha256'), resale_manifest_sha))
    if section.get('grants') != expected_grant:
        problems.append(
            'resale_read_routes grants mismatch: got %r, expected %r'
            % (section.get('grants'), expected_grant))

    prof_matches = profiles_by_rev.get(RESALE_PROFILE_REVISION, [])
    if len(prof_matches) != 1:
        problems.append(
            'transport index profile resolution failed for %s: matches=%d'
            % (RESALE_PROFILE_REVISION, len(prof_matches)))
    else:
        tprof = prof_matches[0]
        if tprof.get('manifest_sha256') != resale_manifest_sha or tprof.get('grants') != expected_grant:
            problems.append('resale transport profile manifest/grants mismatch')

    ig_paths = live['integration_gate_openapi'].get('paths', {})
    expected_ig_routes = sorted(
        path[len(READ_ROUTE_PREFIX):]
        for path in ig_paths
        if isinstance(path, str) and path.startswith(READ_ROUTE_PREFIX)
    )
    transport_resale_rows = [
        row for row in transport_rows
        if row.get('manifest_sha256') == resale_manifest_sha
    ]
    expected_queries = [row.get('query') for row in transport_resale_rows]
    if sorted(q for q in expected_queries if isinstance(q, str)) != expected_ig_routes:
        problems.append('integration-gate OpenAPI resale paths mismatch transport index')

    items = section.get('items')
    if not isinstance(items, list):
        problems.append('resale_read_routes.items must be a list')
        return {'total': 0, 'recovery': 0}

    expected_query_set = set(expected_queries)
    seen = {}
    recovery_item_from_list = None

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append('resale_read_routes.items[%d] must be an object' % idx)
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append('resale_read_routes.items[%d] missing name' % idx)
            continue
        seen[name] = seen.get(name, 0) + 1
        if name not in expected_query_set:
            problems.append('extra resale route: ' + name)
            continue

        _check_keys(item, RESALE_ITEM_KEYS, 'resale route %s' % name, problems)
        if item.get('query') != name:
            problems.append('resale route %s query mismatch: %r' % (name, item.get('query')))
        if item.get('method') != 'POST':
            problems.append('resale route %s wrong method: %r' % (name, item.get('method')))
        expected_path = READ_ROUTE_PREFIX + name
        if item.get('path') != expected_path:
            problems.append(
                'resale route %s wrong path: got %r, expected %r'
                % (name, item.get('path'), expected_path))
        if item.get('disposition') != 'BOUND':
            problems.append('resale route %s disposition must be BOUND: %r' % (name, item.get('disposition')))
        if item.get('grant') != expected_grant:
            problems.append(
                'resale route %s grant mismatch: got %r, expected %r'
                % (name, item.get('grant'), expected_grant))

        key = (resale_manifest_sha, item.get('method'), item.get('path'), item.get('query'))
        matches = [row for row in transport_rows if _binding_key(row) == key]
        if len(matches) != 1:
            problems.append(
                'resale route %s transport resolution failed: matches=%d'
                % (name, len(matches)))
        else:
            row = matches[0]
            if item.get('request_subject') != row.get('request_subject'):
                problems.append('resale route %s request_subject mismatch' % name)
            if item.get('request_schema_ref') != row.get('request_schema_ref'):
                problems.append('resale route %s request_schema_ref mismatch' % name)
            if item.get('response_envelope') != row.get('response_envelope'):
                problems.append('resale route %s response_envelope mismatch' % name)
            if item.get('response_ref') != row.get('response_ref'):
                problems.append('resale route %s response_ref mismatch' % name)
            if row.get('grants') != expected_grant:
                problems.append('resale route %s transport row grant mismatch' % name)

        ok_req, err_req = _resolve_pointer(pointer_docs, item.get('request_schema_ref'))
        if not ok_req:
            problems.append('resale route %s unresolvable request_schema_ref: %s' % (name, err_req))
        ok_resp, err_resp = _resolve_pointer(pointer_docs, item.get('response_ref'))
        if not ok_resp:
            problems.append('resale route %s unresolvable response_ref: %s' % (name, err_resp))

        if name == RECOVERY_QUERY:
            recovery_item_from_list = item

    for q in expected_queries:
        count = seen.get(q, 0)
        if count == 0:
            problems.append('missing resale route: ' + str(q))
        elif count > 1:
            problems.append('duplicate resale route: %s (%d)' % (q, count))

    rec = section.get('recovery_route')
    recovery_count = 0
    if not isinstance(rec, dict):
        problems.append('resale_read_routes.recovery_route must be an object')
    else:
        recovery_count = 1
        _check_keys(rec, RECOVERY_ROUTE_KEYS, 'resale_read_routes.recovery_route', problems)
        if rec.get('name') != RECOVERY_QUERY or rec.get('query') != RECOVERY_QUERY:
            problems.append('recovery_route must be get_operation_recovery')
        if rec.get('outside_owner_decided_reads') is not True:
            problems.append('recovery_route outside_owner_decided_reads must be true')
        if rec.get('retry_granted') is not False:
            problems.append(
                'recovery_route retry_granted promotion refused (must be false): %r'
                % (rec.get('retry_granted'),))
        if rec.get('response_variants') != ['ACCEPTED', 'CUT_AVAILABLE', 'UNKNOWN']:
            problems.append(
                'recovery_route response_variants mismatch: %r'
                % (rec.get('response_variants'),))
        if recovery_item_from_list is not None:
            for field in RESALE_ITEM_KEYS:
                if rec.get(field) != recovery_item_from_list.get(field):
                    problems.append('recovery_route %s mismatches items entry' % field)
        env = rec.get('response_envelope')
        if isinstance(env, list):
            if [e.get('status') for e in env if isinstance(e, dict)] != ['ACCEPTED', 'CUT_AVAILABLE', 'UNKNOWN']:
                problems.append('recovery_route response_envelope variants mismatch')
            if any(e.get('retry_granted') is not False for e in env if isinstance(e, dict)):
                problems.append('recovery_route response_envelope retry_granted must be false')
        outside_list = live['read_name_coverage'].get('outside_owner_decided_reads', [])
        if [e.get('name') for e in outside_list if isinstance(e, dict)] != [RECOVERY_QUERY]:
            problems.append('read_name_coverage outside_owner_decided_reads mismatch')

    for field, actual in (
        ('route_count', len(items)),
        ('data_route_count', len(items) - recovery_count),
        ('recovery_route_count', recovery_count),
    ):
        val = section.get(field)
        if not _is_exact_int(val) or val != actual:
            problems.append(
                'resale_read_routes.%s mismatch: declared %r, actual %d'
                % (field, val, actual))

    return {'total': len(items), 'recovery': recovery_count}


def _check_product_reads(record, live, problems):
    section = record.get('product_reads')
    if not isinstance(section, dict):
        problems.append('product_reads must be an object')
        return {'total': 0, 'not_bound': 0, 'needs': set()}

    _check_keys(section, PRODUCT_READS_KEYS, 'product_reads', problems)

    rnc_products = live['read_name_coverage'].get('product_reads', [])
    rnc_by_need = {
        item['screen_need']: item for item in rnc_products
        if isinstance(item, dict) and _is_nonempty_str(item.get('screen_need'))
    }
    expected_needs = [item['screen_need'] for item in rnc_products if isinstance(item, dict) and 'screen_need' in item]
    expected_set = set(expected_needs)

    # Cross-check handoff doc and transport index pending_product_reads
    handoff_needs = PENDING_ROW_RE.findall(live['resale_handoff_text'])
    if set(handoff_needs) != expected_set or len(handoff_needs) != len(expected_needs):
        problems.append('COMMERCE_RESALE_READ_TRANSPORT.md pending product reads mismatch')

    ti_pending = live['transport_index'].get('pending_product_reads', [])
    ti_needs = [item.get('screen_need') for item in ti_pending if isinstance(item, dict)]
    if set(ti_needs) != expected_set or len(ti_needs) != len(expected_needs):
        problems.append('transport index pending_product_reads mismatch')
    if any(item.get('status') != 'NOT_BOUND' for item in ti_pending if isinstance(item, dict)):
        problems.append('transport index pending_product_reads must all be NOT_BOUND')

    items = section.get('items')
    if not isinstance(items, list):
        problems.append('product_reads.items must be a list')
        return {'total': 0, 'not_bound': 0, 'needs': set()}

    seen = {}
    not_bound_count = 0

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append('product_reads.items[%d] must be an object' % idx)
            continue
        need = item.get('screen_need')
        if not _is_nonempty_str(need):
            problems.append('product_reads.items[%d] missing screen_need' % idx)
            continue
        seen[need] = seen.get(need, 0) + 1
        if need not in expected_set:
            problems.append('extra product read: ' + need)
            continue

        disp = item.get('disposition')
        if disp == 'NOT_BOUND':
            not_bound_count += 1
        else:
            problems.append(
                'product read status promotion refused (must remain NOT_BOUND): %s: %r'
                % (need, disp))

        _check_not_bound_keys(item, 'product read', need, PRODUCT_ITEM_KEYS, problems)
        src_entry = rnc_by_need[need]
        if item.get('owner') != src_entry.get('owner') or item.get('owner') != 'Product/Protocol':
            problems.append(
                'product read %s owner mismatch: got %r' % (need, item.get('owner')))
        if not _is_nonempty_str(item.get('blocker')) or item.get('blocker') != src_entry.get('blocker'):
            problems.append('product read %s blocker mismatch' % need)

    for need in expected_needs:
        count = seen.get(need, 0)
        if count == 0:
            problems.append('missing product read: ' + need)
        elif count > 1:
            problems.append('duplicate product read: %s (%d)' % (need, count))

    for field, actual in (('count', len(items)), ('not_bound', not_bound_count)):
        val = section.get(field)
        if not _is_exact_int(val) or val != actual:
            problems.append(
                'product_reads.%s mismatch: declared %r, actual %d'
                % (field, val, actual))

    return {'total': len(items), 'not_bound': not_bound_count, 'needs': expected_set}


def _check_companion_coverage(record, live, raw_bytes, problems):
    comp = live['companion_index']
    comp_path = SOURCE_PATHS['companion_evidence_index']
    comp_sha = hashlib.sha256(raw_bytes['companion_evidence_index']).hexdigest()
    expected_packs = [p['id'] for p in comp.get('packs', []) if isinstance(p, dict) and 'id' in p]
    expected_pair_count = len(comp.get('read_pairs', []))

    wpf = record.get('write_pack_families')
    pack_count = 0
    if not isinstance(wpf, dict):
        problems.append('write_pack_families must be an object')
    else:
        _check_keys(wpf, PACK_FAMILIES_KEYS, 'write_pack_families', problems)
        if wpf.get('source') != comp_path:
            problems.append('write_pack_families wrong source: %r' % (wpf.get('source'),))
        if wpf.get('sha256') != comp_sha:
            problems.append(
                'write_pack_families sha256 mismatch: declared %r, actual %s'
                % (wpf.get('sha256'), comp_sha))
        families = wpf.get('families')
        if not isinstance(families, list):
            problems.append('write_pack_families.families must be a list')
        else:
            pack_count = len(families)
            seen = {}
            for fam in families:
                seen[fam] = seen.get(fam, 0) + 1
                if fam not in expected_packs:
                    problems.append('extra write pack family: ' + str(fam))
            for fam in expected_packs:
                c = seen.get(fam, 0)
                if c == 0:
                    problems.append('missing write pack family: ' + fam)
                elif c > 1:
                    problems.append('duplicate write pack family: %s (%d)' % (fam, c))
            if families != expected_packs and len(families) == len(expected_packs) and set(families) == set(expected_packs):
                problems.append('write_pack_families order mismatch against companion index')
        if not _is_exact_int(wpf.get('count')) or wpf.get('count') != pack_count or wpf.get('count') != len(expected_packs):
            problems.append(
                'write_pack_families.count mismatch: declared %r, actual %d, expected %d'
                % (wpf.get('count'), pack_count, len(expected_packs)))

    irp = record.get('indexed_read_pairs')
    pair_count = 0
    if not isinstance(irp, dict):
        problems.append('indexed_read_pairs must be an object')
    else:
        _check_keys(irp, READ_PAIRS_KEYS, 'indexed_read_pairs', problems)
        if irp.get('source') != comp_path:
            problems.append('indexed_read_pairs wrong source: %r' % (irp.get('source'),))
        if irp.get('sha256') != comp_sha:
            problems.append(
                'indexed_read_pairs sha256 mismatch: declared %r, actual %s'
                % (irp.get('sha256'), comp_sha))
        val = irp.get('count')
        if _is_exact_int(val):
            pair_count = val
        if not _is_exact_int(val) or val != expected_pair_count:
            problems.append(
                'indexed_read_pairs.count mismatch: declared %r, expected %d'
                % (val, expected_pair_count))

    return {'packs': pack_count, 'read_pairs': pair_count}


def validate(record, live, raw_bytes):
    """Return a deterministic list of problem strings; empty means pass."""
    problems = []
    if not isinstance(record, dict):
        return ['map root must be a JSON object']

    _check_keys(record, TOP_KEYS, 'top-level', problems)

    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append(
            'wrong record_schema_version: %r' % (record.get('record_schema_version'),))
    if record.get('record_kind') != RECORD_KIND:
        problems.append('wrong record_kind: %r' % (record.get('record_kind'),))
    if type(record.get('normative')) is not bool or record.get('normative') is not False:
        problems.append('normative must be false, got %r' % (record.get('normative'),))
    if not isinstance(record.get('record_date'), str) or not DATE_RE.match(record['record_date']):
        problems.append('invalid record_date: %r' % (record.get('record_date'),))

    basis = record.get('basis')
    if not isinstance(basis, dict):
        problems.append('basis must be an object')
    else:
        _check_keys(basis, BASIS_KEYS, 'basis', problems)
        for sha_field in ('observed_origin_main', 'base_commit'):
            val = basis.get(sha_field)
            if not isinstance(val, str) or not SHA1_RE.match(val):
                problems.append('invalid basis.%s: %r' % (sha_field, val))
        if basis.get('task') != EXPECTED_TASK:
            problems.append('wrong basis.task: %r' % (basis.get('task'),))
        if basis.get('dependencies') != []:
            problems.append('wrong basis.dependencies: %r' % (basis.get('dependencies'),))
        if not _is_nonempty_str(basis.get('note')):
            problems.append('basis.note must be non-empty')

    disps = record.get('disposition_definitions')
    if not isinstance(disps, dict):
        problems.append('disposition_definitions must be an object')
    else:
        _check_keys(disps, DISPOSITION_KEYS, 'disposition_definitions', problems)
        for key in sorted(DISPOSITION_KEYS):
            if key in disps and not _is_nonempty_str(disps[key]):
                problems.append('disposition_definitions.%s must be non-empty' % key)

    _check_sources(record, raw_bytes, problems)

    pointer_docs = {
        SOURCE_PATHS['protocol_contract']: live['protocol_contract'],
        SOURCE_PATHS['fsm_command_contract']: live['fsm_contract'],
        SOURCE_PATHS['contract_only_openapi']: live['contract_only_openapi'],
        SOURCE_PATHS['integration_gate_openapi']: live['integration_gate_openapi'],
    }

    ti = live['transport_index']
    profiles_by_rev = {}
    for prof in ti.get('profiles', []):
        if isinstance(prof, dict) and _is_nonempty_str(prof.get('profile_revision')):
            profiles_by_rev.setdefault(prof['profile_revision'], []).append(prof)
    transport_rows = [row for row in ti.get('bindings', []) if isinstance(row, dict)]

    write_stats = _check_write_catalogue(record, live, pointer_docs, problems)
    rm_stats = _check_read_model_catalogue(
        record, live, pointer_docs, transport_rows, profiles_by_rev, problems)
    owner_stats = _check_owner_reads(
        record, live, pointer_docs, transport_rows, profiles_by_rev, problems)
    resale_stats = _check_resale_routes(
        record, live, pointer_docs, transport_rows, profiles_by_rev, problems)
    product_stats = _check_product_reads(record, live, problems)
    comp_stats = _check_companion_coverage(record, live, raw_bytes, problems)

    # Global missing-read rule checks
    mrr = record.get('missing_read_rule')
    if not isinstance(mrr, dict):
        problems.append('missing_read_rule must be an object')
    else:
        _check_keys(mrr, MISSING_READ_RULE_KEYS, 'missing_read_rule', problems)
        if not _is_nonempty_str(mrr.get('rule')):
            problems.append('missing_read_rule.rule must be non-empty')
        if mrr.get('applies_to') != ['owner_decided_reads', 'product_reads']:
            problems.append('missing_read_rule.applies_to mismatch: %r' % (mrr.get('applies_to'),))
        fkeys = mrr.get('forbidden_keys')
        if not isinstance(fkeys, list) or set(fkeys) != FORBIDDEN_NOT_BOUND_KEYS:
            problems.append('missing_read_rule.forbidden_keys mismatch')

    # No NOT_BOUND name may appear as a query in any transport-index row
    forbidden_queries = owner_stats['not_bound_names'] | product_stats['needs']
    write_names = set(live['protocol_contract'].get('commands', {})) | set(
        live['fsm_contract'].get('commands', {}))
    for row in transport_rows:
        q = row.get('query')
        if q in forbidden_queries:
            problems.append('not-bound read appears in transport bindings: ' + str(q))
        if q in write_names:
            problems.append('write command appears as read in transport bindings: ' + str(q))

    # Validate top-level counts against both derived and expected values
    derived_top_counts = {
        'write_commands': write_stats['total'],
        'write_core': write_stats['core'],
        'write_fsm': write_stats['fsm'],
        'semantic_conformance': write_stats['semantic'],
        'hold_semantic': write_stats['hold'],
        'read_model_actions': rm_stats['total'],
        'read_model_core': rm_stats['core'],
        'read_model_fsm': rm_stats['fsm'],
        'read_model_point_queries': rm_stats['point_queries'],
        'owner_decided_reads': owner_stats['total'],
        'owner_decided_bound': owner_stats['bound'],
        'owner_decided_not_bound': owner_stats['not_bound'],
        'resale_routes': resale_stats['total'],
        'resale_recovery_routes': resale_stats['recovery'],
        'product_reads_not_bound': product_stats['not_bound'],
        'write_pack_families': comp_stats['packs'],
        'indexed_read_pairs': comp_stats['read_pairs'],
    }
    counts = record.get('counts')
    if not isinstance(counts, dict):
        problems.append('counts must be an object')
    else:
        _check_keys(counts, set(EXPECTED_COUNTS), 'counts', problems)
        for key, expected_val in sorted(EXPECTED_COUNTS.items()):
            if key not in counts:
                continue
            val = counts[key]
            if not _is_exact_int(val):
                problems.append('counts.%s must be an int: %r' % (key, val))
                continue
            if val != derived_top_counts[key]:
                problems.append(
                    'counts.%s mismatch: declared %d, derived %d'
                    % (key, val, derived_top_counts[key]))
            if val != expected_val:
                problems.append(
                    'counts.%s unexpected value: got %d, expected %d'
                    % (key, val, expected_val))

    non_claims = record.get('non_claims')
    if not isinstance(non_claims, list) or not non_claims or not all(_is_nonempty_str(s) for s in non_claims):
        problems.append('non_claims must be a non-empty list of strings')
    else:
        joined = '\n'.join(non_claims)
        for required_phrase in ('UNVERIFIED', 'HOLD_SEMANTIC', 'NOT_BOUND', 'retry_granted: false'):
            if required_phrase not in joined:
                problems.append('non_claims missing required disclaimer: ' + required_phrase)

    return problems


def load_live(root=ROOT):
    """Load the map record and all pinned live sources without mutating anything."""
    record = json.loads((root / MAP_PATH).read_text(encoding='utf-8'))
    raw_bytes = {key: (root / path).read_bytes() for key, path in SOURCE_PATHS.items()}
    manifest_bytes = {key: (root / path).read_bytes() for key, path in MANIFEST_PATHS.items()}

    live = {
        'catalogue': load_catalogue(root),
        'binding_index': json.loads(raw_bytes['consumer_binding_index'].decode('utf-8')),
        'fixture_conformance': json.loads(raw_bytes['fixture_tuple_conformance'].decode('utf-8')),
        'read_model_profile': json.loads(raw_bytes['read_model_reference_profile'].decode('utf-8')),
        'transport_index': json.loads(raw_bytes['read_binding_by_transport'].decode('utf-8')),
        'read_name_coverage': json.loads(raw_bytes['read_name_coverage'].decode('utf-8')),
        'companion_index': json.loads(raw_bytes['companion_evidence_index'].decode('utf-8')),
        'read_model_queries_text': raw_bytes['read_model_queries'].decode('utf-8'),
        'resale_handoff_text': raw_bytes['resale_read_transport'].decode('utf-8'),
        'contract_only_openapi': json.loads(raw_bytes['contract_only_openapi'].decode('utf-8')),
        'integration_gate_openapi': json.loads(raw_bytes['integration_gate_openapi'].decode('utf-8')),
        'protocol_contract': json.loads(raw_bytes['protocol_contract'].decode('utf-8')),
        'fsm_contract': json.loads(raw_bytes['fsm_command_contract'].decode('utf-8')),
        'semantic_profile': json.loads((root / EXTRA_PROFILE_PATHS['semantic_profile']).read_text(encoding='utf-8')),
        'resale_profile': json.loads((root / EXTRA_PROFILE_PATHS['resale_profile']).read_text(encoding='utf-8')),
        'manifest_bytes': manifest_bytes,
    }
    return record, live, raw_bytes


def self_test():
    """Mutate deep-copied live inputs in memory and require each control to fail specifically."""
    record, live, raw_bytes = load_live()
    baseline = validate(record, live, raw_bytes)
    if baseline:
        print('self-test: unmodified live inputs already fail:', file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def clone():
        # Catalogue is read-only; deepcopy all mutable dicts/lists
        live_copy = {
            k: (v if k == 'catalogue' else copy.deepcopy(v))
            for k, v in live.items()
        }
        return copy.deepcopy(record), live_copy, dict(raw_bytes)

    cases = []

    # 1. Source SHA-256 drift
    r, lv, rb = clone()
    r['sources']['read_name_coverage']['sha256'] = '0' * 64
    cases.append(('source sha256 drift', (r, lv, rb),
                  'source sha256 mismatch for read_name_coverage'))

    # 2. Source Git-blob drift
    r, lv, rb = clone()
    r['sources']['protocol_contract']['gitBlob'] = '0' * 40
    cases.append(('source gitBlob drift', (r, lv, rb),
                  'source gitBlob mismatch for protocol_contract'))

    # 3. Self-pinning refused
    r, lv, rb = clone()
    r['sources']['consumer_binding_index']['path'] = MAP_PATH
    cases.append(('self-pinning refused', (r, lv, rb),
                  'source consumer_binding_index must not pin map itself'))

    # 4. Normative promoted to true
    r, lv, rb = clone()
    r['normative'] = True
    cases.append(('normative promoted to true', (r, lv, rb),
                  'normative must be false'))

    # 5. Unresolvable JSON-Pointer ref
    r, lv, rb = clone()
    r['write_catalogue']['items'][0]['request_schema_ref'] = (
        'reference/v0.3-rc1/protocol_contract.json#/commands/no_such_command'
    )
    cases.append(('unresolvable request_schema_ref', (r, lv, rb),
                  'unresolvable request_schema_ref'))

    # 6. Missing write command
    r, lv, rb = clone()
    r['write_catalogue']['items'] = [
        i for i in r['write_catalogue']['items'] if i['name'] != 'abort_effect'
    ]
    cases.append(('missing write command', (r, lv, rb),
                  'missing write command: abort_effect'))

    # 7. Duplicate write command
    r, lv, rb = clone()
    r['write_catalogue']['items'].append(copy.deepcopy(r['write_catalogue']['items'][0]))
    cases.append(('duplicate write command', (r, lv, rb),
                  'duplicate write command: abort_effect'))

    # 8. Extra write command
    r, lv, rb = clone()
    extra_cmd = copy.deepcopy(r['write_catalogue']['items'][0])
    extra_cmd['name'] = 'synthetic_write_cmd'
    extra_cmd['action'] = 'synthetic_write_cmd'
    r['write_catalogue']['items'].append(extra_cmd)
    cases.append(('extra write command', (r, lv, rb),
                  'extra write command: synthetic_write_cmd'))

    # 9. Write status promotion (HOLD_SEMANTIC -> SEMANTIC_CONFORMANCE)
    r, lv, rb = clone()
    for it in r['write_catalogue']['items']:
        if it['name'] == 'resale_close':
            it['disposition'] = 'SEMANTIC_CONFORMANCE'
            it['grant'] = r['write_catalogue']['semantic_grants']
    cases.append(('write HOLD->SEMANTIC promotion', (r, lv, rb),
                  'write command status promotion refused (must remain HOLD_SEMANTIC): resale_close'))

    # 10. Write binding_status promotion (BOOTSTRAP_SCHEMA_BOUND -> MOCK_EVIDENCE)
    r, lv, rb = clone()
    for it in r['write_catalogue']['items']:
        if it['name'] == 'resale_cancel_listing':
            it['binding_status'] = 'MOCK_EVIDENCE'
    cases.append(('write binding_status promotion', (r, lv, rb),
                  'write command resale_cancel_listing binding_status mismatch'))

    # 11. Semantic action body_schema_sha256 mismatch
    r, lv, rb = clone()
    for it in r['write_catalogue']['items']:
        if it['name'] == 'reservation_hold':
            it['body_schema_sha256'] = 'f' * 64
    cases.append(('semantic body_schema_sha256 mismatch', (r, lv, rb),
                  'write command reservation_hold body_schema_sha256 mismatch'))

    # 12. Missing point query
    r, lv, rb = clone()
    r['read_model_catalogue']['point_queries'] = [
        q for q in r['read_model_catalogue']['point_queries'] if q['name'] != 'get_show'
    ]
    cases.append(('missing point query', (r, lv, rb),
                  'missing point query: get_show'))

    # 13. Duplicate point query
    r, lv, rb = clone()
    r['read_model_catalogue']['point_queries'].append(
        copy.deepcopy(r['read_model_catalogue']['point_queries'][0]))
    cases.append(('duplicate point query', (r, lv, rb),
                  'duplicate point query: get_show'))

    # 14. Point query status promotion
    r, lv, rb = clone()
    r['read_model_catalogue']['point_queries'][0]['disposition'] = 'SEMANTIC_CONFORMANCE'
    cases.append(('point query status promotion', (r, lv, rb),
                  'point query status promotion refused'))

    # 15. Point query grant widening
    r, lv, rb = clone()
    r['read_model_catalogue']['point_queries'][0]['grant'] = 'local fixture resale reads only'
    cases.append(('point query grant widening', (r, lv, rb),
                  'point query grant promotion refused'))

    # 16. Missing owner-decided read
    r, lv, rb = clone()
    r['owner_decided_reads']['items'] = [
        i for i in r['owner_decided_reads']['items'] if i['name'] != 'get_booking'
    ]
    cases.append(('missing owner-decided read', (r, lv, rb),
                  'missing owner-decided read: get_booking'))

    # 17. Duplicate owner-decided read
    r, lv, rb = clone()
    r['owner_decided_reads']['items'].append(
        copy.deepcopy(r['owner_decided_reads']['items'][0]))
    cases.append(('duplicate owner-decided read', (r, lv, rb),
                  'duplicate owner-decided read: get_show'))

    # 18. Cross-transport swap on BOUND owner read (local get_listing -> resale route)
    r, lv, rb = clone()
    resale_sha = r['resale_read_routes']['manifest_sha256']
    resale_listing = next(
        it for it in r['resale_read_routes']['items'] if it['name'] == 'get_listing'
    )
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'get_listing':
            it['binding'] = {
                'manifest_sha256': resale_sha,
                'method': 'POST',
                'path': resale_listing['path'],
                'query': 'get_listing',
                'profile_revision': RESALE_PROFILE_REVISION,
                'grants': resale_listing['grant'],
            }
            it['request_subject'] = resale_listing['request_subject']
            it['request_schema_ref'] = resale_listing['request_schema_ref']
            it['response_envelope'] = copy.deepcopy(resale_listing['response_envelope'])
            it['response_ref'] = resale_listing['response_ref']
            it['grant'] = resale_listing['grant']
    cases.append(('cross-transport swap on BOUND owner read', (r, lv, rb),
                  'bound owner read get_listing cross-transport or binding mismatch on profile_revision'))

    # 19. BOUND owner read grant mismatch
    r, lv, rb = clone()
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'get_show':
            it['grant'] = 'local fixture resale reads only'
    cases.append(('BOUND owner read grant mismatch', (r, lv, rb),
                  'owner read get_show grant mismatch'))

    # 20. BOUND owner read manifest digest mismatch
    r, lv, rb = clone()
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'get_show':
            it['binding']['manifest_sha256'] = '1' * 64
    cases.append(('BOUND owner read manifest digest mismatch', (r, lv, rb),
                  'owner read get_show transport binding missing'))

    # 21. Ambiguous transport-index binding row
    r, lv, rb = clone()
    lv['transport_index']['bindings'].append(
        copy.deepcopy(lv['transport_index']['bindings'][0]))
    cases.append(('ambiguous transport binding row', (r, lv, rb),
                  'owner read get_show transport binding ambiguous'))

    # 22. Owner NOT_BOUND promoted to BOUND
    r, lv, rb = clone()
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'list_shows':
            it.clear()
            it.update({
                'name': 'list_shows',
                'disposition': 'BOUND',
                'binding': copy.deepcopy(r['owner_decided_reads']['items'][0]['binding']),
                'request_subject': 'body.show_id',
                'request_schema_ref': r['owner_decided_reads']['items'][0]['request_schema_ref'],
                'response_envelope': copy.deepcopy(r['owner_decided_reads']['items'][0]['response_envelope']),
                'response_ref': r['owner_decided_reads']['items'][0]['response_ref'],
                'grant': 'none',
            })
    cases.append(('Astra NOT_BOUND promoted to BOUND', (r, lv, rb),
                  'owner-decided read status promotion refused (must remain NOT_BOUND): list_shows'))

    # 23. Write-as-read substitution on list_shows
    r, lv, rb = clone()
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'list_shows':
            it['command'] = 'reservation_register_show'
    cases.append(('write-as-read substitution on list_shows', (r, lv, rb),
                  'not-bound owner read write-as-read substitution refused (forbidden key command): list_shows'))

    # 23b. Binding key injected on NOT_BOUND list_shows
    r, lv, rb = clone()
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'list_shows':
            it['binding'] = {'method': 'POST', 'path': LOCAL_CALL_PATH}
    cases.append(('binding key injected on list_shows', (r, lv, rb),
                  'not-bound owner read must not have binding: list_shows'))

    # 23c. get_operation_recovery smuggled into owner_decided_reads
    r, lv, rb = clone()
    smuggled = copy.deepcopy(r['owner_decided_reads']['items'][0])
    smuggled['name'] = RECOVERY_QUERY
    r['owner_decided_reads']['items'].append(smuggled)
    cases.append(('get_operation_recovery smuggled into owner_decided_reads', (r, lv, rb),
                  'outside recovery route listed in owner_decided_reads: get_operation_recovery'))

    # 24. Fallback injection on list_bookings
    r, lv, rb = clone()
    for it in r['owner_decided_reads']['items']:
        if it['name'] == 'list_bookings':
            it['fallback'] = 'get_booking'
    cases.append(('fallback injection on list_bookings', (r, lv, rb),
                  'not-bound owner read fallback/substitution refused (forbidden key fallback): list_bookings'))

    # 25. Missing resale route
    r, lv, rb = clone()
    r['resale_read_routes']['items'] = [
        i for i in r['resale_read_routes']['items'] if i['name'] != 'get_settlement'
    ]
    cases.append(('missing resale route', (r, lv, rb),
                  'missing resale route: get_settlement'))

    # 26. Duplicate resale route
    r, lv, rb = clone()
    r['resale_read_routes']['items'].append(
        copy.deepcopy(r['resale_read_routes']['items'][0]))
    cases.append(('duplicate resale route', (r, lv, rb),
                  'duplicate resale route: list_open_listings'))

    # 26b. Extra seventh resale route refused
    r, lv, rb = clone()
    seventh = copy.deepcopy(r['resale_read_routes']['items'][0])
    seventh['name'] = 'get_extra_resale'
    seventh['query'] = 'get_extra_resale'
    seventh['path'] = READ_ROUTE_PREFIX + 'get_extra_resale'
    r['resale_read_routes']['items'].append(seventh)
    cases.append(('extra seventh resale route refused', (r, lv, rb),
                  'extra resale route: get_extra_resale'))

    # 27. Recovery route retry_granted promoted to true
    r, lv, rb = clone()
    r['resale_read_routes']['recovery_route']['retry_granted'] = True
    cases.append(('recovery retry_granted promoted to true', (r, lv, rb),
                  'recovery_route retry_granted promotion refused'))

    # 28. Missing product read
    r, lv, rb = clone()
    r['product_reads']['items'] = [
        i for i in r['product_reads']['items'] if i['screen_need'] != 'Product search'
    ]
    cases.append(('missing product read', (r, lv, rb),
                  'missing product read: Product search'))

    # 29. Duplicate product read
    r, lv, rb = clone()
    r['product_reads']['items'].append(copy.deepcopy(r['product_reads']['items'][0]))
    cases.append(('duplicate product read', (r, lv, rb),
                  'duplicate product read: Product search'))

    # 30. Product read status promotion (NOT_BOUND -> BOUND)
    r, lv, rb = clone()
    r['product_reads']['items'][0]['disposition'] = 'BOUND'
    cases.append(('product read promoted to BOUND', (r, lv, rb),
                  'product read status promotion refused (must remain NOT_BOUND): Product search'))

    # 31. Write-as-read substitution on product read
    r, lv, rb = clone()
    r['product_reads']['items'][0]['command'] = 'resale_list_resale'
    cases.append(('write-as-read substitution on product read', (r, lv, rb),
                  'product read write-as-read substitution refused (forbidden key command): Product search'))

    # 32. Cross-transport route injection on product read
    r, lv, rb = clone()
    r['product_reads']['items'][1]['route'] = '/x-kix-contract-only/read/get_listing'
    cases.append(('route injection on product read', (r, lv, rb),
                  'product read cross-transport/route binding refused (forbidden key route): Product detail'))

    # 33. NOT_BOUND read injected into transport index bindings
    r, lv, rb = clone()
    bad_row = copy.deepcopy(lv['transport_index']['bindings'][0])
    bad_row['query'] = 'list_shows'
    lv['transport_index']['bindings'].append(bad_row)
    cases.append(('NOT_BOUND read injected into transport index', (r, lv, rb),
                  'not-bound read appears in transport bindings: list_shows'))

    # 33b. Write command injected as read into transport index bindings
    r, lv, rb = clone()
    write_row = copy.deepcopy(lv['transport_index']['bindings'][0])
    write_row['query'] = 'resale_list_resale'
    lv['transport_index']['bindings'].append(write_row)
    cases.append(('write command injected into transport index', (r, lv, rb),
                  'write command appears as read in transport bindings: resale_list_resale'))

    # 33c. read_model_catalogue semantic_status promoted
    r, lv, rb = clone()
    r['read_model_catalogue']['semantic_status'] = 'SEMANTIC_CONFORMANCE'
    cases.append(('read_model_catalogue semantic_status promoted', (r, lv, rb),
                  'read_model_catalogue semantic_status promotion refused'))

    # 34. Missing write pack family
    r, lv, rb = clone()
    r['write_pack_families']['families'].pop()
    cases.append(('missing write pack family', (r, lv, rb),
                  'missing write pack family: refund_after_resale_transfer'))

    # 35. Mismatched indexed_read_pairs count
    r, lv, rb = clone()
    r['indexed_read_pairs']['count'] = 90
    cases.append(('indexed_read_pairs count mismatch', (r, lv, rb),
                  'indexed_read_pairs.count mismatch'))

    # 36. Top-level counts mismatch
    r, lv, rb = clone()
    r['counts']['semantic_conformance'] = 29
    cases.append(('top-level counts mismatch', (r, lv, rb),
                  'counts.semantic_conformance mismatch'))

    for label, inputs, marker in cases:
        found = validate(*inputs)
        if not any(marker in item for item in found):
            print(
                'self-test: failed to detect %s (expected marker %r, got %r)'
                % (label, marker, found),
                file=sys.stderr,
            )
            return 1
        print('self-test: detected ' + label)

    # Confirm original inputs remain unmodified and still pass
    after = validate(record, live, raw_bytes)
    if after:
        print('self-test: live inputs mutated during self-test: ' + repr(after), file=sys.stderr)
        return 1

    print('self-test: pass (%d negative controls)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_commerce_consumer_interface_map.py [--self-test]', file=sys.stderr)
        return 2
    if argv == ['--self-test']:
        return self_test()
    try:
        record, live, raw_bytes = load_live()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('commerce consumer interface map input error: ' + str(error), file=sys.stderr)
        return 1
    problems = validate(record, live, raw_bytes)
    if problems:
        print('commerce consumer interface map check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    c = record['counts']
    print(
        'commerce consumer interface map ok: '
        'write=%d(core=%d,fsm=%d,semantic=%d,hold=%d) '
        'read_model=%d(%d/%d/%d) '
        'owner_reads=%d(bound=%d,not_bound=%d) '
        'resale_routes=%d(data=%d,recovery=%d) '
        'product_reads=%d(not_bound=%d) '
        'packs=%d read_pairs=%d'
        % (
            c['write_commands'], c['write_core'], c['write_fsm'],
            c['semantic_conformance'], c['hold_semantic'],
            c['read_model_actions'], c['read_model_core'],
            c['read_model_fsm'], c['read_model_point_queries'],
            c['owner_decided_reads'], c['owner_decided_bound'],
            c['owner_decided_not_bound'],
            c['resale_routes'], c['resale_routes'] - c['resale_recovery_routes'],
            c['resale_recovery_routes'],
            c['product_reads_not_bound'], c['product_reads_not_bound'],
            c['write_pack_families'], c['indexed_read_pairs'],
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
