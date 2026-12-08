"""Stdlib-only cross-pack exposure-mutation provenance walker (I1-I5).

This module walks the published references declared by
``docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json``, decodes
JSON-encoded ``canonical_state`` strings in place, and asserts five
provenance invariants that are separate from the merged C1-C8 frozen-claim
invariants:

* I1 ``outstanding_exposure`` changes only across an accepted, non-duplicate
  ``draw``, ``repay`` or ``close`` step in the same scenario; each carried
  amount is a non-bool int in ``0..10**12`` (F04 §7.1, §7.2, §7.9).
* I2 ``repaid_exposure`` is monotone non-decreasing across consecutive
  checkpoints in the same scenario and increases only on an accepted,
  non-duplicate ``repay`` step; each carried amount is a non-bool int in
  ``0..10**12`` (F04 §7.1, §7.2, §7.9).
* I3 refund acceptance/movement/binding, payout/effect, distribution and
  reconcile/restore observations leave ``outstanding_exposure`` and
  ``repaid_exposure`` equal to the preceding checkpoint for the same
  ``advance_id`` in the same scenario (F04 §7.9, §7.11, §7.12;
  SETTLEMENT_DISTRIBUTION_F01_F03 §4-§5, §9.2).
* I4 those observations leave frozen ``open_face`` and ``reserved_open``
  equal to the preceding checkpoint for the same ``claim_id`` in the same
  scenario (F04 §7.9, §7.11, §7.12; SETTLEMENT_DISTRIBUTION_F01_F03 §4-§5,
  §9.2).
* I5 a unit missing a required exposure/face field, identifier, preceding
  checkpoint, observation pair or explicit step classification is skipped
  explicitly with a named reason and never counted as a pass (AGENTS.md §7,
  §8).

Read-only helpers (``resolve``, ``iter_nodes``, ``load_index``,
``load_documents``, ``git_blob_sha``, ``unit_refs``) are reused from
``capital_frozen_claim_invariant_support`` without re-running C1-C8.

Historical command receipts carrying ``duplicate: true`` (or ``applied:
null`` under duplicate replay, F04 §7.3) are excluded from the current-state
timeline.  This is a non-normative assertion map; it invents no netting
rule, tolerance, product limit or exposure rule, edits no fixture or
contract, and keeps every ``UNDETERMINED`` value with its existing owner.
"""

from __future__ import annotations

import hashlib
import json
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path

from capital_frozen_claim_invariant_support import (
    INDEX_GIT_BLOB,
    INDEX_PATH,
    INDEX_SHA256,
    LOCKED_KERNEL_BLOBS,
    MAX_CANONICAL_DEPTH,
    MONEY_MAX,
    ROOT,
    Finding,
    git_blob_sha,
    iter_nodes,
    load_documents,
    load_index,
    resolve,
    unit_refs,
)

MAP_PATH = 'docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json'
MAP_MD_PATH = 'docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md'
RECORD_SCHEMA = 'kix-capital-exposure-mutation-provenance-map/1'
RECORD_KIND = 'NON_NORMATIVE_ASSERTION_MAP'
RECORD_DATE = '2026-12-08'
TASK = 'plan-capital-exposure-mutation-provenance'

CONTRACTS = (
    {
        'path': 'docs/contracts/CREDIT_ADVANCE_F04.md',
        'sha256': (
            'e262f185a251a97d3387f2d39df9939c2f51bc589e5251515cb009a621fc5d6a'
        ),
        'gitBlob': 'ba7ec8c78f35cea4ca4e99962b7e3fd2d3303b91',
        'sections': ['2', '7.1', '7.2', '7.3', '7.4', '7.9', '7.11', '7.12'],
    },
    {
        'path': 'docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md',
        'sha256': (
            '5c783a3f74985aa3c9bdda89163a1cef02aa41816d3a319b6ef8752aab6f0ff3'
        ),
        'gitBlob': '910e4464295c41edf10669272b45047a50483941',
        'sections': ['4', '5', '9.2'],
    },
)

INVARIANTS = (
    'I1_exposure_only_on_credit_transition',
    'I2_repaid_monotone_on_repayment',
    'I3_observation_leaves_exposure_unchanged',
    'I4_frozen_face_unchanged_on_observation',
    'I5_required_fields_explicit',
)

INVARIANT_DEFINITIONS = (
    {
        'id': 'I1_exposure_only_on_credit_transition',
        'statement': (
            'outstanding_exposure changes only across an accepted, '
            'non-duplicate draw, repay or close step in the same scenario; '
            'each carried amount is a non-bool int in 0..10**12.'
        ),
        'field_group': ['advance_id', 'outstanding_exposure'],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.1, §7.2, §7.9',
    },
    {
        'id': 'I2_repaid_monotone_on_repayment',
        'statement': (
            'repaid_exposure is monotone non-decreasing across consecutive '
            'checkpoints in the same scenario and increases only on an '
            'accepted, non-duplicate repay step; each carried amount is a '
            'non-bool int in 0..10**12.'
        ),
        'field_group': ['advance_id', 'repaid_exposure'],
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.1, §7.2, §7.9',
    },
    {
        'id': 'I3_observation_leaves_exposure_unchanged',
        'statement': (
            'Refund acceptance/movement, payout/effect, distribution and '
            'reconcile/restore observations leave outstanding_exposure and '
            'repaid_exposure equal to the preceding checkpoint for the same '
            'advance_id in the same scenario.'
        ),
        'field_group': [
            'advance_id', 'outstanding_exposure', 'repaid_exposure',
        ],
        'contract_clause': (
            'CREDIT_ADVANCE_F04.md §7.9, §7.11, §7.12; '
            'SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5, §9.2'
        ),
    },
    {
        'id': 'I4_frozen_face_unchanged_on_observation',
        'statement': (
            'Refund acceptance/movement, payout/effect, distribution and '
            'reconcile/restore observations leave frozen open_face and '
            'reserved_open equal to the preceding checkpoint for the same '
            'claim_id in the same scenario.'
        ),
        'field_group': ['claim_id', 'open_face', 'reserved_open'],
        'contract_clause': (
            'CREDIT_ADVANCE_F04.md §7.9, §7.11, §7.12; '
            'SETTLEMENT_DISTRIBUTION_F01_F03.md §4-§5, §9.2'
        ),
    },
    {
        'id': 'I5_required_fields_explicit',
        'statement': (
            'A unit missing a required exposure/face field, identifier, '
            'preceding checkpoint, observation pair or explicit step '
            'classification is skipped explicitly with a named reason and '
            'never counted as a pass.'
        ),
        'field_group': [
            'advance_id', 'claim_id', 'outstanding_exposure',
            'repaid_exposure', 'open_face', 'reserved_open',
        ],
        'contract_clause': 'AGENTS.md §7, §8',
    },
)

STATUSES = (
    'checked',
    'skipped_missing_field',
    'skipped_missing_identifier',
    'skipped_no_preceding_checkpoint',
    'skipped_no_observation_pair',
    'skipped_unclassified_step',
    'skipped_duplicate_checkpoint',
    'class_b_undefined',
)

