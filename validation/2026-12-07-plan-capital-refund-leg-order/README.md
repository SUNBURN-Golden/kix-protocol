# Capital refund leg order

Task `plan-capital-refund-leg-order` uses the node envelope and design plan
in the builder request. It depends on `plan-capital-discounted-line-refund`.
The request names planner run `1796562714`. This node has no task issue or
`docs/tasks/` document.

Starting HEAD on `agent/kix-plan-capital-refund-leg-order` and the cached
`origin/main` both resolved to `a8e93a5fbec7267570579be342d4223cf339290f`.
The starting worktree was clean.

## Existing coverage and new evidence

| Requirement | Prior coverage | Evidence added |
| --- | --- | --- |
| Quote totals, capture confirmation and fee split | Sufficient for the original amounts. `reference/economics/test_bundles.py::BundleTest.test_bundle_totals_and_line_payable`, `test_bundle_legs_sum_to_payable` and `test_bundle_settles_with_fee_split`. | Both histories confirm 4,450 KRW per named leg with the same capture identities and commit 8,900 KRW. The complete quotes equal the pinned predecessor quote. Each proposal binds its own plan hash. |
| Discounted B5 obligation | Partial for the paired plans. `reference/economics/test_refunds.py::RefundTest.test_partial_refund_b5_requester` covers B5. `reference/credit_advance_f04/test_capital_discounted_line_refund.py::CapitalDiscountedLineRefundTests.test_discounted_line_refund` covers this discounted line with unequal legs. | Both paired plans bind a 4,375 KRW requester obligation, with zero accepted and the committed payee obligations preserved. |
| Leg order and equal-total control | No paired equal-leg coverage. The predecessor reserves 2,409 and 1,966 on unequal legs. | `CapitalRefundLegOrderTests.test_paired_replay` checks the named allocations, routes and reservations. `test_swapped_leg_amounts_fail` rejects detached reservations that preserve the 4,375 KRW total but exchange leg amounts. |
| Frozen F04 state | Partial. The predecessor compares the draw and refund snapshots of one history. | All four snapshots agree canonically, including the committed offer face, claim view, journal, advance view and state digest. The view reports 6,000 KRW outstanding, zero repaid and 2,900 KRW of unreserved face. |
| Capital case and observation references | Partial. The existing companion verifier checks pinned inputs and outputs and pointer associations. | `CapitalCompanionEvidenceIndexTests.test_complete_index` resolves both cases and the 18 observations. `test_refund_leg_order_crossed_route_references` rejects exchanged route pointers that still resolve. |

