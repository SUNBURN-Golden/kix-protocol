"""Offline navigation validation only; no fixture writer or consumer invocation.

Import helper modules, never their TestCase classes. Existing replay suites own
behavioral evidence; this companion preserves their identities and limitations.
"""
from __future__ import annotations

import ast
import copy
import hashlib
from pathlib import Path
import re
import sys
import unittest
from functools import lru_cache

_HERE = str(Path(__file__).resolve().parent)
_REPO_ROOT = str(Path(__file__).resolve().parents[2])
for _entry in (_HERE, _REPO_ROOT):
    if _entry not in sys.path:
        sys.path.append(_entry)

import test_commerce_journey_receipts as journey
import test_commerce_temporal_vectors as temporal
import test_commerce_historical_receipt_vectors as historical
import test_commerce_entry_resale_order_vectors as ordering
import test_commerce_bound_issuance_vectors as issuance
import test_commerce_bound_resale_vectors as resale
import test_commerce_resale_expiry_vectors as expiry
import test_commerce_admission_cancellation_vectors as cancellation
import test_commerce_hold_release_vectors as hold_release
import test_commerce_linked_refund_vectors as linked_refund
import test_commerce_late_payment_after_cancel_vectors as late_payment
import test_commerce_payment_ref_scope_vectors as payment_ref_scope
import test_commerce_resale_buyer_release_vectors as resale_buyer_release
import test_commerce_admission_replay_after_resale_vectors as admission_replay
import test_commerce_replaced_admission_binding_vectors as replaced_admission
import test_commerce_admission_journal_after_transfer_vectors as admission_journal
import test_commerce_cross_order_issuance_vectors as cross_order_issuance
import test_commerce_two_gate_admission_vectors as two_gate_admission
import test_commerce_credential_read_after_resale_vectors as credential_read
import test_commerce_refund_after_resale_transfer_vectors as refund_after_resale
from integration_gate.catalogue import load_catalogue
from reference.booking_resale_admission import commerce_tuple_assertions as commerce
from mock_gates import _canonical

ROOT = journey.ROOT
INDEX = 'docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json'
BINDING = 'docs/status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json'
PRODUCER = 'docs/status/PRODUCER_QUALIFICATION_TUPLE_V1.json'
READ_TRANSPORT = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
RESALE_ENTRY = 'reference/booking_resale_admission/fixtures/commerce_resale_entry_evidence_v1.json'
PRESENTATION_AFTER_CONSUME = (
    'reference/booking_resale_admission/fixtures/commerce_presentation_after_consume_v1.json'
)
ENTRY_AFTER_DELISTING = (
    'reference/booking_resale_admission/fixtures/commerce_entry_after_delisting_v1.json'
)
LISTING_LOSS = 'reference/booking_resale_admission/fixtures/commerce_listing_loss_recovery_v1.json'
BUYER_HOLD_RECOVERY = 'reference/booking_resale_admission/fixtures/commerce_buyer_hold_recovery_v1.json'
LOST_DELISTING_RECEIPT = (
    'reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json'
)
RELISTED_TICKET_READS = (
    'reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json'
)
CLOSED_RESALE_TICKET = (
    'reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json'
)
BUYER_RELIST_AFTER_CLOSE = (
    'reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json'
)
ADMISSION_READ_AFTER_LOSS = (
    'reference/booking_resale_admission/fixtures/commerce_admission_read_after_loss_v1.json'
)
REFUND_RECEIPT_RECOVERY = (
    'reference/booking_resale_admission/fixtures/commerce_refund_receipt_recovery_v1.json'
)
REFUND_LOST_REPLY = (
    'reference/booking_resale_admission/fixtures/commerce_refund_acceptance_lost_reply_v1.json'
)
ISSUANCE_READ_AFTER_LOSS = (
    'reference/booking_resale_admission/fixtures/commerce_issuance_read_after_loss_v1.json'
)
ISSUANCE_LOST_REPLY = (
    'reference/booking_resale_admission/fixtures/commerce_issuance_lost_reply_v1.json'
)
PAYMENT_LOSS_BOOKING_READS = (
    'reference/booking_resale_admission/fixtures/commerce_payment_loss_booking_reads_v1.json'
)
PAYMENT_TO_ENTRY_READS = (
    'reference/booking_resale_admission/fixtures/commerce_payment_to_entry_reads_v1.json'
)
PAYMENT_TO_ENTRY_CUTS = (
    ('wrong-primary-amount', 4, 0), ('payment-B', 5, 0), ('wrong-adoption-payment', 7, 1),
    ('adopt-B', 7, 2), ('authorize-B', 8, 3), ('consume-B', 9, 4),
)
PAYMENT_OBSERVATION_LOST_REPLY = (
    'reference/booking_resale_admission/fixtures/commerce_payment_observation_lost_reply_v1.json'
)
CANCEL_LOSS_READS = 'reference/booking_resale_admission/fixtures/commerce_cancel_loss_reads_v1.json'
INITIAL_HOLD_LOSS = 'reference/booking_resale_admission/fixtures/commerce_initial_hold_loss_v1.json'
CANCEL_LOST_REPLY = 'reference/booking_resale_admission/fixtures/commerce_cancel_lost_reply_v1.json'
ISSUANCE_COLLISION_READS = 'reference/booking_resale_admission/fixtures/commerce_issuance_collision_reads_v1.json'
ISSUANCE_COLLISION_CASES = ('distinct-issuance', 'issuance-collision')
CROSS_SHOW_PAYMENT_READS = (
    'reference/booking_resale_admission/fixtures/commerce_cross_show_payment_reads_v1.json'
)
RESALE_PAYMENT_READS = (
    'reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json'
)
RESALE_PAYMENT_RECOVERY = (
    'reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json'
)
RESALE_PAYMENT_CHECKPOINTS = ('reuse-primary', 'resale-payment', 'transfer')
COMPETING_RESALE_BUYER = (
    'reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json'
)
COMPETING_RESALE_CHECKPOINTS = (
    ('hold-before-recipient', 'resale_hold_buy', 'RECIPIENT_MISMATCH', 3),
    ('recipient-hold', 'resale_hold_buy', None, 4),
    ('competing-hold', 'resale_hold_buy', 'BUYER_HOLD_LOCKED', 4),
    ('competing-payment', 'resale_observe_resale_payment', 'BUYER_MISMATCH', 4),
    ('recipient-payment', 'resale_observe_resale_payment', None, 5),
    ('transfer', 'resale_accept_resale', None, 6),
)
ORIGINAL_BOOKING_READS = (
    'reference/booking_resale_admission/fixtures/commerce_original_booking_after_resale_v1.json'
)
REPLACEMENT_ADMISSION_READS = (
    'reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json'
)
ADMISSION_EXPIRY_CUTOFF = (
    'reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json'
)
CROSS_TICKET_ADMISSION = (
    'reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json'
)
CROSS_TICKET_CONSUME = 'reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json'
CROSS_LISTING_TRANSFER = (
    'reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json'
)
CROSS_LISTING_CHECKPOINTS = ('accept-A', 'accept-B-conflict')
REUSED_SLOT_BOOKING_READS = (
    'reference/booking_resale_admission/fixtures/commerce_reused_slot_booking_reads_v1.json'
)
PAID_EXPIRY_READS = 'reference/booking_resale_admission/fixtures/commerce_paid_expiry_reads_v1.json'
RELEASE_REPLAY_MARKET_READS = (
    'reference/booking_resale_admission/fixtures/commerce_release_replay_market_reads_v1.json'
)
EXPIRED_LISTING_READS = (
    'reference/booking_resale_admission/fixtures/commerce_expired_listing_reads_v1.json'
)
TRANSFER_RECOVERY_AND_HOLDER = (
    'reference/booking_resale_admission/fixtures/commerce_transfer_recovery_and_holder_v1.json'
)
TRANSFER_LOST_REPLY = 'reference/booking_resale_admission/fixtures/commerce_transfer_lost_reply_v1.json'
TRANSFER_TARGET = 'resale-market/market-accept'
TRANSFER_PAYMENT = 'resale-market/market-pay'
TRANSFER_RECEIPT_REF = commerce.MARKET_RECEIPTS + '#/receipts/resale-market~1market-accept'
REFUSED_TRANSFER_RECOVERY = (
    'reference/booking_resale_admission/fixtures/commerce_refused_transfer_recovery_v1.json'
)
WITHHELD_RESALE_REFUSAL = (
    'reference/booking_resale_admission/fixtures/commerce_withheld_resale_refusal_v1.json'
)
REFUSED_TRANSFER_WRITES = (
    (22, 'booking-resale/accept-A-before-commit', 'rejection_code'),
    (23, 'booking-resale/settle-resale-commit', 'receipt'),
    (24, 'booking-resale/accept-A', 'receipt'),
)
REFUSED_TRANSFER_CASES = (
    ('refusal-withheld-after-dispatch', 'after_dispatch'),
    ('refusal-delivered', 'none'),
)
REFUSED_TRANSFER_RECOVERY_STEPS = (
    {'request-cut-A-1': 'UNKNOWN'},
    {'request-cut-A-2': 'CUT_AVAILABLE', 'recover-A-1': 'UNKNOWN', 'recover-A-2': 'ACCEPTED'},
)
REFUND_RECEIPT_REF = (
    'reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/38/receipt'
)
READ_BINDING_FIELDS = ('manifest_sha256', 'method', 'path', 'query')
RESALE_ENTRY_BINDINGS = {
    'resale_presentation': (13, 'commerce-resale-read-transport-1', '/x-kix-contract-only/read/get_presentation',
                            'get_presentation', 'local fixture resale reads only'),
    'venue_credential': (6, 'read-model-reference-1', '/x-kix-contract-only/local-call', 'get_credential', 'none'),
}
ADMISSION_LOSS_BINDINGS = {
    'get_admission': (5, 'read-model-reference-1', '/x-kix-contract-only/local-call', 'get_admission', 'none'),
    'get_operation_recovery': (15, 'commerce-resale-read-transport-1',
                               '/x-kix-contract-only/read/get_operation_recovery', 'get_operation_recovery',
                               'local fixture resale reads only'),
}
RESERVE_B_READ_BINDINGS = {
    'get_booking': (1, 'read-model-reference-1', '/x-kix-contract-only/local-call', 'get_booking', 'none'),
    'get_credential': RESALE_ENTRY_BINDINGS['venue_credential'],
}
SHOW_READ_BINDING = (0, 'read-model-reference-1', '/x-kix-contract-only/local-call', 'get_show', 'none')
BOOKING_SHOW_BINDINGS = {'get_booking': RESERVE_B_READ_BINDINGS['get_booking'], 'get_show': SHOW_READ_BINDING}
REPLACEMENT_ADMISSION_BINDINGS = {
    'get_booking': RESERVE_B_READ_BINDINGS['get_booking'],
    'get_admission': ADMISSION_LOSS_BINDINGS['get_admission'],
}
REPLACEMENT_ADMISSION_CHECKPOINTS = (
    (8, 'authorize', 'receipt'),
    (11, 'replace', 'receipt'),
    (12, 'consume-old-gate', 'rejection_code'),
    (13, 'consume-old-request', 'rejection_code'),
    (14, 'consume', 'receipt'),
)
CROSS_TICKET_CHECKPOINTS = ('authorize-A', 'authorize-B-conflict', 'consume-A')
CROSS_TICKET_CONSUME_CHECKPOINTS = ('authorize-B-gate-2', 'consume-A', 'consume-B-conflict', 'consume-B')
CROSS_TICKET_BINDINGS = {
    f'{label}-{ticket}': REPLACEMENT_ADMISSION_BINDINGS[f'get_{label}']
    for ticket in ('A', 'B') for label in ('booking', 'admission')
}
REUSED_SLOT_BINDINGS = {
    'reserve-1': RESERVE_B_READ_BINDINGS['get_booking'],
    'reserve-2': RESERVE_B_READ_BINDINGS['get_booking'],
    'show-1': SHOW_READ_BINDING,
}
REUSED_SLOT_CHECKPOINTS = ((10, 'payment-b'), (11, 'issue-b'), (15, 'consume-b'))
PAID_EXPIRY_CHECKPOINTS = (
    (4, 'payment', 5, 1000000, None),
    (6, 'reservation-expire', 6, 1900000, None),
    (7, 'issue-late', 6, 1900000, 'RESERVATION_EXPIRED'),
    (8, 'cancel-late', 6, 1900000, 'COMPENSATION_UNDEFINED'),
)
LISTING_READ_BINDINGS = {
    query: (position, 'commerce-resale-read-transport-1', f'/x-kix-contract-only/read/{query}', query,
            'local fixture resale reads only')
    for position, query in ((10, 'list_open_listings'), (11, 'get_listing'))
}
DELISTING_CHECKPOINTS = (
    (11, 'authorize-listed', {
        'listing_receipt': '8/receipt', 'adoption_receipt': '10/receipt',
        'authorization_refusal': '11/rejection_code',
    }),
    (12, 'cancel-list', {'cancellation_receipt': '12/receipt'}),
    (13, 'authorize-after-cancel', {'authorization_receipt': '13/receipt'}),
)
RELEASE_REPLAY_CHECKPOINTS = (
    ('release-hold', 5),
    ('resale-hold-fresh', 6),
    ('replay-release-hold', 6),
    ('resale-payment', 7),
    ('transfer', 8),
)
EXPIRED_LISTING_CHECKPOINTS = (
    ('unpaid-listing-expiry', ((8, 'list', 3), (9, 'resale-expire', 4), (10, 'replay-list', 4))),
    ('paid-listing-expiry', ((8, 'list', 3), (10, 'resale-expire', 5), (11, 'replay-list', 5),
                             (12, 'replay-payment', 5))),
)
LOSS_CASES = (
    ('loss-before-dispatch', 'before_dispatch'),
    ('loss-after-dispatch', 'after_dispatch'),
)
REFUND_POINT_BINDING = (7, 'read-model-reference-1', '/x-kix-contract-only/local-call',
                        'get_settlement', 'none')
TRANSFER_RIGHT_BINDING = (12, 'commerce-resale-read-transport-1', '/x-kix-contract-only/read/get_right',
                          'get_right', 'local fixture resale reads only')
ISSUANCE_COLLISION_BINDINGS = {
    'get_booking': RESERVE_B_READ_BINDINGS['get_booking'],
    'right-buyer-2': TRANSFER_RIGHT_BINDING,
    'right-buyer-3': TRANSFER_RIGHT_BINDING,
}
ORIGINAL_BOOKING_BINDINGS = {
    'get_booking': RESERVE_B_READ_BINDINGS['get_booking'],
    'right-buyer-A': TRANSFER_RIGHT_BINDING,
    'right-buyer-B': TRANSFER_RIGHT_BINDING,
}
REFUND_AFTER_RESALE_READS = (
    'reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json'
)
REFUND_AFTER_RESALE_CHECKPOINTS = (
    (18, 'bind-refund', 'settlement_bind_refund'),
    (19, 'observe-mock-acceptance', 'settlement_observe_mock_cancel_acceptance'),
)
REFUND_AFTER_RESALE_BINDINGS = {
    'get_booking': RESERVE_B_READ_BINDINGS['get_booking'],
    'get_settlement': REFUND_POINT_BINDING,
    'get_right': TRANSFER_RIGHT_BINDING,
    'get_credential': RESALE_ENTRY_BINDINGS['venue_credential'],
    'list_open_listings': LISTING_READ_BINDINGS['list_open_listings'],
}
# Fixed pairings independent of the companion record, reusing pinned modules.
PACKS = (
    ('journey', journey, 'CommerceJourneyReceiptTests', 'test_complete_output_bytes', 44),
    ('temporal', temporal, 'CommerceTemporalVectorTests', 'test_complete_output_bytes_and_references', 39),
    ('historical', historical, 'CommerceHistoricalReceiptVectorTests', 'test_complete_output_bytes_and_references', 54),
    ('entry_resale_order', ordering, 'CommerceEntryResaleOrderVectorTests', 'test_complete_output_bytes_and_references', 29),
    ('bound_issuance', issuance, 'CommerceBoundIssuanceVectorTests', 'test_complete_output_bytes_and_references', 25),
    ('bound_resale', resale, 'CommerceBoundResaleVectorTests', 'test_complete_output_bytes_and_references', 49),
    ('resale_expiry', expiry, 'CommerceResaleExpiryVectorTests', 'test_complete_output_bytes_and_references', 27),
    ('admission_cancellation', cancellation, 'CommerceAdmissionCancellationVectorTests', 'test_complete_output_bytes_and_references', 26),
    ('hold_release', hold_release, 'CommerceHoldReleaseVectorTests', 'test_complete_output_bytes_and_references', 30),
    ('linked_refund', linked_refund, 'CommerceLinkedRefundVectorTests', 'test_complete_output_bytes_and_references', 18),
    ('late_payment_after_cancel', late_payment, 'CommerceLatePaymentAfterCancelVectorTests',
     'test_complete_output_bytes_and_references', 16),
    ('payment_ref_scope', payment_ref_scope, 'CommercePaymentRefScopeVectorTests',
     'test_complete_output_bytes_and_references', 16),
    ('resale_buyer_release', resale_buyer_release, 'CommerceResaleBuyerReleaseVectorTests',
     'test_complete_output_bytes_and_references', 16),
    ('admission_replay_after_resale', admission_replay, 'CommerceAdmissionReplayAfterResaleVectorTests',
     'test_complete_output_bytes_and_references', 18),
    ('replaced_admission_binding', replaced_admission, 'CommerceReplacedAdmissionBindingVectorTests',
     'test_complete_output_bytes_and_references', 15),
    ('admission_journal_after_transfer', admission_journal, 'CommerceAdmissionJournalAfterTransferVectorTests',
     'test_complete_output_bytes_and_references', 2),
    ('cross_order_issuance', cross_order_issuance, 'CommerceCrossOrderIssuanceVectorTests',
     'test_complete_output_bytes_and_references', 2),
    ('two_gate_admission', two_gate_admission, 'CommerceTwoGateAdmissionVectorTests',
     'test_complete_output_bytes_and_references', 8),
    ('credential_read_after_resale', credential_read, 'CommerceCredentialReadAfterResaleVectorTests',
     'test_complete_output_bytes_and_references', 4),
    ('refund_after_resale_transfer', refund_after_resale, 'CommerceRefundAfterResaleTransferVectorTests',
     'test_complete_output_bytes_and_references', 20),
)
TOTAL_ENTRIES = 458
QUALIFICATION = {
    'semanticConsumerStatus': 'HOLD_SEMANTIC',
    'bootstrapIsConsumerAcceptance': False,
    'readQueries': {'count': 13, 'status': 'NOT_BOUND'},
    'sd1': {'id': 'SD1', 'owner': 'User', 'userOwned': True, 'status': 'OPEN', 'resolved': False},
    'externalConsumerAcceptance': 'UNVERIFIED',
    'policyValues': 'UNDETERMINED_WITH_EXISTING_OWNERS',
}
NON_CLAIMS = [
    'Non-normative navigation only; no interface, adapter or consumer integration.',
    'BOOTSTRAP is not consumer acceptance; semantic consumption remains HOLD_SEMANTIC.',
    'Binding statuses are copied unchanged; later evidence does not promote BOOTSTRAP_SCHEMA_BOUND.',
    'All 13 reads remain NOT_BOUND; diagnostic snapshots are local observations, not published reads.',
    'SD1 remains OPEN and User-owned; no waiver, option or verifier order is selected.',
    'External kix-commerce-apps acceptance remains UNVERIFIED; no consumer invocation was performed.',
    'Source-informed in-process mock evidence is not clean-room independence or A2 non-author review.',
    'Historical receipts are first results and can differ from later state; replay grants no new authority.',
    'Rejected-key retention is process-local, not durable recovery evidence.',
    'Synthetic clocks, prices and fees are examples, not approved defaults; policy values remain UNDETERMINED with existing owners.',
    'Digests establish byte identity, not authenticity, durability, finality, legal compliance or production readiness.',
    'No real funds, real PG/bank/KYC calls, public endpoints, Sui testnet/mainnet or production runtime.',
    'Local checks do not substitute for hosted exact-head KTX/KIX CI or independent review.',
]
LIMITATIONS = {
    'journey': ['One ordered 44-step in-process mock journey; not exhaustive behavior or consumer acceptance.'],
    'temporal': ['Synthetic expiry and stale-ownership histories; no wall-clock or chain-currentness guarantee.'],
    'historical': ['First receipt snapshots differ from later state; diagnostics are test-only and reads remain NOT_BOUND.'],
    'entry_resale_order': ['Synthetic resale/admission ordering; local observations do not establish venue admission or ownership finality.'],
    'bound_issuance': ['Mock settlement binding, commitment and explicit issuance are separate facts; rejected-key retention is process-local.'],
    'bound_resale': ['Mock settlement binding, commitment and explicit transfer are separate facts; rejected-key retention is process-local.'],
    'resale_expiry': ['Synthetic unpaid/paid listing expiry preserves payment facts and historical receipts; no compensation, relisting or transfer policy is defined.'],
    'admission_cancellation': ['Synthetic cancellation/adoption ordering preserves issued credentials; rejected-key retention is process-local and legal effects remain UNDETERMINED—User/legal.'],
    'hold_release': ['Synthetic expired HELD reservations retain their slot until explicit release; historical replay preserves current reuse and rejected-key retention is process-local.'],
    'linked_refund': ['Partial mock cancellation acceptance adjusts the linked settlement while preserving cash and the issued right. Compensation policy is UNDETERMINED with Astra and JunTae. Legal refund liability is UNDETERMINED with JunTae and legal counsel.'],
    'late_payment_after_cancel': [
        'The refusals apply to the synthetic reservation command. Actual provider facts remain subject to STATE_LIFECYCLE.md §3.',
        'Compensation is UNDETERMINED with Astra and JunTae. Refund liability and actual late-fact custody are outside this history.',
    ],
    'payment_ref_scope': [
        'Payment reference scope is observed across two shows in one in-process mock host. Cross-channel exclusivity, provider identity and funds finality are outside this evidence.',
        'Rejected-key retention is process-local. Product TTLs, fees and compensation remain UNDETERMINED with Astra and JunTae, and provider and legal terms remain with their existing owners.',
    ],
    'resale_buyer_release': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. The resale_release_hold binding is BOOTSTRAP_SCHEMA_BOUND.',
        'The release replay preserves its first LISTED receipt while the current listing retains the fresh BUY_HELD hold. Payment observation and transfer are separate mock effects.',
    ],
    'admission_replay_after_resale': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. The replay is a first receipt and gives no current admission authority.',
        'The fresh version-1 consume returns STALE_VERSION. Current ownership and accepted journals are test-harness evidence from one in-process host.',
    ],
    'replaced_admission_binding': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. The gate and request checks use one replacement authorization and synthetic time.',
        'Detached diagnostics describe one in-process host. Product TTLs, fees and compensation remain UNDETERMINED with Astra and the User, and legal and provider terms retain their existing owners.',
    ],
    'admission_journal_after_transfer': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. Both entries index published checkpoint receipts with separate local diagnostics.',
        'A journal match records historical replay equality only. The explicit transfer makes both diagnostics return STALE_VERSION with zero new consumptions.',
    ],
    'cross_order_issuance': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. Each branch replays the same pinned payment-2 checkpoint in a fresh in-process host.',
        'The receipt and refusal describe local issuance binding. Both preserve the transferred resale right and record zero admission consumption.',
    ],
    'two_gate_admission': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. Both gate orders start from the same paid, issued and unconsumed checkpoint in fresh in-process hosts.',
        'The first gate consumes once at a synthetic pre-expiry clock. The evidence covers sequential calls within each host. Cross-host fencing, venue admission and production clock policy are outside its scope.',
    ],
    'credential_read_after_resale': [
        'Four in-process local-call read envelopes accompany existing write receipts under HOLD_SEMANTIC.',
        'The admission watermark covers the admission machine. Presentation freshness also depends on resale state and grants no admission authority.',
    ],
    'refund_after_resale_transfer': [
        'Non-normative mock evidence with semantic consumption on HOLD_SEMANTIC. Post-resale refund binding and partial mock cancellation acceptance are observed on the original settlement while ownership stays with buyer-2 at version 2 (AGENTS.md §8 B characterization).',
        'Admission-during-refund is explicitly not asserted or decided (owned by plan-commerce-admission-during-refund), and refund is not treated as returning ownership. Compensation policy, legal refund liability, accounting and provider facts remain UNDETERMINED with existing owners.',
    ],
}
ENTRY_KEYS = {'case_id', 'step_id', 'action', 'input_ref', 'outcome_ref',
              'outcome_kind', 'binding_ref', 'binding_status'}


def _read(path):
    return (ROOT / path).read_bytes()


def _check(condition, message):
    if not condition:
        raise AssertionError(message)


def _same(left, right):
    # Preserve JSON scalar types (False != 0, True != 1).
    return _canonical(left) == _canonical(right)


def _resolve(documents, ref):
    try:
        path, pointer = ref.split('#')
        node = documents[path]
        _check(pointer.startswith('/'), 'reference pointer')
        for part in pointer[1:].split('/'):
            part = part.replace('~1', '/').replace('~0', '~')
            node = node[int(part)] if isinstance(node, list) else node[part]
        return node
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise AssertionError('unresolvable reference: ' + str(ref)) from exc


def _pin_check(pin, path, read, label):
    _check(type(pin) is dict and pin.get('path') == path, label + ' path association')
    raw = read(path)
    _check(_same(pin, journey._pin(path, raw)), label + ' digest/pin drift')
    return journey._decode(raw)


@lru_cache(maxsize=1)
def _parse_replay_source(path, source):
    return ast.parse(source, filename=path)


def _check_replay_location(replay, path, class_name, method, read):
    _check(replay == {'path': path, 'symbol': class_name + '.' + method}, 'replay location')
    tree = _parse_replay_source(path, read(path))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    _check(len(classes) == 1 and sum(isinstance(node, ast.FunctionDef) and node.name == method
                                   for node in classes[0].body) == 1, 'replay symbol absent')


def _transfer_read_sources(fixture, case_index, read):
    _check(fixture['record_schema_version'] == 'kix-commerce-transfer-recovery-and-holder/1',
           'read pair identity')
    source = fixture['source_write']
    historical = _pin_check({key: source[key] for key in ('path', 'sha256', 'gitBlob')},
                            TRANSFER_LOST_REPLY, read, 'transfer historical write')
    _check((source['profile_revision'], source['recovery_lookup'], historical['recovery_lookup']) ==
           ('commerce-fixture-8ba7f6c-1', 'NOT_BOUND', 'NOT_BOUND'), 'transfer historical write claim')
    for document in (fixture, historical):
        _check(tuple((case['id'], case['fault_point']) for case in document['cases']) == LOSS_CASES,
               'transfer loss branch identity/order')
    case = fixture['cases'][case_index]
    caller_ref = f'{TRANSFER_LOST_REPLY}#/expected_caller'
    producer_ref = f'{TRANSFER_LOST_REPLY}#/cases/{case_index}/producer_evidence'
    _check((case['caller_observation_ref'], case['producer_evidence_ref']) == (caller_ref, producer_ref),
           'transfer write association')
    caller = _resolve({TRANSFER_LOST_REPLY: historical}, caller_ref)
    evidence = _resolve({TRANSFER_LOST_REPLY: historical}, producer_ref)
    _check(_same(evidence['dispatches'], case_index) and
           evidence['hidden_receipt_id'] == (TRANSFER_TARGET if case_index else None),
           'transfer dispatch association')
    vector_source = historical['source_vector']
    vector_pin = {key: vector_source[key] for key in ('path', 'sha256', 'gitBlob')}
    corpus = _pin_check(vector_pin, commerce.VECTORS, read, 'transfer source vector')
    targets = [row for row in corpus['vectors'] if row['id'] == vector_source['id'] == TRANSFER_TARGET]
    _check(len(targets) == 1 and targets[0]['setup'][-1] == TRANSFER_PAYMENT, 'transfer source vector association')
    envelope = targets[0]['envelope']
    _check(_same(caller, {
        'operationId': envelope['operationId'], 'idempotency_key': envelope['body']['idempotency_key'],
        'receipt': None, 'outcome': 'UNKNOWN', 'attempts': 1, 'follow_up_calls': 0,
    }), 'transfer caller observation association')
    _check(_same(fixture['recovery_request'], {
        'actor': envelope['actor'], 'operation_id': envelope['operationId'],
        'subject': {'action': envelope['action'], 'field': 'transfer_id',
                    'id': envelope['body']['transfer_id']},
    }), 'transfer recovery identity association')

    market = _pin_check(historical['source_market_receipts'], commerce.MARKET_RECEIPTS, read,
                        'transfer market receipts')
    _check(market['fixture'] == vector_pin, 'transfer market receipt source association')
    right = market['receipts'][TRANSFER_TARGET if case_index else TRANSFER_PAYMENT]['right']
    _check(_same(evidence['right'], {key: right[key] for key in ('right_id', 'holder_role', 'version')}),
           'transfer historical holder association')
    return market, right


def _validate_transfer_point(name, observation, response, binding, right):
    buyer = name.removeprefix('right-')
    _check(binding['request_subject'] == 'right_id' and
           _same(observation['request'], {'actor': buyer, 'right_id': right['right_id']}),
           'transfer right request association')
    if buyer == right['holder_role']:
        _check(_same(observation['http_status'], 200), 'transfer holder HTTP status')
        envelope, = binding['response_envelope']
        _check(set(response) == set(envelope['keys']), 'transfer holder response envelope')
        observed_right = response.get('body', {}).get('right')
        _check(isinstance(observed_right, dict) and observed_right.get('holder_role') == right['holder_role'],
               'transfer holder response association: holder role differs from pinned receipt')
        _check(_same(observed_right, right), 'transfer holder response association')
    else:
        _check(_same(observation['http_status'], 404) and
               _same(response, {'error': 'NOT_FOUND', 'rejected': True}),
               'transfer nonholder refusal')


