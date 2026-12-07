# Competing resale buyer fixture validation

The socket-free replay for `plan-commerce-competing-resale-buyer` covers
[resale contract §10.4](../../docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md#104-구매-보류와-한-프로세스-안의-순서).
The buyer-release setup lists `issue-1` for `buyer-2`. Buyer 3's first hold
returns `RECIPIENT_MISMATCH`. Buyer 2 takes `hold-1`. Buyer 3's fresh hold
returns `BUYER_HOLD_LOCKED` and their payment returns `BUYER_MISMATCH`.
Buyer 2's accepted payment leaves the seller holding version 1. The explicit
transfer moves the right to buyer 2 at version 2. The accepted resale journal
lengths are 3, 4, 4, 4, 5 and 6 across the six checkpoints.
[Checkpoint table](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#competing-resale-buyer)

## Coverage

| Acceptance item | Existing coverage | Evidence for this node |
|---|---|---|
| Refusal codes and atomicity | Sufficient at FSM level. `ResaleFsmTests.test_buy_hold_is_optional_and_cancel_order_decides_the_race` covers all three codes. The `ResaleRejectionAtomicityTests` matrix checks the corresponding hold and payment refusals. | `CommerceGateDispatchTests.test_competing_resale_buyer` sends each competing write through local-call and compares the full 422 body and state and accepted journal snapshots for all five machines. |
| Recipient payment, transfer, and current reads | Partial. `CommerceResaleBuyerReleaseVectorTests.test_payment_and_transfer_remain_explicit` covers a history with a released hold. `test_resale_payment_checkpoints` pairs booking and listing reads in a different history. | One gate replays nine pinned setup receipts, then checks the three first-accept receipts, one resale append each, and twelve read responses against the applicable receipts. Both reads use the same accepted watermark at each checkpoint and preserve state and journals. |
| Commerce index resolution | Partial. `CommerceCompanionEvidenceIndexTests.test_complete_index` covered the prior read pairs and write packs. | Six new pairs resolve the write inputs, receipts and refusals, the read bindings, and both responses at each checkpoint. |
| Transfer right substituted at payment | Uncovered for this history. | `test_competing_resale_buyer_rejects_transfer_right_at_payment` substitutes the later right body while preserving the payment request and watermark, recomputes the six fixture pins, and checks rejection at holder/version comparison. It also verifies that the original index passes. |

## Provenance and delivery

- Task input is the supplied node brief and design plan. There is no task
  issue or node-specific `docs/tasks/` document. The local planner's saved
  summary `/workspace/kix-run/logs/planner_1796599592_codex0.last.md`
  confirms the goal, acceptance and dependencies.
- Starting branch `agent/kix-plan-commerce-competing-resale-buyer` and
  cached `origin/main` both resolve to
  `aa9e1ab1af31bfe81da4aa2898bcb0c5653fc300`, matching the design base.
  The supervisor's network restriction precludes the startup fetch.
- The deliverable is the uncommitted worktree. The supervisor owns the
  implementation and final commit SHAs. A2 non-author review and exact-head
  KTX kernel and KIX protocol verification have no local run IDs, statuses
  or conclusions. Merge and post-merge verification are pending.

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_competing_resale_buyer_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-07-plan-commerce-competing-resale-buyer/README.md`

## Protected identities

| Path | Identity before and after |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` | Git blob `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Git blob `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | Git tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The preservation check hashed all 108 files in the frozen tree. It also
verified the six new fixture pins and direct links, and compared the bytes
of the 19 existing write packs, 438 write entries and 79 read pairs against
the starting index.

## Local commands and results

Python used `PYTHONPATH=.`, `PYTHONDONTWRITEBYTECODE=1` and `-B` for replay
and checks. `$bra` denotes `reference/booking_resale_admission`.

| Command | Observed result |
|---|---|
| `git status --short --branch`, `git rev-parse origin/main HEAD`, `git hash-object` on both locked files, and `git rev-parse 'HEAD:reference/v0.3-rc1'` | Clean starting branch. Cached refs matched the design base. Both locked blob IDs and the frozen tree ID matched. |
| Inline `PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3.12 -B -` using the gate replay and transport helpers | Compared the nine pinned setup receipts, captured three 422 bodies, three 200 receipts and twelve 200 replies, and appended six index pairs. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_competing_resale_buyer` | 1 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_resale_fsm.py` | 9 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_resale_rejection_atomicity.py` | 119 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_resale_buyer_release_vectors.py` | 3 passed. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 50 passed, including the detached payment-right substitution control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 75 passed. |
| Inline `python3.12 -B -` using `unittest.defaultTestLoader.discover(bra, top_level_dir=bra)` and a network audit guard | 1,143 passed. Filtered out `AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit` under the supervisor's network restriction. |
| `python3.12 -B scripts/check_docs_index.py` and the same with `--self-test` | Both first exited 1 because the validation record lacked a direct docs index link. Added the link and reran both successfully. |
| `python3.12 -B scripts/<check>.py` and the same with `--self-test`, for `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_read_model_source_map`, `check_bra_evidence_map`, `check_integration_gate_contract_evidence_map` and `check_ci_checker_wiring` | All fourteen invocations passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture verification passed and all 7 tests passed. |
| From `runtime/`, `cargo fmt --all -- --check` | Passed. |
| From `runtime/`, `cargo test -p kix-kernel --locked --offline`, `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings`, `cargo tree -p kix-kernel --edges normal --locked --offline`, `cargo test --workspace --locked --offline` and `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | All five exited 101 during workspace resolution. The local crates.io cache lacks `duckdb`, required by `kix-analytics-audit`. |
| Inline `python3.12 -B -` using `diff -qr` on isolated kernel and types copies, `cargo generate-lockfile --offline`, and the kernel test, Clippy and tree commands above | The copies and lockfile entries matched the originals. 139 kernel tests passed. Clippy passed with warnings denied. The normal dependency tree contains only `kix-types` under the kernel. The isolated workspace was removed. |
| `git diff --check`, `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1`, `git status --short --branch --untracked-files=all` and inline `python3.12 -B -` for preservation and link checks | Seven task paths and no whitespace errors. Locked blobs, frozen files, existing index bytes and new pins matched. Checkpoint, outcome, read, binding and discovery links resolved. |

## Deviations and limits

The new writes use the existing socket-free handler helper `_route_read`,
which supports local-call writes and exercises the route's envelope parser.
`_parse_and_dispatch` dispatches directly to the gate and is used by the
unchanged setup replay helper.

The supervisor's network restriction excludes the loopback and remote
checks. The full Rust workspace test and Clippy results remain unverified
because of the missing local dependency. The isolated kernel check covers
the kernel and its normal dependency.

The evidence is source-informed, sequential and in-memory. Product policy,
production identity and visibility, provider facts, legal and accounting
effects, and economic finality remain `UNDETERMINED`. External Commerce
acceptance remains `UNVERIFIED`. The replay exercises synthetic payments
and local fixture reads. Live providers, funds, distributed execution,
production runtime and chain finality are outside this verification.

The replay found no contract violations or contract-undefined behavior.
