# Commerce crossed read envelopes

The task input is the supplied node `plan-producer-crossed-read-envelopes` from
planner run `1796599592`. The node has no GitHub issue or file under
`docs/tasks/`. The cached `origin/main`, task base, and entry branch HEAD
all resolved to `713d7e5c8538fdc14c59513ed9d92339f4d189eb` on
`agent/kix-plan-producer-crossed-read-envelopes`.

## Observed route matrix

The [companion](../../sdk/conformance/vectors/commerce-crossed-read-envelopes.vectors.json)
contains all 16 destination tuples and resolves each request by JSON Pointer
into the [eight published rows](../../sdk/conformance/vectors/commerce-read-query-digests.vectors.json).
The socket-free test verifies the pinned resale replay and setup inputs, replays
them through the post-transfer state, and passes each complete request to
`GateHandler.route()` twice. For settlement, the local-call envelope uses
`body.settlement_id: "settle-read-1"` and the flat resale request uses
`listing_id: "list-1"` at both destinations.

| Destination profile | Manifest SHA-256 | Method | Path | Published grant |
|---|---|---|---|---|
| `read-model-reference-1` | `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` | POST | `/x-kix-contract-only/local-call` | `none`, `HOLD_SEMANTIC` |
| `commerce-resale-read-transport-1` | `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` | POST | `/x-kix-contract-only/read/<query>` | `local fixture resale reads only` |

| Query | Local envelope to local-call | Local envelope to resale | Flat resale request to resale | Flat resale request to local-call |
|---|---|---|---|---|
| `get_listing` | 200 | 400 `READ_REQUEST_INVALID` | 200 | 400 `ENVELOPE_UNKNOWN_FIELDS` |
| `get_right` | 200 | 400 `READ_REQUEST_INVALID` | 200 | 400 `ENVELOPE_UNKNOWN_FIELDS` |
| `get_presentation` | 200 | 400 `READ_REQUEST_INVALID` | 200 | 400 `ENVELOPE_UNKNOWN_FIELDS` |
| `get_settlement` | 200 | 400 `READ_REQUEST_INVALID` | 200 | 400 `ENVELOPE_UNKNOWN_FIELDS` |

Each HTTP 200 reply has `fixture_mode: "REFERENCE_IN_MEMORY"`, the source
row's `query_digest`, and one call to its dispatcher. The crossed replies
are exactly `{"error":"READ_REQUEST_INVALID","rejected":true}` and
`{"error":"ENVELOPE_UNKNOWN_FIELDS","rejected":true}`, respectively. Every
cross leaves `journalDecision: "not_attempted"` with zero calls to either
dispatcher or `on_core`. The canonical state and exported journal of each
fixture machine match its immediate pre-call snapshot after all 16 calls.
The SDK forwards each of the four local envelopes once and rejects each of
the four flat requests with `ENVELOPE_EXTRA` and zero transport calls.

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Eight intended route calls | Partial. `ReadQueryDigestTests.test_paired_read_query_digests` in `integration_gate/test_offline_limits.py` covers all eight successful dispatches. | `CrossedReadEnvelopeTests.test_published_requests_on_both_routes` checks HTTP 200 and the expected read payload fields through the route handler. |
| Crossed route refusals, dispatch and journals | Uncovered for the crossed requests. `ReadRefusalTests.test_paired_read_refusals_by_transport` covers parser-valid missing subjects. `ReadReadinessRefusalTests.test_all_published_reads_refused` covers the readiness gate. Both are in `integration_gate/test_offline_limits.py`. | The new gate test checks the full HTTP 400 bodies, both dispatch spies, core scheduling, journal decision, and fixture state and journal snapshots for each cross. The test requires one case per source and destination tuple from the binding index. |
| SDK refuses each flat request before transport | Partial. `envelope, identifier, and transport rules stay local to one call` in `sdk/conformance/conformance.test.mjs` checks a generic extra field. | `crossed read envelopes` resolves all eight original requests, verifies their route pairs, and checks per-request transport call counts. |
| 94-action profile, dedicated fixture grant, and pending product reads | Sufficient. `published read binding lookup` in `sdk/conformance/conformance.test.mjs` verifies both published profiles and all seven `NOT_BOUND` rows. | The new SDK test checks that the companion is absent from both manifests and both profile vector lists. |

