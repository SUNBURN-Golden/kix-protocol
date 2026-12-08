# plan-capital-exposure-mutation-provenance — builder evidence

**Node:** `plan-capital-exposure-mutation-provenance` · **Date:** 2026-12-08 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit at session start:
  `c0e301de6beac9f6b57c9d1c64a2493232419d78` (worktree branch head matched
  `origin/main`).
- Node worktree branch: `agent/kix-plan-capital-exposure-mutation-provenance`.
- No implementation commit is created by the builder; the supervisor records
  the exact implementation and final head SHA after committing this worktree.
- **Base delta (pack count 53 vs 54):** the node brief references "53 merged
  Capital companion families" and `packs=53`, written before PR #656
  (`c0e301de6beac9f6b57c9d1c64a2493232419d78`) merged the 54th companion pack
  (`capital_shared_exposure_reconcile_completeness`) onto `main`. Following
  the design plan and AGENTS.md §3/§8, the walker derives the pack count from
  `len(index['packs'])` and publishes the live count (`packs=54`,
  `units_total=1074`) rather than dropping a merged family to fabricate `53`.
- **Session-start fetch note:** AGENTS.md §1 lists `git fetch origin main`;
  this session's supervisor rule forbids network and GitHub actions, so the
  local `origin/main` ref (`c0e301de6beac9f6b57c9d1c64a2493232419d78`) was
  recorded directly without a network fetch.
- No `docs/tasks/` document, fixture, contract, companion index, C1–C8 file,
  SDK byte, `.aiops/` file or policy value was edited. The two AGENTS.md §4
  kernel blobs and the `reference/v0.3-rc1/**` tree were not touched.

## Deliverable

A stdlib-only, non-normative cross-pack exposure-mutation provenance walker
with invariant IDs **I1–I5** (separate from the merged C1–C8 frozen-claim
walker) over all 54 merged Capital companion families:

- `reference/credit_advance_f04/capital_exposure_mutation_provenance_support.py`
  — timeline joiner, JSON-in-place `canonical_state` decoder, historical
  duplicate-receipt filter (F04 §7.3), frozen step/observation classifier,
  I1–I5 evaluators, deterministic report/map builder and Markdown renderer.
  Reuses read-only helpers (`resolve`, `iter_nodes`, `load_index`,
  `load_documents`, `git_blob_sha`, `unit_refs`) from
  `capital_frozen_claim_invariant_support` without re-running C1–C8.
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
  — 33 `unittest` tests covering I1–I5 disjointness from C1–C8, exact pack
  order and counts reconciliation, per-unit skip labelling, class B record
  schema validation, JSON/Markdown consistency, `canonical_state` decoding,
  historical duplicate-receipt exclusion, unclassified/missing-field/missing-ID
  skips, and detached-view corruption controls across all five invariants.
- `scripts/check_capital_exposure_mutation_provenance.py` — stdlib CLI checker
  (plain mode recomputes and verifies pins + JSON/Markdown parity + zero
  findings; `--self-test` executes 9 synthetic negative controls plus a
  temporary-directory round-trip).
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json` — committed
  machine-readable record (`54` packs, `1074` units, `291` checked, `783`
  skipped, `0` findings, `0` class B observations, `4333` explicit
  `skipped_units` records).
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md` — human mirror
  rendered deterministically from the same JSON record.
- `.github/workflows/protocol.yml` — two lines added in the `Stdlib offline
  document checks` run block running
  `scripts/check_capital_exposure_mutation_provenance.py` plain and with
  `--self-test` beside `check_capital_fact_binding_matrix.py`.
- `docs/README.md` — one index section linking the map, record, checker,
  companion index and this validation record.
- This validation record.

## Assertions (I1–I5) and what a pass means

| ID | Assertion | Contract |
|---|---|---|
| I1 | `outstanding_exposure` changes only across an accepted, non-duplicate `draw`, `repay` or `close` step in the same scenario; non-bool ints `0..10**12` | `CREDIT_ADVANCE_F04.md` §7.1, §7.2, §7.9 |
| I2 | `repaid_exposure` is monotone non-decreasing and increases only on an accepted, non-duplicate `repay` step; non-bool ints `0..10**12` | `CREDIT_ADVANCE_F04.md` §7.1, §7.2, §7.9 |
| I3 | Refund acceptance/movement, payout/effect, distribution and reconcile/restore observations leave `outstanding_exposure` and `repaid_exposure` equal to the preceding checkpoint | `CREDIT_ADVANCE_F04.md` §7.9, §7.11, §7.12; `SETTLEMENT_DISTRIBUTION_F01_F03.md` §4–§5, §9.2 |
| I4 | Those observations leave frozen `open_face` and `reserved_open` equal to the preceding checkpoint | `CREDIT_ADVANCE_F04.md` §7.9, §7.11, §7.12; `SETTLEMENT_DISTRIBUTION_F01_F03.md` §4–§5, §9.2 |
| I5 | A unit missing a required field, identifier, preceding checkpoint, observation pair or explicit step classification is explicitly skipped and never counted as a pass | `AGENTS.md` §7, §8 |

