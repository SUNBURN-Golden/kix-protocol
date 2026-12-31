# Commerce companion evidence index v1

The [companion JSON](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json) is a
**non-normative, builder-authored navigation record** for `kix-commerce-apps`.
It connects twenty input/outcome pack families (458 steps) to replay tests
and the unchanged [consumer binding index](COMMERCE_CONSUMER_BINDING_INDEX_V1.json).
It adds no contract, protocol interface, adapter, runtime behavior or consumer
integration. The [development plan](../DEVELOPMENT_PLAN.md),
[Model 1 authority decision](../decisions/AUTHORITY_MODEL_1.md) and existing
contracts retain authority.

All fixture paths in the following table are relative to
`reference/booking_resale_admission/fixtures/`. Replay files live in its parent
directory. The JSON records complete repository-relative paths and test symbols.

| Family ID | Input | Outcome | Replay file | Cases / steps |
|---|---|---|---|---|
| `journey` | `commerce_journey_conformance_v1.json` | `commerce_journey_receipts_v1.json` | `test_commerce_journey_receipts.py` | ungrouped / 44 |
| `temporal` | `commerce_temporal_inputs_v1.json` | `commerce_temporal_receipts_v1.json` | `test_commerce_temporal_vectors.py` | 3 / 39 |
| `historical` | `commerce_historical_inputs_v1.json` | `commerce_historical_receipts_v1.json` | `test_commerce_historical_receipt_vectors.py` | 5 / 54 |
| `entry_resale_order` | `commerce_entry_resale_order_inputs_v1.json` | `commerce_entry_resale_order_receipts_v1.json` | `test_commerce_entry_resale_order_vectors.py` | 2 / 29 |
| `bound_issuance` | `commerce_bound_issuance_inputs_v1.json` | `commerce_bound_issuance_receipts_v1.json` | `test_commerce_bound_issuance_vectors.py` | 2 / 25 |
| `bound_resale` | `commerce_bound_resale_inputs_v1.json` | `commerce_bound_resale_receipts_v1.json` | `test_commerce_bound_resale_vectors.py` | 3 / 49 |
| `resale_expiry` | `commerce_resale_expiry_inputs_v1.json` | `commerce_resale_expiry_receipts_v1.json` | `test_commerce_resale_expiry_vectors.py` | 2 / 27 |
| `admission_cancellation` | `commerce_admission_cancellation_inputs_v1.json` | `commerce_admission_cancellation_receipts_v1.json` | `test_commerce_admission_cancellation_vectors.py` | 3 / 26 |
| `hold_release` | `commerce_hold_release_inputs_v1.json` | `commerce_hold_release_receipts_v1.json` | `test_commerce_hold_release_vectors.py` | 2 / 30 |
| `linked_refund` | `commerce_linked_refund_inputs_v1.json` | `commerce_linked_refund_receipts_v1.json` | `test_commerce_linked_refund_vectors.py` | 1 / 18 |
| `late_payment_after_cancel` | `commerce_late_payment_after_cancel_inputs_v1.json` | `commerce_late_payment_after_cancel_receipts_v1.json` | `test_commerce_late_payment_after_cancel_vectors.py` | 1 / 16 |
| `payment_ref_scope` | `commerce_payment_ref_scope_inputs_v1.json` | `commerce_payment_ref_scope_receipts_v1.json` | `test_commerce_payment_ref_scope_vectors.py` | 1 / 16 |
| `resale_buyer_release` | `commerce_resale_buyer_release_inputs_v1.json` | `commerce_resale_buyer_release_receipts_v1.json` | `test_commerce_resale_buyer_release_vectors.py` | 1 / 16 |
| `admission_replay_after_resale` | `commerce_admission_replay_after_resale_inputs_v1.json` | `commerce_admission_replay_after_resale_receipts_v1.json` | `test_commerce_admission_replay_after_resale_vectors.py` | 1 / 18 |
| `replaced_admission_binding` | `commerce_replaced_admission_binding_inputs_v1.json` | `commerce_replaced_admission_binding_receipts_v1.json` | `test_commerce_replaced_admission_binding_vectors.py` | 1 / 15 |
| `admission_journal_after_transfer` | `commerce_admission_journal_after_transfer_inputs_v1.json` | `commerce_admission_journal_after_transfer_receipts_v1.json` | `test_commerce_admission_journal_after_transfer_vectors.py` | 2 / 2 |
| `cross_order_issuance` | `commerce_cross_order_issuance_inputs_v1.json` | `commerce_cross_order_issuance_receipts_v1.json` | `test_commerce_cross_order_issuance_vectors.py` | 2 / 2 |
| `two_gate_admission` | `commerce_two_gate_admission_inputs_v1.json` | `commerce_two_gate_admission_receipts_v1.json` | `test_commerce_two_gate_admission_vectors.py` | 2 / 8 |
| `credential_read_after_resale` | `commerce_credential_read_after_resale_inputs_v1.json` | `commerce_credential_read_after_resale_receipts_v1.json` | `test_commerce_credential_read_after_resale_vectors.py` | 1 / 4 |
| `refund_after_resale_transfer` | `commerce_refund_after_resale_transfer_inputs_v1.json` | `commerce_refund_after_resale_transfer_receipts_v1.json` | `test_commerce_refund_after_resale_transfer_vectors.py` | 1 / 20 |

The original replay symbol is
`CommerceJourneyReceiptTests.test_complete_output_bytes`. Later replay classes
use `test_complete_output_bytes_and_references`. Each pack's `replay_test`
contains the exact `path` and `Class.method` `symbol`; the validator checks the
Python AST without importing TestCase classes into the new suite.

## Resale buyer presentation and venue credential

The `read_pairs` entry links two observations of `issue-1` immediately after
`transfer` and `admission-adopt` in `transfer-stale-presentations`. Both
requests present `buyer-2` at version 2.

| Observation and manifest revision | Route and result | Published grant | Socket-free replay from the repository root |
|---|---|---|---|
| Resale presentation · `commerce-resale-read-transport-1` | `POST /x-kix-contract-only/read/get_presentation` returns 200 with `matches_current_right=true`, current holder `buyer-2`, version 2. | `local fixture resale reads only` | `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_entry_evidence` |
| Venue credential · `read-model-reference-1` | `POST /x-kix-contract-only/local-call` returns 200 with `fresh=false`, `STALE_VERSION`, and the credential issued to `buyer-1` at version 1. | `none` · `HOLD_SEMANTIC` | Same replay |

The existing `authorize-transferred` attempt returns 422 with
`STALE_VERSION`. A detached control that predicts admission success from the
resale match fails that outcome comparison. Each read preserves all five
accepted journals. Both presentations report `venue_credential_reissued=false`,
and the replay records zero consumptions through both authorization attempts.

The JSON resolves each response to its own manifest, method, path and query
binding. The pair includes raw-byte pins, complete response expectations and
links to the original payment, issuance, resale payment, transfer, admission
adoption and authorization attempts. The resale watermark's generation and
token are process-local. The nineteen write packs still account for 438 steps.
[Paired fixture](../../reference/booking_resale_admission/fixtures/commerce_resale_entry_evidence_v1.json) ·
[Transport bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) ·
[Builder validation](../../validation/2026-11-29-plan-commerce-resale-entry-evidence/README.md)

## Buyer ticket and venue credential after resale closure

One socket-free gate replays the first 13 steps of
`transfer-stale-presentations` through `admission-adopt`, takes three reads,
dispatches `resale_close` once, and repeats the reads. All six reads return
HTTP 200. The listing retains `transfer-1` and becomes terminal. The
venue credential is still issued to `buyer-1` at version 1, so the
`buyer-2` version-2 presentation stays stale at both checkpoints.

| Checkpoint | Listing detail | Buyer's right | Venue presentation |
|---|---|---|---|
| [After admission adoption](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/58) | [`list-1` `TRANSFERRED`, `terminal=false`](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/checkpoints/0/observations/get_listing/response) | [`issue-1`, `buyer-2`, version 2, `ACTIVE`](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/checkpoints/0/observations/get_right/response) | [Issued version 1, `fresh=false`, `STALE_VERSION`](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/checkpoints/0/observations/get_credential/response) |
| [After closure](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/59) | [`list-1` `CLOSED`, `terminal=true`](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/checkpoints/1/observations/get_listing/response) | [`issue-1`, `buyer-2`, version 2, `ACTIVE`](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/checkpoints/1/observations/get_right/response) | [Issued version 1, `fresh=false`, `STALE_VERSION`](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/checkpoints/1/observations/get_credential/response) |

| Published POST route | Manifest revision and grant |
|---|---|
| `/x-kix-contract-only/read/get_listing` | `commerce-resale-read-transport-1`, `local fixture resale reads only` · [Listing binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) |
| `/x-kix-contract-only/read/get_right` | `commerce-resale-read-transport-1`, `local fixture resale reads only` · [Right binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) |
| `/x-kix-contract-only/local-call` with `get_credential` | `read-model-reference-1`, `none`, `HOLD_SEMANTIC` · [Credential binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6) |

Both rows link separate receipts for the original payment, issuance,
resale payment, transfer, and admission adoption. [Payment](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/4/receipt) ·
[Issuance](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/5/receipt) ·
[Resale payment](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/9/receipt) ·
[Transfer](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/10/receipt) ·
[Admission adoption](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/12/receipt)

The close receipt links to the second checkpoint. The resale journal
advances from 5 to 6 entries, and the admission journal stays at 2.
Each read preserves all five machine states and journals. The index
validator rejects a detached control that treats closure as a credential
reissue. External Commerce acceptance remains `UNVERIFIED`. [Close input](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/close_write/envelope/body) ·
[Close receipt](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/close_write/receipt)

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_closed_resale_ticket
```

[Builder validation](../../validation/2026-12-05-plan-commerce-closed-resale-ticket/README.md)

## Buyer's relist attempt after resale closure

After `list-1` closes, `buyer-2` holds `issue-1` at version 2. The resale
ticket reports `eligible=true` and `active_listing_id=null`. In this fixture,
eligibility means the ticket has no live listing. The reservation-bound write
checks the holder on `reserve-1` before checking the right version. That
booking still records `buyer-1` at version 1.

| Checkpoint | Write request and outcome | Buyer's right | Original booking | Listing and market |
|---|---|---|---|---|
| [After closure](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/62) | [Close request](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/close_write/envelope) · [Close receipt](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/close_write/receipt) | [`buyer-2`, version 2, eligible](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/checkpoints/0/observations/get_right/response) | [`buyer-1`, version 1](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/checkpoints/0/observations/get_booking/response) | |
| [After relist refusal](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/63) | [Reservation-bound request for `list-2`](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/relist_write/envelope) · [HTTP 422 `NOT_HOLDER`](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/relist_write) | [`buyer-2`, version 2, eligible](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/checkpoints/1/observations/get_right/response) | [`buyer-1`, version 1](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/checkpoints/1/observations/get_booking/response) | [`list-1` stays terminal `CLOSED` with `transfer-1`](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/checkpoints/1/observations/get_listing/response) · [Empty market page](../../reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json#/checkpoints/1/observations/list_open_listings/response) |

Both checkpoints link the [original payment receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/4/receipt),
[issuance receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/5/receipt),
[resale payment receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/9/receipt),
[transfer receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/1/steps/10/receipt),
and [close receipt](../../reference/booking_resale_admission/fixtures/commerce_closed_resale_ticket_v1.json#/close_write/receipt).

The refusal appends zero business journal entries across all five machines,
and the resale journal stays at six. The detached index control keeps
`eligible=true`, substitutes a successful listing outcome, and fails on the
substituted outcome after both fixture pins are recomputed.

The booking read carries `none` and `HOLD_SEMANTIC`. The resale reads carry
`local fixture resale reads only`. The replay verifies each live resale
watermark before masking its process-local generation and token.

Product relisting policy, production visibility, privacy, provider facts, legal
and accounting effects, and economic finality remain `UNDETERMINED`.
External Commerce acceptance remains `UNVERIFIED`.

[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Market binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10) ·
[Listing binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Right binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) ·
[Builder validation](../../validation/2026-12-06-plan-commerce-buyer-relist-after-close/README.md)

## Resale presentation and venue credential after consumption

Both requests present `issue-1` for `buyer-1` at version 1 immediately
after `admission_consume` accepts `consume-1` in
`entry-consumption-before-resale`. The preceding listing attempt returns
`ADMISSION_LOCKED`, and the following one returns `ALREADY_CONSUMED`.
[Paired index entry](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/44)

| Published route | HTTP 200 result | Profile and grant |
|---|---|---|
| `POST /x-kix-contract-only/read/get_presentation` | `matches_current_right=true`, current holder `buyer-1`, version 1 | `commerce-resale-read-transport-1` · `local fixture resale reads only` · [binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/13) |
| `POST /x-kix-contract-only/local-call` with `get_credential` | `fresh=false` and `RIGHT_NOT_ACTIVE`, with a `CONSUMED` credential at version 2 and `consume_id="consume-1"` | `read-model-reference-1` · `none` · `HOLD_SEMANTIC` · [binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6) |

Each read appends zero entries across all five journals. At `1000000` ms,
the resale watermark covers two entries and the venue watermark covers four.
The index checks venue freshness against the pinned consume snapshot and rejects
a substituted resale match. Missing read bindings retain `NOT_BOUND`.
[Complete read fixture](../../reference/booking_resale_admission/fixtures/commerce_presentation_after_consume_v1.json) ·
[Payment receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/1/steps/4/receipt) ·
[Issuance receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/1/steps/5/receipt) ·
[Consume receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/1/steps/12/receipt)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_presentation_after_consume
```

