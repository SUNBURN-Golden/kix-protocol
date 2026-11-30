# Published resale point response schemas

Task `plan-producer-resale-point-responses` uses the supervisor-supplied node specification and design plan from planner run `1796030787`. The task has no issue or repository task document. At session start, both the branch `agent/kix-plan-producer-resale-point-responses` and cached `origin/main` resolved to the planned base `d25aa5d10ff4ef6e30619da4568256987bc8b20d`. The supervisor's offline rule reserves the remote fetch and all GitHub actions.

The four successful reads use the `commerce-resale-read-transport-1` manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` and the pinned integration OpenAPI SHA-256 `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc`. The socket-free gate test verifies both replay inputs against the manifest and uses the method, path and query with that manifest digest to resolve each response schema. Each reply includes its fresh process-local watermark. [Point response vectors](../../sdk/conformance/vectors/commerce-resale-point-responses.vectors.json) · [Published read bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Evidence added |
| --- | --- | --- |
| Transport key, published pins and grant boundaries | Sufficient. SDK `published read binding lookup` covers binding keys, profile grants, local-call `HOLD_SEMANTIC`, and the seven pending reads. | The new SDK case resolves the four response pointers to their exact operation schemas, checks every fixture reference and the case inventory, and verifies that the companion sits outside both the manifest and the published profile. |
| Replay order and query digests | Sufficient. `ReadQueryDigestTests.test_paired_read_query_digests`, SDK `paired read query digests`, and `integration_gate/test_http_gate.py`'s `test_bound_companion_visibility_freshness_and_nonmutation` cover replay and digests. | The point response test shares the bound setup replay with the digest test, including `SETTLEMENT_BINDING_CONFLICT` and `SETTLEMENT_NOT_COMMITTED` before commit and transfer. |
| Complete HTTP 200 replies | Partial. The HTTP test checks selected fields and the digest test checks envelope markers. | The `holder-listing`, `right-holder`, `presentation-current` and `settlement-organizer` replies pass full schema evaluation. The settlement request uses `list-1` and the reply carries `settle-read-1`. |
| Four response controls and nested array elements | Uncovered. Recovery companions cover different request and response schemas. | Each route schema rejects its corresponding control. A focused check rejects a boolean for the integer `face` field in a `FixtureClaim.obligations` item. The genuine replies retain their canonical bytes after all controls. |

The controls are the successful same-listing local-call result envelope, a right without `ticket`, a presentation with `venue_credential_reissued: true`, and a settlement with `funds_executed: true`. The exercised cases revealed no contract violation or contract-undefined characterization.

The evidence covers `local fixture resale reads only`. External Commerce acceptance remains `UNVERIFIED`. Product and privacy policy, provider facts, legal and accounting effects, and economic finality remain `UNDETERMINED`. Pagination, recovery, write qualification, the seven `NOT_BOUND` reads and production behavior are outside the point response coverage.

## Local verification

Python 3.12.15, Node 24.22.1 and Rust 1.98.1. The SDK and integration gate paths select full verification in both repository workflows. Python commands used `PYTHONDONTWRITEBYTECODE=1`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ResalePointResponseTests` | 1 passed. An additional stdin run of the test with a `unittest.TextTestResult` subclass printed all nine successful subtests, including four matches, four rejections and the malformed obligation item. |
| `node --test --test-name-pattern='published resale point response schemas\|published read binding lookup\|paired read query digests' sdk/conformance/conformance.test.mjs` | 3 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 27 passed. |
| `npm --prefix sdk run conformance` | 37 passed. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with the resale manifest digest above. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` with digest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. The suite emitted a resource warning for an unclosed text wrapper. |
| `python3.12 -B scripts/check_loopback_host.py --require` | In-process and subprocess loopback checks passed. |
| `python3.12 -B scripts/check_docs_index.py`, `check_openapi_contract.py`, `check_integration_gate_openapi.py`, and `check_sdk_client.py` under `scripts/`, each plain and with `--self-test` | All eight passed. The docs index counted 505 scanned, 470 indexed and 35 allowlisted. The contract and SDK checks reported 94 commands. |
| Each command in the **Stdlib offline document checks** step of [protocol.yml](../../.github/workflows/protocol.yml), invoked with `python3.12 -B` | 69 of 69 passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" -q` for the eight workflow reference suites | 2,490 tests passed. `settlement_f01_f03` 225, `booking_resale_admission` 1,116, `credit_advance_f04` 357, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99. |
| `python3.12 -B scripts/verify_commerce.py --report "$kix_resale_reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$kix_resale_reports/canonical.json"` | Both passed and wrote temporary reports. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency checks passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | All five exited 101 during dependency resolution. The offline crates.io index lacks `duckdb` for `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | 16 of 378 registry archives present. |
| Same five test, Clippy and tree commands in a temporary six-crate workspace using original lockfile entries | Kernel 139 passed and subset workspace 332 passed. Both Clippy checks passed. The kernel's sole normal dependency was `kix-types`. All six crate copies matched their sources with `diff -qr`. The subset excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse HEAD origin/main`, `git ls-tree HEAD reference/v0.3-rc1`, `git hash-object --no-filters`, `sha256sum` and byte comparison with `git ls-tree -rz` and `git cat-file blob` | The base and protected pins matched at entry and completion. The final byte checks covered all 108 frozen reference files and nine published or replay inputs including the binding index and profile grants. |
| `git diff --check HEAD`, scoped `git diff --exit-code HEAD`, `git --no-optional-locks status --porcelain=v1 --untracked-files=all --ignored` and a raw whitespace check of the new files | Whitespace and protected-path checks passed. The worktree inventory contains only the six task paths below. |

