#!/usr/bin/env python3
"""Check docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP.md and its JSON record.

Stdlib only; read-only verification against live repository inputs. Verifies
digest/profile/route/catalogue pins, per-clause status rules, Counts line,
UNDETERMINED preservation, and textual existence + JSON parseability + absence
of skip markers for every evidence citation. Never executes cited tests and
makes no semantic coverage, review, acceptance, or production readiness claim.

--self-test mutates deep-copied live inputs in memory only and requires every
negative control to trigger its specific diagnostic rule.
"""
import ast
import copy
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MAP_PATH = 'docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP.md'
RECORD_PATH = 'docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json'
SELF_PATH = 'scripts/check_read_model_queries_evidence_map.py'

SCHEMA_VERSION = 'kix-read-model-queries-evidence-map/1'

LOCKED_BLOBS = {
    'runtime/crates/kix-kernel/src/lib.rs':
        '69564b166f0c27f9af5d8422f0a466b18d74c20f',
    'runtime/crates/kix-kernel/tests/quarantine_capacity.rs':
        'b607996c83a119c349f1cc90469ac1ba82764e20',
}

EXPECTED_SOURCES = {
    'read_model_contract': 'docs/contracts/READ_MODEL_QUERIES.md',
    'transport_index': 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json',
    'read_name_coverage': 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json',
    'source_map': 'docs/contracts/READ_MODEL_SOURCE_MAP.md',
    'core_catalogue': 'reference/v0.3-rc1/protocol_contract.json',
    'read_catalogue': 'docs/contracts/openapi/kix-protocol.contract-only.openapi.json',
    'fsm_catalogue': 'docs/contracts/openapi/fsm-command-contract.json',
}

LOCAL_PROFILE = 'read-model-reference-1'
LOCAL_MANIFEST_PATH = 'sdk/compat/manifests/manifest.read-model-reference-1.json'
LOCAL_MANIFEST_SHA256 = (
    '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8'
)
LOCAL_PROFILE_PATH = 'sdk/compat/profiles/read-model-reference-1.profile.json'
LOCAL_PROFILE_SHA256 = (
    'a80f14f0a1ad12ca4c282f2ecf3f81822c567dd936ec20734e0733b3d5e82f00'
)
LOCAL_PATH = '/x-kix-contract-only/local-call'
LOCAL_GRANT = 'none'
LOCAL_SEMANTIC_STATUS = 'HOLD_SEMANTIC'

RESALE_PROFILE = 'commerce-resale-read-transport-1'
RESALE_MANIFEST_PATH = 'sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json'
RESALE_MANIFEST_SHA256 = (
    'a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe'
)
RESALE_PROFILE_PATH = 'sdk/compat/profiles/commerce-resale-read-transport-1.profile.json'
RESALE_PROFILE_SHA256 = (
    'cef261993fa1371a74d12afb9266bc179839f9cb0eb3201b86a3846f0ceb1517'
)
RESALE_PREFIX = '/x-kix-contract-only/read/'
RESALE_GRANT = 'local fixture resale reads only'

EXPECTED_PROFILES = {
    LOCAL_PROFILE: {
        'profile_revision': LOCAL_PROFILE,
        'manifest_path': LOCAL_MANIFEST_PATH,
        'manifest_sha256': LOCAL_MANIFEST_SHA256,
        'profile_path': LOCAL_PROFILE_PATH,
        'profile_sha256': LOCAL_PROFILE_SHA256,
        'grants': LOCAL_GRANT,
        'semantic_consumer_status': LOCAL_SEMANTIC_STATUS,
    },
    RESALE_PROFILE: {
        'profile_revision': RESALE_PROFILE,
        'manifest_path': RESALE_MANIFEST_PATH,
        'manifest_sha256': RESALE_MANIFEST_SHA256,
        'profile_path': RESALE_PROFILE_PATH,
        'profile_sha256': RESALE_PROFILE_SHA256,
        'grants': RESALE_GRANT,
    },
}

POINT_READS = (
    'get_show',
    'get_booking',
    'get_right',
    'get_presentation',
    'get_listing',
    'get_admission',
    'get_credential',
    'get_settlement',
    'get_credit_advance',
    'get_credit_claim',
)
POINT_READ_SET = frozenset(POINT_READS)

BOUND_LIST_READS = ('list_open_listings',)
NOT_BOUND_LIST_READS = ('list_shows', 'list_bookings')
NOT_BOUND_LIST_SET = frozenset(NOT_BOUND_LIST_READS)
LIST_READS = BOUND_LIST_READS + NOT_BOUND_LIST_READS
LIST_READ_SET = frozenset(LIST_READS)

CANONICAL_OWNER_READS = POINT_READS + LIST_READS
CANONICAL_OWNER_SET = frozenset(CANONICAL_OWNER_READS)

DEDICATED_RESALE_QUERIES = (
    'list_open_listings',
    'get_listing',
    'get_right',
    'get_presentation',
    'get_settlement',
    'get_operation_recovery',
)
DEDICATED_RESALE_SET = frozenset(DEDICATED_RESALE_QUERIES)
OUTSIDE_READ_NAME = 'get_operation_recovery'

CANONICAL_PRODUCT_READS = (
    'Product search',
    'Product detail',
    'Variant selector',
    'Bid and ask quotes',
    'Offers',
    'Trade history',
    'Price series',
)
CANONICAL_PRODUCT_SET = frozenset(CANONICAL_PRODUCT_READS)

EXPECTED_UNDETERMINED = {
    'UV-VISIBILITY': '§6',
    'UV-LIMIT': '§5',
    'UV-CURSOR-LIFETIME': '§5',
    'UV-SORT-KEY': '§5',
    'UV-OPEN-PHASES': '§2.7',
    'UV-RETENTION': '§5',
}

FORBIDDEN_RESOLUTION_KEYS = frozenset({
    'value',
    'values',
    'resolution',
    'resolved',
    'decision',
    'decided',
    'default',
    'cap',
    'limit',
    'bound',
    'ttl',
    'lifetime',
    'sort_key',
    'phases',
    'policy',
    'matrix',
})

FORBIDDEN_NOT_BOUND_KEYS = frozenset({
    'binding',
    'fallback',
    'substitute',
    'command',
    'replacement',
    'profile_revision',
    'manifest_sha256',
    'method',
    'path',
    'query',
    'grants',
    'action',
    'route',
})

STATUSES = ('exercised', 'partial', 'not-bound', 'undetermined')
STATUS_SET = frozenset(STATUSES)

CLAUSE_HEADER = ['ID', 'Clause', 'Evidence', 'Status', 'Gap', 'Owner']
COUNTS_PREFIX = 'Counts:'

MUST_BE_NOT_BOUND_CLAUSES = {
    'RMQ-02-LIST-SHOWS': 'Astra',
    'RMQ-02-LIST-BOOKINGS': 'Astra',
}

MUST_BE_UNDETERMINED_CLAUSES = {
    'RMQ-02-OPEN-PHASES': 'Astra',
    'RMQ-05-LIMIT': 'Astra',
    'RMQ-05-CURSOR-LIFETIME': 'Astra',
    'RMQ-05-SORT-KEY': 'Astra',
    'RMQ-05-RETENTION': 'Astra',
    'RMQ-06-VISIBILITY-VALUES': 'Astra',
}

REQUIRED_POINT_CLAUSES = frozenset({
    'RMQ-02-GET-SHOW',
    'RMQ-02-GET-BOOKING',
    'RMQ-02-GET-RIGHT',
    'RMQ-02-GET-PRESENTATION',
    'RMQ-02-GET-LISTING',
    'RMQ-02-GET-ADMISSION',
    'RMQ-02-GET-CREDENTIAL',
    'RMQ-02-GET-SETTLEMENT',
    'RMQ-02-GET-CREDIT-ADVANCE',
    'RMQ-02-GET-CREDIT-CLAIM',
})

REQUIRED_SECTIONS = frozenset('§%d' % i for i in range(9))

TOP_KEYS = frozenset({
    'record_schema_version',
    'normative',
    'observed_origin_main',
    'sources',
    'catalogue_boundary',
    'profiles',
    'owner_decided_reads',
    'dedicated_resale_routes',
    'product_screen_reads',
    'undetermined_values',
    'clauses',
    'skipped_evidence',
    'non_claims',
})