STATUS_COLUMNS = STATUSES

# Precedence when summarizing non-checked statuses for I5, sections or packs.
SKIP_RANK = (
    'class_b_undefined',
    'skipped_unclassified_step',
    'skipped_no_observation_pair',
    'skipped_no_preceding_checkpoint',
    'skipped_missing_identifier',
    'skipped_duplicate_checkpoint',
    'skipped_missing_field',
)

STATUS_LABELS = OrderedDict((
    ('class_b_undefined', 'classb'),
    ('skipped_unclassified_step', 'skip:unclass'),
    ('skipped_no_observation_pair', 'skip:no-obs'),
    ('skipped_no_preceding_checkpoint', 'skip:no-prev'),
    ('skipped_missing_identifier', 'skip:no-id'),
    ('skipped_duplicate_checkpoint', 'skip:dup'),
    ('skipped_missing_field', 'skip:missing'),
))

# Frozen classification token sets.  Any token outside these sets becomes
# ``skipped_unclassified_step`` rather than being guessed or passed.
EXPOSURE_MUTATION_OPS = frozenset({'draw', 'repay', 'close'})
REPAY_OPS = frozenset({'repay'})

CREDIT_NON_MUTATION_OPS = frozenset({
    'offer',
    'approve',
    'bind_settlement',
    'bind',
    'reject',
    'cancel',
    'default',
    'view',
    'view_claim',
    'drawn',
    'frozen',
    'initial_snapshot',
})

SETTLEMENT_NON_MUTATION_OPS = frozenset({
    'initiate',
    'authorize',
    'capture',
    'commit',
    'observe_statement',
    'settle_group',
    'create',
    'capture_confirm',
    'settle',
})

SETTLEMENT_NON_OBS_CASE_IDS = frozenset({
    'token_settlement_refused',
    'free_settlement_refused',
})

OBSERVATION_OPS = frozenset({
    'bind_refund',
    'observe_mock_cancel_acceptance',
    'refund_lines',
    'distribute',
    'reconcile',
    'restore_checks',
})

OBSERVATION_STEP_TOKENS = frozenset({
    # economics_credit_consumer step ids
    'refund',
    'after_refund',
    'distribute',
    'after_distribute',
    'accept',
    'after_accept',
    # checkpoint pack step ids (payout/effect, refund acceptance/movement,
    # distribution)
    'distributed',
    'completed',
    'prepared',
    'sent',
    'STATUS',
    'FUNDS',
    'FENCED_FAILURE',
    'refund_intent',
    'refund_bound',
    'status_4000',
    'funds_4000',
    'status_10000',
    'funds_6000',
    'funds_first',
    'funds_reused',
    'funds_distinct',
    'funds_over',
    'organizer_prepared',
    'organizer_sent',
    'organizer_status',
    'organizer_funds',
    'platform_prepared',
    'platform_sent',
    'platform_status',
    'platform_funds_reused',
    'platform_funds_distinct',
})

# Historical receipt/journal subtrees excluded from current-state snapshots
# (F04 §7.3).  ``canonical_state`` is still decoded and its ``cases`` list is
# walked in place while ``canonical_state.journal`` stays excluded.
EXCLUDED_SUBTREE_KEYS = frozenset({
    'receipt',
    'credit_receipts',
    'draw_receipt',
    'draw_receipts',
    'accepted_replays',
    'draw_replay',
    'journal',
    'history',
    'settlement_journal',
    'credit_journal',
    'prior_results',
    'offer_result',
    'approve_result',
    'bind_result',
})

PROVENANCE_FIELDS = frozenset({
    'advance_id',
    'claim_id',
    'outstanding_exposure',
    'repaid_exposure',
    'drawn_exposure',
    'open_face',
    'reserved_open',
    'snapshot_frozen',
    'canonical_state',
})

CLASS_B_REQUIRED_KEYS = (
    'date',
    'pack_id',
    'ref',
    'node_pointer',
    'contract_clause',
    'owner',
    'detail',
)

LIMITATIONS = [
    'Non-normative assertion map only; it is not a review, acceptance, '
    'grade, semantic qualification or exposure authorization.',
    'This walker asserts only I1-I5 exposure-mutation provenance over the '
    'published companion references without re-running C1-C8.',
    'The walker invents no netting rule, waterfall, tolerance, product '
    'limit, repayment term, legal responsibility or new protocol command.',
    'Product limits and tolerance remain UNDETERMINED with Astra; legal '
    'debtor identity and responsibility remain UNDETERMINED with User/legal; '
    'external kix-capital acceptance remains UNVERIFIED.',
    'Refund, payout, distribution and reconciliation components remain '
    'NOT_BOUND with repair=NONE where the existing contracts say so.',
    'Historical receipts with duplicate=true or applied=null (F04 §7.3) are '
    'excluded from the current-state timeline; consecutive checkpoints come '
    'from current-state snapshots and decoded canonical_state nodes.',
    'JSON-encoded canonical_state strings are decoded and walked in place; '
    'strings that fail to parse stay opaque and are never counted as passes.',
    'A unit missing required fields, identifiers, a preceding checkpoint, an '
    'observation pair or an explicit step classification is recorded with a '
    'named skipped_* status and never counted as a pass.',
    'Credits, settlement obligations, frozen faces and exposures are mock '
    'observations.  No real funds, real PG/bank/KYC call, public endpoint, '
    'Sui testnet/mainnet, storage engine or production runtime is used.',
    'A pass does not establish durability, bank exactly-once, chain '
    'finality, external kix-capital acceptance or production readiness.',
]


@dataclass(frozen=True)
class ClassBObservation:
    date: str
    pack_id: str
    ref: str
    node_pointer: str
    contract_clause: str
    owner: str
    detail: str

    def as_record(self) -> dict:
        return {
            'date': self.date,
            'pack_id': self.pack_id,
            'ref': self.ref,
            'node_pointer': self.node_pointer,
            'contract_clause': self.contract_clause,
            'owner': self.owner,
            'detail': self.detail,
        }


@dataclass(frozen=True)
class AdvanceSample:
    pointer: str
    advance_id: str
    has_outstanding: bool
    outstanding_exposure: object
    has_repaid: bool
    repaid_exposure: object


@dataclass(frozen=True)
class ClaimSample:
    pointer: str
    claim_id: str
    has_open_face: bool
    open_face: object
    has_reserved_open: bool
    reserved_open: object


@dataclass(frozen=True)
class Snapshot:
    advances: tuple
    claims: tuple
    unidentified_exposure: tuple
    unidentified_face: tuple
    fields: frozenset


def _is_int(value) -> bool:
    return type(value) is int


def _valid_money(value) -> bool:
    return _is_int(value) and 0 <= value <= MONEY_MAX


def _escape_token(token: str) -> str:
    return token.replace('~', '~0').replace('/', '~1')


def _finding(pack_id, ref, node_pointer, invariant, detail) -> Finding:
    return Finding(
        pack_id=pack_id,
        ref=ref,
        node_pointer=node_pointer,
        invariant=invariant,
        detail=detail,
    )


