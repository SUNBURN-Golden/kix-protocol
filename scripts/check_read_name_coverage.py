#!/usr/bin/env python3
"""Check the non-normative Commerce read-name coverage register (stdlib only).

Checks ``docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json`` against:
- ``docs/contracts/READ_MODEL_QUERIES.md`` (13 owner-decided read names);
- ``docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`` (published profiles,
  transport binding rows, and pending product reads);
- ``docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`` (seven product screen needs).

Requirements enforced:
1. All 13 owner-decided read names appear exactly once in ``owner_decided_reads``
   with no extra or duplicate names, and each name appears in
   ``READ_MODEL_QUERIES.md``.
2. All seven product screen needs appear exactly once in ``product_reads`` with
   status ``NOT_BOUND``, non-empty ``owner`` and ``blocker``, no fallback or
   command-substitution keys, and each appears in the handoff document and the
   transport index's ``pending_product_reads``.
3. Counts are exactly 11 ``BOUND``, 2 ``NOT_BOUND`` of the 13 owner-decided
   names, and 7 ``NOT_BOUND`` product reads, matching ``summary``.
4. Every ``BOUND`` entry matches its expected profile revision, manifest SHA-256,
   method, path, and grant, and resolves to exactly one transport-index profile
   and exactly one ``bindings[]`` row matching
   ``(manifest_sha256, method, path, query)`` with matching ``grants``.
5. Every ``NOT_BOUND`` entry has non-empty ``owner`` and ``blocker``, has no
   ``binding``, and carries no fallback or command-substitution keys.
6. No ``NOT_BOUND`` name appears as a ``query`` in any transport-index binding.
7. ``get_operation_recovery`` appears exactly once in
   ``outside_owner_decided_reads``, not in the 13 or seven, and its published
   resale binding exists in the transport index.

Standard library only. Wired into the ``Stdlib offline document checks`` step
of ``.github/workflows/protocol.yml``. ``--self-test`` mutates deep-copied live
inputs in memory and requires each negative control to report its specific rule.
"""
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REGISTER_PATH = 'docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json'
CONTRACT_PATH = 'docs/contracts/READ_MODEL_QUERIES.md'
TRANSPORT_INDEX_PATH = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
TRANSPORT_HANDOFF_PATH = 'docs/status/COMMERCE_RESALE_READ_TRANSPORT.md'

SCHEMA_VERSION = 'kix-commerce-read-name-coverage/1'

LOCAL_PROFILE = 'read-model-reference-1'
LOCAL_MANIFEST_SHA256 = (
    '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8'
)
LOCAL_PATH = '/x-kix-contract-only/local-call'
LOCAL_GRANT = 'none'

RESALE_PROFILE = 'commerce-resale-read-transport-1'
RESALE_MANIFEST_SHA256 = (
    'a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe'
)
RESALE_LIST_PATH = '/x-kix-contract-only/read/list_open_listings'
RESALE_RECOVERY_PATH = '/x-kix-contract-only/read/get_operation_recovery'
RESALE_GRANT = 'local fixture resale reads only'

