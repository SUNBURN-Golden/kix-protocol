# Consumer read registry consistency — integration step 1 join

> **Non-normative, read-only builder record.** This document and its JSON
> companion `CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json` describe a derived join
> of four existing consumer read records. They create no second source of truth,
> decide no policy value, and change no status, grant, binding, vector, contract,
> SDK, manifest, profile, `.aiops`, `docs/tasks`, `reference/**` or locked kernel
> byte.

## 1. Basis

| Item | Value |
|---|---|
| Observed `origin/main` / base | `9dc3733bb58681ed435385f01f7bbf2d45e3dff8` (cached local ref; `git fetch origin main` skipped under the supervisor no-network constraint, so remote freshness is unverified) |
| Task | `plan-producer-consumer-read-registry-consiste` (loop-proposed node, not in `.aiops/program.json`; no issue) |
| Dependency nodes | `plan-commerce-consumer-interface-map`, `plan-plan-capital-fact-binding-matrix`, `plan-read-model-queries-clause-evidence-map`, `plan-producer-live-read-tuple-delta` |
| Checker | `scripts/check_consumer_read_registry_consistency.py` (stdlib only; plain and `--self-test`; wired into `Stdlib offline document checks` in `.github/workflows/protocol.yml`) |

## 2. Joined records and extraction

| Record id | Path | Sections read | Disposition source |
|---|---|---|---|
| `commerce_read_name_coverage` | `docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json` | `owner_decided_reads`, `product_reads` | `status`; `outside_owner_decided_reads` is a name-only marker |
| `commerce_consumer_interface_map` | `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json` | `owner_decided_reads.items`, `resale_read_routes.items`, `product_reads.items` | `disposition`; resale tuple/manifest comes from the section |
| `read_model_queries_evidence_map` | `docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json` | `owner_decided_reads`, `dedicated_resale_routes`, `product_screen_reads` | `status`; dedicated routes are implied `BOUND` |
| `capital_fact_binding_matrix` | `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json` | `readBindings` (+ `reads[]`), `facts[].cells[]` | implied `BOUND`; each cell's `read_status` is cross-checked |

The single transport index is
`docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`
(sha256 `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280`).
Every adjudication resolves only by the exact
`(manifest_sha256, method, path, query)` tuple against its 16 bindings and the
two pinned manifests and profiles:

- `read-model-reference-1`: manifest
  `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`,
  profile `a80f14f0a1ad12ca4c282f2ecf3f81822c567dd936ec20734e0733b3d5e82f00`,
  grants `none`, semantic status `HOLD_SEMANTIC`.
- `commerce-resale-read-transport-1`: manifest
  `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`,
  profile `cef261993fa1371a74d12afb9266bc179839f9cb0eb3201b86a3846f0ceb1517`,
  grants `local fixture resale reads only`.

**Request subject handling.** `COMMERCE_READ_NAME_COVERAGE_V1.json` and
`READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json` do not state a request subject; the
interface map and the Capital matrix do. The checker compares every stated
subject to the transport-index `request_subject` and requires all stated
subjects for one tuple to agree. It does not invent a subject for a record that
does not state one.

## 3. Derived inventory

**25 shared read adjudications = 16 `BOUND` + 9 `NOT_BOUND`.**

| Kind | Count | Participants |
|---|---|---|
| Local-call point tuples | 10 | coverage + interface + evidence; `get_settlement`, `get_credit_advance` and `get_credit_claim` also join the Capital matrix |
| Resale `list_open_listings` tuple | 1 | coverage + interface + evidence |
| Resale-path point tuples (`get_listing`, `get_right`, `get_presentation`, `get_settlement`) | 4 | interface + evidence |
| Resale `get_operation_recovery` tuple | 1 | interface + evidence; coverage's name-only outside marker is checked separately |
| Unbound list reads (`list_shows`, `list_bookings`) | 2 | coverage + interface + evidence |
| Product screen needs | 7 | coverage + interface + evidence |

### 3.1 The 16 bound tuples

All rows are `POST`. The 10 local-call rows use path
`/x-kix-contract-only/local-call` and manifest `3b4b8d…2da8`; the 6 resale rows
use path `/x-kix-contract-only/read/<query>` and manifest `a3fe9d…5bbe`.

| Query | Path family | Request subject | Grants |
|---|---|---|---|
| `get_show` | local-call | `body.show_id` | `none` |
| `get_booking` | local-call | `body.reservation_id` | `none` |
| `get_right` | local-call | `body.right_id` | `none` |
| `get_presentation` | local-call | `body.right_id` | `none` |
| `get_listing` | local-call | `body.listing_id` | `none` |
| `get_admission` | local-call | `body.right_id` | `none` |
| `get_credential` | local-call | `body.right_id` | `none` |
| `get_settlement` | local-call | `body.settlement_id` | `none` |
| `get_credit_advance` | local-call | `body.advance_id` | `none` |
| `get_credit_claim` | local-call | `body.claim_id` | `none` |
| `list_open_listings` | resale | `null` | `local fixture resale reads only` |
| `get_listing` | resale | `listing_id` | `local fixture resale reads only` |
| `get_right` | resale | `right_id` | `local fixture resale reads only` |
| `get_presentation` | resale | `right_id` | `local fixture resale reads only` |
| `get_settlement` | resale | `listing_id` | `local fixture resale reads only` |
| `get_operation_recovery` | resale | `subject` | `local fixture resale reads only` |

