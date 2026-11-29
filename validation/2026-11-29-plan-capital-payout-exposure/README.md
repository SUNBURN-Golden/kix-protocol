# Builder evidence for plan-capital-payout-exposure

The task input is the supervisor-supplied node specification and design for
planner run `1795940984`. The node has no GitHub issue or repository task document.
The worktree branch is `agent/kix-plan-capital-payout-exposure`. Its initial
HEAD and cached `origin/main` both resolved to
`0c8dfbddaa4ebbc931c2cc83ff4dbafb8ec1ee57`, with zero local base delta.
The supervisor rule prohibits fetching, so remote freshness is unverified.
The planner's earlier snapshot `20b1af05f6b0a99d1c797f4b75329c10624de585`
is four commits behind this supplied base. The Economics and F04 paths and
the machine-readable Capital index have identical bytes across that delta.

## Existing coverage and the new evidence

| Requirement | Prior coverage | Evidence added |
| --- | --- | --- |
| Allocation-bound payout, local intent and STATUS-first completion | Sufficient for the standalone path in `reference/economics/test_payouts.py::PayoutLifecycleTest` | Both composed replays share the same setup through the one send intent. The prepared allocation is the organizer's. |
| FUNDS-first completion | Partial. `reference/payment_effects/test_payment_effect_session.py::SessionExecutionTests.test_payout_funds_before_status` uses a separate fixture. | Both orders on the same primary settlement require both observations, with zero applied after the first and 9,700 KRW after the second. |
| Settlement obligations, frozen claim and shared exposure | Partial. `test_economics_credit_consumer_vectors.py::EconomicsCreditConsumerTests.test_public_snapshot_bytes_and_pins` covers distribution and refund histories, and `test_shared_exposure_contract.py::SharedExposureContractTests.test_all_scenarios_replay_to_expected` covers observer arithmetic. | Seven checkpoints per order independently check the settlement obligations, four-entry F04 journal, frozen credit and one-advance observer arithmetic. |
| Payout mistakenly booked as repayment | Uncovered for payouts. The existing refund-versus-repayment replay concerns cancellation acceptance. | A valid 6,000 KRW mock repayment on a restored copy makes the same frozen-credit assertion reject the altered journal and exposure. |
| Checkpoint discovery | Partial. The Capital index validates existing pack pins and associations. | Both case results and all 14 checkpoints resolve. Crossed resolvable pointers and rehashed reordered checkpoints fail validation. |

Both orders resolve the payout at the second observation. Settlement
distribution settles the fixture obligations of 9,700 KRW to the organizer and
300 KRW to the platform before the send. F04 stays at 6,000 KRW drawn and
outstanding with zero repaid. Open face, reserved capacity and residual
capacity remain 10,000, 6,000 and 4,000 KRW.

## Commands and results

