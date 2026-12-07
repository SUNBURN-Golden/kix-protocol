# Capital refund movement overage

Task `plan-capital-refund-movement-overage` uses the node specification and
design plan supplied in the builder request as its task document. The node
comes from planner run `1796609282`, has no task issue, and depends on
`plan-capital-refund-movement-identity`.

The starting branch was `agent/kix-plan-capital-refund-movement-overage`.
Starting HEAD, cached `origin/main` and the planner base all resolve to
`95abc4077bfec35a4bf9de5b9b24e9f6a6ca7233`. Remote freshness remains
unverified under the supervisor's offline rule.

## Coverage and evidence

| Requirement | Existing coverage | Added evidence |
| --- | --- | --- |
| Common history and exact remainder | Sufficient. `CapitalRefundMovementIdentityTests.test_refund_movement_identity` proves the fresh 5,000 KRW movement completes the synthetic refund. | Both five-checkpoint prefixes and the exact branch's final checkpoint match the pinned `distinct_movement` history byte for byte. |
| Refuse a second movement above the remainder | Partial. `SessionExecutionTests.test_partial_observations_stay_unknown_until_bounded` submits excess funds after completion. | A single 5,001 KRW report returns `SECOND_FUNDS_MOVEMENT_REQUIRES_REVIEW` while the refund is still partial. The live post-refusal effect matches `funds_first`, with 5,000 KRW observed and applied in `OUTCOME_UNKNOWN`. |
| Preserve F03, frozen F04 and shared exposure on refusal | Uncovered for a refused movement before completion. | F03 retains 10,000 KRW accepted, zero refund outstanding and `external_return_closed=false`. Both advances retain 6,000 and 4,000 KRW outstanding with zero repaid. Shared exposure counts their claim once. |
| Detect booking of the refused 5,001 KRW | Uncovered for this branch. | The control keeps the refusal and sets both amounts to 10,001 KRW in a detached snapshot. The `funds_over` amount assertion rejects it. |
| Discover each result by case and movement | Uncovered for this family. The companion tests already validate ordered movement references. | Two entries and 22 observations link both final outcomes and their snapshots. The control rejects crossed F03, F04 and shared-exposure pointers even when their values match. |