[Builder validation](../../validation/2026-12-03-plan-commerce-presentation-after-consume/README.md)

## Market visibility and venue credential after listing cancellation

The socket-free replay follows `listing-cancel-before-entry` on one gate.
The viewer reads the market page, and `gate-a` reads the credential for the
same `buyer-1` presentation of `issue-1` at version 1 after each write outcome.

| Checkpoint | Market page entries | Venue presentation | Credential phase | `admission_id` | `consume_id` |
|---|---|---|---|---|---|
| [`authorize-listed` refused with `LISTING_LOCKED`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/45) | `list-1`, 10,001 KRW, `LISTED` | `fresh=false`, `LISTING_LOCKED` | `ELIGIBLE` | `null` | `null` |
| [`cancel-list` accepted with `CANCELLED`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/46) | Empty | `fresh=true`, `decision=null` | `ELIGIBLE` | `null` | `null` |
| [`authorize-after-cancel` accepted](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/47) | Empty | `fresh=true`, `decision=null` | `AUTHORIZED` | `admit-after` | `null` |

| Published route | Profile | Grant |
|---|---|---|
| `POST /x-kix-contract-only/read/list_open_listings` | `commerce-resale-read-transport-1` | `local fixture resale reads only` · [binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10) |
| `POST /x-kix-contract-only/local-call` with `get_credential` | `read-model-reference-1` | `none` · `HOLD_SEMANTIC` · [binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6) |

All six reads return HTTP 200 and preserve state and journals across
reservation, resale, admission, settlement and credit. At `1000000` ms, the
resale and admission cuts are 3/2, 4/2 and 4/3 entries. The index rejects the
pre-cancellation credential paired with the empty post-cancellation page
by checking the pinned venue presentation even though the admission cut is
unchanged. Missing read bindings retain `NOT_BOUND`.
[Complete read fixture](../../reference/booking_resale_admission/fixtures/commerce_entry_after_delisting_v1.json)

The first checkpoint resolves the two accepted writes and the refused
authorization. [Listing receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/8/receipt) ·
[Adoption receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/10/receipt) ·
[Authorization refusal](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/11/rejection_code)

The later checkpoints resolve the receipts for the two separate commands.
[Cancellation receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/12/receipt) ·
[Authorization receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/13/receipt)

Run from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_entry_after_delisting
```

[Builder validation](../../validation/2026-12-04-plan-commerce-entry-after-delisting/README.md)

## Active listing and venue credential after relisting

The socket-free history forks `listing-cancel-before-entry` immediately after
`cancel-list`. Seller `buyer-1` lists the same issued right `issue-1` at version
1 under `list-2`. Both checkpoints retain the original payment and issuance
for `order-1` and `reserve-1`. The credential is `ELIGIBLE` with null
`admission_id` and `consume_id` at both checkpoints.

| Checkpoint | Market page | Seller listing details | Venue presentation |
|---|---|---|---|
| [After cancellation](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/48) | [Empty](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/0/observations/list_open_listings/response) | [`list-1` `CANCELLED`, detached](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/0/observations/listing-list-1/response) | [`fresh=true`, `decision=null`](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/0/observations/get_credential/response) |
| [After relisting](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/49) | [Only `list-2`, 10,001 KRW](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/1/observations/list_open_listings/response) | [`list-1` `CANCELLED`, detached](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/1/observations/listing-list-1/response) · [`list-2` `LISTED`, attached](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/1/observations/listing-list-2/response) | [`fresh=false`, `LISTING_LOCKED`](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/checkpoints/1/observations/get_credential/response) |

| Published route | Profile and grant |
|---|---|
| `POST /x-kix-contract-only/read/list_open_listings` | `commerce-resale-read-transport-1`, `local fixture resale reads only` · [Market binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10) |
| `POST /x-kix-contract-only/read/get_listing` | `commerce-resale-read-transport-1`, `local fixture resale reads only` · [Seller binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) |
| `POST /x-kix-contract-only/local-call` with `get_credential` | `read-model-reference-1`, `none`, `HOLD_SEMANTIC` · [Venue binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6) |

Both index rows link the original [payment](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/4/receipt),
[issuance](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/5/receipt)
and [cancellation](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/12/receipt)
receipts. The second row also links the [relist input](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/relist_write/envelope/body)
and [relist receipt](../../reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json#/relist_write/receipt).

All seven reads return HTTP 200 and preserve the state and journals of
reservation, resale, admission, settlement and credit. The resale cut
advances from 4 to 5 entries on the relist write. The admission cut stays at
2 entries with zero authorizations and consumptions. Index validation
rejects seller responses crossed between the two listing IDs. External
Commerce acceptance remains `UNVERIFIED`.

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_relisted_ticket_reads
```

[Replay source](../../integration_gate/test_offline_limits.py) ·
[Builder validation](../../validation/2026-12-04-plan-commerce-relisted-ticket-reads/README.md)

## Admission read after a lost consume reply

Two `read_pairs` entries follow the single `booking-admission/consume-B`
attempt in the existing loss fixture. The write caller receives no receipt
and records `UNKNOWN` in both branches.

| Loss point | `get_admission` for `issue-B` | `get_operation_recovery` for `op-booking-admission-consume-B` |
|---|---|---|
| Before dispatch | HTTP 200 · `AUTHORIZED`, version 1, `admission_id="admit-B"` | HTTP 200 · `UNKNOWN`, `retry_granted=false` |
| After dispatch | HTTP 200 · `CONSUMED`, version 2, `consume_id="consume-B"` | HTTP 200 · `UNKNOWN`, `retry_granted=false` |

`read-model-reference-1` binds the point read through
`POST /x-kix-contract-only/local-call` with `grants=none` and
`HOLD_SEMANTIC`. Its admission journal watermark is ineligible as a
recovery cut. [Point binding at `#/bindings/5`](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5)

`commerce-resale-read-transport-1` binds
`POST /x-kix-contract-only/read/get_operation_recovery` with the
`local fixture resale reads only` grant. This route covers resale and
settlement receipts, so the original admission operation yields `UNKNOWN`
even when its consumption is visible. The replay rejects a detached prediction
of a recovered receipt based on the `CONSUMED` result.
[Recovery binding at `#/bindings/15`](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15)

Each branch records the complete requests and responses with before and after
digests for all five accepted journals. Both reads preserve every journal.
[Original loss fixture](../../reference/booking_resale_admission/fixtures/commerce_admission_lost_reply_v1.json) ·
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_admission_read_after_loss_v1.json) ·
[Builder validation](../../validation/2026-11-30-plan-commerce-admission-read-after-loss/README.md)

Run the socket-free replay from the repository root.

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_admission_read_after_loss
```

## Issuance reads after a lost reply

Two `read_pairs` entries follow a single `booking-admission/issue-B` send
after `payment-B` and before venue adoption. The issuance caller records
`UNKNOWN` with no receipt in both branches. The booking reads retain the same
payment reference.

| Loss point | `get_booking` for `reserve-B` | `get_credential` for `issue-B`, `buyer-B`, version 1 |
|---|---|---|
| Before dispatch | HTTP 200 · `PAYMENT_NOTED`, slot 1 `RESERVED`, no issued right | HTTP 422 · `{"error":"UNKNOWN_RIGHT","rejected":true}` |
| After dispatch | HTTP 200 · `ISSUED`, slot 1 `ISSUED`, right `issue-B` `ACTIVE` for `buyer-B` at version 1 | HTTP 422 · `{"error":"UNKNOWN_RIGHT","rejected":true}` |

Both point reads use `POST /x-kix-contract-only/local-call` under
`read-model-reference-1` with `grants=none` and `HOLD_SEMANTIC`.
[Booking binding at `#/bindings/1`](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Credential binding at `#/bindings/6`](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6)

The replay checks all four complete responses and keeps the credential
rejections linked to their individual branches. Each read preserves the
state and accepted journals of all five machines. After the fault the only
dispatches are the two reads. Historical issuance recovery remains
`NOT_BOUND` and external Commerce acceptance remains `UNVERIFIED`. Product
policy, provider facts, legal effects and accounting treatment remain
`UNDETERMINED`.
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_issuance_read_after_loss_v1.json) ·
[Historical write fixture](../../reference/booking_resale_admission/fixtures/commerce_issuance_lost_reply_v1.json) ·
[Builder validation](../../validation/2026-11-30-plan-commerce-issuance-read-after-loss/README.md)

Run the socket-free replay from the repository root.

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_issuance_read_after_loss
```

## Booking reads after a lost payment-observation reply

Two `read_pairs` entries follow one send of `booking-admission/payment-B`.
In both branches the caller records `UNKNOWN` after one attempt, with no
delivered receipt and zero follow-up calls.

| Loss point | `get_booking` for `reserve-B` | `get_credential` for `issue-B`, `buyer-B`, version 1 |
|---|---|---|
| [Before dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/12) | HTTP 200 · `CONFIRMED`, `payment_ref=null`, 4 reservation journal entries | HTTP 422 · `{"error":"UNKNOWN_RIGHT","rejected":true}` |
| [After dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/13) | HTTP 200 · `PAYMENT_NOTED`, original `payment_ref`, 5 reservation journal entries | HTTP 422 · `{"error":"UNKNOWN_RIGHT","rejected":true}` |

Both reads use `POST /x-kix-contract-only/local-call` under
`read-model-reference-1` with `grants=none` and `HOLD_SEMANTIC`. In both
histories slot 1 is `RESERVED` and no right has been issued. The replay compares
all four complete responses and verifies zero entries appended by each read
across all five journals. The only after-dispatch append comes from the payment
write. Historical payment recovery remains `NOT_BOUND`, and external Commerce
acceptance remains `UNVERIFIED`.

[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_payment_loss_booking_reads_v1.json) ·
[Historical write fixture](../../reference/booking_resale_admission/fixtures/commerce_payment_observation_lost_reply_v1.json) ·
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Credential binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6) ·
[Replay](../../integration_gate/test_offline_limits.py) ·
[Builder validation](../../validation/2026-12-01-plan-commerce-payment-loss-booking-reads/README.md)

Run the socket-free replay from the repository root.

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_payment_loss_booking_reads
```

## Booking and show reads after a lost initial hold reply

Both branches start from the same registered `show-journey` and attempt the
pinned `booking-resale/reserve-A` hold once. In both, the caller records
`op-booking-resale-reserve-A` as `UNKNOWN`, with a null receipt and zero
retries or follow-up write calls. The read observations leave that outcome
and its retry fence in place.

| Loss point | `get_booking` for `reserve-A` | `get_show` for `show-journey`, slot 0 | Reservation journal |
|---|---|---|---|
| [Before dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/77) | HTTP 422, `UNKNOWN_RESERVATION` | HTTP 200, `FREE`, `reservation_id=null`, `right_id=null` | Zero hold entries appended. Show watermark has 2 entries. |
| [After acceptance](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/78) | HTTP 200, `HELD`, `accepted_entries=1` | HTTP 200, `RESERVED` by `reserve-A`, `right_id=null` | One hold entry appended. Both watermarks have 3 entries. |

The successful reads report logical time `1000000` ms. Both bindings use
`POST /x-kix-contract-only/local-call` under `read-model-reference-1`
with `grants=none` and `HOLD_SEMANTIC`. Each read preserves the state and
journals of all five machines. Both show replies have
`payment_ref_count=0`, and the held booking has null payment, issuance and
admission identifiers. The withheld reply matches the pinned first receipt
in full. External Commerce acceptance remains `UNVERIFIED`. Product TTLs,
fees, compensation and provider terms remain `UNDETERMINED`.

