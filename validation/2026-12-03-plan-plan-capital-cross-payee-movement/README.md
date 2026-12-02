# Builder evidence for plan-plan-capital-cross-payee-movement

The task input is the supervisor-supplied node specification and design for
planner run `1796226172`. The node depends on `plan-capital-payout-exposure`
and `plan-capital-refund-movement-identity` and carries an A2 review floor.
There is no GitHub issue or separate `docs/tasks/` document for this node.

The starting worktree was clean on `agent/kix-plan-plan-capital-cross-payee-movement`.
The cached `origin/main` ref, task HEAD and supplied base all resolved to
`84fdcaea42dd436246a89c11077eaea2bc8b5a18`. The supervisor's network
restriction superseded the startup fetch. Remote freshness is unverified.
The planner log directory was absent, and the brief supplied the full node
specification and design.

## Coverage and acceptance

| Requirement | Prior coverage | Added evidence |
| --- | --- | --- |
| Reject one movement claimed by two payees | Partial. `reference/v0.3-rc1/test_core.py::LifecycleTests.test_same_funds_evidence_cannot_pay_two_obligations` covers reuse between refund effects. `CapitalRefundMovementIdentityTests.test_refund_movement_identity` covers reuse within one refund effect. | The platform's distinct provider operation and source ID still yield `SOURCE_EVIDENCE_CONFLICT` when its report cites the organizer's `mv-out-1`. Both effects match their views immediately before rejection. Applied amounts remain 300 KRW and zero. |
| Apply funds for distinct movements | Partial. `CapitalPayoutExposureTests.test_payout_exposure` covers the single-payee payout. | Both payouts start with zero applied after explicit `SUCCESS` reports. The organizer applies 300 KRW first. The platform's distinct `mv-out-2` completes its payout, leaving both effects `DONE` at 300 KRW each. The histories match canonically through organizer funds, and the final platform inputs differ only in `movement_id`. |
| Preserve the frozen F04 claim and exposure | The parent payout test sufficiently covers the draw and frozen claim for the single-payee case. Preservation across both two-payee outcomes was uncovered. | Drawn, distributed and completed settlement, credit and exposure views match the pinned payout parent. All 22 checkpoints preserve the frozen claim, four-entry credit journal, 6,000 KRW outstanding and zero repaid. The distributed settlement stays identical through both final reports. |
| Reject detached double credit and crossed references | Double credit across payees was uncovered. `CapitalCompanionEvidenceIndexTests.test_payout_exposure_crossed_checkpoint_references` covers the earlier payout pack's associations. | Editing only the reused case's platform `appliedAmount` to 300 fails its per-payee assertion. Exchanging the two final references fails index validation. The new family contributes two case entries and 22 checkpoint references, including four links to the funds reports. |

The trace characterizes the existing synthetic producer's cross-payee
rejection and resulting effect views. The F04 contract governs the frozen
claim and exposure. External payout adjudication remains outside its scope.
No explicit contract violation was observed.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-cross-payee-movement) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#cross-payee-movement)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_cross_payee_movement.py`
- `validation/2026-12-03-plan-plan-capital-cross-payee-movement/README.md`

## Protected bytes and artifact pins

| Path | Verified identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 file manifest digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json` | SHA-256 `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05` |
| `reference/credit_advance_f04/fixtures/capital_refund_movement_identity_vectors_v1.json` | SHA-256 `41eb8250950bd3dd93f198db6ca60653feff6da46777c5358a46c02fcb188144` |
| `reference/credit_advance_f04/fixtures/capital_cross_payee_movement_vectors_v1.json` | SHA-256 `78a800b1fde9e9ba6e6f3c093bb9d609956ba2ae69d0dec29e30975603222a3c`, Git blob `2cefd94feb144da198b6f6eecea81519348696d9` |

Both locked blobs matched before and after editing. All 108 historical files
matched the starting manifest and HEAD tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`.
Removing the appended family from the index reproduced the prior index
byte for byte. Both predecessor vectors matched HEAD.

## Commands and results