`leg_1_first` reserves 2,188 KRW on `leg-1` and 2,187 KRW on `leg-2`.
`leg_2_first` reserves 2,187 KRW on `leg-1` and 2,188 KRW on `leg-2`.
Both bind `line-a` for 4,375 KRW after a synthetic 6,000 KRW draw.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-leg-order) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-leg-order)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_leg_order_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_discounted_line_refund.py`
- `reference/credit_advance_f04/test_capital_refund_leg_order.py`
- `validation/2026-12-07-plan-capital-refund-leg-order/README.md`

## Commands and results

Python discovery used Python 3.12.15, `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. The table uses `f04=reference/credit_advance_f04`
and `econ=reference/economics`. Rust commands used toolchain 1.98.1 and
`CARGO_NET_OFFLINE=true` for Cargo dependency resolution.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse refs/remotes/origin/main HEAD`, `git branch --show-current` | Clean worktree on the requested branch. Both refs resolved to `a8e93a5fbec7267570579be342d4223cf339290f`. |
| `git hash-object` on the two locked files and `git ls-files -z -- reference/v0.3-rc1` piped through `sort -z` and `xargs -0 sha256sum` | Both kernel blobs matched the required values. Saved the sorted byte manifest for 108 files. |
| Inline `python3.12 -` using `_replay`, the checkpoint assertions and `canonical` | Both named-leg allocations, partial obligations and frozen credit snapshots passed the assertions. Wrote the canonical two-case pack. |
| Inline `python3.12 -` using `_expected_associations` and `_pin` | Appended the new family with two entries and 18 observations. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_refund_leg_order.py` | 2 passed, including the swapped-amount control. |
| `python3.12 -m unittest discover -s "$econ" -t "$econ" -p test_refunds.py` | 10 passed. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 50 passed, including the crossed-route control. The index resolves 49 packs, 541 entries, 387 observations and 12 supporting entries. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03`, `booking_resale_admission`, `credit_advance_f04`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | All 2,577 passed. Suite totals were 225, 1,143, 417, 182, 397, 86, 28 and 99 in that order. |
| `python3.12 scripts/$check.py` and `python3.12 scripts/$check.py --self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_credit_evidence_map`, `check_settlement_evidence_map`, `check_openapi_contract` and `check_integration_gate_openapi` | All 12 invocations passed. Discovery reaches all 64 F04 test files. |
| `python3.12 scripts/verify_commerce.py --report /tmp/kix-refund-leg-order-commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 73 passed with sockets disabled by the test guard. |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Architecture gate passed. All 7 tests passed. |
| `cargo metadata --locked --offline --format-version 1 --no-deps` and `cargo fmt --all -- --check` in `runtime/` | Both passed. |
| `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo test --workspace --locked --offline`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All five exited 101 before compilation. Offline resolution could not locate `duckdb` for `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache held 16 of 378 locked registry archives. |
| Inline `python3.12 -` with a temporary workspace and `diff -qr` for each copied crate | All six crate trees matched the original bytes. Their package entries came from `runtime/Cargo.lock`. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | 139 kernel tests passed, Clippy passed and the sole normal kernel dependency was `kix-types`. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | 332 tests passed and Clippy passed across all six copied crates. |
| `sha256sum` on the three source fixtures and the new vector, and `git hash-object --no-filters` on the vector | All source pins matched. The vector SHA-256 is `aa46816bea1aefabd0277c50a271dde1309c439c8bdacc58a43959e7eb44e468` and its Git blob is `aab7458a0428bea4fbb36bea45f1d313de2d90f0`. |
| Inline `python3.12 -` with `git show HEAD:<index>`, `git diff HEAD --name-only` and `git ls-files --others --exclude-standard` | Removing the appended family reproduced the original index bytes. The nine changed paths matched the expected set and new-file whitespace checks passed. |
| `git hash-object --no-filters` and `git rev-parse HEAD:<path>` for both locked files, `find reference/v0.3-rc1 -type f -print0` piped through `sort -z` and `xargs -0 sha256sum`, then `cmp` | The working and HEAD kernel blobs matched. The archive byte manifest matched the starting manifest. |
| `git diff --check`, `git diff HEAD --exit-code -- reference/v0.3-rc1 .aiops docs/tasks .github runtime`, `git status --short --untracked-files=all` and `git rev-parse refs/remotes/origin/main HEAD` | Whitespace and protected path checks passed. The nine worktree changes are on the recorded base. |

## Protected bytes

| Path | Before and after identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest for 108 files `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The replay and index follow the supplied design. Under the supervisor's
no-network rule, the startup SHA is the cached `origin/main`. Remote
freshness is unverified. The design also matched the saved local plan at
`/workspace/kix-run/plans/plan-capital-refund-leg-order_plan.md`.

The offline Cargo cache limited Rust testing to byte-matched copies of
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. The original workspace formatting
check passed. Full Rust compilation and test coverage remain pending for
`kix-analytics-audit` and `kix-bcs1`.

The replay found no explicit contract violation. The extra won following
plan order is source-informed Class B evidence for this bundle. The replay
ends at synthetic binding. Provider acceptance, cash return, distribution,
repayment, production execution, durability and legal compliance are outside
its verification. Refund–credit netting, limit recalculation and product
terms remain `UNDETERMINED` with Astra. Legal debtor identity remains
`UNDETERMINED` with the User and legal counsel. External Capital acceptance
remains `UNVERIFIED`.

The supervisor owns the implementation and final commits. A2 non-author
review and both exact-head hosted workflows are pending. KTX kernel
verification and KIX protocol verification have no run IDs, statuses or
conclusions for this uncommitted handoff. The merge SHA and post-merge CI are
inapplicable.
