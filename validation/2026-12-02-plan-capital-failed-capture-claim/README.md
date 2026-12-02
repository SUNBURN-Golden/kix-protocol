# Capital failed capture claim builder evidence

Task `plan-capital-failed-capture-claim` uses the supplied node and design
from planner run `1796214621`. The node has no GitHub issue or `docs/tasks/`
document. The task branch is `agent/kix-plan-capital-failed-capture-claim`.
The initial HEAD, supplied base and cached `origin/main` all resolve to
`f86e04684da6681bd8362911bd77db0eed45f26a`. The supervisor's offline rule
supersedes the startup fetch. Remote freshness is unverified.

## Coverage before the change

| Acceptance | Existing coverage | New evidence |
| --- | --- | --- |
| FAILED and UNKNOWN public leg balances | Sufficient for UNKNOWN in `CapitalSplitCaptureClaimTests.test_split_capture_claim`. Partial for FAILED in `reference/economics/test_captures.py::CaptureLedgerTest.test_failed_releases_open_but_retains_record`. | The new replay compares all three public amounts against the pinned `second_unknown` case. |
| Both incomplete settlements leave a null claim and empty F04 journal | Sufficient for UNKNOWN in the parent replay. `reference/economics/test_allocation.py::AllocationTest.test_settle_requires_all_captures_confirmed` covers a pending capture. The FAILED split with its paired checkpoints was uncovered. | Both return `CAPTURES_INCOMPLETE` with identical before and after views and an empty F04 journal. |
| Replacement preserves the original failure | Partial in `CaptureLedgerTest.test_replay_returns_immutable_first_result` and `test_completion_record_immutable`. | The public first-result bytes and full FAILED completion survive replacement under a fresh ID and settlement. |
| One committed claim feeds a frozen mock draw | The parent sufficiently covers an all-confirmed split. The replacement handoff was uncovered. | The F04 offer carries the whole committed claim, the bind targets the matching settlement ID, and the draw freezes 10,000 KRW while recording 6,000 KRW outstanding. |
| False confirmed total and crossed companion results | Uncovered for these checkpoints. | Two detached controls reject a 10,000 KRW confirmed total that includes the failed amount and an exchange of the two valid result pointers. |

## Public replay

| Checkpoint | Confirmed KRW | Open KRW | Remaining KRW | Settlement |
| --- | ---: | ---: | ---: | --- |
| `second_failed` | 4,000 | 0 | 6,000 | `CAPTURES_INCOMPLETE` |
| Pinned `second_unknown` | 4,000 | 6,000 | 0 | `CAPTURES_INCOMPLETE` |
| `replacement_confirmed` | 10,000 | 0 | 0 | `COMMITTED`, one 10,000 KRW claim |

The FAILED history explicitly submits `cap-2-replacement` under a fresh
nonce and confirms it. The original `cap-2` record keeps `src-cap-2` and
its timestamp. After explicit settlement, the F04 journal contains offer,
approve, bind and draw. Exposure stays zero through binding. The draw
records `MOCK_COMMIT_OBSERVED`, a frozen 10,000 KRW face, 6,000 KRW drawn,
zero repaid and 6,000 KRW outstanding, with `funds_executed=false` and the
economics view preserved across F04.

The companion index contains 35 packs, 513 entries, 189 supplemental
observations and 12 supporting entries.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_failed_capture_claim_vectors_v1.json) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#failed-capture-claim)

## Local verification

Python checks used Python 3.12.15 and `-B`. Unittest discovery used
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. Fixture generation added
`reference/credit_advance_f04` to `PYTHONPATH`.

