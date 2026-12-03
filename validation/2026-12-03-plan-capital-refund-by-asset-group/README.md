# Capital refund by asset group

The task input for `plan-capital-refund-by-asset-group` is the supervisor's node
brief and design plan for planner run `1796270697`. The local planner output
`planner_1796270697_codex0.last.md` records the same acceptance criteria. The
node has no issue or `docs/tasks/` document. Its predecessors are
`plan-capital-asset-claim-isolation` and `plan-capital-refund-effect-checkpoints`.

`agent/kix-plan-capital-refund-by-asset-group` started clean. The task HEAD and
local `origin/main` both resolved to `cbadd60e39dea1016e2a195b4d1274306da87ce7`,
the base recorded in the design. The supervisor's offline rule superseded
the startup fetch. Remote main freshness is unverified.

## Existing coverage and added evidence

| Requirement | Coverage before this node | Evidence added |
| --- | --- | --- |
| Mixed-order capture, settlement and frozen draw | Sufficient. `CapitalAssetClaimIsolationTests.test_asset_claim_isolation` proves the group-qualified captures and the 6,000 KRW draw. | Both new sessions compare their starting settlement, economics, credit and shared exposure to the pinned replay. The predecessor vector still replays byte for byte. |
| Token-group refund refusal | Partial. `reference/economics/test_multi_asset.py::MultiAssetTest.test_token_refund_refused_krw_only` covers the refusal before a draw. | `test_refund_by_asset_group` verifies `FIXTURE_MONEY_KRW_ONLY` and byte equality of the complete before and after snapshots. Both effect maps stay empty. |
| KRW obligation and effect | Partial. `reference/economics/test_refunds.py::RefundTest.test_full_refund_reclassifies_and_reverses` and `CapitalRefundEffectCheckpointTests.test_refund_effect_checkpoints` cover a full refund on a different order. | The selected KRW line binds a 10,000 KRW F03 obligation, with zero accepted and external return open. One local cash-refund effect is bound to `order-multi/group-krw` and remains `OUTCOME_UNKNOWN` with zero confirmed, observed or applied cash. |
| Token and frozen credit preservation across both requests | Uncovered at this checkpoint. | Both histories preserve the complete token group, `cap-tok` with 500 atoms, capture evidence, frozen 10,000 KRW face, journal, digest and shared exposure. Outstanding stays 6,000 KRW and repayment stays zero. |
| Group misattribution | Uncovered. | `test_line_id_only_attribution_fails` attaches the genuine KRW receipt to the token row through a detached line-ID-only join. The same attribution check accepts the KRW row and rejects the token row. |
| Companion index publication | Existing machinery sufficient. This family was absent. | `test_complete_index` validates 37 families, 517 entries, 231 supplemental observations and 12 supporting entries. `test_asset_group_refund_crossed_source_group_references` rejects two exchanged source-group pointers that still resolve, in both the detached index and the rehashed replay pack. |

[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-by-asset-group) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-by-asset-group)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_by_asset_group_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_asset_claim_isolation.py`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_by_asset_group.py`
- `validation/2026-12-03-plan-capital-refund-by-asset-group/README.md`

## Commands and results

