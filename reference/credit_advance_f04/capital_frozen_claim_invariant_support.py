"""Stdlib-only frozen-claim and shared-exposure invariant walker.

The module walks the published Capital companion references declared by
``docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`` and asserts only
relations the F04 and F01-F03 contracts already state for fields a pack
actually carries:

* C1 ``residual_unreserved == open_face - reserved_open`` and integer
  amounts in ``0 .. 10**12`` (F04 §7.12).
* C2 the sum of accepted reserve notes equals ``reserved_open`` when a unit
  carries a complete, replayable F04 journal and a claim view (F04 §2,
  §7.12).
* C3 ``snapshot_frozen`` is true on a claim-scope view, and an advance view
  in ``DRAWN``/``CLOSED``/``DEFAULTED`` is frozen (F04 §2.12, §7.11,
  §7.12).  A pre-draw advance view legitimately reports ``snapshot_frozen:
  false``; it is recorded as ``skipped_unfrozen_pre_draw``, never as a pass.
* C4 ``open_face`` for one ``claim_id`` is constant across every published
  observation in the pack, so a refund, distribution or acceptance
  checkpoint does not revalue the frozen face (F04 §7.9, §7.12).
* C5 every always-false flag present in a credit or settlement view is
  ``False`` (F04 §1, §7.9; SETTLEMENT_DISTRIBUTION_F01_F03 §1).
* C6 a shared-exposure report counts each distinct ``claim_id`` once, sums
  claim capacity once, carries a caller-supplied explicit ``limit`` with no
  default, and ``within_limit == (group_outstanding_exposure <= limit)``
  (F04 §7.12).

A field a pack does not carry is recorded as an explicit ``skipped_*``
status, never silently as a pass.  A real mismatch becomes a ``Finding``
that names the pack, the published reference and the node pointer.  The
walker never patches a fixture, a contract or a policy value, and it adds
no new semantics, netting rule, product limit or legal responsibility.

This is a non-normative assertion map.  It does not establish durability,
bank exactly-once, chain finality, external ``kix-capital`` acceptance or
production readiness.  Product limits, tolerance, netting, waterfall and
legal responsibility stay ``UNDETERMINED`` with their existing owners.
"""

from __future__ import annotations

import hashlib
import json
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INDEX_PATH = 'docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json'
MAP_PATH = 'docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json'
RECORD_SCHEMA = 'kix-capital-frozen-claim-invariants-map/1'
RECORD_KIND = 'NON_NORMATIVE_ASSERTION_MAP'
RECORD_DATE = '2026-12-08'
TASK = 'plan-plan-capital-frozen-claim-invariants'

CONTRACTS = (
    {
        'path': 'docs/contracts/CREDIT_ADVANCE_F04.md',
        'sha256': 'e262f185a251a97d3387f2d39df9939c2f51bc589e5251515cb009a621fc5d6a',
        'gitBlob': 'ba7ec8c78f35cea4ca4e99962b7e3fd2d3303b91',
        'sections': ['1', '2', '7.9', '7.11', '7.12'],
    },
    {
        'path': 'docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md',
        'sha256': '5c783a3f74985aa3c9bdda89163a1cef02aa41816d3a319b6ef8752aab6f0ff3',
        'gitBlob': '910e4464295c41edf10669272b45047a50483941',
        'sections': ['1'],
    },
    {
        'path': 'docs/contracts/READ_MODEL_QUERIES.md',
        'sha256': '1c59712ab2816f594257acc6d85d081095926551db6f9c4f8ea90c936de9ff07',
        'gitBlob': '06b9ec68f9dc9dd4af4d70c236360be964a84ae1',
        'sections': ['2.12', '2.13'],
    },
)

INVARIANTS = (
    'C1_open_face_decomposition',
    'C2_reserved_note_sum',
    'C3_snapshot_frozen',
    'C4_frozen_face_not_revalued',
    'C5_always_false_flags',
    'C6_shared_exposure_distinct_claims',
)

