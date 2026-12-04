# Builder validation for Capital frozen face after close

Task `plan-capital-frozen-face-after-close` uses the supervisor-supplied node
specification and design plan as the task document. The node has no issue or
standalone `docs/tasks/` file. The task branch and cached `origin/main` both
started at `71ee078692631109a7998fa38714367c79558e9c`. The supervisor required
offline work, so remote freshness remains unverified. The worktree is the
implementation under review and the delivery commit is pending.

## Coverage and findings

| Requirement | Prior coverage | New evidence |
| --- | --- | --- |
| Full repayment then close releases capacity | Partial. `CapitalTerminalCapacityVectorTests.test_repayment_close_capacity_arithmetic` covers release and reuse. | The early-offer checkpoint restores exactly. Repayment leaves zero outstanding and 15,000 KRW reserved. Close yields `CLOSED` and `RELEASED`, zero outstanding and reserved, and 100,000 KRW of frozen face and residual. |
| Original source supports a fresh settlement-bound draw after close | Uncovered at this checkpoint. `CapitalOfferDistributionCutTests.test_offer_distribution_cut` ends at the first draw. | One fresh accepted draw adds 15,000 KRW of outstanding and reserved exposure. The group has 30,000 KRW drawn, 15,000 KRW repaid and two advances on one claim. |
| Later source reaches approval and binding and draw is refused atomically | Partial. `ClassBCharacterizationTests.test_b_the_frozen_face_is_not_cleared_when_every_note_is_released` records CB-091 using a different local fixture. | Both machines restore independently from the same close. The later claim has 40,000 KRW outstanding to payees. Draw returns `FACE_SNAPSHOT_FROZEN`, leaves the advance `APPROVED` with null draw ID and preserves the full pre-draw snapshot and both journals. Exposure and reservation remain zero. |
| Reject swapped receipt references and publish results | Uncovered for this pair. The offer-cut and companion-index tests cover the earlier pair. | The focused test resolves both swapped references and rejects each against the accepted offer face. The index also rejects a swap after repinning detached bytes, and rejects journaled faces exchanged under the original references. |
| Policy and shared-exposure scope | Sufficient. F04 §7.12 and its observer tests cover the mapping, and §5.1 records the open revaluation decision. | The new snapshots preserve `NOT_BOUND`, `repair=NONE`, `authorizes_exposure=false` and an `UNDETERMINED` limit-recalculation term with a null decided value. |

[Terminal-capacity tests](../../reference/credit_advance_f04/test_capital_terminal_capacity_vectors.py) · [Offer cut tests](../../reference/credit_advance_f04/test_capital_offer_distribution_cut.py) · [CB-091](../../docs/status/CLASS_B_CHARACTERIZATION_INDEX.md) · [Focused replay](../../reference/credit_advance_f04/test_capital_frozen_face_after_close.py) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#frozen-face-after-close)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_frozen_face_after_close_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_frozen_face_after_close.py`
- `validation/2026-12-05-plan-capital-frozen-face-after-close/README.md`

## Local verification

Python was 3.12.15 and Rust was 1.98.1. `$credit` denotes
`reference/credit_advance_f04`. The five original Cargo test, Clippy and tree
commands ran in `runtime/`. Their substitutes ran in the temporary workspace.

