# Capital overlapping line refunds

Task `plan-capital-overlapping-line-refunds` uses the supplied node specification
and design plan as its task input. It depends on `plan-capital-discounted-line-refund`.
The node has no issue or `docs/tasks/` document. The proposal and acceptance
criteria also appear in the local planner output `planner_1796250250_codex0.last.md`.

The clean starting worktree on `agent/kix-plan-capital-overlapping-line-refunds`
and the cached `origin/main` both resolved to `045be6e7ee236c49daf5ac6835ced0fe95581917`.
The supervisor's offline rule superseded the startup fetch. Remote main freshness
is unverified.

## Coverage and results

Replay paths under `reference/credit_advance_f04/` are relative in this table.

| Requirement | Existing coverage | Evidence added |
| --- | --- | --- |
| Starting checkpoint | Sufficient. `test_capital_discounted_line_refund.py::CapitalDiscountedLineRefundTests.test_discounted_line_refund` covers the original committed bundle, draw and first refund. | Both fresh sessions must canonically reproduce the pinned `refund_bound` checkpoint before dispatch. |
| Overlap refusal | Partial. `reference/economics/test_refunds.py::RefundTest.test_line_already_refunded_refused` repeats a single line. | `test_overlapping_line_refunds` requires the exact local error and byte-equal settlement, refunded lines, reservations and F04 snapshot. Only `line-a` is booked. |
| Second binding | Uncovered from this checkpoint. `test_partial_refund_b5_requester` in the economics refund suite checks a single partial request. | The separate `line-b` request binds 2,625 KRW and adds 1,445 and 1,180 KRW to the original reservations. F03 reports 7,000 KRW open, zero accepted and the original payee obligations. |
| Frozen advance and restore | Partial. The discounted-line replay compares credit before and after the first refund. | Both post-request snapshots match the pinned claim, advance view, state digest and four-entry journal. Restoring that journal against the original committed settlement also reproduces both snapshots. |
| False booking control | Uncovered. | `test_refused_line_b_booking_fails` retains the refusal and books `line-b` on a detached copy. The atomicity check rejects it before golden comparison. |
| Capital lookup | Uncovered for this family. | The companion index resolves two cases and ten observations from one pinned pack. `test_overlapping_line_refunds_crossed_result_references` rejects two exchanged result pointers that still resolve. |

The overlapping request returns `LINE_ALREADY_REFUNDED:line-a`. Its refund
face stays at 4,375 KRW with 2,409 and 1,966 KRW reserved. The fresh line-b-only
request raises the requester-borne face to 7,000 KRW with reservations of 3,854
and 3,146 KRW. Both histories retain the 8,900 KRW frozen F04 face, 6,000 KRW
outstanding, zero repaid and the original accepted F04 journal.
[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-overlapping-line-refunds)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_overlapping_line_refunds_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_discounted_line_refund.py`
- `reference/credit_advance_f04/test_capital_overlapping_line_refunds.py`
- `validation/2026-12-03-plan-capital-overlapping-line-refunds/README.md`

## Commands and results

Python ran with `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1` unless noted.
`$f04` means `reference/credit_advance_f04`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main` and `git symbolic-ref --short HEAD` | The worktree started clean. HEAD and cached main matched the base recorded above. |
| `python3.12 --version` and `cargo --version` | Python 3.12.15 and Cargo 1.98.1. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_discounted_line_refund.py` | 2 passed before and after extracting the session setup. |
| Inline `python3.12 -` using `_replay`, the refusal and binding assertions, and `canonical` | Both histories produced the expected face and reservations. Wrote the canonical 35,624-byte vector. |
| Inline `python3.12 -` using `_pin` and `_expected_associations` with `PYTHONPATH=.:reference/credit_advance_f04` | Appended the pack with two entries and ten observations. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_overlapping_line_refunds.py` | 2 passed, including the false booking control. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 36 passed. The index resolves 36 families, 515 entries, 221 observations and 12 supporting entries. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `economics`, `credit_advance_f04` and `settlement_f01_f03` | 99, 379 and 225 passed, respectively. |
| `python3.12 scripts/$check.py` and `python3.12 scripts/$check.py --self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_credit_evidence_map` and `check_settlement_evidence_map` | All eight invocations passed. |
| `python3.12 scripts/verify_commerce.py --report /tmp/kix-overlapping-line-refunds-commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate passed and all seven tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation. Offline workspace resolution could not locate `duckdb`, required by `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The offline cache has 16 of 378 registry archives. |
| Inline `python3.12 -` with `TemporaryDirectory`, `copytree` and `diff -qr` | All six temporary crate trees matched their original bytes. The temporary lockfile retained the six original package entries. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | 139 kernel tests passed, Clippy passed and the sole normal dependency was `kix-types`. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | 332 tests and Clippy passed across six crates. |
| `git hash-object` and `git rev-parse HEAD:<path>` on the kernel files, sorted `git ls-files` and `sha256sum` manifests compared with `cmp`, and `git diff HEAD --exit-code` on protected paths | Both locked blobs, all 108 archive files and the predecessor vector matched before and after. Protected paths were clean. |
| `sha256sum` and `git hash-object --no-filters` on the new vector, and inline `python3.12 -` comparing the JSON index to `git show HEAD:<index>` | The vector pins match. Removing the appended pack reproduced the original index byte for byte. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -` checking all listed paths and new-file whitespace | Whitespace checks passed and the worktree contains exactly the nine listed changes. |
| `python3.12 -m unittest` targeting `CapitalCompanionEvidenceIndexTests.test_complete_index` and `.test_overlapping_line_refunds_crossed_result_references` with `PYTHONPATH=.:reference/credit_advance_f04` | Both passed after the documentation updates. |
| `python3.12 scripts/check_docs_index.py` and `git diff --check` after placing the discovery link in date order | Both passed. |

## Protected bytes

| Path | Before and after identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted 108-file SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `capital_discounted_line_refund_vectors_v1.json` | SHA-256 `230e2a65ac6101f9212c7e7aeb8d05f449d3490acf687615c4a8b7107e7d8df8` |

## Deviations and remaining gates

The offline dependency gap limited Rust tests, Clippy and dependency-tree
evidence to `kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. The temporary workspace excluded
`kix-analytics-audit` and `kix-bcs1`. Rust formatting covered the original
workspace. The replay and index followed the supplied design.

