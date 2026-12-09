# Validation — plan-commerce-journey-read-coverage-matrix

> **Non-normative builder validation record, not an Astra review, an independent A2 audit, an acceptance, or a merge authorization.**

## 1. Identity and task basis

| Item | Value |
|---|---|
| Task ID / node | `plan-commerce-journey-read-coverage-matrix` (loop-proposed node, not in `.aiops/program.json`; issue: none) |
| Task document | Supervisor-supplied node specification and design plan (no file under `docs/tasks/` was created or edited) |
| Branch | `agent/kix-plan-commerce-journey-read-coverage-matrix` |
| Observed local `origin/main` / base SHA | `207ddc7332c07b701624606fb040f4c02bb99fc6` (`git fetch origin main` skipped per the supervisor no-network rule; remote freshness is unverified) |
| Starting branch HEAD | `207ddc7332c07b701624606fb040f4c02bb99fc6` (0 ahead, 0 behind the local `origin/main` ref) |
| Implementation head / final task head / merge commit | none — uncommitted changes in the worktree; the supervisor owns `git commit`, push, PR, and merge |
| Toolchain versions | Python `3.13.5` (CI pins Python 3.12); Node `v24.22.1`; npm `11.21.1` |
| Local delivery state | `in_progress` locally verified; not `merge-ready` pending supervisor commit, exact-head KTX and KIX protocol CI, non-author A2 review, and human merge authorization (AGENTS §§10–12) |

## 2. Complete changed-path list

- `scripts/check_commerce_journey_read_coverage.py` (added) — stdlib-only, read-only checker (plain and `--self-test` with 33 in-memory negative controls).
- `docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.json` (added) — machine-readable record (`record_schema_version: "kix-commerce-journey-read-coverage-matrix/1"`, `record_kind: "NON_NORMATIVE_COMMERCE_JOURNEY_READ_COVERAGE_MATRIX"`, `normative: false`): 44 ordered steps, 40 facts (38 `BOUND`, 2 `NOT_BOUND`), 13-name read universe, 7 separate-fact rows, 18 read-pair cross-references.
- `docs/status/COMMERCE_JOURNEY_READ_COVERAGE_MATRIX_V1.md` (added) — human mirror of the basis, pins, counts, 13 read names, all 44 steps, the 7 separate facts, the 18 cross-references, the binding-selection rule, the missing-read rule, verification commands and non-claims.
- `.github/workflows/protocol.yml` (modified) — wired plain and `--self-test` invocations of the new checker into the existing unguarded `Stdlib offline document checks` run block.
- `docs/README.md` (modified) — added the index link to the new mirror, JSON record, checker and this validation record.
- `validation/2026-12-09-plan-commerce-journey-read-coverage-matrix/README.md` (added) — this AGENTS §14 validation record.

No edit was made to any source fixture or record, `docs/contracts/**`, `sdk/**`, `reference/**` (including the journey fixtures and `reference/v0.3-rc1/**`), `.aiops/**`, `docs/tasks/**`, `runtime/**`, or the two locked kernel blobs.

## 3. Locked blob and forbidden-path verification

| Protected target | Required / expected | Before work | After work | Post-merge |
|---|---|---|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) | pending merge |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) | pending merge |
| `docs/contracts/**`, `sdk/**`, `reference/**` (incl. `reference/v0.3-rc1/**`), `.aiops/**`, `docs/tasks/**`, `runtime/crates/kix-kernel/**` | 0 bytes changed | unchanged | unchanged (`git status --short -- <paths>` empty) | pending merge |
| The five pinned inputs (`journey_conformance`, `journey_receipts`, `read_binding_by_transport`, `read_name_coverage`, `companion_evidence_index`) | 0 bytes changed | unchanged | unchanged (checker re-hashes them every run; `git status --short` does not list them) | pending merge |

The matrix records the exact SHA-256 and Git blob of all five pinned inputs and cross-checks
the receipts fixture's embedded conformance pin. The checker recomputes both digests on every
run, so any source byte drift fails the check.

## 4. Existing coverage mapping (AGENTS §7)

| Task requirement | Existing coverage | Classification | New deliverable / gap addressed |
|---|---|---|---|
| Re-derive the 44-step order from the pinned journey fixtures | `reference/booking_resale_admission/test_commerce_journey_conformance.py` exercises the journey, but no document re-derives the step order for a coverage matrix | partially covered | New checker derives `(index, id, action, group, expect, rejection_code)` from both fixtures and rejects missing/duplicate/reordered/unknown steps |
| Per-step consumer-visible fact and observable read | `COMMERCE_CONSUMER_INTERFACE_MAP_V1.json` maps read names and routes, and `COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` indexes read pairs by binding; neither maps the journey steps to facts | not covered | New matrix records 40 facts with exact transport resolution or `NOT_BOUND` |
| Keep payment observation, issuance and admission separate | The source fixture's `final_expect.separate_facts` names seven required rows; no checker enforced them | partially covered | Closed single-kind enum plus a distinct-row check for all seven fixture separate facts |
| No write/route/alternate-transport/fallback substitution | `check_read_name_coverage.py` enforces this for the read-name register only | partially covered | Fact-level forbidden-key check and register-derived `NOT_BOUND` promotion checks |
| Merge companion read-pair observations | The companion index records 91 read pairs keyed by binding; no journey-level cross-reference | partially covered | 18 cross-references resolve to the same exact binding and grant as the fact read |
| CI wiring, docs index and a validation record | Existing unguarded stdlib step and docs index scan | partially covered | Two workflow lines, the `docs/README.md` links and this record |

