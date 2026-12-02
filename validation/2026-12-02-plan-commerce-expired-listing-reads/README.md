# Commerce market reads after listing expiry

Node `plan-commerce-expired-listing-reads` uses the supplied node envelope and
design plan from planner run `1796214621` as its task document. The node has
no issue or repository task document. The starting branch was
`agent/kix-plan-commerce-expired-listing-reads`. Its HEAD and cached
`origin/main` matched the planner base, `d8552eb91756374cdd767491e4888c01871e7ef8`.

## Coverage

| Requirement | Existing coverage | Builder evidence |
|---|---|---|
| Unpaid and paid expiry, refusals and historical receipts | Sufficient. `CommerceResaleExpiryVectorTests.test_expiry_preserves_facts_and_historical_receipts` checks the historical receipt and current state. `test_refusals_and_replays_do_not_mutate_any_machine` checks write-side purity. | The new gate replay dispatches all 27 source steps. Each outcome matches its pinned receipt or HTTP 422 refusal. All three original-key replays use the first request identity and return its receipt with `duplicate=true`, `applied=null` and `listing.expired=false`. |
| Open and expired market pages, current seller detail and read purity | Partial. `ListingPageSchemaTests.test_published_listing_page_schema` covers the page schema and watermark. `CommerceGateDispatchTests.test_release_replay_market_reads` checks paired reads around buyer-hold release. | Fourteen routed reads on two fresh gates check full responses against the OpenAPI and pinned fixture, including query digests, signed watermarks and all five states and journals around each read. Both listing pages contain `list-1` at listing and are empty from expiry onward. Seller detail shows `LISTED` with a null payment reference or `PAYMENT_NOTED` with the original reference. In both histories `buyer-1` holds `issue-1` at version 1 with a null transfer ID. |
| Exact checkpoint navigation and rejection of stale seller detail | Uncovered for expiry. | The companion index resolves rows 23–29 to their pinned inputs, receipts, response bodies and transport bindings. The detached paid-payment control repins the fixture after replacing only the seller body with the genuine replay receipt's listing. It fails at the seller-body comparison. |

[Write history tests](../../reference/booking_resale_admission/test_commerce_resale_expiry_vectors.py) ·
[Socket-free gate replay](../../integration_gate/test_offline_limits.py) ·
[Companion index tests](../../reference/booking_resale_admission/test_commerce_companion_evidence_index.py) ·
[Checkpoint lookup](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#market-page-and-seller-detail-after-expiry)

The paid control retains the original payment reference and phase.
The pinned historical listing also differs from current detail in `attached`,
in addition to `expired`. The fixture records complete bodies and substitutes
only the live watermark generation and token when checking the routed responses.

## Local evidence

Commands ran from the repository root unless stated. In the Python discovery
commands, `bra=reference/booking_resale_admission` and
`PYTHONDONTWRITEBYTECODE=1` was exported.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_resale_expiry_vectors.py` | 8 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_expired_listing_reads` | Passed. All 27 write outcomes and fourteen routed reads matched. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 29 passed, including the stale paid receipt control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 40 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,123 passed. |
| `python3.12 -B scripts/<checker>.py`, plain and with `--self-test`, for `check_docs_index`, `check_openapi_contract`, `check_integration_gate_openapi` and `check_sdk_client` | All eight invocations passed. The docs index scanned 524 records, with 489 indexed and 35 allowlisted. Both OpenAPI checks found 94 commands. |
| `python3.12 -B scripts/<checker>.py`, plain and with `--self-test`, for `check_bra_evidence_map`, `check_integration_gate_contract_evidence_map`, `check_sdk_compat_manifest_evidence_map` and `check_ci_test_discovery` | All eight invocations passed. |
| `npm --prefix sdk run conformance` | 43 passed. |
| `npm --prefix sdk run verify-compat` | Verified `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Verified SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture and declared dependency boundary passed. All seven architecture tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Each exited 101 at workspace resolution. The offline crates.io index lacks `duckdb` for `kix-analytics-audit`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py` with a JSON summary filter and the same checker with `--self-test` | The preflight found 16 of 378 locked registry archives. Its self-test passed. |
| Temporary `python3.12 -Bu -` workspace script using `diff -qr`, `cargo generate-lockfile --offline` and a `tomllib` comparison | Six copied crate trees, their lockfile version and their package entries matched the originals. |
| Same five Cargo commands in the temporary workspace, with `--quiet` on both test commands | 139 kernel tests and 332 subset workspace tests passed. Both Clippy runs passed. The kernel's sole normal dependency was `kix-types`. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Exit 0 with all three KTX source digests. |

The offline Rust fallback covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
The full workspace checks remain pending. The local protocol checks focused
on the touched fixture, integration gate, documentation and SDK bindings.
The full booking/resale/admission suite includes its existing synthetic
loopback test. The separate HTTP/readiness job, dependency bootstrap, storage,
chain, Move and ZK jobs were outside the local run.

## Preservation and delivery

| Protected path | Object verified |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

`git status --short --branch`, `git rev-parse HEAD origin/main`,
`git ls-tree HEAD`, `git hash-object` and `git hash-object --no-filters`
recorded the starting refs and verified the two locked blobs before and after
implementation. The protected-path `git diff --exit-code HEAD -- …` passed.
A raw-byte check with `git ls-tree -rz` and `git cat-file blob` compared
all 108 frozen files to HEAD. The JSON byte-prefix and parsed-value comparison
preserved all nineteen write packs, 438 write entries and 23 earlier read
pairs. Seven new pairs were appended. `git diff --check HEAD` and the
new-file whitespace check passed.

Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_expired_listing_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-02-plan-commerce-expired-listing-reads/README.md`

The supervisor's no-network rule superseded the startup fetch. The supplied
plan was available in the session. The named planner log directory was absent
locally.

There were zero contract violations and zero contract-undefined
characterizations. Product TTL and compensation policy remain
`UNDETERMINED` with Astra/User. External Commerce acceptance remains
`UNVERIFIED`. The evidence covers synthetic in-memory execution. Live funds,
provider services, public endpoints, Sui testnet and mainnet, production runtime,
chain finality and distributed durability are outside its scope.

The implementation is in the uncommitted worktree. Implementation and final
task commit SHAs are pending supervisor action. A2 non-author review and both
exact-head hosted workflows, KTX kernel verification and KIX protocol
verification, remain pending. Run IDs, statuses and conclusions are unavailable
in this session. The merge SHA and post-merge checks are inapplicable.
