# Builder validation for Capital paid group claim source

Task `plan-capital-paid-group-claim-source` uses the supervisor's node brief and
design plan, cross-checked against planner run `1796422924`
(`planner_1796422924_codex0.last.md`). The node has no issue or standalone
`docs/tasks/` document. Branch `agent/kix-plan-capital-paid-group-claim-source`
and cached `origin/main` both resolved to
`b3105b72615d2213167df5623309f3b889cd0a7b`, matching the plan's base. The
supervisor reserved all network actions, including the fetch in AGENTS.md §1.
Remote freshness remains unverified.

## Coverage and findings

| Requirement | Existing coverage | New evidence |
| --- | --- | --- |
| 20,000 KRW confirmed in each history | Partial. `CapitalFreePaidClaimBoundaryTests.test_free_paid_claim_boundary` confirms one paid group alongside a free group. | The replay compares complete pre-settlement views from two fresh sessions and verifies distinct confirmed captures on both 10,000 KRW legs. The full capture view persists after either settlement and draw. |
| Exactly one committed settlement and a null sibling claim | Uncovered for two paid KRW groups. `test_multi_asset.py` exercises KRW settlement alongside a token group. | The selected group moves from `CREATED` to `SETTLED` and its settlement from `AUTHORIZED` to `COMMITTED`. Its already captured sibling retains the complete `CREATED` group view with an `AUTHORIZED` settlement and null claim. |
| Frozen face identifies the source | Partial. `CapitalEqualGrossClaimBindingTests.test_equal_gross_claim_binding` covers a bound draw and a crossed equal-gross settlement on separate source histories. | The replay ties the selected group, trade and settlement IDs to the complete receipt, bound advance, frozen claim and literal first journal face. |
| One claim and 6,000 KRW outstanding | Sufficient for arithmetic. `SharedExposureContractTests.test_aggregation_formulas_over_exposed_values_only` checks existing F04 §7.12 aggregation. | Each branch reports only its selected claim, with 10,000 KRW open, 6,000 reserved and outstanding, 4,000 unreserved and zero repaid. |
| Swapped receipt sources fail at equal totals | Uncovered for this pair. The companion-index verifier already has controls for other source receipts. | `test_paid_group_claim_source_crossed_receipts` crosses resolving receipt pointers and swaps the detached receipt payloads under the original pointers. Both artifact pins are refreshed in the detached check, and the 20,000 KRW capture, 10,000 KRW gross and 6,000 KRW outstanding totals still agree. |

[Focused replay](../../reference/credit_advance_f04/test_capital_paid_group_claim_source.py) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#paid-group-claim-source) · [F04 contract](../../docs/contracts/CREDIT_ADVANCE_F04.md#75-정산-게이트)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_paid_group_claim_source_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_paid_group_claim_source.py`
- `validation/2026-12-05-plan-capital-paid-group-claim-source/README.md`

## Source pins and preservation

| Artifact | Verified value |
| --- | --- |
| `reference/economics/fixtures/multi_asset_order.json#/groups/0` | File SHA-256 `8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json#/scenarios/0/inputs` | File SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `capital_paid_group_claim_source_vectors_v1.json` | SHA-256 `00f80709707adc83dc802ef2c1e71ebaa26077c07068ec94ca92e38d8cd236e1`, Git blob `509a73887eee02a4a961c76ab74c485dac84287f` |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108 tracked files with sorted SHA-256 manifest digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Local verification

Python 3.12.15 and Rust 1.98.1 ran locally. Python discovery used `PYTHONPATH=.`
and `PYTHONDONTWRITEBYTECODE=1` from the repository root. `$f04` denotes
`reference/credit_advance_f04`. The workflow definitions inspected were
`.github/workflows/{protocol,ktx-kernel}.yml`. The fixture and test paths trigger
full protocol and kernel verification on hosted CI.

| Command | Observed result |
| --- | --- |
| `git status --short --branch` and `git rev-parse HEAD origin/main` | Clean starting worktree. Branch and cached main both at `b3105b72615d2213167df5623309f3b889cd0a7b`. |
| Inline `PYTHONPATH=.:reference/credit_advance_f04 python3.12 -B -` with `_replay` and `canonical` | Wrote the 57,255-byte canonical fixture once. The replay test reads and compares the published bytes. |
| Inline `PYTHONPATH=.:reference/credit_advance_f04 python3.12 -B -` with `_expected_associations` and `_pin` | Appended two entries and eight observations. The verified index has 43 packs, 530 entries, 293 observations and 12 supporting entries. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_paid_group_claim_source.py` | 1 passed on both focused runs. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 43 passed, including both crossed-receipt controls. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | `economics` 99, `credit_advance_f04` 399, `settlement_f01_f03` 225, `booking_resale_admission` 1,136, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86 and `payment_effects` 28 passed. |
| `python3.12 -B scripts/check_$check.py` and the same with `--self-test` for `docs_index`, `ci_test_discovery`, `credit_evidence_map` and `settlement_evidence_map` | All eight commands exited 0. CI discovery reaches 58 F04 test files. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency check passed. All 7 architecture tests passed. |
| Inline `python3.12 -B -` with `git show HEAD:<index>`, `_pin` and `_resolve` | Removing the appended family recovered the prior index bytes exactly. The two artifact pins matched and all 13 documented JSON pointers resolved. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The local cache held 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All five exited 101 during dependency resolution. The offline registry lacks `duckdb`, required by `kix-analytics-audit`. |
| Inline `CARGO_NET_OFFLINE=true python3.12 -B -u -` with `copytree`, `diff -qr`, `cargo generate-lockfile --offline` and `tomllib` | Six temporary crate copies matched the originals byte for byte. All six package records matched `runtime/Cargo.lock`. The temporary workspace was removed after verification. |
| `cargo test -p kix-kernel --quiet --locked --offline` and `cargo test --workspace --quiet --locked --offline` in the temporary workspace | 139 kernel tests passed across 9 targets. 332 workspace tests passed across 43 targets. |
| The same two Clippy commands and `cargo tree` in the temporary workspace | Both Clippy checks passed with warnings denied. `kix-types` was the sole normal kernel dependency. |
| `git hash-object --no-filters`, `sha256sum`, `git ls-files`, `cmp` and `git diff --exit-code HEAD -- <protected paths>` | Both locked blobs and the source inputs matched. All 108 reference file checksums matched the starting manifest. The protected paths had no differences. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -B -` checking the changed paths and new-file whitespace | Exit 0. Exactly the eight paths above changed. |

## Scope and delivery gates

The offline Rust substitute covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
`kix-analytics-audit` and `kix-bcs1` remain unverified locally. Hosted dependency
bootstrap, Move, storage probes and ZK localnet steps are outside the local
checks for these changed paths.

The replays are source-informed Class B evidence from synthetic in-memory
sessions. They matched the existing F04 settlement and observer contracts.
No contract violations or additional contract-undefined behavior were found.
The observer remains `NOT_BOUND` with `repair=NONE`. Product limits remain
`UNDETERMINED` with Astra, legal responsibility remains `UNDETERMINED` with
User/legal, and external Capital acceptance remains `UNVERIFIED`. The evidence
scope excludes real money, real PG/bank/KYC calls, public endpoints, chain
finality, production operation, durability, distributed fencing and legal
compliance.

The implementation is in the worktree. The supervisor owns the implementation
and final task commit, so a final SHA and exact-head KTX kernel verification
and KIX protocol verification run IDs, statuses and conclusions are pending.
A2 non-author exact-head review is also pending. Merge and post-merge evidence
do not apply to this worktree delivery.