The derived set of 16 bound tuples must equal the transport index's 16 bindings
exactly; a binding with no shared adjudication, or a shared `BOUND` tuple that
does not resolve exactly once, fails the check.

### 3.2 The 9 unbound reads

| Read / screen need | Owner | Source |
|---|---|---|
| `list_shows` | `Astra` | summary subset, visibility values, limit/default, sort key (coverage/interface); the evidence map additionally lists cursor lifetime and retention |
| `list_bookings` | `Astra` | same clause sets as `list_shows` |
| Product search | `Product/Protocol` | product identity and filters pending Product/Protocol decision |
| Product detail | `Product/Protocol` | product-to-listing association pending Product/Protocol decision |
| Variant selector | `Product/Protocol` | variant identifiers pending Product/Protocol decision |
| Bid and ask quotes | `Product/Protocol` | quote sides and expiry pending Product/Protocol decision |
| Offers | `Product/Protocol` | offer visibility and pagination pending Product/Protocol decision |
| Trade history | `Product/Protocol` | trade-history visibility pending Product/Protocol decision |
| Price series | `Product/Protocol` | price-series units and windows pending Product/Protocol decision |

The seven product screen needs must equal the transport index's
`pending_product_reads` names and must all remain `NOT_BOUND`.

## 4. Dual tuples and status axes

Four read names carry a **dual tuple**: `get_listing`, `get_right`,
`get_presentation` and `get_settlement` exist on both the local-call transport
and the dedicated resale transport. Each is a separate adjudication keyed by its
exact manifest/path. A name alone never resolves an adjudication; the
`--self-test` includes a bare-name control that must be refused.

`read_model_catalogue.point_queries[].disposition` and
`readBindings.semantic_status` are `HOLD_SEMANTIC` catalogue statuses on a
different axis. They are never read as the transport disposition and stay
unchanged.

## 5. Pre-existing blocker wording variance (AGENTS §8-B)

The coverage record and the interface map write the `list_shows` /
`list_bookings` blocker as “summary subset, visibility values, limit/default and
sort key are UNDETERMINED with Astra”. The evidence map writes “summary subset,
visibility values, limit/default, cursor lifetime, sort key and retention
remain UNDETERMINED with Astra”.

This is an existing, contract-undefined characterization (AGENTS §8-B), not a
defect to reconcile here. The checker requires the owner to be **exactly equal**
across records and the blocker clause sets to be non-empty and **pairwise
nested**; it never byte-normalizes, rewrites or edits either source string.

## 6. What the checker verifies

- Each of the four records' transport-index identity pin (and every other
  manifest/profile pin it states) matches actual bytes.
- Each transport profile's manifest digest, the manifest's `profile_sha256`,
  `profile_revision` and grants agree across the transport index, manifest,
  profile and records; `read-model-reference-1` stays `grants: "none"` /
  `HOLD_SEMANTIC` and the resale profile keeps its local-fixture grant.
- Every exact tuple resolves exactly once; no duplicate exact tuple exists in
  the transport index; every `BOUND` entry carries a complete tuple.
- Every `NOT_BOUND` entry carries no binding/route/manifest/query/method/path/
  grant/resolution key.
- Unbound owners are exactly equal and non-empty; blocker clause sets are
  non-empty and pairwise nested.
- The transport index's `pending_product_reads` names exactly the seven product
  screen needs and all are `NOT_BOUND`.
- The JSON companion's `shared_reads`, `outside_markers`, `counts`,
  `blocker_join.observed_variance` and per-record extraction description equal
  the values re-derived from live files; a stale snapshot fails.

## 7. Usage and non-claims

```
python3 -B scripts/check_consumer_read_registry_consistency.py
python3 -B scripts/check_consumer_read_registry_consistency.py --self-test
```

`--self-test` clones the live inputs in memory and requires 23 negative controls
to each emit its own diagnostic: disposition flips in both directions;
manifest/method/path/grant/subject drift; `NOT_BOUND` gaining a binding, route
or manifest key; a missing, duplicated or bare-name-resolved shared read; a
wrong unbound owner; non-nesting blockers; a duplicate transport tuple; a stale
record pin; transport-profile grant widening; stale join snapshots and counts;
a promoted product read; and a Capital cell status disagreement. The untouched
originals still pass after every control.

Non-claims: this is a non-normative builder-authored join, not an Astra review,
independent A2 audit, acceptance or capability-grade change. It decides no
`UNDETERMINED` value. It executes no runtime test and proves no semantic
adequacy. External Commerce and Capital consumer acceptance remains
`UNVERIFIED`; no claim is made about production readiness, durability,
distributed fencing, chain finality, legal compliance or real-funds execution.
