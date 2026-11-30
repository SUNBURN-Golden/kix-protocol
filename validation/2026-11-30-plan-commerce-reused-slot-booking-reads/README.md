# Commerce booking reads after cancelled slot reuse

Task `plan-commerce-reused-slot-booking-reads` uses the node specification
from KIX planner run `1796030787` supplied in the builder handoff. The node
has no task issue or repository task document. The starting branch
`agent/kix-plan-commerce-reused-slot-booking-reads` and cached `origin/main`
both pointed to `a8f6e61043a42d9043666d5774355e28cbe945b8`. The supervisor
prohibited network actions, so remote freshness is unverified. The
implementation and final task SHAs are pending the supervisor's commit.

## Coverage

| Requirement | Prior coverage | Evidence added |
|---|---|---|
| Ordered writes, late payment refusal and historical cancellation replay | Sufficient in `test_commerce_late_payment_after_cancel_vectors.py`. Its complete outcome replay, refusal and cancellation checks pin the source history. | Replays all 16 source writes through one in-process gate, using the original bodies and idempotency keys. Checks the full outcomes and zero mutation on refusals and historical replay. |
| Both bookings and the shared slot at payment, issuance and consumption | Partial. The source vector checks the pinned machine views. `CommerceGateDispatchTests.test_issuance_read_after_loss` checks a different booking envelope. | Checks all nine dispatched envelopes against the new fixture and independently against the corresponding source diagnostic views, query digests and watermarks. Checks the cancelled booking's four null fields and the replacement's own right and occupancy. |
| Read-only dispatch | Partial. `CommerceGateDispatchTests.test_resale_entry_evidence` and `test_issuance_read_after_loss` check journals in different histories. | Compares canonical state and full accepted journals on reservation, admission, resale, settlement and credit immediately before and after each read. Recomputes the recorded journal digests and checks `journalDecision=inactive`. |
| Indexed receipt and subject association | The local-call binding rows already existed. The three checkpoint receipts had no companion read entries. | Resolves each published read binding and write receipt. Detached controls reject swapped response pointers, swapped complete booking envelopes with a recomputed fixture pin, and a valid receipt from the wrong checkpoint. |

The reservation watermark is 8, 9 and 12 accepted entries at payment,
issuance and consumption, at logical time `1000000` throughout.
[Checkpoint reads and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-reads-after-cancelled-slot-reuse)

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_reused_slot_booking_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-11-30-plan-commerce-reused-slot-booking-reads/README.md`

## Local evidence

Commands ran from the repository root with Python 3.12, Node.js 24.22.1
and Rust 1.98.1. The reference discovery and workflow checker runs set
`PYTHONDONTWRITEBYTECODE=1`. The SDK and Rust runs used offline mode.

| Command | Result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean at entry. Both refs matched the supplied base `a8f6e61043a42d9043666d5774355e28cbe945b8`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` and `git rev-parse HEAD:reference/v0.3-rc1` | Before and after implementation, the locked blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen tree was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| One-shot `python3.12 -B` fixture and companion-entry construction | Matched the 16 source write outcomes and nine diagnostic-backed reads under the socket guard. New fixture SHA-256 `16cdb6dca3145ec48a39c43301fd245ecebb6201d9c40a2edaea9a688ff8688c`, Git blob `1419aa93e7de242e431cf0095a330192d75dd3d8`. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_reused_slot_booking_reads` | Passed at both invocations. One test covers the three checkpoints and nine reads. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | 23 passed, including the three detached controls. Here `bra=reference/booking_resale_admission`. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_late_payment_after_cancel_vectors.py` | 4 passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 28 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B` with reference test discovery as shown below | 1,116 passed. One localhost HTTP test excluded. |
| `npm_config_offline=true npm --prefix sdk run verify-compat` | Verified the pinned `read-model-reference-1` manifest at SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `npm_config_offline=true npm --prefix sdk run conformance` | 37 passed. |
| `python3.12 -B` for commands in the workflow's **Stdlib offline document checks** step | All 68 selected invocations exited 0. This includes the loopback host self-test with socket fakes. The plain loopback probe was excluded. [Workflow commands](../../.github/workflows/protocol.yml#L203) |
| `python3.12 -B scripts/check_openapi_contract.py`, `scripts/check_integration_gate_openapi.py` and `scripts/check_sdk_client.py`, each also with `--self-test` | All six invocations exited 0. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and dependency checks passed. All 7 architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo {test,clippy} --manifest-path runtime/Cargo.toml {-p kix-kernel,--workspace} --locked --offline` and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked --offline` | All five commands exited 101 during resolution. The offline index lacked `duckdb` required by `kix-analytics-audit`. Clippy was invoked with `--all-targets -- -D warnings`. The workflow cache inventory reported 16 of 378 entries present. |
| `cargo generate-lockfile --offline` and the preceding five Cargo invocations with a temporary six-member workspace manifest | All exited 0. Kernel tests passed 139 and the six-member workspace passed 332, including the kernel. Both Clippy scopes passed. The normal kernel dependency tree contains only `kix-types`. |
| `git diff --check`, scoped `git diff --exit-code HEAD`, `git status --short --untracked-files=all` and Python comparisons using `git ls-tree -r -z HEAD`, `git cat-file blob` and `git show HEAD:<path>` | All 108 frozen paths matched HEAD byte for byte. No extra frozen files were listed by `git ls-files --others -- reference/v0.3-rc1`. All 19 write packs, their 438 steps and the seven prior read entries matched the base bytes. |

The reference discovery used the same directory as the CI step and skipped
the known localhost HTTP test.

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -B - <<'PY'
import unittest

root = 'reference/booking_resale_admission'
excluded = 'test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit'

def cases(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from cases(item)
        else:
            yield item

discovered = list(cases(unittest.defaultTestLoader.discover(root, top_level_dir=root)))
assert sum(test.id() == excluded for test in discovered) == 1, excluded
print(f'Excluded by supervisor network restriction: {excluded}', flush=True)
suite = unittest.TestSuite(test for test in discovered if test.id() != excluded)
raise SystemExit(not unittest.TextTestRunner().run(suite).wasSuccessful())
PY
```

The reduced Rust workspace used resolver 2, original crate directories through
symlinks and a separate offline lockfile. It excluded `kix-analytics-audit`
and `kix-bcs1`, the two workspace members with external dependencies. The
temporary workspace was removed after the commands finished.

## Scope and delivery gates

The evidence is source-informed and covers a socket-free, in-memory fixture.
The published read profile retains `grants=none` and `HOLD_SEMANTIC`.
External `kix-commerce-apps` acceptance remains `UNVERIFIED`, and SD1 remains
`OPEN` and User-owned. Compensation remains `UNDETERMINED` with Astra and
JunTae. Refund liability and actual late provider facts are outside the
synthetic replay. The record makes no claims about real funds, venue
acceptance, durable recovery, chain finality or production readiness.

The replay and published binding matched the pinned history. No contract
violations or contract-undefined behavior were observed.

The full Rust workspace result is unavailable offline. The standalone
loopback gate and readiness step, network-dependent bootstrap, Move,
disposable-chain and ZK workflow steps were outside the local replay.

A2 non-author review is pending. Exact-head KTX kernel verification and KIX
protocol verification have no run ID, status or conclusion for this
uncommitted patch. Merge SHA and post-merge CI are inapplicable.
