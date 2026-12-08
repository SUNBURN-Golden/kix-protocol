# Validation — plan-read-model-queries-clause-evidence-map

> **Non-normative builder validation record, not an Astra review, an independent A2 audit, an acceptance, or a merge authorization.**

## 1. Identity and task basis

| Item | Value |
|---|---|
| Task ID / node | `plan-read-model-queries-clause-evidence-map` (loop-proposed node, not in `.aiops/program.json`; issue: none) |
| Task document | Supervisor-supplied node specification and design plan (no file under `docs/tasks/` was created or edited) |
| Branch | `agent/kix-plan-read-model-queries-clause-evidence-map` |
| Observed local `origin/main` SHA | `ef4b97e97595cbb421a1cc91571a773c3fdb6b72` (`git fetch origin main` skipped per supervisor no-network rule; remote freshness is unverified) |
| Starting branch HEAD | `ef4b97e97595cbb421a1cc91571a773c3fdb6b72` (0 ahead, 0 behind local `origin/main`) |
| Implementation head / final task head / merge commit | none — uncommitted changes in worktree; supervisor owns `git commit`, push, PR, and merge |
| Toolchain versions | Python `3.13.5`, Node `v24.22.1` (CI pins Python 3.12 and Node 24) |
| Local delivery state | `in_progress` locally verified; not `merge-ready` pending supervisor commit, exact-head KTX and KIX protocol CI, non-author A2 review, and human merge authorization (AGENTS §§10–12) |

## 2. Complete changed-path list

- `docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP.md` (added) — non-normative human clause-to-evidence map for `docs/contracts/READ_MODEL_QUERIES.md` §§0–8, published read state tables, 40-key core vs 94-action read-model catalogue boundary explanation, 39-row clause table (`Counts: exercised=22 partial=5 not-bound=4 undetermined=8`), `UNDETERMINED` register, evidence index, checker usage, and non-claims.
- `docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json` (added) — machine-readable JSON companion (`record_schema_version: "kix-read-model-queries-evidence-map/1"`, `normative: false`).
- `scripts/check_read_model_queries_evidence_map.py` (added) — stdlib-only offline checker (plain and `--self-test` with 27 in-memory negative controls).
- `.github/workflows/protocol.yml` (modified) — wired plain and `--self-test` invocations of `scripts/check_read_model_queries_evidence_map.py` into `Stdlib offline document checks`.
- `docs/status/EVIDENCE_MAP_ROLLUP.md` (modified) — replaced the `docs/contracts/READ_MODEL_QUERIES.md` no-map row with the new map, checker, verbatim `Counts:` line, and distinct open-row owners.
- `scripts/check_evidence_map_rollup.py` (modified) — added one self-test positive control for lowercase/hyphen statuses (`exercised`, `partial`, `not-bound`, `undetermined`) with an `Owner` column; zero validation logic changed.
- `docs/README.md` (modified) — added the 2026-12-08 index entry linking the map, JSON record, checker, roll-up, and this validation record.
- `validation/2026-12-08-plan-read-model-queries-clause-evidence-map/README.md` (added) — this AGENTS §14 validation record.

## 3. Locked blob and forbidden-path verification

| Protected target | Required / expected | Before work | After work | Post-merge |
|---|---|---|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) | pending merge |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) | pending merge |
| `docs/contracts/**`, `sdk/**`, `reference/**` (incl. `reference/v0.3-rc1/**`), `.aiops/**`, `docs/tasks/**` | 0 bytes changed | unchanged | unchanged (`git diff --stat origin/main` and `git status --short` empty) | pending merge |

## 4. Existing coverage mapping (AGENTS §7)

| Task requirement | Existing coverage | Classification | New deliverable / gap addressed |
|---|---|---|---|
| Clause-to-evidence map for `READ_MODEL_QUERIES.md` §§0–8 with fixed status set and `Counts:` line | `EVIDENCE_MAP_ROLLUP.md` had `READ_MODEL_QUERIES.md` as `none` (no map); `READ_MODEL_SOURCE_MAP.md` mapped code anchors only, and `COMMERCE_READ_NAME_COVERAGE_V1.json` mapped binding coverage only | not covered | Added `docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP.md`, `docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP_V1.json`, and updated `docs/status/EVIDENCE_MAP_ROLLUP.md` |
| Executable tests for the 10 point queries, `accepted_through`, resale routes, and read-model fixtures | `integration_gate/test_http_gate.py`, `integration_gate/test_offline_limits.py`, `reference/*/test_accepted_through.py`, `reference/*/test_*_fsm.py`, `reference/booking_resale_admission/test_read_model_fixtures.py`, `sdk/conformance/conformance.test.mjs`, and pinned JSON vectors | sufficiently covered for local in-memory surfaces (reused and cited; zero new runtime/protocol tests added) | Cited directly in the 39-row map without duplicating runtime tests |
| Machine-checked invariant preventing promoted list reads, missing point reads, fabricated `UNDETERMINED` resolutions, profile/route drift, or skipped-test passes | `check_read_name_coverage.py` checked name/binding coverage only; no checker enforced clause-level status rules, `UNDETERMINED` preservation, 40-vs-94 catalogue explanation, or no-pass-for-skip | partially covered | Added `scripts/check_read_model_queries_evidence_map.py` with 27 in-memory negative controls in `--self-test`, wired into `.github/workflows/protocol.yml` |
| Roll-up self-test coverage for lowercase/hyphen status tokens with an `Owner` column | `check_evidence_map_rollup.py` regex already accepted `[A-Za-z0-9_-]+`, but `--self-test` lacked a lowercase/hyphen positive control | partially covered | Added one positive control (`lower_hyphen`) in `scripts/check_evidence_map_rollup.py` without changing parser behavior |

