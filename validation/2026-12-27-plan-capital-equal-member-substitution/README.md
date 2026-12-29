# Capital equal member substitution

Task `plan-capital-equal-member-substitution` uses the supplied node brief.
There is no issue or task file. The PR base (`origin/main`) is
`5369a15ddae430bec22f4404ecbfd6806d2d41b5`, and the prior PR head before this
validation update was `a99fffc09c0e101c42f1cc9109848f2fba54804b`. The
supervisor prohibits git/network access and owns commit, publication, PR
description updates, final SHA and hosted CI.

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

Commands ran on the current worktree (PR #706 on base
`5369a15ddae430bec22f4404ecbfd6806d2d41b5`, updating head
`a99fffc09c0e101c42f1cc9109848f2fba54804b`) using Python 3 with
`PYTHONDONTWRITEBYTECODE=1` and `-B`. F04 commands ran in
`reference/credit_advance_f04` or used that path from the repository root.

| Command | Result |
|---|---|
| `python3 -B -m unittest test_capital_equal_member_substitution` | 3 passed |
| `python3 -B settlement_credit_boundary_vectors.py \| cmp - fixtures/settlement_credit_boundary_vectors_v1.json`, `python3 -B shared_exposure.py --check` | Byte match and pass |
| `python3 -B -m unittest test_capital_equal_member_substitution test_capital_omitted_exposure_members test_capital_shared_exposure_reconcile_completeness test_capital_companion_evidence_index test_capital_frozen_claim_invariants test_capital_exposure_mutation_provenance` | 170 passed. Both committed maps match fresh recomputation over 58 packs and 1,158 units each with zero findings and zero class_b (`CAPITAL_FROZEN_CLAIM_INVARIANTS_MAP_V1.json`: 930 checked, 228 skipped; `CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json`: 326 checked, 832 skipped) |
| `python3 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | All passed. `settlement_f01_f03` 225, `booking_resale_admission` 1190, `credit_advance_f04` 557, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, `economics` 99 |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `python3 -B -m unittest durable.test_pure onsale.test_pure authenticated_export.test_pure analytics_audit.test_admission analytics_audit.test_report` | 151 passed |
| Every `python3 scripts/check_*` and `python3 validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` command in `.github/workflows/protocol.yml` (99 commands total: 97 `scripts/check_*` plus 2 consumer-binding-index commands) | All 99 passed including self-tests. Matrix has 58 families, 8 facts, 3 reads, 139 cells, 26 unbound. Adverse index retains 95 unbound outcomes across 8 families. Read-gap decision evidence has 3 gaps, 26 cells, 41 adverse, 11 pins. Exposure mutation provenance confirms 58 packs, 1,158 units, 326 checked, 832 skipped, 0 findings |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| In `runtime/`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline` | Each exited 101 during offline resolution (`no matching package named 'polars' found` required by `kix-analytics-audit`). No local kernel test or lint result |
| Python SHA-1 git-blob verification (and `test_locked_kernel_blobs_match_agents_md_section_4` in both invariant/provenance suites) for `runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Matched locked blobs `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |

No git command, fetch, commit, publication or merge was performed in this
session. No hosted KTX or KIX run ID or conclusion exists for these uncommitted
changes. Updating the PR description to match PR base
`5369a15ddae430bec22f4404ecbfd6806d2d41b5` and the published head SHA, A2
non-author review, and both exact-head workflows remain delivery gates.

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