## Exact counts (derived from the committed record)

`Counts: units_total=1074 units_checked=291 units_skipped=783 findings=0 class_b=0 packs=54`

| Invariant | checked | skipped_missing_field | skipped_missing_identifier | skipped_no_preceding_checkpoint | skipped_no_observation_pair | skipped_unclassified_step | skipped_duplicate_checkpoint | class_b_undefined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I1 | 289 | 462 | 0 | 73 | 0 | 0 | 250 | 0 |
| I2 | 289 | 462 | 0 | 73 | 0 | 0 | 250 | 0 |
| I3 | 83 | 462 | 0 | 73 | 206 | 0 | 250 | 0 |
| I4 | 85 | 479 | 0 | 97 | 150 | 0 | 263 | 0 |
| I5 | 291 | 383 | 0 | 99 | 23 | 0 | 278 | 0 |

Every skipped `(unit, invariant)` entry (`4333` total) is recorded in
`skipped_units` of `CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json` with
`pack_id`, `ref`, `invariant`, and explicit `status`.

## Changed paths

```
.github/workflows/protocol.yml
docs/README.md
docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json                (new)
docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md                  (new)
reference/credit_advance_f04/capital_exposure_mutation_provenance_support.py (new)
reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py   (new)
scripts/check_capital_exposure_mutation_provenance.py                       (new)
validation/2026-12-08-plan-capital-exposure-mutation-provenance/README.md   (new)
```

No change under `reference/credit_advance_f04/fixtures/`, `docs/contracts/`,
`docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`,
`docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.*`,
`docs/status/CLASS_B_CHARACTERIZATION_INDEX.md`,
`reference/credit_advance_f04/capital_frozen_claim_invariant_support.py`,
`reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`,
`runtime/`, `sdk/`, `.aiops/`, `docs/tasks/` or `reference/v0.3-rc1/**`.

## Locked blobs (AGENTS.md §4)

Before and after:
- `runtime/crates/kix-kernel/src/lib.rs` =
  `69564b166f0c27f9af5d8422f0a466b18d74c20f`
- `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` =
  `b607996c83a119c349f1cc90469ac1ba82764e20`

## Existing coverage first (AGENTS.md §7)

- **Sufficiently covered:** `test_capital_frozen_claim_invariants.py` covers
  static frozen-claim and shared-exposure invariants C1–C8;
  `test_capital_companion_evidence_index.py` pins all 54 companion fixtures
  and replays; `test_credit_properties.py` and `test_settlement_properties.py`
  cover individual state-machine invariants. This node reuses the companion
  index and read-only support helpers without duplicating C1–C8.
- **Partially covered:** C4 checked constant `open_face` per claim within a
  scenario, and individual companion tests asserted exposure preservation in
  single packs, but no cross-pack walker verified consecutive checkpoint
  transition provenance for `outstanding_exposure`, monotone
  `repaid_exposure`, and observation non-mutation of `(outstanding_exposure,
  repaid_exposure, open_face, reserved_open)` across all merged companion
  families.
- **Not covered:** cross-pack I1–I5 timeline provenance, historical
  duplicate-receipt exclusion across packs, per-unit explicit skip ledger
  (`skipped_units`), CI-wired provenance checker, and detached-view corruption
  controls across I1–I5 including encoded `canonical_state`. Each new test and
  self-test control directly addresses one of these gaps.

## Commands actually run and results