INVARIANT_DEFINITIONS = (
    {
        'id': 'C1_open_face_decomposition',
        'statement': (
            'residual_unreserved == open_face - reserved_open for every '
            'carried claim or advance capacity triple; each amount is a '
            'non-bool int in 0..10**12.'
        ),
        'field_group': ['open_face', 'reserved_open', 'residual_unreserved'],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.12',
    },
    {
        'id': 'C2_reserved_note_sum',
        'statement': (
            'For a unit carrying a complete replayable F04 journal and a '
            'claim view, the sum of accepted reserve notes (offer.amount '
            'for advances with a draw and no later close) equals '
            'reserved_open.'
        ),
        'field_group': ['journal', 'reserved_open'],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §2, §7.12',
    },
    {
        'id': 'C3_snapshot_frozen',
        'statement': (
            'Every claim-scope view with snapshot_frozen is frozen, and '
            'every advance view in DRAWN/CLOSED/DEFAULTED is frozen.  A '
            'pre-draw advance view is explicitly skipped, not passed.'
        ),
        'field_group': ['snapshot_frozen', 'phase', 'drawn_exposure'],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §2, §7.11, §7.12',
    },
    {
        'id': 'C4_frozen_face_not_revalued',
        'statement': (
            'open_face for one claim_id is constant across every published '
            'observation in the pack, including refund, distribution and '
            'acceptance checkpoints.'
        ),
        'field_group': ['claim_id', 'open_face'],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.9, §7.12',
    },
    {
        'id': 'C5_always_false_flags',
        'statement': (
            'Every always-false flag present in a credit or settlement view '
            'is False.'
        ),
        'field_group': ['always-false flags'],
        'contract_clause': (
            'CREDIT_ADVANCE_F04.md §1, §7.9; '
            'SETTLEMENT_DISTRIBUTION_F01_F03.md §1'
        ),
    },
    {
        'id': 'C6_shared_exposure_distinct_claims',
        'statement': (
            'A shared-exposure report counts each distinct claim_id once '
            'under a caller-supplied explicit limit, and within_limit == '
            '(group_outstanding_exposure <= limit).'
        ),
        'field_group': [
            'claims', 'observable', 'limit', 'within_limit',
            'claim_count', 'advance_count',
        ],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.12',
    },
)

STATUSES = (
    'checked',
    'skipped_missing_field',
    'skipped_no_complete_note_journal',
    'skipped_single_snapshot',
    'skipped_unfrozen_pre_draw',
    'class_b_undefined',
)

# The F04 §1 list plus the settlement §1 flags, the F04 §7.9 execution
# flags and the F04 §7.7 ownership flags.  ``fixture_reclassified`` is not
# included because the settlement contract allows it to be true.
ALWAYS_FALSE_FLAGS = frozenset(
    {
        'funds_executed',
        'license_granted',
        'regulated_product',
        'collateral_perfected',
        'priority_bound',
        'disposal_controlled',
        'revenue_assigned',
        'admission_granted',
        'legal_debtor_bound',
        'bank_debit_observed',
        'external_pledge_complete',
        'durable',
        'repayment_observed',
        'interest_defined',
        'right_cancelled',
        'external_return_closed',
        'economic_finality_claimed',
        'underwriting_executed',
        'kyc_executed',
        'ownership_mutated',
        'ticket_ownership_authoritative',
    }
)

AMOUNT_FIELDS = ('open_face', 'reserved_open', 'residual_unreserved')
MONEY_MAX = 10 ** 12
EXPOSURE_PHASES = frozenset({'DRAWN', 'CLOSED', 'DEFAULTED'})
REPLAYABLE_OPS = frozenset(
    {
        'offer',
        'approve',
        'reject',
        'cancel',
        'bind_settlement',
        'draw',
        'repay',
        'close',
        'default',
    }
)
JOURNAL_KEYS = frozenset({'op', 'idempotency_key', 'advance_id', 'body'})
SHARED_EXPOSURE_SCHEMA = 'kix.shared_exposure.v1'
SHARED_EXPOSURE_CONTRACT = 'docs/contracts/CREDIT_ADVANCE_F04.md#7.12'
SHARED_EXPOSURE_MAPPING = {
    'code': 'SHARED_EXPOSURE_NOT_BOUND',
    'contract_status': 'NOT_BOUND',
    'repair': 'NONE',
}

# Locked files (AGENTS.md §4).  Kept here so the test can verify them
# without invoking git or any subprocess.
LOCKED_KERNEL_BLOBS = (
    ('runtime/crates/kix-kernel/src/lib.rs',
     '69564b166f0c27f9af5d8422f0a466b18d74c20f'),
    ('runtime/crates/kix-kernel/tests/quarantine_capacity.rs',
     'b607996c83a119c349f1cc90469ac1ba82764e20'),
)