## 5. Commands actually run and actual results

All commands below were run in the node worktree in the foreground on 2026-12-08. Toolchain: Python `3.13.5`, Node `v24.22.1`, npm `11.21.1`. `git fetch origin main` was **not** run because the supervisor session forbids network actions; the observed `origin/main` is the local ref (deviation recorded in §8).

### 5.1 Session/input and protected-path checks

| Command | Actual result |
|---|---|
| `git rev-parse --abbrev-ref HEAD` | `agent/kix-plan-read-model-queries-clause-evidence-map` |
| `git rev-parse HEAD` / `git rev-parse origin/main` | both `ef4b97e97595cbb421a1cc91571a773c3fdb6b72` (0 ahead, 0 behind local ref) |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (match) |
| `git hash-object runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` (match) |
| `git diff --stat origin/main -- docs/contracts sdk reference` | empty output, exit 0 |
| `git status --short -- docs/contracts sdk reference` | empty output |

### 5.2 New checker and related stdlib checkers

| Command | Actual result |
|---|---|
| `python3 scripts/check_read_model_queries_evidence_map.py` | `read_model_queries_evidence_map ok: clauses=39 exercised=22 partial=5 not-bound=4 undetermined=8`, exit 0 |
| `python3 scripts/check_read_model_queries_evidence_map.py --self-test` | 27 negative controls detected; `self-test: pass (27 negative controls)`, exit 0 |
| `python3 scripts/check_ci_checker_wiring.py` | `ci checker wiring ok: scripts=40 plain=39 self_test=40 self_test_only=1 docs=25 citations=153`, exit 0 |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | `self-test: pass (13 negative controls)`, exit 0 |
| `python3 scripts/check_evidence_map_rollup.py` | `evidence map roll-up ok: contracts=25; textual index only`, exit 0 |
| `python3 scripts/check_evidence_map_rollup.py --self-test` | `self-test: pass (16 negative controls)`, exit 0 |
| `python3 scripts/check_docs_index.py` | `docs index ok: scanned=590 indexed=555 allowlisted=35`, exit 0 |
| `python3 scripts/check_docs_index.py --self-test` | `self-test: pass`, exit 0 |
| `python3 scripts/check_read_model_source_map.py` | `read model source map ok: queries=13 anchors=133 catalogues=2 citations=147`, exit 0 |
| `python3 scripts/check_read_model_source_map.py --self-test` | `self-test: pass`, exit 0 |
| `python3 scripts/check_read_name_coverage.py` | `read name coverage ok: owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`, exit 0 |
| `python3 scripts/check_read_name_coverage.py --self-test` | `self-test: pass (29 negative controls)`, exit 0 |
| `python3 scripts/check_openapi_contract.py` | `openapi contract pin ok: commands=94 core=40 fsm=44 read=10 sha256=ed827de1... gitBlob=619ae21c...`, exit 0 |
| `python3 scripts/check_openapi_contract.py --self-test` | `self-test: pass`, exit 0 |
| `python3 scripts/check_integration_gate_openapi.py` | `integration-gate openapi ok: commands=94 productionEndpoint=false publicHost=false`, exit 0 |
| `python3 scripts/check_integration_gate_openapi.py --self-test` | `self-test: pass`, exit 0 |
| `python3 scripts/check_sdk_client.py` | `sdk client pin ok: commands=94 node=24.22.1 sourceSha256=ed827de1...`, exit 0 |
| `python3 scripts/check_sdk_client.py --self-test` | `self-test: pass`, exit 0 |
| Full `Stdlib offline document checks` `run:` block extracted from `.github/workflows/protocol.yml`, run under `bash -e` | exit 0 (75 invocations, ending `self-test: pass`) |

### 5.3 Closest local equivalents of the cited test evidence