def _validate_read_pair(pair, fixture_path, replay_method, case_index, read, *, checkpoint_right=None):
    fields = {'fixture', 'binding_index', 'replay_test', 'observations'}
    refused_transfer = fixture_path == REFUSED_TRANSFER_RECOVERY
    issuance_collision = fixture_path == ISSUANCE_COLLISION_READS
    cross_show_payment = fixture_path == CROSS_SHOW_PAYMENT_READS
    resale_payment = fixture_path == RESALE_PAYMENT_READS
    lost_delisting = fixture_path == LOST_DELISTING_RECEIPT
    resale_recovery = fixture_path in (RESALE_PAYMENT_RECOVERY, LOST_DELISTING_RECEIPT, BUYER_HOLD_RECOVERY, LISTING_LOSS)
    competing_resale = fixture_path == COMPETING_RESALE_BUYER
    original_booking = fixture_path == ORIGINAL_BOOKING_READS
    admission_checkpoints = fixture_path in (REPLACEMENT_ADMISSION_READS, ADMISSION_EXPIRY_CUTOFF)
    cross_ticket = fixture_path in (CROSS_TICKET_ADMISSION, CROSS_TICKET_CONSUME)
    cross_listing = fixture_path == CROSS_LISTING_TRANSFER
    after_consume = fixture_path == PRESENTATION_AFTER_CONSUME
    after_delisting = fixture_path == ENTRY_AFTER_DELISTING
    relisted_ticket = fixture_path == RELISTED_TICKET_READS
    closed_resale = fixture_path == CLOSED_RESALE_TICKET
    buyer_relist = fixture_path == BUYER_RELIST_AFTER_CLOSE
    payment_to_entry = fixture_path == PAYMENT_TO_ENTRY_READS
    refund_after_resale_reads = fixture_path == REFUND_AFTER_RESALE_READS
    booking_and_holder = issuance_collision or original_booking
    indexed_request = (booking_and_holder or cross_show_payment or resale_payment or competing_resale or
                       refund_after_resale_reads)
    if fixture_path in (REUSED_SLOT_BOOKING_READS, RELEASE_REPLAY_MARKET_READS, EXPIRED_LISTING_READS):
        fields.add('source_receipt_ref')
    if fixture_path == PAID_EXPIRY_READS or issuance_collision:
        fields.add('outcome_ref')
    if refused_transfer or resale_recovery:
        fields.update({'caller_observation_ref', 'producer_evidence_ref', 'write_outcome_refs'})
    if resale_recovery:
        fields.add('input_ref')
    if (original_booking or admission_checkpoints or cross_ticket or cross_listing or cross_show_payment or
            resale_payment or after_consume or after_delisting or relisted_ticket or closed_resale or
            buyer_relist or payment_to_entry or competing_resale or refund_after_resale_reads):
        fields.update({'input_ref', 'write_outcome_refs'})
    _check(type(pair) is dict and set(pair) == fields, 'read pair fields')
    fixture = _pin_check(pair['fixture'], fixture_path, read, 'read pair fixture')
    transport = _pin_check(pair['binding_index'], READ_TRANSPORT, read, 'read transport index')
    _check(fixture['normative'] is False and fixture['consumer'] == 'kix-commerce-apps', 'read pair identity')
    transfer = fixture_path == TRANSFER_RECOVERY_AND_HOLDER
    reserve_b = fixture_path in (ISSUANCE_READ_AFTER_LOSS, PAYMENT_LOSS_BOOKING_READS)
    reserve_c = fixture_path == CANCEL_LOSS_READS
    initial_hold = fixture_path == INITIAL_HOLD_LOSS
    booking_show = fixture_path in (INITIAL_HOLD_LOSS, CANCEL_LOSS_READS, REUSED_SLOT_BOOKING_READS,
                                    PAID_EXPIRY_READS)
    if fixture_path in (RESALE_ENTRY, PRESENTATION_AFTER_CONSUME):
        schema, case_id = (
            ('kix-commerce-presentation-after-consume/1', 'entry-consumption-before-resale')
            if after_consume else ('kix-commerce-resale-entry-evidence/1', 'transfer-stale-presentations')
        )
        _check(fixture['record_schema_version'] == schema and fixture['case_id'] == case_id, 'read pair identity')
        if after_consume:
            _check(len(transport['pending_product_reads']) == 7 and
                   all(item['status'] == 'NOT_BOUND' for item in transport['pending_product_reads']),
                   'post-consume pending read claim')
        observation_ref = f'{fixture_path}#/observations'
        expected_bindings = RESALE_ENTRY_BINDINGS
        recovery_statuses = {}
    elif resale_payment:
        _check((fixture['record_schema_version'], fixture['case_id']) ==
               ('kix-commerce-resale-payment-checkpoints/1', 'payment-ref-scope') and
               tuple(point['step_id'] for point in fixture['checkpoints']) == RESALE_PAYMENT_CHECKPOINTS,
               'resale payment checkpoint identity/order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = {'get_booking': RESERVE_B_READ_BINDINGS['get_booking'],
                             'get_listing': LISTING_READ_BINDINGS['get_listing']}
        recovery_statuses = {}
    elif resale_recovery:
        schema, case_id = (
            ('kix-commerce-listing-loss-recovery/1', 'listing-cancel-before-entry') if fixture_path == LISTING_LOSS else
            ('kix-commerce-buyer-hold-recovery/1', 'buyer-hold-recovery') if fixture_path == BUYER_HOLD_RECOVERY else
            ('kix-commerce-lost-delisting-receipt/1', 'listing-cancel-before-entry') if lost_delisting else
            ('kix-commerce-resale-payment-recovery/1', payment_ref_scope.CASE_ID)
        )
        _check((fixture['record_schema_version'], fixture['case_id']) == (schema, case_id) and
               tuple((case['id'], case['fault_point']) for case in fixture['cases']) == LOSS_CASES,
               'resale recovery branch identity/order')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        recovery_statuses = ({'request-cut': 'CUT_AVAILABLE', 'recover-first-receipt': 'ACCEPTED'}
                             if case_index else {'request-cut': 'UNKNOWN'})
        expected_bindings = dict.fromkeys(recovery_statuses, ADMISSION_LOSS_BINDINGS['get_operation_recovery'])
        if lost_delisting:
            expected_bindings.update(list_open_listings=LISTING_READ_BINDINGS['list_open_listings'],
                                     get_credential=RESALE_ENTRY_BINDINGS['venue_credential'])
        else:
            expected_bindings.update(get_listing=LISTING_READ_BINDINGS['get_listing'], get_right=TRANSFER_RIGHT_BINDING)
            if fixture_path == LISTING_LOSS:
                expected_bindings['get_credential'] = RESALE_ENTRY_BINDINGS['venue_credential']
            if fixture_path in (BUYER_HOLD_RECOVERY, LISTING_LOSS):
                expected_bindings['list_open_listings'] = LISTING_READ_BINDINGS['list_open_listings']
    elif competing_resale:
        _check((fixture['record_schema_version'], fixture['case_id']) ==
               ('kix-commerce-competing-resale-buyer/1', 'competing-resale-buyer') and
               [point['step_id'] for point in fixture['checkpoints']] ==
               [step_id for step_id, _, _, _ in COMPETING_RESALE_CHECKPOINTS],
               'competing resale checkpoint identity/order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = {'get_listing': LISTING_READ_BINDINGS['get_listing'],
                             'get_right': TRANSFER_RIGHT_BINDING}
        recovery_statuses = {}
    elif payment_to_entry:
        _check((fixture['record_schema_version'], fixture['case_id']) ==
               ('kix-commerce-payment-to-entry-reads/1', 'order-B') and
               [point['step_id'] for point in fixture['checkpoints']] == [cut[0] for cut in PAYMENT_TO_ENTRY_CUTS],
               'payment-to-entry checkpoint identity/order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        if case_index < 3:
            expected_bindings = RESERVE_B_READ_BINDINGS
        else:
            name = 'get_credential' if case_index == 3 else 'get_booking'
            expected_bindings = {name: RESERVE_B_READ_BINDINGS[name],
                                 'get_admission': ADMISSION_LOSS_BINDINGS['get_admission']}
        recovery_statuses = {}
    elif cross_listing:
        _check(fixture['record_schema_version'] == 'kix-commerce-cross-listing-transfer-id/1' and
               fixture['case_id'] == 'cross-listing-transfer-id' and
               tuple(row['step_id'] for row in fixture['checkpoints']) == CROSS_LISTING_CHECKPOINTS,
               'cross-listing checkpoint identity/order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = {
            'listing-A': LISTING_READ_BINDINGS['get_listing'], 'right-A': TRANSFER_RIGHT_BINDING,
            'listing-B': LISTING_READ_BINDINGS['get_listing'], 'right-B': TRANSFER_RIGHT_BINDING,
        }
        recovery_statuses = {}
    elif closed_resale:
        _check(fixture['record_schema_version'] == 'kix-commerce-closed-resale-ticket/1' and
               fixture['case_id'] == 'transfer-stale-presentations' and
               [row['step_id'] for row in fixture['checkpoints']] == ['admission-adopt', 'close'],
               'closed resale checkpoint identity/order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = {
            'get_listing': LISTING_READ_BINDINGS['get_listing'],
            'get_right': TRANSFER_RIGHT_BINDING,
            'get_credential': RESALE_ENTRY_BINDINGS['venue_credential'],
        }
        recovery_statuses = {}
    elif buyer_relist:
        _check(fixture['record_schema_version'] == 'kix-commerce-buyer-relist-after-close/1' and
               fixture['case_id'] == 'transfer-stale-presentations' and
               [row['step_id'] for row in fixture['checkpoints']] == ['close', 'relist-refused'],
               'buyer relist checkpoint identity/order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = {
            'get_right': TRANSFER_RIGHT_BINDING,
            'get_booking': RESERVE_B_READ_BINDINGS['get_booking'],
        }
        if case_index:
            expected_bindings.update(LISTING_READ_BINDINGS)
        recovery_statuses = {}
    elif refund_after_resale_reads:
        _check(fixture['record_schema_version'] == 'kix-commerce-refund-after-resale-transfer-reads/1' and
               fixture['record_kind'] == 'IN_PROCESS_MOCK_READ_VECTORS' and
               fixture['case_id'] == refund_after_resale.CASE and
               tuple((row['step_id'], row['action']) for row in fixture['checkpoints']) ==
               tuple((step_id, action) for _, step_id, action in REFUND_AFTER_RESALE_CHECKPOINTS),
               'refund-after-resale checkpoint identity/order')
        _check([row['status'] for row in transport['pending_product_reads']] == ['NOT_BOUND'] * 7,
               'refund-after-resale pending read claim')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = REFUND_AFTER_RESALE_BINDINGS
        recovery_statuses = {}
    elif after_delisting or relisted_ticket:
        schema, steps = (
            ('kix-commerce-relisted-ticket-reads/1', ['cancel-list', 'relist']) if relisted_ticket else
            ('kix-commerce-entry-after-delisting/1', [name for _, name, _ in DELISTING_CHECKPOINTS])
        )
        _check(fixture['record_schema_version'] == schema and
               fixture['case_id'] == 'listing-cancel-before-entry' and
               [row['step_id'] for row in fixture['checkpoints']] == steps, 'listing checkpoint identity/order')
        _check(len(transport['pending_product_reads']) == 7 and
               all(item['status'] == 'NOT_BOUND' for item in transport['pending_product_reads']),
               'listing pending read claim')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = {
            'list_open_listings': LISTING_READ_BINDINGS['list_open_listings'],
            'get_credential': RESALE_ENTRY_BINDINGS['venue_credential'],
        }
        if relisted_ticket:
            expected_bindings['listing-list-1'] = LISTING_READ_BINDINGS['get_listing']
            if case_index == 1:
                expected_bindings['listing-list-2'] = LISTING_READ_BINDINGS['get_listing']
        recovery_statuses = {}
    elif fixture_path == ADMISSION_READ_AFTER_LOSS:
        _check(fixture['record_schema_version'] == 'kix-commerce-admission-read-after-loss/1',
               'read pair identity')
        _check(tuple((case['id'], case['fault_point']) for case in fixture['cases']) == LOSS_CASES,
               'admission loss branch identity/order')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        expected_bindings = ADMISSION_LOSS_BINDINGS
        recovery_statuses = {'get_operation_recovery': 'UNKNOWN'}
    elif reserve_b:
        if fixture_path == ISSUANCE_READ_AFTER_LOSS:
            read_schema = 'kix-commerce-issuance-read-after-loss/1'
            write_path = ISSUANCE_LOST_REPLY
            write_label = 'issuance'
        else:
            read_schema = 'kix-commerce-payment-loss-booking-reads/1'
            write_path = PAYMENT_OBSERVATION_LOST_REPLY
            write_label = 'payment'
        _check(fixture['record_schema_version'] == read_schema, 'read pair identity')
        historical = _pin_check(fixture['source_write'], write_path, read, f'{write_label} historical write')
        _check(historical['recovery_lookup'] == 'NOT_BOUND', f'{write_label} historical write claim')
        for document in (fixture, historical):
            _check(tuple((case['id'], case['fault_point']) for case in document['cases']) == LOSS_CASES,
                   f'{write_label} loss branch identity/order')
        case = fixture['cases'][case_index]
        _check(case['caller_observation_ref'] == f'{write_path}#/expected_caller' and
               case['producer_evidence_ref'] == f'{write_path}#/cases/{case_index}/producer_evidence',
               f'{write_label} write association')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        expected_bindings = RESERVE_B_READ_BINDINGS
        recovery_statuses = {}
    elif reserve_c or initial_hold:
        schema = 'kix-commerce-initial-hold-loss/1' if initial_hold else 'kix-commerce-cancel-loss-reads/1'
        _check(fixture['record_schema_version'] == schema, 'read pair identity')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        expected_bindings = BOOKING_SHOW_BINDINGS
        recovery_statuses = {}
    elif fixture_path == REUSED_SLOT_BOOKING_READS:
        _check(fixture['record_schema_version'] == 'kix-commerce-reused-slot-booking-reads/1' and
               fixture['case_id'] == late_payment.CASE, 'reused slot read identity')
        _check([checkpoint['step_id'] for checkpoint in fixture['checkpoints']] ==
               [step_id for _, step_id in REUSED_SLOT_CHECKPOINTS], 'reused slot checkpoint order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = REUSED_SLOT_BINDINGS
        recovery_statuses = {}
    elif fixture_path == PAID_EXPIRY_READS:
        _check(fixture['record_schema_version'] == 'kix-commerce-paid-expiry-reads/1' and
               fixture['case_id'] == 'paid-reservation-expiry', 'paid expiry read identity')
        _check([checkpoint['step_id'] for checkpoint in fixture['checkpoints']] ==
               [name for _, name, *_ in PAID_EXPIRY_CHECKPOINTS], 'paid expiry checkpoint order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = BOOKING_SHOW_BINDINGS
        recovery_statuses = {}
    elif issuance_collision:
        _check(fixture['record_schema_version'] == 'kix-commerce-issuance-collision-reads/1' and
               tuple(case['id'] for case in fixture['cases']) == ISSUANCE_COLLISION_CASES,
               'issuance collision branch identity/order')
        _check(transport['pending_product_reads'] and
               all(item['status'] == 'NOT_BOUND' for item in transport['pending_product_reads']),
               'issuance collision pending read claim')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        expected_bindings = ISSUANCE_COLLISION_BINDINGS
        recovery_statuses = {}
    elif cross_show_payment:
        _check(fixture['record_schema_version'] == 'kix-commerce-cross-show-payment-reads/1' and
               fixture['case_id'] == payment_ref_scope.CASE_ID and len(fixture['checkpoints']) == 1,
               'cross-show payment checkpoint identity')
        _check([row['status'] for row in transport['pending_product_reads']] == ['NOT_BOUND'] * 7,
               'cross-show payment pending read claim')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = dict.fromkeys(('reserve-1', 'reserve-2'), RESERVE_B_READ_BINDINGS['get_booking'])
        recovery_statuses = {}
    elif original_booking:
        _check(fixture['record_schema_version'] == 'kix-commerce-original-booking-after-resale/1' and
               [checkpoint['step_id'] for checkpoint in fixture['checkpoints']] ==
               [step_id.split('/')[1] for _, step_id, _ in REFUSED_TRANSFER_WRITES],
               'original booking checkpoint identity/order')
        _check(len(transport['pending_product_reads']) == 7 and
               all(item['status'] == 'NOT_BOUND' for item in transport['pending_product_reads']),
               'original booking pending read claim')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = ORIGINAL_BOOKING_BINDINGS
        recovery_statuses = {}
    elif admission_checkpoints:
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = REPLACEMENT_ADMISSION_BINDINGS
        recovery_statuses = {}
    elif cross_ticket:
        case_id, checkpoints = (
            ('cross-ticket-admission-id', CROSS_TICKET_CHECKPOINTS) if fixture_path == CROSS_TICKET_ADMISSION
            else ('cross-ticket-consume', CROSS_TICKET_CONSUME_CHECKPOINTS)
        )
        _check(fixture['record_schema_version'] == f'kix-commerce-{case_id}/1' and
               fixture['case_id'] == case_id and tuple(row['step_id'] for row in fixture['checkpoints']) == checkpoints,
               'cross-ticket checkpoint identity/order')
        _check([row['status'] for row in transport['pending_product_reads']] == ['NOT_BOUND'] * 7,
               'cross-ticket pending read claim')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = CROSS_TICKET_BINDINGS
        recovery_statuses = {}
    elif fixture_path == RELEASE_REPLAY_MARKET_READS:
        _check(fixture['record_schema_version'] == 'kix-commerce-release-replay-market-reads/1' and
               fixture['case_id'] == resale_buyer_release.CASE_ID, 'release replay read identity')
        _check([checkpoint['step_id'] for checkpoint in fixture['checkpoints']] ==
               [step_id for step_id, _ in RELEASE_REPLAY_CHECKPOINTS], 'release replay checkpoint order')
        observation_ref = f'{fixture_path}#/checkpoints/{case_index}/observations'
        expected_bindings = LISTING_READ_BINDINGS
        recovery_statuses = {}
    elif fixture_path == EXPIRED_LISTING_READS:
        _check(fixture['record_schema_version'] == 'kix-commerce-expired-listing-reads/1',
               'expired listing read identity')
        _check([(case['id'], [row['step_id'] for row in case['checkpoints']]) for case in fixture['cases']] ==
               [(name, [step_id for _, step_id, _ in rows]) for name, rows in EXPIRED_LISTING_CHECKPOINTS],
               'expired listing case/checkpoint order')
        expiry_case, checkpoint_index = case_index
        observation_ref = f'{fixture_path}#/cases/{expiry_case}/checkpoints/{checkpoint_index}/observations'
        expected_bindings = LISTING_READ_BINDINGS
        recovery_statuses = {}
    elif transfer:
        market, transfer_right = _transfer_read_sources(fixture, case_index, read)
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        recovery_statuses = ({'request-cut': 'CUT_AVAILABLE', 'recover-first-receipt': 'ACCEPTED'}
                             if case_index else {'request-cut': 'UNKNOWN'})
        expected_bindings = {name: ADMISSION_LOSS_BINDINGS['get_operation_recovery']
                             for name in recovery_statuses}
        expected_bindings.update({'right-buyer-1': TRANSFER_RIGHT_BINDING, 'right-buyer-2': TRANSFER_RIGHT_BINDING})
    elif refused_transfer:
        _check(fixture['record_schema_version'] == 'kix-commerce-refused-transfer-recovery/1',
               'read pair identity')
        _check(_same(fixture['qualifications'], {
            'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED',
            'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
            'external_commerce_acceptance': 'UNVERIFIED',
        }), 'refused transfer qualifications')
        _check(tuple((case['id'], case['fault_point']) for case in fixture['cases']) == REFUSED_TRANSFER_CASES,
               'refused transfer branch identity/order')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        recovery_statuses = REFUSED_TRANSFER_RECOVERY_STEPS[case_index]
        expected_bindings = {name: ADMISSION_LOSS_BINDINGS['get_operation_recovery']
                             for name in recovery_statuses}
        expected_bindings['right-buyer-B' if case_index else 'right-buyer-A'] = TRANSFER_RIGHT_BINDING
    else:
        _check(fixture['record_schema_version'] == 'kix-commerce-refund-receipt-recovery/1',
               'read pair identity')
        _check(tuple((case['id'], case['fault_point']) for case in fixture['cases']) == LOSS_CASES,
               'refund loss branch identity/order')
        source = fixture['source_write']
        historical = _pin_check({key: source[key] for key in ('path', 'sha256', 'gitBlob')},
                                REFUND_LOST_REPLY, read, 'refund historical write')
        _check((source['profile_revision'], source['recovery_lookup'], historical['recovery_lookup']) ==
               ('commerce-fixture-8ba7f6c-1', 'NOT_BOUND', 'NOT_BOUND'), 'refund historical write claim')
        observation_ref = f'{fixture_path}#/cases/{case_index}/observations'
        recovery_statuses = ({'request-cut': 'UNKNOWN'} if case_index == 0 else
                             {'request-cut': 'CUT_AVAILABLE', 'recover-first-receipt': 'ACCEPTED'})
        expected_bindings = {name: ADMISSION_LOSS_BINDINGS['get_operation_recovery']
                             for name in recovery_statuses}
        expected_bindings['get_settlement'] = REFUND_POINT_BINDING
    _check(transport['record_schema_version'] == 'kix-commerce-read-binding-by-transport/1' and
           transport['normative'] is False, 'read transport identity')
    _check_replay_location(pair['replay_test'], 'integration_gate/test_offline_limits.py',
                           'CommerceGateDispatchTests', replay_method, read)
    docs = {fixture_path: fixture, READ_TRANSPORT: transport}
    observations = _resolve(docs, observation_ref)
    _check(observations.keys() == pair['observations'].keys() == expected_bindings.keys(),
           'read observation coverage')
    for name, (position, revision, path, query, grant) in expected_bindings.items():
        observation = observations[name]
        entry = pair['observations'][name]
        entry_fields = {'response_ref', 'binding_ref', 'grants'}
        if indexed_request:
            entry_fields.update({'binding_key', 'request'})
        _check(type(entry) is dict and set(entry) == entry_fields, 'read observation fields')
        if indexed_request:
            for field in ('binding_key', 'request'):
                _check(_same(entry[field], observation[field]), f'indexed read {field} association')
        response_ref = f'{observation_ref}/{name}/response'
        binding_ref = f'{READ_TRANSPORT}#/bindings/{position}'
        _check(entry['response_ref'] == response_ref, 'read response association')
        _check(entry['binding_ref'] == observation['binding_ref'] == binding_ref, 'read binding association')
        response = _resolve(docs, entry['response_ref'])
        binding = _resolve(docs, entry['binding_ref'])
        _check(transport['bindings'][position] is binding, 'resolved read binding association')
        unknown_credential = name == 'get_credential' and (reserve_b or (payment_to_entry and case_index < 3))
        unknown_booking = initial_hold and case_index == 0 and name == 'get_booking'
        transfer_point = (transfer or booking_and_holder) and query == 'get_right'
        missing_listing = fixture_path == LISTING_LOSS and not case_index and name == 'get_listing'
        if missing_listing:
            _check(_same(observation['http_status'], 404), 'listing loss get_listing status')
        elif transfer_point:
            _validate_transfer_point(name, observation, response, binding,
                                     checkpoint_right if booking_and_holder else transfer_right)
        else:
            _check(_same(observation['http_status'], 422 if unknown_credential or unknown_booking else 200),
                   'read response HTTP status')
        variants = [row for row in binding['response_envelope'] if set(row['keys']) == set(response)]
        if unknown_credential:
            label = 'payment-to-entry' if payment_to_entry else write_label
            _check(_same(response, {'error': 'UNKNOWN_RIGHT', 'rejected': True}), f'{label} credential rejection')
        elif unknown_booking:
            _check(_same(response, {'error': 'UNKNOWN_RESERVATION', 'rejected': True}),
                   'initial hold booking rejection')
        elif name in recovery_statuses:
            status = recovery_statuses[name]
            expected = {'status': status, 'retry_granted': False}
            body = response if status == 'UNKNOWN' else response.get('body')
            matches = [row for row in variants if _same({k: v for k, v in row.items() if k != 'keys'}, expected)]
            _check(_same(body, expected) and len(matches) == 1, f'read recovery {status} variant')
            if transfer:
                request = fixture['recovery_request']
                if name == 'request-cut':
                    request = {**request, 'request_cut': True}
                _check(binding['request_subject'] == 'subject' and _same(observation['request'], request),
                       'transfer recovery request association')
            if status == 'ACCEPTED':
                cut_step = 'request-cut-A-2' if refused_transfer else 'request-cut'
                _check(observation.get('through_from') ==
                       {'step': cut_step, 'response_pointer': '/accepted_through'},
                       'recovery cut association')
                if transfer:
                    _check(observation.get('receipt_ref') == TRANSFER_RECEIPT_REF, 'transfer receipt association')
                    receipt = _resolve({commerce.MARKET_RECEIPTS: market}, observation['receipt_ref'])
                    _check(receipt['applied'] == 'accept_resale' and receipt['right'] == transfer_right,
                           'transfer receipt association')
                elif fixture_path == REFUND_RECEIPT_RECOVERY:
                    _check(observation.get('receipt_ref') == REFUND_RECEIPT_REF, 'refund receipt association')
                    receipt_path = REFUND_RECEIPT_REF.split('#')[0]
                    journey_receipts = _pin_check(historical['source_journey_receipts'], receipt_path, read,
                                                  'refund journey receipts')
                    receipt = _resolve({receipt_path: journey_receipts}, observation['receipt_ref'])
                    _check(receipt['applied'] == 'observe_mock_cancel_acceptance', 'refund receipt association')
        elif not transfer_point and not missing_listing:
            _check(len(variants) == 1 and variants == binding['response_envelope'],
                   'read response envelope association')
        if fixture_path == REFUND_RECEIPT_RECOVERY:
            subject = 'body.settlement_id' if name == 'get_settlement' else 'subject'
            _check(binding['request_subject'] == subject, 'refund read subject association')
        if refused_transfer:
            subject = 'right_id' if query == 'get_right' else 'subject'
            _check(binding['request_subject'] == subject, 'refused transfer read subject association')
        if reserve_b:
            subject = 'body.right_id' if unknown_credential else 'body.reservation_id'
            _check(binding['request_subject'] == subject, f'{write_label} read subject association')
        local_booking = indexed_request and query == 'get_booking'
        if booking_show or local_booking:
            subject = 'body.show_id' if query == 'get_show' else 'body.reservation_id'
            _check(binding['request_subject'] == subject, 'booking/show read binding subject')
        if admission_checkpoints or cross_ticket or payment_to_entry:
            subject = 'body.reservation_id' if query == 'get_booking' else 'body.right_id'
            _check(binding['request_subject'] == subject, 'local-call admission read subject')
        if closed_resale or cross_listing or competing_resale:
            subject = {'get_listing': 'listing_id', 'get_right': 'right_id', 'get_credential': 'body.right_id'}
            _check(binding['request_subject'] == subject[query], 'resale read subject association')
        if resale_payment and query == 'get_listing':
            _check(binding['request_subject'] == 'listing_id', 'resale payment listing read subject')
        if resale_recovery:
            subject = {'get_operation_recovery': 'subject', 'get_listing': 'listing_id', 'get_right': 'right_id',
                       'list_open_listings': None, 'get_credential': 'body.right_id'}
            _check(binding['request_subject'] == subject[query], 'resale recovery read subject')
        if buyer_relist:
            subject = {'get_right': 'right_id', 'get_booking': 'body.reservation_id',
                       'get_listing': 'listing_id', 'list_open_listings': None}
            _check(binding['request_subject'] == subject[query], 'buyer relist read subject association')
        if refund_after_resale_reads:
            subject = {'get_booking': 'body.reservation_id', 'get_settlement': 'body.settlement_id',
                       'get_right': 'right_id', 'get_credential': 'body.right_id', 'list_open_listings': None}
            _check(binding['request_subject'] == subject[query], 'refund-after-resale read subject association')
        if (reserve_b or booking_show or local_booking or admission_checkpoints or cross_ticket or payment_to_entry or
                (refund_after_resale_reads and query in ('get_booking', 'get_settlement', 'get_credential'))):
            _check(binding['manifest_sha256'] == '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8',
                   'local-call read manifest pin')

        key = observation['binding_key']
        _check(type(key) is dict and set(key) == set(READ_BINDING_FIELDS), 'read binding key fields')
        _check((key['method'], key['path'], key['query']) == ('POST', path, query), 'read route association')
        matches = [row for row in transport['bindings'] if {field: row[field] for field in READ_BINDING_FIELDS} == key]
        _check(len(matches) == 1 and matches[0] is binding, 'read manifest/route key association')
        profiles = [profile for profile in transport['profiles'] if profile['profile_revision'] == revision]
        _check(len(profiles) == 1, 'read profile association')
        source = profiles[0]
        manifest_path = f'sdk/compat/manifests/manifest.{revision}.json'
        profile_path = f'sdk/compat/profiles/{revision}.profile.json'
        _check((source['manifest_path'], source['profile_path']) == (manifest_path, profile_path),
               'read profile path association')
        manifest_raw = read(manifest_path)
        _check(hashlib.sha256(manifest_raw).hexdigest() == source['manifest_sha256'] == key['manifest_sha256'],
               'read manifest pin drift')
        manifest = journey._decode(manifest_raw)
        profile_raw = read(profile_path)
        _check(hashlib.sha256(profile_raw).hexdigest() == manifest['profile_sha256'], 'read profile pin drift')
        profile = journey._decode(profile_raw)
        _check(profile['profile_revision'] == manifest['profile_revision'] == revision and
               profile['profile_kind'] == manifest['profile_kind'] == 'SEMANTIC_CONFORMANCE',
               'read profile identity')
        _check(entry['grants'] == binding['grants'] == source['grants'] == profile['grants'] == grant,
               'read grant association')
        if revision == 'read-model-reference-1':
            _check(source['semanticConsumerStatus'] == 'HOLD_SEMANTIC', 'local-call semantic claim')
    if reserve_c:
        _validate_cancel_loss_responses(fixture, case_index, read)
    if initial_hold:
        _validate_initial_hold_loss_responses(fixture, case_index, read)
    return fixture


def _validate_presentation_after_consume(pair, pack, documents, read):
    fixture = _validate_read_pair(pair, PRESENTATION_AFTER_CONSUME, 'test_presentation_after_consume', None, read)
    _check(set(fixture) == {
        'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'input_ref',
        'write_outcome_refs', 'observations',
    }, 'post-consume fixture fields')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'post-consume source pins')
    input_path, outcome_path = pack['input']['path'], pack['output']['path']
    case_pointer = '#/cases/1'
    _check(all(_resolve(documents, path + case_pointer)['id'] == fixture['case_id']
               for path in (input_path, outcome_path)), 'post-consume source case')

    refs, receipts = {}, {}
    for field, position, step_id, action in (
        ('payment_receipt', 4, 'payment', 'reservation_observe_payment'),
        ('issuance_receipt', 5, 'issue', 'reservation_issue'),
        ('consume_receipt', 12, 'consume', 'admission_consume'),
    ):
        pointer = f'{case_pointer}/steps/{position}'
        step = _resolve(documents, outcome_path + pointer)
        _check((step['id'], step['action'], step['input_ref']) ==
               (step_id, action, input_path + pointer + '/body'), 'post-consume source step')
        refs[field] = outcome_path + pointer + '/receipt'
        receipts[field] = _resolve(documents, refs[field])
    _check(_same(pair['write_outcome_refs'], refs) and _same(fixture['write_outcome_refs'], refs),
           'post-consume receipt association')
    input_ref = f'{input_path}{case_pointer}/steps/12/body'
    _check(pair['input_ref'] == fixture['input_ref'] == input_ref, 'post-consume input association')

    snapshot = _resolve(documents, f'{outcome_path}{case_pointer}/steps/12/diagnostic_snapshot')
    payment = receipts['payment_receipt']['reservation']
    issuance = receipts['issuance_receipt']['evidence']
    consume = receipts['consume_receipt']['credential']
    resale_right = snapshot['views']['resale_right']['right']
    comparison = {'right_id': 'issue-1', 'version': 1, 'holder_role': 'buyer-1'}
    _check(_same({key: issuance[key] for key in comparison}, comparison) and
           payment['reservation_id'] == consume['reservation_id'] and
           payment['payment_ref'] == issuance['payment_ref'] == resale_right['last_payment'],
           'post-consume payment and issuance association')

    observations = fixture['observations']
    resale_read = observations['resale_presentation']
    venue_read = observations['venue_credential']
    resale, venue = resale_read['response'], venue_read['response']
    _check(_same(resale_read['request'], {'actor': comparison['holder_role'], **comparison}) and
           _same(venue_read['request'], {
               'operationId': 'op-after-consume-credential', 'actor': consume['gate_role'],
               'action': 'get_credential', 'body': comparison,
           }), 'post-consume request association')
    _check(_same(resale['body']['right'], resale_right) and
           _same(resale['body']['presentation'], {
               **comparison, 'matches_current_right': True, 'current_version': resale_right['version'],
               'current_holder_role': resale_right['holder_role'], 'venue_credential_reissued': False,
               'admission_routing_production': False,
           }), 'resale result differs from pinned consume snapshot')
    _check(_same(venue['result'], snapshot['views']['presentation']) and
           _same(venue['result']['credential'], consume), 'venue result differs from pinned consume snapshot')

    machines = snapshot['machines']
    journals = {source: hashlib.sha256(_canonical(machine['journal']).encode()).hexdigest()
                for source, machine in machines.items()}
    resale_cut_fields = {'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>'}
    for observation, source, cut_fields, digest_input in (
        (resale_read, 'resale', resale_cut_fields, {'query': 'get_presentation', 'input': resale_read['request']}),
        (venue_read, 'admission', {}, {'action': 'get_credential', 'body': comparison}),
    ):
        response = observation['response']
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               'post-consume journal association')
        _check(_same(response['accepted_through'], {
            **cut_fields, 'journal_entries': len(machines[source]['journal']),
            'logical_time_ms': snapshot['views']['presentation']['logical_time_ms'],
        }), 'post-consume read cut association')
        _check(response['query_digest'] == hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
               'post-consume query digest')


def _validate_entry_after_delisting(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, ENTRY_AFTER_DELISTING, 'test_entry_after_delisting', checkpoint_index, read)
    _check(set(fixture) == {'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'checkpoints'},
           'delisting fixture fields')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'delisting source pins')
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
           'delisting checkpoint fields')

    input_path, outcome_path = pack['input']['path'], pack['output']['path']
    case_pointer = '#/cases/0'
    _check(all(_resolve(documents, path + case_pointer)['id'] == fixture['case_id']
               for path in (input_path, outcome_path)), 'delisting source case')
    outcomes = _resolve(documents, outcome_path + case_pointer + '/steps')
    number, step_id, source_refs = DELISTING_CHECKPOINTS[checkpoint_index]
    outcome = outcomes[number]
    input_ref = f'{input_path}{case_pointer}/steps/{number}/body'
    _check(outcome['id'] == step_id and pair['input_ref'] == checkpoint['input_ref'] == outcome['input_ref'] == input_ref,
           'delisting input association')
    refs = {label: f'{outcome_path}{case_pointer}/steps/{ref}' for label, ref in source_refs.items()}
    _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
           'delisting write outcome association')

    snapshot = outcome['diagnostic_snapshot']
    views = snapshot['views']
    venue = views['presentation']
    listed = step_id == 'authorize-listed'
    authorized = step_id == 'authorize-after-cancel'
    listing = outcomes[8]['receipt']['listing']
    listing_at_checkpoint = listing if listed else outcomes[12]['receipt']['listing']
    _check(_same(views['listing'], listing_at_checkpoint) and
           listing_at_checkpoint['phase'] == ('LISTED' if listed else 'CANCELLED') and
           outcomes[11]['rejection_code'] == 'LISTING_LOCKED', 'delisting source listing association')
    credential = outcome['receipt']['credential'] if authorized else outcomes[10]['receipt']['credential']
    _check(_same(venue['credential'], credential) and
           _same([credential['phase'], credential['admission_id'], credential['consume_id']],
                 ['AUTHORIZED', 'admit-after', None] if authorized else ['ELIGIBLE', None, None]),
           'delisting credential receipt association')

    comparison = {'right_id': 'issue-1', 'version': 1, 'holder_role': 'buyer-1'}
    presentation = venue['presentation']
    _check(_same({field: presentation[field] for field in comparison}, comparison) and
           presentation['fresh'] is (not listed) and
           presentation['decision'] == ('LISTING_LOCKED' if listed else None), 'delisting presentation association')
    summary_fields = ('listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase')
    page = {'entries': [{field: listing[field] for field in summary_fields}] if listed else [],
            'next_cursor': None, 'truncated': False}
    market_request = {'actor': 'viewer'}
    venue_request = {
        'operationId': 'op-delisting-credential-' + step_id, 'actor': 'gate-a',
        'action': 'get_credential', 'body': comparison,
    }
    machines = snapshot['machines']
    journals = {source: hashlib.sha256(_canonical(machine['journal']).encode()).hexdigest()
                for source, machine in machines.items()}
    resale_cut_fields = {'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>'}
    for query, request, source, cut_fields, digest_input, payload_key, payload, diagnostic in (
        ('list_open_listings', market_request, 'resale', resale_cut_fields,
         {'query': 'list_open_listings', 'input': market_request}, 'body', page,
         'market page differs from pinned delisting checkpoint'),
        ('get_credential', venue_request, 'admission', {},
         {'action': 'get_credential', 'body': comparison}, 'result', venue,
         'venue result differs from pinned delisting snapshot'),
    ):
        observation = checkpoint['observations'][query]
        _check(set(observation) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256'},
               'delisting observation fields')
        _check(_same(observation['request'], request), 'delisting request association')
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               'delisting journal association')
        response = observation['response']
        _check(_same(response[payload_key], payload), diagnostic)
        envelope = {'query': query} if source == 'admission' else {}
        _check(_same({field: value for field, value in response.items() if field != payload_key}, {
            **envelope,
            'read_schema_version': '0.1',
            'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query_digest': hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
            'accepted_through': {
                **cut_fields, 'journal_entries': len(machines[source]['journal']),
                'logical_time_ms': venue['logical_time_ms'],
            },
        }), 'delisting read envelope association')
    return checkpoint


