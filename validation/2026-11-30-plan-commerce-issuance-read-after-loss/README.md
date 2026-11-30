# Commerce issuance reads after a lost reply

Task `plan-commerce-issuance-read-after-loss` uses the node specification from
KIX planner run `1796022506` supplied in the builder handoff. The planner log
was unavailable in the builder environment. The node has no task issue or
repository task document. The starting branch
`agent/kix-plan-commerce-issuance-read-after-loss` and cached `origin/main`
both pointed to `7da6df3449832f0ea7819728bfe2e97d53e6ad31`. The supervisor
prohibited network actions, so remote freshness is unverified. The
implementation and final task SHAs are pending the supervisor's delivery
commit.

## Coverage

| Requirement | Prior coverage | This patch |
|---|---|---|
| Same payment reference, one issuance send and caller `UNKNOWN` | Sufficient in `test_commerce_issuance_lost_reply.py`, `CommerceIssuanceLostReplyTests.test_both_losses_have_the_same_caller_observation`. | Replays five pinned setup commands through `payment-B` on a fresh gate per branch. Checks dispatch counts of zero and one, the full withheld first receipt, the original payment reference and the complete caller observation. |
| Full booking and venue credential responses before venue adoption | Partial in `integration_gate/test_http_gate.py`, `ReadQueryLoopbackTests.test_admission_path_then_all_point_queries`. The four issuance loss responses were uncovered. | Asserts both complete booking envelopes against the new fixture and the pinned payment and issuance receipts. Asserts the exact 422 `UNKNOWN_RIGHT` responses in both branches. |
| Zero journal changes from reads and zero replacement writes | Partial. The historical issuance loss test covers the write delta, and `CommerceGateDispatchTests.test_resale_entry_evidence` covers read-only snapshots at a different checkpoint. | Checks the original issuance append, compares full state and accepted journals before and after each read, and recomputes the recorded digests. The trace contains only the two reads after the fault and the FSM receives zero write calls during the reads. |
| Branch-specific response references, exact transport binding and `HOLD_SEMANTIC` | Partial. Both binding rows existed in `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`. Neither issuance read pair was indexed. | Validates seven read pairs. Detached controls reject crossed response references, exchanged bindings, a fabricated credential success, an altered rejection and promoted grants. The 19 write packs still contain 438 entries. |

The booking watermark has 5 journal entries after the drop and 6 after the
withheld success, at logical time `1000000` in both branches.
[Companion index and socket-free replay](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md#issuance-reads-after-a-lost-reply)

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_issuance_read_after_loss_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-11-30-plan-commerce-issuance-read-after-loss/README.md`

## Local evidence

Commands ran from the repository root except for the Cargo commands as indicated.

| Command | Result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean starting worktree. Branch HEAD and cached main matched at `7da6df3449832f0ea7819728bfe2e97d53e6ad31`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` and `git rev-parse HEAD:reference/v0.3-rc1` | Initial locked blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. The frozen tree matched `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| One-shot `python3.12 -B` fixture and companion-entry construction | Used the pinned receipts for the expected booking results and captured journal digests from the respective writes under the socket guard. Fixture SHA-256 `da31786f7845324e3111a4c48e07ea708c7a5b334fcd08b72a8c93dbc2fc2116`, Git blob `2217514095ad5bc13a7abe909e9db1554a4003cf`. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_issuance_read_after_loss` | 1 test passed, covering both faults. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest test_commerce_issuance_lost_reply test_commerce_companion_evidence_index` | 23 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 26 tests passed, including the shared refund loss replay. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | 1,116 tests passed. The initial run inadvertently included the suite's localhost HTTP test. |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B` with filtered reference test discovery below | 1,115 tests passed with the localhost HTTP test excluded. |
| `python3.12 -B scripts/check_<name>.py` and the same with `--self-test`, for `docs_index`, `ci_test_discovery`, `openapi_contract`, `integration_gate_openapi`, `sdk_client`, `read_model_source_map`, `integration_gate_contract_evidence_map` and `producer_qualification_tuple` | All 16 invocations passed. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` and the same with `--self-test` | Both passed. All 13 historical reads retain `NOT_BOUND`. |
| `npm_config_offline=true npm --prefix sdk run conformance` | 36 tests passed. |
| `npm_config_offline=true npm --prefix sdk run verify-compat` | `read-model-reference-1` manifest verified at SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture and declared dependency checks passed. All 7 architecture tests passed. |
| `cargo fmt --all -- --check` from `runtime/` | Passed. |
| `cargo test --offline -p kix-kernel --locked`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, `cargo tree --offline -p kix-kernel --edges normal --locked`, `cargo test --offline --workspace --locked` and `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` from `runtime/` | Each exited 101 at dependency resolution. The offline index lacked `duckdb` for workspace member `kix-analytics-audit`. |
| `cargo generate-lockfile --offline` and the preceding kernel test, Clippy and dependency tree commands in a temporary workspace | Passed with the original `kix-kernel` and `kix-types` manifests and symlinked source trees. The dependency tree lists only `kix-types` under `kix-kernel`. The temporary workspace used its own offline lockfile. |
| `git diff --check`, `git status --short --untracked-files=all` and Python comparisons using `git hash-object`, `git ls-tree -r -z HEAD`, `git cat-file blob` and `git show HEAD:<path>` | Both kernel blobs matched after verification. All 108 frozen files matched HEAD byte for byte. The 19 write packs, 438 write entries and first five read pairs matched HEAD. The diff contained only the seven paths above. |
| `git ls-files --others -- reference/v0.3-rc1` and targeted `Path.unlink()` cleanup | Empty at entry and after cleanup. The first preservation scan during verification found five ignored Python bytecode files. Removed those five files and the empty cache directory. |

The reference discovery rerun used the same test root, omitted the one
localhost HTTP test, and disabled bytecode writes for subprocesses.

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
print(f'Excluded by supervisor network restriction: {excluded}', flush=True)
suite = unittest.TestSuite(test for test in discovered if test.id() != excluded)
raise SystemExit(not unittest.TextTestRunner().run(suite).wasSuccessful())
PY
```

## Scope and delivery gates

The evidence is source-informed and covers the socket-free in-memory fixture.
Historical issuance recovery remains `NOT_BOUND` and external Commerce
acceptance remains `UNVERIFIED`. Product policy, provider facts, legal
effects, accounting treatment and economic finality remain `UNDETERMINED`.
Real payments, chain execution, durable recovery and production runtime are
outside the evidence scope.

The replay matched the published booking and credential contracts. Contract
violations and contract-undefined behaviors found: none. Local verification
used the socket-free gate and the booking/resale/admission reference suite.
The standalone loopback HTTP and readiness suite, Move, ZK, disposable-chain
workflow steps and full offline Cargo workspace checks remain unverified.

A2 non-author review is pending. Exact-head KTX kernel verification and
KIX protocol verification have no run ID, status or conclusion for this
uncommitted patch. Merge SHA and post-merge CI are inapplicable.
