# plan-capital-frozen-claim-invariant-skip-clos — builder evidence

**Node:** `plan-capital-frozen-claim-invariant-skip-clos` · **Date:** 2026-12-08 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit at session start:
  `a18dd8218398d98366c1372d6eb2ee96636d8eb4` (the worktree branch head
  matched `origin/main`).
- Node worktree branch: `agent/kix-plan-capital-frozen-claim-invariant-skip-clos`.
- Node dependency `plan-plan-capital-frozen-claim-invariants` is the merged map
  this node extends; the map keeps its `task` field and bumps only
  `record_schema_version` to `kix-capital-frozen-claim-invariants-map/2`.
- No implementation commit is created by the builder; the supervisor records
  the exact implementation/final head SHA after committing this worktree.
- The task document is the node plan supplied to the builder session. No
  `docs/tasks/` document, fixture, contract, companion index, SDK byte or
  policy value was edited. The two AGENTS.md §4 kernel blobs and the
  `reference/v0.3-rc1/**` tree were not touched.
- AGENTS.md §1 asks for `git fetch origin main`. The supervisor rule for this
  session forbids network/GitHub actions, so no fetch was run; the local
  `origin/main` ref was recorded instead. This is the only process deviation.

## Deliverable

The merged Capital frozen-claim walker no longer treats JSON-encoded
`canonical_state` strings as opaque:

