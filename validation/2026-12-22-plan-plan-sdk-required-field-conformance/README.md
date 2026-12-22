# plan-plan-sdk-required-field-conformance

Input was the supervisor's node specification and design from planner run
1797907901, with no issue or separate task file. The local origin/main and
starting HEAD on agent/kix-plan-plan-sdk-required-field-conformance both read
`af9809ba0873e4d396830f294415ddecd1efcc30`. The offline supervisor rule
precluded fetch and publication. Remote freshness is unverified. Implementation
and final commit IDs, independent A2 review, and exact-head KTX and KIX workflow
IDs and results are pending. No merge or post-merge evidence applies.

## Changed paths and coverage

- `sdk/conformance/conformance.test.mjs` shares catalogue pin checks with the numeric suite and adds five required-field tests.
- `sdk/conformance/vectors/command-required-fields.vectors.json` records ordered, non-normative action, field, scope and type tuples.
- `validation/2026-12-22-plan-plan-sdk-required-field-conformance/README.md` records this run.

In the test module, “catalogue pin matches the contract-only OpenAPI and the
source contract” sufficiently covered schema identity. “every catalogue command
accepts a minimal body and rejects schema violations” partially covered this
matrix through required[0]. Numeric and bounded string tests covered their
boundaries. Exhaustive required-key mutations and detection of an incomplete
inventory were uncovered. Published point queries retain separate coverage
(10 actions and 14 required fields excluded).

| Matrix | Expected | Observed |
|---|---:|---:|
| Core actions / required occurrences | 40 / 209 | 40 / 209 |
| FSM actions / required occurrences | 44 / 211 | 44 / 211 |
| Valid, one unchanged dispatch each | 420 | 420 |
| Omitted, MISSING_REQUIRED, zero calls | 420 | 420 |
| Incompatible, WRONG_TYPE, zero calls | 420 | 420 |

The checker independently enumerates generated schemas. Removing
`settlement_initiate.idempotency_key` in memory produced the expected missing-pair
diagnostic. Every case uses a fresh minimal body and counting client. All 40
domain fields failed schema validation before domain equality for both faults.
For `observe_recovery.allocationId`, explicit null dispatched, omission failed
the required check and integer 1 failed type validation.

## Local evidence

Node v24.24.0. Commands ran from the repository root unless indicated.
Cargo checks used CARGO_NET_OFFLINE=true.

| Command | Result |
|---|---|
| `node --test --test-name-pattern='command required field conformance' sdk/conformance/conformance.test.mjs` | 5 passed |
| `npm --prefix sdk run conformance` | 77 passed, 0 skipped |
| `npm --prefix sdk run verify-compat` | ok, read-model-reference-1, manifest SHA-256 3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8 |
| `python3 -B scripts/check_sdk_client.py` | Pin and regeneration checks passed, 94 commands |
| `python3 -B scripts/check_sdk_client.py --self-test` | Passed |
| `python3 -B scripts/verify_runtime_architecture.py` | Architecture and dependency gate passed |
| `python3 -B scripts/test_runtime_architecture.py` | 7 passed |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Blocked during offline resolution of duckdb for kix-analytics-audit |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Same dependency blocker |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Same dependency blocker |
| `git diff --check` and `git status --short --untracked-files=all` | Clean whitespace, only the three paths above |

For a local fallback, a temporary workspace under the worktree used resolver 2
and symlinks to the existing kix-kernel and kix-types crate contents, including
their manifests. The following ran there before automatic temporary-directory
cleanup. Verification with the repository lockfile remains pending in an
environment with the complete dependency cache.

| Temporary workspace command | Result |
|---|---|
| `cargo generate-lockfile` | Passed locally |
| `cargo test -p kix-kernel --locked` | 139 passed |
| `cargo clippy -p kix-kernel --all-targets --locked -- -D warnings` | Passed |
| `cargo tree -p kix-kernel --edges normal --locked` | Only kix-types |

## Preservation and limits

Before and after, `git hash-object` returned the mandated blobs for
`runtime/crates/kix-kernel/src/lib.rs` (69564b166f0c27f9af5d8422f0a466b18d74c20f)
and `runtime/crates/kix-kernel/tests/quarantine_capacity.rs`
(b607996c83a119c349f1cc90469ac1ba82764e20).
The initial worktree was clean. A final `git diff --exit-code HEAD -- . ':(exclude)sdk/conformance/conformance.test.mjs'`
confirmed all other tracked paths unchanged, including reference/v0.3-rc1,
OpenAPI sources, SDK sources, existing vectors, producer manifests, profiles,
sidecars, generated catalogue (blob 09adec22936f2bdc95fcceff96195190a7e330c2)
and sdk-pin.json (blob b90feb09ec26691f678c25f761d90eb1fd93465d).

No new contract violation or undefined behavior was observed. SD1 remains
open. This source-informed offline structural evidence leaves HOLD_SEMANTIC
and scoped fixture grants unchanged. It establishes no business semantics,
policy values, independent-client qualification, N/N−1 compatibility,
authentication, delivery, durability or production fitness.
