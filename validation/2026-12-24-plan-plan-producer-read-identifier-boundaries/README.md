# Identifier boundaries on the six resale read routes

Node `plan-plan-producer-read-identifier-boundaries` uses the supervisor-supplied task and design in this session. There is no issue or corresponding file under `docs/tasks/`. The local `origin/main` and initial and final branch HEAD on `agent/kix-plan-plan-producer-read-identifier-boundaries` were all `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited network and publication actions, so no fetch or remote freshness check was performed. Changes are uncommitted. Implementation commit, final delivery SHA, KTX and KIX exact-head run IDs and conclusions, review, merge and post-merge checks remain unavailable.

## Changed paths

- `sdk/conformance/vectors/commerce-read-identifier-boundaries.vectors.json`
- `integration_gate/test_offline_limits.py`
- `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md`
- `validation/2026-12-24-plan-plan-producer-read-identifier-boundaries/README.md`

## Coverage before this change

| Requirement | Coverage | Existing evidence |
| --- | --- | --- |
| Recovery selectors and watermark shapes | Sufficient | `integration_gate/test_offline_limits.py` — `RecoveryRequestShapeTests.test_published_recovery_request_shapes` |
| Unicode preservation | Partial | Same module, `ReadQueryDigestTests.test_unicode_presentation_read_digests` |
| Whitespace and malformed Unicode | Partial | `integration_gate/test_http_gate.py` — `ResaleReadTransportTests.test_read_transport_limits_and_browser_scope` |
| All fields, bounds, refusal precedence and zero dispatch | Uncovered as a matrix | Added `ReadIdentifierBoundaryTests` |
| Omitted fields, omitted cases and wrong expectations | Uncovered | Added mutation controls in that class |
| SDK separation | Sufficient | `scripts/check_resale_read_sdk_boundary.py` and its self-test |

## Replay and observations

The binding index `docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json` selects `commerce-resale-read-transport-1` at manifest SHA-256 `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe`. The manifest pins the integration OpenAPI at `47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc` and the resale fixture at `578a7b55953488c1994de9db5bab9895cd4559d6cedcaae1236b7085e0d54df3`. Recovery uses its `/deadline_recovery/queued_conflict` actor, typed subject and one selector at a time.

The inventory checks each POST operation and request schema pointer, then derives the string fields and nested subject fields, excluding cursor and watermark data. All six routes take actor. Listing and settlement add listing_id, right and presentation add right_id, and presentation adds holder_role. Recovery adds operation_id, trace_id and subject action, field and id. Bounds are 1–100 code points except trace_id at 1–64.

Each of 16 pairs gets 12 cases, for 192 socket-free HTTP requests in the matrix. The 176 representable inputs also exercise the independent schema evaluator and direct parser. All calls preserve the fixture snapshot. Four controls remove subject id, omit trace overlength, flip a schema verdict and change a refusal code. Each fails its intended check.

| Input | Schema evaluator | Direct parser | HTTP and dispatch |
| --- | --- | --- | --- |
| Minimum, maximum, supplementary character repeated to maximum, internal space | Pass | Unchanged | One call with exact arguments. Empty page 200, missing point 404 `NOT_FOUND`, recovery 200 bare `UNKNOWN` with `retry_granted: false` |
| Empty or maximum plus one | Fail | `READ_REQUEST_INVALID` | 400 same code, zero calls |
| Leading or trailing space, leading U+2003 | Pass | `INVALID_ID` | 400 same code, zero calls |
| Lone high or low surrogate | Pass length check | `INVALID_ID` | Escaped JSON rejected before parser, 400 `INVALID_JSON`, zero calls |
| Raw C3 28 in a quoted string | Inapplicable | Inapplicable | UTF-8 decoding fails before parser, 400 `INVALID_JSON`, zero calls |

These are source-informed characterizations. Schema length alone does not express the additional whitespace and UTF-8 checks. The surrogate result describes this evaluator only. No explicit contract violation was found. Normalization and cross-client Unicode behavior remain undetermined. No change to 94 commands, ten SDK read actions, six transport-only routes, manifests, profiles, generated outputs, `local fixture resale reads only` or `HOLD_SEMANTIC`. No live HTTP, authentication, provider, production, durability, legal or interoperability claims.

## Local evidence

Commands ran from the repository root. For rows with two modes the script ran once with no flag and once with `--self-test`. npm and Cargo operated offline.

| Command | Result |
| --- | --- |
| `git status -sb`, `git rev-parse origin/main HEAD HEAD:reference/v0.3-rc1` | Initially clean, local SHAs above, reference tree `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `python3 -m unittest -v integration_gate.test_offline_limits.ReadIdentifierBoundaryTests` | 6 passed initially and after tightening input checks |
| `python3 -m unittest integration_gate.test_offline_limits` | 95 passed on Python 3.13.5 |
| `python3.12 -m unittest integration_gate.test_offline_limits.ReadIdentifierBoundaryTests`, `python3.12 -m unittest integration_gate.test_offline_limits` | 6 and 95 passed |
| `python3 scripts/check_integration_gate_openapi.py` both modes | Passed, 94 commands |
| `python3 scripts/check_resale_read_sdk_boundary.py` both modes | Passed, 15 negative controls |
| `python3 scripts/check_sdk_client.py` both modes | Passed, Node 24.24.0 |
| `npm --prefix sdk run conformance` | 72 passed, zero skipped |
| `npm --prefix sdk run verify-compat` | Passed for read-model-reference-1 |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Passed for resale transport |
| `python3 scripts/check_integration_gate_contract_evidence_map.py` both modes | Passed, 106 negative controls |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py` both modes | Passed, 107 negative fixtures |
| `python3 scripts/verify_runtime_architecture.py`, `python3 scripts/test_runtime_architecture.py` | Passed, 7 tests |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101 before compilation, uncached duckdb for kix-analytics-audit |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Same offline resolution failure |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `cargo generate-lockfile --manifest-path "$check_dir/Cargo.toml"` | Passed in temporary two-crate workspace |
| `cargo test --manifest-path "$check_dir/Cargo.toml" -p kix-kernel --locked` | 139 passed |
| `cargo clippy --manifest-path "$check_dir/Cargo.toml" -p kix-kernel --all-targets --locked -- -D warnings` | Passed |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after match `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` respectively |
| `git diff --exit-code HEAD -- reference/v0.3-rc1`, `git diff --check`, `git status --short` | No reference or whitespace differences. Only the four paths above changed |

Rust 1.98.1 used `CARGO_NET_OFFLINE=true`. The fallback used `check_dir=$(mktemp -d ./.identifier-kernel.XXXXXX)` with resolver 2 and symlinked `crates/kix-kernel` and `crates/kix-types` from runtime. The temporary workspace was removed. Full workspace dependency resolution remains unverified. The supervisor retains publication and exact-head CI responsibility.
