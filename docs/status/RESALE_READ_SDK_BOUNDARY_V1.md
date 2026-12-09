# Resale read SDK boundary — recorded characterization (non-normative)

Status token: **TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION**

This is a non-normative characterization of the generated 0.x client, not a
protocol decision. It pins the boundary between two separately bound tuples:

- `read-model-reference-1` — ten local-call point queries on
  `POST /x-kix-contract-only/local-call`, `grants: "none"`,
  `HOLD_SEMANTIC`, invoked as SDK actions.
- `commerce-resale-read-transport-1` — six dedicated resale reads on
  `POST /x-kix-contract-only/read/<query>`, `grants: "local fixture resale reads only"`,
  transport-bound only.

Machine-readable record:
[`RESALE_READ_SDK_BOUNDARY_V1.json`](RESALE_READ_SDK_BOUNDARY_V1.json).
Checker:
[`scripts/check_resale_read_sdk_boundary.py`](../../scripts/check_resale_read_sdk_boundary.py),
plain and `--self-test`. Standalone companion vector:
[`sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json`](../../sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json).

## Recorded boundary

The generated client's read action set is **exactly the ten point queries**.
The six dedicated resale read routes are **not** generated SDK actions, not
`READ_COMMAND_MACHINES` keys and not contract-only catalogue entries.
`generated_client_exposes_routes` is `false`; promotion of this boundary is
`REFUSED`. A consumer claim that the routes are SDK-bound is not supported by
the current client and must not be recorded as one.

| Route suffix | Gate path | `operationId` | Shared point-query name | Boundary |
| --- | --- | --- | --- | --- |
| `list_open_listings` | `/x-kix-contract-only/read/list_open_listings` | `list_open_listings` | no | `TRANSPORT_BOUND_ONLY` |
| `get_listing` | `/x-kix-contract-only/read/get_listing` | `get_listing` | yes | `TRANSPORT_BOUND_ONLY` |
| `get_right` | `/x-kix-contract-only/read/get_right` | `get_right` | yes | `TRANSPORT_BOUND_ONLY` |
| `get_presentation` | `/x-kix-contract-only/read/get_presentation` | `get_presentation` | yes | `TRANSPORT_BOUND_ONLY` |
| `get_settlement` | `/x-kix-contract-only/read/get_settlement` | `get_settlement` | yes | `TRANSPORT_BOUND_ONLY` |
| `get_operation_recovery` | `/x-kix-contract-only/read/get_operation_recovery` | `get_operation_recovery` | no | `TRANSPORT_BOUND_ONLY` |

The four shared suffixes are resolved by transport tuple, not by bare name.
`get_listing`, `get_right`, `get_presentation` and `get_settlement` are SDK
actions **for the local-call point query** under `read-model-reference-1`; the
same names on the dedicated `/read/` paths are separate transport bindings
under `commerce-resale-read-transport-1`. `list_open_listings` and
`get_operation_recovery` are exclusive to the resale routes and appear in no
generated SDK action, `READ_COMMAND_MACHINES` key or contract-only catalogue
entry.

## Ten generated SDK read actions

`get_show`, `get_booking`, `get_right`, `get_presentation`, `get_listing`,
`get_admission`, `get_credential`, `get_settlement`, `get_credit_advance`,
`get_credit_claim`.

Catalogue counts remain 94 commands (40 core, 44 FSM, 10 read actions).

## Unchanged grants and `NOT_BOUND` names

| Item | Recorded value |
| --- | --- |
| `read-model-reference-1` | `grants: "none"`, `HOLD_SEMANTIC` |
| `commerce-resale-read-transport-1` | `grants: "local fixture resale reads only"` |
| `list_shows`, `list_bookings` | `NOT_BOUND`, owner `Astra` |
| Seven product screen reads | `NOT_BOUND`, owner `Product/Protocol` |

No `NOT_BOUND` name, owner or blocker changes. No route name or SDK action is
among the `NOT_BOUND` names.

## Non-claims

- No semantic conformance, N/N−1 compatibility, production fitness, durability,
  legal conclusion, audit or approval is claimed.
- No command, route, client action, endpoint, catalogue entry, manifest,
  profile, OpenAPI document or policy value is added or changed.
- Transport binding is not SDK binding, and an SDK-boundary characterization
  is not a protocol decision.
