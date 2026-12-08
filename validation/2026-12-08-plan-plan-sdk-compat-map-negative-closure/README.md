# SDK compatibility-manifest negative-case closure

Builder evidence for the loop-proposed node
`plan-plan-sdk-compat-map-negative-closure`. The supervisor session
specification is the task input; there is no GitHub issue or repository task
document under `docs/tasks/`.

The worktree started on `agent/kix-plan-plan-sdk-compat-map-negative-closure`
at `585d8cc561513944d77986369ab945d4ca018ce0`, which the cached
`origin/main` also resolved to (zero local base delta). The supervisor's
no-network instruction governs this session, so no `git fetch` occurred and
remote freshness is unverified. The deliverable is the worktree patch;
implementation and final delivery commit SHAs are pending the supervisor's
commit. Hosted KTX/KIX CI and the A2 non-author review are likewise outside
this builder session.

## Scope and result

The node converts the offline-mutable `PARTIAL` rows of
[`SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md`](../../docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md)
into executable `COVERED` rows without regenerating any SDK, manifest,
profile, sidecar or bound-vector bytes. It appends 22 single-fault cases to
the companion `bootstrap-2` negative-vector matrix (78 total) and adds one
disposable-root generator test. Fourteen rows flip to `COVERED`; the map now
reads `Counts: rows=51 COVERED=42 PARTIAL=8 NOT_COVERED=1`.
`C3-SEMANTIC-KIND-DEFERRED` stays `NOT_COVERED` with owner
`contract-compatibility-profile`. No p-sdk-1 manifest, full-catalogue vector,
semantic, production or N/N−1 work is supplied.

The original 56 companion cases and all positive bytes are unchanged. The
existing map checker was extended from simple case-name citations to exact
per-case `{surface, op, path, key, expect_errors, distinguishing fields}`
bindings plus clause field/diagnostic pairs, with a new §5 test binding and
in-memory negative controls.

## Existing coverage mapping and added evidence

| Flipped row | Prior status and gap | Evidence added here |
| --- | --- | --- |
| `C2-FIELD-SET-CLOSED` | PARTIAL: missing required field not exercised. | New `manifest-missing-required-field` deletes `generator` and requires `manifest field set drift` and `generator field set drift`. |
| `C2-PROFILE-REVISION` | PARTIAL: traversal revision and missing expected profile not exercised. | New `manifest-profile-revision-traversal` and `profile-file-missing`; existing format/mismatch cases retained. |
| `C2-PROFILE-SHA256` | PARTIAL: profile-side `profile_sha256` self-reference not exercised. | New `profile-self-reference-profile-sha256`; existing digest-format case retained. |
| `C2-CONTRACT-REFS` | PARTIAL: path mismatch and Git-blob negatives absent. | New `contract-only-path-mismatch`, `integration-gate-path-mismatch`, `contract-only-git-blob-drift`, `integration-gate-git-blob-drift`; existing unsafe-path and bytes cases retained. |
| `C2-GENERATOR` | PARTIAL: running Node major mismatch not exercised. | New `generator-running-node-major-mismatch` with temporary `toolchains.json` major 25 on Node 24; existing path/hash/toolchain cases retained. |
| `C2-VECTORS` | PARTIAL: malformed path and missing vector file absent. | New `vector-path-malformed` (non-string path) and `vector-path-missing-file`; existing shape/field-set/unsafe/digest cases retained. |
| `C2-SIDECAR` | PARTIAL: digest without trailing newline not exercised. | New `sidecar-missing-newline` (64 hex, no newline); existing absent/form/digest/self-reference cases retained. |
| `C2-FORBIDDEN-KEYS` | PARTIAL: four of five forbidden keys absent. | New `manifest-self-reference-manifest-digest`, `manifest-self-reference-manifest-sha256`, `manifest-self-reference-delivery-head`, `manifest-self-reference-consumer-head`; `final_commit` retained. |
| `C3-PROFILE-PATH` | PARTIAL: traversal/absent distinctions partially covered. | Reuses the new traversal and absent-profile cases together with the existing format/backslash cases. |
| `C3-PROFILE-FIELDS` | PARTIAL: missing declared field not exercised. | New `profile-missing-field` deletes `non_claims`; existing extra-field case retained. |
| `C3-GRANTS` | PARTIAL: `none` grant value not exercised. | New `profile-grants-semantic-none`; existing `other-grants` case retained. |
| `C3-SCHEMA-DIGESTS` | PARTIAL: extra command key and OpenAPI SHA-256 drift absent. | New `schema-digest-map-extra` and `catalogue-openapi-sha256-drift`; existing map/value/OpenAPI-path cases retained. |
| `C3-PROFILE-NO-SELF-REF` | PARTIAL: `final_commit` profile self-reference absent. | New `profile-self-reference-final-commit`; `profile_sha256` and `commit` cases retained. |
| `C5-SOURCE-PIN-GUARD` | PARTIAL: no executable generator negative. | New `manifest generator refuses a drifted core source`: positive copy reproduces the three checked-in outputs byte-for-byte, then a whitespace-only mutation of `reference/v0.3-rc1/protocol_contract.json` yields exit 1, empty stdout, exact `generate_manifest: protocol_contract.json drifted from the core pin`, and no output directory. |

