#!/usr/bin/env python3
"""Check the non-normative per-step Commerce journey read-coverage matrix.

This is a read-only, standard-library-only checker.  It re-derives the 44
ordered steps of the pinned Commerce journey pack from
``reference/booking_resale_admission/fixtures/commerce_journey_conformance_v1.json``
and ``.../commerce_journey_receipts_v1.json`` and compares them with
``docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json``.

For every step fact the matrix either cites published reads that resolve in
``docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`` by the exact
``(manifest_sha256, method, path, query)`` tuple with the row and profile grant,
or marks the fact ``NOT_BOUND`` with the existing owner and blocker from
``docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json`` and no substitute.  Payment
observation, issuance and admission remain separate facts with separate rows.

The checker rejects, at minimum:

- missing, duplicate, reordered or unknown steps;
- a read citation that does not resolve exactly once, carries the wrong grant,
  or cites a register ``NOT_BOUND`` read name;
- a ``NOT_BOUND`` fact carrying a binding, route, command, fallback or any
  other substitution key;
- promotion of a ``NOT_BOUND`` read name, including a transport-index row;
- a fact row that merges payment, issuance and admission (the fact kind is a
  single closed-enum string, and the seven fixture separate facts must be
  distinct rows with matching step, checkpoint and value);
- a read-pair cross-reference that does not resolve to the same exact binding,
  grant and observed transport-index digest as the fact's read;
- stale source pins, counts, or journey-fixture step order.

The record adds no fixture, read, route, command or protocol behavior.  It
records transport resolution only: semantic consumption stays ``HOLD_SEMANTIC``,
external consumer acceptance stays ``UNVERIFIED``, and the journey fixture
itself binds no read.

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
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from integration_gate.catalogue import git_blob_id

MATRIX_PATH = 'docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json'
MATRIX_DOC_PATH = 'docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md'

CONFORMANCE_PATH = (
    'reference/booking_resale_admission/fixtures/'
    'commerce_journey_conformance_v1.json'
)
RECEIPTS_PATH = (
    'reference/booking_resale_admission/fixtures/'
    'commerce_journey_receipts_v1.json'
)
TRANSPORT_INDEX_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
READ_NAME_COVERAGE_PATH = 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json'
COMPANION_INDEX_PATH = 'docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json'

SCHEMA_VERSION = 'kix-commerce-journey-read-coverage-matrix/1'
RECORD_KIND = 'NON_NORMATIVE_COMMERCE_JOURNEY_READ_COVERAGE_MATRIX'
EXPECTED_TASK = 'plan-commerce-journey-read-coverage-matrix'
EXPECTED_DATE = '2026-12-09'
EXPECTED_DEPENDENCIES = [
    'plan-commerce-consumer-interface-map',
    'plan-commerce-companion-evidence-index',
    'plan-plan-commerce-loss-recovery-index',
]
EXPECTED_STEP_COUNT = 44
EXPECTED_READ_NAME_COUNT = 13
EXPECTED_SEPARATE_FACTS = 7

SOURCE_PATHS = {
    'journey_conformance': CONFORMANCE_PATH,
    'journey_receipts': RECEIPTS_PATH,
    'read_binding_by_transport': TRANSPORT_INDEX_PATH,
    'read_name_coverage': READ_NAME_COVERAGE_PATH,
    'companion_evidence_index': COMPANION_INDEX_PATH,
}

TOP_KEYS = frozenset({
    'record_schema_version',
    'record_kind',
    'normative',
    'record_date',
    'basis',
    'qualification',
    'sources',
    'counts',
    'disposition_definitions',
    'binding_selection_rule',
    'read_name_universe',
    'steps',
    'separate_facts_rule',
    'read_pair_cross_references',
    'missing_read_rule',
    'non_claims',
})

BASIS_KEYS = frozenset({
    'observed_origin_main', 'base_commit', 'task', 'dependencies', 'note',
})
QUALIFICATION_KEYS = frozenset({
    'externalConsumerAcceptance', 'semanticConsumption', 'observationBasis',
    'journeyFixtureBindsReads', 'productPolicy', 'economicFinality',
})
QUALIFICATION_EXPECTED = {
    'externalConsumerAcceptance': 'UNVERIFIED',
    'semanticConsumption': 'HOLD_SEMANTIC',
    'observationBasis': 'TRANSPORT_RESOLUTION_ONLY',
    'journeyFixtureBindsReads': False,
    'productPolicy': 'UNDETERMINED',
    'economicFinality': 'UNDETERMINED',
}
PIN_KEYS = frozenset({'path', 'sha256', 'gitBlob'})

STEP_KEYS = frozenset({
    'index', 'step_id', 'group', 'source_action', 'source_ref', 'receipt_ref',
    'expect', 'rejection_code', 'facts', 'no_consumer_fact_reason',
})
BASE_FACT_KEYS = frozenset({
    'fact_id', 'fact_kind', 'fact_class', 'fact', 'checkpoint_path',
    'source_ref', 'value', 'disposition',
})
BOUND_FACT_KEYS = BASE_FACT_KEYS | {'reads'}
NOT_BOUND_FACT_KEYS = BASE_FACT_KEYS | {
    'read_name', 'owner', 'blocker', 'blocker_ref',
}
READ_KEYS = frozenset({
    'read_name', 'profile_revision', 'manifest_sha256', 'method', 'path',
    'query', 'request_subject', 'request_schema_ref', 'response_ref', 'grants',
})
UNIVERSE_BOUND_KEYS = frozenset({'name', 'status', 'binding'})
UNIVERSE_NOT_BOUND_KEYS = frozenset({
    'name', 'status', 'owner', 'blocker', 'blocker_ref',
})
BINDING_KEYS = frozenset({
    'profile_revision', 'manifest_sha256', 'method', 'path', 'query', 'grants',
})
XREF_KEYS = frozenset({
    'fact_id', 'read_pair_ref', 'binding_ref',
    'binding_index_sha256_observed', 'grants',
})

FORBIDDEN_NOT_BOUND_KEYS = frozenset({
    'action', 'binding', 'binding_ref', 'command', 'fallback', 'grants',
    'manifest_sha256', 'method', 'path', 'profile_revision', 'query', 'reads',
    'replacement', 'route', 'substitute',
})

COUNTS_KEYS = frozenset({
    'steps', 'steps_with_facts', 'no_consumer_fact_steps', 'facts',
    'bound_facts', 'not_bound_facts', 'bound_read_rows',
    'separate_facts_required', 'journey_read_names',
    'journey_read_names_bound', 'journey_read_names_not_bound',
    'read_pair_cross_references',
})

# Closed fact-kind enum partitioned into fact classes.  A row carries exactly
# one string kind; a list, merged label or unknown kind is rejected.
KIND_CLASS = {
    'payment_observation': 'payment',
    'resale_payment_observation': 'payment',
    'issuance_receipt': 'issuance',
    'issuance_right': 'issuance',
    'admission_authorization': 'admission',
    'admission_consumption': 'admission',
    'credential_state': 'admission',
    'consumption_replay': 'admission',
    'show_configuration': 'configuration',
    'show_directory_membership': 'discovery',
    'booking_directory_membership': 'discovery',
    'reservation_hold': 'booking_state',
    'reservation_confirmation': 'booking_state',
    'reservation_cancellation': 'booking_state',
    'right_adoption': 'right_state',
    'resale_listing': 'resale_listing',
    'resale_buy_hold': 'resale_listing',
    'settlement_initiated': 'settlement',
    'settlement_authorized': 'settlement',
    'settlement_captured': 'settlement',
    'settlement_committed': 'settlement',
    'settlement_distribution': 'settlement',
    'resale_settlement_binding': 'settlement',
    'settlement_cancelled': 'settlement',
    'settlement_failed': 'settlement',
    'refund_obligation': 'refund',
    'refund_acceptance': 'refund',
    'resale_transfer': 'transfer',
}

SHA1_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
EXPECTED_MATCH = 'DISTINCT_FACT_ROW_BY_STEP_CHECKPOINT_VALUE'
EXPECTED_FORBIDDEN = sorted(FORBIDDEN_NOT_BOUND_KEYS)
EXPECTED_APPLIES_TO = ['read_name_universe', 'steps[].facts']


def _is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _binding_key(row):
    return (
        row.get('manifest_sha256'),
        row.get('method'),
        row.get('path'),
        row.get('query'),
    )


def _same_json_value(left, right):
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if type(left) is not type(right):
        return False
    return left == right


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


def _resolve_pointer(root_obj, ref, prefix, label, problems):
    """Resolve a simple ``path#/a/b/c`` JSON pointer into a parsed object."""
    if not isinstance(ref, str) or not ref.startswith(prefix + '#'):
        problems.append('%s is not a %s pointer: %r' % (label, prefix, ref))
        return None
    pointer = ref[len(prefix) + 1:]
    node = root_obj
    for raw in pointer.split('/')[1:]:
        token = raw.replace('~1', '/').replace('~0', '~')
        if isinstance(node, list):
            try:
                node = node[int(token)]
            except (ValueError, IndexError):
                problems.append('%s does not resolve: %r' % (label, ref))
                return None
        elif isinstance(node, dict):
            if token not in node:
                problems.append('%s does not resolve: %r' % (label, ref))
                return None
            node = node[token]
        else:
            problems.append('%s does not resolve: %r' % (label, ref))
            return None
    return node


