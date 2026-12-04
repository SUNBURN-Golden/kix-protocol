# Capital distribution receipt replay validation

Task `plan-capital-distribution-receipt-replay` uses the supplied node
specification and design from planner run `1796376160`. The planner log path
was absent locally. The node has no issue or task document under `docs/tasks/`.
The starting worktree was clean on `agent/kix-plan-capital-distribution-receipt-replay`.
Its base, starting HEAD and cached `origin/main` all resolved to
`688e1cd2612c4b4734eada981f4cb17e2b7a189b`. The supervisor prohibited network
actions, so the startup fetch was omitted and remote freshness is unverified.

## Coverage before this addition

| Acceptance | Existing coverage | Added evidence |
| --- | --- | --- |
| Replay `dist-1` when later cash is available | Partial. L1 `test_statement_identity_and_replay` replays `stmt-2`. Settlement `test_partial_refund_distribution_survives_replay_and_is_not_a_clawback` checks `dist-2` replay with zero cash available. | `test_distribution_receipt_replay` compares the complete replay receipt to the original `dist-1` receipt with the duplicate flags set. The receipt retains the 60,000 KRW organizer effect and five-entry view. The live seven-entry snapshot, including 37,000 KRW undistributed, matches the checkpoint. |
| Apply `dist-2` in the same order | Sufficient. L1 `test_complete_history_vectors` and `test_checkpoint_arithmetic` already cover the original `dist-2` receipt, journal and allocation. | The second branch reuses the pinned result and snapshot. It verifies one accepted append, allocation of 35,000 and 2,000 KRW, and zero remaining cash. |
| Preserve the refund and frozen F04 exposure | Partial. L1 `test_checkpoint_arithmetic` and `test_frozen_credit_and_observers` cover the original history. | Both branches preserve the 10,000 KRW requester refund obligation with zero accepted, the full frozen F04 snapshot and shared exposure, and 15,000 KRW drawn and outstanding on `adv-1`. |
| Reject treating the historical effect as new allocation | Uncovered for this history. | `test_historical_effect_as_new_allocation_fails` feeds the replay receipt's real 60,000 KRW organizer effect to the per-payee balance-delta check. The check rejects it against zero newly allocated KRW. |
| Navigate from each receipt to its own current claim | Uncovered for these branches. | `test_distribution_receipt_replay_crossed_references` swaps resolvable receipt pointers and current claim pointers in separate detached copies. The index validator rejects both swaps. |

