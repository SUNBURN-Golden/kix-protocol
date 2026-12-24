# Commerce adverse-outcome consumer index — non-normative navigation

**Consumer:** `kix-commerce-apps` · **Record date:** `2026-12-09` · **Schema:** `kix-commerce-adverse-outcome-index/1` · **Kind:** `NON_NORMATIVE_ADVERSE_OUTCOME_INDEX` · **Normative:** no

This Markdown file mirrors `docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json`. The JSON record and this mirror are non-normative navigation over evidence that is already merged. They add no read, route, command, fixture or policy value and change no existing record's status.

## Basis

- Observed `origin/main` and base commit: `5c63488f98287d0ac43482bd3fb4cb1f1cc661cb`.
- Task: `plan-plan-commerce-adverse-outcome-consumer-i`.
- Dependencies: `plan-commerce-companion-evidence-index`, `plan-plan-commerce-loss-recovery-index`, `plan-commerce-journey-read-coverage-matrix`.
- Source pins: 19 files, each pinned by raw-byte `sha256` and Git blob id. Every pin is recomputed by the checker.

## Summary

| Measure | Count |
|---|---:|
| Families | 4 |
| Outcomes | 14 |
| Refusal outcomes | 14 |
| Distinct error codes | 6 |
| `BOUND` recoveries | 14 |
| `NOT_BOUND` recoveries | 0 |
| Pins | 19 |

| Error code | Refusals |
|---|---:|
| `SETTLEMENT_NOT_COMMITTED` | 8 |
| `SETTLEMENT_AMOUNT_MISMATCH` | 2 |
| `ALREADY_CONSUMED` | 1 |
| `SLOT` | 1 |
| `SLOT_OCCUPIED` | 1 |
| `TERMINAL_IMMUTABLE` | 1 |

| Error type | Refusals |
|---|---:|
| `business-reject` | 6 |
| `UNDETERMINED` | 8 |

| Retained-state read | Bindings |
|---|---:|
| `get_show` | 2 |
| `get_booking` | 5 |
| `get_credential` | 1 |
| `get_listing` | 6 |

## Outcome contract

- **`outcome_kind`**: `REFUSAL` (an already-recorded error envelope with a code). `UNKNOWN`/loss outcomes are owned by `COMMERCE_LOSS_RECOVERY_INDEX_V1` and are not enumerated.
- **`error_type`**: `business-reject` only where the pinned tuple vector supplies it for the exact journey/withheld step; `UNDETERMINED` where the pinned bound-pack input declares only `expect_error` and no type.
- **`source_ref` / `result_ref`**: the input declaration (`expect_error` or `expected_caller.rejection_code`) and the recorded outcome (`rejection_code` or `producer_evidence.refusal_codes/0`), each an exact file/JSON pointer.
- **`predicate`**: the first-result/no-mutation predicate the existing replay test establishes.

| Predicate | Meaning |
|---|---|
| `NO_JOURNAL_APPEND` | The journey conformance replay catches each expected `FsmRejected` and asserts every machine journal length is unchanged before and after the refused step. |
| `NO_STATE_MUTATION` | The bound-pack and delivery-boundary replays compare canonical machine snapshots, digests, journals and diagnostic views before and after each expected refusal and require them identical. |

Same-key accepted replays keep the first receipt with `duplicate: true` and `applied: null` and are not enumerated. Same-key refused replays (`replay-issue-early`, `replay-transfer-early`) reproduce the recorded rejection and append no journal entry.

## Family navigation

