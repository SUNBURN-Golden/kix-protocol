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

The recovery retention companion resolves `get_operation_recovery` by manifest digest, method, path and query. On one fresh socket-free gate, use the actor, typed subject and first write body from `write_ref`. For each `resale_set_clock` write, append its one-based number to the operation, trace and idempotency key prefixes, and set `now_ms` to that number. Capture the original replies for writes 1, 2 and 129.

After 128 acceptances, request a cut by receipt 1's operation ID. Copy the complete `accepted_through` verbatim into `through` for both selectors and recover the full first receipt. After acceptance 129, request a fresh cut by receipt 129's operation ID on the same gate. With that cut, both selectors for receipt 1 return HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. Both selectors for receipts 2 and 129 still return their complete original receipts. In this replay, `UNKNOWN` records loss of the retained recovery evidence and grants zero retry authority. The two cut requests and eight lookups append zero journal entries. The companion sits outside the published manifest and profile. [Recovery retention vectors](../../sdk/conformance/vectors/commerce-recovery-retention-boundary.vectors.json) · [Builder validation](../../validation/2026-12-01-plan-producer-recovery-retention-boundary/README.md)

The recovery identity companion resolves `get_operation_recovery` and `list_open_listings` by manifest digest, method, path and query. On one fresh socket-free gate, use the actor, typed subject and first write body from `write_ref`. Replay `write_count` `resale_set_clock` writes numbered from one, each appending its number to the operation, trace and idempotency key prefixes and setting `now_ms` to that number. Writes 1 through `filled_writes` fill the published identity index with two entries each, so write `filled_writes` (1,024) is the last write whose identities receive recovery evidence.

Send `list_open_listings` with only the fixture actor. Copy the complete `accepted_through` from that reply verbatim into `through` for every lookup. Both selectors for write 1,024 recover its exact first receipt with that cut. Both selectors for write 1,025 return HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. Its non-duplicate `set_clock` receipt and resale journal position 1,025 confirm acceptance. The full index has no entries for the two new identities and the recovery response grants zero retry authority. The one cut read and four lookups append zero journal entries. The companion uses the published `local fixture resale reads only` grant and sits outside the published manifest and profile. [Recovery identity-limit vectors](../../sdk/conformance/vectors/commerce-recovery-identity-limit.vectors.json) · [Builder validation](../../validation/2026-12-02-plan-plan-producer-recovery-identity-limit/README.md)

The single-identifier conflict companion resolves `get_operation_recovery` by manifest digest, method, path and query. Verify the digest of the pinned vector before resolving `write_ref`. Run each case on a fresh socket-free gate. Accept the fixture's first `resale_set_clock` write with both original identifiers and save its complete receipt. Submit the conflicting body with the same FSM idempotency key. In `reuse-operation-id`, keep `queued-clock` and send trace `single-conflict-new-trace`. In `reuse-trace-id`, send operation ID `single-conflict-new-op` and keep trace `queued-clock-trace`. Both conflicts return HTTP 422 `IDEMPOTENCY_CONFLICT` and leave one resale journal entry. [Single-identifier conflict vectors](../../sdk/conformance/vectors/commerce-recovery-single-id-conflict.vectors.json)

After each refusal, send `request_cut: true` first with the untouched original identifier. Use the fixture actor and typed subject with exactly one selector in each read. The untouched identifier returns `CUT_AVAILABLE` at resale journal position and logical time 1. Pass the complete `accepted_through`, including generation and token, verbatim as `through` for all three lookups on the same gate. The untouched identifier returns `ACCEPTED` with the same cut and the complete first receipt. The reused identifier and the fresh identifier on the refused write each return bare `{"status":"UNKNOWN","retry_granted":false}` in both read forms. All twelve reads append zero journal entries and grant zero retry authority. The companion sits outside the published manifest and profile. The grant is `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`. [Builder validation](../../validation/2026-12-02-plan-producer-recovery-single-id-conflict/README.md)

The recovery generation companion resolves `get_operation_recovery` by manifest digest, method, path and query. Verify the manifest, integration OpenAPI and `resale-read-transport` fixture hashes before resolving their pointers. On two fresh in-memory gates, accept the `resale_set_clock` write at `write_ref` with the same actor, operation ID, trace ID, idempotency key and typed subject. Use `first_body` on gate `a` at logical time 1 and `conflicting_body` on gate `b` at logical time 2. Save each full first receipt under its `receipt_id`. Run `advance` on both gates with fresh identifiers and idempotency key. Both gates reach logical time 3 and resale journal position 2 before any cut request. [Recovery generation vectors](../../sdk/conformance/vectors/commerce-recovery-generation.vectors.json)

