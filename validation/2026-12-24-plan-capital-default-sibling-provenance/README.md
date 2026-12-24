# Capital default and sibling repayment provenance

Builder evidence for `plan-capital-default-sibling-provenance`, 2026-12-24.
The supplied node specification and design are the task input. There is no task file or issue.
Local `origin/main` and branch HEAD both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`.
The supervisor prohibited network access, fetch, commits and publication.
The implementation is in the worktree. A final commit, independent A2 review,
KTX and KIX exact-head run IDs and conclusions, merge and post-merge checks are unavailable.

## Coverage and results

The existing `reference/credit_advance_f04/` tests
`test_capital_default_sibling_reads.py::test_socket_free_replay` and
`test_capital_terminal_capacity_vectors.py::test_default_retains_shared_exposure`
sufficiently cover direct replay and capacity retention.
`test_capital_companion_evidence_index.py::test_default_sibling_crossed_reads`
and the existing provenance duplicate-receipt test partially cover identity and replay exclusion.
The provenance join, subject-specific mutation checks and detached corruption controls were missing.
`DefaultSiblingProvenanceTests` now covers the links, consumed descendants,
missing evidence, stale reads, crossed references, altered subjects, amounts, effects,
application, historical receipts and double counting. Existing recomputation and
frozen-claim tests remain separate.

| Journal | History | Predecessor | Applied step | adv-1 outstanding / repaid | adv-2 outstanding / repaid | claim-1 reserved |
|---|---|---|---|---:|---:|---:|
| 12 | 0 | initial at 11 | repay-part | 50000 / 20000 | 30000 / 0 | 100000 |
| 13 | 1 | history/0 | default-a | 50000 / 20000 | 30000 / 0 | 100000 |
| 14 | 9 | history/8 | repay-b-later | 50000 / 20000 | 20000 / 10000 | 100000 |

All amounts are KRW. The default leaves adv-1 NOTED. Refusals and replays
through history/8 preserve the default snapshot. Historical receipts at 7, 8 and 10
supply no current views. Only the accepted adv-2 repayment accounts for its 10000 decrease.
The undrawn adv-3 stays APPROVED. The single frozen claim retains 100000 open face,
zero residual, 97000 confirmed cash and zero recovery due.

I1, I2 and I5 check each case once. I3 and I4 skip for lack of an observation pair.
The 12 reads and three projections remain explicit descendant skips.
The [map](../../docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md)
covers 56 packs and 1093 units, 295 checked and 798 skipped.
Twelve links across five families cover 55 units, seven checked and 48 retained skips.
There are zero findings, link problems or class B observations. No contract violation
or newly undefined behavior was observed.

## Local verification

Commands use `F=reference/credit_advance_f04`. The first provenance run and self-test
exposed a missing operation input in the detached document set. The provenance loader
now includes that input. Results below reflect the corrected runs.

| Command | Result |
|---|---|
| `git status -sb`, `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Clean start, matching base above, historical tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `python3 -B "$F/capital_exposure_mutation_provenance_support.py"` | Both maps regenerated |
| `python3 -B -m unittest discover -s "$F" -t "$F" -p "test_capital_${suite}.py"` | Passed exposure_mutation_provenance 48, default_sibling_reads 2, terminal_capacity_vectors 10, frozen_claim_invariants 55, companion_evidence_index 57 |
| `python3 -B -m unittest discover -s "$F" -t "$F"` | 546 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `cd runtime` then `cargo fmt --all -- --check` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | Each stopped with exit 101 in runtime because the offline index lacked duckdb for kix-analytics-audit |
| `cargo generate-lockfile --offline` then the same three commands in a temporary workspace containing copies of kix-kernel and kix-types | Passed 139 tests and Clippy. Normal tree contained only kix-types under kix-kernel. This fallback used a separate lockfile and leaves full workspace resolution unverified. |
| `python3 -B "scripts/check_${check}.py"` and the same command with `--self-test` | All nine pairs below passed, including 17 provenance controls |
| `sha256sum docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.{json,md}` before regeneration, then `sha256sum --check` | Both byte-identical |
| `git diff --check` and `git diff --exit-code HEAD -- runtime/crates/kix-kernel reference/v0.3-rc1 "$F/fixtures" .aiops docs/tasks .github` | Clean |

Checker names were `capital_exposure_mutation_provenance`, `capital_fact_binding_matrix`,
`capital_adverse_outcome_index`, `capital_read_gap_decision_evidence`, `docs_index`,
`ci_test_discovery`, `ci_checker_wiring`, `openapi_contract` and `integration_gate_openapi`.

Group membership and aggregate reads remain NOT_BOUND with repair NONE.
Caller labels confer no authority. Pool membership, limits, netting and visibility
remain UNDETERMINED with Astra. Legal responsibility remains UNDETERMINED with
User/legal. External Capital acceptance remains UNVERIFIED. This local evidence
makes no production, durability, live funds, finality or merge claim.