[Paired fixture](../../reference/booking_resale_admission/fixtures/commerce_initial_hold_loss_v1.json) ·
[Pinned first receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/2/receipt) ·
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Show binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/0) ·
[Socket-free replay](../../integration_gate/test_offline_limits.py) ·
[Builder validation](../../validation/2026-12-06-plan-commerce-initial-hold-loss/README.md)

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_initial_hold_loss
```

## Booking and show reads after a lost cancellation reply

Two `read_pairs` entries replay one attempt of `booking-refund/cancel-C` per
branch, followed by `get_booking` and `get_show` on the same in-memory gate.

| Loss point | `get_booking` for `reserve-C` | `get_show` for `show-journey`, slot 2 | Reservation watermark |
|---|---|---|---|
| [Before dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/14) | `CONFIRMED`, `terminal=false`, `RESERVED` by `reserve-C` | `RESERVED` by `reserve-C`, `right_id=null` | 4 journal entries at `1000000` ms |
| [After dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/15) | `CANCELLED`, `terminal=true`, `FREE`, `slot_reservation_id=null` | `FREE`, `reservation_id=null`, `right_id=null` | 5 journal entries at `1000000` ms |

All four replies return HTTP 200 through `POST /x-kix-contract-only/local-call`
under `read-model-reference-1` with `grants=none` and `HOLD_SEMANTIC`. Both
booking replies have null payment, issuance and admission identifiers. Both
show replies list all four slots and report `payment_ref_count=0`. Each read
preserves the state and journals of all five machines. The after-dispatch
cancellation contributes one reservation journal entry.

The original caller outcome is `UNKNOWN` with a null receipt and zero
follow-up calls in both branches. Cancellation receipt lookup stays
`NOT_BOUND`, and external Commerce acceptance stays `UNVERIFIED`. Refund
liability, compensation, provider terms and product policy values remain
`UNDETERMINED`.

[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_cancel_loss_reads_v1.json) ·
[Historical write fixture](../../reference/booking_resale_admission/fixtures/commerce_cancel_lost_reply_v1.json) ·
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Show binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/0) ·
[Builder validation](../../validation/2026-12-01-plan-commerce-cancel-loss-reads/README.md)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cancel_loss_reads
```

## Booking reads after cancelled slot reuse

Three `read_pairs` entries link the nine complete reads to the existing
`payment-b`, `issue-b` and `consume-b` write receipts in
`late-payment-after-cancel`. The replay reads both bookings and `show-1`
immediately after each write on the same in-process gate.

| Checkpoint | `get_booking` for `reserve-1` | `get_booking` for `reserve-2` | `get_show` for `show-1`, slot 0 |
|---|---|---|---|
| `payment-b` | `CANCELLED`, `slot_right_id=null` | `PAYMENT_NOTED`, own payment reference, no right | `RESERVED` by `reserve-2`, `right_id=null` |
| `issue-b` | `CANCELLED`, `slot_right_id="issue-2"` | `ISSUED`, right `issue-2` is `ACTIVE` for `buyer-2` at version 1 | `ISSUED` to `reserve-2`, `right_id="issue-2"` |
| `consume-b` | `CANCELLED`, `slot_right_id="issue-2"` | `CONSUMED`, right `issue-2` is `CONSUMED` at version 2 with `consume_id="consume-2"` on the booking | `ISSUED` to `reserve-2`, `right_id="issue-2"` |

`reserve-1.payment_ref`, `issuance_id`, `right` and `consume_id` are explicitly
null throughout. The `slot_reservation_id` and `slot_right_id` fields describe
the current slot. The nested `right` belongs to the queried booking, so only
`reserve-2` reports `issue-2` there. The index rejects swapped booking pointers
and swapped complete booking responses.

All nine reads return HTTP 200 through the `read-model-reference-1` binding
for `POST /x-kix-contract-only/local-call`. Each preserves the state and
accepted journals of all five machines. The published profile has
`grants=none` and semantic consumption remains `HOLD_SEMANTIC`. External
acceptance remains `UNVERIFIED` and SD1 remains `OPEN` and User-owned.
Compensation remains `UNDETERMINED` with Astra and JunTae. Refund liability
and handling actual late provider facts are outside the synthetic history.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Show binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/0) ·
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_reused_slot_booking_reads_v1.json) ·
[Builder validation](../../validation/2026-11-30-plan-commerce-reused-slot-booking-reads/README.md)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_reused_slot_booking_reads
```

## Booking and show reads at paid reservation expiry

Four read pairs follow the existing `temporal` pack's
`paid-reservation-expiry` case on one in-memory gate. The replay runs all nine
writes in source order, including the `cancel-paid` refusal before the clock
advances. Each checkpoint links to the complete source write outcome.

| Checkpoint | Write outcome | Booking `expired` | Reservation watermark |
|---|---|---|---|
| [Payment](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/30) | Payment observation accepted | `false` | 5 journal entries at `1000000` ms |
| [Expiry](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/31) | Clock advance to `expires_ms` accepted | `true` | 6 journal entries at `1900000` ms |
| [Late issuance](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/32) | HTTP 422 `RESERVATION_EXPIRED` | `true` | 6 journal entries at `1900000` ms |
| [Late cancellation](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/33) | HTTP 422 `COMPENSATION_UNDEFINED` | `true` | 6 journal entries at `1900000` ms |

`get_booking` as `buyer-1` reports `reserve-1` in `PAYMENT_NOTED` with
`order-1`, the original payment reference and 10,001 KRW at every checkpoint.
`get_show` as `organizer` reports slot 0 on `show-1` as `RESERVED` for
`reserve-1` with `right_id=null` and `payment_ref_count=1`. The booking's
`issuance_id`, `right` and `slot_right_id` are null. Slot 1 is `FREE`.
Both late refusals preserve the state and accepted journals of all five
machines. Their complete read responses equal the expiry responses. The
index test rejects a detached fixture that marks slot 0 `FREE` at expiry
even when all four entries carry the updated fixture pins.

All eight replies return HTTP 200 through `POST /x-kix-contract-only/local-call`
under `read-model-reference-1` with `grants=none` and `HOLD_SEMANTIC`.
The timestamp and payment observation are synthetic. Product TTL remains
`UNDETERMINED` with Astra and compensation with Astra and JunTae. Refund
liability remains `UNDETERMINED` with JunTae and legal counsel, and accounting
treatment with JunTae and the accounting owner. External Commerce acceptance
remains `UNVERIFIED` and SD1 remains `OPEN` and User-owned.
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_paid_expiry_reads_v1.json) ·
[Temporal inputs](../../reference/booking_resale_admission/fixtures/commerce_temporal_inputs_v1.json) ·
[Temporal outcomes](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json) ·
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Show binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/0) ·
[Builder validation](../../validation/2026-12-03-plan-plan-commerce-paid-expiry-reads/README.md)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_paid_expiry_reads
```

## Resale transfer receipt recovery and holder reads

Both histories replay the paid `resale-market/market-accept` setup on a fresh
in-memory gate. The original writer sends the same envelope once and records
`UNKNOWN` with no receipt. The later observations are indexed by loss point.

| Loss point | Writer's `get_operation_recovery` | `get_right` as `buyer-1` | `get_right` as `buyer-2` |
|---|---|---|---|
| Before dispatch | HTTP 200 with bare `UNKNOWN` | HTTP 200 with `issue-1` at version 1 | HTTP 404 `NOT_FOUND` |
| After dispatch | HTTP 200 with `CUT_AVAILABLE`, then HTTP 200 with `ACCEPTED` and the complete original market-accept receipt | HTTP 404 `NOT_FOUND` | HTTP 200 with `issue-1` at version 2 |

Use the original actor, operation ID and typed `transfer_id` subject to
request the cut. Pass the entire `CUT_AVAILABLE` watermark verbatim as
`through` on the same gate. The portable `ACCEPTED` expectation points to the
full receipt via `receipt_ref`. The replay compares the returned receipt with
both that golden and the withheld response. Every recovery response has
`retry_granted=false`, and each read preserves all five accepted journals.
[Full receipt](../../reference/booking_resale_admission/fixtures/commerce_market_full_receipts_v1.json#/receipts/resale-market~1market-accept)

Both `POST` routes use the `commerce-resale-read-transport-1` grant
`local fixture resale reads only`. The historical write profile records
`recovery_lookup: NOT_BOUND`. External Commerce acceptance remains
`UNVERIFIED`. Product policy, provider facts, legal and accounting effects,
and economic finality remain `UNDETERMINED`.
[Recovery binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15) ·
[Holder binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) ·
[Historical loss fixture](../../reference/booking_resale_admission/fixtures/commerce_transfer_lost_reply_v1.json) ·
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_transfer_recovery_and_holder_v1.json) ·
[Builder validation](../../validation/2026-12-01-plan-commerce-transfer-recovery-and-holder/README.md)

Run the socket-free replay from the repository root.

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_transfer_recovery_and_holder
```

## One payment reference across two listings

This non-normative Integration Step 2 [fixture](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json)
supplements the pinned index for `kix-commerce-apps`. Its counts and historical
qualifications stay unchanged. Follow [setup_refs](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/setup_refs)
in order on one fresh host. Both tickets belong to the same show. Each payment
uses a distinct operation ID, trace ID and idempotency key.

| Request and outcome | A | B | Holder reads after dispatch |
| --- | --- | --- | --- |
| [A records c3](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/steps/0) · 200 | PAYMENT_NOTED | LISTED | [6 resale entries](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/checkpoints/0) |
| [B reuses c3](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/steps/1) · 422 PAYMENT_BINDING_CONFLICT | PAYMENT_NOTED | LISTED | [6 resale entries](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/checkpoints/1) |
| [B records d4](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/steps/2) · 200 | PAYMENT_NOTED | PAYMENT_NOTED | [7 resale entries](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_payment_ref_v1.json#/checkpoints/2) |

Each reference repeats the shown byte 32 times. The refusal leaves all five
journals unchanged. A retains c3 and B's payment remains null until d4 succeeds.
At every checkpoint, `buyer-A` and `buyer-B` read their own listing and right
at version 1. Only the read cut's generation and token are process-local.
Missing reads remain `NOT_BOUND`.

These in-memory observations establish no transfer, admission, provider
verification, settlement, compensation, economic finality or durability.
Product policy remains `UNDETERMINED` and external acceptance remains `UNVERIFIED`.

[Vector checks](../../reference/booking_resale_admission/test_commerce_cross_listing_payment_ref_vectors.py) ·
[Socket-free replay](../../integration_gate/test_offline_limits.py) (`CommerceGateDispatchTests.test_cross_listing_payment_ref`) ·
[Builder validation](../../validation/2026-12-27-plan-plan-commerce-cross-listing-payment-ref/README.md)

## Two paid listings with one transfer ID

A socket-free gate issues `issue-A` and `issue-B` in separate slots and
records a resale payment for each listing. `listing-A` accepts `transfer-A`.
The subsequent attempt on `listing-B` uses that transfer ID with fresh
operation, trace and idempotency identifiers. It returns HTTP 422
`TRANSFER_BINDING_CONFLICT` and appends zero entries to the reservation,
resale, admission, settlement and credit journals.

| Checkpoint | `listing-A` and `issue-A` | `listing-B` and `issue-B` |
|---|---|---|
| After [accepted transfer](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/steps/7/receipt) | [`TRANSFERRED`](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/0/observations/listing-A/response) with `transfer-A`. [`recipient-A` holds version 2](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/0/observations/right-A/response). | [`PAYMENT_NOTED`](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/0/observations/listing-B/response) with B's resale payment reference. [Seller `buyer-B` holds version 1](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/0/observations/right-B/response). |
| After [refused transfer](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/steps/8/rejection) | [`TRANSFERRED`](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/1/observations/listing-A/response) with `transfer-A`. [`recipient-A` holds version 2](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/1/observations/right-A/response). | [`PAYMENT_NOTED`](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/1/observations/listing-B/response) with B's own resale payment reference and null transfer ID and version after transfer. [Seller `buyer-B` holds version 1](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/checkpoints/1/observations/right-B/response). |

- Listing A's write evidence. [Primary payment](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/6/receipt) · [Issuance](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/8/receipt) · [Resale payment](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/steps/3/receipt)
- Listing B's write evidence. [Primary payment](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/7/receipt) · [Issuance](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/9/receipt) · [Resale payment](../../reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json#/steps/6/receipt)

Read A as `recipient-A` and B as `buyer-B`. Both `POST` routes use
`commerce-resale-read-transport-1` with the grant `local fixture resale reads only`.
The fixture represents the watermark's `generation` and `token` as
`<process-local>`.
The validator checks each ticket's payment, issuance and transfer evidence
against its two read responses and rejects a detached index that assigns A's
genuine receipt to B. External Commerce acceptance remains `UNVERIFIED`.
Product fees, expiry, compensation, provider facts and economic finality remain
`UNDETERMINED`.
[Listing binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Holder binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) ·
[Accepted checkpoint index](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/60) ·
[Refused checkpoint index](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/61) ·
[Builder validation](../../validation/2026-12-05-plan-commerce-cross-listing-transfer-id/README.md)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_listing_transfer_id
```

## Refused transfer and later receipt recovery

Both histories replay the same booking-resale setup through settlement binding
for `listing-A` on fresh in-memory gates.

| History | Writes and caller observation | Published reads |
|---|---|---|
| [Refusal withheld](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/16) | The producer rejects `transfer-A-1` with `SETTLEMENT_NOT_COMMITTED`. The caller sees `UNKNOWN` with no receipt, then sends only reads. | A-1's cut request returns bare `{"status":"UNKNOWN","retry_granted":false}`. Seller `buyer-A` reads `issue-A` at version 1. |
| [Refusal delivered](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/17) | The caller sees `SETTLEMENT_NOT_COMMITTED` for A-1. The fixture commits settlement, then accepts `transfer-A-2`. | Request A-2's cut and use it verbatim for both lookups. A-1 still returns bare `UNKNOWN`. A-2 returns `ACCEPTED` with the exact `accept-A` receipt. Buyer `buyer-B` reads `issue-A` at version 2. |