def validate_class_b_record(record) -> list:
    """Validate required fields of one serialized class B observation."""
    errors = []
    if not isinstance(record, dict):
        return ['class B observation is not an object']
    for key in CLASS_B_REQUIRED_KEYS:
        value = record.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append('class B observation missing or empty %s' % key)
    return errors


def _iter_current_nodes(value, pointer='', depth=0):
    """Yield ``(pointer, dict)`` for current-state nodes, decoding canonical_state.

    Historical receipt/journal subtrees and dicts marked ``duplicate: true``
    (or ``applied: null`` alongside ``duplicate: true``) are excluded so
    historical responses (F04 §7.3) never enter the timeline.
    """
    if isinstance(value, dict):
        if value.get('duplicate') is True:
            return
        if 'duplicate' in value and 'applied' in value and value['applied'] is None:
            return
        yield pointer, value
        for key, child in value.items():
            if key in EXCLUDED_SUBTREE_KEYS:
                continue
            segment = pointer + '/' + _escape_token(key)
            if key == 'canonical_state' and isinstance(child, str):
                if depth < MAX_CANONICAL_DEPTH:
                    try:
                        decoded = json.loads(child)
                    except (TypeError, ValueError):
                        decoded = None
                    if isinstance(decoded, (dict, list)):
                        yield from _iter_current_nodes(
                            decoded, segment, depth + 1)
                continue
            yield from _iter_current_nodes(child, segment, depth)
    elif isinstance(value, list):
        for position, child in enumerate(value):
            yield from _iter_current_nodes(
                child, pointer + '/' + str(position), depth)


def extract_snapshot(value, prefix='') -> Snapshot:
    """Extract current-state advance/claim samples and provenance fields."""
    advances = []
    claims = []
    unidentified_exposure = []
    unidentified_face = []
    fields = set()

    for pointer, node in _iter_current_nodes(value, prefix):
        has_out = 'outstanding_exposure' in node
        has_rep = 'repaid_exposure' in node
        has_of = 'open_face' in node
        has_ro = 'reserved_open' in node

        if has_out:
            fields.add('outstanding_exposure')
        if has_rep:
            fields.add('repaid_exposure')
        if 'drawn_exposure' in node:
            fields.add('drawn_exposure')
        if has_of:
            fields.add('open_face')
        if has_ro:
            fields.add('reserved_open')
        if 'snapshot_frozen' in node:
            fields.add('snapshot_frozen')
        if isinstance(node.get('advance_id'), str) and node['advance_id']:
            fields.add('advance_id')
        if isinstance(node.get('claim_id'), str) and node['claim_id']:
            fields.add('claim_id')
        if '/canonical_state' in pointer:
            fields.add('canonical_state')

        if has_out or has_rep:
            advance_id = node.get('advance_id')
            if isinstance(advance_id, str) and advance_id:
                advances.append(AdvanceSample(
                    pointer=pointer,
                    advance_id=advance_id,
                    has_outstanding=has_out,
                    outstanding_exposure=node.get('outstanding_exposure'),
                    has_repaid=has_rep,
                    repaid_exposure=node.get('repaid_exposure'),
                ))
            else:
                unidentified_exposure.append((pointer, has_out, has_rep))

        if has_of or has_ro:
            claim_id = node.get('claim_id')
            is_advance_scope = 'advance_id' in node and 'phase' in node
            if is_advance_scope:
                frozen = node.get('snapshot_frozen') is True
            else:
                frozen = node.get('snapshot_frozen') is not False
            if isinstance(claim_id, str) and claim_id:
                if frozen:
                    claims.append(ClaimSample(
                        pointer=pointer,
                        claim_id=claim_id,
                        has_open_face=has_of,
                        open_face=node.get('open_face'),
                        has_reserved_open=has_ro,
                        reserved_open=node.get('reserved_open'),
                    ))
            else:
                unidentified_face.append((pointer, has_of, has_ro))

    # Also record canonical_state presence using the shared iter_nodes helper
    # whenever a decoded canonical_state node exists on this subtree.
    if 'canonical_state' not in fields:
        for pointer, _ in iter_nodes(value, prefix):
            if '/canonical_state' in pointer:
                fields.add('canonical_state')
                break

    return Snapshot(
        advances=tuple(advances),
        claims=tuple(claims),
        unidentified_exposure=tuple(unidentified_exposure),
        unidentified_face=tuple(unidentified_face),
        fields=frozenset(fields),
    )


def classify_step(token, accepted: bool, duplicate: bool) -> tuple:
    """Classify an explicit operation/step token without guessing."""
    if not isinstance(token, str) or not token:
        return 'unclassified', token
    if token in OBSERVATION_OPS or token in OBSERVATION_STEP_TOKENS:
        return 'observation', token
    if token in EXPOSURE_MUTATION_OPS:
        if accepted and not duplicate:
            return 'credit_mutation', token
        return 'credit_non_mutation', token
    if token in CREDIT_NON_MUTATION_OPS:
        return 'credit_non_mutation', token
    if token in SETTLEMENT_NON_MUTATION_OPS:
        return 'settlement_non_mutation', token
    return 'unclassified', token


def _most_specific_skip(statuses) -> str:
    present = set(statuses)
    for candidate in SKIP_RANK:
        if candidate in present:
            return candidate
    return 'skipped_missing_field'


def _empty_statuses(status: str = 'skipped_missing_field') -> dict:
    return {invariant: status for invariant in INVARIANTS}


def _duplicate_checkpoint_statuses(snapshot: Snapshot) -> dict:
    """Assign skipped_duplicate_checkpoint only on invariants carried here."""
    has_out = (any(sample.has_outstanding for sample in snapshot.advances)
               or any(item[1] for item in snapshot.unidentified_exposure))
    has_rep = (any(sample.has_repaid for sample in snapshot.advances)
               or any(item[2] for item in snapshot.unidentified_exposure))
    has_both_exp = (
        any(sample.has_outstanding and sample.has_repaid
            for sample in snapshot.advances)
        or any(item[1] and item[2] for item in snapshot.unidentified_exposure))
    has_face = (
        any(sample.has_open_face and sample.has_reserved_open
            for sample in snapshot.claims)
        or any(item[1] and item[2] for item in snapshot.unidentified_face))

    statuses = {
        INVARIANTS[0]: (
            'skipped_duplicate_checkpoint' if has_out
            else 'skipped_missing_field'),
        INVARIANTS[1]: (
            'skipped_duplicate_checkpoint' if has_rep
            else 'skipped_missing_field'),
        INVARIANTS[2]: (
            'skipped_duplicate_checkpoint' if has_both_exp
            else 'skipped_missing_field'),
        INVARIANTS[3]: (
            'skipped_duplicate_checkpoint' if has_face
            else 'skipped_missing_field'),
    }
    statuses[INVARIANTS[4]] = _most_specific_skip(statuses.values())
    return statuses


