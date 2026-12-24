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

from shared_exposure import SharedExposureError, observe_shared_exposure
from capital_frozen_claim_invariant_support import (
    InvariantInputError,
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
    load_documents as _load_unit_documents,
    load_index,
    resolve,
    unit_refs,
)

MAP_PATH = 'docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json'
MAP_MD_PATH = 'docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md'
RECORD_SCHEMA = 'kix-capital-exposure-mutation-provenance-map/2'
RECORD_KIND = 'NON_NORMATIVE_ASSERTION_MAP'
RECORD_DATE = '2026-12-24'
TASK = 'plan-capital-default-sibling-provenance'

# Most links use index checkpoint_ref. T2 cases instead publish snapshot_ref
# for the matching read and require a separate predecessor for the transition.
T2_PACK = 'capital_default_sibling_reads'
T2_SCENARIO = 'T2_default_retains_capacity'
T2_PATH = 'reference/credit_advance_f04/fixtures/capital_default_sibling_reads_vectors_v1.json'
TERMINAL_INPUT = 'reference/credit_advance_f04/fixtures/capital_terminal_capacity_v1.json'
TERMINAL_OUTPUT = 'reference/credit_advance_f04/fixtures/capital_terminal_capacity_vectors_v1.json'
T2_CUTS = (
    ('before_default', 0, 'repay-part', 'repay', 'adv-1', 20000),
    ('after_default', 1, 'default-a', 'default', 'adv-1', 0),
    ('after_sibling_repay', 9, 'repay-b-later', 'repay', 'adv-2', 10000),
)
DRAW_RESTORE_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_draw_restore_checkpoints_vectors_v1.json')
OVERLAPPING_LINE_REFUNDS_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_overlapping_line_refunds_vectors_v1.json')
REFUND_BY_ASSET_GROUP_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_refund_by_asset_group_vectors_v1.json')
FROZEN_FACE_AFTER_CLOSE_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_frozen_face_after_close_vectors_v1.json')
LATER_STATEMENT_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_later_statement_vectors_v1.json')
DISCOUNTED_LINE_REFUND_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_discounted_line_refund_vectors_v1.json')
ASSET_CLAIM_ISOLATION_PATH = (
    'reference/credit_advance_f04/fixtures/'
    'capital_asset_claim_isolation_vectors_v1.json')

_SOURCE_PINS = {
    T2_PACK: (
        T2_PATH,
        '79b35b8170d7686c87946b1042f53852daf5d97c463e26bae84be5151df983ad',
        '830c1feccc3032dc48b38ef86d018e9079ab4e5e',
    ),
    'capital_draw_restore_checkpoints': (
        DRAW_RESTORE_PATH,
        '0a467d90bf63a81f6935c9638f4ce705a05703e9e275fd7ff2efc41129184e1b',
        '0b4584cfc7ea1504a1b27b979f2a94baa0b974dc',
    ),
    'capital_overlapping_line_refunds': (
        OVERLAPPING_LINE_REFUNDS_PATH,
        'b631afd8e6a25a0d9c37cc127ac45c9dd7f913516d9da6f2d6bbab787ce1be09',
        'f8e6ba33c87d9faf7f97a8f9d23ebbd580d76380',
    ),
    'capital_refund_by_asset_group': (
        REFUND_BY_ASSET_GROUP_PATH,
        '8fc98f28e568bd652d021d17ac7cc5ed3636c18301eea73b9073daff0c25736a',
        '44d3c521e901c0a9ae61f6c15eac84d0b7b604e0',
    ),
    'capital_frozen_face_after_close': (
        FROZEN_FACE_AFTER_CLOSE_PATH,
        'ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902',
        '492fce281a413d8d34ed518c71d27f6b5d5e2633',
    ),
}

_TARGET_PINS = {
    TERMINAL_INPUT: (
        '6141cdd29e398856c8be91b4edc369742f654446b771662b53129aa471ea03a7',
        'c0c9ea558447886f1925e8ee9b05f312f30411c0',
    ),
    TERMINAL_OUTPUT: (
        'a2af57887d5fa17679a0634da9e320d6362e7df24c44695791971b97a336bd69',
        '521a81028179c0df0ebe37c43f3a43069d90f3dc',
    ),
    LATER_STATEMENT_PATH: (
        '8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317',
        'bbbd19e8ba7db7f7617a5fe0742e1663aa336cff',
    ),
    DISCOUNTED_LINE_REFUND_PATH: (
        '230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8',
        '04e1ffc17e01be64f795a96b9c762f2a8a81b531',
    ),
    ASSET_CLAIM_ISOLATION_PATH: (
        'feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2',
        '2c749018b7c19f2bc8684ed0b845a2208a5e66be',
    ),
    FROZEN_FACE_AFTER_CLOSE_PATH: (
        'ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902',
        '492fce281a413d8d34ed518c71d27f6b5d5e2633',
    ),
}


def _cross_pack_link(link_kind, source_pack, source_unit_ref, case_id,
                     target_pack, target_path, target_pointer,
                     target_pin_role, step_class, step_op,
                     classification_basis):
    source_path, source_sha256, source_blob = _SOURCE_PINS[source_pack]
    target_sha256, target_blob = _TARGET_PINS[target_path]
    return {
        'link_kind': link_kind,
        'source_pack': source_pack,
        'source_path': source_path,
        'source_sha256': source_sha256,
        'source_gitBlob': source_blob,
        'source_pointer': source_unit_ref.partition('#')[2],
        'source_unit_ref': source_unit_ref,
        'case_id': case_id,
        'target_pack': target_pack,
        'target_path': target_path,
        'target_sha256': target_sha256,
        'target_gitBlob': target_blob,
        'target_pin_role': target_pin_role,
        'target_pointer': target_pointer,
        'target_ref': target_path + '#' + target_pointer,
        'step_class': step_class,
        'step_op': step_op,
        'classification_basis': classification_basis,
    }


