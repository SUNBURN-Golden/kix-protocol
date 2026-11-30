# Capital draw restore checkpoints

Task `plan-capital-draw-restore-checkpoints` uses the supervisor-supplied node specification and design plan from planner run `1796030787`. The node has no task issue or file under `docs/tasks/`.

The branch `agent/kix-plan-capital-draw-restore-checkpoints` started at `29e53fb4d3fbe8575092f174434ef7aff27e02b7`, which matched the local `origin/main` ref. The supervisor restricted the session to local work. The live remote tip, implementation commit, final review head and merge SHA are pending supervisor verification or publication.

## Coverage and outcomes

| Requirement | Existing coverage | Evidence added |
| --- | --- | --- |
| An accepted draw refuses at a captured settlement checkpoint | Partial. `CapitalDrawRefusalAfterRestoreTests.test_draw_refusal_pair` starts with S1's pre-draw journal and a stored refusal. | `CapitalDrawRestoreCheckpointTests.test_draw_restore_checkpoints` replays L1's accepted four-entry journal at `CAPTURED` and observes `CreditError` with `SETTLEMENT_NOT_COMMITTED`. |
| Both committed views reproduce the original frozen credit | Partial. `CapitalLaterStatementVectorTests.test_frozen_credit_and_observers` checks L1’s live history and frozen arithmetic. | The new replay compares views, claim, accepted journal, canonical state and digest to L1 at both commits. Both restores retain 60,000 confirmed cash on face and 15,000 outstanding, with zero repaid. The later view supplies 97,000 confirmed cash. |
| The original exposure and settlement sources survive each restore | Partial. The two predecessor suites check state preservation in their own histories. | Every attempt compares its source settlement view, journal, canonical state and digest before and after. The original snapshot, shared exposure and input journal are also checked. |
| Crossed references are rejected | Uncovered for this comparison. `CapitalCompanionEvidenceIndexTests.test_later_statement_crossed_references` checks the predecessor’s entries. | The new index control swaps the two valid committed pointers in the index and in a detached, re-pinned vector. Case identity rejects each swap even though both credit results are identical. |

The capture, initial commit and first `part-2` statement views have 3, 4 and 7 accepted settlement entries. Both successful restores reproduce F04 digest `7d44431af668ec525d380448c5a6bffdbcd89ee3085a6b0e650c054d975ea4ee`. The companion index resolves 29 packs, 500 entries, 156 supplemental observations and 12 supporting entries. [F04 §7.4](../../docs/contracts/CREDIT_ADVANCE_F04.md#74-재생) · [F04 §7.5](../../docs/contracts/CREDIT_ADVANCE_F04.md#75-정산-게이트) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#draw-restore-checkpoints)

## Byte pins

| Artifact | SHA-256 | Git blob |
| --- | --- | --- |
| `capital_later_statement_v1.json` | `1d0e7e806258b3bdaca08da0d4486fcdaf119fdb41470ac48f4df4602821ae4b` | `5cd80de37aad4c4ed8aca10208606f79e7856e49` |
| `capital_later_statement_vectors_v1.json` | `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` | `bbbd19e8ba7db7f7617a5fe0742e1663aa336cff` |
| `capital_draw_restore_checkpoints_vectors_v1.json` | `0a467d90bf63a81f6935c9638f4ce705a05703e9e275fd7ff2efc41129184e1b` | `0b4584cfc7ea1504a1b27b979f2a94baa0b974dc` |

The two L1 SHA-256 pins are checked before replay. All paths above are relative to `reference/credit_advance_f04/fixtures/`.

The before and after Git blobs were `69564b166f0c27f9af5d8422f0a466b18d74c20f` for `runtime/crates/kix-kernel/src/lib.rs` and `b607996c83a119c349f1cc90469ac1ba82764e20` for `runtime/crates/kix-kernel/tests/quarantine_capacity.rs`. The sorted SHA-256 manifests for all 108 tracked files under `reference/v0.3-rc1/` were byte-identical with digest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b`.

## Local verification

Python commands ran from the repository root with `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. The focused discovery command used `-s reference/credit_advance_f04 -t reference/credit_advance_f04 -p 'test_capital_<case>.py' -v`. Each reference suite used `python3 -B -m unittest discover -s reference/<suite> -t reference/<suite>`.

| Command or invocation | Observed result |
| --- | --- |
| `git rev-parse --verify refs/remotes/origin/main`, `git rev-parse HEAD`, `git branch --show-current` | Local main ref and branch HEAD agree at the base above. |
| `git hash-object` for both kernel locks and the three vector artifacts; sorted `git ls-files -z reference/v0.3-rc1` manifest hashed with `sha256sum` and compared with `cmp` | Matched the recorded Git blobs and the 108-file frozen manifest before and after. |
| Focused discovery for `draw_restore_checkpoints`, `later_statement_vectors`, `draw_refusal_after_restore`, `companion_evidence_index` | 1, 4, 1 and 29 tests passed. |
| Reference discovery for `settlement_f01_f03`, `booking_resale_admission`, `credit_advance_f04`, `ai_delegation` | 225, 1,117, 359 and 182 tests passed. |
| Reference discovery for `token_reward`, `provider_facts`, `payment_effects`, `economics` | 397, 86, 28 and 99 tests passed. |
| `python3 -B scripts/check_<check>.py`, plain and with `--self-test`, for `docs_index`, `ci_test_discovery`, `settlement_evidence_map`, `credit_evidence_map`, `openapi_contract`, `integration_gate_openapi` | All checks and self-tests passed. The discovery check reached the 44 F04 test files. |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 28 tests passed. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture check passed and all 7 self-tests passed. |
| `RUSTUP_TOOLCHAIN=1.98.1 cargo fmt --all -- --check` from `runtime/` | Passed. The preliminary `RUSTUP_TOOLCHAIN=stable rustc --version` lookup failed on the read-only rustup directory. The pinned Cargo and Rustc commands returned version `1.98.1`. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` from `runtime/` | Each exited 101 during workspace dependency resolution because the offline index lacks `duckdb`, a dependency of `kix-analytics-audit`. |
| `python3 -B scripts/check_cargo_offline_cache.py --require` | Exited 1. The cache had 16 of 378 locked registry archives. |
| `diff -qr` for the copied crates, `cargo generate-lockfile --offline`, and a parsed lock comparison in a temporary two-crate workspace | Both crate trees matched the repository and both package entries matched `runtime/Cargo.lock`. |
| Same kernel `cargo test`, `cargo clippy` and `cargo tree` commands in the temporary workspace | 139 tests passed. Clippy passed. The normal dependency tree lists only `kix-types`. |
| `git diff --check` and protected-path `git diff --exit-code HEAD -- …` | Passed. |

The full Rust workspace remained unavailable offline. The fallback used byte-identical copies of `kix-kernel` and `kix-types` with the workflow's pinned toolchain. Local verification covers the touched evidence paths. Hosted workflows, external dependencies, storage probes and Move/ZK journeys were outside this run.

## Scope and outstanding gates

The observed results match F04 §§7.4–7.5. The fixture surfaced no contract violation or contract-undefined behavior. This is source-informed Class B in-memory evidence. External `kix-capital` acceptance is `UNVERIFIED`. Product limits and repayment terms are `UNDETERMINED` with Astra. Legal responsibility is `UNDETERMINED` with the User and legal counsel. Live funds, provider calls, custody, chain finality, distributed fencing and production durability are outside this verification.

Exact-head KTX kernel verification and KIX protocol verification have no run ID, status or conclusion for this working tree. A2 non-author review and post-merge verification are pending the supervisor workflow.