| Command | Result |
|---|---|
| `git rev-parse HEAD && git rev-parse origin/main` | both `c0e301de6beac9f6b57c9d1c64a2493232419d78` |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` (before & after) | `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B reference/credit_advance_f04/capital_exposure_mutation_provenance_support.py` | exit 0 — generated JSON record and Markdown mirror |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_exposure_mutation_provenance.py' -v` | exit 0 — 33 tests OK (0.438s) |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_frozen_claim_invariants.py'` | exit 0 — 54 tests OK (7.148s) |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | exit 0 — 520 tests OK (211.832s) |
| `python3 -B scripts/check_capital_exposure_mutation_provenance.py` | exit 0 — `packs=54 units_total=1074 units_checked=291 units_skipped=783 findings=0 class_b=0` |
| `python3 -B scripts/check_capital_exposure_mutation_provenance.py --self-test` | exit 0 — `self-test: pass (9 negative controls)` |
| `python3 -B scripts/check_ci_checker_wiring.py` (+ `--self-test`) | exit 0 — `scripts=43 plain=42 self_test=43 self_test_only=1 docs=25 citations=153`; 13 negative controls pass |
| `python3 -B scripts/check_class_b_index.py` (+ `--self-test`) | exit 0 — `rows=219 sources=74 symbols=48`; 20 negative controls pass |
| `python3 -B scripts/check_ci_test_discovery.py` (+ `--self-test`) | exit 0 — `reference/credit_advance_f04 files=71`, `reference_suites=9 node_tests=8 modules=4 excluded=3`; 18 negative controls pass |
| `python3 -B scripts/check_docs_index.py` (+ `--self-test`) | exit 0 — `docs index ok: scanned=598 indexed=563 allowlisted=35`; self-test pass |
| Full `.github/workflows/protocol.yml` `Stdlib offline document checks` run block (81 commands) | exit 0 — all 81 commands passed |
| Protected-path `git diff --name-only` guard | empty (no changes to fixtures, contracts, companion index, C1–C8 files, SDK, `reference/v0.3-rc1`, `.aiops`, `docs/tasks`) |

No Rust source changed, so the KTX workflow local equivalent is the locked-blob
check. Local verification does not substitute for hosted exact-head KTX and KIX
CI runs.

## Deviations from the design plan

- **Live pack count `54` instead of brief's `53`:** as directed by the design
  plan §1/§6, the walker derives `len(index['packs'])` (`54`, including PR
  #656's `capital_shared_exposure_reconcile_completeness`) and records the
  base delta here rather than dropping a merged pack.
- **No `CB-220` row in `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md`:** per
  the design plan §2 ("Conditional: add one row only if the live walk records
  a class B observation"), the live walk over all 54 packs recorded `0` class
  B observations, so `CLASS_B_CHARACTERIZATION_INDEX.md` stays untouched while
  the `ClassBObservation` schema (`date`, `pack_id`, `ref`, `node_pointer`,
  `contract_clause`, `owner`, `detail`) is implemented and covered by both
  unit tests and `--self-test`.
- **Per-invariant `skipped_duplicate_checkpoint` scoping:** on consumed
  observation units (such as `credit_claim` or `shared_exposure` that carry
  only `open_face`/`reserved_open`), `skipped_duplicate_checkpoint` is
  recorded only on invariants whose required fields the unit actually carries,
  while invariants lacking their required fields stay `skipped_missing_field`.
- **Skip-ranking order for family cells and I5 summaries:**
  `skipped_no_observation_pair` / `skipped_no_preceding_checkpoint` /
  `skipped_missing_identifier` rank above `skipped_duplicate_checkpoint` so
  single-checkpoint families display `skip:no-prev` and non-observation
  timelines display `skip:no-obs` rather than masking the primary skip reason
  with child-observation deduplication.
- **No `git fetch origin main`:** skipped per the session's offline/no-network
  supervisor rule; local `origin/main` SHA was recorded instead.

## Contract violations and class B characterizations

- **Class C contract violations:** none (`findings=0`).
- **Class B characterizations:** none added (`class_b=0`). Existing class B
  entries (including `CB-219` on `capital_shared_exposure_reconcile_completeness`
  reconciliation freshness/completeness) remain unchanged with their existing
  owners.

## Explicit non-claims

- Non-normative assertion map only; not a review, acceptance, grade, semantic
  qualification or exposure authorization.
- A pass says only that the published mock envelopes satisfy I1–I5 at the
  walked pointers; it does not establish durability, bank exactly-once, chain
  finality, accounting or legal treatment, external `kix-capital` acceptance
  or production readiness.
- No real funds, real PG/bank/KYC call, public endpoint, Sui testnet/mainnet,
  storage engine, new protocol command or production runtime is used.
- Product limits, tolerance, netting and waterfall remain `UNDETERMINED` with
  Astra; legal debtor identity and responsibility remain `UNDETERMINED` with
  User/legal; external `kix-capital` acceptance remains `UNVERIFIED`.
- Local runs do not establish hosted exact-head KTX/KIX CI or independent A2
  review.

## Remaining uncertainty and follow-up candidates

- Single-checkpoint comparison families whose predecessor state resides in a
  different pack via `checkpoint_ref` are explicitly recorded as
  `skipped_no_preceding_checkpoint` within their pack rather than joined
  across pack boundaries; cross-pack `checkpoint_ref` linking could be a
  future authorized follow-up if needed.
- Any future companion pack introducing new step or observation tokens outside
  the frozen classification sets will surface explicitly as
  `skipped_unclassified_step` (never silently passed) until explicitly
  classified in an authorized follow-up.
