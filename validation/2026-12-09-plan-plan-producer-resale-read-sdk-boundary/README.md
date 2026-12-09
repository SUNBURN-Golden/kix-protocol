# Resale read SDK-boundary characterization

Builder evidence for the loop-proposed node
`plan-plan-producer-resale-read-sdk-boundary`. The node specification is the
task input; there is no GitHub issue and no task document under `docs/tasks/`.

The worktree started on
`agent/kix-plan-plan-producer-resale-read-sdk-boundary` at
`f37f0856d69f5faa93b04f65a2014b84fb597754`, which the cached `origin/main`
also resolved to (zero local base delta). The supervisor's no-network and
no-Git/GitHub instruction governs this builder session: `git fetch origin main`
was attempted and failed with a connection timeout, so remote freshness is
unverified. The deliverable is the worktree patch; implementation and final
delivery commit SHAs are pending the supervisor's commit. Hosted KTX/KIX CI
and the non-author review are outside this builder session.

## Scope and result

The node records a non-normative SDK-boundary characterization for the six
dedicated `POST /x-kix-contract-only/read/<query>` resale routes. The live
integration-gate OpenAPI declares exactly six such routes
(`list_open_listings`, `get_listing`, `get_right`, `get_presentation`,
`get_settlement`, `get_operation_recovery`), and the generated catalogue
declares exactly ten read actions (`READ_COMMAND_MACHINES`). The six routes are
recorded as `TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION`: they have no generated SDK
action, no `READ_COMMAND_MACHINES` key and no contract-only catalogue entry.

Four suffixes are shared with the point-query catalogue (`get_listing`,
`get_right`, `get_presentation`, `get_settlement`). They are resolved only by
transport tuple: the SDK action binds `POST /x-kix-contract-only/local-call`
under `read-model-reference-1` with `grants: "none"` / `HOLD_SEMANTIC`, while
the dedicated `/read/<query>` path binds separately under
`commerce-resale-read-transport-1` with
`grants: "local fixture resale reads only"`. `list_open_listings` and
`get_operation_recovery` are exclusive to the resale routes.

No command, route, client action, endpoint, catalogue, manifest, profile,
OpenAPI, SDK output, `.aiops/program.json` or locked kernel byte changes. The
new vector is standalone and is not referenced by any manifest or profile.
`NOT_BOUND` names, owners and blockers are copied unchanged: `list_shows` and
`list_bookings` (owner `Astra`) and the seven product screen reads (owner
`Product/Protocol`). No policy value, semantic conformance, production,
durability, legal or external-acceptance conclusion is claimed.

## Existing coverage mapping

| Requirement | Existing coverage | Classification |
| --- | --- | --- |
| Generated catalogue exposes only the ten point queries | `conformance.test.mjs::published point-query invocation conformance: positives dispatch once` asserts the ten `READ_COMMAND_MACHINES` names and dispatches them. | Sufficient for the ten actions; does not state the six-route SDK boundary. |
| Six resale routes exist and are bound under `commerce-resale-read-transport-1` | `conformance.test.mjs::published read binding lookup`, `conformance.test.mjs::published resale point response schemas companion binding`, `scripts/check_read_name_coverage.py`. | Partially covers route rows; no negative SDK-binding claim. |
| Transport handoff states the SDK does not add the six routes | `docs/status/COMMERCE_RESALE_READ_TRANSPORT.md` first paragraph; `scripts/check_commerce_consumer_interface_map.py` counts `resale_routes=6`. | Narrative/index coverage only; no executable boundary test. |
| Six routes are not SDK actions / `READ_COMMAND_MACHINES` keys / contract-only entries | None. | Not covered before this node. |
| Recorded boundary refuses promotion, grant change and `NOT_BOUND` substitution | None. | Not covered before this node. |

## Added evidence and gap addressed

- New node test
  `resale read SDK-boundary: six dedicated routes are transport-bound, not SDK
  actions` in `sdk/conformance/conformance.test.mjs`. It derives the six route
  paths from the live gate OpenAPI and the ten read actions from the generated
  catalogue; asserts the shared/exclusive split; checks every route resolves by
  exact `(manifest_sha256, method, path, query)` tuple and that no route path is
  bound under another manifest; asserts exclusive names are absent from
  `COMMANDS`, `READ_COMMAND_MACHINES`, `ACTION_BODY_MAP` and the contract-only
  OpenAPI; and runs in-memory negative controls that refuse boundary promotion,
  SDK-bound route claims, an SDK action built from a route name, a grant change
  and route-set drift.
