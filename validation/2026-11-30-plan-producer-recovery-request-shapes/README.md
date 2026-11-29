# Published recovery request shapes

Task `plan-producer-recovery-request-shapes` uses the supervisor-supplied node and design plan from planner run `1795960743` as its task document. Branch `agent/kix-plan-producer-recovery-request-shapes` and cached `origin/main` started at `e7928e9970d98bd18fb9413ebcf2c53c273725a9`, matching the planned base. The supervisor reserved remote Git and GitHub actions, so local verification used the cached ref.

The companion addresses `POST /x-kix-contract-only/read/get_operation_recovery` under `commerce-resale-read-transport-1`. The manifest SHA-256 is `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. Its integration OpenAPI SHA-256 is `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc`. The companion sits outside the manifest's vector list. [Companion vector](../../sdk/conformance/vectors/commerce-recovery-request-shapes.vectors.json) · [Published binding index](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage and observed results

| Requirement | Existing coverage | Evidence added here |
|---|---|---|
| Exhaustive schema and gate agreement | Uncovered. `ResaleReadTransportTests.test_lost_reply_recovery_never_replays_or_exposes_mismatches` covers two malformed shapes. | `RecoveryRequestShapeTests.test_published_recovery_request_shapes` materializes the full four-field power set and the explicit false control. It evaluates the pinned schema independently and routes the same payloads through `GateHandler.route` with in-memory HTTP headers and body. All four schema-valid cases returned HTTP 200. The other 12 shapes and the false control returned HTTP 400 with `READ_REQUEST_INVALID` and `rejected: true` before read dispatch. |
| Recover the exact first receipt with either identity | Partial. `ResaleReadTransportTests.test_lost_reply_recovery_never_replays_or_exposes_mismatches` checks both lookups after a lost reply, and `test_first_settlement_write_can_recover_after_deadline_without_binding` covers a settlement cut and receipt after a deadline. | One accepted `resale_set_clock` write used operation ID `queued-clock` and trace ID `queued-clock-trace`. Each identity returned `CUT_AVAILABLE` without a receipt. Each subsequent `through` request reused that identity's issued watermark and returned `ACCEPTED` with a canonical JSON match to the full first receipt. |
| Read-only dispatch, zero journal appends and zero retry authority | Partial. The same loopback recovery tests check read-only behavior for their cases. | Every request left `commerce.snapshot` identical, including all machine states and exported journals. The four HTTP 200 responses all carried Boolean `retry_granted: false` and had `journalDecision: read_only`. |
| Published binding and grants | Sufficient. The SDK's `published read binding lookup` pins the route and both profile grants, plus `HOLD_SEMANTIC` for the 94-command SDK. | The companion-binding test checked the exact transport key, the verifier's manifest digest, the pinned write reference and the companion's exclusion from the published manifest. |

The resale grant is `local fixture resale reads only`. The enlarged SDK retains `grants: "none"` and `HOLD_SEMANTIC` under `read-model-reference-1`. No contract discrepancy or undefined behavior arose within the tested request matrix. Product policy, legal, privacy, accounting, provider facts and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`.

## Local verification

Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust 1.98.1. The gate and SDK test paths select full verification in the repository workflows.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest integration_gate.test_offline_limits.RecoveryRequestShapeTests` | Passed on both runs. The single test checked 17 requests. |
| `node --test --test-name-pattern='published recovery request shapes companion binding\|published read binding lookup' sdk/conformance/conformance.test.mjs` | Initial run passed the binding lookup and failed the new test because the strict manifest parser rejected whitespace in the readable companion JSON. After switching the companion and index reads to the repository's standard JSON parser, both tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 23 passed. |
| `python3.12 -B scripts/check_integration_gate_openapi.py`, also with `--self-test` | Both passed. The integration document declares 94 commands. |
| `python3.12 -B scripts/check_openapi_contract.py`, also with `--self-test` | Both passed. The contract pins 40 core, 44 FSM and 10 read commands. |
| `python3.12 -B scripts/check_sdk_client.py`, also with `--self-test` | Both passed. The SDK pin covers 94 commands. |
| `npm --prefix sdk run conformance` | 35 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` with digest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with the exact resale digest above. |
| `python3.12 -B scripts/check_loopback_host.py --require` | Passed for in-process and subprocess loopback. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The suite emitted a `ResourceWarning` for an unclosed text wrapper. |
| All commands in the **Stdlib offline document checks** block of [protocol.yml](../../.github/workflows/protocol.yml), with `python3.12 -B` and `PYTHONDONTWRITEBYTECODE=1` | 69 of 69 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight reference suites in `protocol.yml` | All eight passed, 2,477 tests total. `settlement_f01_f03` 225, `booking_resale_admission` 1,113, `credit_advance_f04` 347, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28 and `economics` 99. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B scripts/verify_commerce.py --report "$kix_recovery_reports/commerce.json"` and `PYTHONDONTWRITEBYTECODE=1 python3.12 -B scripts/verify_canonical.py --report "$kix_recovery_reports/canonical.json"` | Both passed and wrote reports to a temporary directory. |
| `python3.12 -B ../scripts/verify_runtime_architecture.py` and `python3.12 -B ../scripts/test_runtime_architecture.py` from `runtime/` | Architecture gate and all seven tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | All five exited 101 during dependency resolution because the offline cache lacks `duckdb`, which belongs to `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | Reported 16 of 378 registry archives present. |
| Same five offline Cargo test, Clippy and tree commands in a temporary six-crate workspace | Kernel 139 passed and subset workspace 332 passed. Both Clippy checks passed. The kernel's sole normal dependency was `kix-types`. `diff -qr` confirmed copied crate bytes, and the temporary workspace reused its members' original lockfile entries. The subset omitted `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse` for cached main and HEAD, `git hash-object --no-filters` for the kernel locks, `sha256sum` for the resale manifest and integration OpenAPI, and a raw inventory and byte comparison with `git ls-tree -rz` and `git cat-file blob` for the frozen reference | The base, both kernel hashes, published digests, and all 108 reference files matched. |
| `git diff --check HEAD`, scoped `git diff --exit-code HEAD` over protected and pinned paths, and `git --no-optional-locks status --porcelain=v1 --untracked-files=all --ignored` | Clean whitespace and protected paths. Worktree status listed the five paths below. A raw check of the new files confirmed final newlines and no trailing whitespace. |

## Protected paths and delivery

| Path | Value verified before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 paths match cached main's tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-recovery-request-shapes.vectors.json`
- `validation/2026-11-30-plan-producer-recovery-request-shapes/README.md`

The evidence pertains to the uncommitted worktree. The supervisor owns the implementation and final commit SHAs. The KTX kernel verification and KIX protocol verification run IDs, statuses and conclusions await exact-head CI. Non-author A2 review and post-merge verification are pending their respective delivery steps. Full-workspace Rust verification awaits a populated cache. Hosted bootstrap, Move and circuit verification, proving, disposable-chain execution and storage probes were outside the local run. The results cover in-memory fixture behavior and bounded regressions only.