def _parse_conformance_fact_ref(ref, problems, label):
    """Return (step_index, checkpoint_path) for a conformance expect path ref."""
    prefix = CONFORMANCE_PATH + '#/steps/'
    if not isinstance(ref, str) or not ref.startswith(prefix):
        problems.append(
            '%s is not a conformance expect-path pointer: %r' % (label, ref))
        return None
    rest = ref[len(prefix):]
    parts = rest.split('/', 3)
    if len(parts) != 4 or parts[1] != 'expect' or parts[2] != 'paths':
        problems.append(
            '%s is not a conformance expect-path pointer: %r' % (label, ref))
        return None
    try:
        index = int(parts[0])
    except ValueError:
        problems.append('%s has a non-integer step index: %r' % (label, ref))
        return None
    return index, parts[3]


def _parse_binding_ref(ref, binding_count, problems, label):
    prefix = TRANSPORT_INDEX_PATH + '#/bindings/'
    if not isinstance(ref, str) or not ref.startswith(prefix):
        problems.append('%s is not a transport binding pointer: %r'
                        % (label, ref))
        return None
    token = ref[len(prefix):]
    if not token.isdigit():
        problems.append('%s has a non-integer binding index: %r' % (label, ref))
        return None
    index = int(token)
    if index < 0 or index >= binding_count:
        problems.append('%s binding index out of range: %r' % (label, ref))
        return None
    return index


def _parse_xref_ref(ref, pair_count, problems, label):
    prefix = COMPANION_INDEX_PATH + '#/read_pairs/'
    if not isinstance(ref, str) or not ref.startswith(prefix):
        problems.append('%s is not a companion read-pair pointer: %r'
                        % (label, ref))
        return None
    rest = ref[len(prefix):]
    parts = rest.split('/')
    if len(parts) != 3 or parts[1] != 'observations':
        problems.append('%s is not a companion read-pair pointer: %r'
                        % (label, ref))
        return None
    if not parts[0].isdigit():
        problems.append('%s has a non-integer read-pair index: %r'
                        % (label, ref))
        return None
    index = int(parts[0])
    if index < 0 or index >= pair_count:
        problems.append('%s read-pair index out of range: %r' % (label, ref))
        return None
    return index, parts[2]


def _resolve_binding_row(row, profiles, valid_bindings, problems, label):
    """Validate one read row against profiles and the exact transport tuple."""
    missing = sorted(READ_KEYS - set(row))
    extra = sorted(set(row) - READ_KEYS)
    if missing:
        problems.append('%s read missing keys: %s'
                        % (label, ', '.join(missing)))
        return False
    if extra:
        problems.append('%s read unexpected keys: %s'
                        % (label, ', '.join(extra)))
    read_name = row.get('read_name')
    if not _is_nonempty_str(read_name):
        problems.append('%s read missing read_name' % label)
        return False
    if row.get('query') != read_name:
        problems.append('%s read query must equal read_name: %s'
                        % (label, read_name))
    if not isinstance(row.get('manifest_sha256'), str) or not SHA256_RE.match(
            row.get('manifest_sha256')):
        problems.append('%s read has an invalid manifest_sha256' % label)
    profiles_by_rev = {}
    for prof in profiles:
        if isinstance(prof, dict) and _is_nonempty_str(prof.get('profile_revision')):
            profiles_by_rev.setdefault(prof['profile_revision'], []).append(prof)
    matches = profiles_by_rev.get(row.get('profile_revision'), [])
    if len(matches) != 1:
        problems.append('%s read profile resolution failed: %r matches=%d'
                        % (label, row.get('profile_revision'), len(matches)))
    else:
        profile = matches[0]
        if profile.get('manifest_sha256') != row.get('manifest_sha256'):
            problems.append('%s read manifest_sha256 does not match profile'
                            % label)
        if profile.get('grants') != row.get('grants'):
            problems.append('%s read grants mismatch vs profile' % label)
    key = _binding_key(row)
    rows = [candidate for candidate in valid_bindings
            if _binding_key(candidate) == key]
    if not rows:
        problems.append('%s read transport binding missing: %r'
                        % (label, key))
        return False
    if len(rows) > 1:
        problems.append('%s read transport binding ambiguous: matches=%d'
                        % (label, len(rows)))
        return False
    resolved = rows[0]
    if resolved.get('query') != read_name:
        problems.append('%s read transport query mismatch: %r'
                        % (label, resolved.get('query')))
    if resolved.get('grants') != row.get('grants'):
        problems.append('%s read grants mismatch vs transport row' % label)
    for field in ('request_subject', 'request_schema_ref', 'response_ref'):
        if resolved.get(field) != row.get(field):
            problems.append('%s read %s does not match transport row'
                            % (label, field))
    return True