def _validate_relisted_ticket_reads(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, RELISTED_TICKET_READS, 'test_relisted_ticket_reads', checkpoint_index, read)
    _check(set(fixture) == {
        'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'source_prefix',
        'relist_write', 'checkpoints',
    }, 'relisted ticket fixture fields')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'relisted ticket source pins')
    input_path, outcome_path = pack['input']['path'], pack['output']['path']
    case_pointer = '#/cases/0'
    _check(all(_resolve(documents, path + case_pointer)['id'] == fixture['case_id']
               for path in (input_path, outcome_path)), 'relisted ticket source case')
    input_steps = input_path + case_pointer + '/steps'
    outcome_steps = outcome_path + case_pointer + '/steps'
    _check(_same(fixture['source_prefix'], {
        'input_steps_ref': input_steps, 'outcome_steps_ref': outcome_steps, 'through_step': 12,
    }), 'relisted ticket source prefix')
    inputs, outcomes = (_resolve(documents, ref) for ref in (input_steps, outcome_steps))
    cancelled = outcomes[12]
    _check((outcomes[11]['rejection_code'], cancelled['id'], cancelled['input_ref']) ==
           ('LISTING_LOCKED', 'cancel-list', f'{input_steps}/12/body'), 'relisted ticket fork association')

    relist_body = {**inputs[8]['body'], 'listing_id': 'list-2', 'idempotency_key': 'relist'}
    first_listing = outcomes[8]['receipt']
    relist_receipt = {
        **first_listing,
        'listing': {**first_listing['listing'], 'listing_id': 'list-2'},
        'right': {**first_listing['right'], 'listing_id': 'list-2'},
    }
    _check(_same(fixture['relist_write'], {
        'envelope': {'operationId': 'op-relisted-write', 'actor': 'buyer-1',
                     'action': 'resale_list_resale', 'body': relist_body},
        'http_status': 200, 'receipt': relist_receipt,
    }), 'relisted ticket write association')

    relisted = checkpoint_index == 1
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
           'relisted ticket checkpoint fields')
    relist_ref = RELISTED_TICKET_READS + '#/relist_write'
    input_ref = f'{relist_ref}/envelope/body' if relisted else f'{input_steps}/12/body'
    refs = {label: f'{outcome_steps}/{number}/receipt' for label, number in (
        ('payment_receipt', 4), ('issuance_receipt', 5), ('cancellation_receipt', 12),
    )}
    if relisted:
        refs['relist_receipt'] = f'{relist_ref}/receipt'
    _check(pair['input_ref'] == checkpoint['input_ref'] == input_ref, 'relisted ticket input association')
    _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
           'relisted ticket write outcome association')

    snapshot = cancelled['diagnostic_snapshot']
    journals = {name: machine['journal'] for name, machine in snapshot['machines'].items()}
    if relisted:
        first_entry = outcomes[8]['diagnostic_snapshot']['machines']['resale']['journal'][-1]
        journals['resale'] = [*journals['resale'], {**first_entry, 'subject_id': 'list-2', 'idempotency_key': 'relist'}]
    _check([entry['op'] for entry in journals['admission']] == ['set_clock', 'adopt_issued'],
           'relisted ticket admission journal')
    hashes = {name: hashlib.sha256(_canonical(journal).encode()).hexdigest() for name, journal in journals.items()}

    listings = {'list-1': cancelled['receipt']['listing']}
    if relisted:
        listings['list-2'] = relist_receipt['listing']
    summary_fields = ('listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase')
    page = {'entries': [{field: listings['list-2'][field] for field in summary_fields}] if relisted else [],
            'next_cursor': None, 'truncated': False}
    venue = snapshot['views']['presentation']
    if relisted:
        venue = {**venue, 'presentation': {**venue['presentation'], 'fresh': False, 'decision': 'LISTING_LOCKED'}}
    comparison = {'right_id': 'issue-1', 'version': 1, 'holder_role': 'buyer-1'}
    venue_request = {
        'operationId': 'op-relisted-credential-' + checkpoint['step_id'],
        'actor': 'gate-a', 'action': 'get_credential', 'body': comparison,
    }
    reads = [('list_open_listings', 'list_open_listings', {'actor': 'viewer'}, page)]
    reads.extend(
        (f'listing-{listing_id}', 'get_listing', {'actor': 'buyer-1', 'listing_id': listing_id}, body)
        for listing_id, body in listings.items()
    )
    reads.append(('get_credential', 'get_credential', venue_request, venue))
    for name, query, request, payload in reads:
        observation = checkpoint['observations'][name]
        _check(set(observation) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256'},
               'relisted ticket observation fields')
        _check(_same(observation['request'], request), 'relisted ticket request association')
        _check(_same(observation['journal_sha256'], {'before': hashes, 'after': hashes}),
               'relisted ticket journal association')
        response = observation['response']
        if query == 'get_listing':
            _check(response['body'].get('listing_id') == request['listing_id'],
                   'relisted ticket listing detail request-to-response association')
        credential = query == 'get_credential'
        source = 'admission' if credential else 'resale'
        cut = {'journal_entries': len(journals[source]), 'logical_time_ms': venue['logical_time_ms']}
        digest_input = {'action': query, 'body': comparison} if credential else {'query': query, 'input': request}
        if not credential:
            cut.update(source='resale', generation='<process-local>', token='<process-local>')
        envelope = {'query': query, 'result': payload} if credential else {'body': payload}
        _check(_same(response, {
            **envelope, 'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query_digest': hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
            'accepted_through': cut,
        }), f'relisted ticket {name} checkpoint response association')


def _validate_initial_hold_loss_responses(fixture, case_index, read):
    _check(tuple((case['id'], case['fault_point']) for case in fixture['cases']) == LOSS_CASES,
           'initial hold loss branch identity/order')
    vector_pin = dict(fixture['source_vector'])
    vector_id = vector_pin.pop('id')
    _check(vector_id == 'booking-resale/reserve-A', 'initial hold vector identity')
    corpus = _pin_check(vector_pin, commerce.VECTORS, read, 'initial hold vector')
    targets = [row for row in corpus['vectors'] if row['id'] == vector_id]
    receipt_ref = f'{commerce.RECEIPTS}#/steps/2/receipt'
    _check(len(targets) == 1 and targets[0]['envelope']['action'] == 'reservation_hold' and
           targets[0]['expected']['receipt_ref'] == receipt_ref, 'initial hold vector receipt association')
    source = _pin_check(fixture['source_journey_receipts'], commerce.RECEIPTS, read, 'initial hold journey receipts')
    envelope = targets[0]['envelope']
    _check(_same(fixture['expected_caller'], {
        'operationId': envelope['operationId'], 'idempotency_key': envelope['body']['idempotency_key'],
        'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
    }), 'initial hold caller observation')
    case = fixture['cases'][case_index]
    evidence = case['producer_evidence']
    _check(evidence['hidden_receipt_ref'] == (receipt_ref if case_index else None),
           'initial hold hidden receipt association')
    receipt = source['steps'][2 if case_index else 1]['receipt']
    show = {key: value for key, value in receipt.items() if key != 'reservation'}
    show['applied'] = 'view_show'
    for query, actor, body, result in (
        ('get_booking', 'buyer-A', {'reservation_id': 'reserve-A'}, receipt.get('reservation')),
        ('get_show', 'organizer-1', {'show_id': 'show-journey'}, show),
    ):
        observation = case['observations'][query]
        _check(_same(observation['request'], {
            'operationId': f'op-{query.replace("_", "-")}-A-{case["id"]}',
            'actor': actor, 'action': query, 'body': body,
        }), 'initial hold loss request association')
        if query == 'get_booking' and case_index == 0:
            continue
        if query == 'get_show':
            slot = observation['response']['result']['show']['slots'][0]
            _check(_same(slot, {
                'slot': 0, 'state': 'RESERVED' if case_index else 'FREE',
                'reservation_id': 'reserve-A' if case_index else None, 'right_id': None,
            }), f'initial hold loss slot 0 association for {case["id"]}')
        digest = hashlib.sha256(_canonical({'action': query, 'body': body}).encode()).hexdigest()
        _check(_same(observation['response'], {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query': query, 'query_digest': digest, 'result': result,
            'accepted_through': {'journal_entries': 2 + case_index, 'logical_time_ms': 1000000},
        }), 'initial hold loss response branch association')


def _validate_cancel_loss_responses(fixture, case_index, read):
    historical = _pin_check(fixture['source_write'], CANCEL_LOST_REPLY, read, 'cancel historical write')
    cancel_id = 'booking-refund/cancel-C'
    _check(historical['record_schema_version'] == 'kix-commerce-cancel-lost-reply/1' and
           historical['source_vector']['id'] == cancel_id and historical['recovery_lookup'] == 'NOT_BOUND',
           'cancel historical write claim')
    _check(_same(historical['expected_caller'], {
        'operationId': 'op-booking-refund-cancel-C', 'idempotency_key': 'key-cancel-C',
        'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
    }), 'cancel caller observation')
    for document in (fixture, historical):
        _check(tuple((case['id'], case['fault_point']) for case in document['cases']) == LOSS_CASES,
               'cancel loss branch identity/order')
    case = fixture['cases'][case_index]
    _check(case['caller_observation_ref'] == f'{CANCEL_LOST_REPLY}#/expected_caller' and
           case['producer_evidence_ref'] == f'{CANCEL_LOST_REPLY}#/cases/{case_index}/producer_evidence',
           'cancel historical branch association')
    receipts = _pin_check(historical['source_booking_branch_receipts'], commerce.BOOKING_BRANCH_RECEIPTS,
                          read, 'cancel branch receipts')['receipts']
    receipt = receipts[cancel_id if case_index else 'booking-refund/order-C']
    show = {key: value for key, value in receipt.items() if key != 'reservation'}
    show['applied'] = 'view_show'
    for query, actor, body, result in (
        ('get_booking', 'buyer-C', {'reservation_id': 'reserve-C'}, receipt['reservation']),
        ('get_show', 'organizer-1', {'show_id': 'show-journey'}, show),
    ):
        observation = case['observations'][query]
        _check(_same(observation['request'], {
            'operationId': f'op-{query.replace("_", "-")}-C-{case["id"]}',
            'actor': actor, 'action': query, 'body': body,
        }), 'cancel loss request association')
        digest = hashlib.sha256(_canonical({'action': query, 'body': body}).encode()).hexdigest()
        _check(_same(observation['response'], {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query': query, 'query_digest': digest, 'result': result,
            'accepted_through': {'journal_entries': 4 + case_index, 'logical_time_ms': 1000000},
        }), 'cancel loss response branch association')


def _validate_reused_slot_read_pair(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, REUSED_SLOT_BOOKING_READS,
                                  'test_reused_slot_booking_reads', checkpoint_index, read)
    _check(_same(fixture['sources'], {'input': pack['input'], 'outcome': pack['output']}),
           'reused slot source pin association')
    receipt_index, step_id = REUSED_SLOT_CHECKPOINTS[checkpoint_index]
    entry = pack['entries'][receipt_index]
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(entry['step_id'] == step_id and entry['case_id'] == fixture['case_id'] and
           entry['outcome_kind'] == 'receipt', 'reused slot source write identity')
    _check(checkpoint['action'] == entry['action'] and checkpoint['input_ref'] == entry['input_ref'],
           'reused slot source input association')
    receipt_ref = entry['outcome_ref'] + '/receipt'
    _check(pair['source_receipt_ref'] == checkpoint['source_receipt_ref'] == receipt_ref,
           'reused slot source receipt association')
    outcome = _resolve(documents, entry['outcome_ref'])
    _check(_resolve(documents, receipt_ref) is outcome['receipt'], 'reused slot source receipt resolution')
    diagnostic = outcome['diagnostic_snapshot']
    views = diagnostic['views']
    journal_digests = {name: hashlib.sha256(_canonical(machine['journal']).encode()).hexdigest()
                       for name, machine in diagnostic['machines'].items()}
    watermark = {'journal_entries': len(diagnostic['machines']['reservation']['journal']),
                 'logical_time_ms': views['show']['logical_time_ms']}
    for subject, observation in checkpoint['observations'].items():
        query = REUSED_SLOT_BINDINGS[subject][3]
        booking = query == 'get_booking'
        body = {'reservation_id' if booking else 'show_id': subject}
        request, response = observation['request'], observation['response']
        _check(set(request) == {'operationId', 'actor', 'action', 'body'} and
               request['action'] == query and _same(request['body'], body),
               'reused slot request subject association')
        result = response['result']
        result_subject = result['reservation_id'] if booking else result['show']['show_id']
        _check(result_subject == subject, 'reused slot response subject association')
        digest = hashlib.sha256(_canonical({'action': query, 'body': body}).encode()).hexdigest()
        _check(_same(response, {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query': query, 'query_digest': digest, 'accepted_through': watermark,
            'result': views['reservations'][subject] if booking else views['show'],
        }), 'reused slot response checkpoint association')
        _check(_same(observation['journal_sha256'], {'before': journal_digests, 'after': journal_digests}),
               'reused slot accepted journal association')


def _validate_refused_transfer_read_pair(pair, case_index, pack, documents, read):
    fixture = _validate_read_pair(pair, REFUSED_TRANSFER_RECOVERY,
                                  'test_refused_transfer_recovery', case_index, read)
    case = fixture['cases'][case_index]
    source = fixture['source_write']
    historical = _pin_check({key: source[key] for key in ('path', 'sha256', 'gitBlob')},
                            WITHHELD_RESALE_REFUSAL, read, 'refused transfer historical write')
    _check((source['profile_revision'], source['recovery_lookup'], historical['recovery_lookup']) ==
           ('commerce-fixture-8ba7f6c-1', 'NOT_BOUND', 'NOT_BOUND'), 'refused transfer historical write claim')
    historical_index = (2, 0)[case_index]
    history_docs = {WITHHELD_RESALE_REFUSAL: historical}
    history_ref = f'{WITHHELD_RESALE_REFUSAL}#/cases/{historical_index}'
    history = _resolve(history_docs, history_ref)
    _check((history['id'], history['fault_point']) == REFUSED_TRANSFER_CASES[case_index],
           'refused transfer historical branch association')
    for field, key in (('caller_observation_ref', 'expected_caller'), ('producer_evidence_ref', 'producer_evidence')):
        ref = f'{history_ref}/{key}'
        _check(pair[field] == case[field] == ref, 'refused transfer ' + field + ' association')
        _check(_resolve(history_docs, ref) is history[key], 'refused transfer historical reference resolution')

    vector_pin = dict(historical['source_vector'])
    _check(vector_pin.pop('id') == REFUSED_TRANSFER_WRITES[0][1], 'refused transfer source vector identity')
    corpus = _pin_check(vector_pin, commerce.VECTORS, read, 'refused transfer source vectors')
    vectors = {row['id']: row for row in corpus['vectors']}
    _check(_same(historical['source_journey_receipts'], pack['output']), 'refused transfer journey pin association')
    writes = REFUSED_TRANSFER_WRITES if case_index else REFUSED_TRANSFER_WRITES[:1]
    expected_refs = {}
    for position, vector_id, kind in writes:
        vector = vectors[vector_id]
        entry = pack['entries'][position]
        envelope = vector['envelope']
        _check((vector['input_index'], vector['commerce_step'], envelope['action'], kind) ==
               (position, entry['step_id'], entry['action'], entry['outcome_kind']) and
               _same(envelope['body'], _resolve(documents, entry['input_ref'])),
               'refused transfer journey input association')
        ref = entry['outcome_ref'] + '/' + kind
        outcome = _resolve(documents, ref)
        if kind == 'receipt':
            _check(vector['expected']['receipt_ref'] == ref and type(outcome) is dict,
                   'refused transfer journey receipt association')
        else:
            _check(outcome == vector['expected']['code'] == 'SETTLEMENT_NOT_COMMITTED',
                   'refused transfer journey rejection association')
        expected_refs[vector_id] = ref
    _check(_same(pair['write_outcome_refs'], expected_refs) and _same(case['write_outcome_refs'], expected_refs),
           'refused transfer write outcome association')

    observations = case['observations']
    for name in REFUSED_TRANSFER_RECOVERY_STEPS[case_index]:
        observation = observations[name]
        write = REFUSED_TRANSFER_WRITES[0 if name.endswith('A-1') else 2]
        envelope = vectors[write[1]]['envelope']
        request = {
            'actor': envelope['actor'], 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'transfer_id', 'id': envelope['body']['transfer_id']},
        }
        if name.startswith('request-cut-'):
            request['request_cut'] = True
            _check('through_from' not in observation, 'refused transfer cut request association')
        else:
            _check(observation.get('through_from') ==
                   {'step': 'request-cut-A-2', 'response_pointer': '/accepted_through'},
                   'refused transfer cut association')
        _check(_same(observation['request'], request), 'refused transfer recovery identity association')
        if name == 'recover-A-2':
            _check(observation.get('receipt_ref') == expected_refs[write[1]],
                   'refused transfer recovery receipt association')
        else:
            _check('receipt_ref' not in observation, 'refused transfer unexpected recovery receipt')

    buyer = 'buyer-B' if case_index else 'buyer-A'
    holder = observations['right-' + buyer]
    right_step = pack['entries'][24 if case_index else 21]['outcome_ref']
    right = _resolve(documents, right_step + '/receipt/right')
    _check(right['holder_role'] == buyer and
           _same(holder['request'], {'actor': buyer, 'right_id': right['right_id']}) and
           _same(holder['response']['body']['right'], right), 'refused transfer holder association')


def _validate_release_replay_market_read_pair(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, RELEASE_REPLAY_MARKET_READS,
                                  'test_release_replay_market_reads', checkpoint_index, read)
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'release replay source pin association')
    step_id, journal_entries = RELEASE_REPLAY_CHECKPOINTS[checkpoint_index]
    entry = pack['entries'][11 + checkpoint_index]
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check((entry['step_id'], entry['case_id'], entry['outcome_kind']) ==
           (step_id, fixture['case_id'], 'receipt'), 'release replay source write identity')
    _check((checkpoint['action'], checkpoint['input_ref']) == (entry['action'], entry['input_ref']),
           'release replay source input association')
    receipt_ref = entry['outcome_ref'] + '/receipt'
    _check(pair['source_receipt_ref'] == checkpoint['source_receipt_ref'] == receipt_ref,
           'release replay source receipt association')
    outcome = _resolve(documents, entry['outcome_ref'])
    _check(_resolve(documents, receipt_ref) is outcome['receipt'], 'release replay source receipt resolution')

    _validate_listing_read_observations(
        checkpoint, outcome['diagnostic_snapshot']['listing'], checkpoint_index == 0, journal_entries,
        1000000, 'release replay',
    )


def _validate_expired_listing_read_pair(pair, case_index, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, EXPIRED_LISTING_READS, 'test_expired_listing_reads',
                                  (case_index, checkpoint_index), read)
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'expired listing source pin association')
    case_id, checkpoints = EXPIRED_LISTING_CHECKPOINTS[case_index]
    step_index, step_id, journal_entries = checkpoints[checkpoint_index]
    checkpoint = fixture['cases'][case_index]['checkpoints'][checkpoint_index]
    pointer = f'#/cases/{case_index}/steps/{step_index}'
    source_ref = pack['input']['path'] + pointer
    outcome_ref = pack['output']['path'] + pointer
    input_ref, receipt_ref = source_ref + '/body', outcome_ref + '/receipt'
    entry, = (row for row in pack['entries'] if (row['case_id'], row['step_id']) == (case_id, step_id))
    _check((entry['input_ref'], entry['outcome_ref'], entry['outcome_kind']) ==
           (input_ref, outcome_ref, 'receipt'), 'expired listing source write identity')
    _check((checkpoint['action'], checkpoint['input_ref']) == (entry['action'], input_ref),
           'expired listing source input association')
    _check(pair['source_receipt_ref'] == checkpoint['source_receipt_ref'] == receipt_ref,
           'expired listing source receipt association')
    source = _resolve(documents, source_ref)
    outcome = _resolve(documents, outcome_ref)
    _check(_resolve(documents, input_ref) is source['body'] and
           _resolve(documents, receipt_ref) is outcome['receipt'], 'expired listing source resolution')

    listed = step_id == 'list'
    _validate_listing_read_observations(
        checkpoint, outcome['diagnostic_snapshot']['listing'], listed, journal_entries,
        1000000 if listed else 1900000, 'expired listing',
    )


def _validate_paid_expiry_read_pair(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, PAID_EXPIRY_READS, 'test_paid_expiry_reads', checkpoint_index, read)
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'paid expiry source pin association')
    step_index, step_id, journal_entries, logical_time_ms, refusal = PAID_EXPIRY_CHECKPOINTS[checkpoint_index]
    checkpoint = fixture['checkpoints'][checkpoint_index]
    pointer = f'#/cases/0/steps/{step_index}'
    input_ref = pack['input']['path'] + pointer + '/body'
    outcome_ref = pack['output']['path'] + pointer
    entry = pack['entries'][step_index]
    _check((entry['case_id'], entry['step_id']) == (fixture['case_id'], step_id),
           'paid expiry source write identity')
    _check((checkpoint['action'], checkpoint['input_ref'], entry['input_ref']) ==
           (entry['action'], input_ref, input_ref), 'paid expiry source input association')
    _check(pair['outcome_ref'] == checkpoint['outcome_ref'] == entry['outcome_ref'] == outcome_ref,
           'paid expiry source outcome association')
    outcome = _resolve(documents, pair['outcome_ref'])
    if refusal is None:
        _check(entry['outcome_kind'] == 'receipt' and outcome['receipt']['logical_time_ms'] == logical_time_ms,
               'paid expiry accepted write association')
    else:
        _check(entry['outcome_kind'] == 'rejection_code' and outcome['rejection_code'] == refusal,
               'paid expiry refused write association')

    paid = _resolve(documents, pack['output']['path'] + '#/cases/0/steps/4/receipt')
    expiry = _resolve(documents, pack['input']['path'] + '#/cases/0/steps/6/body')['now_ms']
    _check(paid['reservation']['expires_ms'] == expiry == PAID_EXPIRY_CHECKPOINTS[1][3],
           'paid expiry clock association')
    booking = {**paid['reservation'], 'expired': logical_time_ms >= expiry}
    show = {field: value for field, value in paid.items() if field != 'reservation'}
    show.update(applied='view_show', logical_time_ms=logical_time_ms)
    for query, actor, body, result in (
        ('get_booking', 'buyer-1', {'reservation_id': 'reserve-1'}, booking),
        ('get_show', 'organizer', {'show_id': 'show-1'}, show),
    ):
        observation = checkpoint['observations'][query]
        _check(set(observation) == {
            'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256',
        }, 'paid expiry observation fields')
        _check(_same(observation['request'], {
            'operationId': f'op-paid-expiry-{step_id}-{query.replace("_", "-")}',
            'actor': actor, 'action': query, 'body': body,
        }), 'paid expiry request association')
        digest = hashlib.sha256(_canonical({'action': query, 'body': body}).encode()).hexdigest()
        _check(_same(observation['response'], {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query': query, 'query_digest': digest,
            'accepted_through': {'journal_entries': journal_entries, 'logical_time_ms': logical_time_ms},
            'result': result,
        }), f'paid expiry {step_id} {query} checkpoint content')


def _validate_issuance_collision_read_pair(pair, case_index, pack, documents, read):
    input_path, outcome_path = pack['input']['path'], pack['output']['path']
    pointer = f'#/cases/{case_index}/steps/0'
    input_ref, outcome_ref = input_path + pointer + '/body', outcome_path + pointer
    entry = pack['entries'][case_index]
    outcome = _resolve(documents, outcome_ref)
    snapshot = outcome['diagnostic_snapshot']
    views, machines = snapshot['views'], snapshot['machines']
    resale = views['resale_right']
    fixture = _validate_read_pair(pair, ISSUANCE_COLLISION_READS, 'test_issuance_collision_reads',
                                  case_index, read, checkpoint_right=resale['right'])
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'issuance collision source pin association')
    case = fixture['cases'][case_index]
    _check((case['id'], case['step_id'], case['action']) ==
           (entry['case_id'], entry['step_id'], entry['action']), 'issuance collision source write identity')
    _check(case['input_ref'] == entry['input_ref'] == outcome['input_ref'] == input_ref,
           'issuance collision source input association')
    _check(case['outcome_ref'] == entry['outcome_ref'] == pair['outcome_ref'] == outcome_ref,
           'issuance collision source outcome association')

    observations = case['observations']
    booking = observations['get_booking']
    booking_body = {'reservation_id': 'reserve-2'}
    _check(_same(booking['request'], {
        'operationId': f"op-issuance-{case['id']}-get-booking",
        'actor': 'buyer-3', 'action': 'get_booking', 'body': booking_body,
    }), 'issuance collision booking request association')
    envelope = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY'}
    booking_digest = hashlib.sha256(_canonical({'action': 'get_booking', 'body': booking_body}).encode()).hexdigest()
    reservation = machines['reservation']
    _check(_same(booking['response'], {
        **envelope, 'query': 'get_booking', 'query_digest': booking_digest,
        'accepted_through': {'journal_entries': len(reservation['journal']),
                             'logical_time_ms': journey._decode(reservation['state'].encode())['logical_time_ms']},
        'result': views['reservation_2'],
    }), 'issuance collision booking response association')
    holder = observations['right-buyer-2']
    body = holder['response']['body']
    _check(body.get('ticket', {}).get('reservation_id') == resale['ticket']['reservation_id'] ==
           views['reservation']['reservation_id'] == 'reserve-1',
           'issuance collision right ownership differs from pinned branch outcome')
    resale_digest = hashlib.sha256(_canonical({'query': 'get_right', 'input': holder['request']}).encode()).hexdigest()
    _check(_same(holder['response'], {
        **envelope, 'query_digest': resale_digest,
        'accepted_through': {'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
                             'journal_entries': len(machines['resale']['journal']),
                             'logical_time_ms': resale['logical_time_ms']},
        'body': resale,
    }), 'issuance collision holder response association')
    journals = {name: hashlib.sha256(_canonical(machine['journal']).encode()).hexdigest()
                for name, machine in machines.items()}
    for observation in observations.values():
        _check(set(observation) == {
            'binding_key', 'binding_ref', 'request', 'http_status', 'response', 'journal_sha256',
        }, 'issuance collision observation fields')
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               'issuance collision journal digest association')


def _validate_original_booking_read_pair(pair, checkpoint_index, pack, documents, read):
    index, vector_id, field = REFUSED_TRANSFER_WRITES[checkpoint_index]
    step_id = vector_id.split('/')[1]
    transferred = step_id == 'accept-A'
    right_index = 24 if transferred else 21
    right_ref = f'{commerce.RECEIPTS}#/steps/{right_index}/receipt/right'
    right = _resolve(documents, right_ref)
    holder, version = ('buyer-B', 2) if transferred else ('buyer-A', 1)
    _check(_same([right['right_id'], right['holder_role'], right['version']], ['issue-A', holder, version]),
           'original booking pinned right identity')
    fixture = _validate_read_pair(pair, ORIGINAL_BOOKING_READS, 'test_original_booking_after_resale',
                                  checkpoint_index, read, checkpoint_right=right)
    sources = fixture['sources']
    _check(set(sources) == {'vectors', 'input', 'outcome', 'booking_receipts', 'binding_index'} and
           _same(sources['input'], pack['input']) and _same(sources['outcome'], pack['output']) and
           _same(sources['binding_index'], pair['binding_index']), 'original booking source pins')
    branch = _pin_check(sources['booking_receipts'], commerce.BOOKING_BRANCH_RECEIPTS, read,
                        'original booking branch receipts')
    vectors = _pin_check(sources['vectors'], commerce.VECTORS, read, 'original booking source vectors')
    _check(_same(branch['fixture'], sources['vectors']), 'original booking branch vector pin')

    checkpoint = fixture['checkpoints'][checkpoint_index]
    input_ref = f'{commerce.INPUTS}#/steps/{index}/body'
    outcome_ref = f'{commerce.RECEIPTS}#/steps/{index}'
    entry = pack['entries'][index]
    vector, = (row for row in vectors['vectors'] if row['id'] == vector_id)
    outcome = _resolve(documents, outcome_ref)
    _check((entry['step_id'], entry['input_ref'], entry['outcome_ref']) == (step_id, input_ref, outcome_ref) and
           checkpoint['input_ref'] == pair['input_ref'] == outcome['input_ref'] == input_ref and
           vector['input_index'] == index and vector['envelope']['action'] == entry['action'] and
           _same(_resolve(documents, input_ref), vector['envelope']['body']),
           'original booking checkpoint input association')
    expected_refs = {
        'checkpoint': outcome_ref + '/' + field,
        'primary_payment': f'{commerce.BOOKING_BRANCH_RECEIPTS}#/receipts/booking-resale~1payment-A',
        'issuance': f'{commerce.BOOKING_BRANCH_RECEIPTS}#/receipts/booking-resale~1issue-A',
        'current_right': right_ref,
    }
    _check(_same(pair['write_outcome_refs'], expected_refs) and
           _same(checkpoint['write_outcome_refs'], expected_refs), 'original booking source outcome association')
    _check(_resolve(documents, expected_refs['checkpoint']) == outcome[field], 'original booking outcome resolution')
    branch_docs = {commerce.BOOKING_BRANCH_RECEIPTS: branch}
    primary = _resolve(branch_docs, expected_refs['primary_payment'])['reservation']['payment_ref']
    issue = _resolve(branch_docs, expected_refs['issuance'])
    booking = issue['reservation']
    _check([booking[key] for key in ('reservation_id', 'order_id', 'buyer_role', 'payment_ref', 'issuance_id')] ==
           ['reserve-A', 'order-A', 'buyer-A', primary, 'issue-A'] and primary == 'a1' * 32,
           'original booking purchase identity')
    _check(right['last_payment'] == ('c3' * 32 if transferred else primary),
           'original booking and resale payment association')

    observations = checkpoint['observations']
    booking_read = observations['get_booking']
    request_body = {'reservation_id': 'reserve-A'}
    _check(_same(booking_read['request'], {
        'operationId': 'op-original-booking-' + step_id, 'actor': 'buyer-A',
        'action': 'get_booking', 'body': request_body,
    }), 'original booking request association')
    envelope = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY'}
    fingerprint = hashlib.sha256(_canonical({'action': 'get_booking', 'body': request_body}).encode()).hexdigest()
    _check(_same(booking_read['response'], {
        **envelope, 'query': 'get_booking', 'query_digest': fingerprint,
        'accepted_through': {'journal_entries': 6, 'logical_time_ms': issue['logical_time_ms']},
        'result': booking,
    }), 'original booking response differs from pinned issuance receipt')

    holder_read = observations['right-' + holder]
    response = holder_read['response']
    ticket = response['body']['ticket']
    _check(ticket['reservation_id'] == booking['reservation_id'] and
           _same([ticket[key] for key in ('right_id', 'holder_role', 'version', 'show_id', 'slot')],
                 [right[key] for key in ('right_id', 'holder_role', 'version', 'show_id', 'slot')]),
           'original booking ticket association with pinned right')
    fingerprint = hashlib.sha256(_canonical({'query': 'get_right', 'input': holder_read['request']}).encode()).hexdigest()
    _check(_same({key: value for key, value in response.items() if key != 'body'}, {
        **envelope, 'query_digest': fingerprint, 'accepted_through': {
            'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
            'journal_entries': 7 if transferred else 6,
            'logical_time_ms': documents[commerce.RECEIPTS]['steps'][right_index]['receipt']['logical_time_ms'],
        },
    }), 'original booking holder response metadata')
    journals = booking_read['journal_sha256']['before']
    _check(set(journals) == {'reservation', 'resale', 'settlement', 'admission', 'credit'} and
           all(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest) for digest in journals.values()),
           'original booking journal digest fields')
    for observation in observations.values():
        _check(set(observation) == {
            'binding_key', 'binding_ref', 'request', 'http_status', 'response', 'journal_sha256',
        }, 'original booking observation fields')
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               'original booking read journal digest association')


