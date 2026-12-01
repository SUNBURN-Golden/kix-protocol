# Commerce resale read transport handoff

This mapping covers the 13 `NOT_BOUND` rows from Commerce PR #146. Each bound route is an in-memory loopback `POST` under `/x-kix-contract-only/read/`; the value below is its route suffix and integration OpenAPI `operationId`. The local TypeScript SDK exposes the pinned 94-command catalogue (40 core, 44 FSM, and 10 point queries) and does not add these six resale read routes. [Commerce PR #146 rows](https://github.com/SUNBURN-Golden/kix-commerce-apps/blob/9a55fe4e257376f9db3f877a11b65e3ecc43c661/docs/kix-resale-journey-binding-change-requests.md) · [Owner decision](../decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

| Commerce screen need | Local route or disposition | Input besides `actor` |
| --- | --- | --- |
| Open listings | `list_open_listings` | Optional `limit`, `cursor`, `minimum_watermark` |
| Product search | product decision pending | |
| Listing detail | `get_listing` | `listing_id`, optional `minimum_watermark` |
| Product detail | product decision pending | |
| Variant selector | product decision pending | |
| Bid and ask quotes | product decision pending | |
| Offers | product decision pending | |
| Trade history | product decision pending | |
| Price series | product decision pending | |
| Current holder and right version | `get_right` | `right_id`, optional `minimum_watermark` |
| Presentation after transfer | `get_presentation` | `right_id`, `version`, `holder_role`, optional `minimum_watermark` |
| Active settlement | `get_settlement` | `listing_id`, optional `minimum_watermark` |
| Uncertain operation recovery | `get_operation_recovery` | `operation_id` or `trace_id`, `subject` (`action`, `field`, `id`), and either `through` or `request_cut: true` |

For a lost reply or write deadline, call `get_operation_recovery` on the same running gate with the original write's fixture actor, operation ID or request trace, typed subject, and `request_cut: true`. Use `transfer_id` as the subject field for `resale_accept_resale` and `settlement_id` for `settlement_initiate`. A matching retained acceptance returns `CUT_AVAILABLE` with a signed source watermark, even if settlement initiation finished before the listing was bound. Send the same actor, identity and subject with that `accepted_through` verbatim as `through`, omitting `request_cut`. A cut already obtained from a same-source read is also valid if it covers the acceptance. The worker may return `CORE_BUSY` while it is still handling the write. A cut from before acceptance leaves the result `UNKNOWN`. `ACCEPTED` carries the exact first receipt as local fixture evidence. Recovery grants zero retry authority. [Request and response schemas](../contracts/openapi/kix-protocol.integration-gate.openapi.json)

The recovery request-shape companion checks all 16 identity and watermark field combinations against the pinned OpenAPI and the socket-free gate. Each request starts with the actor and typed subject from the referenced write fixture. The `present` list supplies the remaining keys, with `request_cut` set to `true` except in the explicit false control. Run the two cut rows first. Each `through_from` names a cut row and its `/accepted_through` response field. Copy that process-local watermark verbatim into `through` on the same gate. [Recovery request-shape vectors](../../sdk/conformance/vectors/commerce-recovery-request-shapes.vectors.json)

The recovery response-shape companion uses the `loss-after-dispatch` case of the socket-free settlement replay. Capture the first successful commit receipt before simulating the lost reply. After that loss, `request-cut` yields `CUT_AVAILABLE` and its process-local `accepted_through`. Pass that cut verbatim as `through` for `recover-first-receipt` on the same gate and compare its `ACCEPTED` receipt with the captured receipt. Use the pre-acceptance settlement cut for `stale-cut` to obtain bare `UNKNOWN`. Each full HTTP 200 response matches exactly one pinned OpenAPI branch. For each variant, apply `op` at `path` to a fresh copy of the reply named by `base`. A `value_from` names a genuine reply by ID and JSON Pointer, where the empty pointer selects the full reply. All seven variants match zero branches. [Recovery response-shape vectors](../../sdk/conformance/vectors/commerce-recovery-response-shapes.vectors.json) · [Settlement replay fixture](../../reference/booking_resale_admission/fixtures/commerce_resale_commit_recovery_handoff_v1.json)

The historical `resale-market/market-accept` receives `settlement_id: null` and `settlement_gate: UNBOUND`. The bound companion replays the qualified setup, initiates, authorizes, captures, and binds `settle-read-1`, then commits the mock settlement before transfer. Its settlement `trade_id` is `list-1`, the listing subject. It checks refusal for a conflicting binding, acceptance before commit, and reads whose binding points to an unrelated trade. The successful transfer receipt, listing read and settlement read agree on the same non-null ID. [Transport vectors](../../reference/read_model/vectors/resale-read-transport.json)

