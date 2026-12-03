# Commerce replacement admission reads

Task `plan-commerce-replacement-admission-reads` uses the supervisor-supplied
node brief and design from planner run `1796280889`. The node has no GitHub
issue or task document under `docs/tasks/`. Branch
`agent/kix-plan-commerce-replacement-admission-reads` and cached
`origin/main` both resolved to `206ddaee19ab2f1478f000055a120c1b09112fa4`
at start. Remote freshness is unverified under the supervisor's network
restriction.

## Coverage

| Requirement | Existing coverage at the base | Evidence added |
|---|---|---|
| Original authorization, expiry, replacement and exact crossed presentations | Sufficient. `CommerceReplacedAdmissionBindingVectorTests.test_complete_output_bytes_and_references` pins the 15 writes, including the expired consume, both crossed refusals and the successful consume. | The socket-free gate replay compares the complete result of every write, then reads both projections at the five selected checkpoints. |
| Current authorization, right version and both journal watermarks in the paired local-call responses | Partial. `CommerceGateDispatchTests.test_paid_expiry_reads` covers routed booking observations and `test_admission_read_after_loss` covers routed admission observations in other histories. The replacement receipts carry diagnostic views. | Ten complete local-call observations match those views. Both refusals preserve the complete read responses from replacement, including the journal watermarks. The successful consume advances the right to version 2 and appends one matching entry to each bound journal. |
| Isolation of each read | Partial. Existing socket-free tests compare journal and state before and after individual queries in other histories. | Each of the ten calls preserves canonical state and complete accepted journals for reservation, admission, resale, settlement and credit. |
| Navigate the read evidence and reject swapped checkpoints | Gap. The prior index covers the replacement write pack. | Five read pairs resolve both binding rows, the replay symbol, the checkpoint outcome, the authorization receipt and the original payment and issuance. The detached control swaps both observation maps, updates the fixture pins and fails on the original authorization's pinned booking result. |

Both local-call bindings carry `grants: "none"` and `HOLD_SEMANTIC`.
The replay follows the existing admission contract and exposed no contract
violation or undefined behavior.
[Admission contract](../../docs/contracts/BOOKING_RESALE_ADMISSION_GATES.md) ·
[Read mapping](../../docs/contracts/READ_MODEL_QUERIES.md)

## Changed paths

- `reference/booking_resale_admission/fixtures/commerce_replacement_admission_reads_v1.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.json`
- `reference/booking_resale_admission/test_commerce_companion_evidence_index.py`
- `docs/status/COMMERCE_COMPANION_EVIDENCE_INDEX_V1.md`
- `docs/README.md`
- `validation/2026-12-03-plan-commerce-replacement-admission-reads/README.md`

## Local verification

