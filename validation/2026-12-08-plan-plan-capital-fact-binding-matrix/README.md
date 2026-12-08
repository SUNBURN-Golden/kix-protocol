# plan-plan-capital-fact-binding-matrix — builder evidence

**Node:** `plan-plan-capital-fact-binding-matrix` · **Date:** 2026-12-08 ·
**State:** builder-complete; supervisor owns commit, push, PR and exact-head CI

## Basis

- Observed `origin/main` and base commit: `09d839a915ea8b2f589231de3b99cccc2c634835`.
- Node worktree branch: `agent/kix-plan-plan-capital-fact-binding-matrix`.
- No implementation commit is created by the builder; the supervisor records the
  exact implementation/final head SHA after committing this worktree.
- The task document is the node plan supplied to the builder session. No
  `docs/tasks/` document, fixture, contract, catalogue, SDK byte or policy value
  was edited.

## Deliverable

A non-normative, machine-readable consumer fact matrix for `kix-capital`:

- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json` — 8 facts, 53 families,
  121 cells, 3 published reads, 19 `NOT_BOUND` / `repair=NONE` cells.
- `docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.md` — human-readable mirror with
  the fact table, 53-row family coverage, owner register and non-claims.
- `scripts/check_capital_fact_binding_matrix.py` — stdlib-only checker with
  `--self-test` (14 negative controls).
- `.github/workflows/protocol.yml` — exactly the two checker invocations added
  to the existing `Stdlib offline document checks` run block.
- `docs/README.md` — one validation-index section linking the matrix, record,
  companion index and this evidence file.

## Changed paths

```
.github/workflows/protocol.yml
docs/README.md
docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.json   (new)
docs/status/CAPITAL_FACT_BINDING_MATRIX_V1.md     (new)
scripts/check_capital_fact_binding_matrix.py      (new)
validation/2026-12-08-plan-plan-capital-fact-binding-matrix/README.md (new)
```

No change under `docs/contracts/`, `reference/`, `sdk/`, `runtime/`, `.aiops/`
or `docs/tasks/`.

## Locked blobs (AGENTS.md §4)

Before: `runtime/crates/kix-kernel/src/lib.rs` =
`69564b166f0c27f9af5d8422f0a466b18d74c20f`;
`runtime/crates/kix-kernel/tests/quarantine_capacity.rs` =
`b607996c83a119c349f1cc90469ac1ba82764e20`.

After: both values unchanged.

## Existing coverage first (AGENTS.md §7)

- **Sufficiently covered:** the merged companion index already pins and
  validates every family pointer (`reference/credit_advance_f04/test_capital_companion_evidence_index.py`),
  the write/read contracts assert the three point-read request subjects
  (`docs/contracts/READ_MODEL_QUERIES.md` §2.11–2.13), and the transport index
  publishes the three binding rows. The new record reuses those artefacts
  read-only rather than re-testing the economic replays.
- **Partially covered:** no existing artefact maps the eight integration-step-3
  consumer facts to the 53 families or records which facts lack a published
  observation. This is the node's gap.
- **Not covered:** a totality/owner/pin checker for that mapping. The new
  `scripts/check_capital_fact_binding_matrix.py` covers it without a fixture.

## What the checker enforces

- Exact record keys, `normative: false`, `consumer: kix-capital`, the fixed
  eight fact ids and the record-level qualification block.
- Every pin recomputed (`sha256` and Git blob); manifest `sha256` equals the
  transport profile row; the profile `sha256` equals the manifest
  `profile_sha256`.
- The union of cell `family_id` values equals the 53 unique companion pack ids;
  every fact has at least one cell and every family is mapped.
- Every cell pointer is an exact companion `input_ref`, `result_ref` or
  observation reference, resolves under RFC 6901, and matches the companion
  file's pinned bytes.
- Each of the three published reads has exactly one `POST
  /x-kix-contract-only/local-call` binding row with `grants: "none"`, the exact
  request subject and the contract-only OpenAPI schema; `HOLD_SEMANTIC` and the
  profile non-claims hold.
- Every `NOT_BOUND` cell carries `repair: "NONE"` and an owner in
  `{Astra, User/legal, payment provider}`; the fact carries undetermined
  entries. A `BOUND` cell names one of the three reads and no owner/repair.
- Semantic, consumer, production and qualification claim keys/values are
  rejected by exact match, so `UNVERIFIED` and `HOLD_SEMANTIC` remain allowed.

`read_status: "BOUND"` is structural retrievability only. The record keeps
`observationMapping: "NOT_BOUND"` and `refundComponent: "NOT_BOUND"` with
`repair: "NONE"`.

## Commands actually run and results

| Command | Result |
|---|---|
| `python3 scripts/check_capital_fact_binding_matrix.py` | exit 0 — `families=53 facts=8 reads=3 cells=121 not_bound=19` |
| `python3 scripts/check_capital_fact_binding_matrix.py --self-test` | exit 0 — 14 negative controls detected |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_companion_evidence_index.py` | exit 0 — 54 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_refund_after_paid_payout.py` | exit 0 — 2 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_settlement_variance_contract.py` | exit 0 — 15 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_shared_exposure_contract.py` | exit 0 — 19 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04 -p test_capital_sibling_draw_reads.py` | exit 0 — 3 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s reference/credit_advance_f04 -t reference/credit_advance_f04` | exit 0 — 427 tests OK |
| `python3 scripts/check_docs_index.py` | exit 0 (see note below) |
| `python3 scripts/check_docs_index.py --self-test` | exit 0 |
| `python3 scripts/check_ci_checker_wiring.py` | exit 0 — `scripts=39 plain=38 self_test=39` |
| `python3 scripts/check_ci_checker_wiring.py --self-test` | exit 0 — 13 negative controls |
| `python3 scripts/check_evidence_map_rollup.py` | exit 0 — `contracts=25` |
| `python3 scripts/check_evidence_map_rollup.py --self-test` | exit 0 — 16 negative controls |
| `python3 scripts/check_read_name_coverage.py` | exit 0 — `owner_decided=13 bound=11 not_bound=2` |
| `python3 scripts/check_read_name_coverage.py --self-test` | exit 0 — 29 negative controls |
| `python3 scripts/check_status_register.py` (+ `--self-test`) | exit 0 — `paths=581 ev_ids=15`; self-test pass |
| `python3 scripts/check_class_b_index.py` (+ `--self-test`) | exit 0 — `rows=218 sources=73 symbols=47`; 20 negative controls |
| `python3 scripts/check_ci_test_discovery.py` | exit 0 — `reference_suites=9 node_tests=8 modules=4 excluded=3` |
| `python3 scripts/check_openapi_contract.py` (+ `--self-test`) | exit 0 — `commands=94`; self-test pass |
| `python3 scripts/check_integration_gate_openapi.py` (+ `--self-test`) | exit 0 — `commands=94 productionEndpoint=false publicHost=false`; self-test pass |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/settlement_f01_f03 -t reference/settlement_f01_f03` | exit 0 — 225 tests OK |
| `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s reference/economics -t reference/economics` | exit 0 — 99 tests OK |
| Full `.github/workflows/protocol.yml` `Stdlib offline document checks` run block (74 invocations, executed as extracted) | exit 0 |
| `cargo fmt --manifest-path runtime/Cargo.toml --all -- --check` | exit 0 |
| `git hash-object runtime/crates/kix-kernel/src/lib.rs` | `69564b166f0c27f9af5d8422f0a466b18d74c20f` |
| `git hash-object runtime/crates/kix-kernel/tests/quarantine_capacity.rs` | `b607996c83a119c349f1cc90469ac1ba82764e20` |

