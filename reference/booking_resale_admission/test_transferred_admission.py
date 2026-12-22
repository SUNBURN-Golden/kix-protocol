"""Local ADR-0004 §6 regressions through the guarded session boundary."""

import unittest

from mock_gates import GateError
from transfer_session import HandoffError, LocalTransferSession


class TransferredAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.session = s = LocalTransferSession()
        s.booking("set_clock", "clock", idempotency_key="clock", now_ms=1000000)
        s.booking("register_show", "show", idempotency_key="show",
                  organizer_role="organizer", capacity=4, gate_roles=["north", "south"],
                  primary_price=12000, resale_cap=15000, resale_allowed=True,
                  organizer_bps=100, platform_bps=100)
        s.booking("hold", "reservation", idempotency_key="hold", show_id="show",
                  slot=1, buyer_role="seller", expires_ms=1900000)
        s.booking("confirm", "order", idempotency_key="confirm",
                  reservation_id="reservation", amount=12000, quote_ref="quote")
        s.booking("observe_payment", "order", idempotency_key="paid",
                  payment_ref="11" * 32, amount=12000)
        self.original = s.booking("issue", "ticket", idempotency_key="issue", order_id="order")
        s.set_resale_clock("clock", idempotency_key="clock", now_ms=1000000)
        s.adopt_issued("ticket", reservation_id="reservation", idempotency_key="adopt")
        s.list_resale("listing", idempotency_key="list", right_id="ticket",
                      version=1, seller_role="seller", recipient_role="buyer",
                      amount=13000, expires_ms=1900000, reservation_id="reservation")
        s.observe_resale_payment("listing", idempotency_key="payment",
                                 payment_ref="22" * 32, amount=13000, buyer_role="buyer")
        self.transfer = s.accept_resale("move", listing_id="listing", idempotency_key="accept")
        self.identity = dict(transfer_id="move", listing_id="listing",
                             right_id="ticket", show_id="show", slot=1)
        self.credential = dict(self.identity, reservation_id="reservation", order_id="order",
                               holder_role="buyer", right_version=2, credential_id="pass")
        self.presentation = dict(self.credential, gate_role="north", request="33" * 32,
                                 expires_ms=1100000, admission_id="entry")
        with self.assertRaises(HandoffError):
            self.reissue()
        self.pending = s.handoff(**self.identity)

    def reissue(self, key="reissue", **changes):
        return self.session.reissue(idempotency_key=key, **(self.credential | changes))

    def authorize(self, key="authorize", **changes):
        return self.session.authorize(idempotency_key=key, **(self.presentation | changes))

    def consume(self, key="consume", **changes):
        return self.session.consume(idempotency_key=key,
                                    **(dict(self.presentation, consume_id="scan") | changes))

    def refused(self, code, command, *args, **kwargs):
        before = self.session.view_admission()
        with self.assertRaises(GateError) as caught:
            command(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(self.session.view_admission(), before)

    def test_reissue_preserves_right_and_version(self):
        self.assertEqual(self.pending["credential_state"], "REISSUE_PENDING")
        for field in self.credential:
            if field in ("right_version", "holder_role"):
                continue
            wrong = {"slot": True, "credential_id": ""}.get(field, "other")
            with self.subTest(field=field):
                self.refused("INVALID_ID" if field == "credential_id" else "CREDENTIAL_STALE",
                             self.reissue, field, **{field: wrong})
        self.assertEqual(self.session.view_admission(), self.pending)
        result = self.reissue()
        self.assertEqual(result["right"], self.transfer["right"])
        self.assertEqual(result["right"]["version"], 2)
        self.assertEqual(result["credential"], self.credential)
        self.assertTrue(result["local_credential_reissued"])
        for field in ("venue_credential_reissued", "admission_routing_production",
                      "offline_admission", "funds_executed", "economic_finality_claimed"):
            self.assertIs(result[field], False)

    def test_reissue_once_per_transfer(self):
        self.reissue()
        self.session.handoff(**self.identity)
        self.refused("ILLEGAL_TRANSITION", self.reissue, "another")
        self.refused("ILLEGAL_TRANSITION", self.reissue, "new", credential_id="other")
        self.refused("CREDENTIAL_STALE", self.authorize, "other", credential_id="other")

    def test_reissue_payload_conflict_preserves_first_result(self):
        first = self.reissue()
        first["credential"]["credential_id"] = "tampered"
        self.session.view_admission()["right"]["version"] = 99
        for field in self.credential:
            with self.subTest(field=field):
                self.refused("IDEMPOTENCY_CONFLICT", self.reissue, **{field: "changed"})
        self.refused("IDEMPOTENCY_CONFLICT", self.authorize, "reissue")
        self.authorize()
        self.consume()
        replay = self.reissue()
        self.assertTrue(replay["duplicate"])
        self.assertIsNone(replay["applied"])
        self.assertEqual(replay["credential"], self.credential)
        self.assertEqual(replay["right"], self.transfer["right"])
        self.assertEqual(self.session.view_admission()["right"]["version"], 3)

    def test_only_current_holder_can_authorize(self):
        self.refused("ADMISSION_REQUIRED", self.authorize, "early")
        self.refused("STALE_VERSION", self.reissue, "old", right_version=1, holder_role="seller")
        self.refused("NOT_HOLDER", self.reissue, "seller", holder_role="seller")
        self.reissue()
        self.refused("ADMISSION_REQUIRED", self.authorize, "early")
        self.refused("IDEMPOTENCY_CONFLICT", self.authorize, "early", gate_role="south")
        self.refused("NOT_HOLDER", self.authorize, "seller-auth", holder_role="seller")
        self.refused("STALE_VERSION", self.authorize, "stale", right_version=1)
        self.refused("GATE_UNKNOWN", self.authorize, "unknown", gate_role="east")
        self.refused("ADMISSION_WINDOW", self.authorize, "late", expires_ms=1120001)
        self.refused("ADMISSION_REQUEST", self.authorize, "invalid", request="short")
        self.assertEqual(self.authorize()["right"]["admission_id"], "entry")

    def test_two_gates_produce_one_consumption(self):
        s = self.session
        self.reissue()
        auth = self.authorize()
        self.refused("ADMISSION_LOCKED", self.authorize, "other", admission_id="other",
                     gate_role="south")
        self.refused("GATE_MISMATCH", self.consume, "south", gate_role="south")
        first = self.consume()
        self.assertEqual(first["evidence"]["decision"], "CONSUMED_ONCE")
        self.assertEqual(first["right"]["version"], 3)
        self.assertEqual(first["right"]["holder_role"], "buyer")
        self.assertEqual(first["right"]["generation"], 1)
        self.refused("ALREADY_CONSUMED", self.consume, "again")
        self.refused("ALREADY_CONSUMED", self.consume, "second",
                     consume_id="scan2", gate_role="south")
        self.refused("GATE_MISMATCH", self.consume, "south", gate_role="south")
        self.refused("IDEMPOTENCY_CONFLICT", self.consume, consume_id="scan2")
        self.refused("IDEMPOTENCY_CONFLICT", self.authorize, expires_ms=1100001)
        before = s.view_admission()
        self.consume()["evidence"]["decision"] = "tampered"
        self.assertEqual(self.consume(), first | {"duplicate": True, "applied": None})
        self.assertEqual(self.authorize(), auth | {"duplicate": True, "applied": None})
        self.assertEqual(s.handoff(**self.identity), before)
        self.assertEqual(s.view_right("ticket")["right"], self.transfer["right"])
        self.assertEqual(s.booking("view", "reservation"), self.original["reservation"])

    def test_expired_and_mismatched_presentation_are_atomic(self):
        self.reissue()
        self.refused("ADMISSION_REQUIRED", self.consume, "early")
        self.authorize()["authorization"]["expires_ms"] = 0
        for field, value, code in (
            ("gate_role", "east", "GATE_UNKNOWN"),
            ("request", "44" * 32, "ADMISSION_REQUEST_MISMATCH"),
            ("holder_role", "seller", "NOT_HOLDER"),
            ("right_version", 1, "STALE_VERSION"),
            ("credential_id", "other", "CREDENTIAL_STALE"),
            ("admission_id", "other", "ADMISSION_BINDING_CONFLICT"),
            ("expires_ms", 1100001, "ADMISSION_WINDOW"),
        ):
            with self.subTest(field=field):
                self.refused(code, self.consume, field, **{field: value})
        self.session.set_admission_clock(1100000)
        self.refused("ADMISSION_EXPIRED", self.consume, "expired")
        self.refused("CLOCK_REGRESSION", self.session.set_admission_clock, 1099999)
        self.refused("ADMISSION_BINDING_CONFLICT", self.authorize, "reuse")
        renewed = dict(admission_id="next", gate_role="south", expires_ms=1220000)
        self.authorize("next", **renewed)
        self.refused("ADMISSION_EXPIRED", self.consume, "expired")
        self.assertEqual(self.consume("valid", **renewed)["right"]["version"], 3)