The reference suites and checkers ran on Python 3.12.15 with `PYTHONPATH=.`
and `PYTHONDONTWRITEBYTECODE=1`. `$f04` is `reference/credit_advance_f04`.
Cargo reports version 1.98.1.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git branch --show-current`, `git rev-parse HEAD refs/remotes/origin/main` | Clean start on the requested branch. Both local refs matched the design base. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_asset_claim_isolation.py` | 2 passed before and after extracting the draw context, including canonical byte comparison. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_refund_effect_checkpoints.py` | 3 passed on the starting worktree. |
| Inline `python3.12 -B -` with `PYTHONPATH=.:reference/credit_advance_f04` | Generated 69,901 canonical replay bytes using `_replay`. Appended the two entries and ten observations using `_pin` and `_expected_associations`. Round-tripping the prior index without the appended family reproduced its original bytes. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_refund_by_asset_group.py` | 2 passed, including rejection of the line-ID-only attribution. |
| `python3.12 -B -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` | 37 passed, including both crossed-group checks. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `economics`, `settlement_f01_f03` and `credit_advance_f04` | 99, 225 and 382 passed, respectively. |
| The same discovery command for `booking_resale_admission`, `ai_delegation`, `token_reward`, `provider_facts` and `payment_effects` | 1,126, 182, 397, 86 and 28 passed, respectively. The full eight-suite command exited 0. |
| `python3.12 -B -m unittest test_commerce_companion_evidence_index.CommerceCompanionEvidenceIndexTests.test_complete_index` with `PYTHONPATH=.:reference/booking_resale_admission` | 1 passed during diagnosis of the longer booking/resale suite. |
| `python3.12 -B scripts/check_$check.py` and the same command with `--self-test`, for `docs_index`, `ci_test_discovery`, `settlement_evidence_map` and `credit_evidence_map` | All eight invocations passed. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-capital-refund-by-asset-group-commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate passed and all 7 tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contains 16 of 378 registry archives. |
| `cargo test -p kix-kernel --locked --offline` in `runtime/` | Exit 101 before compilation. The offline index lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` in `runtime/` | Exit 101, same offline resolution failure. |
| `cargo tree -p kix-kernel --edges normal --locked --offline` in `runtime/` | Exit 101, same offline resolution failure. |
| `cargo test --workspace --locked --offline` in `runtime/` | Exit 101, same offline resolution failure. |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Exit 101, same offline resolution failure. |
| Inline `python3.12 -B -` using `TemporaryDirectory`, `copytree`, `diff -qr` and the original lock entries | The six copied crate trees matched their originals byte for byte. The isolated lockfile retained the exact six local package entries. The temporary workspace lived under `.local/` and was removed at the end of the command. |
| `cargo test -p kix-kernel --locked --offline --quiet` in the isolated workspace | 139 passed, zero failed or ignored. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` in the isolated workspace | Passed. |
| `cargo tree -p kix-kernel --edges normal --locked --offline` in the isolated workspace | Passed. The kernel's sole normal dependency was `kix-types`. |
| `cargo test --workspace --locked --offline --quiet` in the isolated workspace | 332 passed across six crates, zero failed or ignored. |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the isolated workspace | Passed. |
| `git hash-object --no-filters`, `git rev-parse HEAD:<path>`, sorted `git ls-files` and `sha256sum` manifests compared with `cmp`, and `git diff HEAD --exit-code` on protected paths | The locked blobs, all 108 archive files and the four pinned sources matched. The new vector's bytes matched both index pins. The protected paths, `.aiops/`, CI and `docs/tasks/` were clean. |
| `git diff --check`, `git status --short --untracked-files=all`, and inline `python3.12 -B -` comparing the changed-path list and the prior index against `git show HEAD:<index>` | Whitespace checks passed for all nine listed paths. Removing the appended pack reproduced the prior index byte for byte. |
| `python3.12 -B scripts/check_docs_index.py` and `git diff --check` after completing this report | Both passed. |

## Protected bytes and pins

| Path | Before and after identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted 108-file SHA-256 manifest digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `multi_asset_order.json` | SHA-256 `8e153cee07c18ba497c4dae2787e3868b6977295c77e38ab6eb429c3c3e54fc2` |
| `economics_credit_consumer_v1.json` | SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `capital_asset_claim_isolation_vectors_v1.json` | SHA-256 `feeb6559b64b93f8670ab591ab3fdded635e8b03cf5f7e7f606cfd5a0c28c6a2` |
| `capital_refund_effect_checkpoints_vectors_v1.json` | SHA-256 `35a8fc1433ee69ecef2e37aee8798772adc8f794600b492c99b362eece8c6ca2` |

The new vector's raw SHA-256 is
`8fc98f28e568bd652d021d17ac7cc5ed3636c18301eea73b9073daff0c25736a` and its
Git blob is `44d3c521e901c0a9ae61f6c15eac84d0b7b604e0`. Both index pins match.

## Deviations and delivery gates

The replay and index followed the supplied design. Rust formatting covered
the original workspace. The offline cache gap limited the Rust test, lint
and dependency-tree checks to an isolated copy of `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and
`kix-delegated-exec`. Full-workspace verification remains open for
`kix-analytics-audit` and `kix-bcs1`. The missing archives include `duckdb`,
`bcs` 0.2.1 and `sha2` 0.11.0.

The replay provides source-informed Class B evidence through the refund
request. Mock acceptance, provider status, funds observation, repayment,
production execution and legal compliance are outside this verification.
External Capital acceptance is `UNVERIFIED`. Product limits are
`UNDETERMINED` with Astra. Legal liability is `UNDETERMINED` with the User and
legal counsel. The replay surfaced no explicit contract violations or new
contract-undefined behavior.

The builder handoff is an uncommitted worktree at the base SHA. Implementation,
final task and merge commit SHAs are unavailable. A2 non-author review and
exact-head hosted CI remain pending. KTX kernel and KIX protocol run IDs,
statuses and conclusions are unavailable. Post-merge verification is
inapplicable at this handoff.