| Command | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse refs/remotes/origin/main HEAD`, and `git merge-base HEAD refs/remotes/origin/main` | Initial worktree clean and both refs matched the supplied base. |
| Inline `python3.12 -B -` using `_replay()` and the existing `canonical` serializer | Wrote the two canonical checkpoints and the pinned UNKNOWN reference. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_failed_capture_claim.py` | 2 passed, including rejection of the detached accounting control. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_split_capture_claim.py` | 1 passed. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | 35 passed, including rejection of the crossed result pointers. |
| `python3.12 -B -m unittest discover -s reference/economics -t reference/economics -p test_captures.py` | 14 passed. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for each of the eight protocol reference suites | 2,516 passed. `settlement_f01_f03` 225, `booking_resale_admission` 1,123, `credit_advance_f04` 376, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86, `payment_effects` 28 and `economics` 99. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 40 passed. |
| Inline `python3.12 -B -` executing the Python commands from **Stdlib offline document checks** in `.github/workflows/protocol.yml` | 68 passed. `check_docs_index.py` scanned 525 files and `check_ci_test_discovery.py` reached 50 F04 test files. Both self-tests passed. The plain loopback host probe was skipped. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and 7 tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0 on Rust 1.98.1. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation because `duckdb` for `kix-analytics-audit` could not be resolved offline. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Exit 0. Captured the KTX workflow's source hashes. |
| Inline `python3.12 -B -` using `TemporaryDirectory` under `.local/` and `diff -qr` per crate | Compared six byte-identical crate copies and used their original lock entries in a temporary workspace. The initial shell command was rejected before execution because of its cleanup command. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | 139 kernel tests passed, Clippy passed and `kix-types` was the sole normal dependency. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the temporary workspace | 332 tests passed and Clippy passed across the six local-only crates. |
| `git hash-object`, `sha256sum`, and `find reference/v0.3-rc1 -type f -print0` piped through `sort -z`, `xargs -0 sha256sum` and `cmp` | The kernel blobs and all 108 archived path hashes matched the baseline. All fixture pins matched. |
| `git diff --check`, protected-path `git diff --exit-code HEAD`, `git status --short --untracked-files=all`, and inline `python3.12 -B -` comparing the working tree to `git show HEAD` and the changed-path list | Eight expected paths, no whitespace errors, and a direct validation link. Existing companion-index bytes matched outside the appended entry. Both refs stayed at the starting SHA. |

## Protected bytes and fixture pins

| Path | Identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108 paths, sorted path-and-SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `reference/economics/fixtures/capture_plan.json` | SHA-256 `b22a68b126d176af881d31d79816b98f41da2aceb66981e6f97bddf748bb93b2` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json` | SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `reference/credit_advance_f04/fixtures/capital_split_capture_claim_vectors_v1.json` | SHA-256 `70f2cfd9a4d8bedf4890dbfdddfc3a66a9b90509219eca1805c9e6c3d22f3161` |
| `reference/credit_advance_f04/fixtures/capital_failed_capture_claim_vectors_v1.json` | SHA-256 `4942a499ff9b4fccf11ab0f109f176ebb5cf33d60b83f9ad805d20687de3ed9e`, Git blob `bdb53d13ea52db1e1a8ea8112d06e3675ea48dc5` |

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_failed_capture_claim_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_failed_capture_claim.py`
- `validation/2026-12-02-plan-capital-failed-capture-claim/README.md`

## Deviations and remaining gates

The supervisor's offline rule superseded the startup fetch and the plain
loopback host probe. The design's
Python 3.12 ran as `python3.12` on this host. The replacement admission and
completion use fixture times 1002 and 1003 ms, after the 1001 ms failure.
The Rust fallback covered `kix-types`, `kix-feature-semantics`,
`kix-feature-ir`, `kix-kernel`, `kix-kernel-v5` and `kix-delegated-exec`.
Full Cargo workspace verification remains pending with the registry cache.

The builder observed zero contract violations and zero new contract-undefined
behaviors. This is source-informed Class B mock evidence. External `kix-capital`
acceptance is `UNVERIFIED`. Product limits remain `UNDETERMINED` with Astra
and legal responsibility remains `UNDETERMINED` with the User and legal counsel.
Live funds, providers, chain finality, durability, distributed fencing,
legal compliance and production readiness are outside the evidence scope.

Implementation and final task SHAs await the supervisor's commit. A2
non-author review and both exact-head workflow results remain pending.
KTX kernel verification and KIX protocol verification have no run IDs,
statuses or conclusions for this working-tree delivery. Merge and
post-merge CI are inapplicable.
