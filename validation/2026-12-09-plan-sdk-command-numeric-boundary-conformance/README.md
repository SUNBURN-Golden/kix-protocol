# SDK command numeric boundary conformance

Builder evidence for the loop-proposed node
`plan-sdk-command-numeric-boundary-conformance`. The supervisor session
specification is the task input; there is no GitHub issue or repository task
document under `docs/tasks/`.

The worktree started on
`agent/kix-plan-sdk-command-numeric-boundary-conformance` at
`9f9840041f8802573599340e175cd8782ee72cd1`, which the cached `origin/main`
also resolved to (zero local base delta). The supervisor's no-network and
no-Git/GitHub instruction governs this builder session, so no `git fetch`
occurred and remote freshness is unverified. The deliverable is the worktree
patch; the implementation and final delivery commit SHAs are pending the
supervisor's commit. Hosted KTX/KIX CI and the A2 non-author review are
outside this builder session.

## Scope and result

The node adds offline, schema-driven conformance evidence for the numeric and
bounded-string boundaries of the generated 0.x local-call client
(`createLocalCallClient` → `validateSchema`) over the pinned 94-action
catalogue (40 core + 44 FSM + 10 point query). One standalone companion vector
and four node tests prove:

- every schema-declared integer property (99: 41 with declared
  `minimum: 0` / `maximum: 1000000000000`, 58 with `type: "integer"` and no
  declared bound) accepts its accepted boundary and rejects `minimum−1`,
  `maximum+1`, a fraction, a numeric string, a boolean, `null`, `-0` and a
  value outside the safe-integer range;
- every schema-declared bounded string property (177, all `minLength: 1` /
  `maxLength: 300`) accepts its minimum and maximum length and rejects
  `minLength−1` and `maxLength+1`;
- every rejection occurs before the caller-supplied transport is called (the
  call count stays 0), and every accepted value is forwarded unchanged with no
  coercion or rounding.

This is SDK/schema boundary conformance only. No server, wire transport,
storage, network or protocol command executes. The new vector is a standalone
companion: it is not added to any manifest or profile, and all pinned
producer, generated SDK, manifest, profile and client bytes are unchanged.
`grants` remains `none` and the semantic consumer status remains
`HOLD_SEMANTIC`. No semantic, N/N−1, production, audit or user-acceptance
qualification is claimed.

## Existing coverage mapping

| Requirement | Existing coverage | Classification |
| --- | --- | --- |
| Catalogue pin is the 94-action tuple (40 core / 44 FSM / 10 read) | `conformance.test.mjs::catalogue pin matches the contract-only OpenAPI and the source contract` checks counts, map sizes and the OpenAPI/source pins. | Sufficient for counts and pins; no per-field boundary exercise. |
| Every catalogue action accepts a minimal body and rejects one schema violation | `conformance.test.mjs::every catalogue command accepts a minimal body and rejects schema violations` exercises generated `COMMAND_SCHEMAS` generically for all 94 actions. | Partially covers numeric/string typing; one wrong-type case per command and no boundary, `-0`, safe-range, negation or dispatch assertion. |
| Client validates an unknown field / missing required / domain mismatch before transport | Same generic test plus `client surface does not carry a URL, credential, or repeat-call API`. | Different predicates; not numeric or length boundaries. |
| Point-query invocation and transport dispatch | `conformance.test.mjs::published point-query invocation conformance` and the resale SDK-boundary test. | Type, not numeric or length boundaries. |
| Every declared integer and bounded-string boundary, including `-0` and safe-integer range, rejected before transport and forwarded unchanged | None. | Not covered before this node. |

## Added evidence and gap addressed

New tests appended to `sdk/conformance/conformance.test.mjs` (append only;
existing helpers and tests are untouched):

- `command numeric boundary conformance: pin and field inventory` — pins the
  catalogue tuple and the OpenAPI/source/FSM byte digests and Git blobs;
  re-derives the field inventory from `COMMAND_SCHEMAS` and requires it to
  equal the vector (99 integer fields: 41 bounded `0..1000000000000` and 58
  unbounded; 177 bounded string fields `1..300`); records action coverage
  (50 actions with integer fields, 40 with bounded strings, 64 in the union:
  40 core / 22 FSM / 2 read); asserts the case-class matrix; and asserts the
  vector path is bound by no manifest or profile.
