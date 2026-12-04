# Builder validation for plan-commerce-entry-after-delisting

The supplied node brief and design plan are the task inputs. The node has no
GitHub issue or repository task document. The worktree branch
`agent/kix-plan-commerce-entry-after-delisting` and cached `origin/main` both
started at `17e9ceb23a9189b14bfcac6884dd884fb2db55d4`, the design base. The
supervisor reserved publication and prohibited network actions. The
implementation is in the working tree. A2 non-author review and exact-head KTX
kernel and KIX protocol CI are pending. Run IDs, statuses and conclusions
become applicable after the supervisor commits the patch. Post-merge checks
become applicable after an authorized merge.

## Coverage

| Requirement | Existing coverage | Added verification |
|---|---|---|
| Write order, receipts and refusals | Sufficient in `CommerceEntryResaleOrderVectorTests.test_complete_output_bytes_and_references`, `test_listing_cancel_requires_explicit_authorization` and `test_all_refusals_preserve_detached_snapshots`. | The gate replay checks all 15 original inputs against complete receipts or the exact 422 refusals and takes both reads between writes. |
| Market visibility and venue eligibility | Partial. `ListingPageSchemaTests.test_published_listing_page_schema` covers the listing page contract and `CommerceGateDispatchTests.test_presentation_after_consume` covers the local-call credential in a different history. | `CommerceGateDispatchTests.test_entry_after_delisting` verifies the page, presentation, phase and credential IDs after the refused authorization, cancellation and separate successful authorization. |
| Read-only behavior | Partial. `test_presentation_after_consume` checks journal preservation in its own history. | The new gate replay checks full state and journals around each request and verifies journal digests for all five machines. At `1000000` ms the resale and admission cuts cover 3/2, 4/2 and 4/3 entries. |
| Checkpoint provenance | Uncovered for these pairs. | The companion index binds each response to its manifest, method, path, query and source write outcomes. Detached controls cross the listed credential or page with the cancellation checkpoint, swap response or binding references and substitute an authorization receipt for the cancellation receipt. |
| Missing reads and grants | Sufficient in the original binding profiles and companion index checks. | `CommerceCompanionEvidenceIndexTests.test_complete_index` verifies both published grants, all seven pending product reads and the historical 13-read qualification. Missing reads retain `NOT_BOUND`. |

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_entry_after_delisting_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-04-plan-commerce-entry-after-delisting/README.md`

## Commands and results

Python 3.12.15 ran from the repository root with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. Cargo 1.98.1 used `CARGO_NET_OFFLINE=true`.
In the table, `$bra` is `reference/booking_resale_admission` and `$gate` is
`integration_gate.test_offline_limits.CommerceGateDispatchTests`.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean starting worktree and matching cached base. |
| `python3.12 -B -` with the socket-free fixture capture | The first invocation exited during setup because the test instance's catalogue was uninitialized. The second initialized the instance, matched 15 write outcomes, captured six HTTP 200 responses and appended three index rows. |
| `python3.12 -B -m unittest "$gate.test_entry_after_delisting"` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_entry_resale_order_vectors.py` | 11 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 37 passed, including the stale-pair and crossed-reference controls. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py -k entry_after_delisting` | Both new detached control tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 52 passed. |
| `python3.12 -B -` using `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` with the two focused modules and one loopback test filtered out | 1,082 passed of 1,131 discovered. A Python audit hook blocked socket binds, connects, address resolution and datagram sends. |
| `python3.12 -B` with each of `scripts/check_docs_index.py`, `scripts/check_ci_test_discovery.py`, `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, `scripts/check_status_register.py`, `scripts/check_ci_checker_wiring.py`, `scripts/check_read_model_source_map.py`, `scripts/check_producer_qualification_tuple.py`, `scripts/check_bra_evidence_map.py`, `scripts/check_integration_gate_contract_evidence_map.py` and `validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, each also with `--self-test` | All 22 invocations passed. The docs check scanned 538 paths and the consumer binding check confirmed 13 `NOT_BOUND` reads. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and all 7 architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` and `cargo test --manifest-path runtime/Cargo.toml --workspace --locked` | Each exited 101 at dependency resolution because the offline cache lacks `duckdb`, required by `kix-analytics-audit`. No workspace tests ran. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache had 16 of 378 locked registry archives and lacked `duckdb`. |
| `cargo generate-lockfile --offline`, `cargo test -p kix-kernel --locked`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked` with `--manifest-path` pointing to a temporary workspace of copied `kix-kernel` and `kix-types` crates | All passed. The kernel ran 139 tests across 9 targets. Clippy passed with warnings denied and `kix-types` was the sole normal dependency. |
| `git hash-object`, `git rev-parse HEAD:reference/v0.3-rc1`, and `git diff HEAD --exit-code` for protected paths | Before and after, the locked kernel blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen reference tree matched `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. The protected paths had an empty diff. |
| `python3.12 -B -` with `git ls-tree`, `git cat-file`, `git ls-files`, `git show HEAD:<index path>` and `git hash-object` | All 108 frozen reference blobs, 19 existing write packs (438 steps) and 45 prior read pairs matched byte for byte. Three new fixture pins matched and the protected paths had no extra files. |
| `git diff --check` and `git status --short --branch` | Whitespace check passed and the worktree showed the seven task paths above. |

## Deviations

- The supervisor's network prohibition superseded the startup fetch. The
  cached main and task HEAD matched the design base.
- Local verification used the socket-free gate and reference suites. Broad
  discovery excluded `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`
  and reused the focused module results. The listener-based HTTP/readiness
  step and unrelated Move, ZK and storage jobs were outside the touched-path
  run.
- The temporary two-crate check provided isolated kernel results. Full
  workspace Cargo verification requires a host with the locked dependencies.

## Scope

The replay found no contract violations or undefined behavior in the fixture
history. It checks source-informed in-memory behavior. Venue admission,
credential reissuance, production authentication, durability, live payments
and chain execution were outside the replay. External Commerce acceptance
remains `UNVERIFIED`. Product policy, provider facts, privacy, legal and
accounting treatment, and economic finality remain `UNDETERMINED`.

[Companion checkpoints and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#market-visibility-and-venue-credential-after-listing-cancellation)
