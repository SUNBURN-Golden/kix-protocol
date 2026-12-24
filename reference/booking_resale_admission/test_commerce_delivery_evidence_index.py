"""Check the offline links to caller observations and producer evidence."""

from collections import Counter
from copy import deepcopy
import json
import unittest

from test_commerce_companion_evidence_index import (
    BUYER_HOLD_RECOVERY, COMPETING_RESALE_BUYER, _check_replay_location, _resolve, _same,
    LISTING_LOSS, _validate_buyer_hold_branch, _validate_listing_branch,
)
from test_commerce_journey_receipts import _decode, _pin, _read


INDEX = "docs/status/COMMERCE_DELIVERY_EVIDENCE_INDEX_V1.json"
BINDING = "docs/status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json"
VECTORS = "sdk/conformance/vectors/commerce-fixture-tuple.vectors.json"
GRANTS = "sdk/conformance/vectors/producer-grant-selection.vectors.json"
FIXTURE_DIR = "reference/booking_resale_admission/fixtures"
ADMISSION = f"{FIXTURE_DIR}/commerce_admission_lost_reply_v1.json"
REFUSAL = f"{FIXTURE_DIR}/commerce_withheld_resale_refusal_v1.json"
REFUND = f"{FIXTURE_DIR}/commerce_refund_acceptance_lost_reply_v1.json"
RESALE_COMMIT = f"{FIXTURE_DIR}/commerce_resale_commit_lost_reply_v1.json"

# Companion loss/recovery index. It is non-normative and copies only
# already-published read bindings, fixture bytes and receipts.
LOSS_INDEX = "docs/status/COMMERCE_LOSS_RECOVERY_INDEX_V1.json"
READ_BINDINGS = "docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json"
INITIAL_HOLD = f"{FIXTURE_DIR}/commerce_initial_hold_loss_v1.json"
RESALE_PAYMENT = f"{FIXTURE_DIR}/commerce_resale_payment_recovery_v1.json"
LOST_DELISTING = f"{FIXTURE_DIR}/commerce_lost_delisting_receipt_v1.json"
JOURNEY_RECEIPTS = f"{FIXTURE_DIR}/commerce_journey_receipts_v1.json"
PAYMENT_INPUTS = f"{FIXTURE_DIR}/commerce_payment_ref_scope_inputs_v1.json"
PAYMENT_RECEIPTS = f"{FIXTURE_DIR}/commerce_payment_ref_scope_receipts_v1.json"
ORDER_INPUTS = f"{FIXTURE_DIR}/commerce_entry_resale_order_inputs_v1.json"
ORDER_RECEIPTS = f"{FIXTURE_DIR}/commerce_entry_resale_order_receipts_v1.json"
REPLAY_PATH = "integration_gate/test_offline_limits.py"
RECOVERY_BINDING_REF = f"{READ_BINDINGS}#/bindings/15"
RECOVERY_BINDING_KEY = {
    "manifest_sha256": "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe",
    "method": "POST",
    "path": "/x-kix-contract-only/read/get_operation_recovery",
    "query": "get_operation_recovery",
}
LOSS_SOURCES = (
    INITIAL_HOLD, RESALE_PAYMENT, LOST_DELISTING, BUYER_HOLD_RECOVERY, LISTING_LOSS, COMPETING_RESALE_BUYER,
    f"{FIXTURE_DIR}/commerce_resale_buyer_release_inputs_v1.json",
    f"{FIXTURE_DIR}/commerce_resale_buyer_release_receipts_v1.json",
    JOURNEY_RECEIPTS, PAYMENT_INPUTS, PAYMENT_RECEIPTS,
    ORDER_INPUTS, ORDER_RECEIPTS, VECTORS, READ_BINDINGS,
)
# Ordered coverage: initial hold, resale payment recovery, lost delisting, buyer hold, listing.
LOSS_ENTRIES = (
    {
        "fixture_path": INITIAL_HOLD,
        "schema": "kix-commerce-initial-hold-loss/1",
        "fixture_case_id": None,
        "source_vector_id": "booking-resale/reserve-A",
        "replay": {
            "path": REPLAY_PATH,
            "symbol": "CommerceGateDispatchTests.test_initial_hold_loss",
        },
        "receipt": f"{JOURNEY_RECEIPTS}#/steps/2/receipt",
        "bound": False,
    },
    {
        "fixture_path": RESALE_PAYMENT,
        "schema": "kix-commerce-resale-payment-recovery/1",
        "fixture_case_id": "payment-ref-scope",
        "source_vector_id": None,
        "replay": {
            "path": REPLAY_PATH,
            "symbol": "CommerceGateDispatchTests.test_resale_payment_recovery",
        },
        "receipt": f"{PAYMENT_RECEIPTS}#/cases/0/steps/10/receipt",
        "bound": True,
    },
    {
        "fixture_path": LOST_DELISTING,
        "schema": "kix-commerce-lost-delisting-receipt/1",
        "fixture_case_id": "listing-cancel-before-entry",
        "source_vector_id": None,
        "replay": {
            "path": REPLAY_PATH,
            "symbol": "CommerceGateDispatchTests.test_lost_delisting_receipt",
        },
        "receipt": f"{ORDER_RECEIPTS}#/cases/0/steps/12/receipt",
        "bound": True,
    },
    {
        "fixture_path": BUYER_HOLD_RECOVERY,
        "schema": "kix-commerce-buyer-hold-recovery/1",
        "fixture_case_id": "buyer-hold-recovery",
        "source_vector_id": None,
        "replay": {
            "path": REPLAY_PATH,
            "symbol": "CommerceGateDispatchTests.test_buyer_hold_recovery",
        },
        "receipt": f"{COMPETING_RESALE_BUYER}#/steps/1/receipt",
        "bound": True,
    },
    {
        "fixture_path": LISTING_LOSS,
        "schema": "kix-commerce-listing-loss-recovery/1",
        "fixture_case_id": "listing-cancel-before-entry",
        "source_vector_id": None,
        "replay": {
            "path": REPLAY_PATH,
            "symbol": "CommerceGateDispatchTests.test_listing_loss_recovery",
        },
        "receipt": f"{ORDER_RECEIPTS}#/cases/0/steps/8/receipt",
        "bound": True,
    },
)
LOSS_QUALIFICATION = {
    "external_commerce_acceptance": "UNVERIFIED",
    "product_policy": "UNDETERMINED",
    "provider_facts": "UNDETERMINED",
    "legal_and_accounting_effects": "UNDETERMINED",
    "economic_finality": "UNDETERMINED",
}
LOSS_CASE_KEYS = {
    "case_id", "fault_point", "outcome", "follow_up_calls",
    "caller_observation_ref", "producer_evidence_ref", "producer_receipt_ref",
    "request_cut_ref", "request_cut_status", "recover_first_receipt_ref",
    "recovered_receipt_ref", "retry_granted",
}
LOSS_RECOVERY_KEYS = {
    "status", "binding_ref", "binding_key", "profile_revision", "grants",
    "retry_granted", "fallback_ref",
}