The index links the refusal code, settlement commit receipt and transfer
receipt to their original booking-resale vectors. The recovery requests use
the original actor, operation ID and typed `transfer_id` subject. Both
`POST` routes use the `commerce-resale-read-transport-1` profile and grant
`local fixture resale reads only`. The historical write profile
`commerce-fixture-8ba7f6c-1` records `recovery_lookup: NOT_BOUND`. Every
recovery response denies retry, and each read appends zero journal entries.
[Refusal code](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/22/rejection_code) ·
[Settlement receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/23/receipt) ·
[Transfer receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/24/receipt) ·
[Recovery binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15) ·
[Holder binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) ·
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_refused_transfer_recovery_v1.json) ·
[Builder validation](../../validation/2026-12-01-plan-commerce-refused-transfer-recovery/README.md)

Run the socket-free replay from the repository root.

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_refused_transfer_recovery
```

## Reading the record

`record_schema_version` (`kix-commerce-companion-evidence-index/1`) describes
only this local evidence metadata. `record_kind` is
`NON_NORMATIVE_COMPANION_EVIDENCE_INDEX`, `normative` is false and `consumer` is
`kix-commerce-apps`. These fields define no protocol encoding or wire schema.

`binding_index`, `producer_tuple`, and every pack's `input`/`output` contain
`path`, `sha256` and `gitBlob`. Both digests are computed from raw file bytes;
the Git blob digest includes the Git blob header. They identify bytes, without
asserting authenticity, durability, finality or production readiness.

The ordered `packs` contain `id`, input/output pins, `replay_test`,
`limitations` and ordered `entries`. Each entry records:

- `case_id`: exact existing case ID, or JSON null for the original ungrouped journey.
- `step_id` and `action`: exact source identities, checked against the outcome,
  published FSM catalogue and binding entry.
- `input_ref`: repository-relative input path plus JSON pointer ending in
  `/steps/<j>/body` or `/cases/<i>/steps/<j>/body`.
- `outcome_ref`: paired outcome path plus pointer to the complete step object,
  including its existing `input_ref`; `outcome_kind` is `receipt` or `rejection_code`.
- `binding_ref`: unchanged binding index path plus `#/commands/items/<k>`;
  `binding_status` copies that entry's existing status exactly.

The validator checks fixed input/output pairings independently of this record,
ordered one-to-one case/step coverage, digests, reference resolution and replay
symbol existence. Detached negative controls reject omissions, duplicates,
crossed associations (including valid alternate digests and same-action steps
in different cases), changed published actions and false qualification claims.
Existing replay suites verify outcome behavior and bytes; this companion does
not replace their tests or regenerate their vectors.

## Resale settlement commit recovery handoff

The portable companion for `booking-resale/settle-resale-commit` links the
historical write under `commerce-fixture-8ba7f6c-1` to the separate
`commerce-resale-read-transport-1` profile. The caller observes `UNKNOWN`
in both loss histories. A drop before dispatch leaves the settlement
`CAPTURED` and the cut request returns bare `UNKNOWN`. With a withheld
successful reply, the settlement is `COMMITTED` and the cut request returns
`CUT_AVAILABLE` without a receipt. Lookup with that complete cut and the
original actor, operation ID and settlement subject then returns `ACCEPTED`
with the full step-23 golden receipt. An earlier cut or a mismatched actor
returns bare `UNKNOWN`. Every recovery response denies retry. Reads append
zero entries across the five machine journals, and the listing stays
`PAYMENT_NOTED` with seller `buyer-A` holding `issue-A` at version 1.

For each recovery step, overlay its `request` fields on `recovery_request`.
When `through_from` is present, pass the complete `accepted_through` from
the named earlier response on the same gate. Its generation and token are
process-local. The historical write fixture's `recovery_lookup` value is
`NOT_BOUND`. The read grant covers local fixture resale reads only.
External Commerce acceptance is `UNVERIFIED`. Product policy, provider
facts, legal and accounting effects, and economic finality are `UNDETERMINED`.
[Recovery companion](../../reference/booking_resale_admission/fixtures/commerce_resale_commit_recovery_handoff_v1.json) ·
[Historical write fixture](../../reference/booking_resale_admission/fixtures/commerce_resale_commit_lost_reply_v1.json) ·
[Published read binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) ·
[Builder validation](../../validation/2026-11-29-plan-plan-commerce-commit-recovery-handoff/README.md)

Socket-free replay from the repository root

```sh
python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_commit_recovery_handoff
```

## Mock refund-acceptance receipt recovery

Two `read_pairs` entries follow one `booking-refund/observe-mock-acceptance`
attempt per branch. The caller records `UNKNOWN` with no receipt or write retry.
The historical `commerce-fixture-8ba7f6c-1` write has `recovery_lookup: "NOT_BOUND"`.

| Loss point | Receipt recovery | Settlement point view for `settle-refund` |
|---|---|---|
| Before dispatch | HTTP 200 · `UNKNOWN` | `CAPTURED` · 0 KRW accepted, 12,000 KRW outstanding |
| Successful reply withheld | HTTP 200 · `CUT_AVAILABLE`, then `ACCEPTED` with the complete [step-38 first receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/38/receipt) | `CAPTURED` · 12,000 KRW accepted, 0 KRW outstanding |

The recovery reads use the original actor, operation ID and `settlement_id`
subject. Send `request_cut: true` to
`POST /x-kix-contract-only/read/get_operation_recovery`. When the response is
`CUT_AVAILABLE`, send its complete `accepted_through` as `through` on the same
gate. The fixture marks the generation and token as process-local and points
to the pinned receipt for `body.receipt`. The replay checks the echoed cut and
the digest computed from the live lookup request. The published grant is
`local fixture resale reads only`. [Recovery binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15)

The point view uses `get_settlement` with `body.settlement_id` through
`POST /x-kix-contract-only/local-call` under `read-model-reference-1`, with
`grants: "none"` and `HOLD_SEMANTIC`. The settlement and its claim both report
`funds_executed=false` and `external_return_closed=false` in each branch.
Every recovery response reports `retry_granted=false`. Each read preserves
all five machine states and journals. [Point binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/7)

External Commerce acceptance remains `UNVERIFIED`. Product policy, provider
facts, legal and accounting effects, and economic finality remain `UNDETERMINED`.
[Read fixture](../../reference/booking_resale_admission/fixtures/commerce_refund_receipt_recovery_v1.json) ·
[Historical write fixture](../../reference/booking_resale_admission/fixtures/commerce_refund_acceptance_lost_reply_v1.json) ·
[Builder validation](../../validation/2026-11-30-plan-commerce-refund-receipt-recovery/README.md)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_refund_receipt_recovery
```

## Qualification and evidence limitations

The original binding index and
[producer tuple](PRODUCER_QUALIFICATION_TUPLE_V1.json) remain byte-identical.
Later evidence does not upgrade an original **BOOTSTRAP_SCHEMA_BOUND** command
to **MOCK_EVIDENCE**. BOOTSTRAP is not consumer acceptance.

Semantic consumption remains **HOLD_SEMANTIC**. All **13 reads remain NOT_BOUND**
in the historical consumer binding index. The published local-call read profile
has fixture scope and grants `none`.
[Read binding by transport](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

SD1 remains **OPEN, User-owned and unresolved**; no option, waiver or verifier
order is chosen. External `kix-commerce-apps` acceptance is **UNVERIFIED**: its
adapter is outside this repository and was not invoked.

Historical receipts preserve first results and can differ from later state.
Replaying one grants no new execution authority. Rejected-key retention is
process-local, outside business snapshots/journals, and proves no durable
recovery. Reservation confirmation, payment observation, settlement commitment,
issuance, transfer and admission remain separate facts.

Clocks, prices, fees and other fixture constants are synthetic examples, not
approved defaults. Product policy values stay **UNDETERMINED** with existing
Astra/User owners; legal, accounting and provider questions retain their
recorded owners. These source-informed mock histories prove no real funds,
PG/bank/KYC calls, venue acceptance, chain finality, legal compliance,
distributed fencing or production readiness. No public endpoint, Sui
testnet/mainnet or production runtime is involved.

[Coverage, actual commands, byte preservation and limitations](../../validation/2026-11-17-plan-commerce-companion-evidence-index/README.md)
record this builder's local work. Local success is not clean-room independence,
A2 non-author exact-final-head review or hosted exact-head KTX/KIX CI. Those
remain supervisor delivery gates.

## Resale expiry extension

The seventh family adds two complete ordered histories through the existing
in-process `FsmHost`: unpaid expiry rejects payment with `LISTING_NOT_OPEN`;
paid expiry preserves `PAYMENT_NOTED` and the observed payment reference/amount,
rejects transfer with `LISTING_NOT_OPEN`, and rejects seller cancellation with
`COMPENSATION_UNDEFINED`. Holder `buyer-1` and version `1` remain unchanged.
Expiry is diagnostic, not a phase. The pack introduces no compensation, refund,
automatic relisting or transfer behavior.

Original-key listing/payment replay after clock advancement returns the first
receipt (`expired: false`), while current diagnostics retain `expired: true`.
The new outcome schema `kix-commerce-resale-expiry-receipts/1` contains the
fixture pin, sorted source pins and ordered cases/steps. Each step has `id`,
`action`, `input_ref`, exactly one of `receipt`/`rejection_code`, and a detached
`diagnostic_snapshot` of local views. Full machine state, digest and journals
are checked for rejection/replay non-mutation in memory; these are not read APIs.
The published listing amount and the accepted payment journal retain the amount;
there is no invented `payment_amount` view field.

The original six packs and all qualification metadata are preserved. Product TTL
and compensation policy remain **UNDETERMINED** with Astra/User and existing
legal/accounting owners. [Extension coverage and actual local verification](../../validation/2026-11-17-plan-plan-commerce-resale-expiry-vectors/README.md)
provide builder evidence only; no external consumer acceptance or A2 review is claimed.

### Market page and seller detail after expiry

Each history uses one socket-free gate for its writes and both routed reads.
Both routes use the `local fixture resale reads only` grant, and all fourteen
responses return HTTP 200. An empty page has `entries=[]`, `next_cursor=null`
and `truncated=false`. At all seven checkpoints the seller `buyer-1` holds
`issue-1` at version 1 with `transfer_id=null`.

| Checkpoint | Viewer's `list_open_listings` | Seller's `get_listing` for `list-1` | Resale journal entries |
|---|---|---|---:|
| [Unpaid listing](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/23) | `list-1` | `LISTED`, `expired=false`, `payment_ref=null` | 3 |
| [Unpaid expiry](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/24) | Empty | `LISTED`, `expired=true`, `payment_ref=null` | 4 |
| [Unpaid listing replay](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/25) | Empty | `LISTED`, `expired=true`, `payment_ref=null` | 4 |
| [Paid history at listing](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/26) | `list-1` | `LISTED`, `expired=false`, `payment_ref=null` | 3 |
| [Paid expiry](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/27) | Empty | `PAYMENT_NOTED`, `expired=true`, original payment reference | 5 |
| [Paid listing replay](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/28) | Empty | `PAYMENT_NOTED`, `expired=true`, original payment reference | 5 |
| [Paid payment replay](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/29) | Empty | `PAYMENT_NOTED`, `expired=true`, original payment reference | 5 |

Original-key replays return their first receipts with `duplicate=true`,
`applied=null` and `listing.expired=false`. The companion-index control
substitutes the listing from the original payment receipt for the current
seller body and fails at the checkpoint comparison. Each pair shares the same
signed `accepted_through` watermark, at fixture time `1000000` ms when listed and
`1900000` ms from expiry onward. Each read preserves the settlement,
reservation, resale, admission and credit states and accepted journals.

[Paired fixture](../../reference/booking_resale_admission/fixtures/commerce_expired_listing_reads_v1.json) ·
[Page binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10) ·
[Seller detail binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Builder validation](../../validation/2026-12-02-plan-commerce-expired-listing-reads/README.md)

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_expired_listing_reads
```

## Admission cancellation extension

