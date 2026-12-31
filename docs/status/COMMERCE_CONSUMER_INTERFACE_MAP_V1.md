# Commerce consumer interface map v1 (non-normative)

## Basis and precedence

**Non-normative, builder-authored consumer interface map (integration step 2).**
The [development plan](../DEVELOPMENT_PLAN.md),
[Model 1 authority decision](../decisions/AUTHORITY_MODEL_1.md), and cited
contracts retain precedence. This map joins existing published records without
modifying any contract, catalogue, manifest, profile, vector, fixture, SDK
output, or locked kernel file. It creates no command or route, resolves no
`UNDETERMINED` policy value, and grants no semantic or production approval.

- Machine-readable record: [`COMMERCE_CONSUMER_INTERFACE_MAP_V1.json`](COMMERCE_CONSUMER_INTERFACE_MAP_V1.json) (`record_schema_version: "kix-commerce-consumer-interface-map/1"`, `record_kind: "NON_NORMATIVE_CONSUMER_INTERFACE_MAP"`, `normative: false`)
- Record date: `2026-12-08`
- Task: `plan-commerce-consumer-interface-map` (dependencies: none)
- Observed local `origin/main` and base commit: `5440f8d6900906a2026bb2a58694d724ed814854` (cached local worktree refs; `git fetch origin main` was not run under the supervisor no-network rule, so remote freshness is unverified)
- Stdlib checker: [`scripts/check_commerce_consumer_interface_map.py`](../../scripts/check_commerce_consumer_interface_map.py)
- Joined source records (pinned by SHA-256 and Git blob in the JSON record, unchanged):
  - [`COMMERCE_CONSUMER_BINDING_INDEX_V1.json`](COMMERCE_CONSUMER_BINDING_INDEX_V1.json)
  - [`COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json`](COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json)
  - [`sdk/compat/profiles/read-model-reference-1.profile.json`](../../sdk/compat/profiles/read-model-reference-1.profile.json)
  - [`COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)
  - [`COMMERCE_READ_NAME_COVERAGE_V1.json`](COMMERCE_READ_NAME_COVERAGE_V1.json)
  - [`COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json)
  - [`docs/contracts/READ_MODEL_QUERIES.md`](../contracts/READ_MODEL_QUERIES.md)
  - [`COMMERCE_RESALE_READ_TRANSPORT.md`](COMMERCE_RESALE_READ_TRANSPORT.md)
  - [`docs/contracts/openapi/kix-protocol.contract-only.openapi.json`](../contracts/openapi/kix-protocol.contract-only.openapi.json)
  - [`docs/contracts/openapi/kix-protocol.integration-gate.openapi.json`](../contracts/openapi/kix-protocol.integration-gate.openapi.json)
  - [`reference/v0.3-rc1/protocol_contract.json`](../../reference/v0.3-rc1/protocol_contract.json)
  - [`docs/contracts/openapi/fsm-command-contract.json`](../contracts/openapi/fsm-command-contract.json)

## Summary counts

| Surface | Total | Breakdown / disposition | Published profile / grant |
| --- | --- | --- | --- |
| Write command catalogue (`POST /x-kix-contract-only/local-call`) | 84 | 40 core + 44 FSM; 28 `SEMANTIC_CONFORMANCE` + 56 `HOLD_SEMANTIC` | `commerce-fixture-8ba7f6c-1` (`commerce-fixture-tuples-only: see commerce-fixture-qualification-table`) for the 28; historical `bootstrap-2` (`catalogue-schema-binding only`) for the 56 |
| Live read-model catalogue (`POST /x-kix-contract-only/local-call`) | 94 | 40 core + 44 FSM + 10 point queries; all `HOLD_SEMANTIC` | `read-model-reference-1` (`grants: "none"`, `HOLD_SEMANTIC`) |
| Owner-decided reads (`READ_MODEL_QUERIES.md`) | 13 | 11 `BOUND` (10 local-call + 1 resale route) + 2 `NOT_BOUND` (`list_shows`, `list_bookings`) | `read-model-reference-1` (`none`) for 10; `commerce-resale-read-transport-1` (`local fixture resale reads only`) for `list_open_listings`; Astra blocker for 2 |
| Dedicated resale read routes (`POST /x-kix-contract-only/read/<query>`) | 6 | 5 data routes + 1 recovery route (`get_operation_recovery`, outside the 13); all `BOUND` | `commerce-resale-read-transport-1` (`local fixture resale reads only`) |
| Pending Commerce product screen reads | 7 | 7 `NOT_BOUND` (0 `BOUND`) | No binding; Product/Protocol blockers |
| Companion evidence write pack families | 21 | 467 indexed pack entries across 21 families | Non-normative companion index (`COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`) |
| Companion evidence indexed read pairs | 97 | 97 indexed read pairs across 34 read-pair fixtures | Non-normative companion index (`COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`) |

