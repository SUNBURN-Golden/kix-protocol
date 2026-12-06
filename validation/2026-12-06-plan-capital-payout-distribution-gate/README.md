# Capital payout distribution gate builder evidence

Task `plan-capital-payout-distribution-gate` follows the supplied node brief
and design plan. The task input for this node comes from the brief and the
planner output `/workspace/kix-run/logs/planner_1796535350_codex0.last.md`.
Branch `agent/kix-plan-capital-payout-distribution-gate`
started clean at `070351d2df44beee53247eb405f2cd8f3428a95b`, equal to the local
`refs/remotes/origin/main`. The supervisor owns the implementation and final
commits.

## Coverage mapped before adding tests

| Requirement | Existing coverage | Classification and added evidence |
| --- | --- | --- |
| Both group completion paths | `reference/economics/test_allocation.py::PayoutCapTest.test_payout_requires_distribution` completes directly. `CapitalPayoutExposureTests.test_payout_exposure` completes after distribution. | Sufficient for the individual transitions. The paired replay checks both receipts and public phases from the same frozen draw. |
| Direct payout refusal and no effect | `PayoutCapTest.test_payout_requires_distribution` checks the refusal with a 1 KRW request. | Partial. The replay checks the exact typed refusal for 9,700 KRW, compares the public view across preparation, and checks that the underlying Core effect store is empty after refusal. |
| Organizer allocation and prepared effect | `AllocationTest.test_faces_match_fsm_and_core_and_conserve`, `AllocationTest.test_distribution_w0_caller_order`, `PayoutLifecycleTest.test_send_is_stored_local_intent_not_transmission` and the parent payout replay. | Sufficient for individual allocation, ordering and prepared-intent behavior. The paired replay ties the prepared receipt and sole effect to the organizer allocation while retaining zero confirmed, funds and applied amounts. |
| Frozen F04 claim, journal and exposure | The parent `reference/credit_advance_f04/test_capital_payout_exposure.py` preserves the frozen claim across distribution and later effect observations. | Partial. The two new endpoints compare the same complete F04 snapshot and exposure against the draw and show the live payee amounts on both branches. |
| Completion-only inference and companion navigation | Existing index controls exercise crossed references for earlier packs. | Uncovered for this pair. The replay rejects the completion-only prediction on the direct path. The index rejects swapped effect pointers, a drifted source pin and a pointer to the distribution checkpoint. |

## Observed outcomes