The eight remaining `PARTIAL` rows (`C1-APPLIES-TO`,
`C1-PARSESTRICT-BODIES`, `C2-SOURCE-REFS`, `C2-B2-SOURCE-PIN`,
`C3-CATALOGUE-COUNTS`, `C3-NON-CLAIMS`, `C5-B1-NOT-REGENERATED`,
`C5-NO-REWRITE-OLD-MANIFEST`) keep owner `p-sdk follow-up`.
`C3-SEMANTIC-KIND-DEFERRED` keeps `NOT_COVERED` and owner
`contract-compatibility-profile`.

## Bindings, case-to-row map and checker changes

The 22 appended cases and their rows are pinned in
`scripts/check_sdk_compat_manifest_evidence_map.py::MANIFEST_NEGATIVE_CASES`.
The checker requires each bound row to be `COVERED`, to cite
`conformance.test.mjs::manifest-v1 verifier negative vectors reject exactly
one fault each`, to cite every bound case exactly, and to carry the rendered
field/diagnostic clause pairs. It rejects a case appearing on an unbound row,
a changed surface/op/path/key, a changed `expect_errors` set, a lost `absent`
or `toolchains_node_major` flag, a changed mutation value, a non-BOOTSTRAP
`bootstrap-2` context, or a duplicated cited case. `TEST_BINDINGS` binds
`C5-SOURCE-PIN-GUARD` to the new generator test, the
`EXPECTED_SOURCE_SHA256`/`source_pin_errors` anchors and the exact diagnostic
in both the generator source and the conformance test.

The matrix keeps the document shape
`{profile: "kix-compat-manifest-negative/1", verifier, expect: {BOOTSTRAP,
bootstrap-2}, cases}` and stays canonical (code-point key order, no trailing
newline). `conformance.test.mjs` now resets the manifest, profile and
`toolchains.json` before every case, and asserts that the running Node major
equals the checked-in `toolchains.json` major (24) before exercising the
running-major case.

## Protected files and unchanged bytes