## Dispositions

- `SEMANTIC_CONFORMANCE`: Scoped fixture conformance under `commerce-fixture-8ba7f6c-1` (`grants: "commerce-fixture-tuples-only: see commerce-fixture-qualification-table"`) covering **only** the 28 listed actions at their listed fixture steps, contexts, and expected outcomes. Not blanket semantic qualification, N/N-1 compatibility, external consumer acceptance, or production readiness.
- `HOLD_SEMANTIC`: Published and identity-pinned in the catalogue, but not qualified for semantic consumption (the 56 non-fixture write actions under historical `bootstrap-2` with `grants: "catalogue-schema-binding only"`, and the 94-action live `read-model-reference-1` catalogue and its 10 point queries with `grants: "none"`).
- `BOUND`: Resolved to exactly one row in `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` by exact `(manifest_sha256, method, path, query)` with the profile's published grant. Records transport resolution only; does not override `HOLD_SEMANTIC` on `read-model-reference-1` or widen local fixture resale grants.
- `NOT_BOUND`: Named by `READ_MODEL_QUERIES.md` or Commerce product screen needs with no published binding, catalogue entry, route, or fallback. Governed by the missing-read rule below.

## Write catalogue (84 commands: 28 `SEMANTIC_CONFORMANCE`, 56 `HOLD_SEMANTIC`)

All 84 write commands invoke `POST /x-kix-contract-only/local-call` with envelope `{operationId, actor, action, body}`.

- **Core commands (40):** `request_schema_ref` is `reference/v0.3-rc1/protocol_contract.json#/commands/<name>`; `response_ref` is `docs/contracts/openapi/kix-protocol.contract-only.openapi.json#/x-kix-reference-receipt-observed` (`OBSERVED_KEYS_ONLY`, response not schemaed); `request_subject` is `null` because `protocol_contract.json` declares no single `subject_field`. All 40 carry `binding_status: BOOTSTRAP_SCHEMA_BOUND`, `disposition: HOLD_SEMANTIC`, and `grant: "catalogue-schema-binding only"`.
- **FSM commands (44):** `request_schema_ref` is `docs/contracts/openapi/fsm-command-contract.json#/commands/<name>/schema`; `response_ref` is `docs/contracts/openapi/kix-protocol.integration-gate.openapi.json#/paths/~1x-kix-contract-only~1local-call/post/responses/200` (`DESCRIBED_ONLY`, response not schemaed); `request_subject` is `body.<subject_field>` from `fsm-command-contract.json`.
  - **28 `SEMANTIC_CONFORMANCE` actions** (manifest `sdk/compat/manifests/manifest.commerce-fixture-8ba7f6c-1.json`, SHA-256 `76ea72c6249ec0f90cb426dfbb8efda8308610f79c4f0ac6ff0a2445cab59a4f`, `grant: "commerce-fixture-tuples-only: see commerce-fixture-qualification-table"`):