# Source identities and positions come from the individual fixture replays.
FIXTURES = {
    f"{FIXTURE_DIR}/commerce_payment_observation_lost_reply_v1.json": (
        "booking-admission/payment-B", 26,
    ),
    f"{FIXTURE_DIR}/commerce_issuance_lost_reply_v1.json": ("booking-admission/issue-B", 28),
    f"{FIXTURE_DIR}/commerce_transfer_lost_reply_v1.json": ("resale-market/market-accept", 63),
    ADMISSION: ("booking-admission/consume-B", 32),
    REFUND: ("booking-refund/observe-mock-acceptance", 49),
    REFUSAL: ("booking-resale/accept-A-before-commit", 18),
    f"{FIXTURE_DIR}/commerce_cancel_lost_reply_v1.json": ("booking-refund/cancel-C", 39),
    RESALE_COMMIT: ("booking-resale/settle-resale-commit", 19),
}
RECEIPT_SOURCES = {
    "source_booking_branch_receipts": f"{FIXTURE_DIR}/commerce_booking_branch_receipts_v1.json",
    "source_journey_receipts": f"{FIXTURE_DIR}/commerce_journey_receipts_v1.json",
    "source_market_receipts": f"{FIXTURE_DIR}/commerce_market_full_receipts_v1.json",
}
PAIRED_LOSSES = {"loss-before-dispatch": "before_dispatch", "loss-after-dispatch": "after_dispatch"}
REFUSAL_CASES = {
    "refusal-delivered": "none",
    "loss-before-dispatch": "before_dispatch",
    "refusal-withheld-after-dispatch": "after_dispatch",
}
NOT_BOUND = {"status": "NOT_BOUND", "vector_id": None}


class CommerceDeliveryEvidenceIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = _decode(_read(INDEX))
        sources = {path: _read(path) for path in (*FIXTURES, VECTORS, BINDING, GRANTS)}
        cls.documents = {path: _decode(raw) for path, raw in sources.items()}
        cls.pins = {path: _pin(path, raw) for path, raw in sources.items()}
        cls.receipt_pins = {path: _pin(path, _read(path)) for path in RECEIPT_SOURCES.values()}

        cls.loss_index = _decode(_read(LOSS_INDEX))
        loss_sources = {path: _read(path) for path in LOSS_SOURCES}
        cls.loss_pins = {path: _pin(path, raw) for path, raw in loss_sources.items()}
        cls.loss_documents = {path: _decode(raw) for path, raw in loss_sources.items()}
        cls.loss_documents[INDEX] = cls.index
        cls.loss_documents[LOSS_INDEX] = cls.loss_index

    def assert_delivery_index(self, index):
        self.assertEqual(set(index), {
            "record_schema_version", "normative", "consumer", "pins", "fixtures",
            "unpublished_reads_ref", "recovery_ref", "loss_recovery_ref",
        })
        self.assertEqual(index["record_schema_version"], "kix-commerce-delivery-evidence-index/1")
        self.assertIs(index["normative"], False)
        self.assertEqual(index["consumer"], "kix-commerce-apps")
        self.assertEqual(index["loss_recovery_ref"], LOSS_INDEX, "loss recovery link")
        self.assertEqual(Counter(pin["path"] for pin in index["pins"]), Counter(self.pins.keys()))
        for pin in index["pins"]:
            self.assertEqual(pin, self.pins[pin["path"]], pin["path"])

        rows = index["fixtures"]
        self.assertEqual(Counter(row["fixture_path"] for row in rows), Counter(FIXTURES.keys()))
        outcomes = Counter()
        for row in rows:
            outcomes.update(self.check_fixture(row, self.documents[row["fixture_path"]]))
        self.assertEqual(outcomes, {"UNKNOWN": 16, "business-reject": 1})

    def check_fixture(self, row, fixture):
        self.assertEqual(set(row), {"fixture_path", "source_vector_id", "source_vector_ref", "cases"})
        path = row["fixture_path"]
        vector_id, position = FIXTURES[path]
        expected_pin = {**self.pins[VECTORS], "id": vector_id}
        if path == ADMISSION:
            del expected_pin["gitBlob"]
        else:
            self.assertEqual(fixture["recovery_lookup"], "NOT_BOUND")
        self.assertEqual(fixture["source_vector"], expected_pin)
        for field, pin in fixture.items():
            if field.startswith("source_") and field.endswith("_receipts"):
                self.assertEqual(pin, self.receipt_pins[RECEIPT_SOURCES[field]], field)

        self.assertEqual(row["source_vector_id"], vector_id)
        self.assertEqual(row["source_vector_ref"], f"{VECTORS}#/vectors/{position}")
        vector = _resolve(self.documents, row["source_vector_ref"])
        self.assertEqual(vector["id"], vector_id)
        envelope = vector["envelope"]

        expected_cases = REFUSAL_CASES if path == REFUSAL else PAIRED_LOSSES
        source_cases = fixture["cases"]
        source_keys = Counter((case["id"], case["fault_point"]) for case in source_cases)
        index_keys = Counter((case["case_id"], case["fault_point"]) for case in row["cases"])
        self.assertEqual(source_keys, Counter(expected_cases.items()), "fixture case coverage")
        self.assertEqual(index_keys, source_keys, "index case coverage")
        cases_by_id = {case["case_id"]: case for case in row["cases"]}
        outcomes = []
        for position, source_case in enumerate(source_cases):
            case_id = source_case["id"]
            case = cases_by_id[case_id]
            self.assertEqual(set(case), {
                "case_id", "fault_point", "caller_observation_ref", "producer_evidence_ref",
            })
            case_ref = f"{path}#/cases/{position}"
            caller_ref = f"{case_ref}/expected_caller" if path == REFUSAL else f"{path}#/expected_caller"
            self.assertEqual(case["caller_observation_ref"], caller_ref, f"{case_id} caller pointer")
            self.assertEqual(case["producer_evidence_ref"], f"{case_ref}/producer_evidence",
                             f"{case_id} producer pointer")
            caller = _resolve(self.documents, case["caller_observation_ref"])
            producer = _resolve(self.documents, case["producer_evidence_ref"])
            self.assertIsInstance(producer, dict, case_id)
            expected_caller = {
                "operationId": envelope["operationId"],
                "idempotency_key": envelope["body"]["idempotency_key"],
                "outcome": "UNKNOWN",
                "receipt": None,
                "attempts": 1,
                "follow_up_calls": 0,
            }
            if case_id == "refusal-delivered":
                expected_caller.update(outcome="business-reject", rejection_code="SETTLEMENT_NOT_COMMITTED")
            self.assertTrue(_same(caller, expected_caller), f"{case_id} caller outcome: {caller!r}")
            outcomes.append(caller["outcome"])
        return outcomes

    def assert_unavailable_bindings(self, index, documents):
        self.assertEqual(index["unpublished_reads_ref"], f"{BINDING}#/readQueries/items")
        self.assertEqual(index["recovery_ref"], f"{GRANTS}#/cases/27")
        reads = _resolve(documents, index["unpublished_reads_ref"])
        self.assertTrue(_same(documents[BINDING]["readQueries"]["count"], 13))
        read_names = Counter(item["name"] for item in reads)
        self.assertEqual(len(read_names), 13, "unique unpublished reads")
        self.assertEqual(len(reads), 13, "unpublished read count")
        for item in reads:
            self.assertEqual(item["status"], "NOT_BOUND", item["name"])

        grant_cases = documents[GRANTS]["cases"]
        read_cases = [case for case in grant_cases if case["request"]["kind"] == "read"]
        self.assertEqual(Counter(case["request"]["name"] for case in read_cases), read_names)
        for case in read_cases:
            self.assertEqual(case["expect"], NOT_BOUND, case["id"])

        recovery = _resolve(documents, index["recovery_ref"])
        matches = [case for case in grant_cases if case["request"]["kind"] == "proposed_recovery"]
        self.assertEqual(len(matches), 1)
        self.assertIs(recovery, matches[0])
        self.assertEqual(recovery["id"], "proposed-uncertain-operation-recovery")
        self.assertEqual(recovery["expect"], NOT_BOUND)

    def assert_loss_recovery_index(self, companion, documents):
        self.assertEqual(set(companion), {
            "record_schema_version", "record_kind", "normative", "consumer",
            "delivery_index_ref", "recovery_status_enum", "qualification",
            "pins", "entries", "non_claims",
        })
        self.assertEqual(companion["record_schema_version"],
                         "kix-commerce-loss-recovery-index/1")
        self.assertEqual(companion["record_kind"], "NON_NORMATIVE_LOSS_RECOVERY_INDEX")
        self.assertIs(companion["normative"], False)
        self.assertEqual(companion["consumer"], "kix-commerce-apps")
        self.assertEqual(companion["delivery_index_ref"], INDEX, "delivery link")
        self.assertEqual(companion["recovery_status_enum"], ["NOT_BOUND", "BOUND"])
        self.assertEqual(companion["qualification"], LOSS_QUALIFICATION)

        self.assertEqual(Counter(pin["path"] for pin in companion["pins"]),
                         Counter(self.loss_pins.keys()))
        self.assertEqual(len(companion["pins"]), len(self.loss_pins))
        for pin in companion["pins"]:
            self.assertEqual(pin, self.loss_pins[pin["path"]], "companion pin " + pin["path"])

        self.assertIsInstance(companion["non_claims"], list)
        self.assertTrue(companion["non_claims"])
        self.assertTrue(all(isinstance(item, str) for item in companion["non_claims"]))

        entries = companion["entries"]
        self.assertEqual(len(entries), len(LOSS_ENTRIES), "loss entry count")
        self.assertEqual(
            Counter(entry["fixture_path"] for entry in entries),
            Counter(spec["fixture_path"] for spec in LOSS_ENTRIES),
            "loss entry coverage",
        )
        self.assertEqual(
            [entry["fixture_path"] for entry in entries],
            [spec["fixture_path"] for spec in LOSS_ENTRIES],
            "loss entry order",
        )
        for entry, spec in zip(entries, LOSS_ENTRIES):
            self.check_loss_entry(entry, spec, documents)

    def check_loss_entry(self, entry, spec, documents):
        self.assertEqual(set(entry), {
            "fixture_path", "fixture_schema_version", "fixture_case_id",
            "source_vector_id", "replay_test", "recovery", "cases",
        })
        path = entry["fixture_path"]
        self.assertEqual(path, spec["fixture_path"])
        self.assertEqual(entry["fixture_schema_version"], spec["schema"])
        self.assertEqual(entry["fixture_case_id"], spec["fixture_case_id"])
        self.assertEqual(entry["source_vector_id"], spec["source_vector_id"])
        _check_replay_location(entry["replay_test"], REPLAY_PATH,
                               "CommerceGateDispatchTests",
                               spec["replay"]["symbol"].split(".")[1],
                               _read)

        fixture = documents[path]
        self.assertEqual(fixture["record_schema_version"], spec["schema"])
        self.assertIs(fixture["normative"], False)
        self.assertEqual(fixture["consumer"], "kix-commerce-apps")

        if spec["bound"]:
            self.assertEqual(fixture["case_id"], spec["fixture_case_id"])
            names = {"input", "outcome", "binding_index"}
            if path == BUYER_HOLD_RECOVERY:
                names.add("competing_buyer")
                self.assertEqual(fixture["sources"], {
                    **documents[COMPETING_RESALE_BUYER]["sources"],
                    "competing_buyer": self.loss_pins[COMPETING_RESALE_BUYER],
                })
            self.assertEqual(set(fixture["sources"]), names)
            for name, pin in fixture["sources"].items():
                self.assertEqual(pin, self.loss_pins[pin["path"]], name)
        else:
            self.assertNotIn("case_id", fixture)
            self.assertNotIn("sources", fixture)
            self.assertEqual(fixture["source_vector"],
                             {**self.loss_pins[VECTORS], "id": spec["source_vector_id"]})
            self.assertEqual(fixture["source_journey_receipts"],
                             self.loss_pins[JOURNEY_RECEIPTS])

        self.check_loss_recovery(entry["recovery"], spec, fixture, documents)

        source_cases = fixture["cases"]
        self.assertEqual([case["id"] for case in source_cases],
                         ["loss-before-dispatch", "loss-after-dispatch"])
        cases = entry["cases"]
        self.assertEqual(len(cases), 2, "loss case count")
        self.assertEqual([case["fault_point"] for case in cases],
                         ["before_dispatch", "after_dispatch"], "loss case order")
        self.assertEqual([case["case_id"] for case in cases],
                         ["loss-before-dispatch", "loss-after-dispatch"])
        for position, (case, source_case) in enumerate(zip(cases, source_cases)):
            self.check_loss_case(case, position, source_case, fixture, spec, documents)
            if path == BUYER_HOLD_RECOVERY:
                _validate_buyer_hold_branch(fixture, documents[COMPETING_RESALE_BUYER], position)
            elif path == LISTING_LOSS:
                self.assertEqual(fixture["sources"], documents[LOST_DELISTING]["sources"])
                _validate_listing_branch(fixture, documents[ORDER_INPUTS], documents[ORDER_RECEIPTS], position)

    def check_loss_recovery(self, recovery, spec, fixture, documents):
        self.assertEqual(set(recovery), LOSS_RECOVERY_KEYS)
        self.assertIsNone(recovery["fallback_ref"])
        if not spec["bound"]:
            self.assertEqual(recovery["status"], "NOT_BOUND",
                             "initial hold recovery status")
            for field in ("binding_ref", "binding_key", "profile_revision",
                          "grants", "retry_granted"):
                self.assertIsNone(recovery[field], "initial hold recovery " + field)
            self.assertNotIn("get_operation_recovery", json.dumps(fixture))
            self.assertNotIn("recovery_request", fixture)
            for source_case in fixture["cases"]:
                self.assertEqual(set(source_case["observations"]),
                                 {"get_booking", "get_show"})
            return

        self.assertEqual(recovery["status"], "BOUND")
        self.assertEqual(recovery["binding_ref"], RECOVERY_BINDING_REF,
                         "recovery binding")
        self.assertEqual(recovery["binding_key"], RECOVERY_BINDING_KEY,
                         "recovery binding key")
        self.assertEqual(recovery["profile_revision"],
                         "commerce-resale-read-transport-1")
        self.assertEqual(recovery["grants"], "local fixture resale reads only")
        self.assertIs(recovery["retry_granted"], False)

        binding = _resolve(documents, recovery["binding_ref"])
        self.assertEqual({key: binding[key] for key in RECOVERY_BINDING_KEY},
                         RECOVERY_BINDING_KEY, "recovery binding")
        profiles = [profile for profile in documents[READ_BINDINGS]["profiles"]
                    if profile["profile_revision"] == recovery["profile_revision"]]
        self.assertEqual(len(profiles), 1, "recovery profile")
        self.assertEqual(profiles[0]["grants"], recovery["grants"])
        self.assertEqual(profiles[0]["manifest_sha256"],
                         recovery["binding_key"]["manifest_sha256"])

        occurrences = []
        for source_case in fixture["cases"]:
            for name, observation in source_case["observations"].items():
                if (observation.get("binding_key") or {}).get("query") \
                        == "get_operation_recovery":
                    occurrences.append((name, observation))
        self.assertEqual(len(occurrences), 3, "recovery observations")
        for name, observation in occurrences:
            self.assertEqual(observation["binding_ref"], RECOVERY_BINDING_REF,
                             "recovery binding " + name)
            self.assertEqual(observation["binding_key"], RECOVERY_BINDING_KEY,
                             "recovery binding key " + name)

    def check_loss_case(self, case, position, source_case, fixture, spec, documents):
        self.assertEqual(set(case), LOSS_CASE_KEYS)
        self.assertEqual(case["case_id"], source_case["id"])
        self.assertEqual(case["fault_point"], source_case["fault_point"])
        self.assertEqual(case["outcome"], "UNKNOWN")
        self.assertEqual(case["follow_up_calls"], 0)

        base = f"{spec['fixture_path']}#/cases/{position}"
        self.assertEqual(case["caller_observation_ref"],
                         f"{spec['fixture_path']}#/expected_caller", "caller pointer")
        self.assertEqual(case["producer_evidence_ref"],
                         f"{base}/producer_evidence", "producer pointer")
        caller = _resolve(documents, case["caller_observation_ref"])
        self.assertTrue(_same(caller, fixture["expected_caller"]), "caller outcome")
        self.assertEqual(caller["attempts"], 1)
        self.assertIsNone(caller["receipt"])
        self.assertEqual(caller["outcome"], "UNKNOWN")
        self.assertEqual(caller["follow_up_calls"], 0)

        producer = _resolve(documents, case["producer_evidence_ref"])
        self.assertIsInstance(producer, dict)
        self.assertEqual(producer["dispatches"], position, "producer dispatch")
        self.assertEqual(producer["hidden_receipt_ref"], case["producer_receipt_ref"],
                         "producer receipt")

        if position == 0:
            self.assertIsNone(case["producer_receipt_ref"])
            self.assertIsNone(case["recovered_receipt_ref"])
            self.assertIsNone(case["recover_first_receipt_ref"])
        else:
            self.assertEqual(case["producer_receipt_ref"], spec["receipt"])
            self.assertIsInstance(_resolve(documents, case["producer_receipt_ref"]), dict,
                                  "producer receipt")
            self.assertEqual(case["recovered_receipt_ref"], case["producer_receipt_ref"],
                             "recovered receipt")
            self.assertIsInstance(_resolve(documents, case["recovered_receipt_ref"]), dict,
                                  "recovered receipt")

        if not spec["bound"]:
            self.assertIsNone(case["request_cut_ref"])
            self.assertIsNone(case["request_cut_status"])
            self.assertIsNone(case["recover_first_receipt_ref"])
            self.assertIsNone(case["retry_granted"])
            return

        self.assertEqual(case["request_cut_ref"], f"{base}/observations/request-cut")
        expected_status = "UNKNOWN" if position == 0 else "CUT_AVAILABLE"
        self.assertEqual(case["request_cut_status"], expected_status)
        self.assertIs(case["retry_granted"], False)
        observation = _resolve(documents, case["request_cut_ref"])
        self.check_recovery_observation(observation, fixture, expected_status, case)

        if position == 0:
            self.assertIsNone(case["recover_first_receipt_ref"])
        else:
            self.assertEqual(case["recover_first_receipt_ref"],
                             f"{base}/observations/recover-first-receipt")
            receipt = _resolve(documents, case["recover_first_receipt_ref"])
            self.check_recover_first_receipt(receipt, case)

    def check_recovery_observation(self, observation, fixture, status, case):
        self.assertEqual(observation["binding_ref"], RECOVERY_BINDING_REF,
                         "recovery binding")
        self.assertEqual(observation["binding_key"], RECOVERY_BINDING_KEY,
                         "recovery binding key")
        self.assertTrue(_same(observation["request"],
                              {**fixture["recovery_request"], "request_cut": True}),
                        "recovery request")
        response = observation["response"]
        body = response.get("body", response) if isinstance(response, dict) else response
        self.assertEqual(body["status"], status, "recovery status")
        self.assertIs(body["retry_granted"], False, "recovery retry")
        self.assertEqual(body["retry_granted"], case["retry_granted"])

    def check_recover_first_receipt(self, receipt, case):
        self.assertEqual(receipt["through_from"], {
            "step": "request-cut",
            "response_pointer": "/accepted_through",
        })
        self.assertEqual(receipt["receipt_ref"], case["producer_receipt_ref"],
                         "recovered receipt")
        self.assertEqual(receipt["binding_ref"], RECOVERY_BINDING_REF,
                         "recovery binding")
        self.assertEqual(receipt["binding_key"], RECOVERY_BINDING_KEY,
                         "recovery binding key")
        response = receipt["response"]
        body = response.get("body", response) if isinstance(response, dict) else response
        self.assertEqual(body["status"], "ACCEPTED", "recovered status")
        self.assertIs(body["retry_granted"], False, "recovered retry")

    def test_complete_index(self):
        self.assert_delivery_index(self.index)

    def test_duplicate_case_replacing_a_case(self):
        row = deepcopy(next(row for row in self.index["fixtures"] if row["fixture_path"] == REFUND))
        row["cases"][0] = deepcopy(row["cases"][1])
        with self.assertRaisesRegex(AssertionError, "index case coverage"):
            self.check_fixture(row, self.documents[REFUND])

    def test_crossed_pointers(self):
        row = next(row for row in self.index["fixtures"] if row["fixture_path"] == REFUSAL)
        for field, first_id, second_id, error in (
            ("caller_observation_ref", "loss-before-dispatch", "refusal-withheld-after-dispatch", "caller pointer"),
            ("producer_evidence_ref", "refusal-delivered", "refusal-withheld-after-dispatch", "producer pointer"),
        ):
            with self.subTest(field=field):
                crossed = deepcopy(row)
                cases = {case["case_id"]: case for case in crossed["cases"]}
                first, second = cases[first_id], cases[second_id]
                self.assertEqual(_resolve(self.documents, first[field]), _resolve(self.documents, second[field]))
                first[field], second[field] = second[field], first[field]
                with self.assertRaisesRegex(AssertionError, error):
                    self.check_fixture(crossed, self.documents[REFUSAL])

    def test_producer_evidence_cannot_replace_caller_observation(self):
        hidden_refund = self.documents[REFUND]["cases"][1]["producer_evidence"]["hidden_receipt_ref"]
        hidden_commit = self.documents[RESALE_COMMIT]["cases"][1]["producer_evidence"]["hidden_receipt_ref"]
        for path, substitute in (
            (REFUND, hidden_refund),
            (RESALE_COMMIT, hidden_commit),
            (REFUSAL, f"{REFUSAL}#/cases/2/producer_evidence/refusal_codes/0"),
            (REFUND, f"{ADMISSION}#/expected_caller"),
        ):
            with self.subTest(path=path, substitute=substitute):
                documents = self.documents | {
                    receipt_path: _decode(_read(receipt_path)) for receipt_path in self.receipt_pins
                }
                self.assertIsNotNone(_resolve(documents, substitute))
                row = deepcopy(next(row for row in self.index["fixtures"] if row["fixture_path"] == path))
                withheld = next(case for case in row["cases"] if case["fault_point"] == "after_dispatch")
                withheld["caller_observation_ref"] = substitute
                with self.assertRaisesRegex(AssertionError, "caller pointer"):
                    self.check_fixture(row, self.documents[path])

    def test_unavailable_bindings(self):
        self.assert_unavailable_bindings(self.index, self.documents)

    def test_missing_or_promoted_bindings(self):
        binding = deepcopy(self.documents[BINDING])
        del binding["readQueries"]["items"][0]
        with self.assertRaisesRegex(AssertionError, "unique unpublished reads"):
            self.assert_unavailable_bindings(self.index, self.documents | {BINDING: binding})

        binding = deepcopy(self.documents[BINDING])
        binding["readQueries"]["items"][0]["status"] = "SEMANTIC_CONFORMANCE"
        with self.assertRaisesRegex(AssertionError, "NOT_BOUND"):
            self.assert_unavailable_bindings(self.index, self.documents | {BINDING: binding})

        grants = deepcopy(self.documents[GRANTS])
        grants["cases"][27]["expect"] = {"status": "SEMANTIC_CONFORMANCE", "vector_id": "made-up"}
        with self.assertRaisesRegex(AssertionError, "NOT_BOUND"):
            self.assert_unavailable_bindings(self.index, self.documents | {GRANTS: grants})

    def test_loss_recovery_index(self):
        self.assert_loss_recovery_index(self.loss_index, self.loss_documents)

    def test_loss_index_missing_entry(self):
        loss = deepcopy(self.loss_index)
        del loss["entries"][0]
        with self.assertRaisesRegex(AssertionError, "loss entry count"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_duplicate_entry(self):
        loss = deepcopy(self.loss_index)
        loss["entries"][2] = deepcopy(loss["entries"][1])
        with self.assertRaisesRegex(AssertionError, "loss entry coverage"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_reordered_entries(self):
        loss = deepcopy(self.loss_index)
        loss["entries"][1], loss["entries"][2] = loss["entries"][2], loss["entries"][1]
        with self.assertRaisesRegex(AssertionError, "loss entry order"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_reordered_cases(self):
        loss = deepcopy(self.loss_index)
        entry = next(entry for entry in loss["entries"]
                     if entry["fixture_path"] == RESALE_PAYMENT)
        entry["cases"].reverse()
        with self.assertRaisesRegex(AssertionError, "loss case order"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_listing_loss_crossed_evidence(self):
        for field in ("get_listing", "list_open_listings", "get_right", "get_credential", "cut", "receipt"):
            with self.subTest(field=field):
                fixture = deepcopy(self.loss_documents[LISTING_LOSS])
                before, after = (case["observations"] for case in fixture["cases"])
                if field == "cut":
                    after["request-cut"]["response"]["accepted_through"] = before["get_right"]["response"]["accepted_through"]
                elif field == "receipt":
                    after["recover-first-receipt"]["receipt_ref"] = f"{ORDER_RECEIPTS}#/cases/0/steps/12/receipt"
                else:
                    after[field] = before[field]
                with self.assertRaisesRegex(AssertionError, "listing loss|recovered receipt"):
                    self.assert_loss_recovery_index(self.loss_index, self.loss_documents | {LISTING_LOSS: fixture})

    def test_buyer_hold_loss_crossed_evidence(self):
        for query in ("get_listing", "list_open_listings", "get_right"):
            with self.subTest(query=query):
                fixture = deepcopy(self.loss_documents[BUYER_HOLD_RECOVERY])
                before, after = fixture["cases"]
                before["observations"][query] = after["observations"][query]
                documents = self.loss_documents | {BUYER_HOLD_RECOVERY: fixture}
                with self.assertRaisesRegex(AssertionError, "buyer hold " + query):
                    self.assert_loss_recovery_index(self.loss_index, documents)
        for field, diagnostic in (("producer_evidence_ref", "producer pointer"),
                                  ("recovered_receipt_ref", "recovered receipt")):
            with self.subTest(field=field):
                loss = deepcopy(self.loss_index)
                before, after = loss["entries"][3]["cases"]
                after[field] = before[field]
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_crossed_operations(self):
        resale = deepcopy(self.loss_documents[RESALE_PAYMENT])
        delisting = self.loss_documents[LOST_DELISTING]
        resale["cases"][0]["observations"]["request-cut"] = \
            deepcopy(delisting["cases"][0]["observations"]["request-cut"])
        documents = self.loss_documents | {RESALE_PAYMENT: resale}
        with self.assertRaisesRegex(AssertionError, "recovery request"):
            self.assert_loss_recovery_index(self.loss_index, documents)

    def test_loss_index_crossed_receipts(self):
        loss = deepcopy(self.loss_index)
        delisting = next(entry for entry in loss["entries"]
                         if entry["fixture_path"] == LOST_DELISTING)
        with self.subTest(field="producer_receipt_ref"):
            crossed = deepcopy(loss)
            entry = next(entry for entry in crossed["entries"]
                         if entry["fixture_path"] == RESALE_PAYMENT)
            entry["cases"][1]["producer_receipt_ref"] = \
                delisting["cases"][1]["producer_receipt_ref"]
            with self.assertRaisesRegex(AssertionError, "producer receipt"):
                self.assert_loss_recovery_index(crossed, self.loss_documents)
        with self.subTest(field="recovered_receipt_ref"):
            crossed = deepcopy(loss)
            entry = next(entry for entry in crossed["entries"]
                         if entry["fixture_path"] == RESALE_PAYMENT)
            entry["cases"][1]["recovered_receipt_ref"] = \
                delisting["cases"][1]["producer_receipt_ref"]
            with self.assertRaisesRegex(AssertionError, "recovered receipt"):
                self.assert_loss_recovery_index(crossed, self.loss_documents)

    def test_loss_index_unbound_recovery_claim(self):
        loss = deepcopy(self.loss_index)
        loss["entries"][0]["recovery"]["status"] = "BOUND"
        with self.assertRaisesRegex(AssertionError, "initial hold recovery status"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_non_binding_recovery_claim(self):
        loss = deepcopy(self.loss_index)
        loss["entries"][1]["recovery"]["binding_ref"] = f"{READ_BINDINGS}#/bindings/11"
        with self.assertRaisesRegex(AssertionError, "recovery binding"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_stale_pin(self):
        loss = deepcopy(self.loss_index)
        loss["pins"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(AssertionError, "companion pin"):
            self.assert_loss_recovery_index(loss, self.loss_documents)

    def test_loss_index_wrong_parent_link(self):
        index = deepcopy(self.index)
        index["loss_recovery_ref"] = "docs/status/COMMERCE_WRONG_INDEX_V1.json"
        with self.assertRaisesRegex(AssertionError, "loss recovery link"):
            self.assert_delivery_index(index)