def _update_timeline(prev_advances: dict, prev_claims: dict,
                     snapshot: Snapshot) -> None:
    grouped_advances = OrderedDict()
    for sample in snapshot.advances:
        grouped_advances.setdefault(sample.advance_id, []).append(sample)
    for advance_id, rows in grouped_advances.items():
        prev_advances[advance_id] = tuple(rows)

    grouped_claims = OrderedDict()
    for sample in snapshot.claims:
        grouped_claims.setdefault(sample.claim_id, []).append(sample)
    for claim_id, rows in grouped_claims.items():
        prev_claims[claim_id] = tuple(rows)


def evaluate_transition(pack_id: str, ref: str, prev_advances: dict,
                        prev_claims: dict, curr: Snapshot,
                        step_class: str, step_op) -> tuple:
    """Evaluate I1-I5 on one checkpoint transition pair ``(prev -> curr)``."""
    findings = []
    statuses = {}

    if step_class == 'unclassified':
        has_out = (any(s.has_outstanding for s in curr.advances)
                   or any(item[1] for item in curr.unidentified_exposure))
        has_rep = (any(s.has_repaid for s in curr.advances)
                   or any(item[2] for item in curr.unidentified_exposure))
        has_both = (any(s.has_outstanding and s.has_repaid
                        for s in curr.advances)
                    or any(item[1] and item[2]
                           for item in curr.unidentified_exposure))
        has_face = (any(s.has_open_face and s.has_reserved_open
                        for s in curr.claims)
                    or any(item[1] and item[2]
                           for item in curr.unidentified_face))
        statuses[INVARIANTS[0]] = (
            'skipped_unclassified_step' if has_out
            else 'skipped_missing_field')
        statuses[INVARIANTS[1]] = (
            'skipped_unclassified_step' if has_rep
            else 'skipped_missing_field')
        statuses[INVARIANTS[2]] = (
            'skipped_unclassified_step' if has_both
            else 'skipped_missing_field')
        statuses[INVARIANTS[3]] = (
            'skipped_unclassified_step' if has_face
            else 'skipped_missing_field')
        statuses[INVARIANTS[4]] = _most_specific_skip(statuses.values())
        return statuses, findings

    # I1: outstanding_exposure changes only across accepted draw/repay/close.
    out_curr = [sample for sample in curr.advances if sample.has_outstanding]
    if not out_curr:
        statuses[INVARIANTS[0]] = (
            'skipped_missing_identifier'
            if any(item[1] for item in curr.unidentified_exposure)
            else 'skipped_missing_field')
    else:
        matched = [
            sample for sample in out_curr
            if sample.advance_id in prev_advances
            and any(prev.has_outstanding
                    for prev in prev_advances[sample.advance_id])
        ]
        if not matched:
            statuses[INVARIANTS[0]] = 'skipped_no_preceding_checkpoint'
        else:
            statuses[INVARIANTS[0]] = 'checked'
            for sample in matched:
                for prev in prev_advances[sample.advance_id]:
                    if not prev.has_outstanding:
                        continue
                    before = prev.outstanding_exposure
                    after = sample.outstanding_exposure
                    if not _valid_money(before) or not _valid_money(after):
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[0],
                            'I1 outstanding_exposure is not a valid int in '
                            '0..10**12 for %s: %r -> %r'
                            % (sample.advance_id, before, after)))
                        continue
                    if after != before and not (
                            step_class == 'credit_mutation'
                            and step_op in EXPOSURE_MUTATION_OPS):
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[0],
                            'I1 advance %s outstanding_exposure changed '
                            '%d -> %d on %s (%r)'
                            % (sample.advance_id, before, after,
                               step_class, step_op)))

    # I2: repaid_exposure is monotone and increases only on accepted repay.
    rep_curr = [sample for sample in curr.advances if sample.has_repaid]
    if not rep_curr:
        statuses[INVARIANTS[1]] = (
            'skipped_missing_identifier'
            if any(item[2] for item in curr.unidentified_exposure)
            else 'skipped_missing_field')
    else:
        matched = [
            sample for sample in rep_curr
            if sample.advance_id in prev_advances
            and any(prev.has_repaid
                    for prev in prev_advances[sample.advance_id])
        ]
        if not matched:
            statuses[INVARIANTS[1]] = 'skipped_no_preceding_checkpoint'
        else:
            statuses[INVARIANTS[1]] = 'checked'
            for sample in matched:
                for prev in prev_advances[sample.advance_id]:
                    if not prev.has_repaid:
                        continue
                    before = prev.repaid_exposure
                    after = sample.repaid_exposure
                    if not _valid_money(before) or not _valid_money(after):
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[1],
                            'I2 repaid_exposure is not a valid int in '
                            '0..10**12 for %s: %r -> %r'
                            % (sample.advance_id, before, after)))
                        continue
                    if after < before:
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[1],
                            'I2 advance %s repaid_exposure decreased '
                            '%d -> %d on %s (%r)'
                            % (sample.advance_id, before, after,
                               step_class, step_op)))
                    elif after > before and not (
                            step_class == 'credit_mutation'
                            and step_op in REPAY_OPS):
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[1],
                            'I2 advance %s repaid_exposure increased '
                            '%d -> %d outside accepted repay (%s / %r)'
                            % (sample.advance_id, before, after,
                               step_class, step_op)))

    # I3: observations leave outstanding_exposure and repaid_exposure equal.
    both_curr = [
        sample for sample in curr.advances
        if sample.has_outstanding and sample.has_repaid
    ]
    if not both_curr:
        statuses[INVARIANTS[2]] = (
            'skipped_missing_identifier'
            if any(item[1] and item[2] for item in curr.unidentified_exposure)
            else 'skipped_missing_field')
    else:
        matched = [
            sample for sample in both_curr
            if sample.advance_id in prev_advances
            and any(prev.has_outstanding and prev.has_repaid
                    for prev in prev_advances[sample.advance_id])
        ]
        if not matched:
            statuses[INVARIANTS[2]] = 'skipped_no_preceding_checkpoint'
        elif step_class != 'observation':
            statuses[INVARIANTS[2]] = 'skipped_no_observation_pair'
        else:
            statuses[INVARIANTS[2]] = 'checked'
            for sample in matched:
                for prev in prev_advances[sample.advance_id]:
                    if not (prev.has_outstanding and prev.has_repaid):
                        continue
                    po = prev.outstanding_exposure
                    co = sample.outstanding_exposure
                    pr = prev.repaid_exposure
                    cr = sample.repaid_exposure
                    if any(not _valid_money(v) for v in (po, co, pr, cr)):
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[2],
                            'I3 observation exposure amount is not a valid '
                            'int in 0..10**12 for %s: (%r, %r) -> (%r, %r)'
                            % (sample.advance_id, po, pr, co, cr)))
                        continue
                    if co != po or cr != pr:
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[2],
                            'I3 observation %r mutated advance %s exposure '
                            '(outstanding=%d, repaid=%d) -> '
                            '(outstanding=%d, repaid=%d)'
                            % (step_op, sample.advance_id, po, pr, co, cr)))

    # I4: observations leave frozen open_face and reserved_open equal.
    face_curr = [
        sample for sample in curr.claims
        if sample.has_open_face and sample.has_reserved_open
    ]
    if not face_curr:
        statuses[INVARIANTS[3]] = (
            'skipped_missing_identifier'
            if any(item[1] and item[2] for item in curr.unidentified_face)
            else 'skipped_missing_field')
    else:
        matched = [
            sample for sample in face_curr
            if sample.claim_id in prev_claims
            and any(prev.has_open_face and prev.has_reserved_open
                    for prev in prev_claims[sample.claim_id])
        ]
        if not matched:
            statuses[INVARIANTS[3]] = 'skipped_no_preceding_checkpoint'
        elif step_class != 'observation':
            statuses[INVARIANTS[3]] = 'skipped_no_observation_pair'
        else:
            statuses[INVARIANTS[3]] = 'checked'
            for sample in matched:
                for prev in prev_claims[sample.claim_id]:
                    if not (prev.has_open_face and prev.has_reserved_open):
                        continue
                    pof = prev.open_face
                    cof = sample.open_face
                    pro = prev.reserved_open
                    cro = sample.reserved_open
                    if any(not _valid_money(v) for v in (pof, cof, pro, cro)):
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[3],
                            'I4 observation frozen-face amount is not a valid '
                            'int in 0..10**12 for %s: (%r, %r) -> (%r, %r)'
                            % (sample.claim_id, pof, pro, cof, cro)))
                        continue
                    if cof != pof or cro != pro:
                        findings.append(_finding(
                            pack_id, ref, sample.pointer, INVARIANTS[3],
                            'I4 observation %r mutated frozen claim %s '
                            '(open_face=%d, reserved_open=%d) -> '
                            '(open_face=%d, reserved_open=%d)'
                            % (step_op, sample.claim_id, pof, pro, cof, cro)))

    # I5: explicit required-field discipline (never counts a skipped unit as
    # a pass; confirms every checked invariant actually carried its fields).
    if any(statuses[inv] == 'checked' for inv in INVARIANTS[:4]):
        statuses[INVARIANTS[4]] = 'checked'
        required_checks = (
            (INVARIANTS[0], bool(out_curr)),
            (INVARIANTS[1], bool(rep_curr)),
            (INVARIANTS[2], bool(both_curr)),
            (INVARIANTS[3], bool(face_curr)),
        )
        for invariant, present in required_checks:
            if statuses[invariant] == 'checked' and not present:
                findings.append(_finding(
                    pack_id, ref, '', INVARIANTS[4],
                    'I5 %s marked checked without required fields'
                    % invariant))
    else:
        statuses[INVARIANTS[4]] = _most_specific_skip(statuses.values())

    return statuses, findings


