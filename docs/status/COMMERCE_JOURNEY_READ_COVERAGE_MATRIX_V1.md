# Commerce journey read-coverage matrix (non-normative)

> **Non-normative builder-authored matrix. Not an Astra review, an independent A2 audit,
> an acceptance, a merge authorization or a policy decision. It adds no fixture, read,
> route, command or protocol behavior.**

Machine-readable record: `docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json` (`record_schema_version: "kix-commerce-journey-read-coverage-matrix/1"`, `normative: false`).

This record joins the existing 44-step Commerce journey pack to the published reads in
`docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`. For every step it records the
consumer-visible fact produced or changed and either the exact published read binding
that observes it, or `NOT_BOUND` with the existing owner and blocker. The journey
fixture itself binds no read; every citation here is a derived observation mapping.

## 1. Basis and source pins

| Item | Value |
|---|---|
| Task | `plan-commerce-journey-read-coverage-matrix` |
| Observed `origin/main` / base commit | `207ddc7332c07b701624606fb040f4c02bb99fc6` |
| Dependencies | `plan-commerce-consumer-interface-map`, `plan-commerce-companion-evidence-index`, `plan-plan-commerce-loss-recovery-index` |
| Record date | `2026-12-09` |

| Source | Path | SHA-256 | Git blob |
|---|---|---|---|
| `journey_conformance` | `reference/booking_resale_admission/fixtures/commerce_journey_conformance_v1.json` | `f9555d84790b91eafe74c71453a2dbd301fae43566a5f0a3a47e19059151e9cc` | `0c19a06fea2436e16d4247a14d6f847eec0abe2b` |
| `journey_receipts` | `reference/booking_resale_admission/fixtures/commerce_journey_receipts_v1.json` | `6819d46a7b86e1a16bae83be90666560bb45aa66d3d6f0d5e050e03e7a952998` | `e9f34b8f35ed7f6a0867f1d2036bda521ee15eab` |
| `read_binding_by_transport` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` | `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280` | `335ff159a2b9f23b9c63536075e10767180e887e` |
| `read_name_coverage` | `docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json` | `b03a3ee7cb0feb96c6f75c6872a3694b6d3f1bcb91919d316e5f8a95ebf585f2` | `cdf7da4500fe28c1207caf2550720e547157c124` |
| `companion_evidence_index` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | `3d0233b9bb9841979cfe16e159426e02c2ce61487ab6cd51113c2bc86628d6ce` | `f7a49cab05c2c009235ed4eefa2725ed1e094c00` |

Qualification: external consumer acceptance `UNVERIFIED`; semantic consumption `HOLD_SEMANTIC`;
observation basis `TRANSPORT_RESOLUTION_ONLY`; journey fixture binds reads `false`; product policy `UNDETERMINED`;
economic finality `UNDETERMINED`.

## 2. Counts

| Count | Value |
|---|---|
| `steps` | 44 |
| `steps_with_facts` | 36 |
| `no_consumer_fact_steps` | 8 |
| `facts` | 40 |
| `bound_facts` | 38 |
| `not_bound_facts` | 2 |
| `bound_read_rows` | 43 |
| `separate_facts_required` | 7 |
| `journey_read_names` | 13 |
| `journey_read_names_bound` | 11 |
| `journey_read_names_not_bound` | 2 |
| `read_pair_cross_references` | 18 |

## 3. Published read-name universe (13, fixture order)

| # | Read name | Status | Profile | Method | Path | Query | Grant / owner |
|---|---|---|---|---|---|---|---|
| 1 | `list_shows` | NOT_BOUND | — | — | — | — | owner `Astra`: summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |
| 2 | `get_show` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_show` | `none` |
| 3 | `get_booking` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_booking` | `none` |
| 4 | `list_bookings` | NOT_BOUND | — | — | — | — | owner `Astra`: summary subset, visibility values, limit/default and sort key are UNDETERMINED with Astra |
| 5 | `get_right` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_right` | `none` |
| 6 | `get_presentation` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_presentation` | `none` |
| 7 | `list_open_listings` | BOUND | `commerce-resale-read-transport-1` | POST | `/x-kix-contract-only/read/list_open_listings` | `list_open_listings` | `local fixture resale reads only` |
| 8 | `get_listing` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_listing` | `none` |
| 9 | `get_admission` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_admission` | `none` |
| 10 | `get_credential` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_credential` | `none` |
| 11 | `get_settlement` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_settlement` | `none` |
| 12 | `get_credit_advance` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_credit_advance` | `none` |
| 13 | `get_credit_claim` | BOUND | `read-model-reference-1` | POST | `/x-kix-contract-only/local-call` | `get_credit_claim` | `none` |