The eighth family adds three independent histories (26 steps) through unchanged
`FsmHost`, based on [§11.4](../contracts/BOOKING_RESALE_ADMISSION_GATES.md#114-순서)
and `AdmissionFsmTests.test_cancel_before_issue_blocks_entry_and_cancel_after_issue_does_not_void_it`.
Cancellation before payment/issuance rejects adoption with `TICKET_CANCELLED`;
payment observation without issuance rejects it with `TICKET_NOT_ISSUED`.
Cancellation after issuance and after consumption returns `CANCEL_AFTER_ISSUE`.
The issued credential remains usable through explicit adoption (`ELIGIBLE`),
authorization (`AUTHORIZED`) and consumption (`CONSUMED`, version 2).
Cancellation of `PAYMENT_NOTED` belongs to the separate compensation boundary,
covered by prior temporal vectors; this pack defines no refund or compensation.

`kix-commerce-admission-cancellation-receipts/1` records the input pin, sorted
source pins, ordered cases and complete receipts or refusal codes with exact
`input_ref` pointers. Each detached diagnostic snapshot includes all five
machines' canonical business state, digest and accepted journals plus local
views. Every refusal preserves those observations. Rejected-key retention is
separately checked as process-local bookkeeping via repeated rejection and
changed-binding conflict; these snapshots exclude it and prove no restart
persistence. They are not published read responses.

The original seven packs and 267 entries are preserved, as are all qualification
metadata and original binding statuses. Product policy values remain
**UNDETERMINED—Astra/User**; legal effects remain **UNDETERMINED—User/legal**.
[Coverage and actual local verification](../../validation/2026-11-18-plan-plan-commerce-admission-cancellation-vec/README.md)
are source-informed builder evidence, not A2 independent review, hosted
exact-head CI or external consumer acceptance.

## Expired hold release and slot reuse extension

The ninth family adds two 15-step histories through `FsmHost` at a synthetic
hold's expiry boundary and one millisecond later. A stays `HELD` with its slot
`RESERVED` after expiry. Confirmation returns `RESERVATION_EXPIRED` and B's
competing hold returns `SLOT_OCCUPIED`. Explicit `reservation_release` makes A
`RELEASED` and the slot `FREE`. Retrying B's rejected key while free still
returns `SLOT_OCCUPIED`. An otherwise identical fresh-key hold allocates B.
Repeated rejected keys after reuse retain their original codes. Changing the
buyer under B's rejected key returns `IDEMPOTENCY_CONFLICT`.
[Reservation contract §§9.2–9.4](../contracts/BOOKING_RESALE_ADMISSION_GATES.md#92-전이)

Original A hold/release and successful B hold keys replay their complete first
receipts, with only replay metadata changed. A's historical hold says `HELD`
and its historical release says `FREE`, while current diagnostics show A
`RELEASED`, B `HELD`, and the slot occupied by B. A's current slot fields refer
to B. The reservation machine derives the `expired` diagnostic for pre-issue phases.

`kix-commerce-hold-release-receipts/1` contains raw-byte fixture/source pins,
ordered outcomes and exact input pointers. Each `diagnostic_snapshot` includes
all five machines' business state, digest and accepted journals plus available
reservation and show views. Every rejection and replay preserves those
observations. Rejected-key retention is process-local and outside the diagnostic
snapshot. Detached controls reject premature freeing, double occupancy, changed
outcomes and crossed references. Test-local journal effects exercise the
non-mutation guard.

`HOLD_SEMANTIC`, all 13 reads `NOT_BOUND`, SD1 `OPEN` and User-owned, and external
acceptance `UNVERIFIED` remain. TTL and policy values remain
**UNDETERMINED—Astra/User**. Legal effects remain **UNDETERMINED—User/legal**.
Hosted exact-head CI and A2 non-author review remain supervisor delivery gates.
[Coverage and local verification](../../validation/2026-11-18-plan-plan-commerce-hold-release-vectors/README.md)

## Linked purchase and partial refund

`linked_refund` appends 18 associations to the preceding nine packs and 323
associations. The history binds `reserve-1` to `claim-1`, commits the mock
settlement and issues `issue-1` explicitly. After adoption, reservation
cancellation yields `CANCEL_AFTER_ISSUE` with identical business snapshots.
The ensuing refund obligation and partial mock cancellation acceptance both use
`claim-1`. The acceptance leaves the active right and populated admission journal
intact. Separate receipts record `AUTHORIZED` and `CONSUMED_ONCE`.
[Replay guide](../../reference/booking_resale_admission/README.md#commerce-linked-purchase-and-partial-refund-vectors)

Compensation policy is **UNDETERMINED** with Astra and JunTae. Legal refund
liability is **UNDETERMINED** with JunTae and legal counsel. The index retains
`HOLD_SEMANTIC`, 13 reads `NOT_BOUND`, SD1 `OPEN` and User-owned, and external
acceptance `UNVERIFIED`.
[Replay](../../reference/booking_resale_admission/test_commerce_linked_refund_vectors.py) ·
[Coverage and local verification](../../validation/2026-11-20-plan-commerce-linked-refund-vectors/README.md)

## Late payment after booking cancellation

`late_payment_after_cancel` appends 16 associations. A confirmed unpaid
`order-1` is cancelled, and buyer 2 confirms a replacement booking for the same
slot. The late synthetic payment for `order-1` and its original-key replay both
return `TERMINAL_IMMUTABLE` with identical machine states, digests and accepted
journals. The original cancellation key returns the historical `FREE` slot in
its receipt while the current slot stays reserved for buyer 2. The replacement
has separate receipts for its own payment, issuance, authorization and
consumption. [Replay guide](../../reference/booking_resale_admission/README.md#commerce-late-payment-after-booking-cancellation-vectors)

Compensation is **UNDETERMINED** with Astra and JunTae. Refund liability and
actual late-fact custody are outside this history. Actual provider facts remain
subject to the state lifecycle contract. The pack carries `HOLD_SEMANTIC`,
all 13 reads are `NOT_BOUND`, SD1 is `OPEN` and User-owned, and external
acceptance is `UNVERIFIED`.
[State lifecycle §3](../contracts/STATE_LIFECYCLE.md#3-lc-fact--늦은-사실-보존) ·
[Coverage and local verification](../../validation/2026-11-20-plan-commerce-late-payment-after-cancel/README.md)

## Show-scoped payment references

`payment_ref_scope` records one 16-step history across two shows in the same
in-memory host. Reusing the primary reference for a resale on `show-1` returns
`PAYMENT_BINDING_CONFLICT` and preserves the unpaid listing, seller's right
version, and all five business journals. A fresh key with a distinct reference
records the resale payment. A separate command transfers the right. The
primary payment for `show-2` records the original reference while `show-1`
retains its primary payment. [Contract §§3–4](../contracts/BOOKING_RESALE_ADMISSION_GATES.md) ·
[Replay guide](../../reference/booking_resale_admission/README.md#commerce-payment-reference-scope-vectors) ·
[Builder validation](../../validation/2026-11-20-plan-commerce-payment-ref-scope/README.md)

Immediately after `payment-2`, both `get_booking` calls return HTTP 200 with
the same primary payment reference (`ab` repeated 32 times), amount `10001`
KRW, and slot `0`. The request selects the booking by `body.reservation_id`.
Both responses have null `admission_id` and `consume_id`.

| Reservation | Show / order | Phase | Issuance ID | Full response |
|---|---|---|---|---|
| `reserve-1` | `show-1` / `order-1` | `ISSUED` | `issue-1` | [Response](../../reference/booking_resale_admission/fixtures/commerce_cross_show_payment_reads_v1.json#/checkpoints/0/observations/reserve-1/response) |
| `reserve-2` | `show-2` / `order-2` | `PAYMENT_NOTED` | null | [Response](../../reference/booking_resale_admission/fixtures/commerce_cross_show_payment_reads_v1.json#/checkpoints/0/observations/reserve-2/response) |

The [companion read pair](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/57)
links the full requests and responses to five receipts. The first booking
shows the original issuance, and the transfer receipt records resale
ownership for `buyer-2`.
[First payment](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/4/receipt) ·
[Issuance](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/5/receipt) ·
[Resale payment](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/10/receipt) ·
[Transfer](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/11/receipt) ·
[Second payment](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/15/receipt)

Both reads use `read-model-reference-1` on the local-call route with grant
`none` and `HOLD_SEMANTIC`. The seven pending transport reads retain
`NOT_BOUND`. Each response reports 10 accepted reservation journal entries
at logical time `1000000` ms. The reads append zero entries across all five
journals. The index validator rejects swapped responses even when the
payment references match.
[Transport binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Builder validation](../../validation/2026-12-05-plan-commerce-cross-show-payment-reads/README.md)

```bash
PYTHONPATH=. python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_show_payment_reads
```

This history carries `HOLD_SEMANTIC`, 13 `NOT_BOUND` reads, SD1 `OPEN` and
User-owned, and external acceptance `UNVERIFIED`. The semantic grant for
`commerce-fixture-8ba7f6c-1` covers the steps and outcomes listed in its
qualification table. [Scoped fixture qualification](COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.md)

### Booking and listing at the resale payment checkpoints

On one in-memory gate, the replay reads `reserve-1` and `list-1` immediately
after each write outcome. All three booking replies return the original
`ISSUED` reservation for `buyer-1`, its primary payment reference (`ab`
repeated 32 times), and `issue-1`. The seller's listing reply reports the
current holder of `issue-1`. Its `current_version` is the holder's right
version, and its `version` records the version at listing.

| Checkpoint and original outcome | Listing phase | Resale payment reference | Holder / current version | Transfer ID | Full replies |
|---|---|---|---|---|---|
| [`reuse-primary` refusal](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/9/rejection_code) · `PAYMENT_BINDING_CONFLICT` | `LISTED` | null | `buyer-1` / 1 | null | [Booking](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json#/checkpoints/0/observations/get_booking/response) · [Listing](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json#/checkpoints/0/observations/get_listing/response) |
| [`resale-payment` receipt](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/10/receipt) | `PAYMENT_NOTED` | `cd` repeated 32 times | `buyer-1` / 1 | null | [Booking](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json#/checkpoints/1/observations/get_booking/response) · [Listing](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json#/checkpoints/1/observations/get_listing/response) |
| [`transfer` receipt](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/11/receipt) | `TRANSFERRED` | `cd` repeated 32 times | `buyer-2` / 2 | `transfer-1` | [Booking](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json#/checkpoints/2/observations/get_booking/response) · [Listing](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_checkpoints_v1.json#/checkpoints/2/observations/get_listing/response) |

`get_booking` uses local-call with grant `none` and `HOLD_SEMANTIC`.
The dedicated `get_listing` uses the `local fixture resale reads only` grant.
All six reads return HTTP 200. The refusal and each read append zero entries
across all five journals. Replacing the payment checkpoint's listing reply
with the transfer reply fails the index's receipt comparison.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Listing binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Companion read pairs](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/70) ·
[Builder validation](../../validation/2026-12-06-plan-commerce-resale-payment-checkpoints/README.md)

### Resale payment receipt recovery before transfer

Two fresh socket-free gates replay `payment-ref-scope` through the
`reuse-primary` refusal, then attempt `resale-payment` for `list-1`.
Both callers record `UNKNOWN` after one attempt, with a null receipt and
zero follow-up write calls. The original writer requests recovery. The
seller `buyer-1` reads the listing and right on the same gate.
[Caller record](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/expected_caller)

| Reply loss | Writer recovery | Seller listing | Seller right | Accepted resale entries |
|---|---|---|---|---|
| Before dispatch · [producer evidence](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/0/producer_evidence) | [`UNKNOWN`](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/0/observations/request-cut/response) | [`LISTED`, null payment reference](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/0/observations/get_listing/response) | [`buyer-1` holds `issue-1` at version 1](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/0/observations/get_right/response) | 3 → 3 |
| After acceptance · [producer evidence](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/1/producer_evidence) | [`CUT_AVAILABLE`](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/1/observations/request-cut/response) → [`ACCEPTED`](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/1/observations/recover-first-receipt/response) with the [first payment receipt](../../reference/booking_resale_admission/fixtures/commerce_payment_ref_scope_receipts_v1.json#/cases/0/steps/10/receipt) | [`PAYMENT_NOTED`, `cd` repeated 32 times](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/1/observations/get_listing/response) | [`buyer-1` holds `issue-1` at version 1](../../reference/booking_resale_admission/fixtures/commerce_resale_payment_recovery_v1.json#/cases/1/observations/get_right/response) | 3 → 4 |

Every recovery reply has `retry_granted=false`. The accepted lookup passes
the entire live cut from the same gate and echoes that cut. Both listings
have `transfer_id=null` and `ownership_transferred=false`. Admission receives
zero entries, and all seven reads preserve state and journals across the
five machines. The index rejects the later transfer receipt if substituted
for the payment receipt.
[Recovery binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15) ·
[Listing binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Right binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) ·
[Before-dispatch pair](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/85) ·
[After-acceptance pair](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/86) ·
[Builder validation](../../validation/2026-12-07-plan-commerce-resale-payment-recovery/README.md)

### Lost delisting reply and venue eligibility

Both histories replay `listing-cancel-before-entry` through the
`authorize-listed` refusal and attempt `cancel-list` once. The caller
records `UNKNOWN` with a null receipt and zero retries, then requests
recovery using actor `fixture-actor`, operation ID `op-delisting-cancel-list`,
and subject `resale_cancel_listing/listing_id/list-1`.
[Caller record](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/expected_caller)

| Reply loss | Recovery | Market page | Venue presentation |
|---|---|---|---|
| [Before dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/87) | [`UNKNOWN`](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/0/observations/request-cut/response) | [`list-1` is `LISTED`](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/0/observations/list_open_listings/response) | [`fresh=false`, `LISTING_LOCKED`](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/0/observations/get_credential/response) |
| [After acceptance](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/88) | [`CUT_AVAILABLE`](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/1/observations/request-cut/response) → [`ACCEPTED`](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/1/observations/recover-first-receipt/response) with the exact [`cancel-list` receipt](../../reference/booking_resale_admission/fixtures/commerce_entry_resale_order_receipts_v1.json#/cases/0/steps/12/receipt) | [Empty page](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/1/observations/list_open_listings/response) | [`fresh=true`, `decision=null`](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json#/cases/1/observations/get_credential/response) |

Send `request_cut=true` on the first recovery read. On `CUT_AVAILABLE`,
send the complete live `accepted_through` as `through` on the same gate
and omit `request_cut`. The lookup echoes the cut. All recovery replies have
`retry_granted=false`. Recovery and the market page use the
`commerce-resale-read-transport-1` grant, `local fixture resale reads only`.
The credential uses the local-call `read-model-reference-1` binding with
grant `none` and semantic status `HOLD_SEMANTIC`.
[Recovery binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15) ·
[Market binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10) ·
[Credential binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6)

Both readings concern `issue-1` at version 1 for `buyer-1`. The credential
is `ELIGIBLE` with null `admission_id` and `consume_id` in both histories.
Only the accepted cancellation appends a resale journal entry. All seven
reads preserve state and journals across the five machines. Both histories
end before `authorize-after-cancel`.
[Fixture](../../reference/booking_resale_admission/fixtures/commerce_lost_delisting_receipt_v1.json) ·
[Builder validation](../../validation/2026-12-08-plan-commerce-lost-delisting-receipt/README.md)

Socket-free replay from the repository root

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_lost_delisting_receipt
```

### Competing resale buyer

One socket-free gate replays the buyer-release setup through `list` and sends
six fresh writes to `POST /x-kix-contract-only/local-call`. The listing names
`buyer-2` as recipient throughout. The seller `buyer-1` reads `list-1` after
every write. The current holder reads the same ticket, `issue-1`, at each
checkpoint. Both point reads use the `local fixture resale reads only` grant
and return HTTP 200.

| Checkpoint and write outcome | Listing phase | Buyer / hold | Ticket holder / version | Accepted resale entries | Read responses |
|---|---|---|---|---:|---|
| [Competing hold before recipient](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/79) · [422 `RECIPIENT_MISMATCH`](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/0/rejection) | `LISTED` | null / null | `buyer-1` / 1 | 3 | [Listing](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/0/observations/get_listing/response) · [Right](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/0/observations/get_right/response) |
| [Recipient takes hold](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/80) · [200 receipt](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/1/receipt) | `BUY_HELD` | `buyer-2` / `hold-1` | `buyer-1` / 1 | 4 | [Listing](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/1/observations/get_listing/response) · [Right](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/1/observations/get_right/response) |
| [Fresh competing hold](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/81) · [422 `BUYER_HOLD_LOCKED`](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/2/rejection) | `BUY_HELD` | `buyer-2` / `hold-1` | `buyer-1` / 1 | 4 | [Listing](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/2/observations/get_listing/response) · [Right](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/2/observations/get_right/response) |
| [Competing payment](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/82) · [422 `BUYER_MISMATCH`](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/3/rejection) | `BUY_HELD` | `buyer-2` / `hold-1` | `buyer-1` / 1 | 4 | [Listing](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/3/observations/get_listing/response) · [Right](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/3/observations/get_right/response) |
| [Recipient payment](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/83) · [200 receipt](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/4/receipt) | `PAYMENT_NOTED` | `buyer-2` / `hold-1` | `buyer-1` / 1 | 5 | [Listing](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/4/observations/get_listing/response) · [Right](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/4/observations/get_right/response) |
| [Explicit transfer](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/84) · [200 receipt](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/5/receipt) | `TRANSFERRED` | null / null | `buyer-2` / 2 | 6 | [Listing](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/5/observations/get_listing/response) · [Right](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/checkpoints/5/observations/get_right/response) |

The three refusals and all twelve reads preserve state and accepted journals
across reservation, resale, settlement, admission and credit. The accepted
payment records 10,001 KRW and the synthetic `cd` reference with
`transfer_id=null` and `ownership_transferred=false`. The explicit
`transfer-1` clears the hold and sets `ownership_transferred=true`. The
index rejects the transfer's right observation at the payment checkpoint
even when the payment watermark and request still match.
[Listing binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Right binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12) ·
[Builder validation](../../validation/2026-12-07-plan-commerce-competing-resale-buyer/README.md)

## Resale buyer-hold release

`resale_buyer_release` records one 16-step history. A wrong-buyer release
returns `BUYER_MISMATCH` and preserves state, accepted journals and views. The
named buyer releases `hold-1`, returning `list-1` to `LISTED` with the seller
still holding `issue-1` at version 1 and no resale payment recorded. The same
recipient acquires `hold-2`. Replaying the original release key returns its
historical `LISTED` receipt with `duplicate: true` and `applied: null` while the
current listing remains `BUY_HELD` under `hold-2`. A separate payment observation
records `PAYMENT_NOTED`, and the explicit transfer moves `issue-1` to `buyer-2`
at version 2.
[Resale transitions §10.2](../contracts/BOOKING_RESALE_ADMISSION_GATES.md#102-전이) ·
[Replay guide](../../reference/booking_resale_admission/README.md#commerce-resale-buyer-hold-release-vectors)

The pack is non-normative mock evidence under `HOLD_SEMANTIC`. All three
release calls retain `BOOTSTRAP_SCHEMA_BOUND`. The exact replay symbol is
`CommerceResaleBuyerReleaseVectorTests.test_complete_output_bytes_and_references`.
[Replay suite](../../reference/booking_resale_admission/test_commerce_resale_buyer_release_vectors.py) ·
[Coverage and local verification](../../validation/2026-11-20-plan-commerce-resale-buyer-release/README.md)

The five read pairs link each write receipt to a fresh market page for
`viewer` and a fresh `get_listing` for seller `buyer-1`. Both routes return
HTTP 200 on the same in-memory gate.

| Checkpoint | `list_open_listings` | Seller's `get_listing` for `list-1` | Resale journal entries |
|---|---|---|---:|
| [First release](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/18) | `list-1` | `LISTED`, no buyer hold. `buyer-1` holds `issue-1` at version 1. | 5 |
| [Fresh buyer hold](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/19) | Empty | `BUY_HELD` under `hold-2` for `buyer-2`. | 6 |
| [Replay of first release](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/20) | Empty | `BUY_HELD` under `hold-2` for `buyer-2`. The duplicate write receipt still reports `LISTED`. | 6 |
| [Resale payment observation](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/21) | Empty | `PAYMENT_NOTED` with the resale payment reference. `buyer-1` still holds the right at version 1. | 7 |
| [Explicit transfer](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/22) | Empty | `TRANSFERRED` via `transfer-1`. `buyer-2` holds the right at version 2. | 8 |

Use the fresh open page for market availability and the fresh seller detail for
the current phase. The duplicate receipt records what the first release applied.
The replay checks both full read responses at each checkpoint, with zero
entries appended to any of the five accepted journals. The index validator
rejects a detached fixture that substitutes the first release's listing for
the detail at replay. The published `commerce-resale-read-transport-1` grant
is `local fixture resale reads only`. Unlisted write contexts retain
`HOLD_SEMANTIC`. The seven pending product reads retain `NOT_BOUND`.
[Consumer vectors](../../reference/booking_resale_admission/fixtures/commerce_release_replay_market_reads_v1.json) ·
[Page binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10) ·
[Seller detail binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11) ·
[Builder validation](../../validation/2026-12-02-plan-plan-commerce-release-replay-market-read/README.md)

Run the socket-free replay from the repository root.

```bash
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_release_replay_market_reads
```

## Admission replay after resale

The authorization for `buyer-1` at version 1 expires before the resale
payment and transfer. After `buyer-2` acquires the right at version 2,
the same authorization key and body return the first `admit-1` receipt with
`duplicate: true` and `applied: null`. The fresh version-1 consume returns
`STALE_VERSION`. Neither call appends to an accepted journal or records
consumption. The current mock resale holder stays `buyer-2` at version 2.

The pack carries `HOLD_SEMANTIC`. Its current-state observations are
test-harness evidence. The exact replay symbol is
`CommerceAdmissionReplayAfterResaleVectorTests.test_complete_output_bytes_and_references`.
[Inputs and evidence pointers](../../reference/booking_resale_admission/fixtures/commerce_admission_replay_after_resale_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_admission_replay_after_resale_receipts_v1.json) ·
[Replay guide and command](../../reference/booking_resale_admission/README.md#commerce-admission-replay-after-resale-vectors) ·
[Coverage and local verification](../../validation/2026-11-26-plan-commerce-admission-replay-after-resale/README.md)

## Replacement admission binding

`replaced_admission_binding` follows the temporal case through replacement
and presents three fresh consumes for the same paid, issued right. The old
gate with the replacement request returns `GATE_MISMATCH`. The replacement
gate with the old request returns `ADMISSION_REQUEST_MISMATCH`. Each refusal
preserves `admit-2`, right version 1 and every accepted journal. The matching
pair returns `CONSUMED_ONCE`, detaches the authorization and advances the
right to version 2. The bound admission and reservation journals each append
one consume and the slot stays `ISSUED`.

All three presentations carry the `admission_consume` binding
`MOCK_EVIDENCE`. The pack carries `HOLD_SEMANTIC` and links the original
payment and issuance receipts separately. The replay symbol is
`CommerceReplacedAdmissionBindingVectorTests.test_complete_output_bytes_and_references`.
[Inputs and receipt pointers](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_receipts_v1.json) ·
[Replay command](../../reference/booking_resale_admission/README.md#commerce-replacement-admission-binding-vectors) ·
[Coverage and local verification](../../validation/2026-11-27-plan-commerce-replaced-admission-binding/README.md)

The companion index pairs `get_booking` and `get_admission` immediately
after each checkpoint. Both requests use `buyer-1` and keep the same
operation ID for their respective query across the replay. Each observation
records the full request and HTTP 200 envelope, the query digest, its
machine's journal watermark and the five journal digests before and after
the read. Each read preserves all five machine states and journals.

| Checkpoint and write outcome | Booking read | Admission read | Current authorization, right version, consume |
|---|---|---|---|
| [Original authorization](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_receipts_v1.json#/cases/0/steps/8/receipt) | [`get_booking`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/0/observations/get_booking/response) | [`get_admission`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/0/observations/get_admission/response) | `admit-1` at `gate-a`, version 1, zero consumes |
| [Replacement authorization](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_receipts_v1.json#/cases/0/steps/11/receipt) | [`get_booking`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/1/observations/get_booking/response) | [`get_admission`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/1/observations/get_admission/response) | `admit-2` at `gate-b`, version 1, zero consumes |
| [`GATE_MISMATCH`](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_receipts_v1.json#/cases/0/steps/12/rejection_code) | [`get_booking`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/2/observations/get_booking/response) | [`get_admission`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/2/observations/get_admission/response) | `admit-2` at `gate-b`, version 1, zero consumes |
| [`ADMISSION_REQUEST_MISMATCH`](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_receipts_v1.json#/cases/0/steps/13/rejection_code) | [`get_booking`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/3/observations/get_booking/response) | [`get_admission`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/3/observations/get_admission/response) | `admit-2` at `gate-b`, version 1, zero consumes |
| [`CONSUMED_ONCE`](../../reference/booking_resale_admission/fixtures/commerce_replaced_admission_binding_receipts_v1.json#/cases/0/steps/14/receipt) | [`get_booking`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/4/observations/get_booking/response) | [`get_admission`](../../reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json#/checkpoints/4/observations/get_admission/response) | Authorization detached, version 2, `consume-2` in both bound journals |

The read pairs resolve to the same [payment receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/2/steps/4/receipt)
and [issuance receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/2/steps/5/receipt).
Both local-call bindings retain `grants: "none"` and `HOLD_SEMANTIC`.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Admission binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5) ·
[Read pairs in the companion JSON index](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/39) ·
[Builder validation](../../validation/2026-12-03-plan-commerce-replacement-admission-reads/README.md)

Run the socket-free replay from the repository root.

```bash
PYTHONPATH=. python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_replacement_admission_reads
```

## Admission authorization expiry cutoff

Two fresh socket-free replays start with the same [payment receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/2/steps/4/receipt),
[issuance receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/2/steps/5/receipt)
and [original authorization receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/2/steps/8/receipt)
for `admit-1` at `gate-a`. Each sends the same complete [`consume-late` request](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/consume_request) once.
The admission clock is the only input difference.

| Checkpoint and write outcome | Booking read | Admission read | Right version and consume | Reservation / admission entries |
|---|---|---|---|---|
| 1,119,999 ms, before consume · [clock receipt](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/branches/before-expiry/clock_receipt) | [`ADMISSION_AUTHORIZED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/0/observations/get_booking/response) | [`AUTHORIZED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/0/observations/get_admission/response) | 1 · `null`, authorization live | 9 / 4 |
| 1,119,999 ms, after consume · [`CONSUMED_ONCE`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/branches/before-expiry/consume_receipt) | [`CONSUMED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/1/observations/get_booking/response) | [`CONSUMED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/1/observations/get_admission/response) | 2 · `consume-late` | 10 / 5 |
| 1,120,000 ms, before consume · [clock receipt](../../reference/booking_resale_admission/fixtures/commerce_temporal_receipts_v1.json#/cases/2/steps/9/receipt) | [`ADMISSION_AUTHORIZED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/2/observations/get_booking/response) | [`AUTHORIZED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/2/observations/get_admission/response) | 1 · `null`, authorization expired | 9 / 4 |
| 1,120,000 ms, after consume · [HTTP 422 `ADMISSION_EXPIRED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/branches/at-expiry/consume_refusal) | [`ADMISSION_AUTHORIZED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/3/observations/get_booking/response) | [`AUTHORIZED`](../../reference/booking_resale_admission/fixtures/commerce_admission_expiry_cutoff_v1.json#/checkpoints/3/observations/get_admission/response) | 1 · `null`, authorization expired | 9 / 4 |

The successful consume appends one matching entry to each bound journal.
The exact-expiry refusal preserves all five machine snapshots and both
read responses. Each of the eight HTTP 200 reads preserves all five
machine states and journals. The two `read-model-reference-1` bindings
carry `HOLD_SEMANTIC` and `grants: "none"`. The index rejects an exchange
of the success and refusal references even when both pointers resolve
and the modified fixture pins match.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Admission binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5) ·
[Read pairs](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/73) ·
[Focused replay and validation](../../validation/2026-12-06-plan-commerce-admission-expiry-cutoff/README.md)

The cutoff is evidence for the in-memory fixture. Production authorization
TTL, clock policy, provider terms and legal or accounting effects remain
`UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`.

## Admission journal after transfer

Both cases pin the same accepted four-entry admission journal. The entry for
`matching-ownership` points to the `resale-expiry-clock` receipt
(`resale_set_clock`). With `buyer-1` at version 1, local restore reproduces
the pinned digest and fresh reconciliation reports `matched: true` after the
authorization has expired. The entry for `transferred-ownership` points to
the explicit `transfer-1` receipt (`resale_accept_resale`). With `buyer-2`
at version 2, both diagnostics return `STALE_VERSION` and record zero new
consumptions.

Both published checkpoint actions carry `MOCK_EVIDENCE`. The pack carries
`HOLD_SEMANTIC` and stores restore and reconciliation in separate
`TEST_HARNESS_EVIDENCE` snapshots. A journal match records historical
replay equality and grants no admission authority.
[Canonical inputs](../../reference/booking_resale_admission/fixtures/commerce_admission_journal_after_transfer_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_admission_journal_after_transfer_receipts_v1.json) ·
[Replay guide and command](../../reference/booking_resale_admission/README.md#commerce-admission-journal-after-transfer-vectors) ·
[Coverage and local verification](../../validation/2026-11-28-plan-commerce-admission-journal-after-transfe/README.md)

## Cross-order issuance

`cross_order_issuance` replays the pinned `payment-2` checkpoint separately
for each case. `distinct-issuance` appends one reservation `issue` for `issue-2`
and gives `buyer-3` a version-1 right on `show-2`. `issuance-collision` returns
`ISSUANCE_BINDING_CONFLICT` for `issue-1`, preserves all five accepted journals,
and leaves `order-2` at `PAYMENT_NOTED` with no right. Both branches preserve
`buyer-2` as holder of the version-2 right on `show-1` and record zero admission
consumptions.

Both `reservation_issue` entries carry `MOCK_EVIDENCE` under `HOLD_SEMANTIC`.
Each entry points to its complete outcome with detached `TEST_HARNESS_EVIDENCE`.
The index validator rejects exchanging either the two input references or the
two outcome references.
[Pinned checkpoint and branch inputs](../../reference/booking_resale_admission/fixtures/commerce_cross_order_issuance_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_cross_order_issuance_receipts_v1.json) ·
[Replay command](../../reference/booking_resale_admission/README.md#commerce-cross-order-issuance-vectors) ·
[Coverage and local verification](../../validation/2026-11-28-plan-commerce-cross-order-issuance/README.md)

### Reads after a cross-order issuance ID collision

Each branch replays the 16 steps through `payment-2` in a fresh in-process gate,
then dispatches its own `issue-order-2` request and reads the resulting state.

| Branch | `buyer-3` reads booking `reserve-2` | `buyer-2` reads right `issue-1` | `buyer-3` reads right `issue-1` |
|---|---|---|---|
| `distinct-issuance` | 200 · `ISSUED`, slot `ISSUED`, active version-1 `issue-2` for `buyer-3` on `show-2` | 200 · version 2 on `show-1`, owned by `buyer-2` and linked to `reserve-1` | 404 · `NOT_FOUND` |
| `issuance-collision` | 200 · `PAYMENT_NOTED` after `ISSUANCE_BINDING_CONFLICT`, with the payment reference retained, slot 0 `RESERVED` by `reserve-2` and no issued right | 200 · same holder, version, show and booking | 404 · `NOT_FOUND` |

In both branches, `body.ticket.reservation_id` identifies `reserve-1` as the
booking attached to `issue-1`. The two orders share the same payment-reference
bytes. The validator rejects a control that attaches the ticket to `reserve-2`.
All six reads preserve reservation, resale, admission, settlement and credit
state and journals. Both histories have zero consumption.

The booking request uses `read-model-reference-1` and
`POST /x-kix-contract-only/local-call` with grant `none` and status
`HOLD_SEMANTIC`. The holder check uses `commerce-resale-read-transport-1` and
`POST /x-kix-contract-only/read/get_right` with grant
`local fixture resale reads only`. The 404 is a response on that published
route. Missing read bindings remain `NOT_BOUND`. External Commerce acceptance
remains `UNVERIFIED`. Product policy, provider facts, privacy, legal and
accounting treatment, and economic finality remain `UNDETERMINED`.

Run the socket-free replay from the repository root.

```sh
PYTHONPATH=. python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_issuance_collision_reads
```

[JSON · `read_pairs[34]` and `read_pairs[35]`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json) ·
[Six complete requests and replies](../../reference/booking_resale_admission/fixtures/commerce_issuance_collision_reads_v1.json) ·
[Published transport bindings](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) ·
[Builder validation](../../validation/2026-12-03-plan-commerce-issuance-collision-reads/README.md)

## Original booking and current holder after resale

One socket-free replay follows `booking-resale` through the pre-commit
refusal, the separate settlement commit and the explicit resale acceptance.
At each checkpoint, `buyer-A` reads `reserve-A` and both buyers request
`issue-A`. The booking always returns HTTP 200 with `order-A`, purchaser
`buyer-A`, the original primary payment reference and issuance ID `issue-A`.

| Checkpoint | `get_right` as `buyer-A` | `get_right` as `buyer-B` |
|---|---|---|
| [`accept-A-before-commit`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/36) returns 422 `SETTLEMENT_NOT_COMMITTED` | 200 · version 1 | 404 · `NOT_FOUND` |
| [`settle-resale-commit`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/37) records `COMMITTED` | 200 · version 1 | 404 · `NOT_FOUND` |
| [`accept-A`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/38) records `transfer-A-2` | 404 · `NOT_FOUND` | 200 · version 2 |

The index links each complete reply to its manifest and route binding and
to the checkpoint outcome, current right, original payment and issuance.
The booking result matches the reservation in the branch-specific issuance
receipt. The current holder and resale payment come from the resale receipt
after transfer. Every read preserves all five machines' state and accepted
journals. The index rejects a detached fixture that substitutes the booking
buyer for the holder in the post-transfer reply.
[Payment receipt](../../reference/booking_resale_admission/fixtures/commerce_booking_branch_receipts_v1.json#/receipts/booking-resale~1payment-A) ·
[Issuance receipt](../../reference/booking_resale_admission/fixtures/commerce_booking_branch_receipts_v1.json#/receipts/booking-resale~1issue-A) ·
[Transfer receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/24/receipt)

The booking uses `read-model-reference-1` with grant `none` and
`HOLD_SEMANTIC`. The holder reads use `commerce-resale-read-transport-1`
with grant `local fixture resale reads only`. A 404 is a holder visibility
result on the bound route. Missing bindings retain `NOT_BOUND`, and external
Commerce acceptance remains `UNVERIFIED`.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Holder binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12)

Run the socket-free replay from the repository root.

```sh
PYTHONPATH=. python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_original_booking_after_resale
```

[Nine complete reads](../../reference/booking_resale_admission/fixtures/commerce_original_booking_after_resale_v1.json) ·
[Replay suite](../../integration_gate/test_offline_limits.py) ·
[Builder validation](../../validation/2026-12-03-plan-commerce-original-booking-after-resale/README.md)

## Two-gate admission

`gate-1-first` and `gate-2-first` each replay the pinned
`booking-admission/adopt-B` checkpoint in a fresh host. The first gate
authorizes `issue-B` at version 1. The second gate receives
`ADMISSION_LOCKED` on authorization and `GATE_MISMATCH` on consume.
Both refusals preserve all five accepted journals. The first gate then
receives `CONSUMED_ONCE`, advances the right to version 2 and leaves
slot 1 `ISSUED`. The admission and reservation journals each append
one consume.

All eight entries carry `MOCK_EVIDENCE` under `HOLD_SEMANTIC`.
The replay detects swapped winning receipts, and the index validator
detects swapped winning outcome references.
[Checkpoint and case inputs](../../reference/booking_resale_admission/fixtures/commerce_two_gate_admission_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_two_gate_admission_receipts_v1.json) ·
[Replay command](../../reference/booking_resale_admission/README.md#commerce-two-gate-admission-vectors) ·
[Coverage and local verification](../../validation/2026-11-28-plan-commerce-two-gate-admission/README.md)

## Cross-ticket admission ID

One socket-free fixture follows `reserve-A` in slot 0 and `reserve-B` in
slot 1 of `show-journey`. Each ticket has separate payment, issuance and
adoption receipts. Both start eligible at version 1. Each checkpoint indexes
the complete `get_booking` and `get_admission` responses for both tickets.

| Checkpoint | Ticket A · `issue-A` | Ticket B · `issue-B` |
|---|---|---|
| [A authorizes `admit-A`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/50) | Booking `ADMISSION_AUTHORIZED`, admission `AUTHORIZED` at version 1 | Booking `ISSUED`, admission `ELIGIBLE` at version 1 |
| [B presents `admit-A` with a fresh key](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/51) | Still authorized for `admit-A` | HTTP 422 `ADMISSION_BINDING_CONFLICT`. The booking stays issued and the credential stays eligible with null admission and consume IDs. |
| [A consumes](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/52) | `CONSUMED_ONCE` records `consume-A` and advances A to version 2 with the authorization detached. | Both read results stay identical. The source journal watermarks advance with A's accepted entries. |

Both bookings retain their own payment references and issuance IDs, and both
slots stay `ISSUED`. B's refusal appends zero entries across all five machines.
A's consume appends one A-bound entry to each of the reservation and admission
journals. The detached index control swaps the two post-consume admission
responses. The consumed count stays one and the validator rejects the
ticket-identity mismatch against A's issuance receipt.

Both reads use `POST /x-kix-contract-only/local-call` under
`read-model-reference-1` with grant `none` and `HOLD_SEMANTIC`. The seven
pending product reads retain `NOT_BOUND`. External Commerce acceptance remains
`UNVERIFIED`.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Admission binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5)

Run the socket-free replay from the repository root.

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_ticket_admission_id
```

[Complete writes and reads](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json) ·
[Builder validation](../../validation/2026-12-04-plan-commerce-cross-ticket-admission-id/README.md)

## Cross-ticket consume ID

Ticket A is `reserve-A` in slot 0, and ticket B is `reserve-B` in slot 1.
The replay uses their separate receipts from the cross-ticket admission fixture.
[A payment](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/6/receipt) ·
[A issuance](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/8/receipt) ·
[B payment](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/7/receipt) ·
[B issuance](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/9/receipt)

| Checkpoint and write outcome | Ticket A · `issue-A` | Ticket B · `issue-B` | Complete point reads |
|---|---|---|---|
| [Both authorized](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/53) · [A receipt](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_admission_id_v1.json#/steps/13/receipt) · [B receipt](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/common_steps/0/receipt) | `admit-A` at gate 1, version 1 | `admit-B-gate-2` at gate 2, version 1 | [A booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/0/observations/booking-A/response) · [A admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/0/observations/admission-A/response) · [B booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/0/observations/booking-B/response) · [B admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/0/observations/admission-B/response) |
| [A consumes](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/54) · [Receipt](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/common_steps/1/receipt) | `CONSUMED_ONCE` with `consume-A`, version 2 | Authorized at version 1 with a null consume ID | [A booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/1/observations/booking-A/response) · [A admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/1/observations/admission-A/response) · [B booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/1/observations/booking-B/response) · [B admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/1/observations/admission-B/response) |
| [B scans with `consume-A`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/55) · [Rejection](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/cases/0/rejection) | Consumed at version 2 with `consume-A` | HTTP 422 `CONSUME_BINDING_CONFLICT`. Both reads still show B authorized at version 1 with `admit-B-gate-2` and a null consume ID. | [A booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/2/observations/booking-A/response) · [A admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/2/observations/admission-A/response) · [B booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/2/observations/booking-B/response) · [B admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/2/observations/admission-B/response) |
| [B scans with `consume-B` in a separate run](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/56) · [Receipt](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/cases/1/receipt) | Still consumed at version 2 with `consume-A` | `CONSUMED_ONCE` with `consume-B`, version 2 | [A booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/3/observations/booking-A/response) · [A admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/3/observations/admission-A/response) · [B booking](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/3/observations/booking-B/response) · [B admission](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json#/checkpoints/3/observations/admission-B/response) |

Both branches start from the same state after A consumes. The B scan uses a
fresh idempotency key in each branch. Only its consume ID differs. The refusal
appends zero entries across all five machines and all four complete read
responses match the preceding checkpoint. Each accepted scan appends one entry
bound to its own right in each of the reservation and admission journals. Both
slots stay `ISSUED`. Swapping the two post-refusal admission result objects
leaves one consumed result, and the index validator detects the mismatch against
the ticket's issuance receipt.

Both reads use `POST /x-kix-contract-only/local-call` under
`read-model-reference-1` with grant `none` and `HOLD_SEMANTIC`. The seven pending
product reads retain `NOT_BOUND`. External Commerce acceptance is `UNVERIFIED`.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Admission binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5)

Run the socket-free replay from the repository root.

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_ticket_consume
```

[Complete writes and reads](../../reference/booking_resale_admission/fixtures/commerce_cross_ticket_consume_v1.json) ·
[Builder validation](../../validation/2026-12-05-plan-commerce-cross-ticket-consume/README.md)

## Order B payment refusals through venue entry

One socket-free gate follows `reserve-B` in slot 1 from order confirmation
through consumption. The fixture dispatches twelve existing `booking-admission`
vectors in order with their original operation and idempotency keys.
[Fixture and ordered write references](../../reference/booking_resale_admission/fixtures/commerce_payment_to_entry_reads_v1.json) ·
[Booking branch receipts](../../reference/booking_resale_admission/fixtures/commerce_booking_branch_receipts_v1.json#/receipts) ·
[Issuance receipt](../../reference/booking_resale_admission/fixtures/commerce_booking_branch_receipts_v1.json#/receipts/booking-admission~1issue-B)

| Indexed checkpoint | Write evidence | Read results | Reservation / admission journal entries |
|---|---|---|---|
| [Wrong primary amount](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/64) | [HTTP 422 `PAYMENT_AMOUNT_MISMATCH`](../../reference/booking_resale_admission/fixtures/commerce_payment_to_entry_reads_v1.json#/steps/4/response) | Booking `CONFIRMED`, slot `RESERVED`, with null payment reference, issuance ID and right. Credential `UNKNOWN_RIGHT`. | 4 / 0 |
| [Valid payment](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/65) | [Payment receipt](../../reference/booking_resale_admission/fixtures/commerce_booking_branch_receipts_v1.json#/receipts/booking-admission~1payment-B) | Booking `PAYMENT_NOTED` with the original payment reference and null issuance ID. Credential `UNKNOWN_RIGHT`. | 5 / 0 |
| [Wrong adoption payment reference](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/66) | [HTTP 422 `PAYMENT_BINDING_CONFLICT`](../../reference/booking_resale_admission/fixtures/commerce_payment_to_entry_reads_v1.json#/steps/8/response) | Booking `ISSUED` for `issue-B`, holder `buyer-B`, version 1. Credential HTTP 422 `UNKNOWN_RIGHT`. | 7 / 1 |
| [Valid adoption](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/67) | [Adoption receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/27/receipt) | Credential and admission `ELIGIBLE` at version 1 with null admission and consume IDs. | 7 / 2 |
| [Authorization](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/68) | [Authorization receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/28/receipt) | Booking `ADMISSION_AUTHORIZED`. Admission `AUTHORIZED` for `admit-B` at `gate-1`, version 1, with null consume ID. | 8 / 3 |
| [Consumption](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/69) | [Consume receipt](../../reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json#/steps/29/receipt) records `CONSUMED_ONCE` | Booking and admission `CONSUMED` with `consume-B` and admission `version_after=2`. | 9 / 4 |

Both refusals and all twelve reads append zero entries across the reservation,
admission, resale, settlement and credit journals. The index rejects the
post-adoption credential response at the wrong-reference checkpoint even when
all six fixture pins match the substituted bytes. It also rejects a response
reference redirected to the later checkpoint.

All three reads use `POST /x-kix-contract-only/local-call` under
`read-model-reference-1` with grant `none` and `HOLD_SEMANTIC`. External
Commerce acceptance remains `UNVERIFIED`.
[Booking binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1) ·
[Credential binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6) ·
[Admission binding](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5)

Run the socket-free replay from the repository root.

```sh
python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_payment_to_entry_reads
```

[Builder validation](../../validation/2026-12-06-plan-commerce-payment-to-entry-reads/README.md)

## Credential read after resale

`credential_read_after_resale` pairs the same `get_credential` request for
`buyer-1`, `issue-1`, version 1 with four existing write receipts. The
presentation is fresh before listing. Listing sets `LISTING_LOCKED`,
payment preserves that decision, and transfer sets `STALE_VERSION`. The
query digest and admission watermark stay fixed. Each read preserves all
five accepted journals and records zero consumptions.

Each indexed write retains `MOCK_EVIDENCE` under `HOLD_SEMANTIC`. Append
`/read_envelope` to any of the four `outcome_ref` pointers for the complete
local-call response.
[Canonical inputs](../../reference/booking_resale_admission/fixtures/commerce_credential_read_after_resale_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_credential_read_after_resale_receipts_v1.json) ·
[Checkpoint table and replay command](../../reference/booking_resale_admission/README.md#commerce-credential-read-after-resale-vectors) ·
[Coverage and local verification](../../validation/2026-11-28-plan-commerce-credential-read-after-resale/README.md)

## Refund and partial mock cancellation acceptance after resale transfer

`refund_after_resale_transfer` replays a 20-step synthetic history on one
in-process host: primary booking (`reserve-1`, `order-1`, `buyer-1`, 10,001 KRW),
mock settlement commit (`claim-1`), issuance (`issue-1`), separate resale and
admission adoption, listing (`list-1`), resale payment (`buyer-2`, `cd*32`),
explicit transfer (`transfer-1` to `buyer-2` at version 2), followed by binding
refund `refund-1` (4,000 KRW, beneficiary `buyer-1`) to `claim-1` and observing
a partial mock cancellation acceptance (`mock-accept-1`, 1,500 KRW). Two
`read_pairs` checkpoints record five published reads after `bind-refund` and
after `observe-mock-acceptance`.

| Checkpoint | Original booking (`get_booking`) | Settlement (`get_settlement`) | Current holder (`get_right`) | Venue observation (`get_credential`) | Market (`list_open_listings`) |
|---|---|---|---|---|---|
| [After `bind-refund`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/89) | [`reserve-1` `ISSUED`, `buyer-1`, `claim-1`, right v1](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/0/observations/get_booking/response) | [`claim-1` `COMMITTED`, face 4,000, accepted 0, outstanding 4,000, `right_cancelled=false`](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/0/observations/get_settlement/response) | [`issue-1` `buyer-2`, version 2, `ACTIVE`, `listing_id=null`](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/0/observations/get_right/response) | [Issued v1 `ELIGIBLE` / `buyer-2` v2 presentation `STALE_VERSION`](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/0/observations/get_credential/response) | [Empty open listings page](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/0/observations/list_open_listings/response) |
| [After `observe-mock-acceptance`](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/90) | [`reserve-1` `ISSUED`, `buyer-1`, `claim-1`, right v1](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/1/observations/get_booking/response) | [`claim-1` `COMMITTED`, face 4,000, accepted 1,500, outstanding 2,500, `pg_adjustment_outstanding=1500`, `right_cancelled=false`](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/1/observations/get_settlement/response) | [`issue-1` `buyer-2`, version 2, `ACTIVE`, `listing_id=null`](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/1/observations/get_right/response) | [Issued v1 `ELIGIBLE` / `buyer-2` v2 presentation `STALE_VERSION`](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/1/observations/get_credential/response) | [Empty open listings page](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json#/checkpoints/1/observations/list_open_listings/response) |

`get_booking` ([binding 1](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1)),
`get_credential` ([binding 6](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6))
and `get_settlement` ([binding 7](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/7))
use `POST /x-kix-contract-only/local-call` under `read-model-reference-1` with
grant `none` and `HOLD_SEMANTIC`. `list_open_listings`
([binding 10](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10)) and
`get_right` ([binding 12](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12))
use `POST /x-kix-contract-only/read/<query>` under
`commerce-resale-read-transport-1` with grant `local fixture resale reads only`.
Both refund writes append only to the `settlement` journal (4 to 5 to 6 entries)
while `reservation` (8), `resale` (5), `admission` (2) and `credit` (0) stay
unchanged; every read leaves all five journals byte-identical.

Characterizations under `AGENTS.md §8 B`: post-resale refund binding and partial
mock cancellation acceptance are observed on the decoupled `SettlementMachine`
without returning ownership (`buyer-2` keeps `issue-1` at version 2 and
`get_right` for `buyer-1` returns 404 `NOT_FOUND`). Admission-during-refund is
explicitly not asserted or decided (owned by
`plan-commerce-admission-during-refund`), and zero `authorize_admission` or
`consume` commands are dispatched. All seven pending product reads remain
`NOT_BOUND`, compensation/legal/accounting/provider policies remain
`UNDETERMINED` with existing owners, and external Commerce acceptance remains
`UNVERIFIED`.
[Canonical inputs](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_inputs_v1.json) ·
[Complete outcomes](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_receipts_v1.json) ·
[Read vectors](../../reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_reads_v1.json) ·
[Replay section](../../reference/booking_resale_admission/README.md#commerce-refund-after-resale-transfer-vectors)

```sh
python3 -B -m unittest reference.booking_resale_admission.test_commerce_refund_after_resale_transfer_vectors
python3 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_refund_after_resale_transfer_reads
```

## Recover a lost resale buyer hold

Replay the [buyer-release inputs](../../reference/booking_resale_admission/fixtures/commerce_resale_buyer_release_inputs_v1.json#/cases/0/steps)
through step 8 on a fresh in-memory gate for each branch. The
[competing buyer's first attempt](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/0)
returns `RECIPIENT_MISMATCH` without changing state. Send the
[recipient hold](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/1/envelope)
once. Both losses give the [same caller observation](../../reference/booking_resale_admission/fixtures/commerce_buyer_hold_recovery_v1.json#/expected_caller)
of `UNKNOWN`, no receipt and zero follow-up writes.

| Loss | Recovery | Seller's listing | Viewer’s open listings | Resale journal |
|---|---|---|---|---|
| [Before dispatch](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/91) | `UNKNOWN`, stop | `LISTED`, no hold | `list-1` | 3 |
| [After acceptance](COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/92) | `CUT_AVAILABLE` then `ACCEPTED` | `BUY_HELD`, `buyer-2`, `hold-1` | Empty | 4 |

Use [get_operation_recovery](COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/15)
with the [original writer, operation and hold subject](../../reference/booking_resale_admission/fixtures/commerce_buyer_hold_recovery_v1.json#/recovery_request)
and `request_cut: true`. Only on `CUT_AVAILABLE`, replace that flag with
`through` containing the full live `accepted_through` on the same gate.
Compare the recovered [first receipt](../../reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json#/steps/1/receipt)
and echoed cut. Every response denies retry. Never poll or replace the write.

The three state reads use `commerce-resale-read-transport-1` with
`local fixture resale reads only`. In both branches `get_right` shows
`issue-1` at version 1 held by `buyer-1`, retaining the primary payment.
There is no resale payment, transfer, admission or funds execution.
All nine reads leave journals unchanged. Market visibility is a fixture
observation. Product policy, privacy, provider facts, legal and accounting
effects and economic finality remain `UNDETERMINED`. External Commerce
acceptance remains `UNVERIFIED`. The seven pending product reads, initial
hold recovery and proposed recovery command remain `NOT_BOUND`.

[Portable fixture](../../reference/booking_resale_admission/fixtures/commerce_buyer_hold_recovery_v1.json) ·
[Loss index](COMMERCE_LOSS_RECOVERY_INDEX_V1.json#/entries/3)

```sh
python3 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_buyer_hold_recovery
```