def _merge_checkpoint_statuses(status_list: list) -> dict:
    """Merge per-step statuses for one multi-checkpoint entry unit.

    If any checkpoint in the sequence is unclassified, preserve that explicit
    unclassified status on any invariant that did not run on another
    classified checkpoint; otherwise rank ``checked`` first, then
    ``SKIP_RANK``.
    """
    if not status_list:
        return _empty_statuses('skipped_no_preceding_checkpoint')
    merged = {}
    for invariant in INVARIANTS[:4]:
        values = {item[invariant] for item in status_list}
        if 'checked' in values:
            merged[invariant] = 'checked'
        else:
            merged[invariant] = _most_specific_skip(values)
    if any(merged[inv] == 'checked' for inv in INVARIANTS[:4]):
        merged[INVARIANTS[4]] = 'checked'
    else:
        merged[INVARIANTS[4]] = _most_specific_skip(merged.values())
    return merged


def _aggregate_section_status(statuses) -> str:
    ranked = set(statuses)
    if 'checked' in ranked:
        return 'checked'
    return _most_specific_skip(ranked)


def _evaluate_pack(pack: dict, position: int, documents: dict,
                   root: Path = ROOT) -> dict:
    pack_id = pack['id']
    shape = pack['shape']
    entries = pack.get('entries', [])
    observations = pack.get('observations') or []
    units = unit_refs(pack)

    unit_statuses = {}
    unit_fields = {}
    pack_findings = []
    pack_class_b = []
    consumed_obs_refs = set()

    def record(ref, statuses, fields):
        unit_statuses[ref] = statuses
        unit_fields[ref] = set(fields)

    if shape == 'setup_and_history':
        step_obs = {}
        init_obs = {}
        for observation in observations:
            kind = observation.get('kind')
            if kind == 'step_snapshot':
                step_obs[(observation['scenario_id'],
                          observation['step_id'])] = observation
            elif kind == 'initial_snapshot':
                init_obs[observation['scenario_id']] = observation

        scenarios = list(OrderedDict.fromkeys(
            entry['scenario_id'] for entry in entries))
        for scenario in scenarios:
            prev_advances = {}
            prev_claims = {}
            for entry in entries:
                if (entry['scenario_id'] != scenario
                        or entry.get('section') != 'setup_steps'):
                    continue
                ref = entry['result_ref']
                document = resolve(root, ref, documents)
                ok = document.get('ok') if isinstance(document, dict) else None
                duplicate = isinstance(ok, dict) and ok.get('duplicate') is True
                accepted = (
                    isinstance(ok, dict)
                    and not duplicate
                    and ok.get('applied') is not None
                )
                step_class, step_op = classify_step(
                    entry.get('operation'), accepted, duplicate)
                snapshot = extract_snapshot(document)
                statuses, found = evaluate_transition(
                    pack_id, ref, prev_advances, prev_claims, snapshot,
                    step_class, step_op)
                record(ref, statuses, snapshot.fields)
                pack_findings.extend(found)
                _update_timeline(prev_advances, prev_claims, snapshot)

            if scenario in init_obs:
                obs_ref = init_obs[scenario]['ref']
                init_doc = resolve(root, obs_ref, documents)
                init_snap = extract_snapshot(init_doc)
                statuses, found = evaluate_transition(
                    pack_id, obs_ref, prev_advances, prev_claims, init_snap,
                    'credit_non_mutation', 'initial_snapshot')
                record(obs_ref, statuses, init_snap.fields)
                pack_findings.extend(found)
                _update_timeline(prev_advances, prev_claims, init_snap)

            for entry in entries:
                if (entry['scenario_id'] != scenario
                        or entry.get('section') != 'steps'):
                    continue
                ref = entry['result_ref']
                entry_doc = resolve(root, ref, documents)
                ok = (entry_doc.get('ok')
                      if isinstance(entry_doc, dict) else None)
                duplicate = isinstance(ok, dict) and ok.get('duplicate') is True
                accepted = (
                    isinstance(ok, dict)
                    and not duplicate
                    and ok.get('applied') is not None
                )
                step_class, step_op = classify_step(
                    entry.get('operation'), accepted, duplicate)
                step_key = (scenario, entry['step_id'])
                if step_key in step_obs:
                    snap_ref = step_obs[step_key]['ref']
                    snap_doc = resolve(root, snap_ref, documents)
                    snapshot = extract_snapshot(snap_doc)
                    consumed_obs_refs.add(snap_ref)
                else:
                    snapshot = extract_snapshot(entry_doc)
                statuses, found = evaluate_transition(
                    pack_id, ref, prev_advances, prev_claims, snapshot,
                    step_class, step_op)
                record(ref, statuses, snapshot.fields)
                pack_findings.extend(found)
                _update_timeline(prev_advances, prev_claims, snapshot)

        for observation in observations:
            obs_ref = observation['ref']
            if obs_ref in unit_statuses:
                continue
            obs_doc = resolve(root, obs_ref, documents)
            if obs_ref in consumed_obs_refs:
                obs_snap = extract_snapshot(obs_doc)
                record(obs_ref, _duplicate_checkpoint_statuses(obs_snap),
                       obs_snap.fields)
                continue
            if (observation.get('kind') == 'restore_checks'
                    and isinstance(obs_doc, dict)
                    and isinstance(obs_doc.get('before'), dict)
                    and isinstance(obs_doc.get('after'), dict)):
                before_snap = extract_snapshot(obs_doc['before'], '/before')
                after_snap = extract_snapshot(obs_doc['after'], '/after')
                pa, pc = {}, {}
                _update_timeline(pa, pc, before_snap)
                statuses, found = evaluate_transition(
                    pack_id, obs_ref, pa, pc, after_snap,
                    'observation', 'restore_checks')
                record(obs_ref, statuses,
                       before_snap.fields | after_snap.fields)
                pack_findings.extend(found)
            else:
                obs_snap = extract_snapshot(obs_doc)
                statuses, found = evaluate_transition(
                    pack_id, obs_ref, {}, {}, obs_snap,
                    'credit_non_mutation', 'view')
                record(obs_ref, statuses, obs_snap.fields)
                pack_findings.extend(found)

    elif shape in ('ordered_steps', 'scenario_inputs'):
        scenarios = list(OrderedDict.fromkeys(
            entry['scenario_id'] for entry in entries))
        for scenario in scenarios:
            prev_advances = {}
            prev_claims = {}
            pending_observation = None
            for entry in entries:
                if entry['scenario_id'] != scenario:
                    continue
                ref = entry['result_ref']
                document = resolve(root, ref, documents)
                ok = document.get('ok') if isinstance(document, dict) else None
                is_ok = isinstance(ok, dict)
                duplicate = is_ok and ok.get('duplicate') is True
                if shape == 'ordered_steps':
                    raw_op = entry.get('operation')
                    accepted = (
                        is_ok
                        and not duplicate
                        and (ok.get('applied') is not None
                             or raw_op in ('view', 'view_claim'))
                    )
                else:
                    step_id = entry['step_id']
                    raw_op = (step_id.rsplit(':', 1)[-1]
                              if ':' in step_id else step_id)
                    if is_ok and isinstance(ok.get('applied'), str):
                        raw_op = ok['applied']
                    accepted = is_ok and not duplicate
                step_class, step_op = classify_step(
                    raw_op, accepted, duplicate)
                if step_class == 'observation' and is_ok:
                    pending_observation = step_op
                snapshot = extract_snapshot(document)
                eff_class, eff_op = step_class, step_op
                if (pending_observation is not None
                        and step_op in ('view', 'view_claim')
                        and (snapshot.advances or snapshot.claims)):
                    eff_class = 'observation'
                    eff_op = pending_observation
                statuses, found = evaluate_transition(
                    pack_id, ref, prev_advances, prev_claims, snapshot,
                    eff_class, eff_op)
                record(ref, statuses, snapshot.fields)
                pack_findings.extend(found)
                if snapshot.advances or snapshot.claims:
                    _update_timeline(prev_advances, prev_claims, snapshot)
                if step_class == 'credit_mutation':
                    pending_observation = None

    elif shape == 'self_contained_refusals':
        for entry in entries:
            ref = entry['result_ref']
            document = resolve(root, ref, documents)
            snapshot = extract_snapshot(document)
            statuses, found = evaluate_transition(
                pack_id, ref, {}, {}, snapshot,
                'credit_non_mutation', 'view')
            record(ref, statuses, snapshot.fields)
            pack_findings.extend(found)

    elif shape == 'self_contained_comparisons':
        out_path = pack['output']['path']
        out_doc = documents.get(out_path)
        if out_doc is None:
            out_doc = json.loads((Path(root) / out_path).read_text(
                encoding='utf-8'))
        evaluated_entry_refs = []
        consumed_case_prefixes = []

        for entry in entries:
            ref = entry['result_ref']
            document = resolve(root, ref, documents)
            case_doc = resolve(root, entry['input_ref'], documents)
            ok = document.get('ok') if isinstance(document, dict) else None

            # 1) Multi-checkpoint sequence under ok.checkpoints[*].
            if (isinstance(ok, dict)
                    and isinstance(ok.get('checkpoints'), list)
                    and ok['checkpoints']):
                pa, pc = {}, {}
                step_statuses = []
                fields = set()
                for idx_cp, checkpoint in enumerate(ok['checkpoints']):
                    credit_node = (checkpoint.get('credit')
                                   if isinstance(checkpoint, dict) else None)
                    cp_snap = extract_snapshot(
                        credit_node if isinstance(credit_node, dict) else {},
                        '/ok/checkpoints/%d/credit' % idx_cp)
                    fields.update(cp_snap.fields)
                    if idx_cp == 0:
                        _update_timeline(pa, pc, cp_snap)
                    else:
                        token = (checkpoint.get('step_id')
                                 if isinstance(checkpoint, dict) else None)
                        step_class, step_op = classify_step(
                            token, accepted=True, duplicate=False)
                        st, found = evaluate_transition(
                            pack_id, ref, pa, pc, cp_snap,
                            step_class, step_op)
                        step_statuses.append(st)
                        pack_findings.extend(found)
                        _update_timeline(pa, pc, cp_snap)
                record(ref, _merge_checkpoint_statuses(step_statuses), fields)
                evaluated_entry_refs.append(ref)
                continue

            # 2) Sequential drawn -> refund_bound pair inside ok (e.g.
            # capital_refund_leg_order).
            if (isinstance(ok, dict)
                    and isinstance(ok.get('drawn'), dict)
                    and isinstance(ok.get('refund_bound'), dict)):
                before_snap = extract_snapshot(
                    ok['drawn'].get('credit', {}), '/ok/drawn/credit')
                after_snap = extract_snapshot(
                    ok['refund_bound'].get('credit', {}),
                    '/ok/refund_bound/credit')
                pa, pc = {}, {}
                _update_timeline(pa, pc, before_snap)
                statuses, found = evaluate_transition(
                    pack_id, ref, pa, pc, after_snap,
                    'observation', 'refund_bound')
                record(ref, statuses, before_snap.fields | after_snap.fields)
                pack_findings.extend(found)
                evaluated_entry_refs.append(ref)
                continue

            # 3) Reconcile receipt -> post-step snapshot pair inside ok
            # (e.g. capital_shared_exposure_reconcile_completeness).
            if (isinstance(ok, dict)
                    and isinstance(ok.get('credit_receipt'), dict)
                    and isinstance(ok.get('snapshot'), dict)):
                credit_receipt = ok['credit_receipt']
                if (credit_receipt.get('duplicate') is not True
                        and credit_receipt.get('applied') == 'reconcile'):
                    before_snap = extract_snapshot(
                        credit_receipt, '/ok/credit_receipt')
                    after_snap = extract_snapshot(
                        ok['snapshot'], '/ok/snapshot')
                    pa, pc = {}, {}
                    _update_timeline(pa, pc, before_snap)
                    step_ops = [
                        step.get('operation')
                        for step in (case_doc.get('steps') or [])
                        if isinstance(step, dict)
                    ]
                    obs_op = ('bind_refund' if 'bind_refund' in step_ops
                              else 'reconcile')
                    statuses, found = evaluate_transition(
                        pack_id, ref, pa, pc, after_snap,
                        'observation', obs_op)
                    record(ref, statuses,
                           before_snap.fields | after_snap.fields)
                    pack_findings.extend(found)
                    evaluated_entry_refs.append(ref)
                    continue

            # 4) Case-level before -> after subtrees on input_ref (/cases/i).
            if (isinstance(case_doc, dict)
                    and isinstance(case_doc.get('before'), dict)
                    and isinstance(case_doc.get('after'), dict)):
                before_snap = extract_snapshot(case_doc['before'], '/before')
                after_snap = extract_snapshot(case_doc['after'], '/after')
                if ((before_snap.advances or before_snap.claims)
                        and (after_snap.advances or after_snap.claims)):
                    request = case_doc.get('request')
                    raw_op = (request.get('operation')
                              if isinstance(request, dict) else None)
                    if (raw_op is None
                            and isinstance(ok, dict)
                            and isinstance(ok.get('applied'), str)):
                        raw_op = ok['applied']
                    if (raw_op is None
                            and isinstance(out_doc, dict)
                            and isinstance(out_doc.get('draw_step'), dict)):
                        raw_op = out_doc['draw_step'].get('operation')
                    if (raw_op is None
                            and case_doc.get('case_id')
                            in SETTLEMENT_NON_OBS_CASE_IDS):
                        raw_op = 'settle_group'
                    duplicate = (
                        isinstance(ok, dict) and ok.get('duplicate') is True)
                    accepted = isinstance(ok, dict) and not duplicate
                    step_class, step_op = classify_step(
                        raw_op, accepted, duplicate)
                    pa, pc = {}, {}
                    _update_timeline(pa, pc, before_snap)
                    statuses, found = evaluate_transition(
                        pack_id, ref, pa, pc, after_snap,
                        step_class, step_op)
                    record(ref, statuses,
                           before_snap.fields | after_snap.fields)
                    pack_findings.extend(found)
                    consumed_case_prefixes.append(entry['input_ref'])
                    continue

            # 5) Single-checkpoint comparison entry (no preceding checkpoint).
            snapshot = extract_snapshot(document)
            statuses, found = evaluate_transition(
                pack_id, ref, {}, {}, snapshot,
                'credit_non_mutation', 'view')
            record(ref, statuses, snapshot.fields)
            pack_findings.extend(found)
            if snapshot.advances or snapshot.claims:
                evaluated_entry_refs.append(ref)
                consumed_case_prefixes.append(entry['input_ref'] + '/after')

        for observation in observations:
            obs_ref = observation['ref']
            obs_doc = resolve(root, obs_ref, documents)
            obs_snap = extract_snapshot(obs_doc)
            is_descendant = any(
                obs_ref == parent or obs_ref.startswith(parent + '/')
                for parent in evaluated_entry_refs)
            is_consumed_case = any(
                obs_ref == prefix or obs_ref.startswith(prefix + '/')
                for prefix in consumed_case_prefixes)
            if is_descendant or is_consumed_case:
                record(obs_ref, _duplicate_checkpoint_statuses(obs_snap),
                       obs_snap.fields)
                continue
            statuses, found = evaluate_transition(
                pack_id, obs_ref, {}, {}, obs_snap,
                'credit_non_mutation', 'view')
            record(obs_ref, statuses, obs_snap.fields)
            pack_findings.extend(found)

    else:
        for unit in units:
            document = resolve(root, unit.ref, documents)
            snapshot = extract_snapshot(document)
            statuses, found = evaluate_transition(
                pack_id, unit.ref, {}, {}, snapshot, 'unclassified', shape)
            record(unit.ref, statuses, snapshot.fields)
            pack_findings.extend(found)

    # Assemble deterministic section and pack summaries in index unit order.
    sections = OrderedDict()
    pack_fields = set()
    pack_skipped_units = []
    for unit in units:
        statuses = unit_statuses[unit.ref]
        fields = unit_fields[unit.ref]
        pack_fields.update(fields & PROVENANCE_FIELDS)
        unit_checked = any(
            statuses[inv] == 'checked' for inv in INVARIANTS[:4])
        sections.setdefault(unit.section, []).append(
            (unit, statuses, unit_checked))
        for invariant in INVARIANTS:
            if statuses[invariant] != 'checked':
                pack_skipped_units.append({
                    'pack_id': pack_id,
                    'ref': unit.ref,
                    'invariant': invariant,
                    'status': statuses[invariant],
                })

    section_records = []
    pack_status_counts = {
        invariant: {status: 0 for status in STATUSES}
        for invariant in INVARIANTS
    }
    pack_checked_units = 0
    for section, rows in sections.items():
        assertions = {}
        for invariant in INVARIANTS:
            section_statuses = [statuses[invariant] for _, statuses, _ in rows]
            assertions[invariant] = _aggregate_section_status(section_statuses)
            for status in section_statuses:
                pack_status_counts[invariant][status] += 1
        checked = sum(1 for _, _, is_checked in rows if is_checked)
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

    return {
        'pack_report': {
            'id': pack_id,
            'shape': shape,
            'index_pack_ref': INDEX_PATH + '#/packs/' + str(position),
            'fields': sorted(pack_fields),
            'sections': section_records,
            'counts': {
                'units': len(units),
                'checked': pack_checked_units,
                'skipped': len(units) - pack_checked_units,
            },
            'status_counts': pack_status_counts,
        },
        'findings': pack_findings,
        'skipped_units': pack_skipped_units,
        'class_b_observations': pack_class_b,
    }


