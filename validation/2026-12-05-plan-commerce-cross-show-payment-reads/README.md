# Cross-show booking reads for a shared payment reference

Task `plan-commerce-cross-show-payment-reads` uses the node brief and design
supplied from planner run `1796405760`. The node has no task issue or file
under `docs/tasks/`.

| Revision or gate | Evidence |
|---|---|
| Cached `origin/main`, task base, and branch HEAD | `30f88a278ef746adaa999d69f3ffa9717a1bcc12` on `agent/kix-plan-commerce-cross-show-payment-reads`, matching the supplied design. |
| Implementation head and final task head | Worktree delivery against that base. The supervisor owns the commit. |
| KTX kernel verification | Exact-head run ID, status, and conclusion pending the supervisor commit and hosted CI. |
| KIX protocol verification | Exact-head run ID, status, and conclusion pending the supervisor commit and hosted CI. |
| A2 non-author review | Pending the final task head. |
| Merge and post-merge main CI | Pending any authorized merge. |

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Replay through `payment-2` | Sufficient. `CommercePaymentRefScopeVectorTests.test_complete_output_bytes_and_references` verifies the write goldens. `CommerceGateDispatchTests.test_issuance_collision_reads` replays the same 16-step prefix. | `CommerceGateDispatchTests.test_cross_show_payment_reads` replays all 16 writes on the gate used for both reads. It compares the full outcomes, including HTTP 422 `PAYMENT_BINDING_CONFLICT` for `reuse-primary` and the later accepted resale payment and transfer. |
| Paired booking responses and identities | Partial. `CommercePaymentRefScopeVectorTests.test_same_reference_is_recorded_on_another_show` verifies diagnostics for both reservations. | Two HTTP 200 envelopes match the complete pinned diagnostic views and the captured fixture, with query digests and a watermark of 10 reservation entries at logical time `1000000` ms. Both results show the same payment reference, amount `10001` KRW, and slot `0`. `reserve-1` is `show-1` / `order-1` and `ISSUED` with `issue-1`. `reserve-2` is `show-2` / `order-2` and `PAYMENT_NOTED` with null issuance. Both admission and consume IDs are null. |
| Receipt linkage and swapped responses | Uncovered for these two responses at the `payment-2` checkpoint. | One appended read pair links the two requests and full responses to three payment receipts, the issuance receipt, and the transfer receipt. `test_cross_show_payment_reads_reject_swapped_responses` swaps both complete HTTP 200 response bodies in a detached copy and re-pins it. Validation rejects the request/result reservation ID mismatch, then accepts the original index. |
| Zero appends | Partial. `CommerceGateDispatchTests.test_issuance_collision_reads` checks nonmutation in its two later branches. | Each read preserves canonical state and full journals for reservation, resale, settlement, admission, and credit. The captured hashes agree before and after each read, and the gate reports `journalDecision == "inactive"`. |
| Read binding and qualification | Sufficient. The published transport index and the SDK binding lookup cover the local-call route. The historical consumer binding index covers the original unbound reads. | Both requests resolve the published `get_booking` binding for `read-model-reference-1` with subject `body.reservation_id` and grant `none`. The replay and index suites exercise that binding under `HOLD_SEMANTIC`. Seven pending transport reads and 13 historical read rows retain `NOT_BOUND`. |

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_cross_show_payment_reads_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-05-plan-commerce-cross-show-payment-reads/README.md`

## Protected identities

| Path | Before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, comprising 108 files. |

## Commands and results

Python 3.12.15 ran the replay, reference suites, and document checks from the
repository root with `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`.
In the commands below, `$bra` is `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git rev-parse origin/main HEAD`, and `git branch --show-current` | Clean startup, matching cached base and HEAD on the supplied branch. |
| `python3.12 -B -` with the socket-guarded fixture capture and append-only index generator | Matched all 16 write outcomes and captured both HTTP 200 envelopes at `payment-2`. Both reads preserved state and journals. Appended `read_pairs[57]`. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_show_payment_reads` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_payment_ref_scope_vectors.py` | 3 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 41 passed, including the detached full-response swap control and validation of the original index. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 60 passed. |
| `python3.12 -B -` with `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` and an audit guard for socket bind, connect, send, and address lookup | 1,134 passed from 1,135 discovered. Excluded `test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` because it needs a listener. |
| `node --test --test-name-pattern='published read binding lookup' sdk/conformance/conformance.test.mjs` | 1 passed. |
| `npm --offline --logs-max=0 --prefix sdk run conformance` and `npm --offline --logs-max=0 --prefix sdk run verify-compat` | All 52 SDK tests passed on Node 24.22.1. The verifier accepted the pinned `read-model-reference-1` manifest. |
| `python3.12 scripts/check_docs_index.py` and `python3.12 scripts/check_ci_test_discovery.py`, each with and without `--self-test` | The initial docs-index run exited 1 because the new record needed an index link. After adding the link, all four commands passed. The docs index scanned 550 paths. Discovery confirms the workflow reaches the reference suites and the offline gate module. |
| `python3.12 scripts/check_read_model_source_map.py`, `python3.12 scripts/check_integration_gate_openapi.py`, `python3.12 scripts/check_openapi_contract.py`, and `python3.12 scripts/check_contract_error_codes.py`, each with and without `--self-test` | All eight passed. |
| `python3.12 scripts/check_bra_evidence_map.py`, `python3.12 scripts/check_integration_gate_contract_evidence_map.py`, `python3.12 scripts/check_sdk_compat_manifest_evidence_map.py`, and `python3.12 scripts/check_ci_checker_wiring.py`, each with and without `--self-test` | All eight passed. |
| `python3.12 scripts/check_sdk_client.py`, `python3.12 scripts/check_producer_qualification_tuple.py`, and `python3.12 validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py`, each with and without `--self-test` | All six passed. The historical consumer binding index reported 13 `NOT_BOUND` reads. |
| `python3 scripts/verify_runtime_architecture.py` and `python3 scripts/test_runtime_architecture.py` | Architecture check and all 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed with Rust toolchain 1.98.1. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` from `runtime/` | All five exited 101 before compilation because the offline index lacks `duckdb`, required by `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` piped to a Python JSON summary | The first summary formatter raised `NameError`. The corrected command reported 16 of 378 cached archives and retained the checker's exit 1. Missing archives include `duckdb` 1.20000.1. |
| `cargo generate-lockfile --offline` and the five Cargo test, Clippy, and tree commands above in an isolated six-crate workspace | All passed. The six package records match `runtime/Cargo.lock`. Kernel tests passed 139 cases, the isolated workspace passed 332, and both Clippy runs passed. `kix-types` was the kernel's only normal dependency. |
| `python3.12 -B -` comparing the companion JSON against `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` and resolving the new documentation pointers | Verified the append-only change against the original bytes through 19 packs, 438 write associations, and 57 read pairs. All 9 pointers resolve. |
| `git hash-object` for both locked files, `git rev-parse HEAD:reference/v0.3-rc1`, and `python3.12 -B -` comparing the frozen paths, modes, and raw-byte blob hashes with `git ls-tree -rz HEAD` | Both kernel blobs and all 108 frozen files matched before and after work. |
| `git diff --exit-code HEAD --` over the protected paths, `git diff --check`, and `git status --short --branch` with a Python check of changed paths and untracked whitespace | Protected paths and whitespace checks passed. The supplied branch and all seven changed paths matched the delivery list. |

## Deviations and remaining verification

- The docs index checker required a link from `docs/README.md` to the new
  validation record, so the patch includes that navigation entry.
- The supervisor's network restriction takes precedence over the usual
  startup fetch. The cached ref supplies the base evidence. Remote
  freshness, the localhost-only admission test, and the HTTP/readiness
  workflow step remain unverified.
- The incomplete offline Rust cache blocked the full workspace commands.
  The isolated workspace used unchanged copies of `kix-types`,
  `kix-kernel`, `kix-kernel-v5`, `kix-delegated-exec`,
  `kix-feature-semantics`, and `kix-feature-ir`. Exact-head CI and A2
  non-author review remain pending.
- The replay found zero explicit contract violations and zero
  contract-undefined behaviors. This evidence covers sequential,
  in-memory fixtures. Live money and providers, actual chain finality,
  durability, distributed fencing, and production execution are outside
  this verification. Production visibility, product policy, provider facts,
  legal and accounting effects, and economic finality remain
  `UNDETERMINED` with their existing owners. External Commerce acceptance
  remains `UNVERIFIED`.