## 5. Commands actually run and actual results

All commands below were run in the node worktree in the foreground on 2026-12-09. `git fetch origin main` was **not** run because the supervisor session forbids network actions; the observed `origin/main` is the local ref (deviation recorded in §8). Toolchain: Python `3.13.5`, Node `v24.22.1`.

### 5.1 Session/input and protected-path checks

| Command | Actual result |
|---|---|
| `git rev-parse HEAD` / `git rev-parse origin/main` | both `207ddc7332c07b701624606fb040f4c02bb99fc6` |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) |
| `git hash-object runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) |
| `git status --short -- docs/contracts sdk reference .aiops docs/tasks runtime/crates/kix-kernel` | empty output |

### 5.2 New checker and required acceptance commands

| Command | Actual result |
|---|---|
| `python3 -B scripts/check_commerce_journey_read_coverage.py` | `commerce journey read coverage ok: steps=44 facts=40 (bound=38,not_bound=2) read_names=13(bound=11,not_bound=2) cross_refs=18`, exit 0 |
| `python3 -B scripts/check_commerce_journey_read_coverage.py --self-test` | 33 negative controls detected; `self-test: pass (33 negative controls)`, exit 0 |
| `python3 -B scripts/check_ci_checker_wiring.py` | `ci checker wiring ok: scripts=45 plain=44 self_test=45 self_test_only=1 docs=26 citations=160`, exit 0 |
| `python3 -B scripts/check_ci_checker_wiring.py --self-test` | `self-test: pass (13 negative controls)`, exit 0 |
| `python3 -B scripts/check_docs_index.py` | see §5.4 (rerun after this validation record was added) |
| `python3 -B scripts/check_docs_index.py --self-test` | see §5.4 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | `Ran 1164 tests in 457.665s` — `OK`, exit 0 |
| `npm --prefix sdk run conformance` | `tests 63`, `pass 63`, `fail 0`, `duration_ms 28840.21`, exit 0 |

### 5.3 Adjacent regression checkers (inputs unchanged)

| Command | Actual result |
|---|---|
| `python3 -B scripts/check_read_name_coverage.py` | `read name coverage ok: owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`, exit 0 |
| `python3 -B scripts/check_read_name_coverage.py --self-test` | `self-test: pass (29 negative controls)`, exit 0 |
| `python3 -B scripts/check_commerce_consumer_interface_map.py` | `commerce consumer interface map ok: write=84(core=40,fsm=44,semantic=28,hold=56) read_model=94(40/44/10) owner_reads=13(bound=11,not_bound=2) resale_routes=6(data=5,recovery=1) product_reads=7(not_bound=7) packs=20 read_pairs=91`, exit 0 |
| `python3 -B scripts/check_commerce_consumer_interface_map.py --self-test` | `self-test: pass (41 negative controls)`, exit 0 |
| `python3 -B scripts/check_consumer_read_registry_consistency.py` | `consumer read registry consistency ok: records=4 shared=25(bound=16,not_bound=9) transport_bindings=16 outside_markers=1`, exit 0 |
| `python3 -B scripts/check_consumer_read_registry_consistency.py --self-test` | `self-test: pass (23 negative controls)`, exit 0 |

### 5.4 Docs index (after this record was added)

| Command | Actual result |
|---|---|
| `python3 -B scripts/check_docs_index.py` | `docs index ok: scanned=604 indexed=569 allowlisted=35`, exit 0 (after this record was added) |
| `python3 -B scripts/check_docs_index.py --self-test` | 7 negative controls detected; `self-test: pass`, exit 0 |
| Full `Stdlib offline document checks` `run:` block extracted from `.github/workflows/protocol.yml`, run under `bash -e` | 85 invocations (including both new matrix-checker lines), exit 0; the block printed `commerce journey read coverage ok: steps=44 facts=40 (bound=38,not_bound=2) read_names=13(bound=11,not_bound=2) cross_refs=18` |

The first attempt failed only because this validation record did not yet exist at the linked
target: `broken index link: validation/2026-12-09-plan-commerce-journey-read-coverage-matrix/README.md`.
After adding this file the plain and self-test checks were rerun; the table above records
their actual results.

### 5.5 Negative controls in `check_commerce_journey_read_coverage.py --self-test`

The self-test detected, in order: missing step; duplicate step; reordered steps; unknown
step; fact value mismatch; duplicate fact id; unresolved read citation; ambiguous read
citation; wrong grant on read; `NOT_BOUND` fact carrying a binding; `NOT_BOUND` fact
carrying a route; `NOT_BOUND` fact carrying a command; `NOT_BOUND` fact carrying a
fallback; promotion of a `NOT_BOUND` read into a fact; promotion of `list_shows` into the
transport index; merged fact kind as a list; merged fact kind as one combined label;
missing required separate fact; read-pair grant mismatch; read-pair binding mismatch;
source SHA-256 drift; source Git-blob drift; counts drift; universe missing name; universe
order drift; missing `no_consumer_fact_reason`; rejection-code drift; receipts step id
drift; `NOT_BOUND` fact gaining a `reads` key; normative flag flipped; qualification drift;
missing-read rule weakened; a `NOT_BOUND` universe item promoted to `BOUND`. The untouched originals passed again after all 33 detached
controls.

## 6. Hosted CI evidence (AGENTS §§10–13)

- Exact-head **KTX kernel verification**: not run in this session (no commit/PR; the supervisor owns git/GitHub; no Rust paths changed).
- Exact-head **KIX protocol verification**: not run in this session (no commit/PR; the supervisor owns git/GitHub).
- Post-merge `main` CI and post-merge locked-blob check: pending an authorized merge.

## 7. Contract discrepancies and characterizations (AGENTS §8)

- **Class A (contract-defined and matching):** all 44 journey steps and their receipt/rejection outcomes match the two pinned fixtures in source order; all 43 `BOUND` read rows resolve exactly once by exact `(manifest_sha256, method, path, query)` with the row and profile grant; the 13-name universe is 11 `BOUND`, 2 `NOT_BOUND` exactly as `COMMERCE_READ_NAME_COVERAGE_V1.json` records; the seven `final_expect.separate_facts` rows exist as distinct matrix facts.
- **Class B (contract-undefined, preserved without deciding):**
  - Which published read observes a journey checkpoint is not defined by the journey fixture; the matrix records a derived `TRANSPORT_RESOLUTION_ONLY` mapping and never claims the fixture binds a read.
  - Four dual-tuple names (`get_listing`, `get_right`, `get_presentation`, `get_settlement`) have a local point-query row and a dedicated `commerce-resale-read-transport-1` row. The record selects by context (local for reservation/issuance/admission/settlement, resale route for resale market/transfer), resolves every tuple exactly, and never resolves a read by bare name.
  - `list_shows` and `list_bookings` have no published binding; the matrix keeps them `NOT_BOUND` with the existing Astra owner and blocker and assigns no substitute.
  - The two `NOT_BOUND` facts (`show_directory_membership`, `booking_directory_membership`) record discoverability of the registered show and held booking; this is a derived observation mapping, not a fixture or product requirement.
- **Class C (explicit contract violations):** none found.

## 8. Explicit non-claims, what was not run, and remaining uncertainty

- **Explicit non-claims:** This record, the new checker, the JSON matrix and the mirror are non-normative builder-authored readings. They do not constitute an Astra review, independent A2 audit, acceptance, policy decision, capability-grade raise, semantic qualification beyond the published profile grants, external Commerce consumer acceptance (`UNVERIFIED`), production readiness, durability, distributed fencing, chain finality, legal compliance, or real-funds execution. `BOUND` records exact transport resolution only; semantic consumption remains `HOLD_SEMANTIC`; product policy and economic finality remain `UNDETERMINED`. The checker executes no runtime test and proves no semantic adequacy.
- **What was not run (and not treated as passed):**
  - `git fetch origin main` (prohibited by the supervisor no-network constraint).
  - Hosted GitHub Actions workflows (KTX kernel verification, KIX protocol verification), localnet Sui/ZK/Move steps, storage-continuity probes, and Rust `cargo` workspace commands (no Rust/Move/ZK/storage files changed; locked kernel blobs and `reference/v0.3-rc1/**` verified byte-identical).
  - External `kix-commerce-apps` repository checks (not present in this worktree).
- **Remaining uncertainty and follow-up candidates:**
  - `list_shows` and `list_bookings` remain `NOT_BOUND` with owner `Astra`; the seven product screen needs remain `NOT_BOUND` with owner `Product/Protocol` in the existing register (neither is assigned a journey fact).
  - All existing `UNDETERMINED` values (visibility, limit, cursor lifetime, sort key, open phases, retention, legal/provider) remain open under their existing owners.
  - External consumer acceptance remains `UNVERIFIED`.
  - The matrix is non-exhaustive by construction: a step may produce additional consumer-visible effects that are not observable by any published read; those are not asserted to exist or not exist.
- **Deviations from the design plan:** (1) `git fetch origin main` was skipped per the supervisor no-network rule; the local `origin/main` ref is the observed base. (2) The two `NOT_BOUND` facts use the existing `list_shows` / `list_bookings` register entries; no new owner, blocker, read or policy value was invented. (3) A `binding_selection_rule` field was added to the record to state the dual-tuple context resolution explicitly; the checker validates it as a non-empty string.
