# Settlement point-read recovery isolation

## Task and base

The supplied brief and design for `plan-producer-read-recovery-isolation`
are the task input. Planner run `1796432853` recorded the node in
`/workspace/kix-run/logs/planner_1796432853_codex0.last.md`. The node has no
task issue or repository task document. Its prerequisites are
`plan-producer-recovery-action-binding` and
`plan-producer-read-refusals-by-transport`. Its audit floor is `A2`.

The starting and final local branch HEAD on
`agent/kix-plan-producer-read-recovery-isolation`, cached `origin/main`,
and the supplied design base all equal
`878bac926d9ab9234851611e31fbe846b269c63d`. Remote freshness remains
unverified under the supervisor's local-only instruction. The implementation
is in the uncommitted worktree.

## Coverage and observed results

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| Successful and missing settlement reads reuse the commit identifiers | Partial. `SettlementReadPhaseTests.test_paired_settlement_read_phases` covers the committed view and `ReadRefusalTests.test_paired_read_refusals_by_transport` covers missing-subject refusal. | `ReadRecoveryIsolationTests.test_published_read_recovery_isolation` verifies that the local route forwards the envelope and the adopted `X-Request-Id`. The original pair returns HTTP 200 with a `COMMITTED` view and HTTP 422 with exactly `{"error":"UNKNOWN_SETTLEMENT","rejected":true}`. The point-only trace and operation ID exercise the same view and refusal, respectively. |
| Recover the exact first commit receipt after those reads | Missing as a sequence. `RecoveryActionBindingTests.test_published_recovery_action_binding` recovers both original selectors without intervening point reads. | One synthetic commit follows initiate, authorize, and capture. The first commit returns `duplicate: false` and `COMMITTED` at position 4. The test saves the entire receipt as canonical UTF-8. Both original selectors return HTTP 200 `ACCEPTED` after the four point reads, echo the same live cut, and return a receipt byte-equal to the saved receipt. Both point-only selectors return HTTP 200 with exactly `{"status":"UNKNOWN","retry_granted":false}`. |
| Validate recovery and preserve journals | Partial. The existing refusal and action-binding tests compare state and journals for individual reads. | The cut request returns HTTP 200 `CUT_AVAILABLE` for settlement position 4. The cut request and four lookups satisfy the pinned request and response schemas, and every recovery reply carries `retry_granted: false`. All nine reads preserve the canonical state and full journals of reservation, resale, settlement, admission, and credit. Local-call reports `inactive` and recovery reports `read_only` for `journalDecision`. |
| Resolve both route pins and preserve published dispositions | Sufficient for the existing inventory. SDK `published read binding lookup` and `Commerce grant lookup` cover the two grants and seven pending reads. | SDK `published read recovery isolation` verifies both manifests, uniquely resolves each route by digest, method, path, and query, checks the fixture bytes and pointers, and fixes the ordered case matrix and handoff link. The companion sits outside both published vector lists. The local profile has grant `none` and `HOLD_SEMANTIC`. The resale profile has grant `local fixture resale reads only`. All seven pending product reads retain `NOT_BOUND`. |

[Socket-free replay](../../integration_gate/test_offline_limits.py) ·
[SDK conformance](../../sdk/conformance/conformance.test.mjs) ·
[Companion vector](../../sdk/conformance/vectors/commerce-read-recovery-isolation.vectors.json)

The replay matched the pinned contract throughout. It covers process-local
recovery in the synthetic in-memory gate. Durable recovery and production
execution are outside the evidence. Production visibility, privacy,
provider facts, accounting, legal effects, and economic finality remain
`UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`.

## Local verification

Toolchains were Python 3.12.15, Node 24.22.1, npm 11.21.1, and Rust and Cargo
1.98.1. The focused tests ran before the broader suites.

| Command | Actual result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ReadRecoveryIsolationTests` | 1 passed. |
| `node --test --test-name-pattern='published read recovery isolation' sdk/conformance/conformance.test.mjs` | First run failed with `StrictJsonError: whitespace`. After using the existing companion convention for formatted JSON, 1 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 63 passed. |
| `npm --prefix sdk run conformance` | 54 passed, including the published read binding and Commerce grant checks. |
| `npm --prefix sdk run verify-compat` | `ok: true` for `read-model-reference-1` with its archived gate input and the vector's manifest SHA-256. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true` with the vector's manifest SHA-256. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same command with `--self-test` | Both passed. The catalogue contains 94 commands. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py` and the same command with `--self-test` | Both passed. The index check scanned 555 files with 520 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and the same command with `--self-test` | Both passed. The protocol workflow reaches the socket-free suite. |
| `python3.12 -B scripts/check_read_model_source_map.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03 booking_resale_admission credit_advance_f04 ai_delegation token_reward provider_facts payment_effects economics` | All eight suites passed. Counts in order were 225, 1,136, 399, 182, 397, 86, 28, and 99. The existing booking suite includes a localhost admission regression. |
| `python3.12 -B scripts/verify_commerce.py --report "$verification_dir/commerce.json"` | `PASS`, zero external calls. The report was written to a temporary directory. |
| `python3.12 -B scripts/verify_canonical.py --report "$verification_dir/canonical.json"` | `PASS`. The report was written to the same temporary directory. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture verification passed and 7 tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | Each exited 101 at workspace dependency resolution. The local crates.io index lacks `duckdb`, required by the unrelated `kix-analytics-audit` crate. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Both exited 101 at the same resolution error. |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types` and `cargo generate-lockfile --offline` in the temporary kernel workspace | All 19 archived files matched the worktree. Both regenerated package records matched the original `runtime/Cargo.lock`. |
| The same kernel test, Clippy, formatting, and dependency tree commands in the temporary kernel workspace | 139 kernel tests passed. Clippy and formatting passed. The normal dependency tree contains only `kix-types` beneath `kix-kernel`. |
| `git rev-parse HEAD refs/remotes/origin/main`, `git hash-object --no-filters` on the locked kernel files, and byte comparison using `git ls-tree` and `git show` | The base, locked files, and frozen reference matched the expected hashes and bytes. The read binding index, compatibility inputs, and replay fixture matched `HEAD`. |
| `git diff --check HEAD`, `git diff --exit-code HEAD` for the protected paths, and `git status --short --branch --untracked-files=all` | No whitespace errors or protected-path changes. Only the six task paths appear in the worktree diff and untracked file list. |

## Protected files and changed paths

| Protected path | Before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f`. |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 files compared byte for byte with `HEAD`. |

- [Companion vector](../../sdk/conformance/vectors/commerce-read-recovery-isolation.vectors.json)
- [Socket-free gate tests](../../integration_gate/test_offline_limits.py)
- [SDK conformance tests](../../sdk/conformance/conformance.test.mjs)
- [Read transport handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-05-plan-producer-read-recovery-isolation/README.md`

## Deviations and delivery evidence

The replay follows the supplied design. The local-only instruction limited
base verification to the cached remote-tracking ref. Offline Cargo resolution
limited Rust verification to workspace formatting, architecture checks, and
isolated kernel checks. Local protocol verification covers the affected
offline checks. Hosted workflows, CLI bootstrap, storage, Move, ZK, and Sui
execution are outside this evidence.

Implementation and final task commit SHAs are pending the supervisor's
commit. Non-author A2 review and exact-head KTX kernel verification and KIX
protocol verification remain pending a published head. Both workflows'
run IDs, statuses, and conclusions are unavailable. Merge SHA, merge-commit
lock verification, and post-merge CI are inapplicable at this stage.
