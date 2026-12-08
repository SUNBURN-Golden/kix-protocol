#!/usr/bin/env python3
"""Cross-registry consistency check for consumer-facing read adjudications.

This is a non-normative, read-only, standard-library-only checker.  It joins the
four consumer read records and re-derives every shared read adjudication from
their live bytes:

- ``docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json``
- ``docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json``
- ``docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json``
- ``docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json``

Every shared adjudication is resolved only by the exact
``(manifest_sha256, method, path, query)`` tuple against the single transport
index ``docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`` and against the
pinned manifests and profiles.  The four records must agree on the
``BOUND``/``NOT_BOUND`` disposition, the grant, every stated request subject,
and (for unbound reads) the owner and blocker.  The checker never decides an
``UNDETERMINED`` value, never edits a source record, and adds no second source
of truth: it recomputes the inventory from live files on every run.

The companion JSON record
``docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json`` is a compared
derived snapshot, never an authority.  A stale snapshot fails the check.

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

JOIN_PATH = 'docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json'
JOIN_DOC_PATH = 'docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.md'

SCHEMA_VERSION = 'kix-consumer-read-registry-consistency/1'
RECORD_KIND = 'NON_NORMATIVE_CONSUMER_READ_REGISTRY_JOIN'
EXPECTED_TASK = 'plan-producer-consumer-read-registry-consiste'
EXPECTED_DEPENDENCIES = [
    'plan-commerce-consumer-interface-map',
    'plan-plan-capital-fact-binding-matrix',
    'plan-read-model-queries-clause-evidence-map',
    'plan-producer-live-read-tuple-delta',
]

TRANSPORT_INDEX_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'

RECORD_PATHS = {
    'commerce_read_name_coverage':
        'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json',
    'commerce_consumer_interface_map':
        'docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json',
    'read_model_queries_evidence_map':
        'docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json',
    'capital_fact_binding_matrix':
        'docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json',
}
RECORD_IDS = list(RECORD_PATHS)

MANIFESTS = {
    'read_model': 'sdk/compat/manifests/manifest.read-model-reference-1.json',
    'resale':
        'sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json',
}
PROFILES = {
    'read_model': 'sdk/compat/profiles/read-model-reference-1.profile.json',
    'resale':
        'sdk/compat/profiles/commerce-resale-read-transport-1.profile.json',
}
PROFILE_REVISIONS = {
    'read_model': 'read-model-reference-1',
    'resale': 'commerce-resale-read-transport-1',
}
EXPECTED_GRANTS = {
    'read-model-reference-1': 'none',
    'commerce-resale-read-transport-1': 'local fixture resale reads only',
}
READ_MODEL_SEMANTIC_STATUS = 'HOLD_SEMANTIC'

LOCAL_CALL_PATH = '/x-kix-contract-only/local-call'
READ_ROUTE_PREFIX = '/x-kix-contract-only/read/'

TUPLE_FIELDS = ('manifest_sha256', 'method', 'path', 'query')
EXPECTED_COUNTS = {
    'records': 4,
    'shared_reads': 25,
    'shared_bound': 16,
    'shared_not_bound': 9,
    'transport_bindings': 16,
    'outside_markers': 1,
}

BLOCKER_JOIN_RULE = 'OWNER_EXACT_AND_BLOCKER_CLAUSE_SET_NESTED'
BLOCKER_CLAUSE_DELIMITERS = [',', ' and ']
BLOCKER_TRAILING_PREDICATES = [
    'are UNDETERMINED',
    'remain UNDETERMINED',
    'pending',
]

TOP_KEYS = frozenset({
    'record_schema_version',
    'record_kind',
    'normative',
    'record_date',
    'basis',
    'sources',
    'join',
    'shared_reads',
    'outside_markers',
    'counts',
    'blocker_join',
    'characterizations',
    'non_claims',
})
BASIS_KEYS = frozenset({
    'observed_origin_main',
    'base_commit',
    'task',
    'dependencies',
    'note',
})
SOURCE_KEYS = frozenset({'transport_index', 'manifests', 'profiles'})
PIN_KEYS = frozenset({'path', 'sha256'})
JOIN_KEYS = frozenset({'key', 'unbound_key', 'records'})
JOIN_RECORD_KEYS = frozenset({'id', 'path', 'sha256', 'sections'})
SECTION_KEYS = frozenset({
    'path',
    'kind',
    'name_field',
    'tuple_fields',
    'disposition_source',
    'subject_field',
    'grant_field',
    'owner_field',
    'blocker_field',
})
SHARED_READ_KEYS = frozenset({'id', 'name', 'tuple', 'participants'})
OUTSIDE_MARKER_KEYS = frozenset({'name', 'record'})
COUNT_KEYS = frozenset(EXPECTED_COUNTS)
BLOCKER_JOIN_KEYS = frozenset({
    'rule',
    'clause_delimiters',
    'trailing_predicates',
    'observed_variance',
})
BLOCKER_VARIANCE_KEYS = frozenset({
    'name',
    'blockers',
    'clause_sets',
    'nested',
})

# Keys that a NOT_BOUND adjudication must never carry: a binding, a route, a
# manifest/query tuple, a grant, or a resolution/fallback hint.
NOT_BOUND_FORBIDDEN_KEYS = frozenset({
    'binding',
    'route',
    'routes',
    'manifest_sha256',
    'manifest_path',
    'method',
    'path',
    'query',
    'query_digest',
    'grants',
    'grant',
    'profile_revision',
    'resolution',
    'resolved',
    'command',
    'action',
    'fallback',
    'substitute',
    'replacement',
})

SHA1_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
_UNDETERMINED_TAIL = re.compile(
    r'\s+(?:are|remain|remains|is|stays)\s+UNDETERMINED\b'
    r'(?:\s+with\s+.+)?\s*$')
_PENDING_TAIL = re.compile(r'\s+pending\b.*$')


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
    return not missing


def _section(path, kind, name_field, tuple_fields, disposition_source,
             subject_field=None, grant_field=None, owner_field=None,
             blocker_field=None):
    return {
        'path': path,
        'kind': kind,
        'name_field': name_field,
        'tuple_fields': list(tuple_fields),
        'disposition_source': disposition_source,
        'subject_field': subject_field,
        'grant_field': grant_field,
        'owner_field': owner_field,
        'blocker_field': blocker_field,
    }


# The hard-coded extraction description.  The join record must describe the
# same shape; it is compared for equality and is never consulted as authority.
EXPECTED_SECTIONS = {
    'commerce_read_name_coverage': [
        _section(
            'owner_decided_reads', 'read', 'name',
            ['binding.manifest_sha256', 'binding.method', 'binding.path',
             'binding.query'],
            'status', subject_field=None, grant_field='binding.grants',
            owner_field='owner', blocker_field='blocker'),
        _section(
            'product_reads', 'product', 'screen_need', [],
            'status', subject_field=None, grant_field=None,
            owner_field='owner', blocker_field='blocker'),
    ],
    'commerce_consumer_interface_map': [
        _section(
            'owner_decided_reads.items', 'read', 'name',
            ['binding.manifest_sha256', 'binding.method', 'binding.path',
             'binding.query'],
            'disposition', subject_field='request_subject',
            grant_field='grant', owner_field='owner', blocker_field='blocker'),
        _section(
            'resale_read_routes.items', 'read', 'name',
            ['resale_read_routes.manifest_sha256', 'method', 'path', 'query'],
            'disposition', subject_field='request_subject',
            grant_field='grant', owner_field=None, blocker_field=None),
        _section(
            'product_reads.items', 'product', 'screen_need', [],
            'disposition', subject_field=None, grant_field=None,
            owner_field='owner', blocker_field='blocker'),
    ],
    'read_model_queries_evidence_map': [
        _section(
            'owner_decided_reads', 'read', 'name',
            ['binding.manifest_sha256', 'binding.method', 'binding.path',
             'binding.query'],
            'status', subject_field=None, grant_field='binding.grants',
            owner_field='owner', blocker_field='blocker'),
        _section(
            'dedicated_resale_routes', 'read', 'query',
            ['manifest_sha256', 'method', 'path', 'query'],
            'implied_BOUND', subject_field=None, grant_field='grants',
            owner_field=None, blocker_field=None),
        _section(
            'product_screen_reads', 'product', 'screen_need', [],
            'status', subject_field=None, grant_field=None,
            owner_field='owner', blocker_field='blocker'),
    ],
    'capital_fact_binding_matrix': [
        _section(
            'readBindings.reads', 'read', 'name',
            ['readBindings.manifest_sha256', 'readBindings.transport.method',
             'readBindings.transport.path', 'query'],
            'implied_BOUND', subject_field='request_subject',
            grant_field='readBindings.grants', owner_field=None,
            blocker_field=None),
        _section(
            'facts[].cells[]', 'read_status_crosscheck', 'read', [],
            'read_status', subject_field=None, grant_field=None,
            owner_field='owner', blocker_field=None),
    ],
}


def _clause_set(blocker):
    """Deterministic clause set for a blocker string (never rewritten on disk)."""
    if not _is_nonempty_str(blocker):
        return frozenset()
    clauses = []
    for comma_part in blocker.split(','):
        for part in comma_part.split(' and '):
            text = _UNDETERMINED_TAIL.sub('', part)
            text = _PENDING_TAIL.sub('', text)
            text = text.strip()
            if text:
                clauses.append(text)
    return frozenset(clauses)


def _all_nested(clause_sets):
    sets = list(clause_sets)
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            if not (sets[i] <= sets[j] or sets[j] <= sets[i]):
                return False
    return True


def _entry(record_id, kind, name, disposition, section, key=None,
           grant=None, subject=None, owner=None, blocker=None,
           profile_revision=None, bare=False):
    return {
        'record': record_id,
        'kind': kind,
        'name': name,
        'disposition': disposition,
        'section': section,
        'key': key,
        'grant': grant,
        'subject': subject,
        'owner': owner,
        'blocker': blocker,
        'profile_revision': profile_revision,
        'bare': bare,
    }


def _check_not_bound_keys(item, record_id, name, problems):
    for key in sorted(NOT_BOUND_FORBIDDEN_KEYS & set(item)):
        problems.append(
            'not-bound read carries forbidden binding/route/manifest key '
            '(%s) in %s: %s' % (key, record_id, name))


def _extract_coverage(record_id, record, problems):
    entries = []
    items = record.get('owner_decided_reads')
    if not isinstance(items, list):
        problems.append('%s owner_decided_reads must be a list' % record_id)
        items = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append(
                '%s owner_decided_reads[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append(
                '%s owner_decided_reads[%d] missing name'
                % (record_id, index))
            continue
        section = 'owner_decided_reads[%d]' % index
        disposition = item.get('status')
        if disposition == 'BOUND':
            binding = item.get('binding')
            if not isinstance(binding, dict):
                entries.append(_entry(
                    record_id, 'read', name, 'BOUND', section, bare=True))
                continue
            key = _binding_key(binding)
            complete = all(_is_nonempty_str(value) for value in key)
            entries.append(_entry(
                record_id, 'read', name, 'BOUND', section,
                key=key if complete else None,
                grant=binding.get('grants'),
                profile_revision=binding.get('profile_revision'),
                bare=not complete))
        elif disposition == 'NOT_BOUND':
            _check_not_bound_keys(item, record_id, name, problems)
            entries.append(_entry(
                record_id, 'read', name, 'NOT_BOUND', section,
                owner=item.get('owner'), blocker=item.get('blocker')))
        else:
            problems.append(
                '%s owner_decided_reads[%d] invalid status: %r'
                % (record_id, index, disposition))

    products = record.get('product_reads')
    if not isinstance(products, list):
        problems.append('%s product_reads must be a list' % record_id)
        products = []
    for index, item in enumerate(products):
        if not isinstance(item, dict):
            problems.append(
                '%s product_reads[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('screen_need')
        if not _is_nonempty_str(name):
            problems.append(
                '%s product_reads[%d] missing screen_need'
                % (record_id, index))
            continue
        disposition = item.get('status')
        if disposition != 'NOT_BOUND':
            problems.append(
                '%s product_reads[%d] status promotion refused '
                '(must remain NOT_BOUND): %s' % (record_id, index, name))
        _check_not_bound_keys(item, record_id, name, problems)
        entries.append(_entry(
            record_id, 'product', name, 'NOT_BOUND',
            'product_reads[%d]' % index,
            owner=item.get('owner'), blocker=item.get('blocker')))
    return entries


def _extract_interface(record_id, record, problems):
    entries = []
    owner_section = record.get('owner_decided_reads')
    items = owner_section.get('items') if isinstance(owner_section, dict) else None
    if not isinstance(items, list):
        problems.append(
            '%s owner_decided_reads.items must be a list' % record_id)
        items = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append(
                '%s owner_decided_reads.items[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append(
                '%s owner_decided_reads.items[%d] missing name'
                % (record_id, index))
            continue
        section = 'owner_decided_reads.items[%d]' % index
        disposition = item.get('disposition')
        if disposition == 'BOUND':
            binding = item.get('binding')
            if not isinstance(binding, dict):
                entries.append(_entry(
                    record_id, 'read', name, 'BOUND', section, bare=True))
                continue
            key = _binding_key(binding)
            complete = all(_is_nonempty_str(value) for value in key)
            grant = item.get('grant')
            if grant is None:
                grant = binding.get('grants')
            entries.append(_entry(
                record_id, 'read', name, 'BOUND', section,
                key=key if complete else None,
                grant=grant, subject=item.get('request_subject'),
                profile_revision=binding.get('profile_revision'),
                bare=not complete))
        elif disposition == 'NOT_BOUND':
            _check_not_bound_keys(item, record_id, name, problems)
            entries.append(_entry(
                record_id, 'read', name, 'NOT_BOUND', section,
                owner=item.get('owner'), blocker=item.get('blocker')))
        else:
            problems.append(
                '%s owner_decided_reads.items[%d] invalid disposition: %r'
                % (record_id, index, disposition))

    resale = record.get('resale_read_routes')
    if isinstance(resale, dict):
        manifest_sha = resale.get('manifest_sha256')
        profile_revision = resale.get('profile_revision')
        route_items = resale.get('items')
    else:
        manifest_sha = None
        profile_revision = None
        route_items = None
    if not isinstance(route_items, list):
        problems.append(
            '%s resale_read_routes.items must be a list' % record_id)
        route_items = []
    for index, item in enumerate(route_items):
        if not isinstance(item, dict):
            problems.append(
                '%s resale_read_routes.items[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append(
                '%s resale_read_routes.items[%d] missing name'
                % (record_id, index))
            continue
        section = 'resale_read_routes.items[%d]' % index
        disposition = item.get('disposition')
        if disposition != 'BOUND':
            problems.append(
                '%s resale route %s disposition must be BOUND: %r'
                % (record_id, name, disposition))
        key = (manifest_sha, item.get('method'), item.get('path'),
               item.get('query'))
        complete = all(_is_nonempty_str(value) for value in key)
        entries.append(_entry(
            record_id, 'read', name, 'BOUND', section,
            key=key if complete else None, grant=item.get('grant'),
            subject=item.get('request_subject'),
            profile_revision=profile_revision, bare=not complete))

    products = record.get('product_reads')
    product_items = products.get('items') if isinstance(products, dict) else None
    if not isinstance(product_items, list):
        problems.append('%s product_reads.items must be a list' % record_id)
        product_items = []
    for index, item in enumerate(product_items):
        if not isinstance(item, dict):
            problems.append(
                '%s product_reads.items[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('screen_need')
        if not _is_nonempty_str(name):
            problems.append(
                '%s product_reads.items[%d] missing screen_need'
                % (record_id, index))
            continue
        disposition = item.get('disposition')
        if disposition != 'NOT_BOUND':
            problems.append(
                '%s product read status promotion refused '
                '(must remain NOT_BOUND): %s' % (record_id, name))
        _check_not_bound_keys(item, record_id, name, problems)
        entries.append(_entry(
            record_id, 'product', name, 'NOT_BOUND',
            'product_reads.items[%d]' % index,
            owner=item.get('owner'), blocker=item.get('blocker')))
    return entries


def _extract_evidence(record_id, record, problems):
    entries = []
    items = record.get('owner_decided_reads')
    if not isinstance(items, list):
        problems.append('%s owner_decided_reads must be a list' % record_id)
        items = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append(
                '%s owner_decided_reads[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append(
                '%s owner_decided_reads[%d] missing name'
                % (record_id, index))
            continue
        section = 'owner_decided_reads[%d]' % index
        disposition = item.get('status')
        if disposition == 'BOUND':
            binding = item.get('binding')
            if not isinstance(binding, dict):
                entries.append(_entry(
                    record_id, 'read', name, 'BOUND', section, bare=True))
                continue
            key = _binding_key(binding)
            complete = all(_is_nonempty_str(value) for value in key)
            entries.append(_entry(
                record_id, 'read', name, 'BOUND', section,
                key=key if complete else None,
                grant=binding.get('grants'),
                profile_revision=binding.get('profile_revision'),
                bare=not complete))
        elif disposition == 'NOT_BOUND':
            _check_not_bound_keys(item, record_id, name, problems)
            entries.append(_entry(
                record_id, 'read', name, 'NOT_BOUND', section,
                owner=item.get('owner'), blocker=item.get('blocker')))
        else:
            problems.append(
                '%s owner_decided_reads[%d] invalid status: %r'
                % (record_id, index, disposition))

    routes = record.get('dedicated_resale_routes')
    if not isinstance(routes, list):
        problems.append(
            '%s dedicated_resale_routes must be a list' % record_id)
        routes = []
    for index, item in enumerate(routes):
        if not isinstance(item, dict):
            problems.append(
                '%s dedicated_resale_routes[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('query')
        if not _is_nonempty_str(name):
            problems.append(
                '%s dedicated_resale_routes[%d] missing query'
                % (record_id, index))
            continue
        section = 'dedicated_resale_routes[%d]' % index
        key = (item.get('manifest_sha256'), item.get('method'),
               item.get('path'), item.get('query'))
        complete = all(_is_nonempty_str(value) for value in key)
        entries.append(_entry(
            record_id, 'read', name, 'BOUND', section,
            key=key if complete else None, grant=item.get('grants'),
            profile_revision=item.get('profile_revision'),
            bare=not complete))

    products = record.get('product_screen_reads')
    if not isinstance(products, list):
        problems.append(
            '%s product_screen_reads must be a list' % record_id)
        products = []
    for index, item in enumerate(products):
        if not isinstance(item, dict):
            problems.append(
                '%s product_screen_reads[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('screen_need')
        if not _is_nonempty_str(name):
            problems.append(
                '%s product_screen_reads[%d] missing screen_need'
                % (record_id, index))
            continue
        disposition = item.get('status')
        if disposition != 'NOT_BOUND':
            problems.append(
                '%s product read status promotion refused '
                '(must remain NOT_BOUND): %s' % (record_id, name))
        _check_not_bound_keys(item, record_id, name, problems)
        entries.append(_entry(
            record_id, 'product', name, 'NOT_BOUND',
            'product_screen_reads[%d]' % index,
            owner=item.get('owner'), blocker=item.get('blocker')))
    return entries


def _extract_capital(record_id, record, problems):
    entries = []
    bindings = record.get('readBindings')
    if not isinstance(bindings, dict):
        problems.append('%s readBindings must be an object' % record_id)
        bindings = {}
    transport = bindings.get('transport')
    method = None
    path = None
    if isinstance(transport, str) and ' ' in transport:
        method, path = transport.split(' ', 1)
    else:
        problems.append(
            '%s readBindings.transport must be "METHOD path": %r'
            % (record_id, transport))
    manifest_sha = bindings.get('manifest_sha256')
    grant = bindings.get('grants')
    profile_revision = bindings.get('profile_revision')
    reads = bindings.get('reads')
    if not isinstance(reads, list):
        problems.append('%s readBindings.reads must be a list' % record_id)
        reads = []
    names = set()
    for index, item in enumerate(reads):
        if not isinstance(item, dict):
            problems.append(
                '%s readBindings.reads[%d] must be an object'
                % (record_id, index))
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append(
                '%s readBindings.reads[%d] missing name'
                % (record_id, index))
            continue
        names.add(name)
        key = (manifest_sha, method, path, name)
        complete = all(_is_nonempty_str(value) for value in key)
        entries.append(_entry(
            record_id, 'read', name, 'BOUND',
            'readBindings.reads[%d]' % index,
            key=key if complete else None, grant=grant,
            subject=item.get('request_subject'),
            profile_revision=profile_revision, bare=not complete))

    facts = record.get('facts')
    if not isinstance(facts, list):
        problems.append('%s facts must be a list' % record_id)
        facts = []
    for fact_index, fact in enumerate(facts):
        if not isinstance(fact, dict):
            problems.append(
                '%s facts[%d] must be an object' % (record_id, fact_index))
            continue
        cells = fact.get('cells')
        if not isinstance(cells, list):
            problems.append(
                '%s facts[%d].cells must be a list'
                % (record_id, fact_index))
            continue
        for cell_index, cell in enumerate(cells):
            if not isinstance(cell, dict):
                continue
            read = cell.get('read')
            if read is None:
                continue
            if read not in names:
                problems.append(
                    '%s facts[%d].cells[%d] cites undeclared read: %r'
                    % (record_id, fact_index, cell_index, read))
            if cell.get('read_status') != 'BOUND':
                problems.append(
                    '%s facts[%d].cells[%d] read %s status disagreement: %r'
                    % (record_id, fact_index, cell_index, read,
                       cell.get('read_status')))
    return entries


EXTRACTORS = {
    'commerce_read_name_coverage': _extract_coverage,
    'commerce_consumer_interface_map': _extract_interface,
    'read_model_queries_evidence_map': _extract_evidence,
    'capital_fact_binding_matrix': _extract_capital,
}


def extract_entries(live, problems):
    """Extract normalized adjudication entries from all four live records."""
    entries_by_record = {}
    for record_id in RECORD_IDS:
        extractor = EXTRACTORS[record_id]
        entries_by_record[record_id] = extractor(
            record_id, live['records'][record_id], problems)
    return entries_by_record


def _identity(entry):
    if entry['disposition'] == 'BOUND':
        return ('BOUND', entry['kind'], entry['name'], entry['key'])
    return ('NOT_BOUND', entry['kind'], entry['name'], None)


def shared_groups(entries_by_record):
    """Group entries by adjudication identity; keep groups in >=2 records."""
    groups = {}
    for record_id in RECORD_IDS:
        for entry in entries_by_record.get(record_id, []):
            if entry['disposition'] == 'BOUND' and entry['key'] is None:
                continue
            groups.setdefault(_identity(entry), {}).setdefault(
                record_id, []).append(entry)
    return {identity: by_record
            for identity, by_record in groups.items()
            if len(by_record) >= 2}


def _adjudication_id(kind, name, key):
    if key is None:
        return ('product:' if kind == 'product' else 'unbound:') + name
    path, query = key[2], key[3]
    if path == LOCAL_CALL_PATH:
        prefix = 'local-call'
    elif isinstance(path, str) and path.startswith(READ_ROUTE_PREFIX):
        prefix = 'resale'
    else:
        prefix = 'transport'
    return prefix + ':' + query


def build_shared_snapshot(shared):
    """Deterministic derived snapshot of every shared adjudication."""
    rows = []
    for identity, by_record in shared.items():
        disposition, kind, name, key = identity
        rows.append({
            'id': _adjudication_id(kind, name, key),
            'name': name,
            'tuple': None if key is None else dict(zip(TUPLE_FIELDS, key)),
            'participants': [rid for rid in RECORD_IDS if rid in by_record],
        })
    return sorted(rows, key=lambda item: item['id'])


def build_counts(shared, live):
    bound = [identity for identity in shared if identity[0] == 'BOUND']
    not_bound = [
        identity for identity in shared if identity[0] == 'NOT_BOUND']
    return {
        'records': len(RECORD_IDS),
        'shared_reads': len(shared),
        'shared_bound': len(bound),
        'shared_not_bound': len(not_bound),
        'transport_bindings': len(live['transport_index'].get(
            'bindings', [])),
        'outside_markers': len(_derived_outside_markers(live)),
    }


def _derived_outside_markers(live):
    coverage = live['records']['commerce_read_name_coverage']
    markers = []
    for item in coverage.get('outside_owner_decided_reads', []):
        if isinstance(item, dict) and _is_nonempty_str(item.get('name')):
            markers.append({
                'name': item['name'],
                'record': 'commerce_read_name_coverage',
            })
    return sorted(markers, key=lambda item: item['name'])


def _derived_blocker_variance(shared):
    rows = []
    for identity, by_record in shared.items():
        disposition, kind, name, key = identity
        if disposition != 'NOT_BOUND':
            continue
        blockers = {
            rid: by_record[rid][0]['blocker'] for rid in RECORD_IDS
            if rid in by_record
        }
        if len(set(blockers.values())) <= 1:
            continue
        clause_sets = {
            rid: sorted(_clause_set(blocker))
            for rid, blocker in blockers.items()
        }
        rows.append({
            'name': name,
            'blockers': blockers,
            'clause_sets': clause_sets,
            'nested': _all_nested(
                [_clause_set(blocker) for blocker in blockers.values()]),
        })
    return sorted(rows, key=lambda item: item['name'])


def _identify_drift_field(entry, rows):
    key = entry['key']
    if key is None:
        return None
    for row in rows:
        if row.get('query') != entry['name']:
            continue
        row_key = _binding_key(row)
        diffs = [
            TUPLE_FIELDS[index] for index in range(len(TUPLE_FIELDS))
            if key[index] != row_key[index]
        ]
        if len(diffs) == 1:
            return diffs[0]
    return None


def _profile_by_manifest(live):
    mapping = {}
    transport = live['transport_index']
    for profile in transport.get('profiles', []):
        if isinstance(profile, dict):
            mapping.setdefault(profile.get('manifest_sha256'), []).append(
                profile)
    return mapping


def _check_transport_profiles(live, problems):
    transport = live['transport_index']
    profiles = transport.get('profiles')
    if not isinstance(profiles, list):
        problems.append('transport index profiles must be a list')
        return
    manifest_bytes = live['manifest_bytes']
    profile_bytes = live['profile_bytes']
    seen_manifest = {}
    for index, profile in enumerate(profiles):
        if not isinstance(profile, dict):
            problems.append(
                'transport index profiles[%d] must be an object' % index)
            continue
        revision = profile.get('profile_revision')
        manifest_path = profile.get('manifest_path')
        manifest_sha = profile.get('manifest_sha256')
        profile_path = profile.get('profile_path')
        if not _is_nonempty_str(revision):
            problems.append(
                'transport index profiles[%d] missing profile_revision'
                % index)
        if manifest_path not in manifest_bytes:
            problems.append(
                'transport index profiles[%d] manifest_path is not pinned: %r'
                % (index, manifest_path))
            continue
        if profile_path not in profile_bytes:
            problems.append(
                'transport index profiles[%d] profile_path is not pinned: %r'
                % (index, profile_path))
            continue
        actual_manifest_sha = hashlib.sha256(
            manifest_bytes[manifest_path]).hexdigest()
        actual_profile_sha = hashlib.sha256(
            profile_bytes[profile_path]).hexdigest()
        if actual_manifest_sha != manifest_sha:
            problems.append(
                'transport index profiles[%d] manifest_sha256 mismatch: '
                'declared %r, actual %s'
                % (index, manifest_sha, actual_manifest_sha))
        manifest = json.loads(manifest_bytes[manifest_path].decode('utf-8'))
        profile_doc = json.loads(profile_bytes[profile_path].decode('utf-8'))
        if manifest.get('profile_sha256') != actual_profile_sha:
            problems.append(
                'manifest %s profile_sha256 mismatch' % manifest_path)
        if manifest.get('profile_revision') != revision:
            problems.append(
                'manifest %s profile_revision mismatch' % manifest_path)
        if profile_doc.get('profile_revision') != revision:
            problems.append(
                'profile %s profile_revision mismatch' % profile_path)
        if profile_doc.get('grants') != profile.get('grants'):
            problems.append(
                'profile %s grants mismatch transport index' % profile_path)
        expected_grant = EXPECTED_GRANTS.get(revision)
        if expected_grant is not None and profile.get('grants') != expected_grant:
            problems.append(
                'transport profile %s grants promotion refused: %r'
                % (revision, profile.get('grants')))
        if revision == PROFILE_REVISIONS['read_model'] and \
                profile.get('semanticConsumerStatus') != \
                READ_MODEL_SEMANTIC_STATUS:
            problems.append(
                'read-model transport profile semantic status promotion '
                'refused: %r' % (profile.get('semanticConsumerStatus'),))
        seen_manifest.setdefault(manifest_sha, []).append(revision)
    for digest, revisions in seen_manifest.items():
        if len(revisions) > 1:
            problems.append(
                'transport index duplicate manifest digest %s for %s'
                % (digest, ', '.join(sorted(str(r) for r in revisions))))
    expected_digests = {
        hashlib.sha256(manifest_bytes[path]).hexdigest()
        for path in MANIFESTS.values() if path in manifest_bytes
    }
    if set(seen_manifest) != expected_digests:
        problems.append(
            'transport index does not pin exactly the two expected manifests')


def _check_record_pins(live, problems):
    known = {
        TRANSPORT_INDEX_PATH:
            hashlib.sha256(live['transport_index_bytes']).hexdigest(),
    }
    for path, data in live['manifest_bytes'].items():
        known[path] = hashlib.sha256(data).hexdigest()
    for path, data in live['profile_bytes'].items():
        known[path] = hashlib.sha256(data).hexdigest()

    def walk(node):
        if isinstance(node, dict):
            if _is_nonempty_str(node.get('path')) and \
                    _is_nonempty_str(node.get('sha256')):
                yield node['path'], node['sha256']
            if _is_nonempty_str(node.get('manifest_path')) and \
                    _is_nonempty_str(node.get('manifest_sha256')):
                yield node['manifest_path'], node['manifest_sha256']
            if _is_nonempty_str(node.get('profile_path')) and \
                    _is_nonempty_str(node.get('profile_sha256')):
                yield node['profile_path'], node['profile_sha256']
            for value in node.values():
                for pin in walk(value):
                    yield pin
        elif isinstance(node, list):
            for value in node:
                for pin in walk(value):
                    yield pin

    for record_id in RECORD_IDS:
        pins = [pin for pin in walk(live['records'][record_id])
                if pin[0] in known]
        pinned_transport = False
        for path, declared in pins:
            actual = known[path]
            if declared != actual:
                problems.append(
                    'record %s pins %s with sha256 %s, actual %s'
                    % (record_id, path, declared, actual))
            if path == TRANSPORT_INDEX_PATH:
                pinned_transport = True
        if not pinned_transport:
            problems.append(
                'record %s does not pin the transport index' % record_id)


def _check_duplicates_and_dispositions(entries_by_record, problems):
    groups = {}
    section_counts = {}
    for record_id in RECORD_IDS:
        for entry in entries_by_record.get(record_id, []):
            identity = _identity(entry)
            groups.setdefault(identity, {}).setdefault(
                record_id, []).append(entry)
            # The same adjudication may legitimately be cross-referenced from
            # two sections of one record (owner-decided list plus dedicated
            # route).  Only a repeat inside one source list is a duplicate.
            base_section = re.sub(r'\[\d+\]$', '', entry['section'])
            section_counts[(record_id, base_section, identity)] = \
                section_counts.get(
                    (record_id, base_section, identity), 0) + 1

    for (record_id, base_section, identity), count in section_counts.items():
        if count > 1:
            problems.append(
                'duplicate adjudication in %s: %s'
                % (record_id, identity[2]))

    dispositions = {}
    for identity in groups:
        dispositions.setdefault(
            (identity[1], identity[2]), set()).add(identity[0])
    for (kind, name), values in sorted(dispositions.items()):
        if len(values) > 1:
            problems.append(
                'disposition disagreement for %s %s: %s'
                % (kind, name, ', '.join(sorted(values))))
    return groups


def _check_drift_and_unshared(groups, rows, problems):
    for identity, by_record in groups.items():
        if len(by_record) >= 2:
            continue
        disposition, kind, name, key = identity
        if disposition == 'BOUND' and key is None:
            continue
        for record_id, entries in by_record.items():
            same_name = [
                other for other in groups
                if other != identity and other[1] == kind
                and other[2] == name
                and (set(groups[other]) - {record_id})
            ]
            if same_name:
                field = _identify_drift_field(entries[0], rows)
                if field is not None:
                    problems.append(
                        'record cites a differing tuple field %s for %s: %s'
                        % (field, name, record_id))
                else:
                    problems.append(
                        'record cites a differing adjudication tuple for '
                        '%s: %s' % (name, record_id))
            else:
                problems.append(
                    'unshared adjudication for %s in %s'
                    % (name, record_id))


def _check_shared_bound(shared, live, problems):
    rows = [row for row in live['transport_index'].get('bindings', [])
            if isinstance(row, dict)]
    profiles = _profile_by_manifest(live)
    for identity, by_record in shared.items():
        disposition, kind, name, key = identity
        if disposition != 'BOUND':
            continue
        matches = [row for row in rows if _binding_key(row) == key]
        if len(matches) != 1:
            problems.append(
                'shared BOUND tuple %r for %s does not resolve exactly once '
                'in the transport index' % (key, name))
            continue
        row = matches[0]
        resolved = profiles.get(row.get('manifest_sha256'), [])
        profile = resolved[0] if len(resolved) == 1 else None
        for record_id, entries in by_record.items():
            for entry in entries:
                if not _is_nonempty_str(entry['grant']):
                    problems.append(
                        'shared BOUND entry missing grant for %s: %s'
                        % (name, record_id))
                elif entry['grant'] != row.get('grants'):
                    problems.append(
                        'shared BOUND grant mismatch for %s: %s'
                        % (name, record_id))
                if not _is_nonempty_str(entry['profile_revision']):
                    problems.append(
                        'shared BOUND entry missing profile_revision for '
                        '%s: %s' % (name, record_id))
                elif profile is None or \
                        entry['profile_revision'] != profile.get(
                            'profile_revision'):
                    problems.append(
                        'shared BOUND profile_revision mismatch for %s: %s'
                        % (name, record_id))
                if entry['subject'] is not None and \
                        entry['subject'] != row.get('request_subject'):
                    problems.append(
                        'shared BOUND request subject mismatch for %s: %s'
                        % (name, record_id))


def _check_shared_not_bound(shared, problems):
    for identity, by_record in shared.items():
        disposition, kind, name, key = identity
        if disposition != 'NOT_BOUND':
            continue
        owners = {
            entry['owner'] for entries in by_record.values()
            for entry in entries
        }
        if len(owners) != 1 or not all(
                _is_nonempty_str(owner) for owner in owners):
            problems.append(
                'unbound owner mismatch for %s: %s'
                % (name, ', '.join(sorted(repr(o) for o in owners))))
        clause_sets = []
        for record_id, entries in by_record.items():
            for entry in entries:
                blocker = entry['blocker']
                if not _is_nonempty_str(blocker):
                    problems.append(
                        'unbound blocker missing for %s: %s'
                        % (name, record_id))
                    continue
                clause_set = _clause_set(blocker)
                if not clause_set:
                    problems.append(
                        'unbound blocker has no clauses for %s: %s'
                        % (name, record_id))
                clause_sets.append(clause_set)
        if clause_sets and not _all_nested(clause_sets):
            problems.append(
                'unbound blocker clause sets not nested for %s' % name)


def _check_anchor_coverage(shared, live, problems):
    transport = live['transport_index']
    rows = [row for row in transport.get('bindings', [])
            if isinstance(row, dict)]
    row_keys = [_binding_key(row) for row in rows]
    if len(row_keys) != len(set(row_keys)):
        problems.append('duplicate exact tuple in transport index')
    for row in rows:
        if not all(_is_nonempty_str(row.get(field)) for field in TUPLE_FIELDS):
            problems.append(
                'transport binding has an incomplete tuple: %r'
                % (_binding_key(row),))

    shared_bound = {
        identity[3] for identity in shared if identity[0] == 'BOUND'}
    if shared_bound != set(row_keys):
        problems.append(
            'shared BOUND tuples mismatch the transport index bindings')
    for row in rows:
        if _binding_key(row) not in shared_bound:
            problems.append(
                'transport binding %s has no shared adjudication'
                % row.get('query'))

    pending = transport.get('pending_product_reads')
    if not isinstance(pending, list):
        problems.append('transport index pending_product_reads must be a list')
        pending = []
    pending_needs = []
    for item in pending:
        if not isinstance(item, dict) or not _is_nonempty_str(
                item.get('screen_need')):
            problems.append(
                'transport index pending_product_reads entry is malformed')
            continue
        pending_needs.append(item['screen_need'])
        if item.get('status') != 'NOT_BOUND':
            problems.append(
                'transport pending product read must be NOT_BOUND: %s'
                % item['screen_need'])
    shared_products = {
        identity[2] for identity in shared if identity[1] == 'product'}
    if shared_products != set(pending_needs):
        problems.append(
            'shared product reads mismatch the transport index '
            'pending_product_reads')
    for need in pending_needs:
        if ('NOT_BOUND', 'product', need, None) not in shared:
            problems.append(
                'pending product read %s has no shared adjudication' % need)

    coverage = live['records']['commerce_read_name_coverage']
    owner_items = coverage.get('owner_decided_reads')
    expected_unbound = []
    if isinstance(owner_items, list):
        for item in owner_items:
            if isinstance(item, dict) and item.get('status') == 'NOT_BOUND' \
                    and _is_nonempty_str(item.get('name')):
                expected_unbound.append(item['name'])
    shared_unbound = {
        identity[2] for identity in shared
        if identity[0] == 'NOT_BOUND' and identity[1] == 'read'}
    if shared_unbound != set(expected_unbound):
        problems.append(
            'shared unbound reads mismatch the coverage NOT_BOUND names')
    for name in expected_unbound:
        if ('NOT_BOUND', 'read', name, None) not in shared:
            problems.append(
                'unbound read %s has no shared adjudication' % name)


def _check_outside_markers(record, live, problems):
    derived = _derived_outside_markers(live)
    if record.get('outside_markers') != derived:
        problems.append('join outside_markers snapshot mismatch')
    markers = record.get('outside_markers')
    if not isinstance(markers, list):
        problems.append('outside_markers must be a list')
        return
    profiles = _profile_by_manifest(live)
    rows = [row for row in live['transport_index'].get('bindings', [])
            if isinstance(row, dict)]
    coverage = live['records']['commerce_read_name_coverage']
    owner_names = {
        item.get('name') for item in coverage.get('owner_decided_reads', [])
        if isinstance(item, dict)
    }
    for index, marker in enumerate(markers):
        if not isinstance(marker, dict):
            problems.append(
                'outside_markers[%d] must be an object' % index)
            continue
        _check_keys(
            marker, OUTSIDE_MARKER_KEYS, 'outside_markers[%d]' % index,
            problems)
        name = marker.get('name')
        if name in owner_names:
            problems.append(
                'outside marker %s is also an owner-decided read' % name)
        source_items = coverage.get('outside_owner_decided_reads', [])
        source = next(
            (item for item in source_items
             if isinstance(item, dict) and item.get('name') == name), None)
        if source is None:
            problems.append(
                'outside marker %s does not match the coverage record' % name)
            continue
        profile_revision = source.get('profile_revision')
        revision_profiles = [
            profile for profiles_list in profiles.values()
            for profile in profiles_list
            if profile.get('profile_revision') == profile_revision
        ]
        if len(revision_profiles) != 1:
            problems.append(
                'outside marker %s profile_revision does not resolve: %r'
                % (name, profile_revision))
            continue
        manifest_sha = revision_profiles[0].get('manifest_sha256')
        matches = [
            row for row in rows
            if row.get('query') == name
            and row.get('manifest_sha256') == manifest_sha
        ]
        if len(matches) != 1:
            problems.append(
                'outside marker %s does not resolve on its declared profile'
                % name)


def _check_snapshot(record, shared, live, problems):
    snapshot = build_shared_snapshot(shared)
    declared = record.get('shared_reads')
    if not isinstance(declared, list):
        problems.append('shared_reads must be a list')
    else:
        for index, item in enumerate(declared):
            if not isinstance(item, dict):
                problems.append(
                    'shared_reads[%d] must be an object' % index)
                continue
            _check_keys(
                item, SHARED_READ_KEYS, 'shared_reads[%d]' % index, problems)
            tuple_value = item.get('tuple')
            if tuple_value is not None:
                if not isinstance(tuple_value, dict) or \
                        set(tuple_value) != set(TUPLE_FIELDS):
                    problems.append(
                        'shared_reads[%d].tuple must be null or carry the '
                        'exact tuple fields' % index)
        if declared != snapshot:
            problems.append('join shared_reads snapshot mismatch')

    counts = record.get('counts')
    derived_counts = build_counts(shared, live)
    if not isinstance(counts, dict):
        problems.append('counts must be an object')
    else:
        _check_keys(counts, COUNT_KEYS, 'counts', problems)
        for key in sorted(COUNT_KEYS):
            value = counts.get(key)
            if not _is_exact_int(value) or value != derived_counts[key]:
                problems.append(
                    'counts.%s mismatch: declared %r, derived %d'
                    % (key, value, derived_counts[key]))
            elif value != EXPECTED_COUNTS[key]:
                problems.append(
                    'counts.%s unexpected value: got %d, expected %d'
                    % (key, value, EXPECTED_COUNTS[key]))
    for key in sorted(EXPECTED_COUNTS):
        if derived_counts[key] != EXPECTED_COUNTS[key]:
            problems.append(
                'derived counts.%s mismatch: derived %d, expected %d'
                % (key, derived_counts[key], EXPECTED_COUNTS[key]))


def _check_blocker_join(record, shared, problems):
    section = record.get('blocker_join')
    if not isinstance(section, dict):
        problems.append('blocker_join must be an object')
        return
    _check_keys(section, BLOCKER_JOIN_KEYS, 'blocker_join', problems)
    if section.get('rule') != BLOCKER_JOIN_RULE:
        problems.append(
            'blocker_join.rule mismatch: %r' % (section.get('rule'),))
    if section.get('clause_delimiters') != BLOCKER_CLAUSE_DELIMITERS:
        problems.append('blocker_join.clause_delimiters mismatch')
    if section.get('trailing_predicates') != BLOCKER_TRAILING_PREDICATES:
        problems.append('blocker_join.trailing_predicates mismatch')
    observed = section.get('observed_variance')
    if not isinstance(observed, list):
        problems.append('blocker_join.observed_variance must be a list')
        return
    for index, item in enumerate(observed):
        if not isinstance(item, dict):
            problems.append(
                'blocker_join.observed_variance[%d] must be an object'
                % index)
            continue
        _check_keys(
            item, BLOCKER_VARIANCE_KEYS,
            'blocker_join.observed_variance[%d]' % index, problems)
    derived = _derived_blocker_variance(shared)
    if observed != derived:
        problems.append('blocker_join.observed_variance snapshot mismatch')
    for item in derived:
        if item['nested'] is not True:
            problems.append(
                'unbound blocker clause sets not nested for %s'
                % item['name'])


def _check_join_sources(record, live, problems):
    sources = record.get('sources')
    if not isinstance(sources, dict):
        problems.append('sources must be an object')
        return
    _check_keys(sources, SOURCE_KEYS, 'sources', problems)

    transport = sources.get('transport_index')
    actual_transport = hashlib.sha256(
        live['transport_index_bytes']).hexdigest()
    if not isinstance(transport, dict):
        problems.append('sources.transport_index must be an object')
    else:
        _check_keys(
            transport, PIN_KEYS, 'sources.transport_index', problems)
        if transport.get('path') != TRANSPORT_INDEX_PATH:
            problems.append(
                'sources.transport_index path mismatch: %r'
                % (transport.get('path'),))
        if transport.get('sha256') != actual_transport:
            problems.append(
                'sources.transport_index sha256 mismatch: declared %r, '
                'actual %s' % (transport.get('sha256'), actual_transport))

    expected_manifests = {}
    for key, path in MANIFESTS.items():
        expected_manifests[path] = hashlib.sha256(
            live['manifest_bytes'][path]).hexdigest()
    expected_profiles = {}
    for key, path in PROFILES.items():
        expected_profiles[path] = hashlib.sha256(
            live['profile_bytes'][path]).hexdigest()

    manifests = sources.get('manifests')
    if not isinstance(manifests, list):
        problems.append('sources.manifests must be a list')
    else:
        declared = {}
        for index, item in enumerate(manifests):
            if not isinstance(item, dict):
                problems.append(
                    'sources.manifests[%d] must be an object' % index)
                continue
            _check_keys(
                item, PIN_KEYS, 'sources.manifests[%d]' % index, problems)
            declared[item.get('path')] = item.get('sha256')
        if declared != expected_manifests:
            problems.append('sources.manifests pins mismatch live bytes')

    profiles = sources.get('profiles')
    if not isinstance(profiles, list):
        problems.append('sources.profiles must be a list')
    else:
        declared = {}
        for index, item in enumerate(profiles):
            if not isinstance(item, dict):
                problems.append(
                    'sources.profiles[%d] must be an object' % index)
                continue
            _check_keys(
                item, PIN_KEYS, 'sources.profiles[%d]' % index, problems)
            declared[item.get('path')] = item.get('sha256')
        if declared != expected_profiles:
            problems.append('sources.profiles pins mismatch live bytes')

    transport_digests = {
        profile.get('manifest_sha256')
        for profile in live['transport_index'].get('profiles', [])
        if isinstance(profile, dict)
    }
    if set(expected_manifests.values()) != transport_digests:
        problems.append(
            'join manifest pins mismatch transport index profile digests')


def _check_join_description(record, live, raw_bytes, problems):
    section = record.get('join')
    if not isinstance(section, dict):
        problems.append('join must be an object')
        return
    _check_keys(section, JOIN_KEYS, 'join', problems)
    if section.get('key') != list(TUPLE_FIELDS):
        problems.append('join.key mismatch: %r' % (section.get('key'),))
    if section.get('unbound_key') != ['name']:
        problems.append(
            'join.unbound_key mismatch: %r' % (section.get('unbound_key'),))

    declared_records = section.get('records')
    if not isinstance(declared_records, list):
        problems.append('join.records must be a list')
        return
    if len(declared_records) != len(RECORD_IDS):
        problems.append(
            'join.records must list the four joined records, got %d'
            % len(declared_records))
    declared_by_id = {}
    for index, item in enumerate(declared_records):
        if not isinstance(item, dict):
            problems.append(
                'join.records[%d] must be an object' % index)
            continue
        _check_keys(
            item, JOIN_RECORD_KEYS, 'join.records[%d]' % index, problems)
        record_id = item.get('id')
        if record_id not in RECORD_PATHS:
            problems.append(
                'join.records[%d] unknown id: %r' % (index, record_id))
            continue
        if record_id in declared_by_id:
            problems.append(
                'join.records duplicate id: %s' % record_id)
            continue
        declared_by_id[record_id] = item
        expected_path = RECORD_PATHS[record_id]
        if item.get('path') != expected_path:
            problems.append(
                'join.records %s path mismatch: %r'
                % (record_id, item.get('path')))
        actual_sha = hashlib.sha256(raw_bytes[record_id]).hexdigest()
        if item.get('sha256') != actual_sha:
            problems.append(
                'join.records %s sha256 mismatch: declared %r, actual %s'
                % (record_id, item.get('sha256'), actual_sha))
        sections = item.get('sections')
        if not isinstance(sections, list):
            problems.append(
                'join.records %s sections must be a list' % record_id)
            continue
        for section_index, sub in enumerate(sections):
            _check_keys(
                sub, SECTION_KEYS,
                'join.records %s sections[%d]'
                % (record_id, section_index), problems)
        if sections != EXPECTED_SECTIONS[record_id]:
            problems.append(
                'join.records %s extraction description mismatch'
                % record_id)
    if set(declared_by_id) != set(RECORD_IDS):
        problems.append(
            'join.records ids mismatch the four joined records')


def validate(record, live, raw_bytes):
    """Return a deterministic list of problem strings; empty means pass."""
    problems = []
    if not isinstance(record, dict):
        return ['join record root must be a JSON object']

    _check_keys(record, TOP_KEYS, 'top-level', problems)
    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append(
            'wrong record_schema_version: %r'
            % (record.get('record_schema_version'),))
    if record.get('record_kind') != RECORD_KIND:
        problems.append(
            'wrong record_kind: %r' % (record.get('record_kind'),))
    if type(record.get('normative')) is not bool or \
            record.get('normative') is not False:
        problems.append(
            'normative must be false, got %r' % (record.get('normative'),))
    if not isinstance(record.get('record_date'), str) or \
            not DATE_RE.match(record['record_date']):
        problems.append(
            'invalid record_date: %r' % (record.get('record_date'),))

    basis = record.get('basis')
    if not isinstance(basis, dict):
        problems.append('basis must be an object')
    else:
        _check_keys(basis, BASIS_KEYS, 'basis', problems)
        for field in ('observed_origin_main', 'base_commit'):
            value = basis.get(field)
            if not isinstance(value, str) or not SHA1_RE.match(value):
                problems.append('invalid basis.%s: %r' % (field, value))
        if basis.get('task') != EXPECTED_TASK:
            problems.append(
                'wrong basis.task: %r' % (basis.get('task'),))
        if basis.get('dependencies') != EXPECTED_DEPENDENCIES:
            problems.append(
                'wrong basis.dependencies: %r'
                % (basis.get('dependencies'),))
        if not _is_nonempty_str(basis.get('note')):
            problems.append('basis.note must be non-empty')

    _check_join_sources(record, live, problems)
    _check_join_description(record, live, raw_bytes, problems)

    _check_transport_profiles(live, problems)
    _check_record_pins(live, problems)

    extraction_problems = []
    entries_by_record = extract_entries(live, extraction_problems)
    problems.extend(extraction_problems)

    for record_id in RECORD_IDS:
        for entry in entries_by_record.get(record_id, []):
            if entry['disposition'] == 'BOUND' and entry['key'] is None:
                problems.append(
                    'bare-name resolution refused for read %s in %s'
                    % (entry['name'], record_id))

    groups = _check_duplicates_and_dispositions(entries_by_record, problems)
    rows = [row for row in live['transport_index'].get('bindings', [])
            if isinstance(row, dict)]
    _check_drift_and_unshared(groups, rows, problems)

    shared = {identity: by_record
              for identity, by_record in groups.items()
              if len(by_record) >= 2}
    _check_shared_bound(shared, live, problems)
    _check_shared_not_bound(shared, problems)
    _check_anchor_coverage(shared, live, problems)
    _check_outside_markers(record, live, problems)
    _check_snapshot(record, shared, live, problems)
    _check_blocker_join(record, shared, problems)

    characterizations = record.get('characterizations')
    if not isinstance(characterizations, list) or not characterizations or \
            not all(_is_nonempty_str(item) for item in characterizations):
        problems.append(
            'characterizations must be a non-empty list of strings')
    else:
        text = '\n'.join(characterizations).lower()
        for phrase in ('hold_semantic', 'undetermined', 'dual'):
            if phrase not in text:
                problems.append(
                    'characterizations missing required note: ' + phrase)

    non_claims = record.get('non_claims')
    if not isinstance(non_claims, list) or not non_claims or \
            not all(_is_nonempty_str(item) for item in non_claims):
        problems.append('non_claims must be a non-empty list of strings')
    else:
        text = '\n'.join(non_claims).lower()
        for phrase in ('non-normative', 'unverified', 'undetermined',
                       'no second source of truth'):
            if phrase not in text:
                problems.append(
                    'non_claims missing required disclaimer: ' + phrase)

    return problems


def load_live(root=ROOT):
    """Load the join record and every live input without mutating anything."""
    join_record = json.loads((root / JOIN_PATH).read_text(encoding='utf-8'))
    raw_bytes = {}
    for record_id, path in RECORD_PATHS.items():
        raw_bytes[record_id] = (root / path).read_bytes()
    raw_bytes['transport_index'] = (root / TRANSPORT_INDEX_PATH).read_bytes()
    for key, path in MANIFESTS.items():
        raw_bytes['manifest_' + key] = (root / path).read_bytes()
    for key, path in PROFILES.items():
        raw_bytes['profile_' + key] = (root / path).read_bytes()

    manifest_bytes = {
        path: raw_bytes['manifest_' + key]
        for key, path in MANIFESTS.items()
    }
    profile_bytes = {
        path: raw_bytes['profile_' + key]
        for key, path in PROFILES.items()
    }
    live = {
        'records': {
            record_id: json.loads(raw_bytes[record_id].decode('utf-8'))
            for record_id in RECORD_IDS
        },
        'transport_index': json.loads(
            raw_bytes['transport_index'].decode('utf-8')),
        'transport_index_bytes': raw_bytes['transport_index'],
        'manifest_bytes': manifest_bytes,
        'profile_bytes': profile_bytes,
        'manifests': {
            key: json.loads(raw_bytes['manifest_' + key].decode('utf-8'))
            for key in MANIFESTS
        },
        'profiles': {
            key: json.loads(raw_bytes['profile_' + key].decode('utf-8'))
            for key in PROFILES
        },
    }
    return join_record, live, raw_bytes


def self_test():
    """Mutate deep-copied live inputs; require each control's own diagnostic."""
    record, live, raw_bytes = load_live()
    baseline = validate(record, live, raw_bytes)
    if baseline:
        print('self-test: unmodified live inputs already fail:',
              file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def clone():
        live_copy = copy.deepcopy(live)
        return copy.deepcopy(record), live_copy, dict(raw_bytes)

    cases = []

    def coverage_item(mut_live, name):
        return next(
            item for item in mut_live['records']
            ['commerce_read_name_coverage']['owner_decided_reads']
            if item.get('name') == name)

    def interface_owner_item(mut_live, name):
        return next(
            item for item in mut_live['records']
            ['commerce_consumer_interface_map']['owner_decided_reads']
            ['items'] if item.get('name') == name)

    def interface_resale_item(mut_live, name):
        return next(
            item for item in mut_live['records']
            ['commerce_consumer_interface_map']['resale_read_routes']
            ['items'] if item.get('name') == name)

    def evidence_owner_item(mut_live, name):
        return next(
            item for item in mut_live['records']
            ['read_model_queries_evidence_map']['owner_decided_reads']
            if item.get('name') == name)

    # 1. BOUND disposition flips to NOT_BOUND in one record.
    r, lv, rb = clone()
    item = evidence_owner_item(lv, 'get_show')
    item.clear()
    item.update({
        'name': 'get_show',
        'status': 'NOT_BOUND',
        'owner': 'Astra',
        'blocker': 'synthetic disposition flip',
    })
    cases.append(('BOUND -> NOT_BOUND flip', (r, lv, rb),
                  'disposition disagreement for read get_show'))

    # 2. NOT_BOUND disposition flips to BOUND in one record.
    r, lv, rb = clone()
    item = interface_owner_item(lv, 'list_shows')
    item.clear()
    item.update({
        'name': 'list_shows',
        'disposition': 'BOUND',
        'binding': {
            'manifest_sha256':
                '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8',
            'method': 'POST',
            'path': LOCAL_CALL_PATH,
            'query': 'list_shows',
            'profile_revision': 'read-model-reference-1',
            'grants': 'none',
        },
        'request_subject': 'body.show_id',
        'grant': 'none',
    })
    cases.append(('NOT_BOUND -> BOUND flip', (r, lv, rb),
                  'disposition disagreement for read list_shows'))

    # 3. Manifest digest drift in one record.
    r, lv, rb = clone()
    interface_owner_item(lv, 'get_show')['binding']['manifest_sha256'] = \
        '1' * 64
    cases.append(('manifest_sha256 drift', (r, lv, rb),
                  'record cites a differing tuple field manifest_sha256 '
                  'for get_show'))

    # 4. Method drift in one record.
    r, lv, rb = clone()
    interface_owner_item(lv, 'get_show')['binding']['method'] = 'GET'
    cases.append(('method drift', (r, lv, rb),
                  'record cites a differing tuple field method for get_show'))

    # 5. Path drift in one record.
    r, lv, rb = clone()
    interface_owner_item(lv, 'get_show')['binding']['path'] = \
        READ_ROUTE_PREFIX + 'get_show'
    cases.append(('path drift', (r, lv, rb),
                  'record cites a differing tuple field path for get_show'))

    # 6. Grant drift in one record (tuple unchanged).
    r, lv, rb = clone()
    interface_owner_item(lv, 'get_show')['grant'] = \
        'local fixture resale reads only'
    cases.append(('grant drift', (r, lv, rb),
                  'shared BOUND grant mismatch for get_show: '
                  'commerce_consumer_interface_map'))

    # 7. Request subject drift in one record.
    r, lv, rb = clone()
    interface_owner_item(lv, 'get_show')['request_subject'] = 'body.booking_id'
    cases.append(('request subject drift', (r, lv, rb),
                  'shared BOUND request subject mismatch for get_show: '
                  'commerce_consumer_interface_map'))

    # 8. NOT_BOUND read gains a binding key.
    r, lv, rb = clone()
    coverage_item(lv, 'list_shows')['binding'] = {'method': 'POST'}
    cases.append(('NOT_BOUND gains binding', (r, lv, rb),
                  'not-bound read carries forbidden binding/route/manifest '
                  'key (binding) in commerce_read_name_coverage: list_shows'))

    # 9. NOT_BOUND read gains a route key.
    r, lv, rb = clone()
    interface_owner_item(lv, 'list_bookings')['route'] = \
        READ_ROUTE_PREFIX + 'list_bookings'
    cases.append(('NOT_BOUND gains route', (r, lv, rb),
                  'not-bound read carries forbidden binding/route/manifest '
                  'key (route) in commerce_consumer_interface_map: '
                  'list_bookings'))

    # 10. NOT_BOUND read gains a manifest key.
    r, lv, rb = clone()
    evidence_owner_item(lv, 'list_shows')['manifest_sha256'] = '2' * 64
    cases.append(('NOT_BOUND gains manifest_sha256', (r, lv, rb),
                  'not-bound read carries forbidden binding/route/manifest '
                  'key (manifest_sha256) in '
                  'read_model_queries_evidence_map: list_shows'))

    # 11. A shared read disappears from both records that carry its tuple.
    r, lv, rb = clone()
    lv['records']['commerce_consumer_interface_map']['resale_read_routes'][
        'items'] = [
        item for item in lv['records']['commerce_consumer_interface_map']
        ['resale_read_routes']['items']
        if item.get('name') != 'get_operation_recovery'
    ]
    lv['records']['read_model_queries_evidence_map'][
        'dedicated_resale_routes'] = [
        item for item in lv['records']
        ['read_model_queries_evidence_map']['dedicated_resale_routes']
        if item.get('query') != 'get_operation_recovery'
    ]
    cases.append(('missing shared read', (r, lv, rb),
                  'transport binding get_operation_recovery has no shared '
                  'adjudication'))

    # 12. A shared read is duplicated inside one record.
    r, lv, rb = clone()
    lv['records']['commerce_consumer_interface_map']['owner_decided_reads'][
        'items'].append(copy.deepcopy(interface_owner_item(lv, 'get_show')))
    cases.append(('duplicate shared read', (r, lv, rb),
                  'duplicate adjudication in commerce_consumer_interface_map: '
                  'get_show'))

    # 13. A shared read is resolved by bare name with no exact tuple.
    r, lv, rb = clone()
    coverage_item(lv, 'get_show')['binding'].pop('path')
    cases.append(('bare-name resolution refused', (r, lv, rb),
                  'bare-name resolution refused for read get_show in '
                  'commerce_read_name_coverage'))

    # 14. An unbound read is marked with a different owner.
    r, lv, rb = clone()
    coverage_item(lv, 'list_shows')['owner'] = 'Product/Protocol'
    cases.append(('wrong unbound owner', (r, lv, rb),
                  'unbound owner mismatch for list_shows'))

    # 15. An unbound read carries a non-nesting blocker clause set.
    r, lv, rb = clone()
    coverage_item(lv, 'list_shows')['blocker'] = \
        'an unrelated synthetic clause pending Astra'
    cases.append(('blocker clause sets not nested', (r, lv, rb),
                  'unbound blocker clause sets not nested for list_shows'))

    # 16. A transport-index tuple is duplicated.
    r, lv, rb = clone()
    lv['transport_index']['bindings'].append(
        copy.deepcopy(lv['transport_index']['bindings'][0]))
    cases.append(('duplicate transport tuple', (r, lv, rb),
                  'duplicate exact tuple in transport index'))

    # 17. A record pins the transport index with a stale digest.
    r, lv, rb = clone()
    lv['records']['commerce_read_name_coverage']['sources'][
        'transport_index']['sha256'] = '0' * 64
    cases.append(('record transport-index pin drift', (r, lv, rb),
                  'record commerce_read_name_coverage pins '
                  'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json '
                  'with sha256'))

    # 18. A transport profile widens its grant.
    r, lv, rb = clone()
    lv['transport_index']['profiles'][0]['grants'] = \
        'local fixture resale reads only'
    cases.append(('transport profile grant widening', (r, lv, rb),
                  'profile sdk/compat/profiles/'
                  'read-model-reference-1.profile.json grants mismatch '
                  'transport index'))

    # 19. The join record's shared snapshot goes stale.
    r, lv, rb = clone()
    r['shared_reads'][0]['name'] = 'synthetic_tampered_name'
    cases.append(('stale join snapshot', (r, lv, rb),
                  'join shared_reads snapshot mismatch'))

    # 20. The join record's counts go stale.
    r, lv, rb = clone()
    r['counts']['shared_bound'] = 15
    cases.append(('stale join counts', (r, lv, rb),
                  'counts.shared_bound mismatch'))

    # 21. The join record's manifest pin drifts.
    r, lv, rb = clone()
    r['sources']['manifests'][0]['sha256'] = '0' * 64
    cases.append(('join manifest pin drift', (r, lv, rb),
                  'sources.manifests pins mismatch live bytes'))

    # 22. A product read leaves the NOT_BOUND disposition.
    r, lv, rb = clone()
    lv['records']['commerce_read_name_coverage']['product_reads'][0][
        'status'] = 'BOUND'
    cases.append(('product read promoted to BOUND', (r, lv, rb),
                  'product_reads[0] status promotion refused '
                  '(must remain NOT_BOUND): Product search'))

    # 23. A capital fact cell contradicts its declared read status.
    r, lv, rb = clone()
    lv['records']['capital_fact_binding_matrix']['facts'][0]['cells'][0][
        'read_status'] = 'NOT_BOUND'
    cases.append(('capital cell read status disagreement', (r, lv, rb),
                  'capital_fact_binding_matrix facts[0].cells[0] read '
                  'get_settlement status disagreement'))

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

    after = validate(record, live, raw_bytes)
    if after:
        print(
            'self-test: live inputs mutated during self-test: ' + repr(after),
            file=sys.stderr)
        return 1

    print('self-test: pass (%d negative controls)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print(
            'usage: check_consumer_read_registry_consistency.py '
            '[--self-test]', file=sys.stderr)
        return 2
    if argv == ['--self-test']:
        return self_test()
    try:
        record, live, raw_bytes = load_live()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(
            'consumer read registry consistency input error: ' + str(error),
            file=sys.stderr)
        return 1
    problems = validate(record, live, raw_bytes)
    if problems:
        print(
            'consumer read registry consistency check failed:',
            file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    counts = record['counts']
    print(
        'consumer read registry consistency ok: '
        'records=%d shared=%d(bound=%d,not_bound=%d) '
        'transport_bindings=%d outside_markers=%d'
        % (
            counts['records'],
            counts['shared_reads'],
            counts['shared_bound'],
            counts['shared_not_bound'],
            counts['transport_bindings'],
            counts['outside_markers'],
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