Request a cut on each gate with `request_cut: true`, the original actor and typed subject, and one original identifier per request. Each capture returns `CUT_AVAILABLE` and a complete resale cut at position 2 and time 3. The gates have distinct generations. Each `through_from` selects `/accepted_through` from its named capture. Pass that cut verbatim as `through` with the same selector and omit `request_cut`.

| Lookup gate | Cut from gate `a` | Cut from gate `b` |
| --- | --- | --- |
| `a` | `ACCEPTED` with gate `a`'s first receipt at time 1 | Bare `UNKNOWN` |
| `b` | Bare `UNKNOWN` | `ACCEPTED` with gate `b`'s first receipt at time 2 |

The matrix applies to both `operation_id` and `trace_id`. All eight lookups return HTTP 200. Local successes echo the submitted cut and carry the exact first receipt. Foreign lookups return exactly `{"status":"UNKNOWN","retry_granted":false}`. The four cut requests and eight lookups preserve the fixture states and journals and grant zero retry authority. Swapping only the expected receipt references fails the full-receipt comparison on all four local lookups. The companion sits outside the published manifest and profile. The grant is `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`. [Builder validation](../../validation/2026-12-03-plan-plan-producer-recovery-generation/README.md)

The recovery selector identity companion resolves `get_operation_recovery` by manifest digest, method, path and query. Verify the manifest, integration OpenAPI and `resale-read-transport` fixture hashes before resolving their pointers. On one socket-free gate, use actor `fixture` and the typed `resale_set_clock` subject at `write_ref`. Accept `w1` with `first_body`, operation `A`, trace `B` and idempotency key `selector-clock-1`. Then accept `w2` with `conflicting_body`, operation `B`, trace `A` and key `selector-clock-2`. After each acceptance, save the full first receipt and immediately request a cut with that write's `operation_id` and `request_cut: true`. Each reply returns `CUT_AVAILABLE` and a complete resale watermark in the same generation. The first cut is at journal position and logical time 1, and the second is at position and time 2. [Recovery selector identity vectors](../../sdk/conformance/vectors/commerce-recovery-selector-identity.vectors.json)

Run all eight lookups after both writes. Send the same actor and typed subject with exactly one selector and copy the complete `accepted_through` from `through_from` verbatim into `through`.

| Selector | `cut1` | `cut2` |
| --- | --- | --- |
| `operation_id=A` | `ACCEPTED`, `r1` | `ACCEPTED`, `r1` |
| `trace_id=B` | `ACCEPTED`, `r1` | `ACCEPTED`, `r1` |
| `operation_id=B` | Bare `UNKNOWN` | `ACCEPTED`, `r2` |
| `trace_id=A` | Bare `UNKNOWN` | `ACCEPTED`, `r2` |

Every lookup returns HTTP 200. Each `ACCEPTED` reply echoes the submitted cut and carries the exact first receipt bytes in canonical UTF-8. Each `UNKNOWN` reply is exactly `{"status":"UNKNOWN","retry_granted":false}`. Both cut requests and all eight lookups append zero journal entries and grant zero retry authority. A first-write-wins lookup keyed by identifier text predicts `r1` for both selectors for `w2` at `cut2` and fails both receipt comparisons. The companion sits outside the published manifest and profile. The grant is `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`, and pending product reads retain `NOT_BOUND`. [Builder validation](../../validation/2026-12-03-plan-producer-recovery-selector-identity/README.md)

The recovery source cuts companion resolves `get_operation_recovery` by manifest digest, method, path and query. Verify the manifest, integration OpenAPI and `resale-read-transport` fixture hashes before resolving the pointers below. On one fresh socket-free gate, use the actor, operation ID, trace ID and typed subject from each identity pointer. Submit each body once in table order before market setup or listing binding. Each HTTP 200 acceptance appends the first entry in its own journal. Save each complete first receipt as canonical UTF-8. [Recovery source cuts vectors](../../sdk/conformance/vectors/commerce-recovery-source-cuts.vectors.json)

| Write | Identity pointer in `resale-read-transport.json` | Body pointer | Saved receipt |
| --- | --- | --- | --- |
| `resale_set_clock` | `#/deadline_recovery/queued_conflict` | `#/deadline_recovery/queued_conflict/first_body` | `r_resale` |
| `settlement_initiate` | `#/deadline_recovery/unbound_settlement` | `#/bound_companion/0/body` | `r_settlement` |

After both writes, request a cut for each using its original actor, typed subject, `operation_id` and `request_cut: true`. Both replies return HTTP 200 and `CUT_AVAILABLE`. The `cut_resale` and `cut_settlement` watermarks share a gate generation and `journal_entries: 1`. The resale cut has `logical_time_ms: 1`. The settlement cut omits `logical_time_ms`.

