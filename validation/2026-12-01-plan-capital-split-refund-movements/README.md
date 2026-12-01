# Capital split refund movements

Task `plan-capital-split-refund-movements` uses the node specification and
design plan supplied in the builder request. The request cites planner run
`1796100186`. Its dependencies are `plan-capital-refund-effect-checkpoints`
and `plan-plan-local-payment-effect-desk`.

The starting branch was `agent/kix-plan-capital-split-refund-movements`.
The starting HEAD, cached `origin/main` and planner base each resolved to
`532ec3f6bb8a60f6743dcf302633e9572729c270`. The supervisor requires offline
work, so remote freshness is unverified. The supplied specification serves
as the task document for this node.

## Coverage and evidence

| Requirement | Existing coverage | New evidence |
| --- | --- | --- |
| Draw the two advances, request the full refund and record F03 mock acceptance | Sufficient. `CapitalRefundEffectCheckpointTests.test_refund_effect_checkpoints` covers these three checkpoints. | The split replay matches the three pinned `acceptance_first` checkpoints byte for byte. |
| Apply partial cash movements against cumulative success | Sufficient at the payment-effect layer. `SessionExecutionTests.test_partial_observations_stay_unknown_until_bounded` checks this progression. Partial at the composed layer. | The split replay checks literal F03 and effect amounts at each cut. Full status leaves 4,000 KRW applied and the effect `OUTCOME_UNKNOWN`. The 6,000 KRW movement brings it to `DONE`. |
| Retain F04 credit and shared exposure through both movements | Partial. The predecessor checks frozen credit through a single full movement. | Every checkpoint preserves the frozen claim, both advance views, eight journal entries, state digest and shared exposure. The two advances retain 6,000 and 4,000 KRW outstanding, each with zero repaid. |
| Refuse premature effect completion | Uncovered in this composition. | A detached checkpoint sets `state=DONE` and `appliedAmount=10000` at `status_10000`. The amount assertion rejects it while `fundsAmount` still records 4,000 KRW. |
| Discover and associate the new case and checkpoints | Uncovered for this pack. The predecessor exercises ordered discovery. | The index adds one case and seven ordered pointers. A detached control swaps the last two valid pointers and verifies rejection. |