LOCAL_BOUND_NAMES = (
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
RESALE_BOUND_NAMES = ('list_open_listings',)
NOT_BOUND_OWNER_NAMES = ('list_shows', 'list_bookings')
CANONICAL_OWNER_NAMES = (
    LOCAL_BOUND_NAMES + RESALE_BOUND_NAMES + NOT_BOUND_OWNER_NAMES
)
CANONICAL_OWNER_SET = frozenset(CANONICAL_OWNER_NAMES)

EXPECTED_BOUND = {
    name: {
        'profile_revision': LOCAL_PROFILE,
        'manifest_sha256': LOCAL_MANIFEST_SHA256,
        'method': 'POST',
        'path': LOCAL_PATH,
        'query': name,
        'grants': LOCAL_GRANT,
    }
    for name in LOCAL_BOUND_NAMES
}
EXPECTED_BOUND['list_open_listings'] = {
    'profile_revision': RESALE_PROFILE,
    'manifest_sha256': RESALE_MANIFEST_SHA256,
    'method': 'POST',
    'path': RESALE_LIST_PATH,
    'query': 'list_open_listings',
    'grants': RESALE_GRANT,
}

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

OUTSIDE_READ_NAME = 'get_operation_recovery'

TOP_KEYS = frozenset({
    'record_schema_version',
    'normative',
    'observed_origin_main',
    'sources',
    'summary',
    'owner_decided_reads',
    'product_reads',
    'outside_owner_decided_reads',
})
EXPECTED_SOURCES = {
    'read_model_contract': CONTRACT_PATH,
    'transport_index': TRANSPORT_INDEX_PATH,
    'transport_handoff': TRANSPORT_HANDOFF_PATH,
}
SUMMARY_KEYS = frozenset({
    'owner_decided_total',
    'bound',
    'not_bound',
    'product_reads_total',
    'product_reads_not_bound',
})
EXPECTED_SUMMARY = {
    'owner_decided_total': 13,
    'bound': 11,
    'not_bound': 2,
    'product_reads_total': 7,
    'product_reads_not_bound': 7,
}
BOUND_ENTRY_KEYS = frozenset({'name', 'status', 'binding'})
BINDING_KEYS = frozenset({
    'profile_revision',
    'manifest_sha256',
    'method',
    'path',
    'query',
    'grants',
})
NOT_BOUND_OWNER_KEYS = frozenset({'name', 'status', 'owner', 'blocker'})
PRODUCT_ENTRY_KEYS = frozenset({'screen_need', 'status', 'owner', 'blocker'})
OUTSIDE_ENTRY_KEYS = frozenset({'name', 'profile_revision', 'reason'})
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

SHA1_RE = re.compile(r'^[0-9a-f]{40}$')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
PENDING_ROW_RE = re.compile(
    r'^\| ([^|]+?) \| product decision pending \|',
    re.MULTILINE,
)


def _is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _binding_key(row):
    return (
        row.get('manifest_sha256'),
        row.get('method'),
        row.get('path'),
        row.get('query'),
    )


def validate(register, transport_index, contract_text, handoff_text,
             source_bytes=None):
    """Return a deterministic list of problem strings; empty means pass."""
    problems = []

    if not isinstance(register, dict):
        return ['register root must be a JSON object']
    if not isinstance(transport_index, dict):
        return ['transport index root must be a JSON object']
    if not isinstance(contract_text, str):
        return ['read-model contract text must be a string']
    if not isinstance(handoff_text, str):
        return ['transport handoff text must be a string']

    missing_top = sorted(TOP_KEYS - set(register.keys()))
    extra_top = sorted(set(register.keys()) - TOP_KEYS)
    if missing_top:
        problems.append('missing top-level keys: ' + ', '.join(missing_top))
    if extra_top:
        problems.append('unexpected top-level keys: ' + ', '.join(extra_top))

    if register.get('record_schema_version') != SCHEMA_VERSION:
        problems.append(
            'wrong record_schema_version: %r'
            % (register.get('record_schema_version'),))
    if type(register.get('normative')) is not bool or register.get('normative') is not False:
        problems.append(
            'normative must be false, got %r' % (register.get('normative'),))
    observed = register.get('observed_origin_main')
    if not isinstance(observed, str) or not SHA1_RE.match(observed):
        problems.append(
            'invalid observed_origin_main SHA: %r' % (observed,))

    # Validate sources block and optional SHA-256 pins.
    sources = register.get('sources')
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
            extra_skeys = sorted(set(entry) - {'path', 'sha256'})
            if extra_skeys:
                problems.append(
                    'source entry %s has unexpected keys: %s'
                    % (key, ', '.join(extra_skeys)))
            if entry.get('path') != expected_path:
                problems.append(
                    'source path mismatch for %s: got %r, expected %r'
                    % (key, entry.get('path'), expected_path))
            if 'sha256' in entry:
                digest = entry['sha256']
                if not isinstance(digest, str) or not SHA256_RE.match(digest):
                    problems.append(
                        'invalid source sha256 for %s: %r' % (key, digest))
                elif source_bytes is not None and key in source_bytes:
                    actual = hashlib.sha256(source_bytes[key]).hexdigest()
                    if digest != actual:
                        problems.append(
                            'source sha256 mismatch for %s: declared %s, actual %s'
                            % (key, digest, actual))

    # Cross-check contract document has all 13 canonical names.
    for name in CANONICAL_OWNER_NAMES:
        if '`%s`' % name not in contract_text:
            problems.append('contract missing read name: ' + name)

    # Cross-check handoff document has all 7 product decision pending rows.
    handoff_pending = PENDING_ROW_RE.findall(handoff_text)
    handoff_counts = {}
    for need in handoff_pending:
        handoff_counts[need] = handoff_counts.get(need, 0) + 1
    for need in CANONICAL_PRODUCT_READS:
        count = handoff_counts.get(need, 0)
        if count == 0:
            problems.append('handoff missing pending product read: ' + need)
        elif count > 1:
            problems.append(
                'handoff duplicate pending product read: %s (%d)'
                % (need, count))
    for need in sorted(set(handoff_counts) - CANONICAL_PRODUCT_SET):
        problems.append('handoff unexpected pending product read: ' + need)

    # Index transport profiles and bindings.
    profiles_raw = transport_index.get('profiles')
    bindings_raw = transport_index.get('bindings')
    pending_raw = transport_index.get('pending_product_reads')
    profiles_by_rev = {}
    if not isinstance(profiles_raw, list):
        problems.append('transport index profiles must be a list')
        profiles_raw = []
    for idx, prof in enumerate(profiles_raw):
        if not isinstance(prof, dict):
            problems.append('transport index profile[%d] must be an object' % idx)
            continue
        rev = prof.get('profile_revision')
        if _is_nonempty_str(rev):
            profiles_by_rev.setdefault(rev, []).append(prof)
        else:
            problems.append(
                'transport index profile[%d] missing profile_revision' % idx)

    if not isinstance(bindings_raw, list):
        problems.append('transport index bindings must be a list')
        bindings_raw = []
    valid_bindings = []
    for idx, row in enumerate(bindings_raw):
        if not isinstance(row, dict):
            problems.append('transport index binding[%d] must be an object' % idx)
            continue
        valid_bindings.append(row)

    # Cross-check transport index pending_product_reads.
    if not isinstance(pending_raw, list):
        problems.append('transport index pending_product_reads must be a list')
    else:
        ti_pending_counts = {}
        for idx, item in enumerate(pending_raw):
            if not isinstance(item, dict):
                problems.append(
                    'transport index pending_product_reads[%d] must be an object'
                    % idx)
                continue
            need = item.get('screen_need')
            if not _is_nonempty_str(need):
                problems.append(
                    'transport index pending_product_reads[%d] missing screen_need'
                    % idx)
                continue
            ti_pending_counts[need] = ti_pending_counts.get(need, 0) + 1
            if item.get('status') != 'NOT_BOUND':
                problems.append(
                    'transport index pending product read must be NOT_BOUND: %s: %r'
                    % (need, item.get('status')))
        for need in CANONICAL_PRODUCT_READS:
            count = ti_pending_counts.get(need, 0)
            if count == 0:
                problems.append(
                    'transport index missing pending product read: ' + need)
            elif count > 1:
                problems.append(
                    'transport index duplicate pending product read: %s (%d)'
                    % (need, count))
        for need in sorted(set(ti_pending_counts) - CANONICAL_PRODUCT_SET):
            problems.append(
                'transport index unexpected pending product read: ' + need)

    # Validate owner_decided_reads.
    owner_reads = register.get('owner_decided_reads')
    bound_count = 0
    not_bound_count = 0
    seen_owner = {}
    not_bound_names = set(NOT_BOUND_OWNER_NAMES)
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
        if name == OUTSIDE_READ_NAME:
            problems.append('outside read listed in owner_decided_reads: ' + name)
        elif name not in CANONICAL_OWNER_SET:
            problems.append('extra owner-decided read: ' + name)

        status = entry.get('status')
        if status == 'BOUND':
            bound_count += 1
            if name in NOT_BOUND_OWNER_NAMES:
                problems.append('not-bound read must not be BOUND: ' + name)
            if 'binding' not in entry or entry.get('binding') is None:
                problems.append('bound read missing binding: ' + name)
                continue
            extra_ekeys = sorted(set(entry) - BOUND_ENTRY_KEYS)
            if extra_ekeys:
                problems.append(
                    'bound read unexpected keys (%s): %s'
                    % (name, ', '.join(extra_ekeys)))
            binding = entry.get('binding')
            if not isinstance(binding, dict):
                problems.append('bound read binding must be an object: ' + name)
                continue
            missing_bkeys = sorted(BINDING_KEYS - set(binding))
            extra_bkeys = sorted(set(binding) - BINDING_KEYS)
            if missing_bkeys:
                problems.append(
                    'bound read binding missing keys (%s): %s'
                    % (name, ', '.join(missing_bkeys)))
            if extra_bkeys:
                problems.append(
                    'bound read binding unexpected keys (%s): %s'
                    % (name, ', '.join(extra_bkeys)))
            if missing_bkeys:
                continue

            if binding['query'] != name:
                problems.append(
                    'bound read query mismatch for %s: got %r'
                    % (name, binding['query']))

            expected = EXPECTED_BOUND.get(name)
            if expected is not None:
                for field in ('profile_revision', 'manifest_sha256',
                              'method', 'path', 'grants'):
                    if binding[field] != expected[field]:
                        problems.append(
                            'wrong %s for %s: got %r, expected %r'
                            % (field, name, binding[field], expected[field]))

            prof_matches = profiles_by_rev.get(binding['profile_revision'], [])
            if len(prof_matches) != 1:
                problems.append(
                    'transport profile resolution failed for %s: '
                    'profile_revision=%r matches=%d'
                    % (name, binding['profile_revision'], len(prof_matches)))
                profile = None
            else:
                profile = prof_matches[0]
                if profile.get('manifest_sha256') != binding['manifest_sha256']:
                    problems.append(
                        'profile manifest_sha256 mismatch for %s: '
                        'register=%r profile=%r'
                        % (name, binding['manifest_sha256'],
                           profile.get('manifest_sha256')))
                if profile.get('grants') != binding['grants']:
                    problems.append(
                        'profile grants mismatch for %s: '
                        'register=%r profile=%r'
                        % (name, binding['grants'], profile.get('grants')))

            key = _binding_key(binding)
            row_matches = [row for row in valid_bindings if _binding_key(row) == key]
            if len(row_matches) == 0:
                problems.append(
                    'transport binding missing for %s: %r' % (name, key))
            elif len(row_matches) > 1:
                problems.append(
                    'transport binding ambiguous for %s: matches=%d'
                    % (name, len(row_matches)))
            else:
                row = row_matches[0]
                if row.get('grants') != binding['grants']:
                    problems.append(
                        'transport binding grants mismatch for %s: '
                        'register=%r transport=%r'
                        % (name, binding['grants'], row.get('grants')))
                if profile is not None and row.get('grants') != profile.get('grants'):
                    problems.append(
                        'transport binding grants mismatch vs profile for %s: '
                        'profile=%r transport=%r'
                        % (name, profile.get('grants'), row.get('grants')))

        elif status == 'NOT_BOUND':
            not_bound_count += 1
            not_bound_names.add(name)
            if name in EXPECTED_BOUND:
                problems.append('bound read marked NOT_BOUND: ' + name)
            for fkey in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(entry)):
                if fkey == 'binding':
                    problems.append('not-bound read must not have binding: ' + name)
                else:
                    problems.append(
                        'not-bound read has forbidden fallback/substitution '
                        'key %s: %s' % (fkey, name))
            extra_ekeys = sorted(
                set(entry) - NOT_BOUND_OWNER_KEYS - FORBIDDEN_NOT_BOUND_KEYS)
            if extra_ekeys:
                problems.append(
                    'not-bound read unexpected keys (%s): %s'
                    % (name, ', '.join(extra_ekeys)))
            owner = entry.get('owner')
            if not _is_nonempty_str(owner):
                problems.append('not-bound read missing owner: ' + name)
            elif name in NOT_BOUND_OWNER_NAMES and owner != 'Astra':
                problems.append(
                    'wrong owner for %s: got %r, expected Astra' % (name, owner))
            blocker = entry.get('blocker')
            if not _is_nonempty_str(blocker):
                problems.append('not-bound read missing blocker: ' + name)
        else:
            problems.append('invalid status for %s: %r' % (name, status))

    for name in CANONICAL_OWNER_NAMES:
        count = seen_owner.get(name, 0)
        if count == 0:
            problems.append('missing owner-decided read: ' + name)
        elif count > 1:
            problems.append('duplicate owner-decided read: %s (%d)' % (name, count))

    # Validate product_reads.
    product_reads = register.get('product_reads')
    product_not_bound_count = 0
    seen_product = {}
    if not isinstance(product_reads, list):
        problems.append('product_reads must be a list')
        product_reads = []
    for idx, entry in enumerate(product_reads):
        if not isinstance(entry, dict):
            problems.append('product_reads[%d] must be an object' % idx)
            continue
        need = entry.get('screen_need')
        if not _is_nonempty_str(need):
            problems.append('product_reads[%d] missing screen_need' % idx)
            continue
        seen_product[need] = seen_product.get(need, 0) + 1
        if need == OUTSIDE_READ_NAME:
            problems.append('outside read listed in product_reads: ' + need)
        elif need not in CANONICAL_PRODUCT_SET:
            problems.append('extra product read: ' + need)

        status = entry.get('status')
        if status == 'NOT_BOUND':
            product_not_bound_count += 1
        else:
            problems.append(
                'product read must be NOT_BOUND: %s: %r' % (need, status))

        for fkey in sorted(FORBIDDEN_NOT_BOUND_KEYS & set(entry)):
            if fkey == 'binding':
                problems.append('product read must not have binding: ' + need)
            else:
                problems.append(
                    'product read has forbidden fallback/substitution '
                    'key %s: %s' % (fkey, need))
        extra_pkeys = sorted(
            set(entry) - PRODUCT_ENTRY_KEYS - FORBIDDEN_NOT_BOUND_KEYS)
        if extra_pkeys:
            problems.append(
                'product read unexpected keys (%s): %s'
                % (need, ', '.join(extra_pkeys)))

        owner = entry.get('owner')
        if not _is_nonempty_str(owner):
            problems.append('product read missing owner: ' + need)
        elif owner != 'Product/Protocol':
            problems.append(
                'wrong owner for product read %s: got %r, expected Product/Protocol'
                % (need, owner))
        blocker = entry.get('blocker')
        if not _is_nonempty_str(blocker):
            problems.append('product read missing blocker: ' + need)

    for need in CANONICAL_PRODUCT_READS:
        count = seen_product.get(need, 0)
        if count == 0:
            problems.append('missing product read: ' + need)
        elif count > 1:
            problems.append('duplicate product read: %s (%d)' % (need, count))

    # Ensure no NOT_BOUND name appears as a query in any transport-index binding.
    forbidden_queries = not_bound_names | CANONICAL_PRODUCT_SET
    allowed_transport_queries = set(EXPECTED_BOUND) | {OUTSIDE_READ_NAME}
    for row in valid_bindings:
        query = row.get('query')
        if query in forbidden_queries:
            problems.append('not-bound read appears in transport bindings: ' + str(query))
        elif query not in allowed_transport_queries:
            problems.append(
                'unaccounted query in transport bindings: ' + repr(query))

    # Validate summary matches both recomputed and expected counts.
    summary = register.get('summary')
    actual_summary = {
        'owner_decided_total': len(owner_reads),
        'bound': bound_count,
        'not_bound': not_bound_count,
        'product_reads_total': len(product_reads),
        'product_reads_not_bound': product_not_bound_count,
    }
    if not isinstance(summary, dict):
        problems.append('summary must be an object')
    else:
        missing_sum = sorted(SUMMARY_KEYS - set(summary))
        extra_sum = sorted(set(summary) - SUMMARY_KEYS)
        if missing_sum:
            problems.append('summary missing keys: ' + ', '.join(missing_sum))
        if extra_sum:
            problems.append('summary unexpected keys: ' + ', '.join(extra_sum))
        for key in sorted(SUMMARY_KEYS):
            if key not in summary:
                continue
            val = summary[key]
            if type(val) is not int:
                problems.append('summary %s must be an int: %r' % (key, val))
                continue
            if val != actual_summary[key]:
                problems.append(
                    'summary mismatch for %s: declared %d, actual %d'
                    % (key, val, actual_summary[key]))
            if val != EXPECTED_SUMMARY[key]:
                problems.append(
                    'unexpected summary count for %s: got %d, expected %d'
                    % (key, val, EXPECTED_SUMMARY[key]))

    # Validate outside_owner_decided_reads.
    outside_reads = register.get('outside_owner_decided_reads')
    seen_outside = {}
    if not isinstance(outside_reads, list):
        problems.append('outside_owner_decided_reads must be a list')
        outside_reads = []
    for idx, entry in enumerate(outside_reads):
        if not isinstance(entry, dict):
            problems.append(
                'outside_owner_decided_reads[%d] must be an object' % idx)
            continue
        missing_okeys = sorted(OUTSIDE_ENTRY_KEYS - set(entry))
        extra_okeys = sorted(set(entry) - OUTSIDE_ENTRY_KEYS)
        if missing_okeys:
            problems.append(
                'outside read[%d] missing keys: %s'
                % (idx, ', '.join(missing_okeys)))
        if extra_okeys:
            problems.append(
                'outside read[%d] unexpected keys: %s'
                % (idx, ', '.join(extra_okeys)))
        name = entry.get('name')
        if not _is_nonempty_str(name):
            problems.append('outside read[%d] missing name' % idx)
            continue
        seen_outside[name] = seen_outside.get(name, 0) + 1
        if name != OUTSIDE_READ_NAME:
            problems.append('unexpected outside read: ' + name)
        if entry.get('profile_revision') != RESALE_PROFILE:
            problems.append(
                'wrong profile_revision for outside read %s: got %r, expected %r'
                % (name, entry.get('profile_revision'), RESALE_PROFILE))
        if not _is_nonempty_str(entry.get('reason')):
            problems.append('outside read missing reason: ' + name)

    outside_count = seen_outside.get(OUTSIDE_READ_NAME, 0)
    if outside_count == 0:
        problems.append('missing outside read note: ' + OUTSIDE_READ_NAME)
    elif outside_count > 1:
        problems.append(
            'duplicate outside read note: %s (%d)'
            % (OUTSIDE_READ_NAME, outside_count))

    # Verify get_operation_recovery has a unique published resale binding.
    resale_profiles = profiles_by_rev.get(RESALE_PROFILE, [])
    if len(resale_profiles) != 1:
        problems.append(
            'outside read resale profile resolution failed: matches=%d'
            % len(resale_profiles))
    else:
        resale_profile = resale_profiles[0]
        rec_key = (
            resale_profile.get('manifest_sha256'),
            'POST',
            RESALE_RECOVERY_PATH,
            OUTSIDE_READ_NAME,
        )
        rec_matches = [row for row in valid_bindings if _binding_key(row) == rec_key]
        if len(rec_matches) == 0:
            problems.append(
                'outside read transport binding missing: ' + OUTSIDE_READ_NAME)
        elif len(rec_matches) > 1:
            problems.append(
                'outside read transport binding ambiguous: %s (%d)'
                % (OUTSIDE_READ_NAME, len(rec_matches)))
        else:
            rec_row = rec_matches[0]
            if rec_row.get('grants') != RESALE_GRANT:
                problems.append(
                    'outside read binding grants mismatch: got %r, expected %r'
                    % (rec_row.get('grants'), RESALE_GRANT))
            if resale_profile.get('grants') != RESALE_GRANT:
                problems.append(
                    'outside read profile grants mismatch: got %r, expected %r'
                    % (resale_profile.get('grants'), RESALE_GRANT))

    return problems


