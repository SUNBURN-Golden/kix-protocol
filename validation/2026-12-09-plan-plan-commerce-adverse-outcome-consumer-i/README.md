# plan-plan-commerce-adverse-outcome-consumer-i — builder evidence

**Node:** `plan-plan-commerce-adverse-outcome-consumer-i` · **Date:** 2026-12-09 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit: `5c63488f98287d0ac43482bd3fb4cb1f1cc661cb`.
- Node worktree branch: `agent/kix-plan-plan-commerce-adverse-outcome-consumer-i`.
- No implementation commit is created by the builder; the supervisor records the
  exact implementation/final head SHA after committing this worktree.
- Task document: this node was supplied to the builder session as the node plan
  text; no issue and no `docs/tasks/` document exists for it. No `docs/tasks/`,
  contract, fixture, SDK, `.aiops/` or policy value was edited.

## Deliverable

A non-normative navigation index for `kix-commerce-apps` over every
caller-visible refusal already recorded in four merged Commerce families:

- `docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json` — 4 families, 14
  refusals, 6 error codes, 19 pins; every recovery `BOUND` to one exact
  published read tuple.
- `docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.md` — human mirror with the
  derived code set, family navigation, per-outcome pointers, recovery universe,
  `NOT_BOUND` owner universe, loss boundary and non-claims.
- `scripts/check_commerce_adverse_outcome_index.py` — stdlib-only checker with
  `--self-test` (39 negative controls).
- `.github/workflows/protocol.yml` — exactly the two checker invocations added
  to the existing `Stdlib offline document checks` run block.
- `docs/README.md` — one validation-index section linking the mirror, record,
  dependencies and this evidence file.

No read, route, command, fixture, catalogue, client or policy value is added.
No existing record's status changes.

## Changed paths

```
.github/workflows/protocol.yml
docs/README.md
docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json          (new)
docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.md            (new)
scripts/check_commerce_adverse_outcome_index.py             (new)
validation/2026-12-09-plan-plan-commerce-adverse-outcome-consumer-i/README.md (new)
```

No change under `docs/contracts/`, `reference/booking_resale_admission/fixtures/`,
`reference/v0.3-rc1/`, `sdk/`, `runtime/`, `.aiops/` or `docs/tasks/`.

## Locked blobs (AGENTS.md §4)

Before: `runtime/crates/kix-kernel/src/lib.rs` =
`69564b166f0c27f9af5d8422f0a466b18d74c20f`;
`runtime/crates/kix-kernel/tests/quarantine_capacity.rs` =
`b607996c83a119c349f1cc90469ac1ba82764e20`.

After: both values unchanged (`git hash-object`, see the command table).
`git diff --exit-code HEAD -- reference/v0.3-rc1 runtime/crates/kix-kernel/src/lib.rs
runtime/crates/kix-kernel/tests/quarantine_capacity.rs docs/contracts sdk .aiops
docs/tasks` exits 0.

## Existing coverage first (AGENTS.md §7)

- **Sufficiently covered:** the four existing replay suites already establish
  the refusal codes and the no-mutation/no-journal-append predicate
  (`test_commerce_journey_conformance.py`, `test_commerce_bound_issuance_vectors.py`,
  `test_commerce_bound_resale_vectors.py`, `test_commerce_withheld_resale_refusal.py`);
  the tuple vectors already pin the `business-reject` kind for the six
  journey/withheld outcomes; the transport index pins every exact read tuple;
  the read-name coverage register records the owner-decided `BOUND`/`NOT_BOUND`
  status; and the journey matrix records the dual-tuple resale-context rule.
  This node reuses those artefacts read-only rather than re-running the FSM
  replays as a new test.
- **Partially covered:** no artifact navigates the caller-visible Commerce
  refusals as one consumer-facing set, records the exact source/result pointer
  pair per refusal, or states which published retained-state read resolves each
  one.
- **Not covered:** a totality/pin/promotion/invention checker for that
  navigation. `scripts/check_commerce_adverse_outcome_index.py` covers it
  without a new fixture.

## Derivation the checker enforces

- **`journey_conformance`** (5): each conformance step with `expect_error` must
  have the matching `rejection_code` in the receipts and no receipt; the tuple
  vector selected by `commerce_step` must pin the same code and
  `kind: business-reject`. Predicate `NO_JOURNAL_APPEND`, grounded in
  `CommerceJourneyConformanceTests.test_one_show_covers_the_whole_published_journey`
  (the shared `_drive` asserts every machine journal length is unchanged).