L1 setup receipts and all four command results leading to the shared checkpoint
are checked against the pinned L1 output on fresh machines for each branch.
[Settlement contract §9.3](../../docs/contracts/SETTLEMENT_DISTRIBUTION_F01_F03.md#93-멱등키) · [L1 tests](../../reference/credit_advance_f04/test_capital_later_statement_vectors.py) · [Settlement tests](../../reference/settlement_f01_f03/test_settlement_fsm.py) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#distribution-receipt-replay)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_distribution_receipt_replay_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_distribution_receipt_replay.py`
- `validation/2026-12-04-plan-capital-distribution-receipt-replay/README.md`

## Local verification

`$credit` denotes `reference/credit_advance_f04`. The Python reference suites
use the CI minor version, Python 3.12.15. The installed Cargo is 1.98.1.

| Command | Actual result |
| --- | --- |
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean worktree. Both refs matched the design base. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using `validate_fixture` and `canonical` | Built a 39,657-byte canonical pack from pinned L1 arguments and expected results. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using `_pin`, `_expected_associations` and `validate_index` | Appended two result entries and eight observations. Prior index bytes matched with the new pack removed in memory. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_distribution_receipt_replay.py` | 2 passed, including the historical-effect control. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_later_statement_vectors.py` | 4 passed. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_companion_evidence_index.py` | 40 passed. The index contains 40 families, 524 entries and 267 observations plus 12 supporting entries. |
| Initial full-suite loop with `python3.12 -B -m unittest discover` | Two attempts were interrupted during F04 with exit 130 before the remaining suites. The first loop included a later HTTP integration step with loopback sockets. The second omitted it and was stopped to apply CI's bytecode suppression to child processes as well. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | 2,541 passed across all eight CI reference suites. `credit_advance_f04` 391, `settlement_f01_f03` 225, `booking_resale_admission` 1,133, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28 and `economics` 99. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B "scripts/$check.py"` and the same with `--self-test` | All 14 runs passed for `check_docs_index`, `check_ci_test_discovery`, `check_settlement_evidence_map`, `check_credit_evidence_map`, `check_ci_checker_wiring`, `check_openapi_contract` and `check_integration_gate_openapi`. Discovery reaches all 55 F04 test files. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed and 7 architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Exit 101 before compilation. The offline index lacks `duckdb`, declared by `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 101, same resolution failure. |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Exit 101, same resolution failure. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` | Exit 101, same resolution failure. |
| `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Exit 101, same resolution failure. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. 16 of 378 locked registry archives were present. |
| Inline `python3.12 -B -` using `copytree`, `diff -qr`, `cargo generate-lockfile --offline` and `tomllib` | Verified six complete crate copies and their matching original lock records in a temporary workspace. The directory was removed when the checks completed. |
| `cargo test --manifest-path "$copied_manifest" -p kix-kernel --quiet --locked --offline` | 139 passed. |
| `cargo clippy --manifest-path "$copied_manifest" -p kix-kernel --all-targets --locked --offline -- -D warnings` | Passed. |
| `cargo tree --manifest-path "$copied_manifest" -p kix-kernel --edges normal --locked --offline` | Passed. The sole normal dependency was `kix-types`. |
| `cargo test --manifest-path "$copied_manifest" --workspace --quiet --locked --offline` | 332 passed across the six crates. |
| `cargo clippy --manifest-path "$copied_manifest" --workspace --all-targets --locked --offline -- -D warnings` | Passed. |
| `sha256sum`, `git hash-object --no-filters` and inline Python using `_resolve` on the pack and index | The artifact pins match the index. All four direct Markdown receipt and claim links match their machine index associations and resolve. The earlier index bytes match `HEAD` with the appended pack removed. |
| `git hash-object --no-filters`, `git rev-parse HEAD:<path>`, `git ls-files -z` piped to `xargs -0 sha256sum`, and `git diff HEAD --exit-code` | Both locked blobs and the archive and L1 manifest matched. No differences in the protected paths. |
| `git diff --check`, `git status --short --untracked-files=all` and inline Python checking the changed-path set and whitespace on new files | Passed. Exactly the eight listed paths changed. |

## Preservation and limits

| Path | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` and both L1 fixtures | Combined SHA-256 manifest digest `cfeb1b51385c57c72115ebc1485ed7ce12e390e079faa768efed34883d36e370` |
| `capital_later_statement_v1.json` | SHA-256 `1d0e7e806258b3bdaca08da0d4486fcdaf119fdb41470ac48f4df4602821ae4b` |
| `capital_later_statement_vectors_v1.json` | SHA-256 `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` |

The new pack has SHA-256
`45098bc03694e485b685faa46fb850f2b1110d5e926b85121f21e6ed790c8398`
and Git blob `8aa012e292b95b9f922716d77830724960d6cc19`.

The offline Rust substitute covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
Full-workspace Rust tests and Clippy remain unverified for `kix-analytics-audit`
and `kix-bcs1`. The broader booking reference suite exercised its built-in
disposable loopback HTTP test. The separate HTTP integration suite, dependency
bootstrap, hosted CI, Move, storage probes and ZK localnet were omitted from
the local checks for these paths.

The two branches match settlement §9.3. Review found zero explicit contract
violations or contract-undefined behaviors. This is source-informed Class B
evidence from synthetic machines in memory. Its verification scope excludes
real funds, PG/bank/KYC, public endpoints, chain finality, durability,
distributed fencing, production runtime and legal compliance. Product waterfall,
limits, tolerance and netting remain `UNDETERMINED` with Astra. Legal
responsibility remains `UNDETERMINED` with the User and legal counsel. External
`kix-capital` acceptance remains `UNVERIFIED`.

The supervisor owns publication. Implementation and final task commit SHAs,
A2 non-author exact-head review, and exact-head KTX kernel and KIX protocol
CI run IDs, statuses and conclusions remain pending. Merge SHA and post-merge
CI are inapplicable.
