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
* C7 a settlement obligation list satisfies ``outstanding == face -
  distributed - cancelled_unpaid`` per line, keeps every amount a non-bool
  int in ``0 .. 10**12``, and sums obligation ``face`` to ``gross`` when the
  parent carries both (F04 §2, mirrored by F01-F03 §4-§5).
* C8 a settlement-variance observation computes ``variance ==
  settlement_outstanding - credit_open_face``, gates ``within_tolerance ==
  (abs(variance) <= tolerance)``, keeps the §7.11 sign label, the
  SETTLEMENT_VARIANCE_NOT_BOUND mapping and the read-only flags (F04 §7.11).

JSON-encoded ``canonical_state`` strings are decoded and walked in place;
a string that does not parse stays opaque and is never treated as a pass.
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
MAP_MD_PATH = 'docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md'
RECORD_SCHEMA = 'kix-capital-frozen-claim-invariants-map/2'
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
        'sections': ['1', '2', '4', '5'],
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
    'C7_settlement_obligation_arithmetic',
    'C8_settlement_variance_relation',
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
    {
        'id': 'C7_settlement_obligation_arithmetic',
        'statement': (
            'For every carried settlement obligation line, outstanding == '
            'face - distributed - cancelled_unpaid; each amount is a '
            'non-bool int in 0..10**12; when the parent also carries gross, '
            'the obligation face sum equals gross.'
        ),
        'field_group': ['obligations', 'gross'],
        'contract_clause': (
            'CREDIT_ADVANCE_F04.md §2 '
            '(mirrored by SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5)'
        ),
    },
    {
        'id': 'C8_settlement_variance_relation',
        'statement': (
            'For a settlement-variance observation carrying variance, '
            'tolerance, within_tolerance and observable credit_open_face / '
            'settlement_outstanding, variance == settlement_outstanding - '
            'credit_open_face and within_tolerance == (abs(variance) <= '
            'tolerance); the §7.11 sign label, mapping and read-only flags '
            'stay as stated.'
        ),
        'field_group': [
            'variance', 'tolerance', 'within_tolerance', 'observable',
        ],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.11',
    },
)

STATUSES = (
    'checked',
    'skipped_missing_field',
    'skipped_no_complete_note_journal',
    'skipped_single_snapshot',
    'skipped_unfrozen_pre_draw',
    'class_b_undefined',
    'skipped_expected_negative_input',
)

# Reference-only refusal codes whose expected error says the supplied input
# view is itself invalid or unfrozen (F04 §7.11, §7.12).  Such a unit is
# recorded as an explicit expected-negative skip, never as a pass.
NEGATIVE_INPUT_CODES = frozenset({'VIEW_INVALID', 'VIEW_NOT_FROZEN'})

TARGETED_ARGUMENT_PACKS = frozenset({'capital_refusal'})

# Packs whose published result is an error envelope may still carry the
# evaluated input snapshots under ``arguments_ref``.  Only the invariants
# that read an input view are re-run there; C4 stays per published scenario.
TARGETED_INVARIANTS = (
    'C1_open_face_decomposition',
    'C3_snapshot_frozen',
    'C5_always_false_flags',
    'C7_settlement_obligation_arithmetic',
    'C8_settlement_variance_relation',
)

