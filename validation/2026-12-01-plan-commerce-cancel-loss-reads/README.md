# Commerce booking and show reads after a lost cancellation reply

Task `plan-commerce-cancel-loss-reads` uses the node specification and design
supplied in the builder handoff from KIX planner run `1796100186`. The planner
log path was unavailable in the worktree environment. This node has no task
issue or repository task document. The branch
`agent/kix-plan-commerce-cancel-loss-reads` started clean at
`8236749e596ca26c11372ce338fa087acea15163`, which matched the cached
`origin/main`. Remote freshness is unverified under the supervisor's network
restriction. The implementation is a worktree patch pending the supervisor's
commit, so the implementation and final task SHAs are pending.

## Coverage

| Requirement | Prior coverage | This patch |
|---|---|---|
| One cancellation attempt in each branch, with an immutable caller outcome | Sufficient. `CommerceCancelLostReplyTests.test_both_losses_have_the_same_caller_observation` in `reference/booking_resale_admission/test_commerce_cancel_lost_reply.py` covers both loss histories, journal deltas and the same caller `UNKNOWN`. | Replays the four pinned setup steps on a fresh gate for each fault. Checks zero or one write dispatch and compares the full caller record before and after both reads. The only later dispatches are `get_booking` and `get_show`. |
| Four complete routed replies, with correct slot ownership and no payment, issuance or admission identifiers | Partial. The historical cancellation regression covers the producer projection. `CommerceGateDispatchTests.test_reused_slot_booking_reads` covers the same queries for a different slot and booking history. The four routed cancellation-loss replies were uncovered. | Compares the HTTP 200 replies field for field with the new read fixture and independently with envelopes built from the pinned `order-C` and `cancel-C` receipts. Checks phase, terminal flag, slot 2 ownership, published null identifiers and all four show slots. |
| Zero read appends across all five journals | Partial. The reused-slot and payment-loss replays check other histories. | Compares canonical state and full exported journals immediately around each read, checks both pinned digest maps and verifies `journalDecision=inactive`. The after-dispatch cancellation contributes the sole extra reservation entry. |
| Branch references and grants match the published evidence | Partial. The transport bindings and reused-slot index controls existed. The cancellation-loss pairs and controls were uncovered. | Validates the two pairs at `#/read_pairs/14` and `/15`. Detached controls reject crossed response references, crossed historical producer-evidence references and swapped complete responses with recomputed pins. |

The reservation watermark is 4 entries for `CONFIRMED` and 5 for `CANCELLED`
at logical time `1000000`. The read profile retains `grants=none` and
`HOLD_SEMANTIC`. The caller has one attempt, a null receipt and zero follow-up
calls. Cancellation receipt lookup remains `NOT_BOUND`.
[Branch table, bindings and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-and-show-reads-after-a-lost-cancellation-reply)

## Pinned evidence and changed paths