CATALOGUE_BOUNDARY_KEYS = frozenset({
    'core_commands',
    'fsm_commands',
    'read_catalogue_actions',
    'read_catalogue_core_commands',
    'read_catalogue_reads',
    'fsm_queries',
    'read_names_in_core_commands',
    'list_reads_in_catalogue',
    'explanation',
})

BINDING_KEYS = frozenset({
    'profile_revision',
    'manifest_sha256',
    'method',
    'path',
    'query',
    'grants',
})
BOUND_READ_KEYS = frozenset({'name', 'kind', 'status', 'binding'})
NOT_BOUND_READ_KEYS = frozenset({'name', 'kind', 'status', 'owner', 'blocker'})
RESALE_ROUTE_KEYS = frozenset({
    'query',
    'method',
    'path',
    'profile_revision',
    'manifest_sha256',
    'grants',
    'outside_owner_decided_reads',
})
PRODUCT_READ_KEYS = frozenset({
    'screen_need',
    'status',
    'contract_status',
    'owner',
    'blocker',
})
UNDETERMINED_KEYS = frozenset({
    'id',
    'contract_section',
    'item',
    'classification',
    'owner',
})
CLAUSE_KEYS = frozenset({
    'id',
    'contract_section',
    'status',
    'evidence',
    'gap',
    'owner',
})

SHA1_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
CLAUSE_ID_RE = re.compile(r'^RMQ-0[0-8]-[A-Z0-9-]+$')
SECTION_RE = re.compile(r'^§([0-8])(?:\.\d+)?$')
EVIDENCE_CELL_RE = re.compile(r'^`[^`]+`(?:,\s*`[^`]+`)*$')
CITATION_RE = re.compile(r'`([^`]+)`')
SKIP_DECORATOR_NAMES = frozenset({
    'skip',
    'skipIf',
    'skipUnless',
    'expectedFailure',
})


