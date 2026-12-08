# Builder evidence — `plan-producer-live-read-tuple-delta`

Non-normative identity evidence for the live producer read-tuple delta on the
observed `origin/main`. This record chooses no product policy value, performs no
semantic/N/N-1/production qualification, promotes no read or route and starts no
`p-sdk-1` manifest work.

## Task and revisions

- Node: `plan-producer-live-read-tuple-delta` (no task issue; loop-proposed).
- Branch: `agent/kix-plan-producer-live-read-tuple-delta` (from latest `main`).
- Observed `origin/main`: `8be4b31d17037f9385be9eb133e74a6b2ee2fcd0`.
- Worktree HEAD at build time: `8be4b31d17037f9385be9eb133e74a6b2ee2fcd0`.
- Base delta: none; `origin/main` matched the branch start.
- `git fetch origin main` was **NOT_RUN** in this detached builder session (the
  supervisor forbids network actions). The observed main is the cached worktree
  ref.
- Implementation head: uncommitted working tree (the supervisor commits).
- Exact final task head / CI: pending supervisor commit and push.
- Merge commit: none.

## Changed paths

- `docs/status/PRODUCER_TUPLE_DELTA_V1.json` (new)
- `docs/status/PRODUCER_TUPLE_DELTA_V1.md` (new)
- `scripts/check_producer_tuple_delta.py` (new)
- `validation/2026-12-08-plan-producer-live-read-tuple-delta/README.md` (new)
- `.github/workflows/protocol.yml` (two checker invocations only)
- `docs/README.md` (index pointer row)
- `docs/status/CURRENT_CAPABILITY_REGISTER.md` (three pointer links only; no
  grade, status or count change)

No contract, OpenAPI, SDK output, generator, manifest, profile, sidecar, vector,
`reference/v0.3-rc1/**`, `.aiops/`, `docs/tasks/**` or locked-blob change.

## Frozen-path verification

| Check | Result |
|---|---|
| `runtime/crates/kix-kernel/src/lib.rs` Git blob | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (required) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` Git blob | `b607996c83a119c349f1cc90469ac1ba82764e20` (required) |
| `reference/v0.3-rc1` tree | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` (unchanged) |
| Scoped `git diff --exit-code HEAD` over contracts, SDK output/generators, compat inputs/manifests/profiles, `sdk/sdk-pin.json`, `toolchains.json`, `reference/v0.3-rc1`, `.aiops`, `docs/tasks` and the historical tuple | exit 0 |

## What the record pins

The live bytes on the observed `origin/main` that the historical
`bootstrap-2` tuple does not cover, each by raw-byte SHA-256 and Git blob id:
both live OpenAPI documents, the FSM command contract, the generated catalogue,
the three generators, `toolchains.json`, `sdk/sdk-pin.json`, both live
profiles/manifests/sidecars, the archived read-model gate input, the two SDK
conformance vectors, the three resale/commerce vectors, the read-only core
source, the historical tuple, the transport index and the read-name coverage
register.

Derived and checked: 94 actions = 40 core + 44 FSM + 10 point queries; five FSM
machines; the ten point-query names in FSM order; and the six
`/x-kix-contract-only/read/` route names in gate order.

## Existing coverage mapping (AGENTS §7)

| Requirement | Existing coverage | Classification |
|---|---|---|
| Historical 84-action archived tuple identity | `scripts/check_producer_qualification_tuple.py` (plain + `--self-test`) | sufficiently covered; cited, not duplicated |
| Published read-name/transport dispositions | `scripts/check_read_name_coverage.py` (plain + `--self-test`) | sufficiently covered; cross-checked |
| SDK catalogue/toolchain bytes | `scripts/check_sdk_client.py`; `npm --prefix sdk run conformance`, `verify-compat` | sufficiently covered; re-pinned |
| Live OpenAPI pins | `scripts/check_openapi_contract.py`; `scripts/check_integration_gate_openapi.py` | sufficiently covered; re-pinned |
| Live read-model profile command-set/schema digests over the live contract-only bytes | none stdlib-only in the CI stdlib step | partially covered → new checker |
| Live delta record identity, 94/40/44/10 and six-route re-derivation, refusal diagnostics | none | not covered → new checker + self-test |

## New evidence and what gap it addresses

`scripts/check_producer_tuple_delta.py` recomputes every cited digest from raw
file bytes; re-derives 94/40/44/10, the point-query set and the six route names;
re-computes the profile `command_set_sha256` and per-schema digests with the
SDK's canonical stringify; and cross-checks both profiles, manifests, sidecars,
the archived gate input, the transport index and the read-name coverage
register. It refuses, with a specific diagnostic, promotion of
`HOLD_SEMANTIC`, promotion of a point-query or resale-route grant, any added
fallback/substitute or unexpected route, a `NOT_BOUND` status change (record,
transport index or coverage register), a manifest swap, sidecar drift,
integration-gate-input drift, any change to external acceptance or SD1, a
self-referential digest and a normative claim.

`--self-test` runs detached record/artifact mutations and requires each of 27
negative controls to report its own diagnostic, with the original inputs
unchanged and still passing afterward. This closes the delta-identity gap only;
it is not semantic, N/N-1, production, audit or consumer evidence.

## Commands actually run and actual results

All commands ran from the worktree root in the foreground.

