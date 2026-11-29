# Capital split capture claim builder evidence

Task `plan-plan-capital-split-capture-claim` uses the supplied node and design
from planner run `1795917605`. The node has no GitHub issue or `docs/tasks/`
document. The task branch is `agent/kix-plan-plan-capital-split-capture-claim`.
The initial HEAD, supplied base and cached `origin/main` all resolve to
`6966fb751be1dce7c5b58a5e66ab543b4e57a852`. The supervisor's offline rule
superseded the startup fetch. Remote freshness is unverified.

## Coverage before the change

| Acceptance | Existing coverage | New evidence |
| --- | --- | --- |
| Capture identities and first results | Partial. `reference/economics/test_captures.py::CaptureLedgerTest.test_replay_returns_immutable_first_result` covers first-result replay and `CaptureFixtureTest.test_fixture_multiple_intents_and_over_capture` covers the two source captures. | Paired replay checks both admissions, public first-result bytes, amounts, distinct intent IDs and both completion sources. |
| UNKNOWN reserves 6,000 and refuses settlement | Partial. `reference/economics/test_captures.py::CaptureLedgerTest.test_unknown_retains_reservation` covers reservation. `reference/economics/test_allocation.py::AllocationTest.test_settle_requires_all_captures_confirmed` covers the refusal with one pending capture. | The UNKNOWN split has 4,000 confirmed and 6,000 reserved. The full snapshot survives refusal and the F04 journal stays empty. |
| Full capture to committed literal claim and mock exposure | Partial. `reference/credit_advance_f04/test_economics_credit_consumer_vectors.py::EconomicsCreditConsumerTests.test_public_snapshot_bytes_and_pins` covers a single-capture handoff. `reference/credit_advance_f04/test_credit_fsm.py::CreditFsmTests.test_bound_draw_waits_for_mock_commit_and_does_not_claim_finality` covers the existing draw gate. | The confirmed split shows 10,000 confirmed and zero reserved before explicit settlement. The replay compares the whole committed claim with the offer journal face and checks zero pre-draw exposure and the final 6,000 KRW mock draw. |
| Both histories indexed with their own results | Uncovered for this pair. The companion index already validates associations in the other packs. | The two new entries resolve by case position. Exchanging their valid result pointers triggers the index's association check. |

## Public replay

Both branches preserve `cap-1` and `cap-2` and Boolean false funds-execution
flags. The UNKNOWN completion retains the reservation, leaves settlement
`AUTHORIZED` with a null claim and yields `CAPTURES_INCOMPLETE`. The
confirmed history produces a `COMMITTED` 10,000 KRW claim after explicit
settlement. Its F04 offer carries the exact claim. Its bound draw freezes
the face and records 6,000 KRW drawn, zero repaid and 6,000 KRW outstanding.
The public settlement snapshot is identical before and after F04.