OBLIGATION_FIELDS = ('face', 'distributed', 'cancelled_unpaid', 'outstanding')
SETTLEMENT_VARIANCE_FIELDS = (
    'variance', 'tolerance', 'within_tolerance', 'observable',
)
SETTLEMENT_VARIANCE_MAPPING = {
    'code': 'SETTLEMENT_VARIANCE_NOT_BOUND',
    'contract_status': 'NOT_BOUND',
    'repair': 'NONE',
}
SETTLEMENT_VARIANCE_SIGNS = {
    'POSITIVE': lambda variance: variance > 0,
    'NEGATIVE': lambda variance: variance < 0,
    'ZERO': lambda variance: variance == 0,
}
MAX_CANONICAL_DEPTH = 8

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
    'JSON-encoded canonical_state strings are decoded and walked in place. '
    'A string that does not parse stays opaque, and an expected-negative '
    'refusal input is skipped_expected_negative_input; neither is a pass.',
    'C7 and C8 read only the obligation and settlement-variance fields a '
    'published shape carries.  No netting rule, waterfall, tolerance or '
    'product limit value is chosen.',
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
    supplementary_refs: tuple = ()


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

    def add(section, scenario, ref, kind, supplementary_refs=()):
        if ref in seen:
            return
        seen.add(ref)
        units.append(Unit(
            section=section,
            scenario=scenario,
            ref=ref,
            kind=kind,
            supplementary_refs=tuple(supplementary_refs),
        ))

    targeted = pack['id'] in TARGETED_ARGUMENT_PACKS
    for entry in pack.get('entries', []):
        section = entry.get('section') or pack['shape']
        scenario = entry.get('scenario_id') or entry.get('case_id') or '__pack__'
        supplementary = ()
        if targeted and isinstance(entry.get('arguments_ref'), str):
            supplementary = (entry['arguments_ref'],)
        add(section, scenario, entry['result_ref'], 'entry', supplementary)
    for observation in pack.get('observations') or []:
        kind = observation.get('kind') or 'unknown'
        scenario = (observation.get('scenario_id')
                    or observation.get('case_id') or '__pack__')
        add('observations:' + kind, scenario, observation['ref'], 'observation')
    return units


def iter_nodes(value, pointer='', depth=0):
    """Yield ``(pointer, dict)`` for every dict node, depth first.

    A string under a ``canonical_state`` key is decoded as JSON when it
    parses to an object or array.  The decoded nodes are walked in place
    under a ``/canonical_state`` pointer segment so the same relations run
    over serialized claim views.  A string that does not parse, or that
    nests past ``MAX_CANONICAL_DEPTH``, stays opaque and never becomes a
    pass by itself.
    """
    if isinstance(value, dict):
        yield pointer, value
        for key, child in value.items():
            segment = pointer + '/' + _escape_token(key)
            if key == 'canonical_state' and isinstance(child, str):
                if depth < MAX_CANONICAL_DEPTH:
                    try:
                        decoded = json.loads(child)
                    except (TypeError, ValueError):
                        decoded = None
                    if isinstance(decoded, (dict, list)):
                        yield from iter_nodes(decoded, segment, depth + 1)
                continue
            yield from iter_nodes(child, segment, depth)
    elif isinstance(value, list):
        for position, child in enumerate(value):
            yield from iter_nodes(child, pointer + '/' + str(position), depth)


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


def _obligation_rows(node):
    """Return the complete obligation lines a node carries, else None.

    A carried list whose lines omit one of the four arithmetic fields is
    not a shape C7 can read; it is left as ``skipped_missing_field``.
    """
    rows = node.get('obligations')
    if not isinstance(rows, list) or not rows:
        return None
    if not all(
            isinstance(row, dict) and set(OBLIGATION_FIELDS) <= set(row)
            for row in rows):
        return None
    return rows


def _check_c7(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    for pointer, node in nodes:
        rows = _obligation_rows(node)
        if rows is None:
            continue
        status = 'checked'
        amounts_readable = True
        for index, row in enumerate(rows):
            amounts = [row[field] for field in OBLIGATION_FIELDS]
            if any(not _is_int(value) for value in amounts):
                amounts_readable = False
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[6],
                    'C7 obligations[%d] amount is not an int: %r'
                    % (index, amounts)))
                continue
            if any(value < 0 or value > MONEY_MAX for value in amounts):
                amounts_readable = False
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[6],
                    'C7 obligations[%d] amount outside 0..10**12: %r'
                    % (index, amounts)))
                continue
            if row['outstanding'] != (
                    row['face'] - row['distributed']
                    - row['cancelled_unpaid']):
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[6],
                    'C7 obligations[%d].outstanding %d != face %d - '
                    'distributed %d - cancelled_unpaid %d'
                    % (index, row['outstanding'], row['face'],
                       row['distributed'], row['cancelled_unpaid'])))
        if 'gross' in node and amounts_readable:
            gross = node['gross']
            face_sum = sum(row['face'] for row in rows)
            if not _is_int(gross):
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[6],
                    'C7 gross is not an int: %r' % (gross,)))
            elif face_sum != gross:
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[6],
                    'C7 obligation face sum %d != gross %d'
                    % (face_sum, gross)))
    return status, findings