- `command numeric boundary conformance: rejected values never reach transport`
  — for each of the 99 integer fields, eight rejection classes (792 cases):
  declared `minimum−1` / `maximum+1` (`CONSTRAINT`) for the 41 bounded fields;
  safe-integer `minimum−1` / `maximum+1` (`WRONG_TYPE`) for the 58 unbounded
  fields; and `1.5`, `"1"`, `true`, `null`, `-0` and `9007199254740992`
  (`WRONG_TYPE`) for all fields. Each case uses a fresh counting client and
  asserts the transport call count is 0. `-0` is constructed in JavaScript and
  asserted with `Object.is`.
- `command numeric boundary conformance: accepted boundaries forward unchanged`
  — for each of the 99 integer fields, both accepted boundaries dispatch once
  (198 dispatches): declared `minimum`/`maximum` for bounded fields and
  `±9007199254740991` for unbounded fields. Each accepted value is asserted
  with `Object.is` on the exact envelope body reference, sibling fields are
  unchanged, the envelope key set is exact, and the transport return value
  passes through.
- `command bounded string boundary conformance: length boundaries` — for each
  of the 177 bounded string fields, length 1 and length 300 are accepted
  (137 non-domain fields dispatch twice each; the 40 `domain` fields dispatch
  the pinned domain once) and length 0 and length 301 are rejected with
  `CONSTRAINT` before transport (354 rejections). For `domain`, the declared
  length boundaries are additionally proven at `validateSchema` level, and a
  schema-valid non-pinned domain of each boundary length is rejected with
  `DOMAIN_MISMATCH` before transport.

The standalone vector is
`sdk/conformance/vectors/command-numeric-boundaries.vectors.json`. It pins the
catalogue/source bytes, the full 99-row integer and 177-row bounded-string
inventory, the integer and string case-class matrices, the safe-integer
window, action coverage counts and explicit non-claims. It is not referenced
by any manifest or profile.

## Contract, characterization and non-claims

No contract violation was found. One contract-undefined characterization is
recorded (AGENTS.md §8B): the 58 FSM and point-query integer properties
declare `type: "integer"` with no `minimum` or `maximum`. The suite therefore
exercises the client's effective safe-integer type window
(`±9007199254740991`) for those fields and rejects `±9007199254740992`; no
protocol bound is invented. This is an interpretation recorded in the vector
(`integer_bound_semantics`), not a product-policy value, so no
`DECISION_REQUIRED.md` is warranted. The 171 string-typed properties with no
declared `minLength`/`maxLength` are outside this node's bounded-string scope
and no length bound is invented for them.

The `domain` equality rule in `sdk/src/client.ts` is contract-defined
(§8A): `validateSchema` accepts length 1 and length 300 for a non-pinned
domain, while `createLocalCallClient` rejects every schema-valid domain other
than `kix:fixture:lifecycle:0.3` with `DOMAIN_MISMATCH` before transport. The
test records both levels and does not change the client.

This record supplies no semantic conformance, no N/N−1 compatibility, no
production fitness, no durability, no legal or external-acceptance conclusion,
and no audit or approval grant. It does not qualify `HOLD_SEMANTIC` consumers
or change `grants: "none"`. No network, Sui testnet/mainnet, real funds,
provider/bank/KYC call, runtime, storage engine or new command is involved.
Local test and checker passes are not hosted exact-head CI and do not
authorize merge.

## Protected files and unchanged bytes

| Path or check | Command | Result |
| --- | --- | --- |
| `runtime/crates/kix-kernel/src/lib.rs` | `git hash-object` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` (before and after) |
| `runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `git hash-object` | `b607996c83a119c349f1cc90469ac1ba82764e20` (before and after) |
| `sdk/generated/**`, `sdk/compat/**`, `docs/contracts/**`, `reference/v0.3-rc1/**`, `.aiops/**` | `git diff --exit-code -- sdk/generated sdk/compat docs/contracts reference/v0.3-rc1 .aiops` | Exit 0; no diff. |
| `sdk/src/**`, `sdk/generate/**`, `sdk/sdk-pin.json` | no write occurred | unchanged |
| `.github/**`, `docs/tasks/**` | no write occurred | unchanged |

