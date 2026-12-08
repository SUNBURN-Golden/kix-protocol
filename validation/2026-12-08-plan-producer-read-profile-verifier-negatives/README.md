# Published read-profile manifest-v1 verifier negative vectors

Builder evidence for the loop-proposed node
`plan-producer-read-profile-verifier-negatives`. The supervisor session
specification is the immutable task input; there is no GitHub issue or
repository task document under `docs/tasks/`.

The worktree started on `agent/kix-plan-producer-read-profile-verifier-negatives`
at `281e825b4561becbc939513853161110ab294fce`, which the local cached
`origin/main` also resolved to (zero local base delta). The supervisor's
no-network instruction governs this session, so no `git fetch` occurred and
remote freshness is unverified. The deliverable is the uncommitted worktree
patch; implementation and final delivery commit SHAs are pending the
supervisor's commit. Hosted KTX/KIX CI and the A2 non-author review are outside
this builder session.

## Scope and semantic boundary

This node extends the companion single-fault manifest-v1 negative corpus
([`manifest-verifier-negative.vectors.json`](../../sdk/conformance/vectors/manifest-verifier-negative.vectors.json),
which is not manifest-bound) so it exercises the two published read tuples that
consumers pin in
[`COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`](../../docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json):

| Profile revision | Kind | Pinned manifest SHA-256 | Pinned `grants` | Index semantic status |
| --- | --- | --- | --- | --- |
| `read-model-reference-1` | `SEMANTIC_CONFORMANCE` | `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` | `"none"` | `HOLD_SEMANTIC` |
| `commerce-resale-read-transport-1` | `SEMANTIC_CONFORMANCE` | `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` | `"local fixture resale reads only"` | (resale local fixture reads only; not promoted) |

Semantic status stays **`HOLD_SEMANTIC`**. `read-model-reference-1` keeps
`grants: "none"`, `commerce-resale-read-transport-1` keeps
`grants: "local fixture resale reads only"`, and no `HOLD_SEMANTIC`, `"none"`, or
`"local fixture resale reads only"` surface is promoted. This record supplies
producer-identity negative evidence only: no semantic conformance qualification,
no N/N−1 compatibility, no production or audit qualification, no external
Commerce acceptance, no `list_shows`/`list_bookings` or seven pending product
reads, no SD1 ledger disposition, no `extension_profile` §4 interpretation, and
no visibility/limits/cursor/retention policy.

## Existing coverage mapping (AGENTS §7)

| Requirement | Prior coverage | Classification | Action taken |
| --- | --- | --- | --- |
| `bootstrap-2` single-fault negative corpus | `conformance.test.mjs::manifest-v1 verifier negative vectors reject exactly one fault each` (78 cases) | Sufficiently covered | Preserved intact (all 78 cases and `expect` block byte-equal). |
| Positive detached verdicts, CLI args, swapped/explicit gate, and one missing vector on both published read profiles | `conformance.test.mjs::vendored producer manifests return one verdict without changing files` and `published read binding lookup` | Partially covered | Retained unchanged; did not exercise revision-specific single-fault mutations across profile revision/digest, grants promotion, `semanticConsumerStatus`, vectors, catalogue bindings, schema digest map, sidecars, forbidden keys, or profile fields. |
| Single-fault negative verifier rejection for `read-model-reference-1` and `commerce-resale-read-transport-1` | None in `manifest-verifier-negative.vectors.json` | Not covered | Added canonical `readProfiles` section (36 single-fault cases per revision, 72 total) and revision-parameterized test `manifest-v1 verifier negative vectors reject revision-specific faults for both published read profiles`. |
| Rejecting resealed `grants` promotion on the two published `SEMANTIC_CONFORMANCE` read profiles | `verify_compat.mjs` enforced `BOOTSTRAP grants drift` only; resealed `SEMANTIC_CONFORMANCE` grant changes were not rejected | Not covered | Added bounded `SEMANTIC_GRANTS` check (`SEMANTIC_CONFORMANCE grants drift`) in `sdk/compat/verify_compat.mjs` for the two published read revisions without reordering §4 checks or altering unlisted revisions. |

