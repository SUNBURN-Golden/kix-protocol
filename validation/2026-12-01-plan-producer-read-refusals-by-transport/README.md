# Missing-subject read refusals by transport

Task `plan-producer-read-refusals-by-transport` uses the supervisor-supplied node specification and design plan as its task document. Branch `agent/kix-plan-producer-read-refusals-by-transport` and cached `origin/main` started at `eea6ccd6d5b088bb2305d43f1a2b2bafa8e68b61`, which matches the specified base. The supervisor's offline delivery rule precluded a remote fetch. The planner output at `/workspace/kix-run/logs/planner_1796054014_codex0.last.md` agrees with the supplied objective and acceptance criteria.

## Coverage and observations

| Requirement | Existing coverage | Builder evidence |
|---|---|---|
| Bind eight schema-valid missing-subject requests | Partial. `published read binding lookup` covers the index and `paired read query digests` covers successful requests. | `paired read refusals by transport` checks exact key coverage, unique keys and the selected subject fields. `ReadRefusalTests.test_paired_read_refusals_by_transport` resolves each key and confirms dispatch after request parsing. |
| Compare complete refusals and check journal appends | Partial. `ReadQueryHostTests._assert_rejections_leave_state` covers unknown local subjects. `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation` and the other resale transport cases cover selected refusals. | The new socket-free replay checks all eight status/body pairs through `GateHandler.route()`. Every request left each FSM's canonical state and exported journal equal to its pre-request snapshot. Every journal started empty. |
| Reject replies swapped between transports | Gap. The binding and digest tests swap keys or digests. | All eight opposite-transport expectations raised the reply-mismatch assertion, two for each query, with the original observations and request keys held fixed. |
| Verify pinned tuples and dispositions | Sufficient. `published read binding lookup` checks both manifests, the grants, local `HOLD_SEMANTIC`, and seven pending `NOT_BOUND` rows. | Both verifier runs passed using their published gate inputs. Local-call carries `grants: "none"` and `HOLD_SEMANTIC`. The resale grant is `local fixture resale reads only`. Seven product reads have `NOT_BOUND` status. |
| Publish the companion | Gap. The handoff links the point-response companion. | The resale read handoff links the refusal vector. The SDK test checks the link and exclusion from both manifest vector lists. The docs index links this validation. |

Each request uses `POST`. The local-call path is `/x-kix-contract-only/local-call`. The resale path is `/x-kix-contract-only/read/<query>`. The fixture stores the full request and expected HTTP status and JSON body for each indexed combination. [Portable vector](../../sdk/conformance/vectors/commerce-read-refusals-by-transport.vectors.json) · [Published bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Read handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)

| Query | Local-call selector | Local-call status / body | Resale selector | Resale status / body | Journal entries appended per request |
|---|---|---|---|---|---|
| `get_listing` | `body.listing_id` | `422 {"error":"UNKNOWN_LISTING","rejected":true}` | `listing_id` | `404 {"error":"NOT_FOUND","rejected":true}` | 0 |
| `get_right` | `body.right_id` | `422 {"error":"UNKNOWN_RIGHT","rejected":true}` | `right_id` | `404 {"error":"NOT_FOUND","rejected":true}` | 0 |
| `get_presentation` | `body.right_id` | `422 {"error":"UNKNOWN_RIGHT","rejected":true}` | `right_id` | `404 {"error":"NOT_FOUND","rejected":true}` | 0 |
| `get_settlement` | `body.settlement_id` | `422 {"error":"UNKNOWN_SETTLEMENT","rejected":true}` | `listing_id` | `404 {"error":"NOT_FOUND","rejected":true}` | 0 |

The replay found no contract violation or undefined behavior in these cases. The local-call errors follow the point query contract, and resale uses the owner-approved missing-subject refusal. Product policy, privacy, legal and accounting effects, provider facts and economic finality are `UNDETERMINED`. External Commerce acceptance is `UNVERIFIED`. [Read model contract](../../docs/contracts/READ_MODEL_QUERIES.md) · [Resale read decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md)