| Action | Historical binding status | Request subject | Body schema SHA-256 (prefix) | Qualified fixture contexts (steps) |
| --- | --- | --- | --- | --- |
| `settlement_initiate` | `MOCK_EVIDENCE` | `body.settlement_id` | `0bf147620349…` | `booking-resale` (`settle-resale-initiate`), `booking-refund` (`settle-cancel-initiate`, `settle-fail-initiate`, `settle-refund-initiate`) |
| `settlement_authorize` | `MOCK_EVIDENCE` | `body.settlement_id` | `ad6453724590…` | `booking-resale` (`settle-resale-authorize`), `booking-refund` (`settle-refund-authorize`) |
| `settlement_capture` | `MOCK_EVIDENCE` | `body.settlement_id` | `ad6453724590…` | `booking-resale` (`settle-resale-capture`), `booking-refund` (`settle-refund-capture`) |
| `settlement_commit` | `MOCK_EVIDENCE` | `body.settlement_id` | `a13234c0c0a1…` | `booking-resale` (`settle-resale-commit`) |
| `settlement_fail` | `MOCK_EVIDENCE` | `body.settlement_id` | `84bbe720ecfc…` | `booking-refund` (`settle-fail`) |
| `settlement_cancel` | `MOCK_EVIDENCE` | `body.settlement_id` | `84bbe720ecfc…` | `booking-refund` (`settle-cancel`) |
| `settlement_distribute` | `MOCK_EVIDENCE` | `body.settlement_id` | `c74d1c514c44…` | `booking-resale` (`distribute-resale`) |
| `settlement_bind_refund` | `MOCK_EVIDENCE` | `body.settlement_id` | `45235b909ae9…` | `booking-refund` (`bind-refund`) |
| `settlement_observe_mock_cancel_acceptance` | `MOCK_EVIDENCE` | `body.settlement_id` | `20df2f2bb291…` | `booking-refund` (`observe-mock-acceptance`) |
| `reservation_set_clock` | `MOCK_EVIDENCE` | `body.subject_id` | `bf0afd0119ee…` | `booking-resale` (`reservation-clock`), `booking-admission` (`reservation-clock`), `booking-refund` (`reservation-clock`), `resale-market` (`reservation-clock`) |
| `reservation_register_show` | `MOCK_EVIDENCE` | `body.show_id` | `8e6c3560ca19…` | `booking-resale` (`register-show`), `booking-admission` (`register-show`), `booking-refund` (`register-show`), `resale-market` (`market-show`) |
| `reservation_hold` | `MOCK_EVIDENCE` | `body.reservation_id` | `14c48858f0f7…` | `booking-resale` (`hold-occupied-slot`, `hold-over-capacity`, `reserve-A`), `booking-admission` (`reserve-B`), `booking-refund` (`reserve-C`), `resale-market` (`market-reserve`) |
| `reservation_confirm` | `MOCK_EVIDENCE` | `body.order_id` | `f8431c8863ce…` | `booking-resale` (`order-A`), `booking-admission` (`order-B`), `booking-refund` (`order-C`), `resale-market` (`market-order`) |
| `reservation_cancel` | `MOCK_EVIDENCE` | `body.reservation_id` | `45148ac3e391…` | `booking-resale` (`cancel-after-payment`), `booking-admission` (`cancel-after-payment`), `booking-refund` (`cancel-C`) |
| `reservation_observe_payment` | `MOCK_EVIDENCE` | `body.order_id` | `4e771c1ba66f…` | `booking-resale` (`payment-A`), `booking-admission` (`payment-B`), `resale-market` (`market-primary-payment`) |
| `reservation_issue` | `MOCK_EVIDENCE` | `body.issuance_id` | `a167d86a47ab…` | `booking-resale` (`issue-A`), `booking-admission` (`issue-B`), `booking-refund` (`issue-cancelled`), `resale-market` (`market-issue`) |
| `resale_set_clock` | `MOCK_EVIDENCE` | `body.subject_id` | `bf0afd0119ee…` | `booking-resale` (`resale-clock`), `resale-market` (`resale-clock`) |
| `resale_adopt_issued` | `MOCK_EVIDENCE` | `body.right_id` | `dee351ea6f86…` | `booking-resale` (`adopt-A`), `resale-market` (`market-adopt`) |
| `resale_list_resale` | `MOCK_EVIDENCE` | `body.listing_id` | `e473ec3e0452…` | `booking-resale` (`list-A`), `resale-market` (`market-list`) |
| `resale_hold_buy` | `MOCK_EVIDENCE` | `body.hold_id` | `6e104dde132e…` | `booking-resale` (`hold-A`), `resale-market` (`market-hold`) |
| `resale_cancel_listing` | `BOOTSTRAP_SCHEMA_BOUND` | `body.listing_id` | `34988b5212ce…` | `resale-market` (`market-cancel`) |
| `resale_observe_resale_payment` | `MOCK_EVIDENCE` | `body.listing_id` | `5d7aada1d9aa…` | `booking-resale` (`resale-payment-A`), `resale-market` (`market-pay`) |
| `resale_bind_settlement` | `MOCK_EVIDENCE` | `body.listing_id` | `c4e794968264…` | `booking-resale` (`bind-resale`) |
| `resale_accept_resale` | `MOCK_EVIDENCE` | `body.transfer_id` | `0f5cda3bc4cf…` | `booking-resale` (`accept-A`, `accept-A-before-commit`), `resale-market` (`market-accept`) |
| `admission_set_clock` | `MOCK_EVIDENCE` | `body.subject_id` | `bf0afd0119ee…` | `booking-admission` (`admission-clock`) |
| `admission_adopt_issued` | `MOCK_EVIDENCE` | `body.right_id` | `dee351ea6f86…` | `booking-admission` (`adopt-B`) |
| `admission_authorize_admission` | `MOCK_EVIDENCE` | `body.admission_id` | `17a2f0b70d18…` | `booking-admission` (`authorize-B`) |
| `admission_consume` | `MOCK_EVIDENCE` | `body.consume_id` | `13c65c9fdb26…` | `booking-admission` (`consume-B`, `double-consume`) |

  - **16 `HOLD_SEMANTIC` FSM actions** (`binding_status: BOOTSTRAP_SCHEMA_BOUND`, `grant: "catalogue-schema-binding only"`): `settlement_observe_statement`, `reservation_release`, `reservation_bind_settlement`, `reservation_authorize_admission`, `reservation_consume`, `resale_release_hold`, `resale_close`, `credit_offer`, `credit_approve`, `credit_reject`, `credit_cancel`, `credit_bind_settlement`, `credit_draw`, `credit_repay`, `credit_close`, `credit_default`. (Full per-action records for all 84 commands are in `COMMERCE_CONSUMER_INTERFACE_MAP_V1.json#/write_catalogue/items`.)