Python checks used `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1` and Python
3.12.15 from the repository root. Rust checks used Cargo and rustc 1.98.1.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD origin/main`, `git rev-list --left-right --count 20b1af05f6b0a99d1c797f4b75329c10624de585...HEAD` and `git diff --exit-code` on the planner-to-HEAD source and index paths | Initial worktree clean. Both supplied-base refs matched. Planner delta was 0/4, with byte-identical Economics and F04 source paths and Capital JSON index. |
| `python3.12 -m unittest discover -s reference/economics -t reference/economics -p test_payouts.py` | 5 tests passed. |
| `python3.12 -m unittest discover -s reference/payment_effects -t reference/payment_effects -p test_payment_effect_session.py` | 15 tests passed. |
| Inline `python3.12 -` using `_inputs`, `_replay` and `canonical` from the payout replay | Wrote the two canonical case results. Subsequent tests read and verify the fixture. |
| `python3.12 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_payout_exposure.py` | 2 tests passed, including the false-repayment control. |
| Same F04 discovery command with `-p test_capital_companion_evidence_index.py` | 25 tests passed, including crossed pointers and rehashed checkpoint ordering. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite" --quiet` for the protocol workflow's eight suites | 2,477 passed. Settlement 225, booking/resale/admission 1,113, F04 347, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. |
| Inline `python3.12 -` reading the **Stdlib offline document checks** commands from `.github/workflows/protocol.yml` and executing each with Python 3.12 except the plain loopback host probe | 68 passed, including `scripts/check_docs_index.py`, `scripts/check_ci_test_discovery.py` and `scripts/check_credit_evidence_map.py` plain and with `--self-test`. |
| `python3.12 scripts/check_openapi_contract.py` and `python3.12 scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 22 tests passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and 7 tests passed. |
| Inline `python3.12 -` comparing the updated Capital JSON with `git show HEAD:docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json` | The previous index bytes match outside the appended pack. Inventory is 25 packs, 488 entries, 146 supplemental observations and 12 supporting entries. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. Present archives 16 of 378. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation. Workspace resolution could not find `duckdb` for `kix-analytics-audit` offline. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Passed. Captured the three KTX source digests. |
| Inline `python3.12 -` with `TemporaryDirectory`, a manifest restricted to six local-only crates, their original lockfile entries and `diff -qr` for each crate | All six copied crate trees matched byte for byte. The scratch workspace was removed after verification. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the scratch workspace | 139 tests passed, Clippy passed and `kix-types` was the only normal dependency of `kix-kernel`. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the scratch workspace | 332 tests passed and Clippy passed across the six local-only crates. The workspace count includes the kernel tests. |
| `python3.12 scripts/check_docs_index.py`, `python3.12 scripts/check_ci_test_discovery.py` and `python3.12 scripts/check_credit_evidence_map.py` | All passed. Docs scanned 496 files and discovery reached all 40 F04 test files. |
| `git hash-object` on both locked files before and after, and `git rev-parse HEAD:<path>` for both | All values matched the required blobs. |
| `find reference/v0.3-rc1 -type f -print0 \| LC_ALL=C sort -z \| xargs -0 -r sha256sum` before and after, then `cmp` and `sha256sum` on the two manifests | Same 108 paths and hashes before and after. |
| `sha256sum` on the three source files and the new vector, and `git hash-object` on the vector | All four SHA-256 pins and the vector Git blob matched. |
| `git diff --check`, `git diff --exit-code HEAD` on the protected paths, `git status --short --untracked-files=all` and inline `python3.12 -` comparing tracked and untracked paths against the changed-path list | Passed. Exactly eight changed paths and both refs still point to the supplied base. |

## Protected bytes and fixture pins

| Path | Identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted 108-file SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json` | SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `reference/economics/test_payouts.py` | SHA-256 `b85843bf113a934be8ef69a0f88b5f646668552f5b3658a228752f1ea3061e10` |
| `reference/economics/support.py` | SHA-256 `f65319deba81ed5b5216b6995d18547448e0762369142ea449a3e84205ec4c69` |
| `reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json` | SHA-256 `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05`, Git blob `f210fea518c779cc5457862856f3466aef57ac26` |

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_payout_exposure_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_payout_exposure.py`
- `validation/2026-11-29-plan-capital-payout-exposure/README.md`

## Deviations, scope and review gates

The supervisor's offline rule superseded the startup fetch. The workflow's
plain loopback host probe was skipped and its simulated self-test passed.
The prescribed booking/resale/admission suite ran its existing synthetic
local loopback test. Full Cargo verification was blocked by missing offline
registry dependencies. The scratch checks ran
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec` with their original source bytes.

The builder observed zero explicit contract violations and zero new
contract-undefined characterizations. This is source-informed Class B evidence
for an in-memory mock settlement, payout and credit advance. It addresses
fixture behavior. Live providers, funds execution, durability, distributed
fencing, chain finality, regulatory compliance and production readiness are
outside the evidence scope.

External `kix-capital` acceptance remains `UNVERIFIED`. Product limits remain
`UNDETERMINED` with Astra and legal responsibility remains `UNDETERMINED`
with the User and legal counsel. The supervisor owns the implementation and
final task commits. A2 non-author review and the exact-head KTX and KIX run
IDs, statuses and conclusions remain pending. The merge SHA and post-merge CI
fields are inapplicable to this worktree delivery.
