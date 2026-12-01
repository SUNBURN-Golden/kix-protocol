# Commerce booking reads after a lost payment-observation reply

Task `plan-commerce-payment-loss-booking-reads` uses the node specification
from KIX planner run `1796091338` supplied in the builder handoff. The planner
log was unavailable in the worktree environment. The node has no task issue
or repository task document. Branch `agent/kix-plan-commerce-payment-loss-booking-reads`
and cached `origin/main` both pointed to `4473e22736df6154f9d70ed32d461c6a7f1bb7e9`
at entry. The supervisor's network restriction leaves remote freshness
unverified. The implementation and final task SHAs await the supervisor's commit.

## Coverage

| Requirement | Prior coverage | This patch |
|---|---|---|
| One payment attempt, zero or one dispatch, caller `UNKNOWN` in both histories | Sufficient in `CommercePaymentObservationLostReplyTests.test_both_losses_have_the_same_caller_observation`. | Replays four pinned setup commands and sends the pinned payment envelope once per fresh gate. Compares the withheld first receipt, the historical journal delta and the full caller record before and after the reads. |
| Complete booking and credential responses, with no issuance | Partial. The historical payment test checks producer state and the issuance read test covers a later checkpoint. The four routed payment-loss outcomes were uncovered. | Checks both complete booking envelopes against pinned branch receipts, both exact HTTP 422 `UNKNOWN_RIGHT` responses, no issued right, and an empty admission credential registry. |
| Reads append zero journal entries | Partial. `CommerceGateDispatchTests.test_issuance_read_after_loss` checks state and journals at the issuance checkpoint. | Compares detached full state and journals for all five machines around each routed read, verifies the fixture digests and checks that the FSM receives no write call during the reads. |
| Discover both branches under the published `HOLD_SEMANTIC` status | Partial. The transport bindings existed at rows 1 and 6. The companion index had neither payment-loss pair. | Validates both new pairs alongside the first 12. Detached controls reject crossed branch pointers, exchanged bindings, a fabricated credential success and a promoted grant. |

The reservation watermark is 4 for `CONFIRMED` and 5 for `PAYMENT_NOTED`
at logical time `1000000`. Both branches have slot 1 `RESERVED`. The
after-dispatch response carries the original payment reference.
[Published bindings and replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#booking-reads-after-a-lost-payment-observation-reply)

## Pinned evidence and changed paths

The historical write fixture has SHA-256
`bed5ea758ebf94da028dd7707e5e209aeb4f409fde606bd17a8d9c3f6ad97839` and Git
blob `d98575be3bd8b4aa82b8a54ea8a01c860ac98b3f`. The new fixture has SHA-256
`c58efe411d8072a1bcae7422c4897745ce7695ddd67713e5a5bbf22a3c7a0369` and Git
blob `983fdc7d773bad1bad1c0e6d579b91e89f0ec804`. The
`read-model-reference-1` manifest is
`3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`.

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_payment_loss_booking_reads_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-12-01-plan-commerce-payment-loss-booking-reads/README.md`

## Local evidence

Python ran with bytecode generation disabled. Commands ran from the repository
root, except for Cargo as indicated.

| Command | Result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean starting worktree. HEAD and cached main matched the SHA above. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` and `git rev-parse HEAD:reference/v0.3-rc1` | Before and after, the locked blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen tree ID was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| One-shot `python3.12 -B` fixture and index construction | Built the expected envelopes from the published issuance read shape and the pinned payment and order receipts. Captured each checkpoint's journals with the offline socket guard active. Appended the two indexed pairs. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_payment_loss_booking_reads` | 1 test passed, replaying both faults and all four routed reads. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_commerce_payment_observation_lost_reply test_commerce_companion_evidence_index` | 26 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 32 tests passed, including the issuance regression and refund loss replay. |
| `python3.12 -B` with the grouped reference discovery runner below | 228 Commerce tests and 890 other booking, resale and admission tests passed. The runner excluded one loopback test before execution. |
| `python3.12 -B scripts/check_<name>.py` and the same with `--self-test`, for `docs_index`, `ci_test_discovery`, `read_model_source_map`, `openapi_contract`, `integration_gate_openapi`, `sdk_client`, `integration_gate_contract_evidence_map` and `producer_qualification_tuple` | All 16 invocations passed. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` and the same with `--self-test` | Both passed. All 13 historical reads retain `NOT_BOUND`. |
| `npm_config_offline=true npm --prefix sdk run verify-compat` | Passed. Verified the published read manifest at the SHA-256 above. |
| `npm_config_offline=true npm --prefix sdk run conformance` | 39 tests passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and all 7 regression tests passed. |
| `cargo fmt --all -- --check` from `runtime/` with Rust 1.98.1 | Passed. |
| `cargo test --offline -p kix-kernel --locked`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --offline -p kix-kernel --edges normal --locked`, `cargo test --offline --workspace --locked` and `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` from `runtime/` | All exited 101. The local crates.io index lacked `duckdb` for workspace member `kix-analytics-audit`. |
| `cargo generate-lockfile --offline` and the kernel test, Clippy and dependency-tree commands in a temporary two-crate workspace | Generated a temporary lockfile using the unchanged `kix-kernel` and `kix-types` manifests and symlinked sources. The first kernel run failed the source-identity check because the temporary workspace omitted the `examples/` symlink. With that symlink in place, all 139 kernel tests and Clippy passed. The dependency tree lists only `kix-types` under `kix-kernel`. |
| `git diff --check`, `git status --short --untracked-files=all` and Python comparisons using `git ls-tree -r -z HEAD`, `git cat-file blob`, `git ls-files` and `git show HEAD:<path>` | Exactly seven task paths changed. All 108 frozen files matched HEAD byte for byte, with no additional files. The first 12 read pairs and all 19 write packs with their 438 entries were byte-preserved. |

The booking, resale and admission CI discovery runner grouped the Commerce
cases first and excluded the single listener-based test.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3.12 -B - <<'PY'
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

## Scope and delivery

The routed replay matched the published booking and credential contracts.
Contract violations and contract-undefined behavior observed in this node
were both zero. This source-informed evidence covers a mock in-memory gate.
Historical payment recovery stays `NOT_BOUND` and external Commerce
acceptance stays `UNVERIFIED`. Product policy, live provider facts, legal
effects and accounting treatment remain `UNDETERMINED` with their existing
owners. Real funds, chain execution, production runtime and durable recovery
are outside the evidence scope.

The supervisor's network restriction excluded live loopback and hosted
workflow execution. Move, ZK and disposable-chain CI jobs are outside the
touched paths. The full Cargo workspace remains unverified because of the
offline dependency cache. A2 non-author review and exact-head KTX kernel
verification and KIX protocol verification await the supervisor's delivery.
Both exact-head runs have no run ID or conclusion for this uncommitted patch.
Merge SHA and post-merge CI are inapplicable.
