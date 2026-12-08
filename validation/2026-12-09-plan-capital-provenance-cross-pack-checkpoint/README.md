# plan-capital-provenance-cross-pack-checkpoint — builder evidence

**Node:** `plan-capital-provenance-cross-pack-checkpoint` · **Date:** 2026-12-09 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit at session start:
  `c4cd0c640bfd270d7b3a775bcd1db4d239e4de90` (clean worktree branch head matched
  `origin/main`).
- Node worktree branch: `agent/kix-plan-capital-provenance-cross-pack-checkpoint`.
- This node has no `docs/tasks/` document and no issue; the task document is the
  node brief and design plan supplied to this builder session. No task issue or
  comment was created or edited.
- No implementation commit is created by the builder; the supervisor records the
  exact implementation and final head SHA after committing this worktree.
- **Session-start fetch note:** AGENTS.md §1 lists `git fetch origin main`; this
  session's supervisor rule forbids network and GitHub actions, so the local
  `origin/main` ref (`c4cd0c640bfd270d7b3a775bcd1db4d239e4de90`) was recorded
  directly without a network fetch.
- No `docs/tasks/` document, fixture, contract, companion index, C1–C8 file,
  `.aiops/` file or policy value was edited. The two AGENTS.md §4 kernel blobs and
  the `reference/v0.3-rc1/**` tree remain byte-identical.

## Deliverable

Integration step 3 (frozen claim snapshots, shared exposure): resolve the
documented cross-pack checkpoint predecessors that the merged I1–I5
exposure-mutation walker previously recorded as
`skipped_no_preceding_checkpoint`.

