# Validation — plan-producer-consumer-read-registry-consiste

> **Non-normative builder validation record, not an Astra review, an independent A2 audit, an acceptance, or a merge authorization.**

## 1. Identity and task basis

| Item | Value |
|---|---|
| Task ID / node | `plan-producer-consumer-read-registry-consiste` (loop-proposed node, not in `.aiops/program.json`; issue: none) |
| Task document | Supervisor-supplied node specification and design plan (no file under `docs/tasks/` was created or edited) |
| Branch | `agent/kix-plan-producer-consumer-read-registry-consiste` |
| Observed local `origin/main` SHA | `9dc3733bb58681ed435385f01f7bbf2d45e3dff8` (`git fetch origin main` skipped per supervisor no-network rule; remote freshness is unverified) |
| Starting branch HEAD | `9dc3733bb58681ed435385f01f7bbf2d45e3dff8` (0 ahead, 0 behind local `origin/main`) |
| Implementation head / final task head / merge commit | none — uncommitted changes in worktree; supervisor owns `git commit`, push, PR, and merge |
| Toolchain versions | Python `3.13.5` (CI pins Python 3.12) |
| Local delivery state | `in_progress` locally verified; not `merge-ready` pending supervisor commit, exact-head KTX and KIX protocol CI, non-author A2 review, and human merge authorization (AGENTS §§10–12) |

## 2. Complete changed-path list

- `scripts/check_consumer_read_registry_consistency.py` (added) — stdlib-only, read-only cross-registry consistency checker (plain and `--self-test` with 23 in-memory negative controls).
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json` (added) — machine-readable derived join snapshot (`record_schema_version: "kix-consumer-read-registry-consistency/1"`, `normative: false`); compared, never authoritative.
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.md` (added) — human mirror of the basis, extraction map, 16 bound tuples, 9 unbound reads, dual-tuple warning, §8-B blocker characterization, and non-claims.
- `.github/workflows/protocol.yml` (modified) — wired plain and `--self-test` invocations of the new checker into the existing unguarded `Stdlib offline document checks` run block.
- `docs/README.md` (modified) — added index links to the mirror, JSON record, checker and this validation record.
- `validation/2026-12-09-plan-producer-consumer-read-registry-consiste/README.md` (added) — this AGENTS §14 validation record.

No edit was made to any of the four joined source records, the transport index, any manifest/profile, `docs/contracts/**`, `sdk/**`, `reference/**` (including `reference/v0.3-rc1/**`), `.aiops/**`, `docs/tasks/**`, `runtime/**`, or the two locked kernel blobs.

## 3. Locked blob and forbidden-path verification

| Protected target | Required / expected | Before work | After work | Post-merge |
|---|---|---|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) | pending merge |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) | pending merge |
| `docs/contracts/**`, `sdk/**`, `reference/**` (incl. `reference/v0.3-rc1/**`), `.aiops/**`, `docs/tasks/**`, `runtime/crates/kix-kernel/**` | 0 bytes changed | unchanged | unchanged (`git status --short -- <paths>` empty) | pending merge |
| The four joined records and `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` | 0 bytes changed | unchanged | unchanged (checker pins/sha256 checks; `git status --short` does not list them) | pending merge |

## 4. Existing coverage mapping (AGENTS §7)

| Task requirement | Existing coverage | Classification | New deliverable / gap addressed |
|---|---|---|---|
| Prove the four consumer read records agree on every shared read adjudication against the single transport index | `check_read_name_coverage.py`, `check_commerce_consumer_interface_map.py`, `check_read_model_queries_evidence_map.py` and `check_capital_fact_binding_matrix.py` each check one record against the transport index, but no checker joins all four records against each other | not covered | Added `scripts/check_consumer_read_registry_consistency.py` re-deriving 25 shared adjudications from the four live records |
| Exact-tuple resolution (no bare name, no cross-transport substitution) | Partial per-record checks in the four existing checkers; no cross-record multi-tuple check | partially covered | New checker keys every `BOUND` entry by `(manifest_sha256, method, path, query)` and refuses bare-name resolution; includes four dual-tuple names |
| Same disposition, grant, stated request subject, unbound owner/blocker | Per-record checks only; the coverage/interface vs evidence blocker wording differs and was previously unreconciled | partially covered | New checker compares dispositions/grants/subjects/owners exactly and blocker clause sets as non-empty pairwise-nested sets without editing the sources (§8-B) |
| Machine-readable record of exactly which records are joined | None | not covered | Added `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json` with source pins, extraction description, derived inventory, counts, and blocker rule |
| CI wiring and docs index | Existing unguarded stdlib step and docs index scan | partially covered | Added the two workflow lines and the `docs/README.md` links |