## Added evidence and single-fault coverage

`sdk/conformance/vectors/manifest-verifier-negative.vectors.json` preserves the
78 `bootstrap-2` cases unchanged and adds a canonical top-level `readProfiles`
array with 36 revision-specific single-fault cases for `read-model-reference-1`
and 36 revision-specific single-fault cases for
`commerce-resale-read-transport-1` (72 read-profile cases total; 42,810 bytes,
code-point key order, no trailing newline):

- **Profile revision, kind and digest (9 cases per target):**
  `manifest-profile-revision-mismatch` (`read-model-reference-9` / `commerce-resale-read-transport-9`),
  `manifest-profile-revision-format-drift` (`Read-model-reference-1` / `Commerce-resale-read-transport-1`),
  `manifest-profile-revision-traversal` (`../<revision>`),
  `profile-file-missing`,
  `manifest-profile-digest-drift` (valid 64-hex mismatch),
  `manifest-profile-digest-format-drift` (`"zz"`),
  `manifest-profile-kind-mismatch` (manifest downgraded to `BOOTSTRAP`),
  `profile-identity-revision` (`read-model-reference-2` / `commerce-resale-read-transport-2`),
  `profile-identity-kind` (profile flipped to `BOOTSTRAP`, triggering both `profile identity mismatch` and `BOOTSTRAP grants drift`).
- **Grants anti-promotion and `HOLD_SEMANTIC` guards (3 cases per target):**
  resealed `profile-grants-promotion` (`"local fixture resale reads only"` on `read-model-reference-1`; `"full semantic conformance"` on `commerce-resale-read-transport-1`),
  resealed `profile-grants-semantic-promotion` (`"full semantic conformance"` on `read-model-reference-1`) / `profile-grants-broadened-reads` (`"all local and resale reads"` on `commerce-resale-read-transport-1`), all expecting `SEMANTIC_CONFORMANCE grants drift`;
  resealed `profile-semantic-consumer-status-injection` adding `semanticConsumerStatus: "SEMANTIC_CONFORMANCE"` to the profile, expecting `profile field set drift`.