- `reference/credit_advance_f04/capital_exposure_mutation_provenance_support.py`
  — adds `CROSS_PACK_LINKS` (nine records covering every `checkpoint_ref` on the
  live companion index), `build_cross_pack_links`, `validate_cross_pack_link_pins`,
  `validate_linked_coverage`, linked transition evaluation, per-unit
  `linked_unit_resolutions`, `cross_pack_counts` and `link_problems`. Two named
  statuses are added: `skipped_link_target` (the unit is itself the documented
  predecessor target) and `skipped_linked_predecessor_mismatch` (the target
  resolved but carries no sample for the unit's `advance_id`/`claim_id`).
- `scripts/check_capital_exposure_mutation_provenance.py` — plain mode now
  validates the link table against the companion index, re-hashes every linked
  source and target file (sha256 + git blob), and requires zero linked-pack
  `skipped_no_preceding_checkpoint` plus a pointer/reason for every retained
  linked unit. `--self-test` grows from 9 to 15 controls (swapped pointer,
  target pin mismatch, undocumented `checkpoint_ref`, file pin mismatch, linked
  coverage, retained resolution without pointer/reason).
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
  — 44 tests (was 33); new `CrossPackLinkTests` cover table/index agreement, live
  byte pins, no residual no-preceding checkpoint, per-unit resolutions, named
  target units, count reconciliation, swapped-pointer detection, unpinned target
  rejection, retained-resolution labelling, and a synthetic linked-predecessor
  control proving a matching target is checked and a mutated target is detected.
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json` and `.md` —
  regenerated record and deterministic human mirror, schema
  `kix-capital-exposure-mutation-provenance-map/2`.
- `docs/README.md` — one revision bullet under the existing I1–I5 section.
- This validation record.

## Changed paths

- `reference/credit_advance_f04/capital_exposure_mutation_provenance_support.py` (modified)
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py` (modified)
- `scripts/check_capital_exposure_mutation_provenance.py` (modified)
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json` (regenerated)
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md` (regenerated)
- `docs/README.md` (one revision bullet)
- `validation/2026-12-09-plan-capital-provenance-cross-pack-checkpoint/README.md` (new)

No other path is modified or untracked.

## Cross-pack links (9) and outcome

| # | Source pack / case | Target path / pointer | Step class | Linked units | Outcome |
|---:|---|---|---|---:|---|
| 1 | `capital_draw_restore_checkpoints` / `capture` | `capital_later_statement_vectors_v1.json` `/scenarios/0/setup_results/2/result/ok/settlement` | observation / restore_checks | 1 | missing-field error unit; retained with pointer |
| 2 | `capital_draw_restore_checkpoints` / `commit` | `capital_later_statement_vectors_v1.json` `/scenarios/0/setup_results/3/result/ok/settlement` | observation / restore_checks | 1 | target settlement carries no F04 exposure sample; `skipped_linked_predecessor_mismatch` |
| 3 | `capital_draw_restore_checkpoints` / `statement-later` | `capital_later_statement_vectors_v1.json` `/scenarios/0/history/2/result/ok/settlement` | observation / restore_checks | 1 | same as #2 |
| 4 | `capital_overlapping_line_refunds` / `overlap_refused` | `capital_discounted_line_refund_vectors_v1.json` `/cases/4/expected_result/ok` | observation / refund_lines | 6 | entry already checked in-fixture (`before`→`after`); observations consumed/partial; pins validated |
| 5 | `capital_overlapping_line_refunds` / `line_b_bound` | same as #4 | observation / refund_lines | 6 | same as #4 |
| 6 | `capital_refund_by_asset_group` / `token_refund_refused` | `capital_asset_claim_isolation_vectors_v1.json` `/cases/0/expected_result/ok` | observation / refund_lines | 6 | same as #4 |
| 7 | `capital_refund_by_asset_group` / `krw_refund_bound` | same as #6 | observation / refund_lines | 6 | same as #4 |
| 8 | `capital_frozen_face_after_close` / `original_commit_face` | same pack `/after_close` | credit_mutation / draw | 4 | advance id differs from target (`adv-original_commit_face` vs `adv-1`) → mismatch; claim matched but a draw is not an observation → `skipped_no_observation_pair` |
| 9 | `capital_frozen_face_after_close` / `later_distribution_face` | same pack `/after_close` | credit_non_mutation / draw | 4 | same predecessor; case 1 post-state carried by `cases/1/after/*` observations |

Every source and target file is byte-pinned in the record by sha256 and git blob.
The `after_close/credit/claim` and `after_close/shared_exposure` units are the
documented target itself and are retained as `skipped_link_target`.

## Exact counts (derived from the committed record)

`Counts: units_total=1075 units_checked=292 units_skipped=783 findings=0 class_b=0 packs=55`

`Cross-pack: links=9 packs=4 linked_units_total=37 linked_units_checked=4
linked_units_retained_skip=33 link_target_units=2`

| Invariant | checked | missing_field | missing_id | no_preceding | no_obs_pair | unclassified | duplicate | link_target | link_mismatch | class_b |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| I1 | 290 | 460 | 0 | 69 | 0 | 0 | 250 | 2 | 4 | 0 |
| I2 | 290 | 460 | 0 | 69 | 0 | 0 | 250 | 2 | 4 | 0 |
| I3 | 84 | 460 | 0 | 69 | 206 | 0 | 250 | 2 | 4 | 0 |
| I4 | 86 | 479 | 0 | 89 | 154 | 0 | 263 | 2 | 2 | 0 |
| I5 | 292 | 383 | 0 | 91 | 25 | 0 | 278 | 2 | 4 | 0 |

The four linked packs retain **zero** `skipped_no_preceding_checkpoint` on all
five invariants. The 69/69/69/89/91 no-preceding rows that remain belong to
non-linked packs and keep their existing owners.

Linked-pack unit counts: `capital_draw_restore_checkpoints` 3 (0 checked),
`capital_overlapping_line_refunds` 12 (2 checked),
`capital_refund_by_asset_group` 12 (2 checked),
`capital_frozen_face_after_close` 10 (0 checked).

## Existing coverage mapping and new evidence

| Requirement | Existing coverage | Classification | New evidence |
|---|---|---|---|
| I1–I5 walker over 55 companion families | merged I1–I5 test module / checker / map | partially covered | cross-pack link-aware evaluation added |
| Predecessor pointer in another pinned pack | none (recorded as `skipped_no_preceding_checkpoint`) | not covered | `CROSS_PACK_LINKS` + linked evaluation |
| Both link endpoints byte-pinned | none | not covered | sha256 + git-blob pins on source and target; plain checker re-hashes |
| Swapped pointer negative control | none | not covered | self-test control 10 and `test_swapped_checkpoint_pointer_is_detected` |
| Every linked unit labelled | none | not covered | `linked_unit_resolutions` + `validate_linked_coverage` |
| Fixtures/index/contracts/v0.3-rc1 untouched | repository pin tests | sufficiently covered | `git diff --name-only` check in this record |

No fixture, vector, index entry, contract, read, command or policy value changed.

## Commands actually run and actual results

| Command | Result |
|---|---|
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_exposure_mutation_provenance.py'` | exit 0; `Ran 44 tests`; `OK` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_frozen_claim_invariants.py'` | exit 0; `Ran 55 tests`; `OK` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | exit 0; `Ran 539 tests in 247.720s`; `OK` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_capital_exposure_mutation_provenance.py` | exit 0; `ok: packs=55 units_total=1075 units_checked=292 units_skipped=783 findings=0 class_b=0` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/check_capital_exposure_mutation_provenance.py --self-test` | exit 0; `self-test: pass (15 negative controls)` |
| `python3 -B scripts/check_docs_index.py` | exit 0; `scanned=600 indexed=565 allowlisted=35` |
| `python3 -B scripts/check_docs_index.py --self-test` | exit 0; `self-test: pass` |
| `python3 -B scripts/check_status_register.py` | exit 0; `paths=584 ev_ids=15 original32=32` |
| `python3 -B scripts/check_status_register.py --self-test` | exit 0; `self-test: pass` |
| `python3 -B scripts/check_evidence_map_rollup.py` | exit 0; `contracts=25; textual index only` |
| `python3 -B scripts/check_evidence_map_rollup.py --self-test` | exit 0; `self-test: pass (16 negative controls)` |
| `python3 -B scripts/check_ci_checker_wiring.py` | exit 0; `scripts=43 plain=42 self_test=43 self_test_only=1 docs=25 citations=153` |
| `python3 -B scripts/check_ci_checker_wiring.py --self-test` | exit 0; `self-test: pass (13 negative controls)` |
| `python3 -B scripts/check_class_b_index.py` | exit 0; `rows=219 sources=74 symbols=48; textual index only` |
| `python3 -B scripts/check_class_b_index.py --self-test` | exit 0; `self-test: pass (20 negative controls)` |
| `python3 -B scripts/check_ci_test_discovery.py` | exit 0; `reference_suites=9 node_tests=8 modules=4 excluded=3` |
| `python3 -B scripts/check_ci_test_discovery.py --self-test` | exit 0; `self-test: pass (18 negative controls)` |
| `git show HEAD:<path> \| git hash-object --stdin` and `git hash-object <path>` for both locked kernel files | before (committed base) and after (worktree) both `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`; both match AGENTS.md §4 |
| `git diff --name-only -- reference/credit_advance_f04/fixtures docs/contracts docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json reference/v0.3-rc1` | empty output; exit 0 |

Hosted exact-head KTX/KIX CI is **not** claimed: the builder does not commit,
push or open a PR. The supervisor owns those actions and the exact-head run IDs.

## Contract status

- **Contract violations found:** none. The linked evaluations produced zero
  findings; no relation was suppressed or reclassified to green.
- **Contract-undefined characterizations found:** none added. The two new
  statuses are coverage labels, not new semantics. Class B observations remain
  empty and `docs/status/CLASS_B_CHARACTERIZATION_INDEX.md` is unchanged.
- **Design deviations (repo proved the plan incomplete):**
  - The plan expected the draw-restore target settlement nodes to supply the
    predecessor exposure. They do not carry F04 exposure fields, so the two
    committed/statement-later units are retained as
    `skipped_linked_predecessor_mismatch` with the pointer instead of being
    force-checked.
  - Packs `capital_overlapping_line_refunds` and
    `capital_refund_by_asset_group` already check their entries through the
    in-fixture `before`→`after` transition, so no unit there was
    `skipped_no_preceding_checkpoint`; the links are documented and byte-pinned
    but no transition was re-run from the cross-pack target.
  - `capital_frozen_face_after_close` advances use different ids
    (`adv-original_commit_face`/`adv-later_distribution_face` vs the target's
    `adv-1`), so advance invariants are mismatch; the matched claim is a draw,
    not an observation, so I3/I4 remain `skipped_no_observation_pair`.

## Explicit non-claims

- A linked check proves only that the published mock predecessor and successor
  satisfy I1–I5 at the named pointers. It does not prove replay, durability,
  chain finality, bank exactly-once, external `kix-capital` acceptance or
  production readiness.
- No real funds, PG/bank/KYC call, public endpoint, Sui testnet/mainnet, storage
  engine or production runtime is used.
- Product limits, tolerance, netting, legal responsibility and external Capital
  acceptance remain `UNDETERMINED`/`UNVERIFIED` with their existing owners.
- The builder does not claim exact-head CI, non-author review or merge
  readiness; those remain supervisor/CI gates.
