"""ADR-0004 §4 local authority handoff, beyond standalone §10 transfer replay."""

import unittest
from unittest.mock import patch

from mock_gates import MockGates
from reservation_fsm import ReservationError
from resale_fsm import ResaleError, ResaleMachine
from transfer_session import HandoffError, LocalTransferSession


class TransferSessionTests(unittest.TestCase):
    def setUp(self):
        self.session = s = LocalTransferSession()
        self.identity = dict(transfer_id="move", listing_id="listing",
                             right_id="ticket", show_id="show", slot=0)
        s.booking("set_clock", "clock", idempotency_key="clock", now_ms=1000000)
        s.booking("register_show", "show", idempotency_key="show",
                  organizer_role="organizer", capacity=4, gate_roles=["gate"],
                  primary_price=12000, resale_cap=15000, resale_allowed=True,
                  organizer_bps=100, platform_bps=100)
        s.booking("hold", "reservation", idempotency_key="hold", show_id="show",
                  slot=0, buyer_role="seller", expires_ms=1900000)
        s.booking("confirm", "order", idempotency_key="confirm",
                  reservation_id="reservation", amount=12000, quote_ref="quote")
        s.booking("observe_payment", "order", idempotency_key="paid",
                  payment_ref="11" * 32, amount=12000)
        self.original = self.issue()
        s.set_resale_clock("clock", idempotency_key="clock", now_ms=1000000)
        s.adopt_issued("ticket", reservation_id="reservation", idempotency_key="adopt")
        s.list_resale("listing", idempotency_key="list", right_id="ticket",
                      version=1, seller_role="seller", recipient_role="buyer",
                      amount=13000, expires_ms=1900000, reservation_id="reservation")

    def issue(self):
        return self.session.booking("issue", "ticket", idempotency_key="issue", order_id="order")

    def pay(self):
        self.session.observe_resale_payment("listing", idempotency_key="payment",
                                            payment_ref="22" * 32, amount=13000,
                                            buyer_role="buyer")

    def accept(self, key="accept"):
        return self.session.accept_resale("move", listing_id="listing", idempotency_key=key)

    def assert_frozen(self):
        s = self.session
        before = s.view("listing"), s.view_right("ticket")
        with self.assertRaises(ResaleError):
            s.list_resale("again", idempotency_key="again", right_id="ticket",
                          version=2, seller_role="buyer", recipient_role="third",
                          amount=13000, expires_ms=1900000, reservation_id="reservation")
        with self.assertRaises(ResaleError):
            s.set_resale_clock("clock", idempotency_key="later", now_ms=1100000)
        with self.assertRaises(ResaleError):
            self.accept("new-key")
        with self.assertRaises(ReservationError) as refused:
            s.booking("authorize_admission", "entry", idempotency_key="entry",
                      right_id="ticket", version=1, holder_role="seller",
                      gate_role="gate", request="33" * 32, expires_ms=1100000)
        self.assertEqual(refused.exception.code, "STALE_VERSION")
        self.assertEqual(before, (s.view("listing"), s.view_right("ticket")))

    def test_handoff_requires_accepted_transfer(self):
        s = self.session
        with self.assertRaises(ResaleError):
            self.accept("early")
        with self.assertRaises(HandoffError):
            s.handoff(**self.identity)
        self.pay()
        with self.assertRaises(HandoffError):
            s.handoff(**self.identity)
        self.assertIsNone(s.view_admission()["right"])
        self.assertFalse(s.view_admission()["local_credential_reissued"])
        self.accept()
        self.assertEqual(s.view_admission(), {
            "credential_state": "REISSUE_PENDING", "right": None,
            "local_credential_reissued": False,
        })

    def test_handoff_preserves_original_issuance_receipt(self):
        self.pay()
        receipt = self.accept()
        with patch.object(MockGates, "issue", side_effect=AssertionError("reissued")):
            result = self.session.handoff(**self.identity)
            replay = self.issue()
        self.assertTrue(replay["duplicate"])
        self.assertEqual(replay["evidence"], self.original["evidence"])
        self.assertEqual(self.session.booking("view", "reservation"), self.original["reservation"])
        self.assertEqual(self.original["reservation"]["right"]["holder_role"], "seller")
        self.assertEqual(self.original["reservation"]["right"]["version"], 1)
        self.assertEqual(result["credential_state"], "REISSUE_PENDING")
        self.assertFalse(result["local_credential_reissued"])
        self.assertFalse(receipt["listing"]["prior_presentation_valid"])
        self.assertEqual(result["right"], receipt["right"])
        self.assertEqual(result["right"]["holder_role"], "buyer")
        self.assertEqual(result["right"]["version"], 2)
        self.assertIsNone(result["right"]["admission_id"])
        self.assert_frozen()

    def test_handoff_rejects_cross_right_and_cross_show(self):
        self.pay()
        self.accept()
        for field, value in (("right_id", "other"), ("show_id", "other"), ("slot", 1),
                             ("slot", False), ("transfer_id", "other"), ("listing_id", "other"),
                             ("right_id", self.session.view_right("ticket")["right"])):
            with self.subTest(field=field), self.assertRaises(HandoffError):
                self.session.handoff(**(self.identity | {field: value}))
        self.assertIsNone(self.session.view_admission()["right"])
        self.assert_frozen()

    def test_inconsistent_or_unavailable_views_leave_transfer_pending(self):
        self.pay()
        self.accept()
        s = self.session
        for field, value in (("transfer_id", "other"), ("payment_ref", "ab" * 32),
                             ("prior_presentation_valid", True), ("version_after", 3)):
            bad = s.view("listing") | {field: value}
            with self.subTest(field=field), patch.object(ResaleMachine, "view", return_value=bad):
                with self.assertRaises(HandoffError):
                    s.handoff(**self.identity)
        for field, value in (("holder_role", "seller"), ("show_id", "other"),
                             ("slot", False), ("right_id", "other"), ("version", 1)):
            bad = s.view_right("ticket")
            bad["ticket"][field] = value
            with self.subTest(field=field), patch.object(ResaleMachine, "view_right", return_value=bad):
                with self.assertRaises(HandoffError):
                    s.handoff(**self.identity)
        with patch.object(ResaleMachine, "view_right", side_effect=RuntimeError):
            with self.assertRaises(HandoffError):
                s.handoff(**self.identity)
        self.assertEqual(s.view("listing")["phase"], "TRANSFERRED")
        self.assertEqual(s.view_admission(), {
            "credential_state": "REISSUE_PENDING", "right": None,
            "local_credential_reissued": False,
        })
        self.assert_frozen()
        self.assertEqual(s.handoff(**self.identity)["right"]["version"], 2)

    def test_replayed_transfer_has_one_handoff(self):
        self.pay()
        s = self.session
        receipt = self.accept()
        receipt["right"]["holder_role"] = "forged"
        self.assertTrue(self.accept()["duplicate"])
        first = s.handoff(**self.identity)
        first["right"]["version"] = 99
        with patch.object(ResaleMachine, "_copy_transferred_gates",
                          side_effect=AssertionError("second handoff")):
            replay = self.accept()
            self.assertTrue(replay["duplicate"])
            self.assertEqual(s.handoff(**self.identity)["right"], replay["right"])
            with self.assertRaises(HandoffError):
                s.handoff(**(self.identity | {"show_id": "other"}))
        with self.assertRaises(ResaleError) as conflict:
            s.accept_resale("other", listing_id="listing", idempotency_key="accept")
        self.assertEqual(conflict.exception.code, "IDEMPOTENCY_CONFLICT")
        self.assertEqual(s.view_admission()["right"]["holder_role"], "buyer")
