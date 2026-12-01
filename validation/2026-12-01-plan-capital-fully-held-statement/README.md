# Capital fully held statement builder evidence

Task `plan-capital-fully-held-statement` uses the supervisor-supplied node
brief and design plan from planner run `1796091338` as its task document.
The node has no GitHub issue or file under `docs/tasks/`. Both the cached
`origin/main` and the starting task HEAD resolved to
`dbe620cd1fec1de88a673c009ad3d0fafbf8d30d` on
`agent/kix-plan-capital-fully-held-statement`, matching the planner base.
The supervisor owns publication. The implementation and final task commit
SHAs are pending. The merge SHA and post-merge verification are inapplicable
to this working-tree patch.

## Coverage

| Requirement | Prior coverage | Node evidence |
| --- | --- | --- |
| Same gross and payee obligations, zero open receivable, full cash or full hold | Sufficient for held accounting in isolation in `reference/settlement_f01_f03/test_adopted_policy.py::AdoptedPolicyTests.test_t0_tax_and_held_stay_non_cash`. Partial for the paired history. `test_capital_statement_component_identity.py::CapitalStatementComponentIdentityTests.test_statement_component_identity` compares later statement components after the original F04 freeze. | `test_fully_held_statement` replays both commits before distribution and checks complete obligations, cash/non-cash accounting, zero receivable and zero distribution. |
| Literal F04 handoff, frozen face and mock exposure | Partial. `test_settlement_credit_boundary.py::SettlementCreditBoundaryTests.test_s2_committed_face_is_embedded_without_derivation` embeds a committed claim with 97,000 KRW confirmed cash. | Each branch runs `offer`, `approve`, `bind_settlement` and `draw` on fresh machines. The test compares the full offer face and accepted journal body with that branch's commit receipt. Both frozen claims have 100,000 KRW unpaid face. The draw receipts record 10,000 KRW outstanding and every receipt, claim and relevant view records `funds_executed=false`. |
| Consumer reads available cash | The paired gross-substitution control was absent. | `test_gross_as_available_cash` uses fixed case expectations. `undistributed_cash` passes both. `gross` passes for `all_cash` and raises the expected 100,000-versus-zero assertion for `fully_held`. |
| Companion index discovers the histories and rejects crossed results | Partial. `test_capital_companion_evidence_index.py::CapitalCompanionEvidenceIndexTests.test_complete_index` covered the original packs. | The index resolves both case/result pairs, both byte pins, the guide heading and the replay symbol. `test_fully_held_statement_crossed_result_references` swaps valid `DRAWN` receipts in a detached index and proves the association is rejected. The inventory is 31 packs, 506 entries, 156 observations and 12 supporting entries. |

These two histories use S2's fixture-local identifiers in separate machine
pairs. Both statements specify zero fee, tax and adjustment. The existing
`PRIMARY_FEE_BPS` allocation gives 95,000 KRW to `organizer` and 5,000 KRW to
`platform` in each history. [Vectors](../../reference/credit_advance_f04/fixtures/capital_fully_held_statement_vectors_v1.json) · [Consumer fields](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-fully-held-statement)

## Pins and protected bytes

