"""Source-informed, single-process cancellation replay across explicit issuance."""
from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest

_HERE = str(Path(__file__).resolve().parent)
_REPO_ROOT = str(Path(__file__).resolve().parents[2])
for _entry in (_HERE, _REPO_ROOT):
    if _entry not in sys.path:
        sys.path.append(_entry)

import test_commerce_journey_receipts as goldens
from integration_gate.catalogue import load_catalogue
from integration_gate.fsm_host import FsmHost, FsmRejected
from integration_gate.schema import problems
from reference.booking_resale_admission import commerce_tuple_assertions as commerce

ROOT = goldens.ROOT
PREFIX = 'reference/booking_resale_admission/fixtures/commerce_cancel_refusal_after_issue_'
FIXTURE = PREFIX + 'inputs_v1.json'
OUTPUT = PREFIX + 'receipts_v1.json'
GOLDEN = ROOT / OUTPUT
READS = PREFIX + 'reads_v1.json'
BASE_READS = 'reference/booking_resale_admission/fixtures/commerce_issuance_read_after_loss_v1.json'
TRANSPORT = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
BOOKING = 'docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md'
QUERIES = 'docs/contracts/READ_MODEL_QUERIES.md'
SOURCES = goldens.SOURCE_PATHS | {
    commerce.VECTORS, BOOKING, QUERIES, TRANSPORT, BASE_READS,
    'reference/booking_resale_admission/test_commerce_journey_receipts.py',
    'reference/booking_resale_admission/commerce_tuple_assertions.py',
}
CASE = 'cancel-refusal-after-issue'
PAID = 'COMPENSATION_UNDEFINED'
ISSUED = 'CANCEL_AFTER_ISSUE'
ORDER = ('reservation-clock', 'register-show', 'reserve-B', 'order-B', 'payment-B',
         'cancel-after-payment', 'issue-B', 'replay-paid-cancel', 'fresh-issued-cancel')
_check = goldens.journey._check
_decode = goldens._decode
_canonical = goldens._canonical


def _pin(path):
    return goldens._pin(path, goldens._read(path))


def _inputs():
    vectors = _decode(goldens._read(commerce.VECTORS))['vectors']
    by_id = {v['id']: v['envelope'] for v in vectors}
    steps = [dict(id=name, **by_id['booking-admission/' + name]) for name in ORDER[:7]]
    steps.append(dict(steps[5], id=ORDER[7], replay_of=ORDER[5]))
    steps.append(dict(steps[5], id=ORDER[8], operationId='op-fresh-issued-cancel',
                      body=dict(steps[5]['body'], idempotency_key='key-fresh-issued-cancel')))
    for i, step in enumerate(steps):
        if i in (5, 7, 8):
            step['expect_error'] = ISSUED if i == 8 else PAID
        else:
            step['expect'] = dict(applied=step['action'].removeprefix('reservation_'), duplicate=False)
    case = dict(id=CASE, steps=steps, contract_predicates=[
        BOOKING + '#9.2-9.6', QUERIES + '#2.3', QUERIES + '#2.10', QUERIES + '#3'],
        final_expect=dict(phase='ISSUED', issuance_id='issue-B', slot_state='ISSUED',
                          admission_id=None, consume_id=None, compensation_defined=False))
    return dict(fixture_version=1, domain='kix:fixture:fsm-catalogue:0.3',
                provenance='OFFLINE_CONFORMANCE_FIXTURE_ONLY', semantic_consumer_status='HOLD_SEMANTIC',
                cases=[case])


def _replay(steps):
    catalogue = load_catalogue(ROOT)
    host = FsmHost()
    outcomes, snapshots, bookings = [], [], []
    for i, step in enumerate(steps):
        action, body = step['action'], step['body']
        _check(not problems(body, catalogue.fsm['commands'][action]['schema']), step['id'])
        row = dict(id=step['id'], action=action, input_ref=f'{FIXTURE}#/cases/0/steps/{i}/body')
        try:
            row['receipt'] = host.call(action, copy.deepcopy(body))
        except FsmRejected as exc:
            row['rejection_code'] = exc.code
        outcomes.append(row)
        snapshots.append(commerce.snapshot(host))
        if i >= 4:
            bookings.append(host.machines['reservation'].view('reserve-B'))
    return outcomes, snapshots, bookings