## Live `read-model-reference-1` catalogue (94 actions: 40 core + 44 FSM + 10 point queries)

- Profile revision: `read-model-reference-1`
- Manifest: `sdk/compat/manifests/manifest.read-model-reference-1.json` (SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`)
- Grants / status: `grants: "none"`, `semantic_status: "HOLD_SEMANTIC"`
- Point queries (10, all on `POST /x-kix-contract-only/local-call`, `disposition: HOLD_SEMANTIC`, `grant: "none"`, `response_ref: docs/contracts/openapi/kix-protocol.contract-only.openapi.json#/x-kix-read-response-observed`):
  `get_show` (`body.show_id`), `get_booking` (`body.reservation_id`), `get_right` (`body.right_id`), `get_presentation` (`body.right_id`), `get_listing` (`body.listing_id`), `get_admission` (`body.right_id`), `get_credential` (`body.right_id`), `get_settlement` (`body.settlement_id`), `get_credit_advance` (`body.advance_id`), `get_credit_claim` (`body.claim_id`). Each request schema is `docs/contracts/openapi/kix-protocol.contract-only.openapi.json#/components/schemas/<name>`.

## Owner-decided reads (13: 11 `BOUND`, 2 `NOT_BOUND`)

Every `BOUND` entry resolves to **exactly one** row in `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` by `(manifest_sha256, method, path, query)` with the profile's published grant. Dual-transport names (`get_listing`, `get_right`, `get_presentation`, `get_settlement`) remain distinct across transports with zero cross-transport fallback.

| Read name | Disposition | Profile revision | Method & path | Request subject | Request / response refs | Grant or owner / blocker |
| --- | --- | --- | --- | --- | --- | --- |
| `get_show` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.show_id` | `contract-only#/components/schemas/get_show` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_booking` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.reservation_id` | `contract-only#/components/schemas/get_booking` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_right` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.right_id` | `contract-only#/components/schemas/get_right` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_presentation` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.right_id` | `contract-only#/components/schemas/get_presentation` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_listing` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.listing_id` | `contract-only#/components/schemas/get_listing` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_admission` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.right_id` | `contract-only#/components/schemas/get_admission` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_credential` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.right_id` | `contract-only#/components/schemas/get_credential` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_settlement` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.settlement_id` | `contract-only#/components/schemas/get_settlement` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_credit_advance` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.advance_id` | `contract-only#/components/schemas/get_credit_advance` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `get_credit_claim` | `BOUND` | `read-model-reference-1` | `POST /x-kix-contract-only/local-call` | `body.claim_id` | `contract-only#/components/schemas/get_credit_claim` · `#/x-kix-read-response-observed` | `none` (`HOLD_SEMANTIC`) |
| `list_open_listings` | `BOUND` | `commerce-resale-read-transport-1` | `POST /x-kix-contract-only/read/list_open_listings` | `null` | `integration-gate#/paths/~1x-kix-contract-only~1read~1list_open_listings/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `local fixture resale reads only` |
| `list_shows` | `NOT_BOUND` | — | — | — | — | Astra — summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |
| `list_bookings` | `NOT_BOUND` | — | — | — | — | Astra — summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |

## Dedicated `commerce-resale-read-transport-1` routes (6 total: 5 data routes + 1 recovery route)

- Profile revision: `commerce-resale-read-transport-1`
- Manifest: `sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json` (SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`)
- Grant: `"local fixture resale reads only"`
- Count accounting: the authoritative transport index and integration-gate OpenAPI publish **six** `/x-kix-contract-only/read/<query>` routes total — five resale data routes plus `get_operation_recovery` (which sits outside the 13 owner-decided read names and carries `retry_granted: false` across all three response variants `ACCEPTED`, `CUT_AVAILABLE`, and `UNKNOWN`).

