# Published resale point minimum watermarks

Task `plan-producer-point-read-watermarks` uses the supervisor-supplied node specification and design plan from planner run `1796091338`. The task has no issue or repository task document. The starting HEAD of `agent/kix-plan-producer-point-read-watermarks` and cached `origin/main` both match the planned base `8cfbcb2df209513e82c4bfc65d806901247bc41f`. The supervisor's offline instruction reserves remote fetch and GitHub actions.

The companion binds to `commerce-resale-read-transport-1` at manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. The tests verify the manifest's integration OpenAPI and both replay inputs, then resolve the four request and success schemas using manifest digest, method, path and query. Two independent in-memory replays provide the process-local cuts. [Point watermark vectors](../../sdk/conformance/vectors/commerce-resale-point-watermarks.vectors.json) · [Published read bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Evidence added |
| --- | --- | --- |
| Published route identity, schemas, and grant | Sufficient. SDK `published read binding lookup` and `ResalePointResponseTests.test_bound_point_response_schemas` cover the transport keys, grants, and unwatermarked HTTP 200 schemas. | SDK conformance resolves four unique binding keys and their request and response pointers. It verifies ten capture references, all 16 cases, and exclusion of this companion from the published manifest and profile. |
| Current and earlier minima return current views | Partial. `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` uses an earlier resale cut for `list_open_listings`. `ReadQueryDigestTests.test_paired_read_query_digests` covers unwatermarked point reads. | Two cases per route compare the complete body and current `accepted_through` with its unwatermarked baseline. The earlier cuts precede the final position on their own journals. Each success matches the published response schema and the digest of the actual request. |
| Other-source cuts refused | Partial. `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation` covers settlement-to-resale refusal on `get_right`. | Each of the four routes returns HTTP 422 and the full `READ_WATERMARK_UNMET` error for a genuine other-source cut from the same gate. |
| Other-gate cuts refused at equal position | Uncovered for the four point routes. | Each of the four routes refuses a genuine cut from the second replay. The tests verify equal source and journal position, equal logical time for resale, and distinct gate generations. |
| Reads preserve journals | Partial. The existing bound HTTP test checks machine state and journal snapshots around the original read sequence. | The socket-free HTTP test compares canonical state and complete journals for every machine around each capture and each matrix case. |

The evidence covers the published grant `local fixture resale reads only`. External Commerce acceptance remains `UNVERIFIED`. Product and privacy policy, provider facts, legal and accounting effects, and economic finality remain `UNDETERMINED`. Pagination, recovery, local-call qualification, write and retry authority, and rollout are outside companion coverage.

The replay exposed no contract violation or undefined behavior. The matrix produced eight HTTP 200 successes and eight HTTP 422 refusals with the exact error body. The 16 requests and ten capture reads preserved all fixture machine states and journals.

## Local verification

Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust 1.98.1. Python suites with child processes used `PYTHONDONTWRITEBYTECODE=1`. Both workflows select full verification for the SDK and integration gate paths. The table records local equivalents for those paths and the kernel boundary.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ResalePointWatermarkTests` | Passed before and after detaching captured responses. |
| `node --test --test-name-pattern='published resale point watermarks' sdk/conformance/conformance.test.mjs` | The first run rejected the pretty-printed companion with `StrictJsonError: whitespace`. Switched to the JSON parser used by neighboring companions and reran successfully. The focused test also passed after adding the published profile path assertion. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 31 passed on both runs. |
| `npm --prefix sdk run conformance` | 39 passed on both runs, including the published manifest verifier for the companion. |
| `npm --prefix sdk run verify-compat` | Passed. `read-model-reference-1` manifest SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `python3.12 -B scripts/check_loopback_host.py --require` | In-process and subprocess loopback checks passed. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The suite emitted a `ResourceWarning` for an unclosed text wrapper. |
| `python3.12 -B scripts/check_docs_index.py`, `check_openapi_contract.py`, `check_integration_gate_openapi.py` and `check_sdk_client.py` under `scripts/`, each plain and with `--self-test` | All eight passed. The docs index counted 511 scanned, 476 indexed and 35 allowlisted files. The three contract and SDK tools reported 94 commands. |
| All commands of the **Stdlib offline document checks** step in `protocol.yml`, using `python3.12 -B` | 69 of 69 passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" -q` | `settlement_f01_f03` 225, `credit_advance_f04` 361, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | The first quiet run was interrupted. A 75-second verbose run with `timeout --signal=INT --kill-after=5s 75s` exited 137 and logged one console test failure. A standalone quiet retry with `timeout --signal=INT --kill-after=5s 240s` exited 124 during the existing companion evidence index's `test_digest_and_reference_controls`. The full suite remains unverified locally. |
| `python3.12 -B -m unittest -v test_commerce_calculation_console.CommerceCalculationConsoleTests.test_edit_invalidation_history_eof_and_launch_counts` from `reference/booking_resale_admission` | The console test flagged during the verbose run passed in isolation. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -v` | 12 passed. Running that module directly from its directory initially failed to import `integration_gate`. Running discovery from the repository root resolved the import. |
| `python3.12 -B scripts/verify_commerce.py --report "$reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$reports/canonical.json"` | Both passed. The reports were written in a temporary directory. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | The architecture and dependency gate passed. All seven architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml --offline --locked -p kix-kernel` | Exit 101. The offline registry index lacked `duckdb`, a dependency of workspace member `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --manifest-path runtime/Cargo.toml --offline --locked -p kix-kernel --edges normal` | Both exited 101 for the same missing workspace dependency. |
| `cargo test --manifest-path runtime/Cargo.toml --offline --locked --workspace` and `cargo clippy --manifest-path runtime/Cargo.toml --offline --locked --workspace --all-targets -- -D warnings` | Both exited 101 for the same missing workspace dependency. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | 16 of 378 registry archives present. |
| Same five Cargo test, Clippy and tree commands against a temporary six-crate workspace with the original crate sources and lockfile entries | 139 kernel tests and 332 subset workspace tests passed. Both Clippy commands passed. `cargo tree` listed `kix-types` as the kernel's sole normal dependency. `diff -qr` verified all six crate copies. The subset excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse HEAD refs/remotes/origin/main`, `git hash-object --no-filters`, `git ls-tree -rz` with `git cat-file blob`, and SHA-256 and `git show HEAD:<path>` comparisons | Both refs remained at the planned base. The two locked blobs and all 108 frozen files matched at entry and completion. Eight published and replay artifacts matched their base bytes, including integration OpenAPI SHA-256 `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc`. |
| `git diff --check HEAD`, protected-path `git diff --exit-code HEAD`, `git status --porcelain=v1 --untracked-files=all --ignored`, and whitespace checks on the two new files | Passed. The worktree inventory contained exactly the six task paths. |

## Protected files and delivery

| Path | Verified Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-resale-point-watermarks.vectors.json`
- `validation/2026-12-01-plan-producer-point-read-watermarks/README.md`

The builder evidence applies to the uncommitted worktree. The supervisor's delivery will identify the implementation and final task head SHAs, and obtain non-author A2 review and exact-head run IDs, statuses and conclusions for both KTX kernel verification and KIX protocol verification. Post-merge evidence awaits an authorized merge. Remote main freshness, hosted bootstrap, Move or circuit runs, proving, disposable-chain journeys, and storage continuity probes were outside the local checks. Full-workspace Rust verification requires a fuller offline dependency cache or hosted CI.