LIMITATIONS = [
    'Non-normative assertion map only; it is not a review, acceptance, '
    'grade, semantic qualification or exposure authorization.',
    'The walker asserts only relations the F04 and F01-F03 contracts '
    'already state.  It invents no netting rule, waterfall, tolerance, '
    'product limit, legal responsibility or new protocol command.',
    'The shared-exposure limit is the caller-supplied synthetic literal '
    'present in each report.  Product limits remain UNDETERMINED with '
    'Astra; the walker supplies no default and no number.',
    'Refund, payout, distribution and reconciliation components remain '
    'NOT_BOUND with repair=NONE where the existing contracts say so.',
    'Credits, settlement obligations, frozen faces and exposures are mock '
    'observations.  No real funds, real PG/bank/KYC call, public endpoint, '
    'Sui testnet/mainnet, storage engine or production runtime is used.',
    'A pass does not establish durability, bank exactly-once, chain '
    'finality, external kix-capital acceptance or production readiness.',
    'Packs whose published references do not carry a field are recorded '
    'as skipped_* with the exact unit count; a missing field is never '
    'counted as a pass.',
]


class InvariantInputError(ValueError):
    """Raised when a reference cannot be resolved under RFC 6901."""


@dataclass(frozen=True)
class Finding:
    pack_id: str
    ref: str
    node_pointer: str
    invariant: str
    detail: str

    def as_record(self) -> dict:
        return {
            'pack_id': self.pack_id,
            'ref': self.ref,
            'node_pointer': self.node_pointer,
            'invariant': self.invariant,
            'detail': self.detail,
        }


@dataclass(frozen=True)
class FaceObservation:
    section: str
    scenario: str
    ref: str
    node_pointer: str
    claim_id: str
    open_face: int


@dataclass(frozen=True)
class Unit:
    section: str
    scenario: str
    ref: str
    kind: str


def _raw_bytes(rel_path):
    return (ROOT / rel_path).read_bytes()


def git_blob_sha(raw: bytes) -> str:
    """Return the Git blob id for raw bytes using only the stdlib."""
    header = b'blob %d\0' % len(raw)
    digest = hashlib.sha1()
    digest.update(header)
    digest.update(raw)
    return digest.hexdigest()


INDEX_RAW = _raw_bytes(INDEX_PATH)
INDEX_SHA256 = hashlib.sha256(INDEX_RAW).hexdigest()
INDEX_GIT_BLOB = git_blob_sha(INDEX_RAW)


def load_index(root: Path = ROOT) -> dict:
    return json.loads((Path(root) / INDEX_PATH).read_text(encoding='utf-8'))


def load_documents(index: dict, root: Path = ROOT) -> dict:
    """Load every fixture document named by a unit reference, once."""
    root = Path(root)
    paths = OrderedDict()
    for pack in index['packs']:
        for entry in pack.get('entries', []):
            paths.setdefault(entry['result_ref'].partition('#')[0], None)
        for observation in pack.get('observations') or []:
            paths.setdefault(observation['ref'].partition('#')[0], None)
    for path in list(paths):
        paths[path] = json.loads((root / path).read_text(encoding='utf-8'))
    return dict(paths)


def resolve(root, ref, documents=None):
    """Resolve ``path#/rfc6901/pointer`` strictly using RFC 6901 tokens."""
    if not isinstance(ref, str):
        raise InvariantInputError('REF_INVALID')
    path, separator, pointer = ref.partition('#')
    if not path:
        raise InvariantInputError('REF_INVALID')
    if documents is not None and path in documents:
        document = documents[path]
    else:
        document = json.loads((Path(root) / path).read_text(encoding='utf-8'))
    if not separator or pointer == '':
        return document
    if not pointer.startswith('/'):
        raise InvariantInputError('POINTER_INVALID')
    current = document
    for token in pointer[1:].split('/'):
        token = token.replace('~1', '/').replace('~0', '~')
        if isinstance(current, list):
            if token == '-' or not token.isdigit():
                raise InvariantInputError('POINTER_INVALID')
            try:
                current = current[int(token)]
            except IndexError as error:
                raise InvariantInputError('POINTER_MISSING') from error
        elif isinstance(current, dict):
            if token not in current:
                raise InvariantInputError('POINTER_MISSING')
            current = current[token]
        else:
            raise InvariantInputError('POINTER_INVALID')
    return current