def _totals_by_invariant(pack_reports: list) -> dict:
    totals = {
        invariant: {status: 0 for status in STATUSES}
        for invariant in INVARIANTS
    }
    for pack in pack_reports:
        for invariant in INVARIANTS:
            for status, count in pack['status_counts'][invariant].items():
                totals[invariant][status] += count
    return totals


def build_report(index: dict, documents: dict, root: Path = ROOT) -> dict:
    """Walk every pack in index order and return the deterministic report."""
    pack_reports = []
    all_findings = []
    all_skipped = []
    all_class_b = []
    total_units = 0
    total_checked = 0
    total_skipped = 0

    for position, pack in enumerate(index['packs']):
        result = _evaluate_pack(pack, position, documents, root=root)
        pack_report = result['pack_report']
        pack_reports.append(pack_report)
        all_findings.extend(result['findings'])
        all_skipped.extend(result['skipped_units'])
        all_class_b.extend(result['class_b_observations'])
        total_units += pack_report['counts']['units']
        total_checked += pack_report['counts']['checked']
        total_skipped += pack_report['counts']['skipped']

    return {
        'packs': pack_reports,
        'counts': {
            'packs': len(index['packs']),
            'units_total': total_units,
            'units_checked': total_checked,
            'units_skipped': total_skipped,
            'findings': len(all_findings),
            'class_b': len(all_class_b),
        },
        'status_counts': _totals_by_invariant(pack_reports),
        'findings': all_findings,
        'skipped_units': all_skipped,
        'class_b_observations': all_class_b,
    }


