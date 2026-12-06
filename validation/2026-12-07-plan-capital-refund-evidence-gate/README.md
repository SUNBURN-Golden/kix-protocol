# Capital refund evidence gate

Task `plan-capital-refund-evidence-gate` uses the node specification and design
plan supplied in the builder request. It depends on
`plan-capital-discounted-line-refund` and cites planner run `1796582029`.
This node has no task issue or document under `docs/tasks/`.

The starting worktree was clean on `agent/kix-plan-capital-refund-evidence-gate`.
Its HEAD and cached `origin/main` both resolved to
`95184fc273ec2de75b6e9270f8c31ba9752eb609`.

## Existing coverage and new evidence

| Requirement | Prior coverage | Evidence added |
| --- | --- | --- |
| Five isolated omissions preserve settlement and refund state | Partial. `reference/economics/test_refunds.py::RefundTest.test_missing_evidence_refused` covers empty authorization. | `CapitalRefundEvidenceGateTests.test_refund_evidence_gate` removes each key from a complete authorization in a fresh session. Each call returns `REFUND_EVIDENCE_FIELDS` and preserves the canonical pre-call views. |
| Complete authorization binds a 4,375 KRW obligation | Sufficient baseline. `reference/credit_advance_f04/test_capital_discounted_line_refund.py::CapitalDiscountedLineRefundTests.test_discounted_line_refund` covers the discounted line with complete evidence. | The complete case reproduces that receipt and state. It binds `PARTIAL` with bearer `REQUESTER` and zero mock acceptance, and reserves 2,409 KRW on `leg-1` and 1,966 KRW on `leg-2`. |
| Frozen F04 snapshot and 6,000 KRW outstanding | Partial. The predecessor compares the draw and successful binding. | Both views in all six cases match the pinned draw snapshot, including the advance view, claim, journal and state digest. Open face remains 8,900 KRW and repaid exposure remains zero. |
| Index joins proposals, results and views | The companion index validates existing families. This comparison was uncovered. | `CapitalCompanionEvidenceIndexTests.test_complete_index` validates six new entries and 60 observations. |
| Refused claim substitution with refreshed hashes | Uncovered. | `CapitalCompanionEvidenceIndexTests.test_refused_claim_substitution` replaces only the post-refusal claim with the complete case's claim in memory. It refreshes both artifact pins and checks that the validator rejects the claim substitution. |

