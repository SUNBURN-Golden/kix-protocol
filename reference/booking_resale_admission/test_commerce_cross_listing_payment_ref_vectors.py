"""Portable payment bindings. The socket-free gate separately replays every response."""
import json
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'reference/booking_resale_admission/fixtures'
VECTOR = f'{BASE}/commerce_cross_listing_payment_ref_v1.json'
TRANSFER = f'{BASE}/commerce_cross_listing_transfer_id_v1.json'
SETUP = f'{BASE}/commerce_cross_ticket_admission_id_v1.json'
IDS = ('resale-payment-A', 'resale-payment-B-conflict', 'resale-payment-B')


class CrossListingPaymentRefTests(unittest.TestCase):
    def setUp(self):
        self.vector = json.loads((ROOT / VECTOR).read_bytes())
        self.setup = json.loads((ROOT / SETUP).read_bytes())['steps']
        self.transfer = json.loads((ROOT / TRANSFER).read_bytes())['steps']

    def check_bindings(self, vector):
        steps = vector['steps']
        self.assertEqual(tuple(s['id'] for s in steps), IDS)
        self.assertEqual(tuple(c['step_id'] for c in vector['checkpoints']), IDS)
        writes = {self.setup[i]['id']: f'{SETUP}#/steps/{i}/receipt' for i in range(6, 10)}
        writes.update({self.transfer[i]['id']: f'{TRANSFER}#/steps/{i}/receipt' for i in (2, 5)})
        payments = {'A': 'c3' * 32, 'B': 'd4' * 32}
        current = {'A': self.transfer[2]['receipt'], 'B': self.transfer[5]['receipt']}
        for i, (step, checkpoint) in enumerate(zip(steps, vector['checkpoints'], strict=True)):
            target = 'A' if i == 0 else 'B'
            expected = self.transfer[3 if target == 'A' else 6]['envelope']
            envelope = step['envelope']
            body = dict(expected['body'], idempotency_key=envelope['body']['idempotency_key'],
                        payment_ref=payments['B' if i == 2 else 'A'])
            self.assertEqual(envelope, dict(expected, operationId=envelope['operationId'], body=body),
                             'payment request')
            outcome = 'rejection' if i == 1 else 'receipt'
            self.assertEqual(set(step), {'id', 'envelope', 'trace_id', 'http_status', outcome})
            self.assertEqual(step['http_status'], 422 if i == 1 else 200)
            if i == 1:
                self.assertEqual(step[outcome], {'error': 'PAYMENT_BINDING_CONFLICT', 'rejected': True})
            else:
                current[target] = step[outcome]
            prefix = f'{VECTOR}#/steps/{i}'
            self.assertEqual(checkpoint['input_ref'], prefix + '/envelope')
            writes[step['id']] = f'{prefix}/{outcome}'
            self.assertEqual(checkpoint['write_outcome_refs'], writes, 'outcome pointers')
            observations = checkpoint['observations']
            self.assertEqual(set(observations), {'listing-A', 'listing-B', 'right-A', 'right-B'})
            for ticket, receipt in current.items():
                actor, lid, rid = f'buyer-{ticket}', f'listing-{ticket}', f'issue-{ticket}'
                paid = ticket == 'A' or i == 2
                phase = 'PAYMENT_NOTED' if paid else 'LISTED'
                listing = receipt['listing']
                self.assertEqual(listing['payment_ref'], payments[ticket] if paid else None, 'accepted payment')
                self.assertEqual((listing['listing_id'], listing['right_id'], listing['phase'],
                                  listing['holder_role'], listing['current_version']), (lid, rid, phase, actor, 1))
                self.assertIsNone(listing['transfer_id'])
                self.assertIsNone(listing['version_after'])
                self.assertIs(listing['ownership_transferred'], False)
                self.assertEqual(observations[f'listing-{ticket}']['response']['body'], listing, 'listing evidence')
                view = observations[f'right-{ticket}']['response']['body']
                self.assertEqual(view['right'], receipt['right'], 'right evidence')
                right = view['right']
                primary = self.setup[6 if ticket == 'A' else 7]['receipt']['reservation']
                self.assertEqual((right['right_id'], right['holder_role'], right['version'], right['last_payment'],
                                  right['admission_id']), (rid, actor, 1, primary['payment_ref'], None))
                self.assertEqual((view['ticket']['active_listing_id'], view['ticket']['sale_phase']), (lid, phase))

    def test_payment_bindings(self):
        self.assertEqual(self.vector['record_schema_version'], 'kix-commerce-cross-listing-payment-ref/1')
        self.assertEqual(self.vector['case_id'], 'cross-listing-payment-ref')
        self.assertEqual(self.vector['consumer'], 'kix-commerce-apps')
        self.assertIs(self.vector['normative'], False)
        ids = []
        for step in self.setup[:10] + self.transfer[:7] + self.vector['steps']:
            envelope = step['envelope']
            ids.extend((envelope['operationId'], envelope['body']['idempotency_key']))
            if 'trace_id' in step:
                ids.append(step['trace_id'])
        self.assertTrue(all(isinstance(value, str) and value for value in ids))
        self.assertEqual(len(ids), len(set(ids)))
        self.check_bindings(self.vector)

    def test_crossed_observations(self):
        for view in ('listing', 'right'):
            with self.subTest(view=view):
                copy = deepcopy(self.vector)
                observations = copy['checkpoints'][1]['observations']
                observations[f'{view}-B'] = observations[f'{view}-A']
                with self.assertRaisesRegex(AssertionError, view + ' evidence'):
                    self.check_bindings(copy)

    def test_redirected_outcome(self):
        copy = deepcopy(self.vector)
        writes = copy['checkpoints'][2]['write_outcome_refs']
        writes[IDS[2]] = writes[IDS[0]]
        with self.assertRaisesRegex(AssertionError, 'outcome pointers'):
            self.check_bindings(copy)

    def test_altered_payments(self):
        copy = deepcopy(self.vector)
        copy['steps'][1]['envelope']['body']['payment_ref'] = 'd4' * 32
        with self.assertRaisesRegex(AssertionError, 'payment request'):
            self.check_bindings(copy)
        copy = deepcopy(self.vector)
        copy['steps'][2]['receipt']['listing']['payment_ref'] = 'c3' * 32
        with self.assertRaisesRegex(AssertionError, 'accepted payment'):
            self.check_bindings(copy)
