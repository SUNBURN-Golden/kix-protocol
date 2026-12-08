"""Replay a settlement-bound purchase, resale transfer and post-transfer partial refund.

Source-informed in-process mock evidence under HOLD_SEMANTIC; no golden writer.
Import helper modules, never their TestCase classes. Diagnostic snapshots are
detached test-harness observations, never published read responses.
"""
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

import test_commerce_entry_resale_order_vectors as ordering
import test_commerce_journey_conformance as journey
import test_commerce_journey_receipts as goldens
from integration_gate.catalogue import load_catalogue
from integration_gate.fsm_host import FsmHost, FsmRejected
from integration_gate.schema import problems
from mock_gates import NON_CLAIMS, _canonical

ROOT = journey.ROOT
REFERENCE = "reference/booking_resale_admission/"
FIXTURE = REFERENCE + "fixtures/commerce_refund_after_resale_transfer_inputs_v1.json"
GOLDEN = ROOT / (REFERENCE + "fixtures/commerce_refund_after_resale_transfer_receipts_v1.json")
SOURCE_PATHS = goldens.SOURCE_PATHS | frozenset({
    REFERENCE + "fixtures/commerce_linked_refund_inputs_v1.json",
    REFERENCE + "fixtures/commerce_temporal_inputs_v1.json",
    REFERENCE + "test_commerce_linked_refund_vectors.py",
    REFERENCE + "test_commerce_entry_resale_order_vectors.py",
    REFERENCE + "test_commerce_journey_receipts.py",
    REFERENCE + "test_commerce_temporal_vectors.py",
    "docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md",
    "docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md",
})

CASE = "refund-after-resale-transfer"
ORDER = (
    ("reservation-clock", "reservation_set_clock"),
    ("show", "reservation_register_show"),
    ("hold", "reservation_hold"),
    ("confirm", "reservation_confirm"),
    ("payment", "reservation_observe_payment"),
    ("initiate", "settlement_initiate"),
    ("settlement-authorize", "settlement_authorize"),
    ("bind", "reservation_bind_settlement"),
    ("capture", "settlement_capture"),
    ("commit", "settlement_commit"),
    ("issue-committed", "reservation_issue"),
    ("resale-clock", "resale_set_clock"),
    ("resale-adopt", "resale_adopt_issued"),
    ("admission-clock", "admission_set_clock"),
    ("admission-adopt", "admission_adopt_issued"),
    ("list", "resale_list_resale"),
    ("resale-payment", "resale_observe_resale_payment"),
    ("transfer", "resale_accept_resale"),
    ("bind-refund", "settlement_bind_refund"),
    ("observe-mock-acceptance", "settlement_observe_mock_cancel_acceptance"),
)
MACHINES = frozenset({"reservation", "settlement", "resale", "admission", "credit"})
FALSE_FLAGS = set(NON_CLAIMS) | set(journey.SETTLEMENT_FINALITY_FLAGS) | {
    "economic_finality_claimed", "chain_issued", "venue_credential_reissued", "offline_admission",
}
_assert_paths = ordering._assert_paths
_check = journey._check
_read = goldens._read