`list_shows` and `list_bookings` remain `NOT_BOUND` with their recorded Astra owners and
blockers. No binding, route, command, alternate transport or fallback is assigned to them.

## 4. Ordered 44-step coverage

One row per fact. A step with no consumer-visible fact has no fact row and a recorded
reason. Payment observation, issuance and admission stay separate facts with separate
read rows.

| # | Step | Group | Expect | Fact id | Kind (class) | Disposition | Observable read or owner |
|---|---|---|---|---|---|---|---|
| 1 | `reservation-clock` | reservation | receipt | — | — | NO_FACT | Control step: sets the reservation fixture logical clock only; no externally visible consumer fact. |
| 2 | `register-show` | reservation | receipt | `f02-show-configuration` | `show_configuration` (configuration) | BOUND | `get_show` POST `/x-kix-contract-only/local-call` grant `none` |
|  |  |  |  | `f02-show-directory-membership` | `show_directory_membership` (discovery) | NOT_BOUND | `list_shows` NOT_BOUND (owner `Astra`) |
| 3 | `reserve-A` | reservation | receipt | `f03-reserve-A-reservation` | `reservation_hold` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
|  |  |  |  | `f03-booking-directory-membership` | `booking_directory_membership` (discovery) | NOT_BOUND | `list_bookings` NOT_BOUND (owner `Astra`) |
| 4 | `reserve-B` | reservation | receipt | `f04-reserve-B-reservation` | `reservation_hold` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 5 | `reserve-C` | reservation | receipt | `f05-reserve-C-reservation` | `reservation_hold` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 6 | `order-A` | reservation | receipt | `f06-order-A-confirmation` | `reservation_confirmation` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 7 | `order-B` | reservation | receipt | `f07-order-B-confirmation` | `reservation_confirmation` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 8 | `order-C` | reservation | receipt | `f08-order-C-confirmation` | `reservation_confirmation` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 9 | `payment-A` | reservation | receipt | `f09-payment-A-observation` | `payment_observation` (payment) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 10 | `payment-B` | reservation | receipt | `f10-payment-B-observation` | `payment_observation` (payment) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 11 | `issue-A` | reservation | receipt | `f11-issue-A-receipt` | `issuance_receipt` (issuance) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
|  |  |  |  | `f11-issue-A-right` | `issuance_right` (issuance) | BOUND | `get_right` POST `/x-kix-contract-only/local-call` grant `none` |
| 12 | `issue-B` | reservation | receipt | `f12-issue-B-receipt` | `issuance_receipt` (issuance) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
|  |  |  |  | `f12-issue-B-right` | `issuance_right` (issuance) | BOUND | `get_right` POST `/x-kix-contract-only/local-call` grant `none` |
| 13 | `cancel-C` | reservation | receipt | `f13-cancel-C-cancellation` | `reservation_cancellation` (booking_state) | BOUND | `get_booking` POST `/x-kix-contract-only/local-call` grant `none` |
| 14 | `resale-clock` | resale | receipt | — | — | NO_FACT | Control step: sets the resale fixture logical clock only; no externally visible consumer fact. |
| 15 | `adopt-A` | resale | receipt | `f15-adopt-A-right` | `right_adoption` (right_state) | BOUND | `get_right` POST `/x-kix-contract-only/read/get_right` grant `local fixture resale reads only` |
| 16 | `list-A` | resale | receipt | `f16-list-A-listing` | `resale_listing` (resale_listing) | BOUND | `get_listing` POST `/x-kix-contract-only/read/get_listing` grant `local fixture resale reads only`; `list_open_listings` POST `/x-kix-contract-only/read/list_open_listings` grant `local fixture resale reads only` |
| 17 | `hold-A` | resale | receipt | `f17-hold-A-buy` | `resale_buy_hold` (resale_listing) | BOUND | `get_listing` POST `/x-kix-contract-only/read/get_listing` grant `local fixture resale reads only` |
| 18 | `resale-payment-A` | resale | receipt | `f18-resale-payment-A-observation` | `resale_payment_observation` (payment) | BOUND | `get_listing` POST `/x-kix-contract-only/read/get_listing` grant `local fixture resale reads only` |
| 19 | `settle-resale-initiate` | settlement | receipt | `f19-settle-resale-initiation` | `settlement_initiated` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 20 | `settle-resale-authorize` | settlement | receipt | `f20-settle-resale-authorization` | `settlement_authorized` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 21 | `settle-resale-capture` | settlement | receipt | `f21-settle-resale-capture` | `settlement_captured` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 22 | `bind-resale` | settlement | receipt | `f22-bind-resale-binding` | `resale_settlement_binding` (settlement) | BOUND | `get_listing` POST `/x-kix-contract-only/read/get_listing` grant `local fixture resale reads only`; `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 23 | `accept-A-before-commit` | settlement | rejection | — | — | NO_FACT | Expected refusal before settlement commit (SETTLEMENT_NOT_COMMITTED): the rejected resale acceptance changes no state and produces no new consumer fact. |
| 24 | `settle-resale-commit` | settlement | receipt | `f24-settle-resale-commit` | `settlement_committed` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 25 | `accept-A` | settlement | receipt | `f25-accept-A-transfer` | `resale_transfer` (transfer) | BOUND | `get_listing` POST `/x-kix-contract-only/read/get_listing` grant `local fixture resale reads only`; `get_right` POST `/x-kix-contract-only/read/get_right` grant `local fixture resale reads only` |
| 26 | `distribute-resale` | settlement | receipt | `f26-distribute-resale` | `settlement_distribution` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 27 | `admission-clock` | admission | receipt | — | — | NO_FACT | Control step: sets the admission fixture logical clock only; no externally visible consumer fact. |
| 28 | `adopt-B` | admission | receipt | `f28-adopt-B-credential` | `credential_state` (admission) | BOUND | `get_credential` POST `/x-kix-contract-only/local-call` grant `none` |
| 29 | `authorize-B` | admission | receipt | `f29-authorize-B-admission` | `admission_authorization` (admission) | BOUND | `get_admission` POST `/x-kix-contract-only/local-call` grant `none`; `get_credential` POST `/x-kix-contract-only/local-call` grant `none` |
| 30 | `consume-B` | admission | receipt | `f30-consume-B-consumption` | `admission_consumption` (admission) | BOUND | `get_credential` POST `/x-kix-contract-only/local-call` grant `none`; `get_admission` POST `/x-kix-contract-only/local-call` grant `none` |
| 31 | `settle-cancel-initiate` | refund | receipt | `f31-settle-cancel-initiation` | `settlement_initiated` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 32 | `settle-cancel` | refund | receipt | `f32-settle-cancel-cancel` | `settlement_cancelled` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 33 | `settle-fail-initiate` | refund | receipt | `f33-settle-fail-initiation` | `settlement_initiated` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 34 | `settle-fail` | refund | receipt | `f34-settle-fail-failure` | `settlement_failed` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 35 | `settle-refund-initiate` | refund | receipt | `f35-settle-refund-initiation` | `settlement_initiated` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 36 | `settle-refund-authorize` | refund | receipt | `f36-settle-refund-authorization` | `settlement_authorized` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 37 | `settle-refund-capture` | refund | receipt | `f37-settle-refund-capture` | `settlement_captured` (settlement) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 38 | `bind-refund` | refund | receipt | `f38-refund-C-obligation` | `refund_obligation` (refund) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 39 | `observe-mock-acceptance` | refund | receipt | `f39-refund-C-acceptance` | `refund_acceptance` (refund) | BOUND | `get_settlement` POST `/x-kix-contract-only/local-call` grant `none` |
| 40 | `hold-over-capacity` | adverse | rejection | — | — | NO_FACT | Expected refusal (SLOT): the over-capacity hold is rejected and changes no state. |
| 41 | `hold-occupied-slot` | adverse | rejection | — | — | NO_FACT | Expected refusal (SLOT_OCCUPIED): the occupied-slot hold is rejected and changes no state. |
| 42 | `issue-cancelled` | adverse | rejection | — | — | NO_FACT | Expected refusal (TERMINAL_IMMUTABLE): issuing the cancelled booking is rejected and changes no state. |
| 43 | `double-consume` | adverse | rejection | — | — | NO_FACT | Expected refusal (ALREADY_CONSUMED): a second consume with a new id is rejected and changes no state. |
| 44 | `replay-consume-B` | adverse | receipt | `f44-consume-B-replay` | `consumption_replay` (admission) | BOUND | `get_credential` POST `/x-kix-contract-only/local-call` grant `none` |

Rejection steps `accept-A-before-commit` (`SETTLEMENT_NOT_COMMITTED`), `hold-over-capacity`
(`SLOT`), `hold-occupied-slot` (`SLOT_OCCUPIED`), `issue-cancelled` (`TERMINAL_IMMUTABLE`)
and `double-consume` (`ALREADY_CONSUMED`) change no state and produce no new consumer fact.
The `replay-consume-B` step is an idempotent receipt replay observed through the retained
consumption state.

## 5. Seven required separate facts

The source is `reference/booking_resale_admission/fixtures/commerce_journey_conformance_v1.json#/final_expect/separate_facts`. Each row below is a distinct fact row on its step with the same
`checkpoint_path` and value.