Both paths complete the same order group from the pinned `drawn` checkpoint.
The direct call returns `PAYOUT_NOT_DISTRIBUTED` and changes none of the public
view. Distribution in fixture order supports one unsent 9,700 KRW organizer
intent with zero applied amount. Both preserve the frozen 10,000 KRW face
and 6,000 KRW outstanding with zero repaid.
[Paired vector](../../reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json) · [Capital companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#payout-distribution-gate)

## Initial builder commands and results

Python tests and checkers used Python 3.12.15 with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. Inline fixture generation also added
`reference/credit_advance_f04` to `PYTHONPATH`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean worktree. Both refs resolved to the recorded base. |
| `sha256sum reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json` and inline `python3.12 -` rebuilding settlement and calling `CreditMachine.restore` | Parent pin, drawn settlement, complete credit snapshot and shared exposure all matched before fixture generation. |
| `python3.12 -m unittest discover -s reference/economics -t reference/economics -p test_allocation.py` | 10 passed. |
| `python3.12 -m unittest discover -s reference/economics -t reference/economics -p test_payouts.py` | 5 passed. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_payout_exposure.py` | 2 passed. |
| Inline `python3.12 -` using `_paired_replay` and `canonical`, then inline `python3.12 -` appending the derived pack to the index | Wrote the canonical vector and appended the two case entries and their observations. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_payout_distribution_gate.py` | 2 passed before and after the import-order fix, including the completion-only control. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | 48 passed. The total is 47 packs, 537 entries, 347 supplemental observations and 12 supporting entries. |
| Initial protocol workflow loop using `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite" -p 'test*.py'` | Settlement 225 passed. Booking, resale and admission 1,141 passed, including the existing synthetic loopback smoke test. F04 discovery exited 1 because a sibling `test_restore_fingerprint_equivalence.py` shadowed the F04 module. |
| Inline `python3.12 -` using `unittest.defaultTestLoader.discover` and `find_spec` after the import-order fix | Discovery found 412 F04 tests and resolved the fingerprint test from F04. |
| Rerun of the protocol loop from F04 using the same discovery command | F04 412, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99 passed. Together with the earlier passing suites, 2,570 reference tests passed. |
| `python3.12 scripts/check_openapi_contract.py` and `python3.12 scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 70 passed. |
| Inline `python3.12 -` running the **Stdlib offline document checks** step of `.github/workflows/protocol.yml` with Python 3.12 | All 68 executed commands passed, including doc discovery, CI discovery and checker wiring, settlement and credit evidence maps, and their self-tests. The standalone loopback host probe was omitted and its simulated self-test passed. |
| `python3.12 scripts/check_docs_index.py`, `python3.12 scripts/check_ci_test_discovery.py` and `python3.12 scripts/check_ci_checker_wiring.py` after the import-order fix | Passed. Docs discovery scanned 565 files and the workflow reaches all 62 F04 test modules. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and 7 tests passed. |
| `cargo +1.98.1 fmt --all -- --check` in `runtime/` | Passed. |
| `cargo +1.98.1 test -p kix-kernel --locked --offline`, `cargo +1.98.1 clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo +1.98.1 tree -p kix-kernel --edges normal --locked --offline`, `cargo +1.98.1 test --workspace --locked --offline`, and `cargo +1.98.1 clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All five exited 101 before compilation. Cargo could not resolve `duckdb` for `kix-analytics-audit` from the offline index. |
| Inline `python3.12 -` copying six local-only crate trees to a temporary worktree subdirectory and comparing each copy with `diff -qr` | All copies matched. The scratch manifest used the copied crates and their unchanged lockfile entries. |
| The same five Cargo commands in the scratch workspace, adding `--quiet` to tests | 139 kernel tests and 332 tests across the six local crates passed. The latter includes the kernel. Both Clippy invocations passed. The dependency tree listed only `kix-types` under `kix-kernel`. |
| `git hash-object` and `git rev-parse HEAD:<path>` on the locked kernel files, `git diff --exit-code HEAD` on protected paths, and before/after `find reference/v0.3-rc1 -type f -print0 \| LC_ALL=C sort -z \| xargs -0 -r sha256sum` with `cmp` | Both required kernel blobs matched. All 108 reference paths and digests matched the initial manifest and the tracked base. |
| `sha256sum` on `runtime/Cargo.lock`, the KTX kernel source and transition tests, and both payout vectors. `git hash-object` on the new vector. | Digests obtained. The vector SHA-256 and Git blob match both companion-index pins. |
| Inline `python3.12 -` comparing the old Capital index with `git show HEAD:<path>` and checking the exact changed-path set from `git status --porcelain=v1 -z --untracked-files=all`. `git diff --check` and `git rev-parse HEAD refs/remotes/origin/main`. | All previous index bytes match outside the appended pack. Exactly eight paths changed. Whitespace checks passed and both refs still equal the base. |

## Protected bytes and fixture pins

| Path | Identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | SHA-256 of the sorted 108-file manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| Parent payout-exposure vector | SHA-256 `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05` |
| Paired payout-distribution vector | SHA-256 `5ba6f454aaf7113d319d4ced0d97a769e57effc6c9d0f3424d262b367135943e`, Git blob `5e99d79e8888b9493053584cc6e65b63f46c8b7f` |

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_payout_distribution_gate_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_payout_distribution_gate.py`
- `validation/2026-12-06-plan-capital-payout-distribution-gate/README.md`

## Deviations and delivery gates

The supervisor's offline instruction supersedes the startup fetch. Main
freshness is limited to the supplied local tracking ref. The final task SHA
is pending the supervisor's fix commit. The merge and post-merge fields are
inapplicable to this worktree handoff.

The new replay now imports the captured settlement reader inside the replay.
The reader's module imports Economics, which prepends sibling reference paths
and caused an import collision when loaded early during full F04 discovery.
This fix affects test loading and preserves the checked-in vector bytes.

The offline registry gap limits Rust test and Clippy evidence to
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. The manifest shipped at
`reference/v0.3-rc1/results/manifest.sha256.json` is a historical 74-entry
snapshot. An initial inline `python3.12 -` checksum probe found seven
pre-existing differences. The byte check against the current base and the
new before/after 108-file manifests establish the preservation required here.

| Gate | Run ID | Status | Conclusion |
| --- | --- | --- | --- |
| A2 non-author review of the exact head | Pending | Pending | Pending |
| KTX kernel verification of the exact head | Pending | Pending | Pending |
| KIX protocol verification of the exact head | Pending | Pending | Pending |

The builder observed zero explicit contract violations and zero new
contract-undefined characterizations. This is source-informed Class B
evidence for synthetic, in-memory preparation. Its scope ends before
dispatch, provider facts, repayment or funds execution. Production operation,
durability, distributed fencing, bank exactly-once, chain finality and
legal compliance are outside that scope. Shared exposure is `NOT_BOUND`
with `repair=NONE`. Product priority and limits remain `UNDETERMINED`
with Astra. Legal responsibility remains `UNDETERMINED` with the User
and legal counsel. External `kix-capital` acceptance remains `UNVERIFIED`.

## PR fix round 1

The review fix starts from implementation commit
`d0e2f41e20c7d9315f0f688a5e071753eaceb29f`. The order view selects effects by
their bindings. An in-memory control stored `eff-1` through the payout desk
without registering a binding, then raised `PAYOUT_NOT_DISTRIBUTED`. The
original replay accepted the refusal and reported a null effect. The updated
replay rejected the same control because the Core effect snapshot contained
`eff-1` after the single preparation attempt. The checked-in vector still
matches the successful replay byte for byte.

The supervisor will commit the fix. The final SHA, independent review and
both exact-head CI results belong in the PR closure record.