| Family | Shape | Refusals | Predicate | Replay test |
|---|---|---:|---|---|
| `journey_conformance` | `self_contained_refusals` | 5 | `NO_JOURNAL_APPEND` | `test_commerce_journey_conformance.py::CommerceJourneyConformanceTests.test_one_show_covers_the_whole_published_journey` |
| `bound_issuance` | `setup_and_history` | 4 | `NO_STATE_MUTATION` | `test_commerce_bound_issuance_vectors.py::CommerceBoundIssuanceVectorTests.test_all_refusals_preserve_detached_snapshots` |
| `bound_resale` | `setup_and_history` | 4 | `NO_STATE_MUTATION` | `test_commerce_bound_resale_vectors.py::CommerceBoundResaleVectorTests.test_refusals_preserve_all_machines` |
| `withheld_resale_refusal` | `self_contained_refusals` | 1 | `NO_STATE_MUTATION` | `test_commerce_withheld_resale_refusal.py::CommerceWithheldResaleRefusalTests.test_delivery_controls_the_caller_observation` |

## Outcome detail

Each row is derived from the pinned bytes. `↦` names the published read whose retained state the outcome can be observed through; it is a read binding, never a recovery action or retry grant.

### `journey_conformance` — 44-step conformance pack

| Outcome | Code | Type | Declared at | Recorded at | ↦ |
|---|---|---|---|---|---|
| `journey_conformance/accept-A-before-commit` | `SETTLEMENT_NOT_COMMITTED` | `business-reject` | `commerce_journey_conformance_v1.json#/steps/22/expect_error` | `commerce_journey_receipts_v1.json#/steps/22/rejection_code` | `get_listing` |
| `journey_conformance/hold-over-capacity` | `SLOT` | `business-reject` | `commerce_journey_conformance_v1.json#/steps/39/expect_error` | `commerce_journey_receipts_v1.json#/steps/39/rejection_code` | `get_show` |
| `journey_conformance/hold-occupied-slot` | `SLOT_OCCUPIED` | `business-reject` | `commerce_journey_conformance_v1.json#/steps/40/expect_error` | `commerce_journey_receipts_v1.json#/steps/40/rejection_code` | `get_show` |
| `journey_conformance/issue-cancelled` | `TERMINAL_IMMUTABLE` | `business-reject` | `commerce_journey_conformance_v1.json#/steps/41/expect_error` | `commerce_journey_receipts_v1.json#/steps/41/rejection_code` | `get_booking` |
| `journey_conformance/double-consume` | `ALREADY_CONSUMED` | `business-reject` | `commerce_journey_conformance_v1.json#/steps/42/expect_error` | `commerce_journey_receipts_v1.json#/steps/42/rejection_code` | `get_credential` |

### `bound_issuance` — settlement-bound issuance refusals

| Outcome | Code | Type | Declared at | Recorded at | ↦ |
|---|---|---|---|---|---|
| `bound_issuance/bound-issuance-after-commit/issue-early` | `SETTLEMENT_NOT_COMMITTED` | `UNDETERMINED` | `commerce_bound_issuance_inputs_v1.json#/cases/0/steps/8/expect_error` | `commerce_bound_issuance_receipts_v1.json#/cases/0/steps/8/rejection_code` | `get_booking` |
| `bound_issuance/bound-issuance-after-commit/issue-captured` | `SETTLEMENT_NOT_COMMITTED` | `UNDETERMINED` | `commerce_bound_issuance_inputs_v1.json#/cases/0/steps/10/expect_error` | `commerce_bound_issuance_receipts_v1.json#/cases/0/steps/10/rejection_code` | `get_booking` |
| `bound_issuance/bound-issuance-after-commit/replay-issue-early` | `SETTLEMENT_NOT_COMMITTED` | `UNDETERMINED` | `commerce_bound_issuance_inputs_v1.json#/cases/0/steps/12/expect_error` | `commerce_bound_issuance_receipts_v1.json#/cases/0/steps/12/rejection_code` | `get_booking` |
| `bound_issuance/committed-settlement-amount-mismatch/issue-mismatch` | `SETTLEMENT_AMOUNT_MISMATCH` | `UNDETERMINED` | `commerce_bound_issuance_inputs_v1.json#/cases/1/steps/10/expect_error` | `commerce_bound_issuance_receipts_v1.json#/cases/1/steps/10/rejection_code` | `get_booking` |

