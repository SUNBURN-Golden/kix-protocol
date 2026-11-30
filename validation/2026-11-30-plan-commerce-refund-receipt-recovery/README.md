# Commerce mock refund receipt recovery

Task `plan-commerce-refund-receipt-recovery` uses the supervisor-provided node
specification and design as its task document. The local output for planner
run `1795991176` corroborates the objective and acceptance. The node has no issue or
`docs/tasks/` file. The working branch is
`agent/kix-plan-commerce-refund-receipt-recovery`.

Cached `origin/main` and the starting task HEAD both resolved to
`233d8f9b84fccb551dc4b1006bf89cd298fa6983`. This matches the supplied design
base. The supervisor prohibited remote access and reserved commits and
GitHub publication, so remote freshness is unverified and the implementation
is in the working tree. The implementation and final delivery commit SHAs
are pending, along with A2 non-author review and hosted exact-head KTX and
KIX CI run IDs, statuses and conclusions. A merge commit and post-merge
verification are outside this builder session.

## Coverage

| Requirement | Existing coverage | Gap addressed here |
|---|---|---|
| One attempt, caller `UNKNOWN`, original identity, historical `NOT_BOUND` | Sufficient for the write alone in `CommerceRefundAcceptanceLostReplyTests.test_both_losses_have_the_same_caller_observation` in `reference/booking_resale_admission/test_commerce_refund_acceptance_lost_reply.py`. | The same write now runs through the in-process gate so both reads share its state. The replay counts target write dispatches and checks the complete historical caller and accepted journals. |
| Cut and complete first receipt | Partial in `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` for a different settlement write. | `CommerceGateDispatchTests.test_refund_receipt_recovery` verifies bare `UNKNOWN` before dispatch. After dispatch it verifies `CUT_AVAILABLE` and the complete step-38 receipt using the verbatim live signed cut. It compares canonical UTF-8 bytes and verifies the cut echo and request digest. |
| Point balances and mock flags | Partial in the historical refund replay's direct FSM views and `CommerceGateDispatchTests.test_admission_read_after_loss` for a different point subject. | The new replay checks the published row 7 local-call point query and exact envelope. The loss branches show 12,000 KRW outstanding or 12,000 KRW accepted, respectively. Both settlement and claim retain the false execution and closure flags. |
| Read safety and retry fence | Partial in the resale and admission replays. | The new replay compares states and complete exported journals across every read, asserts no FSM or core write calls during reads, and checks `retry_granted=false` on every recovery response. |
| Navigation for both refund histories | No refund entries in `read_pairs`. | `test_complete_index` resolves both branch-specific pins, response pointers, replay symbols and grants in `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`. Detached controls reject crossed branch responses, row 14 substitution, a broadened point grant, a substituted recovery status and a crossed receipt pointer. The 19 existing write packs still account for 438 steps. |

## Local verification

Commands ran with Python 3.12.15, Node 24.22.1 and Cargo 1.98.1. Python and
SDK commands ran from the repository root. Cargo workspace commands ran
from `runtime/` with a temporary `CARGO_TARGET_DIR`.

