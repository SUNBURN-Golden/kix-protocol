"""Offline Capital vectors for a post-transfer refund against a frozen F04 claim.

Composes two pinned synthetic mock histories without inventing a cross-settlement
link, netting rule, waterfall, tolerance default, product limit or legal value:

1. ``claim-1`` (from ``commerce_refund_after_resale_transfer_receipts_v1.json``):
   committed original settlement (10,001 KRW) backs an F04 offer/approve/bind/draw
   (10,000 KRW drawn/reserved, 1 KRW residual unreserved, frozen open face 10,001).
   ``claim-1`` is never distributed (``distributed_cash == 0``, obligation
   outstanding stays 10,001). After resale transfer ``transfer-1`` moves right
   ``issue-1`` (version 2) to ``buyer-2``, a 4,000 KRW ``REQUESTER`` refund is
   bound to ``claim-1`` and a 1,500 KRW mock cancellation acceptance is observed.
2. ``settle-resale`` (from ``commerce_journey_receipts_v1.json``): a distinct
   resale settlement commits (12,000 KRW: 11,880 organizer-1 / 120 platform-1) and
   distributes in full (``distributed_cash == 12000``, obligations 0 / 0).

Contract-undefined relations (resale-settlement linkage, refund-versus-ownership,
resale-distribution-versus-original-refund, and refund-credit netting) are
recorded as Class B ``NOT_BOUND`` entries with no chosen value. Tests are
read-only and never regenerate fixtures.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
import unittest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
_SETTLEMENT_DIR = _HERE.parent / 'settlement_f01_f03'
for _path in (_SETTLEMENT_DIR, _ROOT, _HERE):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from credit_fixture import decode_json, exact_fields  # noqa: E402
from credit_fsm import CreditError, CreditMachine  # noqa: E402
from settlement_credit_boundary_vectors import canonical  # noqa: E402
from settlement_fsm import SettlementMachine  # noqa: E402
from settlement_variance import (  # noqa: E402
    VarianceObservationError,
    observe_settlement_variance,
)
from shared_exposure import observe_shared_exposure  # noqa: E402

PACK = (
    'reference/credit_advance_f04/fixtures/'
    'capital_refund_after_resale_exposure_vectors_v1.json'
)
FIXTURE_VERSION = 'capital-refund-after-resale-exposure/1'
FIXTURE_KIND = 'SYNTHETIC_REFUND_AFTER_RESALE_EXPOSURE'
CONTRACT = 'docs/contracts/CREDIT_ADVANCE_F04.md#7.11'
CASE_ID = 'post-resale-refund'

RART_RECEIPTS = (
    'reference/booking_resale_admission/fixtures/'
    'commerce_refund_after_resale_transfer_receipts_v1.json'
)
RART_INPUTS = (
    'reference/booking_resale_admission/fixtures/'
    'commerce_refund_after_resale_transfer_inputs_v1.json'
)
RESALE_JOURNEY_RECEIPTS = (
    'reference/booking_resale_admission/fixtures/'
    'commerce_journey_receipts_v1.json'
)
RESALE_JOURNEY_INPUT = (
    'reference/booking_resale_admission/fixtures/'
    'commerce_journey_conformance_v1.json'
)
RESALE_SDK_VECTORS = (
    'sdk/conformance/vectors/commerce-fixture-tuple.vectors.json'
)

SOURCE_PINS = (
    (
        RART_RECEIPTS,
        '8b956b94cafdb46baf9dea4354eb06a97ee1ca7c00ad368af284d0f765dfa9cc',
    ),
    (
        RART_INPUTS,
        'fcc3d7b4db796e221a32efff09001bd7c0c8eec4201564d69639f75ae449d425',
    ),
    (
        RESALE_JOURNEY_RECEIPTS,
        '6819d46a7b86e1a16bae83be90666560bb45aa66d3d6f0d5e050e03e7a952998',
    ),
    (
        RESALE_JOURNEY_INPUT,
        'f9555d84790b91eafe74c71453a2dbd301fae43566a5f0a3a47e19059151e9cc',
    ),
    (
        RESALE_SDK_VECTORS,
        'c9fbeee6a04da371dd054a325c9435a401b9694a1619ac9939de38f257495e22',
    ),
)

RECEIPT_REFS = {
    'original_commit': f'{RART_RECEIPTS}#/cases/0/steps/9/receipt',
    'ownership_transfer': f'{RART_RECEIPTS}#/cases/0/steps/17/receipt',
    'original_bind_refund': f'{RART_RECEIPTS}#/cases/0/steps/18/receipt',
    'original_mock_acceptance': f'{RART_RECEIPTS}#/cases/0/steps/19/receipt',
    'resale_commit': f'{RESALE_JOURNEY_RECEIPTS}#/steps/23/receipt',
    'resale_distribute': f'{RESALE_JOURNEY_RECEIPTS}#/steps/25/receipt',
}

STEP_IDS = (
    'offer',
    'approve',
    'bind_settlement',
    'draw',
    'commit',
    'accept',
    'distribute',
    'bind_refund',
    'observe_mock_cancel_acceptance',
)

DEFAULT_INPUTS = {
    'receipt_refs': dict(RECEIPT_REFS),
    'original_settlement': {
        'settlement_id': 'claim-1',
        'trade_id': 'trade-claim-1',
        'gross': 10001,
        'debtor_role': 'fixture-merchant',
        'policy': {
            'kind': 'PRIMARY_FEE_BPS',
            'fee_bps': 0,
            'residual_payee': 'organizer',
            'fee_payee': 'platform',
        },
        'idempotency_keys': {
            'initiate': 'init-claim-1',
            'authorize': 'authorize-claim-1',
            'capture': 'capture-claim-1',
            'commit': 'commit-claim-1',
            'bind_refund': 'bind-refund-claim-1',
            'observe_mock_cancel_acceptance': 'accept-refund-claim-1',
        },
        'commit': {
            'movement_id': 'move-claim-1',
            'gross': 10001,
            'amount': 10001,
            'fee': 0,
            'tax': 0,
            'held': 0,
            'adjustment': 0,
        },
        'refund': {
            'refund_id': 'refund-1',
            'amount': 4000,
            'beneficiary_role': 'buyer-1',
            'reason': 'synthetic-refund',
        },
        'acceptance': {
            'source_id': 'mock-accept-1',
            'amount': 1500,
        },
    },
    'resale_settlement': {
        'settlement_id': 'settle-resale',
        'trade_id': 'trade-resale-A',
        'gross': 12000,
        'debtor_role': 'buyer-B',
        'policy': {
            'kind': 'PRIMARY_FEE_BPS',
            'fee_bps': 100,
            'residual_payee': 'organizer-1',
            'fee_payee': 'platform-1',
        },
        'idempotency_keys': {
            'initiate': 'key-settle-resale-initiate',
            'authorize': 'key-settle-resale-authorize',
            'capture': 'key-settle-resale-capture',
            'commit': 'key-settle-resale-commit',
            'distribute': 'key-distribute-resale',
        },
        'commit': {
            'movement_id': 'mv-resale',
            'gross': 12000,
            'amount': 12000,
            'fee': 0,
            'tax': 0,
            'held': 0,
            'adjustment': 0,
        },
        'distribution_order': ['organizer-1', 'platform-1'],
    },
    'advance': {
        'advance_id': 'advance-refund-after-resale',
        'draw_id': 'draw-refund-after-resale',
        'amount': 10000,
        'beneficiary_role': 'fixture-beneficiary',
    },
    'exposure_group_id': 'synthetic-refund-after-resale-pool',
    'limit': 100000,
}

SETTLEMENT_LINK = {
    'original_settlement_id': 'claim-1',
    'resale_settlement_id': 'settle-resale',
    'listing_id': 'list-1',
    'transfer_id': 'transfer-1',
    'contract_status': 'NOT_BOUND',
    'owner': 'Astra',
}

CHARACTERIZATIONS = [
    {
        'id': 'refund-versus-ownership',
        'contract_clause': (
            'docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md#5; '
            'docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md#10'
        ),
        'contract_status': 'NOT_BOUND',
        'owner': 'Astra / User/legal',
        'statement': (
            'Binding a partial REQUESTER refund (4,000 KRW) and observing a '
            'partial mock cancellation acceptance (1,500 KRW) on original '
            'settlement claim-1 after transfer-1 moved right issue-1 '
            '(version 2) to buyer-2 leaves right_cancelled=false and does '
            'not revoke or reassign ownership; post-transfer refund-versus-'
            'ownership semantics are contract-undefined.'
        ),
    },
    {
        'id': 'resale-distribution-versus-original-refund',
        'contract_clause': (
            'docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md#4-5; '
            'docs/contracts/CREDIT_ADVANCE_F04.md#7.11'
        ),
        'contract_status': 'NOT_BOUND',
        'owner': 'Astra',
        'statement': (
            'Distributing resale settlement settle-resale (12,000 KRW: '
            '11,880 organizer-1 / 120 platform-1) and binding/accepting a '
            'partial refund on undistributed original settlement claim-1 are '
            'composed from two distinct pinned mock histories; no contract '
            'binds settle-resale to claim-1 or list-1 or defines any '
            'cross-settlement waterfall, priority or offset.'
        ),
    },
    {
        'id': 'refund-netting-and-credit-exposure',
        'contract_clause': 'docs/contracts/CREDIT_ADVANCE_F04.md#5, #7.11, #7.12',
        'contract_status': 'NOT_BOUND',
        'owner': 'Astra / User/legal',
        'statement': (
            'F04 freezes claim-1 open_face at 10,001 KRW and preserves '
            '10,000 KRW reserved and outstanding exposure with 0 repaid '
            'across the resale distribution, partial refund binding and '
            'partial mock acceptance; refund-credit netting, limit '
            'recalculation, tolerance thresholds, product limits and legal '
            'refund/debtor responsibility remain contract-undefined and '
            'NOT_BOUND (repair=NONE).'
        ),
    },
]

ALWAYS_FALSE_FLAGS = (
    'funds_executed',
    'bank_debit_observed',
    'economic_finality_claimed',
    'repayment_observed',
    'legal_debtor_bound',
    'durable',
    'admission_granted',
    'right_cancelled',
    'external_return_closed',
    'ownership_mutated',
    'ticket_ownership_authoritative',
)


def _read(rel_path: str) -> bytes:
    return (_ROOT / rel_path).read_bytes()


def _resolve(documents: dict, ref: str):
    if type(ref) is not str or ref.count('#') != 1:
        raise AssertionError('invalid reference syntax: ' + repr(ref))
    path, pointer = ref.split('#')
    if path not in documents or not pointer.startswith('/'):
        raise AssertionError('invalid reference target: ' + ref)
    node = documents[path]
    for token in pointer[1:].split('/'):
        token = token.replace('~1', '/').replace('~0', '~')
        if type(node) is list:
            if not token.isdigit():
                raise AssertionError('invalid array index in reference: ' + ref)
            node = node[int(token)]
        elif type(node) is dict:
            if token not in node:
                raise AssertionError('missing key in reference: ' + ref)
            node = node[token]
        else:
            raise AssertionError('non-container in reference: ' + ref)
    return node


def _load_sources(source_pins: list, read=_read) -> dict:
    expected = [{'path': path, 'sha256': digest} for path, digest in SOURCE_PINS]
    if canonical(source_pins) != canonical(expected):
        raise AssertionError('source_pins membership/order/digest mismatch')
    documents = {}
    for path, digest in SOURCE_PINS:
        raw = read(path)
        actual = sha256(raw).hexdigest()
        if actual != digest:
            raise AssertionError(f'source digest drift for {path}: {actual} != {digest}')
        documents[path] = decode_json(raw.decode('utf-8'))
    return documents


def _validate_receipt_refs(receipt_refs: dict, documents: dict) -> dict:
    exact_fields(receipt_refs, set(RECEIPT_REFS), 'receipt_refs')
    for key, expected_ref in RECEIPT_REFS.items():
        if receipt_refs[key] != expected_ref:
            raise AssertionError(
                f'receipt_ref association mismatch for {key}: '
                f'{receipt_refs[key]} != {expected_ref}'
            )

    resolved = {key: _resolve(documents, ref) for key, ref in receipt_refs.items()}

    # Original settlement (RART steps 9, 18, 19)
    for key, op, step_idx, expected_refund in (
        ('original_commit', 'commit', 9, (0, 0, 0, 0)),
        ('original_bind_refund', 'bind_refund', 18, (4000, 0, 4000, 0)),
        (
            'original_mock_acceptance',
            'observe_mock_cancel_acceptance',
            19,
            (4000, 1500, 2500, 1500),
        ),
    ):
        receipt = resolved[key]
        if receipt.get('applied') != op or receipt.get('duplicate') is not False:
            raise AssertionError(f'{key} receipt operation mismatch')
        if receipt.get('funds_executed') is not False:
            raise AssertionError(f'{key} funds_executed must be false')
        settlement = receipt['settlement']
        claim = settlement['claim']
        if settlement['settlement_id'] != 'claim-1' or settlement['phase'] != 'COMMITTED':
            raise AssertionError(f'{key} settlement identity/phase mismatch')
        if claim['distributed_cash'] != 0 or claim['obligations'][0]['outstanding'] != 10001:
            raise AssertionError(f'{key} claim-1 must remain undistributed')
        actual_refund = (
            claim['refund_face'],
            claim['refund_accepted'],
            claim['refund_outstanding'],
            claim['pg_adjustment_outstanding'],
        )
        if actual_refund != expected_refund:
            raise AssertionError(f'{key} refund tuple mismatch: {actual_refund}')
        input_step = _resolve(documents, f'{RART_INPUTS}#/cases/0/steps/{step_idx}')
        if input_step['action'] != 'settlement_' + op:
            raise AssertionError(f'{key} RART input step action mismatch')

    # Ownership transfer receipt (RART step 17 — never diagnostic_snapshot/views)
    ownership_receipt = resolved['ownership_transfer']
    if 'views' in ownership_receipt or 'machines' in ownership_receipt:
        raise AssertionError('ownership_transfer must point at step-17 receipt, not diagnostic_snapshot')
    if ownership_receipt.get('applied') != 'accept_resale':
        raise AssertionError('ownership_transfer applied op must be accept_resale')
    for required_key in ('listing', 'evidence', 'right'):
        if type(ownership_receipt.get(required_key)) is not dict:
            raise AssertionError(f'ownership_transfer missing {required_key}')
    listing = ownership_receipt['listing']
    evidence = ownership_receipt['evidence']
    right = ownership_receipt['right']
    if (
        listing['listing_id'] != 'list-1'
        or listing['phase'] != 'TRANSFERRED'
        or listing['ownership_transferred'] is not True
        or listing['settlement_id'] is not None
        or listing['settlement_gate'] != 'UNBOUND'
    ):
        raise AssertionError('ownership_transfer listing mismatch')
    if evidence['transfer_id'] != 'transfer-1' or evidence['right_id'] != 'issue-1':
        raise AssertionError('ownership_transfer evidence mismatch')
    if right['right_id'] != 'issue-1' or right['holder_role'] != 'buyer-2' or right['version'] != 2:
        raise AssertionError('ownership_transfer right mismatch')

    # Resale settlement (commerce_journey_receipts steps 23 and 25 + SDK tuple vectors 19 and 21)
    for key, op, step_idx, vec_idx, expected_dist, expected_out in (
        ('resale_commit', 'commit', 23, 19, 0, (11880, 120)),
        ('resale_distribute', 'distribute', 25, 21, 12000, (0, 0)),
    ):
        receipt = resolved[key]
        if receipt.get('applied') != op or receipt.get('duplicate') is not False:
            raise AssertionError(f'{key} receipt operation mismatch')
        settlement = receipt['settlement']
        claim = settlement['claim']
        if settlement['settlement_id'] != 'settle-resale' or settlement['phase'] != 'COMMITTED':
            raise AssertionError(f'{key} settlement identity/phase mismatch')
        if claim['distributed_cash'] != expected_dist:
            raise AssertionError(f'{key} distributed_cash mismatch')
        actual_out = tuple(row['outstanding'] for row in claim['obligations'])
        if actual_out != expected_out:
            raise AssertionError(f'{key} obligation outstanding mismatch: {actual_out}')
        journey_input = _resolve(documents, f'{RESALE_JOURNEY_INPUT}#/steps/{step_idx}')
        sdk_vector = _resolve(documents, f'{RESALE_SDK_VECTORS}#/vectors/{vec_idx}')
        if journey_input['action'] != 'settlement_' + op or sdk_vector['envelope']['action'] != 'settlement_' + op:
            raise AssertionError(f'{key} journey/SDK action mismatch')
        if sdk_vector['expected']['receipt_ref'] != receipt_refs[key]:
            raise AssertionError(f'{key} SDK vector receipt_ref mismatch')

    return resolved


def _settlement_snapshot(machine: SettlementMachine, settlement_id: str) -> dict:
    view = machine.view(settlement_id)
    journal = machine.export_journal()
    restored = SettlementMachine.restore(journal)
    if restored.canonical_state() != machine.canonical_state():
        raise AssertionError(f'settlement restore mismatch for {settlement_id}')
    return {'view': view, 'journal': journal}


def _credit_checkpoint_snapshot(
    credit: CreditMachine,
    advance_id: str,
    claim_id: str,
    reader,
) -> dict:
    # Lazy import avoids top-level sys.path side effects from reference/economics.
    from test_economics_credit_consumer_vectors import _credit_snapshot

    restored = CreditMachine.restore(credit.export_journal(), settlement_source=reader)
    if restored.canonical_state() != credit.canonical_state():
        raise AssertionError('credit restore mismatch')
    try:
        return _credit_snapshot(credit, [advance_id], claim_id)
    except CreditError as error:
        if error.code != 'UNKNOWN_CLAIM':
            raise
        return {
            'views': [credit.view(advance_id)],
            'claim': {'error': {'type': type(error).__name__, 'code': error.code}},
            'journal': credit.export_journal(),
            'state_digest': credit.state_digest(),
        }


def build_document(
    inputs: dict = None,
    tolerance: int = 0,
    source_pins: list = None,
    read=_read,
) -> dict:
    """Replay both synthetic histories and return the complete canonical pack."""
    from test_economics_credit_consumer_vectors import _CapturedSettlementReader

    inputs = deepcopy(DEFAULT_INPUTS if inputs is None else inputs)
    if source_pins is None:
        source_pins = [{'path': path, 'sha256': digest} for path, digest in SOURCE_PINS]
    documents = _load_sources(source_pins, read=read)
    pinned = _validate_receipt_refs(inputs['receipt_refs'], documents)

    orig_in = inputs['original_settlement']
    resale_in = inputs['resale_settlement']
    adv_in = inputs['advance']
    group_id = inputs['exposure_group_id']
    limit = inputs['limit']

    orig_id = orig_in['settlement_id']
    resale_id = resale_in['settlement_id']
    adv_id = adv_in['advance_id']

    # 1. Commit original settlement claim-1 (never distributed).
    orig_keys = orig_in['idempotency_keys']
    orig_machine = SettlementMachine()
    orig_machine.initiate(
        orig_id,
        idempotency_key=orig_keys['initiate'],
        trade_id=orig_in['trade_id'],
        gross=orig_in['gross'],
        debtor_role=orig_in['debtor_role'],
        policy=orig_in['policy'],
    )
    orig_machine.authorize(orig_id, idempotency_key=orig_keys['authorize'])
    orig_machine.capture(orig_id, idempotency_key=orig_keys['capture'])
    orig_commit_receipt = orig_machine.commit(
        orig_id,
        idempotency_key=orig_keys['commit'],
        **orig_in['commit'],
    )
    if canonical(orig_commit_receipt['settlement']) != canonical(pinned['original_commit']['settlement']):
        raise AssertionError('replayed original commit does not match pinned RART step-9 receipt')

    committed_original = orig_machine.view(orig_id)
    reader = _CapturedSettlementReader({orig_id: committed_original})
    credit = CreditMachine(settlement_source=reader)
    resale_machine: SettlementMachine | None = None

    checkpoints = []

    def record(step_id: str) -> None:
        credit_snap = _credit_checkpoint_snapshot(credit, adv_id, orig_id, reader)
        orig_snap = _settlement_snapshot(orig_machine, orig_id)
        resale_snap = (
            None
            if resale_machine is None
            else _settlement_snapshot(resale_machine, resale_id)
        )
        if 'error' in credit_snap['claim']:
            shared_exp = None
            var_obs = None
        else:
            before_bytes = canonical({'credit': credit_snap, 'orig': orig_snap})
            shared_exp = observe_shared_exposure(
                group_id,
                credit_snap['views'],
                limit=limit,
            )
            var_obs = observe_settlement_variance(
                orig_snap['view']['claim'],
                credit_snap['claim'],
                tolerance=tolerance,
            )
            if before_bytes != canonical({'credit': credit_snap, 'orig': orig_snap}):
                raise AssertionError('pure observer mutated input snapshot at ' + step_id)
        checkpoints.append(
            {
                'step_id': step_id,
                'credit': credit_snap,
                'settlement_original': orig_snap,
                'settlement_resale': resale_snap,
                'shared_exposure': shared_exp,
                'variance': var_obs,
            }
        )

    # 2. F04 lifecycle on claim-1: offer -> approve -> bind_settlement -> draw.
    credit.offer(
        adv_id,
        idempotency_key='rart-offer',
        face=committed_original['claim'],
        amount=adv_in['amount'],
        beneficiary_role=adv_in['beneficiary_role'],
    )
    record('offer')

    credit.approve(adv_id, idempotency_key='rart-approve')
    record('approve')

    credit.bind_settlement(
        adv_id,
        idempotency_key='rart-bind',
        settlement_id=orig_id,
    )
    record('bind_settlement')

    credit.draw(
        adv_id,
        idempotency_key='rart-draw',
        draw_id=adv_in['draw_id'],
    )
    record('draw')

    # 3. Separate resale settlement commits (journey step 23).
    resale_keys = resale_in['idempotency_keys']
    resale_machine = SettlementMachine()
    resale_machine.initiate(
        resale_id,
        idempotency_key=resale_keys['initiate'],
        trade_id=resale_in['trade_id'],
        gross=resale_in['gross'],
        debtor_role=resale_in['debtor_role'],
        policy=resale_in['policy'],
    )
    resale_machine.authorize(resale_id, idempotency_key=resale_keys['authorize'])
    resale_machine.capture(resale_id, idempotency_key=resale_keys['capture'])
    resale_commit_receipt = resale_machine.commit(
        resale_id,
        idempotency_key=resale_keys['commit'],
        **resale_in['commit'],
    )
    if canonical(resale_commit_receipt['settlement']) != canonical(pinned['resale_commit']['settlement']):
        raise AssertionError('replayed resale commit does not match pinned journey step-23 receipt')
    record('commit')

    # 4. Resale transfer ownership evidence observed (RART step 17 receipt).
    ownership = {
        key: deepcopy(pinned['ownership_transfer'][key])
        for key in ('listing', 'evidence', 'right')
    }
    record('accept')

    # 5. Separate resale settlement distributes (journey step 25).
    resale_dist_receipt = resale_machine.distribute(
        resale_id,
        idempotency_key=resale_keys['distribute'],
        order=list(resale_in['distribution_order']),
    )
    if canonical(resale_dist_receipt['settlement']) != canonical(pinned['resale_distribute']['settlement']):
        raise AssertionError('replayed resale distribute does not match pinned journey step-25 receipt')
    record('distribute')

    # 6. Original settlement claim-1 binds partial REQUESTER refund (RART step 18).
    orig_refund_receipt = orig_machine.bind_refund(
        orig_id,
        idempotency_key=orig_keys['bind_refund'],
        **orig_in['refund'],
    )
    if canonical(orig_refund_receipt['settlement']) != canonical(pinned['original_bind_refund']['settlement']):
        raise AssertionError('replayed bind_refund does not match pinned RART step-18 receipt')
    record('bind_refund')

    # 7. Original settlement claim-1 observes partial mock cancellation acceptance (RART step 19).
    orig_accept_receipt = orig_machine.observe_mock_cancel_acceptance(
        orig_id,
        idempotency_key=orig_keys['observe_mock_cancel_acceptance'],
        **orig_in['acceptance'],
    )
    if canonical(orig_accept_receipt['settlement']) != canonical(pinned['original_mock_acceptance']['settlement']):
        raise AssertionError('replayed mock acceptance does not match pinned RART step-19 receipt')
    record('observe_mock_cancel_acceptance')

    return {
        'fixture_version': FIXTURE_VERSION,
        'fixture_kind': FIXTURE_KIND,
        'synthetic_only': True,
        'contract': CONTRACT,
        'tolerance': tolerance,
        'source_pins': source_pins,
        'inputs': inputs,
        'cases': [
            {
                'case_id': CASE_ID,
                'expected_result': {
                    'ok': {
                        'checkpoints': checkpoints,
                        'ownership': ownership,
                        'settlement_link': deepcopy(SETTLEMENT_LINK),
                        'characterizations': deepcopy(CHARACTERIZATIONS),
                    }
                },
            }
        ],
    }


def _check_obligation_arithmetic(claim: dict) -> None:
    obligations = claim['obligations']
    if not obligations:
        raise AssertionError('obligations list must be non-empty')
    face_sum = 0
    for row in obligations:
        if row['outstanding'] != row['face'] - row['distributed'] - row['cancelled_unpaid']:
            raise AssertionError('obligation arithmetic mismatch: ' + repr(row))
        face_sum += row['face']
    if face_sum != claim['gross']:
        raise AssertionError(f"obligation face sum {face_sum} != gross {claim['gross']}")


def _check_always_false(node) -> None:
    if type(node) is dict:
        for flag in ALWAYS_FALSE_FLAGS:
            if flag in node and node[flag] is not False:
                raise AssertionError(f'always-false flag {flag} is {node[flag]!r}')
        for value in node.values():
            _check_always_false(value)
    elif type(node) is list:
        for item in node:
            _check_always_false(item)


class CapitalRefundAfterResaleExposureTests(unittest.TestCase):
    def setUp(self):
        self.raw = _read(PACK)
        self.pack = decode_json(self.raw.decode('utf-8'))
        self.assertEqual(canonical(self.pack), self.raw)

    def test_checkpoint_replay(self):
        exact_fields(
            self.pack,
            {
                'fixture_version',
                'fixture_kind',
                'synthetic_only',
                'contract',
                'tolerance',
                'source_pins',
                'inputs',
                'cases',
            },
            'pack',
        )
        self.assertEqual(self.pack['fixture_version'], FIXTURE_VERSION)
        self.assertEqual(self.pack['fixture_kind'], FIXTURE_KIND)
        self.assertIs(self.pack['synthetic_only'], True)
        self.assertEqual(self.pack['contract'], CONTRACT)
        self.assertIs(type(self.pack['tolerance']), int)
        self.assertEqual(self.pack['tolerance'], 0)

        rebuilt = build_document(
            inputs=self.pack['inputs'],
            tolerance=self.pack['tolerance'],
            source_pins=self.pack['source_pins'],
        )
        self.assertEqual(self.raw, canonical(rebuilt))

        self.assertEqual(len(self.pack['cases']), 1)
        case = self.pack['cases'][0]
        exact_fields(case, {'case_id', 'expected_result'}, 'case')
        self.assertEqual(case['case_id'], CASE_ID)
        ok = case['expected_result']['ok']
        exact_fields(
            ok,
            {'checkpoints', 'ownership', 'settlement_link', 'characterizations'},
            'expected_result.ok',
        )

        checkpoints = ok['checkpoints']
        self.assertEqual(tuple(cp['step_id'] for cp in checkpoints), STEP_IDS)
        by_step = {cp['step_id']: cp for cp in checkpoints}

        # Pre-draw checkpoints (offer, approve, bind_settlement)
        for step_id, expected_phase, expected_settlement_id in (
            ('offer', 'OFFERED', None),
            ('approve', 'APPROVED', None),
            ('bind_settlement', 'APPROVED', 'claim-1'),
        ):
            cp = by_step[step_id]
            view, = cp['credit']['views']
            self.assertEqual(view['phase'], expected_phase)
            self.assertEqual(view['settlement_id'], expected_settlement_id)
            self.assertIs(view['snapshot_frozen'], False)
            self.assertEqual(
                (view['open_face'], view['reserved_open'], view['residual_unreserved']),
                (10001, 0, 10001),
            )
            self.assertEqual(
                (view['drawn_exposure'], view['outstanding_exposure'], view['repaid_exposure']),
                (0, 0, 0),
            )
            self.assertEqual(
                cp['credit']['claim'],
                {'error': {'type': 'CreditError', 'code': 'UNKNOWN_CLAIM'}},
            )
            self.assertIsNone(cp['settlement_resale'])
            self.assertIsNone(cp['shared_exposure'])
            self.assertIsNone(cp['variance'])

        # Post-draw checkpoints (draw through observe_mock_cancel_acceptance)
        frozen_credit_bytes = canonical(by_step['draw']['credit'])
        frozen_exposure_bytes = canonical(by_step['draw']['shared_exposure'])
        for step_id in STEP_IDS[3:]:
            cp = by_step[step_id]
            # Frozen credit snapshot and shared exposure remain byte-identical.
            self.assertEqual(canonical(cp['credit']), frozen_credit_bytes, step_id)
            self.assertEqual(canonical(cp['shared_exposure']), frozen_exposure_bytes, step_id)

            view, = cp['credit']['views']
            claim = cp['credit']['claim']
            self.assertEqual(view['phase'], 'DRAWN')
            self.assertIs(view['snapshot_frozen'], True)
            self.assertIs(claim['snapshot_frozen'], True)
            self.assertEqual(
                (claim['open_face'], claim['reserved_open'], claim['residual_unreserved']),
                (10001, 10000, 1),
            )
            self.assertEqual(
                (view['open_face'], view['reserved_open'], view['residual_unreserved']),
                (10001, 10000, 1),
            )
            self.assertEqual(
                (view['drawn_exposure'], view['outstanding_exposure'], view['repaid_exposure']),
                (10000, 10000, 0),
            )
            self.assertEqual(
                [entry['op'] for entry in cp['credit']['journal']],
                ['offer', 'approve', 'bind_settlement', 'draw'],
            )

            exposure = cp['shared_exposure']
            self.assertEqual((exposure['claim_count'], exposure['advance_count']), (1, 1))
            self.assertEqual(
                exposure['observable'],
                {
                    'group_open_face': 10001,
                    'group_reserved_open': 10000,
                    'group_residual_unreserved': 1,
                    'group_drawn_exposure': 10000,
                    'group_outstanding_exposure': 10000,
                    'group_repaid_exposure': 0,
                },
            )
            self.assertEqual(exposure['limit'], 100000)
            self.assertIs(exposure['within_limit'], True)
            self.assertEqual(
                exposure['mapping'],
                {'code': 'SHARED_EXPOSURE_NOT_BOUND', 'contract_status': 'NOT_BOUND', 'repair': 'NONE'},
            )
            self.assertEqual(exposure['refund_component'], 'NOT_BOUND')
            self.assertIs(exposure['fail_closed'], True)
            self.assertIs(exposure['mutates_state'], False)
            self.assertIs(exposure['authorizes_exposure'], False)
            self.assertIs(exposure['legal_debtor_bound'], False)

            variance = cp['variance']
            self.assertEqual((variance['claim_id'], variance['trade_id']), ('claim-1', 'trade-claim-1'))
            self.assertEqual((variance['variance'], variance['sign']), (0, 'ZERO'))
            self.assertEqual(variance['tolerance'], 0)
            self.assertIs(variance['within_tolerance'], True)
            self.assertEqual(
                variance['observable'],
                {'settlement_outstanding': 10001, 'credit_open_face': 10001},
            )
            self.assertEqual(
                variance['mapping'],
                {'code': 'SETTLEMENT_VARIANCE_NOT_BOUND', 'contract_status': 'NOT_BOUND', 'repair': 'NONE'},
            )
            self.assertEqual(variance['refund_component'], 'NOT_BOUND')
            self.assertIs(variance['fail_closed'], True)
            self.assertIs(variance['mutates_state'], False)
            self.assertIs(variance['authorizes_exposure'], False)

        # Original settlement claim-1 stays undistributed across every checkpoint.
        expected_refund_by_step = {
            'offer': ('NONE', 0, 0, 0, 0, 4),
            'approve': ('NONE', 0, 0, 0, 0, 4),
            'bind_settlement': ('NONE', 0, 0, 0, 0, 4),
            'draw': ('NONE', 0, 0, 0, 0, 4),
            'commit': ('NONE', 0, 0, 0, 0, 4),
            'accept': ('NONE', 0, 0, 0, 0, 4),
            'distribute': ('NONE', 0, 0, 0, 0, 4),
            'bind_refund': ('REQUESTER', 4000, 0, 4000, 0, 5),
            'observe_mock_cancel_acceptance': ('REQUESTER', 4000, 1500, 2500, 1500, 6),
        }
        for step_id, (bearer, r_face, r_acc, r_out, pg_adj, j_len) in expected_refund_by_step.items():
            orig = by_step[step_id]['settlement_original']
            self.assertEqual(len(orig['journal']), j_len, step_id)
            orig_claim = orig['view']['claim']
            _check_obligation_arithmetic(orig_claim)
            self.assertEqual(orig_claim['distributed_cash'], 0, step_id)
            self.assertEqual(orig_claim['obligations'][0]['outstanding'], 10001, step_id)
            self.assertEqual(
                (
                    orig_claim['refund_bearer_policy'],
                    orig_claim['refund_face'],
                    orig_claim['refund_accepted'],
                    orig_claim['refund_outstanding'],
                    orig_claim['pg_adjustment_outstanding'],
                ),
                (bearer, r_face, r_acc, r_out, pg_adj),
                step_id,
            )

        # Resale settlement settle-resale commits then distributes in full.
        self.assertIsNone(by_step['draw']['settlement_resale'])
        for step_id in ('commit', 'accept'):
            resale = by_step[step_id]['settlement_resale']
            self.assertEqual(len(resale['journal']), 4, step_id)
            resale_claim = resale['view']['claim']
            _check_obligation_arithmetic(resale_claim)
            self.assertEqual(resale_claim['distributed_cash'], 0, step_id)
            self.assertEqual(
                [(row['payee'], row['outstanding']) for row in resale_claim['obligations']],
                [('organizer-1', 11880), ('platform-1', 120)],
                step_id,
            )
        for step_id in ('distribute', 'bind_refund', 'observe_mock_cancel_acceptance'):
            resale = by_step[step_id]['settlement_resale']
            self.assertEqual(len(resale['journal']), 5, step_id)
            resale_claim = resale['view']['claim']
            _check_obligation_arithmetic(resale_claim)
            self.assertEqual(resale_claim['distributed_cash'], 12000, step_id)
            self.assertEqual(resale_claim['undistributed_cash'], 0, step_id)
            self.assertEqual(
                [(row['payee'], row['outstanding']) for row in resale_claim['obligations']],
                [('organizer-1', 0), ('platform-1', 0)],
                step_id,
            )

        # Ownership evidence and Class B NOT_BOUND characterizations.
        ownership = ok['ownership']
        exact_fields(ownership, {'listing', 'evidence', 'right'}, 'ownership')
        self.assertEqual(ownership['listing']['listing_id'], 'list-1')
        self.assertIsNone(ownership['listing']['settlement_id'])
        self.assertEqual(ownership['listing']['settlement_gate'], 'UNBOUND')
        self.assertIs(ownership['listing']['ownership_transferred'], True)
        self.assertEqual(ownership['evidence']['transfer_id'], 'transfer-1')
        self.assertEqual(ownership['right']['holder_role'], 'buyer-2')
        self.assertEqual(ownership['right']['version'], 2)

        link = ok['settlement_link']
        self.assertEqual(link, SETTLEMENT_LINK)
        self.assertEqual(link['contract_status'], 'NOT_BOUND')

        chars = ok['characterizations']
        self.assertEqual(
            [item['id'] for item in chars],
            [
                'refund-versus-ownership',
                'resale-distribution-versus-original-refund',
                'refund-netting-and-credit-exposure',
            ],
        )
        for item in chars:
            exact_fields(
                item,
                {'id', 'contract_clause', 'contract_status', 'owner', 'statement'},
                'characterization',
            )
            self.assertEqual(item['contract_status'], 'NOT_BOUND')

        _check_always_false(self.pack)

    def test_negative_control_swapped_commit_and_distribution_receipt_refs(self):
        documents = _load_sources(self.pack['source_pins'])
        mutated = deepcopy(self.pack['inputs']['receipt_refs'])
        mutated['resale_commit'], mutated['resale_distribute'] = (
            mutated['resale_distribute'],
            mutated['resale_commit'],
        )
        with self.assertRaisesRegex(AssertionError, 'receipt_ref association mismatch for resale_commit'):
            _validate_receipt_refs(mutated, documents)

    def test_negative_control_distributed_original_claim_rejected(self):
        # Distributing claim-1 contradicts the pinned RART receipts (distributed_cash == 0)
        # and creates a non-zero settlement variance (-10001) against the frozen F04 face.
        orig_in = self.pack['inputs']['original_settlement']
        keys = orig_in['idempotency_keys']
        machine = SettlementMachine()
        machine.initiate(
            orig_in['settlement_id'],
            idempotency_key=keys['initiate'],
            trade_id=orig_in['trade_id'],
            gross=orig_in['gross'],
            debtor_role=orig_in['debtor_role'],
            policy=orig_in['policy'],
        )
        machine.authorize(orig_in['settlement_id'], idempotency_key=keys['authorize'])
        machine.capture(orig_in['settlement_id'], idempotency_key=keys['capture'])
        machine.commit(
            orig_in['settlement_id'],
            idempotency_key=keys['commit'],
            **orig_in['commit'],
        )
        machine.distribute(
            orig_in['settlement_id'],
            idempotency_key='neg-distribute-claim-1',
            order=['organizer'],
        )
        distributed_view = machine.view(orig_in['settlement_id'])
        self.assertEqual(distributed_view['claim']['distributed_cash'], 10001)
        self.assertEqual(distributed_view['claim']['obligations'][0]['outstanding'], 0)

        frozen_claim = self.pack['cases'][0]['expected_result']['ok']['checkpoints'][3]['credit']['claim']
        var_obs = observe_settlement_variance(distributed_view['claim'], frozen_claim, tolerance=0)
        self.assertEqual((var_obs['variance'], var_obs['sign'], var_obs['within_tolerance']), (-10001, 'NEGATIVE', False))

        # Substituting a distributed claim-1 receipt into the pinned RART source fails validation.
        documents = _load_sources(self.pack['source_pins'])
        documents[RART_RECEIPTS]['cases'][0]['steps'][9]['receipt']['settlement'] = distributed_view
        with self.assertRaisesRegex(AssertionError, 'claim-1 must remain undistributed'):
            _validate_receipt_refs(self.pack['inputs']['receipt_refs'], documents)

    def test_negative_control_ownership_crossed_with_diagnostic_snapshot(self):
        documents = _load_sources(self.pack['source_pins'])
        diag_ref = f'{RART_RECEIPTS}#/cases/0/steps/17/diagnostic_snapshot/views'
        # Verify the diagnostic snapshot pointer actually resolves in the pinned fixture,
        # so rejection proves pointer validation rather than an unresolvable path.
        diag_node = _resolve(documents, diag_ref)
        self.assertIsInstance(diag_node, dict)
        self.assertIn('resale_right', diag_node)

        mutated = deepcopy(self.pack['inputs']['receipt_refs'])
        mutated['ownership_transfer'] = diag_ref
        with self.assertRaisesRegex(AssertionError, 'receipt_ref association mismatch for ownership_transfer'):
            _validate_receipt_refs(mutated, documents)

    def test_negative_control_source_pin_digest_drift(self):
        with self.assertRaisesRegex(AssertionError, 'source digest drift'):
            _load_sources(
                self.pack['source_pins'],
                read=lambda path: _read(path) + b'\n' if path == RART_RECEIPTS else _read(path),
            )

    def test_negative_control_variance_against_resale_settlement_refused(self):
        checkpoints = self.pack['cases'][0]['expected_result']['ok']['checkpoints']
        resale_claim = checkpoints[4]['settlement_resale']['view']['claim']
        frozen_claim_1 = checkpoints[4]['credit']['claim']
        with self.assertRaises(VarianceObservationError) as ctx:
            observe_settlement_variance(resale_claim, frozen_claim_1, tolerance=0)
        self.assertEqual(ctx.exception.code, 'VIEW_BINDING_CONFLICT')


if __name__ == '__main__':
    unittest.main()