def _validate(steps, outcomes):
    for i, code in ((5, PAID), (7, PAID), (8, ISSUED)):
        _check(steps[i]['expect_error'] == outcomes[i]['rejection_code'] == code,
               'wrong cancellation refusal at ' + ORDER[i])
    for step, row in zip(steps, outcomes, strict=True):
        if 'expect' in step:
            actual = {k: row['receipt'][k] for k in step['expect']}
            _check(_canonical(actual) == _canonical(step['expect']), step['id'])


class CommerceCancelRefusalAfterIssueVectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = goldens._read(FIXTURE)
        _check(raw == _canonical(_inputs()).encode(), 'portable input differs from source envelopes')
        cls.case, = _decode(raw)['cases']
        cls.steps = cls.case['steps']
        cls.output = _decode(GOLDEN.read_bytes())
        _check(cls.output['fixture'] == _pin(FIXTURE), 'input pin')
        _check(cls.output['sources'] == [_pin(p) for p in sorted(SOURCES)], 'source pins')
        cls.rows, cls.snapshots, cls.bookings = _replay(cls.steps)

    def test_complete_output_bytes_and_references(self):
        _validate(self.steps, self.rows)
        expected = dict(record_schema_version='kix-commerce-cancel-refusal-after-issue-receipts/1',
                        record_kind='NON_NORMATIVE_MOCK_RECEIPTS', normative=False,
                        semantic_consumer_status='HOLD_SEMANTIC', fixture=self.output['fixture'],
                        sources=self.output['sources'], cases=[dict(id=CASE, steps=self.rows)])
        self.assertEqual(GOLDEN.read_bytes(), _canonical(expected).encode())

    def test_paid_refusal_then_explicit_issue(self):
        paid, refused, issued = self.bookings[:3]
        self.assertEqual(paid, refused)
        self.assertEqual(self.snapshots[4], self.snapshots[5])
        self.assertEqual((paid['phase'], paid['payment_ref'], paid['right'], paid['issuance_id']),
                         ('PAYMENT_NOTED', 'b2' * 32, None, None))
        self.assertEqual(self.rows[5]['rejection_code'], PAID)
        self.assertEqual(issued, self.rows[6]['receipt']['reservation'])

    def test_historical_and_fresh_cancellation(self):
        first, replay, fresh = [self.steps[i] for i in (5, 7, 8)]
        self.assertEqual(replay, dict(first, id=ORDER[7], replay_of=first['id']))
        self.assertNotEqual(first['operationId'], fresh['operationId'])
        self.assertNotEqual(first['body']['idempotency_key'], fresh['body']['idempotency_key'])
        _validate(self.steps, self.rows)

    def test_refusals_preserve_issued_state(self):
        issued = self.bookings[2]
        self.assertEqual(self.bookings[3:], [issued, issued])
        self.assertEqual(self.snapshots[7:], [self.snapshots[6]] * 2)
        self.assertEqual(len(self.snapshots[6]['reservation'][1]), 6)
        for key, value in self.case['final_expect'].items():
            self.assertEqual(issued[key], value)
        right = issued['right']
        self.assertEqual((right['right_id'], right['state'], right['holder_role'], right['version'],
                          right['slot'], issued['slot_right_id']), ('issue-B', 'ACTIVE', 'buyer-B', 1, 1, 'issue-B'))

    def test_swapped_refusals_rejected(self):
        steps = copy.deepcopy(self.steps)
        rows = copy.deepcopy(self.output['cases'][0]['steps'])
        rows[7]['rejection_code'], rows[8]['rejection_code'] = ISSUED, PAID
        for swap_inputs in (False, True):
            if swap_inputs:
                steps[7]['expect_error'], steps[8]['expect_error'] = ISSUED, PAID
            with self.assertRaisesRegex(AssertionError, 'wrong cancellation refusal'):
                _validate(steps, rows)
