# Builder validation for Capital statement movement scope

The supervisor-supplied node `plan-capital-statement-movement-scope` is the task
input. The node has no issue or task file. The branch is
`agent/kix-plan-capital-statement-movement-scope`. Its starting HEAD and cached
`origin/main` both resolve to `17aa370b2a3d54120683d8588ad44c391eb08108`, with
zero delta. The supervisor prohibited network and GitHub actions. The local
baseline therefore uses the cached ref. Implementation is in the working tree.

## Coverage and results

| Acceptance | Existing coverage | Evidence added |
| --- | --- | --- |
| Two settlement-qualified source lookups in each fresh history | Sufficient for individual call forwarding in `test_statement_adapter.py::StatementAdapterTests.test_one_fetch_exact_forwarding_and_same_response_or_error_object`. The paired case was uncovered. | `test_paired_histories` verifies the ordered lookup pairs, their records and accepted commit keys and bodies. |
| Attribute each equal-gross commit, face and advance | Partial in `test_capital_reobserved_commit_movement.py::CapitalReobservedCommitMovementTests.test_reobserved_commit_movement` and `test_capital_equal_gross_claim_binding.py::CapitalEqualGrossClaimBindingTests.test_equal_gross_claim_binding`. | Each complete commit claim matches its own journaled offer face. The draw receipt, frozen claim and advance view carry the settlement, claim, trade, or draw identity appropriate to each view. |
| Compare the same group total across both histories | Sufficient for the generic formulas in `test_shared_exposure_contract.py::SharedExposureContractTests.test_aggregation_formulas_over_exposed_values_only`. The label comparison was uncovered. | Direct reads of A and B give 40,000 and 50,000 KRW outstanding with zero repaid. Both group observations contain two claims and two advances and report 90,000 KRW outstanding. |
| Reject movement-only collapse and exchanged commits | Uncovered for two accepted equal-gross commits with a common label. | `test_movement_only_collapse_fails` rejects a missing settlement-qualified record at the same group total. `test_statement_movement_scope_crossed_commit_receipts` rejects swapped references and payloads even when both receipt pins are refreshed. |
| Discover the qualified vectors | The companion-index suite covers pin and pointer checks for prior families. | Two cases and 22 observation pointers join the Class B inventory. |

## Changed paths

- `reference/credit_advance_f04/fixtures/capital_statement_movement_scope_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_statement_movement_scope.py`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `docs/README.md`
- `validation/2026-12-06-plan-capital-statement-movement-scope/README.md`

## Protected bytes and evidence pins

| Artifact | Observed identity before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | All 108 tracked-file checksums match. Manifest SHA-256 `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b`. |
| `capital_cross_claim_history_v1.json` | SHA-256 `60d6625b602743f0d4ee6a6a3f0bc7b7d9ed33f9604fdca69af51d45190e5d41` |
| `capital_reobserved_commit_movement_vectors_v1.json` | SHA-256 `93c923fbd2798a9be0eeaf2a95d3188cb011993b5d5542c891f91a994bf0ac44` |

The new vector has 49,122 bytes and SHA-256
`dafd6a72e591ed0c8c0e08fd912ef296fc1179210e37a72b1ccac56c6e35a4e7`.
Both index pins use Git blob `b597f4d3f4a0903fd677921f6e3f61028f05da9b`.

## Commands and observed results

In the unittest rows, `credit` denotes `reference/credit_advance_f04` and
`settlement` denotes `reference/settlement_f01_f03`. Rust ran on toolchain
`1.98.1`. Focused Python tests used 3.13.5, followed by Python 3.12.15 for the
workflow commands.

| Command | Observed result |
| --- | --- |
| `git status --short --branch` and `git rev-parse HEAD origin/main` | Clean at start. Cached main and task branch had the same SHA. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3 -B -` with `history_inputs`, `replay` and `canonical` | Wrote the canonical paired fixture. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3 -B -` with `_expected_associations` and `_pin` | Appended two ordered cases and 22 observations. Inventory is 45 packs, 533 entries, 325 observations and 12 supporting entries. |
| `python3 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_statement_movement_scope.py` | 2 passed. |
| `python3 -B -m unittest discover -s "$settlement" -t "$settlement" -p test_statement_adapter.py` | 10 passed. |
| `python3 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_companion_evidence_index.py` | 45 passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03` and `credit_advance_f04` | 225 settlement and 404 F04 tests passed. |
| The same discovery command for `booking_resale_admission`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | All passed, with 1,138, 182, 397, 86, 28 and 99 tests respectively. |
| Inline `python3.12 -B -` executing the `Stdlib offline document checks` run block from `.github/workflows/protocol.yml` with Python 3.12 | All 69 commands exited 0, including the docs index, CI discovery and settlement and credit evidence-map checks and their self-tests. The advisory Cargo cache check reported 16 of 378 archives present. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each with and without `--self-test` | All four commands exited 0. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 66 passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency gates passed. 7 architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Exit 0. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings`, and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Each exited 101 before build. The local crates.io index lacks `duckdb`, required by the workspace's `kix-analytics-audit`. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Both exited 101 at the same dependency resolution step. |
| Inline `CARGO_NET_OFFLINE=true python3.12 -B -u -` with `copytree`, `diff -qr`, `cargo generate-lockfile --offline` and `tomllib` | All six copied crates matched the worktree byte for byte and all six package records matched `runtime/Cargo.lock`. |
| `cargo test -p kix-kernel --quiet --locked --offline` and `cargo test --workspace --quiet --locked --offline` in the temporary workspace | 139 kernel tests passed across 9 targets. 332 tests passed across 43 targets in the offline subset. |
| Both Clippy commands with `--locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | Both Clippy checks passed. The kernel tree listed `kix-types` as its sole normal dependency. |
| `git hash-object --no-filters`, `git ls-files -z reference/v0.3-rc1`, `sha256sum`, `cmp` and `git diff --exit-code HEAD -- <protected paths>` | Kernel blobs, both predecessor pins and the reference manifest match. Protected-path diff exited 0. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` with `git show HEAD:<index>`, `_pin` and `_resolve` | Prior index bytes match, both new pins match and all 22 Markdown pointers resolve. |
| `git diff --check` and `git status --short --untracked-files=all` | Whitespace check passed. Exactly the eight paths listed above changed. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` checking the inventory, untracked-file whitespace and the paired inputs | Exactly eight listed paths, clean whitespace, and B's `movement_id` is the sole input difference. |

## Deviations and remaining gates

The full Rust workspace needs a populated offline cache. The substitute covers
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. `kix-analytics-audit` and `kix-bcs1`
remain outside the substitute. Hosted dependency setup, storage probes and
Move/ZK localnet jobs are outside the verification for these changed paths.
The planner log path was unavailable locally. The supplied design and pinned
fixtures were the builder inputs.

The local mock establishes settlement-qualified attribution. Class B evidence
leaves external cash reconciliation `UNDETERMINED` pending provider evidence
and external Capital acceptance `UNVERIFIED`. The 120,000 KRW limit comes from
H1, and product limits remain `UNDETERMINED` with Astra. The checks exercised
synthetic in-memory flows and leave production operation, funds, PG/bank/KYC,
chain finality, compliance, durability and distributed fencing unverified.
The replay found zero contract violations. Provider-level transfer identity
remains outside the fixture's semantics.

The supervisor owns the implementation and final task commits. Both exact-head
workflow run IDs, statuses and conclusions are pending, and A2 non-author
review is pending. This working-tree delivery has no merge or post-merge run.
