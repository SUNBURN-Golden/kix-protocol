# Capital equal member substitution

Task `plan-capital-equal-member-substitution` uses the supplied node brief.
There is no issue or task file. The observed local origin/main and branch HEAD
were both `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibits
network access and owns publication, final SHA and hosted CI.

## Coverage before this change

Paths below are relative to `reference/credit_advance_f04/`.

| Requirement | Prior coverage | Evidence added |
|---|---|---|
| Source replay and final views | Partial in `test_settlement_credit_boundary.py::SettlementCreditBoundaryTests.test_vector_pack_replays_exactly` | Pin both raw files and rederive the final views after all 17 steps |
| Capacity once per claim | Sufficient in `test_shared_exposure_contract.py::SharedExposureContractTests.test_all_scenarios_replay_to_expected` | Apply it to the full S6 control |
| Different IDs at equal totals | Uncovered | Compare complete singleton reports excluding only the ID list |
| Crossed references | Partial in `test_capital_omitted_exposure_members.py::CapitalOmittedExposureMembersTests.test_source_pins_and_pointer_identities` | Reject swapped references and results including freshly pinned detached copies |
| Unchanged state | Partial in `test_capital_shared_exposure_reconcile_completeness.py::CapitalSharedExposureReconcileCompletenessTests.test_state_and_journals_unchanged` | Compare both states, journals, live views, frozen claim and arguments at each case |
| Discovery and map coverage | Uncovered for this family | Three companion entries, one unbound fact, three C6 checks and explicit provenance skips |

The [guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-equal-member-substitution)
explains how to distinguish the reports. The observer accepts both lists.
Membership is caller-supplied. Authoritative membership, reconciliation
completeness and refund binding remain unresolved. No contract violation
was observed. Product limits and tolerance remain UNDETERMINED with Astra.
No external acceptance, execution, durability or production claim follows.

## Local verification

Commands used Python 3 with `PYTHONDONTWRITEBYTECODE=1`. F04 commands ran
in `reference/credit_advance_f04` or used that path from the root.

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD`, `git status -sb` | Same SHA above, clean start on `agent/kix-plan-capital-equal-member-substitution` |
| `python3 -m unittest test_capital_equal_member_substitution` | Initial two errors exposed the observer’s bare report. Wrapped it in the fixture’s ok envelope and all 3 passed |
| `python3 settlement_credit_boundary_vectors.py \| cmp - fixtures/settlement_credit_boundary_vectors_v1.json`, `python3 shared_exposure.py --check` | Byte match and pass |
| `python3 capital_frozen_claim_invariant_support.py`, `python3 capital_exposure_mutation_provenance_support.py` | Rebuilt both maps, 1,096 units each, zero findings |
| `python3 -m unittest test_capital_{equal_member_substitution,omitted_exposure_members,shared_exposure_reconcile_completeness,companion_evidence_index,frozen_claim_invariants,exposure_mutation_provenance}` | 169 ran, two stale skip counts for C7 and C8. Each increased by three because reports lack obligations and variance |
| `python3 -m unittest test_capital_frozen_claim_invariants test_capital_equal_member_substitution` | 59 passed after correction. Full F04 below includes all six suites |
| `python3 -m unittest discover -s "reference/$suite" -t "reference/$suite"` | All passed. settlement_f01_f03 225, booking_resale_admission 1190, credit_advance_f04 548, ai_delegation 182, token_reward 397, provider_facts 86, payment_effects 28, economics 99 |
| `python3 -m unittest integration_gate.test_offline_limits` | 89 passed |
| `python3 -B -m unittest durable.test_pure onsale.test_pure authenticated_export.test_pure analytics_audit.test_admission analytics_audit.test_report` | 151 passed |
| `python3 "$file" $flag` for each line matching `^ +python3 scripts/check_` in `.github/workflows/protocol.yml` | All 97 passed including self-tests. Matrix has 57 families, 134 cells, 24 unbound. Adverse index retains 95 unbound outcomes |
| In runtime, `cargo fmt --all -- --check` | Passed |
| In runtime, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline` | Each exited 101 during resolution. The offline registry lacks duckdb required by kix-analytics-audit. No kernel test or lint result |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after, respectively `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `git rev-parse HEAD:reference/v0.3-rc1`, `git diff --exit-code HEAD -- reference/v0.3-rc1`, `git status --porcelain --untracked-files=all -- reference/v0.3-rc1` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, unchanged |
| `git diff --check` | Passed |

No fetch, commit, publication or merge. No hosted KTX or KIX run ID or
conclusion exists for these uncommitted changes. A2 non-author review and
both exact-head workflows remain delivery gates.

## Changed paths

```text
docs/README.md
docs/status/CAPITAL_ADVERSE_OUTCOME_INDEX_V1.json
docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json
docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md
docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json
docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md
docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json
docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.md
docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json
docs/status/CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.md
docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.json
docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.md
docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json
docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md
reference/credit_advance_f04/test_capital_companion_evidence_index.py
reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py
reference/credit_advance_f04/test_capital_frozen_claim_invariants.py
scripts/check_capital_fact_binding_matrix.py
reference/credit_advance_f04/fixtures/capital_equal_member_substitution_vectors_v1.json
reference/credit_advance_f04/test_capital_equal_member_substitution.py
validation/2026-12-27-plan-capital-equal-member-substitution/README.md
```