| Command | Result |
|---|---|
| `git rev-parse HEAD origin/main` | both `8be4b31d17037f9385be9eb133e74a6b2ee2fcd0` |
| `git hash-object --no-filters runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b16…` and `b607996c…` (match the required blobs) |
| `git rev-parse HEAD:reference/v0.3-rc1` | `a6ecb124dc2b2267ca6be19e39fbe2aef143074b` |
| `git diff --check HEAD` | exit 0 |
| scoped `git diff --exit-code HEAD -- …` (frozen paths above) | exit 0 |
| `python3 -B scripts/check_producer_tuple_delta.py` | exit 0: `actions=94 core=40 fsm=44 point_queries=10 resale_routes=6` |
| `python3 -B scripts/check_producer_tuple_delta.py --self-test` | exit 0: 27 negative controls detected; original inputs still pass |
| `python3 -B scripts/check_producer_qualification_tuple.py` | exit 0: `commands=84 core=40 fsm=44 reads=13` |
| `python3 -B scripts/check_producer_qualification_tuple.py --self-test` | exit 0 |
| `python3 -B scripts/check_sdk_client.py` | exit 0: `commands=94 node=24.22.1 sourceSha256=ed827de1…` |
| `python3 -B scripts/check_sdk_client.py --self-test` | exit 0 |
| `python3 -B scripts/check_read_name_coverage.py` | exit 0: `owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1` |
| `python3 -B scripts/check_read_name_coverage.py --self-test` | exit 0: 29 negative controls |
| `python3 -B scripts/check_docs_index.py` | exit 0 after this record was added |
| `python3 -B scripts/check_docs_index.py --self-test` | exit 0 |
| `python3 -B scripts/check_ci_checker_wiring.py` | exit 0: `scripts=41 plain=40 self_test=41 self_test_only=1 docs=25 citations=153` |
| `python3 -B scripts/check_ci_checker_wiring.py --self-test` | exit 0: 13 negative controls |
| `python3 -B scripts/check_status_register.py` | exit 0: `paths=584 ev_ids=15 original32=32` |
| `python3 -B scripts/check_status_register.py --self-test` | exit 0 |
| `python3 -B scripts/check_openapi_contract.py` | exit 0: `commands=94 core=40 fsm=44 read=10` |
| `python3 -B scripts/check_openapi_contract.py --self-test` | exit 0 |
| `python3 -B scripts/check_integration_gate_openapi.py` | exit 0: `commands=94 productionEndpoint=false publicHost=false` |
| `python3 -B scripts/check_integration_gate_openapi.py --self-test` | exit 0 |
| `python3 -B scripts/check_read_model_queries_evidence_map.py` | exit 0: `clauses=39 exercised=22 partial=5 not-bound=4 undetermined=8` |
| `python3 -B scripts/check_read_model_queries_evidence_map.py --self-test` | exit 0: 27 negative controls |
| `npm --prefix sdk run conformance` | exit 0: `tests 61 pass 61 fail 0` |
| `npm --prefix sdk run verify-compat` | exit 0: `{"ok":true,"profile_revision":"read-model-reference-1"}` |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | exit 0 |
| `python3 -B scripts/verify_runtime_architecture.py` | exit 0: `architecture v5 + KTX-R1 dependency gate OK` |
| `python3 -B scripts/test_runtime_architecture.py` | exit 0: `Ran 7 tests … OK` |
| full `Stdlib offline document checks` block from `.github/workflows/protocol.yml` (with `python3 -B`) | see the summary below |

All 77 invocations in the unguarded `Stdlib offline document checks` block
(including the new checker plain and `--self-test`) exited 0: `total=77 fail=0`.

The kernel package test/clippy commands were not run: this node touches no
`runtime/` code, and the standard library, formatting and architecture paths
above are the closest local equivalents for the touched files. The workflow
change only adds the two required checker invocations to the existing unguarded
stdlib step.

## Contract findings

- Contract-defined and matching: the live 94/40/44/10 catalogue, the six read
  routes, the two profile/manifest/sidecar tuples and the published `NOT_BOUND`
  / `HOLD_SEMANTIC` / `local fixture resale reads only` dispositions.
- Contract violation: none found.
- Contract-undefined characterization: the read-model manifest's
  `contract.integration_gate.path` names the live gate path while its
  `sha256`/`gitBlob` pin the archived gate input the profile was generated from.
  This is pre-existing published behavior (the generator documents that the
  live gate later gained the resale routes); this node pins it as-is and does
  not reinterpret it.

## Explicit non-claims and what was not tested

- No semantic, N/N-1, production, audit or User approval; no external consumer
  acceptance (`UNVERIFIED`); SD1 remains `OPEN`/`User`.
- No read query, resale route, grant or `NOT_BOUND` status is promoted.
- No product policy value is chosen; visibility, limit, cursor lifetime, sort
  key, open phases, retention, legal/privacy and provider values remain
  `UNDETERMINED`.
- No live PG/bank/KYC, real funds, Sui testnet/mainnet, R2, replication,
  consensus or storage engine was used.
- Hosted exact-head KTX/KIX CI, non-author review and User-authorized merge are
  separate delivery gates and are not claimed here.

## Remaining uncertainty and follow-up

- The delta is only as current as the observed `origin/main`; a later `main`
  move requires a new record, not an edit of this one.
- External consumer acceptance and every product-policy value remain with their
  existing owners.
- `p-sdk-1` per-schema manifest work is deliberately not started.