def _derive_source_steps(conformance, receipts, problems):
    """Derive the ordered journey steps solely from the two pinned fixtures."""
    conf_steps = conformance.get('steps') if isinstance(conformance, dict) else None
    rec_steps = receipts.get('steps') if isinstance(receipts, dict) else None
    if not isinstance(conf_steps, list):
        problems.append('conformance steps must be a list')
        conf_steps = []
    if not isinstance(rec_steps, list):
        problems.append('receipts steps must be a list')
        rec_steps = []
    if len(conf_steps) != EXPECTED_STEP_COUNT:
        problems.append('conformance step count is %d, expected %d'
                        % (len(conf_steps), EXPECTED_STEP_COUNT))
    if len(rec_steps) != EXPECTED_STEP_COUNT:
        problems.append('receipts step count is %d, expected %d'
                        % (len(rec_steps), EXPECTED_STEP_COUNT))
    final_expect = conformance.get('final_expect') if isinstance(
        conformance, dict) else None
    if not isinstance(final_expect, dict):
        problems.append('conformance final_expect must be an object')
        final_expect = {}
    if final_expect.get('fsm_command_count') != EXPECTED_STEP_COUNT:
        problems.append('conformance fsm_command_count is %r, expected %d'
                        % (final_expect.get('fsm_command_count'),
                           EXPECTED_STEP_COUNT))
    if len(conf_steps) != len(rec_steps):
        problems.append('conformance and receipts step counts differ')
    derived = []
    for index in range(min(len(conf_steps), len(rec_steps))):
        conf_step = conf_steps[index]
        rec_step = rec_steps[index]
        if not isinstance(conf_step, dict) or not isinstance(rec_step, dict):
            problems.append('step[%d] must be an object in both fixtures'
                            % index)
            continue
        step_id = conf_step.get('id')
        if not _is_nonempty_str(step_id):
            problems.append('conformance step[%d] missing id' % index)
            step_id = '<missing>'
        if rec_step.get('id') != step_id:
            problems.append('receipts step id mismatch at %d: %r != %r'
                            % (index, rec_step.get('id'), step_id))
        if rec_step.get('action') != conf_step.get('action'):
            problems.append('receipts action mismatch at %d: %r != %r'
                            % (index, rec_step.get('action'),
                               conf_step.get('action')))
        if 'expect_error' in conf_step:
            expect = 'rejection'
            code = conf_step.get('expect_error')
            if rec_step.get('rejection_code') != code:
                problems.append('receipts rejection_code mismatch at %d: %r != %r'
                                % (index, rec_step.get('rejection_code'), code))
            if rec_step.get('receipt') is not None:
                problems.append('receipts rejection step has a receipt at %d'
                                % index)
        else:
            expect = 'receipt'
            code = None
            if 'receipt' not in rec_step:
                problems.append('receipts receipt step missing receipt at %d'
                                % index)
            if rec_step.get('rejection_code') is not None:
                problems.append('receipts receipt step has rejection_code at %d'
                                % index)
        derived.append({
            'index': index + 1,
            'step_id': step_id,
            'group': conf_step.get('group'),
            'source_action': conf_step.get('action'),
            'expect': expect,
            'rejection_code': code,
        })
    return derived, final_expect


