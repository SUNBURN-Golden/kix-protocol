# Point-query response roundtrip evidence

Task `plan-producer-point-response-roundtrip` uses the supplied supervisor node and design plan. There is no issue or repository task document. Cached origin/main, starting HEAD and unchanged task HEAD are `901f3bbf48fcc22d6a0f23ddc6e8ceb302379428`. The supervisor prohibited network access and publication, so remote freshness is unknown. The implementation is uncommitted. No final delivery SHA, hosted KTX or KIX run, merge or post-merge evidence exists for this patch. Independent A2 review remains pending.

## Changed paths and coverage

- `sdk/conformance/vectors/point-query-response-roundtrip.vectors.json` records ten observations and three mutations outside the manifest and profile.
- `sdk/conformance/conformance.test.mjs` checks one unchanged invocation per action, returned values, local transport bindings, canonical digests and strict nested source equality.
- `integration_gate/test_offline_limits.py` adds `PointQueryResponseRoundtripTests` for socket-disabled dispatch, direct views, nonmutation and negative controls.
- `validation/2026-12-27-plan-producer-point-response-roundtrip/README.md` records this local evidence.

| Prior evidence | Coverage before this patch |
|---|---|
| SDK conformance tests named `published point-query invocation conformance` | Sufficient for forwarding and refusal. Partial for returned observations. |
| `integration_gate/test_http_gate.py::ReadQueryHostTests::test_each_query_matches_the_live_view_and_does_not_mutate` | Sufficient for host views with its own subjects. Partial for invocation fixture subjects. |
| Offline `ReadQueryDigestTests`, `ResalePointResponseTests`, `SettlementReadPhaseTests` | Partial for digest, route and phase evidence across all ten local calls. |
| `reference/booking_resale_admission/test_read_model_fixtures.py` and `scripts/check_consumer_read_registry_consistency.py` | Sufficient for candidate reproduction and registry boundaries respectively. |
| Identical SDK and gate requests tied to ten successful observations, with mutation detection | Uncovered. The two new replay suites share one fixture. |

## Derivation and limits

The companion pins the raw invocation file by SHA-256. In invocation order, copy operation_id to operationId, name to action, actor and body unchanged. Capture status and response via the offline module's socket prohibition, catalogue, inline gate with store=None, parse_envelope and GateServer.perform. For this test only, replace the host's five machines with their linked primary counterparts from `reference/read_model/generate_fixtures.py` build_scenario(20261020). This excludes auxiliary failure scenarios and bypasses default guarded reservation construction. No guarded write equivalence or access control is established.

For each FSM contract query the test resolves the source row, derives the subject and kwargs, and compares the direct method result with expected.ok.body. It counts source journal entries and includes logical time only on clocked machines. All five canonical states, journals and clocks are compared after dispatch and again after the direct view. Both languages hash canonical UTF-8 JSON of action and body only. Candidate query_digest remains NOT_BOUND. Swapping admission and credential right IDs, exchanging right and presentation responses, and changing one hex digit each failed the intended assertion on copies. Untouched rows passed again.

[READ_MODEL_QUERIES §3](../../docs/contracts/READ_MODEL_QUERIES.md) and [RMQ-03-ENVELOPE-KEYS](../../docs/status/READ_MODEL_QUERIES_EVIDENCE_MAP.md) distinguish the proposed envelope from observed keys. These source-informed observations establish neither a normative response schema nor semantic qualification. HOLD_SEMANTIC, grants none, SD1 OPEN and external acceptance UNVERIFIED remain unchanged. Binding by manifest, method, path and query keeps six dedicated resale routes separate. Nine NOT_BOUND needs remain. No N/N−1, visibility, retention, pagination, production readiness or legal conclusions follow. No contract violations or additional undefined behavior were observed.

## Local evidence

Commands ran from the root with Node v24.24.0. The broader booking suite includes an existing local HTTP server test. The new gate replay runs with sockets disabled.

| Command | Result |
|---|---|
| `node --test --test-name-pattern 'point-query' sdk/conformance/conformance.test.mjs` | 3 passed, including rerun after adding SDK digest and source checks |
| `python3 -B -m unittest integration_gate.test_offline_limits.PointQueryResponseRoundtripTests` | 2 passed |
| `python3 -B -m unittest integration_gate.test_http_gate.ReadQueryHostTests` | 1 passed |
| `python3 -B reference/read_model/generate_fixtures.py --check` | 6 files matched |
| `python3 -B -m unittest integration_gate.test_offline_limits` | 91 passed |
| `npm --prefix sdk run conformance` | 73 passed on both runs |
| `npm --prefix sdk run verify-compat` | Both passed for read-model-reference-1 with unchanged manifest SHA-256 `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` |
| `python3 -B "scripts/check_${check}.py"` and same with `--self-test` | All nine pairs passed for sdk_client, openapi_contract, integration_gate_openapi, producer_tuple_delta, consumer_read_registry_consistency, read_model_queries_evidence_map, resale_read_sdk_boundary, read_model_source_map and sdk_compat_manifest_evidence_map. SDK pair passed again after final SDK assertions. |
| `python3 -B -m unittest discover -s "reference/$suite" -t "reference/$suite"` | settlement_f01_f03 225 passed, booking_resale_admission 1190 passed, credit_advance_f04 542 passed |
| `cargo test --offline --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 101 before build. Offline index lacks duckdb required by kix-analytics-audit. |
| `cargo clippy --offline --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Same dependency resolution failure, exit 101. No Rust paths changed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Passed |
| `git hash-object runtime/crates/kix-kernel/{src/lib.rs,tests/quarantine_capacity.rs}` | Before and after matched `69564b166f0c27f9af5d8422f0a466b18d74c20f` and `b607996c83a119c349f1cc90469ac1ba82764e20` respectively |
| `git diff --exit-code HEAD -- reference/v0.3-rc1`, `git diff --check`, `git status --short` | Protected tree unchanged, tracked diff clean of whitespace errors, only the four listed paths changed |
