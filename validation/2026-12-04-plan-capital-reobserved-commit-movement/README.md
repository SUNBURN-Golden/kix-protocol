# Capital reobserved commit movement

Task `plan-capital-reobserved-commit-movement` uses the supervisor-supplied
node spec and design as its task input. It has no issue or `docs/tasks/`
file. Its predecessors are `plan-capital-later-statement-vectors` and
`plan-local-settlement-statement-adapter`.

The clean starting branch `agent/kix-plan-capital-reobserved-commit-movement`
and cached `origin/main` both resolved to the design base
`654999b1369c86b2c7b625d55fba14ba891da1e9`. The supervisor's offline rule
superseded the startup fetch. Remote main freshness is unverified. The
planner log directory was unavailable locally. The supplied task input
included the node spec and design.

## Existing coverage and added evidence

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Original-key replay returns its first snapshot and appends nothing | Sufficient in isolation. `StatementAdapterTests.test_replay_fetches_each_time_returns_first_snapshot_after_later_changes`. | Compare the entire replay receipt with the pinned original receipt and the entire checkpoint with the frozen L1 start. |
| Fresh key repeats the same movement and appends one accepted entry | Sufficient in isolation. `StatementAdapterTests.test_duplicate_movement_and_conflicting_binding_match_direct_fsm`. | Verify the four-entry prefix and the complete fifth journal entry. Compare the settlement view, allowing the accepted entry count to advance to five. |
| Distinct movement exceeds the open receivable and appends nothing | Sufficient in isolation. `SettlementRejectionAtomicityTests.test_observe_statement_exceeds_open_receivable_leaves_no_trace`. | Check the complete refusal envelope and public state against the preceding checkpoint. |
| Frozen F04 data and shared exposure across the three calls | Partial. `CapitalLaterStatementVectorTests.test_frozen_credit_and_observers` exercises the original L1 history. | Compare all eight L1 setup receipts and the initial snapshot with the predecessor vector. Verify the full claim, credit and exposure at every checkpoint. |
| Reject counting the repeated movement as cash | Uncovered for this history. | `test_repeated_movement_as_cash_fails` passes the observed claim and then rejects the 120,000 KRW sum of the two journal amounts. |
| Receipt-to-journal navigation | Partial. The existing companion index checks the other pack families. | Index three cases and fourteen observations. Reject crossed journal pointers that still resolve and a substituted commit key in the rehashed observation entry. |

The accepted settlement journal lengths are 4 → 4 → 5 → 5. Every checkpoint
retains 60,000 KRW confirmed cash, 40,000 KRW open receivable, 100,000 KRW
frozen open face and 15,000 KRW outstanding on `adv-1`.
[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-reobserved-commit-movement) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#reobserved-commit-movement)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_reobserved_commit_movement_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_reobserved_commit_movement.py`
- `validation/2026-12-04-plan-capital-reobserved-commit-movement/README.md`

## Local commands and results

