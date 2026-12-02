# Builder evidence for plan-plan-capital-payout-conflict-exposure

The task input is the supervisor-supplied node specification and design for
planner run `1796140505` (`/workspace/kix-run/logs/planner_1796140505`). The
loop-proposed node depends on `plan-capital-payout-exposure` and carries an A2
review floor. The node has no GitHub issue or separate `docs/tasks/` document.
It calls for reversing `FUNDS` and `FENCED_FAILURE` immediately after the
same organizer payout send, recording receipts, settlement, F04 journal and
exposure at every checkpoint, and rejecting exchanged final outcomes.

Initial HEAD, merge base and the local `origin/main` ref all resolved to
`cba7036ed84c806a6c6725cbaeb1e6c4c125f6f1` on
`agent/kix-plan-plan-capital-payout-conflict-exposure`. The worktree began
clean with zero local base delta. The supplied node and design were available
in the brief. The planner log directory was absent in the builder environment.

## Coverage and acceptance evidence

| Requirement | Prior coverage | Added evidence |
| --- | --- | --- |
| Common setup, frozen draw, successful payout and separate repayment | Sufficient for the successful path in `reference/credit_advance_f04/test_capital_payout_exposure.py::CapitalPayoutExposureTests.test_payout_exposure` and `test_payout_completion_booked_as_repayment_fails`. | Both branches match the pinned parent pack's first five checkpoints, through `FIRST_SEND_INTENT` with the same allocation, request hash and idempotency key. |
| A funds report after a fence | Partial. `reference/v0.3-rc1/test_v02.py::ReviewRegressions.test_final_failure_fence_allows_new_attempt_but_late_fact_is_reviewed` covers a refund. | The organizer payout retains `fn-1` and `mv-out-1` in `conflictingFacts` with `financialApplication=false`, `fundsAmount=0` and `appliedAmount=0`. |
| A fence after funds and preservation throughout both orders | Uncovered for the composed organizer payout and F04. | Funds-first retains `fundsAmount=9700` with `reservationReleased=false` and `appliedAmount=0`. Both branches record `EVIDENCE_CONFLICT` with `review=true`. Each observation preserves the complete settlement, credit and shared exposure from `sent`, including the 10,000 KRW frozen face, four-entry F04 journal, 6,000 KRW outstanding, zero repaid and 4,000 KRW residual. |
| Branch identity and discovery | Partial. `reference/credit_advance_f04/test_capital_companion_evidence_index.py::CapitalCompanionEvidenceIndexTests.test_payout_exposure_crossed_checkpoint_references` checks associations in the successful payout pack. | The replay rejects either exchanged final result on `fundsAmount`. The index rejects exchanged final pointers even though both still resolve. The inventory reaches 34 families, 511 entries, 189 supplemental observations and 12 supporting entries. |

The current fixture behavior follows the existing synthetic payout and F04
producers. The exact conflict receipt fields and retained fact shapes are
characterizations of those producers. No explicit contract violation was
observed. The F04 contract continues to define frozen claim and exposure
observations, and supplies no external payout adjudication semantics.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_payout_conflict_exposure_vectors_v1.json) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-payout-conflict-exposure) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#payout-conflict-exposure)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_payout_conflict_exposure_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_payout_conflict_exposure.py`
- `validation/2026-12-02-plan-plan-capital-payout-conflict-exposure/README.md`

## Protected bytes and artifact pins

