# SDK compatibility-manifest residual PARTIAL closure

Builder evidence for the loop-proposed node
`plan-sdk-compat-map-residual-partial-closure`. The supervisor session
specification is the task input; there is no GitHub issue or repository task
document under `docs/tasks/`. This is not an ASTRA program-mode session: no
signer and no delivery marker.

The worktree started on
`agent/kix-plan-sdk-compat-map-residual-partial-closure` at
`800c0fa3e4a16d61e38046ed9e11663126a807b4`, which the cached `origin/main`
also resolved to (zero local base delta). The supervisor's no-network
instruction governs this session, so no `git fetch` occurred and remote
freshness is unverified. Implementation and delivery commit SHAs are pending
the supervisor's commit. Hosted KTX/KIX CI and the A2 non-author review are
outside this builder session.

## Scope and result

The node closes the five test-only `PARTIAL` rows of
[`SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md`](../../docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md)
with executable assertions in `sdk/conformance/conformance.test.mjs`. It adds
four tests and no new vector case; no verifier, client, generator, catalogue,
OpenAPI, manifest, profile, sidecar, vector or `reference/v0.3-rc1/**` byte is
changed or regenerated. The map now reads
`Counts: rows=51 COVERED=47 PARTIAL=3 NOT_COVERED=1`.

`C1-PARSESTRICT-BODIES`, `C2-SOURCE-REFS` and `C2-B2-SOURCE-PIN` stay
`PARTIAL` with owner `p-sdk follow-up` and their existing gap text.
`C3-SEMANTIC-KIND-DEFERRED` stays `NOT_COVERED` with owner
`contract-compatibility-profile`. No verifier stage ordering, waiver,
tolerance, policy value, semantic, N/N−1, production or approval
qualification is decided.

## Row disposition

| Row | Prior status | Evidence added here |
| --- | --- | --- |
| `C1-APPLIES-TO` | PARTIAL: OpenAPI formatting had no independent assertion. | New `manifest, profile, vector and OpenAPI bytes keep their contract encodings`: bootstrap-1/bootstrap-2 manifests, all three current/historical profiles and both bound vectors round-trip through `canonicalStringify`/`parseStrict`; both OpenAPI pins parse as JSON, reject canonical parsing with `whitespace`, carry two-space indentation and a final newline, contain no CR, and differ from compact JSON. |
| `C3-CATALOGUE-COUNTS` | PARTIAL: historical 40-entry catalogue and sorting were only pin-supported. | New `historical and current profile catalogues stay sorted with their declared command counts`: 40/84/94 unique keys, code-point sorted, and `command_set_sha256` recomputed from the canonical key array. |
| `C3-NON-CLAIMS` | PARTIAL: non-claims were byte-pinned but not content-asserted. | New `historical bootstrap profiles disclaim semantic, N/N-1, production, audit and approval grants`: both historical profiles deep-equal the four required disclaimers. |
| `C5-B1-NOT-REGENERATED` | PARTIAL: no assertion on extra files in the generation output directory. | New `manifest generation emits only the read-model-reference-1 triple and leaves historical revisions byte-identical`: the generator's recursive output file set is exactly the profile, manifest and sidecar. |
| `C5-NO-REWRITE-OLD-MANIFEST` | PARTIAL: byte comparison but no proof old revisions are untouched by generation. | Same test: six historical manifest/profile/sidecar SHA-256 values are unchanged, the historical paths do not exist in the output root or fixture root, and `digestSnapshot()` is unchanged. |

The map's `test-only` disposition keeps the five rows in the executable
column; the checker gained `ROW_TEST_BINDINGS`, which requires each bound row
to stay `COVERED`, cite its exact test, and retain the literal test anchors.
`NON_CLAIMS` now also requires `no verifier ordering`, `no waiver` and
`no policy value` in §5. Self-test controls moved from the now-covered
`C1-APPLIES-TO` row to the still-`PARTIAL` `C1-PARSESTRICT-BODIES` row and add
downgraded-status, missing-citation, removed-test and removed-anchor controls.

## Commands run and results

All commands ran in the worktree in the foreground. Node was `v24.22.1` and
Python was `3.13.5`, matching `toolchains.json` Node major 24.

| Command | Result |
| --- | --- |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (matches lock) |
| `git hash-object runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` (matches lock) |
| `npm --prefix sdk run conformance` | exit 0; 72 tests pass, 0 fail |
| `npm --prefix sdk run verify-compat` | exit 0; `{"ok":true,...}` verdict for `read-model-reference-1` |
| `python3 scripts/check_sdk_client.py` | exit 0; `commands=94 node=24.22.1` |
| `python3 scripts/check_sdk_client.py --verify-source` | exit 0; producer commit/tree/input bytes match |
| `python3 scripts/check_sdk_client.py --self-test` | exit 0; `self-test: pass` |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py` | exit 0; `Counts: rows=51 COVERED=47 PARTIAL=3 NOT_COVERED=1` |
| `python3 scripts/check_sdk_compat_manifest_evidence_map.py --self-test` | exit 0; 107 negative fixtures pass |
| `python3 scripts/check_evidence_map_rollup.py` | exit 0; `contracts=25` |
| `python3 scripts/check_evidence_map_rollup.py --self-test` | exit 0; 16 negative controls pass |
| `python3 scripts/check_docs_index.py` | exit 0 |
| `python3 scripts/check_ci_checker_wiring.py` | exit 0; 49 scripts, 26 docs |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | exit 0; 13 negative controls pass |
| `python3 scripts/check_ci_test_discovery.py` | exit 0; 9 reference suites, 8 node tests, 4 modules |
| `python3 scripts/check_ci_test_discovery.py --self-test` | exit 0; 18 negative controls pass |
| `git diff --check` | exit 0 (no whitespace errors) |
| `git diff --name-only -- sdk/generated sdk/compat sdk/generate sdk/conformance/vectors sdk/src sdk/compat/verify_compat.mjs` | empty |
| `git status --porcelain -- .github .aiops docs/tasks reference/v0.3-rc1` | empty |

## Changed paths

- `sdk/conformance/conformance.test.mjs` — four tests, generator input const, files helper; `compareCodePoints` import.
- `scripts/check_sdk_compat_manifest_evidence_map.py` — `ROW_TEST_BINDINGS`, test-anchor checks, extended non-claims, retargeted and new self-test controls.
- `docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md` — five rows to `COVERED`, §5 non-claims, Counts.
- `docs/status/EVIDENCE_MAP_ROLLUP.md` — verbatim Counts copy.
- `docs/README.md` — index entry for this record.
- `validation/2026-12-09-plan-sdk-compat-map-residual-partial-closure/README.md` — this record.

## Existing coverage mapping

Before this node, the five rows were `PARTIAL` with named gaps recorded in the
map. The existing positive manifest/profile reproduction, the 78-case
`bootstrap-2` negative matrix, the two published read-profile negative
matrices and the generator core-source drift test were already sufficient for
their own rows. This node adds only the assertions named in the table above;
it duplicates no existing test and adds no vector case.

## Non-claims

These tests are local, offline and source-informed. They do not establish
semantic conformance, N/N−1 qualification, production fitness, audit or
approval evidence, clean-room independence, verifier stage ordering, a waiver,
a tolerance, a policy value, or any hosted exact-head CI result. No SDK,
manifest, profile, sidecar, catalogue, OpenAPI or `reference/v0.3-rc1/**` byte
is regenerated or overwritten. The SD1 tuple is unchanged and remains
`OPEN`/`User`.