- `reference/credit_advance_f04/capital_frozen_claim_invariant_support.py` —
  `iter_nodes` decodes a `canonical_state` string that parses to an object or
  array and walks it in place under a `/canonical_state` pointer segment (a
  parse failure or a depth beyond `MAX_CANONICAL_DEPTH` stays opaque and is
  never a pass). Two shape-gated assertions were added: **C7** settlement
  obligation arithmetic (F04 §2) and **C8** settlement-variance relation
  (F04 §7.11). The `capital_refusal` pack's published `arguments_ref`
  snapshots are folded into the same unit; a refusal whose expected code is
  `VIEW_INVALID` or `VIEW_NOT_FROZEN` is recorded as
  `skipped_expected_negative_input`. The module also renders the human map
  from the same record, so the Markdown and JSON cannot drift independently.
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py` —
  54 `unittest` tests: exact counts, eight invariants, C7/C8 positive and
  negative controls, an embedded-`canonical_state` corruption control, the
  five target families, named skip statuses, and Markdown/JSON consistency.
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json` — regenerated
  record (8 assertions, per-section statuses, per-pack histograms, exact
  counts, empty findings and class B registries).
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md` — regenerated human
  map (Counts line, assertion table, per-invariant table, 53-family table and
  the limitation note).
- `docs/README.md` — one index section linking the updated map, record and
  this validation record.
- This validation record.

## Assertions and what a pass means

| ID | Assertion | Contract |
|---|---|---|
| C1 | `residual_unreserved == open_face - reserved_open`; non-bool ints `0..10**12` | F04 §7.12 |
| C2 | accepted reserve notes equal `reserved_open` for a complete replayable journal | F04 §2, §7.12 |
| C3 | `snapshot_frozen` is true on claim-scope views; `DRAWN`/`CLOSED`/`DEFAULTED` advance views are frozen; pre-draw views are explicit skips | F04 §2, §7.11, §7.12 |
| C4 | `open_face` for one claim id is constant across a scenario's observations | F04 §7.9, §7.12 |
| C5 | every always-false flag present is `False` (21 names) | F04 §1, §7.9; F01–F03 §1 |
| C6 | shared-exposure reports count each distinct `claim_id` once under a caller-supplied `limit`, with consistent group sums | F04 §7.12 |
| C7 | each obligation line satisfies `outstanding == face - distributed - cancelled_unpaid`, each amount is a non-bool int in `0..10**12`, and obligation `face` sums to `gross` when both are carried | F04 §2 (mirrored by F01–F03 §4–§5) |
| C8 | `variance == settlement_outstanding - credit_open_face`, `within_tolerance == (abs(variance) <= tolerance)`, sign label, `SETTLEMENT_VARIANCE_NOT_BOUND` mapping and read-only flags as stated | F04 §7.11 |

A pass says a published mock envelope satisfies the named relation at the
walked pointer. It does not establish durability, bank exactly-once, chain
finality, external `kix-capital` acceptance or production readiness. No
netting, waterfall, tolerance or product limit value was chosen.

## Exact counts (derived from the regenerated record)

`packs=53 units_total=1058 units_checked=834 units_skipped=224 findings=0 class_b=0`

| Invariant | checked | skipped_missing_field | skipped_expected_negative_input | skipped_no_complete_note_journal | skipped_unfrozen_pre_draw | skipped_single_snapshot | class_b_undefined |
|---|---:|---:|---:|---:|---:|---:|---:|
| C1 | 628 | 402 | 28 | 0 | 0 | 0 | 0 |
| C2 | 258 | 800 | 0 | 0 | 0 | 0 | 0 |
| C3 | 497 | 444 | 28 | 0 | 89 | 0 | 0 |
| C4 | 547 | 495 | 0 | 0 | 0 | 16 | 0 |
| C5 | 822 | 208 | 28 | 0 | 0 | 0 | 0 |
| C6 | 280 | 778 | 0 | 0 | 0 | 0 | 0 |
| C7 | 443 | 587 | 28 | 0 | 0 | 0 | 0 |
| C8 | 69 | 961 | 28 | 0 | 0 | 0 | 0 |

A unit is one published reference (entry `result_ref` or observation `ref`).
Targeted refusal arguments are folded into the same unit, so `units_total`
stays 1058. A missing field is an explicit `skipped_*` status; the tests
`test_missing_field_is_never_a_pass`, `test_every_skipped_unit_has_named_status`
and `test_expected_negative_input_is_skipped_not_passed` reject any skip that
is counted as a pass.

## Five previously zero target families

| Family | Units | Checked | Skipped | Checked invariant(s) |
|---|---:|---:|---:|---|
| `capital_refusal` | 51 | 23 | 28 | C1/C3/C5 over published arguments (23); C7 on the 11 obligation-bearing arguments; 28 expected-negative inputs skipped |
| `capital_payee_order_recovery` | 2 | 2 | 0 | C7 (2) |
| `capital_offsetting_claim_gaps` | 2 | 2 | 0 | C8 (2) |
| `capital_commerce_refund_checkpoints` | 3 | 3 | 0 | C8 (3) |
| `capital_resale_distribution_checkpoints` | 3 | 2 | 1 | C8 (2); the mock ownership-transfer case carries no variance view |

Every remaining skip names a specific status. `skipped_expected_negative_input`
means the published expected error (`VIEW_INVALID`/`VIEW_NOT_FROZEN`) declares
the supplied view invalid or unfrozen; it is never a pass.

## Changed paths

```
docs/README.md
docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json   (regenerated)
docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md     (regenerated)
reference/credit_advance_f04/capital_frozen_claim_invariant_support.py (extended)
reference/credit_advance_f04/test_capital_frozen_claim_invariants.py   (extended)
validation/2026-12-08-plan-capital-frozen-claim-invariant-skip-closure/README.md (new)
```

No change under `reference/credit_advance_f04/fixtures/`, `docs/contracts/`,
`docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`, `runtime/`, `sdk/`,
`.github/`, `.aiops/`, `docs/tasks/` or `reference/v0.3-rc1/**`.
`git diff --name-only` over those frozen paths is empty.

## Locked blobs (AGENTS.md §4)

Before and after:
`runtime/crates/kix-kernel/src/lib.rs` =
`69564b166f0c27f9af5d8422f0a466b18d74c20f`;
`runtime/crates/kix-kernel/tests/quarantine_capacity.rs` =
`b607996c83a119c349f1cc90469ac1ba82764e20`.

## Existing coverage first (AGENTS.md §7)

- **Sufficiently covered:** `test_capital_companion_evidence_index.py` pins
  every fixture and result reference; `test_settlement_variance_contract.py`
  covers the §7.11 behaviour; `test_shared_exposure_contract.py` covers §7.12;
  the F04 property suites assert the machine arithmetic. This node cites and
  reuses those artifacts read-only.
- **Partially covered:** the merged walker already asserted C1–C6 over
  published envelopes, but it treated `canonical_state` strings as opaque and
  five companion families contributed zero checked units because their only
  readable shapes were obligation/variance views.
- **Not covered:** C7, C8, `canonical_state` decoding, the expected-negative
  refusal status, and machine-enforced Markdown/JSON consistency. These are
  the node gap; each new test addresses one of these gaps.

## Commands actually run and results

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD` | both `a18dd8218398d98366c1372d6eb2ee96636d8eb4` |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b1…` and `b607996…` (match §4) |
| `python3 -B -m unittest … -p test_capital_frozen_claim_invariants.py` (baseline before edits) | exit 0 — 37 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B reference/credit_advance_f04/capital_frozen_claim_invariant_support.py` | exit 0 — wrote the JSON record and human map |
| `python3 -B -m unittest … -p test_capital_frozen_claim_invariants.py` (after edits) | exit 0 — 54 tests OK |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | exit 0 — 481 tests OK (184.980 s, final state) |
| `python3 -B -m unittest … -p test_capital_companion_evidence_index.py` | exit 0 — 54 tests OK (149.495 s) |
| `python3 -B -m unittest … -p test_settlement_variance_contract.py` | exit 0 — 15 tests OK |
| `python3 scripts/check_capital_fact_binding_matrix.py` and `--self-test` | exit 0 — matrix ok; self-test pass (14 negative controls) |
| `python3 scripts/check_docs_index.py` and `--self-test` | exit 0 — docs index ok; self-test pass |
| `python3 scripts/check_class_b_index.py` and `--self-test` | exit 0 — class B index ok; self-test pass (20 negative controls) |
| `python3 scripts/check_evidence_map_rollup.py` and `--self-test` | exit 0 — roll-up ok; self-test pass (16 negative controls) |
| `python3 scripts/check_ci_checker_wiring.py` and `--self-test` | exit 0 — wiring ok; self-test pass (13 negative controls) |
| `python3 scripts/check_ci_test_discovery.py` and `--self-test` | exit 0 — discovery ok; self-test pass (18 negative controls) |
| `python3 scripts/check_status_register.py` and `--self-test` | exit 0 — register ok; self-test pass |
| authoritative `protocol.yml` "Stdlib offline document checks" run block (75 commands) | exit 0 — full block pass |
| `python3 scripts/verify_runtime_architecture.py && python3 scripts/test_runtime_architecture.py` | exit 0 — architecture OK; 7 tests OK |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | exit 0 |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | exit 0 |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | exit 0 |
| `git diff --name-only -- reference/credit_advance_f04/fixtures docs/contracts docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json reference/v0.3-rc1 .aiops docs/tasks .github` | empty |

## Contract findings and remaining uncertainty

- **Class C contract violations:** none. The walk over the decoded
  `canonical_state` nodes and the new C7/C8 assertions reports `findings=[]`.
- **Class B undefined shapes:** none added. The only carried obligation list
  without the four arithmetic fields is the two-line `outstanding`/`payee`
  resale distribution list; C7 leaves it `skipped_missing_field` rather than
  inferring a face, and C8 reads its sibling observation. The class B registry
  is empty, so `CLASS_B_CHARACTERIZATION_INDEX.md` gains no row.
- **Remaining uncertainty:** C8 uses the published
  `observable.credit_open_face` / `observable.settlement_outstanding` names as
  the §7.11 input sums; the contract defines the formula over the settlement
  lines and the credit `open_face`, and no other carried shape was needed. No
  tolerance, netting, waterfall or product limit value is chosen. A pass does
  not establish durability, bank exactly-once, chain finality, external
  `kix-capital` acceptance or production readiness. Non-author exact-head
  review and the exact-head KTX/KIX CI runs remain separate delivery gates.
