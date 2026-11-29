# Commerce resale buyer presentation and venue credential evidence

## Task and base

- Node `plan-commerce-resale-entry-evidence`, supplied as the builder task and design plan in the session. Planner run `1795940984`.
- Branch `agent/kix-plan-commerce-resale-entry-evidence`. Starting branch HEAD and cached `origin/main` both resolved to `bbc3b2d19e70d5994316c6a384bf24009732db85`, matching the design base.
- Implementation and final task head are pending supervisor commit. Merge commit and post-merge verification are inapplicable at builder handoff.

## Observed results

The socket-free gate replays all 13 accepted steps through `admission-adopt`
and compares each complete receipt with the existing temporal receipt.
At that checkpoint both requests present `issue-1` as `buyer-2` at version 2.
The resale route reports `matches_current_right=true`, holder `buyer-2` and
version 2. The venue local-call reports `fresh=false` and `STALE_VERSION`.
Its credential still records `buyer-1` at issued version 1. Both reads report
`venue_credential_reissued=false` and preserve the full state and canonical
accepted journal bytes of reservation, resale, admission, settlement and credit.

The original `authorize-old` and `authorize-transferred` attempts each return
422 with `{"error":"STALE_VERSION","rejected":true}`. Both preserve the accepted
journals. The admission and reservation journals record zero `consume` entries,
and both consume IDs are null. A detached control predicts admission success
from the true resale match. The outcome comparator rejects the prediction.

The [paired fixture](../../reference/booking_resale_admission/fixtures/commerce_resale_entry_evidence_v1.json)
includes complete response envelopes, per-read before and after journal
digests, and original input and outcome pointers for payment, issuance,
resale payment, transfer, admission adoption and both authorization attempts.
The [companion index](../../docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json)
resolves both response pointers and both unique four-field transport keys
with their respective grants. The 438 indexed write steps retain their
existing qualification.

## Coverage mapping

| Requirement | Existing coverage | Evidence added here |
|---|---|---|
| Transferred holder match and stale credential | Partial. `integration_gate/test_http_gate.py` contains `ResaleReadTransportTests.test_bound_companion_visibility_freshness_and_nonmutation`. `test_commerce_credential_read_after_resale_vectors.py` covers the venue read for buyer-1 at version 1. | One gate compares both buyer-2/version-2 responses at the same checkpoint. Each read uses its own digest input and source journal watermark. |
| Transferred authorization refusal | Sufficient. `CommerceTemporalVectorTests.test_transfer_stale_presentations` covers both `STALE_VERSION` refusals. | The paired replay resumes the original two attempts and resolves their existing rejection evidence. |
| Journals, credential reissuance and consumption | Partial. `test_resale_fsm.py::test_transfer_is_idempotent_and_does_not_reissue_a_credential` covers transfer, and the credential-read vectors cover preservation in the older-holder read. | Before and after assertions cover every machine for each read. The paired replay checks reissuance and zero consumptions through both refusals. |
| False admission inference | Gap for this pair. | A detached control fails when it predicts admission success from the resale holder match. |
| Read resolution and grants | Gap for this pair. The producer transport table already publishes both binding rows. | The companion index validates key uniqueness, raw pins, route/manifest association and grants. Detached controls reject swapped responses, bindings, manifests and routes, and a broadened grant. |

## Input pins

| Source | SHA-256 | Git blob |
|---|---|---|
| `commerce_temporal_inputs_v1.json` | `e4908638e90776c4dec9e95ed934faf74b6a81d354e54ce49bfc60706d0114e2` | `2d97cc52314624e903e06d26b5c5b56d746221a5` |
| `commerce_temporal_receipts_v1.json` | `95151db08cf216973c879c4603bb300d9207119570c41aa62e325d12472c004d` | `7e8a2e075e08503346b237c04e28463036f38f2e` |
| `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` | `53a1a038087148ce72700251c0d56685b03d97dd2b1b36e3e0ded8dcccb88280` | `335ff159a2b9f23b9c63536075e10767180e887e` |

The resale manifest digest is
`a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` and
the local-call manifest digest is
`3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8`.
The companion checker hashes the manifest bytes and the corresponding
profile bytes. The local-call row carries `none` and `HOLD_SEMANTIC`.
The resale row carries `local fixture resale reads only`.

## Verification

Commands ran from the repository root with Python 3.12.15, Node 24.22.1
and Rust 1.98.1. The source probe and the new gate test ran with sockets
disabled. The full Commerce discovery suite also ran its existing local
loopback tests.