## 5. Commands actually run and actual results

All commands below were run in the node worktree in the foreground on 2026-12-09. `git fetch origin main` was **not** run because the supervisor session forbids network actions; the observed `origin/main` is the local ref (deviation recorded in §8). Toolchain: Python `3.13.5`.

### 5.1 Session/input and protected-path checks

| Command | Actual result |
|---|---|
| `git rev-parse --abbrev-ref HEAD` | `agent/kix-plan-producer-consumer-read-registry-consiste` |
| `git rev-parse HEAD` / `git rev-parse origin/main` | both `9dc3733bb58681ed435385f01f7bbf2d45e3dff8` (0 ahead, 0 behind local ref) |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) |
| `git hash-object runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) |
| `git status --short -- docs/contracts sdk reference .aiops docs/tasks runtime/crates/kix-kernel` | empty output |

### 5.2 New checker and related stdlib checkers

| Command | Actual result |
|---|---|
| `python3 -B scripts/check_consumer_read_registry_consistency.py` | `consumer read registry consistency ok: records=4 shared=25(bound=16,not_bound=9) transport_bindings=16 outside_markers=1`, exit 0 |
| `python3 -B scripts/check_consumer_read_registry_consistency.py --self-test` | 23 negative controls detected; `self-test: pass (23 negative controls)`, exit 0 |
| `python3 -B scripts/check_ci_checker_wiring.py` | `ci checker wiring ok: scripts=44 plain=43 self_test=44 self_test_only=1 docs=25 citations=153`, exit 0 |
| `python3 -B scripts/check_ci_checker_wiring.py --self-test` | `self-test: pass (13 negative controls)`, exit 0 |
| `python3 -B scripts/check_read_name_coverage.py` | `read name coverage ok: owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`, exit 0 |
| `python3 -B scripts/check_read_name_coverage.py --self-test` | `self-test: pass (29 negative controls)`, exit 0 |
| `python3 -B scripts/check_commerce_consumer_interface_map.py` | `commerce consumer interface map ok: write=84(core=40,fsm=44,semantic=28,hold=56) read_model=94(40/44/10) owner_reads=13(bound=11,not_bound=2) resale_routes=6(data=5,recovery=1) product_reads=7(not_bound=7) packs=20 read_pairs=91`, exit 0 |
| `python3 -B scripts/check_commerce_consumer_interface_map.py --self-test` | `self-test: pass (41 negative controls)`, exit 0 |
| `python3 -B scripts/check_read_model_queries_evidence_map.py` | `read_model_queries_evidence_map ok: clauses=39 exercised=22 partial=5 not-bound=4 undetermined=8`, exit 0 |
| `python3 -B scripts/check_read_model_queries_evidence_map.py --self-test` | `self-test: pass (27 negative controls)`, exit 0 |
| `python3 -B scripts/check_capital_fact_binding_matrix.py` | `capital fact binding matrix ok: families=55 facts=8 reads=3 cells=131 not_bound=23` and the non-normative navigation note, exit 0 |
| `python3 -B scripts/check_capital_fact_binding_matrix.py --self-test` | `self-test: pass (14 negative controls)`, exit 0 |

### 5.3 Negative controls in `check_consumer_read_registry_consistency.py --self-test`

The self-test detected, in order: BOUND→NOT_BOUND flip; NOT_BOUND→BOUND flip; `manifest_sha256` drift; method drift; path drift; grant drift; request-subject drift; `NOT_BOUND` gaining a `binding`; `NOT_BOUND` gaining a `route`; `NOT_BOUND` gaining `manifest_sha256`; a missing shared read (`get_operation_recovery` loses its tuple coverage); a duplicated shared read; bare-name resolution refused; wrong unbound owner; blocker clause sets not nested; duplicate transport tuple; stale record transport-index pin; transport-profile grant widening; stale join `shared_reads`; stale join counts; stale join manifest pin; promoted product read; Capital cell status disagreement. The untouched originals passed again after all 23 detached controls.

### 5.4 Docs index and full stdlib document-check block

| Command | Actual result |
|---|---|
| `python3 -B scripts/check_docs_index.py` | `docs index ok: scanned=602 indexed=567 allowlisted=35`, exit 0 (after this validation README was added) |
| `python3 -B scripts/check_docs_index.py --self-test` | 7 negative controls detected; `self-test: pass`, exit 0 |
| Full `Stdlib offline document checks` `run:` block extracted from `.github/workflows/protocol.yml`, run under `bash -e` | 83 invocations (including both new join-checker lines), exit 0 |

## 6. Hosted CI evidence (AGENTS §§10–13)

- Exact-head **KTX kernel verification**: not run in this session (no commit/PR; supervisor owns git/GitHub; no Rust paths changed).
- Exact-head **KIX protocol verification**: not run in this session (no commit/PR; supervisor owns git/GitHub).
- Post-merge `main` CI and post-merge locked-blob check: pending authorized merge.

## 7. Contract discrepancies and characterizations (AGENTS §8)

- **Class A (contract-defined and matching):** all 16 transport bindings resolve exactly once by exact tuple; the two manifest/profile digests and grants match the transport index; the 10 local-call point queries, the 6 resale routes, `list_shows`/`list_bookings` `NOT_BOUND` and the 7 product screen needs are consistent across the four records.
- **Class B (contract-undefined, preserved without deciding):**
  - The `list_shows` / `list_bookings` blocker wording differs between the coverage/interface records and the evidence map (`limit/default and sort key` vs `limit/default, cursor lifetime, sort key and retention`; `are` vs `remain`). The owner is exactly `Astra` and the clause sets are nested. Preserved, never byte-normalized or reconciled.
  - The four dual-tuple names (`get_listing`, `get_right`, `get_presentation`, `get_settlement`) resolve to separate local-call and resale adjudications; the name alone is never a resolution key.
  - `HOLD_SEMANTIC` catalogue statuses (`read_model_catalogue.point_queries[].disposition`, `readBindings.semantic_status`) remain a separate axis from transport `BOUND`.
  - The coverage and evidence records do not state a request subject; only stated subjects are compared, never invented.
- **Class C (explicit contract violations):** none found.

## 8. Explicit non-claims, what was not run, and remaining uncertainty

- **Explicit non-claims:** This record, the new checker, the JSON snapshot and the mirror are non-normative builder-authored readings. They do not constitute an Astra review, independent A2 audit, acceptance, policy decision, capability-grade raise, semantic qualification beyond the published profile grants, external Commerce/Capital consumer acceptance (`UNVERIFIED`), production readiness, durability, distributed fencing, chain finality, legal compliance, or real-funds execution. The checker executes no runtime test and proves no semantic adequacy. No `UNDETERMINED` value is decided.
- **What was not run (and not treated as passed):**
  - `git fetch origin main` (prohibited by the supervisor no-network constraint).
  - Hosted GitHub Actions workflows (KTX kernel verification, KIX protocol verification), localnet Sui/ZK/Move steps, storage-continuity probes, and Rust `cargo` workspace commands (no Rust/Move/ZK/storage files changed; locked kernel blobs and `reference/v0.3-rc1/**` verified byte-identical).
  - External `kix-commerce-apps` / `kix-capital` repository checks (not present in this worktree).
- **Remaining uncertainty and follow-up candidates:**
  - `list_shows` and `list_bookings` remain `NOT_BOUND` with owner `Astra`; the seven product screen needs remain `NOT_BOUND` with owner `Product/Protocol`.
  - All existing `UNDETERMINED` values (visibility, limit, cursor lifetime, sort key, open-phases, retention, legal/provider) remain open under their existing owners.
  - External consumer acceptance remains `UNVERIFIED`.
  - Deviations from the design plan: (1) `git fetch origin main` skipped per the supervisor no-network rule; (2) the derived join found that `list_open_listings` is legitimate to cross-reference from two sections of the same record (owner-decided list plus dedicated route), so the duplicate-adjudication rule is scoped to repeats inside one source list rather than across sections; no source record was changed.
