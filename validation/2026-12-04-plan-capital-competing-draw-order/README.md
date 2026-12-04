# Capital competing draw order

Task `plan-capital-competing-draw-order` uses the supervisor-supplied node
spec and design plan as its task document. It has no issue or `docs/tasks/`
file. It depends on `plan-settlement-credit-boundary-vectors`,
`plan-capital-terminal-capacity-vectors`, and
`plan-plan-capital-companion-evidence-index`.

The clean starting branch `agent/kix-plan-capital-competing-draw-order` and
cached `origin/main` both resolved to `0ecd8f15b128c0daba003c6e98fb32e3f41861a1`,
the design base. The supervisor's offline rule superseded the startup fetch.
Remote main freshness is unverified.
The separate planner log directory was unavailable in this worktree's
environment. The full node spec and design were supplied in the task input.

## Coverage and results

Replay paths in this table are relative to `reference/credit_advance_f04/`.

| Requirement | Existing coverage | Evidence added |
| --- | --- | --- |
| First draw succeeds and the second exceeds the face | Partial. `test_credit_fsm.py::CreditFsmTests.test_limit_race_is_ordered_and_cash_is_not_capacity` exercises an unequal-amount order. | `CapitalCompetingDrawOrderTests.test_competing_draw_order` verifies a first-time mock draw against the committed settlement and the complete `ADVANCE_EXCEEDS_OPEN_FACE` refusal in both orders. |
| Refused advance stays approved with zero exposure and adds no accepted entry | Sufficient in isolation. `test_credit_rejection_atomicity.py::CreditRejectionAtomicityTests.test_draw_advance_exceeds_open_face_leaves_no_trace` checks public atomicity. | Both branches require `APPROVED`, a null draw ID, zero exposure, and accepted journal lengths of 6 → 7 → 7 at the paired checkpoint. |
| Equal totals and frozen face, opposite winners | Partial. S2 and S5 in `SettlementCreditBoundaryTests.test_vector_pack_replays_exactly` cover the committed face and shared capacity. `CapitalTerminalCapacityVectorTests.test_complete_history_vectors` covers capacity retention and reuse. | The two replays compare the complete pinned settlement commit receipt and identical starting snapshots. The ending settlement face and frozen claim match. The receipt, accepted journal and observer membership identify opposite advance IDs. |
| Exchanged winner IDs fail at equal totals | Uncovered for this pair. | `test_exchanged_winner_ids_fail` swaps each identity independently across detached results. `test_competing_draw_crossed_winner_receipts` swaps valid index pointers and rehashes a separate receipt-ID substitution. |
| Discovery and qualification | Partial. `CapitalCompanionEvidenceIndexTests` validates existing families and qualification. | The validator resolves two cases and fourteen observations for the new pack. The inventory has 38 families, 519 entries, 245 observations and 12 supporting entries. |

