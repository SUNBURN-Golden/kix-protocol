# Recovery selector identity builder validation

## Task and baseline

- Node `plan-producer-recovery-selector-identity`, supplied in the builder request from planner run `1796250250`. The supplied node and design are the task document. The planner log path was absent in this worktree environment. This node has no issue or file under `docs/tasks/`.
- Dependencies `plan-producer-recovery-single-id-conflict` and `plan-producer-read-binding-by-transport`. Audit floor `A2`.
- Branch `agent/kix-plan-producer-recovery-selector-identity`. Cached `origin/main`, the design base and the initial and final Git `HEAD` all match `34295e977225a665be5cc08bc4a862b10e73f5f5`. The supervisor reserved Git publication and network actions. The builder used the cached ref and left an uncommitted worktree.
- Published profile `commerce-resale-read-transport-1` with manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. [Published binding](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json) · [Companion vector](../../sdk/conformance/vectors/commerce-recovery-selector-identity.vectors.json)

## Coverage and observed results

| Requirement | Existing coverage | Builder evidence |
| --- | --- | --- |
| Exactly one selector and no retry authority | Sufficient for the request rule. `RecoveryRequestShapeTests` in `integration_gate/test_offline_limits.py` enumerates selector and evidence shapes. | The new gate replay validates both captures and all eight lookup requests and HTTP 200 replies against the pinned OpenAPI. Every reply grants zero retry authority. |
| First receipt identity and read-only behavior | Partial. `RecoverySingleIdConflictTests` covers reuse on a refused write. `RecoveryGenerationTests` covers matching identifiers on two gates. Both check preservation of the first receipt and journals in their cases. | `RecoverySelectorIdentityTests` accepts clock writes `A/B` and `B/A` with distinct idempotency keys on one gate. Each acceptance adds one resale journal entry and supplies a distinct first receipt. Every capture and lookup preserves the complete fixture state and journals and reports `journalDecision=read_only`. |
| Crossed selectors and cut coverage on one gate | No existing coverage for two accepted writes with the same two strings in opposite roles. | The captures return same-generation resale watermarks at `(journal_entries, logical_time_ms)` of `(1, 1)` and `(2, 2)`. The two first-write selectors return `r1` at both cuts. The two second-write selectors return exactly `{"status":"UNKNOWN","retry_granted":false}` at `cut1` and `r2` at `cut2`. Every accepted reply echoes the complete submitted cut and matches the original canonical UTF-8 receipt bytes. |
| Detect an identifier-text-only consumer | No existing control for the crossed selectors. | A first-write-wins text map predicts `r1` for both `operation_id=B` and `trace_id=A` at `cut2`. The same byte comparator used for positive lookups rejects both predictions against the genuine `r2` replies. |
| Portable recipe, narrow grant and unsupported reads | Sufficient for the published binding and pending reads. `published read binding lookup` and the Commerce grant lookup tests in `sdk/conformance/conformance.test.mjs` cover `HOLD_SEMANTIC` and the seven `NOT_BOUND` product reads. | `published recovery selector identity companion binding` independently checks the pinned inputs, exact binding, write order and keys, capture references and full lookup matrix. It verifies the `local fixture resale reads only` grant and the companion's exclusion from the published manifest and profile lists. |

The replay exposed no contract violation or contract-undefined behavior. The evidence covers one socket-free in-memory fixture gate. Durable and cross-process recovery, write qualification, Commerce rollout and production operation are outside the evidence. Legal, privacy and accounting policy, provider facts and economic finality remain `UNDETERMINED`.

## Local verification