Python 3.12.15, Cargo 1.98.1 and rustc 1.98.1 were used locally. Test
discovery used `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. All Cargo
commands used `CARGO_NET_OFFLINE=true`. `f04` is `reference/credit_advance_f04`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse refs/remotes/origin/main HEAD`, `git symbolic-ref --short HEAD`, `git merge-base HEAD refs/remotes/origin/main` | Clean starting worktree on the supplied branch. The cached main, starting HEAD and merge base matched the supplied SHA. |
| `ls -d /workspace/kix-run/logs/planner_1796226172` | Exit 2. The supplied brief was the task input. |
| Inline `python3.12 -` with `_replay`, `_assert_checkpoint_semantics` and `canonical` | Captured both histories after verifying the expected effect and exposure assertions. |
| Inline `python3.12 -` appending the `_pin` and `_expected_associations` record | Appended one family, two case entries and 22 supplemental checkpoints after confirming that the prior JSON records matched. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p "test_capital_${name}.py"` for `cross_payee_movement`, `payout_exposure`, `payout_conflict_exposure`, `refund_movement_identity` | Two tests passed per file. The new suite includes the detached double-credit control. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py` and the standalone rerun with `--quiet` | The initial run's terminal output was unavailable. The standalone rerun passed all 35 tests. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py -k "$test" -v` for `test_complete_index` and `test_cross_payee_movement_crossed_final_checkpoint_references` | One pass each. Validated 35 families, 513 case and step entries, 211 supplemental observations and 12 supporting entries. Crossing the final references failed as expected. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight suites in the KIX protocol workflow's offline reference step | 2,517 passed. Settlement 225, booking/resale/admission 1,124, F04 376, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. The booking/resale/admission suite used its existing synthetic loopback fixture. |
| `python3.12 scripts/check_openapi_contract.py`, `python3.12 scripts/check_integration_gate_openapi.py` and both `--self-test` invocations | All four passed. Both checks validated the 94-command catalogue. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 42 passed. |
| `python3.12 scripts/check_docs_index.py` and `--self-test` | Both passed. The checker scanned 527 files. |
| `python3.12 scripts/check_ci_test_discovery.py` and `--self-test` | Both passed. The workflow discovers 50 F04 test files. |
| `python3.12 scripts/check_credit_evidence_map.py` and `--self-test` | Both passed. Validated 24 rows and 134 citations. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked`, `cargo test --workspace --locked`, `cargo clippy --workspace --all-targets --locked -- -D warnings` in `runtime/` | All exited 101 before compilation. Workspace resolution requires `duckdb` for `kix-analytics-audit`, which is absent from the offline registry. |
| Inline `python3.12 -` using `TemporaryDirectory`, `shutil.copytree`, `diff -qr`, and the six corresponding original lock entries | Verified byte-identical crate trees for `kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`. The scratch workspace was removed afterward. |
| `cargo test -p kix-kernel --locked --quiet`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked` in the scratch workspace | 139 kernel tests passed. Clippy passed. The tree lists `kix-types` as the sole normal dependency. |
| `cargo test --workspace --locked --quiet`, `cargo clippy --workspace --all-targets --locked -- -D warnings` in the scratch workspace | 332 tests passed across six crates. Workspace Clippy passed. |
| `git hash-object` and `git rev-parse HEAD:<path>` on both locked paths, sorted `sha256sum` of the historical files and `cmp` of the before and after manifests | The locked blobs and the full 108-file archive manifest matched. |
| `git diff --exit-code HEAD -- runtime reference/v0.3-rc1 .aiops docs/tasks .github docs/contracts reference/economics`, `git ls-files --others --exclude-standard` on the same paths, inline `python3.12 -` with `git show` and `git hash-object` | No tracked differences or untracked files in scope of the path check. The inline audit verified the predecessor vectors, existing index bytes and both new artifact pins. |
| `git diff --check`, inline `python3.12 -` checking whitespace in files from `git ls-files --others --exclude-standard -z`, `git status --short --branch --untracked-files=all`, `git rev-parse refs/remotes/origin/main HEAD` | Tracked and new file whitespace checks passed. The worktree contained the eight planned paths and HEAD still matched the cached base. |

## Scope and delivery gates

The replay is source-informed Class B evidence. Product limits remain
`UNDETERMINED` with Astra, legal responsibility remains `UNDETERMINED` with
the User and legal counsel, and external `kix-capital` acceptance remains
`UNVERIFIED`. The local checks cover synthetic execution. Live funds and
provider behavior, production readiness, durability, distributed fencing,
chain finality and regulatory compliance are outside this evidence.

The temporary Rust workspace omits `kix-analytics-audit` and `kix-bcs1`.
The local checks leave full-runtime verification pending. Implementation
and final delivery SHAs are pending supervisor commit. No merge commit
exists for this node. A2 non-author exact-head review and hosted exact-head
KTX kernel verification and KIX protocol verification remain pending. No
run ID, status or conclusion was observed for either workflow. Post-merge
checks apply after an authorized merge.