From full F03 acceptance onward, refund face, accepted, outstanding and PG
adjustment outstanding are 10,000, 10,000, 0 and 10,000 KRW respectively.
F03 retains `external_return_closed=false` and 10,000 KRW of confirmed cash
throughout, including the final `DONE` effect checkpoint.
[Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-split-refund-movements)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_split_refund_movements_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_effect_checkpoints.py`
- `reference/credit_advance_f04/test_capital_split_refund_movements.py`
- `validation/2026-12-01-plan-capital-split-refund-movements/README.md`

## Commands and results

The Python checks ran from the repository root with `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. `python3` was 3.13.5 and `python3.12` was
3.12.15. Cargo and rustc were 1.98.1. Node was 24.22.1. Here
`f04=reference/credit_advance_f04`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git branch --show-current` | The initial worktree was clean and both refs matched the planner base. |
| Inline `python3 -` calling `_replay` and `_assert_checkpoint_semantics` before writing canonical JSON | The first attempt failed because the provisional receipt assertion expected partial success to set the full-amount `confirmed` flag. The corrected check treats both receipt flags as full-amount flags. The rerun wrote seven checkpoints. |
| Inline `python3 -` appending the family with index pin and association helpers | The existing index round-tripped byte for byte before the append. The new fixture SHA-256 is `5fcc038e3723778d1f043474d695c405a918a331c419790d7027df66cfd540bd`. Git blob is `355c0cf1757a8af93604f683820e26c1e53de913`. |
| `python3 -m unittest discover -s "$f04" -t "$f04" -p "test_capital_${name}.py"` for `split_refund_movements`, `refund_effect_checkpoints` and `companion_evidence_index` | 2, 3 and 32 tests passed. Both predecessor histories retained their canonical bytes. The index verifies 32 packs, 507 entries, 163 observations and 12 supporting entries. |
| `python3 -m unittest reference.payment_effects.test_payment_effect_session.SessionExecutionTests.test_partial_observations_stay_unknown_until_bounded` | 1 passed. |
| `python3 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight protocol workflow suites | All 2,504 passed. Settlement 225, booking/resale/admission 1,120, F04 367, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04"` and the standalone partial-observation regression under `python3.12` | All 367 F04 tests and the one payment-effect regression also passed on the workflow's Python version. |
| Inline `python3.12 -u -` executing the `Stdlib offline document checks` commands from `.github/workflows/protocol.yml` | All 68 selected checks passed, including the docs index, test discovery, settlement evidence and credit evidence checks and their self-tests. The standalone loopback probe was skipped and its self-test passed. |
| `python3.12 scripts/check_openapi_contract.py`, `python3.12 scripts/check_integration_gate_openapi.py` and `python3.12 scripts/check_sdk_client.py`, each plain and with `--self-test` | All six exited 0. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 34 passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all seven architecture tests passed. |
| `npm --offline --prefix sdk run conformance` and `npm --offline --prefix sdk run verify-compat` | 40 conformance tests passed and the compatibility manifest verified. |
| `python3.12 scripts/verify_commerce.py --report <temporary>/commerce.json` and `python3.12 scripts/verify_canonical.py --report <temporary>/canonical.json` | Both reported `PASS`. The temporary report directory was removed. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contains 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation. Offline workspace resolution could not find `duckdb` for `kix-analytics-audit`. |
| Inline `python3.12 -u -` with `diff -qr`, `cargo generate-lockfile --offline` and comparison of parsed lockfile entries | Verified six copied crate trees and their lock entries against the repository originals. The temporary workspace was cleaned up. |
| The same five Cargo commands in the temporary workspace, adding `--quiet` to both `cargo test` commands | 139 kernel tests and 332 workspace tests passed. Both Clippy checks passed. `cargo tree` showed `kix-types` as the sole normal kernel dependency. |
| `sha256sum Cargo.lock crates/kix-kernel/src/lib.rs crates/kix-kernel/tests/transitions.rs` in `runtime/` | Produced the three source digests requested by the KTX workflow. |
| `git hash-object`, `git rev-parse HEAD:<path>` for both kernel locks, and the sorted SHA-256 manifest over `reference/v0.3-rc1/` | Both blobs matched their pins at the start and matched the pins and HEAD after verification. The 108-file manifest matched before and after. |
| `git diff --check`, protected-path `git diff --exit-code HEAD`, `git status --short --untracked-files=all` and inline `python3.12 -B -` comparing the change list and original index | Six modified files and three new files matched this record and passed whitespace checks. The protected paths match HEAD. Removing the appended pack restores the original index bytes. Temporary verification directories were removed. |

## Protected bytes

| Path | Verified identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest for 108 files `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The supervisor's offline rule superseded `git fetch origin main`. The full
Rust workspace and hosted bootstrap, local-chain, Move and ZK steps remain
unverified in this session. The Rust fallback exercised byte-verified copies
of `kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`. The local cache lacks locked
dependencies for `kix-analytics-audit` and `kix-bcs1`. The broad discovery
run used Python 3.13.5. The touched F04 suite, payment-effect regression,
offline document block and supplemental checks also passed with Python 3.12.

The builder found zero explicit contract violations and zero new
contract-undefined characterizations. The evidence is source-informed
Class B and covers local, synthetic transitions. Live funds and provider
execution, durability, distributed fencing, chain finality, legal compliance
and production readiness remain outside its scope. External `kix-capital`
acceptance is `UNVERIFIED`. The mapping and refund component are `NOT_BOUND`
and `repair=NONE`. Product limits and repayment policy remain `UNDETERMINED`
with Astra. Legal responsibility remains `UNDETERMINED` with User/legal.

Implementation and final task commit SHAs are pending supervisor action.
Hosted KTX kernel and KIX protocol exact-head run IDs, statuses and
conclusions remain pending. A2 non-author review is a delivery gate. Merge
SHA and post-merge CI are inapplicable to this worktree delivery.