def unit_refs(pack: dict) -> list:
    """Return ordered unique units: entry result refs then observations.

    Entry units use the entry ``section`` (or the pack shape when absent).
    Observation units use ``observations:<kind>``.
    """
    units = []
    seen = set()

    def add(section, scenario, ref, kind):
        if ref in seen:
            return
        seen.add(ref)
        units.append(Unit(section=section, scenario=scenario, ref=ref, kind=kind))

    for entry in pack.get('entries', []):
        section = entry.get('section') or pack['shape']
        scenario = entry.get('scenario_id') or entry.get('case_id') or '__pack__'
        add(section, scenario, entry['result_ref'], 'entry')
    for observation in pack.get('observations') or []:
        kind = observation.get('kind') or 'unknown'
        scenario = (observation.get('scenario_id')
                    or observation.get('case_id') or '__pack__')
        add('observations:' + kind, scenario, observation['ref'], 'observation')
    return units


def iter_nodes(value, pointer=''):
    """Yield ``(pointer, dict)`` for every dict node, depth first."""
    if isinstance(value, dict):
        yield pointer, value
        for key, child in value.items():
            yield from iter_nodes(child, pointer + '/' + _escape_token(key))
    elif isinstance(value, list):
        for position, child in enumerate(value):
            yield from iter_nodes(child, pointer + '/' + str(position))


def _escape_token(token: str) -> str:
    return token.replace('~', '~0').replace('/', '~1')


def _is_int(value) -> bool:
    return type(value) is int


def _is_amount_triple(node: dict) -> bool:
    return all(field in node for field in AMOUNT_FIELDS)


def _is_claim_scope(node: dict) -> bool:
    return (
        _is_amount_triple(node)
        and 'snapshot_frozen' in node
        and not ('advance_id' in node and 'phase' in node)
    )


def _is_advance_scope(node: dict) -> bool:
    return (
        _is_amount_triple(node)
        and 'snapshot_frozen' in node
        and 'advance_id' in node
        and 'phase' in node
    )


def _finding(pack_id, ref, node_pointer, invariant, detail):
    return Finding(
        pack_id=pack_id,
        ref=ref,
        node_pointer=node_pointer,
        invariant=invariant,
        detail=detail,
    )


def _check_c1(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    for pointer, node in nodes:
        if not _is_amount_triple(node):
            continue
        status = 'checked'
        amounts = [node[field] for field in AMOUNT_FIELDS]
        if any(not _is_int(value) for value in amounts):
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[0],
                'C1 amount is not an int: %r' % (amounts,)))
            continue
        if any(value < 0 or value > MONEY_MAX for value in amounts):
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[0],
                'C1 amount outside 0..10**12: %r' % (amounts,)))
            continue
        if node['residual_unreserved'] != node['open_face'] - node['reserved_open']:
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[0],
                'residual_unreserved %d != open_face %d - reserved_open %d'
                % (node['residual_unreserved'], node['open_face'],
                   node['reserved_open'])))
    return status, findings


def _claim_view(node):
    """Return the claim view carried by a journal-bearing node, if any.

    Some published history snapshots wrap the claim in a result envelope
    (``{"ok": {...}}``); others carry the claim directly.
    """
    claim = node.get('claim')
    if not isinstance(claim, dict):
        return None
    if all(field in claim for field in
           ('claim_id', 'open_face', 'reserved_open', 'residual_unreserved')):
        return claim
    wrapped = claim.get('ok')
    if isinstance(wrapped, dict) and all(
            field in wrapped for field in
            ('claim_id', 'open_face', 'reserved_open', 'residual_unreserved')):
        return wrapped
    return None


def _complete_note_journal(node):
    """Return (offers, drawn, closed) for a complete replayable journal."""
    journal = node.get('journal')
    claim = _claim_view(node)
    if not isinstance(journal, list) or claim is None:
        return None
    if not isinstance(claim['claim_id'], str):
        return None
    offers = {}
    drawn = set()
    closed = set()
    for entry in journal:
        if not isinstance(entry, dict) or set(entry) != JOURNAL_KEYS:
            return None
        op = entry['op']
        advance_id = entry['advance_id']
        body = entry['body']
        if (not isinstance(op, str) or op not in REPLAYABLE_OPS
                or not isinstance(advance_id, str)
                or not isinstance(body, dict)):
            return None
        if op == 'offer':
            if advance_id in offers:
                return None
            amount = body.get('amount')
            face = body.get('face')
            if not _is_int(amount) or not isinstance(face, dict):
                return None
            claim_id = face.get('claim_id')
            if not isinstance(claim_id, str):
                return None
            offers[advance_id] = (amount, claim_id)
        elif op == 'draw':
            drawn.add(advance_id)
        elif op == 'close':
            closed.add(advance_id)
    if not drawn <= set(offers) or not closed <= drawn:
        return None
    return offers, drawn, closed


