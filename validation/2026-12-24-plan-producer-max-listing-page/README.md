# Maximum listing page validation

Node `plan-producer-max-listing-page` follows the supplied supervisor brief. No issue or separate task file was supplied. The [resale read decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md) sets the limit and order. Local `origin/main` and initial and final worktree HEAD are `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited fetching and publishing. Remote freshness is unverified.

## Coverage before this change

In `integration_gate/test_offline_limits.py`, `ListingPageSchemaTests.test_published_listing_page_schema` partially covers the maximum with detached duplicates. `DefaultListingPageTests.test_default_listing_page` sufficiently covers the default at 20/21. `FilteredListingPagesTests.test_filtered_listing_pages` partially covers continuation at size two. The HTTP test `integration_gate/test_http_gate.py` → `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` covers invalid limits through sockets only.

The genuine 100/101 boundary and detection of a repeated boundary entry lacked coverage. `MaxListingPageTests.test_max_listing_page` fills those gaps and checks rejection before dispatch. The Node binding test independently reconstructs setup and expectations and checks exclusion from published inventories.

## Results

The first 100 distinct listings returned in journal order at position 201 without a cursor. At position 203, the same first 100 and the single remaining listing shared one signed cut. All seven summary fields, complete response schemas, exact request digests, unique IDs, state and journal comparisons passed. The repeated summary passed schema validation and failed the ordered assertion as expected. Limit 101 returned HTTP 400 `READ_REQUEST_INVALID` with zero read dispatches.

Python 3.12.15 and Node 24.24.0 ran from the repository root. Each script in the checker rows ran once normally and once with `--self-test`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.MaxListingPageTests` | 1 passed |
| `node --test --test-name-pattern='published max listing page companion binding' sdk/conformance/conformance.test.mjs` | 1 passed |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed |
| `npm --prefix sdk run conformance` | 73 passed |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py` | Both checkers and self-tests passed |
| `python3.12 -B scripts/check_sdk_client.py` and `python3.12 -B scripts/check_resale_read_sdk_boundary.py` | Both checkers and self-tests passed, including 15 boundary controls |
| `python3.12 -B scripts/check_docs_index.py` | Checker and self-test passed |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and 7 tests passed |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed |
| `git diff --check HEAD` and `git status --short -uall` | Clean diff whitespace and six delivery paths |

Cargo ran in `runtime/`. The offline index lacked `duckdb` for `kix-analytics-audit`, so all five locked commands exited 101 before compilation. For partial evidence, a temporary copy inside the worktree used the same crate sources with `kix-analytics-audit` and `kix-bcs1` omitted from workspace membership. The copy was removed after verification.

| Command | Original workspace | Temporary six-crate workspace |
| --- | --- | --- |
| `cargo fmt --all -- --check` | Passed | Skipped |
| `cargo generate-lockfile --offline` | Skipped | Passed |
| `cargo test --offline --locked -p kix-kernel` | Blocked | Passed |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` | Blocked | Passed |
| `cargo tree --offline --locked -p kix-kernel --edges normal` | Blocked | Only `kix-types` |
| `cargo test --offline --locked --workspace` | Blocked | Passed |
| `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` | Blocked | Passed |

## Protected paths and scope

Before and after, `git hash-object` matched `runtime/crates/kix-kernel/src/lib.rs` at `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` at `b607996c83a119c349f1cc90469ac1ba82764e20`. The reference tree (`git rev-parse HEAD:reference/v0.3-rc1`) was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. The before and after `git diff --exit-code HEAD -- reference/v0.3-rc1` checks were clean.

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-max-listing-page.vectors.json`
- `validation/2026-12-24-plan-producer-max-listing-page/README.md`

No contract violations or undefined behaviors were observed. The evidence covers socket-free fixtures only. Socket tests, live probes and hosted CI were excluded. The grant remains `local fixture resale reads only` under `TRANSPORT_BOUND_ONLY`. Production visibility, pagination and retention policy, privacy, provider facts and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`.

The supervisor owns implementation and final commit creation. Independent A2 review and exact-head KTX and KIX workflow IDs, statuses and conclusions remain pending. No merge or post-merge CI occurred.