def _variance_observable(node):
    """Return (credit_open_face, settlement_outstanding) when C8 can read it."""
    if not all(field in node for field in SETTLEMENT_VARIANCE_FIELDS):
        return None
    observable = node['observable']
    if not isinstance(observable, dict):
        return None
    if not _is_int(node['variance']) or not _is_int(node['tolerance']):
        return None
    if not isinstance(node['within_tolerance'], bool):
        return None
    credit_open_face = observable.get('credit_open_face')
    settlement_outstanding = observable.get('settlement_outstanding')
    if not _is_int(credit_open_face) or not _is_int(settlement_outstanding):
        return None
    return credit_open_face, settlement_outstanding


def _check_c8(pack_id, ref, nodes):
    status = 'skipped_missing_field'
    findings = []
    for pointer, node in nodes:
        carried = _variance_observable(node)
        if carried is None:
            continue
        status = 'checked'
        credit_open_face, settlement_outstanding = carried
        variance = node['variance']
        tolerance = node['tolerance']
        expected_variance = settlement_outstanding - credit_open_face
        if variance != expected_variance:
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 variance %d != settlement_outstanding %d - '
                'credit_open_face %d'
                % (variance, settlement_outstanding, credit_open_face)))
        if tolerance < 0:
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 tolerance is negative: %d' % (tolerance,)))
        expected_within = abs(variance) <= tolerance
        if node['within_tolerance'] is not expected_within:
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 within_tolerance %r != (abs(variance) %d <= '
                'tolerance %d) %r'
                % (node['within_tolerance'], abs(variance), tolerance,
                   expected_within)))
        if 'sign' in node:
            label = node['sign']
            sign_check = SETTLEMENT_VARIANCE_SIGNS.get(label)
            if sign_check is None or not sign_check(variance):
                findings.append(_finding(
                    pack_id, ref, pointer, INVARIANTS[7],
                    'C8 sign %r does not match variance %d'
                    % (label, variance)))
        if 'fail_closed' in node and node['fail_closed'] is not True:
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 fail_closed is not true: %r' % (node['fail_closed'],)))
        if ('authorizes_exposure' in node
                and node['authorizes_exposure'] is not False):
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 authorizes_exposure is not false: %r'
                % (node['authorizes_exposure'],)))
        if ('mutates_state' in node
                and node['mutates_state'] is not False):
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 mutates_state is not false: %r'
                % (node['mutates_state'],)))
        if ('mapping' in node
                and node['mapping'] != SETTLEMENT_VARIANCE_MAPPING):
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 mapping is not SETTLEMENT_VARIANCE_NOT_BOUND/'
                'NOT_BOUND/NONE: %r' % (node['mapping'],)))
        if ('refund_component' in node
                and node['refund_component'] != 'NOT_BOUND'):
            findings.append(_finding(
                pack_id, ref, pointer, INVARIANTS[7],
                'C8 refund_component is not NOT_BOUND: %r'
                % (node['refund_component'],)))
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


def _unit_fields(document, supplementary_documents=()):
    fields = set()
    documents = (document,) + tuple(supplementary_documents)
    for source in documents:
        for _, node in iter_nodes(source):
            if _is_amount_triple(node):
                fields.update(AMOUNT_FIELDS)
            if 'snapshot_frozen' in node:
                fields.add('snapshot_frozen')
            if (isinstance(node.get('journal'), list)
                    and isinstance(node.get('claim'), dict)):
                fields.add('journal')
            if node.get('schema') == SHARED_EXPOSURE_SCHEMA:
                fields.add('shared_exposure_report')
            if _obligation_rows(node) is not None:
                fields.add('obligations')
            if 'variance' in node:
                fields.add('variance')
            if 'tolerance' in node:
                fields.add('tolerance')
            if 'within_tolerance' in node:
                fields.add('within_tolerance')
            if 'observable' in node:
                fields.add('observable')
            fields.update(flag for flag in ALWAYS_FALSE_FLAGS if flag in node)
    return fields


def _targeted_checkers():
    return (
        (INVARIANTS[0], _check_c1),
        (INVARIANTS[2], _check_c3),
        (INVARIANTS[4], _check_c5),
        (INVARIANTS[6], _check_c7),
        (INVARIANTS[7], _check_c8),
    )