Python commands ran from the repository root with Python 3.12.15,
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`.
`$bra` below is `reference/booking_resale_admission`.

| Command | Actual result |
|---|---|
| `python3.12 -B /tmp/kix-replacement-capture.py` | Exit 0. Captured ten actual HTTP 200 responses through the in-process route and compared each result with its pinned diagnostic view. Wrote the read fixture and appended the five index rows. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits.CommerceGateDispatchTests.test_replacement_admission_reads` | Exit 0. One test passed across 15 writes and ten reads. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_replaced_admission_binding_vectors.py` | Exit 0. One test passed over all 15 write outcomes. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra" -p test_commerce_companion_evidence_index.py` | Exit 0. All 33 tests passed, including the detached swap control. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | Exit 0. All 49 tests passed. |
| `python3.12 -B -m unittest integration_gate.test_http_gate readiness.test_faults` | Exit 0. All 156 tests passed, with disposable loopback calls and a resource warning for an unclosed file in the test harness. |
| `python3.12 -B -m unittest discover -s "$bra" -t "$bra"` | Exit 0. All 1,127 tests passed, including the existing disposable loopback smoke test. |
| `python3.12 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` for `settlement_f01_f03`, `credit_advance_f04`, `ai_delegation`, `token_reward`, `provider_facts`, `payment_effects` and `economics` | All exited 0. Passed 225, 382, 182, 397, 86, 28 and 99 tests respectively. |
| `python3.12 -B scripts/check_docs_index.py` and repeat with `--self-test` | Both exited 0. 535 documents scanned, 500 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py` and repeat with `--self-test` | Both exited 0. Nine reference suites, eight Node tests and four Python modules reached. All 18 negative controls passed. |
| `python3.12 -B scripts/check_read_model_source_map.py` and repeat with `--self-test` | Both exited 0. Verified 13 queries and 147 citations. |
| `python3.12 -B scripts/check_openapi_contract.py` and repeat with `--self-test` | Both exited 0. Checked 94 commands, including 10 reads. |
| `python3.12 -B scripts/check_integration_gate_openapi.py` and repeat with `--self-test` | Both exited 0. Checked 94 commands and the local endpoint constraints. |
| All 69 commands in the [workflow's stdlib offline document check block](../../.github/workflows/protocol.yml), run as `python3.12 -B` | All exited 0. This includes the documents, discovery and source map checks listed separately above, the BRA evidence map and the Cargo cache inventory. |
| `python3.12 -B scripts/verify_runtime_architecture.py` | Exit 0. The architecture and declared dependency gate passed. |
| `python3.12 -B scripts/test_runtime_architecture.py` | Exit 0. All seven tests passed. |
| `python3.12 -B scripts/verify_commerce.py --report /tmp/kix-replacement-commerce.json` | Exit 0, `PASS`. The calculation-only report recorded zero external calls. |

### Rust workflow equivalents

The pinned Rust 1.98.1 toolchain ran with `CARGO_NET_OFFLINE=true`. The
workspace requires `duckdb` for `kix-analytics-audit`. Offline resolution
stopped before compilation for the repository manifest. The cache inventory
found 16 of 378 registry archives. A temporary
six-crate mirror used the same toolchain, byte-identical local crate trees,
and matching package records from `runtime/Cargo.lock`. The mirror covers
`kix-types`, `kix-feature-semantics`, `kix-feature-ir`, `kix-kernel`,
`kix-kernel-v5` and `kix-delegated-exec`.

| Command | Repository workspace | Six-crate mirror |
|---|---|---|
| `cargo fmt --all -- --check` | Exit 0. | Exit 0. |
| `cargo test --offline --locked -p kix-kernel` | Exit 101, `duckdb` unavailable. | Exit 0. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` | Exit 101, `duckdb` unavailable. | Exit 0. |
| `cargo tree --offline --locked -p kix-kernel --edges normal` | Exit 101, `duckdb` unavailable. | Exit 0. The sole normal dependency is `kix-types`. |
| `cargo test --offline --locked --workspace` | Exit 101, `duckdb` unavailable. | Exit 0. |
| `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` | Exit 101, `duckdb` unavailable. | Exit 0. |
| `sha256sum Cargo.lock crates/kix-kernel/src/lib.rs crates/kix-kernel/tests/transitions.rs` | Exit 0. Produced the three KTX input digests. | Exit 0. |

Mirror preparation used `python3.12 -B /tmp/kix-replacement-rust-mirror.py`,
`CARGO_NET_OFFLINE=true cargo generate-lockfile --manifest-path /tmp/kix-replacement-rust-mirror/runtime/Cargo.toml --offline`,
and `python3.12 -B /tmp/kix-replacement-lock-verify.py`. All three
commands exited 0. The mirror excludes `kix-bcs1` and
`kix-analytics-audit`.

### Preservation

| Command | Actual result |
|---|---|
| `git rev-parse HEAD refs/remotes/origin/main` before and after | Both refs matched the recorded base. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` before and after | The blobs matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git rev-parse HEAD:reference/v0.3-rc1 refs/remotes/origin/main:reference/v0.3-rc1` | Both trees matched `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `find reference/v0.3-rc1 -type f -print0 \| sort -z \| xargs -0 sha256sum`, then `cmp` | All 108 file checksums matched before and after. Inventory SHA-256 `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b`. |
| `git diff --exit-code HEAD -- runtime reference/v0.3-rc1 .aiops docs/tasks .github docs/contracts sdk`, plus `git ls-files --others --exclude-standard --` for the same paths | Exit 0 and empty output. |
| `python3.12 -B /tmp/kix-replacement-preservation.py`, `git diff --check` and `git status --short --branch --untracked-files=all` | Exit 0. The 19 packs, 438 write entries and 39 prior read pairs are byte-identical. Seven changed paths. |
| `git hash-object` and `sha256sum` on the new observation fixture | Git blob `1e23dc3b146c7bb01d093087359f4df8187256c4`, SHA-256 `4e34bcd57ea95a6fffbe728ada5d5d931413ceb4a7831e26bb1148bf17f41961`. |

## Delivery boundaries

The patch is in the builder worktree. The implementation and final task
commit SHAs, merge SHA, and exact-head KTX and KIX workflow run IDs, statuses
and conclusions are pending publication. A2 non-author review and exact-head
CI remain delivery gates. Hosted bootstrap, the SDK workflow, Move, local
chain and ZK stages fall outside the local equivalents for the touched paths.
The GitHub network restriction required using cached `origin/main` in place
of the startup fetch. Whole-workspace Rust compilation still requires the
missing offline dependencies.

The evidence covers synthetic fixture inputs and in-memory journals.
External Commerce acceptance remains `UNVERIFIED`. Privacy, product
policy, provider facts, legal and accounting treatment, and economic finality
remain `UNDETERMINED`. External Commerce execution, venue admission,
production services, real funds and provider calls, chain execution, durable
recovery and distributed fencing are outside this replay.