| Route / query | Role | Method & path | Request subject | Request / response schema refs (`integration-gate.openapi.json`) | Disposition & grant |
| --- | --- | --- | --- | --- | --- |
| `list_open_listings` | Data route (also 11th owner-decided read) | `POST /x-kix-contract-only/read/list_open_listings` | `null` | `#/paths/~1x-kix-contract-only~1read~1list_open_listings/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `BOUND` · `local fixture resale reads only` |
| `get_listing` | Data route | `POST /x-kix-contract-only/read/get_listing` | `listing_id` | `#/paths/~1x-kix-contract-only~1read~1get_listing/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `BOUND` · `local fixture resale reads only` |
| `get_right` | Data route | `POST /x-kix-contract-only/read/get_right` | `right_id` | `#/paths/~1x-kix-contract-only~1read~1get_right/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `BOUND` · `local fixture resale reads only` |
| `get_presentation` | Data route | `POST /x-kix-contract-only/read/get_presentation` | `right_id` | `#/paths/~1x-kix-contract-only~1read~1get_presentation/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `BOUND` · `local fixture resale reads only` |
| `get_settlement` | Data route | `POST /x-kix-contract-only/read/get_settlement` | `listing_id` | `#/paths/~1x-kix-contract-only~1read~1get_settlement/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `BOUND` · `local fixture resale reads only` |
| `get_operation_recovery` | Recovery route (outside the 13; `ACCEPTED` / `CUT_AVAILABLE` / `UNKNOWN`, `retry_granted: false`) | `POST /x-kix-contract-only/read/get_operation_recovery` | `subject` | `#/paths/~1x-kix-contract-only~1read~1get_operation_recovery/post/requestBody/content/application~1json/schema` · `.../responses/200/content/application~1json/schema` | `BOUND` · `local fixture resale reads only` |

## Pending product screen reads (7 `NOT_BOUND`)

| Screen need | Disposition | Owner | Blocker |
| --- | --- | --- | --- |
| Product search | `NOT_BOUND` | Product/Protocol | product identity and filters pending Product/Protocol decision |
| Product detail | `NOT_BOUND` | Product/Protocol | product-to-listing association pending Product/Protocol decision |
| Variant selector | `NOT_BOUND` | Product/Protocol | variant identifiers pending Product/Protocol decision |
| Bid and ask quotes | `NOT_BOUND` | Product/Protocol | quote sides and expiry pending Product/Protocol decision |
| Offers | `NOT_BOUND` | Product/Protocol | offer visibility and pagination pending Product/Protocol decision |
| Trade history | `NOT_BOUND` | Product/Protocol | trade-history visibility pending Product/Protocol decision |
| Price series | `NOT_BOUND` | Product/Protocol | price-series units and windows pending Product/Protocol decision |