| Command | Actual result |
|---|---|
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest integration_gate.test_http_gate.ReadQueryHostTests integration_gate.test_http_gate.ReadQueryLoopbackTests` | `Ran 5 tests`, `OK`, exit 0 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest integration_gate.test_offline_limits.ListingPageSchemaTests ...FilteredListingPagesTests ...ResalePointResponseTests ...SettlementReadPhaseTests` | `Ran 8 tests`, `OK`, exit 0 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest integration_gate.test_http_gate integration_gate.test_offline_limits` | `Ran 135 tests`, `OK`, exit 0 |
| `python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p 'test_accepted_through.py'` | `Ran 1 test`, `OK`, exit 0 |
| `python3 -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03 -p 'test_accepted_through.py'` | `Ran 1 test`, `OK`, exit 0 |
| `python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_accepted_through.py'` | `Ran 1 test`, `OK`, exit 0 |
| `python3 -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | `Ran 1158 tests`, `OK`, exit 0 |
| `python3 -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | `Ran 225 tests`, `OK`, exit 0 |
| `python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | `Ran 464 tests`, `OK`, exit 0 |
| `node --test --test-name-pattern='published resale point response schemas' sdk/conformance/conformance.test.mjs` | `tests 1`, `pass 1`, `fail 0`, exit 0 |
| `node --test sdk/conformance/conformance.test.mjs` | `tests 61`, `pass 61`, `fail 0`, `skipped 0`, exit 0 |

The checker itself never executes these suites; they were run separately as local equivalents of the hosted CI test steps. No Rust/Move/ZK/storage paths were changed, so the KTX-style `cargo` steps were not run (see §8).

## 6. Hosted CI evidence (AGENTS §§10–13)

- Exact-head **KTX kernel verification**: not run in this session (no commit/PR; supervisor owns git/GitHub; no Rust paths changed).
- Exact-head **KIX protocol verification**: not run in this session (no commit/PR; supervisor owns git/GitHub).
- Post-merge `main` CI and post-merge locked-blob check: pending authorized merge.

## 7. Contract discrepancies and characterizations (AGENTS §8)

- **Class A (contract-defined and matching):** 40-key locked core catalogue (`protocol_contract.json`), 44 FSM `REPLAYABLE` commands and 10 point queries (`fsm-command-contract.json`), 94-action contract-only OpenAPI catalogue, published profile/manifest digests and grants (`read-model-reference-1` `grants: "none"`, `HOLD_SEMANTIC`; `commerce-resale-read-transport-1` `grants: "local fixture resale reads only"`), and all cited local in-memory tests/vectors match their recorded pins.
- **Class B (contract-undefined, preserved without deciding):**
  - Live `CreditMachine.view`, `CreditMachine.view_claim`, and `MockCredit._view_claim` include `open_terms`, which `READ_MODEL_QUERIES.md` §§2.12–2.13 do not list (existing characterization from `validation/2026-10-09-read-model-reference/README.md`).
  - Point queries on `POST /x-kix-contract-only/local-call` ignore envelope `actor` and return unfiltered views (`read-model-reference-1`, `grants: "none"`, `HOLD_SEMANTIC`).
  - Local wire envelope keys (`result` vs `body`, `query`, `journal_entries`), SHA-256 `query_digest`, and `READINESS_FSM_REFUSED` reuse for reads remain builder-chosen labels awaiting Astra confirmation.
  - External `kix-commerce-apps` `commerce-bindings.ts` signatures remain `UNVERIFIED` (§0.2).
- **Class C (explicit contract violations):** none found.

## 8. Explicit non-claims, what was not run, and remaining uncertainty

- **Explicit non-claims:** This record and the new map/JSON/checker are non-normative builder-authored readings. They do not constitute an Astra review, independent A2 audit, acceptance, policy decision, capability-grade raise, semantic qualification beyond existing published profile grants, external Commerce consumer acceptance (`UNVERIFIED`), production readiness, durability, distributed fencing, chain finality, real-funds execution, or live payment/venue verification. `scripts/check_read_model_queries_evidence_map.py` does not execute cited tests.
- **What was not run (and not treated as passed):**
  - `git fetch origin main` (prohibited by supervisor no-network constraint).
  - Hosted GitHub Actions workflows (KTX kernel verification, KIX protocol verification), localnet Sui/ZK/Move steps, storage-continuity probes, and Rust `cargo` workspace commands (no Rust/Move/ZK/storage files changed; locked kernel blobs and `reference/v0.3-rc1/**` verified byte-identical).
  - External `kix-commerce-apps` repository checks (repository not present in this worktree).
- **Remaining uncertainty and follow-up candidates:**
  - `list_shows` and `list_bookings` remain `NOT_BOUND` with `Astra`.
  - All six Astra `UNDETERMINED` values (`UV-VISIBILITY`, `UV-LIMIT`, `UV-CURSOR-LIFETIME`, `UV-SORT-KEY`, `UV-OPEN-PHASES`, `UV-RETENTION`) remain `UNDETERMINED`.
  - External `UNDETERMINED` items (`User (tl-legal-brief)` for legal/privacy; `Toss / User` for MID/webhook/provider facts), deferred `ReadObservationV1` definitions (`protocol-read-projection-evidence`), `operator` diagnostic reads (`k-operator-evidence`), and the seven out-of-contract product screen reads (`Product/Protocol`) remain open under their existing owners.
  - Deviations from design plan: (1) `git fetch origin main` skipped per supervisor no-network rule; (2) `docs/status/EVIDENCE_MAP_ROLLUP.md` lists all six distinct open-row owners from the clause table (`Commerce consumer`, `Astra`, `protocol-read-projection-evidence`, `k-operator-evidence`, `User (tl-legal-brief)`, `Toss / User`) rather than `Astra` alone, as required by `scripts/check_evidence_map_rollup.py`'s exact distinct-owner parity invariant.
