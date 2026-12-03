# Builder validation for plan-commerce-presentation-after-consume

The supplied node brief and design plan are the task inputs. This node has no
GitHub issue or repository task document. The worktree branch
`agent/kix-plan-commerce-presentation-after-consume` and cached `origin/main`
both started at `6dbb508665621f9f2af48dbdccf65ddf16478c28`, which matches the
design base. The supervisor prohibited network access and reserved publication.
The implementation is in the working tree. A2 non-author review and exact-head
KTX kernel and KIX protocol CI have no recorded run IDs, statuses or
conclusions for these changes. A final commit and post-merge checks are pending.

## Coverage

| Requirement | Existing coverage | New evidence |
|---|---|---|
| Ordering and original receipts | Sufficient in `CommerceEntryResaleOrderVectorTests.test_complete_output_bytes_and_references`, `test_consumption_and_ownership_versions_stay_distinct`, and `test_all_refusals_preserve_detached_snapshots`. | The gate replay uses the same 14 inputs and compares all complete receipts or 422 refusal bodies. The index resolves payment, issuance and consume receipts from the original ordering outcome pack. |
| Paired responses at the consume checkpoint | Partial. `CommerceGateDispatchTests.test_resale_entry_evidence` compares the projections after transfer. The ordering vectors record detached views of the consume checkpoint. | `test_presentation_after_consume` invokes both published routes on one gate between `consume` and `list-consumed`. It checks both full HTTP 200 replies and their query digests, including the resale match at version 1 and venue `RIGHT_NOT_ACTIVE` at consumed version 2. |
| Zero journal appends | Partial. The existing transfer replay checks all five journals in its own history. | The new replay compares full state and journals around each request and checks the fixture's before/after digests. Both cuts are at `1000000` ms, with two entries for resale and four for admission. |
| Substitution and reference integrity | Uncovered for this checkpoint. | Detached tests reject swapped response or binding references. Other controls recompute the fixture pin and reject a resale match substituted for venue freshness or a consume receipt mislinked to issuance. |
| Grants and missing reads | Sufficient in the binding profiles and the previous index checks. | The index verifies each exact manifest and route binding. The resale grant is `local fixture resale reads only`. The local-call grant is `none` with `HOLD_SEMANTIC`. The historical 13 read queries and all seven pending product reads remain `NOT_BOUND`. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_presentation_after_consume_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-03-plan-commerce-presentation-after-consume/README.md`

## Commands and results

Python checks used Python 3.12.15 from the repository root with `PYTHONPATH=.`
and `PYTHONDONTWRITEBYTECODE=1`. Cargo 1.98.1 ran with
`CARGO_NET_OFFLINE=true`. In the table, `$bra` is
`reference/booking_resale_admission` and `$gate` is
`integration_gate.test_offline_limits.CommerceGateDispatchTests`.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | The starting branch was clean and both refs matched the recorded base. |
| `python3.12 -B -m unittest "$gate.test_resale_entry_evidence"` before edits | 1 passed. |
| `python3.12 -B -` replay and fixture capture using the socket-free `GateHandler` | Matched all 14 write outcomes. Recorded two HTTP 200 responses with zero journal appends and replaced only the resale watermark generation and token with `<process-local>`. |
| `python3.12 -B -m unittest "$gate.test_presentation_after_consume" "$gate.test_resale_entry_evidence"` | 2 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_entry_resale_order_vectors.py` | 11 passed before and after the fixture work. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 35 passed, including both new detached controls. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 50 passed. |
| `python3.12 -B -` using `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` with the two completed narrow modules and the single network test filtered out | 1,082 passed of 1,129 discovered. An audit hook rejected socket binds, connects and address resolution. The narrow runs cover another 46 tests. |
| `python3.12 -B` with each of `scripts/check_docs_index.py`, `scripts/check_ci_test_discovery.py`, `scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py`, `scripts/check_status_register.py`, `scripts/check_ci_checker_wiring.py`, and `validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, each also with `--self-test` | All 14 invocations passed. The docs check scanned 536 paths, indexed 501 and allowlisted 35. The consumer binding check reported 13 `NOT_BOUND` reads. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked`, `cargo test --workspace --locked`, and `cargo clippy --workspace --all-targets --locked -- -D warnings` from `runtime/` | Each exited 101 during offline resolution. The cache lacks `duckdb`, needed by the `kix-analytics-audit` workspace member. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache had 16 of 378 locked registry archives. |
| `cargo generate-lockfile --offline`, `cargo test -p kix-kernel --locked`, `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings`, and `cargo tree -p kix-kernel --edges normal --locked` inside a temporary workspace containing copies of `kix-kernel` and `kix-types` | All passed. The kernel ran 139 tests, Clippy produced no warnings and `kix-types` was the sole normal dependency. The temporary directory was removed. |
| `git hash-object`, `git rev-parse HEAD:reference/v0.3-rc1`, and `git diff HEAD --exit-code` scoped to protected paths | Before and after, the kernel blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen reference tree matched `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. The governance and workflow paths had no diffs. |
| `python3.12 -B -` comparing protected paths with `git ls-tree`, `git cat-file` and `git ls-files --others`, and the companion index with `git show HEAD:<index path>` | 108 frozen reference blobs were byte-identical and there were zero untracked protected files. All 438 prior write entries and 44 prior read pairs were preserved byte for byte. The appended fixture pin matched. |
| `git diff --check` and `git status --short --branch` | Clean whitespace check and the seven task paths listed above. |

## Deviations

- The supervisor's network prohibition superseded the startup fetch. The
  cached main and task branch matched the design base.
- The broad discovery run reused the two completed narrow results and excluded
  `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit`.
  The dedicated HTTP and readiness workflow step and the unrelated Move, ZK
  and storage jobs were outside the local touched-path run.
- The workspace Cargo checks require a host with the locked registry
  dependencies. The two-crate run provides isolated kernel evidence.

## Scope

The replay found no contract violation or contract-undefined behavior in this
history. It records in-memory fixture comparisons. External Commerce acceptance
remains `UNVERIFIED`. Product policy, provider facts, privacy, legal and
accounting treatment, and economic finality remain `UNDETERMINED`. Admission
at a venue, credential reissuance, production authentication, durability, live
payments and chain execution were outside the replay.

[Companion index and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#resale-presentation-and-venue-credential-after-consumption)
