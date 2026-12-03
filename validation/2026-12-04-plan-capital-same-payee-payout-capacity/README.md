# Capital same-payee payout capacity builder evidence

Task `plan-capital-same-payee-payout-capacity` uses the node specification
and design supplied by the supervisor from planner run `1796295868`. The
supplied task has no GitHub issue or `docs/tasks/` file. The task branch is
`agent/kix-plan-capital-same-payee-payout-capacity`. Its starting HEAD and
cached `origin/main` were both `59c23dab9f660653a7ad9ad0a962bddb70bd1e14`,
matching the design base. The supervisor's offline restriction supersedes
the startup fetch. Commit, publication, A2 review and hosted CI belong to
the supervisor's delivery process.

## Coverage and acceptance

| Requirement | Existing coverage | Evidence added |
| --- | --- | --- |
| Prepare within the organizer allocation | Partial. `reference/economics/test_allocation.py::PayoutCapTest.test_partial_payouts_accumulate_to_face` covers two prepares. | Fresh replay leaves `eff-1` UNKNOWN and prepares 3,700 KRW on the same allocation as `eff-2`. The effects have distinct idempotency keys. The organizer has two bindings and 9,700 KRW prepared. |
| Refuse a request one KRW over the remainder | Partial. `reference/economics/test_allocation.py::PayoutCapTest.test_payout_exceeds_distributed_refused` covers a single oversized request. | The independent 3,701 KRW request returns `PAYOUT_EXCEEDS_DISTRIBUTED` with equal before and after snapshots and identical underlying Core effects. The Core comparison also detects an orphan without a binding. |
| Preserve the UNKNOWN effect and frozen F04 state | Sufficient for the original lifecycle in `reference/credit_advance_f04/test_capital_payout_exposure.py::CapitalPayoutExposureTests.test_payout_exposure`. Partial for this composition. `reference/economics/test_payouts.py::PayoutLifecycleTest.test_send_is_stored_local_intent_not_transmission` checks the intent transition. | Both histories match the pinned parent through `completed`. After the send and the second request, the first effect stays UNKNOWN and the frozen claim, four-entry F04 journal, state digest and shared exposure remain equal to the original credit evidence. F04 retains its 10,000 KRW face, 6,000 KRW outstanding, zero repaid and 4,000 KRW unreserved residual. |
| Detect false release of payout capacity | Uncovered. | A detached control credits back the 6,000 KRW UNKNOWN reservation, yielding a false 9,700 KRW remainder. The resulting prediction that 3,701 KRW prepares fails the semantic check against the replayed refusal before fixture byte comparison. |
| Resolve each Capital request, outcome and credit snapshot | Uncovered for this family. | The index resolves two requests, two outcomes and eight observations. Crossing either pair of request or result pointers fails association validation even though both pointers resolve. |

The existing public API returned the required boundary and no contract
violation or contract-undefined behavior surfaced in these histories.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_same_payee_payout_capacity_vectors_v1.json) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#same-payee-payout-capacity)

## Changed paths

- `reference/credit_advance_f04/fixtures/capital_same_payee_payout_capacity_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_same_payee_payout_capacity.py`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `docs/README.md`
- `validation/2026-12-04-plan-capital-same-payee-payout-capacity/README.md`

## Protected bytes and artifact pins