[Vector](../../reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-evidence-gate) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-evidence-gate)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_evidence_gate_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_discounted_line_refund.py`
- `reference/credit_advance_f04/test_capital_refund_evidence_gate.py`
- `validation/2026-12-07-plan-capital-refund-evidence-gate/README.md`

## Commands and results

Python checks used Python 3.12.15, `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. The generator commands also put
`reference/credit_advance_f04` on `PYTHONPATH`. The table uses
`f=reference/credit_advance_f04` and `e=reference/economics`.
Cargo used toolchain 1.98.1 and offline dependency resolution.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse refs/remotes/origin/main HEAD` and `git branch --show-current` | The starting worktree was clean on the requested branch. Both refs matched the plan base. |
| `git hash-object` on the two kernel locks and `find reference/v0.3-rc1 -type f -print0 \| sort -z \| xargs -0 sha256sum` | Both kernel blobs matched the required IDs. The saved SHA-256 manifest contained 108 files and matched the plan's manifest digest. |
| Inline `python3.12 -` with `_replay` and `canonical` | Generated the six-case vector. All five omissions returned the expected error with zero refund face and no reservations. The complete case bound 4,375 KRW with the expected reservations. Every case showed 6,000 KRW outstanding. |
| `python3.12 -m unittest discover -s "$f" -t "$f" -p test_capital_refund_evidence_gate.py` | 1 test passed for all six cases. |
| `python3.12 -m unittest discover -s "$e" -t "$e" -p test_refunds.py` | 10 passed. |
| Inline `python3.12 -` with `_expected_associations` and `_pin` | Appended the new family with six entries and 60 observations. |
| `python3.12 -m unittest discover -s "$f" -t "$f" -p test_capital_companion_evidence_index.py` | 51 passed, including the refreshed-pin claim substitution. The index resolves 50 families, 547 entries, 447 observations and 12 supporting entries. |
| `python3.12 -m unittest discover -s "$f" -t "$f" -p test_capital_discounted_line_refund.py` | 2 passed. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03`, `booking_resale_admission`, `credit_advance_f04`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | All 2,579 passed. Suite counts in command order were 225, 1,143, 419, 182, 397, 86, 28 and 99. |
| `python3.12 scripts/$check.py` and `python3.12 scripts/$check.py --self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_credit_evidence_map`, `check_settlement_evidence_map`, `check_openapi_contract`, `check_integration_gate_openapi` and `check_class_b_index` | All 14 invocations passed. CI discovery reaches all 65 F04 test files. |
| `python3.12 scripts/verify_commerce.py --report /tmp/kix-capital-refund-evidence-gate-commerce.json` | `PASS`, `CALCULATION_ONLY`, zero external calls. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 73 passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | The architecture gate and all 7 tests passed. |
| Inline `python3.12 -` with `git show HEAD:<index>`, `git diff HEAD --name-only` and `git ls-files --others --exclude-standard` | Removing the added family restored the original index bytes. Exactly nine paths changed and new-file whitespace checks passed. |
| Inline `python3.12 -` with `_resolve` on the new Markdown case table | All 24 pointers resolve to their own proposal, result and views. |
| `sha256sum` on the three source fixtures and the new vector, and `git hash-object --no-filters` on the vector | All three source pins matched. The vector SHA-256 is `5d92f78fddc89fff9c75fb8332e4302baadd6e29ea33a3e1f0927d5ebddfa84d` and its Git blob is `156e8483a42866ca73a119d4510c76ba9877724f`. |
| `cargo fmt --all -- --check` and `cargo metadata --locked --offline --format-version 1 --no-deps` in `runtime/` | Both passed. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | All five exited 101 before compilation. The offline resolver could not locate `duckdb` for `kix-analytics-audit`. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contains 16 of 378 locked registry archives. |
| Inline `python3.12 -` with `diff -qr` in a temporary workspace | All six crate trees matched the original bytes. The temporary workspace retained their package entries from `runtime/Cargo.lock`. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | All 139 kernel tests and Clippy passed. The normal dependency tree contains only `kix-types` under the kernel. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | All 332 tests and workspace Clippy passed. |
| `git hash-object --no-filters` and `git rev-parse HEAD:<path>` for both locks, then regenerated archive manifest and `cmp` | Both locked blobs matched the required IDs on disk and in HEAD. All 108 archived files matched the starting manifest. |
| `git diff HEAD --exit-code` for protected paths and source fixtures, `git diff --check`, `git rev-parse refs/remotes/origin/main HEAD` and `git status --short --untracked-files=all` | Protected-path and whitespace checks passed. The final worktree contains the nine planned paths on the recorded base. |

## Protected bytes

| Path | Before and after identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108-file sorted SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The supervisor's no-network rule superseded the startup fetch. The cached
`origin/main` and branch HEAD matched the supplied base. Remote freshness
remains unverified. The local validation used Python 3.12 to match the protocol
workflow.

The Rust fallback covered byte-matched copies of `kix-types`,
`kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and
`kix-delegated-exec`. Full workspace testing and Clippy remain pending for
`kix-analytics-audit` and `kix-bcs1` until their offline dependencies are available.

The replay found no explicit contract violation. The individual omission
results characterize the existing local economics evidence gate. This
source-informed Class B record ends at synthetic binding. External provider
acceptance, money movement, distribution, repayment, durability and production
execution are outside the replay. External Capital acceptance remains
`UNVERIFIED`. Refund–credit netting, limit recalculation and product terms
remain `UNDETERMINED` with Astra. Legal debtor identity remains
`UNDETERMINED` with the User and legal counsel.

The implementation is an uncommitted worktree handoff. Implementation and
final task commit SHAs are pending the supervisor's commit. A2 non-author
review is pending.

| Hosted verification | Run ID | Status | Conclusion |
| --- | --- | --- | --- |
| KTX kernel verification on the final task head | Pending | Pending | Pending |
| KIX protocol verification on the final task head | Pending | Pending | Pending |

The merge commit and post-merge verification are inapplicable to this handoff.