Commands ran from the repository root with Python 3.12.15, Node 24.22.1, npm 11.21.1 and Rust/Cargo 1.98.1. Python used `-B` and test batches exported `PYTHONDONTWRITEBYTECODE=1`.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.RecoverySelectorIdentityTests` | Passed. Two writes, two cut captures, eight lookups and both text-only predictions checked. |
| `node --test --test-name-pattern='published recovery selector identity\|published read binding lookup' sdk/conformance/conformance.test.mjs` | Both tests passed. |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 43 passed. |
| `python3.12 -B -m unittest readiness.test_faults` | 98 passed. |
| `python3.12 -B -m unittest discover -s reference/booking_resale_admission -t reference/booking_resale_admission -p test_commerce_bound_resale_vectors.py -q` | 12 passed. |
| `npm --prefix sdk run conformance` | 45 passed. |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed at the pinned manifest digest. |
| `python3.12 -B scripts/check_integration_gate_openapi.py`, plain and with `--self-test` | Both passed. The catalogue has 94 commands. |
| `python3.12 -B scripts/check_openapi_contract.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_sdk_client.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B scripts/check_docs_index.py`, plain and with `--self-test` | Both passed. The index scanned 528 files, with 493 indexed and 35 allowlisted. |
| `python3.12 -B scripts/check_ci_test_discovery.py`, plain and with `--self-test` | Both passed. Protocol CI reaches `integration_gate.test_offline_limits`. |
| `python3.12 -B scripts/check_read_model_source_map.py`, plain and with `--self-test` | Both passed. |
| `python3.12 -B` harness for all standard-library workflow checkers except the live loopback probe | Interrupted with exit 130 before the buffered summary. The relevant checker invocations were rerun directly with the results above. |
| `python3.12 -B scripts/verify_commerce.py --report <temporary>/commerce.json` and `python3.12 -B scripts/verify_canonical.py --report <temporary>/canonical.json` | Both returned `PASS`. |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture check passed. All seven architecture tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --offline --locked` | Exit 101 during workspace dependency resolution. The local crates.io index lacks `duckdb`, required by `kix-analytics-audit`. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --offline --locked -- -D warnings` and `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --offline --locked` | Both exited 101 at the same dependency resolution step. |
| `cargo test --manifest-path runtime/Cargo.toml --workspace --offline --locked` and `cargo clippy --manifest-path runtime/Cargo.toml --workspace --all-targets --offline --locked -- -D warnings` | Both exited 101 at the same dependency resolution step. |
| `cargo generate-lockfile --offline` and `cargo fmt --all -- --check` in a temporary `kix-kernel` and `kix-types` workspace | Both passed. The crate files matched `HEAD` byte for byte and the two resolved lock records matched `runtime/Cargo.lock`. |
| `cargo test --offline --locked -p kix-kernel` in the temporary workspace | 139 passed, including the locked-source hash test. |
| `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings` and `cargo tree --offline --locked -p kix-kernel --edges normal` in the temporary workspace | Both passed. The sole normal dependency was `kix-types`. |
| `git rev-parse HEAD origin/main`, `git hash-object --no-filters` for both locked files, and `python3.12 -B` byte comparison using `git ls-tree` and `git show` | Both refs match the design base. The locked blobs match before and after work. All 108 frozen files and the five published binding, manifest, profile, OpenAPI and fixture files match `HEAD` byte for byte. |
| `git diff --check HEAD`, protected-path `git diff --exit-code HEAD`, `python3.12 -B` whitespace check on untracked files and `git status --short --branch --untracked-files=all` | All checks passed. Status lists only the six task files. |

## Protected files and handoff

| Protected path | Verified Git object |
| --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |
| `reference/v0.3-rc1/` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |

The six changed paths are `sdk/conformance/vectors/commerce-recovery-selector-identity.vectors.json`, `integration_gate/test_offline_limits.py`, `sdk/conformance/conformance.test.mjs`, `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`, `docs/README.md` and this report.

The closest local kernel checks used detached copies within the worktree because the offline cache lacks the workspace dependency. Full Rust workspace tests and Clippy require the locked cache. The full HTTP, loopback host preflight, storage, Sui, Move and ZK workflow steps were outside this socket-free, offline verification. The temporary kernel workspace, its generated evidence and the commerce and canonical reports were cleaned up.

Implementation and final task commit SHAs, non-author A2 review, and exact-head KTX kernel and KIX protocol CI run IDs, statuses and conclusions are pending supervisor delivery. Merge SHA and post-merge evidence apply after an authorized merge.
