# Commerce read-name coverage closure (non-normative)

**Non-normative, builder-authored inventory for integration step 1 and the
step-2 missing-read rule.** The [development plan](../DEVELOPMENT_PLAN.md),
[Model 1 authority decision](../decisions/AUTHORITY_MODEL_1.md), and cited
contracts retain precedence. This record decides no `UNDETERMINED` value,
creates no command or route, and grants no semantic or production approval.

- Machine-readable register: [`COMMERCE_READ_NAME_COVERAGE_V1.json`](COMMERCE_READ_NAME_COVERAGE_V1.json) (`record_schema_version: "kix-commerce-read-name-coverage/1"`, `normative: false`)
- Read-model contract: [`docs/contracts/READ_MODEL_QUERIES.md`](../contracts/READ_MODEL_QUERIES.md) (13 owner-decided read names)
- Published transport index (unchanged): [`COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)
- Resale read transport handoff: [`COMMERCE_RESALE_READ_TRANSPORT.md`](COMMERCE_RESALE_READ_TRANSPORT.md)
- Consumer surface boundary map: [`CONSUMER_SURFACE_BOUNDARY_MAP.md`](CONSUMER_SURFACE_BOUNDARY_MAP.md#published-commerce-reads-by-transport)
- Offline checker: [`scripts/check_read_name_coverage.py`](../../scripts/check_read_name_coverage.py)
- Observed local `origin/main` SHA: `ac4d7d68f976d4a48406865dfd5be9252bde6fe4` (network fetch was not run under the no-network builder constraint)

## Summary counts

| Category | Total | `BOUND` | `NOT_BOUND` |
| --- | --- | --- | --- |
| Owner-decided read names (`READ_MODEL_QUERIES.md`) | 13 | 11 | 2 |
| Pending Commerce product screen reads | 7 | 0 | 7 |
| Published routes outside the 13 (`get_operation_recovery`) | 1 | 1 (separate resale route) | 0 |

## Owner-decided read names (13)

Each of the 13 owner-decided read names from `READ_MODEL_QUERIES.md` appears
exactly once in the register. Bound names resolve to exactly one row in
`COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` by
`(manifest_sha256, method, path, query)` with the profile's published grant.

| Name | Status | Profile revision | Route | Grant | Owner / blocker |
| --- | --- | --- | --- | --- | --- |
| `get_show` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_booking` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_right` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_presentation` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_listing` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_admission` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_credential` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_settlement` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_credit_advance` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `get_credit_claim` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `none` (`HOLD_SEMANTIC`) | — |
| `list_open_listings` | `BOUND` | `commerce-resale-read-transport-1` | `POST /x-kix-contract-only/read/list_open_listings` | `local fixture resale reads only` | — |
| `list_shows` | `NOT_BOUND` | — | — | — | Astra — summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |
| `list_bookings` | `NOT_BOUND` | — | — | — | Astra — summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |

Note on dual-transport point names: `get_listing`, `get_right`,
`get_presentation`, and `get_settlement` also have separate dedicated resale
fixture routes (`POST /x-kix-contract-only/read/<query>`) under
`commerce-resale-read-transport-1` (`grants: "local fixture resale reads only"`).
The two transports remain distinct with different request subjects, envelopes,
and grants; consumers resolve every binding by
`(manifest_sha256, method, path, query)` with no cross-transport fallback.

## Pending product screen reads (7)

All seven product screen needs remain `NOT_BOUND` pending Product/Protocol
decisions. None has a published binding, fallback, or command substitution.

| Screen need | Status | Owner | Blocker |
| --- | --- | --- | --- |
| Product search | `NOT_BOUND` | Product/Protocol | product identity and filters pending Product/Protocol decision |
| Product detail | `NOT_BOUND` | Product/Protocol | product-to-listing association pending Product/Protocol decision |
| Variant selector | `NOT_BOUND` | Product/Protocol | variant identifiers pending Product/Protocol decision |
| Bid and ask quotes | `NOT_BOUND` | Product/Protocol | quote sides and expiry pending Product/Protocol decision |
| Offers | `NOT_BOUND` | Product/Protocol | offer visibility and pagination pending Product/Protocol decision |
| Trade history | `NOT_BOUND` | Product/Protocol | trade-history visibility pending Product/Protocol decision |
| Price series | `NOT_BOUND` | Product/Protocol | price-series units and windows pending Product/Protocol decision |

## Published route outside the 13

`get_operation_recovery` (`POST /x-kix-contract-only/read/get_operation_recovery`
under `commerce-resale-read-transport-1`, `grants: "local fixture resale reads only"`)
is a published process-local recovery route that is **outside** the 13
owner-decided read names in `READ_MODEL_QUERIES.md`. Every indexed outcome
(`ACCEPTED`, `CUT_AVAILABLE`, `UNKNOWN`) carries `retry_granted: false`, and
unresolved `UNKNOWN` outcomes stay fenced without polling, automatic retry, or
replacement writes.

## Missing-read rule (integration step 2)

No `NOT_BOUND` read — neither `list_shows`, `list_bookings`, nor any of the
seven pending product screen needs — may be satisfied by command substitution
(for example substituting write commands such as `resale_list_resale`,
`create_listing`, `settle_capture`, `offer_gift`, or `admit`) or by a fallback
binding to another route or transport.

## Checker

```bash
python3 scripts/check_read_name_coverage.py
python3 scripts/check_read_name_coverage.py --self-test
```

The stdlib checker verifies the register against `READ_MODEL_QUERIES.md`,
`COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`, and
`COMMERCE_RESALE_READ_TRANSPORT.md`: exact 13-name and 7-product-read coverage,
11/2 and 7/7 counts, exact unique `(manifest_sha256, method, path, query)`
transport resolution and grant match for every `BOUND` entry, required owner and
blocker with no binding/fallback/substitution keys for every `NOT_BOUND` entry,
absence of `NOT_BOUND` names from transport-index bindings, and exact
outside-the-13 recording for `get_operation_recovery`.

## Non-claims

- This record is non-normative navigation and coverage accounting only.
- It leaves `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`, contracts, catalogues,
  OpenAPI documents, SDK outputs, compatibility manifests/profiles, and
  candidate fixture bytes unchanged.
- It resolves no `UNDETERMINED` policy, visibility, pagination, sort-key,
  retention, legal, privacy, accounting, or provider value.
- It claims no semantic qualification beyond the existing published profile
  grants, no external Commerce consumer acceptance (`UNVERIFIED`), no production
  readiness, no durability, no chain finality, no payment execution, and no
  capability-grade promotion.