- **Vector set (5 cases per target, using each target's first bound vector — `canonical-encoding` vs `resale-read-transport`):**
  `vector-digest-drift`, `vector-path-unsafe`, `vector-path-missing-file`,
  `vector-field-set-drift`, and resealed `profile-vectors-differ`.
- **Catalogue OpenAPI binding and contract references (4 cases per target):**
  resealed `catalogue-openapi-binding-drift` (`openapi_path`),
  resealed `catalogue-openapi-sha256-drift` (`openapi_sha256`),
  `contract-only-bytes-drift`, and `integration-gate-bytes-drift`.
- **Command-set and schema digest map (4 cases per target, using `get_show`/`list_shows` for `read-model-reference-1` and `get_listing`/`list_bookings` for `commerce-resale-read-transport-1`):**
  resealed `command-set-digest-drift`, `schema-digest-map-drift`,
  `schema-digest-map-extra` (attempting to add an unbound read name), and
  `schema-digest-value-drift`.
- **Sidecar (5 cases per target):**
  `sidecar-form-drift`, `sidecar-missing-newline` (exact pinned manifest SHA-256 without `\n`),
  `sidecar-digest-drift`, `sidecar-missing` (path embeds `manifest.<revision>.json.sha256`),
  and `sidecar-repeats-manifest-field` (repeats `profile_sha256`).
- **Forbidden self-reference keys and profile field set (6 cases per target):**
  `manifest-self-reference-manifest-sha256`, `manifest-self-reference-final-commit`,
  resealed `profile-self-reference-profile-sha256`, resealed `profile-self-reference-commit`,
  resealed `profile-field-set-drift` (extra `unexpected`), and resealed `profile-missing-field` (deleted `non_claims`).

The new test `manifest-v1 verifier negative vectors reject revision-specific faults for both published read profiles`
in `sdk/conformance/conformance.test.mjs` derives both targets from
`docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`, cross-checks the
index, `SEMANTIC_GRANTS`, and on-disk profile bytes, verifies the unmutated
tuple returns `{ok: true, manifest_sha256: <pin>, profile_kind: "SEMANTIC_CONFORMANCE", profile_revision: <rev>}`
with exit 0 before and after the fault loop, verifies every single-fault mutant
returns exit 1, empty stderr, single-line JSON with `ok: false`, and the exact
sorted diagnostic set, asserts `semanticConsumerStatus === "HOLD_SEMANTIC"` on
the `read-model-reference-1` index row, and asserts `digestSnapshot()` across
all `POSITIVE_ARTIFACTS` is byte-identical before and after the run.

## Design deviation and AGENTS §8 classification

- **Design deviation (`sdk/src/manifest.ts` kept untouched):**
  The read-only design plan proposed placing `SEMANTIC_GRANTS` in
  `sdk/src/manifest.ts`. Repository inspection showed that `sdk/src/manifest.ts`
  is hash-pinned (`sha256: 18dc1693e58ad98766495faebe4d2e1ca5e23df92b9864b64ef497336ce1f557`)
  in `docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json` (`.pins.producer[34]`)
  and verified live by `Commerce grant lookup`, while it is not archived in
  `sdk/conformance/fixtures/bootstrap-2-inputs.json.gz`. Editing `sdk/src/manifest.ts`
  would mutate a pinned input and break `Commerce grant lookup`. Instead,
  `SEMANTIC_GRANTS` is defined and exported directly in
  `sdk/compat/verify_compat.mjs` (which has no hash pin in the repository),
  with an entrypoint guard around `main()` so `conformance.test.mjs` can import
  `SEMANTIC_GRANTS` without triggering CLI execution, and `sdk/src/manifest.ts`
  remains byte-identical.
- **AGENTS §8-B characterization (`SEMANTIC_CONFORMANCE grants drift`):**
  [`COMPATIBILITY_MANIFEST_V1.md`](../../docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md) §4
  lists the ordered minimum checks and does not specify a semantic-profile
  grants diagnostic. The added `SEMANTIC_CONFORMANCE grants drift` check in
  `sdk/compat/verify_compat.mjs` is bounded strictly to the two published read
  revisions whose grants are already pinned in profile bytes and
  `COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json`, mirrors the existing
  `BOOTSTRAP grants drift` check immediately after it without altering §4 check
  order, leaves unlisted `SEMANTIC_CONFORMANCE` revisions (including
  `commerce-fixture-8ba7f6c-1`) unchanged, and is identity-only rather than
  semantic qualification. Neither the contract nor
  `docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md` was edited.
- **Contract violations (AGENTS §8-C):** None found.

## Protected files and unchanged bytes

| Path or check | Command | Result |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object --no-filters` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object --no-filters` | `b607996c83a119c349f1cc90469ac1ba82764e20` (before and after) |
| `reference/v0.3-rc1/**` | `find ... \| sort -z \| xargs -0 sha256sum \| sha256sum` | `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `sdk/compat/manifests/manifest.read-model-reference-1.json` | `sha256sum` | `3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8` |
| `sdk/compat/manifests/manifest.read-model-reference-1.json.sha256` | `sha256sum` | `05f987a9a1351ddea9cf76d94e40c0fac580208813baabef7c6cecc31bedd3d4` |
| `sdk/compat/profiles/read-model-reference-1.profile.json` | `sha256sum` | `a80f14f0a1ad12ca4c282f2ecf3f81822c567dd936ec20734e0733b3d5e82f00` |
| `sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json` | `sha256sum` | `773abae8a27666e9c16467826a9bc4de3e42f8c9256ae4edc908dcfa774ffaa5` |
| `sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json` | `sha256sum` | `a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe` |
| `sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json.sha256` | `sha256sum` | `bffb0c05918c9cf78f289d61fa3aa97f9ef9f4a8b8e8e903438a0437548257c8` |
| `sdk/compat/profiles/commerce-resale-read-transport-1.profile.json` | `sha256sum` | `cef261993fa1371a74d12afb9266bc179839f9cb0eb3201b86a3846f0ceb1517` |
| `sdk/src/manifest.ts` | `sha256sum` | `18dc1693e58ad98766495faebe4d2e1ca5e23df92b9864b64ef497336ce1f557` |
| `sdk/generated/catalogue.ts` | `sha256sum` | `65cef827fa82b137e46b66f4302f2673f512ec26484910cf5de9d9f65f387b9a` |
| `sdk/sdk-pin.json` | `sha256sum` | `c82b38e2c3f783272de60eba8401eefd8687bffd57394deaf3639a5ba7511a6a` |
| `toolchains.json` | `sha256sum` | `f4a37d32d50340db6caf8a1f914b1cceb344d410d6c7a5a6299552bd9764e3b5` |
| `git diff --exit-code -- sdk/compat/manifests sdk/compat/profiles sdk/compat/inputs sdk/src sdk/generated sdk/generate sdk/sdk-pin.json toolchains.json docs/contracts/openapi docs/status reference/v0.3-rc1 sdk/conformance/vectors/canonical-encoding.vectors.json sdk/conformance/vectors/mixed-input.vectors.json reference/read_model/vectors/resale-read-transport.json sdk/conformance/vectors/commerce-fixture-tuple.vectors.json reference/booking_resale_admission/fixtures/commerce_journey_conformance_v1.json .github .aiops docs/tasks` | `git diff --exit-code` | Exit 0 (zero byte changes across all protected inputs, manifests, profiles, sidecars, OpenAPI, catalogue, status maps, CI, `.aiops/`, and `docs/tasks/`). |

## Commands actually run and results

Node `v24.22.1`, npm `11.21.1`, Python `3.13.5`, Cargo `1.98.1`. All commands
ran offline in the worktree.

| Command | Result |
| --- | --- |
| `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD`, `git rev-parse origin/main` | `281e825b4561becbc939513853161110ab294fce`, `agent/kix-plan-producer-read-profile-verifier-negatives`, cached `origin/main` equal. |
| `node --test --test-name-pattern='manifest-v1 verifier negative vectors reject revision-specific faults for both published read profiles\|manifest-v1 verifier negative vectors reject exactly one fault each' sdk/conformance/conformance.test.mjs` | Exit 0; 2 passed, 0 failed (`bootstrap-2` 78 cases + both read profiles 72 cases). |
| `npm --prefix sdk run conformance` | Exit 0; 61 passed, 0 failed (includes `Commerce grant lookup` verifying `sdk/src/manifest.ts` pin intact). |
| `npm --prefix sdk run verify-compat` | Exit 0; `{"ok":true,"manifest_sha256":"3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"read-model-reference-1"}`. |
| `node sdk/compat/verify_compat.mjs --manifest sdk/compat/manifests/manifest.commerce-resale-read-transport-1.json --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-resale-read-transport-1` | Exit 0; `{"ok":true,"manifest_sha256":"a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"commerce-resale-read-transport-1"}`. |
| `python3 scripts/check_sdk_client.py` | Exit 0; `sdk client pin ok: commands=94 node=24.22.1 sourceSha256=ed827de1a8bfe7c48612473965793dcaab65137e575f862761fd160f77ae4c1e`. |
| `python3 scripts/check_sdk_client.py --verify-source` | Exit 0; `producer source commit, tree and input bytes match`. |
| `python3 scripts/check_sdk_client.py --self-test` | Exit 0; `self-test: pass`. |
| `python3 scripts/check_ci_checker_wiring.py` (+ `--self-test`) | Exit 0; `scripts=39 plain=38 self_test=39 self_test_only=1 docs=24 citations=129`; `self-test: pass (13 negative controls)`. |
| `python3 scripts/check_ci_test_discovery.py` (+ `--self-test`) | Exit 0; `reference_suites=9 node_tests=8 modules=4 excluded=3`; `self-test: pass (18 negative controls)`. |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py` (+ `--self-test`) | Exit 0; `Counts: rows=51 COVERED=42 PARTIAL=8 NOT_COVERED=1`; `self-test: pass`. |
| `python3 scripts/check_docs_index.py` (+ `--self-test`) | Exit 0 after indexing this validation record; `self-test: pass`. |
| `python3 scripts/check_producer_qualification_tuple.py` (+ `--self-test`) | Exit 0; `self-test: pass`. |
| `python3 validation/2026-11-10-plan-commerce-consumer-binding-index/check_consumer_binding_index.py` (+ `--self-test`) | Exit 0; `self-test: pass (10 negative controls)`. |
| `python3 scripts/check_read_name_coverage.py` (+ `--self-test`) | Exit 0; `owner_decided=13 bound=11 not_bound=2 product_reads=7 product_not_bound=7 outside=1`; `self-test: pass (29 negative controls)`. |
| `python3 scripts/check_evidence_map_rollup.py` (+ `--self-test`) | Exit 0; `contracts=25`; `self-test: pass (16 negative controls)`. |
| `python3 scripts/check_status_register.py` (+ `--self-test`) | Exit 0; `paths=581 ev_ids=15 original32=32`; `self-test: pass`. |
| `python3 scripts/check_class_b_index.py` (+ `--self-test`) | Exit 0; `rows=218 sources=73 symbols=47`; `self-test: pass (20 negative controls)`. |
| `python3 scripts/check_openapi_contract.py` (+ `--self-test`) | Exit 0; `commands=94 core=40 fsm=44 read=10`; `self-test: pass`. |
| `python3 scripts/check_integration_gate_openapi.py` (+ `--self-test`) | Exit 0; `commands=94 productionEndpoint=false publicHost=false`; `self-test: pass`. |
| `python3 validation/2026-10-26-plan-sdk-compat-manifest-clause-evidence/repro_c4_check_order.py` | Exit 0; `C4 profile hash first: profile index=0 contract_only index=1 verifier exit=1`. |
| `python3 scripts/verify_runtime_architecture.py` | Exit 0; `architecture v5 + KTX-R1 dependency gate OK; durability/performance NOT certified`. |
| `python3 scripts/test_runtime_architecture.py` | Exit 0; 7 tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Exit 0. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 0; 139 passed (0 + 39 + 5 + 12 + 11 + 32 + 8 + 32 + 0 doc-tests), 0 failed, 0 ignored. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Exit 0. |
| `cargo tree --manifest-path runtime/Cargo.toml -p kix-kernel --edges normal --locked` | Exit 0; `kix-kernel v0.1.0 -> kix-types v0.0.0`. |
| `git diff --check` | Exit 0; no whitespace diagnostics. |

## Explicit non-claims and remaining uncertainty

- Semantic consumer status stays **`HOLD_SEMANTIC`**. `read-model-reference-1`
  keeps `grants: "none"`, and `commerce-resale-read-transport-1` keeps
  `grants: "local fixture resale reads only"`.
- This node supplies offline producer-identity negative evidence only. It does
  not qualify semantic conformance, N/N−1 compatibility, production readiness,
  durability, distributed fencing, bank/PG exactly-once, chain finality, legal
  compliance, audit approval, or external `kix-commerce-apps` acceptance.
- Move, ZK proving, disposable localnet, and full multi-crate workspace builds
  requiring offline-unresolvable crates (`duckdb`) were not run locally.
- Hosted exact-head KTX and KIX protocol CI and non-author A2 review remain
  pending after supervisor commit/PR; local passes are not hosted CI or merge
  authorization.
- Whether `SEMANTIC_CONFORMANCE grants drift` should later be promoted into a
  normative `COMPATIBILITY_MANIFEST_V1.md` §4 clause (or extended to future
  published semantic profiles) remains a follow-up decision outside this node.

## Changed paths

- `sdk/compat/verify_compat.mjs`
- `sdk/conformance/vectors/manifest-verifier-negative.vectors.json`
- `sdk/conformance/conformance.test.mjs`
- `sdk/README.md`
- `docs/README.md`
- `validation/2026-12-08-plan-producer-read-profile-verifier-negatives/README.md`