## Protected paths and delivery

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
- `sdk/conformance/vectors/commerce-resale-point-responses.vectors.json`
- `validation/2026-11-30-plan-producer-resale-point-responses/README.md`

This evidence applies to the uncommitted worktree. The implementation and final task commit SHAs, non-author A2 review, and exact-head KTX and KIX CI run IDs, statuses and conclusions await supervisor delivery. Post-merge evidence awaits an authorized merge. The offline cache limited full-workspace Rust verification. Hosted bootstrap, Move and circuit checks, proving, disposable-chain journeys, and storage continuity probes were outside the local verification.

## PR fix round 1

The reviewed implementation head is `e630783ee5c6c808835a59d19e5ccc881d071a45`. Its parent matches the cached `origin/main` and planned base above. The blocking finding identified a false acceptance in the offline schema matcher. The Python search could stop before a final newline in the 32-digit `accepted_through.generation`. The matcher now requires a full string match for the pinned hexadecimal patterns. The point response test appends a newline to the genuine generation in a detached copy of each reply and checks rejection against that route's schema. The original four response controls and the nested obligation check still pass.

| Command | Round 1 result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ResalePointResponseTests` with the new controls and the original matcher | Failed on all four newline controls, each with `True is not false`. |
| Same test after the matcher fix, using a `unittest.TextTestResult` subclass to print successful subtests | Passed all 13 subtests, including four genuine replies and four newline rejections. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 27 passed. |
| `npm --prefix sdk run conformance` | 37 passed, including the point response companion binding and its exclusion from the manifest and profile. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` and `npm --prefix sdk run verify-compat` | Both passed with their recorded manifest digests. |
| `python3.12 -B scripts/check_openapi_contract.py`, `check_integration_gate_openapi.py`, and `check_sdk_client.py` under `scripts/`, each plain and with `--self-test` | All six passed. |
| `python3.12 -B scripts/check_docs_index.py` and `python3.12 -B scripts/check_ci_test_discovery.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -B scripts/check_loopback_host.py --require` and `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | Loopback preflight passed. All 156 tests passed with the previously observed resource warning. |
| `git diff --check`, scoped `git diff --exit-code`, raw `git hash-object` and `git ls-tree -rz` with `git cat-file blob` | Both locked blobs matched before and after the fix. All 108 frozen reference files matched their recorded bytes. The final worktree inventory passed after clearing generated Python bytecode caches. |

The round 1 patch covers `integration_gate/test_offline_limits.py` and this record. The final fix commit and both workflows' exact-head run IDs, statuses, and conclusions are pending supervisor delivery and verification.