## Commands actually run and results

Node 24.22.1 and Python 3.13.5 in the worktree. All commands ran in the
foreground.

| Command | Result |
| --- | --- |
| `git rev-parse --abbrev-ref HEAD` | `agent/kix-plan-sdk-command-numeric-boundary-conformance`. |
| `git rev-parse HEAD`; `git rev-parse origin/main` | `9f9840041f8802573599340e175cd8782ee72cd1` for both (cached `origin/main`, no fetch). |
| `node --version` | `v24.22.1` (matches `toolchains.json` `nodeMajor` 24). |
| `node --test --test-name-pattern "command numeric boundary\|command bounded string boundary" sdk/conformance/conformance.test.mjs` | Exit 0. 4 tests passed, 0 failed. |
| `npm --prefix sdk run conformance` | Exit 0. 68 tests passed, 0 failed (was 64 before this node). |
| `npm --prefix sdk run verify-compat` | Exit 0. `{"ok":true,"manifest_sha256":"3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8","profile_kind":"SEMANTIC_CONFORMANCE","profile_revision":"read-model-reference-1"}`. |
| `python3 scripts/check_sdk_client.py` | Exit 0. `sdk client pin ok: commands=94 node=24.22.1 sourceSha256=ed827de1a8bfe7c48612473965793dcaab65137e575f862761fd160f77ae4c1e`. |
| `python3 scripts/check_sdk_client.py --verify-source` | Exit 0. Adds `producer source commit, tree and input bytes match`. |
| `python3 scripts/check_sdk_client.py --self-test` | Exit 0. `self-test: pass`. |
| `python3 scripts/check_docs_index.py` | Exit 0. `docs index ok: scanned=613 indexed=578 allowlisted=35` after this record is indexed. |
| `python3 scripts/check_docs_index.py --self-test` | Exit 0. `self-test: pass` after reporting each negative control. |
| `python3 scripts/check_ci_checker_wiring.py` | Exit 0. `ci checker wiring ok: scripts=49 plain=48 self_test=49 self_test_only=1 docs=26 citations=160`. |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | Exit 0. `self-test: pass (13 negative controls)`. |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f`, `b607996c83a119c349f1cc90469ac1ba82764e20`. |
| `git diff --exit-code -- sdk/generated sdk/compat docs/contracts reference/v0.3-rc1 .aiops` | Exit 0; empty. |
| `git diff --check` | Exit 0; no whitespace diagnostics. |
| `git status --porcelain` | `M docs/README.md`; `M sdk/conformance/conformance.test.mjs`; `?? sdk/conformance/vectors/command-numeric-boundaries.vectors.json`; `?? validation/2026-12-09-plan-sdk-command-numeric-boundary-conformance/`. |

`npm --prefix sdk run generate` was deliberately not run: it rewrites generated
bytes. `scripts/check_sdk_client.py` regenerates into a temporary directory and
was used instead.

No Rust path changed, so the `ktx-kernel.yml` cargo test/clippy/fmt equivalents
were not applicable to this node. No workflow file was edited.

## Exact-head CI

Not run in this builder session. The supervisor commits and pushes the
worktree patch; hosted KTX kernel verification and KIX protocol verification
must be read at the exact final task head before any merge proposal. Local
results above are not hosted CI evidence.

## Remaining uncertainty and follow-up candidates

- The 58 unbounded integer fields have no declared protocol bound. Whether a
  protocol-level bound should exist is a contract question outside this node;
  this record covers only the client's safe-integer type behavior.
- The 171 unbounded string properties are not exercised for length; the
  acceptance text scopes the suite to bounded string fields.
- Hosted exact-head CI, the A2 non-author review and merge remain with the
  supervisor.

## Changed paths

- `sdk/conformance/conformance.test.mjs` (append only)
- `sdk/conformance/vectors/command-numeric-boundaries.vectors.json` (new)
- `docs/README.md` (index entry)
- `validation/2026-12-09-plan-sdk-command-numeric-boundary-conformance/README.md` (new)