| Command | Result |
|---|---|
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_refund_receipt_recovery` | Exit 0. One test passed, exercising both loss branches. |
| `PYTHONPATH=reference/booking_resale_admission python3.12 -B -m unittest -v test_commerce_refund_acceptance_lost_reply test_commerce_companion_evidence_index` | Exit 0. 22 tests passed. |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_refund_receipt_recovery integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_commit_recovery_handoff` | Exit 0 after reusing the settlement read assertions. Both tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. 25 tests passed. |
| `python3.12 -B scripts/$checker.py` and the same with `--self-test` for `check_docs_index`, `check_ci_test_discovery`, `check_openapi_contract`, `check_integration_gate_openapi`, `check_sdk_client` and `check_read_model_source_map` | All exit 0. The docs index reached this record, and CI discovery reached both edited test modules. The OpenAPI and SDK checks reported 94 commands. The read-model source map reported 13 queries. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` and the same with `--self-test` | Both exit 0. The historical profile still has 13 `NOT_BOUND` reads. All 10 detached controls passed. |
| `npm --prefix sdk run conformance` | Exit 0. 35 tests passed. |
| `npm --prefix sdk run verify-compat` | Exit 0. Verified `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Exit 0. Verified `commerce-resale-read-transport-1`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Both exit 0. The architecture gate passed and seven architecture tests passed. |
| `cargo fmt --all -- --check` | Exit 0. |
| `cargo test --offline -p kix-kernel --locked`, `cargo clippy --offline -p kix-kernel --all-targets --locked -- -D warnings`, and `cargo tree --offline -p kix-kernel --edges normal --locked` | Each exited 101 before execution. Workspace dependency resolution requires the uncached `duckdb` index entry for `kix-analytics-audit`. |
| `cargo test --offline --workspace --locked` and `cargo clippy --offline --workspace --all-targets --locked -- -D warnings` | Both exited 101 at the same offline dependency resolution step. |
| `diff -qr` for the temporary copies of both crates, `cargo generate-lockfile --offline --manifest-path "$scratch/Cargo.toml"`, and a Python `tomllib` comparison of its lock version and two package entries with `runtime/Cargo.lock` | All exit 0. The isolated workspace used byte-identical copies of `kix-kernel` and `kix-types` with matching lock data. |
| `cargo test --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --locked` | Exit 0. 139 kernel tests passed. |
| `cargo clippy --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --all-targets --locked -- -D warnings` and `cargo tree --offline --manifest-path "$scratch/Cargo.toml" -p kix-kernel --edges normal --locked` | Both exit 0. The normal dependency tree contained only `kix-types`. |

The broader Commerce discovery command used the workflow's discovery root
and omitted the one HTTP loopback test under the supervisor's network restriction.
It exited 0 with 1,114 tests passed.

```sh
python3.12 -B - <<'PY'
import unittest

root = 'reference/booking_resale_admission'
skip = 'test_admission_fsm.AdmissionFsmTests.test_loopback_rejects_fsm_names_and_matches_published_admit'

def cases(suite):
    for entry in suite:
        if isinstance(entry, unittest.TestSuite):
            yield from cases(entry)
        else:
            yield entry

discovered = list(cases(unittest.defaultTestLoader.discover(root, top_level_dir=root)))
assert sum(test.id() == skip for test in discovered) == 1, skip
print(f'Excluded by supervisor network restriction: {skip}', flush=True)
suite = unittest.TestSuite(test for test in discovered if test.id() != skip)
raise SystemExit(not unittest.TextTestRunner().run(suite).wasSuccessful())
PY
```

## Preservation

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD` | Both refs matched the supplied base before and after. |
| `git ls-tree HEAD reference/v0.3-rc1` and `git rev-parse HEAD:reference/v0.3-rc1` | The frozen reference tree was `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` before and after. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both files matched their locked HEAD blobs before and after. The blobs were `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`, respectively. |
| Python byte comparison using `git ls-tree -rz HEAD -- reference/v0.3-rc1/` and `git cat-file blob` | All 108 tracked frozen reference files matched HEAD byte for byte. |
| Python comparison of the companion JSON with `git show HEAD:docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json` | The two refund branches are the only additions. All previous read pairs and the 438 write-pack entries match HEAD. |
| `sha256sum` and `git hash-object` on the historical fixture | Its SHA-256 is `6c24d7726993b339e212554e75f97b61df98b681b29c0b1f1794a84c93205cc4` and its Git blob is `420adf1bfe9957181a2158ab7ccffa7fb495aec6`. |
| `git diff --exit-code HEAD -- .aiops docs/tasks .github/workflows runtime reference/v0.3-rc1` and `git diff --check` | Both exit 0. |
| `git ls-files --others -- reference/v0.3-rc1` | Empty at entry and exit. A test subprocess generated five ignored bytecode files during verification. The files were removed from the checkout before the final lock check. |

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `integration_gate/test_offline_limits.py`
- `reference/booking_resale_admission/fixtures/commerce_refund_receipt_recovery_v1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `validation/2026-11-30-plan-commerce-refund-receipt-recovery/README.md`

## Scope

The evidence is source-informed and process-local. External Commerce
acceptance is `UNVERIFIED`. Product policy, provider facts, legal and
accounting effects, and economic finality are `UNDETERMINED`. It covers mock
acceptance and in-memory receipt recovery. Cross-process durability, live
provider behavior, real funds, public endpoints, Sui testnet/mainnet and
production runtime are outside the test scope.

The replay found no contract violations or contract-undefined behavior.
The standalone HTTP and readiness suite and the Move, disposable chain,
and ZK workflow jobs were outside the local check scope.
