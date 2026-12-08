# plan-plan-capital-frozen-claim-invariants — builder evidence

**Node:** `plan-plan-capital-frozen-claim-invariants` · **Date:** 2026-12-08 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit at session start:
  `067b860f9a3c93cd260275992766815b6120f9f7` (the worktree branch head
  matched `origin/main`).
- Node worktree branch: `agent/kix-plan-plan-capital-frozen-claim-invariants`.
- No implementation commit is created by the builder; the supervisor records
  the exact implementation/final head SHA after committing this worktree.
- The task document is the node plan supplied to the builder session. No
  `docs/tasks/` document, fixture, contract, companion index, SDK byte or
  policy value was edited. The two AGENTS.md §4 kernel blobs and the
  `reference/v0.3-rc1/**` tree were not touched.

## Deliverable

A stdlib-only regression over the 53 merged Capital companion families plus a
machine-readable family/section-to-assertion map:

- `reference/credit_advance_f04/capital_frozen_claim_invariant_support.py` —
  strict RFC 6901 resolver, recursive envelope walker, six evaluators,
  deterministic report and map builder. No network, no machine call, no
  fixture write, no import from the mock/FSM/existing tests.
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py` —
  37 `unittest` tests: map coverage, exact counts, six invariants, missing
  field handling, class B registry and negative controls.
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json` — the committed
  record: 53 packs, 6 assertions, per-section statuses, per-pack status
  histograms, exact counts, empty findings and class B registries.
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md` — human mirror with
  the family map, per-invariant counts and the one-page limitation note.
- `docs/README.md` — one indexing section linking the map, record, companion
  index and this evidence file.
- This validation record.

## Assertions and what a pass means

| ID | Assertion | Contract |
|---|---|---|
| C1 | `residual_unreserved == open_face - reserved_open`; non-bool ints `0..10**12` | F04 §7.12 |
| C2 | accepted reserve notes (offer amount of advances with a draw and no later close) equal `reserved_open` for a complete replayable journal | F04 §2, §7.12 |
| C3 | `snapshot_frozen` is true on claim-scope views; `DRAWN`/`CLOSED`/`DEFAULTED` advance views are frozen; pre-draw views are explicit skips | F04 §2, §7.11, §7.12 |
| C4 | `open_face` for one claim id is constant across a scenario's observations | F04 §7.9, §7.12 |
| C5 | every always-false flag present is `False` (21 names across F04 §1 and F01–F03 §1) | F04 §1, §7.9; F01–F03 §1 |
| C6 | shared-exposure reports count each distinct `claim_id` once under a caller-supplied `limit`, with consistent group sums | F04 §7.12 |

A pass says a published mock envelope satisfies the named relation at the
walked pointer. It does not establish durability, bank exactly-once, chain
finality, external `kix-capital` acceptance or production readiness.

## Exact counts

`packs=53 units_total=1058 units_checked=800 units_skipped=258 findings=0 class_b=0`

| Invariant | checked units | skipped units |
|---|---:|---:|
| C1 | 605 | 453 |
| C2 | 258 | 800 |
| C3 | 474 | 584 (495 missing field + 89 pre-draw) |
| C4 | 547 | 511 (495 missing field + 16 single snapshot) |
| C5 | 799 | 259 |
| C6 | 280 | 778 |

A unit is one published reference (entry `result_ref` or observation `ref`).
A missing field is an explicit `skipped_*` status; the test
`test_missing_field_is_never_a_pass` rejects any `checked` status in a pack
that does not carry the field.

## Changed paths

```
docs/README.md
docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json   (new)
docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md     (new)
reference/credit_advance_f04/capital_frozen_claim_invariant_support.py (new)
reference/credit_advance_f04/test_capital_frozen_claim_invariants.py   (new)
validation/2026-12-08-plan-capital-frozen-claim-invariants/README.md    (new)
```

No change under `docs/contracts/`, `reference/credit_advance_f04/fixtures/`,
`docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`, `runtime/`, `sdk/`,
`.github/`, `.aiops/`, `docs/tasks/` or `reference/v0.3-rc1/**`.

## Locked blobs (AGENTS.md §4)

Before: `runtime/crates/kix-kernel/src/lib.rs` =
`69564b166f0c27f9af5d8422f0a466b18d74c20f`;
`runtime/crates/kix-kernel/tests/quarantine_capacity.rs` =
`b607996c83a119c349f1cc90469ac1ba82764e20`.

After: both values unchanged (the new test recomputes both Git blob ids
without a subprocess and fails on any drift).

## Existing coverage first (AGENTS.md §7)

- **Sufficiently covered:** the companion index validator
  (`test_capital_companion_evidence_index.py`) already pins every fixture,
  scenario order and result reference; the F04 property suite
  (`test_credit_properties.py`) and settlement property suite
  (`test_settlement_properties.py`) already assert the machine invariants
  from which C1–C6 are read. The new suite reuses those artifacts read-only
  and cites rather than duplicates them.
- **Partially covered:** no existing artifact walks the published envelopes
  of all 53 families and asserts the frozen-claim/shared-exposure relations
  across them, and no artifact publishes exact checked/skipped envelope
  counts. This is the node gap.
- **Not covered:** the family/section-to-assertion map and its drift test.
  These are new; no fixture or contract changes were needed.

## Commands actually run and results

| Command | Result |
|---|---|
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_frozen_claim_invariants.py` | exit 0 — 37 tests OK |
| same, `-p test_capital_companion_evidence_index.py` | exit 0 — 54 tests OK |
| same, `-p test_credit_properties.py` | exit 0 — 22 tests OK |
| `python3 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03 -p test_settlement_properties.py` | exit 0 — 21 tests OK |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | exit 0 — 464 tests OK |
| `python3 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | exit 0 — 225 tests OK |
| `python3 scripts/check_docs_index.py` | exit 0 (after this record was linked) |
| `python3 scripts/check_docs_index.py --self-test` | exit 0 |
| `python3 scripts/check_ci_test_discovery.py` | exit 0 — `reference_suites=9 node_tests=8 modules=4 excluded=3`; `reference/credit_advance_f04 files=69` |
| `python3 scripts/check_ci_test_discovery.py --self-test` | exit 0 — 18 negative controls |
| `python3 scripts/check_class_b_index.py` (+ `--self-test`) | exit 0 — no row added; existing index unchanged |
| `python3 scripts/check_status_register.py` (+ `--self-test`) | exit 0 |
| `python3 scripts/check_evidence_map_rollup.py` (+ `--self-test`) | exit 0 |
| `python3 scripts/check_ci_checker_wiring.py` (+ `--self-test`) | exit 0 |
| Full `.github/workflows/protocol.yml` `Stdlib offline document checks` run block (73 invocations, extracted and executed as-is) | exit 0 |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `git hash-object runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |

No Rust source changed, so no `cargo test` or Clippy result is claimed for
this node; the locked-blob hashes are the substitute. The full workflow's
Rust, Sui, Node and ZK steps are not applicable to these paths. Local results
do not transfer to a later SHA; the exact-head KTX and KIX workflows remain
the supervisor/hosted gate.

## Deviations from the design plan

- **All published observation refs are walked**, not only
  `observations: shared_exposure`. The acceptance asks the map to name every
  field a pack actually contributes; many packs publish their claim, journal
  and flag fields only through observation refs (for example
  `capital_refund_evidence_gate`). The superset adds coverage without adding
  semantics: no observation unit violated C1–C6. Result refs remain first and
  observation units use `observations:<kind>` as planned.
- **`skipped_unfrozen_pre_draw` is an additional explicit status.** The plan's
  five-status list did not cover the legitimate pre-draw `snapshot_frozen:
  false` view. Recording it as `skipped_missing_field` would be misleading, so
  the extra status is explicit in the map and in the count table.
- **C4 is evaluated per scenario across units, not only inside one envelope.**
  A refund, distribution or acceptance checkpoint usually lives in a later
  envelope, so within-unit-only constancy would miss the objective. Grouping
  uses `scenario_id`/`case_id`; `capital_offer_distribution_cut` shows why:
  two independent cases reuse the `claim-1` label with different frozen faces,
  which is not one claim revalued.
- **C2 accepts a claim wrapped in a result envelope (`{"ok": {...}}`).**
  Several history snapshots carry `claim.ok`; unwrapping it reads the same
  published claim view rather than importing private machine state.

## Contract and characterization notes

- No contract-stated relation was violated. `findings` and
  `classBObservations` are empty. `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md`
  is therefore unchanged.
- Contract-undefined characterizations observed but not asserted: JSON
  strings under `canonical_state` are opaque and are not parsed, so packs whose
  only claim evidence lives inside such a string are counted skipped. This is
  recorded as a limitation, not a class B row, because no contract relation is
  being applied to the string content.
- Pre-draw advance views (including pre-draw `REJECTED`/`CANCELLED`) report
  `snapshot_frozen: false`. The walker records `skipped_unfrozen_pre_draw`
  rather than treating the value as a pass. This matches the F04 state
  machine, where a claim exists only after the first accepted note.
- C4 is scoped per scenario (`scenario_id`/`case_id`). `capital_offer_distribution_cut`
  reuses the claim label `claim-1` in two independent self-contained cases
  with a 100,000 and a 40,000 frozen face; grouping them as one claim would be
  a false positive, so the scenario boundary is honored and documented.
- No product limit, tolerance, netting rule, waterfall, legal debtor or new
  protocol command was chosen or supplied. Shared-exposure limits are the
  caller-supplied synthetic literals already in each report.

## Explicit non-claims

- Non-normative assertion map only; not a review, acceptance, grade, semantic
  qualification or exposure authorization.
- A pass does not establish durability, bank exactly-once, chain finality,
  accounting treatment, external `kix-capital` acceptance or production
  readiness.
- No real funds, real PG/bank/KYC calls, public endpoints, Sui
  testnet/mainnet, secrets, production runtime or storage engine is used.
- Product limits, tolerance, netting and waterfall remain `UNDETERMINED`
  with Astra; legal debtor identity and responsibility remain `UNDETERMINED`
  with User/legal; external Capital acceptance remains `UNVERIFIED`.
- Local checks do not establish hosted exact-head CI, independent A2 review or
  production readiness.

## Remaining uncertainty / follow-up candidates

- A future pack that publishes new field shapes (for example a non-mock
  settlement claim carrying `open_face`) needs a new authorized node; the
  walker would currently record it skipped, not guessed.
- Whether an opaque `canonical_state` string should ever be parsed as a
  published field is a contract/design decision for Astra and the companion
  index owner; this node does not do it.
- The class C/section aggregation ranks `checked` above any skip when a
  section has a mix. Exact per-unit status histograms are published in each
  pack's `status_counts`, so a mixed section is never hidden.
