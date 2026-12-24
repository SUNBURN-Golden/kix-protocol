"""Static evidence checks only. No transfer, admission or journey invocation."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from integration_gate.catalogue import git_blob_id
from scripts import check_commerce_consumer_interface_map as interfaces

BOUNDARY = ROOT / "docs/status/COMMERCE_LOCAL_CREDENTIAL_BOUNDARY_V1.json"
LOCAL = "reference/booking_resale_admission/"
PATHS = {
    "adr": "docs/adr/0004-local-resale-credential-reissue.md",
    "gates": "docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md",
    "queries": "docs/contracts/READ_MODEL_QUERIES.md",
    "interfaces": "docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json",
    "transport": "docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json",
    "sdk": "docs/status/RESALE_READ_SDK_BOUNDARY_V1.json",
    "index": "docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json",
    "fixture": LOCAL + "fixtures/commerce_resale_entry_evidence_v1.json",
    "dispatch": "integration_gate/test_offline_limits.py",
}
for name in ("transfer_session", "transferred_admission", "test_transfer_session",
             "test_transferred_admission", "test_admission_fsm",
             "test_commerce_credential_read_after_resale_vectors"):
    PATHS[name] = LOCAL + name + ".py"


def pin(path):
    data = (ROOT / path).read_bytes()
    return dict(path=path, sha256=hashlib.sha256(data).hexdigest(), gitBlob=git_blob_id(data))


def resolve(docs, ref):
    ok, value = interfaces._resolve_pointer(docs, ref)
    if not ok:
        raise ValueError(f"{ref}: {value}")
    return value


def exact(actual, expected, location):
    """Check closed field sets and strict JSON types, including bool vs int."""
    if type(actual) is not type(expected):
        raise ValueError(f"{location} type")
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError(f"{location} fields {actual.keys() ^ expected.keys()}")
        for key, value in expected.items():
            exact(actual[key], value, f"{location}/{key}")
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f"{location} count")
        for i, value in enumerate(expected):
            exact(actual[i], value, f"{location}/{i}")
    elif actual != expected:
        raise ValueError(f"{location} expected {expected!r}, got {actual!r}")


def lifecycle():
    session = "transfer_session:LocalTransferSession."
    admission = "transferred_admission:TransferredAdmission."
    session_test = "test_transfer_session:TransferSessionTests.test_"
    admission_test = "test_transferred_admission:TransferredAdmissionTests.test_"
    return [
        dict(credential_state="REISSUE_PENDING", trigger="accept_resale", right_version=2,
             local_credential_reissued=False, pre_handoff_view={
                 "credential_state": "REISSUE_PENDING", "right": None,
                 "local_credential_reissued": False},
             failed_handoff_state="REISSUE_PENDING",
             implementation_refs=[session + m for m in ("accept_resale", "handoff", "view_admission")],
             test_refs=[session_test + "inconsistent_or_unavailable_views_leave_transfer_pending",
                        session_test + "handoff_preserves_original_issuance_receipt"]),
        dict(credential_state="REISSUED", trigger="reissue", right_version=2,
             local_credential_reissued=True, credentials_per_transfer=1,
             implementation_refs=[admission + "reissue", admission + "view"],
             test_refs=[admission_test + "reissue_preserves_right_and_version",
                        admission_test + "reissue_once_per_transfer",
                        admission_test + "reissue_payload_conflict_preserves_first_result"]),
        dict(credential_state="AUTHORIZED", trigger="authorize", right_version=2,
             local_credential_reissued=True,
             authorization_binding=["credential_id", "admission_id", "gate_role", "request", "expires_ms"],
             implementation_refs=[admission + "authorize", admission + "view"],
             test_refs=[admission_test + "only_current_holder_can_authorize",
                        admission_test + "expired_and_mismatched_presentation_are_atomic"]),
        dict(credential_state="CONSUMED_ONCE", trigger="consume", right_version=3,
             local_credential_reissued=True, evidence={"decision": "CONSUMED_ONCE"},
             subsequent_new_consumption="ALREADY_CONSUMED",
             implementation_refs=[admission + "consume", admission + "view"],
             test_refs=[admission_test + "two_gates_produce_one_consumption",
                        admission_test + "expired_and_mismatched_presentation_are_atomic"]),
    ]


def published_reads(docs):
    transport = docs["transport"]
    rows = []
    for query, dedicated in (("get_presentation", False), ("get_credential", False),
                             ("get_admission", False), ("get_presentation", True)):
        revision = "commerce-resale-read-transport-1" if dedicated else "read-model-reference-1"
        profile, = [p for p in transport["profiles"] if p["profile_revision"] == revision]
        path = "/x-kix-contract-only/" + ("read/get_presentation" if dedicated else "local-call")
        key = (profile["manifest_sha256"], "POST", path, query)
        (i, binding), = [(i, b) for i, b in enumerate(transport["bindings"])
                         if interfaces._binding_key(b) == key]
        group = "resale_read_routes" if dedicated else "owner_decided_reads"
        (j, item), = [(j, r) for j, r in enumerate(docs["interfaces"][group]["items"])
                      if interfaces._binding_key(r.get("binding", r))[1:] == key[1:]]
        exact(item["disposition"], "BOUND", query)
        exact(item["grant"], "local fixture resale reads only" if dedicated else "none", query)
        exact(binding["grants"], item["grant"], query)
        for field in ("request_subject", "request_schema_ref", "response_ref"):
            exact(binding[field], item[field], field)
        if dedicated:
            routes = docs["sdk"]["resale_read_routes"]["routes"]
            k, = [k for k, route in enumerate(routes) if route["path"] == path]
            sdk_ref = f"sdk#/resale_read_routes/routes/{k}"
            route = resolve(docs, sdk_ref)
            exact(route["route_bound_by_sdk_action"], False, sdk_ref)
            status = route["boundary"]
            exact(status, "TRANSPORT_BOUND_ONLY", sdk_ref)
        else:
            k = docs["sdk"]["sdk_catalogue"]["read_actions"].index(query)
            sdk_ref = f"sdk#/sdk_catalogue/read_actions/{k}"
            exact(resolve(docs, sdk_ref), query, sdk_ref)
            status = profile["semanticConsumerStatus"]
            exact(status, "HOLD_SEMANTIC", query)
        rows.append(dict(binding, profile_revision=revision, disposition="BOUND",
                         sdk_action=not dedicated, availability=status,
                         interface_ref=f"interfaces#/{group}/items/{j}",
                         binding_ref=f"transport#/bindings/{i}", sdk_ref=sdk_ref))
    return rows


def legacy(docs):
    fixture = docs["fixture"]
    pair = resolve(docs, "index#/read_pairs/0")
    exact(pair["fixture"], pin(PATHS["fixture"]), "paired fixture")
    exact(fixture["case_id"], "transfer-stale-presentations", "case")
    steps = resolve(docs, "fixture#/source_evidence")
    ids = ["payment", "issue", "resale-payment", "transfer", "admission-adopt",
           "authorize-old", "authorize-transferred"]
    exact([s["step_id"] for s in steps], ids, "distinct facts")
    temporal = {}
    for source in fixture["sources"].values():
        path = source["path"]
        exact(source, pin(path), path)
        temporal[path] = json.loads((ROOT / path).read_bytes())
    for field in ("input_ref", "outcome_ref"):
        exact(len({s[field] for s in steps}), len(ids), field)
        for step in steps:
            value = resolve(temporal, step[field])
            if field == "outcome_ref" and step["step_id"].startswith("authorize-"):
                exact(value, "STALE_VERSION", step["step_id"])
    for key, obs in fixture["observations"].items():
        exact(obs["binding_ref"], pair["observations"][key]["binding_ref"], key)
    resale = resolve(docs, "fixture#/observations/resale_presentation/response/body/presentation")
    venue = resolve(docs, "fixture#/observations/venue_credential/response/result")
    for body, holder, version in ((resale, "buyer-2", 2), (venue["presentation"], "buyer-2", 2),
                                  (venue["credential"], "buyer-1", 1)):
        for field, expected in dict(right_id="issue-1", holder_role=holder, version=version,
                                    venue_credential_reissued=False).items():
            exact(body[field], expected, field)
    exact(resale["matches_current_right"], True, "resale")
    exact(venue["presentation"]["fresh"], False, "fresh")
    exact(venue["presentation"]["decision"], "STALE_VERSION", "decision")
    exact(resolve(docs, "fixture#/consumption"),
          dict(accepted_entries=dict(admission=0, reservation=0),
               consume_ids=dict(credential=None, reservation=None)), "legacy consumption")
    return dict(case_id=fixture["case_id"], pair_ref="index#/read_pairs/0",
                source_evidence_ref="fixture#/source_evidence", step_ids=ids,
                resale_presentation_ref="fixture#/observations/resale_presentation",
                venue_credential_ref="fixture#/observations/venue_credential",
                consumption_ref="fixture#/consumption", consumption=fixture["consumption"],
                matches_current_right=True, fresh=False, decision="STALE_VERSION",
                authorization_outcomes={name: "STALE_VERSION" for name in ids[-2:]},
                test_refs=["test_admission_fsm:AdmissionFsmTests.test_transfer_then_entry_rejects_both_presentations",
                           "dispatch:CommerceGateDispatchTests.test_resale_entry_evidence",
                           "test_commerce_credential_read_after_resale_vectors:"
                           "CommerceCredentialReadAfterResaleVectorTests.test_complete_output_bytes_and_references"])


def expected_record():
    mapping, live, raw = interfaces.load_live()
    exact(interfaces.validate(mapping, live, raw), [], "consumer map errors")
    docs = {key: json.loads((ROOT / path).read_bytes()) for key, path in PATHS.items()
            if path.endswith(".json")}
    states = lifecycle()
    for row in states:
        row.update(holder_role="buyer", generation=1, venue_credential_reissued=False,
                   consumer_disposition="NOT_BOUND")
    blockers = [
        ("pending_after_transfer", "Ownership comparison omits handoff and pending credential state."),
        ("local_reissue_and_credential_id", "Legacy freshness omits the transfer-bound local credential."),
        ("transferred_authorization", "Legacy admission omits V2 credential, gate, request and expiry binding."),
        ("transferred_consumption", "Legacy admission omits V2 consume identity, decision and v3 evidence."),
    ]
    gaps = [dict(fact=fact, disposition="NOT_BOUND", blocker=reason,
                 evidence_refs=[f"#/local_lifecycle/{i}", "#/published_reads"])
            for i, (fact, reason) in enumerate(blockers)]
    return dict(
        record_schema_version="kix-commerce-local-credential-boundary/1",
        record_kind="NON_NORMATIVE_LOCAL_CREDENTIAL_BOUNDARY", normative=False,
        consumer="kix-commerce-apps", profile="LOCAL_RESALE_ADMISSION_V2",
        sources={key: pin(path) for key, path in PATHS.items()},
        sections=dict(adr=["2–8"], gates=["9–11", "11.4"], queries=["2.6", "2.9", "2.10", "7"]),
        history=dict(same_right_id=True, issuance_version=1, transfer_version=2),
        local_lifecycle=states, published_reads=published_reads(docs),
        consumer_binding_gaps=gaps, legacy_evidence=legacy(docs),
        recovery=dict(unknown_resale_payment_blocks=["transfer", "reissue", "consume", "settlement"],
                      lost_response="EXPLICIT_FIRST_RESULT_SAME_OPERATION", automatic_retry=False),
        non_claims=["funds_executed", "chain_issued", "venue_credential_reissued",
                    "offline_admission", "admission_routing_production", "economic_finality_claimed",
                    "external_consumer_acceptance", "entry_journey_completion"],
        undetermined=["future_exposure", "product_policy", "venue_reissuance", "production_admission"])


def validate(record, expected):
    exact(record, expected, "boundary")
    docs = {"": record, **{key: json.loads((ROOT / path).read_bytes())
                         for key, path in PATHS.items() if path.endswith(".json")}}
    methods = {}
    for row in record["local_lifecycle"] + [record["legacy_evidence"]]:
        for ref in row.get("implementation_refs", []) + row["test_refs"]:
            key, symbol = ref.split(":")
            if key not in methods:
                tree = ast.parse((ROOT / PATHS[key]).read_bytes())
                methods[key] = {f"{cls.name}.{fn.name}" for cls in tree.body
                                if isinstance(cls, ast.ClassDef) for fn in cls.body
                                if isinstance(fn, ast.FunctionDef)}
            if symbol not in methods[key]:
                raise ValueError(f"missing method {ref}")
    for row in record["published_reads"] + [record["legacy_evidence"]]:
        for field in ("binding_ref", "interface_ref", "sdk_ref", "pair_ref", "source_evidence_ref",
                      "resale_presentation_ref", "venue_credential_ref", "consumption_ref"):
            if field in row:
                resolve(docs, row[field])
    for gap in record["consumer_binding_gaps"]:
        for ref in gap["evidence_refs"]:
            resolve(docs, ref)


class CommerceLocalCredentialBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(BOUNDARY.read_bytes())
        cls.expected = expected_record()

    def reject(self, section, i, field, value):
        with self.subTest(section=section, i=i, field=field):
            altered = copy.deepcopy(self.record)
            altered[section][i][field] = value
            with self.assertRaisesRegex(ValueError, f"{section}/{i}.*{field}"):
                validate(altered, self.expected)

    def test_source_pins_and_non_claims(self):
        validate(self.record, self.expected)
        for key, field, value in (("sources", "adr", {}), ("recovery", "automatic_retry", True),
                                  ("legacy_evidence", "decision", "AUTHORIZED")):
            altered = copy.deepcopy(self.record)
            altered[key][field] = value
            with self.assertRaisesRegex(ValueError, f"{key}/{field}"):
                validate(altered, self.expected)

    def test_lifecycle_and_binding_gaps(self):
        self.reject("local_lifecycle", 0, "local_credential_reissued", 0)
        self.reject("local_lifecycle", 1, "venue_credential_reissued", True)
        self.reject("local_lifecycle", 2, "credential_state", "REISSUED")
        self.reject("local_lifecycle", 3, "right_version", 2)
        self.reject("consumer_binding_gaps", 0, "disposition", "BOUND")
        self.reject("consumer_binding_gaps", 1, "sdk_action", "reissue")
        self.reject("consumer_binding_gaps", 2, "fallback", "admission_authorize_admission")
        self.reject("consumer_binding_gaps", 3, "path", "/read/consumption")

    def test_published_read_tuples(self):
        self.reject("published_reads", 3, "sdk_action", True)
        self.reject("published_reads", 0, "availability", "BOUND")
        self.reject("published_reads", 1, "path", "/x-kix-contract-only/read/get_credential")
        self.reject("published_reads", 2, "grants", "admission")
        self.reject("published_reads", 0, "manifest_sha256",
                    self.record["published_reads"][3]["manifest_sha256"])
        self.reject("published_reads", 2, "query", "admission_consume")
