"""Ownership guard regressions for the combined direct reservation admission path.

Gap addressed (ADR-0004 §5, contract §11.4 preamble): the existing
``test_admission_fsm.py`` regressions cover the AdmissionMachine presentation
path, and ``test_reservation_fsm.py`` covers the standalone §9 machine. No
existing regression covered a direct ``ReservationMachine.authorize_admission``
/ ``consume`` on the product composition after the same-graph resale machine
adopted, listed or transferred the right. These tests pin the guarded
composition's contract predicates through public commands and observable state:

- after a transfer the original purchaser's direct authorize/consume is
  ``STALE_VERSION`` and produces no new effect;
- a live listing on an adopted right is ``LISTING_LOCKED``;
- an unconfirmable bound ownership source fails closed;
- a rejected command leaves right, inventory, authorization and consume records
  unchanged, and its key replays the original refusal;
- the first-result lookup of an accepted command stays immutable without new
  effects even after ownership moves;
- unadopted original issuance and adopted-but-fresh issuance keep the existing
  admission behavior, including reconcile/restore parity.

In-memory mock evidence only. Nothing here is a venue scan, a credential
reissue, production admission routing or chain finality.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from guarded_reservation import GuardedReservationMachine
from reservation_fsm import ReservationError
from resale_fsm import ResaleError, ResaleMachine
from ticket_operations_fixture import load_fixture

CLOCK_MS = 1_000_000
OFFER_EXPIRES_MS = 1_900_000
ADMISSION_EXPIRES_MS = 1_100_000
PAYMENT_REF = "a1" * 32
RESALE_PAYMENT_REF = "c3" * 32
REQUEST = "11" * 32
SHOW_FIELDS = {
    "organizer_role": "organizer-1",
    "capacity": 4,
    "gate_roles": ["gate-1", "gate-2"],
    "primary_price": 12000,
    "resale_cap": 15000,
    "resale_allowed": True,
    "organizer_bps": 100,
    "platform_bps": 100,
}


def _snapshot(*machines):
    return tuple(
        (machine.canonical_state(), machine.state_digest(), machine.export_journal())
        for machine in machines
    )


def _issued_graph(*, adopt=True, ownership="resale"):
    """One issued right on a guarded reservation desk plus a same-graph resale.

    ``ownership`` selects the bound source: the resale machine (default), an
    explicit test source, or None to leave the desk unbound.
    """
    tickets = GuardedReservationMachine()
    tickets.set_clock("clock", idempotency_key="k-clock", now_ms=CLOCK_MS)
    tickets.register_show("show-1", idempotency_key="k-show", **SHOW_FIELDS)
    tickets.hold(
        "reserve-1", idempotency_key="k-hold", show_id="show-1", slot=0,
        buyer_role="buyer-1", expires_ms=OFFER_EXPIRES_MS,
    )
    tickets.confirm(
        "order-1", idempotency_key="k-order", reservation_id="reserve-1",
        amount=12000, quote_ref="quote-1",
    )
    tickets.observe_payment(
        "order-1", idempotency_key="k-payment", payment_ref=PAYMENT_REF, amount=12000,
    )
    tickets.issue("issue-1", idempotency_key="k-issue", order_id="order-1")
    resale = ResaleMachine(ticket_source=tickets)
    resale.set_clock("clock", idempotency_key="k-resale-clock", now_ms=CLOCK_MS)
    if adopt:
        resale.adopt_issued(
            "issue-1", idempotency_key="k-adopt", show_id="show-1",
            reservation_id="reserve-1", slot=0, buyer_role="buyer-1",
            expires_ms=OFFER_EXPIRES_MS, order_id="order-1", amount=12000,
            quote_ref="quote-1", payment_ref=PAYMENT_REF, **SHOW_FIELDS,
        )
    if ownership == "resale":
        tickets.bind_ownership_source(resale)
    elif ownership is not None:
        tickets.bind_ownership_source(ownership)
    return tickets, resale


def _list(resale):
    resale.list_resale(
        "list-1", idempotency_key="k-list", right_id="issue-1", version=1,
        seller_role="buyer-1", recipient_role="buyer-2", amount=12000,
        expires_ms=OFFER_EXPIRES_MS, reservation_id="reserve-1",
    )


def _transfer(resale):
    _list(resale)
    resale.observe_resale_payment(
        "list-1", idempotency_key="k-resale-payment", payment_ref=RESALE_PAYMENT_REF,
        amount=12000, buyer_role="buyer-2",
    )
    resale.accept_resale("transfer-1", idempotency_key="k-accept", listing_id="list-1")


def _authorize(tickets, *, admission_id="admit-1", key="k-admit", gate_role="gate-1"):
    return tickets.authorize_admission(
        admission_id, idempotency_key=key, right_id="issue-1", version=1,
        holder_role="buyer-1", gate_role=gate_role, request=REQUEST,
        expires_ms=ADMISSION_EXPIRES_MS,
    )


def _consume(tickets, *, consume_id="consume-1", key="k-consume", gate_role="gate-1"):
    return tickets.consume(
        consume_id, idempotency_key=key, right_id="issue-1", version=1,
        gate_role=gate_role, request=REQUEST,
    )


class _OfflineSource:
    def view_right(self, right_id):
        raise RuntimeError("synthetic ownership source outage")


class _ValueSource:
    def __init__(self, value):
        self._value = value

    def view_right(self, right_id):
        return self._value


class _CodedSource:
    def view_right(self, right_id):
        raise ResaleError("UNKNOWN_LISTING")


class GuardedReservationTests(unittest.TestCase):
    def test_direct_authorize_after_transfer_is_stale(self):
        tickets, resale = _issued_graph()
        _transfer(resale)
        before = _snapshot(tickets, resale)
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets)
        self.assertEqual(caught.exception.code, "STALE_VERSION")
        self.assertEqual(_snapshot(tickets, resale), before)
        # A fresh command key is refused too; the refusal is not key-specific.
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets, admission_id="admit-2", key="k-admit-2")
        self.assertEqual(caught.exception.code, "STALE_VERSION")
        self.assertEqual(_snapshot(tickets, resale), before)
        view = tickets.view("reserve-1")
        self.assertEqual(view["phase"], "ISSUED")
        self.assertIsNone(view["admission_id"])
        self.assertEqual(view["right"]["version"], 1)
        self.assertEqual(view["right"]["holder_role"], "buyer-1")
        # The transfer fact and the original issuance record both stay readable.
        moved = resale.view_right("issue-1")["right"]
        self.assertEqual((moved["holder_role"], moved["version"]), ("buyer-2", 2))

    def test_direct_consume_after_transfer_is_stale(self):
        tickets, resale = _issued_graph()
        _transfer(resale)
        before = _snapshot(tickets, resale)
        with self.assertRaises(ReservationError) as caught:
            _consume(tickets)
        self.assertEqual(caught.exception.code, "STALE_VERSION")
        self.assertEqual(_snapshot(tickets, resale), before)
        with self.assertRaises(ReservationError) as caught:
            _consume(tickets, consume_id="consume-2", key="k-consume-2")
        self.assertEqual(caught.exception.code, "STALE_VERSION")
        self.assertEqual(_snapshot(tickets, resale), before)
        view = tickets.view("reserve-1")
        self.assertEqual(view["phase"], "ISSUED")
        self.assertIsNone(view["consume_id"])
        self.assertEqual(view["right"]["state"], "ACTIVE")
        self.assertEqual(
            sum(entry["op"] == "consume" for entry in tickets.export_journal()), 0,
        )

    def test_active_listing_blocks_direct_authorization(self):
        tickets, resale = _issued_graph()
        _list(resale)
        before = _snapshot(tickets, resale)
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets)
        self.assertEqual(caught.exception.code, "LISTING_LOCKED")
        with self.assertRaises(ReservationError) as caught:
            _consume(tickets)
        self.assertEqual(caught.exception.code, "LISTING_LOCKED")
        self.assertEqual(_snapshot(tickets, resale), before)
        # The guard tracks current ownership: cancelling the listing restores
        # the existing original-issuance admission without a second transfer.
        resale.cancel_listing("list-1", idempotency_key="k-cancel", seller_role="buyer-1")
        # The refused key keeps its original refusal (§9.4); a new effect needs
        # a new key even though the bound state changed.
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets)
        self.assertEqual(caught.exception.code, "LISTING_LOCKED")
        receipt = _authorize(tickets, admission_id="admit-2", key="k-admit-2")
        self.assertEqual(receipt["applied"], "authorize_admission")
        self.assertEqual(tickets.view("reserve-1")["phase"], "ADMISSION_AUTHORIZED")

    def test_unavailable_bound_ownership_fails_closed(self):
        for label, source, code in (
            ("offline", _OfflineSource(), "OWNERSHIP_SOURCE_UNAVAILABLE"),
            ("non-dict", _ValueSource(None), "OWNERSHIP_SOURCE_UNAVAILABLE"),
            ("missing-right", _ValueSource({"ticket": {}}), "OWNERSHIP_SOURCE_UNAVAILABLE"),
            ("coded", _CodedSource(), "UNKNOWN_LISTING"),
        ):
            with self.subTest(source=label):
                tickets, resale = _issued_graph(ownership=source)
                before = _snapshot(tickets, resale)
                with self.assertRaises(ReservationError) as caught:
                    _authorize(tickets)
                self.assertEqual(caught.exception.code, code)
                with self.assertRaises(ReservationError) as caught:
                    _consume(tickets)
                self.assertEqual(caught.exception.code, code)
                self.assertEqual(_snapshot(tickets, resale), before)
                self.assertEqual(tickets.view("reserve-1")["phase"], "ISSUED")

    def test_malformed_ownership_blocks_new_effects(self):
        valid = {
            "right_id": "issue-1", "state": "ACTIVE", "version": 1,
            "holder_role": "buyer-1", "listing_id": None,
        }
        for label, malformed in (
            ("missing identity and listing", {
                "state": "ACTIVE", "version": 1, "holder_role": "buyer-1",
            }),
            ("missing identity", {k: v for k, v in valid.items() if k != "right_id"}),
            ("another right", dict(valid, right_id="issue-2")),
            ("missing listing", {k: v for k, v in valid.items() if k != "listing_id"}),
            ("invalid listing", dict(valid, listing_id=False)),
            ("empty listing", dict(valid, listing_id="")),
            ("missing version", {k: v for k, v in valid.items() if k != "version"}),
            ("boolean version", dict(valid, version=True)),
            ("float version", dict(valid, version=1.0)),
            ("string version", dict(valid, version="1")),
            ("negative version", dict(valid, version=-1)),
            ("invalid state", dict(valid, state=None)),
            ("unknown state", dict(valid, state="UNRECOGNIZED")),
            ("invalid holder", dict(valid, holder_role=None)),
        ):
            with self.subTest(source=label):
                response = {"right": malformed}
                tickets, resale = _issued_graph(ownership=_ValueSource(response))
                before = _snapshot(tickets, resale)
                with self.assertRaises(ReservationError) as caught:
                    _authorize(tickets)
                self.assertEqual(caught.exception.code, "OWNERSHIP_SOURCE_UNAVAILABLE")
                self.assertEqual(_snapshot(tickets, resale), before)

                # Recover the source for one new authorization. If it breaks
                # again, the receipt stays readable but consumption must fail.
                response["right"] = valid
                first = _authorize(tickets, key="k-valid")
                self.assertEqual(first["applied"], "authorize_admission")
                response["right"] = malformed
                before = _snapshot(tickets, resale)
                self.assertEqual(
                    _authorize(tickets, key="k-valid"), first | {"duplicate": True, "applied": None},
                )
                with self.assertRaises(ReservationError) as caught:
                    _consume(tickets)
                self.assertEqual(caught.exception.code, "OWNERSHIP_SOURCE_UNAVAILABLE")
                self.assertEqual(_snapshot(tickets, resale), before)

    def test_ticket_operations_session_guards_direct_admission_after_transfer(self):
        session = load_fixture(Path(__file__).parent / "fixtures/ticket_operations_session.json")
        tickets, resale = session.booking._machine, session.resale._machine
        _transfer(resale)
        moved = session.resale.view_right("issue-1")["right"]
        self.assertEqual((moved["holder_role"], moved["version"]), ("buyer-2", 2))
        before = _snapshot(tickets, resale)
        for command in (_authorize, _consume):
            with self.subTest(command=command.__name__):
                with self.assertRaises(ReservationError) as caught:
                    command(tickets, gate_role="gate-a")
                self.assertEqual(caught.exception.code, "STALE_VERSION")
                self.assertEqual(_snapshot(tickets, resale), before)

    def test_unadopted_original_issuance_admission_is_preserved(self):
        tickets, resale = _issued_graph(adopt=False)
        authorized = _authorize(tickets)
        self.assertEqual(authorized["applied"], "authorize_admission")
        self.assertEqual(authorized["reservation"]["phase"], "ADMISSION_AUTHORIZED")
        consumed = _consume(tickets)
        self.assertEqual(consumed["applied"], "consume")
        self.assertEqual(consumed["evidence"]["decision"], "CONSUMED_ONCE")
        self.assertEqual(consumed["evidence"]["version_after"], 2)
        self.assertEqual(tickets.view("reserve-1")["phase"], "CONSUMED")
        self.assertEqual(len(tickets.export_journal()), 8)

    def test_adopted_fresh_original_issuance_admission_is_preserved(self):
        tickets, resale = _issued_graph()
        before = _snapshot(resale)
        authorized = _authorize(tickets)
        self.assertEqual(authorized["applied"], "authorize_admission")
        consumed = _consume(tickets)
        self.assertEqual(consumed["evidence"]["decision"], "CONSUMED_ONCE")
        self.assertEqual(tickets.view("reserve-1")["phase"], "CONSUMED")
        # The ownership source is read only: admission effects do not write it.
        self.assertEqual(_snapshot(resale), before)

    def test_rejected_key_replays_original_error_without_new_effect(self):
        tickets, resale = _issued_graph()
        _transfer(resale)
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets)
        self.assertEqual(caught.exception.code, "STALE_VERSION")
        before = _snapshot(tickets, resale)
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets)
        self.assertEqual(caught.exception.code, "STALE_VERSION")
        self.assertEqual(_snapshot(tickets, resale), before)
        with self.assertRaises(ReservationError) as caught:
            tickets.authorize_admission(
                "admit-other", idempotency_key="k-admit", right_id="issue-1",
                version=1, holder_role="buyer-1", gate_role="gate-1",
                request=REQUEST, expires_ms=ADMISSION_EXPIRES_MS,
            )
        self.assertEqual(caught.exception.code, "IDEMPOTENCY_CONFLICT")
        self.assertEqual(_snapshot(tickets, resale), before)

    def test_first_result_replay_survives_ownership_change(self):
        tickets, resale = _issued_graph()
        first = _authorize(tickets)
        # Let the authorization expire, then open a listing on the same right.
        tickets.set_clock("clock", idempotency_key="k-clock-2", now_ms=1_200_000)
        resale.set_clock("clock", idempotency_key="k-resale-clock-2", now_ms=1_200_000)
        _list(resale)
        before = _snapshot(tickets, resale)
        replayed = _authorize(tickets)
        self.assertIs(replayed["duplicate"], True)
        self.assertIsNone(replayed["applied"])
        self.assertEqual(
            {k: v for k, v in replayed.items() if k not in ("duplicate", "applied")},
            {k: v for k, v in first.items() if k not in ("duplicate", "applied")},
        )
        self.assertEqual(_snapshot(tickets, resale), before)
        # A new key still faces the current listing; the replay is not an allow.
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets, admission_id="admit-2", key="k-admit-2")
        self.assertEqual(caught.exception.code, "LISTING_LOCKED")
        self.assertEqual(_snapshot(tickets, resale), before)

    def test_bind_ownership_source_connects_once(self):
        tickets, resale = _issued_graph()
        with self.assertRaises(ReservationError) as caught:
            tickets.bind_ownership_source(resale)
        self.assertEqual(caught.exception.code, "ILLEGAL_TRANSITION")
        with self.assertRaises(ReservationError) as caught:
            tickets.bind_ownership_source(None)
        self.assertEqual(caught.exception.code, "ILLEGAL_TRANSITION")
        with self.assertRaises(ReservationError) as caught:
            tickets.bind_ownership_source(_OfflineSource())
        self.assertEqual(caught.exception.code, "ILLEGAL_TRANSITION")
        # The first binding stays in force: the transfer still guards the desk.
        _transfer(resale)
        with self.assertRaises(ReservationError) as caught:
            _authorize(tickets)
        self.assertEqual(caught.exception.code, "STALE_VERSION")

    def test_unbound_machine_keeps_standalone_behavior(self):
        # Characterization: the guard is activated by binding. An unbound desk
        # keeps the standalone §9 behavior used by the historical contract
        # tests and by restore; the product compositions always bind.
        tickets, resale = _issued_graph(ownership=None)
        _transfer(resale)
        receipt = _authorize(tickets)
        self.assertEqual(receipt["applied"], "authorize_admission")
        consumed = _consume(tickets)
        self.assertEqual(consumed["evidence"]["decision"], "CONSUMED_ONCE")

    def test_reconcile_and_restore_match_the_accepted_journal(self):
        tickets, resale = _issued_graph()
        _authorize(tickets)
        _consume(tickets)
        reconciled = tickets.reconcile("reserve-1", idempotency_key="k-reconcile")
        self.assertIs(reconciled["matched"], True)
        self.assertEqual(reconciled["state_digest"], tickets.state_digest())
        restored = GuardedReservationMachine.restore(tickets.export_journal())
        self.assertEqual(restored.canonical_state(), tickets.canonical_state())
        self.assertEqual(restored.export_journal(), tickets.export_journal())


if __name__ == "__main__":
    unittest.main()
