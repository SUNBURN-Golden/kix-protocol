# Minimum watermarks for the current resale page

Task `plan-producer-listing-page-watermarks` uses the supplied node specification and design from planner run `1798298412`. There is no issue or repository task document. Cached `origin/main` and branch `agent/kix-plan-producer-listing-page-watermarks` both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor reserved all network and publication actions, so remote freshness is unverified.

[Portable vector](../../sdk/conformance/vectors/commerce-listing-page-watermarks.vectors.json) · [Transport status](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md) · [Transport bindings](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json)

## Replay and verdict matrix

The [listing page watermark companion](../../sdk/conformance/vectors/commerce-listing-page-watermarks.vectors.json) uses two fresh socket-free gates. On each, replay the pinned pagination setup with `show-watermarks` at capacity two. Accept `wm-02` in slot 0, then `wm-01` in slot 1. Read as `viewer` with limit 2 after each listing on gate A and after both on B. On A, accept the pinned unbound settlement and request its cut through `get_operation_recovery` with the original actor, subject and operation ID. Require `CUT_AVAILABLE` with `retry_granted: false`.

Resolve each minimum from the indicated reply's complete `accepted_through` during replay. Submit all five requests on A without further writes.

| Minimum | Captured position | Expected result |
| --- | --- | --- |
| Omitted | — | HTTP 200, current page |
| Equal | A resale 5 | HTTP 200, current page |
| Earlier | A resale 3, only `wm-02` visible | HTTP 200, current page |
| Foreign source | A settlement 1 | HTTP 422, `READ_WATERMARK_UNMET` |
| Foreign generation | B resale 5 | HTTP 422, `READ_WATERMARK_UNMET` |

The current page contains `wm-02`, then `wm-01`, with a null cursor and no truncation. Its signed cut stays at A resale position 5, logical time 1000000. Each success binds the digest to the submitted request. Each refusal contains exactly `{"error":"READ_WATERMARK_UNMET","rejected":true}`. All reads preserve fixture states and journals. Substituting the equal-cut expectation for the foreign-generation refusal fails the HTTP verdict comparison. This non-normative companion stays outside both published inventories and uses only the existing `local fixture resale reads only` grant.

## Coverage

| Requirement | Previous evidence | New evidence |
| --- | --- | --- |
| Omitted and earlier minimum | Partial. `ListingPageSchemaTests` and `FilteredListingPagesTests` exercise current pages. `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` uses an empty cut. | `ListingPageWatermarkTests.test_published_listing_page_watermarks` compares both cases to the complete current page. Position 3 has one entry and position 5 has two. |
| Equal minimum and foreign generation on the page | Uncovered for this route. `ResalePointWatermarkTests` covers point reads. | The same signed cut succeeds on A. A genuine B cut at the same resale position and clock fails with the exact 422 body. |
| Foreign source | Partial. `RecoverySourceCutsTests` obtains independent cuts. | An unbound settlement cut from A shares the generation, omits logical time and fails on A's page with the exact 422 body. |
| State and envelope | Partial. Existing routed tests check individual snapshots and digests. | Every capture and case compares complete fixture states and journals and requires read-only dispatch. Successful replies match the pinned schema and request digest. The setup supplies the seven summary fields independently of the captured page. |
| Published route and source pins | Sufficient shared helpers for listing reads. The new companion lacked binding coverage. | `published listing page watermarks companion binding` checks both route and schema bindings, both fixture pins, five cases, control, grant and exclusion from the manifest and profile inventories. |
| Incorrect expected verdict | Uncovered | A detached foreign-generation case with the equal-cut expectation fails the original HTTP status assertion against the recorded refusal. |

## Local verification

Python 3.12.15, Node 24.24.0 and Rust 1.98.1 were available. Commands ran from the repository root except the Cargo commands, which ran from `runtime/`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.{ListingPageWatermarkTests,ResalePointWatermarkTests,ListingPageSchemaTests,FilteredListingPagesTests,RecoverySourceCutsTests}` | First run had one setup error while unpacking the three-value settlement write result. After correction, all 5 passed on both subsequent runs. |
| `node --test --test-name-pattern='published listing page watermarks' sdk/conformance/conformance.test.mjs` | 1 passed |
| `python3.12 -B -m unittest integration_gate.test_offline_limits readiness.test_faults` | 188 passed on both runs |
| `npm --prefix sdk run conformance` | 73 passed |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py` | 12 passed |
| `python3.12 -B scripts/$check.py` plain and with `--self-test` for `check_docs_index`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_sdk_client`, `check_resale_read_sdk_boundary` | All 10 passed. Six routes remain `TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and 7 tests passed |
| `cargo fmt --all -- --check` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` | All exited 101 during dependency resolution. The local registry lacks `duckdb` required by `kix-analytics-audit`. |
| `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` | Both exited 101 for the same missing dependency. No Rust compilation or test results. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | 44 of 378 archives present. The first truncated preview broke its output pipe. The full inspection completed. |
| Python commands from the **Stdlib offline document checks** step in [protocol.yml](../../.github/workflows/protocol.yml), using `python3.12 -B` and excluding the plain loopback preflight | 90 passed initially. Both consumer interface map checks detected the proposed status document edit. After restoring the pinned document, `python3.12 -B scripts/check_commerce_consumer_interface_map.py` and `python3.12 -B scripts/check_docs_index.py` passed plain and with `--self-test`. |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` before and after | Matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `git rev-parse HEAD:reference/v0.3-rc1` and `git diff --exit-code HEAD -- reference/v0.3-rc1` before and after | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, unchanged |
| `git diff --check` and `git status --short -uall` | Clean whitespace. Changes limited to this record, `docs/README.md`, `integration_gate/test_offline_limits.py`, `sdk/conformance/conformance.test.mjs` and `sdk/conformance/vectors/commerce-listing-page-watermarks.vectors.json`. |

## Scope and handoff

The consumer interface map pins the transport status document by SHA-256 and Git blob. The replay lives here to preserve those pins. No contract violation or undefined behavior was observed. The local-call grant remains `none`, SDK `HOLD_SEMANTIC` and existing `NOT_BOUND` reads remain unchanged. Production freshness, visibility, privacy, retention, pagination policy, provider facts and economic finality remain `UNDETERMINED`. External Commerce acceptance remains `UNVERIFIED`. No live HTTP, cursor lifetime or maximum-page tests were added.

Changes are uncommitted. HEAD remains the starting SHA. Implementation and final delivery commits, independent A2 review, exact-head KTX and KIX CI and any merge or post-merge evidence are unavailable in this builder session.