| Command | Observed result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD origin/main`, `git branch --show-current` | Exit 0. Clean worktree on `agent/kix-plan-capital-frozen-face-after-close`. HEAD and cached `origin/main` matched. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` with `replay_close`, `replay_draw` and `canonical` | Exit 0. Captured the 90,185-byte canonical pack. The replay tests read the published bytes. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` with `_expected_associations` and `_pin` | Exit 0. Appended two result entries and eight observations. The index now has 42 families, 528 entries and 285 observations. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_frozen_face_after_close.py` | Exit 0. 2 passed on both runs. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_offer_distribution_cut.py` | Exit 0. 2 passed. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_terminal_capacity_vectors.py` | Exit 0. 10 passed. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p test_capital_companion_evidence_index.py` | Exit 0. 42 passed. |
| `python3.12 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | Exit 0. 225 passed. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit"` | Exit 0. 397 passed. |
| `python3.12 -B scripts/$check.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_settlement_evidence_map` and `check_credit_evidence_map` | All eight commands exited 0. CI discovery reaches 57 F04 test files. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Exit 0. Architecture and dependency gate passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | Exit 0. 7 passed. |
| `cargo fmt --all -- --check` | Exit 0 in `runtime/`. |
| `cargo test -p kix-kernel --locked --offline` | Exit 101 in `runtime/`. The offline registry index lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 101 in `runtime/` at the same resolution failure. |
| `cargo tree -p kix-kernel --edges normal --locked --offline` | Exit 101 in `runtime/` at the same resolution failure. |
| `cargo test --workspace --locked --offline` | Exit 101 in `runtime/` at the same resolution failure. |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | Exit 101 in `runtime/` at the same resolution failure. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. Cache held 16 of 378 locked registry archives. |
| Inline `CARGO_NET_OFFLINE=true python3.12 -B -u -` with `copytree`, `diff -qr`, `cargo generate-lockfile --offline` and `tomllib` | Exit 0. Six temporary crate copies matched their source bytes and all six package records matched `runtime/Cargo.lock`. The scratch workspace was removed after verification. |
| `cargo test -p kix-kernel --quiet --locked --offline` | Exit 0 in the temporary workspace. 139 passed. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 0 in the temporary workspace. |
| `cargo tree -p kix-kernel --edges normal --locked --offline` | Exit 0 in the temporary workspace. Sole normal dependency `kix-types`. |
| `cargo test --workspace --quiet --locked --offline` | Exit 0 in the temporary workspace. 332 passed across six crates. |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | Exit 0 in the temporary workspace. |
| Inline `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` with `git show HEAD:<index>`, `_pin` and `_resolve` | Exit 0. Removing the appended family recovered the original index bytes. Both new pins matched and all 13 distinct documented JSON pointers resolved. |
| `git hash-object --no-filters`, `git rev-parse HEAD:<path>`, `git diff --exit-code HEAD -- <protected paths>`, `git ls-files`, `sha256sum`, `cmp` | Exit 0. Both locked blobs, all 108 tracked `reference/v0.3-rc1/**` files and all three source artifacts matched their starting values. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -B -` checking whitespace and the path set | Exit 0. Exactly the eight listed paths changed. |

## Preservation

| Artifact | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108 tracked entries. SHA-256 of the sorted file digest manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `capital_offer_distribution_cut_vectors_v1.json` | SHA-256 `5fb44a042161ccc37428964b35f6491b221befbfaadd5e7adcc1c9c31c560516` |
| `capital_later_statement_v1.json` | SHA-256 `1d0e7e806258b3bdaca08da0d4486fcdaf119fdb41470ac48f4df4602821ae4b` |
| `capital_later_statement_vectors_v1.json` | SHA-256 `8d9949eec525ade2369437dde20f11f3aaa0a70b1d0a387af36bd64f33294317` |

The new fixture SHA-256 is
`ffdf846271f226ad754eacbb73894cf128a170ac3ebf75e64bf7c777e7091902` and its Git
blob is `492fce281a413d8d34ed518c71d27f6b5d5e2633`.

## Deviations and delivery gates

The offline Rust substitute covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
`kix-analytics-audit` and `kix-bcs1` remain unverified locally. Hosted dependency
bootstrap, Move, storage probes and ZK localnet are outside the local checks
for the changed paths.

The replay extends the existing Class B characterization CB-091 with literal
receipt provenance, journal restore and exposure evidence. It found no contract
violations or additional contract-undefined behavior. Revaluation remains
`UNDETERMINED` with Astra and external `kix-capital` acceptance remains
`UNVERIFIED`. The scope is source-informed synthetic in-memory replay. Real
funds, PG/bank/KYC, public endpoints, chain finality, production operation,
durability, distributed fencing and legal compliance were outside verification.

The supervisor owns the implementation and final task commit. A2 non-author
exact-head review and both hosted workflows, KTX kernel verification and KIX
protocol verification, are pending for that commit. Run IDs, statuses and
conclusions are unavailable. A merge SHA, merge-commit blob checks and post-merge
main CI are inapplicable to this worktree delivery.