def _is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _git_blob_sha(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _split_row(line):
    return [cell.strip() for cell in line.strip().strip('|').split('|')]


def _tables(lines):
    """Return contiguous pipe tables as (start_line_index, rows)."""
    result = []
    block = []
    start = None
    for idx, line in enumerate([*lines, '']):
        if line.startswith('|'):
            if start is None:
                start = idx
            block.append(_split_row(line))
        elif block:
            result.append((start, block))
            block = []
            start = None
    return result


def _binding_key(row):
    return (
        row.get('manifest_sha256'),
        row.get('method'),
        row.get('path'),
        row.get('query'),
    )


def _decorator_mentions_skip(dec):
    if isinstance(dec, ast.Call):
        return _decorator_mentions_skip(dec.func)
    if isinstance(dec, ast.Attribute):
        return dec.attr in SKIP_DECORATOR_NAMES
    if isinstance(dec, ast.Name):
        return dec.id in SKIP_DECORATOR_NAMES
    return False


def _body_calls_skip_test(fn_node):
    for node in ast.walk(fn_node):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == 'skipTest':
                return True
            if isinstance(func, ast.Name) and func.id == 'SkipTest':
                return True
    return False


def _check_citation(citation, read_bytes_fn, ast_cache, json_cache):
    """Validate one evidence citation.

    Returns (errors, is_skipped_in_source).
    """
    errors = []
    skipped = False

    if not _is_nonempty_str(citation):
        return ['invalid evidence citation grammar: empty citation'], False

    parts = citation.split('::')
    rel_path = parts[0].strip()
    if (not rel_path or rel_path.startswith('/') or '\\' in rel_path
            or '..' in rel_path.split('/')):
        return ['citation path is not repo-relative: ' + citation], False
    if rel_path.startswith('reference/v0.3-rc1/'):
        return ['forbidden reference citation: ' + citation], False

    raw = read_bytes_fn(rel_path)
    if raw is None:
        return ['missing evidence file: ' + citation], False
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        return ['evidence file is not UTF-8: ' + citation], False

    if len(parts) == 1:
        if rel_path.endswith('.json'):
            if rel_path not in json_cache:
                try:
                    json_cache[rel_path] = (True, json.loads(text))
                except json.JSONDecodeError as exc:
                    json_cache[rel_path] = (False, str(exc))
            ok, detail = json_cache[rel_path]
            if not ok:
                errors.append('invalid JSON vector %s: %s' % (rel_path, detail))
        elif re.fullmatch(r'scripts/check_[A-Za-z0-9_]+\.py', rel_path):
            if rel_path not in ast_cache:
                try:
                    ast_cache[rel_path] = (True, ast.parse(text, filename=rel_path))
                except SyntaxError as exc:
                    ast_cache[rel_path] = (False, str(exc))
            ok, detail = ast_cache[rel_path]
            if not ok:
                errors.append('invalid checker syntax %s: %s' % (rel_path, detail))
        else:
            errors.append('invalid evidence citation grammar: ' + citation)
        return errors, skipped

    if len(parts) == 3 and rel_path.endswith('.py'):
        cls_name, method_name = parts[1].strip(), parts[2].strip()
        if (not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', cls_name)
                or not re.fullmatch(r'test_[A-Za-z0-9_]+', method_name)):
            return ['invalid evidence citation grammar: ' + citation], False
        if rel_path not in ast_cache:
            try:
                ast_cache[rel_path] = (True, ast.parse(text, filename=rel_path))
            except SyntaxError as exc:
                ast_cache[rel_path] = (False, str(exc))
        ok, tree = ast_cache[rel_path]
        if not ok:
            return ['invalid Python syntax %s: %s' % (rel_path, tree)], False
        cls_node = next(
            (n for n in tree.body
             if isinstance(n, ast.ClassDef) and n.name == cls_name),
            None,
        )
        if cls_node is None:
            return ['missing test class: ' + citation], False
        fn_node = next(
            (n for n in cls_node.body
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
             and n.name == method_name),
            None,
        )
        if fn_node is None:
            return ['missing test method: ' + citation], False
        if (any(_decorator_mentions_skip(d) for d in cls_node.decorator_list)
                or any(_decorator_mentions_skip(d) for d in fn_node.decorator_list)
                or _body_calls_skip_test(fn_node)):
            skipped = True
        return errors, skipped

    if len(parts) == 2 and rel_path.endswith('.test.mjs'):
        test_name = parts[1].strip()
        if not test_name:
            return ['invalid evidence citation grammar: ' + citation], False
        escaped = re.escape(test_name)
        active_pat = re.compile(
            r"""\btest\(\s*(['"])%s\1\s*,""" % escaped)
        skip_pat = re.compile(
            r"""\btest\.skip\(\s*(['"])%s\1|\btest\(\s*(['"])%s\2\s*,\s*\{[^}]*\bskip\s*:"""
            % (escaped, escaped))
        if skip_pat.search(text):
            skipped = True
            return errors, skipped
        if not active_pat.search(text):
            return ['missing node test: ' + citation], False
        return errors, skipped

    return ['invalid evidence citation grammar: ' + citation], False


def validate(map_text, record, files, root=ROOT):
    """Validate map_text and record against live/injected files.

    Returns a deterministic list of problem strings; empty means pass.
    """
    problems = []
    disk_cache = {}
    ast_cache = {}
    json_cache = {}

    def read_bytes(rel):
        if files is not None and rel in files:
            return files[rel]
        if rel not in disk_cache:
            try:
                disk_cache[rel] = (root / rel).read_bytes()
            except OSError:
                disk_cache[rel] = None
        return disk_cache[rel]

    def read_text(rel):
        raw = read_bytes(rel)
        if raw is None:
            return None
        try:
            return raw.decode('utf-8')
        except UnicodeDecodeError:
            return None

    def read_json(rel):
        text = read_text(rel)
        if text is None:
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return None

    # 1. Locked kernel blobs.
    for path, expected_blob in sorted(LOCKED_BLOBS.items()):
        data = read_bytes(path)
        if data is None:
            problems.append('locked file missing: ' + path)
        elif _git_blob_sha(data) != expected_blob:
            problems.append('locked blob mismatch: ' + path)

    if not isinstance(map_text, str):
        return problems + ['map_text must be a string']
    if not isinstance(record, dict):
        return problems + ['record root must be a JSON object']

    # 2. Top-level JSON structure.
    missing_top = sorted(TOP_KEYS - set(record))
    extra_top = sorted(set(record) - TOP_KEYS)
    if missing_top:
        problems.append('missing top-level keys: ' + ', '.join(missing_top))
    if extra_top:
        problems.append('unexpected top-level keys: ' + ', '.join(extra_top))

    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append(
            'wrong record_schema_version: %r'
            % (record.get('record_schema_version'),))
    if type(record.get('normative')) is not bool or record.get('normative') is not False:
        problems.append('normative must be false, got %r' % (record.get('normative'),))
    observed = record.get('observed_origin_main')
    if not isinstance(observed, str) or not SHA1_RE.match(observed):
        problems.append('invalid observed_origin_main SHA: %r' % (observed,))

    non_claims = record.get('non_claims')
    if (not isinstance(non_claims, list) or not non_claims
            or any(not _is_nonempty_str(item) for item in non_claims)):
        problems.append('non_claims must be a non-empty list of strings')

    skipped_raw = record.get('skipped_evidence')
    skipped_set = set()
    if not isinstance(skipped_raw, list):
        problems.append('skipped_evidence must be a list')
    else:
        for idx, item in enumerate(skipped_raw):
            if not _is_nonempty_str(item):
                problems.append('skipped_evidence[%d] must be a non-empty string' % idx)
            elif item in skipped_set:
                problems.append('duplicate skipped_evidence entry: ' + item)
            else:
                skipped_set.add(item)

    # 3. Sources & digest pins.
    sources = record.get('sources')
    if not isinstance(sources, dict):
        problems.append('sources must be an object')
    else:
        missing_src = sorted(set(EXPECTED_SOURCES) - set(sources))
        extra_src = sorted(set(sources) - set(EXPECTED_SOURCES))
        if missing_src:
            problems.append('missing source entries: ' + ', '.join(missing_src))
        if extra_src:
            problems.append('unexpected source entries: ' + ', '.join(extra_src))
        for key, expected_path in sorted(EXPECTED_SOURCES.items()):
            entry = sources.get(key)
            if entry is None:
                continue
            if not isinstance(entry, dict):
                problems.append('source entry %s must be an object' % key)
                continue
            if set(entry) != {'path', 'sha256'}:
                problems.append(
                    'source entry %s must have keys path, sha256; got %s'
                    % (key, ', '.join(sorted(entry))))
            if entry.get('path') != expected_path:
                problems.append(
                    'source path mismatch for %s: got %r, expected %r'
                    % (key, entry.get('path'), expected_path))
            digest = entry.get('sha256')
            if not isinstance(digest, str) or not SHA256_RE.match(digest):
                problems.append('invalid source sha256 for %s: %r' % (key, digest))
            else:
                raw = read_bytes(expected_path)
                if raw is None:
                    problems.append('missing source file for %s: %s' % (key, expected_path))
                else:
                    actual = _sha256(raw)
                    if digest != actual:
                        problems.append(
                            'source sha256 mismatch for %s: declared %s, actual %s'
                            % (key, digest, actual))

    # Contract check: all 13 canonical names present in READ_MODEL_QUERIES.md.
    contract_text = read_text(EXPECTED_SOURCES['read_model_contract'])
    if contract_text is None:
        problems.append('unreadable contract: ' + EXPECTED_SOURCES['read_model_contract'])
    else:
        for name in CANONICAL_OWNER_READS:
            if '`%s`' % name not in contract_text:
                problems.append('contract missing read name: ' + name)

    # 4. Catalogue boundary live cross-check (40 core vs 94 read-model catalogue).
    core_doc = read_json(EXPECTED_SOURCES['core_catalogue'])
    fsm_doc = read_json(EXPECTED_SOURCES['fsm_catalogue'])
    read_cat_doc = read_json(EXPECTED_SOURCES['read_catalogue'])

    cb = record.get('catalogue_boundary')
    if not isinstance(cb, dict):
        problems.append('catalogue_boundary must be an object')
    else:
        if set(cb) != CATALOGUE_BOUNDARY_KEYS:
            missing_cb = sorted(CATALOGUE_BOUNDARY_KEYS - set(cb))
            extra_cb = sorted(set(cb) - CATALOGUE_BOUNDARY_KEYS)
            if missing_cb:
                problems.append('catalogue_boundary missing keys: ' + ', '.join(missing_cb))
            if extra_cb:
                problems.append('catalogue_boundary unexpected keys: ' + ', '.join(extra_cb))
        expected_cb_ints = {
            'core_commands': 40,
            'fsm_commands': 44,
            'read_catalogue_actions': 94,
            'read_catalogue_core_commands': 40,
            'read_catalogue_reads': 10,
            'fsm_queries': 10,
        }
        for key, want in sorted(expected_cb_ints.items()):
            val = cb.get(key)
            if type(val) is not int or val != want:
                problems.append(
                    'catalogue_boundary %s mismatch: got %r, expected %d'
                    % (key, val, want))
        for bkey in ('read_names_in_core_commands', 'list_reads_in_catalogue'):
            val = cb.get(bkey)
            if type(val) is not bool or val is not False:
                problems.append('catalogue_boundary %s must be false, got %r' % (bkey, val))
        expl = cb.get('explanation')
        if not _is_nonempty_str(expl) or '40' not in expl or '94' not in expl:
            problems.append(
                'catalogue_boundary explanation must describe the 40-key vs 94-action boundary')

    if not isinstance(core_doc, dict) or not isinstance(core_doc.get('commands'), dict):
        problems.append('unreadable or malformed core_catalogue commands')
    else:
        core_cmds = core_doc['commands']
        if len(core_cmds) != 40:
            problems.append('core_catalogue commands count mismatch: %d != 40' % len(core_cmds))
        for name in CANONICAL_OWNER_READS:
            if name in core_cmds:
                problems.append('read name in core_catalogue commands: ' + name)

    if not isinstance(fsm_doc, dict):
        problems.append('unreadable or malformed fsm_catalogue')
    else:
        fsm_cmds = fsm_doc.get('commands')
        fsm_queries = fsm_doc.get('queries')
        if not isinstance(fsm_cmds, dict) or len(fsm_cmds) != 44:
            problems.append('fsm_catalogue commands count mismatch: expected 44')
        else:
            for name in CANONICAL_OWNER_READS:
                if name in fsm_cmds:
                    problems.append('read name in fsm_catalogue commands: ' + name)
        if not isinstance(fsm_queries, dict) or set(fsm_queries) != POINT_READ_SET:
            problems.append(
                'fsm_catalogue queries mismatch: expected exact 10 point reads')

    if not isinstance(read_cat_doc, dict):
        problems.append('unreadable or malformed read_catalogue')
    else:
        body_map = read_cat_doc.get('x-kix-action-body-map')
        local_ops = read_cat_doc.get('x-kix-local-call-operations')
        enum_list = (
            read_cat_doc.get('components', {})
            .get('schemas', {})
            .get('LocalCallEnvelope', {})
            .get('properties', {})
            .get('action', {})
            .get('enum')
        )
        if not isinstance(body_map, dict) or len(body_map) != 94:
            problems.append('read_catalogue x-kix-action-body-map count mismatch: expected 94')
        else:
            for name in POINT_READS:
                if name not in body_map:
                    problems.append('read_catalogue missing point read: ' + name)
            for name in LIST_READS:
                if name in body_map:
                    problems.append('read_catalogue must not include list read: ' + name)
        if not isinstance(local_ops, list) or len(local_ops) != 94:
            problems.append('read_catalogue x-kix-local-call-operations count mismatch: expected 94')
        if not isinstance(enum_list, list) or len(enum_list) != 94:
            problems.append('read_catalogue LocalCallEnvelope action enum count mismatch: expected 94')

    # 5. Transport index & coverage register loading.
    transport_index = read_json(EXPECTED_SOURCES['transport_index'])
    coverage_reg = read_json(EXPECTED_SOURCES['read_name_coverage'])

    ti_profiles_by_rev = {}
    ti_bindings = []
    ti_pending = {}
    if not isinstance(transport_index, dict):
        problems.append('unreadable transport_index')
    else:
        for idx, prof in enumerate(transport_index.get('profiles') or []):
            if isinstance(prof, dict) and _is_nonempty_str(prof.get('profile_revision')):
                ti_profiles_by_rev.setdefault(prof['profile_revision'], []).append(prof)
            else:
                problems.append('transport_index profile[%d] invalid' % idx)
        for idx, row in enumerate(transport_index.get('bindings') or []):
            if isinstance(row, dict):
                ti_bindings.append(row)
            else:
                problems.append('transport_index binding[%d] invalid' % idx)
        for idx, item in enumerate(transport_index.get('pending_product_reads') or []):
            if isinstance(item, dict) and _is_nonempty_str(item.get('screen_need')):
                ti_pending[item['screen_need']] = item
            else:
                problems.append('transport_index pending_product_reads[%d] invalid' % idx)

    cov_owner_by_name = {}
    cov_product_by_need = {}
    if not isinstance(coverage_reg, dict):
        problems.append('unreadable read_name_coverage')
    else:
        cov_summary = coverage_reg.get('summary')
        want_cov_summary = {
            'owner_decided_total': 13,
            'bound': 11,
            'not_bound': 2,
            'product_reads_total': 7,
            'product_reads_not_bound': 7,
        }
        if cov_summary != want_cov_summary:
            problems.append(
                'read_name_coverage summary mismatch: got %r, expected %r'
                % (cov_summary, want_cov_summary))
        for item in coverage_reg.get('owner_decided_reads') or []:
            if isinstance(item, dict) and _is_nonempty_str(item.get('name')):
                cov_owner_by_name[item['name']] = item
        for item in coverage_reg.get('product_reads') or []:
            if isinstance(item, dict) and _is_nonempty_str(item.get('screen_need')):
                cov_product_by_need[item['screen_need']] = item

    # 6. Profiles pin validation.
    profiles = record.get('profiles')
    seen_profiles = {}
    if not isinstance(profiles, list):
        problems.append('profiles must be a list')
        profiles = []
    for idx, prof in enumerate(profiles):
        if not isinstance(prof, dict):
            problems.append('profiles[%d] must be an object' % idx)
            continue
        rev = prof.get('profile_revision')
        if not _is_nonempty_str(rev):
            problems.append('profiles[%d] missing profile_revision' % idx)
            continue
        seen_profiles[rev] = seen_profiles.get(rev, 0) + 1
        expected = EXPECTED_PROFILES.get(rev)
        if expected is None:
            problems.append('unexpected profile_revision: ' + rev)
            continue
        if set(prof) != set(expected):
            problems.append(
                'profile keys mismatch for %s: got %s, expected %s'
                % (rev, ', '.join(sorted(prof)), ', '.join(sorted(expected))))
        for field in ('manifest_path', 'manifest_sha256', 'profile_path',
                      'profile_sha256', 'grants', 'semantic_consumer_status'):
            if field in expected and prof.get(field) != expected[field]:
                problems.append(
                    'profile %s mismatch for %s: got %r, expected %r'
                    % (field, rev, prof.get(field), expected[field]))

        # Verify against live manifest and profile file bytes.
        m_raw = read_bytes(expected['manifest_path'])
        if m_raw is None:
            problems.append('missing manifest file: ' + expected['manifest_path'])
        else:
            actual_m_sha = _sha256(m_raw)
            if prof.get('manifest_sha256') != actual_m_sha:
                problems.append(
                    'profile manifest_sha256 mismatch vs live file for %s: '
                    'record=%r live=%s'
                    % (rev, prof.get('manifest_sha256'), actual_m_sha))
            try:
                m_doc = json.loads(m_raw.decode('utf-8'))
            except (UnicodeDecodeError, json.JSONDecodeError):
                problems.append('malformed manifest JSON: ' + expected['manifest_path'])
                m_doc = None
            if isinstance(m_doc, dict):
                if m_doc.get('profile_revision') != rev:
                    problems.append('manifest profile_revision drift for ' + rev)
                if m_doc.get('profile_sha256') != prof.get('profile_sha256'):
                    problems.append(
                        'profile profile_sha256 mismatch vs manifest for %s: '
                        'record=%r manifest=%r'
                        % (rev, prof.get('profile_sha256'), m_doc.get('profile_sha256')))

        p_raw = read_bytes(expected['profile_path'])
        if p_raw is None:
            problems.append('missing profile file: ' + expected['profile_path'])
        else:
            actual_p_sha = _sha256(p_raw)
            if prof.get('profile_sha256') != actual_p_sha:
                problems.append(
                    'profile profile_sha256 mismatch vs live file for %s: '
                    'record=%r live=%s'
                    % (rev, prof.get('profile_sha256'), actual_p_sha))
            try:
                p_doc = json.loads(p_raw.decode('utf-8'))
            except (UnicodeDecodeError, json.JSONDecodeError):
                problems.append('malformed profile JSON: ' + expected['profile_path'])
                p_doc = None
            if isinstance(p_doc, dict):
                if p_doc.get('profile_revision') != rev:
                    problems.append('profile JSON profile_revision drift for ' + rev)
                if p_doc.get('grants') != prof.get('grants'):
                    problems.append(
                        'profile grants mismatch vs profile JSON for %s: '
                        'record=%r live=%r'
                        % (rev, prof.get('grants'), p_doc.get('grants')))

        # Cross-check transport index profile.
        ti_matches = ti_profiles_by_rev.get(rev, [])
        if len(ti_matches) != 1:
            problems.append(
                'transport_index profile resolution failed for %s: matches=%d'
                % (rev, len(ti_matches)))
        else:
            tip = ti_matches[0]
            if tip.get('manifest_sha256') != prof.get('manifest_sha256'):
                problems.append(
                    'profile manifest_sha256 mismatch vs transport_index for %s'
                    % rev)
            if tip.get('grants') != prof.get('grants'):
                problems.append(
                    'profile grants mismatch vs transport_index for %s' % rev)
            if rev == LOCAL_PROFILE and tip.get('semanticConsumerStatus') != LOCAL_SEMANTIC_STATUS:
                problems.append(
                    'transport_index semanticConsumerStatus mismatch for ' + rev)

    for rev in sorted(EXPECTED_PROFILES):
        count = seen_profiles.get(rev, 0)
        if count == 0:
            problems.append('missing profile entry: ' + rev)
        elif count > 1:
            problems.append('duplicate profile entry: %s (%d)' % (rev, count))

    # 7. owner_decided_reads validation (13 names).
    expected_bound_reads = {
        name: {
            'profile_revision': LOCAL_PROFILE,
            'manifest_sha256': LOCAL_MANIFEST_SHA256,
            'method': 'POST',
            'path': LOCAL_PATH,
            'query': name,
            'grants': LOCAL_GRANT,
        }
        for name in POINT_READS
    }
    expected_bound_reads['list_open_listings'] = {
        'profile_revision': RESALE_PROFILE,
        'manifest_sha256': RESALE_MANIFEST_SHA256,
        'method': 'POST',
        'path': RESALE_PREFIX + 'list_open_listings',
        'query': 'list_open_listings',
        'grants': RESALE_GRANT,
    }

    owner_reads = record.get('owner_decided_reads')
    seen_owner = {}
    if not isinstance(owner_reads, list):
        problems.append('owner_decided_reads must be a list')
        owner_reads = []
    for idx, entry in enumerate(owner_reads):
        if not isinstance(entry, dict):
            problems.append('owner_decided_reads[%d] must be an object' % idx)
            continue
        name = entry.get('name')
        if not _is_nonempty_str(name):
            problems.append('owner_decided_reads[%d] missing name' % idx)
            continue
        seen_owner[name] = seen_owner.get(name, 0) + 1
        if name not in CANONICAL_OWNER_SET:
            problems.append('unexpected owner-decided read: ' + name)
            continue

        want_kind = 'point' if name in POINT_READ_SET else 'list'
        if entry.get('kind') != want_kind:
            problems.append(
                'wrong kind for %s: got %r, expected %r'
                % (name, entry.get('kind'), want_kind))

        status = entry.get('status')
        if name in NOT_BOUND_LIST_SET:
            if status != 'NOT_BOUND':
                problems.append('promoted list read: %s (status=%r)' % (name, status))
            for fkey in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(entry)):
                problems.append(
                    'promoted list read: %s has forbidden key %s' % (name, fkey))
            extra = sorted(set(entry) - NOT_BOUND_READ_KEYS - FORBIDDEN_NOT_BOUND_KEYS)
            if extra:
                problems.append(
                    'not-bound list read %s unexpected keys: %s' % (name, ', '.join(extra)))
            if entry.get('owner') != 'Astra':
                problems.append(
                    'wrong owner for %s: got %r, expected Astra' % (name, entry.get('owner')))
            if not _is_nonempty_str(entry.get('blocker')):
                problems.append('missing blocker for %s' % name)
            cov_entry = cov_owner_by_name.get(name)
            if cov_entry and cov_entry.get('status') != 'NOT_BOUND':
                problems.append('read_name_coverage drift for ' + name)
        else:
            if status != 'BOUND':
                problems.append('expected BOUND for %s, got %r' % (name, status))
            if set(entry) != BOUND_READ_KEYS:
                problems.append(
                    'bound read %s keys mismatch: got %s'
                    % (name, ', '.join(sorted(entry))))
            binding = entry.get('binding')
            if not isinstance(binding, dict):
                problems.append('bound read %s binding must be an object' % name)
                continue
            if set(binding) != BINDING_KEYS:
                problems.append(
                    'bound read %s binding keys mismatch: got %s'
                    % (name, ', '.join(sorted(binding))))
            want_b = expected_bound_reads[name]
            for field in ('profile_revision', 'manifest_sha256', 'method',
                          'path', 'query', 'grants'):
                if binding.get(field) != want_b[field]:
                    problems.append(
                        'binding %s mismatch for %s: got %r, expected %r'
                        % (field, name, binding.get(field), want_b[field]))
            key = _binding_key(binding)
            matches = [row for row in ti_bindings if _binding_key(row) == key]
            if len(matches) != 1:
                problems.append(
                    'transport binding resolution failed for %s: matches=%d'
                    % (name, len(matches)))
            elif matches[0].get('grants') != binding.get('grants'):
                problems.append('transport binding grants mismatch for ' + name)
            cov_entry = cov_owner_by_name.get(name)
            if cov_entry:
                if cov_entry.get('status') != 'BOUND' or cov_entry.get('binding') != binding:
                    problems.append('read_name_coverage binding mismatch for ' + name)

    for name in POINT_READS:
        count = seen_owner.get(name, 0)
        if count == 0:
            problems.append('missing point read: ' + name)
        elif count > 1:
            problems.append('duplicate point read: %s (%d)' % (name, count))
    for name in LIST_READS:
        count = seen_owner.get(name, 0)
        if count == 0:
            problems.append('missing list read: ' + name)
        elif count > 1:
            problems.append('duplicate list read: %s (%d)' % (name, count))

    # Ensure no NOT_BOUND list read or product read appears in transport bindings.
    for row in ti_bindings:
        q = row.get('query')
        p = row.get('path') or ''
        if q in NOT_BOUND_LIST_SET or any(p.endswith('/' + nb) for nb in NOT_BOUND_LIST_READS):
            problems.append('promoted list read in transport_index bindings: ' + str(q))
        if q in CANONICAL_PRODUCT_SET:
            problems.append('product screen read in transport_index bindings: ' + str(q))

    # 8. dedicated_resale_routes validation (6 routes).
    routes = record.get('dedicated_resale_routes')
    seen_routes = {}
    if not isinstance(routes, list):
        problems.append('dedicated_resale_routes must be a list')
        routes = []
    for idx, route in enumerate(routes):
        if not isinstance(route, dict):
            problems.append('dedicated_resale_routes[%d] must be an object' % idx)
            continue
        query = route.get('query')
        if not _is_nonempty_str(query):
            problems.append('dedicated_resale_routes[%d] missing query' % idx)
            continue
        seen_routes[query] = seen_routes.get(query, 0) + 1
        if query in NOT_BOUND_LIST_SET:
            problems.append('promoted list read in dedicated_resale_routes: ' + query)
            continue
        if query not in DEDICATED_RESALE_SET:
            problems.append('unexpected dedicated resale route: ' + query)
            continue
        if set(route) != RESALE_ROUTE_KEYS:
            problems.append(
                'dedicated resale route %s keys mismatch: got %s'
                % (query, ', '.join(sorted(route))))
        want_path = RESALE_PREFIX + query
        if route.get('method') != 'POST':
            problems.append('route method mismatch for %s: %r' % (query, route.get('method')))
        if route.get('path') != want_path:
            problems.append(
                'route path mismatch for %s: got %r, expected %r'
                % (query, route.get('path'), want_path))
        if route.get('profile_revision') != RESALE_PROFILE:
            problems.append(
                'route profile_revision mismatch for %s: %r'
                % (query, route.get('profile_revision')))
        if route.get('manifest_sha256') != RESALE_MANIFEST_SHA256:
            problems.append(
                'route manifest_sha256 mismatch for %s: %r'
                % (query, route.get('manifest_sha256')))
        if route.get('grants') != RESALE_GRANT:
            problems.append(
                'route grants mismatch for %s: %r' % (query, route.get('grants')))
        want_outside = (query == OUTSIDE_READ_NAME)
        if (type(route.get('outside_owner_decided_reads')) is not bool
                or route.get('outside_owner_decided_reads') is not want_outside):
            problems.append(
                'route outside_owner_decided_reads mismatch for %s: got %r, expected %r'
                % (query, route.get('outside_owner_decided_reads'), want_outside))
        rkey = _binding_key(route)
        matches = [row for row in ti_bindings if _binding_key(row) == rkey]
        if len(matches) != 1:
            problems.append(
                'dedicated resale route missing from transport_index: %s (matches=%d)'
                % (query, len(matches)))
        elif matches[0].get('grants') != route.get('grants'):
            problems.append('dedicated resale route grants mismatch vs transport_index: ' + query)

    for query in DEDICATED_RESALE_QUERIES:
        count = seen_routes.get(query, 0)
        if count == 0:
            problems.append('missing dedicated resale route: ' + query)
        elif count > 1:
            problems.append('duplicate dedicated resale route: %s (%d)' % (query, count))

    # 9. product_screen_reads validation (7 out-of-contract NOT_BOUND reads).
    product_reads = record.get('product_screen_reads')
    seen_products = {}
    if not isinstance(product_reads, list):
        problems.append('product_screen_reads must be a list')
        product_reads = []
    for idx, entry in enumerate(product_reads):
        if not isinstance(entry, dict):
            problems.append('product_screen_reads[%d] must be an object' % idx)
            continue
        need = entry.get('screen_need')
        if not _is_nonempty_str(need):
            problems.append('product_screen_reads[%d] missing screen_need' % idx)
            continue
        seen_products[need] = seen_products.get(need, 0) + 1
        if need not in CANONICAL_PRODUCT_SET:
            problems.append('unexpected product screen read: ' + need)
            continue
        if entry.get('status') != 'NOT_BOUND':
            problems.append(
                'product screen read must be NOT_BOUND: %s (got %r)'
                % (need, entry.get('status')))
        if entry.get('contract_status') != 'OUT_OF_CONTRACT':
            problems.append(
                'product screen read contract_status must be OUT_OF_CONTRACT: %s (got %r)'
                % (need, entry.get('contract_status')))
        if entry.get('owner') != 'Product/Protocol':
            problems.append(
                'product screen read owner mismatch for %s: %r'
                % (need, entry.get('owner')))
        if not _is_nonempty_str(entry.get('blocker')):
            problems.append('product screen read missing blocker: ' + need)
        for fkey in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(entry)):
            problems.append(
                'product screen read %s has forbidden key %s' % (need, fkey))
        extra = sorted(set(entry) - PRODUCT_READ_KEYS - FORBIDDEN_NOT_BOUND_KEYS)
        if extra:
            problems.append(
                'product screen read %s unexpected keys: %s' % (need, ', '.join(extra)))
        if need in ti_pending and ti_pending[need].get('status') != 'NOT_BOUND':
            problems.append('transport_index pending product read drift: ' + need)
        if need in cov_product_by_need and cov_product_by_need[need].get('status') != 'NOT_BOUND':
            problems.append('read_name_coverage product read drift: ' + need)

    for need in CANONICAL_PRODUCT_READS:
        count = seen_products.get(need, 0)
        if count == 0:
            problems.append('missing product screen read: ' + need)
        elif count > 1:
            problems.append('duplicate product screen read: %s (%d)' % (need, count))

    # 10. undetermined_values validation (6 Astra UNDETERMINED keys).
    uvs = record.get('undetermined_values')
    seen_uvs = {}
    if not isinstance(uvs, list):
        problems.append('undetermined_values must be a list')
        uvs = []
    for idx, entry in enumerate(uvs):
        if not isinstance(entry, dict):
            problems.append('undetermined_values[%d] must be an object' % idx)
            continue
        uv_id = entry.get('id')
        if not _is_nonempty_str(uv_id):
            problems.append('undetermined_values[%d] missing id' % idx)
            continue
        seen_uvs[uv_id] = seen_uvs.get(uv_id, 0) + 1
        if uv_id not in EXPECTED_UNDETERMINED:
            problems.append('unexpected undetermined_values id: ' + uv_id)
            continue
        for fkey in sorted(FORBIDDEN_RESOLUTION_KEYS & set(entry)):
            problems.append(
                'fabricated UNDETERMINED resolution: %s has forbidden key %s'
                % (uv_id, fkey))
        if entry.get('classification') != 'UNDETERMINED':
            problems.append(
                'fabricated UNDETERMINED resolution: %s classification=%r'
                % (uv_id, entry.get('classification')))
        if entry.get('owner') != 'Astra':
            problems.append(
                'wrong owner for %s: got %r, expected Astra' % (uv_id, entry.get('owner')))
        if entry.get('contract_section') != EXPECTED_UNDETERMINED[uv_id]:
            problems.append(
                'wrong contract_section for %s: got %r, expected %r'
                % (uv_id, entry.get('contract_section'), EXPECTED_UNDETERMINED[uv_id]))
        if not _is_nonempty_str(entry.get('item')):
            problems.append('missing item for ' + uv_id)
        extra = sorted(set(entry) - UNDETERMINED_KEYS - FORBIDDEN_RESOLUTION_KEYS)
        if extra:
            problems.append(
                'undetermined_values %s unexpected keys: %s' % (uv_id, ', '.join(extra)))

    for uv_id in sorted(EXPECTED_UNDETERMINED):
        count = seen_uvs.get(uv_id, 0)
        if count == 0:
            problems.append('missing undetermined_values entry: ' + uv_id)
        elif count > 1:
            problems.append('duplicate undetermined_values entry: %s (%d)' % (uv_id, count))

    # 11. Markdown structural checks, clause table, Counts line, parity with JSON.
    lines = map_text.splitlines()
    for token in (
        LOCAL_PROFILE,
        RESALE_PROFILE,
        LOCAL_SEMANTIC_STATUS,
        RESALE_GRANT,
        SELF_PATH,
        'protocol_contract.json',
        '94',
    ):
        if token not in map_text:
            problems.append('markdown map missing required reference: ' + token)

    for uv_id in sorted(EXPECTED_UNDETERMINED):
        if not re.search(
            r'^\|\s*`%s`\s*\|[^|]+\|[^|]+\|\s*`UNDETERMINED`\s*\|\s*Astra\s*\|$'
            % re.escape(uv_id),
            map_text,
            re.M,
        ):
            problems.append('markdown UNDETERMINED register missing or altered: ' + uv_id)

    counts_positions = [i for i, line in enumerate(lines) if line.startswith(COUNTS_PREFIX)]
    if len(counts_positions) != 1:
        problems.append('expected exactly one Counts line, found %d' % len(counts_positions))
        counts_pos = None
        counts_line = None
    else:
        counts_pos = counts_positions[0]
        counts_line = lines[counts_pos]

    all_tables = _tables(lines)
    clause_tables = [(pos, tbl) for pos, tbl in all_tables if tbl[0] == CLAUSE_HEADER]
    if len(clause_tables) != 1:
        problems.append('expected exactly one clause table with exact header, found %d'
                        % len(clause_tables))
        md_rows = []
    else:
        ct_pos, ct = clause_tables[0]
        if (len(ct) < 3 or not all(re.fullmatch(r':?-+:?', cell) for cell in ct[1])):
            problems.append('malformed clause table separator or empty rows')
            md_rows = []
        else:
            md_rows = ct[2:]
        if counts_pos is not None:
            preceding = [(pos, tbl) for pos, tbl in all_tables if pos < counts_pos]
            if not preceding or preceding[-1][0] != ct_pos:
                problems.append('clause table must be immediately before the Counts line')

    # Parse Markdown clause rows and check evidence/status rules.
    md_parsed = []
    seen_clause_ids = {}
    status_counts = Counter()
    for row_idx, cells in enumerate(md_rows):
        if len(cells) != len(CLAUSE_HEADER):
            problems.append('clause row %d has %d cells, expected %d'
                            % (row_idx + 1, len(cells), len(CLAUSE_HEADER)))
            continue
        cid, clause_text, ev_cell, status, gap, owner = cells
        if not CLAUSE_ID_RE.match(cid):
            problems.append('invalid clause ID: ' + cid)
        seen_clause_ids[cid] = seen_clause_ids.get(cid, 0) + 1
        if not clause_text:
            problems.append('%s: empty clause description' % cid)

        if ev_cell == 'none':
            citations = []
        else:
            if not EVIDENCE_CELL_RE.fullmatch(ev_cell):
                problems.append('%s: bad evidence cell grammar: %s' % (cid, ev_cell))
            citations = CITATION_RE.findall(ev_cell)

        if status not in STATUS_SET:
            problems.append('%s: invalid status: %s' % (cid, status))
        else:
            status_counts[status] += 1

        for label, cell_val in (('Gap', gap), ('Owner', owner)):
            if not cell_val or '`' in cell_val or '<br>' in cell_val:
                problems.append(
                    '%s: %s must be nonempty text without backticks or <br>'
                    % (cid, label))

        # Check every citation textually and check for skips.
        skipped_here = []
        active_here = []
        for cite in citations:
            cite_errors, source_skipped = _check_citation(
                cite, read_bytes, ast_cache, json_cache)
            for err in cite_errors:
                problems.append('%s: %s' % (cid, err))
            if cite in skipped_set or source_skipped:
                skipped_here.append((cite, source_skipped))
            elif not cite_errors:
                active_here.append(cite)

        if status == 'exercised':
            if not citations:
                problems.append('%s: exercised requires resolved non-skipped evidence' % cid)
            for cite, source_skipped in skipped_here:
                if source_skipped:
                    problems.append(
                        '%s: skipped test cannot count as pass: %s' % (cid, cite))
                else:
                    problems.append(
                        '%s: skipped evidence cannot support exercised: %s' % (cid, cite))
            if gap != 'none' or owner != 'none':
                problems.append('%s: exercised requires Gap=none and Owner=none' % cid)
        elif status == 'partial':
            if not citations:
                problems.append('%s: partial requires evidence' % cid)
            elif not active_here and skipped_here:
                problems.append(
                    '%s: skipped evidence cannot be sole evidence for partial' % cid)
            for cite, source_skipped in skipped_here:
                if source_skipped:
                    problems.append(
                        '%s: skipped test cannot count as pass: %s' % (cid, cite))
            if gap == 'none' or owner == 'none':
                problems.append('%s: partial requires non-none Gap and Owner' % cid)
        elif status == 'not-bound':
            if citations:
                problems.append('%s: not-bound requires Evidence=none' % cid)
            if gap == 'none' or owner == 'none':
                problems.append('%s: not-bound requires non-none Gap and Owner' % cid)
        elif status == 'undetermined':
            if citations:
                problems.append('%s: undetermined requires Evidence=none' % cid)
            if gap == 'none' or owner == 'none':
                problems.append('%s: undetermined requires non-none Gap and Owner' % cid)
            elif 'UNDETERMINED' not in gap:
                problems.append('%s: undetermined Gap must state UNDETERMINED' % cid)

        if cid in MUST_BE_NOT_BOUND_CLAUSES:
            if status != 'not-bound' or owner != MUST_BE_NOT_BOUND_CLAUSES[cid]:
                problems.append(
                    'promoted list read clause: %s (status=%s owner=%s)'
                    % (cid, status, owner))
        if cid in MUST_BE_UNDETERMINED_CLAUSES:
            if status != 'undetermined' or owner != MUST_BE_UNDETERMINED_CLAUSES[cid]:
                problems.append(
                    'fabricated UNDETERMINED resolution in clause: %s (status=%s owner=%s)'
                    % (cid, status, owner))

        md_parsed.append({
            'id': cid,
            'status': status,
            'evidence': citations,
            'gap': gap,
            'owner': owner,
        })

    for cid, count in sorted(seen_clause_ids.items()):
        if count > 1:
            problems.append('duplicate clause ID: %s (%d)' % (cid, count))
    for req_cid in sorted(
        REQUIRED_POINT_CLAUSES | set(MUST_BE_NOT_BOUND_CLAUSES) | set(MUST_BE_UNDETERMINED_CLAUSES)
    ):
        if req_cid not in seen_clause_ids:
            problems.append('missing required clause row: ' + req_cid)

    # Counts line check.
    expected_counts = (
        COUNTS_PREFIX + ' '
        + ' '.join('%s=%d' % (st, status_counts[st]) for st in STATUSES)
    )
    if counts_line is not None and counts_line != expected_counts:
        problems.append(
            'counts mismatch: got %r, expected %r' % (counts_line, expected_counts))

    # JSON clauses parity and section coverage (§0-§8).
    json_clauses = record.get('clauses')
    if not isinstance(json_clauses, list):
        problems.append('clauses must be a list')
        json_clauses = []
    sections_covered = set()
    json_normalized = []
    for idx, item in enumerate(json_clauses):
        if not isinstance(item, dict):
            problems.append('clauses[%d] must be an object' % idx)
            continue
        if set(item) != CLAUSE_KEYS:
            problems.append(
                'clauses[%d] keys mismatch: got %s' % (idx, ', '.join(sorted(item))))
        sec = item.get('contract_section')
        if not isinstance(sec, str) or not SECTION_RE.match(sec):
            problems.append('clauses[%d] invalid contract_section: %r' % (idx, sec))
        else:
            sections_covered.add('§' + SECTION_RE.match(sec).group(1))
        if not isinstance(item.get('evidence'), list):
            problems.append('clauses[%d] evidence must be a list' % idx)
        json_normalized.append({
            'id': item.get('id'),
            'status': item.get('status'),
            'evidence': item.get('evidence'),
            'gap': item.get('gap'),
            'owner': item.get('owner'),
        })

    missing_sections = sorted(REQUIRED_SECTIONS - sections_covered)
    if missing_sections:
        problems.append('clauses missing contract sections: ' + ', '.join(missing_sections))

    if json_normalized != md_parsed:
        if len(json_normalized) != len(md_parsed):
            problems.append(
                'clause parity mismatch: markdown=%d json=%d'
                % (len(md_parsed), len(json_normalized)))
        else:
            for md_row, js_row in zip(md_parsed, json_normalized):
                if md_row != js_row:
                    problems.append(
                        'clause parity mismatch for %s (json id=%r)'
                        % (md_row['id'], js_row.get('id')))

    return problems