| Write and selector | `cut_resale` | `cut_settlement` |
| --- | --- | --- |
| `resale_set_clock` by `operation_id` | `ACCEPTED`, `r_resale` | Bare `UNKNOWN` |
| `resale_set_clock` by `trace_id` | `ACCEPTED`, `r_resale` | Bare `UNKNOWN` |
| `settlement_initiate` by `operation_id` | Bare `UNKNOWN` | `ACCEPTED`, `r_settlement` |
| `settlement_initiate` by `trace_id` | Bare `UNKNOWN` | `ACCEPTED`, `r_settlement` |

For each pair, keep the actor, typed subject and selector fixed. Copy the complete `accepted_through` from `through_from` verbatim into `through` and omit `request_cut`. All eight lookups return HTTP 200. Each `ACCEPTED` reply echoes the submitted cut and carries the exact first receipt. Each crossed lookup returns exactly `{"status":"UNKNOWN","retry_granted":false}`. Both captures and all eight lookups preserve both journals and grant zero retry authority. The companion sits outside the published manifest and profile. The grant is `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`, and the seven pending product reads retain `NOT_BOUND`. [Builder validation](../../validation/2026-12-03-plan-producer-recovery-source-cuts/README.md)

The recovery action binding companion resolves `get_operation_recovery` by manifest digest, method, path, and query. Verify the manifest, integration OpenAPI, and fixture digests before resolving pointers. On one fresh socket-free gate, use the pinned fixture actor and replay `settlement_initiate`, `settlement_authorize`, `settlement_capture`, and `settlement_commit` for `settle-read-1` in that order, with their original bodies and idempotency keys. Save the complete first capture and commit receipts as canonical UTF-8 at settlement journal positions 3 and 4. [Recovery action binding vectors](../../sdk/conformance/vectors/commerce-recovery-action-binding.vectors.json) · [Published read bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

After commit, request a cut using `operation_id: "bound-commit"`, its matching typed subject, and `request_cut: true`. The `CUT_AVAILABLE` reply supplies a settlement watermark at position 4. Copy its complete `accepted_through`, including generation and token, into `through` for every lookup. Within each pair, send one selector and change only `subject.action`. The subject field stays `settlement_id` and its value stays `settle-read-1`.

| Selector | `subject.action = settlement_capture` | `subject.action = settlement_commit` |
| --- | --- | --- |
| `operation_id = bound-capture` | `ACCEPTED`, `r_capture`, `CAPTURED` | `UNKNOWN` |
| `trace_id = bound-capture-trace` | `ACCEPTED`, `r_capture`, `CAPTURED` | `UNKNOWN` |
| `operation_id = bound-commit` | `UNKNOWN` | `ACCEPTED`, `r_commit`, `COMMITTED` |
| `trace_id = bound-commit-trace` | `UNKNOWN` | `ACCEPTED`, `r_commit`, `COMMITTED` |

All eight lookups return HTTP 200. Each `ACCEPTED` reply echoes the submitted cut and carries the exact first receipt for that write. Each crossed lookup returns exactly `{"status":"UNKNOWN","retry_granted":false}`. The cut request and all eight lookups preserve the state and journals of all five fixture machines and grant zero retry authority. The companion sits outside the published manifest and profile. The grant is `local fixture resale reads only`. Unsupported surfaces retain `HOLD_SEMANTIC`, and the seven pending product reads retain `NOT_BOUND`. [Builder validation](../../validation/2026-12-04-plan-producer-recovery-action-binding/README.md)

The [recovery subject pair vectors](../../sdk/conformance/vectors/commerce-recovery-subject-pair.vectors.json) use the same published recovery route. Verify the three source digests and the manifest pins for the integration OpenAPI, resale replay and qualified market setup. On one socket-free gate, run the market setup, follow the collision checkpoint through `initiate`, `bind`, `authorize`, `capture`, `commit`, then apply its four `second_writes`. Use the action binding selectors for the first settlement and append `-trace` to each collision operation ID for its fixture trace. Save each complete first commit receipt as canonical UTF-8 immediately.

| Settlement subject ID | Operation ID | Trace ID | Receipt | Settlement journal position |
| --- | --- | --- | --- | --- |
| `settle-read-1` | `bound-commit` | `bound-commit-trace` | `r_first` | 4 |
| `list-1` | `collision-commit` | `collision-commit-trace` | `r_second` | 8 |

After both commits, try each selector separately with both IDs. Keep actor `commerce-journey-fixture`, action `settlement_commit` and field `settlement_id` fixed. Only `subject.id` changes within a pair. For the eight `request_cut: true` requests, each match returns `CUT_AVAILABLE` at settlement position 8. For the eight lookups, copy `cut_second_operation_second#/accepted_through` verbatim into `through`, including the live generation and token. Each match returns `ACCEPTED`, echoes that cut and reproduces its complete saved receipt. Both forms return exactly `{"status":"UNKNOWN","retry_granted":false}` on a cross.

All 16 replies use HTTP 200 and grant no retry. Each read preserves all five machines’ state and journals. Both commits have gross 8000 KRW and `funds_executed: false`. Check their distinct trade, movement and nested claim identities. Swapping receipt expectations on detached copies must fail in both directions. This companion stays outside the manifest and profile. The grant remains `local fixture resale reads only`, with unsupported surfaces on `HOLD_SEMANTIC`. Production recovery, durability, privacy, provider facts, legal and accounting effects and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. [Builder validation](../../validation/2026-12-27-plan-producer-recovery-subject-pair/README.md)

The read recovery isolation companion pins local-call `get_settlement` under `read-model-reference-1` and `get_operation_recovery` under `commerce-resale-read-transport-1`. Resolve both routes by manifest digest, method, path, and query. Verify the replay fixture against the resale manifest before resolving its pointers. On one fresh socket-free gate, replay the four pinned settlement writes in order and save the entire first commit receipt as canonical UTF-8. Request the settlement cut at journal position 4 with the write actor and typed commit subject. [Read recovery isolation vectors](../../sdk/conformance/vectors/commerce-read-recovery-isolation.vectors.json) · [Published read bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

Run the four point reads in vector order, sending the envelope `operationId` and the `X-Request-Id` header as listed. With both original identifiers, the existing settlement returns HTTP 200 with a `COMMITTED` view and the missing settlement returns HTTP 422 `UNKNOWN_SETTLEMENT`. The next two reads repeat those outcomes with a point-only trace and a point-only operation ID, respectively.

Use the original write actor and typed commit subject for all four recovery lookups. Send one selector per lookup and copy the complete live `accepted_through` into `through`. Both original selectors return HTTP 200 `ACCEPTED`, echo the cut, and recover the exact first receipt. Each point-only selector returns HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. Every recovery reply grants zero retry authority. Each point read, cut request, and lookup preserves all five fixture states and journals. The local profile retains `HOLD_SEMANTIC`. The published binding index retains both grants and all seven `NOT_BOUND` product reads. [Builder validation](../../validation/2026-12-05-plan-producer-read-recovery-isolation/README.md)

The recovery source coverage companion resolves `get_operation_recovery` by manifest digest, method, path, and query under `commerce-resale-read-transport-1`. It replays five successful writes on one socket-free gate with distinct operation and trace IDs. Use the original actor and typed subject from each write, and test `operation_id` and `trace_id` separately. Each row shows the result for either selector. [Recovery source coverage vectors](../../sdk/conformance/vectors/commerce-recovery-source-coverage.vectors.json) · [Published read bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

Verify source bytes against the manifest or the companion's `source_pins` before resolving pointers. For the credit JSONL fixture, treat the records as a zero-based array. `through_from` names a cut captured during replay, and `receipt_from` names the write whose first receipt was saved during replay.

| Write | Typed subject field and ID | Cut request | Lookup |
| --- | --- | --- | --- |
| `reservation_issue` | `issuance_id=issue-B` | Bare `UNKNOWN` | Bare `UNKNOWN` with the live resale cut |
| `admission_consume` | `consume_id=consume-B` | Bare `UNKNOWN` | Bare `UNKNOWN` with the live resale cut |
| `credit_approve` | `advance_id=adv-1` | Bare `UNKNOWN` | Bare `UNKNOWN` with the live resale cut |
| `resale_set_clock` | `subject_id=clock` | `CUT_AVAILABLE` at resale position 1 | `ACCEPTED` with the exact first clock receipt |
| `settlement_capture` | `settlement_id=settle-read-1` | `CUT_AVAILABLE` at settlement position 3 | `ACCEPTED` with the exact first `CAPTURED` receipt |

Send `request_cut: true` to ask for a cut. For a lookup, omit `request_cut` and pass the complete live `accepted_through` object in `through`, including its generation and token. The first three rows use a same-process cut already proven by a successful clock lookup. Their replies are exactly `{"status":"UNKNOWN","retry_granted":false}`, even after a successful write, because receipt retention covers resale and settlement. All 20 reads return HTTP 200, preserve all five fixture states and journals, and grant zero retry authority. The companion sits outside the published manifest and profile. The grant is `local fixture resale reads only`. [Builder validation](../../validation/2026-12-04-plan-producer-recovery-source-coverage/README.md)

The historical `resale-market/market-accept` receives `settlement_id: null` and `settlement_gate: UNBOUND`. The bound companion replays the qualified setup, initiates, authorizes, captures, and binds `settle-read-1`, then commits the mock settlement before transfer. Its settlement `trade_id` is `list-1`, the listing subject. It checks refusal for a conflicting binding, acceptance before commit, and reads whose binding points to an unrelated trade. The successful transfer receipt, listing read and settlement read agree on the same non-null ID. [Transport vectors](../../reference/read_model/vectors/resale-read-transport.json)

The point response companion replays that bound setup on one in-process gate and checks the complete HTTP 200 replies for `get_listing`, `get_right`, `get_presentation`, and `get_settlement`. Resolve each row's response schema by manifest digest, method, path, and query. Validate the fresh reply with its process-local `accepted_through` generation and token. Apply each variant to a detached copy. For the listing control, dispatch the request at `value_from.request_ref` on the same gate and use the full local-call reply, selected by the empty JSON Pointer. The companion sits outside the published manifest and profile and carries no grant. [Point response vectors](../../sdk/conformance/vectors/commerce-resale-point-responses.vectors.json) · [Published read bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits.ResalePointResponseTests
node --test --test-name-pattern='published resale point response schemas' sdk/conformance/conformance.test.mjs
```

## Paired settlement reads

Resolve the two `POST` bindings by manifest SHA-256, method, path, and query. On
one socket-free gate, replay the pinned setup through `resale-market/market-pay`.
Use the companion's checkpoint order to select the existing `bound_companion`
writes by ID, preserving the fixture's actor, action, body, and idempotency key.
At each checkpoint send the organizer's local-call with
`body.settlement_id: "settle-read-1"` and the resale route request with
`listing_id: "list-1"`.

| Completed writes | Local-call by settlement ID | Resale route by listing ID |
| --- | --- | --- |
| `initiate` | 200, `INITIATED`, explicit null claim | 404, `{"error":"NOT_FOUND","rejected":true}` |
| `bind` | 200, `INITIATED`, explicit null claim | 200, identical settlement view |
| `authorize`, `capture` | 200, `CAPTURED`, recognized claim with 8,000 KRW open receivable and zero confirmed cash | 200, identical settlement view |
| `commit` | 200, `COMMITTED`, movement `move-read-1`, 8,000 KRW synthetic confirmed cash and zero open receivable | 200, identical settlement view |

Validate the local reply against the published observed envelope keys and the
resale reply against the operation's published HTTP 200 or 404 schema. Each
read preserves the state and journals of all five machines. Exchange the
captured and committed settlement views in detached copies on each transport.
The copied envelopes pass shape validation, and the checkpoint assertions
reject the exchanged views. The evidence applies to `read-model-reference-1`
with grant `none` and `HOLD_SEMANTIC`, and
`commerce-resale-read-transport-1` with grant `local fixture resale reads only`.
External Commerce acceptance remains `UNVERIFIED`.
[Settlement read phase vectors](../../sdk/conformance/vectors/commerce-settlement-read-phases.vectors.json) ·
[Builder validation](../../validation/2026-12-04-plan-producer-settlement-read-phases/README.md)

```sh
python3.12 -B -m unittest -v integration_gate.test_offline_limits.SettlementReadPhaseTests
node --test --test-name-pattern='paired settlement read phases' sdk/conformance/conformance.test.mjs
```

### Settlement subject collision

Start from the paired `after-commit` checkpoint, where listing `list-1` points
to `settle-read-1`. On the same in-memory gate, replay the companion's four
settlement writes to commit a second settlement with ID `list-1`, trade
`trade-collision-2`, and movement `move-collision-2`. Resolve each
`get_settlement` binding by manifest digest, method, path, and query.

| Route | Organizer request | HTTP 200 settlement and claim IDs | Trade ID |
| --- | --- | --- | --- |
| `POST /x-kix-contract-only/local-call` | `{"operationId":"query-digest-get_settlement","actor":"organizer","action":"get_settlement","body":{"settlement_id":"list-1"}}` | `list-1` under `result` | `trade-collision-2` |
| `POST /x-kix-contract-only/read/get_settlement` | `{"actor":"organizer","listing_id":"list-1"}` | `settle-read-1` under `body` | `list-1` |

Both views report `COMMITTED`, gross 8,000 KRW, and `funds_executed: false`.
Each read sees settlement journal position 8 and appends zero entries across
the five machines. Exchange only the nested `claim` payloads in detached
reply copies. Both copies pass their receiving envelope checks and retain
the original outer IDs, phase, and gross. The nested claim identity check
rejects both swaps.

`read-model-reference-1` has grant `none` and status `HOLD_SEMANTIC`.
`commerce-resale-read-transport-1` grants `local fixture resale reads only`.
External Commerce acceptance remains `UNVERIFIED`.
[Settlement subject collision vectors](../../sdk/conformance/vectors/commerce-settlement-subject-collision.vectors.json) ·
[Builder validation](../../validation/2026-12-06-plan-producer-settlement-subject-collision/README.md)

### Settlement trade binding

On a fresh socket-free gate for each row, replay the accepted setup for
`booking-resale/accept-A` through `bind-resale`, then run
`settle-resale-commit`. Substitute only the three identifiers in the pinned
write bodies where they occur. Check the `BOUND` listing receipt and the
committed claim before reading as the same organizer, `organizer-1`.

| Case | Listing ID | Settlement ID | Trade ID | By listing ID | By settlement ID |
| --- | --- | --- | --- | --- | --- |
| Exact exception | `listing-A` | `settle-resale` | `trade-resale-A` | 200 | 200 |
| Listing only | `listing-B` | `settle-resale` | `trade-resale-A` | 404 `NOT_FOUND` | 200 |
| Settlement only | `listing-A` | `settle-resale-B` | `trade-resale-A` | 404 `NOT_FOUND` | 200 |
| Trade only | `listing-A` | `settle-resale` | `trade-resale-B` | 404 `NOT_FOUND` | 200 |
| Ordinary equality | `listing-B` | `settle-resale` | `listing-B` | 200 | 200 |

Every HTTP 200 reply carries the row's `COMMITTED` view, movement `mv-resale`,
and a claim with the row's settlement and trade IDs, 12,000 KRW in synthetic
confirmed cash, and `funds_executed: false`. All ten requests preserve the
state and full journals of reservation, resale, settlement, admission, and
credit. Resolve both routes by manifest digest, method, path, and query.
`commerce-resale-read-transport-1` grants `local fixture resale reads only`.
`read-model-reference-1` has grant `none` and status `HOLD_SEMANTIC`.
[Settlement trade binding vectors](../../sdk/conformance/vectors/commerce-settlement-trade-binding.vectors.json) ·
[Published read bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) ·
[Builder validation](../../validation/2026-12-06-plan-producer-settlement-trade-binding/README.md)

### Watermark use at the committed checkpoint

After `initiate`, `bind`, `authorize`, `capture`, and `commit`, both organizer
reads return the same `COMMITTED` view, including claim `settle-read-1`,
movement `move-read-1`, zero open receivable, and 8,000 KRW in synthetic
confirmed cash. Both report settlement journal position 4. The local-call
`accepted_through` is `{"journal_entries":4}`. The resale route returns
`source: "settlement"`, the same journal position, and the gate's `generation`
and `token`. Its settlement watermark omits `logical_time_ms`.

| Copy this entire `accepted_through` | Submit it here | Result |
| --- | --- | --- |
| Resale read by `listing_id` | `/minimum_watermark` on the same gate's `POST /x-kix-contract-only/read/get_settlement` | HTTP 200 with the same view and signed watermark. The query digest includes the submitted minimum. |
| Local-call read by `body.settlement_id` | `/minimum_watermark` on `POST /x-kix-contract-only/read/get_settlement` | HTTP 400 `READ_REQUEST_INVALID`. The local reply reports position only. |
| Resale read by `listing_id` | `/body/minimum_watermark` on `POST /x-kix-contract-only/local-call` | The SDK rejects `UNKNOWN_FIELD` before calling transport. Direct submission returns HTTP 400 `SCHEMA_REJECTED`. |

Run the two capture requests and the three submissions on one socket-free
gate at `after-commit`. Copy each captured watermark verbatim. All five
requests preserve the canonical state and complete journals of reservation,
resale, settlement, admission, and credit. The local-call request schema
permits only `settlement_id` in the query body. The companion sits outside both
published manifests and profiles. `read-model-reference-1` carries grant
`none` and `HOLD_SEMANTIC`. `commerce-resale-read-transport-1` carries grant
`local fixture resale reads only`. The seven pending product reads remain
`NOT_BOUND`. External Commerce acceptance remains `UNVERIFIED`. Production
visibility, privacy, provider facts, legal and accounting effects, and
economic finality remain `UNDETERMINED`.
[Cross-transport watermark vectors](../../sdk/conformance/vectors/commerce-cross-transport-watermarks.vectors.json) ·
[Builder validation](../../validation/2026-12-04-plan-producer-cross-transport-watermarks/README.md)

## Settlement watermark refusal pair

Resolve both `POST /x-kix-contract-only/read/<query>` routes by manifest
SHA-256, method, path, and query. Verify the manifest, integration OpenAPI,
and both replay input digests. On one socket-free gate, replay `setup` and
then `bound_companion` through `commit`.
Use `recovery.actor` and `bound-<step id>` for the companion writes. Check the
`conflicting-bind` and `before-commit` refusals, save the complete first
`bound-commit` receipt as canonical UTF-8, and stop before `accept`.

Read `get_settlement` with the fixture's `settlement-organizer` request (actor
`organizer`, `listing_id: "list-1"`). Save the complete committed body and
the settlement cut at journal position 4, including its live generation and
token. Submit each cut variant as `minimum_watermark` on the same settlement
request and as `through` on `get_operation_recovery`. Recovery uses actor
`commerce-journey-fixture`, `operation_id: "bound-commit"`, and subject
`{"action":"settlement_commit","field":"settlement_id","id":"settle-read-1"}`.

| Cut variant | `get_settlement` | `get_operation_recovery` |
| --- | --- | --- |
| Genuine | HTTP 200 with the captured committed view | HTTP 200 `ACCEPTED`, `retry_granted: false`, with the exact first commit receipt |
| Replace the first hex digit with `0`, or `1` if already `0` | HTTP 422 `READ_WATERMARK_UNMET` | HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}` |
| Remove the genuine token's final character | HTTP 400 `READ_REQUEST_INVALID` before dispatch | HTTP 400 `READ_REQUEST_INVALID` before dispatch |

Both genuine replies carry the submitted cut and the digest of the actual
request. The 64-character variants pass request validation and dispatch once
per route. Both submissions of the 63-character token fail validation before
`on_core` or `perform_read` runs. The capture and all six lookups preserve canonical
state and full journals for reservation, resale, settlement, admission, and
credit. The published grant is `local fixture resale reads only`. External
Commerce acceptance remains `UNVERIFIED`. Production visibility, privacy,
provider facts, legal and accounting effects, and economic finality remain
`UNDETERMINED`. [Watermark refusal pair vectors](../../sdk/conformance/vectors/commerce-watermark-refusal-pair.vectors.json) ·
[Builder validation](../../validation/2026-12-05-plan-producer-watermark-refusal-pair/README.md)

## Additional point-read companions

The crossed-envelope companion sends the eight published query-digest requests
unchanged to both routes for `get_listing`, `get_right`, `get_presentation`, and
`get_settlement` on the post-transfer fixture. Each destination is identified
by manifest SHA-256, method, path, and query. The eight intended calls return
HTTP 200 with their published query digests. Each flat resale request sent to
local-call returns HTTP 400 `{"error":"ENVELOPE_UNKNOWN_FIELDS","rejected":true}`.
Each local-call envelope sent to the dedicated route returns HTTP 400
`{"error":"READ_REQUEST_INVALID","rejected":true}`. Every crossed call stops
before either dispatch handler or core scheduling and preserves all fixture
states and journals. The SDK rejects each flat request with `ENVELOPE_EXTRA`
before invoking its supplied transport.

The companion sits outside both published manifests and profiles. The 94-action
profile carries grant `none` and status `HOLD_SEMANTIC`. The dedicated profile
carries grant `local fixture resale reads only`.
[Crossed-envelope vectors](../../sdk/conformance/vectors/commerce-crossed-read-envelopes.vectors.json) ·
[Builder validation](../../validation/2026-12-07-plan-producer-crossed-read-envelopes/README.md)

The point watermark companion covers `get_listing`, `get_right`, `get_presentation`, and `get_settlement`. Resolve each route by manifest SHA-256, method, path, and query. Verify the `resale-read-transport` and `qualified-market-setup` input hashes in the manifest. Replay the envelopes named by `setup` in order on two fresh in-memory gates, `a` and `b`. Then run each `bound_companion` step in order using its `action` and `body`, `recovery.actor`, and `bound-<step id>` as the operation ID. Check the fixture's expected write refusals during replay. On `a`, capture the unwatermarked `seller-listing` and `settlement-organizer` replies immediately after `bind`. After `accept`, capture all four route baselines on each gate. Each capture names its gate, completed step, and `bound_reads` request ID. [Point watermark vectors](../../sdk/conformance/vectors/commerce-resale-point-watermarks.vectors.json)

Run the 16 requests on gate `a`. For each case, select the route by `query` and take the fixture request at that route's `read_id`. Both reply references use `<capture-id>#<JSON Pointer>`. Copy the full `/accepted_through` object selected by `minimum_watermark_from` verbatim into `minimum_watermark`. Current and strictly earlier same-source cuts return HTTP 200 with the current body selected by `body_from` and the current `accepted_through`. The `query_digest` includes the submitted minimum. A cut from the other source on `a` or the same source at the same journal position on `b` returns HTTP 422 with the complete body `{"error":"READ_WATERMARK_UNMET","rejected":true}`. The second gate's cut has a distinct generation and the same resale logical time. Each read preserves the fixture states and journals. The companion sits outside the published manifest and profile. The published grant is `local fixture resale reads only`.

The open-listings page companion resolves the HTTP 200 schema by manifest digest, method, path, and query. Replay the pinned resale-market setup on one socket-free gate. Send the `market-empty-after-transfer` fixture request immediately after `market-list`, before the buyer hold, and again immediately after the fixture's `original_transfer` (`market-accept`). The first page has one seven-field summary, and the second page is empty. Both replies have a null cursor and `truncated: false`. Validate the complete replies with their actual process-local watermarks at resale journal positions 3 and 6.

Apply each schema control to a fresh copy of the listed reply. For a `repeat` row, replace `body.entries` with that many independent copies of its sole summary. The schema accepts 100 entries and rejects 101, an added `seller_role`, and an omitted `amount`. The companion sits outside the published manifest and profile. The published grant is `local fixture resale reads only`. [Open-listings page vectors](../../sdk/conformance/vectors/commerce-listing-page-schema.vectors.json) · [Builder validation](../../validation/2026-12-01-plan-producer-listing-page-schema/README.md)

The default listing page companion verifies the pinned `pagination-setup` fixture, then sets both fixture clocks and registers two shows on one socket-free gate. For each vector listing in order, adapt `reserve-A`, `order-A`, `payment-A`, `issue-A`, `adopt-A`, and `list-A` to its show and slot with fresh fixture identities. At 20 accepted listings, omitting `limit` returns all 20 with a null cursor. At 21, omitting `limit` and sending `limit=20` return the same first 20 summaries in write order and both return a cursor. Sending `limit=21` returns all 21 once and a null cursor. Each complete reply matches the published HTTP 200 schema and leaves all fixture states and journals unchanged. [Default listing page vectors](../../sdk/conformance/vectors/commerce-default-listing-page.vectors.json) · [Builder validation](../../validation/2026-12-05-plan-producer-default-listing-page/README.md)

The filtered listing pages companion uses the same pinned setup on one socket-free gate. Set both fixture clocks, register one show of capacity five, and adapt the same six accepted writes for slots 0–4 in order. Then apply the vector's two writes to put `f-05` on buyer hold and cancel `f-03`. A `viewer` request with `limit: 2` returns `f-04` and `f-02` in journal order with `truncated: true`. Pass the live `/body/next_cursor` back verbatim as `cursor` with the same actor and limit on the same gate. The second page returns only `f-01`, with `truncated: false` and `next_cursor: null`.

Both replies carry the same signed resale `accepted_through` at logical time 1000000 and journal position 13. Each read leaves all fixture states and journals unchanged. The control takes the first two journal-ordered rows before applying eligibility. Its sole entry, `f-04`, passes schema validation and fails the ordered-summary assertion. The companion uses the `local fixture resale reads only` grant. [Filtered listing pages vectors](../../sdk/conformance/vectors/commerce-filtered-listing-pages.vectors.json) · [Builder validation](../../validation/2026-12-06-plan-producer-filtered-listing-pages/README.md)

The missing-subject companion resolves each `POST` by manifest digest, method, path and query. Local-call returns HTTP 422 with `UNKNOWN_LISTING` for `get_listing`, `UNKNOWN_RIGHT` for `get_right` and `get_presentation`, and `UNKNOWN_SETTLEMENT` for `get_settlement`. The four resale routes return HTTP 404 with `NOT_FOUND`. Local-call settlement selects `body.settlement_id`. The resale route selects `listing_id` and follows the listing's settlement binding. The vector records the complete refusal bodies for socket-free fixture replay. [Read refusal vectors](../../sdk/conformance/vectors/commerce-read-refusals-by-transport.vectors.json)

The readiness refusal companion resolves all 16 published read bindings by manifest SHA-256, method, path and query. With a temporary readiness journal open on the socket-free gate, all ten local-call requests and six resale route requests pass parsing and return HTTP 422 with exactly `{"error":"READINESS_FSM_REFUSED","rejected":true}`. Neither read handler runs, and the journal bytes stay identical after each request. With the journal disabled, the two `get_listing` requests reach their respective handlers and return HTTP 200. The local-call grant is `none` with `HOLD_SEMANTIC`. The resale grant is `local fixture resale reads only`. [Readiness refusal vectors](../../sdk/conformance/vectors/commerce-read-readiness-refusals.vectors.json) · [Builder validation](../../validation/2026-12-03-plan-producer-read-readiness-refusals/README.md)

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

For full non-normative coverage accounting across all 13 owner-decided read names from [READ_MODEL_QUERIES.md](../contracts/READ_MODEL_QUERIES.md) (11 bound across `read-model-reference-1` and `commerce-resale-read-transport-1`; `list_shows` and `list_bookings` `NOT_BOUND` with Astra) and the seven `NOT_BOUND` product screen needs, see the [read-name coverage register](COMMERCE_READ_NAME_COVERAGE_V1.json) and [read-name coverage record](COMMERCE_READ_NAME_COVERAGE_V1.md). The `get_operation_recovery` route published here is outside those 13 owner-decided read names.
