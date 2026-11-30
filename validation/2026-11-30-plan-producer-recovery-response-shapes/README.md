# Published operation recovery response shapes

Task `plan-producer-recovery-response-shapes` uses the supervisor-supplied node and design plan from planner run `1796022506` as its task document. The branch `agent/kix-plan-producer-recovery-response-shapes` and cached `origin/main` both resolved to `e85cda43a4051df3c65498025ee48dbae9dea036`, matching the planned base. The supervisor reserved remote Git and GitHub actions, so the base check used the cached ref.

The companion covers HTTP 200 for `POST /x-kix-contract-only/read/get_operation_recovery` under `commerce-resale-read-transport-1`. It resolves the binding row's `response_ref` and checks the OpenAPI bytes against the manifest before evaluating the schema. The resale manifest SHA-256 and sidecar value are `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. The integration OpenAPI SHA-256 is `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc`. The companion sits outside the manifest's vector list. [Response vectors](../../sdk/conformance/vectors/commerce-recovery-response-shapes.vectors.json) · [Published binding index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Evidence added |
|---|---|---|
| Genuine outcomes, process-local cuts and read-only dispatch | Sufficient. `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` already checks exact body shapes, same-process cuts, state, journals and write-dispatch counts. | The same replay supplies complete response values for schema evaluation. `request-cut` matched branch 1, `recover-first-receipt` matched branch 0 and `stale-cut` matched branch 2. |
| Exact retained first receipt | Partial. The handoff compared the complete receipt with the pinned journey receipt. | The test also compares the recovered receipt with the canonical first dispatch response captured before simulated reply loss. The expected journey receipt is resolved at `commerce_journey_receipts_v1.json#/steps/23/receipt`. |
| Pinned response branches | Partial. The SDK's `published read binding lookup` checks the binding key and published envelope descriptors. | The test evaluates each OpenAPI branch against each complete replay reply, including referenced watermark constraints. The SDK checks the response pointer, replay references, case inventory and manifest exclusion. |
| Detached single-field variants | Uncovered. The request companion covers request fields. | Missing accepted receipt, an extra receipt on each other outcome, wrapped unknown and three false-to-true retry changes each matched zero branches. The original canonical response bytes survived all seven copies. |

The grant is `local fixture resale reads only`. `UNKNOWN` grants zero retry authority. Product policy, privacy, legal and accounting effects, provider facts and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The exercised cases revealed no contract violation or contract-undefined characterization.

## Local verification

Python 3.12.15, Node 24.22.1 and Rust 1.98.1. The gate and SDK tests select full verification in both repository workflows.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_commit_recovery_handoff` | 1 passed, including three genuine replies and seven controls. |
| `node --test --test-name-pattern='published recovery (request\|response) shapes\|published read binding lookup\|vendored producer manifests' sdk/conformance/conformance.test.mjs` | Initial run passed 3 and failed 1 when the canonical manifest parser rejected whitespace in the formatted companion. After switching the companion, binding index and fixture reads to the standard JSON parser, all 4 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 25 passed. |
| `npm --prefix sdk run conformance` | 36 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` with digest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with the pinned resale digest. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults`, then the same command with `PYTHONDONTWRITEBYTECODE=1` | 156 passed on each run. The first run generated 42 ignored subprocess bytecode files, which were removed before the second run. Both runs emitted a `ResourceWarning` for an unclosed text wrapper. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B scripts/check_loopback_host.py --require` | In-process and subprocess loopback checks passed. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, and `python3.12 -B scripts/check_sdk_client.py`, each also with `--self-test` | All six passed. The OpenAPI and SDK pin checks each reported 94 commands. |
| `python3.12 -B scripts/check_docs_index.py`, also with `--self-test` | Both passed. The final index check reported 502 scanned, 467 indexed and 35 allowlisted. |
| All commands from the **Stdlib offline document checks** step in [protocol.yml](../../.github/workflows/protocol.yml), with `PYTHONDONTWRITEBYTECODE=1 python3.12 -B` | 69 of 69 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/$suite -t reference/$suite` for the eight reference suites in `protocol.yml` | All eight passed, 2,486 tests total. `settlement_f01_f03` 225, `booking_resale_admission` 1,115, `credit_advance_f04` 354, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28 and `economics` 99. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B scripts/verify_commerce.py --report "$kix_response_reports/commerce.json"` and `PYTHONDONTWRITEBYTECODE=1 python3.12 -B scripts/verify_canonical.py --report "$kix_response_reports/canonical.json"` | Both passed and wrote temporary reports. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency checks passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | All five exited 101 during workspace dependency resolution because the offline registry index lacks `duckdb` for `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | Reported 16 of 378 registry archives present. |
| The same five offline Cargo test, Clippy and tree commands in a temporary six-crate workspace | Kernel 139 passed and subset workspace 332 passed. Both Clippy checks passed. The kernel's only normal dependency was `kix-types`. `diff -qr` verified the six source copies and the workspace reused their original lockfile entries. The subset excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse`, `git hash-object --no-filters`, `sha256sum`, and raw inventory and byte comparison with `git ls-tree -rz` and `git cat-file blob` | Both lock hashes, the published pins and all 108 frozen reference files matched. |
| `git diff --check HEAD`, scoped `git diff --exit-code HEAD`, `git --no-optional-locks status --porcelain=v1 --untracked-files=all --ignored`, and a raw whitespace check of the two new files | Only the six task paths listed below had worktree changes or additions. Protected paths and tracked vectors matched HEAD. Whitespace checks passed. |

## Protected paths and delivery

| Path | Expected Git object |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | 108 files at tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-recovery-response-shapes.vectors.json`
- `validation/2026-11-30-plan-producer-recovery-response-shapes/README.md`

The evidence pertains to the uncommitted worktree. The supervisor owns the implementation and final task commit SHAs. Exact-head KTX kernel verification and KIX protocol verification each await a run ID, status and conclusion after delivery. Non-author A2 review and post-merge checks are pending their respective delivery steps. Full-workspace Rust verification awaits a populated offline cache. Hosted bootstrap, Move and circuit verification, proving, disposable-chain execution and storage probes were outside this local verification. The results cover local fixture behavior and regression checks.

The docs index link is the additional path beyond the design plan because the repository's document checker requires new validation records to be indexed.
