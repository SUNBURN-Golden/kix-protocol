# SDK point-query invocation conformance

Builder evidence for the loop-proposed node
`plan-sdk-point-query-invocation-conformance`. The supervisor session
specification is the task input; there is no GitHub issue or repository task
document under `docs/tasks/`.

The worktree started on
`agent/kix-plan-sdk-point-query-invocation-conformance` at
`2946dfa0fb57c72f096a6797b468b2ee914c53fe`, which the cached `origin/main`
also resolved to (zero local base delta). The supervisor's no-network and
no-Git/GitHub instruction governs this builder session, so no `git fetch`
occurred and remote freshness is unverified. The deliverable is the worktree
patch; implementation and final delivery commit SHAs are pending the
supervisor's commit. Hosted KTX/KIX CI and the A2 non-author review are
outside this builder session.

## Scope and result

The node adds consumer-boundary conformance evidence for the exact
`read-model-reference-1` catalogue/gate/SDK tuple. One standalone companion
vector and two node tests prove that each of the ten published local-call point
queries (`get_show`, `get_booking`, `get_right`, `get_presentation`,
`get_listing`, `get_admission`, `get_credential`, `get_settlement`,
`get_credit_advance`, `get_credit_claim`) is invoked through
`createLocalCallClient` with a positive envelope whose body is derived from the
existing `reference/read_model` fixture vector, and is dispatched exactly once
to the caller-supplied transport. Per query, four negative classes are rejected
before transport with the client's documented code: missing subject
(`MISSING_REQUIRED`), unknown subject field (`UNKNOWN_FIELD`), unknown
top-level envelope field (`ENVELOPE_EXTRA`), and each of the two documented
`NOT_BOUND` read names `list_shows` / `list_bookings` (`UNKNOWN_ACTION`).

This is SDK/schema boundary conformance only. No query, server, wire
transport, storage, network or catalogue action executes. The new vector is a
standalone companion: it is not added to the manifest or profile, and all
pinned producer bytes and SDK output bytes are unchanged. `grants` remains
`none` and the semantic consumer status remains `HOLD_SEMANTIC`. No semantic,
N/N−1, production, audit or user-acceptance qualification is claimed.

## Existing coverage mapping

| Requirement | Existing coverage | Classification |
| --- | --- | --- |
| Ten point-query binding rows exist under `read-model-reference-1` | `conformance.test.mjs::published read binding lookup` checks manifest digest, method, path, query and grant rows in `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`. | Sufficient for row existence; does not invoke the client. |
| Every catalogue action accepts a minimal body and rejects schema violations | `conformance.test.mjs::every catalogue command accepts a minimal body and rejects schema violations` exercises generated `COMMAND_SCHEMAS` generically for all 94 actions. | Partially covers the ten query schemas; no per-query envelope negatives or dispatch-once assertion. |
| Client has no URL, credential or repeat-call surface | `conformance.test.mjs::client surface does not carry a URL, credential, or repeat-call API`. | Sufficient for the surface boundary; not invocation conformance. |
| Missing-subject read refusals by transport | `commerce-read-refusals-by-transport.vectors.json` and its conformance test bind transport-level refusals. | Different boundary (transport/index), not the local-call client boundary. |
| Ten point queries invoked through the generated SDK client, dispatched once each, with four documented negative classes | None. | Not covered before this node. |

## Added evidence and gap addressed

New tests appended to `sdk/conformance/conformance.test.mjs`:

- `published point-query invocation conformance: positives dispatch once` —
  pins the live manifest, profile, gate-input and transport-index tuple; asserts
  the new vector is absent from manifest/profile `vectors`; asserts the ten
  vector rows equal `READ_COMMAND_MACHINES` in order; derives each body and
  actor from the referenced `reference/read_model` fixture row; asserts the
  subject field is schema-required and the body keys equal the schema's
  required keys; invokes the client and asserts exactly one transport call per
  query, the exact forwarded envelope, and pass-through of the transport return
  value (10 calls total).
- `published point-query invocation conformance: negatives reject before transport` —
  pins the four expected SDK codes; verifies `list_shows` and `list_bookings`
  are unique `NOT_BOUND` owner-decided reads, are absent from `COMMANDS` and
  `READ_COMMAND_MACHINES`, and have no transport binding; records that the
  seven product screen reads are `NOT_BOUND` screen needs and not action names;
  then for each of the ten queries asserts `MISSING_REQUIRED`,
  `UNKNOWN_FIELD`, `ENVELOPE_EXTRA` and `UNKNOWN_ACTION` (for both NOT_BOUND
  names) with the transport call count remaining zero.

The standalone vector is
`sdk/conformance/vectors/point-query-invocation.vectors.json`. It names the
pinned tuple, the ten fixture-derived query rows, the four negative classes and
explicit non-claims. It is not referenced by any manifest or profile.

## Protected files and unchanged bytes