| Fixture fact | Step | Checkpoint path | Value | Matrix fact id |
|---|---|---|---|---|
| `payment-observation` | `payment-B` | `reservation.payment_ref` | `b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2` | `f10-payment-B-observation` |
| `issuance-receipt` | `issue-B` | `reservation.issuance_id` | `issue-B` | `f12-issue-B-receipt` |
| `issuance-right` | `issue-B` | `evidence.right_id` | `issue-B` | `f12-issue-B-right` |
| `admission-receipt` | `authorize-B` | `credential.admission_id` | `admit-B` | `f29-authorize-B-admission` |
| `admission-consume-receipt` | `consume-B` | `evidence.consume_id` | `consume-B` | `f30-consume-B-consumption` |
| `resale-listing` | `list-A` | `listing.listing_id` | `listing-A` | `f16-list-A-listing` |
| `resale-transfer` | `accept-A` | `evidence.transfer_id` | `transfer-A-2` | `f25-accept-A-transfer` |

## 6. Read-pair cross-references (18)

Each cross-reference resolves the companion evidence index observation to the same exact
binding and grant as the fact read and pins the live transport-index digest
`53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280`.

| Fact id | Companion read pair | Binding | Grant |
|---|---|---|---|
| `f03-reserve-A-reservation` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/77/observations/get_booking` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `none` |
| `f06-order-A-confirmation` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/30/observations/get_booking` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `none` |
| `f09-payment-A-observation` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/12/observations/get_booking` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `none` |
| `f10-payment-B-observation` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/13/observations/get_booking` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `none` |
| `f11-issue-A-receipt` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/5/observations/get_booking` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `none` |
| `f12-issue-B-receipt` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/6/observations/get_booking` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/1` | `none` |
| `f15-adopt-A-right` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/58/observations/get_right` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12` | `local fixture resale reads only` |
| `f16-list-A-listing` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/18/observations/get_listing` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11` | `local fixture resale reads only` |
| `f16-list-A-listing` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/18/observations/list_open_listings` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/10` | `local fixture resale reads only` |
| `f25-accept-A-transfer` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/58/observations/get_listing` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/11` | `local fixture resale reads only` |
| `f25-accept-A-transfer` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/58/observations/get_right` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/12` | `local fixture resale reads only` |
| `f29-authorize-B-admission` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/67/observations/get_admission` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/5` | `none` |
| `f29-authorize-B-admission` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/67/observations/get_credential` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6` | `none` |
| `f30-consume-B-consumption` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/64/observations/get_credential` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6` | `none` |
| `f26-distribute-resale` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/89/observations/get_settlement` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/7` | `none` |
| `f38-refund-C-obligation` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/3/observations/get_settlement` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/7` | `none` |
| `f39-refund-C-acceptance` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/4/observations/get_settlement` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/7` | `none` |
| `f44-consume-B-replay` | `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json#/read_pairs/64/observations/get_credential` | `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json#/bindings/6` | `none` |