def validate(record, conformance, receipts, transport_index, register,
             companion, source_bytes=None):
    """Return a deterministic list of problem strings; empty means pass."""
    problems = []
    if not isinstance(record, dict):
        return ['matrix root must be a JSON object']
    for value, label in (
            (conformance, 'conformance fixture'),
            (receipts, 'receipts fixture'),
            (transport_index, 'transport index'),
            (register, 'read-name register'),
            (companion, 'companion evidence index')):
        if not isinstance(value, dict):
            return ['%s root must be a JSON object' % label]

    _check_keys(record, TOP_KEYS, 'root', problems)
    if record.get('record_schema_version') != SCHEMA_VERSION:
        problems.append('wrong record_schema_version: %r'
                        % (record.get('record_schema_version'),))
    if record.get('record_kind') != RECORD_KIND:
        problems.append('wrong record_kind: %r' % (record.get('record_kind'),))
    if type(record.get('normative')) is not bool or record.get('normative') is not False:
        problems.append('normative must be false, got %r'
                        % (record.get('normative'),))
    if record.get('record_date') != EXPECTED_DATE:
        problems.append('wrong record_date: %r' % (record.get('record_date'),))

    # --- basis -----------------------------------------------------------
    basis = record.get('basis')
    if _check_keys(basis, BASIS_KEYS, 'basis', problems):
        observed = basis.get('observed_origin_main')
        base = basis.get('base_commit')
        if not isinstance(observed, str) or not SHA1_RE.match(observed):
            problems.append('invalid basis.observed_origin_main: %r' % (observed,))
        if not isinstance(base, str) or not SHA1_RE.match(base):
            problems.append('invalid basis.base_commit: %r' % (base,))
        if observed != base:
            problems.append('basis observed_origin_main and base_commit differ')
        if basis.get('task') != EXPECTED_TASK:
            problems.append('wrong basis.task: %r' % (basis.get('task'),))
        if basis.get('dependencies') != EXPECTED_DEPENDENCIES:
            problems.append('wrong basis.dependencies: %r'
                            % (basis.get('dependencies'),))
        if not _is_nonempty_str(basis.get('note')):
            problems.append('basis.note must be a non-empty string')

    # --- qualification ---------------------------------------------------
    qualification = record.get('qualification')
    if _check_keys(qualification, QUALIFICATION_KEYS, 'qualification', problems):
        for key, expected in sorted(QUALIFICATION_EXPECTED.items()):
            actual = qualification.get(key)
            if expected is False and type(actual) is not bool:
                problems.append('qualification.%s must be a bool' % key)
            elif actual != expected or (
                    expected is False and actual is not False):
                problems.append('qualification.%s is %r, expected %r'
                                % (key, actual, expected))

    # --- source pins -----------------------------------------------------
    sources = record.get('sources')
    actual_pins = {}
    if not isinstance(sources, dict):
        problems.append('sources must be an object')
        sources = {}
    missing_src = sorted(set(SOURCE_PATHS) - set(sources))
    extra_src = sorted(set(sources) - set(SOURCE_PATHS))
    if missing_src:
        problems.append('missing source entries: ' + ', '.join(missing_src))
    if extra_src:
        problems.append('unexpected source entries: ' + ', '.join(extra_src))
    for key, expected_path in sorted(SOURCE_PATHS.items()):
        entry = sources.get(key)
        if entry is None:
            continue
        if not _check_keys(entry, PIN_KEYS, 'source %s' % key, problems):
            continue
        if entry.get('path') != expected_path:
            problems.append('source path mismatch for %s: got %r, expected %r'
                            % (key, entry.get('path'), expected_path))
        digest = entry.get('sha256')
        blob = entry.get('gitBlob')
        if not isinstance(digest, str) or not SHA256_RE.match(digest):
            problems.append('invalid source sha256 for %s: %r' % (key, digest))
        if not isinstance(blob, str) or not SHA1_RE.match(blob):
            problems.append('invalid source gitBlob for %s: %r' % (key, blob))
        if source_bytes is not None and key in source_bytes:
            actual_sha = hashlib.sha256(source_bytes[key]).hexdigest()
            actual_blob = git_blob_id(source_bytes[key])
            actual_pins[key] = (actual_sha, actual_blob)
            if digest != actual_sha:
                problems.append('source sha256 mismatch for %s: declared %s, '
                                'actual %s' % (key, digest, actual_sha))
            if blob != actual_blob:
                problems.append('source gitBlob mismatch for %s: declared %s, '
                                'actual %s' % (key, blob, actual_blob))

    # The receipts fixture embeds a pin of the conformance fixture it replays.
    fixture_pin = receipts.get('fixture')
    if not isinstance(fixture_pin, dict):
        problems.append('receipts fixture pin must be an object')
    else:
        if fixture_pin.get('path') != CONFORMANCE_PATH:
            problems.append('receipts fixture pin path mismatch: %r'
                            % (fixture_pin.get('path'),))
        if ('journey_conformance' in actual_pins):
            actual_sha, actual_blob = actual_pins['journey_conformance']
            if fixture_pin.get('sha256') != actual_sha:
                problems.append('receipts embedded conformance sha256 mismatch')
            if fixture_pin.get('gitBlob') != actual_blob:
                problems.append('receipts embedded conformance gitBlob mismatch')

    # --- derive the ordered journey steps --------------------------------
    derived, final_expect = _derive_source_steps(
        conformance, receipts, problems)
    derived_ids = [step['step_id'] for step in derived]

    # --- transport index, profiles and bindings --------------------------
    profiles = transport_index.get('profiles')
    bindings = transport_index.get('bindings')
    if not isinstance(profiles, list):
        problems.append('transport index profiles must be a list')
        profiles = []
    if not isinstance(bindings, list):
        problems.append('transport index bindings must be a list')
        bindings = []
    valid_bindings = []
    for index, row in enumerate(bindings):
        if not isinstance(row, dict):
            problems.append('transport binding[%d] must be an object' % index)
            continue
        valid_bindings.append(row)

    # --- register-derived read-name universe -----------------------------
    owner_reads = register.get('owner_decided_reads')
    if not isinstance(owner_reads, list):
        problems.append('register owner_decided_reads must be a list')
        owner_reads = []
    register_by_name = {}
    for index, entry in enumerate(owner_reads):
        if isinstance(entry, dict) and _is_nonempty_str(entry.get('name')):
            register_by_name.setdefault(entry['name'], []).append((index, entry))
    register_bound = set()
    register_not_bound = set()
    for name, entries in register_by_name.items():
        statuses = {entry.get('status') for _, entry in entries}
        if statuses == {'BOUND'}:
            register_bound.add(name)
        elif statuses == {'NOT_BOUND'}:
            register_not_bound.add(name)

    # No NOT_BOUND register name may appear as a transport-index query.
    for name in sorted(register_not_bound):
        for row in valid_bindings:
            if row.get('query') == name:
                problems.append(
                    'NOT_BOUND read appears as transport binding: ' + name)
                break

    # --- steps -----------------------------------------------------------
    steps = record.get('steps')
    matrix_ids = []
    if not isinstance(steps, list):
        problems.append('steps must be a list')
        steps = []
    for position, step in enumerate(steps):
        if isinstance(step, dict) and isinstance(step.get('step_id'), str):
            matrix_ids.append(step['step_id'])
    if len(steps) != EXPECTED_STEP_COUNT:
        problems.append('matrix step count is %d, expected %d'
                        % (len(steps), EXPECTED_STEP_COUNT))
    for expected_id in derived_ids:
        count = matrix_ids.count(expected_id)
        if count == 0:
            problems.append('missing step: ' + expected_id)
        elif count > 1:
            problems.append('duplicate step: %s (%d)' % (expected_id, count))
    for actual_id in matrix_ids:
        if actual_id not in derived_ids:
            problems.append('unknown step: ' + actual_id)
    for position, derived_step in enumerate(derived):
        expected_id = derived_step['step_id']
        if expected_id in matrix_ids and position < len(matrix_ids):
            if matrix_ids[position] != expected_id:
                problems.append('reordered step: ' + expected_id)

    fact_ids = set()
    fact_rows = {}
    steps_by_index = {}
    for position, step in enumerate(steps):
        label = 'steps[%d]' % position
        if not _check_keys(step, STEP_KEYS, label, problems):
            continue
        index = step.get('index')
        step_id = step.get('step_id')
        if type(index) is not int or index != position + 1:
            problems.append('%s index is %r, expected %d'
                            % (label, index, position + 1))
        if position < len(derived):
            expected = derived[position]
            if step_id != expected['step_id']:
                problems.append('%s step_id is %r, expected %r'
                                % (label, step_id, expected['step_id']))
            if step.get('group') != expected['group']:
                problems.append('%s group is %r, expected %r'
                                % (label, step.get('group'), expected['group']))
            if step.get('source_action') != expected['source_action']:
                problems.append('%s source_action is %r, expected %r'
                                % (label, step.get('source_action'),
                                   expected['source_action']))
            if step.get('expect') != expected['expect']:
                problems.append('%s expect is %r, expected %r'
                                % (label, step.get('expect'),
                                   expected['expect']))
            if step.get('expect') not in ('receipt', 'rejection'):
                problems.append('%s has an invalid expect value' % label)
            if step.get('rejection_code') != expected['rejection_code']:
                problems.append('%s rejection_code is %r, expected %r'
                                % (label, step.get('rejection_code'),
                                   expected['rejection_code']))
            pointer = '#/steps/%d' % position
            if step.get('source_ref') != CONFORMANCE_PATH + pointer:
                problems.append('%s source_ref mismatch: %r'
                                % (label, step.get('source_ref')))
            if expected['expect'] == 'receipt':
                receipt_ref = RECEIPTS_PATH + '#/steps/%d/receipt' % position
            else:
                receipt_ref = RECEIPTS_PATH + '#/steps/%d/rejection_code' % position
            if step.get('receipt_ref') != receipt_ref:
                problems.append('%s receipt_ref mismatch: %r'
                                % (label, step.get('receipt_ref')))
        facts = step.get('facts')
        if not isinstance(facts, list):
            problems.append('%s facts must be a list' % label)
            facts = []
        if facts and step.get('no_consumer_fact_reason') is not None:
            problems.append('%s has facts and a no_consumer_fact_reason'
                            % label)
        if not facts and not _is_nonempty_str(
                step.get('no_consumer_fact_reason')):
            problems.append('%s missing no_consumer_fact_reason: %s'
                            % (label, step_id))
        steps_by_index[step_id] = step
        for fact_position, fact in enumerate(facts):
            flabel = '%s.facts[%d]' % (label, fact_position)
            if not isinstance(fact, dict):
                problems.append('%s must be an object' % flabel)
                continue
            fact_id = fact.get('fact_id')
            if not _is_nonempty_str(fact_id):
                problems.append('%s missing fact_id' % flabel)
                fact_id = '%s#%d' % (label, fact_position)
            if fact_id in fact_ids:
                problems.append('duplicate fact_id: ' + fact_id)
            fact_ids.add(fact_id)
            fact_rows[fact_id] = fact
            disposition = fact.get('disposition')
            if disposition == 'BOUND':
                keys = BOUND_FACT_KEYS
            elif disposition == 'NOT_BOUND':
                keys = NOT_BOUND_FACT_KEYS
            else:
                problems.append('%s has an invalid disposition: %r'
                                % (flabel, disposition))
                keys = BASE_FACT_KEYS
            _check_keys(fact, keys, flabel, problems)

            kind = fact.get('fact_kind')
            if not isinstance(kind, str):
                problems.append(
                    'fact_kind must be a single string: %s' % fact_id)
            elif kind not in KIND_CLASS:
                problems.append('unknown fact_kind: %s' % kind)
            else:
                if fact.get('fact_class') != KIND_CLASS[kind]:
                    problems.append('%s fact_class is %r, expected %r'
                                    % (flabel, fact.get('fact_class'),
                                       KIND_CLASS[kind]))
            if not _is_nonempty_str(fact.get('fact')):
                problems.append('%s missing fact text' % flabel)
            checkpoint = fact.get('checkpoint_path')
            if not _is_nonempty_str(checkpoint):
                problems.append('%s missing checkpoint_path' % flabel)
                checkpoint = None
            parsed = _parse_conformance_fact_ref(
                fact.get('source_ref'), problems, flabel + '.source_ref')
            if parsed is not None:
                source_index, source_path = parsed
                if source_index != position:
                    problems.append('%s source_ref points at step %d'
                                    % (flabel, source_index))
                if checkpoint is not None and source_path != checkpoint:
                    problems.append('%s source_ref path does not match '
                                    'checkpoint_path' % flabel)
                conf_steps = conformance.get('steps') or []
                if 0 <= source_index < len(conf_steps):
                    paths = conf_steps[source_index].get('expect', {}).get(
                        'paths', {})
                    if source_path not in paths:
                        problems.append('%s checkpoint_path does not resolve'
                                        % flabel)
                    elif 'value' not in fact:
                        problems.append('%s missing fixture value' % flabel)
                    elif not _same_json_value(fact.get('value'),
                                              paths[source_path]):
                        problems.append('%s fact value mismatch: declared %r, '
                                        'fixture %r'
                                        % (flabel, fact.get('value'),
                                           paths[source_path]))

            if disposition == 'BOUND':
                reads = fact.get('reads')
                if not isinstance(reads, list) or not reads:
                    problems.append('%s BOUND fact must have reads' % flabel)
                    reads = []
                for read_position, read in enumerate(reads):
                    rlabel = '%s.reads[%d]' % (flabel, read_position)
                    if not isinstance(read, dict):
                        problems.append('%s must be an object' % rlabel)
                        continue
                    _resolve_binding_row(
                        read, profiles, valid_bindings, problems, rlabel)
                    read_name = read.get('read_name')
                    if isinstance(read_name, str):
                        if read_name in register_not_bound:
                            problems.append(
                                'BOUND read uses NOT_BOUND read name: '
                                + read_name)
                        elif read_name not in register_bound:
                            problems.append(
                                'BOUND read is not a register BOUND name: '
                                + read_name)
            elif disposition == 'NOT_BOUND':
                for forbidden in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(fact)):
                    problems.append('NOT_BOUND fact has forbidden key %s: %s'
                                    % (forbidden, fact_id))
                read_name = fact.get('read_name')
                if not _is_nonempty_str(read_name):
                    problems.append('%s missing read_name' % flabel)
                elif read_name not in register_not_bound:
                    problems.append(
                        'NOT_BOUND fact uses a read name that is not register '
                        'NOT_BOUND: %s' % read_name)
                else:
                    entries = register_by_name.get(read_name, [])
                    exact = [
                        (index, entry) for index, entry in entries
                        if entry.get('owner') == fact.get('owner')
                        and entry.get('blocker') == fact.get('blocker')
                    ]
                    if len(exact) != 1:
                        problems.append(
                            '%s owner/blocker does not match the register '
                            'entry for %s' % (flabel, read_name))
                    blocker_ref = fact.get('blocker_ref')
                    resolved = _resolve_pointer(
                        register, blocker_ref, READ_NAME_COVERAGE_PATH,
                        flabel + '.blocker_ref', problems)
                    if isinstance(resolved, dict):
                        if (resolved.get('name') != read_name
                                or resolved.get('owner') != fact.get('owner')
                                or resolved.get('blocker') != fact.get('blocker')
                                or resolved.get('status') != 'NOT_BOUND'):
                            problems.append(
                                '%s blocker_ref does not resolve to the same '
                                'NOT_BOUND register entry' % flabel)

    # --- read-name universe ----------------------------------------------
    universe = record.get('read_name_universe')
    universe_items = []
    if not _check_keys(universe, frozenset({'source_ref', 'items'}),
                       'read_name_universe', problems):
        universe = {}
    else:
        if universe.get('source_ref') != CONFORMANCE_PATH + \
                '#/final_expect/read_queries':
            problems.append('read_name_universe source_ref mismatch: %r'
                            % (universe.get('source_ref'),))
        items = universe.get('items')
        if not isinstance(items, list):
            problems.append('read_name_universe items must be a list')
            items = []
        universe_items = items
    fixture_names = final_expect.get('read_queries')
    if not isinstance(fixture_names, list):
        problems.append('conformance read_queries must be a list')
        fixture_names = []
    if len(fixture_names) != EXPECTED_READ_NAME_COUNT:
        problems.append('fixture read_queries count is %d, expected %d'
                        % (len(fixture_names), EXPECTED_READ_NAME_COUNT))
    universe_names = [item.get('name') for item in universe_items
                      if isinstance(item, dict)]
    for name in fixture_names:
        count = universe_names.count(name)
        if count == 0:
            problems.append('read_name_universe missing name: ' + str(name))
        elif count > 1:
            problems.append('read_name_universe duplicate name: ' + str(name))
    for name in universe_names:
        if name not in fixture_names:
            problems.append('read_name_universe unknown name: ' + str(name))
    if universe_names != fixture_names:
        problems.append('read_name_universe order does not match the fixture')
    for position, item in enumerate(universe_items):
        ilabel = 'read_name_universe.items[%d]' % position
        if not isinstance(item, dict):
            problems.append('%s must be an object' % ilabel)
            continue
        name = item.get('name')
        if not _is_nonempty_str(name):
            problems.append('%s missing name' % ilabel)
            continue
        entries = register_by_name.get(name, [])
        if len(entries) != 1:
            problems.append('%s does not resolve to one register entry: %s'
                            % (ilabel, name))
            continue
        register_index, register_entry = entries[0]
        register_status = register_entry.get('status')
        if item.get('status') != register_status:
            problems.append('%s status is %r, register is %r'
                            % (ilabel, item.get('status'), register_status))
        if register_status == 'BOUND':
            _check_keys(item, UNIVERSE_BOUND_KEYS, ilabel, problems)
            binding = item.get('binding')
            if not isinstance(binding, dict):
                problems.append('%s binding must be an object' % ilabel)
                continue
            _check_keys(binding, BINDING_KEYS, ilabel + '.binding', problems)
            if binding != register_entry.get('binding'):
                problems.append('%s binding does not equal the register binding'
                                % ilabel)
            key = _binding_key(binding)
            rows = [row for row in valid_bindings
                    if _binding_key(row) == key]
            if len(rows) == 0:
                problems.append('%s universe binding missing: %r'
                                % (ilabel, key))
            elif len(rows) > 1:
                problems.append('%s universe binding ambiguous: matches=%d'
                                % (ilabel, len(rows)))
            else:
                row = rows[0]
                if row.get('grants') != binding.get('grants'):
                    problems.append('%s universe binding grants mismatch'
                                    % ilabel)
                profile_matches = [
                    prof for prof in profiles
                    if isinstance(prof, dict)
                    and prof.get('profile_revision')
                    == binding.get('profile_revision')
                ]
                if len(profile_matches) != 1:
                    problems.append('%s universe profile resolution failed'
                                    % ilabel)
                else:
                    profile = profile_matches[0]
                    if profile.get('manifest_sha256') != binding.get(
                            'manifest_sha256'):
                        problems.append(
                            '%s universe manifest_sha256 does not match profile'
                            % ilabel)
                    if profile.get('grants') != binding.get('grants'):
                        problems.append(
                            '%s universe grants mismatch vs profile' % ilabel)
        elif register_status == 'NOT_BOUND':
            _check_keys(item, UNIVERSE_NOT_BOUND_KEYS, ilabel, problems)
            if item.get('owner') != register_entry.get('owner'):
                problems.append('%s owner does not match the register' % ilabel)
            if item.get('blocker') != register_entry.get('blocker'):
                problems.append('%s blocker does not match the register'
                                % ilabel)
            expected_ref = '%s#/owner_decided_reads/%d' % (
                READ_NAME_COVERAGE_PATH, register_index)
            if item.get('blocker_ref') != expected_ref:
                problems.append('%s blocker_ref is %r, expected %r'
                                % (ilabel, item.get('blocker_ref'),
                                   expected_ref))
            for forbidden in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(item)):
                problems.append('NOT_BOUND universe item has forbidden key %s: '
                                '%s' % (forbidden, name))
        else:
            problems.append('%s has an unknown register status: %r'
                            % (ilabel, register_status))

    # --- separate-fact rule ----------------------------------------------
    separate = record.get('separate_facts_rule')
    required_separate = final_expect.get('separate_facts')
    if not isinstance(required_separate, list):
        problems.append('conformance separate_facts must be a list')
        required_separate = []
    if _check_keys(separate, frozenset({
            'source_ref', 'requirement', 'required_facts', 'match'}),
            'separate_facts_rule', problems):
        if separate.get('source_ref') != CONFORMANCE_PATH + \
                '#/final_expect/separate_facts':
            problems.append('separate_facts_rule source_ref mismatch: %r'
                            % (separate.get('source_ref'),))
        if not _is_nonempty_str(separate.get('requirement')):
            problems.append('separate_facts_rule requirement must be non-empty')
        expected_labels = [entry.get('fact') for entry in required_separate
                           if isinstance(entry, dict)]
        if separate.get('required_facts') != expected_labels:
            problems.append('separate_facts_rule required_facts do not match '
                            'the fixture')
        if separate.get('match') != EXPECTED_MATCH:
            problems.append('separate_facts_rule match is %r, expected %r'
                            % (separate.get('match'), EXPECTED_MATCH))
    required_match = {}
    for entry in required_separate:
        if not isinstance(entry, dict):
            continue
        label = entry.get('fact')
        step_id = entry.get('step')
        path = entry.get('path')
        value = entry.get('value')
        step = steps_by_index.get(step_id)
        if step is None:
            problems.append('separate fact step is missing: %s' % step_id)
            continue
        matches = [
            fact for fact in step.get('facts', [])
            if isinstance(fact, dict)
            and fact.get('checkpoint_path') == path
            and _same_json_value(fact.get('value'), value)
        ]
        if len(matches) == 0:
            problems.append('separate fact missing: %s' % label)
        elif len(matches) > 1:
            problems.append('separate fact duplicated: %s' % label)
        else:
            required_match[label] = id(matches[0])
    if len(required_match) == EXPECTED_SEPARATE_FACTS:
        if len(set(required_match.values())) != EXPECTED_SEPARATE_FACTS:
            problems.append('separate facts are not distinct rows')

    # --- read-pair cross references --------------------------------------
    xrefs = record.get('read_pair_cross_references')
    if not isinstance(xrefs, list):
        problems.append('read_pair_cross_references must be a list')
        xrefs = []
    pair_entries = companion.get('read_pairs')
    if not isinstance(pair_entries, list):
        problems.append('companion read_pairs must be a list')
        pair_entries = []
    actual_transport_sha = None
    if source_bytes is not None and 'read_binding_by_transport' in source_bytes:
        actual_transport_sha = hashlib.sha256(
            source_bytes['read_binding_by_transport']).hexdigest()
    seen_xrefs = set()
    for position, xref in enumerate(xrefs):
        xlabel = 'read_pair_cross_references[%d]' % position
        if not _check_keys(xref, XREF_KEYS, xlabel, problems):
            continue
        signature = (xref.get('fact_id'), xref.get('read_pair_ref'))
        if signature in seen_xrefs:
            problems.append('%s is duplicated' % xlabel)
        seen_xrefs.add(signature)
        fact = fact_rows.get(xref.get('fact_id'))
        if not isinstance(fact, dict):
            problems.append('%s fact_id does not resolve: %r'
                            % (xlabel, xref.get('fact_id')))
            continue
        if fact.get('disposition') != 'BOUND':
            problems.append('%s fact is not BOUND: %r'
                            % (xlabel, xref.get('fact_id')))
            continue
        binding_ref = xref.get('binding_ref')
        binding_index = _parse_binding_ref(
            binding_ref, len(valid_bindings), problems, xlabel + '.binding_ref')
        if binding_index is None:
            continue
        row = valid_bindings[binding_index]
        parsed_pair = _parse_xref_ref(
            xref.get('read_pair_ref'), len(pair_entries), problems,
            xlabel + '.read_pair_ref')
        if parsed_pair is None:
            continue
        pair_index, observation_key = parsed_pair
        pair = pair_entries[pair_index]
        observations = pair.get('observations') if isinstance(pair, dict) else None
        if not isinstance(observations, dict):
            problems.append('%s companion read pair has no observations'
                            % xlabel)
            continue
        observation = observations.get(observation_key)
        if not isinstance(observation, dict):
            problems.append('%s observation does not resolve: %s'
                            % (xlabel, observation_key))
            continue
        if observation.get('binding_ref') != binding_ref:
            problems.append('%s observation binding_ref mismatch' % xlabel)
        if observation.get('grants') != xref.get('grants'):
            problems.append('%s read-pair cross-reference grants mismatch'
                            % xlabel)
        if row.get('grants') != xref.get('grants'):
            problems.append('%s read-pair cross-reference grants mismatch'
                            % xlabel)
        binding_index_pin = pair.get('binding_index') if isinstance(
            pair, dict) else None
        if not isinstance(binding_index_pin, dict):
            problems.append('%s companion read pair binding_index missing'
                            % xlabel)
        else:
            if binding_index_pin.get('path') != TRANSPORT_INDEX_PATH:
                problems.append('%s companion binding_index path mismatch'
                                % xlabel)
            observed = xref.get('binding_index_sha256_observed')
            if observed != binding_index_pin.get('sha256'):
                problems.append(
                    '%s binding_index_sha256_observed does not match the '
                    'companion entry' % xlabel)
            if actual_transport_sha is not None and observed != actual_transport_sha:
                problems.append(
                    '%s binding_index_sha256_observed does not match the live '
                    'transport index' % xlabel)
        fact_reads = fact.get('reads') if isinstance(fact.get('reads'), list) else []
        match = [
            read for read in fact_reads
            if isinstance(read, dict)
            and _binding_key(read) == _binding_key(row)
            and read.get('grants') == xref.get('grants') == row.get('grants')
        ]
        if not match:
            problems.append(
                '%s does not resolve to the same binding as the fact read'
                % xlabel)

    # --- counts ----------------------------------------------------------
    counts = record.get('counts')
    actual_counts = {
        'steps': len(steps),
        'steps_with_facts': sum(
            1 for step in steps
            if isinstance(step, dict) and step.get('facts')),
        'no_consumer_fact_steps': sum(
            1 for step in steps
            if isinstance(step, dict) and not step.get('facts')),
        'facts': sum(
            len(step.get('facts', [])) for step in steps
            if isinstance(step, dict)),
        'bound_facts': sum(
            1 for step in steps if isinstance(step, dict)
            for fact in step.get('facts', [])
            if isinstance(fact, dict) and fact.get('disposition') == 'BOUND'),
        'not_bound_facts': sum(
            1 for step in steps if isinstance(step, dict)
            for fact in step.get('facts', [])
            if isinstance(fact, dict)
            and fact.get('disposition') == 'NOT_BOUND'),
        'bound_read_rows': sum(
            len(fact.get('reads', [])) for step in steps
            if isinstance(step, dict)
            for fact in step.get('facts', [])
            if isinstance(fact, dict) and isinstance(fact.get('reads'), list)),
        'separate_facts_required': len(required_separate),
        'journey_read_names': len(universe_items),
        'journey_read_names_bound': sum(
            1 for item in universe_items
            if isinstance(item, dict) and item.get('status') == 'BOUND'),
        'journey_read_names_not_bound': sum(
            1 for item in universe_items
            if isinstance(item, dict) and item.get('status') == 'NOT_BOUND'),
        'read_pair_cross_references': len(xrefs),
    }
    if _check_keys(counts, COUNTS_KEYS, 'counts', problems):
        for key in sorted(COUNTS_KEYS):
            value = counts.get(key)
            if type(value) is not int:
                problems.append('counts.%s must be an int: %r' % (key, value))
            elif value != actual_counts[key]:
                problems.append('counts mismatch for %s: declared %d, actual %d'
                                % (key, value, actual_counts[key]))

    # --- disposition definitions, rule and non-claims --------------------
    definitions = record.get('disposition_definitions')
    if _check_keys(definitions, frozenset({'BOUND', 'NOT_BOUND'}),
                   'disposition_definitions', problems):
        for key in ('BOUND', 'NOT_BOUND'):
            if not _is_nonempty_str(definitions.get(key)):
                problems.append('disposition_definitions.%s must be non-empty'
                                % key)
    if not _is_nonempty_str(record.get('binding_selection_rule')):
        problems.append('binding_selection_rule must be a non-empty string')

    rule = record.get('missing_read_rule')
    if _check_keys(rule, frozenset({'rule', 'applies_to', 'forbidden_keys'}),
                   'missing_read_rule', problems):
        if not _is_nonempty_str(rule.get('rule')):
            problems.append('missing_read_rule.rule must be non-empty')
        if rule.get('applies_to') != EXPECTED_APPLIES_TO:
            problems.append('missing_read_rule.applies_to is %r, expected %r'
                            % (rule.get('applies_to'), EXPECTED_APPLIES_TO))
        if rule.get('forbidden_keys') != EXPECTED_FORBIDDEN:
            problems.append('missing_read_rule.forbidden_keys must equal the '
                            'forbidden-key set')
        for name in ('list_shows', 'list_bookings'):
            if name not in rule.get('rule', ''):
                problems.append('missing_read_rule.rule omits ' + name)

    non_claims = record.get('non_claims')
    if not isinstance(non_claims, list) or not non_claims:
        problems.append('non_claims must be a non-empty list')
    else:
        for position, text in enumerate(non_claims):
            if not _is_nonempty_str(text):
                problems.append('non_claims[%d] must be non-empty' % position)
        joined = ' '.join(text for text in non_claims if isinstance(text, str))
        for phrase in ('HOLD_SEMANTIC', 'UNVERIFIED', 'NOT_BOUND',
                       'binds no read'):
            if phrase not in joined:
                problems.append('non_claims omit %r' % phrase)

    return problems