def _apply_targeted_arguments(pack_id, ref, document, supplementary_documents,
                              statuses, findings):
    """Fold a refusal pack's published input arguments into the unit.

    A refusal whose expected error declares the input view invalid or
    unfrozen is recorded as an explicit expected-negative skip for the
    view-reading invariants.  Otherwise the same evaluators run over the
    published argument snapshots and can only upgrade a skip to checked.
    """
    if pack_id not in TARGETED_ARGUMENT_PACKS or not supplementary_documents:
        return
    code = document.get('code') if isinstance(document, dict) else None
    if isinstance(code, str) and code in NEGATIVE_INPUT_CODES:
        for invariant in TARGETED_INVARIANTS:
            if statuses.get(invariant) != 'checked':
                statuses[invariant] = 'skipped_expected_negative_input'
        return
    for supplementary in supplementary_documents:
        nodes = list(iter_nodes(supplementary))
        for invariant, checker in _targeted_checkers():
            status, found = checker(pack_id, ref, nodes)
            if status == 'checked':
                statuses[invariant] = 'checked'
            findings.extend(found)


def evaluate_unit(pack_id: str, ref: str, document,
                  supplementary_documents=()) -> dict:
    """Evaluate the per-unit invariants on one resolved reference.

    ``supplementary_documents`` are the published ``arguments_ref`` inputs
    of a targeted refusal pack.  They are folded into the same unit and
    never create a new unit.

    Returns per-invariant statuses, findings, carried fields and the C4
    face observations the pack-level constancy pass needs.
    """
    nodes = list(iter_nodes(document))
    statuses = {}
    findings = []
    fields = _unit_fields(document, supplementary_documents)

    checkers = (
        (INVARIANTS[0], _check_c1),
        (INVARIANTS[1], _check_c2),
        (INVARIANTS[2], _check_c3),
        (INVARIANTS[4], _check_c5),
        (INVARIANTS[5], _check_c6),
        (INVARIANTS[6], _check_c7),
        (INVARIANTS[7], _check_c8),
    )
    for invariant, checker in checkers:
        status, found = checker(pack_id, ref, nodes)
        statuses[invariant] = status
        findings.extend(found)

    _apply_targeted_arguments(
        pack_id, ref, document, supplementary_documents, statuses, findings)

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
        'skipped_expected_negative_input',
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
            supplementary = tuple(
                resolve(ROOT, ref, documents)
                for ref in unit.supplementary_refs)
            result = evaluate_unit(
                pack['id'], unit.ref, document, supplementary)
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


STATUS_LABELS = OrderedDict((
    ('skipped_expected_negative_input', 'skip:negative'),
    ('skipped_no_complete_note_journal', 'skip:journal'),
    ('skipped_unfrozen_pre_draw', 'skip:pre-draw'),
    ('skipped_single_snapshot', 'skip:single'),
    ('class_b_undefined', 'classb'),
    ('skipped_missing_field', 'skip:missing'),
))

STATUS_COLUMNS = (
    'checked',
    'skipped_missing_field',
    'skipped_expected_negative_input',
    'skipped_no_complete_note_journal',
    'skipped_unfrozen_pre_draw',
    'skipped_single_snapshot',
    'class_b_undefined',
)


def family_cell(pack, invariant):
    """Return the family-map cell for one pack and invariant.

    ``ok`` when at least one unit checked.  Otherwise the most specific
    skip reason present, ranked negative -> journal -> pre-draw -> single
    -> missing (class B sits beside the skips).
    """
    counts = pack['status_counts'][invariant]
    if counts['checked']:
        return 'ok'
    for status, label in STATUS_LABELS.items():
        if counts[status]:
            return label
    return 'skip:missing'


