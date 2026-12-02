# Commerce booking and show reads at paid reservation expiry

Task `plan-plan-commerce-paid-expiry-reads` uses the node specification and
design supplied in the builder handoff for KIX planner run `1796226172`.
The planner result was available as `planner_1796226172_codex0.last.md`.
The node has no issue or repository task document. Branch
`agent/kix-plan-plan-commerce-paid-expiry-reads` and local `origin/main` both
pointed to `4024a862dfec65e29f174737cf827daa4f3a1ebe` at entry. The supervisor
prohibited network actions, so the local ref is the observed base and remote
freshness is unverified. The implementation and final task SHAs await the
supervisor's commit.

## Coverage

| Requirement | Existing coverage | Evidence added |
|---|---|---|
| Paid expiry and refusal atomicity | Sufficient write coverage in `CommerceTemporalVectorTests.test_paid_reservation_expiry` and `test_complete_output_bytes_and_references`. | The routed replay checks all nine original write outcomes and preserves the source idempotency keys. All three 422 outcomes preserve canonical machine state and accepted journals. |
| Booking and show agreement | Partial. The temporal vector checks direct machine views at expiry. `CommerceGateDispatchTests.test_reused_slot_booking_reads` covers a different reservation history. | Eight routed reads compare complete envelopes with the new fixture and receipt-derived expectations. Slot 0 remains `RESERVED` for `reserve-1` with no right. The booking retains the original payment reference and 10,001 KRW. |
| Watermarks and read-only dispatch | Partial. Temporal tests cover refusal atomicity, and `CommerceGateDispatchTests.test_cancel_loss_reads` covers journals for another history. | Two HTTP 200 responses at each checkpoint share the fixed watermark. Both late refusals preserve the expiry envelopes. Each read preserves all five machine states and journals, which the replay verifies against the recorded journal digests. |
| Companion lookup, grant and detached control | The booking and show binding rows existed. The paid-expiry read pairs and detached control were missing. | Four entries resolve eight response pointers, four source write outcomes and two binding rows with pinned profile and manifest. `test_paid_expiry_rejects_free_slot` changes the expired slot state to `FREE` and recomputes all four fixture pins before checking rejection. |

[Checkpoints and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-show-reads-at-paid-reservation-expiry)

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_paid_expiry_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-03-plan-plan-commerce-paid-expiry-reads/README.md`

## Local evidence

Commands ran from the repository root unless stated. Python used 3.12.15
except for the two architecture commands (3.13.5). SDK runs used Node.js
24.22.1 and npm 11.21.1. The Rust toolchain was 1.98.1.
`bra` below is `reference/booking_resale_admission`.

| Command | Result |
|---|---|
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean on entry. Both refs matched the supplied base. |
| One-shot `python3.12 -B` capture using the socket guard and `_route_read` | The first capture stopped when the dedicated-read inline helper refused the local-call worker flag. The capture succeeded with the existing cancellation-loss setup, matched all nine source write outcomes, recorded eight HTTP 200 responses and appended four index rows. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_paid_expiry_reads` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_temporal_vectors.py` | 9 passed. |
| `python3.12 -B -m unittest discover -v -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 30 passed, including the detached `FREE` control. The initial run was interrupted after a stale binding constant surfaced in the cancellation control. The rerun used the corrected name. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 42 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -Bu -` with `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` | 1,123 passed, including all 233 tests in `test_commerce_*.py`. Excluded only `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` under the supervisor's network restriction. |
| `python3.12 -B` for the protocol workflow's stdlib offline document checks, plus `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py` and `scripts/check_sdk_client.py` with and without `--self-test` | All 74 invocations passed. The plain loopback host probe was excluded. [Workflow command list](../../.github/workflows/protocol.yml#L203) |
| `python3.12 -B scripts/check_docs_index.py` after updating the evidence report | Passed. 526 records scanned, 491 indexed and 35 allowlisted. |
| `npm_config_offline=true npm --prefix sdk run conformance` | 44 passed. |
| `npm_config_offline=true npm --prefix sdk run verify-compat` | Verified `read-model-reference-1` at SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `python3 -B scripts/verify_runtime_architecture.py` and `python3 -B scripts/test_runtime_architecture.py` | Architecture and dependency checks passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace` and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | Each exited 101 during resolution. The cache lacked `duckdb` for `kix-analytics-audit`. |
| Temporary workspace script with `diff -qr`, `cargo generate-lockfile --offline` and a `tomllib` lock comparison | All six copied crate trees and their package entries in the generated lockfile matched the source. |
| Same five Cargo commands in the temporary workspace with `--quiet` on both test commands | 139 kernel tests and 332 subset workspace tests passed. Both Clippy runs passed. The only normal kernel dependency was `kix-types`. |
| `git hash-object --no-filters`, `git rev-parse HEAD:reference/v0.3-rc1`, protected-path `git diff --exit-code HEAD`, `git diff --check HEAD` and raw-byte comparison with `git ls-tree -r -z HEAD` and `git cat-file blob` | Both locked blobs matched before and after implementation. All 108 frozen files matched HEAD byte for byte. The companion index preserved all 19 write packs, 438 write entries and 30 prior read pairs. |

The captured fixture has SHA-256
`39e494553413675c5cc9c6ba373a52d44d10e0a825d54666fea6fa544cb15b75`
and Git blob `d09ee62fe656450875d7c662cbfe535f4e83e69d`.

| Protected path | Verified object |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The offline Rust fallback covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
The full workspace result remains unavailable offline. Network-dependent
bootstrap, the separate HTTP/readiness workflow step, storage, chain, Move
and ZK steps were outside the local verification scope.

## Scope and delivery gates

The source-informed replay covers one socket-free, in-memory history with
synthetic time and payment data. The published profile has `grants=none`
and `HOLD_SEMANTIC`. External Commerce acceptance is `UNVERIFIED`. SD1 is
`OPEN` and User-owned. Product TTL, compensation, refund liability and
accounting treatment remain `UNDETERMINED` with their existing owners.
The replay supplies evidence about the in-memory gate only. Real funds,
provider facts, chain finality, durability and production behavior are
outside its scope.

The routed results matched the existing contract. The replay found no
contract violations or previously undefined behavior.

A2 non-author review is pending. Exact-head KTX kernel verification and KIX
protocol verification have no run ID, status or conclusion for this
uncommitted patch. Merge SHA and post-merge CI are inapplicable.
