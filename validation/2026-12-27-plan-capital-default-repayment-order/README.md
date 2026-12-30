# plan-capital-default-repayment-order

The supervisor supplied the node and design inline. There is no issue or
task file. The local origin/main, starting HEAD and unchanged ending HEAD
are `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. Network access and Git
publication were excluded by the supervisor. No fetch, implementation commit,
PR, hosted KTX or KIX run, independent A2 review or merge took place.

## Coverage and results

- Partial coverage came from
  `test_capital_terminal_capacity_vectors.py::CapitalTerminalCapacityVectorTests.test_default_retains_shared_exposure`
  and `test_historical_receipts_and_restore`. T2 repays first and later changes
  adv-2. `test_capital_default_sibling_reads.py` compares reads across that change.
- Existing settlement replay, public snapshots, journal restore and shared
  exposure arithmetic were sufficient and reused. The paired ordering,
  identical initial evidence, repeated refusal and swapped-branch controls
  lacked direct coverage. The [new tests](../../reference/credit_advance_f04/test_capital_default_repayment_order.py)
  check these gaps using separate machines, the same 15 setup steps and seven
  operations per history. The companion test also rejects crossed snapshot refs.
- D1 accepts 20,000 KRW before default. D2 refuses it twice with
  `TERMINAL_IMMUTABLE`. The retained advance balances are 50,000 and 70,000,
  with adv-2 unchanged at 30,000. Group totals of 80,000 and 100,000 differ
  by exactly the payment. Both retain 100,000 reserved, zero residual,
  97,000 confirmed cash and zero recovery due. Neither admits adv-3.
- Reconciliation matches 13 and 12 accepted entries respectively. Restoring
  with the settlement source reproduces both final snapshots. Rejected
  receipts and reconciliation caches are tested only in the original machine.
  No collection, repair, external execution or policy choice occurs.
- The companion index adds 44 entries and 18 observations. C1–C7 apply to
  58 of 62 units collectively. C8 lacks variance fields. I1–I5 collectively
  check 34 units. Both maps report zero findings and zero class B observations.
  The adverse index has a fixed family list. Only dependent pins changed
  there. The read-gap record includes two new references to unbound facts.
  No contract discrepancy was observed.
- This source-informed synthetic evidence establishes no real repayment,
  product terms, durable replay, production capability or merge readiness.
  Independent A2 review and exact-head hosted verification remain outstanding.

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
- `docs/status/CAPITAL_READ_GAP_DECISION_EVIDENCE_V1.md`
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_default_repayment_order_v1.json`
- `reference/credit_advance_f04/fixtures/capital_default_repayment_order_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_default_repayment_order.py`
- `reference/credit_advance_f04/test_capital_exposure_mutation_provenance.py`
- `reference/credit_advance_f04/test_capital_frozen_claim_invariants.py`
- `scripts/check_capital_fact_binding_matrix.py`
- `validation/2026-12-27-plan-capital-default-repayment-order/README.md`

## Local verification

From the repository root, `F=reference/credit_advance_f04`. Artifact preparation
used inline `python3 -B` with T2 arithmetic, terminal replay, canonical JSON,
companion association helpers and both map support modules' `write_map()`.
Tests only read expected artifacts.

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD`, `git status -sb` | Same local base and branch head above, initially clean |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after match `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` respectively |
| `git diff --exit-code HEAD -- reference/v0.3-rc1`, `git diff --check` | Clean |
| `python3 -B -m unittest discover -s "$F" -t "$F" -p "test_capital_${suite}.py"` | Passed terminal_capacity_vectors 10, default_sibling_reads 2, default_repayment_order 8, companion_evidence_index 58, frozen_claim_invariants 55, exposure_mutation_provenance 44. Initially two stale skip assertions failed. C7 added 40 missing-field skips and C8 added 62. |
| `python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | 551 passed |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 89 passed |
| `python3 -B scripts/check_${check}.py` and each with `--self-test` | All 11 checks and 11 self-tests below passed after adding the missing shared exposure and reconciliation references flagged by the read-gap checker |
| In runtime, `cargo fmt --all -- --check` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | Each exited 101 in runtime. Missing offline duckdb index entry for kix-analytics-audit. |
| `cargo test --offline --workspace --locked`, `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` | Same resolution failure, exit 101 |
| Temporary worktree-local workspace with byte copies of kix-kernel and kix-types, resolver 2, `cargo generate-lockfile --offline` and the three kernel commands above | First flat layout failed five contract tests. Preserving runtime/crates depth for relative verification outputs yielded 139 passing tests, clean Clippy and only kix-types in the tree. Separate lockfile, no full workspace claim. |

Checker names are `capital_fact_binding_matrix`, `capital_adverse_outcome_index`,
`capital_read_gap_decision_evidence`, `capital_exposure_mutation_provenance`,
`credit_evidence_map`, `docs_index`, `ci_test_discovery`, `ci_checker_wiring`,
`openapi_contract`, `integration_gate_openapi` and
`integration_gate_contract_evidence_map`.
