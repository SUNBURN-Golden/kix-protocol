# Builder validation for plan-commerce-cross-listing-transfer-id

The task input is the supervisor-supplied node and design plan from planner run
`1796432853`. There is no task issue or repository task document for this node.
Cached `origin/main` and the starting HEAD of
`agent/kix-plan-commerce-cross-listing-transfer-id` both resolve to
`65e6edcd6dffc68b45e65b123dbe40fa976a2f69`, the design base. The delivery is
in the worktree. The supervisor owns the implementation and final task commits.

| Delivery evidence | Run ID | Status | Conclusion |
|---|---|---|---|
| Exact-head KTX kernel verification | Pending | Pending supervisor delivery | Pending |
| Exact-head KIX protocol verification | Pending | Pending supervisor delivery | Pending |
| A2 non-author review | Pending | Pending supervisor delivery | Pending |

A merge SHA, locked-file checks on the merge, and post-merge CI become applicable
after an authorized merge.

## Coverage

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| One transfer accepts and the second refuses with zero journal appends | Partial. `GateErrorCodeGapTests.test_same_transfer_id_other_listing_is_transfer_binding_conflict` covers the conflict code. `test_resale_rejection_atomicity.py` covers the isolated resale journal case. | `CommerceGateDispatchTests.test_cross_listing_transfer_id` replays ten full setup receipts and nine resale writes, passes distinct transfer operation, trace and idempotency identifiers, and checks one appended A transfer followed by an exact 422 refusal and unchanged snapshots across all five machines. |
| Both paid listings and holders are visible before and after the refusal | Partial. `test_transfer_recovery_and_holder` covers one transferred right. | Eight full routed reads check both tickets at both checkpoints. A reads `TRANSFERRED` and `recipient-A` holds version 2. B reads `PAYMENT_NOTED` with B's payment, null transfer fields and seller `buyer-B` at version 1. Each read checks schemas, query digest, the resale watermark and journal purity. |
| Evidence is linked to published routes and the wrong receipt fails validation | Uncovered for these two paid listings. | Index rows 60 and 61 link each ticket's primary payment, issuance and resale payment, A's acceptance, B's refusal, and all eight responses to the published bindings. The negative control assigns A's genuine receipt to B, keeps the pointers live and refreshes both fixture pins. The validator rejects the listing and right identity mismatch and accepts the genuine index. |

## Source identities

| Artifact | SHA-256 | Git blob |
|---|---|---|
| Cross-ticket issuance setup | `810151a4e85e80c4f9c1b289a5321f1de75636ce5fcc5b719c4324e69efcaf38` | `fa69612ad027d7fe3559fe7ff528a6eea8e70947` |
| Commerce journey input | `f9555d84790b91eafe74c71453a2dbd301fae43566a5f0a3a47e19059151e9cc` | `0c19a06fea2436e16d4247a14d6f847eec0abe2b` |
| Read binding by transport | `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280` | `335ff159a2b9f23b9c63536075e10767180e887e` |
| Cross-listing transfer fixture | `20c7be8ab92c374cdb04d45042e919f51f2abbfc5e7b44257fcc0a894f700fb0` | `9529ae0fd7d1f5fd038d7f7ffbee3411d05c5c02` |

| Protected path | Identity verified before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` and 108 verified working-tree file blobs |

The index appends rows 60 and 61. The prior 60 rows and all 19 write packs
with 438 associations match the input bytes.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_cross_listing_transfer_id_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-05-plan-commerce-cross-listing-transfer-id/README.md`

## Commands and results

