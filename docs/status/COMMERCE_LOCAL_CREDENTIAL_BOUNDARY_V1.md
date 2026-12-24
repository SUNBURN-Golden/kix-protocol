# Commerce reads after local resale credential reissue

This [non-normative record](COMMERCE_LOCAL_CREDENTIAL_BOUNDARY_V1.json) accompanies
the [consumer interface map](COMMERCE_CONSUMER_INTERFACE_MAP_V1.json) for
`kix-commerce-apps`. **A buyer can match the current right while the venue
credential remains stale.** No published binding in the map tells the consumer
whether the transferred buyer has received, authorized or consumed a V2 credential.

## What the paired reads show

The [transfer-stale-presentations fixture](../../reference/booking_resale_admission/fixtures/commerce_resale_entry_evidence_v1.json)
pairs the dedicated resale presentation with the local-call credential read for
`issue-1`. Buyer-2 at v2 matches the current right. The legacy credential still
records buyer-1 at v1. Buyer-2's v2 presentation returns `fresh=false` and
`decision=STALE_VERSION`. Both `authorize-old` and `authorize-transferred`
receive `STALE_VERSION` under [Gates §11.4](../contracts/BOOKING_RESALE_ADMISSION_GATES.md#114-순서).
Admission and reservation each record zero accepted consumptions. Credential
and reservation consume IDs are both null.

Follow `legacy_evidence.source_evidence_ref` for separate inputs and outcomes
for original payment observation, issuance, resale payment observation,
transfer acceptance, admission adoption and each authorization attempt.
Payment observations are injected facts. Original issuance records the first
buyer. Transfer changes ownership. Adoption records the historical credential.
None of these facts establishes entry or settlement.

## What the local profile adds

[ADR-0004 §§2–8](../adr/0004-local-resale-credential-reissue.md) describes
`LOCAL_RESALE_ADMISSION_V2`. The [transfer session](../../reference/booking_resale_admission/transfer_session.py)
and [transferred admission](../../reference/booking_resale_admission/transferred_admission.py)
retain one right ID and generation 1. The issuance receipt stays at v1 and the
transfer receipt at v2 even after consumption. Each row below is **NOT_BOUND**
for Commerce. The fixture above ends with the legacy refusals.

| Local state | Current buyer right | Local observation missing from published reads |
|---|---|---|
| `REISSUE_PENDING` | v2 | Acceptance invalidates the seller credential immediately. Handoff checks the receipt against the views. A failed handoff leaves the transfer pending without a credential or admission authority. |
| `REISSUED` | v2 | One local credential ID binds the transfer, listing, show, slot, reservation, order, right, holder and version. |
| `AUTHORIZED` | v2 | Authorization binds that credential and admission ID to a registered gate, request and expiry. |
| `CONSUMED_ONCE` | v3 | Consumption records local evidence with `decision=CONSUMED_ONCE`. A new consumption is refused with `ALREADY_CONSUMED`. |

Before verified handoff, `LocalTransferSession.view_admission` returns
`right: null` even though the transfer establishes v2. Its three fields are
shown in `pre_handoff_view`. Successful handoff still leaves reissue pending.
Only reissue changes `local_credential_reissued` to true. The lifecycle rows
record `venue_credential_reissued=false` throughout as a boundary fact.
The pre-handoff view omits that field and `TransferredAdmission.view` returns it.

## Which reads are available

A `BOUND` row identifies a published read transport. Match the manifest SHA-256,
HTTP method, path and query together in the [transport index](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json).
The [SDK boundary](RESALE_READ_SDK_BOUNDARY_V1.json) distinguishes the two
uses of `get_presentation`.

| POST path | Query | Meaning | Exposure and grant |
|---|---|---|---|
| `/x-kix-contract-only/local-call` | `get_presentation` | Resale ownership comparison | SDK point query, `HOLD_SEMANTIC`, `none` |
| `/x-kix-contract-only/local-call` | `get_credential` | Legacy freshness comparison | SDK point query, `HOLD_SEMANTIC`, `none` |
| `/x-kix-contract-only/local-call` | `get_admission` | Legacy admission snapshot | SDK point query, `HOLD_SEMANTIC`, `none` |
| `/x-kix-contract-only/read/get_presentation` | `get_presentation` | Resale ownership comparison | `TRANSPORT_BOUND_ONLY`, `local fixture resale reads only` |

The local calls use `read-model-reference-1`, `body.right_id` and `result`.
The dedicated route uses `commerce-resale-read-transport-1`, `right_id` and
`body`. Do not substitute transports or use a write as a fallback read.
[Read model §§2.6, 2.9, 2.10 and 7](../contracts/READ_MODEL_QUERIES.md)
limit what a successful response establishes. It cannot resolve `UNKNOWN`.
Uncertain resale payment blocks transfer, reissue, consumption and settlement.
After response loss, explicitly retrieve the immutable first result under the
same operation identity. Never retry automatically.

## Reading and checking the record

Source keys resolve through `sources` to repository paths and byte pins.
A source key followed by `#/...` identifies a JSON Pointer within that source.
A bare fragment refers to this record. Schema and response references retain
their published paths. Python references use `source:Class.method`.
The [companion evidence index](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json)
links the paired observations to their original bindings and regression.

Run from the repository root with Python's standard library.

```sh
python3 -B -m unittest discover -s reference/booking_resale_admission -p test_commerce_local_credential_boundary.py
python3 -B scripts/check_commerce_consumer_interface_map.py
python3 -B scripts/check_resale_read_sdk_boundary.py
```

Future exposure, product policy, venue reissuance and production admission
remain `UNDETERMINED`. External consumer acceptance is unverified. This
evidence establishes no real funds movement, chain issuance, durable or
venue-wide single consumption, offline entry or production routing. The
parked `entry-journey` remains outside this check. B01–B05, R01–R05 and P03
remain `설계중`.