## Companion evidence coverage (21 write pack families, 97 indexed read pairs)

Source: [`COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json) (SHA-256 `5c9b3cb1c0fd25ef0ec3e5647a9e4dd896d04edce9d37940212d7105a6c0a1a7`, validated by `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`).

- **21 write pack families** (467 total indexed entries): `journey`, `temporal`, `historical`, `entry_resale_order`, `bound_issuance`, `bound_resale`, `resale_expiry`, `admission_cancellation`, `hold_release`, `linked_refund`, `late_payment_after_cancel`, `payment_ref_scope`, `resale_buyer_release`, `admission_replay_after_resale`, `replaced_admission_binding`, `admission_journal_after_transfer`, `cross_order_issuance`, `two_gate_admission`, `credential_read_after_resale`, `refund_after_resale_transfer`, `cancel_refusal_after_issue`.
- **97 indexed read pairs** across 34 read-pair fixtures linking write checkpoints and lost-reply histories to published transport bindings under their respective grants.

## Missing-read rule

**No `NOT_BOUND` read may resolve to a write command, another transport, or a fallback.**

- Applies to both Astra-owned `NOT_BOUND` reads (`list_shows`, `list_bookings`) and all seven Product/Protocol product screen reads (`Product search`, `Product detail`, `Variant selector`, `Bid and ask quotes`, `Offers`, `Trade history`, `Price series`).
- No `NOT_BOUND` entry may carry any binding, transport, command, route, or fallback key (`action`, `binding`, `command`, `fallback`, `grants`, `manifest_sha256`, `method`, `path`, `profile_revision`, `query`, `replacement`, `route`, `substitute`).
- No `NOT_BOUND` name may appear as a `query` in any transport-index row.
- Consumers must never substitute write commands (for example `resale_list_resale`, `create_listing`, `offer_gift`, `settle_capture`, or `admit`) or cross-transport routes when a read is `NOT_BOUND`.

## Verification

```bash
python3 scripts/check_commerce_consumer_interface_map.py
python3 scripts/check_commerce_consumer_interface_map.py --self-test
```

The stdlib checker recomputes all 12 source SHA-256 and Git-blob pins and all three manifest digests, re-derives the 84/28 write commands, 94/40/44/10 read-model catalogue, 13 owner-decided reads (11/2), 6 resale routes (5 data + 1 recovery), 7 product reads, 21 write pack families, and 97 indexed read pairs, verifies every JSON-Pointer ref resolves, enforces unique `(manifest_sha256, method, path, query)` resolution and grant matching for every `BOUND` read, and refuses duplicates, missing entries, cross-transport swaps, write-as-read substitutions, and status promotions.

## Non-claims

- This map is non-normative, builder-authored navigation only; it creates no command, route, catalogue, manifest, profile, vector, or SDK output.
- `SEMANTIC_CONFORMANCE` covers only the 28 listed actions at their listed fixture steps, contexts, and expected outcomes under `commerce-fixture-8ba7f6c-1`; the other 56 write actions, unlisted steps/contexts, and all 94 `read-model-reference-1` actions remain `HOLD_SEMANTIC`.
- `get_operation_recovery` returns process-local fixture evidence with `retry_granted: false` for all variants (`ACCEPTED`, `CUT_AVAILABLE`, `UNKNOWN`); unresolved `UNKNOWN` outcomes stay fenced with no polling, automatic retry, or replacement writes.
- `list_shows`, `list_bookings`, and all seven product screen needs remain `NOT_BOUND`; no policy value, visibility, limit, pagination, sort key, or product identity is decided.
- External `kix-commerce-apps` acceptance remains `UNVERIFIED`.
- SD1 remains User-owned and `OPEN` (`docs/status/OPEN_USER_DECISIONS_20261026_SDK_COMPAT_ADDENDUM.md`); no waiver or verifier order is chosen here.
- No production readiness, durability, distributed fencing, real funds, real PG/bank/KYC calls, public endpoints, Sui testnet/mainnet, chain finality, N/N-1 compatibility, or capability-grade promotion is claimed.
