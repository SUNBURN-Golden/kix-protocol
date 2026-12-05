# Builder validation for plan-commerce-buyer-relist-after-close

Task input is the supervisor-supplied planner node and design from planner run
`1796509055`. The node has no issue or repository task document. Cached
`origin/main` and starting task HEAD both resolved to
`3ddd8bb4a67c5455ca4f81f8f801f70636bac328`, the stated design base. The
implementation is in the worktree on
`agent/kix-plan-commerce-buyer-relist-after-close`. Final task and merge commit
SHAs are pending supervisor delivery, as are A2 non-author review and both
exact-head CI runs.

[Commerce checkpoints and receipts](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#buyers-relist-attempt-after-resale-closure)

## Acceptance evidence

| Requirement | Existing coverage | Added evidence |
|---|---|---|
| Buyer holds version 2 and the original booking retains version 1 | Partial. `CommerceGateDispatchTests.test_closed_resale_ticket` reads the transferred right. `test_original_booking_after_resale` checks booking continuity on the separate `reserve-A` history. | The two checkpoints compare the live `issue-1` right to the transfer receipt and the live `reserve-1` booking to the issuance receipt. The ticket reads show `buyer-2` at version 2, `eligible=true`, and `active_listing_id=null`. Both booking reads show `buyer-1` at version 1. |
| One reservation-bound relist request returns HTTP 422 `NOT_HOLDER` | Uncovered for this sequence. | The socket-free handler routes one `resale_list_resale` request from `buyer-2` with version 2, `reserve-1`, fresh listing `list-2`, and fresh idempotency key `relist-list-2`. The replay checks the existing command schema and the complete refusal. |
| Original listing stays closed and the new listing is absent from the market | Partial. `test_closed_resale_ticket` covers closure with the original transfer ID. | The post-refusal listing response matches the close receipt, including terminal `CLOSED` and `transfer-1`. The default market response is exactly an empty page with no cursor or truncation. |
| The refusal appends zero business journal entries | Partial. `test_resale_rejection_atomicity.py` covers individual rejection paths, including `ResaleRejectionAtomicityTests.test_list_resale_not_holder_leaves_no_trace`. | Immediate pre- and post-request snapshots match across reservation, resale, admission, settlement, and credit. Every read also preserves all five states and journals. The resale journal stays at six entries and the reservation journal stays at seven. |
| Separate receipts and a failing eligibility-as-success control | Partial for the existing receipt links in `test_closed_resale_ticket`. The eligibility control was uncovered. | Rows 62 and 63 resolve original payment, issuance, resale payment, transfer, and closure separately. Row 63 also points to the relist refusal. `test_buyer_relist_after_close_rejects_eligible_as_success` keeps eligibility true, recomputes both fixture pins after substituting a successful outcome, and requires an outcome-specific failure before checking the genuine index. |

The replay compares all 13 temporal outcomes through `admission-adopt` and
the complete close receipt. The full read payloads bind to transport entries
1, 10, 11, and 12. The booking grant remains `none` with `HOLD_SEMANTIC`. The
resale grant remains `local fixture resale reads only`. The replay verifies
each live resale watermark and masks its generation and token in the fixture.

## Source and preservation checks

| Artifact | SHA-256 | Git blob |
|---|---|---|
| Temporal inputs | `e4908638e90776c4dec9e95ed934faf74b6a81d354e54ce49bfc60706d0114e2` | `2d97cc52314624e903e06d26b5c5b56d746221a5` |
| Temporal receipts | `95151db08cf216973c879c4603bb300d9207119570c41aa62e325d12472c004d` | `7e8a2e075e08503346b237c04e28463036f38f2e` |
| Read binding by transport | `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280` | `335ff159a2b9f23b9c63536075e10767180e887e` |
| Closed resale ticket fixture | `540af82789f8f2e5a4da963714e152f0e999c9b5266e1aec276cd50b5ab08290` | `d1a4e8e6400c71f149398a3ff14e2cddcb2eb744` |
| FSM command contract | `2732173bd7a4fe71cfea4201f53261aaae59b0fe5416f64fe0a4e216ecd73f5f` | `d3eaf469e4b3c1ffda7d7ecd5b52a84524525356` |
| Buyer relist fixture | `59c677a627c8b8276192dee0c54103a79ee58c7dbba19d5b9231f5869cf2db6b` | `de2369f3eaed89a10223a250e4672a4540bc7b31` |

| Protected path | Identity before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`, all 108 file bytes verified |

The previous 62 read pairs and all 19 write packs covering 438 steps match the
prior index bytes. The five source artifacts match the cached base bytes.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_buyer_relist_after_close_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-06-plan-commerce-buyer-relist-after-close/README.md`

## Hosted review and CI

| Workflow | Exact head | Run ID | Status | Conclusion |
|---|---|---|---|---|
| KTX kernel verification | Pending supervisor commit | Pending | Unverified | Pending |
| KIX protocol verification | Pending supervisor commit | Pending | Unverified | Pending |

A2 non-author review is pending. A merge commit and post-merge CI become
applicable after an authorized merge.

## Scope

This evidence is source-informed and in-memory. The relist sequence exposed
zero contract violations or undefined behaviors. Product relisting policy,
production visibility, privacy, provider facts, legal and accounting effects,
and economic finality remain `UNDETERMINED`. External Commerce acceptance
remains `UNVERIFIED`. The work used fixture data with no provider calls, real
funds, chain execution, or production runtime.

## Commands and results

Python 3.12.15, Node 24.22.1, and Cargo 1.98.1 ran locally. `$bra` denotes
`reference/booking_resale_admission`. Cargo commands used `runtime/` except
where the table specifies the temporary copy. The `/tmp` scripts and reports
are local validation artifacts.

| Command | Observed result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean starting worktree on the assigned branch. Both observed refs matched the stated design base. |
| `git rev-parse HEAD:<protected-path>`, `git hash-object` for both locked files, `git ls-tree -r --name-only HEAD reference/v0.3-rc1`, and `git diff --exit-code HEAD -- reference/v0.3-rc1` | Initial lock hashes matched. The frozen tree matched with 108 paths and a clean diff. |
| `PYTHONPATH=. python3.12 -B /tmp/kix_capture_buyer_relist.py` | First run exited before replay because the capture harness needed test setup. After correction, matched 13 temporal receipts and the complete close receipt, and captured HTTP 422 `NOT_HOLDER` plus six HTTP 200 reads. The script blocked socket creation during replay. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_buyer_relist_after_close` | 1 passed on reruns. The first attempt exposed the seven-entry reservation watermark, and the corrected assertion passed at both checkpoints. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py -k buyer_relist_after_close` | 1 passed on reruns. The first attempt failed on the reservation watermark in the pristine fixture check. The rerun rejected the substituted success and accepted the genuine index. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p 'test_commerce_admission*py'` | The first run exposed two subtest failures in an older detached control using historical contract bytes. The relist check now reads the live contract directly. All 15 tests passed on rerun. |
| `PYTHONPATH=.:reference/booking_resale_admission python3.12 -B -m unittest -v test_commerce_admission_lost_reply` | Both diagnostic tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 66 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 44 passed after the command-contract read fix. |
| `PYTHONPATH=. python3.12 -B /tmp/kix_buyer_relist_reference_checks.py "$suite"` in workflow order for `settlement_f01_f03`, `booking_resale_admission`, `credit_advance_f04`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects`, and `economics` | 2,511 tests passed on rerun across the eight suites, with 225, 1,093, 401, 182, 397, 86, 28, and 99 passing in workflow order. The first run stopped at two historical-schema subtest failures in booking, resale, and admission. That suite deselected the separately run 44 index tests and one socket-based admission test. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B scripts/<check>.py` and each with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, and `check_bra_evidence_map` | All 10 invocations passed. |
| `python3.12 -B /tmp/kix_buyer_relist_ci_docs.py` | 67 invocations from the protocol workflow's stdlib document step passed. The live loopback probe was excluded and the cache was checked separately with `--require`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed. All 7 architecture tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix_buyer_relist_commerce.json` and `python3.12 -B scripts/verify_canonical.py --report /tmp/kix_buyer_relist_canonical.json` | Both reported PASS. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` | Both passed. |
| `npm_config_offline=true npm --prefix sdk run conformance` and `npm_config_offline=true npm --prefix sdk run verify-compat` | 55 SDK conformance tests passed. Compatibility verified `read-model-reference-1`. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 required registry archives. |
| `cargo fmt --all -- --check` | Passed in the original workspace. |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal`, `cargo test --offline --locked --workspace`, and `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` | All five original-workspace attempts exited 101 during resolution because the cache lacks the `duckdb` index entry required by `kix-analytics-audit`. |
| `bash /tmp/kix_buyer_relist_rust.sh` | Verified six temporary crate copies with `diff -qr`, generated an offline lockfile, and matched registry versions and checksums to the original lockfile. Reran all five commands above. The kernel passed 139 tests across 9 targets and the six-crate workspace passed 332 across 43 targets. Both Clippy runs passed with warnings denied. The kernel dependency tree listed only `kix-types`. |
| `python3.12 -B /tmp/kix_buyer_relist_verify_paths.py` | Verified both locked blobs, all 108 frozen files, the source and new fixture pins, all new checkpoint-section links and pointers, and all prior index bytes through 62 read pairs and 19 write packs. |
| `git diff --check`, `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows reference/v0.3-rc1 runtime`, and `git status --short --untracked-files=all` | Whitespace and protected-path checks passed. Seven task files appear in the worktree. |

## Deviations and remaining verification

- The supervisor's no-network instruction precluded the startup fetch. The
  cached ref and branch HEAD matched the supplied base. Remote freshness is
  unverified.
- The local reference run excluded the loopback admission test, and the 44
  index tests ran separately. The live HTTP gate suite, live loopback probe,
  and unrelated bootstrap, storage, chain, and ZK jobs were outside the
  socket-free verification run.
- The offline Rust fallback used a temporary workspace excluding
  `kix-analytics-audit` and `kix-bcs1`. Full dependency-resolved Rust tests
  and Clippy remain unverified. The original workspace passed formatting.
- The supervisor handles the implementation commit and final task commit.
  A2 non-author review and the exact-head KTX and KIX CI results remain
  outstanding.