def _check_c2(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    for pointer, node in nodes:
        if not isinstance(node.get('journal'), list):
            continue
        claim = _claim_view(node)
        if claim is None:
            # The journal sits beside an error envelope, not a claim view:
            # the unit does not carry the field C2 needs.
            continue
        complete = _complete_note_journal(node)
        if complete is None:
            status = 'skipped_no_complete_note_journal'
            continue
        offers, drawn, closed = complete
        claim_id = claim['claim_id']
        reserved = claim['reserved_open']
        has_notes_for_claim = any(
            note_claim == claim_id for _, note_claim in offers.values())
        if not has_notes_for_claim and reserved != 0:
            # The journal does not cover this claim's earlier reservations;
            # it is not a complete note journal for this claim.
            if status != 'checked':
                status = 'skipped_no_complete_note_journal'
            continue
        noted = sum(
            amount for advance_id, (amount, note_claim) in offers.items()
            if note_claim == claim_id
            and advance_id in drawn
            and advance_id not in closed
        )
        status = 'checked'
        if noted != reserved:
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[1],
                'accepted reserve notes %d != reserved_open %d for claim %s'
                % (noted, reserved, claim_id)))
    return status, findings


def _check_c3(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    saw_pre_draw = False
    for pointer, node in nodes:
        if 'snapshot_frozen' not in node:
            continue
        if _is_claim_scope(node):
            status = 'checked'
            if node['snapshot_frozen'] is not True:
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[2],
                    'claim-scope snapshot_frozen is not true: %r'
                    % (node['snapshot_frozen'],)))
            continue
        if not _is_advance_scope(node):
            continue
        phase = node.get('phase')
        drawn = node.get('drawn_exposure')
        frozen = node['snapshot_frozen']
        if frozen is True:
            status = 'checked'
            continue
        if frozen is False and phase not in EXPOSURE_PHASES and drawn == 0:
            # Pre-draw phases (including REJECTED/CANCELLED before a note)
            # legitimately have no frozen claim.
            saw_pre_draw = True
            continue
        # Any other false value is a frozen-claim contradiction.
        status = 'checked'
        findings.append(_finding(
            pack_id, ref, pointer, INVARIANTS[2],
            'advance view phase %r drawn_exposure %r has snapshot_frozen %r'
            % (phase, drawn, frozen)))
    if status == 'skipped_missing_field' and saw_pre_draw:
        status = 'skipped_unfrozen_pre_draw'
    return status, findings


def _check_c5(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    for pointer, node in nodes:
        for flag in sorted(ALWAYS_FALSE_FLAGS):
            if flag not in node:
                continue
            status = 'checked'
            if node[flag] is not False:
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[4],
                    'always-false flag %s is %r' % (flag, node[flag])))
    return status, findings