def load_documents(index: dict, root: Path = ROOT) -> dict:
    """Include T2 operation input, which has no result or observation units."""
    documents = _load_unit_documents(index, root)
    if any(pack['id'] == T2_PACK for pack in index['packs']):
        documents[TERMINAL_INPUT] = resolve(root, TERMINAL_INPUT, documents)
    return documents


def _t2_link(index, cut):
    case, h, step, op, subject, amount = cut
    output = TERMINAL_OUTPUT + '#/scenarios/1'
    predecessor = (f'/history/{h - 1}/snapshot' if h else '/initial_snapshot')
    sha, blob = _TARGET_PINS[TERMINAL_INPUT]
    return _cross_pack_link(
        'cross_pack', T2_PACK, f'{T2_PATH}#/cases/{index}/expected_result',
        case, 'capital_terminal_capacity', TERMINAL_OUTPUT,
        f'/scenarios/1/history/{h}/snapshot', 'output',
        'credit_mutation' if op == 'repay' else 'credit_non_mutation', op,
        'T2 input, applied non-duplicate result and credit journal extension',
    ) | {
        'scenario_id': T2_SCENARIO, 'step_id': step, 'history_index': h,
        'advance_id': subject, 'repayment_amount': amount,
        'journal_entries': 12 + index, 'predecessor_ref': output + predecessor,
        'operation_path': TERMINAL_INPUT, 'operation_sha256': sha,
        'operation_gitBlob': blob,
        'operation_ref': f'{TERMINAL_INPUT}#/scenarios/1/steps/{h}',
        'result_ref': f'{output}/history/{h}/result',
    }


T2_LINKS = tuple(_t2_link(i, cut) for i, cut in enumerate(T2_CUTS))
CROSS_PACK_LINKS = (
    _cross_pack_link(
        'cross_pack', 'capital_draw_restore_checkpoints',
        DRAW_RESTORE_PATH + '#/cases/0/expected_result', 'capture',
        'capital_later_statement', LATER_STATEMENT_PATH,
        '/scenarios/0/setup_results/2/result/ok/settlement', 'output',
        'observation', 'restore_checks',
        'fixture kind SYNTHETIC_DRAW_RESTORE_CHECKPOINTS; draw-restore '
        'comparison against a pinned L1 settlement checkpoint'),
    _cross_pack_link(
        'cross_pack', 'capital_draw_restore_checkpoints',
        DRAW_RESTORE_PATH + '#/cases/1/expected_result', 'commit',
        'capital_later_statement', LATER_STATEMENT_PATH,
        '/scenarios/0/setup_results/3/result/ok/settlement', 'output',
        'observation', 'restore_checks',
        'fixture kind SYNTHETIC_DRAW_RESTORE_CHECKPOINTS; draw-restore '
        'comparison against a pinned L1 settlement checkpoint'),
    _cross_pack_link(
        'cross_pack', 'capital_draw_restore_checkpoints',
        DRAW_RESTORE_PATH + '#/cases/2/expected_result', 'statement-later',
        'capital_later_statement', LATER_STATEMENT_PATH,
        '/scenarios/0/history/2/result/ok/settlement', 'output',
        'observation', 'restore_checks',
        'fixture kind SYNTHETIC_DRAW_RESTORE_CHECKPOINTS; draw-restore '
        'comparison against a pinned L1 settlement checkpoint'),
    _cross_pack_link(
        'cross_pack', 'capital_overlapping_line_refunds',
        OVERLAPPING_LINE_REFUNDS_PATH + '#/cases/0/expected_result',
        'overlap_refused', 'capital_discounted_line_refund',
        DISCOUNTED_LINE_REFUND_PATH, '/cases/4/expected_result/ok', 'input',
        'observation', 'refund_lines',
        'fixture kind SYNTHETIC_OVERLAPPING_LINE_REFUNDS; case '
        'request.operation = refund_lines'),
    _cross_pack_link(
        'cross_pack', 'capital_overlapping_line_refunds',
        OVERLAPPING_LINE_REFUNDS_PATH + '#/cases/1/expected_result',
        'line_b_bound', 'capital_discounted_line_refund',
        DISCOUNTED_LINE_REFUND_PATH, '/cases/4/expected_result/ok', 'input',
        'observation', 'refund_lines',
        'fixture kind SYNTHETIC_OVERLAPPING_LINE_REFUNDS; case '
        'request.operation = refund_lines'),
    _cross_pack_link(
        'cross_pack', 'capital_refund_by_asset_group',
        REFUND_BY_ASSET_GROUP_PATH + '#/cases/0/expected_result',
        'token_refund_refused', 'capital_asset_claim_isolation',
        ASSET_CLAIM_ISOLATION_PATH, '/cases/0/expected_result/ok', 'input',
        'observation', 'refund_lines',
        'fixture kind SYNTHETIC_CAPITAL_REFUND_BY_ASSET_GROUP; case '
        'request.operation = refund_lines'),
    _cross_pack_link(
        'cross_pack', 'capital_refund_by_asset_group',
        REFUND_BY_ASSET_GROUP_PATH + '#/cases/1/expected_result',
        'krw_refund_bound', 'capital_asset_claim_isolation',
        ASSET_CLAIM_ISOLATION_PATH, '/cases/0/expected_result/ok', 'input',
        'observation', 'refund_lines',
        'fixture kind SYNTHETIC_CAPITAL_REFUND_BY_ASSET_GROUP; case '
        'request.operation = refund_lines'),
    _cross_pack_link(
        'same_pack', 'capital_frozen_face_after_close',
        FROZEN_FACE_AFTER_CLOSE_PATH + '#/cases/0/expected_result',
        'original_commit_face', 'capital_frozen_face_after_close',
        FROZEN_FACE_AFTER_CLOSE_PATH, '/after_close', 'input',
        'credit_mutation', 'draw',
        'fixture kind SYNTHETIC_FROZEN_FACE_AFTER_CLOSE_VECTORS; case '
        'expected_result ok.applied = draw'),
    _cross_pack_link(
        'same_pack', 'capital_frozen_face_after_close',
        FROZEN_FACE_AFTER_CLOSE_PATH + '#/cases/1/expected_result',
        'later_distribution_face', 'capital_frozen_face_after_close',
        FROZEN_FACE_AFTER_CLOSE_PATH, '/after_close', 'input',
        'credit_non_mutation', 'draw',
        'fixture kind SYNTHETIC_FROZEN_FACE_AFTER_CLOSE_VECTORS; case '
        'expected_result error; fixture limitation FACE_SNAPSHOT_FROZEN '
        '(draw refused with zero new exposure)'),
    *T2_LINKS,
)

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
    'skipped_link_target',
    'skipped_linked_predecessor_mismatch',
    'class_b_undefined',
)