def _validate_replacement_admission_read_pair(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, REPLACEMENT_ADMISSION_READS, 'test_replacement_admission_reads',
                                  checkpoint_index, read)
    _check(fixture['record_schema_version'] == 'kix-commerce-replacement-admission-reads/1' and
           fixture['case_id'] == replaced_admission.CASE and
           [checkpoint['step_id'] for checkpoint in fixture['checkpoints']] ==
           [step_id for _, step_id, _ in REPLACEMENT_ADMISSION_CHECKPOINTS],
           'replacement admission checkpoint identity/order')
    sources = fixture['sources']
    temporal_path = replaced_admission.TEMPORAL_RECEIPTS
    _check(set(sources) == {'input', 'outcome', 'temporal_receipts', 'binding_index'} and
           _same(sources['input'], pack['input']) and _same(sources['outcome'], pack['output']) and
           _same(sources['binding_index'], pair['binding_index']) and
           _same(sources['temporal_receipts'], journey._pin(temporal_path, read(temporal_path))),
           'replacement admission source pins')

    step_index, step_id, outcome_field = REPLACEMENT_ADMISSION_CHECKPOINTS[checkpoint_index]
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(set(checkpoint) == {'step_id', 'action', 'input_ref', 'write_outcome_refs', 'observations'},
           'replacement admission checkpoint fields')
    entry = pack['entries'][step_index]
    _check((entry['case_id'], entry['step_id'], entry['outcome_kind']) ==
           (fixture['case_id'], step_id, outcome_field), 'replacement admission source write identity')
    outcome = _resolve(documents, entry['outcome_ref'])
    _check(checkpoint['action'] == entry['action'] == outcome['action'] and
           pair['input_ref'] == checkpoint['input_ref'] == entry['input_ref'] == outcome['input_ref'],
           'replacement admission source input association')

    output_steps = pack['output']['path'] + '#/cases/0/steps'
    case = documents[pack['input']['path']]['cases'][0]
    receipt_refs = {}
    for name, position in (('payment_receipt', 4), ('issuance_receipt', 5)):
        ref = f'{temporal_path}#/cases/2/steps/{position}/receipt'
        receipt_refs[name] = ref
        _check(_same(_resolve(documents, ref), _resolve(documents, f'{output_steps}/{position}/receipt')),
               'replacement admission ' + name + ' association')
    _check(_same(case['evidence_refs'], receipt_refs), 'replacement admission source receipt references')
    authorization_index = 8 if step_id == 'authorize' else 11
    expected_refs = {
        **receipt_refs,
        'authorization_receipt': f'{output_steps}/{authorization_index}/receipt',
        'checkpoint': entry['outcome_ref'] + '/' + outcome_field,
    }
    _check(_same(pair['write_outcome_refs'], expected_refs) and
           _same(checkpoint['write_outcome_refs'], expected_refs), 'replacement admission outcome references')
    _check(_same(_resolve(documents, expected_refs['checkpoint']), outcome[outcome_field]),
           'replacement admission checkpoint outcome resolution')
    authorization = _resolve(documents, expected_refs['authorization_receipt'])
    admission_id = 'admit-1' if step_id == 'authorize' else 'admit-2'
    _check(authorization['admission']['admission_id'] == admission_id,
           'replacement admission authorization receipt resolution')

    snapshot = outcome['diagnostic_snapshot']
    machines = snapshot['machines']
    _check(set(machines) == {'reservation', 'resale', 'admission', 'settlement', 'credit'},
           'replacement admission journal coverage')
    journals = {name: hashlib.sha256(_canonical(machine['journal']).encode()).hexdigest()
                for name, machine in machines.items()}
    for query, body, machine, view in (
        ('get_booking', {'reservation_id': 'reserve-1'}, 'reservation', 'reservation'),
        ('get_admission', {'right_id': 'issue-1'}, 'admission', 'credential'),
    ):
        observation = checkpoint['observations'][query]
        _check(set(observation) == {
            'binding_key', 'binding_ref', 'request', 'http_status', 'response', 'journal_sha256',
        }, 'replacement admission observation fields')
        digest_input = {'action': query, 'body': body}
        _check(_same(observation['request'], {
            'operationId': f'op-replacement-admission-{query.replace("_", "-")}',
            'actor': 'buyer-1', **digest_input,
        }), 'replacement admission request association')
        response = observation['response']
        result = snapshot['views'][view]
        _check(_same(response['result'], result), f'replacement admission {step_id} {query} checkpoint result')
        state = journey._decode(machines[machine]['state'].encode())
        _check(_same(response, {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query': query, 'query_digest': hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
            'accepted_through': {'journal_entries': len(machines[machine]['journal']),
                                 'logical_time_ms': state['logical_time_ms']},
            'result': result,
        }), f'replacement admission {step_id} {query} checkpoint envelope')
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               f'replacement admission {step_id} {query} journal digests')


def _validate_admission_expiry_cutoff(pairs, pack, documents, read):
    fixtures = [_validate_read_pair(pair, ADMISSION_EXPIRY_CUTOFF, 'test_admission_expiry_cutoff', index, read)
                for index, pair in enumerate(pairs)]
    fixture = fixtures[0]
    _check(all(_same(pair['fixture'], pairs[0]['fixture']) for pair in pairs), 'expiry cutoff fixture pins')
    _check(set(fixture) == {'record_schema_version', 'normative', 'consumer', 'case_id', 'sources',
                           'consume_request', 'branches', 'checkpoints'} and
           fixture['record_schema_version'] == 'kix-commerce-admission-expiry-cutoff/1' and
           fixture['case_id'] == 'expired-authorization-replacement', 'expiry cutoff fixture identity')
    _check(all(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }) for pair in pairs), 'expiry cutoff source pins')

    docs = {**documents, ADMISSION_EXPIRY_CUTOFF: fixture}
    input_case = pack['input']['path'] + '#/cases/2'
    output_case = pack['output']['path'] + '#/cases/2'
    _check(all(_resolve(docs, ref)['id'] == fixture['case_id'] for ref in (input_case, output_case)),
           'expiry cutoff temporal case')
    original_refs = {
        name: f'{output_case}/steps/{position}/receipt'
        for name, position in (('payment_receipt', 4), ('issuance_receipt', 5), ('authorization_receipt', 8))
    }
    payment, issuance, authorization = (_resolve(docs, ref) for ref in original_refs.values())
    expires_ms = authorization['admission']['expires_ms']
    clock_input = f'{input_case}/steps/9/body'
    clock_outcome = f'{output_case}/steps/9/receipt'
    consume_input = f'{input_case}/steps/10/body'
    refusal_ref = f'{output_case}/steps/10/rejection_code'
    consume_body = _resolve(docs, consume_input)
    _check(_same(fixture['consume_request'], {
        'operationId': 'op-admission-expiry-cutoff-consume-late', 'actor': 'fixture-actor',
        'action': 'admission_consume', 'body': consume_body,
    }), 'expiry cutoff common consume envelope')

    early_path = ADMISSION_EXPIRY_CUTOFF + '#/branches/before-expiry'
    early_body, early_clock, success_ref = (f'{early_path}/{field}'
                                          for field in ('clock_body', 'clock_receipt', 'consume_receipt'))
    _check(set(fixture['branches']) == {'before-expiry', 'at-expiry'} and
           set(fixture['branches']['before-expiry']) == {'clock_body', 'clock_receipt', 'consume_receipt'} and
           set(fixture['branches']['at-expiry']) == {'consume_refusal'}, 'expiry cutoff branch fields')
    clock_body = _resolve(docs, clock_input)
    clock_receipt = _resolve(docs, clock_outcome)
    _check(_same(clock_body['now_ms'], expires_ms) and _same(clock_receipt['logical_time_ms'], expires_ms) and
           _same(_resolve(docs, early_body), {**clock_body, 'now_ms': expires_ms - 1}) and
           _same(_resolve(docs, early_clock), {**clock_receipt, 'logical_time_ms': expires_ms - 1}),
           'expiry cutoff clock boundary')
    success = _resolve(docs, success_ref)
    evidence = success['evidence']
    _check(success['applied'] == 'consume' and success['duplicate'] is False and
           _same(success['logical_time_ms'], expires_ms - 1) and evidence['decision'] == 'CONSUMED_ONCE' and
           _same(evidence['version_after'], 2) and all(
               evidence[key] == consume_body[key] for key in ('right_id', 'consume_id', 'gate_role', 'request')
           ), 'expiry cutoff successful receipt')
    refusal_code = _resolve(docs, refusal_ref)
    _check(refusal_code == 'ADMISSION_EXPIRED' and _same(fixture['branches']['at-expiry']['consume_refusal'], {
        'http_status': 422, 'response': {'error': refusal_code, 'rejected': True},
    }), 'expiry cutoff refusal')

    checkpoints = fixture['checkpoints']
    expected = (
        ('before-expiry', 'before-consume', early_body, early_clock),
        ('before-expiry', 'after-consume', consume_input, success_ref),
        ('at-expiry', 'before-consume', clock_input, clock_outcome),
        ('at-expiry', 'after-consume', consume_input, refusal_ref),
    )
    _check(len(checkpoints) == len(expected), 'expiry cutoff checkpoint coverage')
    for index, (pair, checkpoint, (branch, stage, input_ref, outcome_ref)) in enumerate(
        zip(pairs, checkpoints, expected, strict=True)
    ):
        _check(set(checkpoint) == {'branch', 'stage', 'input_ref', 'write_outcome_refs', 'observations'} and
               (checkpoint['branch'], checkpoint['stage']) == (branch, stage), 'expiry cutoff checkpoint identity')
        _check(pair['input_ref'] == checkpoint['input_ref'] == input_ref, 'expiry cutoff checkpoint input')
        expected_refs = {**original_refs, 'checkpoint': outcome_ref}
        _check(_same(pair['write_outcome_refs'], expected_refs) and
               _same(checkpoint['write_outcome_refs'], expected_refs), 'expiry cutoff branch outcome association')

        expired, consumed = branch == 'at-expiry', outcome_ref == success_ref
        now_ms = expires_ms - int(not expired)
        right = success['right'] if consumed else {**authorization['right'],
                                                   'admission_id': None if expired else authorization['right']['admission_id']}
        credential = success['credential'] if consumed else {**authorization['credential'],
                                                              'admission_id': right['admission_id'],
                                                              'admission_expired': expired}
        observations = checkpoint['observations']
        journals = observations['get_booking']['journal_sha256']['before']
        _check(set(journals) == {'reservation', 'resale', 'admission', 'settlement', 'credit'} and
               all(re.fullmatch('[0-9a-f]{64}', digest) for digest in journals.values()),
               'expiry cutoff journal coverage')
        for query, body, count in (
            ('get_booking', {'reservation_id': 'reserve-1'}, 9),
            ('get_admission', {'right_id': 'issue-1'}, 4),
        ):
            observation = observations[query]
            digest_input = {'action': query, 'body': body}
            _check(set(observation) == {'binding_key', 'binding_ref', 'request', 'http_status',
                                       'response', 'journal_sha256'} and _same(observation['request'], {
                'operationId': f'op-replacement-admission-{query.replace("_", "-")}',
                'actor': 'buyer-1', **digest_input,
            }), 'expiry cutoff read request association')
            response = observation['response']
            result = response['result']
            _check(_same(response, {
                'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
                'query': query, 'query_digest': hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
                'accepted_through': {'journal_entries': count + int(consumed), 'logical_time_ms': now_ms},
                'result': result,
            }), f'expiry cutoff checkpoint {index} {query} envelope')
            _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
                   f'expiry cutoff checkpoint {index} {query} journal digests')
        booking = observations['get_booking']['response']['result']
        _check(_same(booking['right'], right) and
               _same([booking[key] for key in ('reservation_id', 'payment_ref', 'issuance_id')],
                     [payment['reservation']['reservation_id'], payment['reservation']['payment_ref'],
                      issuance['reservation']['issuance_id']]) and
               _same(booking['admission_expired'], expired) and
               booking['consume_id'] == credential['consume_id'], 'expiry cutoff booking links')
        _check(_same(observations['get_admission']['response']['result'], credential),
               'expiry cutoff admission links')
    _check(_same(checkpoints[2]['observations'], checkpoints[3]['observations']),
           'expiry cutoff refusal observations')


def _validate_cross_ticket_admission(pair, checkpoint_index, read):
    fixture = _validate_read_pair(pair, CROSS_TICKET_ADMISSION, 'test_cross_ticket_admission_id',
                                  checkpoint_index, read)
    sources = fixture['sources']
    _check(set(sources) == {'journey', 'two_gate', 'binding_index'} and
           _same(sources['binding_index'], pair['binding_index']), 'cross-ticket admission source pins')
    _pin_check(sources['journey'], commerce.INPUTS, read, 'cross-ticket journey')
    _pin_check(sources['two_gate'], two_gate_admission.FIXTURE, read, 'cross-ticket two-gate input')

    step_index = 13 + checkpoint_index
    step_id = CROSS_TICKET_CHECKPOINTS[checkpoint_index]
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
           'cross-ticket admission checkpoint fields')
    steps = fixture['steps']
    _check(len(steps) == 16 and tuple(step['id'] for step in steps[13:]) == CROSS_TICKET_CHECKPOINTS,
           'cross-ticket admission write order')
    refused = step_id == 'authorize-B-conflict'
    step_ref = f'{CROSS_TICKET_ADMISSION}#/steps/{step_index}'
    _check(checkpoint['input_ref'] == pair['input_ref'] == step_ref + '/envelope',
           'cross-ticket admission input reference')
    step = steps[step_index]
    if refused:
        _check(_same((step['http_status'], step['rejection']),
                     (422, {'error': 'ADMISSION_BINDING_CONFLICT', 'rejected': True})),
               'cross-ticket admission conflict outcome')
    else:
        _check(_same(step['http_status'], 200), 'cross-ticket admission accepted outcome')
    receipt_steps = {'payment-A': 6, 'issue-A': 8, 'adopt-A': 11, 'payment-B': 7, 'issue-B': 9, 'adopt-B': 12,
                     'authorize-A': 13}
    _check(all(steps[position]['id'] == name and _same(steps[position]['http_status'], 200)
               for name, position in receipt_steps.items()), 'cross-ticket admission receipt steps')
    refs = {name: f'{CROSS_TICKET_ADMISSION}#/steps/{position}/receipt'
            for name, position in receipt_steps.items()}
    refs['checkpoint'] = step_ref + ('/rejection' if refused else '/receipt')
    _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
           'cross-ticket admission outcome references')
    sources = {name: _resolve({CROSS_TICKET_ADMISSION: fixture}, ref) for name, ref in refs.items()}
    authorization = sources['authorize-A']['admission']
    _check(authorization['right_id'] == 'issue-A' and authorization['admission_id'] == 'admit-A',
           'cross-ticket admission authorization receipt')
    consumed = step_id == 'consume-A'
    if consumed:
        evidence = sources['checkpoint']['evidence']
        _check((evidence['decision'], evidence['right_id'], evidence['consume_id'], evidence['version_after']) ==
               ('CONSUMED_ONCE', 'issue-A', 'consume-A', 2), 'cross-ticket admission consume receipt')

    observations = checkpoint['observations']
    for ticket, slot in (('A', 0), ('B', 1)):
        issued = sources[f'issue-{ticket}']['reservation']
        payment = sources[f'payment-{ticket}']['reservation']
        adopted = sources[f'adopt-{ticket}']['credential']
        booking = observations[f'booking-{ticket}']['response']['result']
        admission = observations[f'admission-{ticket}']['response']['result']
        reservation_id, right_id, holder = f'reserve-{ticket}', f'issue-{ticket}', f'buyer-{ticket}'
        for result in (booking, admission, adopted):
            _check(_same(tuple(result[key] for key in ('reservation_id', 'show_id', 'slot', 'slot_right_id')),
                         (issued['reservation_id'], issued['show_id'], issued['slot'], issued['issuance_id'])),
                   f'cross-ticket admission ticket identity mismatch for ticket {ticket} against issuance receipt')
        _check(_same(tuple(issued[key] for key in ('reservation_id', 'show_id', 'slot', 'issuance_id')),
                     (reservation_id, 'show-journey', slot, right_id)), 'cross-ticket admission issued identity')
        for field in ('reservation_id', 'order_id', 'payment_ref'):
            _check(booking[field] == issued[field] == payment[field], 'cross-ticket admission payment association')
        _check(booking['issuance_id'] == issued['issuance_id'], 'cross-ticket admission issuance association')
        _check(_same((adopted['phase'], adopted['version']), ('ELIGIBLE', 1)),
               'cross-ticket admission adoption association')

        if ticket == 'B':
            _check(_same(admission, adopted), 'cross-ticket admission B changed from adoption')
            phases, admission_id, consume_id, version = ('ISSUED', 'ELIGIBLE'), None, None, 1
        elif consumed:
            phases, admission_id, consume_id, version = ('CONSUMED', 'CONSUMED'), None, evidence['consume_id'], 2
        else:
            phases, admission_id, consume_id, version = ('ADMISSION_AUTHORIZED', 'AUTHORIZED'), 'admit-A', None, 1
        _check((booking['phase'], admission['phase']) == phases, 'cross-ticket admission checkpoint phases')
        _check(booking['slot_state'] == admission['slot_state'] == 'ISSUED', 'cross-ticket admission slot state')
        for right in (booking['right'], admission):
            _check(_same(tuple(right[key] for key in ('right_id', 'holder_role', 'version', 'admission_id')),
                         (right_id, holder, version, admission_id)), 'cross-ticket admission right binding')
        _check((booking['admission_id'], booking['consume_id'], admission['consume_id']) ==
               (admission_id, consume_id, consume_id), 'cross-ticket admission checkpoint identifiers')
        for label, body in (('booking', {'reservation_id': reservation_id}), ('admission', {'right_id': right_id})):
            name = f'{label}-{ticket}'
            observation = observations[name]
            digest_input = {'action': f'get_{label}', 'body': body}
            _check(_same(observation['request'], {
                'operationId': f'op-cross-ticket-{step_id}-{name}', 'actor': holder, **digest_input,
            }), 'cross-ticket admission read request association')
            response = observation['response']
            _check(response['query'] == digest_input['action'] and response['query_digest'] ==
                   hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
                   'cross-ticket admission read response association')


def _validate_cross_ticket_consume(pairs, read):
    fixture, *_ = (_validate_read_pair(pair, CROSS_TICKET_CONSUME, 'test_cross_ticket_consume', i, read)
                   for i, pair in enumerate(pairs))
    _check(set(fixture) == {'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'setup_refs',
                            'common_steps', 'cases', 'checkpoints'}, 'cross-ticket consume fixture fields')
    sources = fixture['sources']
    _check(set(sources) == {'setup', 'two_gate', 'binding_index'} and
           all(_same(sources['binding_index'], pair['binding_index']) for pair in pairs),
           'cross-ticket consume source pins')
    setup = _pin_check(sources['setup'], CROSS_TICKET_ADMISSION, read, 'cross-ticket consume setup')
    two_gate = _pin_check(sources['two_gate'], two_gate_admission.FIXTURE, read, 'cross-ticket consume two-gate input')
    documents = {CROSS_TICKET_ADMISSION: setup, CROSS_TICKET_CONSUME: fixture, two_gate_admission.FIXTURE: two_gate}
    _check(fixture['setup_refs'] == [f'{CROSS_TICKET_ADMISSION}#/steps/{i}' for i in range(14)],
           'cross-ticket consume setup references')
    refs = {name: f'{CROSS_TICKET_ADMISSION}#/steps/{i}/receipt' for name, i in (
        ('payment-A', 6), ('issue-A', 8), ('adopt-A', 11), ('authorize-A', 13),
        ('payment-B', 7), ('issue-B', 9), ('adopt-B', 12),
    )}
    for name, ref in refs.items():
        step = _resolve(documents, ref.removesuffix('/receipt'))
        _check(step['id'] == name and _same(step['http_status'], 200), 'cross-ticket consume setup receipt identity')

    _check(len(fixture['common_steps']) == len(fixture['cases']) == 2, 'cross-ticket consume writes')
    authorization, consume_a = fixture['common_steps']
    conflict, consume_b = fixture['cases']
    _check(authorization['source_ref'] == two_gate_admission.FIXTURE + '#/cases/1/steps/0' and
           two_gate['cases'][1]['id'] == 'gate-2-first', 'cross-ticket consume authorization source')
    winner = _resolve(documents, authorization['source_ref'])
    _check(_same(authorization['envelope'], {key: winner[key] for key in ('operationId', 'actor', 'action', 'body')}),
           'cross-ticket consume authorization input')
    _check(_same(conflict['envelope'], dict(
        consume_b['envelope'], body=dict(consume_b['envelope']['body'], consume_id='consume-A'),
    )), 'cross-ticket consume control input')
    for step, auth, ticket in ((consume_a, setup['steps'][13], 'A'), (consume_b, authorization, 'B')):
        envelope = step['envelope']
        auth_body = auth['envelope']['body']
        binding = {key: auth_body[key] for key in ('right_id', 'version', 'gate_role', 'request')}
        _check(envelope['action'] == 'admission_consume' and _same(envelope['body'], {
            **binding, 'consume_id': f'consume-{ticket}', 'idempotency_key': envelope['body']['idempotency_key'],
        }), 'cross-ticket consume scan binding')
        evidence = step['receipt']['evidence']
        _check(_same(tuple(evidence[key] for key in ('decision', 'right_id', 'consume_id', 'version_after',
                                                    'gate_role', 'request')),
                     ('CONSUMED_ONCE', f'issue-{ticket}', f'consume-{ticket}', 2,
                      binding['gate_role'], binding['request'])), 'cross-ticket consume receipt evidence')

    for i, (pair, checkpoint, pointer) in enumerate(zip(pairs, fixture['checkpoints'], (
        '/common_steps/0', '/common_steps/1', '/cases/0', '/cases/1',
    ), strict=True)):
        step_ref = CROSS_TICKET_CONSUME + '#' + pointer
        step_id = checkpoint['step_id']
        _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'} and
               checkpoint['input_ref'] == pair['input_ref'] == step_ref + '/envelope',
               'cross-ticket consume checkpoint input')
        step = _resolve(documents, step_ref)
        _check(step['id'] == step_id, 'cross-ticket consume checkpoint write identity')
        if step is conflict:
            _check(_same((step['http_status'], step['rejection']),
                         (422, {'error': 'CONSUME_BINDING_CONFLICT', 'rejected': True})),
                   'cross-ticket consume conflict outcome')
            refs[step_id] = step_ref + '/rejection'
        else:
            _check(_same(step['http_status'], 200) and step['receipt']['duplicate'] is False,
                   'cross-ticket consume accepted outcome')
            refs[step_id] = step_ref + '/receipt'
        _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
               'cross-ticket consume outcome references')
        receipts = {name: _resolve(documents, ref) for name, ref in refs.items()}
        _validate_cross_ticket_consume_reads(checkpoint, i, receipts)
        if step is conflict:
            after_a = fixture['checkpoints'][1]['observations']
            for name, observation in checkpoint['observations'].items():
                for field in ('response', 'journal_sha256'):
                    _check(_same(observation[field], after_a[name][field]), 'cross-ticket consume refusal read parity')
            del refs[step_id]


def _validate_cross_ticket_consume_reads(checkpoint, index, receipts):
    observations = checkpoint['observations']
    journal_sha256 = observations['booking-A']['journal_sha256']['before']
    _check(set(journal_sha256) == {'reservation', 'admission', 'settlement', 'credit', 'resale'} and
           all(re.fullmatch(r'[0-9a-f]{64}', digest) for digest in journal_sha256.values()),
           'cross-ticket consume journal digests')
    for ticket, slot, authorization_id, gate in (('A', 0, 'admit-A', 'gate-1'), ('B', 1, 'admit-B-gate-2', 'gate-2')):
        issued = receipts[f'issue-{ticket}']['reservation']
        payment = receipts[f'payment-{ticket}']['reservation']
        adopted = receipts[f'adopt-{ticket}']['credential']
        authorization = receipts['authorize-A' if ticket == 'A' else 'authorize-B-gate-2']
        booking = observations[f'booking-{ticket}']['response']['result']
        admission = observations[f'admission-{ticket}']['response']['result']
        reservation_id, right_id, holder = f'reserve-{ticket}', f'issue-{ticket}', f'buyer-{ticket}'
        identity = (reservation_id, 'show-journey', slot, right_id)
        _check(_same(tuple(issued[key] for key in ('reservation_id', 'show_id', 'slot', 'issuance_id')), identity),
               'cross-ticket consume issuance identity')
        for result in (booking, admission, adopted):
            _check(_same(tuple(result[key] for key in ('reservation_id', 'show_id', 'slot', 'slot_right_id')), identity),
                   f'cross-ticket consume ticket identity mismatch for ticket {ticket} against issuance receipt')
        _check(_same((payment['phase'], issued['phase'], adopted['phase'], adopted['version']),
                     ('PAYMENT_NOTED', 'ISSUED', 'ELIGIBLE', 1)), 'cross-ticket consume setup phases')
        for key in ('reservation_id', 'order_id', 'payment_ref', 'show_id', 'slot', 'buyer_role'):
            _check(_same(booking[key], issued[key]) and _same(issued[key], payment[key]),
                   'cross-ticket consume payment association')
        _check(booking['issuance_id'] == issued['issuance_id'], 'cross-ticket consume issuance association')
        _check(_same(tuple(authorization['admission'][key] for key in ('right_id', 'admission_id', 'gate_role', 'version')),
                     (right_id, authorization_id, gate, 1)), 'cross-ticket consume authorization association')
        consumed = f'consume-{ticket}' in receipts
        receipt = receipts[f'consume-{ticket}'] if consumed else authorization
        admission_id, consume_id, version = (None, f'consume-{ticket}', 2) if consumed else (authorization_id, None, 1)
        _check(_same(admission, receipt['credential']), 'cross-ticket consume admission receipt association')
        _check((booking['phase'], admission['phase']) ==
               (('CONSUMED', 'CONSUMED') if consumed else ('ADMISSION_AUTHORIZED', 'AUTHORIZED')),
               'cross-ticket consume checkpoint phases')
        for right in (issued['right'], adopted, booking['right'], admission):
            expected = (1, None) if right is issued['right'] or right is adopted else (version, admission_id)
            _check(_same(tuple(right[key] for key in ('right_id', 'holder_role', 'version', 'admission_id')),
                         (right_id, holder, *expected)), 'cross-ticket consume right binding')
        _check((booking['admission_id'], booking['consume_id'], admission['consume_id'], admission['gate_role']) ==
               (admission_id, consume_id, consume_id, gate), 'cross-ticket consume checkpoint identifiers')
        _check(booking['slot_state'] == admission['slot_state'] == 'ISSUED', 'cross-ticket consume slot state')

        consume_count = (0, 1, 1, 2)[index]
        for label, body, entries in (('booking', {'reservation_id': reservation_id}, 13 + consume_count),
                                     ('admission', {'right_id': right_id}, 5 + consume_count)):
            name = f'{label}-{ticket}'
            observation = observations[name]
            query = f'get_{label}'
            digest_input = {'action': query, 'body': body}
            _check(_same(observation['request'], {
                'operationId': f"op-cross-ticket-consume-{checkpoint['step_id']}-{name}", 'actor': holder, **digest_input,
            }), 'cross-ticket consume read request association')
            response = observation['response']
            _check(response['query'] == query and response['query_digest'] ==
                   hashlib.sha256(_canonical(digest_input).encode()).hexdigest(), 'cross-ticket consume read association')
            _check(_same(response['accepted_through'], {'journal_entries': entries, 'logical_time_ms': 1000000}),
                   'cross-ticket consume read watermark')
            _check(_same(observation['journal_sha256'], {'before': journal_sha256, 'after': journal_sha256}),
                   'cross-ticket consume read journal digest parity')


def _validate_listing_read_observations(checkpoint, listing, open_listing, journal_entries, logical_time_ms, label):
    summary_fields = ('listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase')
    page = {
        'entries': [{field: listing[field] for field in summary_fields}] if open_listing else [],
        'next_cursor': None,
        'truncated': False,
    }
    for query, request, body in (
        ('list_open_listings', {'actor': 'viewer'}, page),
        ('get_listing', {'actor': 'buyer-1', 'listing_id': 'list-1'}, listing),
    ):
        observation = checkpoint['observations'][query]
        _check(set(observation) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref'},
               f'{label} observation fields')
        _check(_same(observation['request'], request), f'{label} request association')
        response = observation['response']
        digest = hashlib.sha256(_canonical({'query': query, 'input': request}).encode()).hexdigest()
        _check(_same({key: value for key, value in response.items() if key != 'body'}, {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY', 'query_digest': digest,
            'accepted_through': {
                'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
                'logical_time_ms': logical_time_ms, 'journal_entries': journal_entries,
            },
        }), f'{label} response metadata association')
        _check(_same(response['body'], body), f'{label} {checkpoint["step_id"]} {query} checkpoint content')


def _validate_cross_show_payment_reads(pair, pack, documents, read):
    fixture = _validate_read_pair(pair, CROSS_SHOW_PAYMENT_READS, 'test_cross_show_payment_reads', 0, read)
    _check(set(fixture) == {'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'checkpoints'},
           'cross-show payment fixture fields')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'cross-show payment source pins')
    checkpoint, = fixture['checkpoints']
    _check(set(checkpoint) == {'step_id', 'action', 'input_ref', 'write_outcome_refs', 'observations'},
           'cross-show payment checkpoint fields')
    writes = {entry['step_id']: entry for entry in pack['entries'] if entry['case_id'] == fixture['case_id']}
    payment = writes['payment-2']
    _check((checkpoint['step_id'], checkpoint['action']) == ('payment-2', payment['action']) and
           checkpoint['input_ref'] == pair['input_ref'] == payment['input_ref'],
           'cross-show payment checkpoint input association')
    refs = {name: writes[name]['outcome_ref'] + '/receipt'
            for name in ('payment', 'issue', 'resale-payment', 'transfer', 'payment-2')}
    _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
           'cross-show payment receipt references')
    for ref in refs.values():
        _resolve(documents, ref)
    outcome = _resolve(documents, payment['outcome_ref'])
    views = outcome['diagnostic_snapshot']
    observations = checkpoint['observations']
    journals = observations['reserve-1']['journal_sha256']['before']
    _check(set(journals) == {'reservation', 'resale', 'settlement', 'admission', 'credit'} and
           all(isinstance(digest, str) and re.fullmatch(r'[0-9a-f]{64}', digest) for digest in journals.values()),
           'cross-show payment journal digests')
    for name, actor, view in (('reserve-1', 'buyer-1', 'reservation'), ('reserve-2', 'buyer-3', 'reservation_2')):
        observation = observations[name]
        _check(set(observation) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256'},
               'cross-show payment observation fields')
        request = observation['request']
        query_input = {'action': 'get_booking', 'body': {'reservation_id': name}}
        _check(_same(request, {'operationId': f'op-cross-show-payment-{name}', 'actor': actor, **query_input}),
               'cross-show payment booking request association')
        response = observation['response']
        _check(response.get('result', {}).get('reservation_id') == request['body']['reservation_id'],
               'cross-show payment response reservation ID differs from request')
        _check(_same(response, {
            'read_schema_version': '0.1', 'query': 'get_booking', 'fixture_mode': 'REFERENCE_IN_MEMORY',
            'query_digest': hashlib.sha256(_canonical(query_input).encode()).hexdigest(),
            'accepted_through': {'journal_entries': 10, 'logical_time_ms': outcome['receipt']['logical_time_ms']},
            'result': views[view],
        }), 'cross-show payment booking response association')
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               'cross-show payment journal digest association')


def _validate_resale_payment_checkpoint(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, RESALE_PAYMENT_READS, 'test_resale_payment_checkpoints', checkpoint_index, read)
    _check(set(fixture) == {'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'checkpoints'},
           'resale payment fixture fields')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'resale payment source pins')
    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(set(checkpoint) == {'step_id', 'action', 'input_ref', 'write_outcome_refs', 'observations'},
           'resale payment checkpoint fields')
    writes = {entry['step_id']: entry for entry in pack['entries'] if entry['case_id'] == fixture['case_id']}
    step_id = checkpoint['step_id']
    write = writes[step_id]
    _check(checkpoint['action'] == write['action'] and
           checkpoint['input_ref'] == pair['input_ref'] == write['input_ref'], 'resale payment input association')
    _resolve(documents, pair['input_ref'])
    names = ('payment', 'issue', 'list', *RESALE_PAYMENT_CHECKPOINTS[:checkpoint_index + 1])
    refs = {name: writes[name]['outcome_ref'] + '/' + writes[name]['outcome_kind'] for name in names}
    _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
           'resale payment write outcome references')
    outcomes = {name: _resolve(documents, ref) for name, ref in refs.items()}
    _check(outcomes['reuse-primary'] == 'PAYMENT_BINDING_CONFLICT', 'resale payment refusal association')

    booking = checkpoint['observations']['get_booking']
    listing = checkpoint['observations']['get_listing']
    journals = booking['journal_sha256']['before']
    _check(set(journals) == {'reservation', 'resale', 'settlement', 'admission', 'credit'} and
           all(isinstance(digest, str) and re.fullmatch(r'[0-9a-f]{64}', digest) for digest in journals.values()),
           'resale payment journal digests')
    for observation in (booking, listing):
        _check(set(observation) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256'},
               'resale payment observation fields')
        _check(_same(observation['journal_sha256'], {'before': journals, 'after': journals}),
               'resale payment journal digest association')

    envelope = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY'}
    query_input = {'action': 'get_booking', 'body': {'reservation_id': 'reserve-1'}}
    _check(_same(booking['request'], {'operationId': f'op-resale-payment-checkpoints-{step_id}',
                                     'actor': 'buyer-1', **query_input}), 'resale payment booking request association')
    issue = outcomes['issue']
    _check(_same(booking['response'], {
        **envelope, 'query': 'get_booking',
        'query_digest': hashlib.sha256(_canonical(query_input).encode()).hexdigest(),
        'accepted_through': {'journal_entries': 6, 'logical_time_ms': issue['logical_time_ms']},
        'result': issue['reservation'],
    }), f'resale payment {step_id} booking response differs from issuance receipt')

    request = {'actor': 'buyer-1', 'listing_id': 'list-1'}
    _check(_same(listing['request'], request), 'resale payment listing request association')
    receipt = outcomes['list' if checkpoint_index == 0 else step_id]
    response = listing['response']
    _check(_same(response['body'], receipt['listing']),
           f'resale payment {step_id} listing body differs from checkpoint receipt')
    _check(_same(response, {
        **envelope,
        'query_digest': hashlib.sha256(_canonical({'query': 'get_listing', 'input': request}).encode()).hexdigest(),
        'accepted_through': {
            'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
            'logical_time_ms': receipt['logical_time_ms'], 'journal_entries': 3 + checkpoint_index,
        },
        'body': receipt['listing'],
    }), f'resale payment {step_id} listing response association')