| Path or artifact | Observed identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest of 108 files, manifest SHA-256 `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| Parent `capital_payout_exposure_vectors_v1.json` | SHA-256 `72ed3a2d982684dc76f6dfba69b9d6008a9f0c15f4d643550a4665664f650b05` |
| New `capital_same_payee_payout_capacity_vectors_v1.json` | SHA-256 `e98c454b834c44d403195a380b114dbbbdc08c8ef0b7cb1c9c63b38a3a6c97fb`, Git blob `cab322330b40e8453f4484294bb0205fc2c90596` |

Both locked blobs and the archive manifest matched before and after the
work. The parent fixture matched HEAD. Removing the last family reproduced
the previous JSON index byte for byte, including its qualification fields
and supporting entries.

## Commands and results

Test discovery used `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. Narrow
tests used `python3` (3.13.5). The full touched suites and document checks
used `python3.12` (3.12.15), matching the workflow's minor version. `e` is
`reference/economics` and `f` is `reference/credit_advance_f04`. Cargo
1.98.1 ran with `CARGO_NET_OFFLINE=true`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main`, `git branch --show-current` | Clean starting worktree, expected branch and matching cached base SHA. |
| `ls -ld /workspace/kix-run/logs/planner_1796295868` and `rg --files /workspace/kix-run/logs` filtered to the same run | Planner log unavailable locally. Used the supplied specification. |
| Inline `python3 -` using `_replay` and `canonical`, then `sha256sum` and `git hash-object` on the new fixture | Captured both requests and actual outcomes. Computed both pins. |
| Inline `python3 -` appending the two entries and eight observation pointers | Index inventory reached 38 families, 519 entries and 239 supplemental observations. |
| `python3 -m unittest discover -s "$e" -t "$e" -p "$t" -v` for `test_payouts.py` and `test_allocation.py` | Passed 5 and 10 tests, respectively. |
| `python3 -m unittest discover -s "$f" -t "$f" -p "$t" -v` for `test_capital_same_payee_payout_capacity.py`, `test_capital_payout_exposure.py` and `test_capital_companion_evidence_index.py` | Passed 2, 2 and 38 tests, respectively. Both detached controls rejected the false predictions or associations. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `economics` and `credit_advance_f04` | Passed 99 Economics and 385 F04 tests. |
| `python3.12 scripts/check_docs_index.py` and `--self-test` | Both passed. Scanned 537 files. |
| `python3.12 scripts/check_credit_evidence_map.py` and `--self-test` | Both passed. Validated 24 rows and 134 citations. |
| `python3.12 scripts/check_ci_test_discovery.py` and `--self-test` | Both passed. Found 53 F04 test files and 12 Economics test files wired into CI. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all 7 tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline`, `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | All exited 101 during workspace resolution. The offline index lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Both exited 101 for the same missing dependency. |
| Inline `python3.12 -` using `TemporaryDirectory`, `shutil.copytree`, `diff -qr` and the original lock entries | Prepared byte-matched copies of `kix-delegated-exec`, `kix-feature-ir`, `kix-feature-semantics`, `kix-kernel`, `kix-kernel-v5` and `kix-types`. The scratch workspace excluded `kix-analytics-audit` and `kix-bcs1` and was removed after the checks. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the scratch workspace | Passed 139 kernel tests and kernel Clippy. The tree showed `kix-types` as the kernel's sole normal dependency. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the scratch workspace | Passed 332 tests and Clippy across the six scratch crates. |
| `git hash-object` and `git rev-parse HEAD:<path>` on both locked files, sorted `sha256sum` of the archive files and `cmp` of the manifests | Both locked blob IDs and the complete 108-file manifest matched. |
| `git diff --exit-code HEAD -- runtime reference/v0.3-rc1 .aiops docs/tasks .github docs/contracts reference/economics` and `git ls-files --others --exclude-standard` over the same paths | No tracked differences or untracked additions on those paths. |
| Inline `python3.12 -` with `git show`, `git hash-object` and `hashlib.sha256` | Verified parent fixture bytes, both new index pins and the append-only index change. |
| `git diff --check`, inline `python3.12 -` checking whitespace in untracked files, `git status --short --branch --untracked-files=all` and `git rev-parse HEAD refs/remotes/origin/main` | Whitespace checks passed. The worktree contained the eight listed paths and HEAD matched the starting base. |

## Deviations and delivery gates

The supplied workspace used a cached `origin/main` reference. The local
Rust subset supplies test and lint evidence for six crates. The full Rust
workspace remains a verification gap because the offline `duckdb`
dependency is unavailable. Local checks cover the changed reference and
docs paths. Hosted KTX kernel verification and KIX protocol verification
have no run IDs, statuses or conclusions for the uncommitted delivery.
Implementation, final task and merge commit SHAs are pending. A2 non-author
review and exact-head checks remain delivery gates.

The fixture is source-informed Class B in-memory evidence. Product limits
remain `UNDETERMINED` with Astra, legal responsibility remains
`UNDETERMINED` with the User and legal counsel, and `kix-capital` acceptance
remains `UNVERIFIED`. Real funds, provider calls, public endpoints, Sui
testnet or mainnet, production runtime, durability, distributed fencing,
chain finality and legal compliance are outside the checked scope.