def load_live(root=ROOT):
    """Load the live Markdown map, JSON record, and pinned source files."""
    map_text = (root / MAP_PATH).read_text(encoding='utf-8')
    record = json.loads((root / RECORD_PATH).read_text(encoding='utf-8'))
    files = {}
    for rel in (
        list(LOCKED_BLOBS)
        + list(EXPECTED_SOURCES.values())
        + [LOCAL_MANIFEST_PATH, LOCAL_PROFILE_PATH,
           RESALE_MANIFEST_PATH, RESALE_PROFILE_PATH]
    ):
        files[rel] = (root / rel).read_bytes()
    return map_text, record, files


def self_test():
    """Mutate deep-copied live inputs in memory; require specific diagnostics."""
    map_text, record, files = load_live()
    baseline = validate(map_text, record, files)
    if baseline:
        print('self-test: unmodified live inputs already fail:', file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def clone():
        return map_text, copy.deepcopy(record), dict(files)

    cases = []

    # 1. Promoted list read in owner_decided_reads (list_shows -> BOUND)
    m, r, f = clone()
    for entry in r['owner_decided_reads']:
        if entry['name'] == 'list_shows':
            entry.clear()
            entry.update({
                'name': 'list_shows',
                'kind': 'list',
                'status': 'BOUND',
                'binding': {
                    'profile_revision': LOCAL_PROFILE,
                    'manifest_sha256': LOCAL_MANIFEST_SHA256,
                    'method': 'POST',
                    'path': LOCAL_PATH,
                    'query': 'list_shows',
                    'grants': LOCAL_GRANT,
                },
            })
    cases.append(('promoted list read (owner_decided_reads)', (m, r, f),
                  'promoted list read: list_shows'))

    # 2. Promoted list read in dedicated_resale_routes (list_bookings added)
    m, r, f = clone()
    r['dedicated_resale_routes'].append({
        'query': 'list_bookings',
        'method': 'POST',
        'path': RESALE_PREFIX + 'list_bookings',
        'profile_revision': RESALE_PROFILE,
        'manifest_sha256': RESALE_MANIFEST_SHA256,
        'grants': RESALE_GRANT,
        'outside_owner_decided_reads': False,
    })
    cases.append(('promoted list read (dedicated_resale_routes)', (m, r, f),
                  'promoted list read in dedicated_resale_routes: list_bookings'))

    # 3. Promoted list read clause in Markdown + JSON
    m, r, f = clone()
    old_row = next(
        line for line in m.splitlines()
        if line.startswith('| RMQ-02-LIST-SHOWS |')
    )
    new_row = old_row.replace(
        '| none | not-bound |',
        '| `scripts/check_read_name_coverage.py` | partial |',
        1,
    )
    m = m.replace(old_row, new_row, 1)
    cases.append(('promoted list read clause', (m, r, f),
                  'promoted list read clause: RMQ-02-LIST-SHOWS'))

    # 4. Missing point read in owner_decided_reads (get_show removed)
    m, r, f = clone()
    r['owner_decided_reads'] = [
        e for e in r['owner_decided_reads'] if e['name'] != 'get_show'
    ]
    cases.append(('missing point read (owner_decided_reads)', (m, r, f),
                  'missing point read: get_show'))

    # 5. Missing point read in fsm-command-contract.json queries
    m, r, f = clone()
    fsm_doc = json.loads(f[EXPECTED_SOURCES['fsm_catalogue']].decode('utf-8'))
    del fsm_doc['queries']['get_show']
    fsm_bytes = json.dumps(fsm_doc).encode('utf-8')
    f[EXPECTED_SOURCES['fsm_catalogue']] = fsm_bytes
    r['sources']['fsm_catalogue']['sha256'] = _sha256(fsm_bytes)
    cases.append(('missing point read (fsm_catalogue)', (m, r, f),
                  'fsm_catalogue queries mismatch'))

    # 6. Fabricated UNDETERMINED resolution (value key added to UV-LIMIT)
    m, r, f = clone()
    for uv in r['undetermined_values']:
        if uv['id'] == 'UV-LIMIT':
            uv['value'] = 20
    cases.append(('fabricated UNDETERMINED resolution (added value)', (m, r, f),
                  'fabricated UNDETERMINED resolution: UV-LIMIT has forbidden key value'))

    # 7. Fabricated UNDETERMINED resolution (classification changed on UV-VISIBILITY)
    m, r, f = clone()
    for uv in r['undetermined_values']:
        if uv['id'] == 'UV-VISIBILITY':
            uv['classification'] = 'DECIDED'
    cases.append(('fabricated UNDETERMINED resolution (classification)', (m, r, f),
                  'fabricated UNDETERMINED resolution: UV-VISIBILITY'))

    # 8. Fabricated UNDETERMINED resolution (clause status flipped on RMQ-02-OPEN-PHASES)
    m, r, f = clone()
    old_uv_row = next(
        line for line in m.splitlines()
        if line.startswith('| RMQ-02-OPEN-PHASES |')
    )
    new_uv_row = old_uv_row.replace(
        '| none | undetermined |',
        '| `scripts/check_read_name_coverage.py` | partial |',
        1,
    )
    m = m.replace(old_uv_row, new_uv_row, 1)
    cases.append(('fabricated UNDETERMINED resolution (clause status)', (m, r, f),
                  'fabricated UNDETERMINED resolution in clause: RMQ-02-OPEN-PHASES'))

    # 9. Mismatched profile pin (manifest_sha256)
    m, r, f = clone()
    r['profiles'][0]['manifest_sha256'] = '0' * 64
    cases.append(('mismatched profile pin (manifest_sha256)', (m, r, f),
                  'profile manifest_sha256 mismatch'))

    # 10. Mismatched profile pin (profile_sha256)
    m, r, f = clone()
    r['profiles'][1]['profile_sha256'] = 'f' * 64
    cases.append(('mismatched profile pin (profile_sha256)', (m, r, f),
                  'profile profile_sha256 mismatch'))

    # 11. Mismatched route pin (dedicated_resale_routes path)
    m, r, f = clone()
    for route in r['dedicated_resale_routes']:
        if route['query'] == 'get_listing':
            route['path'] = '/x-kix-contract-only/read/wrong_listing'
    cases.append(('mismatched route pin (dedicated path)', (m, r, f),
                  'route path mismatch for get_listing'))

    # 12. Mismatched binding route pin (owner_decided_reads path)
    m, r, f = clone()
    for entry in r['owner_decided_reads']:
        if entry['name'] == 'get_booking':
            entry['binding']['path'] = '/x-kix-contract-only/read/get_booking'
    cases.append(('mismatched route pin (binding path)', (m, r, f),
                  'binding path mismatch for get_booking'))

    # 12b. Mismatched binding route pin (owner_decided_reads query)
    m, r, f = clone()
    for entry in r['owner_decided_reads']:
        if entry['name'] == 'get_booking':
            entry['binding']['query'] = 'get_show'
    cases.append(('mismatched route pin (binding query)', (m, r, f),
                  'binding query mismatch for get_booking'))

    # 12c. Live manifest file bytes drifted against pinned manifest_sha256
    m, r, f = clone()
    f[LOCAL_MANIFEST_PATH] = f[LOCAL_MANIFEST_PATH] + b' '
    cases.append(('live manifest bytes drift', (m, r, f),
                  'profile manifest_sha256 mismatch vs live file for ' + LOCAL_PROFILE))

    # 13. Mismatched grants pin
    m, r, f = clone()
    r['profiles'][0]['grants'] = 'local fixture reads'
    cases.append(('mismatched grants pin', (m, r, f),
                  'profile grants mismatch'))

    # 14. Skipped evidence in skipped_evidence cannot support exercised
    m, r, f = clone()
    r['skipped_evidence'].append(
        'integration_gate/test_http_gate.py::ReadQueryHostTests::'
        'test_each_query_matches_the_live_view_and_does_not_mutate'
    )
    cases.append(('skipped evidence on exercised clause', (m, r, f),
                  'skipped evidence cannot support exercised'))

    # 15. Skipped Python test decorator cannot count as pass
    m, r, f = clone()
    at_path = 'reference/settlement_f01_f03/test_accepted_through.py'
    at_src = (ROOT / at_path).read_text(encoding='utf-8')
    at_mut = at_src.replace(
        '    def test_reports_journal_length_and_omits_a_clock(self):',
        '    @unittest.skip("synthetic")\n'
        '    def test_reports_journal_length_and_omits_a_clock(self):',
        1,
    )
    if at_mut == at_src:
        print('self-test: failed to mutate Python test fixture', file=sys.stderr)
        return 1
    f[at_path] = at_mut.encode('utf-8')
    cases.append(('skipped Python test decorator', (m, r, f),
                  'skipped test cannot count as pass'))

    # 16. Skipped Node test cannot count as pass
    m, r, f = clone()
    mjs_path = 'sdk/conformance/conformance.test.mjs'
    mjs_src = (ROOT / mjs_path).read_text(encoding='utf-8')
    mjs_mut = re.sub(
        r"""\btest\(\s*(['"])published resale point response schemas companion binding\1""",
        r'test.skip(\1published resale point response schemas companion binding\1',
        mjs_src,
        count=1,
    )
    if mjs_mut == mjs_src:
        print('self-test: failed to mutate Node test fixture', file=sys.stderr)
        return 1
    f[mjs_path] = mjs_mut.encode('utf-8')
    cases.append(('skipped Node test', (m, r, f),
                  'skipped test cannot count as pass'))

    # 16b. Skipped evidence cannot be sole evidence for partial clause
    m, r, f = clone()
    p_clause = next(c for c in r['clauses'] if c['id'] == 'RMQ-01-QUERY-SET')
    r['skipped_evidence'].extend(p_clause['evidence'])
    cases.append(('skipped evidence sole support on partial clause', (m, r, f),
                  'RMQ-01-QUERY-SET: skipped evidence cannot be sole evidence for partial'))

    # 17. Invalid clause status vocabulary word
    m, r, f = clone()
    show_row = next(
        line for line in m.splitlines()
        if line.startswith('| RMQ-02-GET-SHOW |')
    )
    m = m.replace(show_row, show_row.replace('| exercised |', '| covered |', 1), 1)
    cases.append(('invalid clause status word', (m, r, f),
                  'RMQ-02-GET-SHOW: invalid status: covered'))

    # 18. Stale Counts line
    m, r, f = clone()
    m = m.replace('Counts: exercised=22', 'Counts: exercised=21', 1)
    cases.append(('stale Counts line', (m, r, f),
                  'counts mismatch:'))

    # 19. Nonexistent cited test method
    m, r, f = clone()
    m = m.replace(
        'test_each_query_matches_the_live_view_and_does_not_mutate',
        'test_nonexistent_read_check',
        1,
    )
    cases.append(('missing test method citation', (m, r, f),
                  'missing test method:'))

    # 20. Out-of-contract product screen read promoted to BOUND
    m, r, f = clone()
    r['product_screen_reads'][0]['status'] = 'BOUND'
    cases.append(('promoted product screen read', (m, r, f),
                  'product screen read must be NOT_BOUND: Product search'))

    # 21. Core catalogue contaminated with a read name
    m, r, f = clone()
    core_doc = json.loads(f[EXPECTED_SOURCES['core_catalogue']].decode('utf-8'))
    core_doc['commands']['get_show'] = {}
    core_bytes = json.dumps(core_doc).encode('utf-8')
    f[EXPECTED_SOURCES['core_catalogue']] = core_bytes
    r['sources']['core_catalogue']['sha256'] = _sha256(core_bytes)
    cases.append(('core catalogue read contamination', (m, r, f),
                  'read name in core_catalogue commands: get_show'))

    # 22. Locked kernel blob drift
    m, r, f = clone()
    lib_path = 'runtime/crates/kix-kernel/src/lib.rs'
    f[lib_path] = f[lib_path] + b'\n'
    cases.append(('locked kernel blob mismatch', (m, r, f),
                  'locked blob mismatch: ' + lib_path))

    # 23. Markdown vs JSON clause parity drift
    m, r, f = clone()
    r['clauses'][0]['gap'] = 'stale json gap'
    cases.append(('markdown vs JSON clause parity drift', (m, r, f),
                  'clause parity mismatch for RMQ-00-CATALOGUE'))

    # 24. Markdown UNDETERMINED register altered
    m, r, f = clone()
    m = m.replace('| `UV-RETENTION` | §5 | List retention period and history depth | `UNDETERMINED` | Astra |',
                  '| `UV-RETENTION` | §5 | List retention period and history depth | `DECIDED` | Astra |', 1)
    cases.append(('markdown UNDETERMINED register altered', (m, r, f),
                  'markdown UNDETERMINED register missing or altered: UV-RETENTION'))

    failed = []
    for label, (cm, cr, cf), marker in cases:
        found = validate(cm, cr, cf)
        match = next((p for p in found if marker in p), None)
        if match is None:
            failed.append('%s: expected %r, got %r' % (label, marker, found))
        else:
            print('self-test: detected %s (%s)' % (label, match))
    if failed:
        for item in failed:
            print('self-test FAIL: ' + item, file=sys.stderr)
        return 1
    print('self-test: pass (%d negative controls)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_read_model_queries_evidence_map.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv == ['--self-test']:
        try:
            return self_test()
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            print('read_model_queries_evidence_map input error: ' + str(exc),
                  file=sys.stderr)
            return 1
    try:
        map_text, record, files = load_live()
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print('read_model_queries_evidence_map input error: ' + str(exc),
              file=sys.stderr)
        return 1
    problems = validate(map_text, record, files)
    if problems:
        print('read_model_queries_evidence_map check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    tallies = Counter(c['status'] for c in record['clauses'])
    print(
        'read_model_queries_evidence_map ok: clauses=%d %s'
        % (
            len(record['clauses']),
            ' '.join('%s=%d' % (st, tallies[st]) for st in STATUSES),
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