def _validate_listing_branch(fixture, inputs, outputs, index):
    steps = inputs['cases'][0]['steps']
    writes = outputs['cases'][0]['steps']
    step = steps[8]
    envelope = {'operationId': 'op-delisting-list', 'actor': 'fixture-actor',
                'action': 'resale_list_resale', 'body': step['body']}
    identity = {'actor': envelope['actor'], 'operation_id': envelope['operationId'],
                'subject': {'action': envelope['action'], 'field': 'listing_id', 'id': 'list-1'}}
    _check(step['action'] == envelope['action'] and fixture['input_ref'] == writes[8]['input_ref'] and
           _same(fixture['envelope'], envelope) and _same(fixture['recovery_request'], identity),
           'listing loss write identity')
    _check(_same(fixture['expected_caller'], {
        'operationId': envelope['operationId'], 'idempotency_key': 'list', 'attempts': 1,
        'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
    }), 'listing loss caller')
    case = fixture['cases'][index]
    prefix = fixture['sources']['outcome']['path'] + '#/cases/0/steps/'
    receipt_ref = prefix + '8/receipt'
    _check(case['caller_observation_ref'] == LISTING_LOSS + '#/expected_caller' and
           _same(case['producer_evidence'], {
               'dispatches': index, 'hidden_receipt_ref': receipt_ref if index else None,
               'journal_delta': {'admission': 0, 'reservation': 0, 'resale': index, 'settlement': 0, 'credit': 0},
               'appended_journal_entries': {'resale': [{
                   'op': 'list_resale', 'subject_id': 'list-1', 'idempotency_key': 'list',
               }]} if index else {},
           }), 'listing loss producer')
    obs = case['observations']
    names = {'request-cut', 'list_open_listings', 'get_listing', 'get_right', 'get_credential'}
    if index:
        names.add('recover-first-receipt')
    _check(set(obs) == names, 'listing loss read set')
    for name, observation in obs.items():
        fields = {'request', 'http_status', 'response', 'binding_key', 'binding_ref'}
        if name in ('list_open_listings', 'get_credential'):
            fields.add('journal_sha256')
        if name == 'recover-first-receipt':
            fields.update({'through_from', 'receipt_ref'})
        _check(set(observation) == fields, f'listing loss {name} fields')
    common = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY'}
    cut = {'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
           'journal_entries': 2 + index, 'logical_time_ms': 1000000}

    def check_read(name, request, body):
        recovery = name in ('request-cut', 'recover-first-receipt')
        query = 'get_operation_recovery' if recovery else name
        digest = hashlib.sha256(_canonical({'query': query, 'input': request}).encode()).hexdigest()
        if name == 'recover-first-receipt':
            digest = '<request-digest>'
        bare = not index and name in ('request-cut', 'get_listing')
        response = body if bare else {**common, 'accepted_through': cut, 'query_digest': digest, 'body': body}
        point = obs[name]
        status = 404 if bare and name == 'get_listing' else 200
        _check(_same(point['request'], request) and _same(point['http_status'], status) and
               _same(point['response'], response), f'listing loss {name} association')

    check_read('request-cut', {**identity, 'request_cut': True},
               {'status': 'CUT_AVAILABLE' if index else 'UNKNOWN', 'retry_granted': False})
    if index:
        check_read('recover-first-receipt', identity, {'status': 'ACCEPTED', 'retry_granted': False})
        _check(obs['recover-first-receipt']['receipt_ref'] == receipt_ref, 'listing loss receipt')
    listing = writes[8]['receipt']['listing']
    summary = {k: listing[k] for k in (
        'listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase',
    )}
    check_read('list_open_listings', {'actor': 'viewer'},
               {'entries': [summary] if index else [], 'next_cursor': None, 'truncated': False})
    check_read('get_listing', {'actor': 'buyer-1', 'listing_id': 'list-1'},
               listing if index else {'error': 'NOT_FOUND', 'rejected': True})
    right = copy.deepcopy(writes[7]['receipt'])
    right['applied'] = 'view_right'
    if index:
        right['right'] = writes[8]['receipt']['right']
        right['ticket'].update(active_listing_id='list-1', sale_phase='LISTED', eligible=False)
    check_read('get_right', {'actor': 'buyer-1', 'right_id': 'issue-1'}, right)

    comparison = {'right_id': 'issue-1', 'version': 1, 'holder_role': 'buyer-1'}
    local = {'action': 'get_credential', 'body': comparison}
    venue = {k: v for k, v in writes[10]['receipt'].items() if k != 'right'}
    venue.update(applied='view_credential', presentation={
        **comparison, 'fresh': not index, 'decision': 'LISTING_LOCKED' if index else None,
        **{key: venue[key] for key in (
            'offline_admission', 'venue_credential_reissued', 'admission_routing_production', 'external_admission',
        )},
    })
    point = obs['get_credential']
    _check(_same(point['request'], {**local, 'actor': 'gate-a', 'operationId': 'op-listing-credential-list'})
           and _same(point['response'], {
               **common, 'query': 'get_credential', 'result': venue,
               'query_digest': hashlib.sha256(_canonical(local).encode()).hexdigest(),
               'accepted_through': {'journal_entries': 2, 'logical_time_ms': 1000000},
           }), 'listing loss get_credential association')
    journals = point['journal_sha256']
    _check(_same(journals['before'], journals['after']) and
           _same(journals, obs['list_open_listings']['journal_sha256']), 'listing loss journals')
    refs = {name: prefix + str(i) + '/receipt' for name, i in (
        ('payment', 4), ('issuance', 5), ('resale_adoption', 7), ('admission_adoption', 10),
    )}
    if index:
        refs['listing'] = receipt_ref
    return refs


def _validate_listing_loss(pair, index, pack, documents, read):
    fixture = _validate_read_pair(pair, LISTING_LOSS, 'test_listing_loss_recovery', index, read)
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'listing loss source pins')
    _check(_same(fixture['qualifications'], {
        'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED', 'privacy': 'UNDETERMINED',
        'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
        'external_commerce_acceptance': 'UNVERIFIED',
    }), 'listing loss qualifications')
    refs = _validate_listing_branch(fixture, documents[pack['input']['path']], documents[pack['output']['path']], index)
    _check(pair['input_ref'] == fixture['input_ref'] and _same(pair['write_outcome_refs'], refs) and
           pair['caller_observation_ref'] == LISTING_LOSS + '#/expected_caller' and
           pair['producer_evidence_ref'] == f'{LISTING_LOSS}#/cases/{index}/producer_evidence',
           'listing loss write references')


def _validate_buyer_hold_branch(fixture, parent, index):
    hold = parent['steps'][1]['envelope']
    identity = {'actor': hold['actor'], 'operation_id': hold['operationId'],
                'subject': {'action': 'resale_hold_buy', 'field': 'hold_id', 'id': hold['body']['hold_id']}}
    _check(fixture['input_ref'] == COMPETING_RESALE_BUYER + '#/steps/1/envelope' and
           _same(fixture['envelope'], hold) and _same(fixture['recovery_request'], identity),
           'buyer hold write identity')
    key = hold['body']['idempotency_key']
    _check(_same(fixture['expected_caller'], {
        'operationId': hold['operationId'], 'idempotency_key': key, 'attempts': 1,
        'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
    }), 'buyer hold caller')
    case = fixture['cases'][index]
    receipt_ref = COMPETING_RESALE_BUYER + '#/steps/1/receipt'
    _check(case['caller_observation_ref'] == BUYER_HOLD_RECOVERY + '#/expected_caller' and
           _same(case['producer_evidence'], {
               'dispatches': index, 'hidden_receipt_ref': receipt_ref if index else None,
               'journal_delta': {'admission': 0, 'reservation': 0, 'resale': index, 'settlement': 0, 'credit': 0},
               'appended_journal_entries': {'resale': [{
                   'op': 'hold_buy', 'subject_id': 'hold-1', 'idempotency_key': key,
               }]} if index else {},
           }), 'buyer hold producer')
    obs = case['observations']
    checkpoint = parent['checkpoints'][index]['observations']
    for query in ('get_listing', 'get_right'):
        _check(_same(obs[query], checkpoint[query]), f'buyer hold {query} checkpoint')
    listed = parent['checkpoints'][0]['observations']['get_listing']['response']['body']
    summary = {key: listed[key] for key in (
        'listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase',
    )}
    cut = checkpoint['get_listing']['response']['accepted_through']
    common = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY', 'accepted_through': cut}

    def check_read(name, request, body):
        query = 'list_open_listings' if name == 'list_open_listings' else 'get_operation_recovery'
        digest = hashlib.sha256(_canonical({'query': query, 'input': request}).encode()).hexdigest()
        if name == 'recover-first-receipt':
            digest = '<request-digest>'
        response = body if body.get('status') == 'UNKNOWN' else {**common, 'query_digest': digest, 'body': body}
        point = obs[name]
        fields = {'request', 'http_status', 'response', 'binding_key', 'binding_ref'}
        if name == 'recover-first-receipt':
            fields.update({'receipt_ref', 'through_from'})
        _check(set(point) == fields and point['http_status'] == 200 and _same(point['request'], request)
               and _same(point['response'], response), f'buyer hold {name} association')

    check_read('list_open_listings', {'actor': 'viewer'},
               {'entries': [] if index else [summary], 'next_cursor': None, 'truncated': False})
    check_read('request-cut', {**identity, 'request_cut': True},
               {'status': 'CUT_AVAILABLE' if index else 'UNKNOWN', 'retry_granted': False})
    if index:
        check_read('recover-first-receipt', identity, {'status': 'ACCEPTED', 'retry_granted': False})
        _check(obs['recover-first-receipt']['receipt_ref'] == receipt_ref, 'buyer hold receipt')


def _validate_buyer_hold_recovery(pair, index, read):
    fixture = _validate_read_pair(pair, BUYER_HOLD_RECOVERY, 'test_buyer_hold_recovery', index, read)
    parent = _pin_check(fixture['sources']['competing_buyer'], COMPETING_RESALE_BUYER, read, 'buyer hold parent')
    _check(_same(fixture['sources'], {**parent['sources'], 'competing_buyer': fixture['sources']['competing_buyer']}),
           'buyer hold sources')
    _check(_same(fixture['qualifications'], {
        'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED', 'privacy': 'UNDETERMINED',
        'legal_and_accounting_effects': 'UNDETERMINED', 'external_commerce_acceptance': 'UNVERIFIED',
        'economic_finality': 'UNDETERMINED',
    }), 'buyer hold qualifications')
    _check(pair['input_ref'] == fixture['input_ref'] and
           pair['caller_observation_ref'] == fixture['cases'][index]['caller_observation_ref'] and
           pair['producer_evidence_ref'] == f'{BUYER_HOLD_RECOVERY}#/cases/{index}/producer_evidence' and
           _same(pair['write_outcome_refs'], parent['checkpoints'][index]['write_outcome_refs']),
           'buyer hold branch references')
    _validate_buyer_hold_branch(fixture, parent, index)


def _validate_lost_delisting_receipt(pair, case_index, checkpoint, pack, documents, read):
    fixture = _validate_read_pair(pair, LOST_DELISTING_RECEIPT, 'test_lost_delisting_receipt', case_index, read)
    _check(set(fixture) == {
        'record_schema_version', 'normative', 'consumer', 'case_id', 'qualifications', 'sources',
        'input_ref', 'envelope', 'recovery_request', 'expected_caller', 'cases',
    }, 'lost delisting fixture fields')
    _check(_same(fixture['qualifications'], {
        'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED', 'privacy': 'UNDETERMINED',
        'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
        'external_commerce_acceptance': 'UNVERIFIED',
    }), 'lost delisting qualifications')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'lost delisting source pins')
    writes = {entry['step_id']: entry for entry in pack['entries'] if entry['case_id'] == fixture['case_id']}
    cancel = writes['cancel-list']
    _check(pair['input_ref'] == fixture['input_ref'] == cancel['input_ref'] and
           cancel['action'] == 'resale_cancel_listing', 'lost delisting input association')
    body = _resolve(documents, pair['input_ref'])
    _check(_same(body, {
        'idempotency_key': 'cancel-list', 'listing_id': 'list-1', 'seller_role': 'buyer-1',
    }), 'lost delisting input body')
    envelope = {'operationId': 'op-delisting-cancel-list', 'actor': 'fixture-actor',
                'action': cancel['action'], 'body': body}
    _check(_same(fixture['envelope'], envelope), 'lost delisting write envelope association')
    identity = {'actor': envelope['actor'], 'operation_id': envelope['operationId'],
                'subject': {'action': envelope['action'], 'field': 'listing_id', 'id': 'list-1'}}
    _check(_same(fixture['recovery_request'], identity), 'lost delisting writer association')

    case = fixture['cases'][case_index]
    _check(set(case) == {'id', 'fault_point', 'caller_observation_ref', 'producer_evidence', 'observations'},
           'lost delisting case fields')
    fixture_doc = {LOST_DELISTING_RECEIPT: fixture}
    caller_ref = LOST_DELISTING_RECEIPT + '#/expected_caller'
    producer_ref = f'{LOST_DELISTING_RECEIPT}#/cases/{case_index}/producer_evidence'
    _check(case['caller_observation_ref'] == pair['caller_observation_ref'] == caller_ref and
           pair['producer_evidence_ref'] == producer_ref, 'lost delisting caller/producer references')
    _check(_same(_resolve(fixture_doc, caller_ref), {
        'operationId': envelope['operationId'], 'idempotency_key': 'cancel-list',
        'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
    }), 'lost delisting caller association')
    receipt_ref = cancel['outcome_ref'] + '/receipt'
    _check(_same(_resolve(fixture_doc, producer_ref), {
        'dispatches': case_index, 'hidden_receipt_ref': receipt_ref if case_index else None,
        'journal_delta': {'admission': 0, 'reservation': 0, 'resale': case_index, 'settlement': 0, 'credit': 0},
        'appended_journal_entries': {'resale': [{
            'op': 'cancel_listing', 'subject_id': 'list-1', 'idempotency_key': 'cancel-list',
        }]} if case_index else {},
    }), 'lost delisting producer association')

    source_refs = dict(DELISTING_CHECKPOINTS[0][2])
    if case_index:
        source_refs.update(DELISTING_CHECKPOINTS[1][2])
    prefix = pack['output']['path'] + '#/cases/0/steps/'
    refs = {label: prefix + pointer for label, pointer in source_refs.items()}
    _check(_same(pair['write_outcome_refs'], refs), 'lost delisting write outcome association')
    outcomes = {name: _resolve(documents, ref) for name, ref in refs.items()}
    _check(outcomes['authorization_refusal'] == 'LISTING_LOCKED', 'lost delisting prefix refusal')
    observations = case['observations']
    for query in ('list_open_listings', 'get_credential'):
        _check(_same(observations[query], checkpoint['observations'][query]),
               f'lost delisting {query} checkpoint association')

    request = {**identity, 'request_cut': True}
    point = observations['request-cut']
    _check(set(point) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref'} and
           _same(point['request'], request), 'lost delisting request-cut request association')
    if case_index:
        lookup = observations['recover-first-receipt']
        _check(set(lookup) == set(point) | {'receipt_ref', 'through_from'} and _same(lookup['request'], identity),
               'lost delisting lookup request association')
        _check(lookup['receipt_ref'] == receipt_ref == refs['cancellation_receipt'],
               'lost delisting receipt association')
        receipt = _resolve(documents, lookup['receipt_ref'])
        _check(receipt['applied'] == 'cancel_listing' and
               _same([receipt['listing']['listing_id'], receipt['listing']['phase']], ['list-1', 'CANCELLED']),
               'lost delisting receipt association')
        cut = checkpoint['observations']['list_open_listings']['response']['accepted_through']
        digest = hashlib.sha256(_canonical({'query': 'get_operation_recovery', 'input': request}).encode()).hexdigest()
        common = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY', 'accepted_through': cut}
        _check(_same(point['response'], {
            **common, 'query_digest': digest, 'body': {'status': 'CUT_AVAILABLE', 'retry_granted': False},
        }), 'lost delisting cut response association')
        _check(_same(lookup['response'], {
            **common, 'query_digest': '<request-digest>', 'body': {'status': 'ACCEPTED', 'retry_granted': False},
        }), 'lost delisting lookup response association')
    else:
        _check(_same(point['response'], {'status': 'UNKNOWN', 'retry_granted': False}),
               'lost delisting unknown response association')


def _validate_resale_payment_recovery(pair, case_index, pack, documents, read):
    fixture = _validate_read_pair(pair, RESALE_PAYMENT_RECOVERY, 'test_resale_payment_recovery', case_index, read)
    _check(set(fixture) == {
        'record_schema_version', 'normative', 'consumer', 'case_id', 'qualifications', 'sources',
        'input_ref', 'envelope', 'recovery_request', 'expected_caller', 'cases',
    }, 'resale payment recovery fixture fields')
    _check(_same(fixture['qualifications'], {
        'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED',
        'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
        'external_commerce_acceptance': 'UNVERIFIED',
    }), 'resale payment recovery qualifications')
    _check(_same(fixture['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'resale payment recovery source pins')
    writes = {entry['step_id']: entry for entry in pack['entries'] if entry['case_id'] == fixture['case_id']}
    payment = writes['resale-payment']
    _check(pair['input_ref'] == fixture['input_ref'] == payment['input_ref'], 'resale payment recovery input association')
    body = _resolve(documents, payment['input_ref'])
    envelope = {'operationId': 'op-issuance-history-resale-payment', 'actor': 'fixture-actor',
                'action': payment['action'], 'body': body}
    _check(_same(fixture['envelope'], envelope), 'resale payment recovery write envelope association')
    identity = {'actor': envelope['actor'], 'operation_id': envelope['operationId'],
                'subject': {'action': payment['action'], 'field': 'listing_id', 'id': body['listing_id']}}
    _check(_same(fixture['recovery_request'], identity), 'resale payment recovery writer association')

    case = fixture['cases'][case_index]
    _check(set(case) == {'id', 'fault_point', 'caller_observation_ref', 'producer_evidence', 'observations'},
           'resale payment recovery case fields')
    fixture_doc = {RESALE_PAYMENT_RECOVERY: fixture}
    caller_ref = RESALE_PAYMENT_RECOVERY + '#/expected_caller'
    producer_ref = f'{RESALE_PAYMENT_RECOVERY}#/cases/{case_index}/producer_evidence'
    _check(case['caller_observation_ref'] == pair['caller_observation_ref'] == caller_ref and
           pair['producer_evidence_ref'] == producer_ref, 'resale payment recovery caller/producer references')
    _check(_same(_resolve(fixture_doc, caller_ref), {
        'operationId': envelope['operationId'], 'idempotency_key': body['idempotency_key'],
        'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
    }), 'resale payment recovery caller association')
    receipt_ref = payment['outcome_ref'] + '/receipt'
    _check(_same(_resolve(fixture_doc, producer_ref), {
        'dispatches': case_index, 'hidden_receipt_ref': receipt_ref if case_index else None,
        'journal_delta': {'admission': 0, 'reservation': 0, 'resale': case_index, 'settlement': 0, 'credit': 0},
        'appended_journal_entries': {'resale': [{
            'op': 'observe_resale_payment', 'subject_id': body['listing_id'], 'idempotency_key': body['idempotency_key'],
        }]} if case_index else {},
    }), 'resale payment recovery producer association')

    names = ('list', 'reuse-primary', 'resale-payment') if case_index else ('list', 'reuse-primary')
    refs = {name: writes[name]['outcome_ref'] + '/' + writes[name]['outcome_kind'] for name in names}
    _check(_same(pair['write_outcome_refs'], refs), 'resale payment recovery write outcome association')
    outcomes = {name: _resolve(documents, ref) for name, ref in refs.items()}
    _check(outcomes['reuse-primary'] == 'PAYMENT_BINDING_CONFLICT', 'resale payment recovery prefix refusal')
    checkpoint = _resolve(documents, writes[names[-1]]['outcome_ref'])
    listing = checkpoint['diagnostic_snapshot']['listing']
    right = checkpoint['diagnostic_snapshot']['resale_right']
    observations = case['observations']
    if case_index:
        lookup = observations['recover-first-receipt']
        _check(lookup.get('receipt_ref') == receipt_ref and
               _same(_resolve(documents, lookup['receipt_ref'])['listing'], listing),
               'resale payment recovery receipt association')

    cut = {'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
           'logical_time_ms': outcomes['list']['logical_time_ms'], 'journal_entries': 3 + case_index}
    expected_reads = {
        'request-cut': ({**identity, 'request_cut': True}, 'get_operation_recovery',
                        {'status': 'CUT_AVAILABLE' if case_index else 'UNKNOWN', 'retry_granted': False}),
        'get_listing': ({'actor': 'buyer-1', 'listing_id': 'list-1'}, 'get_listing', listing),
        'get_right': ({'actor': 'buyer-1', 'right_id': 'issue-1'}, 'get_right', right),
    }
    if case_index:
        expected_reads['recover-first-receipt'] = (
            identity, 'get_operation_recovery', {'status': 'ACCEPTED', 'retry_granted': False},
        )
    for name, (request, query, result) in expected_reads.items():
        observation = observations[name]
        fields = {'request', 'http_status', 'response', 'binding_key', 'binding_ref'}
        if name == 'recover-first-receipt':
            fields.update({'through_from', 'receipt_ref'})
        _check(set(observation) == fields and _same(observation['request'], request),
               f'resale payment recovery {name} request association')
        response = result
        if result.get('status') != 'UNKNOWN':
            digest_input = {'query': query, 'input': request}
            digest = hashlib.sha256(_canonical(digest_input).encode()).hexdigest()
            response = {
                'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
                'query_digest': '<request-digest>' if name == 'recover-first-receipt' else digest,
                'accepted_through': cut, 'body': result,
            }
        _check(_same(observation['response'], response), f'resale payment recovery {name} response association')


def _validate_competing_resale_buyer(pairs, pack, documents, read):
    input_steps_ref = f"{pack['input']['path']}#/cases/0/steps"
    outcome_steps_ref = f"{pack['output']['path']}#/cases/0/steps"
    outcome_refs = {'list': f'{outcome_steps_ref}/8/receipt'}
    listing_step = _resolve(documents, f'{input_steps_ref}/8')
    _check((listing_step['id'], listing_step['action']) == ('list', 'resale_list_resale'),
           'competing resale source listing')
    receipt = _resolve(documents, outcome_refs['list'])
    for index, (pair, (step_id, action, error, entries)) in enumerate(
        zip(pairs, COMPETING_RESALE_CHECKPOINTS, strict=True)
    ):
        fixture = _validate_read_pair(pair, COMPETING_RESALE_BUYER, 'test_competing_resale_buyer', index, read)
        _check(set(fixture) == {
            'record_schema_version', 'case_id', 'normative', 'consumer', 'sources', 'source_prefix',
            'steps', 'checkpoints',
        } and len(fixture['steps']) == len(COMPETING_RESALE_CHECKPOINTS), 'competing resale fixture fields')
        _check(_same(fixture['sources'], {
            'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
        }), 'competing resale source pins')
        _check(_same(fixture['source_prefix'], {
            'input_steps_ref': input_steps_ref, 'outcome_steps_ref': outcome_steps_ref, 'through_step': 8,
        }), 'competing resale source prefix')
        checkpoint = fixture['checkpoints'][index]
        _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
               'competing resale checkpoint fields')
        docs = {**documents, COMPETING_RESALE_BUYER: fixture}
        step = fixture['steps'][index]
        input_ref = f'{COMPETING_RESALE_BUYER}#/steps/{index}/envelope'
        _check(pair['input_ref'] == checkpoint['input_ref'] == input_ref and
               _resolve(docs, input_ref) is step['envelope'] and
               (step['id'], step['envelope']['action']) == (step_id, action), 'competing resale input association')
        kind = 'rejection' if error else 'receipt'
        _check(set(step) == {'id', 'envelope', 'http_status', kind} and
               _same(step['http_status'], 422 if error else 200), 'competing resale write outcome fields')
        outcome_refs[step_id] = f'{COMPETING_RESALE_BUYER}#/steps/{index}/{kind}'
        _check(_same(pair['write_outcome_refs'], outcome_refs) and
               _same(checkpoint['write_outcome_refs'], outcome_refs), 'competing resale write outcome references')
        outcome = _resolve(docs, pair['write_outcome_refs'][step_id])
        if error:
            _check(_same(outcome, {'error': error, 'rejected': True}), 'competing resale rejection association')
        else:
            _check(outcome['applied'] == action.removeprefix('resale_') and outcome['duplicate'] is False,
                   'competing resale receipt association')
            receipt = outcome

        right = receipt['right']
        observations = checkpoint['observations']
        for query, request in (
            ('get_listing', {'actor': 'buyer-1', 'listing_id': 'list-1'}),
            ('get_right', {'actor': right['holder_role'], 'right_id': right['right_id']}),
        ):
            observation = observations[query]
            _check(set(observation) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref'} and
                   _same(observation['request'], request), 'competing resale observation request association')
            response = _resolve(docs, pair['observations'][query]['response_ref'])
            _check(_same({key: value for key, value in response.items() if key != 'body'}, {
                'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
                'query_digest': hashlib.sha256(_canonical({'query': query, 'input': request}).encode()).hexdigest(),
                'accepted_through': {
                    'source': 'resale', 'generation': '<process-local>', 'token': '<process-local>',
                    'logical_time_ms': receipt['logical_time_ms'], 'journal_entries': entries,
                },
            }), f'competing resale {step_id} {query} metadata association')
        listing = observations['get_listing']['response']['body']
        _check(_same(listing, receipt['listing']), f'competing resale {step_id} listing differs from checkpoint receipt')
        body = observations['get_right']['response']['body']
        identity = ('holder_role', 'version')
        _check(_same([body['right'][field] for field in identity], [right[field] for field in identity]),
               f'competing resale {step_id} right holder/version differs from checkpoint receipt')
        _check(_same(body['right'], right), f'competing resale {step_id} right differs from checkpoint receipt')
        ticket = body['ticket']
        ticket_fields = ('right_id', 'show_id', 'slot', *identity)
        _check(_same([ticket[field] for field in ticket_fields], [right[field] for field in ticket_fields]) and
               _same((ticket['active_listing_id'], ticket['sale_phase']),
                     (listing['listing_id'], listing['phase']) if listing['attached'] else (None, None)),
               f'competing resale {step_id} ticket association')


def _validate_closed_resale_ticket(pairs, pack, documents, read):
    before, after = (_validate_read_pair(pair, CLOSED_RESALE_TICKET, 'test_closed_resale_ticket', i, read)
                     for i, pair in enumerate(pairs))
    _check(_same(before, after), 'closed resale checkpoint fixture association')
    _check(set(before) == {
        'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'source_prefix',
        'close_write', 'checkpoints',
    }, 'closed resale fixture fields')
    _check(_same(before['sources'], {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pairs[0]['binding_index'],
    }) and _same(pairs[0]['binding_index'], pairs[1]['binding_index']), 'closed resale source pins')
    input_path, outcome_path = pack['input']['path'], pack['output']['path']
    case_pointer = '#/cases/1'
    _check(all(_resolve(documents, path + case_pointer)['id'] == before['case_id']
               for path in (input_path, outcome_path)), 'closed resale source case')
    input_steps = input_path + case_pointer + '/steps'
    outcome_steps = outcome_path + case_pointer + '/steps'
    _check(_same(before['source_prefix'], {
        'input_steps_ref': input_steps, 'outcome_steps_ref': outcome_steps, 'through_step': 12,
    }), 'closed resale source prefix')

    refs, receipts = {}, {}
    for label, number, action in (
        ('payment', 4, 'reservation_observe_payment'),
        ('issue', 5, 'reservation_issue'),
        ('resale-payment', 9, 'resale_observe_resale_payment'),
        ('transfer', 10, 'resale_accept_resale'),
        ('admission-adopt', 12, 'admission_adopt_issued'),
    ):
        step = _resolve(documents, f'{outcome_steps}/{number}')
        _check((step['id'], step['action'], step['input_ref']) == (label, action, f'{input_steps}/{number}/body'),
               'closed resale source step association')
        refs[label] = f'{outcome_steps}/{number}/receipt'
        receipts[label] = _resolve(documents, refs[label])
    transfer = receipts['transfer']
    original_listing, right = transfer['listing'], transfer['right']
    _check((original_listing['phase'], original_listing['transfer_id'], right['right_id'],
            right['holder_role'], right['version'], right['state']) ==
           ('TRANSFERRED', 'transfer-1', 'issue-1', 'buyer-2', 2, 'ACTIVE') and
           original_listing['terminal'] is False, 'closed resale transfer association')
    _check(receipts['payment']['reservation']['payment_ref'] == receipts['issue']['evidence']['payment_ref'] and
           receipts['resale-payment']['listing']['payment_ref'] == transfer['evidence']['payment_ref'],
           'closed resale payment and issuance association')
    closed_listing = {**original_listing, 'phase': 'CLOSED', 'terminal': True,
                      'accepted_entries': original_listing['accepted_entries'] + 1}
    close_receipt = {k: v for k, v in transfer.items() if k != 'evidence'}
    close_receipt.update(applied='close', listing=closed_listing)
    _check(_same(before['close_write'], {
        'envelope': {'operationId': 'op-closed-resale-ticket', 'actor': 'fixture-actor', 'action': 'resale_close',
                     'body': {'listing_id': 'list-1', 'idempotency_key': 'close-list-1'}},
        'http_status': 200, 'receipt': close_receipt,
    }), 'closed resale close receipt association')

    adoption = receipts['admission-adopt']
    credential = adoption['credential']
    _check((credential['right_id'], credential['holder_role'], credential['issued_version']) ==
           ('issue-1', 'buyer-1', 1) and credential['venue_credential_reissued'] is False,
           'closed resale issued credential association')
    comparison = {'right_id': 'issue-1', 'version': 2, 'holder_role': 'buyer-2'}
    source_views = _resolve(documents, input_path + case_pointer + '/final_expect/views')
    source_presentation = source_views['new_presentation']
    presentation = {
        **comparison, 'fresh': source_presentation['presentation.fresh'],
        'decision': source_presentation['presentation.decision'],
        **{field: adoption[field] for field in (
            'offline_admission', 'venue_credential_reissued', 'admission_routing_production', 'external_admission',
        )},
    }
    venue = {k: v for k, v in adoption.items() if k != 'right'}
    venue.update(applied='view_credential', presentation=presentation)

    close_ref = CLOSED_RESALE_TICKET + '#/close_write'
    views, journals = [], []
    for i, (pair, checkpoint) in enumerate(zip(pairs, before['checkpoints'], strict=True)):
        _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
               'closed resale checkpoint fields')
        input_ref = f'{close_ref}/envelope/body' if i else f'{input_steps}/12/body'
        write_refs = {**refs, 'close': f'{close_ref}/receipt'} if i else refs
        _check(pair['input_ref'] == checkpoint['input_ref'] == input_ref, 'closed resale input association')
        _check(_same(pair['write_outcome_refs'], write_refs) and _same(checkpoint['write_outcome_refs'], write_refs),
               'closed resale write outcome association')
        observed = checkpoint['observations']
        writes = observed['get_listing']['journal_sha256']['before']
        journals.append(writes)
        _check(set(writes) == {'reservation', 'resale', 'admission', 'settlement', 'credit'} and
               all(re.fullmatch(r'[0-9a-f]{64}', digest) for digest in writes.values()), 'closed resale journal hashes')
        requests = {
            'get_listing': {'actor': 'buyer-2', 'listing_id': 'list-1'},
            'get_right': {'actor': 'buyer-2', 'right_id': 'issue-1'},
            'get_credential': {
                'operationId': 'op-closed-resale-credential-' + checkpoint['step_id'],
                'actor': 'gate-a', 'action': 'get_credential', 'body': comparison,
            },
        }
        for query, request in requests.items():
            observation = observed[query]
            _check(set(observation) == {
                'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256',
            }, 'closed resale observation fields')
            _check(_same(observation['request'], request), 'closed resale request association')
            _check(_same(observation['journal_sha256'], {'before': writes, 'after': writes}),
                   'closed resale read journal association')
            response = observation['response']
            local = query == 'get_credential'
            cut = {'logical_time_ms': 1000000, 'journal_entries': 2 if local else 5 + i}
            digest_input = {'action': query, 'body': comparison} if local else {'query': query, 'input': request}
            if not local:
                cut.update(source='resale', generation='<process-local>', token='<process-local>')
            _check(_same(response['accepted_through'], cut) and
                   response['read_schema_version'] == '0.1' and response['fixture_mode'] == 'REFERENCE_IN_MEMORY' and
                   response['query_digest'] == hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
                   'closed resale response metadata association')
        _check(_same(observed['get_listing']['response']['body'], closed_listing if i else original_listing),
               'closed resale listing response association')
        right_view = observed['get_right']['response']['body']
        _check(_same(right_view['right'], right), 'closed resale buyer right association')
        views.append(right_view)
        credential_response = observed['get_credential']['response']
        _check(credential_response['query'] == 'get_credential' and _same(credential_response['result'], venue),
               'closed resale credential differs from the adopted credential or stale presentation')
    _check(_same(*views), 'closed resale right view changed')
    _check({name for name in journals[0] if journals[0][name] != journals[1][name]} == {'resale'},
           'closed resale journal change association')


def _validate_cross_listing_transfer(pairs, read):
    fixture, after = (
        _validate_read_pair(pair, CROSS_LISTING_TRANSFER, 'test_cross_listing_transfer_id', index, read)
        for index, pair in enumerate(pairs)
    )
    _check(_same(fixture, after), 'cross-listing checkpoint fixture association')
    sources = fixture['sources']
    _check(set(sources) == {'setup', 'journey', 'binding_index'} and
           all(_same(sources['binding_index'], pair['binding_index']) for pair in pairs),
           'cross-listing source pins')
    setup = _pin_check(sources['setup'], CROSS_TICKET_ADMISSION, read, 'cross-listing issued setup')
    _pin_check(sources['journey'], commerce.INPUTS, read, 'cross-listing journey')
    _check(fixture['setup_refs'] == [f'{CROSS_TICKET_ADMISSION}#/steps/{i}' for i in range(10)],
           'cross-listing setup references')
    steps = fixture['steps']
    _check(len(steps) == 9 and tuple(step['id'] for step in steps[-2:]) == CROSS_LISTING_CHECKPOINTS,
           'cross-listing transfer step order')
    documents = {CROSS_LISTING_TRANSFER: fixture, CROSS_TICKET_ADMISSION: setup}
    receipt_sources = {
        'payment-A': (CROSS_TICKET_ADMISSION, 6), 'payment-B': (CROSS_TICKET_ADMISSION, 7),
        'issue-A': (CROSS_TICKET_ADMISSION, 8), 'issue-B': (CROSS_TICKET_ADMISSION, 9),
        'resale-payment-A': (CROSS_LISTING_TRANSFER, 3), 'resale-payment-B': (CROSS_LISTING_TRANSFER, 6),
        'accept-A': (CROSS_LISTING_TRANSFER, 7),
    }
    refs = {}
    for name, (path, position) in receipt_sources.items():
        ref = f'{path}#/steps/{position}'
        step = _resolve(documents, ref)
        _check(step['id'] == name and _same(step['http_status'], 200), 'cross-listing receipt step association')
        refs[name] = ref + '/receipt'

    before, after = fixture['checkpoints']
    for index, (pair, checkpoint) in enumerate(zip(pairs, (before, after), strict=True)):
        _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
               'cross-listing checkpoint fields')
        step_ref = f'{CROSS_LISTING_TRANSFER}#/steps/{7 + index}'
        step = steps[7 + index]
        _check(checkpoint['input_ref'] == pair['input_ref'] == step_ref + '/envelope',
               'cross-listing input reference')
        transfer = step['envelope']
        _check(transfer['action'] == 'resale_accept_resale' and
               (transfer['body']['transfer_id'], transfer['body']['listing_id']) ==
               ('transfer-A', 'listing-B' if index else 'listing-A'), 'cross-listing transfer input')
        write_refs = pair['write_outcome_refs']
        _check(_same(write_refs, checkpoint['write_outcome_refs']) and
               write_refs.keys() == (refs.keys() | {'accept-B-conflict'} if index else refs.keys()),
               'cross-listing outcome coverage')
        outcomes = {name: _resolve(documents, ref) for name, ref in write_refs.items()}
        for ticket, slot in (('A', 0), ('B', 1)):
            paid = outcomes[f'payment-{ticket}']['reservation']
            issue = outcomes[f'issue-{ticket}']
            issued = issue['reservation']
            resale = outcomes[f'resale-payment-{ticket}']
            listing, right = resale['listing'], resale['right']
            listing_id, right_id = f'listing-{ticket}', f'issue-{ticket}'
            _check((issued['reservation_id'], issued['slot'], issued['right']['right_id'], issued['phase']) ==
                   (f'reserve-{ticket}', slot, right_id, 'ISSUED') and paid['phase'] == 'PAYMENT_NOTED' and
                   all(paid[key] == issued[key] for key in ('reservation_id', 'order_id', 'slot', 'payment_ref')) and
                   paid['payment_ref'] == issue['evidence']['payment_ref'] == right['last_payment'],
                   f'cross-listing payment and issuance association for listing {ticket}')
            _check((listing['listing_id'], listing['right_id'], listing['phase']) ==
                   (listing_id, right_id, 'PAYMENT_NOTED') and
                   (right['right_id'], right['holder_role'], right['version'], right['slot']) ==
                   (right_id, issued['buyer_role'], 1, slot),
                   f'cross-listing resale payment association for listing {ticket}')
            transfer_outcome = outcomes['accept-A'] if ticket == 'A' else outcomes.get('accept-B-conflict', {})
            if 'listing' in transfer_outcome:
                _check((transfer_outcome['listing']['listing_id'], transfer_outcome['right']['right_id'],
                        transfer_outcome['evidence']['payment_ref']) == (listing_id, right_id, listing['payment_ref']),
                       f'transfer receipt listing/right identity mismatch for listing {ticket} against payment and issuance')
            if ticket == 'A':
                listing, right = transfer_outcome['listing'], transfer_outcome['right']
                _check(transfer_outcome['duplicate'] is False and
                       (listing['phase'], listing['transfer_id'], listing['version_after'],
                        right['holder_role'], right['version']) == ('TRANSFERRED', 'transfer-A', 2, 'recipient-A', 2),
                       'cross-listing accepted transfer association')
            else:
                _check(listing['transfer_id'] is None and listing['version_after'] is None and
                       right['holder_role'] == 'buyer-B', 'cross-listing refused holder association')
                if index:
                    _check(_same((step['http_status'], transfer_outcome),
                                 (422, {'error': 'TRANSFER_BINDING_CONFLICT', 'rejected': True})),
                           'cross-listing refusal outcome')
            for label, subject_id, expected in (('listing', listing_id, listing), ('right', right_id, right)):
                observation = checkpoint['observations'][f'{label}-{ticket}']
                request = observation['request']
                query = f'get_{label}'
                _check(_same(request, {'actor': right['holder_role'], f'{label}_id': subject_id}),
                       'cross-listing read request association')
                response = observation['response']
                body = response['body'] if label == 'listing' else response['body']['right']
                _check(_same(body, expected), 'cross-listing read response association')
                digest_input = {'query': query, 'input': request}
                _check(response['query_digest'] == hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
                       'cross-listing read query digest')
        expected_refs = {**refs, 'accept-B-conflict': step_ref + '/rejection'} if index else refs
        _check(_same(write_refs, expected_refs), 'cross-listing outcome references')
    _check(_same(before['observations'], after['observations']), 'cross-listing checkpoint reads changed')


