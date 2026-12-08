# Live producer read-tuple delta (non-normative identity record)

**This is a non-normative identity record. It does not qualify any surface
semantically, for N/N-1 compatibility, for production, for audit or for User
approval.** It decides no product policy value and starts no `p-sdk-1`
manifest work. The machine-readable record is
[`PRODUCER_TUPLE_DELTA_V1.json`](PRODUCER_TUPLE_DELTA_V1.json); the builder
evidence is
[`validation/2026-12-08-plan-producer-live-read-tuple-delta/README.md`](../../validation/2026-12-08-plan-producer-live-read-tuple-delta/README.md).

## What this delta pins

The historical
[`PRODUCER_QUALIFICATION_TUPLE_V1`](PRODUCER_QUALIFICATION_TUPLE_V1.md) pins the
archived `bootstrap-2` bytes: 84 actions (40 core + 44 FSM), with its 13
owner-decided read names `NOT_BOUND` for that snapshot. This delta pins the
**live bytes on the observed `origin/main`** that the historical record does not
cover, without editing the historical record:

- the live contract-only OpenAPI 3.1 catalogue with 94 local-call operations
  (40 core commands + 44 FSM actions + 10 point queries);
- the live non-production integration-gate OpenAPI document, which adds six
  dedicated `/x-kix-contract-only/read/<query>` routes;
- the additive FSM command contract (five machines, 44 commands, 10 queries);
- the generated TypeScript catalogue, its three generators, `toolchains.json`
  and `sdk/sdk-pin.json`;
- both live compatibility profiles, manifests and manifest sidecars
  (`read-model-reference-1`, `commerce-resale-read-transport-1`);
- the archived integration-gate input bound by the read-model manifest, the two
  SDK conformance vectors and the three resale/commerce read vectors;
- the read-only core source `reference/v0.3-rc1/protocol_contract.json`; and
- the published transport index, read-name coverage register and the historical
  producer tuple itself, each pinned as an artifact.

Every artifact entry in the JSON record carries an id, a repository-relative
path, a role, the SHA-256 of the raw file bytes and the Git blob id of those same
bytes. The checker recomputes both from disk; it never trusts the recorded
values.

## Historical-versus-live delta

| Surface | Historical `bootstrap-2` | Live `origin/main` |
|---|---|---|
| Actions | 84 (40 core + 44 FSM) | 94 (40 core + 44 FSM + 10 point queries) |
| Point queries | 13 owner-decided names (`NOT_BOUND` for that snapshot) | 10 FSM point queries plus 2 owner-decided names still `NOT_BOUND` |
| Dedicated resale routes | none pinned | six `POST /x-kix-contract-only/read/<query>` routes |
| OpenAPI / gate bytes | archived at the same paths | live bytes at the same paths |
| Semantic SDK consumption | `HOLD_SEMANTIC` | `HOLD_SEMANTIC` |
| External consumer acceptance | `UNVERIFIED` | `UNVERIFIED` |
| SD1 | `OPEN`, owner `User` | `OPEN`, owner `User` |

The historical record pins archived bytes; the delta pins the live bytes at the
same paths separately. The two records are never merged, and neither record is
edited to match the other.

## Already-published statuses

The delta records each surface only at the status it already has on
`origin/main`:

| Status | Meaning in this record |
|---|---|
| `HOLD_SEMANTIC` | Published and identity-pinned, but semantic SDK consumption is not qualified. The read-model profile grants `none`. |
| `LOCAL_FIXTURE_READ_ONLY` | A published local-fixture resale read route. The resale profile grants `local fixture resale reads only`; no production, wire, external-consumer or N/N-1 qualification follows. |
| `NOT_BOUND` | Named by a published register but bound by nothing in this delta. No fallback or substitute may be recorded. |

## Ten point queries (`read-model-reference-1`)

All use `POST /x-kix-contract-only/local-call` with `grants: "none"` and
`HOLD_SEMANTIC`:

`get_show`, `get_booking`, `get_right`, `get_presentation`, `get_listing`,
`get_admission`, `get_credential`, `get_settlement`, `get_credit_advance`,
`get_credit_claim`.

The names, order and count are re-derived from
`docs/contracts/openapi/fsm-command-contract.json#/queries`; the grant, method
and path are cross-checked against
[the transport index](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json). A record that
promotes the hold or the grant is refused.

## Six dedicated resale routes (`commerce-resale-read-transport-1`)

All use `POST /x-kix-contract-only/read/<query>` with
`grants: "local fixture resale reads only"` and `LOCAL_FIXTURE_READ_ONLY`:

`list_open_listings`, `get_listing`, `get_right`, `get_presentation`,
`get_settlement`, `get_operation_recovery`.

The set is re-derived from the `/x-kix-contract-only/read/` paths of the live
integration-gate OpenAPI document. `get_operation_recovery` is a published
recovery route and is not one of the 13 owner-decided read names. Adding any
other route, or substituting a `NOT_BOUND` name into a route, is refused.

## `NOT_BOUND`

Two owner-decided reads remain `NOT_BOUND` with owner `Astra`:

- `list_shows`
- `list_bookings`

Seven product screen needs remain `NOT_BOUND` with owner `Product/Protocol`:
Product search, Product detail, Variant selector, Bid and ask quotes, Offers,
Trade history and Price series.

Each status is cross-checked against
[`COMMERCE_READ_NAME_COVERAGE_V1.json`](COMMERCE_READ_NAME_COVERAGE_V1.json) and
the transport index's `pending_product_reads`. The record contains no fallback,
substitute, alias, route, binding or command-substitution field for any
`NOT_BOUND` name.

## SD1 and external acceptance

`sd1.status` stays `OPEN` with owner `User`; the record cites the
[October stop](OPEN_USER_DECISIONS_20261026_SDK_COMPAT_ADDENDUM.md) and the
[manifest contract](../contracts/sdk/COMPATIBILITY_MANIFEST_V1.md). No option,
waiver, verifier order or resolution is recorded. External consumer acceptance
stays `UNVERIFIED`.

## Checker

```bash
python3 -B scripts/check_producer_tuple_delta.py
python3 -B scripts/check_producer_tuple_delta.py --self-test
```

The checker reads the live artifacts named by the record, recomputes every
SHA-256 and Git-blob digest from raw bytes, re-derives 94/40/44/10 and the six
route names, re-computes the profile command-set and schema digests, and
cross-checks both profiles, manifests, sidecars, the archived gate input, the
transport index and the read-name coverage register. It asserts identity only.

`--self-test` mutates in-memory copies and requires each negative control to
report its own diagnostic: mutated blob digest, count drift, `HOLD_SEMANTIC`
promotion, local-call grant promotion, resale grant promotion, an added
fallback/suspect route, an unexpected route, `NOT_BOUND` promotion (record,
transport index and coverage register), manifest swap, manifest sidecar drift,
integration-gate-input drift, external-acceptance change, SD1 status change,
self-referential digest, normative claim, status-enum drift, a missing
non-claim and a missing point query. The original inputs must remain unchanged
and still pass after the controls.

## Non-claims

- This record is non-normative identity evidence only.
- No semantic, N/N-1, production, audit or User approval is made.
- No read query, resale route or external consumer acceptance is promoted.
- No fallback or substitute route is added.
- No SD1 resolution, waiver or verifier order is chosen.
- No `p-sdk-1` manifest work is started.
- Visibility, limit, cursor lifetime, sort key, open phases, retention, product
  policy, legal/privacy and provider values remain `UNDETERMINED` with their
  existing owners.
