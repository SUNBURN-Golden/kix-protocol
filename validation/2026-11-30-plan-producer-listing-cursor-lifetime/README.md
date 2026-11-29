# Commerce listing cursor lifetime

The task document is the supervisor-supplied node and design plan for
`plan-producer-listing-cursor-lifetime` from planner run `1795991176`. The node
has no issue or `docs/tasks/` file. Branch
`agent/kix-plan-producer-listing-cursor-lifetime`, the cached `origin/main`, and
the planned base all resolve to `233d8f9b84fccb551dc4b1006bf89cd298fa6983`.
The supervisor reserved remote Git and GitHub operations, so the base check
used the cached ref.

The companion binds `POST /x-kix-contract-only/read/list_open_listings` to
`commerce-resale-read-transport-1`. Its manifest SHA-256 is
`a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. The
companion references the manifest's `pagination-setup` fixture and sits
outside the manifest's vector list. [Listing cursor vectors](../../sdk/conformance/vectors/commerce-listing-cursor-lifetime.vectors.json) · [Commerce handoff](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)

## Coverage and results

| Requirement | Existing coverage | Evidence added here |
|---|---|---|
| Listing order and cursor input bindings | Sufficient. `ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` checks listing order, actor, limit, malformed cursors, hold and expiry. | The live test and the companion now use the same two-listing setup envelopes. |
| Exact resale replay | Uncovered for cursor continuation. | Replaying the full accepted `000-listing-B` envelope returned HTTP 200 with `duplicate: true` and `applied: null`. The machine states and journals matched their pre-replay snapshots. The original cursor reached `000-listing-B` with the original resale watermark. |
| Unrelated settlement append | Uncovered for cursor continuation. | The first `settle-cancel-initiate` for `trade-cancel-A` appended one settlement entry with zero deltas elsewhere. The original cursor reached `000-listing-B` with the original resale watermark. |
| Fresh resale append | Partial. The live pagination test checks refusal after `hold-A`, which removes a visible listing. | A same-time `resale_set_clock` appended one resale entry with zero deltas elsewhere. The old cursor returned HTTP 422 with exactly `{"error":"READ_CURSOR_REFUSED","rejected":true}`. A fresh cursor returned the same second listing. |
| Fresh generation with identical business data | Uncovered for listing cursor continuation. | Independent setup reproduced the issuance snapshot, including all FSM states and journals. The resale position and logical time matched and the returned generation differed. The original cursor returned the same HTTP 422 refusal. The new gate issued its own cursor and returned the same second listing. |
| Journal and read-only evidence | Partial. The live test checks state around the original first and second pages. | `ListingCursorLifetimeTests.test_published_listing_cursor_lifetime` checks every write, including setup on both gates, and compares the core snapshot and all FSM states and journals around every read. Each read recorded `journalDecision: read_only`. |
| Published binding, setup bytes and SDK scope | Sufficient for existing grants. `published read binding lookup` checks the route and the indexed grants. | `published listing cursor lifetime companion binding` resolves exactly one manifest, method, path and query key, runs the verifier, verifies the setup digest and range, and checks the handoff link. The resale grant is `local fixture resale reads only`. The 94-command `read-model-reference-1` SDK carries `grants: "none"` and `HOLD_SEMANTIC`. |

## Local verification

Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust 1.98.1. The gate and SDK
paths select full verification in `protocol.yml` and `ktx-kernel.yml`.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest integration_gate.test_offline_limits.ListingCursorLifetimeTests` | 1 passed, covering all four cases and both fresh-cursor controls. |
| `node --test --test-name-pattern='published listing cursor lifetime companion binding\|published read binding lookup' sdk/conformance/conformance.test.mjs` | Initial run had one pass and one failure because the canonical manifest parser rejected whitespace in the formatted vector. With `JSON.parse` for the formatted inputs, both passed. |
| `python3.12 -B -m unittest integration_gate.test_http_gate.ResaleReadTransportTests.test_open_list_pagination_and_cursor_fences` | 1 passed over loopback. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 25 passed. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed over loopback. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight reference suites in `protocol.yml` | All eight passed, totaling 2,481 tests. `booking_resale_admission` 1,114, `settlement_f01_f03` 225, `credit_advance_f04` 350, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28, and `economics` 99. |
| `npm --prefix sdk run conformance` | 36 passed on both full runs. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` with digest `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with the resale digest above. |
| `python3.12 -B scripts/check_openapi_contract.py`, `python3.12 -B scripts/check_integration_gate_openapi.py`, and `python3.12 -B scripts/check_sdk_client.py`, each also with `--self-test` | All six passed. |
| All Python commands in the **Stdlib offline document checks** block of `protocol.yml`, run with `python3.12 -B` and `PYTHONDONTWRITEBYTECODE=1` | 69 of 69 passed. The Cargo cache inventory found 16 of 378 registry archives. |
| `python3.12 -B scripts/verify_commerce.py --report <scratch>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <scratch>/canonical.json` | Both passed and wrote temporary reports. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | The dependency gate and all seven architecture regressions passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` from `runtime/` | Dependency resolution blocked all five. The offline cache lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo generate-lockfile --offline` followed by the same kernel test, Clippy and tree commands in a temporary workspace with copies of `kix-kernel` and `kix-types` | All passed. The kernel's only normal dependency was `kix-types`. |
| Same workspace test and Clippy commands in a temporary six-crate workspace, with crate copies verified by `diff -qr` and the matching repository lockfile entries | 332 tests passed. Clippy passed. This run excluded `kix-analytics-audit` and `kix-bcs1`. |
| `git rev-parse`, `git hash-object` for both locked paths and `git diff --exit-code HEAD -- reference/v0.3-rc1` before edits | Cached main and task head matched the planned SHA. Both locked blobs matched and the frozen reference diff was empty. |
| `git hash-object --no-filters` for both locks, raw reference inventory and byte comparison with `git ls-tree -r -z` and `git cat-file blob`, scoped `git diff --exit-code HEAD`, `git diff --check HEAD`, and `git status --porcelain=v1 --untracked-files=all` | Both blobs and all 108 frozen reference files matched. The protected and pinned paths had no diff. Whitespace and path checks passed for the seven files below. Test-generated Python bytecode was removed from the frozen reference directory before comparison. |

## Protected paths and delivery

| Path | Before and after verification |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | All 108 files match base tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` byte for byte. |

Changed paths

- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_http_gate.py`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/commerce_tuple_assertions.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-listing-cursor-lifetime.vectors.json`
- `validation/2026-11-30-plan-producer-listing-cursor-lifetime/README.md`

The evidence covers the uncommitted worktree. The implementation, final task
and merge commit SHAs are pending with the supervisor. KTX kernel verification
and KIX protocol verification have no exact-head run IDs or conclusions for
this patch. Non-author A2 review and post-merge checks are pending delivery.

The four cases matched the existing fixture contract. The evidence is limited
to the local in-memory transport. Production cursor lifetime, wall-clock TTL,
and listing-history retention remain `UNDETERMINED`. The seven product reads
remain `NOT_BOUND`. Hosted bootstrap, Move, proving, disposable-chain and
storage jobs were outside the local run. Full Rust workspace verification
requires a populated offline cache or the supervisor's CI environment.