def _validate_buyer_relist_after_close(pairs, closed_pair, pack, documents, read):
    first, second = (_validate_read_pair(pair, BUYER_RELIST_AFTER_CLOSE, 'test_buyer_relist_after_close', i, read)
                     for i, pair in enumerate(pairs))
    _check(_same(first, second), 'buyer relist checkpoint fixture association')
    _check(set(first) == {
        'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'source_prefix',
        'relist_write', 'checkpoints',
    }, 'buyer relist fixture fields')
    relist = first['relist_write']
    _check(_same([relist.get('http_status'), relist.get('rejection')],
                 [422, {'error': 'NOT_HOLDER', 'rejected': True}]), 'buyer relist refusal outcome')
    _check(set(relist) == {
        'method', 'path', 'envelope', 'http_status', 'rejection', 'journal_entries_appended', 'journal_sha256',
    }, 'buyer relist write evidence fields')

    sources = first['sources']
    _check(set(sources) == {'input', 'outcome', 'binding_index', 'closed_resale', 'command_contract'} and
           _same(sources['input'], pack['input']) and _same(sources['outcome'], pack['output']) and
           all(_same(sources['binding_index'], pair['binding_index']) for pair in pairs) and
           _same(sources['closed_resale'], closed_pair['fixture']), 'buyer relist source pins')
    closed = _pin_check(sources['closed_resale'], CLOSED_RESALE_TICKET, read, 'buyer relist closed resale fixture')
    # Historical receipt controls can supply the archived bootstrap-2 contract through read.
    _pin_check(sources['command_contract'], 'docs/contracts/openapi/fsm-command-contract.json', _read,
               'buyer relist command contract')
    _check(first['case_id'] == closed['case_id'] and _same(first['source_prefix'], closed['source_prefix']),
           'buyer relist source history')

    input_steps = first['source_prefix']['input_steps_ref']
    outcome_steps = first['source_prefix']['outcome_steps_ref']
    refs = {name: f'{outcome_steps}/{number}/receipt'
            for name, number in (('payment', 4), ('issue', 5), ('resale-payment', 9), ('transfer', 10))}
    payment, issuance, resale_payment, transfer = (_resolve(documents, ref) for ref in refs.values())
    booking = issuance['reservation']
    _check(_same([booking['reservation_id'], booking['buyer_role'], booking['issuance_id'],
                  booking['right']['holder_role'], booking['right']['version']],
                 ['reserve-1', 'buyer-1', 'issue-1', 'buyer-1', 1]) and
           payment['reservation']['payment_ref'] == booking['payment_ref'] == issuance['evidence']['payment_ref'],
           'buyer relist original payment and issuance association')
    right = transfer['right']
    _check(_same([right['right_id'], right['holder_role'], right['version']], ['issue-1', 'buyer-2', 2]) and
           resale_payment['listing']['payment_ref'] == transfer['evidence']['payment_ref'] == right['last_payment'],
           'buyer relist transfer and resale payment association')

    close_ref = CLOSED_RESALE_TICKET + '#/close_write'
    relist_ref = BUYER_RELIST_AFTER_CLOSE + '#/relist_write'
    evidence = {**documents, CLOSED_RESALE_TICKET: closed, BUYER_RELIST_AFTER_CLOSE: first}
    refs['close'] = f'{close_ref}/receipt'
    listing = _resolve(evidence, refs['close'])['listing']
    _check(_same([listing['listing_id'], listing['phase'], listing['terminal'], listing['transfer_id']],
                 ['list-1', 'CLOSED', True, 'transfer-1']), 'buyer relist closed listing association')
    relist_body = {
        **_resolve(documents, f'{input_steps}/8/body'), 'listing_id': 'list-2', 'version': 2,
        'seller_role': 'buyer-2', 'recipient_role': 'buyer-3', 'idempotency_key': 'relist-list-2',
    }
    path = '/x-kix-contract-only/local-call'
    _check((relist['method'], relist['path']) == ('POST', path) and _same(relist['envelope'], {
        'operationId': 'op-buyer-relist-after-close', 'actor': 'buyer-2',
        'action': 'resale_list_resale', 'body': relist_body,
    }), 'buyer relist request association')

    closed_right = closed['checkpoints'][1]['observations']['get_right']
    journals = closed_right['journal_sha256']
    _check(_same(relist['journal_entries_appended'], 0) and _same(relist['journal_sha256'], journals),
           'buyer relist unchanged business journals')
    for i, (pair, checkpoint) in enumerate(zip(pairs, first['checkpoints'], strict=True)):
        _check(set(checkpoint) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'},
               'buyer relist checkpoint fields')
        target = relist_ref if i else close_ref
        _check(pair['input_ref'] == checkpoint['input_ref'] == f'{target}/envelope',
               'buyer relist checkpoint request association')
        _resolve(evidence, pair['input_ref'])
        write_refs = {**refs, 'relist': f'{target}/rejection'} if i else refs
        _check(_same(pair['write_outcome_refs'], write_refs) and _same(checkpoint['write_outcome_refs'], write_refs),
               'buyer relist separate write outcome references')
        for ref in write_refs.values():
            _resolve(evidence, ref)

        observed = checkpoint['observations']
        expected_reads = {
            'get_right': ({'actor': 'buyer-2', 'right_id': 'issue-1'}, closed_right['response']['body']),
            'get_booking': ({
                'operationId': 'op-buyer-relist-booking-' + checkpoint['step_id'],
                'actor': 'buyer-1', 'action': 'get_booking', 'body': {'reservation_id': 'reserve-1'},
            }, booking),
        }
        if i:
            expected_reads.update({
                'get_listing': ({'actor': 'buyer-2', 'listing_id': 'list-1'}, listing),
                'list_open_listings': ({'actor': 'viewer'},
                                       {'entries': [], 'next_cursor': None, 'truncated': False}),
            })
        for query, (request, result) in expected_reads.items():
            observation = observed[query]
            _check(set(observation) == {
                'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256',
            }, 'buyer relist observation fields')
            _check(_same(observation['request'], request), 'buyer relist read request association')
            _check(_same(observation['journal_sha256'], journals), 'buyer relist read journal association')
            cut = {'journal_entries': 6, 'logical_time_ms': issuance['logical_time_ms']}
            if query == 'get_booking':
                cut['journal_entries'] = 7
                digest_input = {'action': query, 'body': request['body']}
                payload = {'query': query, 'result': result}
            else:
                digest_input = {'query': query, 'input': request}
                cut.update(source='resale', generation='<process-local>', token='<process-local>')
                payload = {'body': result}
            _check(_same(observation['response'], {
                'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY',
                'query_digest': hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
                'accepted_through': cut, **payload,
            }), f'buyer relist {query} response association')
        view = observed['get_right']['response']['body']
        ticket = view['ticket']
        _check(_same(view['right'], right) and
               _same([ticket['right_id'], ticket['holder_role'], ticket['version'], ticket['reservation_id'],
                      ticket['active_listing_id'], ticket['eligible']], ['issue-1', 'buyer-2', 2, 'reserve-1', None, True]),
               'buyer relist eligibility and holder association')


def _validate_payment_to_entry_pairs(pairs, read):
    fixtures = [_validate_read_pair(pair, PAYMENT_TO_ENTRY_READS, 'test_payment_to_entry_reads', i, read)
                for i, pair in enumerate(pairs)]
    fixture = fixtures[0]
    _check(all(_same(fixture, other) for other in fixtures[1:]), 'payment-to-entry fixture association')
    source_paths = {
        'vectors': commerce.VECTORS, 'booking_receipts': commerce.BOOKING_BRANCH_RECEIPTS,
        'journey_receipts': commerce.RECEIPTS, 'binding_index': READ_TRANSPORT,
    }
    _check(set(fixture) == {'record_schema_version', 'normative', 'consumer', 'case_id', 'sources',
                           'steps', 'checkpoints'} and fixture['sources'].keys() == source_paths.keys(),
           'payment-to-entry fixture fields')
    documents = {path: _pin_check(fixture['sources'][name], path, read, 'payment-to-entry ' + name)
                 for name, path in source_paths.items()}
    _check(all(_same(pair['binding_index'], fixture['sources']['binding_index']) for pair in pairs),
           'payment-to-entry binding index pin')

    writes = (
        (22, 'reservation-clock', 0), (23, 'register-show', 1), (24, 'reserve-B', None),
        (25, 'order-B', None), (84, 'wrong-primary-amount', 'PAYMENT_AMOUNT_MISMATCH'),
        (26, 'payment-B', None), (28, 'issue-B', None), (29, 'admission-clock', 26),
        (87, 'wrong-adoption-payment', 'PAYMENT_BINDING_CONFLICT'), (30, 'adopt-B', 27),
        (31, 'authorize-B', 28), (32, 'consume-B', 29),
    )
    _check(len(fixture['steps']) == len(writes), 'payment-to-entry write count')
    outcomes, write_refs = {}, {}
    checkpoints = {point['step_id']: (pair, point, reservation, admission)
                   for pair, point, (_, reservation, admission) in
                   zip(pairs, fixture['checkpoints'], PAYMENT_TO_ENTRY_CUTS, strict=True)}
    for step, (position, name, outcome) in zip(fixture['steps'], writes, strict=True):
        vid = f'booking-admission/{name}'
        vector_ref = f'{commerce.VECTORS}#/vectors/{position}'
        vector = _resolve(documents, vector_ref)
        refusal = type(outcome) is str
        _check((step['vector_id'], vector['id'], step['input_ref']) == (vid, vid, vector_ref + '/envelope'),
               'payment-to-entry write vector association')
        fields = {'vector_id', 'input_ref', 'http_status', 'outcome_ref'}
        if refusal:
            outcome_ref = vector_ref + '/expected'
            fields.update({'response', 'journal_entries_appended', 'journal_sha256'})
            _check(_same(vector['expected'], {'kind': 'business-reject', 'code': outcome}) and
                   _same(step['response'], {'error': outcome, 'rejected': True}) and
                   _same(step['journal_entries_appended'], 0), 'payment-to-entry refusal evidence')
        elif outcome is None:
            outcome_ref = f'{commerce.BOOKING_BRANCH_RECEIPTS}#/receipts/booking-admission~1{name}'
        else:
            outcome_ref = f'{commerce.RECEIPTS}#/steps/{outcome}/receipt'
            _check(vector['expected']['receipt_ref'] == outcome_ref, 'payment-to-entry vector receipt')
        _check(set(step) == fields and step['outcome_ref'] == outcome_ref and
               _same(step['http_status'], 422 if refusal else 200), 'payment-to-entry write outcome association')
        outcomes[name] = _resolve(documents, outcome_ref)
        if name not in ('reservation-clock', 'register-show', 'reserve-B', 'admission-clock'):
            write_refs[name] = outcome_ref
        if name in checkpoints:
            pair, point, reservation, admission = checkpoints[name]
            _check(set(point) == {'step_id', 'input_ref', 'write_outcome_refs', 'observations'} and
                   pair['input_ref'] == point['input_ref'] == step['input_ref'] and
                   pair['write_outcome_refs'] == point['write_outcome_refs'] == write_refs,
                   'payment-to-entry checkpoint write association')
            _validate_payment_to_entry_observations(point, outcomes, step, reservation, admission)


def _validate_payment_to_entry_observations(point, outcomes, step, reservation, admission):
    name = point['step_id']
    observations = point['observations']
    journals = next(iter(observations.values()))['journal_sha256']
    _check(set(journals) == {'before', 'after'} and journals['before'] == journals['after'] and
           set(journals['before']) == {'reservation', 'admission', 'resale', 'settlement', 'credit'} and
           all(type(digest) is str and re.fullmatch(r'[0-9a-f]{64}', digest)
               for digest in journals['before'].values()), 'payment-to-entry unchanged journal evidence')
    if name.startswith('wrong-'):
        _check(_same(step['journal_sha256'], journals), 'payment-to-entry refusal journal association')

    for query, observation in observations.items():
        booking = query == 'get_booking'
        body = {'reservation_id': 'reserve-B'} if booking else {'right_id': 'issue-B'}
        if query == 'get_credential':
            body.update(version=1, holder_role='buyer-B')
        digest_input = {'action': query, 'body': body}
        request = {'operationId': f'op-payment-to-entry-{name}-{query.replace("_", "-")}',
                   'actor': 'buyer-B' if booking else 'gate-1', **digest_input}
        _check(set(observation) == {'request', 'binding_key', 'binding_ref', 'http_status', 'response',
                                    'journal_sha256'} and _same(observation['request'], request) and
               _same(observation['journal_sha256'], journals), 'payment-to-entry read request/journal association')
        if query == 'get_credential' and name != 'adopt-B':
            # The binding check already compared the complete UNKNOWN_RIGHT response.
            continue
        if booking:
            source = {'wrong-primary-amount': 'order-B', 'payment-B': 'payment-B'}.get(name, 'issue-B')
            receipt = outcomes[source]
            result = dict(receipt['reservation'])
            if name in ('authorize-B', 'consume-B'):
                credential = outcomes[name]['credential']
                consumed = name == 'consume-B'
                result.update(phase='CONSUMED' if consumed else 'ADMISSION_AUTHORIZED',
                              terminal=consumed, admission_id=credential['admission_id'],
                              consume_id=credential['consume_id'], right=outcomes[name]['right'],
                              accepted_entries=result['accepted_entries'] + (2 if consumed else 1))
        else:
            receipt = outcomes[name]
            result = receipt['credential']
            if query == 'get_credential':
                result = {field: value for field, value in receipt.items() if field != 'right'}
                result.update(applied='view_credential', presentation={
                    **body, 'fresh': True, 'decision': None, 'offline_admission': False,
                    'venue_credential_reissued': False, 'admission_routing_production': False,
                    'external_admission': 'UNSUPPORTED',
                })
        _check(_same(observation['response'], {
            'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY', 'query': query,
            'query_digest': hashlib.sha256(_canonical(digest_input).encode()).hexdigest(),
            'accepted_through': {'journal_entries': reservation if booking else admission,
                                 'logical_time_ms': receipt['logical_time_ms']},
            'result': result,
        }), f'payment-to-entry {name} {query} response association')


def _validate_refund_after_resale_transfer_reads(pair, checkpoint_index, pack, documents, read):
    fixture = _validate_read_pair(pair, REFUND_AFTER_RESALE_READS, 'test_refund_after_resale_transfer_reads',
                                  checkpoint_index, read)
    _check(set(fixture) == {
        'record_schema_version', 'record_kind', 'normative', 'consumer', 'case_id', 'qualifications',
        'sources', 'checkpoints',
    }, 'refund-after-resale fixture fields')
    _check(_same(fixture['qualifications'], {
        'product_policy': 'UNDETERMINED',
        'provider_facts': 'UNDETERMINED',
        'legal_and_accounting_effects': 'UNDETERMINED',
        'economic_finality': 'UNDETERMINED',
        'external_commerce_acceptance': 'UNVERIFIED',
        'admission_during_refund': (
            'NOT_ASSERTED_CONTRACT_UNDEFINED_SECTION_8B_OWNED_BY_PLAN_COMMERCE_ADMISSION_DURING_REFUND'
        ),
        'refund_returns_ownership': (
            'NOT_ASSERTED_CONTRACT_UNDEFINED_SECTION_8B_OWNERSHIP_STAYS_WITH_BUYER_2_IN_MOCK'
        ),
        'post_resale_refund_eligibility': 'OBSERVED_MOCK_CHARACTERIZATION_ONLY_SECTION_8B',
    }), 'refund-after-resale qualifications')
    sources = fixture['sources']
    _check(set(sources) == {'input', 'outcome', 'binding_index', 'command_contract'},
           'refund-after-resale source keys')
    _check(_same({k: sources[k] for k in ('input', 'outcome', 'binding_index')}, {
        'input': pack['input'], 'outcome': pack['output'], 'binding_index': pair['binding_index'],
    }), 'refund-after-resale source pins')
    # Historical receipt controls can supply the archived bootstrap-2 contract through read.
    _pin_check(sources['command_contract'], 'docs/contracts/openapi/fsm-command-contract.json', _read,
               'refund-after-resale command contract')

    checkpoint = fixture['checkpoints'][checkpoint_index]
    _check(set(checkpoint) == {'step_id', 'action', 'input_ref', 'write_outcome_refs', 'observations'},
           'refund-after-resale checkpoint fields')
    input_path, outcome_path = pack['input']['path'], pack['output']['path']
    number, step_id, action = REFUND_AFTER_RESALE_CHECKPOINTS[checkpoint_index]
    input_steps = f'{input_path}#/cases/0/steps'
    outcome_steps = f'{outcome_path}#/cases/0/steps'
    outcomes = _resolve(documents, outcome_steps)
    outcome = outcomes[number]
    input_ref = f'{input_steps}/{number}/body'
    _check((outcome['id'], outcome['action'], outcome['input_ref']) == (step_id, action, input_ref) and
           pair['input_ref'] == checkpoint['input_ref'] == input_ref,
           'refund-after-resale checkpoint input association')

    refs = {
        'payment': f'{outcome_steps}/4/receipt',
        'settlement-commit': f'{outcome_steps}/9/receipt',
        'issue': f'{outcome_steps}/10/receipt',
        'resale-payment': f'{outcome_steps}/16/receipt',
        'transfer': f'{outcome_steps}/17/receipt',
        'bind-refund': f'{outcome_steps}/18/receipt',
    }
    if checkpoint_index == 1:
        refs['observe-mock-acceptance'] = f'{outcome_steps}/19/receipt'
    _check(_same(pair['write_outcome_refs'], refs) and _same(checkpoint['write_outcome_refs'], refs),
           'refund-after-resale write outcome association')

    snapshot = outcome['diagnostic_snapshot']
    machines = snapshot['machines']
    views = snapshot['views']
    for machine in ('admission', 'reservation'):
        ops = [entry.get('op') for entry in machines[machine]['journal']]
        _check('authorize_admission' not in ops and 'consume' not in ops,
               'refund-after-resale unexpected admission op')

    journals = {name: hashlib.sha256(_canonical(machine['journal']).encode()).hexdigest()
                for name, machine in machines.items()}
    expected_journals = {'before': journals, 'after': journals}
    issued = outcomes[10]['receipt']['reservation']
    transferred = outcomes[17]['receipt']['right']
    settlement_view = views['settlement']
    holder_presentation = views['holder_presentation']

    observations = checkpoint['observations']
    expected_requests = {
        'get_booking': {
            'operationId': 'op-rart-read-booking-' + step_id,
            'actor': 'buyer-1', 'action': 'get_booking', 'body': {'reservation_id': 'reserve-1'},
        },
        'get_settlement': {
            'operationId': 'op-rart-read-settlement-' + step_id,
            'actor': 'fixture-merchant', 'action': 'get_settlement', 'body': {'settlement_id': 'claim-1'},
        },
        'get_right': {'actor': 'buyer-2', 'right_id': 'issue-1'},
        'get_credential': {
            'operationId': 'op-rart-read-credential-' + step_id,
            'actor': 'gate-a', 'action': 'get_credential',
            'body': {'right_id': 'issue-1', 'version': 2, 'holder_role': 'buyer-2'},
        },
        'list_open_listings': {'actor': 'viewer'},
    }
    resale_cut = {
        'source': 'resale', 'generation': '<process-local>', 'journal_entries': len(machines['resale']['journal']),
        'logical_time_ms': 1000000, 'token': '<process-local>',
    }
    for query, request in expected_requests.items():
        obs = observations[query]
        _check(set(obs) == {'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256'} and
               _same(obs['request'], request) and _same(obs['journal_sha256'], expected_journals),
               f'refund-after-resale {query} request/journal association')
        response = obs['response']
        if query in ('get_booking', 'get_settlement', 'get_credential'):
            digest_input = {'action': query, 'body': request['body']}
            expected_digest = hashlib.sha256(_canonical(digest_input).encode()).hexdigest()
            machine = {'get_booking': 'reservation', 'get_settlement': 'settlement',
                       'get_credential': 'admission'}[query]
            cut = {'journal_entries': len(machines[machine]['journal'])}
            if machine != 'settlement':
                cut['logical_time_ms'] = 1000000
            expected_result = {
                'get_booking': issued, 'get_settlement': settlement_view, 'get_credential': holder_presentation,
            }[query]
            _check(_same(response, {
                'read_schema_version': '0.1', 'query': query, 'query_digest': expected_digest,
                'fixture_mode': 'REFERENCE_IN_MEMORY', 'accepted_through': cut, 'result': expected_result,
            }), f'refund-after-resale {query} response association')
        else:
            digest_input = {'query': query, 'input': request}
            expected_digest = hashlib.sha256(_canonical(digest_input).encode()).hexdigest()
            _check(response['query_digest'] == expected_digest and
                   _same(response['accepted_through'], resale_cut),
                   f'refund-after-resale {query} digest/cut association')
            if query == 'get_right':
                right = response['body']['right']
                _check(_same(right, transferred) and
                       (right['holder_role'], right['version'], right['state']) == ('buyer-2', 2, 'ACTIVE'),
                       'refund-after-resale ownership preservation')
            else:
                _check(_same(response['body'], {'entries': [], 'next_cursor': None, 'truncated': False}),
                       'refund-after-resale open listings association')

    claim = observations['get_settlement']['response']['result']['claim']
    accepted_amount = 0 if checkpoint_index == 0 else 1500
    _check((claim['confirmed_cash'], claim['refund_face'], claim['refund_accepted'],
            claim['refund_outstanding'], claim['pg_adjustment_outstanding'], claim['refund_beneficiary']) ==
           (10001, 4000, accepted_amount, 4000 - accepted_amount, accepted_amount, 'buyer-1') and
           observations['get_settlement']['response']['result']['right_cancelled'] is False and
           observations['get_settlement']['response']['result']['external_return_closed'] is False,
           'refund-after-resale settlement balance association')


def _validate_read_pairs(read_pairs, packs, documents, read):
    _check(type(read_pairs) is list and len(read_pairs) == 95,
           'read pair coverage')
    _validate_read_pair(read_pairs[0], RESALE_ENTRY, 'test_resale_entry_evidence', None, read)
    for case_index, pair in enumerate(read_pairs[1:3]):
        _validate_read_pair(pair, ADMISSION_READ_AFTER_LOSS, 'test_admission_read_after_loss', case_index, read)
    for case_index, pair in enumerate(read_pairs[3:5]):
        _validate_read_pair(pair, REFUND_RECEIPT_RECOVERY, 'test_refund_receipt_recovery', case_index, read)
    for case_index, pair in enumerate(read_pairs[5:7]):
        _validate_read_pair(pair, ISSUANCE_READ_AFTER_LOSS, 'test_issuance_read_after_loss', case_index, read)
    for checkpoint_index, pair in enumerate(read_pairs[7:10]):
        _validate_reused_slot_read_pair(pair, checkpoint_index, packs['late_payment_after_cancel'], documents, read)
    for case_index, pair in enumerate(read_pairs[10:12]):
        _validate_read_pair(pair, TRANSFER_RECOVERY_AND_HOLDER,
                            'test_transfer_recovery_and_holder', case_index, read)
    for case_index, pair in enumerate(read_pairs[12:14]):
        _validate_read_pair(pair, PAYMENT_LOSS_BOOKING_READS,
                            'test_payment_loss_booking_reads', case_index, read)
    for case_index, pair in enumerate(read_pairs[14:16]):
        _validate_read_pair(pair, CANCEL_LOSS_READS, 'test_cancel_loss_reads', case_index, read)
    for case_index, pair in enumerate(read_pairs[16:18]):
        _validate_refused_transfer_read_pair(pair, case_index, packs['journey'], documents, read)
    for checkpoint_index, pair in enumerate(read_pairs[18:23]):
        _validate_release_replay_market_read_pair(pair, checkpoint_index, packs['resale_buyer_release'], documents, read)
    expiry_pairs = iter(read_pairs[23:30])
    for case_index, (_, checkpoints) in enumerate(EXPIRED_LISTING_CHECKPOINTS):
        for checkpoint_index in range(len(checkpoints)):
            _validate_expired_listing_read_pair(next(expiry_pairs), case_index, checkpoint_index,
                                                packs['resale_expiry'], documents, read)
    for checkpoint_index, pair in enumerate(read_pairs[30:34]):
        _validate_paid_expiry_read_pair(pair, checkpoint_index, packs['temporal'], documents, read)
    for case_index, pair in enumerate(read_pairs[34:36]):
        _validate_issuance_collision_read_pair(pair, case_index, packs['cross_order_issuance'], documents, read)
    for checkpoint_index, pair in enumerate(read_pairs[36:39]):
        _validate_original_booking_read_pair(pair, checkpoint_index, packs['journey'], documents, read)
    for checkpoint_index, pair in enumerate(read_pairs[39:44]):
        _validate_replacement_admission_read_pair(pair, checkpoint_index, packs['replaced_admission_binding'],
                                                  documents, read)
    _validate_presentation_after_consume(read_pairs[44], packs['entry_resale_order'], documents, read)
    delisting_checkpoints = [
        _validate_entry_after_delisting(pair, checkpoint_index, packs['entry_resale_order'], documents, read)
        for checkpoint_index, pair in enumerate(read_pairs[45:48])
    ]
    for checkpoint_index, pair in enumerate(read_pairs[48:50]):
        _validate_relisted_ticket_reads(pair, checkpoint_index, packs['entry_resale_order'], documents, read)
    for checkpoint_index, pair in enumerate(read_pairs[50:53]):
        _validate_cross_ticket_admission(pair, checkpoint_index, read)
    _validate_cross_ticket_consume(read_pairs[53:57], read)
    _validate_cross_show_payment_reads(read_pairs[57], packs['payment_ref_scope'], documents, read)
    _validate_closed_resale_ticket(read_pairs[58:60], packs['temporal'], documents, read)
    _validate_cross_listing_transfer(read_pairs[60:62], read)
    _validate_buyer_relist_after_close(read_pairs[62:64], read_pairs[59], packs['temporal'], documents, read)
    _validate_payment_to_entry_pairs(read_pairs[64:70], read)
    for checkpoint_index, pair in enumerate(read_pairs[70:73]):
        _validate_resale_payment_checkpoint(pair, checkpoint_index, packs['payment_ref_scope'], documents, read)
    _validate_admission_expiry_cutoff(read_pairs[73:77], packs['temporal'], documents, read)
    for case_index, pair in enumerate(read_pairs[77:79]):
        _validate_read_pair(pair, INITIAL_HOLD_LOSS, 'test_initial_hold_loss', case_index, read)
    _validate_competing_resale_buyer(read_pairs[79:85], packs['resale_buyer_release'], documents, read)
    for case_index, pair in enumerate(read_pairs[85:87]):
        _validate_resale_payment_recovery(pair, case_index, packs['payment_ref_scope'], documents, read)
    for case_index, pair in enumerate(read_pairs[87:89]):
        _validate_lost_delisting_receipt(pair, case_index, delisting_checkpoints[case_index],
                                        packs['entry_resale_order'], documents, read)
    for checkpoint_index, pair in enumerate(read_pairs[89:91]):
        _validate_refund_after_resale_transfer_reads(pair, checkpoint_index, packs['refund_after_resale_transfer'],
                                                     documents, read)

    for index, pair in enumerate(read_pairs[91:93]):
        _validate_buyer_hold_recovery(pair, index, read)
    for index, pair in enumerate(read_pairs[93:95]):
        _validate_listing_loss(pair, index, packs['entry_resale_order'], documents, read)