def load_live(root=ROOT):
    """Load the live register, transport index, contract and handoff files."""
    register_bytes = (root / REGISTER_PATH).read_bytes()
    contract_bytes = (root / CONTRACT_PATH).read_bytes()
    transport_bytes = (root / TRANSPORT_INDEX_PATH).read_bytes()
    handoff_bytes = (root / TRANSPORT_HANDOFF_PATH).read_bytes()

    register = json.loads(register_bytes.decode('utf-8'))
    transport_index = json.loads(transport_bytes.decode('utf-8'))
    contract_text = contract_bytes.decode('utf-8')
    handoff_text = handoff_bytes.decode('utf-8')
    source_bytes = {
        'read_model_contract': contract_bytes,
        'transport_index': transport_bytes,
        'transport_handoff': handoff_bytes,
    }
    return register, transport_index, contract_text, handoff_text, source_bytes


def self_test():
    """Mutate deep-copied live inputs and require each control to be caught."""
    register, transport_index, contract_text, handoff_text, source_bytes = load_live()
    baseline = validate(
        register, transport_index, contract_text, handoff_text, source_bytes)
    if baseline:
        print('self-test: unmodified live inputs already fail:', file=sys.stderr)
        for item in baseline:
            print('- ' + item, file=sys.stderr)
        return 1

    def clone():
        return (
            copy.deepcopy(register),
            copy.deepcopy(transport_index),
            contract_text,
            handoff_text,
            dict(source_bytes),
        )

    cases = []

    # 1. Missing owner-decided name
    r, ti, c, h, sb = clone()
    r['owner_decided_reads'] = [e for e in r['owner_decided_reads'] if e['name'] != 'get_show']
    cases.append(('missing owner-decided name', (r, ti, c, h, sb),
                  'missing owner-decided read: get_show'))

    # 2. Duplicate owner-decided name
    r, ti, c, h, sb = clone()
    r['owner_decided_reads'].append(copy.deepcopy(r['owner_decided_reads'][0]))
    cases.append(('duplicate owner-decided name', (r, ti, c, h, sb),
                  'duplicate owner-decided read: get_show'))

    # 3. Extra owner-decided name
    r, ti, c, h, sb = clone()
    r['owner_decided_reads'].append({
        'name': 'get_extra',
        'status': 'NOT_BOUND',
        'owner': 'Astra',
        'blocker': 'synthetic',
    })
    cases.append(('extra owner-decided name', (r, ti, c, h, sb),
                  'extra owner-decided read: get_extra'))

    # 4. Bound -> NOT_BOUND
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'get_show':
            e.clear()
            e.update({
                'name': 'get_show',
                'status': 'NOT_BOUND',
                'owner': 'Astra',
                'blocker': 'synthetic downgrade',
            })
    cases.append(('bound flipped to NOT_BOUND', (r, ti, c, h, sb),
                  'bound read marked NOT_BOUND: get_show'))

    # 5. NOT_BOUND -> BOUND
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'list_shows':
            e.clear()
            e.update({
                'name': 'list_shows',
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
    cases.append(('NOT_BOUND promoted to BOUND', (r, ti, c, h, sb),
                  'not-bound read must not be BOUND: list_shows'))

    # 6. Missing binding on BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'get_show':
            del e['binding']
    cases.append(('missing binding on BOUND entry', (r, ti, c, h, sb),
                  'bound read missing binding: get_show'))

    # 7. Wrong profile on BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'get_listing':
            e['binding']['profile_revision'] = RESALE_PROFILE
            e['binding']['manifest_sha256'] = RESALE_MANIFEST_SHA256
            e['binding']['path'] = '/x-kix-contract-only/read/get_listing'
            e['binding']['grants'] = RESALE_GRANT
    cases.append(('wrong profile on BOUND entry', (r, ti, c, h, sb),
                  'wrong profile_revision for get_listing'))

    # 8. Wrong grant on BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'get_show':
            e['binding']['grants'] = RESALE_GRANT
    cases.append(('wrong grant on BOUND entry', (r, ti, c, h, sb),
                  'wrong grants for get_show'))

    # 9. Wrong grant in transport index row
    r, ti, c, h, sb = clone()
    for row in ti['bindings']:
        if row['query'] == 'list_open_listings':
            row['grants'] = 'broadened-grant'
    cases.append(('wrong grant in transport index row', (r, ti, c, h, sb),
                  'transport binding grants mismatch for list_open_listings'))

    # 10. Ambiguous duplicate transport binding row
    r, ti, c, h, sb = clone()
    dup_row = copy.deepcopy(
        next(row for row in ti['bindings'] if row['query'] == 'get_show'))
    ti['bindings'].append(dup_row)
    cases.append(('ambiguous duplicate transport binding row', (r, ti, c, h, sb),
                  'transport binding ambiguous for get_show'))

    # 11. Missing owner on NOT_BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'list_shows':
            e['owner'] = '   '
    cases.append(('missing owner on NOT_BOUND entry', (r, ti, c, h, sb),
                  'not-bound read missing owner: list_shows'))

    # 12. Missing blocker on NOT_BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'list_bookings':
            e['blocker'] = ''
    cases.append(('missing blocker on NOT_BOUND entry', (r, ti, c, h, sb),
                  'not-bound read missing blocker: list_bookings'))

    # 13. Injected fallback key on NOT_BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'list_shows':
            e['fallback'] = 'get_show'
    cases.append(('injected fallback on NOT_BOUND entry', (r, ti, c, h, sb),
                  'not-bound read has forbidden fallback/substitution key fallback: list_shows'))

    # 14. Injected command substitution key on NOT_BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'list_bookings':
            e['command'] = 'reservation_register_show'
    cases.append(('injected command substitution on NOT_BOUND entry', (r, ti, c, h, sb),
                  'not-bound read has forbidden fallback/substitution key command: list_bookings'))

    # 15. Injected binding on NOT_BOUND entry
    r, ti, c, h, sb = clone()
    for e in r['owner_decided_reads']:
        if e['name'] == 'list_bookings':
            e['binding'] = {
                'profile_revision': LOCAL_PROFILE,
                'manifest_sha256': LOCAL_MANIFEST_SHA256,
                'method': 'POST',
                'path': LOCAL_PATH,
                'query': 'list_bookings',
                'grants': LOCAL_GRANT,
            }
    cases.append(('injected binding on NOT_BOUND entry', (r, ti, c, h, sb),
                  'not-bound read must not have binding: list_bookings'))

    # 16. Transport binding injected for list_shows
    r, ti, c, h, sb = clone()
    ti['bindings'].append({
        'manifest_sha256': RESALE_MANIFEST_SHA256,
        'method': 'POST',
        'path': '/x-kix-contract-only/read/list_shows',
        'query': 'list_shows',
        'grants': RESALE_GRANT,
    })
    cases.append(('transport binding injected for list_shows', (r, ti, c, h, sb),
                  'not-bound read appears in transport bindings: list_shows'))

    # 17. Missing product read
    r, ti, c, h, sb = clone()
    r['product_reads'] = [
        e for e in r['product_reads'] if e['screen_need'] != 'Product search'
    ]
    cases.append(('missing product read', (r, ti, c, h, sb),
                  'missing product read: Product search'))

    # 18. Duplicated product read
    r, ti, c, h, sb = clone()
    r['product_reads'].append(copy.deepcopy(r['product_reads'][1]))
    cases.append(('duplicated product read', (r, ti, c, h, sb),
                  'duplicate product read: Product detail'))

    # 19. Promoted product read
    r, ti, c, h, sb = clone()
    for e in r['product_reads']:
        if e['screen_need'] == 'Offers':
            e['status'] = 'BOUND'
    cases.append(('promoted product read', (r, ti, c, h, sb),
                  'product read must be NOT_BOUND: Offers'))

    # 20. Injected substitute on product read
    r, ti, c, h, sb = clone()
    for e in r['product_reads']:
        if e['screen_need'] == 'Price series':
            e['substitute'] = 'list_open_listings'
    cases.append(('injected substitute on product read', (r, ti, c, h, sb),
                  'product read has forbidden fallback/substitution key substitute: Price series'))

    # 21. Missing blocker on product read
    r, ti, c, h, sb = clone()
    for e in r['product_reads']:
        if e['screen_need'] == 'Trade history':
            e['blocker'] = ''
    cases.append(('missing blocker on product read', (r, ti, c, h, sb),
                  'product read missing blocker: Trade history'))

    # 22. Summary drift
    r, ti, c, h, sb = clone()
    r['summary']['bound'] = 10
    cases.append(('summary drift', (r, ti, c, h, sb),
                  'summary mismatch for bound: declared 10, actual 11'))

    # 23. get_operation_recovery moved into the 13
    r, ti, c, h, sb = clone()
    r['owner_decided_reads'].append({
        'name': OUTSIDE_READ_NAME,
        'status': 'BOUND',
        'binding': {
            'profile_revision': RESALE_PROFILE,
            'manifest_sha256': RESALE_MANIFEST_SHA256,
            'method': 'POST',
            'path': RESALE_RECOVERY_PATH,
            'query': OUTSIDE_READ_NAME,
            'grants': RESALE_GRANT,
        },
    })
    cases.append(('get_operation_recovery moved into the 13', (r, ti, c, h, sb),
                  'outside read listed in owner_decided_reads: get_operation_recovery'))

    # 24. Missing outside note
    r, ti, c, h, sb = clone()
    r['outside_owner_decided_reads'] = []
    cases.append(('missing outside note', (r, ti, c, h, sb),
                  'missing outside read note: get_operation_recovery'))

    # 25. Missing get_operation_recovery binding in transport index
    r, ti, c, h, sb = clone()
    ti['bindings'] = [
        row for row in ti['bindings'] if row.get('query') != OUTSIDE_READ_NAME
    ]
    cases.append(('missing get_operation_recovery transport binding', (r, ti, c, h, sb),
                  'outside read transport binding missing: get_operation_recovery'))

    # 26. Normative flag flipped true
    r, ti, c, h, sb = clone()
    r['normative'] = True
    cases.append(('normative flipped true', (r, ti, c, h, sb),
                  'normative must be false'))

    # 27. Source SHA-256 drift
    r, ti, c, h, sb = clone()
    r['sources']['transport_index']['sha256'] = '0' * 64
    cases.append(('source sha256 drift', (r, ti, c, h, sb),
                  'source sha256 mismatch for transport_index'))

    # 28. Missing canonical read name in contract document
    r, ti, c, h, sb = clone()
    c = c.replace('`list_shows`', '`list_redacted`')
    cases.append(('contract missing read name', (r, ti, c, h, sb),
                  'contract missing read name: list_shows'))

    # 29. Missing product read row in handoff document
    r, ti, c, h, sb = clone()
    h = h.replace('| Price series | product decision pending |', '')
    cases.append(('handoff missing pending product read', (r, ti, c, h, sb),
                  'handoff missing pending product read: Price series'))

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

    # Revalidate original live inputs to ensure zero mutation.
    post = validate(
        register, transport_index, contract_text, handoff_text, source_bytes)
    if post:
        print('self-test: live inputs failed post-check: ' + repr(post),
              file=sys.stderr)
        return 1

    print('self-test: pass (%d negative controls)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_read_name_coverage.py [--self-test]', file=sys.stderr)
        return 2
    if argv:
        return self_test()
    try:
        register, transport_index, contract_text, handoff_text, source_bytes = load_live()
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print('read name coverage input error: ' + str(error), file=sys.stderr)
        return 1
    problems = validate(
        register, transport_index, contract_text, handoff_text, source_bytes)
    if problems:
        print('read name coverage check failed:', file=sys.stderr)
        for item in problems:
            print('- ' + item, file=sys.stderr)
        return 1
    summary = register['summary']
    print(
        'read name coverage ok: owner_decided=%d bound=%d not_bound=%d '
        'product_reads=%d product_not_bound=%d outside=%d'
        % (
            summary['owner_decided_total'],
            summary['bound'],
            summary['not_bound'],
            summary['product_reads_total'],
            summary['product_reads_not_bound'],
            len(register['outside_owner_decided_reads']),
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