- **`bound_issuance`** (4) and **`bound_resale`** (4): each input step with
  `expect_error` must have the matching receipt `rejection_code` and no receipt.
  The pinned input declares only the code string, so `error_type` is
  `UNDETERMINED` with no type source. Predicate `NO_STATE_MUTATION`, grounded in
  `CommerceBoundIssuanceVectorTests.test_all_refusals_preserve_detached_snapshots`
  and `CommerceBoundResaleVectorTests.test_refusals_preserve_all_machines`
  (canonical snapshot/digest/journal/view equality).
- **`withheld_resale_refusal`** (1): exactly one case whose
  `expected_caller.outcome` is `business-reject`; its `rejection_code` must equal
  `producer_evidence.refusal_codes/0`; the source vector pin must match the
  tuple file and select `business-reject`. Predicate `NO_STATE_MUTATION`,
  grounded in
  `CommerceWithheldResaleRefusalTests.test_delivery_controls_the_caller_observation`.
  The two `UNKNOWN` cases are excluded.
- **Recovery.** Each outcome maps to one exact published read:
  `get_show` (`#/bindings/0`) for the two journey hold refusals, `get_booking`
  (`#/bindings/1`) for `issue-cancelled` and the four bound-issuance refusals,
  `get_credential` (`#/bindings/6`) for `double-consume`, and `get_listing`
  (`#/bindings/11`, the `commerce-resale-read-transport-1` resale route) for
  `accept-A-before-commit`, the four bound-resale refusals and the withheld
  refusal. The checker resolves each exact
  `(manifest_sha256, method, path, query)` tuple to exactly one transport row,
  requires the profile/grants to agree, and joins the read name to the
  coverage register: `BOUND` names must be register `BOUND`, `NOT_BOUND` names
  (`list_shows`, `list_bookings`) are refused as promotions, and unknown names
  are refused as invented. The `get_listing` local point-query register binding
  and the dedicated resale route are accepted as the recorded dual-tuple
  contextual resolution only because the journey matrix's
  `binding_selection_rule` names that rule.
- **Loss boundary.** The loss-zero scan reads exactly the three
  `COMMERCE_LOSS_RECOVERY_INDEX_V1.json#/entries[*].fixture_path` fixtures,
  excludes `commerce_journey_receipts_v1.json`, and requires zero
  `business-reject` outcomes and zero `rejection_code` keys. The withheld pack
  must contain exactly one delivered refusal.
- **Pins.** 19 files: the four family input/output/replay-test families
  (withheld input and output are the same file), the tuple vectors, the
  transport index, the read-name coverage register, the journey read-coverage
  matrix, `READ_MODEL_QUERIES.md`, the delivery index, the loss-recovery index
  and the companion evidence index. Every raw-byte `sha256` and Git blob id is
  recomputed.

## Commands actually run and actual results

All commands ran from the node worktree root.

