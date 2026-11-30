# Capital discounted line refund

Task `plan-capital-discounted-line-refund` uses the node envelope and design
plan supplied in the builder request. It has no task issue or `docs/tasks/`
document. The request cites planner run `1796022506` and dependencies
`k-stage6-economics-reference`, `plan-economics-credit-consumer-vectors` and
`cr1110-refund-bearer-requester`.

The starting HEAD on `agent/kix-plan-capital-discounted-line-refund` and
the cached `origin/main` both resolve to
`53ba86ea76e803ada2f86cc2528291e91e7d3624`. The supervisor's offline rule
supersedes the startup fetch. The cached main and branch HEAD have no delta.

## Existing coverage and new evidence

| Requirement | Prior coverage | Evidence added |
| --- | --- | --- |
| Bundle totals, two captures and fee split | Sufficient. `reference/economics/test_bundles.py::BundleTest.test_bundle_totals_and_line_payable`, `test_bundle_legs_sum_to_payable` and `test_bundle_settles_with_fee_split`. | The continuous replay ties both `CONFIRMED` legs to the 8,900 KRW F04 input claim. |
| Discount reversal on a B5 requester refund | Partial. `reference/economics/test_discounts.py::DiscountTest.test_proportional_split_largest_remainder` fixes the 625 allocation and `test_refund_reverses_discount_burden_to_bearer` covers proposal arithmetic. `reference/economics/test_refunds.py::RefundTest.test_partial_refund_b5_requester` covers B5 on an undiscounted order. | The same line's payable becomes the 4,375 KRW open obligation, composed of reservations of 2,409 and 1,966 KRW. Payee obligations remain identical. |
| Frozen claim after refund binding | Partial. `reference/credit_advance_f04/test_economics_credit_consumer_vectors.py::EconomicsCreditConsumerTests.test_frozen_credit_bytes_survive_all_economics_actions` covers an undiscounted claim. | The 8,900 KRW face, 6,000 KRW outstanding and full credit snapshot match byte for byte across the two new checkpoints. |
| Reject the line gross as the requester refund | Uncovered for this bundle. | A detached substitution of `"5000"` for `"4375"` fails the independent conservation check before golden comparison. |
| Capital navigation across the five checkpoints | Uncovered for this family. | The index pins one artifact on both sides and rejects swapped draw and refund result pointers. |

The replay records five checkpoints with the same order, group, settlement,
claim, trade and currency bindings wherever those fields apply. The same
credit machine retains 6,000 KRW drawn and outstanding, zero repayment,
2,900 KRW unreserved face and four journal entries after refund binding.
[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-discounted-line-refund)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_discounted_line_refund_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_discounted_line_refund.py`
- `validation/2026-11-30-plan-capital-discounted-line-refund/README.md`

## Commands and results

Python checks ran with Python 3.12.15, `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1` for suite discovery. The Rust toolchain was
1.98.1. In the table `f04=reference/credit_advance_f04`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git branch --show-current`, `git rev-parse --verify HEAD` and `git rev-parse --verify refs/remotes/origin/main` | Clean starting worktree on the requested branch. HEAD and the cached main were both `53ba86ea76e803ada2f86cc2528291e91e7d3624`. |
| Inline `python3.12 -` calling the public fixture APIs | Verified 8,900 KRW committed, 4,375 KRW refund outstanding, and an identical post-binding credit snapshot. |
| Inline `python3.12 -` invoking `_replay`, `canonical`, `_pin` and `_expected_associations` | Wrote the canonical pack and appended its five index associations. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_discounted_line_refund.py` | 2 passed, including the gross substitution control. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 28 passed. The index resolves 28 packs, 497 entries, 156 supplemental observations and 12 supporting entries. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `economics`, `credit_advance_f04` and `settlement_f01_f03` | 99, 357 and 225 passed, respectively. |
| `python3.12 scripts/$check.py` and `python3.12 scripts/$check.py --self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_settlement_evidence_map` and `check_credit_evidence_map` | All eight invocations passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `python3.12 scripts/verify_commerce.py --report /tmp/kix-discounted-line-refund-commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All exited 101 before compilation. Offline workspace resolution could not locate `duckdb`, required by `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The offline cache has 16 of 378 registry archives. |
| Inline `python3.12 -` with `TemporaryDirectory` and `diff -qr` on each copied crate | All six crate trees matched their original bytes. The temporary lockfile used the six original package entries. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | 139 kernel tests passed. Clippy passed. The kernel's only normal dependency was `kix-types`. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | 332 tests passed and Clippy passed across the six copied crates. |
| `git hash-object --no-filters <path>` and `git rev-parse HEAD:<path>` on both locked files, and sorted `find` and `sha256sum` manifests for `reference/v0.3-rc1` compared with `cmp` | Both kernel blobs and the 108-file manifest matched before and after. |
| `sha256sum` on the vector and both source inputs, and `git hash-object --no-filters` on the vector | Both raw source pins and the vector's SHA-256 and Git blob matched the published values. |
| Inline `python3.12 -` comparing the index with `git show HEAD:<index>`, and the changed-path list with `git diff HEAD --name-only` and `git ls-files --others --exclude-standard` | The original index bytes were reproduced by removing the appended pack. All eight expected changed paths and their whitespace were verified. |
| `git diff --check`, `git diff HEAD --exit-code` on protected paths, `git status --short --untracked-files=all` and `git rev-parse HEAD refs/remotes/origin/main` | Whitespace and protected path checks passed. The final working changes are on the recorded base with the supervisor commit pending. |

## Protected bytes

| Path | Before and after identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest for 108 files `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The supplied design was the replay input. The cited planner log was absent
at its given local path. Remote main freshness is unverified under the
supervisor's offline rule.

The unavailable registry dependency limits local Rust test, Clippy and
dependency-tree evidence to the temporary workspace. It included `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and
`kix-delegated-exec`. Formatting covered the original workspace.

The replay exposed zero explicit contract violations and zero new
contract-undefined behaviors. Its Class B evidence covers in-memory synthetic
refund binding and frozen credit. Provider acceptance, customer payment,
distribution, repayment, production execution, durability, external return
closure and legal compliance remain outside verification. External Capital
acceptance is `UNVERIFIED`. Netting order, limit recalculation and product
terms remain `UNDETERMINED` with Astra. Legal debtor identity remains
`UNDETERMINED` with the User and legal counsel.

The supervisor owns the implementation and final commits. A2 non-author
review and both exact-head hosted workflows remain pending. Run IDs,
statuses and conclusions for KTX kernel verification and KIX protocol
verification are unavailable at this uncommitted handoff. Merge SHA and
post-merge CI are inapplicable.