Python 3.12.15, Node 24.22.1, Cargo 1.98.1 and Rust 1.98.1 ran locally.
Python verification used `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`.
`$bra` is `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch --untracked-files=normal` and `git rev-parse HEAD origin/main` | The starting worktree was clean. Both refs matched the supplied base. |
| Inline `python3.12 -` socket-free fixture capture using `GateServer.perform` and routed reads | The first capture exited 1 because the test instance needed `setUp()`. After initializing it, the capture matched all 10 setup receipts, recorded 8 accepted writes and the exact 422 refusal, and captured 8 HTTP 200 read responses. |
| `python3.12 -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cross_listing_transfer_id` | 1 passed. |
| `python3.12 -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce_companion_evidence_index.py'` | 43 passed, including the negative control and validation of the complete index. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 64 passed. |
| `python3.12 -m unittest readiness.test_faults` | 98 passed. |
| Inline `python3.12 -` using `unittest.TestLoader.discover` on the workflow's reference suites with a socket audit hook | Settlement passed all 225 tests. Booking, resale and admission passed all 1,136 selected tests after excluding one loopback listener test. Reusing the interpreter then failed credit-suite discovery because booking and credit have test modules with the same import name. |
| Inline `python3.12 -` launching each remaining reference suite in its own Python process with the socket audit hook | Credit 399, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and economics 99 passed. Across the eight reference suites, all 2,552 selected tests passed. |
| Inline `python3.12 -` running the stdlib document commands from `.github/workflows/protocol.yml` with Python 3.12, plus `check_openapi_contract.py`, `check_integration_gate_openapi.py` and `check_sdk_client.py` in both modes, and `verify_runtime_architecture.py` and `test_runtime_architecture.py` | All 77 invocations exited 0. This initial batch included the plain loopback host preflight. |
| Same document and architecture batch without the plain loopback preflight, using `runpy.run_path` under a Python socket audit guard | 74 of 76 passed on the guarded batch. The status-register check and self-test detected duplicate paths in the scratch Rust copy. Both checks passed when rerun with the socket guard after removing that copy. |
| `npm --prefix sdk run conformance` and `npm --prefix sdk run verify-compat` with `npm_config_offline=true` | 54 conformance tests passed. Compatibility verified `read-model-reference-1`. |
| `python3.12 scripts/verify_commerce.py --report .local/verification/cross-listing-transfer-commerce.json` and `python3.12 scripts/verify_canonical.py --report .local/verification/cross-listing-transfer-canonical.json` | Both reported PASS. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1 with 16 of 378 locked registry archives present. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` in `runtime/` | All five exited 101 during offline dependency resolution. The crates.io index entry for `duckdb`, required by `kix-analytics-audit`, was unavailable. |
| `cp -a` and `diff -qr` on each of the six crates in the scratch workspace, then `cargo generate-lockfile --offline` | All six copies matched their source and offline lockfile generation passed. |
| Same five Rust test, Clippy and dependency commands in the six-crate scratch workspace | All passed. The kernel passed 139 tests across 9 targets, and its single normal dependency was `kix-types`. The scratch workspace passed 332 tests across 43 targets. Both Clippy runs passed with warnings denied. The scratch source and build copy were removed after verification. |
| `sha256sum` and `git hash-object` on the four source artifacts, `git hash-object` on both locked files, and `git rev-parse HEAD:reference/v0.3-rc1` | Matched the identities above. |
| Inline `python3.12 -` comparing working-tree bytes with `git ls-tree -rz HEAD` and `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | Verified both locks, 108 historical files, the full prior index prefix, and the new source and fixture pins. |
| Inline `python3.12 -` resolving the cross-listing section's Markdown links to JSON pointers | All 20 links resolved to populated targets. |
| `git diff --check`, `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows reference/v0.3-rc1 runtime` and `git status --short --untracked-files=all` | The whitespace and protected-path checks passed. The worktree showed the seven paths above. |

## Deviations

- The supervisor's network restriction precluded the startup fetch and
  loopback HTTP tests. Cached `origin/main` matched the design base. Remote
  freshness and hosted CI remain unverified. The task text supplied by the
  supervisor served as the planner input because the referenced log directory
  was unavailable in this session.
- The first document check batch invoked `check_loopback_host.py` in plain
  mode, which attempts loopback sockets on `127.0.0.1`. The guarded rerun
  omitted the plain probe and retained its socket-free self-test.
- The scratch Rust workspace used copies of `kix-types`, `kix-feature-semantics`,
  `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
  The original workspace's tests, Clippy and dependency tree remain unverified
  because its locked dependencies were unavailable offline.

## Scope

This source-informed fixture exercises the existing unbound settlement path
with synthetic amounts and payment references in one in-memory process.
Product fees, expiry, compensation, provider facts, legal and accounting
effects and economic finality remain `UNDETERMINED`. External Commerce
acceptance remains `UNVERIFIED`. Live funds, provider integrations, chain
execution, durability and production operation are outside the test scope.
The replay found zero contract violations and zero contract-undefined
characterizations.

[Checkpoint responses, bindings and receipts](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#two-paid-listings-with-one-transfer-id)