### `bound_resale` — settlement-bound resale refusals

| Outcome | Code | Type | Declared at | Recorded at | ↦ |
|---|---|---|---|---|---|
| `bound_resale/committed-resale-amount-mismatch/transfer-mismatch` | `SETTLEMENT_AMOUNT_MISMATCH` | `UNDETERMINED` | `commerce_bound_resale_inputs_v1.json#/cases/0/steps/15/expect_error` | `commerce_bound_resale_receipts_v1.json#/cases/0/steps/15/rejection_code` | `get_listing` |
| `bound_resale/failed-settlement-blocks-transfer/transfer-failed` | `SETTLEMENT_NOT_COMMITTED` | `UNDETERMINED` | `commerce_bound_resale_inputs_v1.json#/cases/1/steps/13/expect_error` | `commerce_bound_resale_receipts_v1.json#/cases/1/steps/13/rejection_code` | `get_listing` |
| `bound_resale/rejected-transfer-after-commit/transfer-early` | `SETTLEMENT_NOT_COMMITTED` | `UNDETERMINED` | `commerce_bound_resale_inputs_v1.json#/cases/2/steps/13/expect_error` | `commerce_bound_resale_receipts_v1.json#/cases/2/steps/13/rejection_code` | `get_listing` |
| `bound_resale/rejected-transfer-after-commit/replay-transfer-early` | `SETTLEMENT_NOT_COMMITTED` | `UNDETERMINED` | `commerce_bound_resale_inputs_v1.json#/cases/2/steps/16/expect_error` | `commerce_bound_resale_receipts_v1.json#/cases/2/steps/16/rejection_code` | `get_listing` |

### `withheld_resale_refusal` — one delivered refusal

| Outcome | Code | Type | Declared at | Recorded at | ↦ |
|---|---|---|---|---|---|
| `withheld_resale_refusal/refusal-delivered` | `SETTLEMENT_NOT_COMMITTED` | `business-reject` | `commerce_withheld_resale_refusal_v1.json#/cases/0/expected_caller/rejection_code` | `commerce_withheld_resale_refusal_v1.json#/cases/0/producer_evidence/refusal_codes/0` | `get_listing` |

## Recovery universe

| Read | Binding | Profile | Method | Path | Grants | Semantic | Retry granted | Mutates state |
|---|---|---|---|---|---|---|---|---|
| `get_show` | `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/0` | `read-model-reference-1` | `POST` | `/x-kix-contract-only/local-call` | `none` | `HOLD_SEMANTIC` | false | false |
| `get_booking` | `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `read-model-reference-1` | `POST` | `/x-kix-contract-only/local-call` | `none` | `HOLD_SEMANTIC` | false | false |
| `get_credential` | `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6` | `read-model-reference-1` | `POST` | `/x-kix-contract-only/local-call` | `none` | `HOLD_SEMANTIC` | false | false |
| `get_listing` | `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11` | `commerce-resale-read-transport-1` | `POST` | `/x-kix-contract-only/read/get_listing` | `local fixture resale reads only` | — | false | false |

Every binding is resolved by the exact `(manifest_sha256, method, path, query)` tuple against the single transport index and joined to the read-name coverage register. `get_listing` is a dual-tuple name: the journey matrix's binding-selection rule resolves it to the dedicated `commerce-resale-read-transport-1` route for resale context, while the register keeps the owner-decided local point-query binding for the name. `BOUND` records transport resolution for observing retained state only; it is not a recovery action, retry grant or substitute.

## `NOT_BOUND` owner universe

No in-scope outcome needs the `NOT_BOUND` branch. The branch is implemented and self-tested; a `NOT_BOUND` cell may carry only `status`, `owner`, `blocker`, `blocker_ref`, `repair: "NONE"` and `reason`, citing an existing register row.

| Register row | Owner | Blocker |
|---|---|---|
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/owner_decided_reads/11` (`list_shows`) | Astra | summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/owner_decided_reads/12` (`list_bookings`) | Astra | summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/0` (Product search) | Product/Protocol | product identity and filters pending Product/Protocol decision |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/1` (Product detail) | Product/Protocol | product-to-listing association pending Product/Protocol decision |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/2` (Variant selector) | Product/Protocol | variant identifiers pending Product/Protocol decision |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/3` (Bid and ask quotes) | Product/Protocol | quote sides and expiry pending Product/Protocol decision |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/4` (Offers) | Product/Protocol | offer visibility and pagination pending Product/Protocol decision |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/5` (Trade history) | Product/Protocol | trade-history visibility pending Product/Protocol decision |
| `COMMERCE_READ_NAME_COVERAGE_V1.json#/product_reads/6` (Price series) | Product/Protocol | price-series units and windows pending Product/Protocol decision |

