# Published open-listings page schema

Task `plan-producer-listing-page-schema` uses the supervisor-supplied node specification and read-only design plan from planner run `1796100186`. The task has no issue or repository task document. The branch `agent/kix-plan-producer-listing-page-schema` and cached `origin/main` both resolved to `3be6dad83c1811653f4ae67142d1967361e97289` at entry. The supervisor reserved the remote fetch and GitHub actions.

The vector resolves the pinned `POST /x-kix-contract-only/read/list_open_listings` response schema using the manifest digest, method, path, and query. One socket-free gate returns the exact seven-field summary after `market-list` and an empty page after the original `market-accept` transfer. The HTTP 200 replies validate in full with their original tokens, the same process-local generation, and journal counts of 3 and 6. The request digest uses the same `{"actor":"viewer"}` input at both checkpoints. Neither read changes the machine states or journals. [Consumer vector](../../sdk/conformance/vectors/commerce-listing-page-schema.vectors.json) · [Published binding](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Published binding, pins and grant | Sufficient. SDK `published read binding lookup` verifies the transport keys and fixture grant. | The SDK case resolves the exact HTTP 200 schema pointer, verifies the replay and setup pins, checks the case inventory, and checks that the companion is outside the manifest and profile vectors. |
| One seven-field summary after listing and empty page after transfer | Partial. `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` checks summaries on a different fixture. `test_bound_companion_visibility_freshness_and_nonmutation` checks the empty page on the settlement-bound journey. | `ListingPageSchemaTests` compares the full page bodies around the original unbound transfer on a single fixture gate. |
| Complete replies with actual watermarks | Uncovered for this page. `ResalePointResponseTests` checks four point replies and `ResalePointWatermarkTests` checks point-read cuts. | Both complete listing page replies pass the pinned schema. The test checks the digest, journal position, logical clock, live token, same generation, and state and journal preservation. |
| 100 and 101 entries, extra `seller_role`, missing `amount` | Uncovered. The existing pagination test limits the request. | The test-only schema evaluator reads `maxItems` from the pinned OpenAPI and validates every item in the complete detached replies. It accepts 100 entries and rejects the other three controls. The genuine captures retain identical canonical bytes. |

The evidence covers `local fixture resale reads only`. Production visibility, pagination and retention policy, privacy, provider facts, and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The examined cases revealed no contract violation or contract-undefined behavior.

## Local verification

Python 3.12.15, Node 24.22.1, and Rust 1.98.1. The SDK and integration gate paths select full verification in both repository workflows. Python checks used `-B` and the broader suites also set `PYTHONDONTWRITEBYTECODE=1`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ListingPageSchemaTests` | 1 passed. A stdin rerun with a `unittest.TextTestResult` subclass reported success for each of the four detached controls. |
| `node --test --test-name-pattern='published open-listings page schema' sdk/conformance/conformance.test.mjs` | Initial exit 1 with `StrictJsonError: whitespace` on the formatted vector. Used the same JSON parser as neighboring companions for formatted inputs and retained the strict parser for the canonical manifest and profile. Rerun passed. |
| `npm --prefix sdk run conformance` | 40 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 33 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits readiness.test_faults` | 131 passed. |
| `python3.12 -B scripts/check_integration_gate_openapi.py`, `check_openapi_contract.py`, and `check_sdk_client.py` under `scripts/`, each plain and with `--self-test` | All six passed. Each plain check reported 94 commands. |
| `npm --prefix sdk run verify-compat` | Passed. `read-model-reference-1` manifest SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed. Manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3.12 -B scripts/check_docs_index.py` and `python3.12 -B scripts/check_docs_index.py --self-test` | Both passed. The index counted 514 scanned, 479 indexed, and 35 allowlisted. |
| Each Python command in the **Stdlib offline document checks** step of [protocol.yml](../../.github/workflows/protocol.yml), with Python 3.12 and `-B` | 68 passed. The plain loopback probe was skipped. Its socket-free self-test passed. The Cargo cache check reported 16 of 378 registry archives present. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" -q` | `settlement_f01_f03` 225, `credit_advance_f04` 364, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed on each invocation. This focused run covers the relevant resale vectors within the larger booking suite. |
| `python3.12 -B scripts/verify_commerce.py --report "$kix_listing_reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$kix_listing_reports/canonical.json"` | Both passed and wrote temporary reports. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency checks passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | All five exited 101 because the local registry index lacks `duckdb`, a dependency of `kix-analytics-audit`. |
| Same five Cargo commands in a temporary workspace using the six original crate directories and their original lockfile entries | 139 kernel tests and 332 subset workspace tests passed. Both Clippy checks passed. `cargo tree` listed only `kix-types` as a normal kernel dependency. `diff -qr` confirmed all six source copies. The subset excludes `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse HEAD refs/remotes/origin/main`, `git hash-object --no-filters`, `sha256sum`, and raw comparisons with `git ls-tree -rz` and `git cat-file blob` | The cached refs match the recorded base. Both locked blobs and all 108 frozen reference files matched at entry and completion. The published inputs, replay inputs, and SDK catalogue match their base bytes. The integration OpenAPI SHA-256 is `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc`. |
| `git diff --check HEAD`, scoped `git diff --exit-code HEAD`, `git --no-optional-locks status --porcelain=v1 --untracked-files=all --ignored`, and a whitespace check of the two new files | Protected paths and whitespace passed. The worktree inventory contains the six changed paths below. |

The supervisor's network restriction reserved the remote fetch and excluded the loopback HTTP suite and real socket preflight. The offline gate suite routes the HTTP request in process with sockets disabled. The focused resale suite stood in for full booking and resale discovery. Hosted bootstrap, Move, proving, disposable-chain and storage-continuity jobs were outside the local check scope.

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
- `sdk/conformance/vectors/commerce-listing-page-schema.vectors.json`
- `validation/2026-12-01-plan-producer-listing-page-schema/README.md`

This is builder evidence for the uncommitted worktree. The implementation and final task commit SHAs, non-author A2 review, and exact-head KTX and KIX CI run IDs, statuses, and conclusions await supervisor delivery. Post-merge evidence awaits an authorized merge.