def _check_shared_exposure_report(pack_id, ref, node_pointer, report):
    findings = []

    def fail(detail):
        findings.append(_finding(
            pack_id, ref, node_pointer, INVARIANTS[5], detail))

    claims = report.get('claims')
    observable = report.get('observable')
    if not isinstance(claims, list) or not isinstance(observable, dict):
        fail('shared-exposure report lacks a claims list or observable map')
        return findings
    observable_fields = (
        'group_outstanding_exposure', 'group_drawn_exposure',
        'group_repaid_exposure', 'group_open_face', 'group_reserved_open',
        'group_residual_unreserved',
    )
    observable_complete = (
        all(field in observable for field in observable_fields)
        and all(_is_int(observable[field]) for field in observable_fields))
    if not observable_complete:
        fail('observable group sums are missing or not ints')
    limit = report.get('limit')
    if not _is_int(limit) or limit < 0:
        fail('caller-supplied limit is not a non-negative int: %r' % (limit,))
    claim_ids = []
    advance_ids = []
    claim_open_face = 0
    claim_reserved = 0
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict):
            fail('claims[%d] is not an object' % index)
            continue
        required = {'claim_id', 'trade_id', 'open_face', 'reserved_open',
                    'residual_unreserved', 'advance_ids'}
        if not required <= set(claim):
            fail('claims[%d] lacks %s' % (index, sorted(required - set(claim))))
            continue
        claim_id = claim['claim_id']
        if not isinstance(claim_id, str):
            fail('claims[%d].claim_id is not a string' % index)
        else:
            claim_ids.append(claim_id)
        amounts = [claim[field] for field in AMOUNT_FIELDS]
        if any(not _is_int(value) for value in amounts):
            fail('claims[%d] has a non-int capacity amount' % index)
            continue
        if any(value < 0 or value > MONEY_MAX for value in amounts):
            fail('claims[%d] capacity amount outside 0..10^12' % index)
        if claim['residual_unreserved'] != (
                claim['open_face'] - claim['reserved_open']):
            fail('claims[%d] residual_unreserved != open_face - reserved_open'
                 % index)
        claim_open_face += claim['open_face']
        claim_reserved += claim['reserved_open']
        bucket = claim.get('advance_ids')
        if not isinstance(bucket, list) or not all(
                isinstance(item, str) for item in bucket):
            fail('claims[%d].advance_ids is not a list of strings' % index)
        else:
            advance_ids.extend(bucket)
    if len(claim_ids) != len(set(claim_ids)):
        fail('a claim_id is counted more than once')
    if report.get('claim_count') != len(claims):
        fail('claim_count %r != distinct claim rows %d'
             % (report.get('claim_count'), len(claims)))
    if len(advance_ids) != len(set(advance_ids)):
        fail('an advance_id appears in more than one claim row')
    if report.get('advance_count') != len(advance_ids):
        fail('advance_count %r != advance ids %d'
             % (report.get('advance_count'), len(advance_ids)))
    if observable_complete:
        if observable['group_open_face'] != claim_open_face:
            fail('group_open_face %r != sum of distinct claim open_face %d'
                 % (observable['group_open_face'], claim_open_face))
        if observable['group_reserved_open'] != claim_reserved:
            fail('group_reserved_open %r != sum of distinct claim '
                 'reserved_open %d'
                 % (observable['group_reserved_open'], claim_reserved))
        if observable['group_residual_unreserved'] != (
                observable['group_open_face']
                - observable['group_reserved_open']):
            fail('group_residual_unreserved != group_open_face '
                 '- group_reserved_open')
        if observable['group_outstanding_exposure'] != (
                observable['group_drawn_exposure']
                - observable['group_repaid_exposure']):
            fail('group_outstanding_exposure != group_drawn_exposure '
                 '- group_repaid_exposure')
    outstanding = observable.get('group_outstanding_exposure')
    if not _is_int(limit) or limit < 0 or not _is_int(outstanding):
        fail('within_limit cannot be evaluated from the carried values')
    else:
        expected = outstanding <= limit
        if report.get('within_limit') is not expected:
            fail('within_limit %r != (group_outstanding_exposure <= limit) %r'
                 % (report.get('within_limit'), expected))
    if report.get('mapping') != SHARED_EXPOSURE_MAPPING:
        fail('mapping is not SHARED_EXPOSURE_NOT_BOUND/NOT_BOUND/NONE')
    if (report.get('fail_closed') is not True
            or report.get('authorizes_exposure') is not False
            or report.get('mutates_state') is not False):
        fail('shared-exposure report is not fail_closed and read-only')
    if report.get('refund_component') != 'NOT_BOUND':
        fail('refund_component is not NOT_BOUND')
    if report.get('legal_debtor_bound') is not False:
        fail('legal_debtor_bound is not false')
    return findings


