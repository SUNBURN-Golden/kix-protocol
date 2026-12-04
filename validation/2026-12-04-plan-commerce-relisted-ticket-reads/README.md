# Builder validation for plan-commerce-relisted-ticket-reads

The supervisor-supplied node brief and design plan are the task inputs. This
node has no GitHub issue or repository task document. The cached
`origin/main` and `agent/kix-plan-commerce-relisted-ticket-reads` HEAD both
resolve to `03c7289695d3625786148c851e4558abc280f9e1`, the design base. The
implementation is in the worktree. A2 non-author review and exact-head KTX
kernel and KIX protocol CI are pending the supervisor's commit. A merge SHA
and post-merge CI become applicable after an authorized merge.

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Empty market and fresh venue presentation after cancellation | Sufficient for the page and venue in `CommerceGateDispatchTests.test_entry_after_delisting`. | The new replay takes both reads at the fork and also reads `list-1` as `CANCELLED` and detached. |
| Same seller relists the same right | Partial. `ResaleFsmTests.test_buy_hold_is_optional_and_cancel_order_decides_the_race` covers direct FSM relisting. | `CommerceGateDispatchTests.test_relisted_ticket_reads` checks the full relist receipt and routed page, both seller details, and the venue response. Only `list-2` is attached and visible in the page. |
| Original payment, issuance, holder and version, with zero admissions | Partial. `CommerceEntryResaleOrderVectorTests.test_complete_output_bytes_and_references` pins the original history. | The replay checks complete outcomes for source steps 0 through 12, including the HTTP 422 `LISTING_LOCKED` refusal at step 11, then checks `order-1`, `reserve-1`, the original payment reference, and `issue-1` at both checkpoints. Holder `buyer-1` and version 1 persist. The admission journal contains only `set_clock` and `adopt_issued`. |
| Reads preserve all five machines | Partial. The delisting replay checks read-only behavior in the source history. | Each of the seven reads compares full state and accepted journals before and after, and checks the published hashes. The resale and admission cuts are 4/2 after cancellation and 5/2 after relisting. |
| Crossed details and references | Uncovered for two `get_listing` responses on the same binding and cut. | `CommerceCompanionEvidenceIndexTests.test_relisted_ticket_reads_rejects_swapped_listing_details` exchanges complete responses in a detached copy, recomputes both fixture pins and requires request-to-response identity rejection. It also exchanges the index's response pointers and requires rejection. |
| Grants and `NOT_BOUND` | Sufficient in the binding and index validators. | `test_complete_index` checks 50 read pairs and 19 write packs. The resale grant is `local fixture resale reads only`, the local-call grant is `none` with `HOLD_SEMANTIC`, and the seven pending and 13 historical reads retain `NOT_BOUND`. |

## Source identities

| Artifact | SHA-256 | Git blob |
|---|---|---|
| Original entry/resale input | `c9d30b1327bc80ab0354a31c560faec5c3d38175e67480a4863ce446532bebe1` | `a34cc62f75c7829a5502b2c9ae4bb73bf9ebaa0f` |
| Original entry/resale receipts | `821c14516d853bc1737e18184874eba187967cf054827765f88eff7080cabac8` | `366172ca317b7b82d1a346d515feb74aea0e9b81` |
| Read binding by transport | `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280` | `335ff159a2b9f23b9c63536075e10767180e887e` |
| Relisting fixture | `70a3036129a1c71e366c67dfda6911eff754c5b3813cdf2ed3bff0c2a07a2091` | `b3270e138b619f96c9d9a532f05612c1024f8afb` |

## Locked paths and preserved evidence

| Path | Identity before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. All 108 blobs matched the worktree byte for byte. |