| Path | Identity |
| --- | --- |
| `reference/credit_advance_f04/fixtures/settlement_credit_boundary_v1.json` | SHA-256 `16088b7f1170d322c0a0441e159c44151e68a31a24c46cad6c5fd0ded70b0803`, Git blob `3520cd4badbc245612dacbbe3808a8c95cee489f` |
| `reference/credit_advance_f04/fixtures/capital_fully_held_statement_vectors_v1.json` | SHA-256 `addd7b913c41c9a592cab9529a819977bdda47e309d387116ad6c848badb1af8`, Git blob `6c19829d7ec9c3098702d90a2940a9dd8ed015d1` |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108-file sorted SHA-256 manifest, digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_fully_held_statement_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_fully_held_statement.py`
- `validation/2026-12-01-plan-capital-fully-held-statement/README.md`

## Commands and results

Python checks used 3.12.15 and `-B`. Discovery and CI equivalents used
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. Rust checks used the pinned
1.98.1 toolchain.

| Command | Observed result |
| --- | --- |
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean starting tree. Cached main and task HEAD matched the supplied base. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` to replay the two statement commits, embed their literal claims and serialize with `canonical`, followed by `sha256sum` and `git hash-object` | Wrote 41,221 canonical bytes. Source and vector pins matched the identities above. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_fully_held_statement.py` | 2 passed, including the gross-substitution control. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | 31 passed, including the crossed result pointers. |
| `python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | 364 passed, including the new vector and companion-index checks. |
| Inline `python3.12 -B -u -` executing the `Stdlib offline document checks` block of `.github/workflows/protocol.yml` with Python 3.12, excluding the plain loopback host probe | All 68 offline checks exited 0. This included `check_docs_index.py`, `check_ci_test_discovery.py`, `check_settlement_evidence_map.py` and `check_credit_evidence_map.py`, each plain and with `--self-test`. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four exited 0. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 32 passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all 7 regression tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 locked registry archives. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation. Workspace resolution could not find `duckdb`, required by `kix-analytics-audit`. |
| Inline `python3.12 -B -u -` with `diff -qr`, `cargo generate-lockfile --offline` and parsed `Cargo.lock` comparison | All six crate trees and all six relevant lock entries matched the runtime originals. |
| The same five Cargo checks in the temporary six-crate workspace, adding `--quiet` to `cargo test` | 139 kernel tests and 332 tests across the temporary workspace passed. Both Clippy checks exited 0. The kernel's sole normal dependency was `kix-types`. The first harness exited 1 during cleanup because the KTX tests wrote evidence one level outside the temporary directory. The rerun nested `runtime/` inside the temporary directory and exited 0, including cleanup. |
| `git hash-object`, `git rev-parse HEAD:<path>`, `git ls-files -z reference/v0.3-rc1`, `sort -z`, `xargs -0 sha256sum` and `cmp` | Both kernel blobs matched their pins and HEAD before and after. The sorted manifest matched before and after for all 108 reference files. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Captured the three KTX workflow source hashes. |
| `git diff --check`, protected-path `git diff --exit-code HEAD`, and inline `python3.12 -B -` comparing the index with `git show HEAD:<path>` | Whitespace and protected paths passed. Removing the appended pack restored the original index bytes. The complete inventory matched `31 / 506 / 156 / 12`. |
| Final `git status --short --untracked-files=all`, inline `python3.12 -B -` comparing `git diff --name-only -z HEAD` and `git ls-files --others --exclude-standard -z` with the changed-path list, and `python3.12 -B scripts/check_docs_index.py` plain and with `--self-test` | All eight paths matched the builder record. New-file whitespace and scratch cleanup checks passed. Both document-index runs exited 0. |

## Deviations and outstanding gates

The supervisor's offline rule superseded the startup fetch. The supplied
node brief and design plan were available in the request, and the planner
log path was unavailable in the workspace. Local verification covered the
two affected reference discovery suites and the offline CI checks for the
touched paths. Hosted CI, dependency downloads, live loopback probes, local
chain, Move and ZK verification were outside this offline run.

The Rust fallback used byte-verified copies of `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5`
and `kix-delegated-exec`. Full-workspace Rust test, lint and dependency
resolution remain unverified offline with `kix-analytics-audit` and
`kix-bcs1` included.

This source-informed Class B evidence covers in-memory mock histories. No
contract violations or new contract-undefined characterizations were found.
External `kix-capital` acceptance is `UNVERIFIED`. Product limits and
recalculation remain `UNDETERMINED` with Astra. Legal responsibility remains
`UNDETERMINED` with the User and legal counsel. Real funds, external
providers, bank exactly-once, durability, distributed execution, chain
finality, legal compliance and production readiness are outside the scope of
this evidence.

A2 non-author review, KTX kernel verification and KIX protocol verification
await the supervisor's final task head. Exact-head run IDs, statuses and
conclusions are pending for both workflows.
