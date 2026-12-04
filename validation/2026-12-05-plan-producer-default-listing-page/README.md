# Default market page at 20 and 21 open listings

Task `plan-producer-default-listing-page` uses the supervisor's node specification and design plan from planner run `1796422924`. The task input has no issue or repository task document. Branch `agent/kix-plan-producer-default-listing-page` and cached `origin/main` resolved to `a5ed7601979053791bfe3b0f6a96d11ed46829a5`. The supervisor reserved network actions, including the fetch in AGENTS.md §1. Remote freshness is unverified. The planner log path was unavailable in this worktree environment, so the supplied plan was the design input.

The default-market vector resolves the published `POST /x-kix-contract-only/read/list_open_listings` binding by manifest digest, method, path, and query. The socket-free replay accepts 21 listings across two shows in descending ID order. It checks each full HTTP 200 response against the pinned schema, including all listing summaries, the digest of the submitted request, and the live resale watermark at journal positions 41 and 43. An omitted limit at 20 returns 20 entries and a null cursor. At 21, omission and `limit=20` return the same first 20 entries with cursors, and `limit=21` returns all 21 entries once with a null cursor. Each read preserves all fixture FSM states and exported journals. [Consumer vector](../../sdk/conformance/vectors/commerce-default-listing-page.vectors.json) · [Published binding](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Resolve the published binding, grant, and pins | Sufficient. The SDK's `published read binding lookup` covers the transport key, and `published open-listings page schema companion binding` resolves the HTTP 200 schema. | The new SDK companion verifies its exact binding, case inventory, and `pagination-setup` hash. Both replay and SDK resolve the response pointer, and the SDK checks that the companion is outside the published vector inventories. |
| Genuine accepted order and default limit at 20 and 21 | Partial. `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` checks two genuine listings at `limit=1`. `ListingPageSchemaTests.test_published_listing_page_schema` checks one genuine row, a genuine empty page, and detached 100/101-row schema controls. The default boundary with distinct accepted rows was uncovered. | `DefaultListingPageTests.test_default_listing_page` checks the four requests against genuine listings with IDs that sort opposite to the observed `list_resale` journal order. |
| Full replies, request digests, and preservation around each read | Partial. `ListingPageSchemaTests.test_published_listing_page_schema` checks full replies, tokens, and preservation at its two checkpoints. | The new replay applies these checks at positions 41 and 43 and confirms that omission and `limit=20` have distinct request digests despite identical first-page entries. |

The evidence uses the published `local fixture resale reads only` grant. Production visibility, pagination and retention policy, privacy, provider facts, and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The exercised cases revealed no contract violation or contract-undefined behavior.

## Local verification

Python 3.12.15 was used for direct Python checks. Node 24.22.1 ran the SDK suite first with the host `python3` (3.13.5) and then with Python 3.12.15 first on `PATH` to match CI. The SDK and gate test paths select full verification in both workflows.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.DefaultListingPageTests` | 1 passed. |
| `node --test --test-name-pattern='published default listing page companion binding' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits` | 61 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest integration_gate.test_offline_limits readiness.test_faults` | 159 passed. |
| `npm --prefix sdk run conformance` | 53 passed on both runs. |
| `npm --prefix sdk run verify-compat` | Passed on both runs for `read-model-reference-1`. The new SDK companion separately verified the `commerce-resale-read-transport-1` manifest. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, and `python3.12 -B scripts/check_sdk_client.py`, each plain and with `--self-test` | All six passed. Each plain command reported 94 commands. |
| `python3.12 -B scripts/check_docs_index.py` and `python3.12 -B scripts/check_docs_index.py --self-test` | Both passed. The index counted 552 scanned, 517 indexed, and 35 allowlisted. |
| Python commands in the **Stdlib offline document checks** step of [protocol.yml](../../.github/workflows/protocol.yml), using `python3.12 -B` | 68 passed. The real loopback preflight was skipped and its socket-free self-test passed. The Cargo cache report found 16 of 378 registry archives. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" -q` in CI suite order | `settlement_f01_f03` passed 225 tests. The run was interrupted during `booking_resale_admission` (exit 130). |
| `PYTHONDONTWRITEBYTECODE=1 timeout --signal=INT --kill-after=5s 50s python3.12 -B -` with a `unittest` loader excluding `test_loopback_rejects_fsm_names_and_matches_published_admit` | Selected 1,134 booking tests. The run exceeded its time limit and exited 137 during the calculation console tests. A decimal precision subtest reported a failure during shutdown. |
| `PYTHONDONTWRITEBYTECODE=1 timeout --signal=INT --kill-after=5s 25s python3.12 -B -m unittest -v test_commerce_calculation_console.CommerceCalculationConsoleTests.test_decimal_precision_boundaries` from `reference/booking_resale_admission/` | The isolated rerun passed, including the subtest that had reported a failure during the timeout. |
| `PYTHONDONTWRITEBYTECODE=1 timeout --signal=INT --kill-after=5s 40s python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite" -q` for the remaining six CI reference suites | `ai_delegation` (182), `provider_facts` (86), `payment_effects` (28), and `economics` (99) passed. `credit_advance_f04` and `token_reward` reached the time limit (exit 124). |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency checks passed. All 7 tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report "$kix_listing_reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$kix_listing_reports/canonical.json"` | Both passed and wrote temporary reports. |
| `cargo fmt --all -- --check` from `runtime/` | Passed on Rust 1.98.1. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | All five exited 101 because the cached registry index lacked `duckdb`, a dependency of `kix-analytics-audit`. |
| Same five Cargo commands in a temporary six-crate workspace, with `--quiet` on both test commands | 139 kernel tests and 332 subset workspace tests passed. Both Clippy commands passed. `cargo tree` listed only `kix-types` as a normal kernel dependency. `diff -qr` confirmed the unchanged crate copies. The subset used the original lock entries for the six retained crates and excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1`, `git hash-object --no-filters`, scoped `git diff --exit-code HEAD`, `git ls-files --others`, and raw byte comparison via `git ls-tree -rz` and `git cat-file blob` | Cached refs and protected objects matched the recorded values. All 108 files in the frozen reference tree and both locked kernel files matched their base bytes. The scoped diff and untracked-file checks were empty. |
| `git diff --check HEAD`, `git --no-optional-locks status --short --branch --untracked-files=all`, and a Python whitespace check of the two new files | Whitespace checks passed. The worktree contains the six intended paths. |

The builder used the socket-free gate suite and readiness tests for local integration evidence. The dedicated live HTTP suite, real socket preflight, hosted bootstrap, Move, ZK proving, disposable-chain, and storage-continuity workflows were outside this local check. The broader booking discovery exercised an existing test that opened a loopback-only listener. The new replay remained socket-free.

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
- `sdk/conformance/vectors/commerce-default-listing-page.vectors.json`
- `validation/2026-12-05-plan-producer-default-listing-page/README.md`

The worktree is the builder deliverable. The implementation and final task commit SHAs, non-author A2 review, and exact-head KTX and KIX CI run IDs, statuses, and conclusions are pending supervisor delivery. Merge SHA and post-merge CI are inapplicable to this delivery.