The first run of the new record preceded the validation README; after creating
this file, `check_docs_index.py` and its `--self-test` both exit 0.

No Rust source changed. `cargo fmt --check` passes; no crate test or Clippy
run is claimed because this node touches no `runtime/` source. The exact-head
KTX and KIX workflows remain the supervisor/hosted gate; local results do not
transfer to a later SHA.

## Contract and characterization notes

- No contract-defined predicate was violated. The F04 and F01–F03 contracts
  are read-only pins.
- Class B characterization: the three published point reads structurally return
  the settlement claim, the credit advance exposure and the credit claim face,
  but the record grants no semantic qualification (`HOLD_SEMANTIC`).
  `get_settlement`'s nested claim structurally carries `refund_face`,
  `refund_outstanding`, `refund_accepted` and `refund_bearer_policy`, so the
  refund obligation and mock refund acceptance facts are marked `BOUND` to
  `get_settlement`. The record still keeps the companion
  `refundComponent: "NOT_BOUND"` qualification because there is no separately
  published refund component or refund read.
- Group sum, payout effect and reconciliation status have no published point
  read and stay `NOT_BOUND` / `repair=NONE`.

## Explicit non-claims

- Non-normative navigation only; not a review, acceptance, grade or semantic
  qualification.
- `read_status: "BOUND"` is structural retrievability only; the refund facts
  are retrievable inside `get_settlement`'s nested claim and the companion
  `refundComponent` mapping stays `NOT_BOUND`.
- External `kix-capital` acceptance remains `UNVERIFIED`.
- Product limits, tolerance, netting, waterfall and priority remain
  `UNDETERMINED` with Astra; legal debtor identity and responsibility remain
  `UNDETERMINED` with User/legal; external cash, provider acceptance, payout
  completion and reconciliation status remain `UNDETERMINED` with the payment
  provider.
- No real funds, real PG/bank/KYC calls, public endpoints, Sui testnet/mainnet,
  secrets, production runtime, storage engine or new protocol command.
- Byte hashes establish identity only, not authenticity, durability, bank
  exactly-once, chain finality or legal compliance.
- Local checks do not establish hosted exact-head CI, independent review or
  production readiness.

## Remaining uncertainty / follow-up candidates

- A future published payout, shared-exposure group-sum or reconciliation read
  could move those cells from `NOT_BOUND` only through a separate authorized
  task that publishes the read; this node invents none.
- Whether `read_status: "BOUND"` should ever be treated as more than structural
  retrievability is a decision for Astra and the read-model owner; this record
  claims nothing beyond the existing `grants: "none"` and `HOLD_SEMANTIC`.
