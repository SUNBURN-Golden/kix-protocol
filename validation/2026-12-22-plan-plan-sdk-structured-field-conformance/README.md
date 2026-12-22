# SDK structured field conformance

Task `plan-plan-sdk-structured-field-conformance` follows the supervisor node specification from planner run `1797918405`. No issue or repository task document. Local `origin/main`, base and unchanged builder HEAD were `51eb6daf67e7b69cc47794eb53a28ffb5d215761`. The offline supervisor prohibited fetch and publication. Commit, final head, A2 review, exact-head KTX and KIX workflow IDs and conclusions, and any merge evidence remain with the supervisor.

## Scope and prior coverage

The [suite](../../sdk/conformance/conformance.test.mjs) and [standalone vector](../../sdk/conformance/vectors/command-structured-fields.vectors.json) are the test changes. This record and the [docs index](../../docs/README.md) complete the changed paths.

| Requirement | Existing evidence | Added evidence |
|---|---|---|
| Catalogue pins | Sufficient in `catalogue pin matches the contract-only OpenAPI and the source contract` and numeric boundary inventory | Shared pin and unbound-vector checks |
| Structured inventory | Uncovered by numeric and bounded-string inventory | Compare generated properties and required lists with OpenAPI and the FSM source for 44 commands. Reject missing, extra and duplicate rows and missing or duplicate classes. |
| Valid values | Partial in `every catalogue command accepts a minimal body and rejects schema violations` | Both booleans, empty and populated arrays and objects. Check one complete envelope, unchanged caller input and opaque result identity. |
| Wrong types and nulls | Partial in minimal bodies and Commerce `nullable body fields` | Per-field `CatalogueRejection` with `WRONG_TYPE`, unchanged input and zero calls |
| Distribution order | Sufficient for five existing examples in Commerce `distribution order` and Python `CommerceGateDispatchTests.test_distribution_order` | Substitute those inputs for populated array and string. Add empty array, number, boolean, object and null. |

The three `command structured field conformance` tests cover three pairs of `gate_roles` and `resale_allowed`, settlement `policy` and `order`, and credit `face`. All nine are required and non-nullable. The expanded matrix has 21 accepted inputs and 51 rejections.

The schemas impose no item or nested business constraints here. The handler refuses duplicate recipients with `DISTRIBUTION_ORDER_DUPLICATE` and missing or unknown recipients with `DISTRIBUTION_ORDER_MISMATCH` after SDK structural acceptance. No new contract violation or undefined behavior observed. Synthetic values imply no role, policy, allocation or credit approval. Product values remain `UNDETERMINED`. The companion grants nothing and preserves `HOLD_SEMANTIC` and existing limited Commerce grants. No production, external service or durability testing.

## Local verification

Node 24.24.0. Each checker marked “both” ran once as shown and once with `--self-test`.

| Command | Result |
|---|---|
| `git rev-parse origin/main HEAD`, `git status -sb` | Same SHA above, clean start on `agent/kix-plan-plan-sdk-structured-field-conformance` |
| `node --test --test-name-pattern='command structured field conformance\|Commerce grant lookup' sdk/conformance/conformance.test.mjs` | 18 passed, including rerun with expanded case counts |
| `python3 -B -m unittest -v integration_gate.test_offline_limits.CommerceGateDispatchTests.test_distribution_order` | 1 passed |
| `npm --prefix sdk run conformance` | 75 passed, none skipped |
| `npm --prefix sdk run verify-compat` | Passed for `read-model-reference-1` |
| `python3 -B scripts/check_sdk_client.py` | Both passed, 94 commands |
| `python3 -B scripts/check_openapi_contract.py` | Both passed, 44 FSM commands |
| `python3 -B scripts/check_producer_qualification_tuple.py` | Both passed |
| `python3 -B scripts/check_producer_tuple_delta.py` | Both passed |
| `python3 -B scripts/check_sdk_compat_manifest_evidence_map.py` | Both passed |
| `python3 -B scripts/check_docs_index.py` | Both passed |
| `python3 -B scripts/check_ci_test_discovery.py` | Both passed |
| `python3 -B scripts/verify_runtime_architecture.py` | Passed |
| `python3 -B scripts/test_runtime_architecture.py` | 7 passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Offline resolution failed, exit 101 |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Same resolution failure |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Same resolution failure |
| `git diff --check` and `git diff --exit-code HEAD -- reference/v0.3-rc1 sdk ':!sdk/conformance/conformance.test.mjs' docs/contracts .aiops docs/tasks runtime .github` | Clean, protected tracked bytes unchanged |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` respectively |

Cargo ran with `CARGO_NET_OFFLINE=true`. The local registry lacks `duckdb` required by workspace member `kix-analytics-audit`. For supplemental verification a temporary resolver-2 workspace used copies of the two crate manifests and linked the original source, tests and examples for `kix-kernel` and `kix-types`. The first attempt lacked the examples link and failed `locked_sources_and_new_harness_sources_are_identified`. After including examples, `cargo generate-lockfile`, `cargo test -p kix-kernel --locked` (139 passed), `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings` and `cargo tree -p kix-kernel --edges normal --locked` (only kix-types) all passed. Temporary workspaces were removed. Repository-lockfile verification still requires a populated dependency cache.