The replay produced zero explicit contract violations and zero new
contract-undefined characterizations. Source-informed Class B evidence covers
synthetic obligation binding and frozen credit. Provider acceptance, customer
payment, distribution, repayment, external return closure, durability,
production execution and legal compliance are outside verification. Product
netting and limit recalculation are `UNDETERMINED` with Astra. Legal debtor
identity is `UNDETERMINED` with the User and legal counsel. External Capital
acceptance is `UNVERIFIED`.

At the original uncommitted handoff, the worktree was at the observed base.
The supervisor owned the implementation and final commits. A2 non-author
review and exact-head KTX kernel and KIX protocol verification were pending.
Run IDs, statuses and conclusions were unavailable. Merge SHA and post-merge
CI were inapplicable.

## PR fix round 1

The replay previously established that `line-b` was unbooked after the overlap
refusal. The independent review identified a gap in eligibility coverage. The
replay now captures the refusal snapshot and submits a freshly authorized
`line-b`-only request in the same session. It requires a 2,625 KRW requester-borne
partial refund receipt. The two indexed histories still end at their original
snapshot boundaries.

An in-memory negative control set the group phase to `REFUNDED` immediately
after the overlap returned `LINE_ALREADY_REFUNDED:line-a`. The original replay
passed with that mutation. The updated replay hit `GROUP_NOT_REFUNDABLE` on the
follow-up. The detached false-booking control passes by rejecting the altered
snapshot.

The focused replay, predecessor and companion-index suites passed with 2, 2
and 36 tests, respectively. `python3.12 -m unittest discover` passed all 99
economics, 379 F04 and 225 settlement tests. The broader reference run was
stopped during the booking suite after settlement passed. The docs index,
CI test discovery, credit and settlement evidence maps, and OpenAPI checks
passed with their self-tests. `verify_commerce.py` returned `PASS` with zero
external calls. The two vector files, companion JSON index, two locked kernel
blobs and 108-file archive matched their pre-fix digests.

This round used the local `origin/main` ref at
`045be6e7ee236c49daf5ac6835ced0fe95581917` and started at PR head
`121ac6201791b39799bc3a675d6fe0d5702c7e6f`. The review fix is uncommitted.
Exact-head KTX and KIX workflow run IDs, statuses and conclusions for the
reviewed head were unavailable in this offline session. The supervisor owns
the commit and exact-head verification. Explicit User merge authorization and
merge status are unverified.