## Local commands and results

Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust 1.98.1. The gate and SDK test paths select full verification in the repository workflows.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ReadRefusalTests` | Passed. Replayed all eight requests and exercised eight reply swaps. |
| `node --test --test-name-pattern='paired read refusals by transport\|published read binding lookup' sdk/conformance/conformance.test.mjs` | First run passed the lookup and failed on whitespace because the strict manifest parser expects compact JSON. Switched the vector test to `JSON.parse`, as used for other formatted companions. Both tests passed on rerun. |
| `python3.12 -B scripts/check_docs_index.py` and `python3.12 -B scripts/check_docs_index.py --self-test` | Both passed. The checker found 508 scanned paths, with 473 indexed and 35 allowlisted. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 29 passed. |
| `npm --prefix sdk run conformance` | 38 passed. |
| `npm --prefix sdk run verify-compat` | `ok: true`, `SEMANTIC_CONFORMANCE`, `read-model-reference-1` at `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` using the archived integration OpenAPI. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok: true`, `SEMANTIC_CONFORMANCE`, `commerce-resale-read-transport-1` at `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` using the published integration OpenAPI. |
| `python3.12 -B scripts/check_loopback_host.py --require` | In-process and child-process loopback probes passed. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. Emitted a `ResourceWarning` for an unclosed text wrapper. Child processes generated ignored Python caches. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, and `python3.12 -B scripts/check_sdk_client.py`, each plain and with `--self-test` | All six passed. Both OpenAPI checkers and the SDK checker verified the 94-command catalogue. |
| `python3.12 -B scripts/check_sdk_client.py --verify-source` | Passed. The producer source commit, tree and input bytes matched. |
| Each command in the **Stdlib offline document checks** run block of `protocol.yml`, with `python3.12 -B` | 69 of 69 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight suites under **Offline reference state machines and OpenAPI pins** in `protocol.yml` | All eight passed, 2,493 tests total. `settlement_f01_f03` 225, `booking_resale_admission` 1,117, `credit_advance_f04` 359, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99. |
| `python3.12 -B scripts/verify_commerce.py --report <temp>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temp>/canonical.json` | Both passed. Reports were temporary. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | The architecture checker and all seven tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline -p kix-kernel --locked`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, and `cargo tree --offline -p kix-kernel --edges normal --locked` from `runtime/` | All exited 101 at dependency resolution. The workspace's `kix-analytics-audit` requires `duckdb`, which was missing from the offline index. |
| `cargo test --offline --workspace --locked` and `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` from `runtime/` | Both exited 101 at the same dependency resolution step. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | Exit 0. The cache contained 16 of 378 locked registry archives. |
| The same five Cargo test, Clippy and tree commands in a temporary six-crate workspace | All passed. The kernel passed 139 tests and the subset workspace passed 332. The kernel's only normal dependency was `kix-types`. `diff -qr` confirmed the copied crate trees before verification. The temporary manifest and lock entries excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse`, `git hash-object --no-filters`, `git ls-tree -rz`, raw-byte comparisons using `git cat-file blob`, and SHA-256 comparisons with the published sidecars | Cached main and HEAD match the task base. The kernel blobs, frozen reference files and both manifest digests matched before and after implementation. `sha256sum -c` could not parse the digest-only sidecars on the initial attempt. Direct digest comparison passed. |
| `git diff --exit-code <base> -- .aiops .github docs/tasks reference/v0.3-rc1 runtime sdk/compat docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json docs/contracts/openapi` | Passed. The loopback suite's 42 generated bytecode files were removed before the final inventory. |
| `git diff --check HEAD`, `git diff --exit-code --cached`, `git status --porcelain=v1 --untracked-files=all --ignored`, and Python checks of the two added files and their incoming links | Passed. The diff has six paths with no staged changes or generated files. Both new files have final newlines and no trailing whitespace. Both direct links resolve. |

## Protected paths and delivery

| Path | Verified before and after implementation |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 file paths and raw bytes match Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-read-refusals-by-transport.vectors.json`
- `validation/2026-12-01-plan-producer-read-refusals-by-transport/README.md`

Implementation and final task commit SHAs are pending supervisor delivery. Non-author A2 review and both exact-head workflows are pending, with no KTX kernel verification or KIX protocol verification run IDs, statuses or conclusions available. Merge commit and post-merge CI are inapplicable at this stage.

The local evidence covers the fixture behavior and the checks above. Full-workspace Rust verification awaits the dependency cache or hosted CI. Workflow bootstrap, Move, proving, storage and disposable-chain jobs were outside this local run. Production behavior and external Commerce acceptance remain unverified.