def _check_bodies(bodies):
    for step in ("initiate", "settlement-authorize", "bind", "capture", "commit",
                 "bind-refund", "observe-mock-acceptance"):
        _check(bodies[step]["settlement_id"] == "claim-1", "linked settlement: " + step)
    for step in ("hold", "confirm", "bind", "resale-adopt", "admission-adopt", "list"):
        _check(bodies[step]["reservation_id"] == "reserve-1", "linked reservation: " + step)
    for step in ("confirm", "payment", "issue-committed", "resale-adopt", "admission-adopt"):
        _check(bodies[step]["order_id"] == "order-1", "linked order: " + step)
    for step in ("resale-adopt", "admission-adopt", "list"):
        _check(bodies[step]["right_id"] == "issue-1", "linked right: " + step)
    for step in ("list", "resale-payment", "transfer"):
        _check(bodies[step]["listing_id"] == "list-1", "linked listing: " + step)
    _assert_paths(bodies, {
        "issue-committed.issuance_id": "issue-1",
        "hold.buyer_role": "buyer-1",
        "list.seller_role": "buyer-1",
        "list.recipient_role": "buyer-2",
        "list.version": 1,
        "resale-payment.buyer_role": "buyer-2",
        "resale-payment.payment_ref": "cd" * 32,
        "transfer.transfer_id": "transfer-1",
        "bind-refund.refund_id": "refund-1",
        "bind-refund.beneficiary_role": "buyer-1",
        "show.primary_price": 10001,
        "confirm.amount": 10001,
        "payment.amount": 10001,
        "initiate.gross": 10001,
        "commit.gross": 10001,
        "commit.amount": 10001,
        "list.amount": 10001,
        "resale-payment.amount": 10001,
        "bind-refund.amount": 4000,
        "observe-mock-acceptance.amount": 1500,
    })
    for adopt_step in ("resale-adopt", "admission-adopt"):
        adopt = bodies[adopt_step]
        for setup, fields in (
            ("show", ("show_id", "capacity", "primary_price", "organizer_role", "platform_bps",
                      "organizer_bps", "resale_allowed", "resale_cap", "gate_roles")),
            ("hold", ("show_id", "slot", "buyer_role", "expires_ms")),
            ("confirm", ("amount", "quote_ref")),
            ("payment", ("payment_ref",)),
        ):
            _assert_paths(adopt, {field: bodies[setup][field] for field in fields})


def _validate(fixture):
    catalogue = load_catalogue(ROOT)
    _assert_paths(fixture, {
        "fixture_version": 1,
        "domain": catalogue.fsm_domain,
        "provenance": "OFFLINE_CONFORMANCE_FIXTURE_ONLY",
        "semantic_consumer_status": "HOLD_SEMANTIC",
    })
    _check([case["id"] for case in fixture["cases"]] == [CASE], "case order")
    case, = fixture["cases"]
    _check(tuple((s["id"], s["action"]) for s in case["steps"]) == ORDER, "step/action order")
    _check(not any("expect_error" in s for s in case["steps"]), "unexpected refusal step")
    _check(not any(s["action"] in ("admission_authorize_admission", "admission_consume")
                   for s in case["steps"]), "admission authorize/consume out of scope")
    keys, op_ids = set(), set()
    for step in case["steps"]:
        _check(set(step) == {"id", "action", "actor", "operationId", "body", "expect"},
               "step fields: " + step["id"])
        action, body = step["action"], step["body"]
        _check(action in catalogue.fsm_names, "unpublished action")
        spec = catalogue.fsm["commands"][action]
        _check(not problems(body, spec["schema"]), "command schema: " + step["id"])
        _check(spec["subject_field"] in body and "domain" not in body, "subject/domain: " + step["id"])
        _check(isinstance(step["actor"], str) and bool(step["actor"].strip()), "actor: " + step["id"])
        op_id = step["operationId"]
        _check(isinstance(op_id, str) and bool(op_id.strip()) and op_id not in op_ids,
               "fresh operationId: " + step["id"])
        op_ids.add(op_id)
        key = body["idempotency_key"]
        _check(key not in keys and key != op_id, "fresh idempotency key: " + step["id"])
        keys.add(key)
        expect = step["expect"]
        _assert_paths(expect, {"duplicate": False, "applied": spec["op"]})
        journal = expect["journal"]
        _check(len(journal) == len(MACHINES) and {j["machine"] for j in journal} == MACHINES,
               "journal expectation coverage")
        _check(all(type(j["delta"]) is int and j["delta"] in (0, 1) for j in journal),
               "journal delta scalar type")
    _check_bodies({step["id"]: step["body"] for step in case["steps"]})
    return case