The point response companion replays that bound setup on one in-process gate and checks the complete HTTP 200 replies for `get_listing`, `get_right`, `get_presentation`, and `get_settlement`. Resolve each row's response schema by manifest digest, method, path, and query. Validate the fresh reply with its process-local `accepted_through` generation and token. Apply each variant to a detached copy. For the listing control, dispatch the request at `value_from.request_ref` on the same gate and use the full local-call reply, selected by the empty JSON Pointer. The companion sits outside the published manifest and profile and carries no grant. [Point response vectors](../../sdk/conformance/vectors/commerce-resale-point-responses.vectors.json) · [Published read bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits.ResalePointResponseTests
node --test --test-name-pattern='published resale point response schemas' sdk/conformance/conformance.test.mjs
```

The point watermark companion covers `get_listing`, `get_right`, `get_presentation`, and `get_settlement`. Resolve each route by manifest SHA-256, method, path, and query. Verify the `resale-read-transport` and `qualified-market-setup` input hashes in the manifest. Replay the envelopes named by `setup` in order on two fresh in-memory gates, `a` and `b`. Then run each `bound_companion` step in order using its `action` and `body`, `recovery.actor`, and `bound-<step id>` as the operation ID. Check the fixture's expected write refusals during replay. On `a`, capture the unwatermarked `seller-listing` and `settlement-organizer` replies immediately after `bind`. After `accept`, capture all four route baselines on each gate. Each capture names its gate, completed step, and `bound_reads` request ID. [Point watermark vectors](../../sdk/conformance/vectors/commerce-resale-point-watermarks.vectors.json)

Run the 16 requests on gate `a`. For each case, select the route by `query` and take the fixture request at that route's `read_id`. Both reply references use `<capture-id>#<JSON Pointer>`. Copy the full `/accepted_through` object selected by `minimum_watermark_from` verbatim into `minimum_watermark`. Current and strictly earlier same-source cuts return HTTP 200 with the current body selected by `body_from` and the current `accepted_through`. The `query_digest` includes the submitted minimum. A cut from the other source on `a` or the same source at the same journal position on `b` returns HTTP 422 with the complete body `{"error":"READ_WATERMARK_UNMET","rejected":true}`. The second gate's cut has a distinct generation and the same resale logical time. Each read preserves the fixture states and journals. The companion sits outside the published manifest and profile. The published grant is `local fixture resale reads only`.

The open-listings page companion resolves the HTTP 200 schema by manifest digest, method, path, and query. Replay the pinned resale-market setup on one socket-free gate. Send the `market-empty-after-transfer` fixture request immediately after `market-list`, before the buyer hold, and again immediately after the fixture's `original_transfer` (`market-accept`). The first page has one seven-field summary, and the second page is empty. Both replies have a null cursor and `truncated: false`. Validate the complete replies with their actual process-local watermarks at resale journal positions 3 and 6.

Apply each schema control to a fresh copy of the listed reply. For a `repeat` row, replace `body.entries` with that many independent copies of its sole summary. The schema accepts 100 entries and rejects 101, an added `seller_role`, and an omitted `amount`. The companion sits outside the published manifest and profile. The published grant is `local fixture resale reads only`. [Open-listings page vectors](../../sdk/conformance/vectors/commerce-listing-page-schema.vectors.json) · [Builder validation](../../validation/2026-12-01-plan-producer-listing-page-schema/README.md)

The missing-subject companion resolves each `POST` by manifest digest, method, path and query. Local-call returns HTTP 422 with `UNKNOWN_LISTING` for `get_listing`, `UNKNOWN_RIGHT` for `get_right` and `get_presentation`, and `UNKNOWN_SETTLEMENT` for `get_settlement`. The four resale routes return HTTP 404 with `NOT_FOUND`. Local-call settlement selects `body.settlement_id`. The resale route selects `listing_id` and follows the listing's settlement binding. The vector records the complete refusal bodies for socket-free fixture replay. [Read refusal vectors](../../sdk/conformance/vectors/commerce-read-refusals-by-transport.vectors.json)

The existing qualified `booking-resale/accept-A` journey binds `listing-A` to `settle-resale` with the distinct trade ID `trade-resale-A`. The HTTP regression replays the original vectors and checks the captured and committed settlement views, organizer and debtor access, and seller refusal. [Qualified Commerce vectors](../../sdk/conformance/vectors/commerce-fixture-tuple.vectors.json)

## Source tuple and supervisor handoff

Historical `bootstrap-2` and `commerce-fixture-8ba7f6c-1` checks read their original gate bytes from `sdk/conformance/fixtures/bootstrap-2-inputs.json.gz`. The `read-model-reference-1` tuple bound the gate document before these read routes. Its gate bytes are archived at `sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json`, and `npm --prefix sdk run verify-compat` selects them with `--integration-gate-input`. The verifier defaults to the current tree's gate bytes. Mixing them with a historical manifest yields `integration_gate bytes drift`. The six `/x-kix-contract-only/read/<operationId>` routes are addressed by path. Four of them share a name with an approved local-call point query (`get_listing`, `get_right`, `get_presentation`, `get_settlement`). The two transports stay separate: the read route applies the resale fixture schema and actor scope, and the local-call query returns the reference `view*` result.

The read release manifest binds a producer source commit and tree. The profile can be prepared with `node sdk/generate/generate_resale_read_manifest.mjs --profile-only`. For a review fix to this unpublished tuple, remove the superseded draft manifest and SHA-256 sidecar before committing the producer source. The producer commit contains the code, OpenAPI, SDK evidence and vectors, including the prepared profile. Run these commands offline from that source worktree and include the emitted manifest and sidecar in the same delivery PR. The final delivery tree, with the manifest and sidecar excluded, should match the producer tree. Record CI and review for the final delivery head separately.

```sh
python3.12 -B scripts/check_sdk_client.py
node sdk/generate/generate_resale_read_manifest.mjs --source "$(git rev-parse HEAD)"
node sdk/compat/verify_compat.mjs \
  --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json \
  --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1
```

This profile covers the local read transport evidence. Expanded HTTP writes still require the applicable exact write qualification and rollout decision. Fixture outcomes do not prove real payment, ownership, admission, production readiness, or consumer acceptance.

## Product follow-up

The seven product rows remain `NOT_BOUND` pending Product / Protocol decisions about product identity and filters, product-to-listing association, variant identifiers, quote sides and expiry, offer visibility and pagination, trade-history visibility, and price-series units and windows. Market matching also needs a product decision and is outside the six local routes.
