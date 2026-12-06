# Market pagination with unavailable listings

Task `plan-producer-filtered-listing-pages` uses the supervisor-supplied node specification and design plan from planner run `1796517506`. The node has no issue or repository task document. The starting branch `agent/kix-plan-producer-filtered-listing-pages` and cached `origin/main` both resolved to `0c403915cebd4a9a8c9ac4b01d95de2e6c57e8da`. The supervisor reserved network actions, including the fetch in AGENTS.md §1. Remote freshness is unverified. The supplied design served as the planning input because the external planner log path was unavailable.

The vector accepts five listings whose IDs descend in journal order. A buyer hold makes `f-05` unavailable and seller cancellation makes `f-03` unavailable. The first two-entry page returns `f-04` and `f-02` with a cursor. The continuation returns only `f-01` with `truncated: false` and a null cursor. Each reply contains the published seven-field summaries, the digest of its exact request, and the same signed resale watermark at journal position 13 and logical time 1000000. The replay compares all five fixture states and journals around each read. [Producer vector](../../sdk/conformance/vectors/commerce-filtered-listing-pages.vectors.json) · [Published binding](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Coverage

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Bind the companion to the published grant and schemas | Sufficient for the existing route. `published default listing page companion binding` checks the fixture grant, manifest and setup hashes, and HTTP 200 schema. | `published filtered listing pages companion binding` checks both schema pointers, the ordered setup, writes, page cases, cursor reference and control. Both published vector inventories exclude the companion. |
| Fill a two-entry page across unavailable rows and continue in journal order | Partial. `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` covers a two-listing continuation and separate held-row exclusion. `DefaultListingPageTests.test_default_listing_page` covers the page-limit boundary with eligible rows. | `FilteredListingPagesTests.test_filtered_listing_pages` replays the two unavailable rows in positions one and three, then submits both requests with the genuine cursor. |
| Complete summaries, shared snapshot and zero journal appends | Partial. `ListingPageSchemaTests.test_published_listing_page_schema` covers the full summary and envelope, and the HTTP pagination test compares the two cuts and state after continuation. | The new replay checks exact summary values, both request digests, identical signed cuts, and preservation of fixture states and journals around each read. |
| Reject a slice-before-filter result | Uncovered. The existing cases do not combine a full first page and unavailable rows within the journal prefix. | The detached page with only `f-04` passes the pinned schema and fails the genuine page's ordered-summary assertion. |

The evidence uses the published `local fixture resale reads only` grant. Production visibility, pagination and retention policy, privacy, provider facts, and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. The replay revealed no contract violations or contract-undefined behavior.

## Local verification

The checks used Python 3.12.15, Node 24.22.1, and Rust 1.98.1. The SDK suite had Python 3.12 first on `PATH` for its Python subprocesses. The SDK and gate test paths select full verification in both repository workflows.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.FilteredListingPagesTests integration_gate.test_offline_limits.DefaultListingPageTests` | 2 passed on both runs. The default-page test exercised all four previous cases. |
| `node --test --test-name-pattern='published filtered listing pages companion binding\|published default listing page companion binding' sdk/conformance/conformance.test.mjs` | 2 passed on both runs. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits readiness.test_faults` | 165 passed. |
| `npm --prefix sdk run conformance` | 56 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. The filtered listing SDK test also verified the pinned `commerce-resale-read-transport-1` manifest. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, `python3.12 -B scripts/check_sdk_client.py`, and `python3.12 -B scripts/check_docs_index.py`, each plain and with `--self-test` | All eight passed. The three contract and SDK checkers reported 94 commands. The docs index reported 560 scanned, 525 indexed, and 35 allowlisted. |
| Python commands in the **Stdlib offline document checks** step of [protocol.yml](../../.github/workflows/protocol.yml), using `python3.12 -B` | 68 passed. The real loopback preflight was skipped and its socket-free self-test passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `python3.12 -B scripts/verify_commerce.py --report "$kix_listing_reports/commerce.json"` and `python3.12 -B scripts/verify_canonical.py --report "$kix_listing_reports/canonical.json"` | Both passed and wrote temporary local reports. Commerce reported zero external calls. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency check passed. All 7 self-tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, and `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | Each exited 101 during dependency resolution. The cache lacked `duckdb` for `kix-analytics-audit`. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Both exited 101 for the same missing dependency. |
| `cargo metadata --offline --format-version 1` in the temporary six-crate workspace | Passed. The six retained lockfile package entries matched the original lockfile. |
| The same five Cargo test, Clippy, and tree commands in the six-crate workspace, with `--quiet` on both test commands | 139 kernel tests and 332 workspace subset tests passed. Both Clippy commands passed. `cargo tree` listed `kix-types` as the sole normal kernel dependency. `diff -qr` confirmed all six crate copies matched their originals. |
| `git rev-parse`, `git hash-object`, scoped `git diff --exit-code HEAD`, and raw byte comparison using `git ls-tree -rz` and `git cat-file blob` | The protected Git objects matched. Both locked kernel files and all 108 frozen reference files matched their base bytes. |
| `git diff --check HEAD`, `git --no-optional-locks status --short --branch --untracked-files=all`, and a whitespace check of the two new files | Passed. The six listed paths comprise the worktree delivery. |

The temporary Cargo workspace excluded `kix-analytics-audit` and `kix-bcs1`. Local protocol verification used the socket-free integration gate, readiness suite, and the relevant pinned reference replay. The dedicated HTTP suite, full reference discovery, hosted bootstrap, Move and ZK jobs, disposable-chain runs, and storage-continuity probes remain outside this evidence.

The implementation shares the listing-page binding checks in the Python and SDK harnesses. The Python schema evaluator now handles the published request limit's `maximum` and accepts `default` as an annotation. The vector and replay follow the supplied design.

## Protected paths and delivery

| Path | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-filtered-listing-pages.vectors.json`
- `validation/2026-12-06-plan-producer-filtered-listing-pages/README.md`

The worktree is ready for supervisor delivery. Implementation and final task commit SHAs, non-author A2 review, and the exact-head KTX and KIX CI run IDs, statuses, and conclusions are pending supervisor delivery. Merge SHA and post-merge CI are inapplicable to this worktree.