def _snapshot(host, accepted):
    snapshot = ordering._snapshot(host, accepted)
    if "settlement_initiate" in accepted:
        snapshot["views"]["settlement"] = copy.deepcopy(host.machines["settlement"].view("claim-1"))
    if "admission_adopt_issued" in accepted:
        snapshot["views"]["holder_presentation"] = copy.deepcopy(
            host.machines["admission"].view_credential("issue-1", version=2, holder_role="buyer-2")
        )
    return snapshot


def _drive(case):
    host = FsmHost()
    accepted = set()
    before = _snapshot(host, accepted)
    outcomes = []
    for index, step in enumerate(case["steps"]):
        name, action = step["id"], step["action"]
        outcome = dict(id=name, action=action, input_ref=f"{FIXTURE}#/cases/0/steps/{index}/body")
        try:
            receipt = host.call(action, copy.deepcopy(step["body"]))
        except FsmRejected as exc:
            raise AssertionError(f"unexpected refusal at {name}: {exc.code}") from exc
        expect = step["expect"]
        _assert_paths(receipt, {"duplicate": expect["duplicate"], "applied": expect["applied"],
                                **expect["paths"]})
        outcome["receipt"] = copy.deepcopy(receipt)
        accepted.add(action)
        after = _snapshot(host, accepted)
        for entry in expect["journal"]:
            machine, delta = entry["machine"], entry["delta"]
            previous, current = before["machines"][machine], after["machines"][machine]
            count = len(previous["journal"])
            _check(len(current["journal"]) == count + delta, f"journal delta: {name}/{machine}")
            _check(_canonical(current["journal"][:count]) == _canonical(previous["journal"]),
                   f"journal prefix changed: {name}/{machine}")
            if delta == 0:
                _check(_canonical(previous) == _canonical(current), f"machine changed: {name}/{machine}")
        for node in journey._walk([outcome["receipt"], after["views"]]):
            for flag in FALSE_FLAGS & node.keys():
                _check(node[flag] is False, "authority flag: " + flag)
        outcome["diagnostic_snapshot"] = after
        outcomes.append(outcome)
        before = after
    _assert_paths(before["views"], case["final_expect"]["views"])
    return outcomes


def _observe(fixture_raw, fixture_pin, sources):
    fixture = goldens._decode(fixture_raw)
    _check(_canonical(fixture).encode("utf-8") == fixture_raw, "canonical input bytes differ")
    case = _validate(fixture)
    return dict(
        record_schema_version="kix-commerce-refund-after-resale-transfer-receipts/1",
        record_kind="IN_PROCESS_MOCK_RECEIPT_VECTORS",
        normative=False,
        semantic_consumer_status="HOLD_SEMANTIC",
        fixture=fixture_pin,
        sources=sources,
        cases=[dict(id=case["id"], steps=_drive(case))],
    )


def compare_receipts(raw, read=_read):
    expected = goldens._decode(raw)
    fixture_raw = read(FIXTURE)
    fixture_pin = goldens._pin(FIXTURE, fixture_raw)
    sources = [goldens._pin(path, read(path)) for path in sorted(SOURCE_PATHS)]
    _check(expected["fixture"] == fixture_pin, "fixture pin drift")
    _check(expected["sources"] == sources, "source pin drift/set/order")
    observed = _observe(fixture_raw, fixture_pin, sources)
    _check(_canonical(observed).encode("utf-8") == raw, "complete canonical receipt bytes differ")
    return observed


class CommerceRefundAfterResaleTransferVectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = GOLDEN.read_bytes()
        cls.fixture = goldens._decode(_read(FIXTURE))

    def test_complete_output_bytes_and_references(self):
        case, = compare_receipts(self.raw)["cases"]
        self.assertEqual(case["id"], CASE)
        self.assertEqual(len(case["steps"]), 20)
        for index, (step, outcome) in enumerate(zip(self.fixture["cases"][0]["steps"],
                                                    case["steps"], strict=True)):
            with self.subTest(step=step["id"]):
                path, pointer = outcome["input_ref"].split("#")
                self.assertEqual(path, FIXTURE)
                self.assertEqual(pointer, f"/cases/0/steps/{index}/body")
                resolved = self.fixture
                for segment in pointer[1:].split("/"):
                    resolved = resolved[int(segment)] if isinstance(resolved, list) else resolved[segment]
                self.assertEqual(_canonical(resolved), _canonical(step["body"]))
                self.assertEqual(set(outcome), {"id", "action", "input_ref", "receipt", "diagnostic_snapshot"})
                self.assertEqual(set(outcome["diagnostic_snapshot"]["machines"]), MACHINES)

    def test_resale_transfer_and_post_transfer_partial_refund_isolation(self):
        outcomes = {step["id"]: step for step in _drive(_validate(self.fixture))}
        snapshots = {name: step["diagnostic_snapshot"] for name, step in outcomes.items()}

        # Payment, settlement commit and issuance stay separate facts.
        _assert_paths(outcomes["payment"]["receipt"], {
            "reservation.phase": "PAYMENT_NOTED",
            "reservation.settlement_id": None,
            "reservation.payment_ref": "ab" * 32,
            "reservation.right": None,
        })
        self.assertNotIn("settlement", snapshots["payment"]["views"])
        _assert_paths(snapshots["commit"]["views"], {
            "reservation.phase": "PAYMENT_NOTED",
            "reservation.settlement_id": "claim-1",
            "reservation.settlement_gate": "BOUND",
            "reservation.right": None,
            "settlement.settlement_id": "claim-1",
            "settlement.phase": "COMMITTED",
            "settlement.claim.confirmed_cash": 10001,
            "settlement.claim.refund_face": 0,
        })
        issued = outcomes["issue-committed"]["receipt"]["reservation"]
        _assert_paths(issued, {
            "phase": "ISSUED",
            "settlement_id": "claim-1",
            "settlement_gate": "MOCK_COMMIT_OBSERVED",
            "mock_settlement_commit_observed": True,
            "right.right_id": "issue-1",
            "right.holder_role": "buyer-1",
            "right.state": "ACTIVE",
            "right.version": 1,
        })

        # Transfer moves resale ownership to buyer-2/v2 while original booking retains buyer-1/v1.
        transferred = snapshots["transfer"]
        _assert_paths(transferred["views"], {
            "resale_right.right.right_id": "issue-1",
            "resale_right.right.holder_role": "buyer-2",
            "resale_right.right.version": 2,
            "resale_right.right.state": "ACTIVE",
            "resale_right.right.listing_id": None,
            "resale_right.right.last_payment": "cd" * 32,
            "listing.listing_id": "list-1",
            "listing.phase": "TRANSFERRED",
            "listing.transfer_id": "transfer-1",
            "listing.ownership_transferred": True,
            "reservation.buyer_role": "buyer-1",
            "reservation.right.holder_role": "buyer-1",
            "reservation.right.version": 1,
            "reservation.payment_ref": "ab" * 32,
            "credential.phase": "ELIGIBLE",
            "credential.holder_role": "buyer-1",
            "credential.version": 1,
            "credential.admission_id": None,
            "credential.consume_id": None,
            "credential.venue_credential_reissued": False,
        })

        bound = snapshots["bind-refund"]
        accepted = snapshots["observe-mock-acceptance"]
        # Both refund writes append only the settlement journal and leave all other machines unchanged.
        for prev, curr, op, expected_amount in (
            (transferred, bound, "bind_refund", 4000),
            (bound, accepted, "observe_mock_cancel_acceptance", 1500),
        ):
            for machine in MACHINES - {"settlement"}:
                self.assertEqual(_canonical(curr["machines"][machine]), _canonical(prev["machines"][machine]),
                                 f"{op} mutated {machine}")
            prev_journal = prev["machines"]["settlement"]["journal"]
            curr_journal = curr["machines"]["settlement"]["journal"]
            self.assertEqual(curr_journal[:-1], prev_journal)
            _assert_paths(curr_journal[-1], {
                "op": op, "settlement_id": "claim-1", "body.amount": expected_amount,
            })

        # Settlement refund balances advance while ownership stays with buyer-2 (refund does not return ownership).
        for snapshot, accepted_amount, outstanding, adjustment in (
            (bound, 0, 4000, 0),
            (accepted, 1500, 2500, 1500),
        ):
            _assert_paths(snapshot["views"], {
                "settlement.settlement_id": "claim-1",
                "settlement.phase": "COMMITTED",
                "settlement.external_return_closed": False,
                "settlement.right_cancelled": False,
                "settlement.claim.claim_id": "claim-1",
                "settlement.claim.confirmed_cash": 10001,
                "settlement.claim.refund_face": 4000,
                "settlement.claim.refund_beneficiary": "buyer-1",
                "settlement.claim.refund_bearer_policy": "REQUESTER",
                "settlement.claim.refund_accepted": accepted_amount,
                "settlement.claim.refund_outstanding": outstanding,
                "settlement.claim.pg_adjustment_outstanding": adjustment,
                "settlement.claim.external_return_closed": False,
                "settlement.claim.right_cancelled": False,
                "reservation.buyer_role": "buyer-1",
                "reservation.right": issued["right"],
                "resale_right.right.holder_role": "buyer-2",
                "resale_right.right.version": 2,
                "resale_right.right.state": "ACTIVE",
                "credential.phase": "ELIGIBLE",
                "credential.admission_id": None,
                "credential.consume_id": None,
            })
        bound_settlement = bound["views"]["settlement"]
        self.assertEqual(_canonical(accepted["views"]["settlement"]), _canonical(dict(
            bound_settlement,
            accepted_entries=bound_settlement["accepted_entries"] + 1,
            claim=dict(
                bound_settlement["claim"],
                refund_accepted=1500,
                refund_outstanding=2500,
                pg_adjustment_outstanding=1500,
            ),
        )))
        # Admission-during-refund is not exercised or decided here: zero authorize/consume entries exist.
        for machine in ("admission", "reservation"):
            ops = [entry["op"] for entry in accepted["machines"][machine]["journal"]]
            self.assertNotIn("authorize_admission", ops)
            self.assertNotIn("consume", ops)
        self.assertEqual(accepted["machines"]["credit"]["journal"], [])

    def test_crossed_input_and_changed_receipt_do_not_compare(self):
        for field in ("input_ref", "refund_accepted", "ownership_returned"):
            document = goldens._decode(self.raw)
            steps = {step["id"]: step for step in document["cases"][0]["steps"]}
            target = steps["observe-mock-acceptance"]
            if field == "input_ref":
                target["input_ref"] = steps["bind-refund"]["input_ref"]
            elif field == "refund_accepted":
                target["receipt"]["settlement"]["claim"]["refund_accepted"] = 1501
            else:
                target["diagnostic_snapshot"]["views"]["resale_right"]["right"]["holder_role"] = "buyer-1"
            with self.subTest(field=field), self.assertRaisesRegex(AssertionError, "canonical receipt bytes differ"):
                compare_receipts(_canonical(document).encode("utf-8"))

    def test_fixture_rejects_crossed_settlement_and_malformed_command(self):
        for field, value, diagnostic in (("settlement_id", "other-claim", "linked settlement"),
                                         ("amount", True, "command schema")):
            fixture = copy.deepcopy(self.fixture)
            step = next(s for s in fixture["cases"][0]["steps"] if s["id"] == "observe-mock-acceptance")
            step["body"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(AssertionError, diagnostic):
                _validate(fixture)

    def test_unpublished_reads_stay_absent_from_write_catalogue(self):
        catalogue, host = load_catalogue(ROOT), FsmHost()
        self.assertEqual(len(journey.READ_MODEL_QUERY_NAMES), 13)
        for name in journey.READ_MODEL_QUERY_NAMES:
            self.assertNotIn(name, catalogue.core_names + catalogue.fsm_names)
            self.assertNotIn(name, host._commands)


if __name__ == "__main__":
    unittest.main()
