"""F01 synthetic journey through the guarded booking, resale and local entry FSMs."""

import json
from pathlib import Path
import unittest

from mock_gates import GateError
from reservation_fsm import ReservationError
from transfer_session import LocalTransferSession


FIXTURE = Path(__file__).with_name("fixtures") / "local_resale_entry_v2.json"


class LocalResaleEntryTests(unittest.TestCase):
    def test_resale_reissue_checkin_once(self):
        first = self.run_journey()
        self.assertEqual(self.run_journey(), first)

    def run_journey(self):
        f = json.loads(FIXTURE.read_text(encoding="utf-8"))
        session = LocalTransferSession()
        seller, buyer = f["seller"], f["buyer"]
        north, south = f["show"]["gate_roles"]
        self.assertNotEqual(north, south)
        self.assertNotEqual(seller, buyer)
        reservation, order = f["reservation_id"], f["order_id"]
        ticket, listing = f["right_id"], f["listing_id"]
        seat = dict(show_id=f["show_id"], slot=f["slot"])
        identity = dict(seat, right_id=ticket, listing_id=listing, transfer_id=f["transfer_id"])
        entry = dict(gate_role=north, request=f["request"], expires_ms=f["admission_expires_ms"])

        def issue():
            return session.booking("issue", ticket, idempotency_key="issue", order_id=order)

        def accept():
            return session.accept_resale(f["transfer_id"], listing_id=listing,
                                         idempotency_key="accept")

        def snapshot():
            return (session.booking("view", reservation), session.view(listing),
                    session.view_right(ticket), session.view_admission())

        def refused(error, code, command, *args, **kwargs):
            before = snapshot()
            with self.assertRaises(error) as caught:
                command(*args, **kwargs)
            self.assertEqual(caught.exception.code, code)
            self.assertEqual(snapshot(), before)

        def seller_refused(key, code):
            refused(ReservationError, code, session.booking, "authorize_admission", key,
                    idempotency_key=key, right_id=ticket, version=1, holder_role=seller, **entry)

        session.booking("set_clock", "clock", idempotency_key="booking-clock",
                        now_ms=f["booking_ms"])
        session.booking("register_show", f["show_id"], idempotency_key="show", **f["show"])
        session.booking("hold", reservation, idempotency_key="hold", buyer_role=seller,
                        expires_ms=f["hold_expires_ms"], **seat)
        price = f["show"]["primary_price"]
        session.booking("confirm", order, idempotency_key="confirm", reservation_id=reservation,
                        amount=price, quote_ref="quote")
        session.booking("observe_payment", order, idempotency_key="paid",
                        payment_ref=f["primary_payment"], amount=price)
        issued = issue()
        original = issued["reservation"]
        self.assertEqual(issued["evidence"]["right_id"], ticket)
        self.assertEqual(issued["evidence"]["holder_role"], seller)
        self.assertEqual(issued["evidence"]["version"], 1)
        self.assertEqual(original["buyer_role"], seller)
        self.assertEqual(original["right"]["right_id"], ticket)
        self.assertEqual(original["right"]["holder_role"], seller)
        self.assertEqual(original["right"]["version"], 1)

        session.set_resale_clock("clock", idempotency_key="resale-clock",
                                 now_ms=f["resale_ms"])
        session.adopt_issued(ticket, reservation_id=reservation, idempotency_key="adopt")
        session.list_resale(listing, idempotency_key="list", right_id=ticket,
                            version=1, seller_role=seller, recipient_role=buyer,
                            amount=f["resale_amount"], expires_ms=f["listing_expires_ms"],
                            reservation_id=reservation)
        seller_refused("listed-entry", "LISTING_LOCKED")
        # No session wrapper for hold_buy. Use the same live FSM before acceptance freezes it.
        held = session._resale.hold_buy(f["hold_id"], idempotency_key="buy",
                                        listing_id=listing, buyer_role=buyer)
        self.assertEqual(held["listing"]["phase"], "BUY_HELD")
        paid = session.observe_resale_payment(listing, idempotency_key="resale-paid",
                                              payment_ref=f["resale_payment"],
                                              amount=f["resale_amount"], buyer_role=buyer)
        self.assertEqual(paid["listing"]["hold_id"], f["hold_id"])
        self.assertEqual(paid["right"]["holder_role"], seller)
        transferred = accept()
        self.assertEqual(transferred["evidence"]["right_id"], ticket)
        self.assertEqual(transferred["evidence"]["to_role"], buyer)
        self.assertEqual(transferred["evidence"]["version_after"], 2)
        self.assertEqual(transferred["listing"]["settlement_gate"], "UNBOUND")
        self.assertFalse(transferred["listing"]["prior_presentation_valid"])
        self.assertEqual(transferred["right"]["right_id"], ticket)
        self.assertEqual(transferred["right"]["holder_role"], buyer)
        self.assertEqual(transferred["right"]["version"], 2)
        seller_refused("stale-entry", "STALE_VERSION")

        session.handoff(**identity)
        session.set_admission_clock(f["admission_ms"])
        credential = dict(identity, reservation_id=reservation, order_id=order,
                          holder_role=buyer, right_version=2, credential_id=f["credential_id"])
        presentation = dict(credential, admission_id=f["admission_id"], **entry)
        refused(GateError, "ADMISSION_REQUIRED", session.authorize,
                idempotency_key="early", **presentation)
        refused(GateError, "INVALID_ID", session.reissue, idempotency_key="invalid",
                **(credential | {"credential_id": ""}))
        pending = session.view_admission()
        self.assertEqual(pending["credential_state"], "REISSUE_PENDING")
        self.assertIsNone(pending["credential"])
        self.assertEqual(pending["right"], transferred["right"])

        reissued = session.reissue(idempotency_key="reissue", **credential)
        self.assertEqual(reissued["credential"], credential)
        self.assertEqual(reissued["right"], transferred["right"])
        self.assertTrue(reissued["local_credential_reissued"])
        refused(GateError, "NOT_HOLDER", session.authorize, idempotency_key="seller",
                **(presentation | {"holder_role": seller}))
        authorized = session.authorize(idempotency_key="authorize", **presentation)
        self.assertEqual(authorized["credential_state"], "AUTHORIZED")
        self.assertEqual(authorized["right"]["admission_id"], f["admission_id"])

        session.set_admission_clock(f["consume_ms"])
        scan = dict(presentation, consume_id=f["consume_id"])
        consumed = session.consume(idempotency_key="consume", **scan)
        self.assertEqual(consumed["applied"], "consume")
        self.assertEqual(consumed["evidence"]["right_id"], ticket)
        self.assertEqual(consumed["evidence"]["decision"], "CONSUMED_ONCE")
        self.assertEqual(consumed["evidence"]["gate_role"], north)
        refused(GateError, "ALREADY_CONSUMED", session.consume, idempotency_key="second",
                **(scan | {"gate_role": south, "consume_id": "second-scan"}))

        before = snapshot()
        duplicate = {"duplicate": True, "applied": None}
        self.assertEqual(session.consume(idempotency_key="consume", **scan), consumed | duplicate)
        self.assertEqual(issue(), issued | duplicate)
        self.assertEqual(accept(), transferred | duplicate)
        self.assertEqual(snapshot(), before)
        booking, resale, frozen, current = before
        self.assertEqual(booking, original)
        self.assertEqual(frozen["right"], transferred["right"])
        self.assertEqual(current["profile"], "LOCAL_RESALE_ADMISSION_V2")
        self.assertEqual(current["credential_state"], "CONSUMED_ONCE")
        self.assertEqual(current["evidence"], consumed["evidence"])
        self.assertEqual(current["right"]["right_id"], ticket)
        self.assertEqual(current["right"]["holder_role"], buyer)
        self.assertEqual(current["right"]["version"], 3)
        self.assertEqual(current["right"]["state"], "CONSUMED")
        for flag in ("venue_credential_reissued", "admission_routing_production",
                     "offline_admission", "funds_executed", "economic_finality_claimed"):
            self.assertIs(current[flag], False)

        return json.dumps([issued, held, paid, transferred, pending, reissued, authorized,
                           consumed, booking, resale, frozen, current],
                          sort_keys=True, separators=(",", ":"), allow_nan=False)