## 7. Binding selection rule

Dual-tuple read names (get_listing, get_right, get_presentation, get_settlement) resolve to the local point-query binding for reservation/issuance/admission/settlement context and to the dedicated commerce-resale-read-transport-1 route for resale market and transfer context. Every cited tuple is resolved exactly against the single transport index; the name alone is never a resolution key.

## 8. Missing-read rule

No NOT_BOUND read or fact may resolve to a write command, another transport, a route, or a fallback. list_shows and list_bookings remain NOT_BOUND with their recorded Astra owners and blockers, and the journey fixture binds no read.

Forbidden substitution keys on a `NOT_BOUND` fact: `action`, `binding`, `binding_ref`, `command`, `fallback`, `grants`, `manifest_sha256`, `method`, `path`, `profile_revision`, `query`, `reads`, `replacement`, `route`, `substitute`.

## 9. Verification commands

```bash
python3 -B scripts/check_commerce_journey_read_coverage.py
python3 -B scripts/check_commerce_journey_read_coverage.py --self-test
python3 -B scripts/check_ci_checker_wiring.py
python3 -B scripts/check_ci_checker_wiring.py --self-test
python3 -B scripts/check_docs_index.py
python3 -B scripts/check_docs_index.py --self-test
```

The checker re-derives the 44 steps from the pinned conformance and receipt fixtures and
rejects missing, duplicate, reordered or unknown steps, unresolved or ambiguous read
citations, wrong grants, `NOT_BOUND` bindings/routes/commands/fallbacks, promotion of a
`NOT_BOUND` read, merged payment/issuance/admission facts, stale separate-fact rows,
stale cross-references, stale pins and count drift. Both invocations of
`check_commerce_journey_read_coverage.py` are wired into the `Stdlib offline document
checks` step of `.github/workflows/protocol.yml`.

## 10. Non-claims

- Non-normative builder-authored matrix; not an Astra review, independent A2 audit, acceptance, merge authorization, or policy decision.
- BOUND records exact transport resolution only. Semantic consumption remains HOLD_SEMANTIC, external kix-commerce-apps acceptance remains UNVERIFIED, and product policy and economic finality remain UNDETERMINED.
- list_shows and list_bookings remain NOT_BOUND with their existing Astra owners and blockers; no write command, route, alternate transport, fallback or substitute read is assigned to them.
- The journey fixture binds no read: every read citation here is a derived, non-normative observation mapping, not fixture behavior or evidence that the journey itself executed a read.
- No fixture, read, route, command, contract, SDK output or protocol behavior is added or changed; no funds, finality, venue, legal-debtor or production fact is claimed.