| Command | Actual result |
|---|---|
| `python3 -B scripts/check_commerce_adverse_outcome_index.py` | `EXIT=0`; `commerce adverse outcome index ok: families=4 outcomes=14 codes=6 bound=14 not_bound=0 pins=19` |
| `python3 -B scripts/check_commerce_adverse_outcome_index.py --self-test` | `EXIT=0`; `self-test: pass (39 negative controls)`; original record and pinned inputs re-validated |
| `python3 -B scripts/check_docs_index.py` | `EXIT=0` after this record was linked (see below) |
| `python3 -B scripts/check_docs_index.py --self-test` | `EXIT=0` |
| `python3 -B scripts/check_ci_checker_wiring.py` | `EXIT=0`; `ci checker wiring ok: scripts=48 plain=47 self_test=48 self_test_only=1 docs=26 citations=160` |
| `python3 -B scripts/check_ci_checker_wiring.py --self-test` | `EXIT=0`; `self-test: pass (13 negative controls)` |
| `python3 -B scripts/check_commerce_journey_read_coverage.py` | `EXIT=0`; `steps=44 facts=40 (bound=38,not_bound=2) read_names=13(bound=11,not_bound=2) cross_refs=18` |
| `python3 -B scripts/check_commerce_journey_read_coverage.py --self-test` | `EXIT=0`; `self-test: pass (33 negative controls)` |
| `python3 -B scripts/check_read_name_coverage.py` | `EXIT=0`; `owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1` |
| `python3 -B scripts/check_read_name_coverage.py --self-test` | `EXIT=0`; `self-test: pass (29 negative controls)` |
| `python3 -B -m json.tool docs/status/COMMERCE_ADVERSE_OUTCOME_INDEX_V1.json >/dev/null` | `EXIT=0` |
| `python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_journey_conformance.py` | 6 tests, `OK` |
| `... -p test_commerce_journey_receipts.py` | 7 tests, `OK` |
| `... -p test_commerce_bound_issuance_vectors.py` | 12 tests, `OK` |
| `... -p test_commerce_bound_resale_vectors.py` | 12 tests, `OK` |
| `... -p test_commerce_withheld_resale_refusal.py` | 1 test, `OK` |
| `... -p test_commerce_delivery_evidence_index.py` | 17 tests, `OK` |
| `... -p test_commerce_companion_evidence_index.py` | 54 tests, `OK` |
| `... -p test_commerce_fixture_tuple_conformance.py` | 10 tests, `OK` |
| `python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1164 tests in 422.899s, `OK`, `EXIT=0` |
| Extracted `run: |` block of `Stdlib offline document checks` to `/tmp/stdlib_block.sh`; `PYTHONDONTWRITEBYTECODE=1 bash -e /tmp/stdlib_block.sh` | `BLOCK_EXIT=0` (91 invocations) |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f`, `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `git diff --exit-code HEAD -- reference/v0.3-rc1 runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs docs/contracts sdk .aiops docs/tasks` | `EXIT=0` (no output) |

The closest `ktx-kernel.yml` equivalent: no Rust path changed, so no cargo
build/test is required; the locked blob hashes and the base-commit diff are the
check. Exact-head hosted KTX/KIX CI remains the supervisor's gate.

## What the checker rejects (self-test classes)

A detached negative control is required for each class, and the untouched
original record and freshly re-read pins are validated again at the end:

missing outcome; duplicate outcome id; reordered outcome; unknown outcome;
crossed `result_ref`; crossed `source_ref`; refusal mapped to a success;
error-code drift; error-type drift; error-type-reference drift; predicate
drift; source pointer resolving to an object; stale pin digest; missing family;
swapped families; summary drift; error-code-set drift; promoted `NOT_BOUND`
read; invented read; invented `binding_ref`; missing/ambiguous exact tuple;
cross-transport swap; `NOT_BOUND` with a binding; `NOT_BOUND` with a fallback;
`NOT_BOUND` owner drift; `BOUND` with a command; invented recovery-universe
read; promoted recovery-universe read; loss-exclusion drift; missing
non-claim; injected semantic claim; first-result-rule drift; recovery-status
drift; predicate-definitions drift; qualification drift; basis-dependency
drift; consumer drift; missing-read-rule drift; withheld pointer drift.

## Contract classification (AGENTS.md §8)

- **Contract-defined and matching (A):** the four fixture families, their
  `expect_error`/`rejection_code` pairs, the `business-reject` tuple kinds, the
  transport tuples and the owner-decided read statuses are existing records used
  as found.
- **Contract-undefined characterization (B):** the eight bound-pack refusals
  declare only a code string; their caller-visible error **type** is recorded as
  `UNDETERMINED`, not asserted as `business-reject`. The choice of one published
  read as the retained-state observation for each refusal is a builder-authored
  navigation mapping (Class B), not a semantic conformance claim.
- **Contract violations (C):** none found.

## Non-claims

- Non-normative navigation only; no protocol interface, client or execution
  authority.
- Semantic consumption remains `HOLD_SEMANTIC`; this index is
  `TRANSPORT_RESOLUTION_ONLY` navigation, not a conformance or acceptance claim.
- External `kix-commerce-apps` acceptance remains `UNVERIFIED`; no consumer was
  invoked.
- Product policy and legal responsibility remain `UNDETERMINED` with their
  existing owners (`Astra`; `User/legal`).
- `BOUND` records exact transport resolution for retained-state observation
  only; it is not a recovery action, retry grant, semantic conformance, fixture
  execution, substitution or substitute read.
- Every enumeration is navigation only; `repair` remains `NONE` and no retry is
  granted.
- The `UNKNOWN`/loss outcomes in the delivery/loss packs belong to
  `COMMERCE_LOSS_RECOVERY_INDEX_V1` and are not enumerated as refusals.
- No real funds, real PG/bank/KYC, public endpoints, Sui testnet/mainnet,
  secrets or production runtime were used.
- Hashes establish byte identity, not authenticity, durability, bank
  exactly-once, chain finality or legal compliance.
- Local checks do not establish exact-head hosted KTX/KIX CI, non-author review
  or production readiness.

## Remaining uncertainty and follow-up candidates

- The eight bound-pack error types stay `UNDETERMINED` until a pinned source
  states them; this index does not infer one.
- The retained-state read assignment is navigation only; whether each read is
  semantically sufficient for a consumer remains `HOLD_SEMANTIC` and
  `UNVERIFIED`.
- Hosted exact-head KTX/KIX CI and non-author review are supervisor gates and
  were not run by this builder session.