def load_live(root=ROOT):
    """Load the matrix and its five pinned inputs as bytes and parsed JSON."""
    paths = dict(SOURCE_PATHS)
    paths['matrix'] = MATRIX_PATH
    raw = {}
    parsed = {}
    for key, relative in paths.items():
        data = (root / relative).read_bytes()
        raw[key] = data
        parsed[key] = json.loads(data.decode('utf-8'))
    return (
        parsed['matrix'],
        parsed['journey_conformance'],
        parsed['journey_receipts'],
        parsed['read_binding_by_transport'],
        parsed['read_name_coverage'],
        parsed['companion_evidence_index'],
        raw,
    )


def self_test():
    """Mutate deep-copied live inputs and require each control to be caught."""
    (record, conformance, receipts, transport_index, register, companion,
     source_bytes) = load_live()
    baseline = validate(record, conformance, receipts, transport_index,
                        register, companion, source_bytes)
    if baseline:
        print('self-test: unmodified live inputs already fail:', file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def clone():
        return (
            copy.deepcopy(record),
            copy.deepcopy(conformance),
            copy.deepcopy(receipts),
            copy.deepcopy(transport_index),
            copy.deepcopy(register),
            copy.deepcopy(companion),
            dict(source_bytes),
        )

    cases = []

    # 1. Missing step
    r, c, rc, ti, reg, cei, sb = clone()
    del r['steps'][5]
    cases.append(('missing step', (r, c, rc, ti, reg, cei, sb),
                  'missing step: order-A'))

    # 2. Duplicate step
    r, c, rc, ti, reg, cei, sb = clone()
    duplicate = copy.deepcopy(r['steps'][5])
    duplicate['index'] = len(r['steps']) + 1
    r['steps'].append(duplicate)
    cases.append(('duplicate step', (r, c, rc, ti, reg, cei, sb),
                  'duplicate step: order-A'))

    # 3. Reordered steps
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][5], r['steps'][6] = r['steps'][6], r['steps'][5]
    r['steps'][5]['index'] = 6
    r['steps'][6]['index'] = 7
    cases.append(('reordered steps', (r, c, rc, ti, reg, cei, sb),
                  'reordered step: order-A'))

    # 4. Unknown step
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][5]['step_id'] = 'unknown-step'
    cases.append(('unknown step', (r, c, rc, ti, reg, cei, sb),
                  'unknown step: unknown-step'))

    # 5. Missing fact value
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][5]['facts'][0]['value'] = 'CONFIRMED-but-wrong'
    cases.append(('fact value mismatch', (r, c, rc, ti, reg, cei, sb),
                  'fact value mismatch'))

    # 6. Duplicate fact id
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][6]['facts'][0]['fact_id'] = \
        r['steps'][5]['facts'][0]['fact_id']
    cases.append(('duplicate fact id', (r, c, rc, ti, reg, cei, sb),
                  'duplicate fact_id'))

    # 7. Unresolved read citation
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][1]['facts'][0]['reads'][0]['manifest_sha256'] = '0' * 64
    cases.append(('unresolved read citation', (r, c, rc, ti, reg, cei, sb),
                  'transport binding missing'))

    # 8. Ambiguous read citation
    r, c, rc, ti, reg, cei, sb = clone()
    target = r['steps'][1]['facts'][0]['reads'][0]
    ti['bindings'].append(copy.deepcopy(next(
        row for row in ti['bindings']
        if _binding_key(row) == _binding_key(target))))
    cases.append(('ambiguous read citation', (r, c, rc, ti, reg, cei, sb),
                  'transport binding ambiguous'))

    # 9. Wrong grant on a read
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][1]['facts'][0]['reads'][0]['grants'] = 'broadened-grant'
    cases.append(('wrong grant on read', (r, c, rc, ti, reg, cei, sb),
                  'grants mismatch'))

    # 10. NOT_BOUND fact carrying a binding
    r, c, rc, ti, reg, cei, sb = clone()
    not_bound = next(
        fact for step in r['steps'] for fact in step['facts']
        if fact['disposition'] == 'NOT_BOUND')
    not_bound['binding'] = {'query': 'list_shows'}
    cases.append(('NOT_BOUND fact with binding', (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND fact has forbidden key binding'))

    # 11. NOT_BOUND fact carrying a route
    r, c, rc, ti, reg, cei, sb = clone()
    not_bound = next(
        fact for step in r['steps'] for fact in step['facts']
        if fact['disposition'] == 'NOT_BOUND')
    not_bound['route'] = '/x-kix-contract-only/read/list_shows'
    cases.append(('NOT_BOUND fact with route', (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND fact has forbidden key route'))

    # 12. NOT_BOUND fact carrying a command
    r, c, rc, ti, reg, cei, sb = clone()
    not_bound = next(
        fact for step in r['steps'] for fact in step['facts']
        if fact['disposition'] == 'NOT_BOUND')
    not_bound['command'] = 'reservation_register_show'
    cases.append(('NOT_BOUND fact with command', (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND fact has forbidden key command'))

    # 13. NOT_BOUND fact carrying a fallback
    r, c, rc, ti, reg, cei, sb = clone()
    not_bound = next(
        fact for step in r['steps'] for fact in step['facts']
        if fact['disposition'] == 'NOT_BOUND')
    not_bound['fallback'] = 'get_show'
    cases.append(('NOT_BOUND fact with fallback', (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND fact has forbidden key fallback'))

    # 14. Promotion of a NOT_BOUND read into a fact
    r, c, rc, ti, reg, cei, sb = clone()
    promoted = next(
        fact for step in r['steps'] for fact in step['facts']
        if fact['disposition'] == 'NOT_BOUND')
    read = copy.deepcopy(r['steps'][1]['facts'][0]['reads'][0])
    read['read_name'] = 'list_shows'
    read['query'] = 'list_shows'
    for key in ('read_name', 'owner', 'blocker', 'blocker_ref'):
        promoted.pop(key, None)
    promoted['disposition'] = 'BOUND'
    promoted['reads'] = [read]
    cases.append(('promoted NOT_BOUND fact', (r, c, rc, ti, reg, cei, sb),
                  'BOUND read uses NOT_BOUND read name: list_shows'))

    # 15. Promotion of a NOT_BOUND read into the transport index
    r, c, rc, ti, reg, cei, sb = clone()
    ti['bindings'].append({
        'manifest_sha256': 'a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe',
        'method': 'POST',
        'path': '/x-kix-contract-only/read/list_shows',
        'query': 'list_shows',
        'request_subject': None,
        'request_schema_ref': 'synthetic',
        'response_envelope': [],
        'response_ref': 'synthetic',
        'grants': 'local fixture resale reads only',
    })
    cases.append(('NOT_BOUND read promoted into transport',
                  (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND read appears as transport binding: list_shows'))

    # 16. Merged fact kind as a list
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][1]['facts'][0]['fact_kind'] = [
        'payment_observation', 'issuance_receipt', 'admission_authorization']
    cases.append(('merged fact kind as list', (r, c, rc, ti, reg, cei, sb),
                  'fact_kind must be a single string'))

    # 17. Merged fact kind as one combined label
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][1]['facts'][0]['fact_kind'] = \
        'payment_observation+issuance_receipt+admission_authorization'
    cases.append(('merged fact kind as label', (r, c, rc, ti, reg, cei, sb),
                  'unknown fact_kind'))

    # 18. Missing required separate fact row
    r, c, rc, ti, reg, cei, sb = clone()
    issue_b = next(step for step in r['steps'] if step['step_id'] == 'issue-B')
    issue_b['facts'] = [
        fact for fact in issue_b['facts']
        if fact['checkpoint_path'] != 'evidence.right_id'
    ]
    cases.append(('missing separate fact', (r, c, rc, ti, reg, cei, sb),
                  'separate fact missing: issuance-right'))

    # 19. Read-pair cross-reference grant mismatch
    r, c, rc, ti, reg, cei, sb = clone()
    r['read_pair_cross_references'][0]['grants'] = 'broadened-grant'
    cases.append(('read-pair grant mismatch', (r, c, rc, ti, reg, cei, sb),
                  'read-pair cross-reference grants mismatch'))

    # 20. Read-pair cross-reference binding mismatch
    r, c, rc, ti, reg, cei, sb = clone()
    r['read_pair_cross_references'][0]['binding_ref'] = \
        TRANSPORT_INDEX_PATH + '#/bindings/0'
    cases.append(('read-pair binding mismatch', (r, c, rc, ti, reg, cei, sb),
                  'does not resolve to the same binding as the fact read'))

    # 21. Source SHA-256 drift
    r, c, rc, ti, reg, cei, sb = clone()
    r['sources']['journey_conformance']['sha256'] = '0' * 64
    cases.append(('source sha256 drift', (r, c, rc, ti, reg, cei, sb),
                  'source sha256 mismatch for journey_conformance'))

    # 22. Source Git blob drift
    r, c, rc, ti, reg, cei, sb = clone()
    r['sources']['journey_receipts']['gitBlob'] = '0' * 40
    cases.append(('source gitBlob drift', (r, c, rc, ti, reg, cei, sb),
                  'source gitBlob mismatch for journey_receipts'))

    # 23. Counts drift
    r, c, rc, ti, reg, cei, sb = clone()
    r['counts']['facts'] = 41
    cases.append(('counts drift', (r, c, rc, ti, reg, cei, sb),
                  'counts mismatch for facts'))

    # 24. Universe missing name
    r, c, rc, ti, reg, cei, sb = clone()
    r['read_name_universe']['items'] = [
        item for item in r['read_name_universe']['items']
        if item['name'] != 'get_show'
    ]
    cases.append(('universe missing name', (r, c, rc, ti, reg, cei, sb),
                  'read_name_universe missing name: get_show'))

    # 25. Universe order drift
    r, c, rc, ti, reg, cei, sb = clone()
    items = r['read_name_universe']['items']
    items[1], items[2] = items[2], items[1]
    cases.append(('universe order drift', (r, c, rc, ti, reg, cei, sb),
                  'read_name_universe order does not match the fixture'))

    # 26. Missing no-consumer-fact reason
    r, c, rc, ti, reg, cei, sb = clone()
    r['steps'][0]['no_consumer_fact_reason'] = None
    cases.append(('missing no-fact reason', (r, c, rc, ti, reg, cei, sb),
                  'missing no_consumer_fact_reason: reservation-clock'))

    # 27. Rejection-code drift
    r, c, rc, ti, reg, cei, sb = clone()
    rejection = next(step for step in r['steps']
                     if step['expect'] == 'rejection')
    rejection['rejection_code'] = 'WRONG_CODE'
    cases.append(('rejection-code drift', (r, c, rc, ti, reg, cei, sb),
                  'rejection_code is'))

    # 28. Receipts fixture step id drift
    r, c, rc, ti, reg, cei, sb = clone()
    rc['steps'][5]['id'] = 'order-A-renamed'
    cases.append(('receipts step id drift', (r, c, rc, ti, reg, cei, sb),
                  'receipts step id mismatch'))

    # 29. NOT_BOUND fact gains a read row (forbidden reads key)
    r, c, rc, ti, reg, cei, sb = clone()
    not_bound = next(
        fact for step in r['steps'] for fact in step['facts']
        if fact['disposition'] == 'NOT_BOUND')
    not_bound['reads'] = []
    cases.append(('NOT_BOUND fact with reads', (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND fact has forbidden key reads'))

    # 30. Normative flag flipped
    r, c, rc, ti, reg, cei, sb = clone()
    r['normative'] = True
    cases.append(('normative flipped', (r, c, rc, ti, reg, cei, sb),
                  'normative must be false'))

    # 31. Qualification drift
    r, c, rc, ti, reg, cei, sb = clone()
    r['qualification']['semanticConsumption'] = 'QUALIFIED'
    cases.append(('qualification drift', (r, c, rc, ti, reg, cei, sb),
                  'qualification.semanticConsumption'))

    # 32. Missing-read rule weakened
    r, c, rc, ti, reg, cei, sb = clone()
    r['missing_read_rule']['forbidden_keys'] = ['binding']
    cases.append(('missing-read rule weakened', (r, c, rc, ti, reg, cei, sb),
                  'forbidden_keys must equal the forbidden-key set'))

    # 33. NOT_BOUND universe item promoted to BOUND
    r, c, rc, ti, reg, cei, sb = clone()
    promoted_item = next(
        item for item in r['read_name_universe']['items']
        if item['status'] == 'NOT_BOUND')
    promoted_item['status'] = 'BOUND'
    promoted_item['binding'] = copy.deepcopy(
        r['read_name_universe']['items'][1]['binding'])
    cases.append(('universe NOT_BOUND promoted', (r, c, rc, ti, reg, cei, sb),
                  'NOT_BOUND universe item has forbidden key binding: '
                  'list_shows'))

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

    post = validate(record, conformance, receipts, transport_index, register,
                    companion, source_bytes)
    if post:
        print('self-test: live inputs failed post-check: ' + repr(post),
              file=sys.stderr)
        return 1

    print('self-test: pass (%d negative controls)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_commerce_journey_read_coverage.py [--self-test]',
              file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        (record, conformance, receipts, transport_index, register, companion,
         source_bytes) = load_live()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('commerce journey read coverage input error: ' + str(error),
              file=sys.stderr)
        return 1
    problems = validate(record, conformance, receipts, transport_index,
                        register, companion, source_bytes)
    if problems:
        print('commerce journey read coverage check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    counts = record['counts']
    print(
        'commerce journey read coverage ok: steps=%d facts=%d '
        '(bound=%d,not_bound=%d) read_names=%d(bound=%d,not_bound=%d) '
        'cross_refs=%d'
        % (
            counts['steps'], counts['facts'], counts['bound_facts'],
            counts['not_bound_facts'], counts['journey_read_names'],
            counts['journey_read_names_bound'],
            counts['journey_read_names_not_bound'],
            counts['read_pair_cross_references'],
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