| Command | Actual result |
|---|---|
| `git status --short --branch` and `git rev-parse HEAD refs/remotes/origin/main` | Clean starting branch. Both refs matched the design base. |
| `sha256sum reference/booking_resale_admission/fixtures/commerce_temporal_* docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` and `git hash-object` on the same paths | Matched the input pins above. |
| `python3.12 -B -` with the source replay probe and fixture assembler | Both passed. The probe matched all 13 accepted receipts and both refusals. The assembler checked read preservation and wrote the one fixture and companion lookup. |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_resale_entry_evidence` | Passed 1 test. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p 'test_commerce_companion_evidence_index.py'` | Passed 19 tests. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Passed 22 tests. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission` | Passed 1,113 tests. |
| `npm --prefix sdk run conformance` | Passed 34 tests. |
| `npm --prefix sdk run verify-compat` | Verified the `read-model-reference-1` manifest. |
| `python3.12 -B scripts/check_docs_index.py` and the same command with `--self-test` | Both passed. 495 scanned, 460 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and the same command with `--self-test` | Both passed. The self-test detected all 18 controls. |
| `python3.12 -B validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` and the same command with `--self-test` | Both passed. All 13 historical reads remain `NOT_BOUND`. The self-test detected all 10 controls. |
| `python3.12 -B scripts/check_producer_qualification_tuple.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_openapi_contract.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py` and the same command with `--self-test` | Both passed. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Architecture and dependency gate passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | Passed 7 tests. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed against the checkout. |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101 during offline workspace resolution. The cache lacks the analytics crate's `duckdb` dependency. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Exit 101 for the same missing cache entry. |
| `cargo tree --offline --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 101 for the same missing cache entry. |
| `cargo generate-lockfile --offline --manifest-path "$probe/runtime/Cargo.toml"` | Passed in a temporary two-crate workspace. A Python byte check verified both crate copies and the generated lockfile's package records against the checkout. |
| `cargo test --offline --manifest-path "$probe/runtime/Cargo.toml" -p kix-kernel --locked` | Passed 139 tests. |
| `cargo clippy --offline --manifest-path "$probe/runtime/Cargo.toml" -p kix-kernel --all-targets --locked -- -D warnings` | Passed. |
| `cargo tree --offline --manifest-path "$probe/runtime/Cargo.toml" -p kix-kernel --edges normal --locked` | Passed. `kix-types v0.0.0` was the sole normal dependency. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | Both locked blobs matched before and after the work. |
| `git rev-parse HEAD:reference/v0.3-rc1` and `python3.12 -B -` using `git ls-tree -rz HEAD -- reference/v0.3-rc1` and raw Git blob hashing | All 108 working-tree files matched the frozen tree before and after the work. |
| `git diff --check` and `git status --porcelain=v1 --untracked-files=all` | Whitespace check passed. Status listed the seven deliverable paths below. |

`$probe` denotes the temporary directory created and cleaned up by the
Python `TemporaryDirectory` runner under `.local/`. It contained byte-identical
copies of `kix-kernel` and `kix-types`, with workspace resolver 2. The
isolated results cover those crates. The exact checkout Cargo commands
remain blocked at offline dependency resolution.

## Changed files

- `reference/booking_resale_admission/fixtures/commerce_resale_entry_evidence_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-11-29-plan-commerce-resale-entry-evidence/README.md`

## Preservation

- Kernel source blob `69564b166f0c27f9af5d8422f0a466b18d74c20f`.
- Quarantine test blob `b607996c83a119c349f1cc90469ac1ba82764e20`.
- Frozen reference tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`.

## Limits and outstanding gates

The inputs, clocks and outcomes are synthetic and source-informed. The
evidence covers one in-process replay. External Commerce acceptance is
`UNVERIFIED`. Product policy, provider facts, legal and accounting effects,
and economic finality remain `UNDETERMINED`. The test covers neither
venue entry nor production behavior, live funds, real provider calls,
chain execution, durable recovery or cross-host guarantees.

Contract violations and contract-undefined behavior observed here are both
zero. The supervisor's network restriction prevented a fetch and hosted CI
lookup, so remote freshness remains unverified. KTX and KIX exact-head CI
run IDs, statuses and conclusions are unavailable for the uncommitted
delivery. A2 non-author review remains outstanding.