- New standalone vector
  `sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json`, not bound by
  any manifest or profile.
- New machine-readable record
  `docs/status/RESALE_READ_SDK_BOUNDARY_V1.json` and human mirror
  `docs/status/RESALE_READ_SDK_BOUNDARY_V1.md`, with every source pinned by
  `sha256` and Git blob.
- New stdlib checker `scripts/check_resale_read_sdk_boundary.py` (plain and
  `--self-test`, wired into `.github/workflows/protocol.yml`). It recomputes
  every pin, re-derives the route and action sets, and refuses boundary
  promotion, SDK-bound route claims, route names as SDK actions, grant changes,
  `NOT_BOUND` substitution, route-set drift and vector drift.

## Protected files and unchanged bytes

| Path or check | Command | Result |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` (before and after) |
| `sdk/compat/**`, `sdk/generated/**`, `docs/contracts/**`, `reference/v0.3-rc1/**`, `.aiops/**` | `git diff --exit-code -- sdk/compat sdk/generated docs/contracts reference/v0.3-rc1 .aiops` | Exit 0; no diff. |
| `.github/**` | `git status --porcelain -- .github` | Only the two checker-wiring lines in `protocol.yml`; no CI change that affects test outcomes. |

## Commands actually run and results

Node 24.22.1, Python 3.13.5 in the worktree. All commands ran in the
foreground.

| Command | Result |
| --- | --- |
| `git fetch origin main` | Failed: connection timed out (offline). Remote freshness unverified. |
| `git rev-parse origin/main`; `git rev-parse HEAD` | `f37f0856d69f5faa93b04f65a2014b84fb597754` for both (cached `origin/main`). |
| `node --version`; `python3 --version` | `v24.22.1` (matches `toolchains.json` `nodeMajor` 24); `Python 3.13.5`. |
| `node --test --test-name-pattern='resale read SDK-boundary' sdk/conformance/conformance.test.mjs` | Exit 0. 1 test passed, 0 failed. |
| `npm --prefix sdk run conformance` | Exit 0. 64 tests passed, 0 failed (was 63 before this node). |
| `npm --prefix sdk run verify-compat` | Exit 0. `{"ok":true,"manifest_sha256":"3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"read-model-reference-1"}`. |
| `python3 scripts/check_sdk_client.py` | Exit 0. `sdk client pin ok: commands=94 node=24.22.1 sourceSha256=ed827de1…4c1e`. |
| `python3 scripts/check_sdk_client.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_resale_read_sdk_boundary.py` | Exit 0. `resale read SDK boundary ok: routes=6 shared=4 exclusive=2 sdk_actions=10 commands=94 boundary=TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION`. |
| `python3 scripts/check_resale_read_sdk_boundary.py --self-test` | Exit 0. `self-test: pass (15 negative controls)`. |
| `python3 scripts/check_ci_checker_wiring.py` | Exit 0. `ci checker wiring ok: scripts=47 plain=46 self_test=47 self_test_only=1 docs=26 citations=160`. |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | Exit 0. `self-test: pass (13 negative controls)`. |
| `python3 scripts/check_docs_index.py` | Exit 0. `docs index ok` after this record is indexed. |
| `python3 scripts/check_docs_index.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_integration_gate_openapi.py` | Exit 0. `integration-gate openapi ok: commands=94 productionEndpoint=false publicHost=false`. |
| `python3 scripts/check_integration_gate_openapi.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_commerce_consumer_interface_map.py` | Exit 0. `… resale_routes=6(data=5,recovery=1) product_reads=7(not_bound=7) packs=20 read_pairs=91`. |
| `python3 scripts/check_commerce_consumer_interface_map.py --self-test` | Exit 0. `self-test: pass (41 negative controls)`. |
| `python3 scripts/check_read_name_coverage.py` | Exit 0. `owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`. |
| `python3 scripts/check_read_name_coverage.py --self-test` | Exit 0. `self-test: pass (29 negative controls)`. |
| `python3 scripts/check_read_model_queries_evidence_map.py` | Exit 0. `clauses=39 exercised=22 partial=5 not-bound=4 undetermined=8`. |
| `python3 scripts/check_read_model_queries_evidence_map.py --self-test` | Exit 0. `self-test: pass (27 negative controls)`. |
| `python3 scripts/check_consumer_read_registry_consistency.py` | Exit 0. `records=4 shared=25(bound=16,not_bound=9) transport_bindings=16 outside_markers=1`. |
| `python3 scripts/check_consumer_read_registry_consistency.py --self-test` | Exit 0. `self-test: pass (23 negative controls)`. |
| `python3 scripts/check_commerce_journey_read_coverage.py` | Exit 0. `steps=44 facts=40 (bound=38,not_bound=2) read_names=13(bound=11,not_bound=2) cross_refs=18`. |
| `python3 scripts/check_commerce_journey_read_coverage.py --self-test` | Exit 0. `self-test: pass (33 negative controls)`. |
| `python3 scripts/check_openapi_contract.py` | Exit 0. `openapi contract pin ok: commands=94 core=40 fsm=44 read=10 …`. |
| `python3 scripts/check_openapi_contract.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py` | Exit 0. `Counts: rows=51 COVERED=42 PARTIAL=8 NOT_COVERED=1`. |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py --self-test` | Exit 0. `self-test: pass (100 negative fixtures, injected positive control; memory only)`. |
| `python3 scripts/check_status_register.py` | Exit 0. `capability register ok: paths=584 ev_ids=15 original32=32`. |
| `python3 scripts/check_status_register.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_ci_test_discovery.py` | Exit 0. `reference_suites=9 node_tests=8 modules=4 excluded=3`. |
| `python3 scripts/check_ci_test_discovery.py --self-test` | Exit 0. `self-test: pass (18 negative controls)`. |
| Full `protocol.yml` `Stdlib offline document checks` block (89 plain/`--self-test` commands, including every row above) | Exit 0 for all: `SUMMARY: total=89 failed=0`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f`, `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git diff --exit-code -- sdk/compat sdk/generated docs/contracts reference/v0.3-rc1 .aiops` | Exit 0; empty. |
| `git diff --check` | Exit 0; no whitespace diagnostics. |

No Rust path changed, so the `ktx-kernel.yml` cargo test/clippy/fmt equivalents
were not applicable to this node.

## Exact-head CI

Not run in this builder session. The supervisor commits and pushes the
worktree patch; hosted KTX kernel verification and KIX protocol verification
must be read at the exact final task head before any merge proposal. Local
results above are not hosted CI evidence.

## Contract, characterization and non-claims

No contract violation was found. The expected boundary already holds: the
transport handoff already states that the local TypeScript SDK does not add
the six resale read routes, and the generated catalogue contains exactly the
ten point queries. The boundary is recorded as an AGENTS §8-A
contract-defined characterization, not a new semantic value. No
contract-undefined behavior was introduced or decided. The four shared
suffixes are not a name collision in the protocol sense; they are two
separate transport tuples, and no bare-name resolution is used.

This record supplies no semantic conformance, no N/N−1 compatibility, no
production fitness, no durability, no legal or external-acceptance conclusion,
and no audit or approval grant. It does not qualify `HOLD_SEMANTIC` consumers,
change `grants: "none"`, promote any `NOT_BOUND` name, or assert that the
fixture reference machines implement the protocol. No network, Sui
testnet/mainnet, real funds, provider/bank/KYC call, runtime, storage engine or
new command is involved. Local test and checker passes are not hosted
exact-head CI and do not authorize merge.

## Changed paths

- `sdk/conformance/conformance.test.mjs` (append only)
- `sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json` (new)
- `docs/status/RESALE_READ_SDK_BOUNDARY_V1.json` (new)
- `docs/status/RESALE_READ_SDK_BOUNDARY_V1.md` (new)
- `scripts/check_resale_read_sdk_boundary.py` (new)
- `.github/workflows/protocol.yml` (two checker-wiring lines)
- `docs/README.md` (index entry)
- `validation/2026-12-09-plan-plan-producer-resale-read-sdk-boundary/README.md` (new)