The historical write fixture has SHA-256
`46a266a484259c84339b84f890e34d1b054d263e7316f9bb40b848fd0d1c269d` and
Git blob `0a9c61df31eb43321654564fb6eb5bf96a6f56d4`. The new read fixture
has SHA-256 `59ace14e95237847e5a1ded66bf4e39e8d4a9b3a9a4418741d87c7965196a35f`
and Git blob `baab0bb92d0f2a10b0911135ffdc6926c9717229`. The published
`read-model-reference-1` manifest SHA-256 is
`3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`.

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_cancel_loss_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-01-plan-commerce-cancel-loss-reads/README.md`

## Local evidence

Commands ran from the repository root except where noted. Python ran with
bytecode generation disabled. Cargo used Rust `1.98.1` and offline resolution.

| Command | Result |
|---|---|
| `git status --short --branch`, `git rev-parse HEAD origin/main` and `git branch --show-current` | Clean branch at entry. HEAD and cached main matched `8236749e596ca26c11372ce338fa087acea15163`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` and `git rev-parse HEAD:reference/v0.3-rc1` | Before and after, the locked files matched blobs `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen tree ID was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| One-shot `python3.12 -B` fixture and index construction | Built the expected replies from the published view shapes and pinned receipts. Captured journal digests at each write checkpoint using the socket guard and appended exactly two read pairs. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_cancel_loss_reads` | 1 passed, covering both loss branches and all four routed reads. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_commerce_cancel_lost_reply test_commerce_companion_evidence_index` | 27 passed, including the detached branch controls. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 34 passed. |
| `python3.12 -B` with the socket-free discovery runner below | 229 Commerce and 890 other booking, resale and admission tests passed. One listener-based test was excluded before execution. |
| `python3.12 -B scripts/check_docs_index.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_read_model_source_map.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_integration_gate_contract_evidence_map.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py` and the same with `--self-test` | Both passed. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` and the same with `--self-test` | Both passed. All 13 historical queries retain `NOT_BOUND`. |
| `npm_config_offline=true npm --prefix sdk run conformance` | 40 passed. |
| `npm_config_offline=true npm --prefix sdk run verify-compat` | Passed at the published manifest SHA-256 above. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | 7 passed. |
| `rustc --version` in `runtime/` | Reported `rustc 1.98.1 (48a229cea 2026-09-01)`. |
| `cargo fmt --all -- --check` in `runtime/` | Passed. |
| `cargo test -p kix-kernel --locked --offline` in `runtime/` | Exit 101. The offline crates.io index lacked `duckdb` for `kix-analytics-audit`. |
| `cargo clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` in `runtime/` | Exit 101 at the same dependency. |
| `cargo tree -p kix-kernel --edges normal --locked --offline` in `runtime/` | Exit 101 at the same dependency. |
| `cargo test --workspace --locked --offline` in `runtime/` | Exit 101 at the same dependency. |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` in `runtime/` | Exit 101 at the same dependency. |
| `cargo +1.98.1 generate-lockfile --offline` in the temporary two-crate workspace | Passed with the original `kix-kernel` and `kix-types` manifests and symlinked original sources, tests, examples and Clippy configuration where present. |
| `cargo +1.98.1 test -p kix-kernel --locked --offline` in the temporary workspace | 139 passed. |
| `cargo +1.98.1 clippy -p kix-kernel --all-targets --locked --offline -- -D warnings` in the temporary workspace | Passed. |
| `cargo +1.98.1 tree -p kix-kernel --edges normal --locked --offline` in the temporary workspace | Passed. The only normal dependency was `kix-types`. |
| `git diff --check`, `git status --short --untracked-files=all` and `python3.12 -B` comparisons using `git ls-tree -r -z HEAD`, `git cat-file blob`, `git ls-files` and `git show HEAD:<path>` | Exactly seven task paths changed. All 108 frozen files matched HEAD bytes and file modes, with zero additional files. The original 14 read pairs and 19 write packs (438 steps) were byte-preserved. Task documents, `.aiops/` and workflows matched the starting worktree. |

The reference discovery command used the same socket-free selection as the
payment-loss verification record.

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -B - <<'PY'
import unittest

root = 'reference/booking_resale_admission'
excluded = 'test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit'

def cases(suite):
    for entry in suite:
        if isinstance(entry, unittest.TestSuite):
            yield from cases(entry)
        else:
            yield entry

discovered = list(cases(unittest.defaultTestLoader.discover(root, top_level_dir=root)))
assert sum(test.id() == excluded for test in discovered) == 1, excluded
retained = [test for test in discovered if test.id() != excluded]
commerce = [test for test in retained if test.id().startswith('test_commerce')]
other = [test for test in retained if not test.id().startswith('test_commerce')]
print(f'Excluded loopback case: {excluded}', flush=True)
print(f'Discovered {len(commerce)} Commerce and {len(other)} other offline tests', flush=True)
runner = unittest.TextTestRunner()
commerce_result = runner.run(unittest.TestSuite(commerce))
other_result = runner.run(unittest.TestSuite(other))
raise SystemExit(not (commerce_result.wasSuccessful() and other_result.wasSuccessful()))
PY
```

## Deviations and delivery

The replay matched the published view contracts. The builder observed zero
contract violations and zero contract-undefined behaviors in this history.
The evidence covers a source-informed mock in-memory replay. External
Commerce acceptance remains `UNVERIFIED`. Refund liability, compensation,
provider terms and product policy values remain `UNDETERMINED`. Real funds,
live providers, production runtime, chain authority and durable recovery are
outside the evidence scope.

The supervisor's network restriction superseded the initial fetch and left
remote freshness unverified. Local validation used the socket-free gate
and reference suites. The loopback integration, Move, ZK and disposable-chain
CI jobs are outside this local evidence. The isolated kernel checks
supplement the repository Cargo commands, which remain blocked by the cache.

| Delivery gate | Status |
|---|---|
| A2 non-author exact-head review | Pending the supervisor's delivery. |
| KTX kernel verification | Exact task head and run ID, status and conclusion pending. |
| KIX protocol verification | Exact task head and run ID, status and conclusion pending. |
| Merge SHA and post-merge main CI | Inapplicable to this worktree patch. |