## Delivery/loss boundary

The loss-zero scan covers exactly the five `COMMERCE_LOSS_RECOVERY_INDEX_V1.json#/entries[*].fixture_path` fixtures (`commerce_initial_hold_loss_v1.json`, `commerce_resale_payment_recovery_v1.json`, `commerce_lost_delisting_receipt_v1.json`, `commerce_buyer_hold_recovery_v1.json`, `commerce_release_loss_recovery_v1.json`) and excludes `commerce_journey_receipts_v1.json`. Those fixtures contain zero caller-visible `business-reject` outcomes and zero `rejection_code` keys. The delivery pack contains exactly one delivered refusal (`refusal-delivered`); its two `UNKNOWN` cases stay fenced with zero follow-up calls and are not enumerated here.

## Verification

- `python3 -B scripts/check_commerce_adverse_outcome_index.py` recomputes every pin, re-derives the ordered outcome set and code/count sets from live bytes, rejects missing, duplicate, reordered, unknown or crossed outcomes and pointers, a stale pin, a summary or code-set drift, an error type not supported by the pinned bytes, a promoted `NOT_BOUND` read, an invented or cross-transport recovery, a `NOT_BOUND` cell carrying a binding or fallback, and an invented owner or route.
- `python3 -B scripts/check_commerce_adverse_outcome_index.py --self-test` runs a detached negative control per rejection class (39 controls) and re-validates the untouched record and freshly re-read pins.
- Both invocations are wired into the `Stdlib offline document checks` step of `.github/workflows/protocol.yml`.

## Non-claims

- Non-normative navigation only; no protocol interface, client or execution authority.
- Semantic consumption remains HOLD_SEMANTIC; this index is TRANSPORT_RESOLUTION_ONLY navigation, not a conformance or acceptance claim.
- External kix-commerce-apps acceptance remains UNVERIFIED; no consumer was invoked.
- Product policy and legal responsibility remain UNDETERMINED with their existing owners (Astra; User/legal).
- BOUND records exact transport resolution for retained-state observation only; it is not a recovery action, retry grant, semantic conformance, fixture execution, substitution or substitute read.
- Every enumeration is navigation only; repair remains NONE and no retry is granted.
- The UNKNOWN/loss outcomes in the delivery/loss packs belong to COMMERCE_LOSS_RECOVERY_INDEX_V1 and are not enumerated as refusals.
- No read, route, command, fallback, replacement, substitute, fixture, contract, client or policy value is added and no existing record status changes.
- Hashes establish byte identity, not authenticity, durability, bank exactly-once, chain finality or legal compliance.
- No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet, secrets or production runtime.
- No production, durability, chain-finality, funds or legal-compliance claim.
- Local checks do not establish exact-head hosted KTX/KIX CI, non-author review or production readiness.

The validation record is `validation/2026-12-09-plan-plan-commerce-adverse-outcome-consumer-i/README.md`.