| Path | Verified identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` before and after |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` before and after |
| `reference/v0.3-rc1/**` | 108 paths and raw bytes matched HEAD tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json` | SHA-256 `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05` |
| `reference/credit_advance_f04/fixtures/capital_payout_conflict_exposure_vectors_v1.json` | SHA-256 `2afb867091ab817f64d7a2e8051f4dd5414b7928aa7bea6a716a2ec75cf70172`, Git blob `c1984b1601a361ee090cf96a031bcc5ea26e5ff4` |

Removing the appended family reproduces the original Capital JSON byte for
byte. The parent replay and fixture, producer code, contracts, `.aiops/`,
`docs/tasks/` and GitHub workflow files are preserved.

## Commands and results

The verification ran from the repository root using Python 3.12.15, Cargo
1.98.1 and rustc 1.98.1. Test discovery used `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. `f04` below is `reference/credit_advance_f04`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git merge-base HEAD refs/remotes/origin/main` | Clean starting worktree. All three SHAs matched the supplied base. |
| `ls -ld /workspace/kix-run/logs/planner_1796140505` | Exit 2. The brief carried the planner inputs. |
| `git hash-object` on both locked paths, `git diff --exit-code HEAD -- reference/v0.3-rc1` and `git ls-files --others --exclude-standard -- reference/v0.3-rc1` | Startup kernel blobs matched. The archived fixture tree had no diff or untracked paths. |
| Inline `python3.12 -` projecting `_inputs` and `_replay` receipts | The first projection raised `KeyError` because `conflictingFacts` is absent before conflict. The corrected projection produced the expected receipts, retained facts and exposure in both orders. |
| Inline `python3.12 -` with `_replay_pack` and `canonical` | Wrote both actual replays and appended the index family with two case entries, 14 checkpoints and SHA-256 and Git blob pins. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_payout_conflict_exposure.py -v` | 2 passed initially and on the final replay rerun. Both swapped final checkpoints were rejected. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_payout_exposure.py -v` | 2 passed, including the false-repayment control. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p test_capital_companion_evidence_index.py -v` | 34 passed, including the crossed final pointers and the revised inventory. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite" --quiet` for the eight suites in the protocol workflow's offline reference step | 2,512 passed. Settlement 225, booking/resale/admission 1,122, F04 373, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. |
| `python3.12 scripts/check_docs_index.py` and the same with `--self-test` | Both passed. Scanned 522 files. |
| `python3.12 scripts/check_ci_test_discovery.py` and the same with `--self-test` | Both passed. Discovery reaches 49 F04 test files. |
| `python3.12 scripts/check_credit_evidence_map.py` and the same with `--self-test` | Both passed. Validated 24 rows and 134 citations. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` and `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Both exited 101 before compilation. Resolving the full workspace requires `duckdb` for `kix-analytics-audit`, which is missing from the offline registry cache. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| Inline `python3.12 -` with `TemporaryDirectory` and `diff -qr` on `kix-kernel` and `kix-types` | Both crate trees matched their originals. The temporary workspace used the two original lockfile entries and was removed afterward. |
| `cargo test --manifest-path "$scratch_manifest" -p kix-kernel --locked --offline --quiet` | 139 kernel tests passed in the temporary workspace. |
| `cargo clippy --manifest-path "$scratch_manifest" -p kix-kernel --locked --offline --all-targets -- -D warnings` | Passed in the temporary workspace. |
| `cargo tree --manifest-path "$scratch_manifest" -p kix-kernel --locked --offline --edges normal` | `kix-types` was the sole normal kernel dependency. |
| Inline `python3.12 -` using `git ls-tree`, `git rev-parse` and `git show` | Checked raw bytes and membership of all 108 archived paths, both locked blobs, the prior Capital JSON and both new artifact pins. |
| `git diff --exit-code HEAD -- .aiops docs/tasks .github docs/contracts runtime reference/v0.3-rc1 reference/economics` with both parent payout paths appended | Exit 0 on the protected paths and parent evidence. |
| `git diff --check` and `git status --short --branch --untracked-files=all` | Whitespace check passed. The eight changed paths matched the task design. |

## Scope and delivery gates

The supervisor's network restriction superseded the startup fetch. Remote
freshness remains unverified. The isolated kernel test and Clippy runs cover
the kernel and its dependency. Full-runtime Cargo resolution remains blocked
by the offline cache. The booking/resale/admission suite exercised its
existing synthetic loopback test. The replay is source-informed Class B evidence
for mock settlement, payout and credit. External `kix-capital` acceptance
remains `UNVERIFIED`. Product limits remain `UNDETERMINED` with Astra and
legal responsibility remains `UNDETERMINED` with the User and legal counsel.
The trace establishes no live funds execution, provider behavior, production
readiness, durability, distributed fencing, chain finality or regulatory
compliance.

The supervisor owns the implementation and final task commits. A2 non-author
exact-head review, the exact-head KTX kernel verification run and the exact-head
KIX protocol verification run are pending. Both hosted run IDs, statuses and
conclusions are unavailable for this uncommitted delivery. Merge and post-merge
verification are inapplicable to this builder session.
