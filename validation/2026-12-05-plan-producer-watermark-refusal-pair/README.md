# Settlement watermark refusal pair validation

## Task and base

Node `plan-producer-watermark-refusal-pair` has audit floor `A2` and depends on
`plan-producer-point-read-watermarks` and `plan-producer-recovery-action-binding`.
The supplied node brief and design are the task document. The local planner
record is `/workspace/kix-run/logs/planner_1796405760_codex0.last.md`. This node
has no task issue or task file under `docs/tasks/`.

Branch `agent/kix-plan-producer-watermark-refusal-pair` started at
`81449f6a15342ac54ddddb7e6fe7fef1af5ff7b2`, which matched the design base and
cached `origin/main`. Remote freshness is unverified under the supervisor's
network restriction. Git `HEAD` stays at the base through builder handoff. The
implementation and final task commit SHAs are pending supervisor action.

## Coverage and observed results

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| Genuine settlement read and first-receipt recovery | Sufficient for separate outcomes. `ResalePointWatermarkTests.test_minimum_watermarks_on_bound_point_reads` covers same-gate settlement watermarks. `RecoveryActionBindingTests.test_published_recovery_action_binding` checks exact first settlement receipts. | After `bound-commit`, the organizer's unwatermarked view supplies the cut. Both genuine requests dispatch once and carry that cut and their own query digests. Settlement returns the captured `COMMITTED` body and recovery returns the saved first receipt byte for byte with `retry_granted: false`. |
| Same well-formed altered token on both routes | Partial. `ResaleReadTransportTests.test_lost_reply_recovery_never_replays_or_exposes_mismatches` exercises a replaced recovery token on the resale source. The shared settlement-token comparison was uncovered. | Replacing exactly one hex digit keeps both requests schema-valid and both dispatch once. Settlement returns exactly `{"error":"READ_WATERMARK_UNMET","rejected":true}` with HTTP 422. Recovery returns exactly `{"status":"UNKNOWN","retry_granted":false}` with HTTP 200. |
| Same truncated token rejected before dispatch | Uncovered as a pair with dispatch assertions. | Both requests fail their pinned schemas and return HTTP 400 with exactly `{"error":"READ_REQUEST_INVALID","rejected":true}`. `on_core` and `perform_read` receive zero calls and `journalDecision` is `not_attempted`. |
| Preserve fixture state and journals | Partial for the new matrix. Both prerequisite socket-free tests compare snapshots for their own cases. | The capture and all six paired requests preserve canonical state and complete journals for reservation, resale, settlement, admission, and credit. The dispatched reads report `read_only`. Every reply matches the pinned status-specific response schema. |
| Published bindings and grant | Sufficient for the existing inventory. SDK `published read binding lookup` and `Commerce grant lookup` exercise the published inventory. | SDK `published watermark refusal pair` resolves each unique route tuple, verifies both replay pins and the integration OpenAPI schema references, and enumerates all six outcomes. Both bindings and the published profile carry `local fixture resale reads only`. The companion sits outside both published vector lists. |

The observed behavior matched the pinned contract. The replay found no contract
violation or contract-undefined behavior. The gate evidence is source-informed
and covers local fixture resale reads. External Commerce acceptance remains
`UNVERIFIED`. Production visibility, privacy, provider facts, legal and
accounting effects, and economic finality remain `UNDETERMINED`. Durable
recovery, write qualification, production execution, and rollout are outside
the evidence. Every exercised recovery lookup grants zero retry authority.

[Socket-free gate tests](../../integration_gate/test_offline_limits.py) ·
[Existing HTTP recovery coverage](../../integration_gate/test_http_gate.py) ·
[SDK conformance](../../sdk/conformance/conformance.test.mjs)

## Local verification

Toolchains were Python 3.12.15, Node 24.22.1, npm 11.21.1, and Rust and Cargo
1.98.1. The targeted tests ran before the broad suites.

| Command | Actual result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.WatermarkRefusalPairTests` | Passed. One capture and six paired requests. |
| `node --test --test-name-pattern='published watermark refusal pair' sdk/conformance/conformance.test.mjs` | First run failed with `StrictJsonError: whitespace` when the companion was read through the canonical JSON parser. Passed after using JSON parsing for the formatted companion. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 59 passed. |
| `npm --prefix sdk run conformance` | 52 passed. |
| `npm --prefix sdk run verify-compat` | `ok: true` for `read-model-reference-1` with its archived gate input. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true` at SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_docs_index.py` and the same command with `--self-test` | Both passed. 549 files scanned, 514 indexed, and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and the same command with `--self-test` | Both passed. CI reaches the socket-free gate suite. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same command with `--self-test` | Both passed. Integration catalogue has 94 commands. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_read_model_source_map.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | 225 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,134 passed, including the suite's local loopback fixture. |
| `python3.12 -B scripts/verify_canonical.py --report /tmp/kix-watermark-reports.JwkuAc/canonical.json` | `PASS`. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-watermark-reports.JwkuAc/commerce.json` | `PASS`, zero external calls. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed and 7 tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101 because the offline index lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Both exited 101 at the same dependency resolution error. |
| `git archive HEAD runtime/crates/kix-kernel runtime/crates/kix-types`, `cargo generate-lockfile --offline`, and `cargo fmt --all -- --check` in the temporary two-crate workspace | The 19 archived files matched `HEAD`, both generated lock records matched `runtime/Cargo.lock`, and formatting passed. |
| The three kernel Cargo commands above in the temporary two-crate workspace | 139 kernel tests passed, Clippy passed, and the normal dependency tree showed only `kix-types` under `kix-kernel`. |
| `git rev-parse HEAD origin/main`, `git hash-object --no-filters` for each locked file, and `git ls-tree`/`git show` for raw frozen-tree comparison | Both locked blobs matched. The first final inventory detected five generated and untracked `.pyc` files. After removing those files, the original inventory and all 108 frozen file bytes matched `HEAD`. |
| `git diff --check HEAD`, `git diff --exit-code HEAD` for protected paths, `git status --short --branch --untracked-files=all`, and a raw whitespace check of the two new files | Passed. The worktree contains the six changes listed below. |

## Protected inputs and changed paths

| Path | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, 108 files |

- [Companion vector](../../sdk/conformance/vectors/commerce-watermark-refusal-pair.vectors.json)
- [Socket-free gate tests](../../integration_gate/test_offline_limits.py)
- [SDK conformance tests](../../sdk/conformance/conformance.test.mjs)
- [Read transport status](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
- [Documentation index](../../docs/README.md)
- `validation/2026-12-05-plan-producer-watermark-refusal-pair/README.md`

## Deviations and delivery evidence

The replay follows the supplied design. The temporary two-crate workspace
provided the closest offline kernel checks after dependency resolution failed
in the full Rust workspace. Full workspace test and Clippy coverage remain
unverified. A subprocess during broader verification wrote five untracked
bytecode files under the frozen reference. The original tracked bytes matched
throughout, and the five generated files were removed before handoff. The
separate integration HTTP and readiness suites, workflow bootstrap, storage
probes, Move, ZK, and Sui were outside the local checks.

Exact-head KTX kernel verification and KIX protocol verification require the
future published head. Run IDs, statuses, and conclusions are unavailable at
builder handoff. Non-author A2 review is pending. Merge SHA, merge-commit
lock verification, and post-merge CI are inapplicable at this stage.