def render_human_map(map_record: dict) -> str:
    """Render the committed human map from the same record as the JSON."""
    counts = map_record['counts']
    packs = map_record['packs']
    lines = []
    add = lines.append
    add('# Capital frozen-claim and shared-exposure invariant map V1 '
        '(non-normative)')
    add('')
    add('**Record:** '
        '[`CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`]'
        '(CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json) ·')
    add('**Companion index:** '
        '[`CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`]'
        '(CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) ·')
    add('**Checker:** '
        '[`reference/credit_advance_f04/'
        'test_capital_frozen_claim_invariants.py`]'
        '(../../reference/credit_advance_f04/'
        'test_capital_frozen_claim_invariants.py) ·')
    add('**Date:** %s · **Evidence class:** A2 regression over '
        'non-normative companions' % map_record['record_date'])
    add('')
    add('This is a non-normative, stdlib-only assertion map. It walks every '
        'published')
    add('reference declared by the %d merged Capital companion families and '
        'asserts only' % counts['packs'])
    add('the relations the F04 and F01–F03 contracts already state for '
        'fields a pack')
    add('actually carries. JSON-encoded `canonical_state` strings are '
        'decoded and walked')
    add('in place. It is **not** a review, an acceptance, a semantic')
    add('qualification, a product decision or an authority to expose, '
        'mutate or execute')
    add('anything.')
    add('')
    add('## Counts')
    add('')
    add('`Counts: units_total=%d units_checked=%d units_skipped=%d '
        'findings=%d class_b=%d packs=%d`'
        % (counts['units_total'], counts['units_checked'],
           counts['units_skipped'], counts['findings'],
           counts['class_b'], counts['packs']))
    add('')
    add('| Metric | Value |')
    add('|---|---:|')
    add('| Companion packs | %d |' % counts['packs'])
    add('| Published units walked (result refs + observation refs) | %d |'
        % counts['units_total'])
    add('| Units with at least one checked invariant | %d |'
        % counts['units_checked'])
    add('| Units with every applied invariant skipped | %d |'
        % counts['units_skipped'])
    add('| Findings (class C candidates) | %d |' % counts['findings'])
    add('| Class B observations | %d |' % counts['class_b'])
    add('')
    add('A unit is one published reference from the companion index (an '
        'entry')
    add('`result_ref` or an observation `ref`). A **skipped** unit carries '
        'no field')
    add('the eight assertions can read; a missing field is never counted as '
        'a pass.')
    add('')
    add('## Assertions')
    add('')
    add('| ID | Assertion | Field group | Contract |')
    add('|---|---|---|---|')
    for definition in map_record['invariants']:
        short = definition['id'].split('_', 1)[0]
        fields = ', '.join(
            '`%s`' % field for field in definition['field_group'])
        statement = definition['statement'].replace('|', '\\|')
        add('| %s | %s | %s | %s |'
            % (short, statement, fields, definition['contract_clause']))
    add('')
    add('### Per-invariant units')
    add('')
    header = '| Invariant | ' + ' | '.join(STATUS_COLUMNS) + ' |'
    add(header)
    add('|---|' + '---:|' * len(STATUS_COLUMNS))
    for definition in map_record['invariants']:
        invariant = definition['id']
        status_counts = map_record['status_counts'][invariant]
        short = invariant.split('_', 1)[0]
        cells = [str(status_counts[column]) for column in STATUS_COLUMNS]
        add('| %s | %s |' % (short, ' | '.join(cells)))
    add('')
    add('`skipped_unfrozen_pre_draw` is explicit, not a pass: an advance '
        'view before its')
    add('first accepted note (including `REJECTED`/`CANCELLED` before a '
        'draw) has no')
    add('frozen claim. `skipped_single_snapshot` means only one observation '
        'of that')
    add('claim exists in the scenario, so constancy has nothing to compare. '
        '`skipped_expected_negative_input` is an expected refusal whose '
        'declared code')
    add('says the supplied view is invalid or unfrozen; the walker never '
        'counts it as')
    add('a pass. The full section-level map, including exact per-section '
        'statuses and')
    add('per-pack status histograms, is in the JSON record.')
    add('')
    add('## Family map')
    add('')
    add('`ok` = the assertion ran on at least one unit in the pack; '
        '`skip:*` = no unit')
    add('carried the required field (or only a pre-draw/single-snapshot '
        'case). `skip:negative` = only expected-negative refusal inputs were')
    add('present. `Fields` counts the invariant-bearing field names the '
        'pack contributes.')
    add('')
    add('| # | Family | Units | Checked | Skipped | Fields | '
        + ' | '.join(definition['id'].split('_', 1)[0]
                     for definition in map_record['invariants']) + ' |')
    add('|---:|---|---:|---:|---:|---|'
        + '---|' * len(map_record['invariants']))
    for position, pack in enumerate(packs, start=1):
        cells = [family_cell(pack, definition['id'])
                 for definition in map_record['invariants']]
        add('| %d | `%s` | %d | %d | %d | %d | %s |'
            % (position, pack['id'], pack['counts']['units'],
               pack['counts']['checked'], pack['counts']['skipped'],
               len(pack['fields']), ' | '.join(cells)))
    add('')
    add('## Class B and class C observations')
    add('')
    class_b = map_record['classBObservations']
    findings = map_record['findings']
    if findings or class_b:
        add('Class C findings: %d; class B observations: %d. '
            'See the JSON record.' % (len(findings), len(class_b)))
    else:
        add('No contract-stated relation was violated in this walk and no '
            'field')
        add('semantics were found undefined for a carried shape. The class '
            'B registry')
        add('in the JSON record is empty, so '
            '`docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` gains no')
        add('row. A future mismatch is recorded with its date, exact pack '
            'id, published')
        add('reference and node pointer, and left unfixed; it is never '
            'patched by editing a')
        add('fixture or a contract.')
    add('')
    add('## Limitation note (one page)')
    add('')
    add('- **What a pass means.** A pass says a published mock envelope '
        'satisfies the')
    add('  named F04/F01–F03 relation at the pointer walked. It says '
        'nothing about')
    add('  durability, bank exactly-once, chain finality, accounting '
        'treatment,')
    add('  external `kix-capital` acceptance or production readiness.')
    add('- **Only stated relations.** The walker invents no netting rule, '
        'waterfall,')
    add('  tolerance, product limit or legal responsibility. The '
        'shared-exposure')
    add('  `limit` and each variance `tolerance` are the caller-supplied '
        'synthetic')
    add('  literals already in the report; there is no default and no '
        'product number.')
    add('  Product limits remain `UNDETERMINED` with Astra.')
    add('- **Serialized state.** JSON-encoded `canonical_state` strings are '
        'decoded')
    add('  and their embedded claim and obligation views are walked; a '
        'string that')
    add('  does not parse stays opaque and is never counted as a pass. '
        '`state_digest`')
    add('  values remain opaque; they are hashes, not claim views.')
    add('- **Scenario scope.** C4 compares one claim id inside one scenario')
    add('  (`scenario_id`/`case_id`). Two independent self-contained '
        'comparisons may')
    add('  reuse a claim label with different faces; that is not one frozen '
        'claim')
    add('  revalued.')
    add('- **Pre-draw views.** An advance view before its first accepted '
        'note')
    add('  (including a pre-draw `REJECTED`/`CANCELLED`) reports')
    add('  `snapshot_frozen: false` and is recorded '
        '`skipped_unfrozen_pre_draw`. It is')
    add('  not a frozen claim and is not counted as a pass.')
    add('- **Expected-negative refusals.** A refusal whose expected error '
        'declares')
    add('  `VIEW_INVALID` or `VIEW_NOT_FROZEN` is recorded as')
    add('  `skipped_expected_negative_input`, never as a pass.')
    add('- **No external effects.** No real funds, real PG/bank/KYC call, '
        'public')
    add('  endpoint, Sui testnet/mainnet, storage engine or production '
        'runtime is')
    add('  touched. No fixture, contract, index, SDK or policy byte is '
        'edited.')
    add('- **Evidence boundary.** Class A2 regression over non-normative '
        'companions.')
    add('  Non-author exact-head review and the exact-head KTX/KIX CI runs '
        'remain')
    add('  separate delivery gates.')
    add('')
    return '\n'.join(lines)


def current_report(root: Path = ROOT) -> tuple:
    index = load_index(root)
    documents = load_documents(index, root)
    return index, documents, build_report(index, documents)


def write_map(path: Path = None, human_path: Path = None) -> tuple:
    """Write the JSON map and its human mirror from the current fixtures."""
    target = Path(path) if path is not None else ROOT / MAP_PATH
    human_target = (Path(human_path) if human_path is not None
                    else ROOT / MAP_MD_PATH)
    _, _, report = current_report()
    map_record = build_map(report)
    target.write_text(render_map(map_record), encoding='utf-8')
    human_target.write_text(render_human_map(map_record), encoding='utf-8')
    return target, human_target


if __name__ == '__main__':
    written = write_map()
    print('wrote %s' % ' and '.join(str(path) for path in written))
