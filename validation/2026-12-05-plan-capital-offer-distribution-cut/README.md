# Capital offer distribution cut validation

Node `plan-capital-offer-distribution-cut` uses the specification and design
supplied by the supervisor from planner run `1796392716`. The planner log was
absent locally. The task has no issue or `docs/tasks/` document. The clean
worktree on `agent/kix-plan-capital-offer-distribution-cut` started at
`95d3f5a0fa1e99edbf045da68ab1530f65b5d24b`, which also matched the cached
`origin/main` and the stated base. The supervisor's no-network rule superseded
the startup fetch. Remote freshness is unverified.

## Existing coverage and added evidence

| Acceptance | Existing coverage | Added evidence |
| --- | --- | --- |
| Shared settlement journal and 40,000 KRW in payee obligations | Partial. L1 `test_complete_history_vectors` and `test_checkpoint_arithmetic` cover the original distribution, and distribution-receipt replay distinguishes historical effects from new allocations. | Both branches reproduce the first four L1 receipts and full `dist-1` receipt. Their final five-entry journal bytes match each other and the pinned L1 distribution checkpoint. Payee outstanding is 35,000 KRW organizer and 5,000 KRW platform. |
| Same draw, different frozen faces | Partial. L1 `test_frozen_credit_and_observers` checks the early face and draws earlier in the history. | Each branch draws 15,000 KRW after the five settlement journal entries. Both have 15,000 KRW outstanding and zero repaid. The early and late offers yield faces of 100,000 and 40,000 KRW and residuals of 85,000 and 25,000 KRW. |
| Variance and shared exposure observer scope | Sufficient for the formulas and diagnostic scope in `test_formula_and_sign_convention`, `test_aggregation_formulas_over_exposed_values_only` and the observer mapping tests. | Applied to the two cuts. The replays independently derive −60,000 and zero KRW variance and check the group capacity values and fail-closed `NOT_BOUND` observer scope. |
| Match the offer face to its source and reject a swap | Uncovered for this pair. | `test_offer_distribution_cut` compares the pinned full receipts and the canonical bytes of the receipt claim, live offer input and journaled face. `test_swapped_source_receipts` exchanges the two resolvable pointers and rejects the mismatch for both cases. |
| Discover the pack from the Capital index | Partial. `test_complete_index` covers the existing shape and pins. | The new family includes two results, two receipt references and ten final observations. The index rejects detached crossed references and faces even with updated artifact digests. |

[L1 replay](../../reference/credit_advance_f04/test_capital_later_statement_vectors.py) · [Distribution receipt replay](../../reference/credit_advance_f04/test_capital_distribution_receipt_replay.py) · [Variance contract tests](../../reference/credit_advance_f04/test_settlement_variance_contract.py) · [Shared exposure contract tests](../../reference/credit_advance_f04/test_shared_exposure_contract.py) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#offer-distribution-cut)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_offer_distribution_cut_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_offer_distribution_cut.py`
- `validation/2026-12-05-plan-capital-offer-distribution-cut/README.md`

## Local verification