The companion index contains 24 packs, 486 entries, 132 supplemental
observations and 12 supporting entries.
[Vector pack](../../reference/credit_advance_f04/fixtures/capital_split_capture_claim_vectors_v1.json) · [Companion index](../../docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md#split-capture-claim)

## Local verification

Python used version 3.12.15 with `-B`, `PYTHONPATH=.` and
`PYTHONDONTWRITEBYTECODE=1`. Fixture generation also put
`reference/credit_advance_f04` on `PYTHONPATH`.

| Command | Result |
| --- | --- |
| `git status --short --branch` and `git rev-parse origin/main HEAD` | Initial worktree clean. Both refs matched the supplied base. |
| `PYTHONPATH=.:reference/credit_advance_f04 PYTHONDONTWRITEBYTECODE=1 python3.12 -B -`, inline API probe and canonical pack generation | Observed public settlement and F04 phases, then serialized the two replay cases and appended the new index entry. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_split_capture_claim.py` | 1 passed before and after the discovery fix. |
| `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | 24 passed, including the swapped-pointer control. |
| First `python3.12 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | Discovery exited 1. An eager Economics import exposed the booking/resale copy of `test_restore_fingerprint_equivalence` before the F04 copy. The split replay now imports Economics and the test reader after discovery. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"`, all eight protocol reference suites after the fix | 2,473 passed. `economics` 99, `credit_advance_f04` 344, `settlement_f01_f03` 225, `booking_resale_admission` 1,112, `ai_delegation` 182, `token_reward` 397, `provider_facts` 86 and `payment_effects` 28. |
| Inline `python3.12 -B -` comparing the JSON index against `git show HEAD` and checking the inventory | Prior index bytes matched outside the appended pack. Counts matched 24 packs, 486 entries, 132 supplemental observations and 12 supporting entries. |
| Inline `python3.12 -B -` running the offline Python invocations under **Stdlib offline document checks** in `.github/workflows/protocol.yml` | 68 passed, including docs index and CI discovery and their self-tests. The plain socket-opening loopback probe was skipped. |
| `python3.12 -B scripts/check_openapi_contract.py` and `python3.12 -B scripts/check_integration_gate_openapi.py`, each plain and with `--self-test` | All four passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 20 passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture gate and 7 tests passed. |
| `python3.12 -B scripts/check_cargo_offline_cache.py --require` | Exit 1. The cache contained 16 of 378 locked registry archives. |
| `cargo fmt --all -- --check` in `runtime/` | Exit 0 on Rust 1.98.1. |
| `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Each exited 101 before compilation because workspace resolution could not find `duckdb` for `kix-analytics-audit`. |
| `sha256sum runtime/Cargo.lock runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/transitions.rs` | Exit 0. Captured the KTX workflow's three source hashes. |
| Inline `python3.12 -B - "$scratch"` and `diff -qr` on each copied crate | Built an ignored temporary workspace with six local-only crates and their original lockfile entries. All six crate trees matched byte for byte. The scratch workspace was removed after verification. |
| `cargo test -p kix-kernel --locked --offline --quiet`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked --offline` in the scratch workspace | 139 kernel tests passed, Clippy passed and `kix-types` was the only normal dependency. |
| `cargo test --workspace --locked --offline --quiet` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in the scratch workspace | 332 tests passed and Clippy passed across the six local-only crates. |
| `python3.12 -B scripts/check_docs_index.py` and `python3.12 -B scripts/check_ci_test_discovery.py` after writing this record | Both passed. The docs checker scanned 493 files and CI discovery reached all 39 F04 test files. |
| `git hash-object`, `sha256sum`, and `find reference/v0.3-rc1 -type f -print0` piped through `sort -z` and `xargs -0 sha256sum`, then `cmp` | The two locked blobs matched before and after. All 108 preserved paths and hashes matched, as did the two source pins and the new vector's SHA-256 and Git blob. |
| `git diff --check`, protected-path `git diff --exit-code HEAD`, `git status --short --untracked-files=all` and inline `python3.12 -B -` comparing `git diff --name-only HEAD` and `git ls-files --others --exclude-standard` with the changed-path list | Passed. Exactly eight paths, clean whitespace and the direct validation link. Both refs still point to the initial base. |

## Protected bytes and fixture pins

| Path | Identity |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/**` | 108 paths, sorted path-and-SHA-256 manifest `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `reference/economics/fixtures/capture_plan.json` | SHA-256 `b22a68b126d176af881d31d79816b98f41da2aceb66981e6f97bddf748bb93b2` |
| `reference/credit_advance_f04/fixtures/economics_credit_consumer_v1.json` | SHA-256 `19af14b0a788a7d82cc5afce7f0f3a41e28ee0b15409442580ecaec5995eb098` |
| `reference/credit_advance_f04/fixtures/capital_split_capture_claim_vectors_v1.json` | SHA-256 `70f2cfd9a4d8bedf4890dbfdddfc3a66a9b90509219eca1805c9e6c3d22f3161`, Git blob `56cd205cf01477f6c9097b52044fe4b040e28508` |

## Changed paths

- `docs/README.md`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/status/ECONOMICS_CREDIT_CONSUMER_FIELD_GUIDE.md`
- `reference/credit_advance_f04/fixtures/capital_split_capture_claim_vectors_v1.json`
- `reference/credit_advance_f04/test_capital_companion_evidence_index.py`
- `reference/credit_advance_f04/test_capital_split_capture_claim.py`
- `validation/2026-11-29-plan-plan-capital-split-capture-claim/README.md`

## Deviations and remaining gates

The supervisor's offline rule superseded the startup fetch and the
socket-opening loopback probe. The workflow's offline loopback self-test
uses simulated sockets. The design uses Python 3.12, which was invoked as
`python3.12` on this host. Economics and the test reader load during replay
to avoid a discovery collision. Full Cargo workspace verification requires
the missing registry dependencies. The local-only Rust checks use
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec` as byte-identical scratch copies.

The builder observed zero contract violations and zero new contract-undefined
characterizations. The result is source-informed Class B evidence for in-memory
mock settlement and credit. External `kix-capital` acceptance is `UNVERIFIED`.
Product limits remain `UNDETERMINED` with Astra and legal responsibility
remains `UNDETERMINED` with the User and legal counsel. Live funds, providers,
chain finality, durability, distributed fencing, legal compliance and
production readiness remain outside the evidence scope.

Implementation and final task commit SHAs await the supervisor's commit.
A2 non-author review and exact-head KTX and KIX run IDs, statuses and
conclusions are pending. The merge SHA and post-merge CI fields are
inapplicable to this working-tree delivery.