def build_map(report: dict, source_index: dict = None) -> dict:
    """Return the canonical JSON record from a provenance report."""
    if source_index is None:
        source_index = {
            'path': INDEX_PATH,
            'sha256': INDEX_SHA256,
            'gitBlob': INDEX_GIT_BLOB,
        }
    return {
        'record_schema_version': RECORD_SCHEMA,
        'record_kind': RECORD_KIND,
        'normative': False,
        'record_date': RECORD_DATE,
        'task': TASK,
        'source_index': dict(source_index),
        'contracts': [dict(item) for item in CONTRACTS],
        'invariants': [dict(item) for item in INVARIANT_DEFINITIONS],
        'counts': dict(report['counts']),
        'status_counts': report['status_counts'],
        'packs': report['packs'],
        'findings': [finding.as_record() for finding in report['findings']],
        'skipped_units': list(report['skipped_units']),
        'classBObservations': [
            obs.as_record() if isinstance(obs, ClassBObservation) else dict(obs)
            for obs in report['class_b_observations']
        ],
        'limitations': list(LIMITATIONS),
    }


def render_map(map_record: dict) -> str:
    return json.dumps(
        map_record, indent=2, ensure_ascii=False, allow_nan=False) + '\n'


def family_cell(pack: dict, invariant: str) -> str:
    """Return the family-map cell for one pack and invariant."""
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
    add('# Capital exposure-mutation provenance map V1 (non-normative)')
    add('')
    add('**Record:** '
        '[`CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json`]'
        '(CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json) ·')
    add('**Companion index:** '
        '[`CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`]'
        '(CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json) ·')
    add('**Checker:** '
        '[`scripts/check_capital_exposure_mutation_provenance.py`]'
        '(../../scripts/check_capital_exposure_mutation_provenance.py) ·')
    add('**Tests:** '
        '[`reference/credit_advance_f04/'
        'test_capital_exposure_mutation_provenance.py`]'
        '(../../reference/credit_advance_f04/'
        'test_capital_exposure_mutation_provenance.py) ·')
    add('**Date:** %s · **Evidence class:** A2 regression over '
        'non-normative companions' % map_record['record_date'])
    add('')
    add('This is a non-normative, stdlib-only assertion map with invariant IDs '
        '**I1–I5** (separate from the merged C1–C8 frozen-claim map). It '
        'walks every published reference declared by the %d merged Capital '
        'companion families, decodes JSON-encoded `canonical_state` strings '
        'in place, excludes historical duplicate receipts (F04 §7.3), and '
        'checks that refund acceptance/movement, payout/effect, distribution '
        'and reconcile/restore observations do not mutate frozen F04 exposure '
        'or claim capacity. It is **not** a review, an acceptance, a semantic '
        'qualification, a product decision or an authority to expose, mutate '
        'or execute anything.' % counts['packs'])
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
    add('| Units with at least one checked invariant (I1–I4) | %d |'
        % counts['units_checked'])
    add('| Units with every applied invariant skipped | %d |'
        % counts['units_skipped'])
    add('| Findings (class C candidates) | %d |' % counts['findings'])
    add('| Class B observations | %d |' % counts['class_b'])
    add('| Skipped (unit, invariant) records | %d |'
        % len(map_record['skipped_units']))
    add('')
    add('A unit is one published reference from the companion index (an entry '
        '`result_ref` or an observation `ref`). Every skipped unit is labelled '
        'explicitly by reason in `skipped_units` of the JSON record and is '
        'never counted as a pass.')
    add('')
    add('## Assertions (I1–I5)')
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
    add('Skip reasons are explicit and never count as passes: '
        '`skipped_missing_field` (required field absent), '
        '`skipped_missing_identifier` (exposure/face amount without '
        '`advance_id`/`claim_id`), `skipped_no_preceding_checkpoint` '
        '(isolated or first checkpoint in scenario), '
        '`skipped_no_observation_pair` (credit/settlement transition outside '
        'the I3/I4 observation categories), `skipped_unclassified_step` '
        '(operation/step token outside the frozen classification sets), and '
        '`skipped_duplicate_checkpoint` (observation unit already consumed '
        'by a joined or enclosing entry checkpoint).')
    add('')
    add('## Family map')
    add('')
    add('`ok` = the assertion ran on at least one unit in the pack; '
        '`skip:dup` / `skip:no-obs` / `skip:no-prev` / `skip:no-id` / '
        '`skip:unclass` / `skip:missing` = most specific skip reason when no '
        'unit checked that invariant. `Fields` counts the provenance-relevant '
        'field names the pack contributes.')
    add('')
    add('| # | Family | Units | Checked | Skipped | Fields | '
        + ' | '.join(definition['id'].split('_', 1)[0]
                     for definition in map_record['invariants']) + ' |')
    add('|---:|---|---:|---:|---:|---:|'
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
        add('No contract-stated provenance relation was violated in this walk '
            'and no undefined observation-exposure semantics were recorded. '
            'The `classBObservations` registry in the JSON record is empty, '
            'so `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` gains no row. '
            'Any future class B finding is recorded with date, pack id, '
            'published reference, node pointer, contract clause and owner.')
    add('')
    add('## Limitation note')
    add('')
    for item in map_record['limitations']:
        add('- %s' % item)
    add('')
    return '\n'.join(lines)


def current_report(root: Path = ROOT) -> tuple:
    index = load_index(root)
    documents = load_documents(index, root)
    return index, documents, build_report(index, documents, root=root)


def write_map(path: Path = None, human_path: Path = None,
              root: Path = ROOT) -> tuple:
    """Write the JSON record and human Markdown mirror from live fixtures."""
    target = Path(path) if path is not None else Path(root) / MAP_PATH
    human_target = (Path(human_path) if human_path is not None
                    else Path(root) / MAP_MD_PATH)
    raw = (Path(root) / INDEX_PATH).read_bytes()
    source_index = {
        'path': INDEX_PATH,
        'sha256': hashlib.sha256(raw).hexdigest(),
        'gitBlob': git_blob_sha(raw),
    }
    _, _, report = current_report(root=root)
    map_record = build_map(report, source_index=source_index)
    target.write_text(render_map(map_record), encoding='utf-8')
    human_target.write_text(render_human_map(map_record), encoding='utf-8')
    return target, human_target


if __name__ == '__main__':
    json_path, md_path = write_map()
    print('wrote %s and %s' % (json_path, md_path))