| Path or check | Command | Result |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` (before and after) |
| `sdk/compat/**`, `sdk/generated/**`, `docs/contracts/**`, `reference/v0.3-rc1/**`, `.aiops/**` | `git diff --exit-code -- sdk/compat sdk/generated docs/contracts reference/v0.3-rc1 .aiops` | Exit 0; no diff. |
| `sdk/sdk-pin.json`, both OpenAPI documents, `fsm-command-contract.json`, manifests, profiles | unchanged | No write occurred. |
| `.github/**` | `git status --porcelain -- .github` | Empty; no CI edit. |

## Commands actually run and results

Node 24.22.1, Python 3.13.5 in the worktree. All commands ran in the
foreground.

| Command | Result |
| --- | --- |
| `git rev-parse HEAD`; `git rev-parse origin/main` | `2946dfa0fb57c72f096a6797b468b2ee914c53fe` for both (cached `origin/main`, no fetch). |
| `git rev-parse --abbrev-ref HEAD` | `agent/kix-plan-sdk-point-query-invocation-conformance`. |
| `node --version` | `v24.22.1` (matches `toolchains.json` `nodeMajor` 24). |
| `node --test --test-name-pattern "published point-query invocation" sdk/conformance/conformance.test.mjs` | Exit 0. 2 tests passed, 0 failed. |
| `npm --prefix sdk run conformance` | Exit 0. 63 tests passed, 0 failed (was 61 before this node). |
| `npm --prefix sdk run verify-compat` | Exit 0. `{"ok":true,"manifest_sha256":"3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"read-model-reference-1"}`. |
| `python3 scripts/check_sdk_client.py` | Exit 0. `sdk client pin ok: commands=94 node=24.22.1 sourceSha256=ed827de1…4c1e`. |
| `python3 scripts/check_sdk_client.py --verify-source` | Exit 0. Adds `producer source commit, tree and input bytes match`. |
| `python3 scripts/check_sdk_client.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_commerce_consumer_interface_map.py` | Exit 0. `write=84(core=40,fsm=44,semantic=28,hold=56) read_model=94(40/44/10) owner_reads=13(bound=11,not_bound=2) resale_routes=6(data=5,recovery=1) product_reads=7(not_bound=7) packs=19 read_pairs=89`. |
| `python3 scripts/check_commerce_consumer_interface_map.py --self-test` | Exit 0. `self-test: pass (41 negative controls)`. |
| `python3 scripts/check_read_name_coverage.py` | Exit 0. `owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`. |
| `python3 scripts/check_read_name_coverage.py --self-test` | Exit 0. `self-test: pass (29 negative controls)`. |
| `python3 scripts/check_read_model_queries_evidence_map.py` | Exit 0. `clauses=39 exercised=22 partial=5 not-bound=4 undetermined=8`. |
| `python3 scripts/check_read_model_queries_evidence_map.py --self-test` | Exit 0. `self-test: pass (27 negative controls)`. |
| `python3 scripts/check_docs_index.py` | Exit 0. `docs index ok` after this record is indexed. |
| `python3 scripts/check_docs_index.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_status_register.py` | Exit 0. `capability register ok: paths=584 ev_ids=15 original32=32`. |
| `python3 scripts/check_status_register.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_ci_checker_wiring.py` | Exit 0. `ci checker wiring ok: scripts=43 plain=42 self_test=43 self_test_only=1 docs=25 citations=153`. |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | Exit 0. `self-test: pass (13 negative controls)`. |
| `python3 scripts/check_ci_test_discovery.py` | Exit 0. `reference_suites=9 node_tests=8 modules=4 excluded=3`. |
| `python3 scripts/check_ci_test_discovery.py --self-test` | Exit 0. `self-test: pass (18 negative controls)`. |
| Full `protocol.yml` `Stdlib offline document checks` block (81 plain/`--self-test` commands, including the rows above) | Exit 0 for all: `SUMMARY: total=81 failed=0`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f`, `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git diff --exit-code -- sdk/compat sdk/generated docs/contracts reference/v0.3-rc1 .aiops` | Exit 0; empty. |
| `git diff --check` | Exit 0; no whitespace diagnostics. |

No Rust path changed, so the `ktx-kernel.yml` cargo test/clippy/fmt equivalents
were not applicable to this node. No workflow file was edited.

## Exact-head CI

Not run in this builder session. The supervisor commits and pushes the
worktree patch; hosted KTX kernel verification and KIX protocol verification
must be read at the exact final task head before any merge proposal. Local
results above are not hosted CI evidence.

## Contract, characterization and non-claims

No contract violation was found. No new contract-undefined semantic value was
introduced. The seven product screen reads are recorded as `NOT_BOUND` screen
needs rather than published action names; no product read action, new command,
catalogue entry, policy value or grant was invented. The body values are
fixture identifiers from the existing `reference/read_model` candidate vectors;
those vectors are not conformance evidence and their bytes are unchanged.

This record supplies no semantic conformance, no N/N−1 compatibility, no
production fitness, no durability, no legal or external-acceptance conclusion,
and no audit or approval grant. It does not qualify `HOLD_SEMANTIC` consumers,
change `grants: "none"`, or assert that the fixture reference machines implement
the protocol. No network, Sui testnet/mainnet, real funds, provider/bank/KYC
call, runtime, storage engine or new command is involved. Local test and
checker passes are not hosted exact-head CI and do not authorize merge.

## Changed paths

- `sdk/conformance/vectors/point-query-invocation.vectors.json` (new)
- `sdk/conformance/conformance.test.mjs` (append only)
- `docs/README.md` (index entry)
- `validation/2026-12-08-plan-sdk-point-query-invocation-conformance/README.md` (new)