| Path or check | Command | Result |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` (before and after) |
| `reference/v0.3-rc1/**` | `find ... \| sort -z \| xargs -0 sha256sum \| sha256sum` | `45ec1688d8af35fe409e17a59980d80754704731b67420fb7c1bdbed9618193b` |
| `sdk/compat/manifests/manifest.bootstrap-2.json` | `sha256sum` | `eec1750532d319ea06d8ae61bafa77316067088a84a9b70d20a1f6966dfba1e0` |
| `sdk/compat/manifests/manifest.bootstrap-2.json.sha256` | `sha256sum` | `bb4903cb817829f9513b47fc1f60498744ed93355ae8b61511a15a31aa99c8c3` |
| `sdk/compat/profiles/bootstrap-2.profile.json` | `sha256sum` | `c356b923997cefc132e63e73a179d5922dd7cb2124b9e9b399c662cd49803b73` |
| `sdk/conformance/vectors/canonical-encoding.vectors.json` | `sha256sum` | `3446c13847bb153df06c1d5d3b7f09cd3b1648ac10bb0cc76d7b65c7014e99c2` |
| `sdk/conformance/vectors/mixed-input.vectors.json` | `sha256sum` | `9e2441ddefc22a2f8c7be230436620908b735b128b9445b7a5a916e4d86a2e19` |
| `git diff --name-only -- sdk/compat sdk/generated sdk/generate sdk/conformance/vectors/canonical-encoding.vectors.json sdk/conformance/vectors/mixed-input.vectors.json` | `git diff` | Empty; no generated/manifest/profile/sidecar/bound-vector path changed. |
| `.github/**` | `git status --porcelain -- .github` | Empty; no CI-file change. |
| `.aiops/**`, `docs/tasks/**` | no edit | Untouched. |

## Commands actually run and results

Node 24.22.1, npm 11.21.1, Python 3.13.5, cargo 1.98.1. All commands ran in
the foreground in the worktree.

| Command | Result |
| --- | --- |
| `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD`, `git rev-parse origin/main` | `585d8cc561513944d77986369ab945d4ca018ce0`, `agent/kix-plan-plan-sdk-compat-map-negative-closure`, cached `origin/main` equal. |
| `node -e` canonical round-trip of `manifest-verifier-negative.vectors.json` | Canonical bytes match; no trailing newline; 20,124 bytes; 78 cases; first 56 cases deep-equal `HEAD`. |
| `npm --prefix sdk run conformance` | Exit 0. 60 tests passed, 0 failed; includes `manifest-v1 verifier negative vectors reject exactly one fault each` and `manifest generator refuses a drifted core source`. |
| `npm --prefix sdk run verify-compat` | Exit 0. `{"ok":true,"manifest_sha256":"3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8",...}`. |
| `python3 scripts/check_sdk_client.py` | Exit 0. `commands=94 node=24.22.1 sourceSha256=ed827de1…4c1e`. |
| `python3 scripts/check_sdk_client.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py` | Exit 0. `Counts: rows=51 COVERED=42 PARTIAL=8 NOT_COVERED=1`. |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py --self-test` | Exit 0. 100 negative fixtures plus injected positive control; memory only. |
| `python3 scripts/check_evidence_map_rollup.py` (+ `--self-test`) | Exit 0; 16 negative controls. |
| `python3 scripts/check_docs_index.py` (+ `--self-test`) | Exit 0 after this record was added. |
| `python3 scripts/check_ci_checker_wiring.py` (+ `--self-test`) | Exit 0; 13 negative controls. |
| `python3 scripts/check_ci_test_discovery.py` (+ `--self-test`) | Exit 0; 18 negative controls. |
| `python3 scripts/check_status_register.py` (+ `--self-test`) | Exit 0. |
| `python3 scripts/check_class_b_index.py` (+ `--self-test`) | Exit 0; 20 negative controls. |
| `python3 scripts/verify_runtime_architecture.py` | Exit 0. Dependency gate OK; durability/performance NOT certified. |
| `python3 scripts/test_runtime_architecture.py` | Exit 0. 7 tests passed. |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | Exit 0. |
| `cargo test --manifest-path runtime/Cargo.toml -p kix-kernel --locked` | Exit 0. 139 tests passed (0 + 39 + 5 + 12 + 11 + 32 + 8 + 32 across binaries), 0 failed, 0 ignored. |
| `cargo clippy --manifest-path runtime/Cargo.toml -p kix-kernel --all-targets --locked -- -D warnings` | Exit 0. |
| `git diff --check` | Exit 0; no whitespace diagnostics. |

### Removal controls

An in-memory harness imported the checker, loaded the real map, contract and
fixtures, and mutated only the loaded bytes (no file writes). Baseline
findings were 0. Each control re-ran `find_problems` and required exactly one
targeted diagnostic.

| Removal or mutation | Expected and observed diagnostic |
| --- | --- |
| Remove `contract-only-git-blob-drift` from the vector file | `C2-CONTRACT-REFS: …::contract-only-git-blob-drift: missing vector case` |
| Remove `vector-path-malformed` | `C2-VECTORS: …::vector-path-malformed: missing vector case` |
| Remove `profile-grants-semantic-none` | `C3-GRANTS: …::profile-grants-semantic-none: missing vector case` |
| Remove `profile-self-reference-final-commit` | `C3-PROFILE-NO-SELF-REF: …::profile-self-reference-final-commit: missing vector case` |
| Remove the `manifest generator refuses a drifted core source` test | `C5-SOURCE-PIN-GUARD: sdk/conformance/conformance.test.mjs::manifest generator refuses a drifted core source: missing cited test` |
| Delete the `contract.contract_only.gitBlob` field/diagnostic pair from the row clause | `C2-CONTRACT-REFS: missing field/diagnostic pair for contract-only-git-blob-drift` |

The checker self-test additionally exercises in-memory mutations for every
binding family: missing/duplicated/wrong-context cases, changed surface/op/
path/key/errors, lost `absent`/`toolchains_node_major` flags, changed
mutation values, the five forbidden keys, and the §5 test/diagnostic anchors.
The conformance test itself fails if an expected case is altered so that its
error set no longer matches, because it asserts the exact sorted error set for
every case.

## Contract, characterization and non-claims

No new contract violation or contract-undefined characterization was found.
The §3 check-order resolution and §4 depth/parser-reason characterizations are
unchanged. Bootstrap-2 grants catalogue-schema binding only. This record
supplies no semantic conformance evidence, no N/N−1 qualification, no
production fitness, no audit or approval grant, and no regeneration of
repository SDK/manifest/profile/sidecar/vector bytes. No network, Sui
testnet/mainnet, real funds/provider/bank/KYC calls, runtime, new command,
policy value, storage engine, grade change or independent A2 review is
supplied. Local checker/test passes are not hosted exact-head CI or merge
authorization.

## Changed paths

- `sdk/conformance/vectors/manifest-verifier-negative.vectors.json`
- `sdk/conformance/conformance.test.mjs`
- `scripts/check_sdk_compat_manifest_evidence_map.py`
- `docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md`
- `docs/status/EVIDENCE_MAP_ROLLUP.md`
- `sdk/README.md`
- `docs/README.md`
- `validation/2026-12-08-plan-plan-sdk-compat-map-negative-closure/README.md`