## Local verification

Python 3.12.15, Node 24.22.1, and Cargo 1.98.1 were available. The focused
regressions ran before the full gate and SDK suites. Both workflow path
classifiers select full verification for the Python and SDK test changes.

| Command | Observed result |
|---|---|
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CrossedReadEnvelopeTests` | 1 passed on both runs, covering all 16 route calls. |
| `node --test --test-name-pattern='crossed read envelopes\|published read binding lookup' sdk/conformance/conformance.test.mjs` | 2 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 74 passed on both runs. |
| `npm --prefix sdk run conformance` | 59 passed. |
| `npm --prefix sdk run verify-compat` | Exit 0. The local-call manifest digest matched the matrix. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Exit 0. The dedicated manifest digest matched the matrix. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same command with `--self-test` | Both passed. The catalogue accounts for 94 commands, including ten reads. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` | Both passed. The catalogue pin matched. |
| `python3.12 -B scripts/check_docs_index.py` and the same command with `--self-test` | Both passed. The checker scanned 573 paths, with 538 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and the same command with `--self-test` | Both passed, including 18 negative controls. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,143 passed, including existing loopback HTTP cases. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Exit 0. The architecture and dependency gate passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | 7 passed. |
| `cargo fmt --all -- --check` from `runtime/` | Exit 0. |
| `cargo test --offline --locked -p kix-kernel` from `runtime/` | Exit 101 during dependency resolution. The offline index lacked `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` from `runtime/` | Exit 101 for the same dependency. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` from `runtime/` | Exit 101 for the same dependency. |
| `cargo test --offline --locked --workspace` from `runtime/` | Exit 101 for the same dependency. |
| `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Exit 101 for the same dependency. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` | Exit 0. The cache contained 16 of 378 locked registry archives. |
| The five offline Cargo commands above from a temporary six-crate workspace | All five exited 0. Kernel tests passed 139 and subset workspace tests passed 332. Both Clippy checks passed. The kernel's sole normal dependency was `kix-types`. The subset reused the original lock entries and byte-identical crate files, omitting `kix-analytics-audit` and `kix-bcs1`. |
| `git diff --check HEAD` and `git status --short --untracked-files=all` | The whitespace check passed and the inventory showed the six paths below. |
| Scoped `git diff --exit-code HEAD` | Exit 0 across the locked and frozen paths, task inputs, CI, published contracts and vectors, runtime, and parsers. |

## Protected paths and delivery

The supervisor reserved Git and GitHub delivery, so the builder used the
cached `origin/main` in place of `git fetch origin main`. The added gate and
SDK tests use socket-free dispatch and injected transport. The supplemental
Commerce reference discovery exercised existing loopback cases. Its subprocesses
wrote ignored bytecode because Python's `-B` flag applied only to the parent.
The first final inventory found five extra cache files under the frozen tree.
All 108 tracked files still matched. The builder removed the generated caches
and repeated the inventory and byte comparison.

| Protected path | Before and after verification |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 paths, modes and raw file bytes match tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |

Both locked blobs were checked with `git hash-object --no-filters`. The frozen
reference inventory and bytes were checked with `git ls-tree -r -z origin/main`
and `git cat-file blob`.

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-crossed-read-envelopes.vectors.json`
- `validation/2026-12-07-plan-producer-crossed-read-envelopes/README.md`

Implementation and final task commit SHAs are pending supervisor delivery.
Non-author A2 review and both exact-head workflows, KTX kernel verification
and KIX protocol verification, remain pending with no run IDs, statuses or
conclusions for this patch. The merge SHA and post-merge verification are pending.

No contract violation or undefined contract behavior surfaced in this replay.
Product visibility, pagination policy, retention policy and external legal,
privacy, accounting and provider facts remain `UNDETERMINED`. External Commerce
acceptance remains `UNVERIFIED`. The evidence covers the published in-memory
fixture. The full runtime tests and Clippy, hosted workflow bootstrap, Move,
circuit and proving, storage probes, disposable-chain execution and production
behavior remain outside the local results.