STATUS_COLUMNS = STATUSES

# Precedence when summarizing non-checked statuses for I5, sections or packs.
SKIP_RANK = (
    'class_b_undefined',
    'skipped_unclassified_step',
    'skipped_linked_predecessor_mismatch',
    'skipped_no_observation_pair',
    'skipped_link_target',
    'skipped_no_preceding_checkpoint',
    'skipped_missing_identifier',
    'skipped_duplicate_checkpoint',
    'skipped_missing_field',
)

STATUS_LABELS = OrderedDict((
    ('class_b_undefined', 'classb'),
    ('skipped_unclassified_step', 'skip:unclass'),
    ('skipped_linked_predecessor_mismatch', 'skip:link-mismatch'),
    ('skipped_no_observation_pair', 'skip:no-obs'),
    ('skipped_link_target', 'skip:link-target'),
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
    'T2 grouping is caller-supplied. Group membership and aggregate reads '
    'remain NOT_BOUND with repair=NONE. Pool membership, limits, netting and '
    'visibility remain UNDETERMINED with Astra.',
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
    'Cross-pack predecessor pointers are documented in one link table keyed '
    'by source pack, source unit, target path, target pointer, source and '
    'target sha256/git-blob pins. A unit whose target pointer carries no '
    'sample for its advance_id/claim_id is retained as '
    'skipped_linked_predecessor_mismatch; a unit that is itself a target '
    'pointer is retained as skipped_link_target. Neither is a pass and '
    'neither reconstructs replay, durability or external acceptance.',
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


def _ref_path_pointer(ref: str) -> tuple:
    path, separator, pointer = ref.partition('#')
    return path, (pointer if separator else '')


def _ref_is_within(ref: str, ancestor_ref: str) -> bool:
    """True when ``ref`` is the same node as, or below, ``ancestor_ref``."""
    path, pointer = _ref_path_pointer(ref)
    ancestor_path, ancestor_pointer = _ref_path_pointer(ancestor_ref)
    if path != ancestor_path:
        return False
    if ancestor_pointer in ('', '/'):
        return True
    return pointer == ancestor_pointer or pointer.startswith(
        ancestor_pointer + '/')


def _link_units(index: dict, link: dict) -> tuple:
    """Return ``(linked_unit_refs, target_unit_refs)`` for one link."""
    packs = {pack['id']: pack for pack in index.get('packs', [])}
    source_pack = packs.get(link['source_pack'])
    linked = []
    seen = set()

    def add(bucket, ref):
        if ref not in seen:
            seen.add(ref)
            bucket.append(ref)

    if source_pack is not None:
        for entry in source_pack.get('entries') or []:
            if entry.get('result_ref') == link['source_unit_ref']:
                add(linked, entry['result_ref'])
        for observation in source_pack.get('observations') or []:
            if observation.get('case_id') == link['case_id']:
                add(linked, observation['ref'])

    targets = []
    target_seen = set()
    candidate_packs = []
    if source_pack is not None:
        candidate_packs.append(source_pack)
    target_pack = packs.get(link['target_pack'])
    if target_pack is not None and target_pack is not source_pack:
        candidate_packs.append(target_pack)
    for pack in candidate_packs:
        for unit in unit_refs(pack):
            if (_ref_is_within(unit.ref, link['target_ref'])
                    and unit.ref not in target_seen):
                target_seen.add(unit.ref)
                targets.append(unit.ref)
    return linked, targets


def build_cross_pack_links(index: dict, link_table=None, documents=None, root=ROOT) -> tuple:
    """Validate the documented cross-pack link table against ``index``.

    The table is authoritative for which ``checkpoint_ref`` pointers are
    understood.  Every index ``checkpoint_ref`` must be documented, every
    documented target must match the index pointer and a pinned companion
    path, and every source/target pin must equal the index pin.  Returns
    ``(enriched_links, problems)``; enriched links add ``linked_unit_refs``
    and ``target_unit_refs`` derived from the index.
    """
    table = list(CROSS_PACK_LINKS if link_table is None else link_table)
    problems = []

    path_pins = {}
    for pack in index.get('packs', []):
        for role in ('input', 'output'):
            pin = pack.get(role)
            if not isinstance(pin, dict):
                continue
            path = pin.get('path')
            if not path:
                continue
            existing = path_pins.get(path)
            if existing is None:
                path_pins[path] = {
                    'sha256': pin.get('sha256'),
                    'gitBlob': pin.get('gitBlob'),
                    'packs': [pack['id']],
                }
                continue
            if (existing['sha256'] != pin.get('sha256')
                    or existing['gitBlob'] != pin.get('gitBlob')):
                problems.append('conflicting pins for path %s' % path)
            if pack['id'] not in existing['packs']:
                existing['packs'].append(pack['id'])

    table_by_key = {
        (link['source_pack'], link['source_unit_ref']): link
        for link in table
    }
    table_by_case = {
        (link['source_pack'], link['case_id']): link for link in table
    }

    present_packs = {pack['id'] for pack in index.get('packs', [])}
    used = set()
    enriched = []
    for pack in index.get('packs', []):
        for entry in pack.get('entries') or []:
            checkpoint_ref = entry.get('checkpoint_ref')
            if pack['id'] == T2_PACK:
                expected = next((item for item in T2_LINKS
                                 if item['case_id'] == entry.get('case_id')), None)
                if (not expected or checkpoint_ref is not None
                        or entry.get('input_ref', '') + '/expected_result'
                        != expected['source_unit_ref']
                        or table_by_key.get((T2_PACK, entry.get('result_ref'))) != expected):
                    problems.append('T2 case or link drift: %s' % entry.get('case_id'))
                    continue
                case = resolve(root, entry['input_ref'], documents)
                checkpoint_ref = case.get('snapshot_ref')
                if (case.get('case_id') != expected['case_id']
                        or checkpoint_ref != expected['target_ref']):
                    problems.append('T2 snapshot_ref or identity drift: %s' % entry['input_ref'])
                    continue
                terminal = next((p for p in index['packs']
                                 if p['id'] == expected['target_pack']), {})
                for role, path in [('input', TERMINAL_INPUT), ('output', TERMINAL_OUTPUT)]:
                    pin = terminal.get(role, {})
                    if (pin.get('path') != path or
                            (pin.get('sha256'), pin.get('gitBlob')) != _TARGET_PINS[path]):
                        problems.append('T2 terminal %s pin drift' % role)
            if not isinstance(checkpoint_ref, str) or not checkpoint_ref:
                continue
            ref = entry.get('result_ref')
            key = (pack['id'], ref)
            link = table_by_key.get(key)
            if link is None:
                link = table_by_case.get((pack['id'], entry.get('case_id')))
                if link is not None:
                    problems.append(
                        'source unit drift for %s: table %s != index %s'
                        % (pack['id'], link['source_unit_ref'], ref))
            if link is None:
                problems.append(
                    'undocumented checkpoint_ref %s in pack %s'
                    % (checkpoint_ref, pack['id']))
                continue
            used.add((link['source_pack'], link['source_unit_ref']))
            if link.get('target_ref') != checkpoint_ref:
                problems.append(
                    'target_ref drift for %s: table %s != index %s'
                    % (ref, link.get('target_ref'), checkpoint_ref))

            source_pin = pack.get('input') or {}
            if link.get('source_path') != source_pin.get('path'):
                problems.append(
                    'source path drift for %s: table %s != index %s'
                    % (pack['id'], link.get('source_path'),
                       source_pin.get('path')))
            if (link.get('source_sha256') != source_pin.get('sha256')
                    or link.get('source_gitBlob')
                    != source_pin.get('gitBlob')):
                problems.append(
                    'source pin drift for %s' % pack['id'])
            source_ref_path, _, source_ref_pointer = (
                link.get('source_unit_ref', '').partition('#'))
            if (source_ref_path != link.get('source_path')
                    or source_ref_pointer != link.get('source_pointer')):
                problems.append(
                    'source path/pointer drift for %s'
                    % link.get('source_unit_ref'))

            target_path, _, target_pointer = (
                link.get('target_ref', '').partition('#'))
            if (target_path != link.get('target_path')
                    or target_pointer != link.get('target_pointer')):
                problems.append(
                    'target path/pointer drift for %s' % link.get('target_ref'))
            target_pin = path_pins.get(target_path)
            if target_pin is None:
                problems.append(
                    'target path %s is not pinned by any pack input/output'
                    % target_path)
            else:
                if (link.get('target_sha256') != target_pin['sha256']
                        or link.get('target_gitBlob')
                        != target_pin['gitBlob']):
                    problems.append(
                        'target pin mismatch for %s' % target_path)
                if link.get('target_pack') not in target_pin['packs']:
                    problems.append(
                        'target pack %s does not pin %s'
                        % (link.get('target_pack'), target_path))

            if link.get('step_class') not in (
                    'observation', 'credit_mutation',
                    'credit_non_mutation', 'settlement_non_mutation'):
                problems.append(
                    'unclassified link step_class %r'
                    % link.get('step_class'))
            if not link.get('step_op'):
                problems.append('link step_op is empty for %s' % ref)

            linked_refs, target_refs = _link_units(index, link)
            record = dict(link)
            record['linked_unit_refs'] = linked_refs
            record['target_unit_refs'] = target_refs
            enriched.append(record)

    for link in table:
        key = (link['source_pack'], link['source_unit_ref'])
        if key in used:
            continue
        if link['source_pack'] in present_packs:
            problems.append(
                'stale cross-pack link %s %s'
                % (link['source_pack'], link['source_unit_ref']))

    return enriched, problems


def validate_cross_pack_link_pins(links, root: Path = ROOT) -> list:
    """Re-hash every linked source and target file against the table pins."""
    problems = []
    for link in links:
        roles = ['source', 'target']
        if link['source_pack'] == T2_PACK:
            roles.append('operation')
        for role in roles:
            path = link.get(role + '_path')
            expected_sha = link.get(role + '_sha256')
            expected_blob = link.get(role + '_gitBlob')
            try:
                raw = (Path(root) / path).read_bytes()
            except OSError:
                problems.append(
                    '%s link path is unreadable: %s' % (role, path))
                continue
            if hashlib.sha256(raw).hexdigest() != expected_sha:
                problems.append('%s sha256 pin mismatch: %s' % (role, path))
            if git_blob_sha(raw) != expected_blob:
                problems.append('%s git blob pin mismatch: %s' % (role, path))
    return problems


def validate_linked_coverage(map_record: dict, index: dict,
                             links=None) -> list:
    """Validate linked-pack coverage and retained-skip labelling."""
    problems = []
    if links is None:
        links = map_record.get('cross_pack_links', [])
    linked_ids = []
    for pack in index.get('packs', []):
        if any(link.get('source_pack') == pack['id'] for link in links):
            linked_ids.append(pack['id'])
    pack_reports = {pack['id']: pack for pack in map_record.get('packs', [])}
    resolutions = {}
    for resolution in map_record.get('linked_unit_resolutions', []):
        resolutions.setdefault(resolution['pack_id'], []).append(resolution)

    for pack in index.get('packs', []):
        pack_id = pack['id']
        if pack_id not in linked_ids:
            continue
        report = pack_reports.get(pack_id)
        if report is None:
            problems.append('linked pack %s has no pack report' % pack_id)
            continue
        for invariant, counts in report.get('status_counts', {}).items():
            if counts.get('skipped_no_preceding_checkpoint', 0):
                problems.append(
                    'linked pack %s retains skipped_no_preceding_checkpoint '
                    'on %s' % (pack_id, invariant))
        resolved_refs = {
            resolution['ref']
            for resolution in resolutions.get(pack_id, [])
        }
        for unit in unit_refs(pack):
            if unit.ref not in resolved_refs:
                problems.append(
                    'linked pack %s unit %s has no link resolution'
                    % (pack_id, unit.ref))
        for resolution in resolutions.get(pack_id, []):
            if resolution['resolution'] == 'retained_skip':
                if not resolution.get('pointer'):
                    problems.append(
                        'retained link resolution %s has no pointer'
                        % resolution['ref'])
                if not resolution.get('retained_skip_reasons'):
                    problems.append(
                        'retained link resolution %s has no reason'
                        % resolution['ref'])
            elif resolution['resolution'] != 'checked':
                problems.append(
                    'link resolution %s has unknown resolution %r'
                    % (resolution['ref'], resolution['resolution']))

    counts = map_record.get('cross_pack_counts', {})
    if counts:
        all_resolutions = [
            resolution
            for rows in resolutions.values() for resolution in rows
        ]
        checked = sum(
            1 for resolution in all_resolutions
            if resolution['resolution'] == 'checked')
        if counts.get('linked_units_total') != len(all_resolutions):
            problems.append('cross-pack linked_units_total drift')
        if counts.get('linked_units_checked') != checked:
            problems.append('cross-pack linked_units_checked drift')
        if counts.get('linked_units_retained_skip') != (
                len(all_resolutions) - checked):
            problems.append('cross-pack linked_units_retained_skip drift')
    return problems


def _cross_pack_counts(index: dict, links, resolutions) -> dict:
    linked_ids = {link['source_pack'] for link in links}
    pack_count = sum(
        1 for pack in index.get('packs', []) if pack['id'] in linked_ids)
    checked = sum(
        1 for resolution in resolutions
        if resolution['resolution'] == 'checked')
    target_units = sum(
        1 for resolution in resolutions if resolution.get('link_target'))
    return {
        'links': len(links),
        'packs': pack_count,
        'linked_units_total': len(resolutions),
        'linked_units_checked': checked,
        'linked_units_retained_skip': len(resolutions) - checked,
        'link_target_units': target_units,
    }


def _linked_statuses(pack_id: str, ref: str, snapshot: Snapshot,
                     link: dict, documents: dict, root: Path) -> tuple:
    """Evaluate ``snapshot`` against the link's pinned predecessor state."""
    target_doc = resolve(root, link['target_ref'], documents)
    target_snapshot = extract_snapshot(target_doc)
    prev_advances = {}
    prev_claims = {}
    _update_timeline(prev_advances, prev_claims, target_snapshot)
    statuses, findings = evaluate_transition(
        pack_id, ref, prev_advances, prev_claims, snapshot,
        link['step_class'], link['step_op'])
    for invariant in INVARIANTS[:4]:
        if statuses[invariant] == 'skipped_no_preceding_checkpoint':
            statuses[invariant] = 'skipped_linked_predecessor_mismatch'
    if any(statuses[invariant] == 'checked' for invariant in INVARIANTS[:4]):
        statuses[INVARIANTS[4]] = 'checked'
    else:
        statuses[INVARIANTS[4]] = _most_specific_skip(statuses.values())
    return statuses, findings


def _link_target_statuses() -> dict:
    return {invariant: 'skipped_link_target' for invariant in INVARIANTS}


def _build_linked_resolutions(pack: dict, units, unit_statuses: dict,
                              links) -> list:
    link_by_ref = {}
    for link in links:
        for ref in link.get('linked_unit_refs', []):
            link_by_ref.setdefault(ref, link)
        for ref in link.get('target_unit_refs', []):
            link_by_ref.setdefault(ref, link)
    resolutions = []
    for unit in units:
        statuses = unit_statuses[unit.ref]
        link = link_by_ref.get(unit.ref)
        checked = any(
            statuses[invariant] == 'checked' for invariant in INVARIANTS[:4])
        reasons = sorted({
            statuses[invariant]
            for invariant in INVARIANTS
            if statuses[invariant] != 'checked'
        }) if not checked else []
        resolutions.append({
            'pack_id': pack['id'],
            'ref': unit.ref,
            'case_id': (unit.scenario
                        if unit.scenario != '__pack__' else None),
            'link_kind': link['link_kind'] if link else None,
            'target_ref': link['target_ref'] if link else None,
            'resolution': 'checked' if checked else 'retained_skip',
            'statuses': {invariant: statuses[invariant]
                         for invariant in INVARIANTS},
            'retained_skip_reasons': reasons,
            'pointer': (link['target_ref'] if link else unit.ref),
            'link_target': any(
                statuses[invariant] == 'skipped_link_target'
                for invariant in INVARIANTS),
        })
    return resolutions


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


class _T2Mismatch(Exception):
    def __init__(self, detail, invariant):
        super().__init__(detail)
        self.invariant = invariant


def _require_t2(actual, expected, detail, invariant=INVARIANTS[4]):
    # JSON equality keeps false, 0 and 0.0 distinct in detached controls.
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise _T2Mismatch(detail, invariant)


def _check_t2_operation(link, step, history, previous, current):
    h = link['history_index']
    op, subject = link['step_op'], link['advance_id']
    amount = link['repayment_amount']
    row = history[h]
    receipt = row['result']['ok']
    _require_t2([step['step_id'], row['step_id'], step['operation'],
                 receipt['applied'], receipt['duplicate']],
                [link['step_id'], link['step_id'], op, op, False],
                'operation or accepted receipt drift')
    args = dict(step['arguments'])
    _require_t2([args.pop('advance_id'), args.pop('idempotency_key')],
                [subject, link['step_id']], 'operation subject or key drift')
    tail = {'advance_id': subject, 'idempotency_key': link['step_id'],
            'op': op, 'body': args}
    _require_t2(current['journal'], previous['journal'] + [tail],
                'credit journal extension drift')
    _require_t2(len(current['journal']), link['journal_entries'], 'journal position drift')
    view = next(v for v in current['views'] if v['advance_id'] == subject)
    _require_t2(receipt['credit'], view, 'receipt subject or view drift')
    effect = {'outstanding_exposure': view['outstanding_exposure']}
    if op == 'repay':
        _require_t2(args['amount'], amount, 'repayment amount drift', INVARIANTS[1])
        effect.update(args)
    else:
        _require_t2(args, {'reason': view['default_reason']}, 'default reason drift')
        effect['note_status'] = 'NOTED'
    _require_t2(receipt['effect'], effect, 'receipt effect drift')

    # Between default and repayment, and immediately after repayment,
    # only refusals and historical receipts occur. Never take their views.
    for j in (range(2, 9) if h == 1 else (10,) if h == 9 else ()):
        result = history[j]['result']
        if j in (7, 8, 10):
            replay = result['ok']
            _require_t2([replay['duplicate'], replay['applied']], [True, None],
                        f'historical receipt drift at history/{j}')
        else:
            _require_t2(list(result), ['error'], f'refusal drift at history/{j}')
        _require_t2(history[j]['snapshot'], row['snapshot'],
                    f'current state changed at history/{j}')


def _check_t2_views(link, previous, current):
    position = link['journal_entries']
    subjects = ['adv-1', 'adv-2', 'adv-3']
    for credit, journal in ((previous, position - 1), (current, position)):
        views = credit['views']
        _require_t2([v['advance_id'] for v in views], subjects, 'advance identity drift')
        _require_t2([v['phase'] for v in views],
                    ['DEFAULTED' if journal >= 13 else 'DRAWN', 'DRAWN', 'APPROVED'],
                    'advance phase drift')
        _require_t2([v['note_status'] for v in views], ['NOTED', 'NOTED', None],
                    'note status drift')
        _require_t2([v['draw_id'] for v in views], ['draw-1', 'draw-2', None],
                    'draw identity drift')
        _require_t2([v['drawn_exposure'] for v in views], [70000, 30000, 0],
                    'drawn exposure drift')
        _require_t2([v['repaid_exposure'] for v in views],
                    [20000 if journal >= 12 else 0, 10000 if journal == 14 else 0, 0],
                    'repaid exposure drift', INVARIANTS[1])
        for view in views:
            _require_t2(view['outstanding_exposure'],
                        view['drawn_exposure'] - view['repaid_exposure'],
                        'outstanding exposure drift', INVARIANTS[0])
        for view in [*views, credit['claim']]:
            _require_t2([view['claim_id'], view['trade_id'], view['currency'],
                         view['snapshot_frozen'], view['open_face'], view['reserved_open'],
                         view['residual_unreserved'], view['confirmed_cash_on_face'],
                         view['recovery_due_on_face']],
                        ['claim-1', 'trade-claim-1', 'KRW', True, 100000, 100000, 0, 97000, 0],
                        'frozen claim drift')
        _require_t2(json.loads(credit['canonical_state']),
                    {'cases': views, 'journal': credit['journal']}, 'canonical state drift')
    for before, after in zip(previous['views'], current['views']):
        delta = (link['repayment_amount']
                 if after['advance_id'] == link['advance_id'] else 0)
        _require_t2(after['outstanding_exposure'], before['outstanding_exposure'] - delta,
                    'unattributed exposure change', INVARIANTS[0])
        _require_t2(after['repaid_exposure'], before['repaid_exposure'] + delta,
                    'unattributed repayment', INVARIANTS[1])


def _check_t2_reads(link, ok, snapshot, scenario):
    credit = snapshot['credit']
    views, claim = credit['views'], credit['claim']
    _require_t2(len(ok['reads']), 4, 'point read count drift')
    for read, expected in zip(ok['reads'], [*views, claim]):
        field, query = (('claim_id', 'get_credit_claim') if expected is claim
                        else ('advance_id', 'get_credit_advance'))
        request, response = read['request'], read['response']
        subject = expected[field]
        _require_t2([request['action'], request['body'], request['operationId'],
                     read['binding_key']['query'], read['http_status'], response['query'],
                     response['accepted_through'], response['result'][field]],
                    [query, {field: subject}, f"t2-{link['case_id']}-{subject}",
                     query, 200, query, {'journal_entries': link['journal_entries']}, subject],
                    f'read identity or watermark drift for {subject}')
        _require_t2(response['result'], expected, f'stale checkpoint read for {subject}')

    shared = observe_shared_exposure(scenario['group_id'], views[:2], limit=scenario['limit'])
    _require_t2(snapshot['shared_exposure'], shared, 'shared exposure drift')
    fields = ('drawn_exposure', 'outstanding_exposure', 'repaid_exposure')
    projection = {
        'caller_supplied_membership': {'group_id': scenario['group_id'],
                                       'advance_ids': ['adv-1', 'adv-2']},
        'shared_exposure_ref': link['target_ref'] + '/shared_exposure',
        'currency': claim['currency'], 'claim_count': 1, 'drawn_advance_count': 2,
        'claim': {k: claim[k] for k in ('claim_id', 'open_face', 'reserved_open',
                                         'residual_unreserved')},
        'reserved_open': claim['reserved_open'],
        'totals': {k: shared['observable']['group_' + k] for k in fields},
        'exposure_by_advance': {
            v['advance_id']: {k: v[k] for k in ('draw_id', *fields)} for v in views},
    }
    _require_t2(ok['projection'], projection, 'projection or single reservation drift')


def _t2_transition(link, ok, documents, root):
    mismatch = 'skipped_linked_predecessor_mismatch'
    if not link:
        return _empty_statuses(mismatch), []
    ref = link['source_unit_ref']

    def reject(detail, status, invariant=INVARIANTS[4]):
        return _empty_statuses(status), [_finding(T2_PACK, ref, '', invariant, detail)]

    try:
        previous = resolve(root, link['predecessor_ref'], documents)['credit']
        if not previous:
            return reject('missing predecessor', mismatch)
    except (InvariantInputError, KeyError, TypeError):
        return reject('missing predecessor', mismatch)
    try:
        scenario = resolve(root, TERMINAL_INPUT + '#/scenarios/1', documents)
        output = resolve(root, TERMINAL_OUTPUT + '#/scenarios/1', documents)
        _require_t2([scenario['scenario_id'], output['scenario_id']],
                    [T2_SCENARIO] * 2, 'T2 scenario drift')
        snapshot = resolve(root, link['target_ref'], documents)
        current = snapshot['credit']
        step = resolve(root, link['operation_ref'], documents)
        receipt = resolve(root, link['result_ref'], documents).get('ok', {})
        classification = classify_step(step.get('operation'),
                                       receipt.get('applied') is not None,
                                       receipt.get('duplicate') is True)
        if classification != (link['step_class'], link['step_op']):
            return reject('unverified operation classification', 'skipped_unclassified_step')
        _check_t2_views(link, previous, current)
        _check_t2_operation(link, step, output['history'], previous, current)
        _check_t2_reads(link, ok, snapshot, scenario)
    except _T2Mismatch as error:
        return reject(str(error), mismatch, error.invariant)
    except KeyError as error:
        status = ('skipped_missing_identifier' if error.args[0] in ('advance_id', 'claim_id')
                  else 'skipped_missing_field')
        return reject(f'missing T2 field {error}', status)
    except (IndexError, TypeError, ValueError, SharedExposureError) as error:
        return reject(f'incomplete T2 evidence: {error}', 'skipped_missing_field')

    advances, claims = {}, {}
    _update_timeline(advances, claims, extract_snapshot(previous))
    return evaluate_transition(T2_PACK, ref, advances, claims,
                               extract_snapshot(current), *classification)


def _evaluate_pack(pack: dict, position: int, documents: dict,
                   root: Path = ROOT, links=None) -> dict:
    pack_id = pack['id']
    shape = pack['shape']
    entries = pack.get('entries', [])
    observations = pack.get('observations') or []
    units = unit_refs(pack)
    links = list(links or [])
    links_by_case = {}
    for link in links:
        links_by_case.setdefault(link['case_id'], link)
    link_target_refs = [link['target_ref'] for link in links]

    unit_statuses = {}
    unit_fields = {}
    pack_findings = []
    pack_class_b = []
    consumed_obs_refs = set()

    def record(ref, statuses, fields):
        unit_statuses[ref] = statuses
        unit_fields[ref] = set(fields)

    def is_link_target(ref):
        return any(_ref_is_within(ref, target)
                   for target in link_target_refs)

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

            if pack_id == T2_PACK:
                link = links_by_case.get(entry['case_id'])
                statuses, found = _t2_transition(link, ok, documents, root)
                record(ref, statuses, extract_snapshot(document).fields)
                pack_findings.extend(found)
                evaluated_entry_refs.append(ref)
                consumed_case_prefixes.append(entry['input_ref'])
                continue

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
            link = links_by_case.get(entry.get('case_id'))
            if link is not None and is_link_target(ref):
                statuses = _link_target_statuses()
                found = []
            elif link is not None:
                statuses, found = _linked_statuses(
                    pack_id, ref, snapshot, link, documents, root)
            else:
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
            if is_link_target(obs_ref):
                record(obs_ref, _link_target_statuses(), obs_snap.fields)
                continue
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
            link = links_by_case.get(observation.get('case_id'))
            if link is not None:
                statuses, found = _linked_statuses(
                    pack_id, obs_ref, obs_snap, link, documents, root)
                record(obs_ref, statuses, obs_snap.fields)
                pack_findings.extend(found)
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
        'linked_unit_resolutions': _build_linked_resolutions(
            pack, units, unit_statuses, links) if links else [],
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


def build_report(index: dict, documents: dict, root: Path = ROOT,
                 link_table=None) -> dict:
    """Walk every pack in index order and return the deterministic report."""
    links, link_problems = build_cross_pack_links(
        index, link_table=link_table, documents=documents, root=root)
    links_by_pack = {}
    for link in links:
        links_by_pack.setdefault(link['source_pack'], []).append(link)

    pack_reports = []
    all_findings = []
    all_skipped = []
    all_class_b = []
    all_resolutions = []
    total_units = 0
    total_checked = 0
    total_skipped = 0

    for position, pack in enumerate(index['packs']):
        result = _evaluate_pack(
            pack, position, documents, root=root,
            links=links_by_pack.get(pack['id'], []))
        pack_report = result['pack_report']
        pack_reports.append(pack_report)
        all_findings.extend(result['findings'])
        all_skipped.extend(result['skipped_units'])
        all_class_b.extend(result['class_b_observations'])
        all_resolutions.extend(result['linked_unit_resolutions'])
        total_units += pack_report['counts']['units']
        total_checked += pack_report['counts']['checked']
        total_skipped += pack_report['counts']['skipped']

    return {
        'packs': pack_reports,
        'cross_pack_links': links,
        'linked_unit_resolutions': all_resolutions,
        'cross_pack_counts': _cross_pack_counts(
            index, links, all_resolutions),
        'link_problems': link_problems,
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
        'cross_pack_links': [dict(link)
                             for link in report.get('cross_pack_links', [])],
        'linked_unit_resolutions': [
            dict(resolution)
            for resolution in report.get('linked_unit_resolutions', [])
        ],
        'cross_pack_counts': dict(report.get('cross_pack_counts', {})),
        'link_problems': list(report.get('link_problems', [])),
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
    cross = map_record.get('cross_pack_counts', {})
    add('`Cross-pack: links=%d packs=%d linked_units_total=%d '
        'linked_units_checked=%d linked_units_retained_skip=%d '
        'link_target_units=%d`'
        % (cross.get('links', 0), cross.get('packs', 0),
           cross.get('linked_units_total', 0),
           cross.get('linked_units_checked', 0),
           cross.get('linked_units_retained_skip', 0),
           cross.get('link_target_units', 0)))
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
        '(isolated or first checkpoint in scenario and no documented '
        'cross-pack link), `skipped_no_observation_pair` (credit/settlement '
        'transition outside the I3/I4 observation categories), '
        '`skipped_unclassified_step` (operation/step token outside the frozen '
        'classification sets), `skipped_duplicate_checkpoint` (observation '
        'unit already consumed by a joined or enclosing entry checkpoint), '
        '`skipped_link_target` (unit is itself the documented predecessor '
        'target), and `skipped_linked_predecessor_mismatch` (the documented '
        'target resolved but carried no sample for the unit '
        '`advance_id`/`claim_id`).')
    add('')
    add('## Family map')
    add('')
    add('`ok` = the assertion ran on at least one unit in the pack; '
        '`skip:dup` / `skip:no-obs` / `skip:no-prev` / `skip:no-id` / '
        '`skip:unclass` / `skip:missing` / `skip:link-target` / '
        '`skip:link-mismatch` = most specific skip reason when no unit '
        'checked that invariant. `Fields` counts the provenance-relevant '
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
    add('## Cross-pack checkpoint links')
    add('')
    add('T2 snapshot_ref identifies the matching read. Its separate predecessor, '
        'input and result establish the transition. The four point reads and '
        'projection per case are retained as consumed descendants. I3 and I4 '
        'lack an observation pair for these operations.')
    add('')
    add('Each link pins a source pack unit pointer and a target companion path '
        'and pointer, with both file digests. A linked unit is checked against '
        'its documented predecessor, or retained with '
        'an explicit named reason and that pointer; it is never silently '
        'passed.')
    add('')
    for position, link in enumerate(
            map_record.get('cross_pack_links', []), start=1):
        if link['source_pack'] == T2_PACK:
            add('- T2 journal {journal_entries} ({step_id}, {advance_id}) '
                'from `{predecessor_ref}` via `{operation_ref}` and '
                '`{result_ref}`.'.format(**link))
        target_pointer = (link['target_ref'].partition('#')[2]
                          or link['target_ref'])
        add('- **%d** `%s` case `%s` → `%s` `%s` (`%s` / `%s`), link kind '
            '`%s`; source `%s` sha256 `%s` git-blob `%s`; target `%s` '
            'sha256 `%s` git-blob `%s`; units linked=%d target=%d.'
            % (position, link['source_pack'], link['case_id'],
               link['target_pack'], target_pointer, link['step_class'],
               link['step_op'], link['link_kind'], link['source_path'],
               link['source_sha256'], link['source_gitBlob'],
               link['target_path'], link['target_sha256'],
               link['target_gitBlob'],
               len(link.get('linked_unit_refs', [])),
               len(link.get('target_unit_refs', []))))
    add('')
    add('### Retained linked-unit skips')
    add('')
    add('| Pack | Unit | Reasons | Pointer |')
    add('|---|---|---|---|')
    retained = [
        resolution
        for resolution in map_record.get('linked_unit_resolutions', [])
        if resolution['resolution'] == 'retained_skip'
    ]
    for resolution in retained:
        reasons = ', '.join(
            '`%s`' % reason
            for reason in resolution['retained_skip_reasons'])
        unit_pointer = (resolution['ref'].partition('#')[2]
                        or resolution['ref'])
        link_pointer = (resolution['pointer'].partition('#')[2]
                        or resolution['pointer'])
        add('| `%s` | `%s` | %s | `%s` |'
            % (resolution['pack_id'], unit_pointer, reasons, link_pointer))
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