Both histories preserve the 100,000 KRW unpaid face with 97,000 KRW confirmed
cash. They report 70,000 KRW reserved and outstanding and 30,000 KRW residual.
`a_then_b` draws `adv-a` and `b_then_a` draws `adv-b`.
[Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#competing-draw-order) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-competing-draw-order)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_competing_draw_order_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_competing_draw_order.py`
- `validation/2026-12-04-plan-capital-competing-draw-order/README.md`

## Local commands and results

Python ran with `PYTHONDONTWRITEBYTECODE=1`. The named F04 tests used
`PYTHONPATH=.:reference/credit_advance_f04`. Discovery and checkers used
`PYTHONPATH=.`. `$check` and `$suite` indicate the values listed in each row.

| Command | Actual result |
| --- | --- |
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean starting worktree. Both refs matched the design base recorded above. |
| `python3.12 --version` and `cargo --version` | Python 3.12.15 and Cargo 1.98.1. |
| Inline `python3.12 -` using `replay_scenario_with_state`, `dispatch`, `snapshot` and `canonical` | Produced the two documented histories and wrote the 65,832-byte canonical vector. |
| `python3.12 -m unittest test_capital_competing_draw_order test_credit_fsm.CreditFsmTests.test_limit_race_is_ordered_and_cash_is_not_capacity test_capital_terminal_capacity_vectors` | 13 passed before index integration. |
| Inline `python3.12 -` using `_pin`, `_expected_associations` and `validate_index` | Appended one self-contained pack with two entries and fourteen observations. |
| `python3.12 -m unittest test_capital_competing_draw_order test_credit_fsm.CreditFsmTests.test_limit_race_is_ordered_and_cash_is_not_capacity test_capital_terminal_capacity_vectors test_capital_companion_evidence_index` | 51 passed, including paired replay, terminal capacity and companion index controls. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `credit_advance_f04` and `settlement_f01_f03` | 385 F04 tests and 225 settlement tests passed. |
| The same discovery command for `booking_resale_admission` | 1,131 passed, including one existing localhost admission test. |
| The same discovery command for `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | 182, 397, 86, 28 and 99 passed, respectively. |
| `python3.12 scripts/$check.py` and `python3.12 scripts/$check.py --self-test` for `check_openapi_contract` and `check_integration_gate_openapi` | Both pin checks and both self-tests passed. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 52 passed. |
| `python3.12 scripts/$check.py` and `python3.12 scripts/$check.py --self-test` for `check_docs_index`, `check_credit_evidence_map`, `check_settlement_evidence_map`, `check_ci_test_discovery` and `check_ci_checker_wiring` | All ten invocations passed. The discovery checker reaches all 53 F04 test files. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all seven architecture tests passed. |
| `python3.12 scripts/verify_commerce.py --report /tmp/kix-competing-draw-order-commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed on the original workspace. |
| `cargo test -p kix-kernel`, `cargo clippy -p kix-kernel --all-targets`, `cargo tree -p kix-kernel --edges normal`, `cargo test --workspace` and `cargo clippy --workspace --all-targets` with `--manifest-path runtime/Cargo.toml --locked --offline` and `-- -D warnings` for Clippy | All five exited 101 before compilation. Offline resolution could not find `duckdb`, which is declared by `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 registry archives. |
| Inline `python3.12 -` with `TemporaryDirectory`, `copytree`, `diff -qr` and `tomllib` | Verified that six copied crate trees matched their originals and that their lock entries matched the original workspace lockfile. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | 139 tests passed, Clippy passed and `kix-types` was the sole normal dependency of `kix-kernel`. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | 332 tests passed and Clippy passed across six crates. |
| `sha256sum` and `git hash-object --no-filters` on the vector, and inline `python3.12 -` comparing the JSON index with `git show HEAD:<index>` after removing the appended pack in memory | The vector pins match SHA-256 `9451c4a8651dcf343b8175e1af7567442ebcb8aa6c0edb8393186da911b24370` and Git blob `a7d6b7ae572519773bc41b3f606d2ead28bfb86a`. The earlier index content is byte-identical to the base. |
| `git hash-object --no-filters`, `git rev-parse HEAD:<path>`, `git ls-files -z` with `sha256sum`, `cmp` on the before and after manifests, and `git diff HEAD --exit-code` on protected paths | Kernel blobs matched. All archive files and both predecessor fixtures matched. No protected or workflow path had a diff. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -` comparing the changed-path list and checking new-file whitespace | Whitespace checks passed and the eight expected paths were the only changes. |

The combined eight-suite discovery, OpenAPI and offline integration command
exited 0. The five smaller reference suites and the OpenAPI and offline
integration checks also passed in separate invocations during the booking run.

## Protected bytes

| Path | Before and after identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108-file SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `settlement_credit_boundary_v1.json` | SHA-256 `16088b7f1170d322c0a0441e159c44151e68a31a24c46cad6c5fd0ded70b0803` |
| `settlement_credit_boundary_vectors_v1.json` | SHA-256 `f4e44f4a2f54c53de63f9fc7f94933c35453f9826992aadcd912a45fef0f26ce` |

## Deviations and remaining gates

The replay pack carries the synthetic observer `group_id` and `limit` as
top-level fields next to its setup and draw requests. No explicit contract
violation or new contract-undefined characterization was found. The paired
replay covers the sequential order specified by F04 §7.2, and the observer
uses the frozen membership described in §7.12.

Both workflow classifiers treat changes under `reference/` as full
verification. Offline workspace resolution limited Rust testing, Clippy and
dependency-tree verification to the six copied crates `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5`
and `kix-delegated-exec`. `kix-analytics-audit` and `kix-bcs1` were outside
that local substitute. The booking discovery pass included one existing test
that used a disposable localhost HTTP gate. That test was missed during the
offline selection. Hosted workflows, dependency bootstrap, the standalone HTTP
integration gate suite, Move and ZK localnet jobs were outside this verification.

This source-informed Class B evidence covers the in-memory mock only.
Concurrent arbitration, live lending, real funds or PG/bank/KYC calls,
production execution, durability, legal compliance, and Sui testnet or mainnet
are outside verification. Product limits are `UNDETERMINED` with Astra, legal
responsibility is `UNDETERMINED` with User/legal, and external `kix-capital`
acceptance is `UNVERIFIED`.

The builder handoff is an uncommitted worktree. The implementation and final
task commits are pending supervisor publication. A2 non-author review is
pending. Exact-head KTX kernel and KIX protocol CI run IDs, statuses and
conclusions are unavailable. Merge SHA and post-merge CI are inapplicable.
