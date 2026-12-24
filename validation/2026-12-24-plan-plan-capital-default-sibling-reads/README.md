# T2 default and sibling reads

Node `plan-plan-capital-default-sibling-reads` uses the supervisor's inline
task and design plan. There is no issue or repository task document.
Local `origin/main` and branch `agent/kix-plan-plan-capital-default-sibling-reads`
both resolved to `51eb6daf67e7b69cc47794eb53a28ffb5d215761` before and after.
The supervisor prohibited network access and publication, so there was no fetch.
This worktree has no new implementation or final commit. A2 non-author review
and exact-head KTX and KIX runs remain pending with the supervisor. There are
no CI run IDs, merge commit or post-merge results.

## Coverage and result

Paths below use `F=reference/credit_advance_f04`.

| Requirement | Prior coverage | Evidence added |
|---|---|---|
| Default retention, refusals, replay | Sufficient for direct T2 in `$F/test_capital_terminal_capacity_vectors.py`, tests `test_default_retains_shared_exposure` and `test_historical_receipts_and_restore` | Compare all history responses and credit state with pinned T2. Run the two local-only reconciliation steps directly on the same machine. |
| Published views, frozen facts, capacity and membership | Partial in `$F/test_capital_sibling_draw_reads.py` for P1 and direct T2 | `CapitalDefaultSiblingReadTests.test_socket_free_replay` checks twelve reads at 12, 13 and 14 journal entries, all five machines around reads and four repeated reads after receipt replay. |
| Crossed identities, stale views and references | Missing for routed T2 | `test_detached_substitutions` and `test_default_sibling_crossed_reads` reject swaps, stale sibling or receipt content, crossed cuts, stale watermark and doubled reservation. |
| Discovery and downstream invariants | Partial for previous inventory | Add three cases and fifteen observations. Frozen map checks 18 new units. Provenance skips all 18 without predecessor links. |

The caller supplies the two eligible members. The defaulted advance retains
50,000 KRW. Its sibling falls from 30,000 to 20,000 only after repayment.
The claim stays reserved once at 100,000. Confirmed cash remains 97,000 and
recovery due zero. Receipt replay retains the original default result and
cannot report current sibling exposure. Group membership and sum remain
NOT_BOUND with repair NONE. No contract violation or new undefined behavior
was found. Pool membership, limits, netting and visibility remain UNDETERMINED
with Astra and legal responsibility with User/legal. This synthetic,
source-informed evidence establishes no external acceptance, live execution,
durability, finality, production readiness or semantic qualification.

## Local evidence

| Command or command pattern | Result |
|---|---|
| `git status -sb`, `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Clean start, base above, historical tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after match `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `python3 -B -m unittest discover -s "$F" -t "$F" -p "test_capital_${suite}.py"` | terminal_capacity_vectors 10, sibling_draw_reads 3, default_sibling_reads 2, companion_evidence_index 57, frozen_claim_invariants 55, exposure_mutation_provenance 44 passed. Two initial frozen-map skip counts failed and passed after adding 18 C7 and C8 skips each. |
| `python3 -B $F/capital_frozen_claim_invariant_support.py` and `python3 -B $F/capital_exposure_mutation_provenance_support.py` | Regenerated both map pairs from 1,093 units. Frozen 869 checked, 224 skipped. Provenance 292 checked, 801 skipped. Both zero findings. |
| `python3 -B -m unittest discover -s "$F" -t "$F"` | 542 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `python3 -B scripts/check_${check}.py` and same with `--self-test` for each checker below | All ten checks and ten self-tests passed |
| `cd runtime` then `cargo fmt --all -- --check` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | Each exited 101 in runtime. The offline index lacks duckdb for kix-analytics-audit. |
| Temporary worktree-local workspace with byte copies of kix-kernel and kix-types, resolver 2, `cargo generate-lockfile --offline` then the same three commands | 139 tests passed, Clippy passed, tree showed only kix-types. This used a separate lockfile and does not verify runtime workspace resolution. |
| `git diff --check` and `git diff --exit-code HEAD -- reference/v0.3-rc1 runtime .aiops docs/tasks .github` | Clean. T2 and P1 source fixtures and tests also unchanged. |

Checker names follow the invocation above.

- capital_fact_binding_matrix
- capital_adverse_outcome_index
- capital_read_gap_decision_evidence
- capital_exposure_mutation_provenance
- docs_index
- ci_test_discovery
- ci_checker_wiring
- openapi_contract
- integration_gate_openapi
- integration_gate_contract_evidence_map

The adverse and read-gap records required JSON pin updates only. Their Markdown
mirrors contain no affected digest or changed outcome. The 95 adverse outcomes
and three unresolved gaps remain unchanged.

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json`
- `docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md`
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json`
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.md`
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`
- `docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md`
- `docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`
- `scripts/check_capital_fact_binding_matrix.py`
- `reference/credit_advance_f04/fixtures/capital_default_sibling_reads_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_default_sibling_reads.py`
- `validation/2026-12-24-plan-plan-capital-default-sibling-reads/README.md`