def validate_index(document, read=_read):
    """Reject drift without writes; injected reads are for detached controls only."""
    _check(type(document) is dict and set(document) == {
        'record_schema_version', 'record_kind', 'normative', 'consumer',
        'binding_index', 'producer_tuple', 'qualification', 'nonClaims', 'packs', 'read_pairs',
    }, 'record fields')
    _check(document['record_schema_version'] == 'kix-commerce-companion-evidence-index/1', 'record version')
    _check(document['record_kind'] == 'NON_NORMATIVE_COMPANION_EVIDENCE_INDEX', 'record kind')
    _check(document['normative'] is False, 'normative claim')
    _check(document['consumer'] == 'kix-commerce-apps', 'consumer identity')
    _check(_same(document['qualification'], QUALIFICATION), 'qualification claim/type')
    _check(_same(document['nonClaims'], NON_CLAIMS), 'nonClaims omitted/changed/extra')
    binding = _pin_check(document['binding_index'], BINDING, read, 'binding index')
    producer = _pin_check(document['producer_tuple'], PRODUCER, read, 'producer tuple')
    _check(binding['normative'] is False and producer['normative'] is False, 'source normative claim')
    _check(binding['profile']['semanticConsumerStatus'] == 'HOLD_SEMANTIC' and
           binding['profile']['bootstrapIsConsumerAcceptance'] is False, 'source semantic claim')
    _check(_same({k: binding['sd1'][k] for k in QUALIFICATION['sd1']}, QUALIFICATION['sd1']),
           'source SD1 claim')
    _check(binding['externalConsumerExpectations']['consumer'] == document['consumer'] and
           binding['externalConsumerExpectations']['status'] == 'UNVERIFIED', 'source consumer claim')
    reads = binding['readQueries']
    _check(type(reads['count']) is int and reads['count'] == len(reads['items']) == 13 and
           [r['name'] for r in reads['items']] == sorted(journey.journey.READ_MODEL_QUERY_NAMES) and
           all(r['status'] == 'NOT_BOUND' for r in reads['items']), 'source read claim')
    catalogue = load_catalogue(ROOT)
    write_names = set(catalogue.core_names + catalogue.fsm_names)
    _check(not set(journey.journey.READ_MODEL_QUERY_NAMES) & write_names, 'write catalogue read claim')
    commands = binding['commands']['items']
    actions = [item['action'] for item in commands]
    _check(len(actions) == len(set(actions)) and set(actions) == write_names, 'binding action coverage')
    packs = document['packs']
    _check(type(packs) is list and [p.get('id') for p in packs] == [s[0] for s in PACKS],
           'pack coverage/order')
    documents = {BINDING: binding}
    total = 0
    for pack, (family, module, class_name, method, count) in zip(packs, PACKS):
        _check(set(pack) == {'id', 'input', 'output', 'replay_test', 'limitations', 'entries'}, 'pack fields')
        input_path = module.FIXTURE
        output_path = module.GOLDEN.relative_to(ROOT).as_posix()
        source = _pin_check(pack['input'], input_path, read, family + ' input')
        outcome = _pin_check(pack['output'], output_path, read, family + ' output')
        _check(_same(outcome['fixture'], pack['input']), 'output fixture association')
        documents.update({input_path: source, output_path: outcome})
        replay_path = 'reference/booking_resale_admission/' + module.__name__ + '.py'
        _check_replay_location(pack['replay_test'], replay_path, class_name, method, read)
        _check(_same(pack['limitations'], LIMITATIONS[family]), 'pack limitation claim')
        source_cases = source.get('cases', [source])
        outcome_cases = outcome.get('cases', [outcome])
        case_ids = [case.get('id') for case in source_cases]
        _check(len(case_ids) == len(set(case_ids)), 'duplicate source case')
        _check([case.get('id') for case in outcome_cases] == case_ids, 'outcome case association')
        expected = []
        for i, (case, result_case) in enumerate(zip(source_cases, outcome_cases)):
            steps, results = case['steps'], result_case['steps']
            ids = [step['id'] for step in steps]
            _check(len(ids) == len(set(ids)), 'duplicate source step')
            _check([step['id'] for step in results] == ids, 'outcome step association')
            for j, (step, result) in enumerate(zip(steps, results)):
                pointer = '/steps/%d' % j if family == 'journey' else '/cases/%d/steps/%d' % (i, j)
                input_ref = input_path + '#' + pointer + '/body'
                output_ref = output_path + '#' + pointer
                _check(result['action'] == step['action'], 'outcome action association')
                _check(result['input_ref'] == input_ref, 'outcome input association')
                kind = 'rejection_code' if 'expect_error' in step else 'receipt'
                _check(({ 'receipt', 'rejection_code'} & set(result)) == {kind}, 'outcome kind association')
                action = step['action']
                _check(action in catalogue.fsm_names, 'unpublished action')
                k = actions.index(action)
                command = commands[k]
                _check(command['name'] == action and command['source'] == 'fsm', 'binding action association')
                expected.append(dict(
                    case_id=case.get('id'), step_id=step['id'], action=action,
                    input_ref=input_ref, outcome_ref=output_ref, outcome_kind=kind,
                    binding_ref=BINDING + '#/commands/items/%d' % k,
                    binding_status=command['status']))
        entries = pack['entries']
        _check(type(entries) is list and len(entries) == len(expected) == count, 'entry coverage/count')
        _check(all(type(e) is dict and set(e) == ENTRY_KEYS for e in entries), 'entry fields')
        identities = [(entry['case_id'], entry['step_id']) for entry in entries]
        _check(len(set(identities)) == len(identities), 'duplicate entry identity')
        _check(identities == [(e['case_id'], e['step_id']) for e in expected], 'entry case/step association/order')
        for entry, wanted in zip(entries, expected):
            for field in ('action', 'input_ref', 'outcome_ref', 'outcome_kind', 'binding_ref', 'binding_status'):
                _check(_same(entry[field], wanted[field]), field + ' association')
            body = _resolve(documents, entry['input_ref'])
            result = _resolve(documents, entry['outcome_ref'])
            command = _resolve(documents, entry['binding_ref'])
            _check(result['id'] == entry['step_id'] and result['action'] == entry['action'] and
                   result['input_ref'] == entry['input_ref'], 'resolved outcome association')
            _check(_same(body, _resolve(documents, result['input_ref'])), 'resolved body association')
            _check(command['action'] == entry['action'] and command['status'] == entry['binding_status'],
                   'resolved binding association')
        total += len(entries)
    _check(total == TOTAL_ENTRIES, 'total coverage')
    _validate_read_pairs(document['read_pairs'], {pack['id']: pack for pack in packs}, documents, read)
    return total


class CommerceCompanionEvidenceIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = _read(INDEX)
        cls.document = journey._decode(cls.raw)

    def _reject(self, mutate, diagnostic):
        document = copy.deepcopy(self.document)
        mutate(document)
        with self.assertRaisesRegex(AssertionError, diagnostic):
            validate_index(document)
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_complete_index(self):
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_listing_loss_rejects_repinned_evidence(self):
        for field in ('get_listing', 'list_open_listings', 'get_right', 'get_credential', 'receipt',
                      'producer', 'cut', 'retry', 'identity'):
            with self.subTest(field=field):
                fixture = journey._decode(_read(LISTING_LOSS))
                before, after = fixture['cases']
                obs = after['observations']
                if field == 'producer':
                    after['producer_evidence'] = before['producer_evidence']
                elif field == 'receipt':
                    lookup = obs['recover-first-receipt']
                    lookup['receipt_ref'] = lookup['receipt_ref'].replace('/8/', '/12/')
                elif field == 'cut':
                    obs['recover-first-receipt']['response']['accepted_through'] = (
                        before['observations']['get_right']['response']['accepted_through'])
                elif field == 'retry':
                    before['observations']['request-cut']['response']['retry_granted'] = True
                elif field == 'identity':
                    fixture['recovery_request']['operation_id'] = 'op-delisting-cancel-list'
                else:
                    obs[field]['response'] = before['observations'][field]['response']
                raw = _canonical(fixture).encode()
                document = copy.deepcopy(self.document)
                for pair in document['read_pairs'][93:95]:
                    pair['fixture'] = journey._pin(LISTING_LOSS, raw)
                with self.assertRaisesRegex(AssertionError, 'listing loss|read recovery|read response envelope'):
                    validate_index(document, read=lambda path: raw if path == LISTING_LOSS else _read(path))

    def test_buyer_hold_rejects_crossed_evidence(self):
        for field in ('list_open_listings', 'get_listing', 'get_right', 'producer', 'receipt'):
            with self.subTest(field=field):
                fixture = journey._decode(_read(BUYER_HOLD_RECOVERY))
                before, after = fixture['cases']
                if field == 'producer':
                    after['producer_evidence'] = before['producer_evidence']
                elif field == 'receipt':
                    after['observations']['recover-first-receipt']['receipt_ref'] = (
                        COMPETING_RESALE_BUYER + '#/steps/4/receipt')
                else:
                    after['observations'][field]['response']['body'] = before['observations'][field]['response']['body']
                raw = _canonical(fixture).encode()
                document = copy.deepcopy(self.document)
                for pair in document['read_pairs'][91:93]:
                    pair['fixture'] = journey._pin(BUYER_HOLD_RECOVERY, raw)
                with self.assertRaisesRegex(AssertionError, 'buyer hold ' + field):
                    validate_index(document, read=lambda path: raw if path == BUYER_HOLD_RECOVERY else _read(path))

    def _reject_lost_delisting_fixture(self, fixture, diagnostic):
        raw = _canonical(fixture).encode('utf-8')
        document = copy.deepcopy(self.document)
        for pair in document['read_pairs'][87:89]:
            pair['fixture'] = journey._pin(LOST_DELISTING_RECEIPT, raw)
        with self.assertRaisesRegex(AssertionError, diagnostic):
            validate_index(document, read=lambda path: raw if path == LOST_DELISTING_RECEIPT else _read(path))

    def test_lost_delisting_rejects_later_authorization_receipt(self):
        fixture = journey._decode(_read(LOST_DELISTING_RECEIPT))
        lookup = fixture['cases'][1]['observations']['recover-first-receipt']
        lookup['receipt_ref'] = fixture['sources']['outcome']['path'] + '#/cases/0/steps/13/receipt'
        self._reject_lost_delisting_fixture(fixture, 'lost delisting receipt association')

    def test_lost_delisting_rejects_locked_credential_with_empty_market_page(self):
        fixture = journey._decode(_read(LOST_DELISTING_RECEIPT))
        before, after = (case['observations'] for case in fixture['cases'])
        after['get_credential']['response']['result'] = before['get_credential']['response']['result']
        self._reject_lost_delisting_fixture(fixture, 'lost delisting get_credential checkpoint association')

    def test_resale_payment_recovery_rejects_swapped_receipt(self):
        fixture = journey._decode(_read(RESALE_PAYMENT_RECOVERY))
        lookup = fixture['cases'][1]['observations']['recover-first-receipt']
        lookup['receipt_ref'] = fixture['sources']['outcome']['path'] + '#/cases/0/steps/11/receipt'
        raw = _canonical(fixture).encode('utf-8')
        document = copy.deepcopy(self.document)
        for pair in document['read_pairs'][85:87]:
            pair['fixture'] = journey._pin(RESALE_PAYMENT_RECOVERY, raw)
        with self.assertRaisesRegex(AssertionError, 'resale payment recovery receipt association'):
            validate_index(document, read=lambda path: raw if path == RESALE_PAYMENT_RECOVERY else _read(path))

    def test_resale_payment_checkpoints_reject_transfer_response_at_payment(self):
        fixture = journey._decode(_read(RESALE_PAYMENT_READS))
        _, payment, transfer = fixture['checkpoints']
        payment['observations']['get_listing']['response'] = copy.deepcopy(
            transfer['observations']['get_listing']['response']
        )
        raw = _canonical(fixture).encode('utf-8')
        document = copy.deepcopy(self.document)
        for pair in document['read_pairs'][70:73]:
            pair['fixture'] = journey._pin(RESALE_PAYMENT_READS, raw)
        with self.assertRaisesRegex(AssertionError, 'resale-payment listing body differs from checkpoint receipt'):
            validate_index(document, read=lambda path: raw if path == RESALE_PAYMENT_READS else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_competing_resale_buyer_rejects_transfer_right_at_payment(self):
        fixture = journey._decode(_read(COMPETING_RESALE_BUYER))
        payment, transfer = fixture['checkpoints'][4:6]
        payment['observations']['get_right']['response']['body'] = copy.deepcopy(
            transfer['observations']['get_right']['response']['body']
        )
        raw = _canonical(fixture).encode('utf-8')
        document = copy.deepcopy(self.document)
        for pair in document['read_pairs'][79:85]:
            pair['fixture'] = journey._pin(COMPETING_RESALE_BUYER, raw)
        with self.assertRaisesRegex(AssertionError, 'recipient-payment right holder/version differs from checkpoint receipt'):
            validate_index(document, read=lambda path: raw if path == COMPETING_RESALE_BUYER else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_payment_to_entry_rejects_post_adoption_credential_at_refusal(self):
        original = journey._decode(_read(PAYMENT_TO_ENTRY_READS))
        for fields, diagnostic in (
            (('http_status', 'response'), 'read response HTTP status'),
            (('response',), 'payment-to-entry credential rejection'),
        ):
            with self.subTest(fields=fields):
                fixture = copy.deepcopy(original)
                refusal, adoption = (point['observations']['get_credential'] for point in fixture['checkpoints'][2:4])
                for field in fields:
                    refusal[field] = copy.deepcopy(adoption[field])
                raw = _canonical(fixture).encode('utf-8')
                document = copy.deepcopy(self.document)
                for pair in document['read_pairs'][64:70]:
                    pair['fixture'] = journey._pin(PAYMENT_TO_ENTRY_READS, raw)
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    validate_index(document, read=lambda path: raw if path == PAYMENT_TO_ENTRY_READS else _read(path))

    def test_payment_to_entry_rejects_later_credential_response_ref(self):
        def redirect(document):
            refusal, adoption = (pair['observations']['get_credential'] for pair in document['read_pairs'][66:68])
            refusal['response_ref'] = adoption['response_ref']

        self._reject(redirect, 'read response association')

    def test_presentation_after_consume_rejects_resale_match_as_venue_freshness(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(PRESENTATION_AFTER_CONSUME))
        observations = fixture['observations']
        resale = observations['resale_presentation']['response']['body']['presentation']
        venue = observations['venue_credential']['response']['result']['presentation']
        venue['fresh'] = resale['matches_current_right']
        raw = _canonical(fixture).encode()
        document['read_pairs'][44]['fixture'] = journey._pin(PRESENTATION_AFTER_CONSUME, raw)
        with self.assertRaisesRegex(AssertionError, 'venue result differs from pinned consume snapshot'):
            validate_index(document, read=lambda path: raw if path == PRESENTATION_AFTER_CONSUME else _read(path))

    def test_presentation_after_consume_rejects_crossed_references(self):
        def swap(document, field):
            observations = document['read_pairs'][44]['observations']
            resale, venue = observations['resale_presentation'], observations['venue_credential']
            resale[field], venue[field] = venue[field], resale[field]

        self._reject(lambda d: swap(d, 'response_ref'), 'read response association')
        self._reject(lambda d: swap(d, 'binding_ref'), 'read binding association')

        document = copy.deepcopy(self.document)
        pair = document['read_pairs'][44]
        fixture = journey._decode(_read(PRESENTATION_AFTER_CONSUME))
        refs = fixture['write_outcome_refs']
        refs['consume_receipt'] = refs['issuance_receipt']
        pair['write_outcome_refs'] = refs
        raw = _canonical(fixture).encode()
        pair['fixture'] = journey._pin(PRESENTATION_AFTER_CONSUME, raw)
        with self.assertRaisesRegex(AssertionError, 'post-consume receipt association'):
            validate_index(document, read=lambda path: raw if path == PRESENTATION_AFTER_CONSUME else _read(path))

    def _reject_delisting_fixture(self, document, fixture, diagnostic):
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][45:48]:
            pair['fixture'] = journey._pin(ENTRY_AFTER_DELISTING, raw)
        with self.assertRaisesRegex(AssertionError, diagnostic):
            validate_index(document, read=lambda path: raw if path == ENTRY_AFTER_DELISTING else _read(path))

    def test_entry_after_delisting_rejects_crossed_checkpoint_content(self):
        for query, payload, diagnostic in (
            ('get_credential', None, 'venue result differs from pinned delisting snapshot'),
            ('list_open_listings', 'body', 'market page differs from pinned delisting checkpoint'),
        ):
            with self.subTest(query=query):
                document = copy.deepcopy(self.document)
                fixture = journey._decode(_read(ENTRY_AFTER_DELISTING))
                listed, cancelled, _ = fixture['checkpoints']
                before = listed['observations'][query]['response']
                after = cancelled['observations'][query]['response']
                if payload is None:
                    # The admission cut and query digest are identical across cancellation.
                    self.assertEqual(before['accepted_through'], after['accepted_through'])
                    self.assertEqual(before['query_digest'], after['query_digest'])
                    self.assertEqual(cancelled['observations']['list_open_listings']['response']['body']['entries'], [])
                    cancelled['observations'][query]['response'] = copy.deepcopy(before)
                else:
                    after[payload] = copy.deepcopy(before[payload])
                self._reject_delisting_fixture(document, fixture, diagnostic)

    def test_entry_after_delisting_rejects_crossed_references(self):
        def swap(document, field):
            observations = document['read_pairs'][46]['observations']
            page, credential = observations['list_open_listings'], observations['get_credential']
            page[field], credential[field] = credential[field], page[field]

        self._reject(lambda d: swap(d, 'response_ref'), 'read response association')
        self._reject(lambda d: swap(d, 'binding_ref'), 'read binding association')

        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(ENTRY_AFTER_DELISTING))
        _, cancelled, authorized = fixture['checkpoints']
        refs = {'cancellation_receipt': authorized['write_outcome_refs']['authorization_receipt']}
        document['read_pairs'][46]['write_outcome_refs'] = cancelled['write_outcome_refs'] = refs
        self._reject_delisting_fixture(document, fixture, 'delisting write outcome association')

    def test_relisted_ticket_reads_rejects_swapped_listing_details(self):
        def swap(container, field):
            first = container['observations']['listing-list-1']
            second = container['observations']['listing-list-2']
            first[field], second[field] = second[field], first[field]

        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(RELISTED_TICKET_READS))
        swap(fixture['checkpoints'][1], 'response')
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][48:50]:
            pair['fixture'] = journey._pin(RELISTED_TICKET_READS, raw)
        with self.assertRaisesRegex(AssertionError, 'relisted ticket listing detail request-to-response association'):
            validate_index(document, read=lambda path: raw if path == RELISTED_TICKET_READS else _read(path))

        self._reject(lambda d: swap(d['read_pairs'][49], 'response_ref'), 'read response association')

    def test_closed_resale_ticket_rejects_credential_reissue(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(CLOSED_RESALE_TICKET))
        venue = fixture['checkpoints'][1]['observations']['get_credential']['response']['result']
        venue['credential'].update(holder_role='buyer-2', version=2, issued_version=2, venue_credential_reissued=True)
        venue['presentation'].update(fresh=True, decision=None, venue_credential_reissued=True)
        venue['venue_credential_reissued'] = True
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][58:60]:
            pair['fixture'] = journey._pin(CLOSED_RESALE_TICKET, raw)
        with self.assertRaisesRegex(AssertionError, 'closed resale credential differs'):
            validate_index(document, read=lambda path: raw if path == CLOSED_RESALE_TICKET else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_buyer_relist_after_close_rejects_eligible_as_success(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(BUYER_RELIST_AFTER_CLOSE))
        for checkpoint in fixture['checkpoints']:
            self.assertIs(checkpoint['observations']['get_right']['response']['body']['ticket']['eligible'], True)
        relist = fixture['relist_write']
        relist.update(http_status=200, rejection={
            'applied': 'list_resale', 'duplicate': False,
            'listing': {'listing_id': 'list-2', 'phase': 'LISTED', 'seller_role': 'buyer-2'},
        })
        raw = _canonical(fixture).encode()
        pin = journey._pin(BUYER_RELIST_AFTER_CLOSE, raw)
        for pair in document['read_pairs'][62:64]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'buyer relist refusal outcome'):
            validate_index(document, read=lambda path: raw if path == BUYER_RELIST_AFTER_CLOSE else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_resale_entry_read_pair_controls(self):
        def swap(d, field):
            observations = d['read_pairs'][0]['observations']
            first, second = (observations[name] for name in RESALE_ENTRY_BINDINGS)
            first[field], second[field] = second[field], first[field]

        self._reject(lambda d: swap(d, 'response_ref'), 'read response association')
        self._reject(lambda d: swap(d, 'binding_ref'), 'read binding association')
        for field, diagnostic in (('manifest_sha256', 'read manifest/route key association'),
                                  ('path', 'read route association')):
            document = copy.deepcopy(self.document)
            fixture = journey._decode(_read(RESALE_ENTRY))
            first, second = (fixture['observations'][name]['binding_key'] for name in RESALE_ENTRY_BINDINGS)
            first[field], second[field] = second[field], first[field]
            raw = _canonical(fixture).encode()
            document['read_pairs'][0]['fixture'] = journey._pin(RESALE_ENTRY, raw)
            with self.subTest(field=field), self.assertRaisesRegex(AssertionError, diagnostic):
                validate_index(document, read=lambda path: raw if path == RESALE_ENTRY else _read(path))

        document = copy.deepcopy(self.document)
        transport = journey._decode(_read(READ_TRANSPORT))
        pair = document['read_pairs'][0]
        broad_grant = pair['observations']['resale_presentation']['grants']
        pair['observations']['venue_credential']['grants'] = broad_grant
        transport['profiles'][0]['grants'] = transport['bindings'][6]['grants'] = broad_grant
        raw = _canonical(transport).encode()
        pair['binding_index'] = journey._pin(READ_TRANSPORT, raw)
        with self.assertRaisesRegex(AssertionError, 'read grant association'):
            validate_index(document, read=lambda path: raw if path == READ_TRANSPORT else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_admission_loss_read_pair_controls(self):
        def cross_branches(document):
            before, after = document['read_pairs'][1:3]
            before = before['observations']['get_operation_recovery']
            after = after['observations']['get_operation_recovery']
            # Identical UNKNOWN responses still belong to different attempts.
            before['response_ref'], after['response_ref'] = after['response_ref'], before['response_ref']

        def exchange_bindings(document):
            observations = document['read_pairs'][1]['observations']
            point = observations['get_admission']
            recovery = observations['get_operation_recovery']
            point['binding_ref'], recovery['binding_ref'] = recovery['binding_ref'], point['binding_ref']

        self._reject(cross_branches, 'read response association')
        self._reject(exchange_bindings, 'read binding association')

        document = copy.deepcopy(self.document)
        transport = journey._decode(_read(READ_TRANSPORT))
        broad_grant = 'local fixture resale reads only'
        transport['bindings'][5]['grants'] = broad_grant
        raw = _canonical(transport).encode()
        for pair in document['read_pairs']:
            pair['binding_index'] = journey._pin(READ_TRANSPORT, raw)
        document['read_pairs'][1]['observations']['get_admission']['grants'] = broad_grant
        with self.assertRaisesRegex(AssertionError, 'read grant association'):
            validate_index(document, read=lambda path: raw if path == READ_TRANSPORT else _read(path))

        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(ADMISSION_READ_AFTER_LOSS))
        fixture['cases'][1]['observations']['get_operation_recovery']['response']['status'] = 'ACCEPTED'
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][1:3]:
            pair['fixture'] = journey._pin(ADMISSION_READ_AFTER_LOSS, raw)
        with self.assertRaisesRegex(AssertionError, 'read recovery UNKNOWN variant'):
            validate_index(document, read=lambda path: raw if path == ADMISSION_READ_AFTER_LOSS else _read(path))

    def test_refund_recovery_read_pair_controls(self):
        def cross_branches(document):
            before, after = document['read_pairs'][3:5]
            left = before['observations']['get_settlement']
            right = after['observations']['get_settlement']
            left['response_ref'], right['response_ref'] = right['response_ref'], left['response_ref']

        self._reject(cross_branches, 'read response association')

        for mutation, diagnostic in (
            ('transport', 'read binding association'),
            ('variant', 'read recovery ACCEPTED variant'),
            ('receipt', 'refund receipt association'),
        ):
            with self.subTest(mutation=mutation):
                document = copy.deepcopy(self.document)
                fixture = journey._decode(_read(REFUND_RECEIPT_RECOVERY))
                observations = fixture['cases'][1]['observations']
                if mutation == 'transport':
                    row = journey._decode(_read(READ_TRANSPORT))['bindings'][14]
                    point = observations['get_settlement']
                    point['binding_key'] = {field: row[field] for field in READ_BINDING_FIELDS}
                    point['binding_ref'] = READ_TRANSPORT + '#/bindings/14'
                    entry = document['read_pairs'][4]['observations']['get_settlement']
                    entry.update(binding_ref=point['binding_ref'], grants=row['grants'])
                elif mutation == 'variant':
                    observations['recover-first-receipt']['response']['body']['status'] = 'CUT_AVAILABLE'
                else:
                    observations['recover-first-receipt']['receipt_ref'] = REFUND_RECEIPT_REF.replace('/38/', '/37/')
                raw = _canonical(fixture).encode()
                for pair in document['read_pairs'][3:5]:
                    pair['fixture'] = journey._pin(REFUND_RECEIPT_RECOVERY, raw)
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    validate_index(document, read=lambda path: raw if path == REFUND_RECEIPT_RECOVERY else _read(path))

        document = copy.deepcopy(self.document)
        transport = journey._decode(_read(READ_TRANSPORT))
        broad_grant = transport['bindings'][15]['grants']
        transport['bindings'][7]['grants'] = broad_grant
        raw = _canonical(transport).encode()
        for pair in document['read_pairs']:
            pair['binding_index'] = journey._pin(READ_TRANSPORT, raw)
        document['read_pairs'][3]['observations']['get_settlement']['grants'] = broad_grant
        with self.assertRaisesRegex(AssertionError, 'read grant association'):
            validate_index(document, read=lambda path: raw if path == READ_TRANSPORT else _read(path))

    def test_issuance_loss_read_pair_controls(self):
        def cross_branches(document):
            before, after = document['read_pairs'][5:7]
            left = before['observations']['get_credential']
            right = after['observations']['get_credential']
            # The identical rejection bodies still have distinct checkpoints.
            left['response_ref'], right['response_ref'] = right['response_ref'], left['response_ref']

        def exchange_bindings(document):
            observations = document['read_pairs'][5]['observations']
            booking, credential = observations['get_booking'], observations['get_credential']
            booking['binding_ref'], credential['binding_ref'] = credential['binding_ref'], booking['binding_ref']

        self._reject(cross_branches, 'read response association')
        self._reject(exchange_bindings, 'read binding association')

        resale = journey._decode(_read(RESALE_ENTRY))
        for status, response, diagnostic in (
            (200, resale['observations']['venue_credential']['response'], 'read response HTTP status'),
            (422, {'error': 'UNKNOWN_RIGHT', 'rejected': False}, 'issuance credential rejection'),
        ):
            with self.subTest(status=status):
                document = copy.deepcopy(self.document)
                fixture = journey._decode(_read(ISSUANCE_READ_AFTER_LOSS))
                observation = fixture['cases'][1]['observations']['get_credential']
                observation.update(http_status=status, response=response)
                raw = _canonical(fixture).encode()
                for pair in document['read_pairs'][5:7]:
                    pair['fixture'] = journey._pin(ISSUANCE_READ_AFTER_LOSS, raw)
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    validate_index(document, read=lambda path: raw if path == ISSUANCE_READ_AFTER_LOSS else _read(path))

        document = copy.deepcopy(self.document)
        transport = journey._decode(_read(READ_TRANSPORT))
        broad_grant = transport['bindings'][15]['grants']
        transport['bindings'][1]['grants'] = broad_grant
        raw = _canonical(transport).encode()
        for pair in document['read_pairs']:
            pair['binding_index'] = journey._pin(READ_TRANSPORT, raw)
        document['read_pairs'][5]['observations']['get_booking']['grants'] = broad_grant
        with self.assertRaisesRegex(AssertionError, 'read grant association'):
            validate_index(document, read=lambda path: raw if path == READ_TRANSPORT else _read(path))

    def test_payment_loss_read_pair_controls(self):
        def cross_branches(document, query):
            before, after = document['read_pairs'][12:14]
            left = before['observations'][query]
            right = after['observations'][query]
            left['response_ref'], right['response_ref'] = right['response_ref'], left['response_ref']

        def exchange_bindings(document):
            observations = document['read_pairs'][12]['observations']
            booking, credential = observations['get_booking'], observations['get_credential']
            booking['binding_ref'], credential['binding_ref'] = credential['binding_ref'], booking['binding_ref']

        def promote_grant(document):
            document['read_pairs'][13]['observations']['get_booking']['grants'] = 'local fixture resale reads only'

        for query in RESERVE_B_READ_BINDINGS:
            with self.subTest(query=query):
                self._reject(lambda d: cross_branches(d, query), 'read response association')
        self._reject(exchange_bindings, 'read binding association')
        self._reject(promote_grant, 'read grant association')

        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(PAYMENT_LOSS_BOOKING_READS))
        resale = journey._decode(_read(RESALE_ENTRY))
        credential = fixture['cases'][1]['observations']['get_credential']
        credential.update(http_status=200, response=resale['observations']['venue_credential']['response'])
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][12:14]:
            pair['fixture'] = journey._pin(PAYMENT_LOSS_BOOKING_READS, raw)
        with self.assertRaisesRegex(AssertionError, 'read response HTTP status'):
            validate_index(document, read=lambda path: raw if path == PAYMENT_LOSS_BOOKING_READS else _read(path))

    def test_initial_hold_loss_rejects_swapped_slot(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(INITIAL_HOLD_LOSS))
        before, after = (case['observations']['get_show']['response']['result']['show']['slots']
                         for case in fixture['cases'])
        before[0], after[0] = after[0], before[0]
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][77:79]:
            pair['fixture'] = journey._pin(INITIAL_HOLD_LOSS, raw)
        with self.assertRaisesRegex(AssertionError, 'initial hold loss slot 0 association for loss-before-dispatch'):
            validate_index(document, read=lambda path: raw if path == INITIAL_HOLD_LOSS else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_cancel_loss_read_pair_controls(self):
        def exchange_refs(document, query):
            before, after = (pair['observations'][query] for pair in document['read_pairs'][14:16])
            before['response_ref'], after['response_ref'] = after['response_ref'], before['response_ref']

        def reject_repinned_fixture(mutate, diagnostic):
            document = copy.deepcopy(self.document)
            fixture = journey._decode(_read(CANCEL_LOSS_READS))
            mutate(*fixture['cases'])
            raw = _canonical(fixture).encode()
            for pair in document['read_pairs'][14:16]:
                pair['fixture'] = journey._pin(CANCEL_LOSS_READS, raw)
            with self.assertRaisesRegex(AssertionError, diagnostic):
                validate_index(document, read=lambda path: raw if path == CANCEL_LOSS_READS else _read(path))

        def exchange_evidence(before, after):
            field = 'producer_evidence_ref'
            before[field], after[field] = after[field], before[field]

        def exchange_responses(before, after, query):
            left, right = (case['observations'][query] for case in (before, after))
            left['response'], right['response'] = right['response'], left['response']

        reject_repinned_fixture(exchange_evidence, 'cancel historical branch association')
        for query in BOOKING_SHOW_BINDINGS:
            with self.subTest(query=query):
                self._reject(lambda document: exchange_refs(document, query), 'read response association')
                reject_repinned_fixture(lambda before, after: exchange_responses(before, after, query),
                                        'cancel loss response branch association')

    def test_reused_slot_booking_read_controls(self):
        def exchange_booking_refs(document):
            observations = document['read_pairs'][7]['observations']
            cancelled, replacement = observations['reserve-1'], observations['reserve-2']
            cancelled['response_ref'], replacement['response_ref'] = replacement['response_ref'], cancelled['response_ref']

        def cross_write_receipt(document):
            payment, issuance = document['read_pairs'][7:9]
            issuance['source_receipt_ref'] = payment['source_receipt_ref']

        self._reject(exchange_booking_refs, 'read response association')
        self._reject(cross_write_receipt, 'reused slot source receipt association')

        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(REUSED_SLOT_BOOKING_READS))
        observations = fixture['checkpoints'][1]['observations']
        cancelled, replacement = observations['reserve-1'], observations['reserve-2']
        cancelled['response'], replacement['response'] = replacement['response'], cancelled['response']
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][7:10]:
            pair['fixture'] = journey._pin(REUSED_SLOT_BOOKING_READS, raw)
        with self.assertRaisesRegex(AssertionError, 'reused slot response subject association'):
            validate_index(document, read=lambda path: raw if path == REUSED_SLOT_BOOKING_READS else _read(path))

    def test_transfer_recovery_and_holder_associations(self):
        for mutation, diagnostic in (
            ('crossed holder replies', 'transfer holder response association'),
            ('swapped buyer responses', 'transfer nonholder refusal'),
            ('local-call binding', 'read binding association'),
            ('crossed receipt', 'transfer receipt association'),
        ):
            with self.subTest(mutation=mutation):
                document = copy.deepcopy(self.document)
                fixture = journey._decode(_read(TRANSFER_RECOVERY_AND_HOLDER))
                before, after = (case['observations'] for case in fixture['cases'])
                if mutation == 'crossed holder replies':
                    left, right = before['right-buyer-1'], after['right-buyer-2']
                    left['response'], right['response'] = right['response'], left['response']
                elif mutation == 'swapped buyer responses':
                    left, right = after['right-buyer-1'], after['right-buyer-2']
                    left['response'], right['response'] = right['response'], left['response']
                elif mutation == 'local-call binding':
                    row = journey._decode(_read(READ_TRANSPORT))['bindings'][2]
                    point = after['right-buyer-2']
                    point['binding_key'] = {field: row[field] for field in READ_BINDING_FIELDS}
                    point['binding_ref'] = READ_TRANSPORT + '#/bindings/2'
                    entry = document['read_pairs'][11]['observations']['right-buyer-2']
                    entry.update(binding_ref=point['binding_ref'], grants=row['grants'])
                else:
                    after['recover-first-receipt']['receipt_ref'] = (
                        TRANSFER_RECEIPT_REF.replace('market-accept', 'market-pay')
                    )
                raw = _canonical(fixture).encode()
                for pair in document['read_pairs'][10:12]:
                    pair['fixture'] = journey._pin(TRANSFER_RECOVERY_AND_HOLDER, raw)
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    validate_index(document, read=lambda path: raw if path == TRANSFER_RECOVERY_AND_HOLDER
                                   else _read(path))

    def test_refused_transfer_recovery_associations(self):
        for mutation, diagnostic in (
            ('swapped receipts', 'refused transfer write outcome association'),
            ('receipt substituted for refusal', 'refused transfer write outcome association'),
            ('commit substituted for recovered transfer', 'refused transfer recovery receipt association'),
        ):
            with self.subTest(mutation=mutation):
                document = copy.deepcopy(self.document)
                fixture = journey._decode(_read(REFUSED_TRANSFER_RECOVERY))
                control = fixture['cases'][1]
                refs = control['write_outcome_refs']
                refused, commit, accepted = (write[1] for write in REFUSED_TRANSFER_WRITES)
                if mutation == 'swapped receipts':
                    refs[commit], refs[accepted] = refs[accepted], refs[commit]
                elif mutation == 'receipt substituted for refusal':
                    refs[refused] = refs[accepted]
                else:
                    control['observations']['recover-A-2']['receipt_ref'] = refs[commit]
                document['read_pairs'][17]['write_outcome_refs'] = dict(refs)
                raw = _canonical(fixture).encode()
                for pair in document['read_pairs'][16:18]:
                    pair['fixture'] = journey._pin(REFUSED_TRANSFER_RECOVERY, raw)
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    validate_index(document, read=lambda path: raw if path == REFUSED_TRANSFER_RECOVERY
                                   else _read(path))

    def test_release_replay_rejects_historical_listing_as_current_detail(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(RELEASE_REPLAY_MARKET_READS))
        pack = next(pack for pack in document['packs'] if pack['id'] == 'resale_buyer_release')
        outcome_path = pack['output']['path']
        outcomes = {outcome_path: journey._decode(_read(outcome_path))}
        first_receipt = _resolve(outcomes, fixture['checkpoints'][0]['source_receipt_ref'])
        replay_detail = fixture['checkpoints'][2]['observations']['get_listing']['response']
        replay_detail['body'] = first_receipt['listing']
        raw = _canonical(fixture).encode()
        for pair in document['read_pairs'][18:23]:
            pair['fixture'] = journey._pin(RELEASE_REPLAY_MARKET_READS, raw)
        with self.assertRaisesRegex(AssertionError, 'release replay replay-release-hold get_listing checkpoint content'):
            validate_index(document, read=lambda path: raw if path == RELEASE_REPLAY_MARKET_READS else _read(path))

    def test_expiry_rejects_historical_payment_receipt_as_current_detail(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(EXPIRED_LISTING_READS))
        checkpoint = fixture['cases'][1]['checkpoints'][3]
        self.assertEqual(checkpoint['step_id'], 'replay-payment')
        outcome_path = fixture['sources']['outcome']['path']
        outcomes = {outcome_path: journey._decode(_read(outcome_path))}
        historical = _resolve(outcomes, checkpoint['source_receipt_ref'])['listing']
        detail = checkpoint['observations']['get_listing']['response']
        current = detail['body']
        fields = ('phase', 'payment_ref')
        self.assertEqual([historical[field] for field in fields], [current[field] for field in fields])
        self.assertIs(historical['expired'], False)
        self.assertIs(current['expired'], True)
        detail['body'] = historical
        raw = _canonical(fixture).encode()
        pin = journey._pin(EXPIRED_LISTING_READS, raw)
        for pair in document['read_pairs'][23:30]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'expired listing replay-payment get_listing checkpoint content'):
            validate_index(document, read=lambda path: raw if path == EXPIRED_LISTING_READS else _read(path))

    def test_paid_expiry_rejects_free_slot(self):
        document = copy.deepcopy(self.document)
        fixture = copy.deepcopy(journey._decode(_read(PAID_EXPIRY_READS)))
        checkpoint = fixture['checkpoints'][1]
        self.assertEqual(checkpoint['step_id'], 'reservation-expire')
        slot = checkpoint['observations']['get_show']['response']['result']['show']['slots'][0]
        self.assertEqual(slot['state'], 'RESERVED')
        slot['state'] = 'FREE'
        raw = _canonical(fixture).encode()
        pin = journey._pin(PAID_EXPIRY_READS, raw)
        for pair in document['read_pairs'][30:34]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'paid expiry reservation-expire get_show checkpoint content'):
            validate_index(document, read=lambda path: raw if path == PAID_EXPIRY_READS else _read(path))

    def test_issuance_collision_rejects_wrong_booking(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(ISSUANCE_COLLISION_READS))
        ticket = fixture['cases'][1]['observations']['right-buyer-2']['response']['body']['ticket']
        self.assertEqual(ticket['reservation_id'], 'reserve-1')
        ticket['reservation_id'] = 'reserve-2'
        raw = _canonical(fixture).encode()
        pin = journey._pin(ISSUANCE_COLLISION_READS, raw)
        for pair in document['read_pairs'][34:36]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'right ownership differs from pinned branch outcome'):
            validate_index(document, read=lambda path: raw if path == ISSUANCE_COLLISION_READS else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_original_booking_after_resale_rejects_booking_buyer_as_holder(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(ORIGINAL_BOOKING_READS))
        observations = fixture['checkpoints'][2]['observations']
        buyer = observations['get_booking']['response']['result']['buyer_role']
        right = observations['right-buyer-B']['response']['body']['right']
        self.assertEqual((buyer, right['holder_role']), ('buyer-A', 'buyer-B'))
        right['holder_role'] = buyer
        raw = _canonical(fixture).encode()
        pin = journey._pin(ORIGINAL_BOOKING_READS, raw)
        for pair in document['read_pairs'][36:39]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'holder role differs from pinned receipt'):
            validate_index(document, read=lambda path: raw if path == ORIGINAL_BOOKING_READS else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_replacement_admission_reads_reject_swapped_observations(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(REPLACEMENT_ADMISSION_READS))
        original, replacement = fixture['checkpoints'][:2]
        original['observations'], replacement['observations'] = replacement['observations'], original['observations']
        raw = _canonical(fixture).encode()
        pin = journey._pin(REPLACEMENT_ADMISSION_READS, raw)
        for pair in document['read_pairs'][39:44]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'replacement admission authorize get_booking checkpoint result'):
            validate_index(document, read=lambda path: raw if path == REPLACEMENT_ADMISSION_READS else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_admission_expiry_cutoff_rejects_swapped_outcome_refs(self):
        document = copy.deepcopy(self.document)
        pairs = document['read_pairs'][73:77]
        fixture = journey._decode(_read(ADMISSION_EXPIRY_CUTOFF))
        early, expiry = (pairs[index]['write_outcome_refs']['checkpoint'] for index in (1, 3))
        temporal_path = temporal.GOLDEN.relative_to(ROOT).as_posix()
        sources = {ADMISSION_EXPIRY_CUTOFF: fixture, temporal_path: journey._decode(_read(temporal_path))}
        self.assertEqual(_resolve(sources, early)['evidence']['decision'], 'CONSUMED_ONCE')
        self.assertEqual(_resolve(sources, expiry), 'ADMISSION_EXPIRED')
        for index, ref in ((1, expiry), (3, early)):
            pairs[index]['write_outcome_refs']['checkpoint'] = ref
            fixture['checkpoints'][index]['write_outcome_refs']['checkpoint'] = ref
        raw = _canonical(fixture).encode()
        pin = journey._pin(ADMISSION_EXPIRY_CUTOFF, raw)
        for pair in pairs:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'expiry cutoff branch outcome association'):
            validate_index(document, read=lambda path: raw if path == ADMISSION_EXPIRY_CUTOFF else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_cross_ticket_admission_id_rejects_swapped_admission_responses(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(CROSS_TICKET_ADMISSION))
        observations = fixture['checkpoints'][2]['observations']
        admission_a, admission_b = observations['admission-A'], observations['admission-B']

        def consumed_count():
            return sum(row['response']['result']['phase'] == 'CONSUMED' for row in (admission_a, admission_b))

        self.assertEqual(consumed_count(), 1)
        admission_a['response'], admission_b['response'] = admission_b['response'], admission_a['response']
        self.assertEqual(consumed_count(), 1)
        raw = _canonical(fixture).encode()
        pin = journey._pin(CROSS_TICKET_ADMISSION, raw)
        for pair in document['read_pairs']:
            if pair['fixture']['path'] == CROSS_TICKET_ADMISSION:
                pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'ticket identity mismatch for ticket A against issuance receipt'):
            validate_index(document, read=lambda path: raw if path == CROSS_TICKET_ADMISSION else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_cross_listing_transfer_id_rejects_misassigned_receipt(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(CROSS_LISTING_TRANSFER))
        refs = fixture['checkpoints'][1]['write_outcome_refs']
        refs['accept-B-conflict'] = refs['accept-A']
        document['read_pairs'][61]['write_outcome_refs'] = refs
        raw = _canonical(fixture).encode()
        pin = journey._pin(CROSS_LISTING_TRANSFER, raw)
        for pair in document['read_pairs'][60:62]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'transfer receipt listing/right identity mismatch for listing B'):
            validate_index(document, read=lambda path: raw if path == CROSS_LISTING_TRANSFER else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_cross_ticket_consume_rejects_swapped_ticket_results(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(CROSS_TICKET_CONSUME))
        observations = fixture['checkpoints'][2]['observations']
        admission_a, admission_b = (observations[name]['response'] for name in ('admission-A', 'admission-B'))
        self.assertEqual((admission_a['result']['phase'], admission_b['result']['phase']), ('CONSUMED', 'AUTHORIZED'))
        admission_a['result'], admission_b['result'] = admission_b['result'], admission_a['result']
        self.assertEqual((admission_a['result']['phase'], admission_b['result']['phase']), ('AUTHORIZED', 'CONSUMED'))
        raw = _canonical(fixture).encode()
        pin = journey._pin(CROSS_TICKET_CONSUME, raw)
        for pair in document['read_pairs'][53:57]:
            pair['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'ticket identity mismatch for ticket A against issuance receipt'):
            validate_index(document, read=lambda path: raw if path == CROSS_TICKET_CONSUME else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_cross_show_payment_reads_reject_swapped_responses(self):
        document = copy.deepcopy(self.document)
        fixture = journey._decode(_read(CROSS_SHOW_PAYMENT_READS))
        observations = fixture['checkpoints'][0]['observations']
        first, second = (observations[name] for name in ('reserve-1', 'reserve-2'))
        self.assertEqual((first['http_status'], second['http_status']), (200, 200))
        for observation in (first, second):
            result = observation['response']['result']
            self.assertEqual((result['payment_ref'], result['amount'], result['slot']),
                             (payment_ref_scope.PRIMARY_REF, 10001, 0))
        first['response'], second['response'] = second['response'], first['response']
        raw = _canonical(fixture).encode()
        document['read_pairs'][57]['fixture'] = journey._pin(CROSS_SHOW_PAYMENT_READS, raw)
        with self.assertRaisesRegex(AssertionError, 'cross-show payment response reservation ID differs from request'):
            validate_index(document, read=lambda path: raw if path == CROSS_SHOW_PAYMENT_READS else _read(path))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_credential_reads_resolve_to_source_checkpoints(self):
        pack = next(p for p in self.document['packs'] if p['id'] == 'credential_read_after_resale')
        input_path = pack['input']['path']
        output_path = pack['output']['path']
        source_inputs = admission_replay.FIXTURE
        source_receipts = admission_replay.GOLDEN_PATH
        documents = {
            path: journey._decode(_read(path))
            for path in (input_path, output_path, source_inputs, source_receipts)
        }
        self.assertEqual(len(pack['entries']), len(credential_read.CHECKPOINTS))
        for i, (entry, (source_index, checkpoint)) in enumerate(zip(pack['entries'], credential_read.CHECKPOINTS.items())):
            step_id, action, fresh, decision = checkpoint
            with self.subTest(step=step_id):
                pointer = f'#/cases/0/steps/{i}'
                source_pointer = f'#/cases/0/steps/{source_index}'
                self.assertEqual((entry['step_id'], entry['action']), (step_id, action))
                self.assertEqual(entry['binding_status'], 'MOCK_EVIDENCE')
                self.assertEqual(entry['outcome_kind'], 'receipt')
                self.assertEqual(entry['input_ref'], input_path + pointer + '/body')
                self.assertEqual(entry['outcome_ref'], output_path + pointer)
                step = _resolve(documents, input_path + pointer)
                self.assertEqual(step['source_step_ref'], source_inputs + source_pointer)
                self.assertEqual(step['source_receipt_ref'], source_receipts + source_pointer + '/receipt')
                source = _resolve(documents, step['source_step_ref'])
                self.assertEqual((source['id'], source['action']), (step_id, action))
                self.assertTrue(_same(step['body'], source['body']))
                outcome = _resolve(documents, entry['outcome_ref'])
                self.assertTrue(_same(outcome['receipt'], _resolve(documents, step['source_receipt_ref'])))
                envelope = _resolve(documents, entry['outcome_ref'] + '/read_envelope')
                self.assertEqual(envelope['query'], 'get_credential')
                self.assertIs(envelope['result']['presentation']['fresh'], fresh)
                self.assertEqual(envelope['result']['presentation']['decision'], decision)

    def test_coverage_controls(self):
        for mutate in (
            lambda d: d['packs'].pop(),
            lambda d: d['packs'].append(copy.deepcopy(d['packs'][0])),
            lambda d: d['packs'].reverse(),
            lambda d: d['packs'].__setitem__(1, copy.deepcopy(d['packs'][0])),
        ):
            with self.subTest(mutate=mutate):
                self._reject(mutate, 'pack coverage/order')
        for p in range(len(PACKS)):
            for mutate, diagnostic in (
                (lambda e: e.pop(), 'entry coverage/count'),
                (lambda e: e.append(copy.deepcopy(e[0])), 'entry coverage/count'),
                (lambda e: e.__setitem__(-1, copy.deepcopy(e[0])), 'duplicate entry identity'),
                (lambda e: e.reverse(), 'entry case/step association/order'),
                (lambda e: e[0].update(case_id='other-case'), 'entry case/step association/order'),
                (lambda e: e[0].update(step_id='other-step'), 'entry case/step association/order'),
            ):
                with self.subTest(pack=p, diagnostic=diagnostic):
                    self._reject(lambda d: mutate(d['packs'][p]['entries']), diagnostic)
        # Omit or duplicate a whole case, not just individual steps.
        self._reject(lambda d: d['packs'][1].update(entries=[e for e in d['packs'][1]['entries']
                         if e['case_id'] != 'paid-reservation-expiry']), 'entry coverage/count')
        def duplicate_case(d):
            entries = d['packs'][1]['entries']
            entries[-15:] = copy.deepcopy(entries[9:24])
        self._reject(duplicate_case, 'duplicate entry identity')

    def test_association_controls(self):
        def crossed_output(d):
            # Another valid pack pin, including its real digests, must still fail.
            d['packs'][1]['output'] = copy.deepcopy(d['packs'][2]['output'])
        self._reject(crossed_output, 'output path association')
        self._reject(lambda d: d['packs'][1].update(input=d['packs'][2]['input']), 'input path association')
        for field, value in (
            ('action', 'settlement_commit'),  # a different, still-published action
            ('input_ref', temporal.FIXTURE + '#/cases/1/steps/0/body'),
            ('outcome_ref', temporal.GOLDEN.relative_to(ROOT).as_posix() + '#/cases/1/steps/0'),
            ('outcome_kind', 'rejection_code'),
            ('binding_ref', BINDING + '#/commands/items/0'),
            ('binding_status', 'BOOTSTRAP_SCHEMA_BOUND'),
        ):
            with self.subTest(field=field):
                self._reject(lambda d: d['packs'][1]['entries'][0].update({field: value}), field + ' association')
        # Same action and step id in two different cases cannot share an outcome.
        entries = self.document['packs'][1]['entries']
        a, b = next((a, b) for a in entries for b in entries
                    if a['case_id'] != b['case_id'] and a['step_id'] == b['step_id'] and a['action'] == b['action'])
        self._reject(lambda d: d['packs'][1]['entries'][entries.index(a)].update(outcome_ref=b['outcome_ref']),
                     'outcome_ref association')
        # Later evidence must retain any original BOOTSTRAP_SCHEMA_BOUND status.
        p, e = next((p, e) for p, pack in enumerate(self.document['packs'])
                    for e, entry in enumerate(pack['entries']) if entry['binding_status'] == 'BOOTSTRAP_SCHEMA_BOUND')
        self._reject(lambda d: d['packs'][p]['entries'][e].update(binding_status='MOCK_EVIDENCE'),
                     'binding_status association')

    def test_admission_cancellation_association_controls(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'admission_cancellation')
        self._reject(lambda d: d['packs'][p].update(input=d['packs'][3]['input']), 'input path association')
        self._reject(lambda d: d['packs'][p].update(output=d['packs'][3]['output']), 'output path association')
        for field, value in (
            ('action', 'resale_set_clock'),
            ('input_ref', cancellation.FIXTURE + '#/cases/1/steps/0/body'),
            ('outcome_ref', cancellation.GOLDEN.relative_to(ROOT).as_posix() + '#/cases/1/steps/0'),
            ('outcome_kind', 'rejection_code'),
            ('binding_ref', BINDING + '#/commands/items/0'),
            ('binding_status', 'BOOTSTRAP_SCHEMA_BOUND'),
        ):
            with self.subTest(field=field):
                self._reject(lambda d: d['packs'][p]['entries'][0].update({field: value}), field + ' association')
        self._reject(lambda d: d['packs'][p].update(limitations=[]), 'pack limitation claim')
        self._reject(lambda d: d['packs'][p]['replay_test'].update(symbol='Missing.test_missing'), 'replay location')

    def test_linked_refund_crossed_references(self):
        pack = next(p for p in self.document['packs'] if p['id'] == 'linked_refund')
        entries = {e['step_id']: e for e in pack['entries']}
        for field in ('input_ref', 'outcome_ref', 'binding_ref'):
            def cross(d):
                linked = next(p for p in d['packs'] if p['id'] == 'linked_refund')
                target = next(e for e in linked['entries'] if e['step_id'] == 'observe-mock-acceptance')
                target[field] = entries['bind-refund'][field]
            with self.subTest(field=field):
                self._reject(cross, field + ' association')

    def test_late_payment_crossed_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'late_payment_after_cancel')
        entries = self.document['packs'][p]['entries']
        original = next(i for i, entry in enumerate(entries) if entry['step_id'] == 'late-payment-a')
        for step_id in ('replay-late-payment-a', 'payment-b'):
            other = next(entry for entry in entries if entry['step_id'] == step_id)
            self.assertEqual(other['action'], entries[original]['action'])
            for field in ('input_ref', 'outcome_ref'):
                with self.subTest(step=step_id, field=field):
                    self._reject(
                        lambda d: d['packs'][p]['entries'][original].update({field: other[field]}),
                        field + ' association',
                    )

    def test_payment_ref_scope_crossed_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'payment_ref_scope')
        for field in ('input_ref', 'outcome_ref'):
            def swap(d):
                entries = {entry['step_id']: entry for entry in d['packs'][p]['entries']}
                refused, recorded = entries['reuse-primary'], entries['resale-payment']
                self.assertEqual(refused['action'], recorded['action'])
                refused[field], recorded[field] = recorded[field], refused[field]

            with self.subTest(field=field):
                self._reject(swap, field + ' association')

    def test_cross_order_issuance_swapped_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'cross_order_issuance')
        issued, refused = self.document['packs'][p]['entries']
        self.assertEqual(issued['action'], refused['action'])
        self.assertEqual(issued['step_id'], refused['step_id'])
        self.assertEqual((issued['outcome_kind'], refused['outcome_kind']), ('receipt', 'rejection_code'))
        for field in ('outcome_ref', 'input_ref'):
            def swap(document):
                left, right = document['packs'][p]['entries']
                left[field], right[field] = right[field], left[field]

            with self.subTest(field=field):
                self._reject(swap, field + ' association')

    def test_two_gate_admission_swapped_winning_outcome_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'two_gate_admission')

        def swap(document):
            entries = document['packs'][p]['entries']
            winners = [entry for entry in entries
                       if entry['action'] == 'admission_consume' and entry['outcome_kind'] == 'receipt']
            first, second = winners
            self.assertEqual((first['case_id'], second['case_id']), ('gate-1-first', 'gate-2-first'))
            self.assertEqual(first['binding_ref'], second['binding_ref'])
            first['outcome_ref'], second['outcome_ref'] = second['outcome_ref'], first['outcome_ref']

        self._reject(swap, 'outcome_ref association')

    def test_resale_buyer_release_crossed_outcome_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'resale_buyer_release')
        entries = {entry['step_id']: entry for entry in self.document['packs'][p]['entries']}
        for step_id in ('release-wrong-buyer', 'release-hold', 'replay-release-hold'):
            with self.subTest(step=step_id):
                self.assertEqual(entries[step_id]['binding_ref'], BINDING + '#/commands/items/65')
                self.assertEqual(entries[step_id]['binding_status'], 'BOOTSTRAP_SCHEMA_BOUND')

        def swap(document):
            entries = {entry['step_id']: entry for entry in document['packs'][p]['entries']}
            release, replay = entries['release-hold'], entries['replay-release-hold']
            self.assertEqual(release['action'], replay['action'])
            inputs = resale_buyer_release.FIXTURE
            documents = {inputs: journey._decode(_read(inputs))}
            self.assertTrue(_same(_resolve(documents, release['input_ref']),
                                  _resolve(documents, replay['input_ref'])))
            release['outcome_ref'], replay['outcome_ref'] = replay['outcome_ref'], release['outcome_ref']

        self._reject(swap, 'outcome_ref association')

    def test_admission_replay_crossed_outcome_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'admission_replay_after_resale')

        def swap(document):
            entries = {entry['step_id']: entry for entry in document['packs'][p]['entries']}
            original, replay = entries['authorize'], entries['replay-authorize']
            self.assertEqual(original['action'], replay['action'])
            inputs = admission_replay.FIXTURE
            documents = {inputs: journey._decode(_read(inputs))}
            self.assertTrue(_same(_resolve(documents, original['input_ref']),
                                  _resolve(documents, replay['input_ref'])))
            original['outcome_ref'], replay['outcome_ref'] = replay['outcome_ref'], original['outcome_ref']

        self._reject(swap, 'outcome_ref association')

    def test_replaced_admission_binding_crossed_outcome_references(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'replaced_admission_binding')
        for entry in self.document['packs'][p]['entries'][12:]:
            with self.subTest(step=entry['step_id']):
                self.assertEqual(entry['binding_ref'], BINDING + '#/commands/items/74')
                self.assertEqual(entry['binding_status'], 'MOCK_EVIDENCE')

        def swap(document):
            entries = {entry['step_id']: entry for entry in document['packs'][p]['entries']}
            old_gate, old_request = entries['consume-old-gate'], entries['consume-old-request']
            old_gate['outcome_ref'], old_request['outcome_ref'] = old_request['outcome_ref'], old_gate['outcome_ref']

        self._reject(swap, 'outcome_ref association')

    def test_admission_journal_checkpoint_associations(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'admission_journal_after_transfer')
        path = admission_journal.GOLDEN.relative_to(ROOT).as_posix()
        entries = self.document['packs'][p]['entries']
        for index, (case_id, step_id, action, binding_index) in enumerate((
            ('matching-ownership', 'resale-expiry-clock', 'resale_set_clock', 61),
            ('transferred-ownership', 'transfer', 'resale_accept_resale', 69),
        )):
            with self.subTest(case=case_id):
                pointer = f'#/cases/{index}/steps/0'
                self.assertEqual(entries[index], {
                    'case_id': case_id, 'step_id': step_id, 'action': action,
                    'input_ref': admission_journal.FIXTURE + pointer + '/body',
                    'outcome_ref': path + pointer, 'outcome_kind': 'receipt',
                    'binding_ref': BINDING + f'#/commands/items/{binding_index}',
                    'binding_status': 'MOCK_EVIDENCE',
                })

        def swap(document):
            matching, transferred = document['packs'][p]['entries']
            matching['outcome_ref'], transferred['outcome_ref'] = transferred['outcome_ref'], matching['outcome_ref']

        self._reject(swap, 'outcome_ref association')

    def test_refund_after_resale_transfer_controls(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'refund_after_resale_transfer')
        entries = self.document['packs'][p]['entries']
        self.assertEqual(len(entries), 20)
        self.assertEqual(entries[18]['step_id'], 'bind-refund')
        self.assertEqual(entries[19]['step_id'], 'observe-mock-acceptance')

        def swap_outcomes(document):
            pack_entries = document['packs'][p]['entries']
            pack_entries[18]['outcome_ref'], pack_entries[19]['outcome_ref'] = (
                pack_entries[19]['outcome_ref'], pack_entries[18]['outcome_ref'],
            )

        self._reject(swap_outcomes, 'outcome_ref association')
        self._reject(
            lambda d: d['read_pairs'][89]['observations']['get_settlement'].update(
                response_ref=d['read_pairs'][90]['observations']['get_settlement']['response_ref'],
            ),
            'read response association',
        )
        self._reject(
            lambda d: d['read_pairs'][89]['observations']['get_settlement'].update(
                binding_ref=READ_TRANSPORT + '#/bindings/14',
            ),
            'read binding association',
        )
        self._reject(
            lambda d: d['read_pairs'][89]['observations']['get_settlement'].update(
                grants='local fixture resale reads only',
            ),
            'read grant association',
        )
        self._reject(
            lambda d: d['read_pairs'][90]['observations']['get_booking'].update(
                grants='local fixture resale reads only',
            ),
            'read grant association',
        )

        # Detached control: mutating get_right holder back to buyer-1 must be rejected even when re-pinned.
        document = copy.deepcopy(self.document)
        reads = journey._decode(_read(REFUND_AFTER_RESALE_READS))
        reads['checkpoints'][1]['observations']['get_right']['response']['body']['right']['holder_role'] = 'buyer-1'
        raw = _canonical(reads).encode()
        pin = journey._pin(REFUND_AFTER_RESALE_READS, raw)
        document['read_pairs'][89]['fixture'] = pin
        document['read_pairs'][90]['fixture'] = pin
        with self.assertRaisesRegex(AssertionError, 'ownership preservation'):
            validate_index(document, read=lambda path: raw if path == REFUND_AFTER_RESALE_READS else _read(path))

    def test_digest_and_reference_controls(self):
        for p in range(len(PACKS)):
            for side in ('input', 'output'):
                for digest, value in (('sha256', '0' * 64), ('gitBlob', '0' * 40)):
                    with self.subTest(pack=p, side=side, digest=digest):
                        self._reject(lambda d: d['packs'][p][side].update({digest: value}), 'digest/pin drift')
                path = self.document['packs'][p][side]['path']
                def drifted_read(candidate):
                    return _read(candidate) + (b'\n' if candidate == path else b'')
                with self.subTest(byte_drift=path), self.assertRaisesRegex(AssertionError, 'digest/pin drift'):
                    validate_index(self.document, read=drifted_read)
        for pin in ('binding_index', 'producer_tuple'):
            for digest, value in (('sha256', '0' * 64), ('gitBlob', '0' * 40)):
                self._reject(lambda d: d[pin].update({digest: value}), 'digest/pin drift')
        self._reject(lambda d: d['packs'][0]['entries'][0].update(outcome_ref='missing.json#/steps/0'),
                     'outcome_ref association')
        self._reject(lambda d: d['packs'][0]['replay_test'].update(symbol='Missing.test_missing'), 'replay location')
        replay_path = self.document['packs'][0]['replay_test']['path']
        with self.assertRaisesRegex(AssertionError, 'replay symbol absent'):
            validate_index(self.document, read=lambda p: b'' if p == replay_path else _read(p))
        for ref in ('missing.json#/steps/0', 'pack.json#/steps/99', 'pack.json#/absent'):
            with self.subTest(ref=ref), self.assertRaisesRegex(AssertionError, 'unresolvable reference'):
                _resolve({'pack.json': {'steps': []}}, ref)

        def cross_case(d):
            cases = d['cases']
            if len(cases) == 1:
                cases[0]['id'] = 'other-case'
            else:
                cases.reverse()

        # Re-pin detached malformed outcomes for every grouped pack.
        for p in range(1, len(PACKS)):
            for mutate, diagnostic in (
                (cross_case, 'outcome case association'),
                (lambda d: d['cases'][0]['steps'].pop(), 'outcome step association'),
                (lambda d: d['cases'][0]['steps'][0].update(action='settlement_commit'), 'outcome action association'),
                (lambda d: d['cases'][0]['steps'][0].update(input_ref=temporal.FIXTURE + '#/cases/1/steps/0/body'),
                 'outcome input association'),
                (lambda d: d['cases'][0]['steps'][0].update(rejection_code='CHANGED'), 'outcome kind association'),
            ):
                document = copy.deepcopy(self.document)
                path = document['packs'][p]['output']['path']
                output = journey._decode(_read(path))
                mutate(output)
                raw = _canonical(output).encode()
                document['packs'][p]['output'] = journey._pin(path, raw)
                with self.subTest(pack=p, diagnostic=diagnostic), self.assertRaisesRegex(AssertionError, diagnostic):
                    validate_index(document, read=lambda p: raw if p == path else _read(p))
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)

    def test_hold_release_association_controls(self):
        p = next(i for i, pack in enumerate(PACKS) if pack[0] == 'hold_release')
        for side in ('input', 'output'):
            self._reject(lambda d: d['packs'][p].update({side: d['packs'][1][side]}),
                         side + ' path association')
        for field, value in (
            ('action', 'resale_set_clock'),
            ('input_ref', hold_release.FIXTURE + '#/cases/1/steps/0/body'),
            ('outcome_ref', hold_release.GOLDEN.relative_to(ROOT).as_posix() + '#/cases/1/steps/0'),
            ('outcome_kind', 'rejection_code'),
            ('binding_ref', BINDING + '#/commands/items/0'),
            ('binding_status', 'BOOTSTRAP_SCHEMA_BOUND'),
        ):
            with self.subTest(field=field):
                self._reject(lambda d: d['packs'][p]['entries'][0].update({field: value}),
                             field + ' association')
        self._reject(lambda d: d['packs'][p].update(limitations=[]), 'pack limitation claim')
        self._reject(lambda d: d['packs'][p]['replay_test'].update(
            symbol='CommerceTemporalVectorTests.test_complete_output_bytes_and_references'), 'replay location')

    def test_qualification_controls(self):
        for mutate, diagnostic in (
            (lambda d: d.update(normative=True), 'normative claim'),
            (lambda d: d.update(normative=0), 'normative claim'),
            (lambda d: d.update(productionReadiness=True), 'record fields'),
            (lambda d: d['qualification'].update(semanticConsumerStatus='QUALIFIED'), 'qualification'),
            (lambda d: d['qualification'].update(bootstrapIsConsumerAcceptance=True), 'qualification'),
            (lambda d: d['qualification'].update(bootstrapIsConsumerAcceptance=0), 'qualification'),
            (lambda d: d['qualification']['readQueries'].update(count=12), 'qualification'),
            (lambda d: d['qualification']['readQueries'].update(status='MOCK_EVIDENCE'), 'qualification'),
            (lambda d: d['qualification']['sd1'].update(status='CLOSED'), 'qualification'),
            (lambda d: d['qualification']['sd1'].update(owner='Builder'), 'qualification'),
            (lambda d: d['qualification']['sd1'].update(resolved=True), 'qualification'),
            (lambda d: d['qualification']['sd1'].update(userOwned=1), 'qualification'),
            (lambda d: d['qualification'].update(externalConsumerAcceptance='VERIFIED'), 'qualification'),
            (lambda d: d['qualification'].update(policyValues='APPROVED'), 'qualification'),
            (lambda d: d['nonClaims'].pop(), 'nonClaims'),
            (lambda d: d['nonClaims'].append('Production-ready.'), 'nonClaims'),
            (lambda d: d['packs'][0].update(limitations=[]), 'pack limitation claim'),
            (lambda d: d['packs'][0]['entries'][0].update(qualified=True), 'entry fields'),
        ):
            with self.subTest(diagnostic=diagnostic, mutate=mutate):
                self._reject(mutate, diagnostic)

    def test_strict_json_controls(self):
        for raw in (b'{', b'\xff', b'{"normative":false,"normative":true}',
                    b'{"x":NaN}', b'{"x":Infinity}', b'{"x":1e999}', self.raw + b'{}'):
            with self.subTest(raw=raw[:40]), self.assertRaises((ValueError, UnicodeError)):
                journey._decode(raw)
        self.assertEqual(validate_index(self.document), TOTAL_ENTRIES)


if __name__ == '__main__':
    unittest.main()