Python ran with `-B` under Python 3.12.15. In the commands below,
`$credit` denotes `reference/credit_advance_f04` and `$settlement` denotes
`reference/settlement_f01_f03`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean starting worktree. Both refs matched the design base. |
| `python3.12 --version` and `cargo --version` | Python 3.12.15 and Cargo 1.98.1. |
| `python3.12 -B -m unittest discover -s "$settlement" -t "$settlement" -p test_statement_adapter.py` | 10 passed. |
| `python3.12 -B -m unittest discover -s "$settlement" -t "$settlement" -p test_settlement_rejection_atomicity.py` | 113 passed. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_later_statement_vectors.py` | 4 passed. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using `replay_comparison` and `canonical` | Wrote a 54,604-byte vector with settlement journal lengths 4 → 4 → 5 → 5. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_reobserved_commit_movement.py` | 2 passed. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using `_pin`, `_expected_associations` and `validate_index` | Appended three entries and fourteen observations. The earlier index bytes matched after dropping the new pack in memory. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_companion_evidence_index.py` | 39 passed, including the crossed journal reference and substituted key controls. |
| `python3.12 -B -m unittest discover -s "$suite" -t "$suite"` for `$settlement` and `$credit` | 225 settlement and 388 F04 tests passed. |
| `python3.12 -B "scripts/$check.py"` and `python3.12 -B "scripts/$check.py" --self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_settlement_evidence_map`, `check_credit_evidence_map` and `check_ci_checker_wiring` | All ten commands passed. Discovery reaches all 54 F04 test files. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all 7 architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed on the full workspace. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Exit 101 during resolution. The local index lacks `duckdb`, a dependency declared by `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 101 for the same offline resolution error. |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Exit 101 for the same offline resolution error. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` | Exit 101 for the same offline resolution error. |
| `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Exit 101 for the same offline resolution error. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The local cache contained 16 of 378 locked registry archives. |
| `python3.12 -B -` using `TemporaryDirectory`, `copytree`, `diff -qr` and `tomllib` | Verified six crate copies and their original lockfile entries in a temporary workspace under `.local/`. |
| `cargo test --manifest-path "$copied_manifest" -p kix-kernel --quiet --locked --offline` and `cargo clippy --manifest-path "$copied_manifest" -p kix-kernel --all-targets --locked --offline -- -D warnings` | 139 tests passed. Clippy passed. |
| `cargo tree --manifest-path "$copied_manifest" -p kix-kernel --edges normal --locked --offline` | Passed. The sole normal dependency was `kix-types`. |
| `cargo test --manifest-path "$copied_manifest" --workspace --quiet --locked --offline` and `cargo clippy --manifest-path "$copied_manifest" --workspace --all-targets --locked --offline -- -D warnings` | 332 tests passed across the six crate copies. Clippy passed. |
| `sha256sum` and `git hash-object --no-filters` on the new vector | SHA-256 `93c923fbd2798a9be0eeaf2a95d3188cb011993b5d5542c891f91a994bf0ac44` and Git blob `558d3de1ac8abd51fe58fbf49bfb075678061c2f` match both index pins. |
| `git hash-object`, `git rev-parse HEAD:<path>`, `git ls-files -z` piped to `xargs -0 sha256sum`, `cmp`, and `git diff HEAD --exit-code` on protected paths | Both locked blobs matched. The 110-file manifest matched before and after, covering the 108 archived files and both L1 inputs. Protected paths had no diff. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -B -` checking the path list, new-file whitespace, and the original index bytes | Passed. Exactly the eight listed paths changed. |

## Protected bytes

| Path | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` and both L1 fixtures | Combined SHA-256 manifest digest `cfeb1b51385c57c72115ebc1485ed7ce12e390e079faa768efed34883d36e370` |
| `capital_later_statement_v1.json` | SHA-256 `1d0e7e806258b3bdaca08da0d4486fcdaf119fdb41470ac48f4df4602821ae4b` |
| `capital_later_statement_vectors_v1.json` | SHA-256 `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` |

## Deviations and remaining gates

The offline Rust substitute covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
Full-workspace Rust testing and Clippy remain unverified for
`kix-analytics-audit` and `kix-bcs1`. The CI steps that require dependency
bootstrap, hosted infrastructure, Move, storage probes or ZK localnet
runs were outside the local checks for these paths.

The fresh-key append for an identical movement characterizes the current
mock. The contract does not prescribe that exact journal treatment. The
trace found zero explicit contract violations. This source-informed Class B
evidence covers in-memory synthetic inputs. Real funds, PG/bank/KYC, public
endpoints, Sui testnet/mainnet, durability, distributed fencing, production
runtime, legal compliance and exposure or repair authority are outside its
verification scope. Product limits, tolerances and recalculation policy
remain `UNDETERMINED` with Astra. Legal responsibility remains
`UNDETERMINED` with User/legal. External Capital acceptance remains
`UNVERIFIED`.

The builder handoff is an uncommitted worktree. Implementation and final
task commit SHAs are pending supervisor publication. A2 non-author review
is pending. Exact-head KTX kernel and KIX protocol CI run IDs, statuses and
conclusions are unavailable. Merge SHA and post-merge CI are inapplicable.
