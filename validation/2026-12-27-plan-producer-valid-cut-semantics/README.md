# plan-producer-valid-cut-semantics

Integration step 1, audit floor A2. The supplied node specification from planner
run `1798338612` is the task input. There is no issue or task file.
Local `origin/main` and branch `agent/kix-plan-producer-valid-cut-semantics`
HEAD both resolve to `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor
prohibited network operations, so remote freshness is unverified. Changes are
uncommitted. Implementation and final SHAs, independent review and exact-head
KTX and KIX workflow IDs and conclusions remain pending. No merge occurred.

## Coverage before the change

All Python cases below live in `integration_gate/test_offline_limits.py`.

| Requirement | Coverage | Existing test |
| --- | --- | --- |
| Minimum permits current view | Sufficient individually | `ResalePointWatermarkTests.test_minimum_watermarks_on_bound_point_reads` |
| Earlier cut excludes later receipt | Sufficient individually | `CommerceGateDispatchTests.test_resale_commit_recovery_handoff` |
| Same earlier cut across routes | Missing | `WatermarkRefusalPairTests.test_same_settlement_watermark_on_point_read_and_recovery` starts at commit |
| Both selectors and original receipt | Partial | `RecoveryActionBindingTests.test_published_recovery_action_binding` |
| State and journal isolation | Partial | `ReadRecoveryIsolationTests.test_published_read_recovery_isolation` |
| Detect conflation | Missing | No paired stale-view and premature-disclosure controls |

The [replay](../../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md#one-valid-settlement-cut-before-commit)
checks two captures and five lookups on one in-memory gate. The new SDK test
pins the companion inventory, fixture hashes, bindings, schemas and grant.
No contract discrepancy or undefined behavior surfaced. External Commerce
acceptance remains `UNVERIFIED`. Production visibility, privacy, provider facts,
legal and accounting effects and economic finality remain `UNDETERMINED`.
This evidence makes no durability or production execution claim.

## Local verification

Python 3.12.15 and Node 24.24.0. Commands ran from the repository root unless indicated.

| Command | Result |
| --- | --- |
| `python3.12 -B -m unittest -v integration_gate.test_offline_limits.ValidCutSemanticsTests` | 1 passed, including three detached negative controls |
| `node --test --test-name-pattern='published valid cut semantics\|published watermark refusal pair' sdk/conformance/conformance.test.mjs` | 2 passed, including the existing test sharing the binding checks |
| `python3.12 -B -m unittest integration_gate.test_offline_limits` | 90 passed |
| `npm --prefix sdk run conformance` | 73 passed |
| `npm --prefix sdk run verify-compat` | `ok=true` for `read-model-reference-1` |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | `ok=true`, SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` |
| `python3.12 -B scripts/check_${check}.py` and the same with `--self-test` for `docs_index`, `ci_test_discovery`, `openapi_contract`, `integration_gate_openapi`, `sdk_client`, `producer_qualification_tuple`, `consumer_read_registry_consistency`, `resale_read_sdk_boundary` | All 16 invocations passed |
| `python3.12 -B scripts/verify_runtime_architecture.py` and `python3.12 -B scripts/test_runtime_architecture.py` | Architecture passed, 7 tests passed |
| `cargo fmt --all -- --check` in `runtime/` | Passed |
| `cargo test --offline --locked -p kix-kernel`, `cargo clippy --offline --locked -p kix-kernel --all-targets -- -D warnings`, `cargo tree --offline --locked -p kix-kernel --edges normal` in `runtime/` | Each exited 101 before compilation. The offline index lacks `duckdb` for `kix-analytics-audit`. |
| `cargo generate-lockfile --offline` then the same three kernel commands in a temporary two-crate workspace under `.local/` | Symlinked original crate inputs, compared both generated package records against `runtime/Cargo.lock`. 139 tests passed, Clippy passed, only `kix-types` under the kernel. This excludes full workspace resolution. |
| `git rev-parse origin/main HEAD`, `git hash-object` on both locked files, `git diff --exit-code HEAD -- reference/v0.3-rc1` and `git ls-files --others reference/v0.3-rc1` | Initial base and protected files matched. Final raw blob and tree checks below. |
| `git hash-object --no-filters`, `git ls-tree -r --name-only HEAD reference/v0.3-rc1` and byte comparison with `git show HEAD:<path>` | Both locked blobs unchanged. All 108 frozen files matched tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b`. |
| `git diff --check HEAD`, `git diff --exit-code HEAD -- reference/v0.3-rc1 .aiops docs/tasks runtime sdk/compat .github` and `git status --short --untracked-files=all` | Clean checks and six intended paths |

Locked blobs before and after

- `runtime/crates/kix-kernel/src/lib.rs` — `69564b166f0c27f9af5d8422f0a466b18d74c20f`
- `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` — `b607996c83a119c349f1cc90469ac1ba82764e20`

## Changed paths

- `docs/README.md`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `integration_gate/test_offline_limits.py`
- `sdk/conformance/conformance.test.mjs`
- `sdk/conformance/vectors/commerce-valid-cut-semantics.vectors.json`
- `validation/2026-12-27-plan-producer-valid-cut-semantics/README.md`