The companion JSON appends rows 48 and 49. The 48 prior rows and 19 write
packs match the base byte for byte.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_relisted_ticket_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-04-plan-commerce-relisted-ticket-reads/README.md`

## Commands and results

Python 3.12.15 ran from the repository root with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. Node was 24.22.1. Cargo and Rust were 1.98.1
and Cargo used `CARGO_NET_OFFLINE=true`. In the table, `$bra` is
`reference/booking_resale_admission`, `$gate` is
`integration_gate.test_offline_limits.CommerceGateDispatchTests`, and
`$scratch` is the temporary six-crate workspace root.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Clean starting worktree. Both local refs matched the design base. |
| `python3.12 -B /tmp/kix_capture_relisted.py` | Matched 13 source outcomes, dispatched the accepted relist and recorded seven HTTP 200 reads. |
| `python3.12 -B -m unittest "$gate.test_relisted_ticket_reads"` | 1 passed. |
| `python3.12 -B -m unittest "$gate.test_entry_after_delisting"` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py -k relisted_ticket` | 1 passed, covering both swaps. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | All 38 passed, including full index validation and the crossed-response controls. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 54 passed. |
| `python3.12 -B /tmp/kix_relisted_reference_checks.py` | Discovered the booking/resale/admission suite with `unittest.defaultTestLoader.discover`. All 1,094 tests outside the separately executed companion-index module passed, including the loopback test. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | 156 passed. |
| `python3.12 -B scripts/check_docs_index.py` and `--self-test` | Both passed. The checker scanned 541 paths. |
| `python3.12 -B` for each of `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, `scripts/check_status_register.py`, `scripts/check_producer_qualification_tuple.py`, `scripts/check_read_model_source_map.py`, `scripts/check_bra_evidence_map.py`, `scripts/check_integration_gate_contract_evidence_map.py`, `validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, and `scripts/check_sdk_client.py`, each also with `--self-test` | All 18 invocations passed. The consumer binding check confirmed 13 historical `NOT_BOUND` reads. |
| `node --test --test-name-pattern='published read binding lookup\|Commerce grant lookup' sdk/conformance/conformance.test.mjs` | 16 passed. |
| `npm --prefix sdk run conformance` and `npm --prefix sdk run verify-compat` | 49 conformance tests passed. Compatibility verification accepted `read-model-reference-1`. |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Architecture checks and all 7 tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache provided 16 of 378 locked registry archives. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked`, `cargo test --manifest-path runtime/Cargo.toml --workspace --locked`, and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked -- -D warnings` | All exited 101 during offline dependency resolution. The missing index entry was `duckdb`, required by `kix-analytics-audit`. |
| `cargo generate-lockfile --offline --manifest-path "$scratch/runtime/Cargo.toml"`, then the same five test, Clippy and dependency commands with that manifest | All passed. The kernel passed 139 tests across 9 targets and declared only `kix-types` as a normal dependency. The six-crate workspace passed 332 tests across 43 targets. Both Clippy invocations passed with warnings denied. |
| `git hash-object`, `git rev-parse HEAD:reference/v0.3-rc1`, and `git diff HEAD --exit-code` on protected paths | Both locked blobs matched before and after. The frozen tree matched and the protected paths had an empty diff. |
| `python3.12 -B /tmp/kix_verify_relisted_paths.py` | Verified each of 108 frozen reference blobs against Git, plus byte preservation of the 19 write packs and 48 prior read pairs. |
| `git diff --check` and `git status --short --branch` | Whitespace check passed and the worktree showed the seven listed task paths. |

## Deviations

- The supervisor prohibited network operations. The startup check used the
  cached `origin/main` and recorded the matching task HEAD.
- The fixture makes the inclusive source cut explicit in `source_prefix`.
- Reference discovery ran the companion-index module separately from the
  other 1,094 tests. All 1,132 discovered tests passed across the two commands.
- The exact Cargo workspace requires additional locked dependencies. The
  local fallback copied the six crates with local dependencies into a
  temporary workspace and omitted `kix-analytics-audit` and `kix-bcs1`.
  Hosted KTX and KIX exact-head runs and A2 non-author review remain pending.

## Scope

The replay found no contract violations or undefined behavior in this
fixture. It exercises source-informed, in-memory behavior. Provider
verification, real funds, venue operation, credential reissuance,
production authentication, durable storage and chain execution are outside
its scope. External Commerce acceptance is `UNVERIFIED`. Product policy,
provider facts, privacy, legal and accounting treatment, and economic
finality remain `UNDETERMINED`.

[Companion checkpoints and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#active-listing-and-venue-credential-after-relisting)