Commands ran from the repository root with Python 3.12.15 and Rust 1.98.1.
`$credit` denotes `reference/credit_advance_f04`. `$copied_manifest` denotes
the temporary workspace manifest under `.local/`.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD refs/remotes/origin/main` | Clean worktree at the stated base. Both refs matched. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using the pinned L1 replay and `canonical` | Generated a 44,154-byte canonical pack with both full offer and draw receipts. |
| `PYTHONPATH=reference/credit_advance_f04 python3.12 -B -` using `_expected_associations` and `_pin` | Appended two result entries and ten observations to the machine index. |
| `python3.12 -B -m unittest discover -s "$credit" -t "$credit" -p "test_$suite.py"` | All six focused suites passed. `capital_offer_distribution_cut` 2, `capital_later_statement_vectors` 4, `capital_distribution_receipt_replay` 2, `settlement_variance_contract` 15, `shared_exposure_contract` 19, `capital_companion_evidence_index` 41. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | `settlement_f01_f03` 225 passed, `credit_advance_f04` 394 passed. Settlement discovery was rerun to capture its count after a tool wait lost part of the combined output. |
| `python3.12 -B "scripts/$check.py"` and the same with `--self-test` | All eight runs passed for `check_docs_index`, `check_ci_test_discovery`, `check_settlement_evidence_map` and `check_credit_evidence_map`. Discovery reaches all 56 F04 test files. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and all 7 architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked --offline` | Exit 101 before compilation. The offline registry index lacks `duckdb`, required by workspace member `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked --offline -- -D warnings` | Exit 101, same dependency resolution failure. |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | Exit 101, same dependency resolution failure. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --locked --offline` | Exit 101, same dependency resolution failure. |
| `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --locked --offline -- -D warnings` | Exit 101, same dependency resolution failure. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contains 16 of 378 locked registry archives. |
| `CARGO_NET_OFFLINE=true python3.12 -B -u -` using `copytree`, `diff -qr`, `cargo generate-lockfile --offline` and `tomllib` | Verified six complete crate source copies and all corresponding lock records against `runtime/Cargo.lock`. The temporary workspace was removed after verification. |
| `cargo test --manifest-path "$copied_manifest" -p kix-kernel --quiet --locked --offline` | 139 passed. |
| `cargo clippy --manifest-path "$copied_manifest" -p kix-kernel --all-targets --locked --offline -- -D warnings` | Passed. |
| `cargo tree --manifest-path "$copied_manifest" -p kix-kernel --edges normal --locked --offline` | Passed. The sole normal dependency was `kix-types`. |
| `cargo test --manifest-path "$copied_manifest" --workspace --quiet --locked --offline` | 332 passed across six crates. |
| `cargo clippy --manifest-path "$copied_manifest" --workspace --all-targets --locked --offline -- -D warnings` | Passed. |
| Inline `python3.12 -B -` with `git show HEAD:<index>`, `_pin`, `validate_index` and `_resolve` | Prior index bytes matched after removing the appended record. Both artifact pins matched, and all six Markdown JSON-pointer links agreed with the index and resolved. |
| `git hash-object --no-filters`, `git rev-parse HEAD:<path>`, `git diff --exit-code HEAD -- <protected paths>` and `git ls-files -z` piped through `xargs -0 sha256sum` and `sha256sum` | Both locked blobs and the archive and fixture manifest matched their starting values. Protected-path diff passed. |
| `git diff --check`, `git status --short --untracked-files=all` and inline `python3.12 -B -` checking new-file whitespace and the changed-path set | Passed. Exactly the eight listed paths changed. |

## Preservation and scope

| Path | Verified before and after |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**`, both L1 files and the distribution-replay pack | Combined SHA-256 manifest digest `f677685ef8be22b090b44030b546b35c635bd2b410e773acb509eb238534afe1` |

The new pack has SHA-256
`5fb44a042161ccc37428964b35f6491b221befbfaadd5e7adcc1c9c31c560516` and
Git blob `ea35eb92f144f3376eca5b7a75d34f2eab3ce5d9`.

The offline Rust substitute covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
Tests and Clippy for `kix-analytics-audit` and `kix-bcs1` remain unverified.
The hosted workflow's dependency bootstrap, Move, storage probes and ZK
localnet are outside the local checks for the touched paths.

The replay matches the existing F01–F04 contracts. It surfaced zero contract
violations or undefined behaviors. Scope is source-informed Class B evidence
from synthetic machines in memory. Real funds, PG/bank/KYC, public endpoints,
chain finality, durability, distributed fencing, production execution and legal
compliance are outside this evidence. Product waterfall, limits, tolerance and
recalculation remain `UNDETERMINED` with Astra. Legal responsibility remains
`UNDETERMINED` with the User and legal counsel. External Capital acceptance
remains `UNVERIFIED`.

The implementation is in the builder worktree. The supervisor owns the
delivery commit. Implementation and final task commit SHAs, A2 non-author
exact-head review, and KTX kernel and KIX protocol run IDs, statuses and
conclusions are pending. Merge SHA and post-merge CI are inapplicable.
