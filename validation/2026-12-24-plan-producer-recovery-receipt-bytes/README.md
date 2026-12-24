# Receipt recovery at the canonical UTF-8 limit

Task `plan-producer-recovery-receipt-bytes` comes from the supervisor's planner run `1798077815`, with no issue or repository task document. The governing [fixture decision](../../docs/decisions/COMMERCE_RESALE_READ_TRANSPORT.md) limits retained receipts to 65,536 bytes.

## Coverage before this change

The first three rows refer to [offline gate tests](../../integration_gate/test_offline_limits.py).

| Evidence | Coverage |
| --- | --- |
| `RecoveryRetentionBoundaryTests.test_published_recovery_retention_boundary` | Sufficient for oldest-first eviction at 128 receipts. |
| `RecoveryIdentityLimitTests.test_published_recovery_identity_limit` | Sufficient for 2,048 identities and acceptance after index exhaustion. |
| `RecoveryRequestShapeTests.test_published_recovery_request_shapes` and `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` | Sufficient for selector shapes and response variants. |
| [HTTP suite](../../integration_gate/test_http_gate.py) `ResaleReadTransportTests.test_recovery_eviction_and_capacity_fail_closed` | Partial coverage using reduced count limits and sockets. |
| Exact byte triplet, multibyte sizing, isolation of other receipts after oversize | Uncovered. |

## Observed behavior

`RecoveryReceiptBytesTests.test_published_recovery_receipt_bytes` runs the real clock command once per write on one socket-free gate. The first reply serves as the shared base for the [portable recipe](../../sdk/conformance/vectors/commerce-recovery-receipt-bytes.vectors.json). Each later FSM reply matches that base with its own logical time. Only the test wrapper adds padding before the worker records acceptance. Python measures compact sorted JSON encoded as UTF-8. Node independently reconstructs it using `independentCanonical` and `Buffer.byteLength`.

| Write | Complete receipt | Write result | Both selectors with the cut at position 4 |
| --- | --- | --- | --- |
| 1 | Ordinary control | 200, applied | Exact first receipt |
| 2 | 65,535 bytes | 200, applied | Exact first receipt |
| 3 | 65,536 bytes | 200, applied | Exact first receipt |
| 4 | 65,537 bytes | 200, applied | Bare UNKNOWN |

All four idempotency keys appear in journal order. Both oversized cut requests also return bare UNKNOWN. All recovery replies deny retry. The page, eight lookups and two cut requests pass the pinned schemas, report read-only dispatch and preserve the complete FSM snapshot.

`test_recovery_receipt_bytes_negative_controls` shows that counting characters or escaped Unicode at the inclusive limit produces 65,538 or 65,533 actual bytes. It rejects a same-size receipt substitution, false acceptance and retry authority. The Node companion test also rejects a shifted target, omitted selector and changed logical time. See the [replay guide](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md).

No contract violation observed. This source-informed characterization leaves ordinary catalogue reachability unestablished. It makes no durability, cross-process recovery, external provider, legal, accounting, privacy or economic finality claim. Unsupported surfaces remain `HOLD_SEMANTIC`.

## Local evidence

Python 3.12.15 and Node 24.24.0. The supervisor barred network operations, so no fetch ran. Cached `origin/main` and branch `agent/kix-plan-producer-recovery-receipt-bytes` HEAD both resolved to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428` before and after. Implementation is uncommitted. Final delivery SHA, non-author A2 review, exact-head KTX and KIX run IDs and conclusions, merge and post-merge checks remain pending supervisor delivery. No hosted, live listener, Rust build, Move or ZK jobs ran.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoveryReceiptBytesTests` | 2 passed |
| `node --test --test-name-pattern='published recovery receipt bytes' sdk/conformance/conformance.test.mjs` | 1 passed |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 91 passed |
| `npm --prefix sdk run conformance` | 73 passed |
| `npm --prefix sdk run verify-compat` | Passed for read-model-reference-1 |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed with SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` |
| `python3.12 -B scripts/check_<name>.py` plain and with `--self-test` for `openapi_contract`, `integration_gate_openapi`, `sdk_client` | Six passed, 94 commands |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check and 7 tests passed |
| Every Python command under **Stdlib offline document checks** in [protocol.yml](../../.github/workflows/protocol.yml) with `python3.12 -B`, excluding only the live `check_loopback_host.py` probe | 88 of 92 passed initially. Interface-map pins and the missing validation index entry failed plain and self-test checks. |
| `python3.12 -B scripts/check_<name>.py` plain and with `--self-test` for `commerce_consumer_interface_map`, `consumer_read_registry_consistency`, `docs_index`, `commerce_journey_read_coverage`, `resale_read_sdk_boundary` | All ten passed after indexing and refreshing source pins, including all four prior failures |
| `PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed |
| `git rev-parse HEAD origin/main HEAD:reference/v0.3-rc1`, `git hash-object` on locked files (also with `--no-filters` after), `git diff --check HEAD` and scoped `git diff --exit-code HEAD` | Clean protected paths. Kernel lib and quarantine test matched before and after at `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git ls-tree -r --name-only HEAD reference/v0.3-rc1` and byte comparison with `git show HEAD:<path>` | All 108 files match tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

## Changed paths

- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-recovery-receipt-bytes.vectors.json`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `validation/2026-12-24-plan-producer-recovery-receipt-bytes/README.md`
- `docs/README.md` adds the required validation index link.
- `docs/status/COMMERCE_CONSUMER_INTERFACE_MAP_V1.json` refreshes the guide hashes only.
- `docs/status/CONSUMER_READ_REGISTRY_CONSISTENCY_V1.json` refreshes the interface map hash only.