def _check_c6(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    for pointer, node in nodes:
        if node.get('schema') != SHARED_EXPOSURE_SCHEMA:
            continue
        status = 'checked'
        findings.extend(
            _check_shared_exposure_report(pack_id, ref, pointer, node))
    return status, findings


def face_observations(unit: Unit, document) -> list:
    observations = []
    for pointer, node in iter_nodes(document):
        if not (_is_claim_scope(node) or _is_advance_scope(node)):
            continue
        claim_id = node.get('claim_id')
        open_face = node.get('open_face')
        if isinstance(claim_id, str) and _is_int(open_face):
            observations.append(FaceObservation(
                section=unit.section,
                scenario=unit.scenario,
                ref=unit.ref,
                node_pointer=pointer,
                claim_id=claim_id,
                open_face=open_face,
            ))
    return observations


def evaluate_frozen_face_constancy(pack_id, observations):
    """Check one claim_id keeps one open_face across the observations.

    Returns ``(findings, checked_claims)``.  A claim is checked when it has
    at least two observations in the pack; divergent faces are findings.
    """
    return _frozen_face_findings(pack_id, observations)


def _frozen_face_findings(pack_id, observations):
    findings = []
    grouped = OrderedDict()
    for observation in observations:
        # A self-contained comparison pack may reuse a claim label in two
        # independent scenarios; that is not one frozen claim revalued.
        grouped.setdefault(
            (observation.scenario, observation.claim_id), []).append(
                observation)
    checked_claims = set()
    for (scenario, claim_id), rows in grouped.items():
        if len(rows) >= 2:
            checked_claims.add((scenario, claim_id))
        faces = {row.open_face for row in rows}
        if len(faces) <= 1:
            continue
        first = rows[0]
        for row in rows[1:]:
            if row.open_face != first.open_face:
                findings.append(_finding(
                    pack_id, row.ref, row.node_pointer, INVARIANTS[3],
                    'claim %s open_face %d != frozen %d at %s (scenario %s)'
                    % (claim_id, row.open_face, first.open_face, first.ref,
                       scenario)))
    return findings, checked_claims


def _unit_fields(document):
    fields = set()
    for _, node in iter_nodes(document):
        if _is_amount_triple(node):
            fields.update(AMOUNT_FIELDS)
        if 'snapshot_frozen' in node:
            fields.add('snapshot_frozen')
        if isinstance(node.get('journal'), list) and isinstance(node.get('claim'), dict):
            fields.add('journal')
        if node.get('schema') == SHARED_EXPOSURE_SCHEMA:
            fields.add('shared_exposure_report')
        fields.update(flag for flag in ALWAYS_FALSE_FLAGS if flag in node)
    return fields


def evaluate_unit(pack_id: str, ref: str, document) -> dict:
    """Evaluate the per-unit invariants on one resolved reference.

    Returns per-invariant statuses, findings, carried fields and the C4
    face observations the pack-level constancy pass needs.
    """
    nodes = list(iter_nodes(document))
    statuses = {}
    findings = []
    fields = _unit_fields(document)

    checkers = (
        (INVARIANTS[0], _check_c1),
        (INVARIANTS[1], _check_c2),
        (INVARIANTS[2], _check_c3),
        (INVARIANTS[4], _check_c5),
        (INVARIANTS[5], _check_c6),
    )
    for invariant, checker in checkers:
        status, found = checker(pack_id, ref, nodes)
        statuses[invariant] = status
        findings.extend(found)

    observations = face_observations(Unit('', '__unit__', ref, 'unit'), document)
    if observations:
        statuses[INVARIANTS[3]] = 'skipped_single_snapshot'
    else:
        statuses[INVARIANTS[3]] = 'skipped_missing_field'

    checked = any(status == 'checked' for status in statuses.values())
    return {
        'ref': ref,
        'statuses': statuses,
        'findings': findings,
        'fields': fields,
        'face_observations': observations,
        'checked': checked,
    }


def _aggregate_status(statuses):
    """Pick one explicit section status from its unit statuses."""
    ranked = set(statuses)
    if 'checked' in ranked:
        return 'checked'
    if 'class_b_undefined' in ranked:
        return 'class_b_undefined'
    for candidate in (
        'skipped_no_complete_note_journal',
        'skipped_unfrozen_pre_draw',
        'skipped_single_snapshot',
    ):
        if candidate in ranked:
            return candidate
    return 'skipped_missing_field'


def build_report(index: dict, documents: dict) -> dict:
    """Walk every pack and return the deterministic invariant report."""
    pack_reports = []
    all_findings = []
    total_units = 0
    total_checked = 0
    total_skipped = 0

    for position, pack in enumerate(index['packs']):
        units = unit_refs(pack)
        unit_results = []
        pack_findings = []
        pack_fields = set()
        pack_face_observations = []
        for unit in units:
            document = resolve(ROOT, unit.ref, documents)
            result = evaluate_unit(pack['id'], unit.ref, document)
            for observation in result['face_observations']:
                pack_face_observations.append(FaceObservation(
                    section=unit.section,
                    scenario=unit.scenario,
                    ref=observation.ref,
                    node_pointer=observation.node_pointer,
                    claim_id=observation.claim_id,
                    open_face=observation.open_face,
                ))
            unit_results.append((unit, result))
            pack_findings.extend(result['findings'])
            pack_fields.update(result['fields'])

        face_findings, checked_claims = _frozen_face_findings(
            pack['id'], pack_face_observations)
        pack_findings.extend(face_findings)
        all_findings.extend(pack_findings)

        # Resolve C4 per unit now that cross-unit claim groups are known.
        for unit, result in unit_results:
            pairs = {(unit.scenario, observation.claim_id)
                     for observation in result['face_observations']}
            if pairs & checked_claims:
                result['statuses'][INVARIANTS[3]] = 'checked'
            elif pairs:
                result['statuses'][INVARIANTS[3]] = 'skipped_single_snapshot'
            else:
                result['statuses'][INVARIANTS[3]] = 'skipped_missing_field'

        sections = OrderedDict()
        for unit, result in unit_results:
            sections.setdefault(unit.section, []).append((unit, result))

        section_records = []
        pack_status_counts = {
            invariant: {status: 0 for status in STATUSES}
            for invariant in INVARIANTS
        }
        pack_checked_units = 0
        for section, rows in sections.items():
            assertions = {}
            for invariant in INVARIANTS:
                statuses = [result['statuses'][invariant]
                            for _, result in rows]
                assertions[invariant] = _aggregate_status(statuses)
                for status in statuses:
                    pack_status_counts[invariant][status] += 1
            checked = sum(1 for _, result in rows if result['checked'])
            pack_checked_units += checked
            section_records.append({
                'section': section,
                'units': len(rows),
                'assertions': assertions,
                'counts': {
                    'units': len(rows),
                    'checked': checked,
                    'skipped': len(rows) - checked,
                },
            })

        pack_report = {
            'id': pack['id'],
            'shape': pack['shape'],
            'index_pack_ref': INDEX_PATH + '#/packs/' + str(position),
            'fields': sorted(pack_fields),
            'sections': section_records,
            'counts': {
                'units': len(units),
                'checked': pack_checked_units,
                'skipped': len(units) - pack_checked_units,
            },
            'status_counts': pack_status_counts,
        }
        pack_reports.append(pack_report)
        total_units += len(units)
        total_checked += pack_checked_units
        total_skipped += len(units) - pack_checked_units

    return {
        'packs': pack_reports,
        'counts': {
            'packs': len(index['packs']),
            'units_total': total_units,
            'units_checked': total_checked,
            'units_skipped': total_skipped,
            'findings': len(all_findings),
            'class_b': 0,
        },
        'findings': all_findings,
        'status_counts': _totals_by_invariant(pack_reports),
    }


def _totals_by_invariant(pack_reports):
    totals = {
        invariant: {status: 0 for status in STATUSES}
        for invariant in INVARIANTS
    }
    for pack in pack_reports:
        for invariant in INVARIANTS:
            for status, count in pack['status_counts'][invariant].items():
                totals[invariant][status] += count
    return totals


def build_map(report: dict) -> dict:
    """Return the canonical committed map from a report."""
    return {
        'record_schema_version': RECORD_SCHEMA,
        'record_kind': RECORD_KIND,
        'normative': False,
        'record_date': RECORD_DATE,
        'task': TASK,
        'source_index': {
            'path': INDEX_PATH,
            'sha256': INDEX_SHA256,
            'gitBlob': INDEX_GIT_BLOB,
        },
        'contracts': [dict(item) for item in CONTRACTS],
        'invariants': [dict(item) for item in INVARIANT_DEFINITIONS],
        'counts': dict(report['counts']),
        'status_counts': report['status_counts'],
        'packs': report['packs'],
        'findings': [finding.as_record() for finding in report['findings']],
        'classBObservations': [],
        'limitations': list(LIMITATIONS),
    }


def render_map(map_record: dict) -> str:
    return json.dumps(
        map_record, indent=2, ensure_ascii=False, allow_nan=False) + '\n'


def current_report(root: Path = ROOT) -> tuple:
    index = load_index(root)
    documents = load_documents(index, root)
    return index, documents, build_report(index, documents)


def write_map(path: Path = None) -> Path:
    """Write the map file once from the current index and fixtures."""
    target = Path(path) if path is not None else ROOT / MAP_PATH
    _, _, report = current_report()
    target.write_text(render_map(build_map(report)), encoding='utf-8')
    return target


if __name__ == '__main__':
    written = write_map()
    print('wrote %s' % written)