[Vector pack](../../reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json) · [Field guide](../../docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md#capital-refund-movement-overage) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#refund-movement-overage)

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_refund_movement_overage_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_refund_effect_checkpoints.py`
- `reference/credit_advance_f04/test_capital_refund_movement_overage.py`
- `validation/2026-12-07-plan-capital-refund-movement-overage/README.md`

## Commands and results

Python checks used Python 3.12.15 from the repository root with `PYTHONPATH=.`
and `PYTHONDONTWRITEBYTECODE=1` for discovery. `f04` below means
`reference/credit_advance_f04`. Cargo and rustc were 1.98.1.

| Command | Actual result |
| --- | --- |
| `git status --short --branch`, `git rev-parse origin/main HEAD`, `git status --porcelain=v1` and `git log -1 --format='%H %s'` | Clean start on the expected branch. Cached `origin/main` and HEAD matched the planner base. |
| `sha256sum reference/credit_advance_f04/fixtures/capital_refund_movement_identity_vectors_v1.json` | Matched the predecessor pin `41eb8250950bd3dd93f198db6ca60653feff6da46777c5358a46c02fcb188144`. |
| Inline `PYTHONPATH=.:reference/credit_advance_f04 PYTHONDONTWRITEBYTECODE=1 python3.12 -` verifying source pins, calling `_replay` and `_assert_checkpoint_semantics`, comparing the pinned history and writing `canonical` bytes | Both branches matched the literal assertions. `sha256sum` and `git hash-object --no-filters` confirmed SHA-256 `5d40d2f3de520e2b2d7ea18bbfaaf7b18e01be76f783880c1ee2cf981e74e206` and Git blob `5eb3e37cd5631212525e367590afce1d29474e94`. |
| Inline `PYTHONPATH=.:reference/credit_advance_f04 PYTHONDONTWRITEBYTECODE=1 python3.12 -` with `_pin` and `_expected_associations` | The original index round-tripped byte for byte. Appended one family, two entries and 22 observations. |
| `python3.12 -m unittest discover -s "$f04" -t "$f04" -p "test_capital_${name}.py"` for `refund_movement_overage`, `refund_movement_identity`, `refund_effect_checkpoints` and `companion_evidence_index` | 2, 2, 3 and 53 passed, respectively. The overage replay and its control also passed before the index was appended. |
| `python3.12 -m unittest reference.payment_effects.test_payment_effect_session.SessionExecutionTests.test_partial_observations_stay_unknown_until_bounded` | 1 passed. |
| `python3.12 -m unittest discover -s "reference/$suite" -t "reference/$suite"` for the eight protocol reference suites | 2,586 passed. Settlement 225, booking/resale/admission 1,145, F04 424, AI delegation 182, token reward 397, provider facts 86, payment effects 28 and Economics 99. |
| Inline `python3.12 -u -` executing the `Stdlib offline document checks` block of `.github/workflows/protocol.yml` | All 68 selected commands exited 0, including the docs index, test discovery, credit evidence and settlement evidence checks and their self-tests. The standalone loopback host probe was skipped. Its self-test passed. |
| `python3.12 scripts/check_openapi_contract.py` and `python3.12 scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four exited 0. |
| `python3.12 -m unittest integration_gate.test_offline_limits` | 76 passed. |
| `python3.12 scripts/verify_runtime_architecture.py` and `python3.12 scripts/test_runtime_architecture.py` | Architecture gate and all seven regressions passed. |
| `python3.12 scripts/check_cargo_offline_cache.py --require` with JSON summary | Exit 1. The cache has 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101. Workspace resolution could not find `duckdb` for `kix-analytics-audit` in the offline cache. |
| Inline `CARGO_NET_OFFLINE=true PYTHONDONTWRITEBYTECODE=1 python3.12 -u -` using `copytree`, `diff -qr`, `cargo generate-lockfile --offline` and `tomllib` in a temporary worktree directory | All six copied crate trees and regenerated lock entries matched the originals. The temporary workspace was removed after verification. |
| Same five offline Cargo commands in the temporary workspace, with `--quiet` on the test commands | 139 kernel tests and 332 workspace tests passed. Both Clippy checks passed. The kernel dependency tree contained only `kix-types`. |
| `sha256sum Cargo.lock crates/kix-kernel/src/lib.rs crates/kix-kernel/tests/transitions.rs` in `runtime/` | Exit 0. Computed the same source digests as the KTX workflow. |
| `git hash-object --no-filters` and `git rev-parse HEAD:<path>` for both locked paths, plus `find reference/v0.3-rc1 -type f -print0` with `LC_ALL=C sort -z` and `xargs -0 sha256sum` | Both locked blobs and the 108-file manifest matched their baselines before and after replay. |
| Inline `python3.12 -` comparing the index against `git show HEAD:<path>` with the appended family removed | Prior index bytes matched. The inventory is 52 families, 551 entries and 479 observations. The qualification and Astra limitation matched. |
| Final `python3.12 scripts/check_docs_index.py`, `git diff --check`, protected-path `git diff --exit-code HEAD`, `git status --short --untracked-files=all` and inline `python3.12 -` checking new-file whitespace | All passed after the worktree verification. Six modified and three new files match the changed-path list. No protected paths appeared in the diff or status. |

## Protected bytes

| Path | Verified identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | Sorted SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |

## Deviations and remaining gates

The supervisor's offline rule superseded `git fetch origin main`. The Rust
fallback covered `kix-types`, `kix-feature-semantics`, `kix-feature-ir`,
`kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`. Full-workspace Rust
verification remains pending on a host with the locked dependencies.
Hosted bootstrap, Move, local-chain and ZK checks are outside this local
verification. The standalone loopback host probe was skipped. The booking
reference suite includes an in-process synthetic loopback HTTP test.

Implementation and final task commit SHAs await supervisor publication.
Exact-head KTX kernel and KIX protocol CI run IDs, statuses and conclusions
are pending, as is A2 non-author exact-head review. Merge SHA and post-merge
CI do not apply to this worktree delivery.

The builder found zero explicit contract violations. The pre-completion
overage refusal and preserved effect are source-informed Class B
characterizations of the synthetic payment-effect reference. External
provider handling of that refusal remains unverified. Live money, real
provider calls, durability, distributed fencing, chain finality, legal
compliance and production readiness were outside verification.
External `kix-capital` acceptance remains `UNVERIFIED`. The refund component
is `NOT_BOUND`, with `repair=NONE`. Refund-credit netting remains
`UNDETERMINED` with Astra.
