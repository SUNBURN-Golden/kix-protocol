import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, realpathSync, rmSync, writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, isAbsolute, join, relative, resolve, sep } from "node:path";
import test from "node:test";
import { gunzipSync } from "node:zlib";
import { fileURLToPath } from "node:url";

import { createLocalCallClient } from "../src/client.ts";
import {
  ACTION_BODY_MAP,
  COMMAND_SCHEMAS,
  COMMANDS,
  ENVELOPE_REQUIRED,
  FSM_COMMAND_MACHINES,
  OPENAPI_PIN,
  READ_COMMAND_MACHINES,
} from "../generated/catalogue.ts";
import {
  CatalogueRejection,
  StrictJsonError,
  canonicalStringify,
  compareCodePoints,
  parseStrict,
  validateSchema,
} from "../src/jsonschema.ts";
import { MANIFEST_SCHEMA_VERSION, canonicalBytes, gitBlobId, sha256Hex } from "../src/manifest.ts";
import { SEMANTIC_GRANTS } from "../compat/verify_compat.mjs";

const ROOT = resolve(fileURLToPath(new URL("../..", import.meta.url)));
const OPENAPI_PATH = "docs/contracts/openapi/kix-protocol.contract-only.openapi.json";
const SOURCE_PATH = "reference/v0.3-rc1/protocol_contract.json";
const DOMAIN = "kix:fixture:lifecycle:0.3";

const NEGATIVE_VECTOR_PATH = "sdk/conformance/vectors/manifest-verifier-negative.vectors.json";
const VERIFIER_PATH = "sdk/compat/verify_compat.mjs";
const READ_MODEL_REVISION = "read-model-reference-1";
const MANIFEST_PATH = `sdk/compat/manifests/manifest.${READ_MODEL_REVISION}.json`;
const PROFILE_PATH = `sdk/compat/profiles/${READ_MODEL_REVISION}.profile.json`;
const HISTORICAL_REVISION = "bootstrap-2";
const BOOTSTRAP_1_MANIFEST = "sdk/compat/manifests/manifest.bootstrap-1.json";
const BOOTSTRAP_1_PROFILE = "sdk/compat/profiles/bootstrap-1.profile.json";
const HISTORICAL_MANIFEST = "sdk/compat/manifests/manifest.bootstrap-2.json";
const HISTORICAL_PROFILE = "sdk/compat/profiles/bootstrap-2.profile.json";
// Historical revisions the manifest generator must leave untouched.
const HISTORICAL_PATHS = [
  BOOTSTRAP_1_MANIFEST,
  `${BOOTSTRAP_1_MANIFEST}.sha256`,
  HISTORICAL_MANIFEST,
  `${HISTORICAL_MANIFEST}.sha256`,
  BOOTSTRAP_1_PROFILE,
  HISTORICAL_PROFILE,
];
// The live gate document later gained the resale read routes. The
// read-model-reference-1 tuple is verified against the gate bytes it bound.
const LIVE_GATE_PATH = "docs/contracts/openapi/kix-protocol.integration-gate.openapi.json";
const READ_MODEL_GATE_INPUT = "sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json";
const MANIFEST_GENERATOR_INPUTS = [
  "sdk/generate/generate_manifest.mjs",
  "sdk/src/jsonschema.ts",
  "sdk/package.json",
  "toolchains.json",
  SOURCE_PATH,
  OPENAPI_PATH,
  READ_MODEL_GATE_INPUT,
  "docs/contracts/openapi/fsm-command-contract.json",
  "sdk/generate/generate_client.mjs",
  "sdk/generated/catalogue.ts",
  "sdk/conformance/vectors/canonical-encoding.vectors.json",
  "sdk/conformance/vectors/mixed-input.vectors.json",
];
const RESALE_REVISION = "commerce-resale-read-transport-1";
const RESALE_MANIFEST = `sdk/compat/manifests/manifest.${RESALE_REVISION}.json`;
const RESALE_PROFILE = `sdk/compat/profiles/${RESALE_REVISION}.profile.json`;
const COMMERCE_FIXTURES = "reference/booking_resale_admission/fixtures";
const COMMERCE_BINDING_INDEX = "docs/status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json";
const COMMERCE_READ_BINDINGS = "docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json";
const COMMERCE_READ_DIGEST_VECTORS = "sdk/conformance/vectors/commerce-read-query-digests.vectors.json";
const COMMERCE_CROSSED_READ_ENVELOPE_VECTORS = "sdk/conformance/vectors/commerce-crossed-read-envelopes.vectors.json";
const COMMERCE_UNICODE_READ_DIGEST_VECTORS = "sdk/conformance/vectors/commerce-unicode-read-digests.vectors.json";
const COMMERCE_READ_REFUSAL_VECTORS = "sdk/conformance/vectors/commerce-read-refusals-by-transport.vectors.json";
const COMMERCE_READ_RECOVERY_ISOLATION_VECTORS = "sdk/conformance/vectors/commerce-read-recovery-isolation.vectors.json";
const COMMERCE_READ_READINESS_VECTORS = "sdk/conformance/vectors/commerce-read-readiness-refusals.vectors.json";
const COMMERCE_RESALE_POINT_RESPONSE_VECTORS = "sdk/conformance/vectors/commerce-resale-point-responses.vectors.json";
const COMMERCE_SETTLEMENT_READ_PHASE_VECTORS = "sdk/conformance/vectors/commerce-settlement-read-phases.vectors.json";
const COMMERCE_SETTLEMENT_SUBJECT_COLLISION_VECTORS = "sdk/conformance/vectors/commerce-settlement-subject-collision.vectors.json";
const COMMERCE_SETTLEMENT_TRADE_BINDING_VECTORS = "sdk/conformance/vectors/commerce-settlement-trade-binding.vectors.json";
const COMMERCE_CROSS_TRANSPORT_WATERMARKS = "sdk/conformance/vectors/commerce-cross-transport-watermarks.vectors.json";
const COMMERCE_RESALE_POINT_WATERMARK_VECTORS = "sdk/conformance/vectors/commerce-resale-point-watermarks.vectors.json";
const COMMERCE_VALID_CUT_SEMANTICS_VECTORS = "sdk/conformance/vectors/commerce-valid-cut-semantics.vectors.json";
const COMMERCE_WATERMARK_REFUSAL_PAIR_VECTORS = "sdk/conformance/vectors/commerce-watermark-refusal-pair.vectors.json";
const COMMERCE_LISTING_PAGE_SCHEMA_VECTORS = "sdk/conformance/vectors/commerce-listing-page-schema.vectors.json";
const COMMERCE_DEFAULT_LISTING_PAGE_VECTORS = "sdk/conformance/vectors/commerce-default-listing-page.vectors.json";
const COMMERCE_LISTING_PAGE_WATERMARK_VECTORS = "sdk/conformance/vectors/commerce-listing-page-watermarks.vectors.json";
const COMMERCE_FILTERED_LISTING_PAGES_VECTORS = "sdk/conformance/vectors/commerce-filtered-listing-pages.vectors.json";
const COMMERCE_RECOVERY_SHAPE_VECTORS = "sdk/conformance/vectors/commerce-recovery-request-shapes.vectors.json";
const COMMERCE_RECOVERY_RESPONSE_VECTORS = "sdk/conformance/vectors/commerce-recovery-response-shapes.vectors.json";
const COMMERCE_RECOVERY_RETENTION_VECTORS = "sdk/conformance/vectors/commerce-recovery-retention-boundary.vectors.json";
const COMMERCE_RECOVERY_IDENTITY_VECTORS = "sdk/conformance/vectors/commerce-recovery-identity-limit.vectors.json";
const COMMERCE_RECOVERY_SINGLE_ID_CONFLICT_VECTORS = "sdk/conformance/vectors/commerce-recovery-single-id-conflict.vectors.json";
const COMMERCE_RECOVERY_GENERATION_VECTORS = "sdk/conformance/vectors/commerce-recovery-generation.vectors.json";
const COMMERCE_RECOVERY_SELECTOR_IDENTITY_VECTORS = "sdk/conformance/vectors/commerce-recovery-selector-identity.vectors.json";
const COMMERCE_RECOVERY_SOURCE_CUTS_VECTORS = "sdk/conformance/vectors/commerce-recovery-source-cuts.vectors.json";
const COMMERCE_RECOVERY_ACTION_BINDING_VECTORS = "sdk/conformance/vectors/commerce-recovery-action-binding.vectors.json";
const COMMERCE_RECOVERY_SOURCE_COVERAGE_VECTORS = "sdk/conformance/vectors/commerce-recovery-source-coverage.vectors.json";
const COMMERCE_DELIVERY_INDEX = "docs/status/COMMERCE_DELIVERY_EVIDENCE_INDEX_V1.json";
const COMMERCE_REVISION = "commerce-fixture-8ba7f6c-1";
const COMMERCE_MANIFEST = `sdk/compat/manifests/manifest.${COMMERCE_REVISION}.json`;
const COMMERCE_PROFILE = `sdk/compat/profiles/${COMMERCE_REVISION}.profile.json`;
const COMMERCE_TABLE = "docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json";
const COMMERCE_VECTORS = "sdk/conformance/vectors/commerce-fixture-tuple.vectors.json";
const SEMANTIC = "SEMANTIC_CONFORMANCE";

const VERIFIER_FIXTURES = [
  VERIFIER_PATH,
  "sdk/src/jsonschema.ts",
  "sdk/src/manifest.ts",
  "sdk/package.json",
  "toolchains.json",
];

// Positive artifacts the manifest binds directly or indirectly. The negative
// matrix must not change any of their bytes.
const POSITIVE_ARTIFACTS = [
  MANIFEST_PATH,
  `${MANIFEST_PATH}.sha256`,
  PROFILE_PATH,
  READ_MODEL_GATE_INPUT,
  RESALE_MANIFEST,
  `${RESALE_MANIFEST}.sha256`,
  RESALE_PROFILE,
  HISTORICAL_MANIFEST,
  `${HISTORICAL_MANIFEST}.sha256`,
  HISTORICAL_PROFILE,
  OPENAPI_PATH,
  LIVE_GATE_PATH,
  "docs/contracts/openapi/fsm-command-contract.json",
  "sdk/conformance/vectors/canonical-encoding.vectors.json",
  "sdk/conformance/vectors/mixed-input.vectors.json",
  "reference/read_model/vectors/resale-read-transport.json",
  COMMERCE_VECTORS,
  `${COMMERCE_FIXTURES}/commerce_journey_conformance_v1.json`,
  "sdk/generated/catalogue.ts",
  "sdk/src/manifest.ts",
  VERIFIER_PATH,
];

function read(path) {
  return readFileSync(resolve(ROOT, path));
}

// Some inputs changed with the read catalogue. Older producer verdicts still use their
// original bytes, copied under the paths named by the historical manifests.
const bootstrap2Inputs = JSON.parse(gunzipSync(read("sdk/conformance/fixtures/bootstrap-2-inputs.json.gz")));

function readBootstrap2Input(path) {
  return Object.hasOwn(bootstrap2Inputs, path) ? Buffer.from(bootstrap2Inputs[path], "utf8") : read(path);
}

function rejectionCode(run) {
  try {
    run();
  } catch (error) {
    if (error instanceof CatalogueRejection) {
      return error.code;
    }
    throw error;
  }
  return undefined;
}

function minimalValue(schema, key) {
  const types = Array.isArray(schema.type) ? schema.type : [schema.type];
  if (types.includes("string")) {
    return key === "domain" ? DOMAIN : "x";
  }
  if (types.includes("integer")) {
    return schema.minimum ?? 0;
  }
  if (types.includes("boolean")) {
    return false;
  }
  if (types.includes("array")) {
    return [];
  }
  if (types.includes("object")) {
    return {};
  }
  if (types.includes("null")) {
    return null;
  }
  throw new Error(`unsupported schema for ${key}`);
}

function wrongValue(schema) {
  const types = Array.isArray(schema.type) ? schema.type : [schema.type];
  if (types.includes("string") || types.includes("null")) {
    return 1;
  }
  if (types.includes("integer") || types.includes("boolean")) {
    return "x";
  }
  if (types.includes("array")) {
    return {};
  }
  if (types.includes("object")) {
    return [];
  }
  return 1;
}

function minimalBody(schema) {
  const body = {};
  for (const key of schema.required) {
    body[key] = minimalValue(schema.properties[key], key);
  }
  return body;
}

function independentCanonical(value) {
  if (value === null) {
    return "null";
  }
  if (value === true || value === false || typeof value === "string") {
    return JSON.stringify(value);
  }
  if (typeof value === "number") {
    if (!Number.isSafeInteger(value)) {
      throw new Error("non-integer");
    }
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) {
    return `[${value.map((item) => independentCanonical(item)).join(",")}]`;
  }
  const keys = Object.keys(value).sort((left, right) => {
    const leftPoints = Array.from(left);
    const rightPoints = Array.from(right);
    const count = Math.min(leftPoints.length, rightPoints.length);
    for (let index = 0; index < count; index += 1) {
      const delta = leftPoints[index].codePointAt(0) - rightPoints[index].codePointAt(0);
      if (delta !== 0) {
        return delta;
      }
    }
    return leftPoints.length - rightPoints.length;
  });
  return `{${keys.map((key) => `${JSON.stringify(key)}:${independentCanonical(value[key])}`).join(",")}}`;
}

function originalGateSha256(manifestPath) {
  return parseStrict(readFileSync(manifestPath)).contract.integration_gate.sha256;
}

function runVerifier(manifestPath, kind = SEMANTIC, revision = READ_MODEL_REVISION, gateInput = READ_MODEL_GATE_INPUT) {
  return runVerifierAt(ROOT, manifestPath, kind, revision, { gateInput });
}

test("catalogue pin matches the contract-only OpenAPI and the source contract", () => {
  const openapiBytes = read(OPENAPI_PATH);
  const sourceBytes = read(SOURCE_PATH);
  const openapi = JSON.parse(openapiBytes.toString("utf8"));
  assert.equal(COMMANDS.length, 94);
  assert.equal(OPENAPI_PIN.commandCount, 94);
  assert.equal(OPENAPI_PIN.coreCommandCount, 40);
  assert.equal(OPENAPI_PIN.fsmCommandCount, 44);
  assert.equal(OPENAPI_PIN.readCommandCount, 10);
  assert.equal(openapi["x-kix-source"].commandCount, 94);
  assert.equal(openapi["x-kix-source"].coreCommandCount, 40);
  assert.equal(openapi["x-kix-source"].readCommandCount, 10);
  assert.equal(COMMANDS.includes("capture"), true);
  assert.equal(COMMANDS.includes("settlement_capture"), true);
  assert.equal(COMMANDS.includes("admission_authorize_admission"), true);
  assert.equal(COMMANDS.includes("admission_consume"), true);
  assert.equal(COMMANDS.includes("consume_admission"), false);
  assert.equal(COMMANDS.includes("authorize_admission"), false);
  assert.equal(Object.keys(FSM_COMMAND_MACHINES).length, 44);
  assert.equal(FSM_COMMAND_MACHINES.settlement_capture, "settlement");
  assert.equal(FSM_COMMAND_MACHINES.admission_consume, "admission");
  assert.equal(FSM_COMMAND_MACHINES.credit_draw, "credit");
  assert.equal(OPENAPI_PIN.domain, DOMAIN);
  assert.equal(OPENAPI_PIN.sha256, sha256Hex(openapiBytes));
  assert.equal(OPENAPI_PIN.gitBlob, gitBlobId(openapiBytes));
  assert.equal(OPENAPI_PIN.sourceSha256, sha256Hex(sourceBytes));
  assert.equal(OPENAPI_PIN.sourceGitBlob, gitBlobId(sourceBytes));
  assert.equal(OPENAPI_PIN.sourceSha256, "ed827de1a8bfe7c48612473965793dcaab65137e575f862761fd160f77ae4c1e");
  assert.equal(OPENAPI_PIN.sourceGitBlob, "619ae21c82ca3df5661bd3831613f15fa65225ff");
  assert.equal(OPENAPI_PIN.liveHttpServer, false);
  assert.equal(OPENAPI_PIN.productionEndpoint, false);
  assert.equal(openapi.servers, undefined);
  assert.deepEqual([...ENVELOPE_REQUIRED], ["operationId", "actor", "action", "body"]);
  const names = Object.keys(openapi.components.schemas).filter((name) => name !== "LocalCallEnvelope");
  assert.deepEqual([...COMMANDS], names);
  for (const name of names) {
    assert.equal(ACTION_BODY_MAP[name], `#/components/schemas/${name}`);
    assert.equal(COMMAND_SCHEMAS[name].additionalProperties, false);
    assert.deepEqual(COMMAND_SCHEMAS[name], openapi.components.schemas[name]);
  }
});

test("every catalogue command accepts a minimal body and rejects schema violations", () => {
  for (const name of COMMANDS) {
    const schema = COMMAND_SCHEMAS[name];
    const body = minimalBody(schema);
    let calls = 0;
    const client = createLocalCallClient({
      transport(envelope) {
        calls += 1;
        assert.deepEqual(Object.keys(envelope).sort(), ["action", "actor", "body", "operationId"]);
        assert.equal(envelope.action, name);
        assert.equal(envelope.actor, "actor-1");
        assert.equal(envelope.operationId, "op-1");
        assert.deepEqual(envelope.body, body);
        return { opaque: true, delivered: false };
      },
    });
    const result = client.invoke({ operationId: "op-1", actor: "actor-1", action: name, body });
    assert.deepEqual(result, { opaque: true, delivered: false });
    assert.equal(calls, 1, name);

    const unknown = { ...body, unexpected: 1 };
    assert.equal(
      rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: name, body: unknown })),
      "UNKNOWN_FIELD",
      name,
    );
    assert.equal(calls, 1, name);

    const missing = { ...body };
    delete missing[schema.required[0]];
    assert.equal(
      rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: name, body: missing })),
      "MISSING_REQUIRED",
      name,
    );

    const wrong = { ...body, [schema.required[0]]: wrongValue(schema.properties[schema.required[0]]) };
    assert.equal(
      rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: name, body: wrong })),
      "WRONG_TYPE",
      name,
    );

    const mismatched = { ...body, domain: "other-domain" };
    const domainCode = (schema.required ?? []).includes("domain") ? "DOMAIN_MISMATCH" : "UNKNOWN_FIELD";
    assert.equal(
      rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: name, body: mismatched })),
      domainCode,
      name,
    );
    assert.equal(calls, 1, name);
  }
});

function commerceEnvelope(step, fixture) {
  return {
    operationId: fixture.operation_id_prefix + step.id,
    actor: fixture.actor,
    action: step.action,
    body: step.body,
  };
}

test("Commerce journey envelopes reach the transport once per step", () => {
  const journey = JSON.parse(read(`${COMMERCE_FIXTURES}/commerce_journey_conformance_v1.json`));
  const fixture = JSON.parse(read(`${COMMERCE_FIXTURES}/commerce_journey_envelope_cases_v1.json`));
  const calls = [];
  const client = createLocalCallClient({
    transport(envelope) {
      calls.push(structuredClone(envelope));
    },
  });
  assert.equal(journey.steps.length, 44);
  assert.equal(new Set(journey.steps.map((step) => step.action)).size, 27);
  // Schema acceptance includes steps whose expected FSM outcome is a refusal or replay.
  for (const step of journey.steps) {
    const envelope = commerceEnvelope(step, fixture);
    const expected = structuredClone(envelope);
    const before = calls.length;
    assert.doesNotThrow(() => client.invoke(envelope), step.id);
    assert.equal(calls.length, before + 1, step.id);
    assert.deepEqual(calls[before], expected, step.id);
  }
  assert.equal(calls.length, 44);
});

test("Commerce journey envelope faults are rejected before transport", () => {
  const journey = JSON.parse(read(`${COMMERCE_FIXTURES}/commerce_journey_conformance_v1.json`));
  const fixture = JSON.parse(read(`${COMMERCE_FIXTURES}/commerce_journey_envelope_cases_v1.json`));
  const { count, items } = JSON.parse(read(COMMERCE_BINDING_INDEX)).readQueries;
  assert.equal(count, 13);
  assert.equal(items.length, count);
  const readNames = items.map(({ name, status }) => {
    assert.equal(status, "NOT_BOUND", name);
    return name;
  });
  assert.equal(new Set(readNames).size, count);
  assert.deepEqual([...readNames].sort(), [...journey.final_expect.read_queries].sort());

  const baseStep = journey.steps.find((step) => step.id === fixture.base_step);
  assert.ok(baseStep, fixture.base_step);
  const baseline = commerceEnvelope(baseStep, fixture);
  assert.equal(baseline.action, "reservation_observe_payment");
  const mutations = {
    "/body/idempotency_key": "delete",
    "/body/amount": "set",
    "/body/unexpected": "set",
    "/action": "set",
  };
  assert.equal(fixture.fixture_version, 1);
  assert.deepEqual(
    fixture.cases.map(({ mutation }) => mutation.path).sort(),
    Object.keys(mutations).sort(),
  );
  const readCase = fixture.cases.find(({ mutation }) => mutation.path === "/action");
  assert.equal(readCase.id, "not-bound-read");
  assert.equal(readCase.sdk_error, "UNKNOWN_ACTION");
  assert.ok(readNames.includes(readCase.mutation.value), readCase.id);
  const cases = fixture.cases.filter((fault) => fault !== readCase).concat(
    readNames.map((name) => ({
      ...readCase,
      id: `${readCase.id}:${name}`,
      mutation: { ...readCase.mutation, value: name },
    })),
  );

  const calls = [];
  const client = createLocalCallClient({
    transport(envelope) {
      calls.push(structuredClone(envelope));
    },
  });
  for (const { id, mutation, sdk_error: expectedCode } of cases) {
    assert.equal(mutation.op, mutations[mutation.path], id);
    const envelope = structuredClone(baseline);
    const [, field, child] = mutation.path.split("/");
    const target = child === undefined ? envelope : envelope[field];
    const key = child ?? field;
    if (mutation.op === "delete") {
      delete target[key];
    } else {
      target[key] = mutation.value;
    }
    const pointQuery = mutation.path === "/action" && Object.hasOwn(READ_COMMAND_MACHINES, envelope.action);
    assert.equal(rejectionCode(() => client.invoke(envelope)), pointQuery ? "MISSING_REQUIRED" : expectedCode, id);
    assert.equal(calls.length, 0, id);
  }

  const expected = structuredClone(baseline);
  assert.doesNotThrow(() => client.invoke(baseline), fixture.base_step);
  assert.deepEqual(calls, [expected], fixture.base_step);
});

test("Commerce semantic manifest binds the exact fixture scope and vector bytes", (t) => {
  const manifest = parseStrict(read(COMMERCE_MANIFEST));
  const root = mkdtempSync(join(tmpdir(), "kix-commerce-compat-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  copyFixtures(root, verifierFixtureFiles(COMMERCE_MANIFEST, COMMERCE_PROFILE, manifest), readBootstrap2Input);
  const happy = runVerifierAt(root, COMMERCE_MANIFEST, SEMANTIC, COMMERCE_REVISION);
  assert.equal(happy.status, 0, happy.stderr || happy.stdout);
  assert.deepEqual(JSON.parse(happy.stdout), {
    ok: true, profile_kind: SEMANTIC, profile_revision: COMMERCE_REVISION,
    manifest_sha256: sha256Hex(read(COMMERCE_MANIFEST)),
  });

  const table = parseStrict(read(COMMERCE_TABLE));
  const profile = parseStrict(read(COMMERCE_PROFILE));
  const bootstrap = parseStrict(read(HISTORICAL_MANIFEST));
  assert.deepEqual(manifest.producer, table.producer);
  for (const key of ["contract", "generator", "sdk_output", "source_references"]) {
    assert.deepEqual(manifest[key], bootstrap[key], key);
  }
  assert.deepEqual(profile.catalogue, parseStrict(read(HISTORICAL_PROFILE)).catalogue);
  assert.equal(profile.grants, "commerce-fixture-tuples-only: see commerce-fixture-qualification-table");
  assert.deepEqual(
    manifest.vectors.map(({ name, path }) => [name, path]),
    [
      ["commerce-fixture-qualification-table", COMMERCE_TABLE],
      ["commerce-fixture-request-to-receipt", COMMERCE_VECTORS],
      ["commerce-fixture-prior-inputs", `${COMMERCE_FIXTURES}/commerce_journey_conformance_v1.json`],
      ["commerce-fixture-prior-receipts", `${COMMERCE_FIXTURES}/commerce_journey_receipts_v1.json`],
    ],
  );

  const schemaOnly = runVerifier(MANIFEST_PATH, SEMANTIC, COMMERCE_REVISION);
  assert.equal(schemaOnly.status, 1);
  assert.deepEqual(JSON.parse(schemaOnly.stdout).errors, ["profile_revision mismatch"]);
  const directory = mkdtempSync(join(tmpdir(), "kix-commerce-compat-"));
  try {
    const control = join(directory, "manifest.json");
    const mixedProfile = { ...manifest, profile_sha256: bootstrap.profile_sha256 };
    const mixedVectors = structuredClone(manifest);
    mixedVectors.vectors[1].sha256 = bootstrap.vectors[0].sha256;
    for (const [mutant, error] of [
      [mixedProfile, "profile bytes drift"],
      [mixedVectors, "vector bytes drift: commerce-fixture-request-to-receipt"],
    ]) {
      const encoded = canonicalStringify(mutant);
      writeFileSync(control, encoded);
      writeFileSync(`${control}.sha256`, `${sha256Hex(encoded)}\n`);
      const outcome = runVerifierAt(root, control, SEMANTIC, COMMERCE_REVISION);
      assert.equal(outcome.status, 1, outcome.stderr || outcome.stdout);
      assert.ok(JSON.parse(outcome.stdout).errors.includes(error), outcome.stdout);
    }
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("Commerce semantic envelopes preserve the request and stop schema refusals locally", () => {
  const { vectors } = parseStrict(read(COMMERCE_VECTORS));
  const calls = [];
  const client = createLocalCallClient({
    transport: (envelope) => calls.push(canonicalStringify(envelope)),
  });
  for (const { id, envelope, expected } of vectors) {
    const original = canonicalStringify(envelope);
    const before = calls.length;
    assert.notEqual(envelope.operationId, envelope.body.idempotency_key, id);
    if (expected.kind === "schema-reject") {
      assert.equal(rejectionCode(() => client.invoke(envelope)), expected.sdk_code, id);
      assert.equal(calls.length, before, id);
    } else {
      client.invoke(envelope);
      assert.equal(calls.length, before + 1, id);
      assert.equal(calls[before], original, id);
    }
  }
  assert.equal(calls.length, vectors.filter(({ expected }) => expected.kind !== "schema-reject").length);
});

test("envelope, identifier, and transport rules stay local to one call", async () => {
  let calls = 0;
  const client = createLocalCallClient({
    transport(envelope) {
      calls += 1;
      return envelope.actor;
    },
  });
  const body = minimalBody(COMMAND_SCHEMAS.create_event);
  assert.equal(client.invoke({ operationId: "op-1", actor: "not-a-credential", action: "create_event", body }), "not-a-credential");
  assert.equal(
    rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: "create_event", body, extra: true })),
    "ENVELOPE_EXTRA",
  );
  assert.equal(rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: "missing", body })), "UNKNOWN_ACTION");
  assert.equal(rejectionCode(() => client.invoke({ actor: "actor-1", action: "create_event", body })), "ENVELOPE");
  assert.equal(rejectionCode(() => client.invoke([])), "ENVELOPE");
  for (const bad of ["", " ", " x", "x ", "x".repeat(101), "가".repeat(101)]) {
    assert.equal(rejectionCode(() => client.invoke({ operationId: bad, actor: "actor-1", action: "create_event", body })), "INVALID_ID");
    assert.equal(rejectionCode(() => client.invoke({ operationId: "op-1", actor: bad, action: "create_event", body })), "INVALID_ID");
  }
  assert.equal(client.invoke({ operationId: "가".repeat(100), actor: "a b", action: "create_event", body }), "a b");
  const nullable = minimalBody(COMMAND_SCHEMAS.observe_recovery);
  nullable.allocationId = null;
  assert.equal(client.invoke({ operationId: "op-1", actor: "actor-1", action: "observe_recovery", body: nullable }), "actor-1");
  const bounded = minimalBody(COMMAND_SCHEMAS.create_event);
  bounded.invitationQuota = 1000000000001;
  assert.equal(
    rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: "create_event", body: bounded })),
    "CONSTRAINT",
  );
  bounded.invitationQuota = 1.5;
  assert.equal(
    rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: "create_event", body: bounded })),
    "WRONG_TYPE",
  );
  const empty = minimalBody(COMMAND_SCHEMAS.create_event);
  empty.eventId = "";
  assert.equal(
    rejectionCode(() => client.invoke({ operationId: "op-1", actor: "actor-1", action: "create_event", body: empty })),
    "CONSTRAINT",
  );
  assert.equal(rejectionCode(() => createLocalCallClient({ transport() {}, baseUrl: "http://127.0.0.1" })), "UNKNOWN_FIELD");
  const beforeRepeat = calls;
  const throwing = createLocalCallClient({
    transport() {
      calls += 1;
      throw new Error("boom");
    },
  });
  assert.throws(() => throwing.invoke({ operationId: "op-1", actor: "actor-1", action: "create_event", body }), /boom/);
  assert.equal(calls, beforeRepeat + 1);
  const pending = createLocalCallClient({
    transport() {
      calls += 1;
      return Promise.reject(new Error("later"));
    },
  });
  const promise = pending.invoke({ operationId: "op-1", actor: "actor-1", action: "create_event", body });
  assert.equal(promise instanceof Promise, true);
  await assert.rejects(promise, /later/);
  assert.equal(calls, beforeRepeat + 2);
});

test("canonical encoding vectors", () => {
  const path = resolve(ROOT, "sdk/conformance/vectors/canonical-encoding.vectors.json");
  const bytes = readFileSync(path);
  const document = parseStrict(bytes);
  assert.equal(document.encoding_profile, "kix-canonical-json/1");
  assert.equal(canonicalStringify(document), new TextDecoder().decode(bytes));
  for (const item of document.cases) {
    if (item.expect === "accept") {
      const value = parseStrict(item.input);
      assert.equal(canonicalStringify(value), item.canonical, item.name);
      assert.equal(independentCanonical(value), item.canonical, item.name);
      assert.equal(item.input, item.canonical, item.name);
    } else {
      const input = item.input_hex === undefined ? item.input : Buffer.from(item.input_hex, "hex");
      assert.throws(
        () => parseStrict(input),
        (error) => error instanceof StrictJsonError && error.reason === item.reason,
        item.name,
      );
    }
  }
});

test("manifest-v1 bytes use code-point key order", () => {
  // U+E000 sorts before U+10000 by code point and after it by UTF-16 code unit.
  const value = { "\u{10000}": 2, "\uE000": 1 };
  const expected = Buffer.from("7b22ee8080223a312c22f0908080223a327d", "hex");
  const reversed = Buffer.from("7b22f0908080223a322c22ee8080223a317d", "hex");

  assert.deepEqual(Buffer.from(canonicalBytes(value)), expected);
  assert.deepEqual({ ...parseStrict(expected) }, value);
  assert.throws(
    () => parseStrict(reversed),
    (error) => error instanceof StrictJsonError && error.reason === "unsorted-keys",
  );
});

test("manifest-v1 bytes escape controls quotes and backslashes", () => {
  const value = "\u0001\"\\";
  const expected = Buffer.from("225c75303030315c225c5c22", "hex");

  assert.deepEqual(Buffer.from(canonicalBytes(value)), expected);
  assert.equal(parseStrict(expected), value);
});

test("manifest-v1 bytes cover safe integer endpoints", () => {
  for (const [literal, expected] of [
    ["-9007199254740991", -9007199254740991],
    ["9007199254740991", 9007199254740991],
  ]) {
    const bytes = Buffer.from(literal, "ascii");
    const value = parseStrict(bytes);
    assert.equal(value, expected, literal);
    assert.deepEqual(Buffer.from(canonicalBytes(value)), bytes, literal);
  }
  for (const literal of ["-9007199254740992", "9007199254740992"]) {
    assert.throws(
      () => parseStrict(Buffer.from(literal, "ascii")),
      (error) => error instanceof StrictJsonError && error.reason === "integer-range",
      literal,
    );
  }
});

test("manifest-v1 bytes exercise the parser depth limit", () => {
  // Each pair adds an array and an object toward the 32-container implementation limit.
  const pairs = 16;
  const atLimit = '[{"k":'.repeat(pairs) + "0" + "}]".repeat(pairs);
  let value = parseStrict(Buffer.from(atLimit, "ascii"));
  for (let index = 0; index < pairs; index += 1) {
    assert.ok(Array.isArray(value));
    assert.equal(value.length, 1);
    assert.deepEqual(Object.keys(value[0]), ["k"]);
    value = value[0].k;
  }
  assert.equal(value, 0);

  // Characterize the parser diagnostic at 33 containers.
  assert.throws(
    () => parseStrict(Buffer.from(`[${atLimit}]`, "ascii")),
    (error) => error instanceof StrictJsonError && error.reason === "depth",
  );
});

test("manifest, profile, vector and OpenAPI bytes keep their contract encodings", () => {
  // Manifest, profile and golden-vector bytes are canonical kix-canonical-json/1.
  for (const path of [
    BOOTSTRAP_1_MANIFEST,
    HISTORICAL_MANIFEST,
    BOOTSTRAP_1_PROFILE,
    HISTORICAL_PROFILE,
    PROFILE_PATH,
    "sdk/conformance/vectors/canonical-encoding.vectors.json",
    "sdk/conformance/vectors/mixed-input.vectors.json",
  ]) {
    const manifestBytes = read(path);
    assert.equal(canonicalStringify(parseStrict(manifestBytes)), manifestBytes.toString("utf8"), path);
  }

  // The two OpenAPI pins keep pretty JSON instead of the canonical encoding.
  for (const path of [OPENAPI_PATH, LIVE_GATE_PATH]) {
    const text = read(path).toString("utf8");
    const compact = JSON.stringify(JSON.parse(text));
    const pretty = `${JSON.stringify(JSON.parse(text), null, 2)}\n`;
    assert.equal(typeof JSON.parse(text), "object", path);
    assert.notEqual(text, compact, path);
    assert.ok(pretty.length > compact.length, path);
    // parseStrict rejects the insignificant whitespace pretty JSON carries.
    assert.throws(
      () => parseStrict(read(path)),
      (error) => error instanceof StrictJsonError && error.reason === "whitespace",
      path,
    );
    assert.equal(text.includes("\r"), false, path);
    assert.equal(text.endsWith("}\n"), true, path);
    for (const line of text.split("\n").slice(1, -2)) {
      if (line === "") {
        continue;
      }
      const indent = line.length - line.trimStart().length;
      assert.ok(indent >= 2 && indent % 2 === 0, `${path}: ${line}`);
    }
  }
});

test("historical and current profile catalogues stay sorted with their declared command counts", () => {
  for (const [path, expected] of [
    [BOOTSTRAP_1_PROFILE, 40],
    [HISTORICAL_PROFILE, 84],
    [PROFILE_PATH, 94],
  ]) {
    const profile = parseStrict(read(path));
    const keys = Object.keys(profile.catalogue.schema_digests);
    assert.equal(keys.length, expected, path);
    assert.equal(new Set(keys).size, keys.length, path);
    assert.deepEqual(keys, [...keys].sort(compareCodePoints), path);
    assert.equal(
      profile.catalogue.command_set_sha256,
      sha256Hex(Buffer.from(canonicalStringify(keys), "utf8")),
      path,
    );
  }
});

test("historical bootstrap profiles disclaim semantic, N/N-1, production, audit and approval grants", () => {
  const requiredNonClaims = [
    "no semantic qualification",
    "no N/N-1 qualification",
    "no production qualification",
    "not audit or approval evidence",
  ];
  for (const path of [BOOTSTRAP_1_PROFILE, HISTORICAL_PROFILE]) {
    const profile = parseStrict(read(path));
    assert.deepEqual(profile.non_claims, requiredNonClaims, path);
  }
});

test("manifest verifier reports failures in contract order", () => {
  const manifest = parseStrict(read(MANIFEST_PATH));
  const badDigest = "0".repeat(64);
  manifest.unexpected = true;
  manifest.profile_kind = "UNKNOWN";
  manifest.profile_sha256 = badDigest;
  manifest.contract.contract_only.sha256 = badDigest;
  manifest.contract.integration_gate.sha256 = badDigest;
  manifest.generator.toolchain = "node-0";
  manifest.generator.sha256 = badDigest;
  manifest.sdk_output.sha256 = badDigest;
  manifest.vectors[0].sha256 = badDigest;

  const directory = mkdtempSync(join(tmpdir(), "kix-sdk-order-"));
  try {
    const target = join(directory, "manifest.json");
    const canonical = canonicalStringify(manifest);
    writeFileSync(`${target}.sha256`, `${"1".repeat(64)}\n`);
    writeFileSync(target, `${canonical}\n`);
    const parseFailure = runVerifier(target);
    assert.equal(parseFailure.status, 1, parseFailure.stderr || parseFailure.stdout);
    assert.deepEqual(JSON.parse(parseFailure.stdout), { ok: false, errors: ["manifest trailing-bytes"] });

    writeFileSync(target, canonical);
    const result = runVerifier(target);
    assert.equal(result.status, 1, result.stderr || result.stdout);
    const verdict = JSON.parse(result.stdout);
    assert.equal(verdict.ok, false);
    const expected = [
      "manifest field set drift",
      "unknown profile_kind",
      "profile bytes drift",
      "contract_only bytes drift",
      "integration_gate bytes drift",
      "toolchain drift",
      "generator bytes drift",
      "sdk_output bytes drift",
      `vector bytes drift: ${manifest.vectors[0].name}`,
      "manifest sidecar digest drift",
    ];
    // Cross-checks can add diagnostics. Assert the ordered stages named in §4.
    assert.deepEqual(verdict.errors.filter((error) => expected.includes(error)), expected);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("mixed-input vectors and the committed manifest", () => {
  const manifestPath = resolve(ROOT, MANIFEST_PATH);
  const happy = runVerifier(manifestPath);
  assert.equal(happy.status, 0, happy.stderr || happy.stdout);
  const verdict = JSON.parse(happy.stdout);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.profile_kind, SEMANTIC);
  assert.equal(verdict.profile_revision, READ_MODEL_REVISION);
  assert.equal(parseStrict(read(PROFILE_PATH)).grants, "none");
  const bootstrap = runVerifier(manifestPath, "BOOTSTRAP", HISTORICAL_REVISION);
  assert.equal(bootstrap.status, 1);
  assert.deepEqual(JSON.parse(bootstrap.stdout).errors, ["profile_kind mismatch", "profile_revision mismatch"]);
  const sidecar = readFileSync(`${manifestPath}.sha256`, "utf8");
  assert.equal(sidecar, `${verdict.manifest_sha256}\n`);
  assert.equal(readFileSync(manifestPath, "utf8").includes(verdict.manifest_sha256), false);
  assert.equal(sha256Hex(read(READ_MODEL_GATE_INPUT)), originalGateSha256(manifestPath));
  const mixedGate = runVerifier(manifestPath, SEMANTIC, READ_MODEL_REVISION, LIVE_GATE_PATH);
  assert.equal(mixedGate.status, 1);
  assert.deepEqual(JSON.parse(mixedGate.stdout).errors, ["integration_gate bytes drift"]);
  // The resale read tuple binds the live gate document directly.
  const resale = runVerifier(resolve(ROOT, RESALE_MANIFEST), SEMANTIC, RESALE_REVISION, null);
  assert.equal(resale.status, 0, resale.stderr || resale.stdout);
  assert.equal(JSON.parse(resale.stdout).ok, true);

  const original = parseStrict(readFileSync(manifestPath));
  const historical = parseStrict(read(HISTORICAL_MANIFEST));
  const mixed = parseStrict(read("sdk/conformance/vectors/mixed-input.vectors.json"));
  assert.equal(mixed.profile, "kix-compat-mixed-input/1");
  const directory = mkdtempSync(join(tmpdir(), "kix-sdk-"));
  try {
    // The pinned wrong-kind mutation targets the archived BOOTSTRAP profile.
    copyFixtures(directory, verifierFixtureFiles(HISTORICAL_MANIFEST, HISTORICAL_PROFILE, historical), readBootstrap2Input);
    for (const item of mixed.cases) {
      const target = join(directory, `${item.name}.json`);
      const againstBootstrap = item.name === "wrong-kind";
      if (item.op === "truncate") {
        writeFileSync(target, readFileSync(manifestPath).subarray(0, -1));
      } else if (item.op === "duplicate-key") {
        const text = readFileSync(manifestPath, "utf8");
        const open = text.indexOf("{");
        if (open !== 0) {
          throw new Error("committed manifest does not start with an object");
        }
        writeFileSync(target, `{"contract":{},${text.slice(1)}`);
      } else {
        const copy = parseStrict(canonicalStringify(againstBootstrap ? historical : original));
        const parts = item.path.split(".");
        let cursor = copy;
        for (const part of parts.slice(0, -1)) {
          cursor = cursor[part];
        }
        const leaf = parts[parts.length - 1];
        cursor[leaf] = item.op === "copy" ? getPath(copy, item.from) : item.value;
        const encoded = canonicalStringify(copy);
        writeFileSync(target, encoded);
        writeFileSync(`${target}.sha256`, `${sha256Hex(encoded)}\n`);
      }
      const result = againstBootstrap
        ? runVerifierAt(directory, target, "BOOTSTRAP", HISTORICAL_REVISION)
        : runVerifier(target);
      assert.notEqual(result.status, 0, item.name);
      const body = JSON.parse(result.stdout);
      assert.equal(body.ok, false, item.name);
      assert.ok(body.errors.length > 0, item.name);
      if (againstBootstrap) {
        assert.deepEqual(body.errors, ["profile_kind mismatch", "profile identity mismatch"], item.name);
      }
      if (item.name === "wrong-revision") {
        assert.ok(body.errors.includes("profile_revision mismatch"), item.name);
        assert.equal(body.errors.some((error) => error.startsWith("profile unreadable:")), false, item.name);
      }
    }
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

function getPath(root, path) {
  if (path === "") {
    return root;
  }
  return path.split(".").reduce(
    (cursor, part) => cursor[Array.isArray(cursor) ? Number(part) : part],
    root,
  );
}

function setPath(root, path, value) {
  const parts = path.split(".");
  const leaf = parts.pop();
  const parent = parts.length === 0 ? root : getPath(root, parts.join("."));
  if (Array.isArray(parent)) {
    parent[Number(leaf)] = value;
  } else {
    parent[leaf] = value;
  }
}

// One structured mutation per case. Callers re-encode and write the mutated
// document; no case composes two mutations.
function mutateDocument(document, item) {
  if (item.op === "set") {
    setPath(document, item.path, item.value);
  } else if (item.op === "add") {
    getPath(document, item.path)[item.key] = item.value;
  } else if (item.op === "delete") {
    delete getPath(document, item.path)[item.key];
  } else {
    throw new Error(`unsupported structured mutation ${item.op}`);
  }
}

function copyFixtures(targetRoot, files, readInput = read) {
  for (const path of files) {
    const target = resolve(targetRoot, path);
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, readInput(path));
  }
}

function writeManifest(targetRoot, manifestBytes, manifestRelPath = HISTORICAL_MANIFEST) {
  writeFileSync(resolve(targetRoot, manifestRelPath), manifestBytes);
  writeFileSync(resolve(targetRoot, `${manifestRelPath}.sha256`), `${sha256Hex(manifestBytes)}\n`);
}

function applyManifestCase(targetRoot, pristineManifest, item, manifestRelPath = HISTORICAL_MANIFEST) {
  let bytes;
  if (item.op === "truncate") {
    bytes = pristineManifest.subarray(0, -1);
  } else if (item.op === "duplicate-key") {
    const text = pristineManifest.toString("utf8");
    bytes = Buffer.from(`{"contract":{},${text.slice(1)}`, "utf8");
  } else if (item.op === "text-replace") {
    const text = pristineManifest.toString("utf8");
    if (!text.includes(item.from)) {
      throw new Error(`${item.name}: text to replace is absent`);
    }
    bytes = Buffer.from(text.replace(item.from, item.to), "utf8");
  } else {
    const manifest = parseStrict(pristineManifest);
    mutateDocument(manifest, item);
    bytes = Buffer.from(canonicalStringify(manifest), "utf8");
  }
  writeManifest(targetRoot, bytes, manifestRelPath);
}

// A profile fault is the only intended fault: the manifest is re-sealed to the
// mutated profile bytes so the profile digest check does not add a second one.
// An absent-profile case removes the file while keeping the pristine manifest.
function applyProfileCase(
  targetRoot,
  pristineManifest,
  pristineProfile,
  item,
  { manifestRelPath = HISTORICAL_MANIFEST, profileRelPath = HISTORICAL_PROFILE } = {},
) {
  const profilePath = resolve(targetRoot, profileRelPath);
  if (item.op === "absent") {
    assert.equal(item.absent, true, item.name);
    rmSync(profilePath, { force: true });
    return;
  }
  const profile = parseStrict(pristineProfile);
  mutateDocument(profile, item);
  const profileBytes = Buffer.from(canonicalStringify(profile), "utf8");
  writeFileSync(profilePath, profileBytes);
  const manifest = parseStrict(pristineManifest);
  manifest.profile_sha256 = sha256Hex(profileBytes);
  writeManifest(targetRoot, Buffer.from(canonicalStringify(manifest), "utf8"), manifestRelPath);
}

function applySidecarCase(targetRoot, pristineManifest, item, manifestRelPath = HISTORICAL_MANIFEST) {
  writeManifest(targetRoot, pristineManifest, manifestRelPath);
  const sidecarPath = resolve(targetRoot, `${manifestRelPath}.sha256`);
  if (item.absent === true) {
    rmSync(sidecarPath, { force: true });
  } else if (item.from !== undefined) {
    const manifest = parseStrict(pristineManifest);
    writeFileSync(sidecarPath, `${getPath(manifest, item.from)}\n`);
  } else {
    writeFileSync(sidecarPath, item.text);
  }
}

function runVerifierAt(root, manifestPath, kind, revision, { nodeArgs = [], env, gateInput } = {}) {
  return spawnSync(
    process.execPath,
    [
      ...nodeArgs,
      resolve(root, VERIFIER_PATH),
      ...(manifestPath === undefined ? [] : ["--manifest", manifestPath]),
      ...(kind === undefined ? [] : ["--expect-kind", kind]),
      ...(revision === undefined ? [] : ["--expect-revision", revision]),
      ...(gateInput ? ["--integration-gate-input", resolve(ROOT, gateInput)] : []),
    ],
    { cwd: root, encoding: "utf8", env },
  );
}

function snapshotFixtureTree(root) {
  const entries = readdirSync(root, { recursive: true, withFileTypes: true });
  return new Map(entries.map((entry) => {
    const path = join(entry.parentPath, entry.name);
    assert.ok(entry.isDirectory() || entry.isFile(), `unexpected entry type: ${path}`);
    return [relative(root, path), entry.isDirectory() ? null : readFileSync(path)];
  }));
}

function verifierFixtureFiles(manifestPath, profilePath, manifest) {
  return [
    ...VERIFIER_FIXTURES,
    manifestPath,
    `${manifestPath}.sha256`,
    profilePath,
    manifest.contract.contract_only.path,
    manifest.contract.integration_gate.path,
    manifest.generator.path,
    manifest.sdk_output.path,
    manifest.source_references.fixture_profile,
    manifest.source_references.extension_profile.path,
    ...manifest.vectors.map((vector) => vector.path),
  ];
}

const EMPTY_VERIFIER_PATH = "empty-path";

function detachedVerifierOptions(root) {
  const fromCheckout = relative(ROOT, root);
  assert.ok(fromCheckout.startsWith(`..${sep}`) || isAbsolute(fromCheckout), root);
  const emptyPath = join(root, EMPTY_VERIFIER_PATH);
  mkdirSync(emptyPath);
  return {
    // No child-process permission, including execution by absolute path.
    nodeArgs: ["--permission", `--allow-fs-read=${root}`, `--allow-fs-write=${root}`],
    env: { PATH: emptyPath },
  };
}

function expectedDetachedFixtureTree(files, readInput) {
  const expected = new Map([[EMPTY_VERIFIER_PATH, null]]);
  for (const path of files) {
    const copiedPath = relative(ROOT, resolve(ROOT, path));
    expected.set(copiedPath, readInput(path));
    for (let directory = dirname(copiedPath); directory !== "."; directory = dirname(directory)) {
      expected.set(directory, null);
    }
  }
  return expected;
}

function readVerifierVerdict(result, exitStatus, context) {
  assert.ifError(result.error);
  assert.equal(result.signal, null, context);
  assert.equal(result.status, exitStatus, `${context}: ${result.stderr || result.stdout}`);
  assert.equal(result.stderr, "", context);
  const lines = result.stdout.split("\n");
  assert.equal(lines.length, 2, context);
  assert.equal(lines[1], "", context);
  assert.match(lines[0], /^[^\r\n]+$/u, context);
  return JSON.parse(lines[0]);
}

function readBindingKey({ manifest_sha256, method, path, query }) {
  return JSON.stringify([manifest_sha256, method, path, query]);
}

function pointerValue(document, fragment) {
  assert.ok(fragment.startsWith("#/"), fragment);
  return fragment.slice(2).split("/").reduce((value, segment) => {
    const key = segment.replaceAll("~1", "/").replaceAll("~0", "~");
    assert.ok(Object.hasOwn(value, key), fragment);
    return value[key];
  }, document);
}

test("published read binding lookup", () => {
  const localPath = "/x-kix-contract-only/local-call";
  const resalePrefix = "/x-kix-contract-only/read/";
  const indexDigest = "41a27ed9230c9103fe137999ee61a3a0bd88a473a2e47e33019108248b7ef6c2";
  const localProfile = {
    profile_revision: READ_MODEL_REVISION,
    manifest_path: MANIFEST_PATH,
    manifest_sha256: "3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8",
    profile_path: PROFILE_PATH,
    integration_gate_input: READ_MODEL_GATE_INPUT,
    grants: "none",
    semanticConsumerStatus: "HOLD_SEMANTIC",
  };
  const resaleProfile = {
    profile_revision: RESALE_REVISION,
    manifest_path: RESALE_MANIFEST,
    manifest_sha256: "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe",
    profile_path: `sdk/compat/profiles/${RESALE_REVISION}.profile.json`,
    integration_gate_input: LIVE_GATE_PATH,
    grants: "local fixture resale reads only",
  };
  const profiles = [localProfile, resaleProfile];
  for (const pin of profiles) {
    const { manifest_path, profile_revision, manifest_sha256, integration_gate_input } = pin;
    const result = runVerifier(manifest_path, SEMANTIC, profile_revision, integration_gate_input);
    const verdict = readVerifierVerdict(result, 0, profile_revision);
    assert.equal(verdict.ok, true);
    assert.equal(verdict.manifest_sha256, manifest_sha256);
    const profile = parseStrict(read(pin.profile_path));
    assert.equal(profile.profile_revision, profile_revision);
    assert.equal(profile.grants, pin.grants);
  }
  assert.equal(sha256Hex(read(COMMERCE_BINDING_INDEX)), indexDigest);

  const localGate = JSON.parse(read(READ_MODEL_GATE_INPUT));
  const localSource = localGate["x-kix-source"];
  assert.deepEqual([
    localSource.commandCount, localSource.coreCommandCount, localSource.fsmCommandCount, localSource.readCommandCount,
  ], [94, 40, 44, 10]);
  assert.ok(localGate.paths[localPath].post);
  const fsmBytes = read(localSource.fsmSource.path);
  assert.equal(sha256Hex(fsmBytes), localSource.fsmSource.sha256);
  const { queries } = JSON.parse(fsmBytes);
  const catalogue = JSON.parse(read(OPENAPI_PATH));
  const localResponse = "#/x-kix-read-response-observed";
  const localOperations = localGate["x-kix-local-call-operations"].filter((op) => op["x-kix-read-only"]);
  assert.deepEqual(localOperations.map(({ action }) => action).sort(), Object.keys(queries).sort());
  assert.equal(localOperations.length, 10);
  const localBindings = localOperations.map((operation) => {
    const query = operation.action;
    const { subject_field, schema } = queries[query];
    assert.equal(operation.operationId, query);
    assert.equal(operation["x-kix-mutates-state"], false);
    const [artifact, pointer] = operation.requestBodySchema.split("#");
    assert.equal(artifact, basename(OPENAPI_PATH));
    assert.equal(catalogue["x-kix-action-body-map"][query], `#${pointer}`);
    assert.deepEqual(pointerValue(catalogue, `#${pointer}`), schema, query);
    assert.ok(schema.required.includes(subject_field), query);
    return {
      manifest_sha256: localProfile.manifest_sha256, method: "POST", path: localPath, query,
      request_subject: `body.${subject_field}`,
      request_schema_ref: `${OPENAPI_PATH}#${pointer}`,
      response_envelope: [{ keys: pointerValue(catalogue, localResponse).keys }],
      response_ref: `${OPENAPI_PATH}${localResponse}`,
      grants: localProfile.grants,
    };
  });

  const resaleGate = JSON.parse(read(LIVE_GATE_PATH));
  const resaleBindings = Object.entries(resaleGate.paths)
    .filter(([path]) => path.startsWith(resalePrefix))
    .map(([path, { post }]) => {
      const query = post.operationId;
      assert.equal(path, `${resalePrefix}${query}`);
      assert.equal(post["x-kix-production-endpoint"], false);
      const operation = `#/paths/${path.replaceAll("~", "~0").replaceAll("/", "~1")}/post`;
      const requestPointer = `${operation}/requestBody/content/application~1json/schema`;
      const responsePointer = `${operation}/responses/200/content/application~1json/schema`;
      const request = pointerValue(resaleGate, requestPointer);
      const response = pointerValue(resaleGate, responsePointer);
      assert.ok(request.required.includes("actor"), query);
      const subjects = request.required.filter((field) => field.endsWith("_id") || field === "subject");
      assert.ok(subjects.length <= 1, query);
      const response_envelope = response.oneOf?.map((branch) => {
        const payload = branch.properties.body?.properties ?? branch.properties;
        return { keys: branch.required, status: payload.status.const, retry_granted: payload.retry_granted.const };
      }) ?? [{ keys: response.required }];
      return {
        manifest_sha256: resaleProfile.manifest_sha256, method: "POST", path, query,
        request_subject: subjects[0] ?? null,
        request_schema_ref: `${LIVE_GATE_PATH}${requestPointer}`,
        response_envelope,
        response_ref: `${LIVE_GATE_PATH}${responsePointer}`,
        grants: resaleProfile.grants,
      };
    });
  assert.equal(resaleBindings.length, 6);

  const pending = Array.from(read("docs/status/COMMERCE_RESALE_READ_TRANSPORT.md").toString("utf8")
    .matchAll(/^\| ([^|]+?) \| product decision pending \|/gm), ([, screen_need]) => ({
    screen_need, status: "NOT_BOUND",
  }));
  assert.deepEqual(pending.map(({ screen_need }) => screen_need), [
    "Product search", "Product detail", "Variant selector", "Bid and ask quotes", "Offers", "Trade history", "Price series",
  ]);

  const expectedBindings = [...localBindings, ...resaleBindings];
  assert.equal(new Set(expectedBindings.map(({ query }) => query)).size, 12);

  function validateRecord(record) {
    const { bindings, ...header } = record;
    assert.deepEqual(header, {
      record_schema_version: "kix-commerce-read-binding-by-transport/1",
      normative: false,
      binding_index: { path: COMMERCE_BINDING_INDEX, sha256: indexDigest },
      profiles,
      pending_product_reads: pending,
    });
    const byKey = new Map(bindings.map((binding) => [readBindingKey(binding), binding]));
    assert.equal(byKey.size, bindings.length, "duplicate binding key");
    assert.equal(byKey.size, expectedBindings.length, "binding coverage");
    const lookup = (request) => byKey.get(readBindingKey(request));
    for (const expected of expectedBindings) {
      assert.deepEqual(lookup(expected), expected, readBindingKey(expected));
    }
    return lookup;
  }

  const record = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const lookup = validateRecord(record);
  const shared = localBindings.map(({ query }) => query)
    .filter((query) => resaleBindings.some((binding) => binding.query === query));
  assert.deepEqual(shared.sort(), ["get_listing", "get_presentation", "get_right", "get_settlement"]);
  for (const query of shared) {
    const local = localBindings.find((binding) => binding.query === query);
    const resale = resaleBindings.find((binding) => binding.query === query);
    for (const [binding, other] of [[local, resale], [resale, local]]) {
      const found = lookup(binding);
      const isLocal = binding === local;
      assert.equal(found.response_envelope[0].keys.includes(isLocal ? "result" : "body"), true);
      if (query === "get_settlement") {
        assert.equal(found.request_subject, isLocal ? "body.settlement_id" : "listing_id");
      }
      for (const field of ["manifest_sha256", "path"]) {
        assert.equal(lookup({ ...binding, [field]: other[field] }), undefined, `${query} wrong ${field}`);
      }
      assert.equal(lookup({ ...binding, method: "GET" }), undefined, `${query} wrong method`);
    }
    assert.equal(lookup({ ...resale, path: `${resalePrefix}list_open_listings` }), undefined, `${query} wrong suffix`);
  }
  const recovery = lookup(resaleBindings.find(({ query }) => query === "get_operation_recovery"));
  assert.equal(recovery.request_subject, "subject");
  assert.deepEqual(recovery.response_envelope.map(({ status, retry_granted }) => [status, retry_granted]), [
    ["ACCEPTED", false], ["CUT_AVAILABLE", false], ["UNKNOWN", false],
  ]);
  assert.deepEqual(recovery.response_envelope.find(({ status }) => status === "UNKNOWN").keys, ["status", "retry_granted"]);

  const promoted = structuredClone(record);
  promoted.pending_product_reads[0].status = SEMANTIC;
  assert.throws(() => validateRecord(promoted), { code: "ERR_ASSERTION" });
  const broadened = structuredClone(record);
  broadened.bindings.find(({ query }) => query === "get_operation_recovery").grants = SEMANTIC;
  assert.throws(() => validateRecord(broadened), { code: "ERR_ASSERTION" });

  const register = read("docs/status/CURRENT_CAPABILITY_REGISTER.md").toString("utf8");
  const k3 = register.split("\n").find((line) => line.startsWith("| K3 schema·SDK |"));
  assert.ok(k3?.includes(`[published read bindings](${basename(COMMERCE_READ_BINDINGS)})`));
});

test("published recovery request shapes companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_SHAPE_VECTORS));
  const manifestDigest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-request-shapes/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  const key = readBindingKey(vector);
  assert.equal(key, readBindingKey({
    manifest_sha256: manifestDigest,
    method: "POST",
    path: "/x-kix-contract-only/read/get_operation_recovery",
    query: "get_operation_recovery",
  }));

  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  assert.equal(bindings.filter((binding) => readBindingKey(binding) === key).length, 1);
  const profile = profiles.find(({ profile_revision }) => profile_revision === vector.profile_revision);
  assert.equal(profile.manifest_sha256, manifestDigest);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  const result = runVerifier(profile.manifest_path, SEMANTIC, vector.profile_revision, profile.integration_gate_input);
  const verdict = readVerifierVerdict(result, 0, vector.profile_revision);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, manifestDigest);

  const manifest = parseStrict(read(profile.manifest_path));
  assert.ok(manifest.vectors.every(({ path }) => path !== COMMERCE_RECOVERY_SHAPE_VECTORS));
  const writeVector = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(vector.write_ref, `${writeVector.path}#/deadline_recovery/queued_conflict`);
});

test("published recovery response shapes companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_RESPONSE_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-response-shapes/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  const key = readBindingKey(vector);
  assert.equal(key, readBindingKey({
    manifest_sha256: digest,
    method: "POST",
    path: "/x-kix-contract-only/read/get_operation_recovery",
    query: "get_operation_recovery",
  }));
  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  const matchingBindings = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matchingBindings.length, 1);
  const [binding] = matchingBindings;
  const profile = profiles.find(({ profile_revision }) => profile_revision === vector.profile_revision);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const result = runVerifier(profile.manifest_path, SEMANTIC, vector.profile_revision, profile.integration_gate_input);
  const verdict = readVerifierVerdict(result, 0, vector.profile_revision);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);
  const manifest = parseStrict(read(profile.manifest_path));
  assert.ok(manifest.vectors.every(({ path }) => path !== COMMERCE_RECOVERY_RESPONSE_VECTORS));
  const route = vector.path.replaceAll("/", "~1");
  assert.equal(binding.response_ref,
    `${manifest.contract.integration_gate.path}#/paths/${route}/post/responses/200/content/application~1json/schema`);

  assert.equal(vector.replay_ref, `${COMMERCE_FIXTURES}/commerce_resale_commit_recovery_handoff_v1.json`);
  const replay = JSON.parse(read(vector.replay_ref));
  assert.equal(readBindingKey(replay.read_binding), key);
  assert.equal(replay.read_binding.index_path, vector.binding_index);
  const caseId = "loss-after-dispatch";
  const replayCase = replay.cases.find(({ id }) => id === caseId);
  assert.equal(replayCase.fault_point, "after_dispatch");
  const genuine = [
    ["cut-available", "request-cut", "CUT_AVAILABLE", 1],
    ["accepted", "recover-first-receipt", "ACCEPTED", 0],
    ["unknown", "stale-cut", "UNKNOWN", 2],
  ];
  assert.deepEqual(vector.genuine, genuine.map(([id, read_id, , branch]) => ({
    id, case_id: caseId, read_id, expected_branches: [branch],
  })));
  for (const [, readId, status, branch] of genuine) {
    const { expected } = replayCase.recovery_reads.find(({ id }) => id === readId);
    assert.equal(expected.http_status, 200, readId);
    assert.deepEqual(expected.response.body ?? expected.response, { status, retry_granted: false }, readId);
    assert.equal(binding.response_envelope[branch].status, status, readId);
  }

  const receipt = { value_from: { id: "accepted", path: "/body/receipt" } };
  const unknown = { value_from: { id: "unknown", path: "" } };
  const retry = { value: true };
  assert.deepEqual(vector.variants, [
    ["accepted-missing-receipt", "accepted", "remove", "/body/receipt"],
    ["cut-available-with-receipt", "cut-available", "add", "/body/receipt", receipt],
    ["unknown-with-receipt", "unknown", "add", "/receipt", receipt],
    ["wrapped-unknown", "accepted", "replace", "/body", unknown],
    ["accepted-retry-granted", "accepted", "replace", "/body/retry_granted", retry],
    ["cut-available-retry-granted", "cut-available", "replace", "/body/retry_granted", retry],
    ["unknown-retry-granted", "unknown", "replace", "/retry_granted", retry],
  ].map(([id, base, op, path, input]) => ({ id, base, op, path, ...input, expected_branches: [] })));
});

test("published recovery retention boundary companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_RETENTION_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const grant = "local fixture resale reads only";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-retention-boundary/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  const key = readBindingKey(vector);
  assert.equal(key, readBindingKey({
    manifest_sha256: digest, method: "POST", path: `/x-kix-contract-only/read/${query}`, query,
  }));

  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  const matches = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  assert.equal(binding.grants, grant);
  const matchingProfiles = profiles.filter((row) => row.profile_revision === vector.profile_revision);
  assert.equal(matchingProfiles.length, 1, vector.profile_revision);
  const [profile] = matchingProfiles;
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(profile.grants, grant);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_RETENTION_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  const openapi = JSON.parse(read(gatePin.path));
  const operation = openapi.paths[vector.path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, fragment] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${fragment}`), schema);
  }
  const writePin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(vector.write_ref, `${writePin.path}#/deadline_recovery/queued_conflict`);
  assert.deepEqual(vector.write_id_prefixes, {
    operation_id: "op-clock-", trace_id: "trace-clock-", idempotency_key: "key-clock-",
  });
  assert.equal(vector.receipt_limit, 128);
  assert.equal(vector.write_count, 129);
  const bothSelectors = (receipt_number, expected_status) => ["operation_id", "trace_id"].map(
    (selector) => ({ receipt_number, selector, expected_status }),
  );
  assert.deepEqual(vector.checkpoints, [
    { after_acceptances: 128, cut_receipt: 1, lookups: bothSelectors(1, "ACCEPTED") },
    {
      after_acceptances: 129,
      cut_receipt: 129,
      lookups: [
        ...bothSelectors(1, "UNKNOWN"), ...bothSelectors(2, "ACCEPTED"), ...bothSelectors(129, "ACCEPTED"),
      ],
    },
  ]);
});

test("published recovery identity limit companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_IDENTITY_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const grant = "local fixture resale reads only";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-identity-limit/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  assert.equal(vector.manifest_sha256, digest);
  assert.equal(vector.method, "POST");
  assert.equal(vector.query, "get_operation_recovery");
  assert.equal(vector.cut_query, "list_open_listings");
  const routes = [[vector.query, vector.path], [vector.cut_query, vector.cut_path]];

  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  const matched = routes.map(([query, path]) => {
    assert.equal(path, `/x-kix-contract-only/read/${query}`);
    const key = readBindingKey({ ...vector, path, query });
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, query);
    const [binding] = matches;
    assert.equal(binding.grants, grant);
    return { query, path, binding };
  });
  const matchingProfiles = profiles.filter((row) => row.profile_revision === vector.profile_revision);
  assert.equal(matchingProfiles.length, 1, vector.profile_revision);
  const [profile] = matchingProfiles;
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(profile.grants, grant);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_IDENTITY_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  const openapi = JSON.parse(read(gatePin.path));
  for (const { query, path, binding } of matched) {
    const operation = openapi.paths[path].post;
    assert.equal(operation.operationId, query);
    for (const [ref, schema] of [
      [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
      [binding.response_ref, operation.responses["200"].content["application/json"].schema],
    ]) {
      const [artifact, fragment] = ref.split("#");
      assert.equal(artifact, gatePin.path);
      assert.equal(pointerValue(openapi, `#${fragment}`), schema);
    }
  }
  const writePin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(vector.write_ref, `${writePin.path}#/deadline_recovery/queued_conflict`);
  assert.deepEqual(vector.write_id_prefixes, {
    operation_id: "op-identity-", trace_id: "trace-identity-", idempotency_key: "key-identity-",
  });
  assert.equal(vector.identity_limit, 2048);
  assert.equal(vector.identities_per_write, 2);
  assert.equal(vector.filled_writes * vector.identities_per_write, vector.identity_limit);
  assert.equal(vector.write_count, vector.filled_writes + 1);
  assert.equal(vector.receipt_retention, 128);
  assert.ok(vector.write_count - vector.retained_receipt < vector.receipt_retention);
  assert.equal(vector.retained_receipt, vector.filled_writes);
  assert.equal(vector.unrecoverable_receipt, vector.write_count);
  const bothSelectors = (receipt_number, expected_status) => ["operation_id", "trace_id"].map(
    (selector) => ({ receipt_number, selector, expected_status }),
  );
  assert.deepEqual(vector.lookups, [
    ...bothSelectors(1024, "ACCEPTED"), ...bothSelectors(1025, "UNKNOWN"),
  ]);
});

test("published recovery single-id conflict companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_SINGLE_ID_CONFLICT_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const path = `/x-kix-contract-only/read/${query}`;
  const grant = "local fixture resale reads only";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-single-id-conflict/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  const key = readBindingKey(vector);
  assert.equal(key, readBindingKey({ manifest_sha256: digest, method: "POST", path, query }));

  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  const matchingBindings = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matchingBindings.length, 1, key);
  const [binding] = matchingBindings;
  assert.equal(binding.grants, grant);

  const matchingProfiles = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(matchingProfiles.length, 1, RESALE_REVISION);
  const [profile] = matchingProfiles;
  assert.equal(profile.grants, grant);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const result = runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input);
  const verdict = readVerifierVerdict(result, 0, RESALE_REVISION);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_SINGLE_ID_CONFLICT_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const openapi = JSON.parse(read(gatePin.path));
  const operation = openapi.paths[path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, fragment] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${fragment}`), schema);
  }

  const writePin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(vector.write_ref, `${writePin.path}#/deadline_recovery/queued_conflict`);
  const [writePath, fragment] = vector.write_ref.split("#");
  const writeBytes = read(writePath);
  assert.equal(sha256Hex(writeBytes), writePin.sha256);
  const write = pointerValue(JSON.parse(writeBytes), `#${fragment}`);
  const firstBody = { subject_id: "clock", idempotency_key: "queued-clock", now_ms: 1 };
  assert.deepEqual(write, {
    actor: "fixture",
    subject: { action: "resale_set_clock", field: "subject_id", id: "clock" },
    operation_id: "queued-clock",
    trace_id: "queued-clock-trace",
    first_body: firstBody,
    conflicting_body: { ...firstBody, now_ms: 2 },
  });
  assert.deepEqual(vector.conflict, {
    http_status: 422, body: { error: "IDEMPOTENCY_CONFLICT", rejected: true },
  });
  assert.deepEqual(vector.cases, [
    { id: "reuse-operation-id", reused_selector: "operation_id", fresh_id: "single-conflict-new-trace" },
    { id: "reuse-trace-id", reused_selector: "trace_id", fresh_id: "single-conflict-new-op" },
  ]);
  assert.deepEqual(vector.lookups, [
    { identity: "untouched-original", request_cut_status: "CUT_AVAILABLE", through_status: "ACCEPTED" },
    { identity: "reused-original", request_cut_status: "UNKNOWN", through_status: "UNKNOWN" },
    { identity: "fresh-on-refused-write", request_cut_status: "UNKNOWN", through_status: "UNKNOWN" },
  ]);
});

test("published recovery generation companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_GENERATION_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const path = `/x-kix-contract-only/read/${query}`;
  const grant = "local fixture resale reads only";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-generation/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  const key = readBindingKey(vector);
  assert.equal(key, readBindingKey({ manifest_sha256: digest, method: "POST", path, query }));

  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  const matches = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  assert.equal(binding.grants, grant);
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1, RESALE_REVISION);
  const [profile] = profileMatches;
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(profile.grants, grant);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_GENERATION_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const operation = openapi.paths[path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, pointer] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${pointer}`), schema);
  }

  const writePin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(vector.write_ref, `${writePin.path}#/deadline_recovery/queued_conflict`);
  const [writePath, pointer] = vector.write_ref.split("#");
  const writeBytes = read(writePath);
  assert.equal(sha256Hex(writeBytes), writePin.sha256);
  const write = pointerValue(JSON.parse(writeBytes), `#${pointer}`);
  const firstBody = { subject_id: "clock", idempotency_key: "queued-clock", now_ms: 1 };
  assert.deepEqual(write, {
    actor: "fixture",
    subject: { action: "resale_set_clock", field: "subject_id", id: "clock" },
    operation_id: "queued-clock",
    trace_id: "queued-clock-trace",
    first_body: firstBody,
    conflicting_body: { ...firstBody, now_ms: 2 },
  });
  assert.deepEqual(vector.gates, [
    { id: "a", initial_body_field: "first_body", receipt_id: "first-a" },
    { id: "b", initial_body_field: "conflicting_body", receipt_id: "first-b" },
  ]);
  assert.deepEqual(vector.advance, {
    operation_id: "generation-advance", trace_id: "generation-advance-trace",
    idempotency_key: "generation-advance", now_ms: 3,
  });

  const captures = [];
  const lookups = [];
  for (const [gate, other] of [["a", "b"], ["b", "a"]]) {
    for (const [selector, suffix] of [["operation_id", "operation"], ["trace_id", "trace"]]) {
      const id = `${gate}-${suffix}`;
      captures.push({ id, gate, selector });
      lookups.push({
        gate, selector, through_from: `${id}#/accepted_through`,
        expected: {
          http_status: 200, body: { status: "ACCEPTED", retry_granted: false }, receipt_from: `first-${gate}`,
        },
      }, {
        gate, selector, through_from: `${other}-${suffix}#/accepted_through`,
        expected: { http_status: 200, body: { status: "UNKNOWN", retry_granted: false } },
      });
    }
  }
  assert.deepEqual(vector.captures, captures);
  assert.deepEqual(vector.lookups, lookups);
});

test("published recovery selector identity companion binding", () => {
  const vector = JSON.parse(read(COMMERCE_RECOVERY_SELECTOR_IDENTITY_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const path = `/x-kix-contract-only/read/${query}`;
  const grant = "local fixture resale reads only";
  assert.equal(vector.record_schema_version, "kix-commerce-recovery-selector-identity/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.binding_index, COMMERCE_READ_BINDINGS);
  assert.equal(vector.profile_revision, RESALE_REVISION);
  const key = readBindingKey(vector);
  assert.equal(key, readBindingKey({ manifest_sha256: digest, method: "POST", path, query }));

  const { bindings, profiles } = JSON.parse(read(vector.binding_index));
  const matches = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  assert.equal(binding.grants, grant);
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1, RESALE_REVISION);
  const [profile] = profileMatches;
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(profile.grants, grant);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_SELECTOR_IDENTITY_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const fixturePath = "reference/read_model/vectors/resale-read-transport.json";
  assert.equal(vector.write_ref, `${fixturePath}#/deadline_recovery/queued_conflict`);
  const writePin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(writePin.path, fixturePath);
  const fixtureBytes = read(fixturePath);
  assert.equal(sha256Hex(fixtureBytes), writePin.sha256);

  const openapi = JSON.parse(gateBytes);
  const operation = openapi.paths[path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, pointer] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${pointer}`), schema);
  }
  const fixture = pointerValue(JSON.parse(fixtureBytes), `#${vector.write_ref.split("#")[1]}`);
  assert.equal(fixture.actor, "fixture");
  assert.deepEqual(fixture.subject, { action: "resale_set_clock", field: "subject_id", id: "clock" });
  assert.deepEqual(vector.writes, [
    { id: "w1", body_field: "first_body", operation_id: "A", trace_id: "B", idempotency_key: "selector-clock-1", receipt_id: "r1" },
    { id: "w2", body_field: "conflicting_body", operation_id: "B", trace_id: "A", idempotency_key: "selector-clock-2", receipt_id: "r2" },
  ]);
  assert.deepEqual(vector.writes.map(({ body_field }) => [fixture[body_field].subject_id, fixture[body_field].now_ms]), [
    ["clock", 1], ["clock", 2],
  ]);
  assert.deepEqual(vector.captures, [
    { id: "cut1", after_write: "w1", selector: "operation_id" },
    { id: "cut2", after_write: "w2", selector: "operation_id" },
  ]);

  const matrix = [
    ["operation_id", "A", "r1", "r1"],
    ["trace_id", "B", "r1", "r1"],
    ["operation_id", "B", null, "r2"],
    ["trace_id", "A", null, "r2"],
  ];
  const lookups = [1, 2].flatMap((cut) => matrix.map(([selector, value, ...receipts]) => {
    const receipt = receipts[cut - 1];
    const expected = {
      http_status: 200,
      body: { status: receipt === null ? "UNKNOWN" : "ACCEPTED", retry_granted: false },
    };
    if (receipt !== null) expected.receipt_from = receipt;
    return { selector, value, through_from: `cut${cut}#/accepted_through`, expected };
  }));
  assert.deepEqual(vector.lookups, lookups);
});

test("published recovery source cuts companion binding", () => {
  const { writes, captures, lookups, ...header } = JSON.parse(read(COMMERCE_RECOVERY_SOURCE_CUTS_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const path = `/x-kix-contract-only/read/${query}`;
  const grant = "local fixture resale reads only";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-recovery-source-cuts/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    profile_revision: RESALE_REVISION,
    manifest_sha256: digest,
    method: "POST",
    path,
    query,
  });
  const key = readBindingKey(header);
  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const matches = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  assert.equal(binding.grants, grant);
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1, RESALE_REVISION);
  const [profile] = profileMatches;
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(profile.grants, grant);

  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_SOURCE_CUTS_VECTORS));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const operation = openapi.paths[path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, pointer] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${pointer}`), schema);
  }

  const fixturePath = "reference/read_model/vectors/resale-read-transport.json";
  const fixtureMatches = manifest.vectors.filter(({ name }) => name === "resale-read-transport");
  assert.equal(fixtureMatches.length, 1);
  const [fixturePin] = fixtureMatches;
  assert.equal(fixturePin.path, fixturePath);
  const fixtureBytes = read(fixturePath);
  assert.equal(sha256Hex(fixtureBytes), fixturePin.sha256);
  const fixture = JSON.parse(fixtureBytes);
  assert.deepEqual(writes, [
    {
      id: "resale_set_clock",
      identity_ref: `${fixturePath}#/deadline_recovery/queued_conflict`,
      body_ref: `${fixturePath}#/deadline_recovery/queued_conflict/first_body`,
      receipt_id: "r_resale",
    },
    {
      id: "settlement_initiate",
      identity_ref: `${fixturePath}#/deadline_recovery/unbound_settlement`,
      body_ref: `${fixturePath}#/bound_companion/0/body`,
      receipt_id: "r_settlement",
    },
  ]);
  for (const { id, identity_ref, body_ref } of writes) {
    const { actor, operation_id, trace_id, subject } = pointerValue(fixture, identity_ref.slice(fixturePath.length));
    const body = pointerValue(fixture, body_ref.slice(fixturePath.length));
    assert.ok([actor, operation_id, trace_id, subject.id].every((value) => typeof value === "string" && value.length > 0));
    assert.equal(subject.action, id);
    assert.equal(body[subject.field], subject.id);
  }
  assert.deepEqual(captures, [
    { id: "cut_resale", write_id: "resale_set_clock", selector: "operation_id" },
    { id: "cut_settlement", write_id: "settlement_initiate", selector: "operation_id" },
  ]);

  const matrix = [
    ["resale_set_clock", "operation_id", "r_resale", null],
    ["resale_set_clock", "trace_id", "r_resale", null],
    ["settlement_initiate", "operation_id", null, "r_settlement"],
    ["settlement_initiate", "trace_id", null, "r_settlement"],
  ];
  assert.deepEqual(lookups, matrix.flatMap(([write_id, selector, resaleReceipt, settlementReceipt]) => [
    ["cut_resale", resaleReceipt], ["cut_settlement", settlementReceipt],
  ].map(([cut, receipt]) => {
    const expected = {
      http_status: 200,
      body: { status: receipt === null ? "UNKNOWN" : "ACCEPTED", retry_granted: false },
    };
    if (receipt !== null) expected.receipt_from = receipt;
    return { write_id, selector, through_from: `${cut}#/accepted_through`, expected };
  })));
});

test("published recovery action binding companion binding", () => {
  const { writes, captures, lookups, ...header } = JSON.parse(read(COMMERCE_RECOVERY_ACTION_BINDING_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const path = `/x-kix-contract-only/read/${query}`;
  const grant = "local fixture resale reads only";
  const fixturePath = "reference/read_model/vectors/resale-read-transport.json";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-recovery-action-binding/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    profile_revision: RESALE_REVISION,
    manifest_sha256: digest,
    method: "POST",
    path,
    query,
    replay_ref: fixturePath,
    actor_ref: "#/recovery/actor",
    subject: { field: "settlement_id", id: "settle-read-1" },
  });
  const key = readBindingKey(header);
  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const matches = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  assert.equal(binding.grants, grant);
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1, RESALE_REVISION);
  const [profile] = profileMatches;
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(profile.grants, grant);

  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_ACTION_BINDING_VECTORS));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const operation = openapi.paths[path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, pointer] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${pointer}`), schema);
  }

  const fixtureMatches = manifest.vectors.filter(({ name }) => name === "resale-read-transport");
  assert.equal(fixtureMatches.length, 1);
  const [fixturePin] = fixtureMatches;
  assert.equal(fixturePin.path, fixturePath);
  const fixtureBytes = read(fixturePath);
  assert.equal(sha256Hex(fixtureBytes), fixturePin.sha256);
  const fixture = JSON.parse(fixtureBytes);
  assert.equal(pointerValue(fixture, header.actor_ref), "commerce-journey-fixture");

  const writeSteps = [
    [0, "initiate", {}],
    [1, "authorize", {}],
    [2, "capture", { receipt_id: "r_capture", receipt_phase: "CAPTURED" }],
    [6, "commit", { receipt_id: "r_commit", receipt_phase: "COMMITTED" }],
  ];
  assert.deepEqual(writes, writeSteps.map(([position, step, receipt]) => ({
    id: `settlement_${step}`, step_ref: `#/bound_companion/${position}`,
    operation_id: `bound-${step}`, trace_id: `bound-${step}-trace`, ...receipt,
  })));
  for (const { id, step_ref } of writes) {
    const { action, body } = pointerValue(fixture, step_ref);
    assert.equal(action, id);
    assert.equal(body[header.subject.field], header.subject.id);
  }
  assert.deepEqual(captures, [{
    id: "cut_after_commit",
    write_id: "settlement_commit",
    selector: "operation_id",
    request_cut: true,
    expected: {
      http_status: 200,
      body: { status: "CUT_AVAILABLE", retry_granted: false },
      accepted_through: { source: "settlement", journal_entries: 4 },
    },
  }]);

  const matrix = [
    ["settlement_capture", "operation_id", "r_capture", null],
    ["settlement_capture", "trace_id", "r_capture", null],
    ["settlement_commit", "operation_id", null, "r_commit"],
    ["settlement_commit", "trace_id", null, "r_commit"],
  ];
  assert.deepEqual(lookups, matrix.flatMap(([write_id, selector, captureReceipt, commitReceipt]) => [
    ["settlement_capture", captureReceipt], ["settlement_commit", commitReceipt],
  ].map(([subject_action, receipt]) => {
    const expected = {
      http_status: 200,
      body: { status: receipt === null ? "UNKNOWN" : "ACCEPTED", retry_granted: false },
    };
    if (receipt !== null) expected.receipt_from = receipt;
    return { write_id, selector, subject_action, through_from: "cut_after_commit#/accepted_through", expected };
  })));
});

test("published read recovery isolation", () => {
  const { routes, writes, capture, point_reads, lookups, ...header } =
    JSON.parse(read(COMMERCE_READ_RECOVERY_ISOLATION_VECTORS));
  const settlement = "settle-read-1";
  const missing = "missing-settlement";
  const operationId = "bound-commit";
  const traceId = "bound-commit-trace";
  const pointOnlyOperation = "point-only-op";
  const pointOnlyTrace = "point-only-trace";
  const fixturePath = "reference/read_model/vectors/resale-read-transport.json";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-read-recovery-isolation/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    replay_ref: fixturePath,
    actor_ref: "#/recovery/actor",
    subject: { action: "settlement_commit", field: "settlement_id", id: settlement },
  });
  assert.deepEqual(routes, [
    {
      profile_revision: READ_MODEL_REVISION,
      manifest_sha256: "3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8",
      method: "POST", path: "/x-kix-contract-only/local-call", query: "get_settlement",
    },
    {
      profile_revision: RESALE_REVISION,
      manifest_sha256: "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe",
      method: "POST", path: "/x-kix-contract-only/read/get_operation_recovery", query: "get_operation_recovery",
    },
  ]);

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const [, resaleManifest] = routes.map((route, index) => {
    const { profile_revision, manifest_sha256 } = route;
    const key = readBindingKey(route);
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    const [binding] = matches;
    const grant = index === 0 ? "none" : "local fixture resale reads only";
    assert.equal(binding.grants, grant);
    assert.equal(binding.request_subject, index === 0 ? "body.settlement_id" : "subject");

    const profilesForRoute = profiles.filter((row) => row.profile_revision === profile_revision);
    assert.equal(profilesForRoute.length, 1, profile_revision);
    const [profile] = profilesForRoute;
    const manifestPath = index === 0 ? MANIFEST_PATH : RESALE_MANIFEST;
    const gateInput = index === 0 ? READ_MODEL_GATE_INPUT : LIVE_GATE_PATH;
    assert.equal(profile.manifest_path, manifestPath);
    assert.equal(profile.manifest_sha256, manifest_sha256);
    assert.equal(profile.integration_gate_input, gateInput);
    assert.equal(profile.profile_path, `sdk/compat/profiles/${profile_revision}.profile.json`);
    const verdict = readVerifierVerdict(
      runVerifier(manifestPath, SEMANTIC, profile_revision, gateInput), 0, profile_revision,
    );
    assert.equal(verdict.ok, true);
    assert.equal(verdict.manifest_sha256, manifest_sha256);

    const manifest = parseStrict(read(manifestPath));
    const publishedProfile = parseStrict(read(profile.profile_path));
    assert.equal(publishedProfile.grants, grant);
    for (const { vectors } of [manifest, publishedProfile]) {
      assert.ok(vectors.every(({ path }) => path !== COMMERCE_READ_RECOVERY_ISOLATION_VECTORS));
    }
    return manifest;
  });

  const fixturePins = resaleManifest.vectors.filter(({ name }) => name === "resale-read-transport");
  assert.equal(fixturePins.length, 1);
  const [fixturePin] = fixturePins;
  assert.equal(fixturePin.path, fixturePath);
  const fixtureBytes = read(fixturePath);
  assert.equal(sha256Hex(fixtureBytes), fixturePin.sha256);
  const fixture = JSON.parse(fixtureBytes);
  assert.equal(pointerValue(fixture, header.actor_ref), "commerce-journey-fixture");

  const writeSteps = [[0, "initiate"], [1, "authorize"], [2, "capture"], [6, "commit"]];
  assert.deepEqual(writes, writeSteps.map(([position, step]) => ({
    id: `settlement_${step}`, step_ref: `#/bound_companion/${position}`,
    operation_id: `bound-${step}`, trace_id: `bound-${step}-trace`,
    ...(step === "commit" && { receipt_id: "r_commit", receipt_phase: "COMMITTED" }),
  })));
  for (const { id, step_ref } of writes) {
    const { action, body } = pointerValue(fixture, step_ref);
    assert.equal(action, id);
    assert.equal(body.settlement_id, settlement);
  }
  assert.deepEqual(capture, {
    id: "cut_after_commit",
    operation_id: operationId,
    request_cut: true,
    expected: {
      http_status: 200,
      body: { status: "CUT_AVAILABLE", retry_granted: false },
      accepted_through: { source: "settlement", journal_entries: 4 },
    },
  });

  const committed = {
    http_status: 200, body: { query: "get_settlement", result: { settlement_id: settlement, phase: "COMMITTED" } },
  };
  const refused = { http_status: 422, body: { error: "UNKNOWN_SETTLEMENT", rejected: true } };
  assert.deepEqual(point_reads, [
    ["committed-with-original-identifiers", settlement, operationId, traceId, committed],
    ["missing-with-original-identifiers", missing, operationId, traceId, refused],
    ["committed-with-point-only-trace", settlement, operationId, pointOnlyTrace, committed],
    ["missing-with-point-only-operation", missing, pointOnlyOperation, traceId, refused],
  ].map(([id, settlement_id, operationId, trace, expected]) => ({
    id,
    request: { operationId, actor: "organizer", action: "get_settlement", body: { settlement_id } },
    headers: { "X-Request-Id": trace },
    expected,
  })));

  const accepted = { http_status: 200, body: { status: "ACCEPTED", retry_granted: false }, receipt_from: "r_commit" };
  const unknown = { http_status: 200, body: { status: "UNKNOWN", retry_granted: false } };
  assert.deepEqual(lookups, [
    ["operation_id", operationId, accepted],
    ["trace_id", traceId, accepted],
    ["operation_id", pointOnlyOperation, unknown],
    ["trace_id", pointOnlyTrace, unknown],
  ].map(([selector, value, expected]) => ({
    selector, value, through_from: "cut_after_commit#/accepted_through", expected,
  })));
  const handoff = read("docs/status/COMMERCE_RESALE_READ_TRANSPORT.md").toString("utf8");
  assert.ok(handoff.includes(`](../../${COMMERCE_READ_RECOVERY_ISOLATION_VECTORS})`));
});

test("published recovery source coverage companion binding", () => {
  const { source_pins, admission_observation_ref, credit_offer_ref, writes, captures, lookups, ...header } =
    JSON.parse(read(COMMERCE_RECOVERY_SOURCE_COVERAGE_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "get_operation_recovery";
  const path = `/x-kix-contract-only/read/${query}`;
  const grant = "local fixture resale reads only";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-recovery-source-coverage/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    profile_revision: RESALE_REVISION,
    manifest_sha256: digest,
    method: "POST",
    path,
    query,
  });
  const key = readBindingKey(header);
  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const matches = bindings.filter((row) => readBindingKey(row) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1, RESALE_REVISION);
  const [profile] = profileMatches;
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  assert.equal(binding.grants, grant);
  assert.equal(profile.grants, grant);
  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RECOVERY_SOURCE_COVERAGE_VECTORS));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const operation = openapi.paths[path].post;
  assert.equal(operation.operationId, query);
  for (const [ref, schema] of [
    [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
    [binding.response_ref, operation.responses["200"].content["application/json"].schema],
  ]) {
    const [artifact, pointer] = ref.split("#");
    assert.equal(artifact, gatePin.path);
    assert.equal(pointerValue(openapi, `#${pointer}`), schema);
  }

  const admissionPath = `${COMMERCE_FIXTURES}/commerce_admission_read_after_loss_v1.json`;
  const creditPath = "reference/credit_advance_f04/fixtures/lifecycle.jsonl";
  const resalePath = "reference/read_model/vectors/resale-read-transport.json";
  assert.deepEqual(Object.keys(source_pins).sort(),
    [admissionPath, creditPath, COMMERCE_RECOVERY_ACTION_BINDING_VECTORS].sort());
  const sources = new Map();
  for (const [artifact, sha256] of [
    ...Object.entries(source_pins),
    ...manifest.vectors.map(({ path, sha256 }) => [path, sha256]),
  ]) {
    const bytes = read(artifact);
    assert.equal(sha256Hex(bytes), sha256, artifact);
    sources.set(artifact, artifact.endsWith(".jsonl")
      ? bytes.toString("utf8").trimEnd().split("\n").map((line) => JSON.parse(line))
      : JSON.parse(bytes));
  }
  const sourceValue = (ref) => {
    const [artifact, pointer] = ref.split("#");
    return pointerValue(sources.get(artifact), `#${pointer}`);
  };
  const [issue, consume, credit, resale, settlement] = writes;
  assert.deepEqual(writes.map(({ id, subject, step_ref }) => [id, subject, step_ref]), [
    ["reservation_issue", { action: "reservation_issue", field: "issuance_id", id: "issue-B" },
      `${COMMERCE_VECTORS}#/vectors/28`],
    ["admission_consume", { action: "admission_consume", field: "consume_id", id: "consume-B" },
      `${COMMERCE_VECTORS}#/vectors/32`],
    ["credit_approve", { action: "credit_approve", field: "advance_id", id: "adv-1" }, `${creditPath}#/1`],
    ["resale_set_clock", { action: "resale_set_clock", field: "subject_id", id: "clock" },
      `${resalePath}#/deadline_recovery/queued_conflict`],
    ["settlement_capture", { action: "settlement_capture", field: "settlement_id", id: "settle-read-1" },
      `${COMMERCE_RECOVERY_ACTION_BINDING_VECTORS}#/writes/2`],
  ]);
  const identifiers = writes.flatMap(({ operation_id, trace_id }) => [operation_id, trace_id]);
  assert.ok(identifiers.every((id) => typeof id === "string" && id.length > 0));
  assert.equal(new Set(identifiers).size, 10);

  const issueStep = sourceValue(issue.step_ref);
  const consumeStep = sourceValue(consume.step_ref);
  assert.equal(issueStep.id, "booking-admission/issue-B");
  assert.equal(consumeStep.id, "booking-admission/consume-B");
  assert.equal(consumeStep.setup.filter((id) => id === issueStep.id).length, 1);
  for (const [row, { envelope, expected }] of [[issue, issueStep], [consume, consumeStep]]) {
    assert.equal(envelope.action, row.id);
    assert.equal(envelope.actor, row.actor);
    assert.equal(envelope.operationId, row.operation_id);
    assert.equal(envelope.body[row.subject.field], row.subject.id);
    assert.equal(expected.kind, "accept");
  }
  const expectedBody = (status) => ({ status, retry_granted: false });
  const expectedReply = (status) => ({ http_status: 200, body: expectedBody(status) });
  assert.equal(admission_observation_ref, `${admissionPath}#/cases/1/observations/get_operation_recovery`);
  const observation = sourceValue(admission_observation_ref);
  assert.equal(readBindingKey(observation.binding_key), key);
  assert.deepEqual(observation.request, {
    actor: consume.actor, subject: consume.subject, operation_id: consume.operation_id, request_cut: true,
  });
  assert.deepEqual({ http_status: observation.http_status, body: observation.response }, expectedReply("UNKNOWN"));

  assert.equal(credit_offer_ref, `${creditPath}#/0`);
  assert.equal(credit.actor, "fixture");
  for (const [ref, expected] of [[credit_offer_ref, "offer"], [credit.step_ref, "approve"]]) {
    const { operation, arguments: body } = sourceValue(ref);
    assert.equal(operation, expected);
    assert.equal(body[credit.subject.field], credit.subject.id);
  }
  const { first_body, actor, operation_id, trace_id, subject } = sourceValue(resale.step_ref);
  assert.deepEqual({ ...resale, actor, operation_id, trace_id, subject }, resale);
  assert.equal(first_body[resale.subject.field], resale.subject.id);
  const actionBinding = sources.get(COMMERCE_RECOVERY_ACTION_BINDING_VECTORS);
  assert.equal(readBindingKey(actionBinding), key);
  assert.equal(actionBinding.replay_ref, resalePath);
  assert.equal(settlement.actor, sourceValue(actionBinding.replay_ref + actionBinding.actor_ref));
  assert.deepEqual(settlement.subject, { ...actionBinding.subject, action: settlement.id });
  const settlementSteps = actionBinding.writes.slice(0, 3);
  assert.deepEqual(settlementSteps.map(({ id }) => id),
    ["settlement_initiate", "settlement_authorize", "settlement_capture"]);
  const captureStep = sourceValue(settlement.step_ref);
  assert.equal(captureStep.operation_id, settlement.operation_id);
  assert.equal(captureStep.trace_id, settlement.trace_id);
  assert.equal(captureStep.receipt_phase, "CAPTURED");
  for (const { id, step_ref } of settlementSteps) {
    const { action, body } = sourceValue(actionBinding.replay_ref + step_ref);
    assert.equal(action, id);
    assert.equal(body[settlement.subject.field], settlement.subject.id);
  }

  const selectors = ["operation_id", "trace_id"];
  const matrix = [
    ["reservation_issue", null],
    ["admission_consume", null],
    ["credit_approve", null],
    ["resale_set_clock", { source: "resale", journal_entries: 1, logical_time_ms: 1 }],
    ["settlement_capture", { source: "settlement", journal_entries: 3 }],
  ];
  assert.deepEqual(captures, matrix.flatMap(([write_id, accepted_through]) => selectors.map((selector) => ({
    id: `${write_id}/${selector}`, write_id, selector, request_cut: true,
    expected: accepted_through ? { ...expectedReply("CUT_AVAILABLE"), accepted_through } : expectedReply("UNKNOWN"),
  }))));
  // Replay successful lookups first so each control cut has already recovered a receipt.
  assert.deepEqual(lookups, [...matrix.slice(3), ...matrix.slice(0, 3)]
    .flatMap(([write_id, cut]) => selectors.map((selector) => ({
      write_id, selector,
      through_from: `${cut ? write_id : "resale_set_clock"}/${selector}#/accepted_through`,
      expected: cut ? { ...expectedReply("ACCEPTED"), receipt_from: write_id } : expectedReply("UNKNOWN"),
    }))));
});

test("published resale point response schemas companion binding", () => {
  const { genuine, variants, ...header } = JSON.parse(read(COMMERCE_RESALE_POINT_RESPONSE_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-resale-point-responses/1",
    normative: false,
    profile_revision: RESALE_REVISION,
    binding_index: COMMERCE_READ_BINDINGS,
    manifest_sha256: digest,
    method: "POST",
    replay_ref: "reference/read_model/vectors/resale-read-transport.json",
  });

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const resaleProfiles = profiles.filter(({ profile_revision }) => profile_revision === header.profile_revision);
  assert.equal(resaleProfiles.length, 1);
  const [profile] = resaleProfiles;
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const verifier = runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input);
  const verdict = readVerifierVerdict(verifier, 0, RESALE_REVISION);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RESALE_POINT_RESPONSE_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);

  const replay = JSON.parse(read(header.replay_ref));
  assert.equal(manifest.vectors.find(({ name }) => name === "resale-read-transport").path, header.replay_ref);
  assert.equal(manifest.vectors.find(({ name }) => name === "qualified-market-setup").path, replay.source);
  const setup = JSON.parse(read(replay.source));
  for (const stepId of replay.setup) {
    const matches = setup.vectors.filter(({ id }) => id === stepId);
    assert.equal(matches.length, 1, stepId);
    assert.equal(matches[0].expected.kind, "accept", stepId);
  }
  assert.deepEqual(genuine, [
    ["listing", "holder-listing"],
    ["right", "right-holder"],
    ["presentation", "presentation-current"],
    ["settlement", "settlement-organizer"],
  ].map(([id, read_id]) => ({
    id, read_id, path: `/x-kix-contract-only/read/get_${id}`, query: `get_${id}`, expected_valid: true,
  })));
  for (const { path, query, read_id } of genuine) {
    const key = readBindingKey({ manifest_sha256: digest, method: header.method, path, query });
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    const [artifact, fragment] = matches[0].response_ref.split("#");
    assert.equal(artifact, gatePin.path, key);
    const operation = openapi.paths[path].post;
    assert.equal(operation.operationId, query, key);
    assert.equal(pointerValue(openapi, `#${fragment}`), operation.responses["200"].content["application/json"].schema, key);

    const fixtureReads = replay.bound_reads.filter(({ id }) => id === read_id);
    assert.equal(fixtureReads.length, 1, read_id);
    const [fixtureRead] = fixtureReads;
    assert.equal(fixtureRead.query, query, read_id);
    assert.equal(fixtureRead.status ?? 200, 200, read_id);
    assert.equal(fixtureRead.watermark, undefined, read_id);
  }

  const local = {
    id: "local-call-listing",
    request_ref: `${COMMERCE_READ_DIGEST_VECTORS}#/vectors/0`,
    path: "",
  };
  assert.deepEqual(variants, [
    ["listing-local-call-envelope", "listing", "replace", "", { value_from: local }],
    ["right-missing-ticket", "right", "remove", "/body/ticket"],
    ["presentation-credential-reissued", "presentation", "replace", "/body/presentation/venue_credential_reissued", { value: true }],
    ["settlement-funds-executed", "settlement", "replace", "/body/funds_executed", { value: true }],
  ].map(([id, base, op, path, input]) => ({ id, base, op, path, ...input, expected_valid: false })));
  const [requestPath, fragment] = local.request_ref.split("#");
  const localRead = pointerValue(JSON.parse(read(requestPath)), `#${fragment}`);
  const localProfile = profiles.find(({ profile_revision }) => profile_revision === READ_MODEL_REVISION);
  assert.equal(readBindingKey(localRead), readBindingKey({
    manifest_sha256: localProfile.manifest_sha256,
    method: header.method,
    path: "/x-kix-contract-only/local-call",
    query: "get_listing",
  }));
  const { actor, listing_id } = replay.bound_reads.find(({ id }) => id === "holder-listing").request;
  assert.equal(localRead.request.action, localRead.query);
  assert.equal(localRead.request.actor, actor);
  assert.deepEqual(localRead.request.body, { listing_id });
});

test("paired settlement read phases", () => {
  const { routes, checkpoints, swaps, ...header } = JSON.parse(read(COMMERCE_SETTLEMENT_READ_PHASE_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-settlement-read-phases/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    replay_ref: "reference/read_model/vectors/resale-read-transport.json",
  });

  const query = "get_settlement";
  const local = {
    id: "by-settlement-id",
    manifest_sha256: "3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8",
    method: "POST",
    path: "/x-kix-contract-only/local-call",
    query,
    request_ref: `${COMMERCE_READ_DIGEST_VECTORS}#/vectors/6`,
  };
  const resale = {
    id: "by-listing-id",
    manifest_sha256: "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe",
    method: "POST",
    path: "/x-kix-contract-only/read/get_settlement",
    query,
    request_ref: `${COMMERCE_READ_DIGEST_VECTORS}#/vectors/7`,
  };
  assert.deepEqual(routes, [local, resale]);

  const localProfile = {
    profile_revision: READ_MODEL_REVISION,
    manifest_path: MANIFEST_PATH,
    manifest_sha256: local.manifest_sha256,
    profile_path: PROFILE_PATH,
    integration_gate_input: READ_MODEL_GATE_INPUT,
    grants: "none",
    semanticConsumerStatus: "HOLD_SEMANTIC",
  };
  const resaleProfile = {
    profile_revision: RESALE_REVISION,
    manifest_path: RESALE_MANIFEST,
    manifest_sha256: resale.manifest_sha256,
    profile_path: `sdk/compat/profiles/${RESALE_REVISION}.profile.json`,
    integration_gate_input: LIVE_GATE_PATH,
    grants: "local fixture resale reads only",
  };
  const { profiles, bindings } = JSON.parse(read(header.binding_index));
  const manifests = new Map();
  for (const expected of [localProfile, resaleProfile]) {
    const { profile_revision, manifest_path, manifest_sha256, profile_path, integration_gate_input } = expected;
    assert.deepEqual(profiles.filter((profile) => profile.profile_revision === profile_revision), [expected]);
    const verdict = readVerifierVerdict(
      runVerifier(manifest_path, SEMANTIC, profile_revision, integration_gate_input), 0, profile_revision,
    );
    assert.equal(verdict.ok, true);
    assert.equal(verdict.manifest_sha256, manifest_sha256);
    const manifest = parseStrict(read(manifest_path));
    const publishedProfile = parseStrict(read(profile_path));
    assert.equal(publishedProfile.grants, expected.grants);
    for (const { vectors } of [manifest, publishedProfile]) {
      assert.ok(vectors.every(({ path }) => path !== COMMERCE_SETTLEMENT_READ_PHASE_VECTORS));
    }
    manifests.set(profile_revision, manifest);
  }

  const digestVectors = JSON.parse(read(COMMERCE_READ_DIGEST_VECTORS));
  const listingRequest = { actor: "organizer", listing_id: "list-1" };
  for (const [route, profile, subject, request] of [
    [local, localProfile, "body.settlement_id", {
      operationId: "query-digest-get_settlement", actor: "organizer", action: query,
      body: { settlement_id: "settle-read-1" },
    }],
    [resale, resaleProfile, "listing_id", listingRequest],
  ]) {
    const key = readBindingKey(route);
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    assert.equal(matches[0].grants, profile.grants, key);
    assert.equal(matches[0].request_subject, subject, key);
    const [, fragment] = route.request_ref.split("#");
    const vector = pointerValue(digestVectors, `#${fragment}`);
    assert.equal(readBindingKey(vector), key);
    assert.deepEqual(vector.request, request, key);
  }

  // The verifier has checked the resale manifest's vector bytes before replay references are used.
  const { vectors } = manifests.get(RESALE_REVISION);
  assert.equal(vectors.find(({ name }) => name === "resale-read-transport").path, header.replay_ref);
  const replay = JSON.parse(read(header.replay_ref));
  assert.equal(vectors.find(({ name }) => name === "qualified-market-setup").path, replay.source);
  assert.equal(replay.setup.at(-1), "resale-market/market-pay");
  const fixtureReads = replay.bound_reads.filter(({ id }) => id === "settlement-organizer");
  assert.equal(fixtureReads.length, 1);
  assert.equal(fixtureReads[0].query, query);
  assert.deepEqual(fixtureReads[0].request, listingRequest);

  const initiated = { http_status: 200, view: { phase: "INITIATED", claim: null } };
  const notFound = { http_status: 404, body: { error: "NOT_FOUND", rejected: true } };
  const captured = { http_status: 200, view: {
    phase: "CAPTURED", claim: { claim_id: "settle-read-1", receivable_open: 8000, confirmed_cash: 0 },
  } };
  const committed = { http_status: 200, view: {
    phase: "COMMITTED", commit_movement_id: "move-read-1",
    claim: { claim_id: "settle-read-1", receivable_open: 0, confirmed_cash: 8000 },
  } };
  assert.deepEqual(checkpoints, [
    ["before-binding", ["initiate"], initiated, notFound],
    ["after-binding", ["bind"], initiated, initiated],
    ["after-capture", ["authorize", "capture"], captured, captured],
    ["after-commit", ["commit"], committed, committed],
  ].map(([id, write_ids, bySettlement, byListing]) => ({
    id, write_ids, expected: { [local.id]: bySettlement, [resale.id]: byListing },
  })));
  for (const [id, action] of [
    ["initiate", "settlement_initiate"], ["bind", "resale_bind_settlement"],
    ["authorize", "settlement_authorize"], ["capture", "settlement_capture"], ["commit", "settlement_commit"],
  ]) {
    const writes = replay.bound_companion.filter((step) => step.id === id);
    assert.equal(writes.length, 1, id);
    assert.equal(writes[0].action, action, id);
    assert.equal(writes[0].error, undefined, id);
  }
  assert.deepEqual(swaps, routes.flatMap(({ id: route }) => [
    { route, checkpoint: "after-capture", from_checkpoint: "after-commit" },
    { route, checkpoint: "after-commit", from_checkpoint: "after-capture" },
  ]));
});

test("settlement subject collision", () => {
  const { second_writes, shared_view, settlement_journal_entries, cases, swaps, ...header } =
    JSON.parse(read(COMMERCE_SETTLEMENT_SUBJECT_COLLISION_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-settlement-subject-collision/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    checkpoint_ref: `${COMMERCE_SETTLEMENT_READ_PHASE_VECTORS}#/checkpoints/3`,
  });
  const [phasePath, phaseFragment] = header.checkpoint_ref.split("#");
  const phases = JSON.parse(read(phasePath));
  assert.equal(phases.binding_index, header.binding_index);
  assert.equal(pointerValue(phases, `#${phaseFragment}`).id, "after-commit");
  assert.deepEqual(phases.checkpoints.slice(0, 4).flatMap(({ write_ids }) => write_ids), [
    "initiate", "bind", "authorize", "capture", "commit",
  ]);
  assert.deepEqual(phases.routes.map(({ id }) => id), ["by-settlement-id", "by-listing-id"]);
  assert.deepEqual(cases.map(({ route }) => route), phases.routes.map(({ id }) => id));

  const { profiles, bindings } = JSON.parse(read(header.binding_index));
  const query = "get_settlement";
  const listingId = "list-1";
  const settlementId = "settle-read-1";
  const organizer = "organizer";
  const [local, resale] = phases.routes;
  const localRequest = {
    operationId: "query-digest-get_settlement", actor: organizer, action: query,
    body: { settlement_id: listingId },
  };
  const listingRequest = { actor: organizer, listing_id: listingId };
  const manifests = new Map();
  const routeCases = [
    {
      route: local, revision: READ_MODEL_REVISION, manifestPath: MANIFEST_PATH, gateInput: READ_MODEL_GATE_INPUT,
      grant: "none", path: "/x-kix-contract-only/local-call", subject: "body.settlement_id",
      request: localRequest, digestInput: { action: query, body: localRequest.body },
      settlement_id: listingId, trade_id: "trade-collision-2", commit_movement_id: "move-collision-2",
    },
    {
      route: resale, revision: RESALE_REVISION, manifestPath: RESALE_MANIFEST, gateInput: LIVE_GATE_PATH,
      grant: "local fixture resale reads only", path: "/x-kix-contract-only/read/get_settlement", subject: "listing_id",
      request: listingRequest, digestInput: { query, input: listingRequest },
      settlement_id: settlementId, trade_id: listingId, commit_movement_id: "move-read-1",
    },
  ];
  for (const entry of routeCases) {
    const { route, revision, manifestPath, gateInput, grant, path, subject, request, digestInput, ...identity } = entry;
    const key = readBindingKey(route);
    assert.equal(key, readBindingKey({ manifest_sha256: route.manifest_sha256, method: "POST", path, query }));
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    assert.equal(matches[0].request_subject, subject, key);
    assert.equal(matches[0].grants, grant, key);

    const matchingProfiles = profiles.filter(({ manifest_sha256 }) => manifest_sha256 === route.manifest_sha256);
    assert.equal(matchingProfiles.length, 1, key);
    const profile = matchingProfiles[0];
    assert.equal(profile.profile_revision, revision);
    assert.equal(profile.manifest_path, manifestPath);
    assert.equal(profile.profile_path, `sdk/compat/profiles/${revision}.profile.json`);
    assert.equal(profile.integration_gate_input, gateInput);
    assert.equal(profile.grants, grant);
    if (route === local) assert.equal(profile.semanticConsumerStatus, "HOLD_SEMANTIC");

    const verdict = readVerifierVerdict(runVerifier(manifestPath, SEMANTIC, revision, gateInput), 0, revision);
    assert.equal(verdict.ok, true);
    assert.equal(verdict.manifest_sha256, route.manifest_sha256);
    const manifest = parseStrict(read(manifestPath));
    const publishedProfile = parseStrict(read(profile.profile_path));
    assert.equal(publishedProfile.grants, grant);
    for (const { vectors } of [manifest, publishedProfile]) {
      assert.ok(vectors.every(({ path }) => path !== COMMERCE_SETTLEMENT_SUBJECT_COLLISION_VECTORS));
    }
    manifests.set(revision, manifest);

    const [artifact, fragment] = route.request_ref.split("#");
    assert.equal(artifact, COMMERCE_READ_DIGEST_VECTORS);
    const template = pointerValue(JSON.parse(read(artifact)), `#${fragment}`);
    assert.equal(readBindingKey(template), key);
    const digest = sha256Hex(canonicalBytes(digestInput));
    if (route === local) {
      assert.deepEqual(template.request, { ...localRequest, body: { settlement_id: settlementId } });
      assert.notEqual(digest, template.query_digest);
    } else {
      assert.deepEqual(template.request, listingRequest);
      assert.equal(digest, template.query_digest);
    }
    assert.deepEqual(cases.find((row) => row.route === route.id), {
      route: route.id,
      request,
      expected: {
        http_status: 200, query_digest: digest, ...identity,
        claim: { claim_id: identity.settlement_id, trade_id: identity.trade_id },
      },
    });
  }

  // Compatibility verification checks both replay input digests before they are used here.
  const { vectors } = manifests.get(RESALE_REVISION);
  assert.equal(vectors.find(({ name }) => name === "resale-read-transport").path, phases.replay_ref);
  const replay = JSON.parse(read(phases.replay_ref));
  assert.equal(vectors.find(({ name }) => name === "qualified-market-setup").path, replay.source);
  assert.equal(replay.setup.at(-1), "resale-market/market-pay");
  const steps = new Map(replay.bound_companion.map((step) => [step.id, step]));
  assert.equal(steps.size, replay.bound_companion.length);
  assert.equal(steps.get("bind").action, "resale_bind_settlement");
  assert.equal(steps.get("bind").body.listing_id, listingId);
  assert.equal(steps.get("bind").body.settlement_id, settlementId);
  assert.equal(steps.get("initiate").body.trade_id, listingId);
  assert.equal(steps.get("commit").body.movement_id, "move-read-1");
  assert.deepEqual(shared_view, { phase: "COMMITTED", gross: 8000, currency: "KRW", funds_executed: false });
  assert.equal(steps.get("initiate").body.gross, shared_view.gross);
  assert.equal(steps.get("commit").body.gross, shared_view.gross);
  assert.deepEqual(second_writes, [
    ["initiate", { trade_id: "trade-collision-2" }],
    ["authorize", {}],
    ["capture", {}],
    ["commit", { movement_id: "move-collision-2" }],
  ].map(([write_id, overrides]) => {
    const step = steps.get(write_id);
    const operationId = `collision-${write_id}`;
    assert.equal(step.action, `settlement_${write_id}`);
    assert.equal(step.error, undefined);
    assert.equal(step.body.settlement_id, settlementId);
    assert.notEqual(step.body.idempotency_key, operationId);
    return { write_id, operationId, body_overrides: { settlement_id: listingId, idempotency_key: operationId, ...overrides } };
  }));
  assert.equal(settlement_journal_entries, 8);
  assert.deepEqual(swaps, [
    { base: local.id, op: "replace", path: "/result/claim", value_from: { id: resale.id, path: "/body/claim" } },
    { base: resale.id, op: "replace", path: "/body/claim", value_from: { id: local.id, path: "/result/claim" } },
  ]);
});

test("settlement trade binding", () => {
  const { cases, ...header } = JSON.parse(read(COMMERCE_SETTLEMENT_TRADE_BINDING_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-settlement-trade-binding/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    routes_ref: `${COMMERCE_SETTLEMENT_READ_PHASE_VECTORS}#/routes`,
    setup_target: "booking-resale/accept-A",
    actor: "organizer-1",
  });

  const [phasePath, fragment] = header.routes_ref.split("#");
  const phases = JSON.parse(read(phasePath));
  assert.equal(phases.binding_index, header.binding_index);
  const routes = pointerValue(phases, `#${fragment}`);
  assert.deepEqual(routes.map(({ id }) => id), ["by-settlement-id", "by-listing-id"]);
  const query = "get_settlement";
  const { profiles, bindings } = JSON.parse(read(header.binding_index));
  const manifests = new Map();
  for (const [route, revision, path, subject, grant, semanticStatus] of [
    [routes[0], READ_MODEL_REVISION, "/x-kix-contract-only/local-call", "body.settlement_id", "none", "HOLD_SEMANTIC"],
    [routes[1], RESALE_REVISION, "/x-kix-contract-only/read/get_settlement", "listing_id", "local fixture resale reads only"],
  ]) {
    const key = readBindingKey(route);
    assert.equal(key, readBindingKey({ manifest_sha256: route.manifest_sha256, method: "POST", path, query }));
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    assert.equal(matches[0].request_subject, subject, key);
    assert.equal(matches[0].grants, grant, key);

    const matchingProfiles = profiles.filter(({ manifest_sha256 }) => manifest_sha256 === route.manifest_sha256);
    assert.equal(matchingProfiles.length, 1, key);
    const profile = matchingProfiles[0];
    assert.equal(profile.profile_revision, revision);
    assert.equal(profile.grants, grant);
    assert.equal(profile.semanticConsumerStatus, semanticStatus);
    const { manifest_path, integration_gate_input, profile_path } = profile;
    assert.equal(manifest_path, revision === RESALE_REVISION ? RESALE_MANIFEST : MANIFEST_PATH);
    assert.equal(integration_gate_input, revision === RESALE_REVISION ? LIVE_GATE_PATH : READ_MODEL_GATE_INPUT);
    assert.equal(profile_path, `sdk/compat/profiles/${revision}.profile.json`);
    const verdict = readVerifierVerdict(runVerifier(manifest_path, SEMANTIC, revision, integration_gate_input), 0, revision);
    assert.equal(verdict.ok, true);
    assert.equal(verdict.manifest_sha256, route.manifest_sha256);

    const manifest = parseStrict(read(manifest_path));
    const publishedProfile = parseStrict(read(profile_path));
    assert.equal(publishedProfile.grants, grant);
    for (const { vectors } of [manifest, publishedProfile]) {
      assert.ok(vectors.every(({ path }) => path !== COMMERCE_SETTLEMENT_TRADE_BINDING_VECTORS));
    }
    manifests.set(revision, manifest);
  }

  // The compatibility verifier checks the source digests before the replay is read.
  const { vectors } = manifests.get(RESALE_REVISION);
  assert.equal(vectors.find(({ name }) => name === "resale-read-transport").path, phases.replay_ref);
  const replay = JSON.parse(read(phases.replay_ref));
  const source = vectors.find(({ name }) => name === "qualified-market-setup");
  assert.equal(source.path, replay.source);
  assert.equal(source.path, COMMERCE_VECTORS);
  const writes = JSON.parse(read(source.path)).vectors;
  const steps = new Map(writes.map((step) => [step.id, step]));
  assert.equal(steps.size, writes.length);
  const { setup } = steps.get(header.setup_target);
  const bindId = "booking-resale/bind-resale";
  const commitId = "booking-resale/settle-resale-commit";
  const bindPosition = setup.indexOf(bindId);
  assert.ok(bindPosition >= 0 && bindPosition < setup.indexOf(commitId));
  for (const id of [...setup.slice(0, bindPosition + 1), commitId]) {
    assert.equal(steps.get(id).expected.kind, "accept", id);
  }

  const exception = { listing_id: "listing-A", settlement_id: "settle-resale", trade_id: "trade-resale-A" };
  const bind = steps.get(bindId).envelope;
  const initiate = steps.get("booking-resale/settle-resale-initiate").envelope;
  const commit = steps.get(commitId).envelope;
  assert.equal(bind.action, "resale_bind_settlement");
  assert.equal(bind.body.listing_id, exception.listing_id);
  assert.equal(bind.body.settlement_id, exception.settlement_id);
  assert.equal(initiate.body.settlement_id, exception.settlement_id);
  assert.equal(initiate.body.trade_id, exception.trade_id);
  assert.equal(commit.body.settlement_id, exception.settlement_id);
  assert.equal(steps.get("booking-resale/register-show").envelope.body.organizer_role, header.actor);

  const ok = { http_status: 200 };
  const refused = { http_status: 404, body: { error: "NOT_FOUND", rejected: true } };
  const listingOnly = { ...exception, listing_id: "listing-B" };
  assert.deepEqual(cases, [
    ["exact-exception", exception, ok],
    ["listing-only", listingOnly, refused],
    ["settlement-only", { ...exception, settlement_id: "settle-resale-B" }, refused],
    ["trade-only", { ...exception, trade_id: "trade-resale-B" }, refused],
    ["ordinary-equality", { ...listingOnly, trade_id: listingOnly.listing_id }, ok],
  ].map(([id, identifiers, byListing]) => ({
    id, ...identifiers, expected: { "by-listing-id": byListing, "by-settlement-id": ok },
  })));
});

test("cross-transport settlement watermarks", () => {
  const { routes, captures, cases, ...header } = JSON.parse(read(COMMERCE_CROSS_TRANSPORT_WATERMARKS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-cross-transport-watermarks/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
    checkpoint_ref: `${COMMERCE_SETTLEMENT_READ_PHASE_VECTORS}#/checkpoints/3`,
  });
  const [phasePath, phaseFragment] = header.checkpoint_ref.split("#");
  const phases = JSON.parse(read(phasePath));
  assert.equal(pointerValue(phases, `#${phaseFragment}`).id, "after-commit");
  assert.deepEqual(routes, phases.routes);
  const [local, resale] = routes;
  assert.deepEqual(captures.map(({ id }) => id), [local.id, resale.id]);
  assert.deepEqual(cases.map(({ route, path, minimum_watermark_from, expected }) => (
    [route, path, minimum_watermark_from, expected.http_status]
  )), [
    [resale.id, "/minimum_watermark", `${resale.id}#/accepted_through`, 200],
    [resale.id, "/minimum_watermark", `${local.id}#/accepted_through`, 400],
    [local.id, "/body/minimum_watermark", `${resale.id}#/accepted_through`, 400],
  ]);

  const index = JSON.parse(read(header.binding_index));
  assert.equal(index.pending_product_reads.length, 7);
  assert.ok(index.pending_product_reads.every(({ status }) => status === "NOT_BOUND"));
  const localRequest = {
    operationId: "query-digest-get_settlement", actor: "organizer", action: "get_settlement",
    body: { settlement_id: "settle-read-1" },
  };
  for (const [route, revision, requestRef, request, grant] of [
    [local, READ_MODEL_REVISION, `${COMMERCE_READ_DIGEST_VECTORS}#/vectors/6`, localRequest, "none"],
    [resale, RESALE_REVISION, `${COMMERCE_READ_DIGEST_VECTORS}#/vectors/7`,
      { actor: "organizer", listing_id: "list-1" }, "local fixture resale reads only"],
  ]) {
    const key = readBindingKey(route);
    const bindings = index.bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(bindings.length, 1, key);
    assert.equal(bindings[0].grants, grant, key);
    const profiles = index.profiles.filter(({ manifest_sha256 }) => manifest_sha256 === route.manifest_sha256);
    assert.equal(profiles.length, 1, key);
    const profile = profiles[0];
    assert.equal(profile.profile_revision, revision);
    assert.equal(profile.grants, grant);
    if (revision === READ_MODEL_REVISION) {
      assert.equal(profile.semanticConsumerStatus, "HOLD_SEMANTIC");
    }
    const manifestBytes = read(profile.manifest_path);
    assert.equal(sha256Hex(manifestBytes), route.manifest_sha256);
    const manifest = parseStrict(manifestBytes);
    const profileBytes = read(profile.profile_path);
    assert.equal(sha256Hex(profileBytes), manifest.profile_sha256);
    const publishedProfile = parseStrict(profileBytes);
    assert.equal(publishedProfile.grants, grant);
    for (const { vectors } of [manifest, publishedProfile]) {
      assert.ok(vectors.every(({ path }) => path !== COMMERCE_CROSS_TRANSPORT_WATERMARKS));
    }
    assert.equal(route.request_ref, requestRef);
    const [artifact, fragment] = route.request_ref.split("#");
    const vector = pointerValue(JSON.parse(read(artifact)), `#${fragment}`);
    assert.equal(readBindingKey(vector), key);
    assert.deepEqual(vector.request, request);
  }

  // The unittest suite installs the module's socket guard and runs its cleanups.
  const replay = spawnSync("python3", ["-B", "-c", `
import json
import unittest
from integration_gate.test_offline_limits import SettlementReadPhaseTests

case = SettlementReadPhaseTests('test_cross_transport_settlement_watermarks')
result = unittest.TestSuite([case]).run(unittest.TestResult())
if not result.wasSuccessful():
    raise AssertionError(result.errors + result.failures)
print(json.dumps(case.cross_transport_replay))
`], { cwd: ROOT, encoding: "utf8" });
  const { local_request, resale_watermark } = readVerifierVerdict(replay, 0, "cross-transport gate replay");
  assert.deepEqual(local_request, {
    ...localRequest, body: { ...localRequest.body, minimum_watermark: resale_watermark },
  });
  const calls = [];
  const client = createLocalCallClient({ transport: (envelope) => calls.push(envelope) });
  client.invoke(localRequest);
  assert.deepEqual(calls, [localRequest]);
  const refusal = cases.find(({ route }) => route === local.id);
  assert.equal(refusal.expected.sdk_code, "UNKNOWN_FIELD");
  assert.equal(rejectionCode(() => client.invoke(local_request)), refusal.expected.sdk_code);
  assert.deepEqual(calls, [localRequest]);
});

test("published open-listings page schema companion binding", () => {
  const { genuine, variants, ...header } = JSON.parse(read(COMMERCE_LISTING_PAGE_SCHEMA_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "list_open_listings";
  const path = "/x-kix-contract-only/read/list_open_listings";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-listing-page-schema/1",
    normative: false,
    profile_revision: RESALE_REVISION,
    binding_index: COMMERCE_READ_BINDINGS,
    manifest_sha256: digest,
    method: "POST",
    path,
    query,
    replay_ref: "reference/read_model/vectors/resale-read-transport.json",
    read_id: "market-empty-after-transfer",
  });

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const matchingProfiles = profiles.filter((row) => row.profile_revision === RESALE_REVISION);
  assert.equal(matchingProfiles.length, 1);
  const [profile] = matchingProfiles;
  const grant = "local fixture resale reads only";
  assert.equal(profile.grants, grant);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const result = runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input);
  const verdict = readVerifierVerdict(result, 0, RESALE_REVISION);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_LISTING_PAGE_SCHEMA_VECTORS));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, LIVE_GATE_PATH);
  assert.equal(gatePin.sha256, "47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc");
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const key = readBindingKey(header);
  const matches = bindings.filter((binding) => readBindingKey(binding) === key);
  assert.equal(matches.length, 1, key);
  const [binding] = matches;
  assert.equal(binding.grants, grant);
  const [artifact, pointer] = binding.response_ref.split("#");
  assert.equal(artifact, gatePin.path);
  const operation = openapi.paths[path][header.method.toLowerCase()];
  assert.equal(operation.operationId, query);
  assert.equal(pointerValue(openapi, `#${pointer}`), operation.responses["200"].content["application/json"].schema);

  const replayPin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  assert.equal(replayPin.path, header.replay_ref);
  const replayBytes = read(replayPin.path);
  assert.equal(sha256Hex(replayBytes), replayPin.sha256);
  const replay = JSON.parse(replayBytes);
  const setupPin = manifest.vectors.find(({ name }) => name === "qualified-market-setup");
  assert.equal(replay.source, setupPin.path);
  assert.equal(setupPin.path, COMMERCE_VECTORS);
  const setupBytes = read(setupPin.path);
  assert.equal(sha256Hex(setupBytes), setupPin.sha256);
  const steps = JSON.parse(setupBytes).vectors;
  const listStep = "resale-market/market-list";
  const transferStep = "resale-market/market-accept";
  assert.deepEqual(replay.setup.slice(-3), [listStep, "resale-market/market-hold", "resale-market/market-pay"]);
  assert.equal(replay.original_transfer, transferStep);
  for (const [id, action] of [[listStep, "resale_list_resale"], [transferStep, "resale_accept_resale"]]) {
    const rows = steps.filter((step) => step.id === id);
    assert.equal(rows.length, 1, id);
    assert.equal(rows[0].envelope.action, action);
    assert.equal(rows[0].expected.kind, "accept");
    assert.deepEqual(rows[0].setup, id === listStep ? replay.setup.slice(0, -3) : replay.setup);
  }
  const reads = replay.bound_reads.filter(({ id }) => id === header.read_id);
  assert.deepEqual(reads, [{
    id: header.read_id,
    query,
    request: { actor: "viewer" },
    expect: { "body.entries": [], "body.next_cursor": null, "body.truncated": false },
  }]);
  assert.deepEqual(genuine, [
    {
      id: "listed",
      after_step: listStep,
      expected_body: {
        entries: [{
          listing_id: "list-1", show_id: "show-1", amount: 8000, currency: "KRW",
          expires_ms: 1120000, expired: false, phase: "LISTED",
        }],
        next_cursor: null,
        truncated: false,
      },
    },
    {
      id: "transferred", after_step: transferStep,
      expected_body: { entries: [], next_cursor: null, truncated: false },
    },
  ]);
  assert.deepEqual(variants, [
    { id: "100-entries", base: "listed", op: "replace", path: "/body/entries", repeat: 100, expected_valid: true },
    { id: "101-entries", base: "listed", op: "replace", path: "/body/entries", repeat: 101, expected_valid: false },
    {
      id: "extra-seller-role", base: "listed", op: "add", path: "/body/entries/0/seller_role",
      value: "buyer-1", expected_valid: false,
    },
    { id: "missing-amount", base: "listed", op: "remove", path: "/body/entries/0/amount", expected_valid: false },
  ]);
});

function assertListingPageCompanionBinding(header, vectorPath, recordSchemaVersion) {
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const query = "list_open_listings";
  const path = "/x-kix-contract-only/read/list_open_listings";
  assert.deepEqual(header, {
    record_schema_version: recordSchemaVersion,
    normative: false,
    profile_revision: RESALE_REVISION,
    binding_index: COMMERCE_READ_BINDINGS,
    manifest_sha256: digest,
    method: "POST",
    path,
    query,
    setup_ref: `${COMMERCE_FIXTURES}/commerce_journey_conformance_v1.json`,
  });

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const matchingProfiles = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(matchingProfiles.length, 1);
  const [profile] = matchingProfiles;
  const grant = "local fixture resale reads only";
  assert.equal(profile.grants, grant);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const document of [manifest, publishedProfile]) {
    assert.ok(document.vectors.every(({ path }) => path !== vectorPath));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, LIVE_GATE_PATH);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  function assertRoute(path, query) {
    const key = readBindingKey({ ...header, path, query });
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    const [binding] = matches;
    assert.equal(binding.grants, grant);
    const operation = openapi.paths[path].post;
    assert.equal(operation.operationId, query);
    for (const [reference, schema] of [
      [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
      [binding.response_ref, operation.responses["200"].content["application/json"].schema],
    ]) {
      const [artifact, pointer] = reference.split("#");
      assert.equal(artifact, gatePin.path);
      assert.equal(pointerValue(openapi, `#${pointer}`), schema);
    }
  }
  assertRoute(path, query);

  const setupPins = manifest.vectors.filter(({ name }) => name === "pagination-setup");
  assert.equal(setupPins.length, 1);
  const [setupPin] = setupPins;
  assert.equal(setupPin.path, header.setup_ref);
  assert.equal(sha256Hex(read(setupPin.path)), setupPin.sha256);
  return { manifest, assertRoute };
}

test("published default listing page companion binding", () => {
  const { shows, listings, cases, ...header } = JSON.parse(read(COMMERCE_DEFAULT_LISTING_PAGE_VECTORS));
  assertListingPageCompanionBinding(header, COMMERCE_DEFAULT_LISTING_PAGE_VECTORS, "kix-commerce-default-listing-page/1");
  assert.deepEqual(shows, [{ show_id: "show-page-A", capacity: 11 }, { show_id: "show-page-B", capacity: 10 }]);
  const ids = Array.from({ length: 21 }, (_, i) => `page-${String(21 - i).padStart(2, "0")}`);
  assert.deepEqual(listings, ids.map((listing_id, i) => ({
    listing_id, show_id: shows[i % 2].show_id, slot: Math.floor(i / 2),
  })));
  const first20 = ids.slice(0, 20);
  const omitted = { actor: "viewer" };
  assert.deepEqual(cases, [
    {
      id: "default-at-20", after_listings: 20, request: omitted,
      expected_ids: first20, truncated: false, cursor_present: false,
    },
    {
      id: "default-at-21", after_listings: 21, request: omitted,
      expected_ids: first20, truncated: true, cursor_present: true,
    },
    {
      id: "limit-20-at-21", after_listings: 21, request: { ...omitted, limit: 20 },
      expected_ids: first20, truncated: true, cursor_present: true,
    },
    {
      id: "limit-21-at-21", after_listings: 21, request: { ...omitted, limit: 21 },
      expected_ids: ids, truncated: false, cursor_present: false,
    },
  ]);
});

test("published filtered listing pages companion binding", () => {
  const { shows, listings, writes, cases, control, ...header } = JSON.parse(read(COMMERCE_FILTERED_LISTING_PAGES_VECTORS));
  assertListingPageCompanionBinding(header, COMMERCE_FILTERED_LISTING_PAGES_VECTORS, "kix-commerce-filtered-listing-pages/1");

  const showId = "show-filtered-page";
  assert.deepEqual(shows, [{ show_id: showId, capacity: 5 }]);
  const ids = ["f-05", "f-04", "f-03", "f-02", "f-01"];
  assert.deepEqual(listings, ids.map((listing_id, slot) => ({ listing_id, show_id: showId, slot })));
  assert.deepEqual(writes, [
    {
      action: "resale_hold_buy",
      body: {
        listing_id: "f-05", buyer_role: "buyer-B",
        hold_id: "filtered-page-hold-f-05", idempotency_key: "filtered-page-hold-buy-f-05",
      },
      expected_phase: "BUY_HELD",
    },
    {
      action: "resale_cancel_listing",
      body: { listing_id: "f-03", seller_role: "holder-f-03", idempotency_key: "filtered-page-cancel-listing-f-03" },
      expected_phase: "CANCELLED",
    },
  ]);
  const request = { actor: "viewer", limit: 2 };
  assert.deepEqual(cases, [
    {
      id: "page-one", request,
      expected_ids: ["f-04", "f-02"], truncated: true, cursor_present: true,
    },
    {
      id: "page-two", request, cursor_from: { id: "page-one", path: "/body/next_cursor" },
      expected_ids: ["f-01"], truncated: false, cursor_present: false,
    },
  ]);
  assert.deepEqual(control, { id: "slice-before-filter", base: "page-one", expected_ids: ["f-04"] });
});

test("published listing page watermarks companion binding", () => {
  const { shows, listings, request, settlement_write: write, captures, cases, control, ...header } =
    JSON.parse(read(COMMERCE_LISTING_PAGE_WATERMARK_VECTORS));
  const { manifest, assertRoute } = assertListingPageCompanionBinding(
    header, COMMERCE_LISTING_PAGE_WATERMARK_VECTORS, "kix-commerce-listing-page-watermarks/1",
  );
  const show_id = "show-watermarks";
  assert.deepEqual(shows, [{ show_id, capacity: 2 }]);
  assert.deepEqual(listings, ["wm-02", "wm-01"].map((listing_id, slot) => ({ listing_id, show_id, slot })));
  assert.deepEqual(request, { actor: "viewer", limit: 2 });

  const pins = manifest.vectors.filter(({ name }) => name === "resale-read-transport");
  assert.equal(pins.length, 1);
  const [pin] = pins;
  assert.equal(pin.path, "reference/read_model/vectors/resale-read-transport.json");
  const bytes = read(pin.path);
  assert.equal(sha256Hex(bytes), pin.sha256);
  const fixture = JSON.parse(bytes);
  assert.deepEqual(write, {
    action: "settlement_initiate",
    identity_ref: pin.path + "#/deadline_recovery/unbound_settlement",
    body_ref: pin.path + "#/bound_companion/0/body",
    path: "/x-kix-contract-only/read/get_operation_recovery",
  });
  const { subject } = fixture.deadline_recovery.unbound_settlement;
  assert.equal(subject.action, write.action);
  assert.equal(fixture.bound_companion[0].body[subject.field], subject.id);
  assertRoute(write.path, "get_operation_recovery");

  const { query } = header;
  assert.deepEqual(captures, [
    { id: "a-earlier", gate: "a", after_step: "wm-02", query },
    { id: "a-current", gate: "a", after_step: "wm-01", query },
    { id: "b-current", gate: "b", after_step: "wm-01", query },
    { id: "a-settlement", gate: "a", after_step: write.action, query: "get_operation_recovery" },
  ]);
  const current = "a-current#/accepted_through";
  const success = { http_status: 200, body_from: "a-current#/body", accepted_through_from: current };
  const refusal = { http_status: 422, body: { error: "READ_WATERMARK_UNMET", rejected: true } };
  assert.deepEqual(cases, [
    { id: "omitted", expected: success },
    { id: "equal", minimum_watermark_from: current, expected: success },
    { id: "earlier", minimum_watermark_from: "a-earlier#/accepted_through", expected: success },
    { id: "foreign-source", minimum_watermark_from: "a-settlement#/accepted_through", expected: refusal },
    { id: "foreign-generation", minimum_watermark_from: "b-current#/accepted_through", expected: refusal },
  ]);
  assert.deepEqual(control, { case: "foreign-generation", replace_expected_from: "equal" });
});

test("published resale point watermarks companion binding", () => {
  const { routes, captures, cases, ...header } = JSON.parse(read(COMMERCE_RESALE_POINT_WATERMARK_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-resale-point-watermarks/1",
    normative: false,
    profile_revision: RESALE_REVISION,
    binding_index: COMMERCE_READ_BINDINGS,
    manifest_sha256: digest,
    method: "POST",
    replay_ref: "reference/read_model/vectors/resale-read-transport.json",
  });

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const matchingProfiles = profiles.filter((row) => row.profile_revision === header.profile_revision);
  assert.equal(matchingProfiles.length, 1);
  const [profile] = matchingProfiles;
  const grant = "local fixture resale reads only";
  assert.equal(profile.grants, grant);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const result = runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input);
  const verdict = readVerifierVerdict(result, 0, RESALE_REVISION);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifest = parseStrict(read(profile.manifest_path));
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_RESALE_POINT_WATERMARK_VECTORS));
  }
  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const replayPin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  const setupPin = manifest.vectors.find(({ name }) => name === "qualified-market-setup");
  assert.equal(replayPin.path, header.replay_ref);
  const replayBytes = read(replayPin.path);
  assert.equal(sha256Hex(replayBytes), replayPin.sha256);
  const replay = JSON.parse(replayBytes);
  assert.equal(replay.source, setupPin.path);
  assert.equal(sha256Hex(read(setupPin.path)), setupPin.sha256);

  assert.deepEqual(routes, [
    ["get_listing", "holder-listing", "resale"],
    ["get_right", "right-holder", "resale"],
    ["get_presentation", "presentation-current", "resale"],
    ["get_settlement", "settlement-organizer", "settlement"],
  ].map(([query, read_id, source]) => ({ query, path: `/x-kix-contract-only/read/${query}`, read_id, source })));
  const bindingKeys = new Set();
  for (const { path, query, read_id } of routes) {
    const key = readBindingKey({ manifest_sha256: digest, method: header.method, path, query });
    bindingKeys.add(key);
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    const [binding] = matches;
    assert.equal(binding.grants, grant, key);
    const operation = openapi.paths[path][header.method.toLowerCase()];
    assert.equal(operation.operationId, query, key);
    for (const [ref, schema] of [
      [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
      [binding.response_ref, operation.responses["200"].content["application/json"].schema],
    ]) {
      const [artifact, pointer] = ref.split("#");
      assert.equal(artifact, gatePin.path, key);
      assert.equal(pointerValue(openapi, `#${pointer}`), schema, key);
    }
    assert.equal(replay.bound_reads.find(({ id }) => id === read_id).query, query, key);
  }
  assert.equal(bindingKeys.size, 4);

  const captureIds = new Set();
  const checkpointIds = new Map();
  for (const capture of captures) {
    const { id, gate, after_step, read_id } = capture;
    assert.deepEqual(capture, { id, gate, after_step, read_id });
    assert.match(id, /^[a-z0-9-]+$/u);
    captureIds.add(id);
    checkpointIds.set(JSON.stringify([gate, after_step, read_id]), id);
    const steps = replay.bound_companion.filter((step) => step.id === after_step);
    assert.equal(steps.length, 1, after_step);
    assert.equal(steps[0].error, undefined, after_step);
    const fixtureReads = replay.bound_reads.filter((row) => row.id === read_id);
    assert.equal(fixtureReads.length, 1, read_id);
    assert.equal(fixtureReads[0].status ?? 200, 200, read_id);
    assert.equal(fixtureReads[0].watermark, undefined, read_id);
    assert.equal(fixtureReads[0].request.minimum_watermark, undefined, read_id);
  }
  assert.equal(captures.length, 10);
  assert.equal(captureIds.size, captures.length);
  assert.equal(checkpointIds.size, captures.length);
  function captureRef(gate, step, readId, pointer) {
    const key = JSON.stringify([gate, step, readId]);
    assert.ok(checkpointIds.has(key), key);
    return `${checkpointIds.get(key)}#${pointer}`;
  }

  const watermark = "/accepted_through";
  const refusal = { http_status: 422, body: { error: "READ_WATERMARK_UNMET", rejected: true } };
  assert.deepEqual(cases, routes.flatMap(({ query, read_id, source }) => {
    const earlier = source === "resale" ? "seller-listing" : "settlement-organizer";
    const otherSource = source === "resale" ? "settlement-organizer" : "holder-listing";
    const success = { http_status: 200, body_from: captureRef("a", "accept", read_id, "/body") };
    return [
      ["current", captureRef("a", "accept", read_id, watermark), success],
      ["earlier", captureRef("a", "bind", earlier, watermark), success],
      ["other-source", captureRef("a", "accept", otherSource, watermark), refusal],
      ["other-gate", captureRef("b", "accept", read_id, watermark), refusal],
    ].map(([kind, minimum_watermark_from, expected]) => ({ query, kind, minimum_watermark_from, expected }));
  }));
});

test("published valid cut semantics", () => {
  const vectorPath = COMMERCE_VALID_CUT_SEMANTICS_VECTORS;
  const { routes, write, captures, cases, negative_controls, ...header } = JSON.parse(read(vectorPath));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const grant = "local fixture resale reads only";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-valid-cut-semantics/1",
    normative: false,
    profile_revision: RESALE_REVISION,
    binding_index: COMMERCE_READ_BINDINGS,
    manifest_sha256: digest,
    method: "POST",
    replay_ref: "reference/read_model/vectors/resale-read-transport.json",
  });

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1);
  const [profile] = profileMatches;
  assert.equal(profile.grants, grant);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== vectorPath));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const replayPin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  const setupPin = manifest.vectors.find(({ name }) => name === "qualified-market-setup");
  assert.equal(replayPin.path, header.replay_ref);
  const replayBytes = read(replayPin.path);
  assert.equal(sha256Hex(replayBytes), replayPin.sha256);
  const replay = JSON.parse(replayBytes);
  assert.equal(replay.source, setupPin.path);
  assert.equal(sha256Hex(read(setupPin.path)), setupPin.sha256);

  for (const { path, query } of routes) {
    const key = readBindingKey({ manifest_sha256: digest, method: header.method, path, query });
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    const [binding] = matches;
    assert.equal(binding.grants, grant, key);
    const operation = openapi.paths[path][header.method.toLowerCase()];
    assert.equal(operation.operationId, query, key);
    for (const [ref, schema] of [
      [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
      [binding.response_ref, operation.responses["200"].content["application/json"].schema],
    ]) {
      const [artifact, pointer] = ref.split("#");
      assert.equal(artifact, gatePin.path, key);
      assert.equal(pointerValue(openapi, `#${pointer}`), schema, key);
    }
  }

  const point = "get_settlement";
  const recovery = "get_operation_recovery";
  const organizer = replay.bound_reads.find(({ id }) => id === "settlement-organizer");
  assert.equal(organizer.query, point);
  assert.deepEqual(organizer.request, { actor: "organizer", listing_id: "list-1" });
  const steps = replay.bound_companion;
  const bind = steps.findIndex(({ id }) => id === "bind");
  assert.deepEqual(steps.slice(bind, bind + 5).map(({ id }) => id),
    ["bind", "conflicting-bind", "before-commit", "commit", "accept"]);
  const commit = steps[bind + 3];
  assert.equal(commit.action, "settlement_commit");
  assert.equal(commit.body.settlement_id, "settle-read-1");
  assert.equal(commit.body.movement_id, "move-read-1");
  assert.equal(replay.recovery.actor, "commerce-journey-fixture");
  assert.deepEqual(write, {
    step_id: commit.id, actor: replay.recovery.actor, operation_id: "bound-commit", trace_id: "bound-commit-trace",
  });
  assert.deepEqual(routes, [
    { query: point, path: `/x-kix-contract-only/read/${point}`, watermark_at: "/minimum_watermark" },
    {
      query: recovery, path: `/x-kix-contract-only/read/${recovery}`, watermark_at: "/through",
      subject: { action: commit.action, field: "settlement_id", id: commit.body.settlement_id },
    },
  ]);
  const capture = (id, after_step, journal_entries, fields) => ({
    id, after_step, read_id: organizer.id, watermark_ref: "#/accepted_through",
    expected_watermark: { source: "settlement", journal_entries },
    expected: { http_status: 200, ...fields },
  });
  assert.deepEqual(captures, [
    capture("early", "bind", 3, { phase: "CAPTURED" }),
    capture("covering", commit.id, 4, { phase: "COMMITTED", commit_movement_id: commit.body.movement_id }),
  ]);
  const lookups = (cut, expected) => ["operation", "trace"].map((identity) => ({
    id: `${cut}-${identity}`, query: recovery, selector: `${identity}_id`,
    through_from: `${cut}#/accepted_through`, expected: { http_status: 200, ...expected },
  }));
  assert.deepEqual(cases, [
    {
      id: "current", query: point, minimum_watermark_from: "early#/accepted_through",
      expected: { http_status: 200, body_from: "covering#/body" },
    },
    ...lookups("early", { body: { status: "UNKNOWN", retry_granted: false } }),
    ...lookups("covering", {
      body: { status: "ACCEPTED", retry_granted: false }, receipt_from: write.operation_id,
    }),
  ]);
  assert.deepEqual(negative_controls, [
    { case: "current", substitute_body_from: "early#/body" },
    { case: "early-operation", substitute_body_from: "covering-operation#/body" },
    { case: "early-trace", substitute_body_from: "covering-trace#/body" },
  ]);
});

test("published watermark refusal pair", () => {
  const { routes, capture, variants, cases, ...header } = JSON.parse(read(COMMERCE_WATERMARK_REFUSAL_PAIR_VECTORS));
  const digest = "a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe";
  const grant = "local fixture resale reads only";
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-watermark-refusal-pair/1",
    normative: false,
    profile_revision: RESALE_REVISION,
    binding_index: COMMERCE_READ_BINDINGS,
    manifest_sha256: digest,
    method: "POST",
    replay_ref: "reference/read_model/vectors/resale-read-transport.json",
  });

  const { bindings, profiles } = JSON.parse(read(header.binding_index));
  const profileMatches = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(profileMatches.length, 1);
  const [profile] = profileMatches;
  assert.equal(profile.grants, grant);
  assert.equal(profile.manifest_path, RESALE_MANIFEST);
  assert.equal(profile.manifest_sha256, digest);
  assert.equal(profile.profile_path, `sdk/compat/profiles/${RESALE_REVISION}.profile.json`);
  assert.equal(profile.integration_gate_input, LIVE_GATE_PATH);
  const verdict = readVerifierVerdict(
    runVerifier(profile.manifest_path, SEMANTIC, RESALE_REVISION, profile.integration_gate_input),
    0, RESALE_REVISION,
  );
  assert.equal(verdict.ok, true);
  assert.equal(verdict.manifest_sha256, digest);

  const manifestBytes = read(profile.manifest_path);
  assert.equal(sha256Hex(manifestBytes), digest);
  const manifest = parseStrict(manifestBytes);
  const publishedProfile = parseStrict(read(profile.profile_path));
  assert.equal(publishedProfile.grants, grant);
  for (const { vectors } of [manifest, publishedProfile]) {
    assert.ok(vectors.every(({ path }) => path !== COMMERCE_WATERMARK_REFUSAL_PAIR_VECTORS));
  }

  const gatePin = manifest.contract.integration_gate;
  assert.equal(gatePin.path, profile.integration_gate_input);
  const gateBytes = read(gatePin.path);
  assert.equal(sha256Hex(gateBytes), gatePin.sha256);
  const openapi = JSON.parse(gateBytes);
  const replayPin = manifest.vectors.find(({ name }) => name === "resale-read-transport");
  const setupPin = manifest.vectors.find(({ name }) => name === "qualified-market-setup");
  assert.equal(replayPin.path, header.replay_ref);
  const replayBytes = read(replayPin.path);
  assert.equal(sha256Hex(replayBytes), replayPin.sha256);
  const replay = JSON.parse(replayBytes);
  assert.equal(replay.source, setupPin.path);
  assert.equal(sha256Hex(read(setupPin.path)), setupPin.sha256);

  for (const { path, query } of routes) {
    const key = readBindingKey({ manifest_sha256: digest, method: header.method, path, query });
    const matches = bindings.filter((binding) => readBindingKey(binding) === key);
    assert.equal(matches.length, 1, key);
    const [binding] = matches;
    assert.equal(binding.grants, grant, key);
    const operation = openapi.paths[path][header.method.toLowerCase()];
    assert.equal(operation.operationId, query, key);
    for (const [ref, schema] of [
      [binding.request_schema_ref, operation.requestBody.content["application/json"].schema],
      [binding.response_ref, operation.responses["200"].content["application/json"].schema],
    ]) {
      const [artifact, pointer] = ref.split("#");
      assert.equal(artifact, gatePin.path, key);
      assert.equal(pointerValue(openapi, `#${pointer}`), schema, key);
    }
  }

  const point = "get_settlement";
  const recovery = "get_operation_recovery";
  assert.deepEqual(capture, {
    after_step: "commit",
    read_id: "settlement-organizer",
    watermark_ref: "#/accepted_through",
    expected_watermark: { source: "settlement", journal_entries: 4 },
  });
  const capturedRead = replay.bound_reads.find(({ id }) => id === capture.read_id);
  assert.equal(capturedRead.query, point);
  assert.deepEqual(capturedRead.request, { actor: "organizer", listing_id: "list-1" });
  const commit = replay.bound_companion.find(({ id }) => id === capture.after_step);
  assert.equal(replay.recovery.actor, "commerce-journey-fixture");
  assert.equal(commit.action, "settlement_commit");
  assert.equal(commit.body.settlement_id, "settle-read-1");
  const operationId = `bound-${commit.id}`;
  assert.deepEqual(routes, [
    { query: point, path: `/x-kix-contract-only/read/${point}`, watermark_at: "/minimum_watermark" },
    {
      query: recovery,
      path: `/x-kix-contract-only/read/${recovery}`,
      watermark_at: "/through",
      request: {
        actor: replay.recovery.actor,
        operation_id: operationId,
        subject: { action: commit.action, field: "settlement_id", id: commit.body.settlement_id },
      },
    },
  ]);
  assert.deepEqual(variants, [
    { id: "genuine", token_change: "unchanged" },
    { id: "altered", token_change: "replace-first-hex-digit" },
    { id: "truncated", token_change: "remove-last-character" },
  ]);
  const invalid = { error: "READ_REQUEST_INVALID", rejected: true };
  assert.deepEqual(cases, [
    ["genuine", point, 200, { body_from: "#/body" }],
    ["genuine", recovery, 200, { body: { status: "ACCEPTED", retry_granted: false }, receipt_from: operationId }],
    ["altered", point, 422, { body: { error: "READ_WATERMARK_UNMET", rejected: true } }],
    ["altered", recovery, 200, { body: { status: "UNKNOWN", retry_granted: false } }],
    ["truncated", point, 400, { body: invalid }],
    ["truncated", recovery, 400, { body: invalid }],
  ].map(([variant, query, http_status, expectation]) => ({ variant, query, expected: { http_status, ...expectation } })));
});

function readQueryDigestBytes({ query, request }, isLocal) {
  if (isLocal) {
    assert.equal(request.action, query);
    return canonicalBytes({ action: request.action, body: request.body });
  }
  return canonicalBytes({ query, input: request });
}

function checkReadQueryDigest(vector, isLocal) {
  const key = readBindingKey(vector);
  const bytes = readQueryDigestBytes(vector, isLocal);
  assert.equal(Buffer.from(bytes).toString("hex"), vector.hash_input_utf8_hex, `hash input mismatch: ${key}`);
  assert.equal(sha256Hex(bytes), vector.query_digest, `query digest mismatch: ${key}`);
}

test("paired read query digests", () => {
  const { vectors, ...header } = JSON.parse(read(COMMERCE_READ_DIGEST_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-read-query-digests/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
  });

  const { bindings, profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const queries = ["get_listing", "get_right", "get_presentation", "get_settlement"];
  const transports = [READ_MODEL_REVISION, RESALE_REVISION].map((revision) => {
    const matches = profiles.filter((profile) => profile.profile_revision === revision);
    assert.equal(matches.length, 1, revision);
    const profile = matches[0];
    const manifest = JSON.parse(read(profile.manifest_path));
    assert.ok(manifest.vectors.every(({ path }) => path !== COMMERCE_READ_DIGEST_VECTORS), revision);
    return profile.manifest_sha256;
  });
  const pairs = queries.map((query) => transports.map((digest) => {
    const matches = bindings.filter((row) => row.query === query && row.manifest_sha256 === digest);
    assert.equal(matches.length, 1, `${query} under ${digest}`);
    return readBindingKey(matches[0]);
  }));
  const byKey = new Map(vectors.map((vector) => [readBindingKey(vector), vector]));
  assert.equal(byKey.size, vectors.length, "duplicate digest vector key");
  assert.deepEqual(new Set(byKey.keys()), new Set(pairs.flat()));

  for (const [localKey, resaleKey] of pairs) {
    const local = byKey.get(localKey);
    const resale = byKey.get(resaleKey);
    for (const [vector, other, isLocal] of [[local, resale, true], [resale, local, false]]) {
      checkReadQueryDigest(vector, isLocal);
      assert.throws(() => checkReadQueryDigest({ ...vector, query_digest: other.query_digest }, isLocal), {
        code: "ERR_ASSERTION",
        message: /^query digest mismatch:/,
        actual: vector.query_digest,
        expected: other.query_digest,
      });
    }
  }
});

test("crossed read envelopes", () => {
  const { cases, ...header } = JSON.parse(read(COMMERCE_CROSSED_READ_ENVELOPE_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-crossed-read-envelopes/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
  });

  const { bindings, profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const digests = new Set();
  for (const revision of [READ_MODEL_REVISION, RESALE_REVISION]) {
    const profile = profiles.find(({ profile_revision }) => profile_revision === revision);
    assert.ok(profile, revision);
    digests.add(profile.manifest_sha256);
    for (const path of [profile.manifest_path, profile.profile_path]) {
      const { vectors } = JSON.parse(read(path));
      assert.ok(vectors.every((vector) => vector.path !== COMMERCE_CROSSED_READ_ENVELOPE_VECTORS), path);
    }
  }

  const sourceRecord = JSON.parse(read(COMMERCE_READ_DIGEST_VECTORS));
  assert.equal(sourceRecord.vectors.length, 8);
  assert.equal(new Set(sourceRecord.vectors.map(readBindingKey)).size, 8);
  const destinations = new Map();
  for (const [i, source] of sourceRecord.vectors.entries()) {
    const routes = bindings.filter((binding) => binding.query === source.query && digests.has(binding.manifest_sha256));
    const keys = new Set(routes.map(readBindingKey));
    assert.equal(keys.size, 2, source.query);
    assert.ok(keys.has(readBindingKey(source)), source.query);
    destinations.set(`${COMMERCE_READ_DIGEST_VECTORS}#/vectors/${i}`, keys);
  }
  for (const row of cases) {
    const key = readBindingKey(row);
    assert.ok(destinations.get(row.request_ref)?.delete(key), `${row.request_ref} to ${key}`);
  }

  const forwarded = [];
  const client = createLocalCallClient({ transport: (envelope) => forwarded.push(envelope) });
  const localPath = "/x-kix-contract-only/local-call";
  for (const [ref, remaining] of destinations) {
    assert.equal(remaining.size, 0, ref);
    const { path, request } = pointerValue(sourceRecord, ref.slice(COMMERCE_READ_DIGEST_VECTORS.length));
    const before = forwarded.length;
    if (path === localPath) {
      client.invoke(request);
      assert.deepEqual(forwarded.slice(before), [request], ref);
    } else {
      assert.equal(rejectionCode(() => client.invoke(request)), "ENVELOPE_EXTRA", ref);
      assert.equal(forwarded.length, before, ref);
    }
  }
});

test("unicode presentation read digests", () => {
  const { vectors, ...header } = JSON.parse(read(COMMERCE_UNICODE_READ_DIGEST_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-unicode-read-digests/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
  });

  const { bindings, profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const paired = JSON.parse(read(COMMERCE_READ_DIGEST_VECTORS)).vectors;
  const query = "get_presentation";
  const labels = { current: "buyer-2", "hangul-nfc": "\uAC00", "hangul-nfd": "\u1100\u1161" };
  const transports = [
    [READ_MODEL_REVISION, "/x-kix-contract-only/local-call", true],
    [RESALE_REVISION, `/x-kix-contract-only/read/${query}`, false],
  ];
  assert.equal(vectors.length, transports.length * Object.keys(labels).length);

  for (const [revision, path, isLocal] of transports) {
    const matchingProfiles = profiles.filter((profile) => profile.profile_revision === revision);
    assert.equal(matchingProfiles.length, 1, revision);
    const { manifest_path, manifest_sha256 } = matchingProfiles[0];
    const manifestBytes = read(manifest_path);
    assert.equal(sha256Hex(manifestBytes), manifest_sha256, revision);
    const manifest = JSON.parse(manifestBytes);
    assert.ok(manifest.vectors.every(({ path }) => path !== COMMERCE_UNICODE_READ_DIGEST_VECTORS), revision);

    const key = readBindingKey({ manifest_sha256, method: "POST", path, query });
    assert.equal(bindings.filter((row) => readBindingKey(row) === key).length, 1, key);
    const controls = paired.filter((row) => readBindingKey(row) === key);
    assert.equal(controls.length, 1, key);
    const [control] = controls;
    const cases = vectors.filter((row) => readBindingKey(row) === key);
    assert.deepEqual(cases.map(({ case_id }) => case_id).sort(), Object.keys(labels).sort(), key);

    const presentation = (request) => isLocal ? request.body : request;
    for (const vector of cases) {
      const { case_id, expected, ...digestVector } = vector;
      const request = structuredClone(control.request);
      presentation(request).holder_role = labels[case_id];
      assert.deepEqual(vector.request, request, `${key} ${case_id}`);
      assert.deepEqual(expected, { matches_current_right: case_id === "current" });
      if (case_id === "current") {
        assert.deepEqual(digestVector, control, key);
      }
      checkReadQueryDigest(vector, isLocal);
    }

    const nfc = cases.find(({ case_id }) => case_id === "hangul-nfc");
    const nfd = cases.find(({ case_id }) => case_id === "hangul-nfd");
    assert.equal(presentation(nfd.request).holder_role.normalize("NFC"), presentation(nfc.request).holder_role);
    assert.notEqual(nfc.query_digest, nfd.query_digest, key);

    for (const vector of [nfc, nfd]) {
      const request = structuredClone(vector.request);
      const body = presentation(request);
      body.holder_role = body.holder_role.normalize("NFC");
      const digest = sha256Hex(readQueryDigestBytes({ ...vector, request }, isLocal));
      assert.equal(digest, nfc.query_digest, key);
    }
    assert.throws(() => checkReadQueryDigest({ ...nfd, query_digest: nfc.query_digest }, isLocal), {
      code: "ERR_ASSERTION",
      message: /^query digest mismatch:/,
      actual: nfd.query_digest,
      expected: nfc.query_digest,
    });
  }
});

test("paired read refusals by transport", () => {
  const { vectors, ...header } = JSON.parse(read(COMMERCE_READ_REFUSAL_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-read-refusals-by-transport/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
  });

  const { bindings, profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const subjectKinds = {
    get_listing: "listing", get_right: "right", get_presentation: "right", get_settlement: "listing",
  };
  const readProfiles = [READ_MODEL_REVISION, RESALE_REVISION].map((revision) => {
    const profile = profiles.find(({ profile_revision }) => profile_revision === revision);
    assert.ok(profile, revision);
    const manifest = JSON.parse(read(profile.manifest_path));
    assert.ok(manifest.vectors.every(({ path }) => path !== COMMERCE_READ_REFUSAL_VECTORS), revision);
    return profile;
  });
  const expectedBindings = readProfiles.flatMap(({ manifest_sha256, profile_revision }) =>
    Object.keys(subjectKinds).map((query) => {
      const matches = bindings.filter((row) => row.manifest_sha256 === manifest_sha256 && row.query === query);
      assert.equal(matches.length, 1, `${profile_revision} ${query}`);
      return matches[0];
    }));
  const bindingsByKey = new Map(expectedBindings.map((binding) => [readBindingKey(binding), binding]));
  const actualKeys = new Set(vectors.map(readBindingKey));
  assert.equal(actualKeys.size, vectors.length, "duplicate refusal vector key");
  assert.equal(vectors.length, 8);
  assert.deepEqual(actualKeys, new Set(bindingsByKey.keys()));

  const localDigest = readProfiles[0].manifest_sha256;
  const operationIds = new Set();
  for (const vector of vectors) {
    const key = readBindingKey(vector);
    const { query, request_subject } = bindingsByKey.get(key);
    const isLocal = vector.manifest_sha256 === localDigest;
    const { request } = vector;
    const subject = isLocal ? request.body : request;
    const kind = query === "get_settlement" && isLocal ? "settlement" : subjectKinds[query];
    const field = `${kind}_id`;
    assert.equal(request_subject, isLocal ? `body.${field}` : field, key);
    assert.equal(subject[field], `missing-${kind}`, key);
    assert.equal(request.actor, query === "get_settlement" ? "organizer" : "buyer-2", key);
    if (query === "get_presentation") {
      assert.equal(subject.version, 2, key);
      assert.equal(subject.holder_role, "buyer-2", key);
    }
    if (isLocal) {
      assert.equal(request.action, query, key);
      assert.ok(!operationIds.has(request.operationId), key);
      operationIds.add(request.operationId);
    }
  }
  const handoff = read("docs/status/COMMERCE_RESALE_READ_TRANSPORT.md").toString("utf8");
  assert.ok(handoff.includes(`](../../${COMMERCE_READ_REFUSAL_VECTORS})`));
});

test("published read readiness refusals by transport", () => {
  const { vectors, ...header } = JSON.parse(read(COMMERCE_READ_READINESS_VECTORS));
  assert.deepEqual(header, {
    record_schema_version: "kix-commerce-read-readiness-refusals/1",
    normative: false,
    binding_index: COMMERCE_READ_BINDINGS,
  });

  const { bindings, profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const bindingsByKey = new Map(bindings.map((binding) => [readBindingKey(binding), binding]));
  const keys = new Set(vectors.map(readBindingKey));
  assert.equal(keys.size, vectors.length, "duplicate readiness refusal key");
  assert.equal(vectors.length, 16);
  assert.deepEqual(keys, new Set(bindingsByKey.keys()));

  for (const [revision, count, grant, semanticStatus] of [
    [READ_MODEL_REVISION, 10, "none", "HOLD_SEMANTIC"],
    [RESALE_REVISION, 6, "local fixture resale reads only", undefined],
  ]) {
    const profile = profiles.find(({ profile_revision }) => profile_revision === revision);
    assert.ok(profile, revision);
    const manifest = read(profile.manifest_path);
    const publishedProfile = parseStrict(read(profile.profile_path));
    assert.equal(sha256Hex(manifest), profile.manifest_sha256, revision);
    assert.equal(publishedProfile.grants, grant, revision);
    assert.equal(profile.grants, grant, revision);
    assert.equal(profile.semanticConsumerStatus, semanticStatus, revision);
    for (const record of [parseStrict(manifest), publishedProfile]) {
      assert.ok(record.vectors.every(({ path }) => path !== COMMERCE_READ_READINESS_VECTORS), revision);
    }
    const rows = vectors.filter(({ manifest_sha256 }) => manifest_sha256 === profile.manifest_sha256);
    assert.equal(rows.length, count, revision);
    assert.equal(new Set(rows.map(({ query }) => query)).size, count, revision);
    for (const row of rows) {
      assert.equal(row.grants, grant, readBindingKey(row));
      assert.equal(row.semanticConsumerStatus, semanticStatus, readBindingKey(row));
    }
  }

  const digestVectors = JSON.parse(read(COMMERCE_READ_DIGEST_VECTORS)).vectors;
  const queryCounts = new Map();
  for (const row of vectors) {
    const key = readBindingKey(row);
    assert.equal(row.grants, bindingsByKey.get(key).grants, key);
    assert.deepEqual(row.expected, {
      http_status: 422,
      body: { error: "READINESS_FSM_REFUSED", rejected: true },
    }, key);
    queryCounts.set(row.query, (queryCounts.get(row.query) ?? 0) + 1);
    if (row.query === "get_listing") {
      const control = digestVectors.find((vector) => readBindingKey(vector) === key);
      assert.ok(control, key);
      assert.deepEqual(row.request, control.request, key);
    }
  }
  assert.equal(queryCounts.size, 12);
  assert.deepEqual(new Map([...queryCounts].filter(([, count]) => count > 1)), new Map([
    ["get_listing", 2], ["get_right", 2], ["get_presentation", 2], ["get_settlement", 2],
  ]));
  const handoff = read("docs/status/COMMERCE_RESALE_READ_TRANSPORT.md").toString("utf8");
  assert.ok(handoff.includes(`](../../${COMMERCE_READ_READINESS_VECTORS})`));
});

const BOOTSTRAP_MANIFEST_SHA256 = "eec1750532d319ea06d8ae61bafa77316067088a84a9b70d20a1f6966dfba1e0";
const COMMERCE_MANIFEST_SHA256 = "76ea72c6249ec0f90cb426dfbb8efda8308610f79c4f0ac6ff0a2445cab59a4f";

test("vendored producer manifests return one verdict without changing files", () => {
  const { profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const [localRead, resaleRead] = [
    [READ_MODEL_REVISION, "mixed-input"],
    [RESALE_REVISION, "resale-read-transport"],
  ].map(([revision, missing]) => {
    const matches = profiles.filter((profile) => profile.profile_revision === revision);
    assert.equal(matches.length, 1, `${revision}: expected one transport index row`);
    const pin = matches[0];
    return {
      revision,
      missing,
      kind: SEMANTIC,
      digest: pin.manifest_sha256,
      manifestPath: pin.manifest_path,
      profilePath: pin.profile_path,
      gateInput: pin.integration_gate_input,
    };
  });

  for (const {
    revision, kind, digest, manifestPath, profilePath, missing, gateInput, swappedGateInput, otherReadRevision,
  } of [
    {
      revision: "bootstrap-2",
      kind: "BOOTSTRAP",
      digest: BOOTSTRAP_MANIFEST_SHA256,
      manifestPath: HISTORICAL_MANIFEST,
      profilePath: HISTORICAL_PROFILE,
      missing: "mixed-input",
    },
    {
      revision: COMMERCE_REVISION,
      kind: SEMANTIC,
      digest: COMMERCE_MANIFEST_SHA256,
      manifestPath: COMMERCE_MANIFEST,
      profilePath: COMMERCE_PROFILE,
      missing: "commerce-fixture-request-to-receipt",
    },
    { ...localRead, swappedGateInput: resaleRead.gateInput, otherReadRevision: resaleRead.revision },
    { ...resaleRead, swappedGateInput: localRead.gateInput, otherReadRevision: localRead.revision },
  ]) {
    const manifestBytes = read(manifestPath);
    const sidecarPath = `${manifestPath}.sha256`;
    assert.equal(sha256Hex(manifestBytes), digest, revision);
    assert.equal(read(sidecarPath).toString("utf8"), `${digest}\n`, revision);
    const manifest = parseStrict(manifestBytes);
    const gateRef = manifest.contract.integration_gate;
    const gatePath = gateRef.path;
    // Each bundle stores its indexed gate at the path the manifest declares.
    const readInput = gateInput
      ? (path) => read(path === gatePath ? gateInput : path)
      : readBootstrap2Input;
    const files = new Set(verifierFixtureFiles(manifestPath, profilePath, manifest));
    const missingVector = manifest.vectors.find((vector) => vector.name === missing);
    assert.ok(missingVector, `${revision}: missing test vector binding`);

    const root = mkdtempSync(join(realpathSync(tmpdir()), "kix-sdk-vendored-"));
    try {
      const options = detachedVerifierOptions(root);
      copyFixtures(root, files, readInput);
      const expected = expectedDetachedFixtureTree(files, readInput);
      const copiedManifest = resolve(root, manifestPath);
      const both = { expectKind: kind, expectRevision: revision };

      function assertVerdict(scenario, exitStatus, expectedVerdict, {
        withManifest = true, expectKind, expectRevision, explicitGateInput,
      } = {}) {
        const context = `${revision}: ${scenario}`;
        const before = snapshotFixtureTree(root);
        assert.deepEqual(before, expected, `${context}: input inventory and bytes`);
        const result = runVerifierAt(root, withManifest ? copiedManifest : undefined, expectKind, expectRevision, {
          ...options, gateInput: explicitGateInput,
        });
        assert.deepEqual(snapshotFixtureTree(root), before, `${context}: output inventory and bytes`);
        assert.deepEqual(readVerifierVerdict(result, exitStatus, context), expectedVerdict, context);
      }

      const success = {
        ok: true,
        manifest_sha256: digest,
        profile_kind: kind,
        profile_revision: revision,
      };
      assertVerdict("both matching expectations", 0, success, both);

      if (otherReadRevision !== undefined) {
        assertVerdict("no expectations", 0, success);
        assertVerdict("matching kind only", 0, success, { expectKind: kind });
        assertVerdict("matching revision only", 0, success, { expectRevision: revision });
        assertVerdict("other read revision only", 1, {
          ok: false, errors: ["profile_revision mismatch"],
        }, { expectRevision: otherReadRevision });
        assertVerdict("wrong kind only", 1, {
          ok: false, errors: ["profile_kind mismatch"],
        }, { expectKind: "BOOTSTRAP" });
        assertVerdict("no manifest argument", 1, {
          ok: false, errors: ["--manifest is required"],
        }, { withManifest: false });
      }

      if (swappedGateInput) {
        assert.equal(gatePath, LIVE_GATE_PATH, revision);
        const copiedGate = resolve(root, gatePath);
        const gateEntry = relative(root, copiedGate);
        const originalGate = expected.get(gateEntry);
        assert.equal(sha256Hex(originalGate), gateRef.sha256, revision);
        assert.equal(gitBlobId(originalGate), gateRef.gitBlob, revision);
        const swappedGate = read(swappedGateInput);

        const explicitGate = join(root, `integration-gate.${revision}.openapi.json`);
        const explicitSwappedGate = join(root, `integration-gate.${otherReadRevision}.openapi.json`);
        const explicitMissingGate = join(root, "integration-gate.missing.openapi.json");
        for (const [path, bytes] of [[explicitGate, originalGate], [explicitSwappedGate, swappedGate]]) {
          writeFileSync(path, bytes);
          expected.set(relative(root, path), bytes);
        }

        const gateDrift = { ok: false, errors: ["integration_gate bytes drift"] };
        writeFileSync(copiedGate, swappedGate);
        expected.set(gateEntry, swappedGate);
        assertVerdict("swapped gate", 1, gateDrift, both);
        assertVerdict("matching explicit gate with swapped default", 0, success, {
          ...both, explicitGateInput: explicitGate,
        });

        writeFileSync(copiedGate, originalGate);
        expected.set(gateEntry, originalGate);
        assertVerdict("swapped explicit gate with matching default", 1, gateDrift, {
          ...both, explicitGateInput: explicitSwappedGate,
        });
        assertVerdict("missing explicit gate with matching default", 1, {
          ok: false, errors: [`integration_gate unreadable: ${explicitMissingGate}`],
        }, { ...both, explicitGateInput: explicitMissingGate });
      }

      const missingPath = resolve(root, missingVector.path);
      rmSync(missingPath);
      expected.delete(relative(root, missingPath));
      assertVerdict("missing vector", 1, { ok: false, errors: [`${missing} unreadable: ${missingPath}`] }, both);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  }
});

function digestSnapshot() {
  return Object.fromEntries(
    POSITIVE_ARTIFACTS.map((relative) => [relative, sha256Hex(readFileSync(resolve(ROOT, relative)))]),
  );
}

// Replacement paths depend on the temporary directory; normalising them keeps
// the expected error set stable. Sorting discards the verifier's check order on
// purpose: the matrix asserts which faults are reported, never which one wins.
function normalizedErrors(errors, targetRoot) {
  return errors.map((error) => error.split(targetRoot).join("<root>")).sort();
}

test("manifest-v1 verifier negative vectors reject exactly one fault each", () => {
  const vectorBytes = readFileSync(resolve(ROOT, NEGATIVE_VECTOR_PATH));
  const document = parseStrict(vectorBytes);
  assert.equal(document.profile, "kix-compat-manifest-negative/1");
  assert.equal(document.verifier, VERIFIER_PATH);
  assert.equal(canonicalStringify(document), vectorBytes.toString("utf8"));
  assert.deepEqual({ ...document.expect }, { kind: "BOOTSTRAP", revision: HISTORICAL_REVISION });
  assert.equal(document.cases.length > 0, true);
  assert.equal(new Set(document.cases.map((item) => item.name)).size, document.cases.length);

  const before = digestSnapshot();

  const pristineManifest = read(HISTORICAL_MANIFEST);
  const pristineProfile = read(HISTORICAL_PROFILE);
  const pristineToolchains = read("toolchains.json");
  const expectedNodeMajor = String(JSON.parse(pristineToolchains.toString("utf8")).nodeMajor);
  assert.equal(expectedNodeMajor, "24");
  assert.equal(process.versions.node.split(".")[0], expectedNodeMajor);
  const inputs = [
    ...verifierFixtureFiles(HISTORICAL_MANIFEST, HISTORICAL_PROFILE, parseStrict(pristineManifest)),
    "sdk/generate/generate_manifest.mjs",
  ];
  const targetRoot = mkdtempSync(join(tmpdir(), "kix-sdk-negative-"));
  try {
    copyFixtures(targetRoot, inputs, readBootstrap2Input);
    const manifestPath = resolve(targetRoot, HISTORICAL_MANIFEST);
    const happy = runVerifierAt(targetRoot, manifestPath, document.expect.kind, document.expect.revision);
    const verdict = readVerifierVerdict(happy, 0, HISTORICAL_REVISION);
    assert.equal(verdict.ok, true);
    assert.equal(verdict.profile_kind, "BOOTSTRAP");
    assert.equal(verdict.profile_revision, HISTORICAL_REVISION);

    for (const item of document.cases) {
      writeManifest(targetRoot, pristineManifest);
      writeFileSync(resolve(targetRoot, HISTORICAL_PROFILE), pristineProfile);
      writeFileSync(resolve(targetRoot, "toolchains.json"), pristineToolchains);
      if (item.toolchains_node_major !== undefined) {
        assert.notEqual(process.versions.node.split(".")[0], String(item.toolchains_node_major), item.name);
        const toolchains = JSON.parse(pristineToolchains.toString("utf8"));
        toolchains.nodeMajor = item.toolchains_node_major;
        writeFileSync(resolve(targetRoot, "toolchains.json"), `${JSON.stringify(toolchains, null, 2)}\n`);
      }
      if (item.surface === "manifest") {
        applyManifestCase(targetRoot, pristineManifest, item);
      } else if (item.surface === "profile") {
        applyProfileCase(targetRoot, pristineManifest, pristineProfile, item);
      } else if (item.surface === "sidecar") {
        applySidecarCase(targetRoot, pristineManifest, item);
      } else {
        throw new Error(`${item.name}: unsupported surface ${item.surface}`);
      }
      const result = runVerifierAt(
        targetRoot,
        manifestPath,
        document.expect.kind,
        document.expect.revision,
      );
      assert.notEqual(result.status, 0, item.name);
      const body = JSON.parse(result.stdout);
      assert.equal(body.ok, false, item.name);
      assert.deepEqual(
        normalizedErrors(body.errors, targetRoot),
        [...item.expect_errors].sort(),
        item.name,
      );
    }
  } finally {
    rmSync(targetRoot, { recursive: true, force: true });
  }

  assert.deepEqual(digestSnapshot(), before);
});

test("manifest-v1 verifier negative vectors reject revision-specific faults for both published read profiles", () => {
  const vectorBytes = readFileSync(resolve(ROOT, NEGATIVE_VECTOR_PATH));
  const document = parseStrict(vectorBytes);
  assert.equal(document.profile, "kix-compat-manifest-negative/1");
  assert.equal(document.verifier, VERIFIER_PATH);
  assert.equal(canonicalStringify(document), vectorBytes.toString("utf8"));
  assert.ok(Array.isArray(document.readProfiles));

  const { profiles } = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const expectedRevisions = [READ_MODEL_REVISION, RESALE_REVISION];
  assert.deepEqual(profiles.map(({ profile_revision }) => profile_revision), expectedRevisions);
  assert.deepEqual(document.readProfiles.map(({ expect }) => expect.revision), expectedRevisions);
  assert.deepEqual(Object.keys(SEMANTIC_GRANTS).sort(), [...expectedRevisions].sort());

  const before = digestSnapshot();
  const pristineToolchains = read("toolchains.json");
  const expectedNodeMajor = String(JSON.parse(pristineToolchains.toString("utf8")).nodeMajor);
  assert.equal(expectedNodeMajor, "24");
  assert.equal(process.versions.node.split(".")[0], expectedNodeMajor);

  for (const target of document.readProfiles) {
    const revision = target.expect.revision;
    const matches = profiles.filter((entry) => entry.profile_revision === revision);
    assert.equal(matches.length, 1, revision);
    const pin = matches[0];

    assert.deepEqual({ ...target.expect }, { kind: SEMANTIC, revision }, revision);
    assert.equal(target.manifest_sha256, pin.manifest_sha256, revision);
    assert.equal(target.profile_grants, pin.grants, revision);
    assert.equal(SEMANTIC_GRANTS[revision], pin.grants, revision);
    if (revision === READ_MODEL_REVISION) {
      assert.equal(pin.manifest_path, MANIFEST_PATH);
      assert.equal(pin.profile_path, PROFILE_PATH);
      assert.equal(pin.integration_gate_input, READ_MODEL_GATE_INPUT);
      assert.equal(pin.grants, "none");
      assert.equal(pin.semanticConsumerStatus, "HOLD_SEMANTIC");
    } else {
      assert.equal(pin.manifest_path, RESALE_MANIFEST);
      assert.equal(pin.profile_path, RESALE_PROFILE);
      assert.equal(pin.integration_gate_input, LIVE_GATE_PATH);
      assert.equal(pin.grants, "local fixture resale reads only");
      assert.equal(pin.semanticConsumerStatus, undefined);
    }

    assert.equal(target.cases.length > 0, true, revision);
    assert.equal(new Set(target.cases.map((item) => item.name)).size, target.cases.length, revision);

    const pristineManifest = read(pin.manifest_path);
    const pristineProfile = read(pin.profile_path);
    assert.equal(sha256Hex(pristineManifest), pin.manifest_sha256, revision);
    assert.equal(read(`${pin.manifest_path}.sha256`).toString("utf8"), `${pin.manifest_sha256}\n`, revision);
    const parsedManifest = parseStrict(pristineManifest);
    const parsedProfile = parseStrict(pristineProfile);
    assert.equal(parsedProfile.grants, pin.grants, revision);
    assert.equal(parsedProfile.grants, SEMANTIC_GRANTS[revision], revision);

    const gatePath = parsedManifest.contract.integration_gate.path;
    const readInput = pin.integration_gate_input === gatePath
      ? read
      : (path) => read(path === gatePath ? pin.integration_gate_input : path);
    const inputs = verifierFixtureFiles(pin.manifest_path, pin.profile_path, parsedManifest);
    const targetRoot = mkdtempSync(join(tmpdir(), `kix-sdk-read-negative-${revision}-`));
    try {
      copyFixtures(targetRoot, inputs, readInput);
      const manifestPath = resolve(targetRoot, pin.manifest_path);
      const happy = runVerifierAt(targetRoot, manifestPath, target.expect.kind, target.expect.revision);
      const verdict = readVerifierVerdict(happy, 0, revision);
      assert.deepEqual(verdict, {
        ok: true,
        manifest_sha256: pin.manifest_sha256,
        profile_kind: SEMANTIC,
        profile_revision: revision,
      }, revision);

      for (const item of target.cases) {
        const label = `${revision}:${item.name}`;
        writeManifest(targetRoot, pristineManifest, pin.manifest_path);
        writeFileSync(resolve(targetRoot, pin.profile_path), pristineProfile);
        writeFileSync(resolve(targetRoot, "toolchains.json"), pristineToolchains);
        if (item.surface === "manifest") {
          applyManifestCase(targetRoot, pristineManifest, item, pin.manifest_path);
        } else if (item.surface === "profile") {
          applyProfileCase(targetRoot, pristineManifest, pristineProfile, item, {
            manifestRelPath: pin.manifest_path,
            profileRelPath: pin.profile_path,
          });
        } else if (item.surface === "sidecar") {
          applySidecarCase(targetRoot, pristineManifest, item, pin.manifest_path);
        } else {
          throw new Error(`${label}: unsupported surface ${item.surface}`);
        }
        const result = runVerifierAt(
          targetRoot,
          manifestPath,
          target.expect.kind,
          target.expect.revision,
        );
        const body = readVerifierVerdict(result, 1, label);
        assert.equal(body.ok, false, label);
        assert.deepEqual(
          normalizedErrors(body.errors, targetRoot),
          [...item.expect_errors].sort(),
          label,
        );
      }

      writeManifest(targetRoot, pristineManifest, pin.manifest_path);
      writeFileSync(resolve(targetRoot, pin.profile_path), pristineProfile);
      writeFileSync(resolve(targetRoot, "toolchains.json"), pristineToolchains);
      const restored = runVerifierAt(targetRoot, manifestPath, target.expect.kind, target.expect.revision);
      assert.deepEqual(readVerifierVerdict(restored, 0, `${revision}:restored`), {
        ok: true,
        manifest_sha256: pin.manifest_sha256,
        profile_kind: SEMANTIC,
        profile_revision: revision,
      }, `${revision}:restored`);
    } finally {
      rmSync(targetRoot, { recursive: true, force: true });
    }
  }

  assert.deepEqual(digestSnapshot(), before);
});

test("manifest generator refuses a drifted core source", () => {
  const before = digestSnapshot();
  const sourceBefore = sha256Hex(read(SOURCE_PATH));
  const generatorScript = "sdk/generate/generate_manifest.mjs";
  const targetRoot = mkdtempSync(join(tmpdir(), "kix-sdk-manifest-gen-"));
  try {
    copyFixtures(targetRoot, MANIFEST_GENERATOR_INPUTS);
    const positiveOut = join(targetRoot, "positive-out");
    const positive = spawnSync(
      process.execPath,
      [resolve(targetRoot, generatorScript), "--out-root", positiveOut],
      { cwd: targetRoot, encoding: "utf8" },
    );
    assert.ifError(positive.error);
    assert.equal(positive.signal, null);
    assert.equal(positive.status, 0, positive.stderr || positive.stdout);
    assert.equal(positive.stderr, "");
    for (const outputPath of [PROFILE_PATH, MANIFEST_PATH, `${MANIFEST_PATH}.sha256`]) {
      assert.deepEqual(readFileSync(resolve(positiveOut, outputPath)), read(outputPath), outputPath);
    }

    // Trailing JSON whitespace keeps the document parseable while changing both
    // the SHA-256 and Git blob of the fixed core source input.
    const mutatedSource = Buffer.concat([read(SOURCE_PATH), Buffer.from(" ", "utf8")]);
    assert.deepEqual(JSON.parse(mutatedSource.toString("utf8")), JSON.parse(read(SOURCE_PATH).toString("utf8")));
    writeFileSync(resolve(targetRoot, SOURCE_PATH), mutatedSource);

    const negativeOut = join(targetRoot, "negative-out");
    const negative = spawnSync(
      process.execPath,
      [resolve(targetRoot, generatorScript), "--out-root", negativeOut],
      { cwd: targetRoot, encoding: "utf8" },
    );
    assert.ifError(negative.error);
    assert.equal(negative.signal, null);
    assert.equal(negative.status, 1, negative.stderr || negative.stdout);
    assert.equal(negative.stdout, "");
    assert.equal(negative.stderr.trim(), "generate_manifest: protocol_contract.json drifted from the core pin");
    assert.equal(existsSync(negativeOut), false);
    assert.equal(existsSync(resolve(targetRoot, MANIFEST_PATH)), false);
  } finally {
    rmSync(targetRoot, { recursive: true, force: true });
  }

  assert.equal(sha256Hex(read(SOURCE_PATH)), sourceBefore);
  assert.deepEqual(digestSnapshot(), before);
});

function filesUnder(root) {
  return readdirSync(root, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => relative(root, join(entry.parentPath, entry.name)))
    .sort(compareCodePoints);
}

test("manifest generation emits only the read-model-reference-1 triple and leaves historical revisions byte-identical", () => {
  const before = digestSnapshot();
  const historicalBefore = new Map(HISTORICAL_PATHS.map((path) => [path, sha256Hex(read(path))]));
  const targetRoot = mkdtempSync(join(tmpdir(), "kix-sdk-manifest-outset-"));
  try {
    copyFixtures(targetRoot, MANIFEST_GENERATOR_INPUTS);
    const outputRoot = join(targetRoot, "out");
    const result = spawnSync(
      process.execPath,
      [resolve(targetRoot, "sdk/generate/generate_manifest.mjs"), "--out-root", outputRoot],
      { cwd: targetRoot, encoding: "utf8" },
    );
    assert.ifError(result.error);
    assert.equal(result.signal, null);
    assert.equal(result.status, 0, result.stderr || result.stdout);
    assert.equal(result.stderr, "");
    // The generator's complete output set is exactly the read-model triple,
    // with no extra file beside the profile, manifest and sidecar.
    assert.deepEqual(
      filesUnder(outputRoot),
      [MANIFEST_PATH, `${MANIFEST_PATH}.sha256`, PROFILE_PATH].sort(compareCodePoints),
    );
    // Historical revisions keep their bytes and are never emitted or rewritten.
    for (const path of HISTORICAL_PATHS) {
      assert.equal(sha256Hex(read(path)), historicalBefore.get(path), path);
      assert.equal(existsSync(resolve(outputRoot, path)), false, path);
      assert.equal(existsSync(resolve(targetRoot, path)), false, path);
    }
  } finally {
    rmSync(targetRoot, { recursive: true, force: true });
  }
  assert.deepEqual(digestSnapshot(), before);
});

test("client surface does not carry a URL, credential, or repeat-call API", () => {
  const clientSource = readFileSync(resolve(ROOT, "sdk/src/client.ts"), "utf8");
  const catalogue = readFileSync(resolve(ROOT, "sdk/generated/catalogue.ts"), "utf8");
  const packageJson = JSON.parse(readFileSync(resolve(ROOT, "sdk/package.json"), "utf8"));
  for (const token of ["http://", "https://", "fetch(", "baseUrl", "baseURL", "Authorization", "retry", "authenticate"]) {
    assert.equal(clientSource.includes(token), false, token);
  }
  assert.equal(catalogue.includes("http://"), false);
  assert.equal(catalogue.includes("https://"), false);
  assert.equal(Object.hasOwn(packageJson, "dependencies"), false);
  assert.equal(Object.hasOwn(packageJson, "devDependencies"), false);
  assert.equal(packageJson.private, true);
  assert.equal(packageJson.engines.node, ">=24 <25");
  const pin = JSON.parse(readFileSync(resolve(ROOT, "sdk/sdk-pin.json"), "utf8"));
  assert.equal(pin.openapi.sha256, OPENAPI_PIN.sha256);
  assert.equal(pin.source.sha256, OPENAPI_PIN.sourceSha256);
  assert.equal(createHash("sha256").update(read(OPENAPI_PATH)).digest("hex"), pin.openapi.sha256);
});

function readCommerceGrantRecord(root, manifest, name, path, version) {
  const refs = manifest.vectors.filter((ref) => ref.name === name);
  if (refs.length !== 1 || refs[0].path !== path) return;
  const bytes = readFileSync(resolve(root, refs[0].path));
  if (sha256Hex(bytes) !== refs[0].sha256) return;
  const record = parseStrict(bytes);
  if (record.record_schema_version === version) return record;
}

function loadVerifiedManifest(root, manifestPath, verifierOptions) {
  const absManifestPath = resolve(root, manifestPath);
  const run = runVerifierAt(root, absManifestPath, SEMANTIC, COMMERCE_REVISION, verifierOptions);
  const verdict = readVerifierVerdict(run, run.status === 1 ? 1 : 0, manifestPath);
  if (run.status === 1) return;
  const manifestBytes = readFileSync(absManifestPath);
  const manifest = parseStrict(manifestBytes);
  if (!verdict.ok || verdict.manifest_sha256 !== sha256Hex(manifestBytes) ||
      manifest.manifest_schema_version !== MANIFEST_SCHEMA_VERSION) return;
  return { manifest_sha256: verdict.manifest_sha256, manifest };
}

// Reads the qualification table and every replay file it pins. Callers must
// compare the consumer's independent manifest digest with the verified
// manifest first, so a mismatched candidate never reaches this lookup.
function loadCommerceGrant(root, verified) {
  const { manifest } = verified;
  const profileBytes = readFileSync(resolve(root, COMMERCE_PROFILE));
  const profile = parseStrict(profileBytes);
  if (sha256Hex(profileBytes) !== manifest.profile_sha256 ||
      profile.grants !== "commerce-fixture-tuples-only: see commerce-fixture-qualification-table") return;

  const table = readCommerceGrantRecord(
    root, manifest, "commerce-fixture-qualification-table", COMMERCE_TABLE,
    "kix-commerce-fixture-tuple-conformance/1",
  );
  const corpus = readCommerceGrantRecord(
    root, manifest, "commerce-fixture-request-to-receipt", COMMERCE_VECTORS,
    "kix-commerce-fixture-vectors/1",
  );
  if (!table || !corpus || !sameFixtureJson(table.producer, manifest.producer)) return;
  for (const { path, sha256, gitBlob } of Object.values(table.pins).flat()) {
    const bytes = readFileSync(resolve(root, path));
    if (sha256Hex(bytes) !== sha256 || gitBlobId(bytes) !== gitBlob) return;
  }

  const vectorsById = new Map(corpus.vectors.map((vector) => [vector.id, vector]));
  if (vectorsById.size !== corpus.vectors.length) return;
  return {
    manifest_sha256: verified.manifest_sha256,
    table,
    vectorsById,
    schemaDigests: profile.catalogue.schema_digests,
  };
}

function sameFixtureJson(left, right) {
  return left !== undefined && right !== undefined &&
    canonicalStringify(left) === canonicalStringify(right);
}

function selectCommerceGrant(request, expectedManifestSha256, manifestFor, grantFor) {
  if (request.kind === "read" || request.kind === "proposed_recovery") {
    return { status: "NOT_BOUND", vector_id: null };
  }
  const hold = { status: "HOLD_SEMANTIC", vector_id: null };
  // The documented order compares the independent consumer digest with the
  // verified manifest before the qualification table or its replay pins are
  // read, so a mismatched or missing pin never consults table-pinned files.
  const verified = manifestFor(request.manifest_path);
  if (!verified || expectedManifestSha256 !== verified.manifest_sha256) return hold;
  const grant = grantFor(request.manifest_path);
  if (!grant) return hold;
  if (!sameFixtureJson(request.producer, grant.table.producer)) return hold;

  const fields = ["method", "path", "action", "machine", "op", "subject_field", "body_schema_sha256"];
  const tuples = grant.table.tuples.filter((tuple) =>
    tuple.level === SEMANTIC && fields.every((field) => tuple[field] === request[field]));
  const { action, body_schema_sha256: digest, envelope, setup, outcome } = request;
  const schema = COMMAND_SCHEMAS[action];
  if (tuples.length !== 1 || !schema || digest !== grant.schemaDigests[action] ||
      digest !== sha256Hex(canonicalBytes(schema)) || envelope?.action !== action) return hold;

  const subjectField = tuples[0].subject_field;
  const subject = envelope.body?.[subjectField];
  const contexts = tuples[0].contexts.filter((entry) => entry.context === request.context);
  const ids = contexts[0]?.steps[request.commerce_step];
  if (subject === undefined || contexts.length !== 1 || !ids?.length ||
      new Set(ids).size !== ids.length) return hold;

  const candidates = ids.map((id) => grant.vectorsById.get(id));
  if (candidates.some((vector) => !vector)) return hold;
  const matches = candidates.filter((vector) =>
    vector.context === request.context && vector.commerce_step === request.commerce_step &&
    sameFixtureJson(vector.envelope.body[subjectField], subject) &&
    sameFixtureJson(vector.envelope, envelope) && sameFixtureJson(vector.setup, setup) &&
    sameFixtureJson(vector.expected, outcome));
  if (matches.length !== 1 || matches[0].setup.some((id) => !grant.vectorsById.has(id))) return hold;
  return { status: SEMANTIC, vector_id: matches[0].id };
}

function commerceGrantConsumer(root, verifierOptions) {
  const manifests = new Map();
  const grants = new Map();
  let grantLoads = 0;

  function manifestFor(manifestPath) {
    if (!manifests.has(manifestPath)) {
      let verified;
      try {
        verified = loadVerifiedManifest(root, manifestPath, verifierOptions);
      } catch (error) {
        if (!(error instanceof StrictJsonError) && !["open", "read"].includes(error.syscall)) throw error;
      }
      manifests.set(manifestPath, verified);
    }
    return manifests.get(manifestPath);
  }

  function grantFor(manifestPath) {
    if (!grants.has(manifestPath)) {
      let grant;
      const verified = manifestFor(manifestPath);
      if (verified) {
        grantLoads += 1;
        try {
          grant = loadCommerceGrant(root, verified);
        } catch (error) {
          if (!(error instanceof StrictJsonError) && !["open", "read"].includes(error.syscall)) throw error;
        }
      }
      grants.set(manifestPath, grant);
    }
    return grants.get(manifestPath);
  }

  let transportCalls = 0;
  const consumer = {
    ...createLocalCallClient({ transport: () => {
      transportCalls += 1;
      throw new Error("Commerce grant lookup called transport");
    } }),
    select: (request, expectedManifestSha256) =>
      selectCommerceGrant(request, expectedManifestSha256, manifestFor, grantFor),
  };
  function check({ id, request, expect }, expectedManifestSha256) {
    assert.deepEqual(consumer.select(request, expectedManifestSha256), { ...expect }, id);
    assert.equal(transportCalls, 0, id);
  }
  return { grantFor, check, grantLoads: () => grantLoads };
}

test("Commerce grant lookup", async (t) => {
  const bytes = read("sdk/conformance/vectors/producer-grant-selection.vectors.json");
  const document = parseStrict(bytes);
  assert.equal(document.record_schema_version, "kix-producer-grant-selection-vectors/1");
  assert.equal(bytes.toString("utf8"), canonicalStringify(document));
  assert.equal(new Set(document.cases.map(({ id }) => id)).size, document.cases.length);

  const manifest = parseStrict(read(COMMERCE_MANIFEST));
  const table = parseStrict(read(COMMERCE_TABLE));
  const files = new Set([
    ...verifierFixtureFiles(COMMERCE_MANIFEST, COMMERCE_PROFILE, manifest),
    ...Object.values(table.pins).flat().map(({ path }) => path),
  ]);
  const root = mkdtempSync(join(tmpdir(), "kix-sdk-commerce-grant-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  copyFixtures(root, files, readBootstrap2Input);
  const { grantFor, check } = commerceGrantConsumer(root);
  const listed = document.cases.find(({ id }) => id === "cancel-from-LISTED");
  assert.ok(listed, "missing cancel-from-LISTED case");
  assert.deepEqual({ ...listed.expect }, { status: SEMANTIC, vector_id: "resale-market/market-cancel-LISTED" });
  const hold = { status: "HOLD_SEMANTIC", vector_id: null };
  const notBound = { status: "NOT_BOUND", vector_id: null };
  const reads = document.cases.filter(({ request }) => request.kind === "read");
  const recovery = document.cases.filter(({ request }) => request.kind === "proposed_recovery");
  const unboundCases = [...reads, ...recovery];

  function commandRequestFields(producer, tuple, vector, commerceStep) {
    return {
      kind: "command",
      manifest_path: COMMERCE_MANIFEST,
      producer,
      method: tuple.method,
      path: tuple.path,
      action: tuple.action,
      machine: tuple.machine,
      op: tuple.op,
      subject_field: tuple.subject_field,
      body_schema_sha256: tuple.body_schema_sha256,
      context: vector.context,
      commerce_step: commerceStep,
      envelope: vector.envelope,
      setup: vector.setup,
    };
  }

  await t.test("requires the consumer manifest digest on every selection", () => {
    check(listed, COMMERCE_MANIFEST_SHA256);
    // Fresh consumers pin the ordering: a rejected digest must not read the
    // qualification table or any replay file it pins, even on a cold cache.
    const different = commerceGrantConsumer(root);
    different.check({ ...listed, id: "different consumer digest", expect: hold }, BOOTSTRAP_MANIFEST_SHA256);
    assert.equal(different.grantLoads(), 0, "different consumer digest read the grant");
    const missing = commerceGrantConsumer(root);
    missing.check({ ...listed, id: "missing consumer digest", expect: hold });
    assert.equal(missing.grantLoads(), 0, "missing consumer digest read the grant");
  });
  await t.test("selects only the exact command evidence", () => {
    const commands = document.cases.filter(({ request }) => request.kind === "command");
    for (const item of commands) check(item, COMMERCE_MANIFEST_SHA256);
    assert.deepEqual(commands.filter(({ expect }) => expect.status === SEMANTIC)
      .map(({ expect }) => expect.vector_id).sort(), [
      "resale-market/market-cancel-BUY_HELD",
      "resale-market/market-cancel-LISTED",
    ]);
  });
  await t.test("holds when one producer or route field changes", () => {
    const original = listed.request;
    const snapshot = canonicalStringify(original);
    check(listed, COMMERCE_MANIFEST_SHA256);

    function checkMismatch(field, request) {
      const originalValue = getPath(original, field);
      const changedValue = getPath(request, field);
      assert.notEqual(originalValue, undefined, `${field} missing from the original request`);
      assert.notEqual(changedValue, undefined, `${field} missing from the mismatch request`);
      assert.notEqual(changedValue, originalValue, field);

      const restored = structuredClone(request);
      setPath(restored, field, originalValue);
      assert.equal(canonicalStringify(restored), snapshot, `${field} must be the only change`);
      check({ id: field, request, expect: hold }, COMMERCE_MANIFEST_SHA256);
    }

    const mismatches = [
      ["producer.source_commit", "8ba7f6c36373ac0ec49246f51f7471c164ac3a29"],
      ["producer.repository", "SUNBURN-Golden/kix-protocol-control"],
      ["producer.protocol_domain", "kix:fixture:lifecycle:0.4"],
      ["producer.contract_schema_version", "0.3-rc1+sha256:ed827de1a8bfe7c48612473965793dcaab65137e575f862761fd160f77ae4c1f"],
      ["method", "GET"],
      ["path", `${original.path}/`],
      ["machine", "reservation"],
      ["op", "hold_buy"],
      ["subject_field", "seller_role"],
    ];
    for (const [field, value] of mismatches) {
      const request = structuredClone(original);
      setPath(request, field, value);
      if (field === "producer.source_commit") {
        assert.equal(request.producer.source_tree, "d3f5412ef84f64fe83c5d3a3d3ada173921bfbf9", field);
      }
      checkMismatch(field, request);
    }

    for (const [id, field] of [
      ["wrong-producer-tree", "producer.source_tree"],
      ["wrong-body-schema-digest", "body_schema_sha256"],
    ]) {
      const control = document.cases.find((item) => item.id === id);
      assert.ok(control, `missing ${id} case`);
      checkMismatch(field, control.request);
    }

    assert.equal(canonicalStringify(original), snapshot, `${listed.id} request changed`);
  });
  await t.test("selects every listed outcome and holds every control-only vector", () => {
    const grant = grantFor(COMMERCE_MANIFEST);
    assert.ok(grant, "Commerce fixture grant must verify");
    const { table, vectorsById } = grant;
    const listedIds = new Set();
    const controlIds = new Set();
    const countsByContext = new Map();

    for (const tuple of table.tuples) {
      for (const { context, steps, control_vector_ids } of tuple.contexts) {
        const counts = countsByContext.get(context) ?? { accept: 0, "business-reject": 0, controls: 0 };
        countsByContext.set(context, counts);
        for (const [step, ids] of Object.entries(steps)) {
          for (const id of ids) {
            assert.ok(!listedIds.has(id), `duplicate listed vector ${id}`);
            listedIds.add(id);
            const vector = vectorsById.get(id);
            assert.ok(vector, `missing listed vector ${id}`);
            assert.equal(vector.context, context, id);
            assert.equal(vector.commerce_step, step, id);
            counts[vector.expected.kind] += 1;
            check({
              id,
              request: { ...commandRequestFields(table.producer, tuple, vector, step), outcome: vector.expected },
              expect: { status: SEMANTIC, vector_id: id },
            }, COMMERCE_MANIFEST_SHA256);
          }
        }

        const [listedStep] = Object.keys(steps);
        assert.ok(listedStep, `${context}/${tuple.action} must have a listed step`);
        for (const id of control_vector_ids) {
          assert.ok(!controlIds.has(id), `duplicate control vector ${id}`);
          controlIds.add(id);
          const vector = vectorsById.get(id);
          assert.ok(vector, `missing control vector ${id}`);
          assert.equal(vector.context, context, id);
          assert.equal(vector.envelope.action, tuple.action, id);
          assert.equal(vector.commerce_step, undefined, id);
          assert.ok(id.startsWith(`${context}/`), id);
          const unlistedStep = id.slice(context.length + 1);
          assert.ok(!Object.hasOwn(steps, unlistedStep), id);
          counts.controls += 1;
          for (const step of [unlistedStep, listedStep]) {
            check({
              id: `${id} offered as ${step}`,
              request: { ...commandRequestFields(table.producer, tuple, vector, step), outcome: vector.expected },
              expect: { status: "HOLD_SEMANTIC", vector_id: null },
            }, COMMERCE_MANIFEST_SHA256);
          }
        }
      }
    }

    assert.deepEqual(Object.fromEntries(countsByContext), {
      "booking-resale": { accept: 18, "business-reject": 4, controls: 17 },
      "booking-admission": { accept: 10, "business-reject": 2, controls: 10 },
      "booking-refund": { accept: 14, "business-reject": 1, controls: 12 },
      "resale-market": { accept: 14, "business-reject": 0, controls: 14 },
    });
    assert.deepEqual([...listedIds, ...controlIds].sort(), [...vectorsById.keys()].sort());
  });
  await t.test("nullable body fields", () => {
    // Make the consumer verify its independent pin before reading the grant,
    // including when this subtest is run on its own.
    check(listed, COMMERCE_MANIFEST_SHA256);
    const { table, vectorsById, schemaDigests } = grantFor(COMMERCE_MANIFEST);
    const { profile_revision, cases } = JSON.parse(read("sdk/conformance/vectors/commerce-nullable-fields.vectors.json"));
    assert.equal(profile_revision, COMMERCE_REVISION);

    const presentValues = { null: null, string: "fixture-alternate", boolean: true };
    const representations = ["omitted", ...Object.keys(presentValues)];
    const positions = new Map();
    for (const tuple of table.tuples) {
      const { action, body_schema_sha256: digest } = tuple;
      const schema = COMMAND_SCHEMAS[action];
      assert.equal(digest, schemaDigests[action], action);
      assert.equal(digest, sha256Hex(canonicalBytes(schema)), action);
      const nullable = Object.entries(schema.properties).filter(([field, property]) =>
        !schema.required.includes(field) && [property.type].flat().includes("null"));
      if (nullable.length === 0) continue;

      const [vectorId] = tuple.contexts.flatMap(({ steps }) => Object.values(steps).flat()).sort();
      const vector = vectorsById.get(vectorId);
      assert.ok(vector, `missing listed vector ${vectorId}`);
      const request = {
        ...commandRequestFields(table.producer, tuple, vector, vector.commerce_step), outcome: vector.expected,
      };
      const expect = { status: SEMANTIC, vector_id: vectorId };
      check({ id: vectorId, request, expect }, COMMERCE_MANIFEST_SHA256);
      for (const [field, property] of nullable) {
        const position = `${action}.${field}`;
        assert.deepEqual([...property.type].sort(), ["null", "string"], position);
        assert.notEqual(vector.envelope.body[field], presentValues.string, position);
        positions.set(position, { request, expect });
      }
    }
    assert.equal(positions.size, 10);
    assert.equal(new Set([...positions.values()].map(({ request }) => request.action)).size, 8);
    assert.deepEqual(
      cases.map(({ action, field, representation }) => `${action}.${field}:${representation}`).sort(),
      [...positions.keys()].flatMap((position) => representations.map((repr) => `${position}:${repr}`)).sort(),
    );

    const calls = [];
    const client = createLocalCallClient({ transport: (envelope) => calls.push(structuredClone(envelope)) });
    let originalCases = 0;
    for (const { action, vector_id, field, representation, envelope } of cases) {
      const position = `${action}.${field}`;
      const id = `${position}:${representation}`;
      const { request, expect } = positions.get(position);
      assert.equal(vector_id, expect.vector_id, id);
      const expected = structuredClone(request.envelope);
      const omitted = representation === "omitted";
      if (omitted) delete expected.body[field];
      else expected.body[field] = presentValues[representation];
      const snapshot = canonicalStringify(envelope);
      assert.equal(snapshot, canonicalStringify(expected), id);

      const before = calls.length;
      if (representation === "boolean") {
        assert.equal(rejectionCode(() => client.invoke(envelope)), "WRONG_TYPE", id);
        assert.equal(calls.length, before, id);
      } else {
        client.invoke(envelope);
        assert.equal(calls.length, before + 1, id);
        assert.equal(Object.hasOwn(calls[before].body, field), !omitted, id);
        assert.equal(canonicalStringify(calls[before]), snapshot, id);
      }
      assert.equal(canonicalStringify(envelope), snapshot, id);
      const isOriginal = snapshot === canonicalStringify(request.envelope);
      if (isOriginal) {
        assert.equal(representation, "omitted", id);
        originalCases += 1;
      }
      check({ id, request: { ...request, envelope }, expect: isOriginal ? expect : hold }, COMMERCE_MANIFEST_SHA256);
    }
    assert.equal(calls.length, 30);
    assert.equal(originalCases, 3);
  });
  await t.test("distribution order", () => {
    check(listed, COMMERCE_MANIFEST_SHA256);
    const { table, vectorsById } = grantFor(COMMERCE_MANIFEST);
    const { profile_revision, vector_id, cases } = JSON.parse(
      read("sdk/conformance/vectors/commerce-distribution-order.vectors.json"),
    );
    const context = "booking-resale";
    const step = "distribute-resale";
    assert.equal(profile_revision, COMMERCE_REVISION);
    assert.equal(vector_id, `${context}/${step}`);
    assert.deepEqual(cases, [
      { id: "original", order: ["organizer-1", "platform-1"] },
      { id: "string", order: "organizer-1" },
      { id: "duplicate", order: ["organizer-1", "platform-1", "organizer-1"] },
      { id: "missing", order: ["organizer-1"] },
      { id: "unknown", order: ["organizer-1", "platform-1", "unknown-1"] },
    ]);

    const tuple = table.tuples.find((row) =>
      row.method === "POST" && row.path === "/x-kix-contract-only/local-call" &&
      row.action === "settlement_distribute" && row.machine === "settlement" &&
      row.op === "distribute" && row.subject_field === "settlement_id");
    assert.ok(tuple, "missing settlement distribution tuple");
    assert.deepEqual(tuple.contexts.find((entry) => entry.context === context)?.steps[step], [vector_id]);
    const vector = vectorsById.get(vector_id);
    assert.ok(vector, `missing listed vector ${vector_id}`);
    const request = { ...commandRequestFields(table.producer, tuple, vector, step), outcome: vector.expected };
    const original = canonicalStringify(request.envelope);
    const calls = [];
    const client = createLocalCallClient({ transport: (envelope) => calls.push(structuredClone(envelope)) });
    for (const { id, order } of cases) {
      const envelope = structuredClone(request.envelope);
      envelope.body.order = structuredClone(order);
      const snapshot = canonicalStringify(envelope);
      assert.equal(snapshot === original, id === "original", id);

      const before = calls.length;
      if (id === "string") {
        assert.equal(rejectionCode(() => client.invoke(envelope)), "WRONG_TYPE", id);
        assert.equal(calls.length, before, id);
      } else {
        client.invoke(envelope);
        assert.equal(calls.length, before + 1, id);
        assert.equal(canonicalStringify(calls[before]), snapshot, id);
      }
      assert.equal(canonicalStringify(envelope), snapshot, id);
      const expect = id === "original" ? { status: SEMANTIC, vector_id } : hold;
      check({ id, request: { ...request, envelope }, expect }, COMMERCE_MANIFEST_SHA256);
    }
  });
  await t.test("holds the readiness refusal for every listed Commerce action", () => {
    const { profile_revision, cases } = JSON.parse(
      read("sdk/conformance/vectors/commerce-readiness-refusals.vectors.json"),
    );
    assert.equal(profile_revision, COMMERCE_REVISION);
    const grant = grantFor(COMMERCE_MANIFEST);
    assert.ok(grant, "Commerce fixture grant must verify");
    const { table, vectorsById } = grant;
    const tuplesByAction = new Map(table.tuples.map((tuple) => [tuple.action, tuple]));
    assert.equal(cases.length, 28);
    assert.equal(new Set(cases.map(({ vector_id }) => vector_id)).size, 28);
    assert.deepEqual(cases.map(({ action }) => action), [...tuplesByAction.keys()].sort());

    for (const { action, vector_id: id, status, payload } of cases) {
      assert.equal(status, 422, id);
      assert.deepEqual(payload, { error: "READINESS_FSM_REFUSED", rejected: true }, id);
      const vector = vectorsById.get(id);
      assert.ok(vector, `missing listed vector ${id}`);
      assert.equal(vector.envelope.action, action, id);
      const request = commandRequestFields(table.producer, tuplesByAction.get(action), vector, vector.commerce_step);
      check({
        id,
        request: { ...request, outcome: vector.expected },
        expect: { status: SEMANTIC, vector_id: id },
      }, COMMERCE_MANIFEST_SHA256);
      check({
        id: `${id} readiness refusal`,
        request: { ...request, outcome: { kind: "business-reject", code: payload.error } },
        expect: hold,
      }, COMMERCE_MANIFEST_SHA256);
    }
  });
  await t.test("selects grants from indexed caller-visible delivery outcomes", () => {
    const index = JSON.parse(read(COMMERCE_DELIVERY_INDEX));
    assert.equal(index.record_schema_version, "kix-commerce-delivery-evidence-index/1");
    assert.equal(index.normative, false);
    assert.equal(index.fixtures.length, 8);
    assert.equal(new Set(index.fixtures.map(({ fixture_path }) => fixture_path)).size, 8);

    const grant = grantFor(COMMERCE_MANIFEST);
    assert.ok(grant, "Commerce fixture grant must verify");
    const { table, vectorsById } = grant;
    // The verified map preserves the corpus order used by the index pointers.
    const vectors = [...vectorsById.values()];
    const vectorRefPrefix = `${COMMERCE_VECTORS}#/vectors/`;
    const seenCases = new Set();
    const refusalVectorId = "booking-resale/accept-A-before-commit";
    const refusalCases = [];
    let unknownCount = 0;

    for (const { fixture_path, source_vector_id, source_vector_ref, cases } of index.fixtures) {
      const position = source_vector_ref.slice(vectorRefPrefix.length);
      assert.ok(source_vector_ref.startsWith(vectorRefPrefix) && /^(0|[1-9]\d*)$/.test(position), source_vector_ref);
      const vector = vectors[position];
      assert.equal(vector?.id, source_vector_id, source_vector_ref);
      const tuples = table.tuples.filter((tuple) => tuple.action === vector.envelope.action &&
        tuple.contexts.some(({ context, steps }) => context === vector.context &&
          steps[vector.commerce_step]?.includes(vector.id)));
      assert.equal(tuples.length, 1, `${source_vector_id} must have one listed tuple`);
      const command = commandRequestFields(table.producer, tuples[0], vector, vector.commerce_step);
      const fixture = JSON.parse(read(fixture_path));

      for (const { case_id, caller_observation_ref } of cases) {
        const id = `${source_vector_id} ${case_id}`;
        const caseKey = `${fixture_path}#${case_id}`;
        assert.ok(!seenCases.has(caseKey), `${id} is indexed twice`);
        seenCases.add(caseKey);

        const caseIndex = fixture.cases.findIndex(({ id: fixtureId }) => fixtureId === case_id);
        assert.notEqual(caseIndex, -1, `${id} missing from ${fixture_path}`);
        const fixtureCase = fixture.cases[caseIndex];
        const hasCaseObservation = Object.hasOwn(fixtureCase, "expected_caller");
        const callerPointer = hasCaseObservation ? `/cases/${caseIndex}/expected_caller` : "/expected_caller";
        assert.equal(caller_observation_ref, `${fixture_path}#${callerPointer}`, `${id} caller pointer`);
        const caller = (hasCaseObservation ? fixtureCase : fixture).expected_caller;
        assert.ok(caller, `${id} missing caller observation`);
        assert.equal(caller.operationId, command.envelope.operationId, id);
        assert.equal(caller.idempotency_key, command.envelope.body.idempotency_key, id);

        const delivered = case_id === "refusal-delivered";
        if (delivered || case_id === "refusal-withheld-after-dispatch") {
          assert.equal(source_vector_id, refusalVectorId, id);
          refusalCases.push(case_id);
        }

        const outcome = { kind: caller.outcome };
        let expect = hold;
        if (delivered) {
          assert.equal(caller.outcome, "business-reject", id);
          assert.equal(caller.rejection_code, "SETTLEMENT_NOT_COMMITTED", id);
          outcome.code = caller.rejection_code;
          expect = { status: SEMANTIC, vector_id: refusalVectorId };
        } else {
          assert.equal(caller.outcome, "UNKNOWN", id);
          assert.ok(!Object.hasOwn(caller, "rejection_code"), `${id} exposes a refusal code`);
          unknownCount += 1;
        }

        const request = { ...command, outcome };
        check({ id: `${id}\n${JSON.stringify({ request, caller })}`, request, expect }, COMMERCE_MANIFEST_SHA256);
      }
    }

    assert.equal(seenCases.size, 17);
    assert.equal(unknownCount, 16);
    assert.deepEqual(refusalCases.sort(), ["refusal-delivered", "refusal-withheld-after-dispatch"]);
  });
  await t.test("holds every catalogue action outside the Commerce qualification table", () => {
    check(listed, COMMERCE_MANIFEST_SHA256);
    const grant = grantFor(COMMERCE_MANIFEST);
    assert.ok(grant, "Commerce fixture grant must verify");
    const { table, schemaDigests } = grant;

    const historicalCommands = COMMANDS.filter((action) => !Object.hasOwn(READ_COMMAND_MACHINES, action));
    assert.equal(COMMANDS.length, 94);
    assert.equal(historicalCommands.length, 84);
    const catalogue = new Set(historicalCommands);
    assert.equal(catalogue.size, historicalCommands.length);
    assert.deepEqual(Object.keys(schemaDigests).sort(), [...historicalCommands].sort());

    const listedActions = new Set(table.tuples.map(({ action }) => action));
    assert.equal(table.tuples.length, 28);
    assert.equal(listedActions.size, table.tuples.length);
    for (const { action, level } of table.tuples) {
      assert.ok(catalogue.has(action), action);
      assert.equal(level, SEMANTIC, action);
    }

    const { commands: fsmCommands } = JSON.parse(read(OPENAPI_PIN.fsmSourcePath));
    const ungrantedActions = historicalCommands.filter((action) => !listedActions.has(action));
    const checkedActions = [];
    for (const action of ungrantedActions) {
      const schema = COMMAND_SCHEMAS[action];
      const digest = sha256Hex(canonicalBytes(schema));
      assert.equal(digest, schemaDigests[action], action);
      const body = minimalBody(schema);
      validateSchema(body, schema, action);

      // Core actions offer the listed Commerce tuple; FSM actions use their published metadata.
      const { machine, op, subject_field } = fsmCommands[action] ?? listed.request;
      const request = {
        ...listed.request,
        action,
        machine,
        op,
        subject_field,
        body_schema_sha256: digest,
        envelope: { ...listed.request.envelope, action, body },
      };
      check({ id: action, request, expect: hold }, COMMERCE_MANIFEST_SHA256);
      checkedActions.push(action);
    }
    assert.equal(checkedActions.length, 56);
    assert.deepEqual([...listedActions, ...checkedActions].sort(), [...historicalCommands].sort());
  });
  await t.test("preserves the unbound reads and proposed recovery lookup", () => {
    const { readQueries } = JSON.parse(read(COMMERCE_BINDING_INDEX));
    assert.equal(reads.length, 13);
    assert.deepEqual(reads.map(({ request }) => request.name).sort(),
      readQueries.items.map(({ name }) => name).sort());
    assert.ok(readQueries.items.every(({ status }) => status === "NOT_BOUND"));

    assert.equal(recovery.length, 1);
    assert.deepEqual(Object.keys(recovery[0].request).sort(),
      ["kind", "operation_id", "source_cut", "subject", "trace_id"]);
    for (const item of unboundCases) {
      assert.deepEqual({ ...item.expect }, notBound, item.id);
      check(item, COMMERCE_MANIFEST_SHA256);
    }
  });

  await t.test("checks table-pinned replay files in detached copies", async (t) => {
    const manifest = parseStrict(read(COMMERCE_MANIFEST));
    const table = parseStrict(read(COMMERCE_TABLE));
    const pinPaths = Object.values(table.pins).flat().map(({ path }) => path);
    const host = "integration_gate/fsm_host.py";
    const settlement = "reference/settlement_f01_f03/settlement_fsm.py";
    assert.ok(pinPaths.includes(host), host);
    assert.ok(pinPaths.includes(settlement), settlement);
    const files = [...new Set([
      ...verifierFixtureFiles(COMMERCE_MANIFEST, COMMERCE_PROFILE, manifest),
      ...pinPaths,
    ])];
    const pristine = expectedDetachedFixtureTree(files, readBootstrap2Input);

    for (const { name, omittedPath, changedPath, expect } of [
      { name: "intact file set", expect: listed.expect },
      { name: "missing FSM host", omittedPath: host, expect: hold },
      { name: "one changed settlement FSM byte", changedPath: settlement, expect: hold },
    ]) {
      await t.test(name, () => {
        const root = mkdtempSync(join(realpathSync(tmpdir()), "kix-sdk-grant-"));
        try {
          const options = detachedVerifierOptions(root);
          copyFixtures(root, files.filter((path) => path !== omittedPath), readBootstrap2Input);
          const expected = new Map(pristine);
          if (omittedPath) expected.delete(omittedPath);
          if (changedPath) {
            const path = resolve(root, changedPath);
            const original = pristine.get(changedPath);
            const changed = Buffer.from(original);
            assert.ok(changed.length > 0, changedPath);
            changed[0] ^= 1;
            writeFileSync(path, changed);
            const actual = readFileSync(path);
            assert.equal(actual.length, original.length, changedPath);
            assert.equal(actual.reduce((count, byte, index) => count + Number(byte !== original[index]), 0), 1,
              changedPath);
            expected.set(changedPath, changed);
          }

          const before = snapshotFixtureTree(root);
          assert.deepEqual(before, expected, "input inventory and bytes");
          const result = runVerifierAt(root, resolve(root, COMMERCE_MANIFEST), SEMANTIC, COMMERCE_REVISION, options);
          assert.deepEqual(readVerifierVerdict(result, 0, name), {
            ok: true,
            manifest_sha256: COMMERCE_MANIFEST_SHA256,
            profile_kind: SEMANTIC,
            profile_revision: COMMERCE_REVISION,
          });

          const { check } = commerceGrantConsumer(root, options);
          check({ ...listed, expect }, COMMERCE_MANIFEST_SHA256);
          for (const item of unboundCases) {
            check({ ...item, expect: notBound }, COMMERCE_MANIFEST_SHA256);
          }
          assert.deepEqual(snapshotFixtureTree(root), before, "output inventory and bytes");
        } finally {
          rmSync(root, { recursive: true, force: true });
        }
      });
    }
  });
});

test("published point-query invocation conformance: positives dispatch once", () => {
  const vectorPath = "sdk/conformance/vectors/point-query-invocation.vectors.json";
  const vector = JSON.parse(read(vectorPath));
  assert.equal(vector.record_schema_version, "kix-point-query-invocation-conformance/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.profile_revision, READ_MODEL_REVISION);
  assert.equal(vector.profile_path, PROFILE_PATH);
  assert.equal(vector.manifest_path, MANIFEST_PATH);
  assert.equal(vector.method, "POST");
  assert.equal(vector.path, "/x-kix-contract-only/local-call");
  assert.equal(vector.grants, "none");
  assert.equal(vector.semantic_consumer_status, "HOLD_SEMANTIC");
  assert.equal(vector.subject_source, "reference/read_model/vectors");

  const manifestBytes = read(MANIFEST_PATH);
  const manifest = JSON.parse(manifestBytes);
  assert.equal(vector.manifest_sha256, sha256Hex(manifestBytes));
  assert.equal(vector.manifest_sha256, "3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8");
  assert.equal(manifest.profile_revision, vector.profile_revision);
  assert.equal(manifest.profile_sha256, sha256Hex(read(PROFILE_PATH)));
  const profile = JSON.parse(read(PROFILE_PATH));
  assert.equal(profile.profile_revision, vector.profile_revision);
  assert.equal(profile.grants, vector.grants);
  assert.equal(profile.profile_kind, SEMANTIC);

  assert.equal(vector.integration_gate_input, READ_MODEL_GATE_INPUT);
  assert.equal(vector.integration_gate_sha256, sha256Hex(read(vector.integration_gate_input)));
  assert.equal(vector.integration_gate_sha256, manifest.contract.integration_gate.sha256);

  // The new vector is a standalone companion and must not change pinned producer bytes.
  for (const published of [manifest, profile]) {
    assert.equal(published.vectors.some(({ path }) => path === vectorPath), false, vectorPath);
  }

  const index = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const profiles = index.profiles.filter(({ profile_revision }) => profile_revision === READ_MODEL_REVISION);
  assert.equal(profiles.length, 1);
  const [transportProfile] = profiles;
  assert.equal(transportProfile.manifest_sha256, vector.manifest_sha256);
  assert.equal(transportProfile.profile_path, vector.profile_path);
  assert.equal(transportProfile.integration_gate_input, vector.integration_gate_input);
  assert.equal(transportProfile.grants, vector.grants);
  assert.equal(transportProfile.semanticConsumerStatus, vector.semantic_consumer_status);
  const bindings = index.bindings.filter((row) =>
    row.manifest_sha256 === vector.manifest_sha256 &&
    row.method === vector.method &&
    row.path === vector.path);
  assert.equal(bindings.length, 10);
  assert.deepEqual(
    bindings.map(({ query }) => query).sort(),
    Object.keys(READ_COMMAND_MACHINES).sort(),
  );

  assert.deepEqual(vector.queries.map(({ name }) => name), Object.keys(READ_COMMAND_MACHINES));
  assert.equal(new Set(vector.queries.map(({ name }) => name)).size, 10);

  const calls = [];
  const client = createLocalCallClient({
    transport: (envelope) => {
      calls.push(structuredClone(envelope));
      return `dispatched-${calls.length}`;
    },
  });
  for (const row of vector.queries) {
    const {
      name, machine, subject_field: subjectField, body, actor, operation_id: operationId, source_ref: sourceRef,
    } = row;
    assert.ok(COMMANDS.includes(name), name);
    assert.equal(machine, READ_COMMAND_MACHINES[name], name);
    const schema = COMMAND_SCHEMAS[name];
    assert.ok(schema.required.includes(subjectField), name);
    assert.deepEqual(Object.keys(body).sort(), [...schema.required].sort(), name);

    const [sourcePath, fragment] = sourceRef.split("#");
    const sourceVector = pointerValue(JSON.parse(read(sourcePath)), `#${fragment}`);
    assert.equal(sourceVector.query, name, name);
    assert.equal(sourceVector.actor, actor, name);
    assert.deepEqual(
      body,
      { [subjectField]: sourceVector.input.subject_id, ...sourceVector.input.kwargs },
      name,
    );

    const binding = bindings.find(({ query }) => query === name);
    assert.ok(binding, name);
    assert.equal(binding.request_subject, `body.${subjectField}`, name);
    assert.equal(binding.grants, vector.grants, name);

    const envelope = { operationId, actor, action: name, body: structuredClone(body) };
    const before = calls.length;
    const result = client.invoke(envelope);
    assert.equal(calls.length, before + 1, name);
    assert.equal(result, `dispatched-${calls.length}`, name);
    assert.deepEqual(calls.at(-1), envelope, name);
    assert.deepEqual(envelope.body, body, name);
  }
  assert.equal(calls.length, 10);
});

test("published point-query invocation conformance: negatives reject before transport", () => {
  const vectorPath = "sdk/conformance/vectors/point-query-invocation.vectors.json";
  const vector = JSON.parse(read(vectorPath));
  assert.deepEqual(
    Object.fromEntries(vector.negative_cases.map(({ id, expected_sdk_code: code }) => [id, code])),
    {
      "missing-subject": "MISSING_REQUIRED",
      "unknown-subject-field": "UNKNOWN_FIELD",
      "unknown-top-level-field": "ENVELOPE_EXTRA",
      "not-bound-read": "UNKNOWN_ACTION",
    },
  );
  const casesByKind = new Map(vector.negative_cases.map((row) => [row.kind, row]));
  assert.equal(casesByKind.size, 4);

  const replaceAction = casesByKind.get("replace-action");
  assert.deepEqual([...replaceAction.names].sort(), ["list_bookings", "list_shows"]);
  const coverage = JSON.parse(read("docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json"));
  const bindings = JSON.parse(read(COMMERCE_READ_BINDINGS)).bindings;
  for (const name of replaceAction.names) {
    const rows = coverage.owner_decided_reads.filter((row) => row.name === name);
    assert.equal(rows.length, 1, name);
    assert.equal(rows[0].status, "NOT_BOUND", name);
    assert.equal(COMMANDS.includes(name), false, name);
    assert.equal(Object.hasOwn(READ_COMMAND_MACHINES, name), false, name);
    assert.equal(bindings.some((row) => row.query === name), false, name);
  }
  // Product screen reads are NOT_BOUND needs, not published protocol action names.
  assert.equal(coverage.product_reads.length, 7);
  for (const { screen_need: screenNeed, status } of coverage.product_reads) {
    assert.equal(status, "NOT_BOUND", screenNeed);
    assert.equal(COMMANDS.includes(screenNeed), false, screenNeed);
  }

  const calls = [];
  const client = createLocalCallClient({
    transport: (envelope) => calls.push(structuredClone(envelope)),
  });
  const missing = casesByKind.get("delete-body-subject");
  const unknownSubject = casesByKind.get("add-body-field");
  const unknownTopLevel = casesByKind.get("add-envelope-field");
  for (const row of vector.queries) {
    const base = {
      operationId: row.operation_id, actor: row.actor, action: row.name, body: structuredClone(row.body),
    };

    const withoutSubject = structuredClone(base);
    delete withoutSubject.body[row.subject_field];
    assert.equal(rejectionCode(() => client.invoke(withoutSubject)), missing.expected_sdk_code,
      `${row.name}: missing subject`);
    assert.equal(calls.length, 0, `${row.name}: missing subject`);

    const extraSubject = structuredClone(base);
    extraSubject.body[unknownSubject.field] = "fixture-extra";
    assert.equal(rejectionCode(() => client.invoke(extraSubject)), unknownSubject.expected_sdk_code,
      `${row.name}: unknown subject field`);
    assert.equal(calls.length, 0, `${row.name}: unknown subject field`);

    const extraTopLevel = structuredClone(base);
    extraTopLevel[unknownTopLevel.field] = "fixture-extra";
    assert.equal(rejectionCode(() => client.invoke(extraTopLevel)), unknownTopLevel.expected_sdk_code,
      `${row.name}: unknown top-level field`);
    assert.equal(calls.length, 0, `${row.name}: unknown top-level field`);

    for (const action of replaceAction.names) {
      const replaced = structuredClone(base);
      replaced.action = action;
      assert.equal(rejectionCode(() => client.invoke(replaced)), replaceAction.expected_sdk_code,
        `${row.name}: ${action}`);
      assert.equal(calls.length, 0, `${row.name}: ${action}`);
    }
  }
  assert.equal(calls.length, 0);
});

test("resale read SDK-boundary: six dedicated routes are transport-bound, not SDK actions", () => {
  const recordPath = "docs/status/RESALE_READ_SDK_BOUNDARY_V1.json";
  const vectorPath = "sdk/conformance/vectors/resale-read-sdk-boundary.vectors.json";
  const routePrefix = "/x-kix-contract-only/read/";
  const localCallPath = "/x-kix-contract-only/local-call";
  const sharedNames = ["get_listing", "get_right", "get_presentation", "get_settlement"];
  const exclusiveNames = ["list_open_listings", "get_operation_recovery"];
  const cataloguePath = "sdk/generated/catalogue.ts";

  // Derive the six routes from the live gate bytes, not from the record.
  const gateBytes = read(LIVE_GATE_PATH);
  const gate = JSON.parse(gateBytes);
  const derivedRoutes = Object.keys(gate.paths)
    .filter((path) => path.startsWith(routePrefix))
    .map((path) => {
      const name = path.slice(routePrefix.length);
      assert.match(name, /^[a-z][a-z0-9_]*$/u, path);
      assert.equal(gate.paths[path].post.operationId, name, path);
      return { name, path, operation_id: name };
    });
  assert.equal(derivedRoutes.length, 6);
  assert.equal(new Set(derivedRoutes.map(({ name }) => name)).size, 6);
  const routeNames = derivedRoutes.map(({ name }) => name);

  // Derive the ten SDK read actions from the generated catalogue.
  const readActions = Object.keys(READ_COMMAND_MACHINES);
  assert.deepEqual(readActions, [
    "get_show", "get_booking", "get_right", "get_presentation", "get_listing",
    "get_admission", "get_credential", "get_settlement", "get_credit_advance",
    "get_credit_claim",
  ]);
  assert.equal(OPENAPI_PIN.commandCount, 94);
  assert.equal(OPENAPI_PIN.coreCommandCount, 40);
  assert.equal(OPENAPI_PIN.fsmCommandCount, 44);
  assert.equal(OPENAPI_PIN.readCommandCount, 10);
  assert.equal(COMMANDS.length, 94);
  const actionSet = new Set(readActions);

  const shared = routeNames.filter((name) => actionSet.has(name)).sort();
  const exclusive = routeNames.filter((name) => !actionSet.has(name)).sort();
  assert.deepEqual(shared, [...sharedNames].sort());
  assert.deepEqual(exclusive, [...exclusiveNames].sort());

  function assertRouteNamesAreNotSdkActions(names, actions, commands, bodyMap) {
    for (const name of names) {
      if (sharedNames.includes(name)) {
        continue;
      }
      assert.equal(actions.has(name), false, `route name is an SDK action: ${name}`);
      assert.equal(commands.includes(name), false, `route name is an SDK action: ${name}`);
      assert.equal(Object.hasOwn(bodyMap, name), false, `route name is an SDK action: ${name}`);
    }
  }
  assertRouteNamesAreNotSdkActions(routeNames, actionSet, COMMANDS, ACTION_BODY_MAP);

  // The contract-only catalogue is the generator's source pin. It must not
  // contain an exclusive route name or any dedicated route path.
  const contractOnly = JSON.parse(read(OPENAPI_PATH));
  const localCallActions = contractOnly["x-kix-local-call-operations"].map(({ action }) => action);
  const schemaNames = new Set(Object.keys(contractOnly.components.schemas));
  assert.equal(localCallActions.length, 94);
  for (const name of exclusiveNames) {
    assert.equal(Object.hasOwn(contractOnly.components.schemas, name), false, name);
    assert.equal(localCallActions.includes(name), false, name);
    assert.equal(Object.hasOwn(contractOnly.paths, `${routePrefix}${name}`), false, name);
  }
  for (const name of readActions) {
    assert.equal(Object.hasOwn(contractOnly.components.schemas, name), true, name);
  }
  for (const route of derivedRoutes) {
    assert.equal(Object.hasOwn(contractOnly.paths, route.path), false, route.name);
    if (exclusiveNames.includes(route.name)) {
      assert.equal(schemaNames.has(route.name), false, route.name);
    }
  }

  // Resolve every route by transport tuple. A bare name is never enough.
  const index = JSON.parse(read(COMMERCE_READ_BINDINGS));
  const { bindings, profiles } = index;
  assert.equal(bindings.length, 16);
  const localProfile = profiles.filter(({ profile_revision }) => profile_revision === READ_MODEL_REVISION);
  const resaleProfile = profiles.filter(({ profile_revision }) => profile_revision === RESALE_REVISION);
  assert.equal(localProfile.length, 1);
  assert.equal(resaleProfile.length, 1);
  assert.equal(localProfile[0].grants, "none");
  assert.equal(localProfile[0].semanticConsumerStatus, "HOLD_SEMANTIC");
  assert.equal(resaleProfile[0].grants, "local fixture resale reads only");
  assert.equal(resaleProfile[0].manifest_sha256, sha256Hex(read(RESALE_MANIFEST)));
  assert.equal(localProfile[0].manifest_sha256, sha256Hex(read(MANIFEST_PATH)));

  for (const route of derivedRoutes) {
    const routeRows = bindings.filter((row) => row.path === route.path);
    assert.equal(routeRows.length, 1, route.name);
    const [routeRow] = routeRows;
    assert.equal(routeRow.manifest_sha256, resaleProfile[0].manifest_sha256, route.name);
    assert.equal(routeRow.method, "POST", route.name);
    assert.equal(routeRow.query, route.name, route.name);
    assert.equal(routeRow.grants, "local fixture resale reads only", route.name);
    assert.equal(bindings.some((row) =>
      row.path === route.path && row.manifest_sha256 !== resaleProfile[0].manifest_sha256), false,
    route.name);

    const localRows = bindings.filter((row) => row.path === localCallPath && row.query === route.name);
    const nameRows = bindings.filter((row) => row.query === route.name);
    if (sharedNames.includes(route.name)) {
      assert.equal(localRows.length, 1, route.name);
      assert.equal(localRows[0].manifest_sha256, localProfile[0].manifest_sha256, route.name);
      assert.equal(nameRows.length, 2, route.name);
    } else {
      assert.equal(localRows.length, 0, route.name);
      assert.equal(nameRows.length, 1, route.name);
    }
  }

  // The claim-bearing side: the record must say transport-only and refuse
  // any SDK-action, SDK-bound or promotion claim.
  const record = JSON.parse(read(recordPath));
  assert.equal(record.record_schema_version, "kix-resale-read-sdk-boundary/1");
  assert.equal(record.record_kind, "NON_NORMATIVE_SDK_BOUNDARY_CHARACTERIZATION");
  assert.equal(record.normative, false);
  assert.equal(record.recorded_boundary.kind, "RECORDED_CHARACTERIZATION");
  assert.equal(record.recorded_boundary.status, "TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION");
  assert.equal(record.recorded_boundary.generated_client_exposes_routes, false);
  assert.equal(record.recorded_boundary.promotion, "REFUSED");
  assert.deepEqual(record.grants, {
    "read-model-reference-1": "none",
    "commerce-resale-read-transport-1": "local fixture resale reads only",
    read_model_semantic_status: "HOLD_SEMANTIC",
  });
  assert.deepEqual(record.sdk_catalogue.read_actions, readActions);
  assert.equal(record.sdk_catalogue.command_count, 94);
  assert.equal(record.sdk_catalogue.core_command_count, 40);
  assert.equal(record.sdk_catalogue.fsm_command_count, 44);
  assert.equal(record.sdk_catalogue.read_action_count, 10);
  assert.equal(record.sources.integration_gate_openapi.sha256, sha256Hex(gateBytes));
  assert.equal(record.sources.contract_only_openapi.sha256, sha256Hex(read(OPENAPI_PATH)));
  assert.equal(record.sources.generated_catalogue.path, cataloguePath);
  assert.equal(record.sources.generated_catalogue.sha256, sha256Hex(read(cataloguePath)));
  assert.equal(record.sources.resale_manifest.sha256, resaleProfile[0].manifest_sha256);
  assert.equal(record.resale_read_routes.grant, resaleProfile[0].grants);
  assert.equal(record.resale_read_routes.manifest_sha256, resaleProfile[0].manifest_sha256);
  assert.deepEqual(
    record.resale_read_routes.routes.map(({ name, path, operation_id }) => ({ name, path, operation_id })),
    derivedRoutes,
  );
  for (const row of record.resale_read_routes.routes) {
    assert.equal(row.transport_only, true, row.name);
    assert.equal(row.route_bound_by_sdk_action, false, `route claimed SDK-bound: ${row.name}`);
    assert.equal(row.boundary, "TRANSPORT_BOUND_ONLY", row.name);
    assert.equal(row.shared_name_with_point_query, sharedNames.includes(row.name), row.name);
  }

  function assertBoundaryClaims(candidate) {
    assert.equal(candidate.recorded_boundary.kind, "RECORDED_CHARACTERIZATION", "boundary kind promotion refused");
    assert.equal(candidate.recorded_boundary.status, "TRANSPORT_BOUND_ONLY_NOT_SDK_ACTION",
      "boundary status promotion refused");
    assert.equal(candidate.recorded_boundary.generated_client_exposes_routes, false,
      "generated client exposes routes");
    assert.equal(candidate.recorded_boundary.promotion, "REFUSED", "promotion refused");
    assert.deepEqual(candidate.grants, {
      "read-model-reference-1": "none",
      "commerce-resale-read-transport-1": "local fixture resale reads only",
      read_model_semantic_status: "HOLD_SEMANTIC",
    }, "grant change refused");
    for (const row of candidate.resale_read_routes.routes) {
      assert.equal(row.route_bound_by_sdk_action, false, `route claimed SDK-bound: ${row.name}`);
      assert.equal(row.transport_only, true, `${row.name} transport_only`);
      assert.equal(row.boundary, "TRANSPORT_BOUND_ONLY", `${row.name} boundary`);
    }
    assert.deepEqual(
      candidate.resale_read_routes.routes.map(({ name }) => name),
      routeNames,
      "route set drift",
    );
  }
  assertBoundaryClaims(record);

  const promoted = structuredClone(record);
  promoted.recorded_boundary.promotion = "ALLOWED";
  assert.throws(() => assertBoundaryClaims(promoted), /promotion refused/);

  const statusPromoted = structuredClone(record);
  statusPromoted.recorded_boundary.status = "SDK_BOUND";
  assert.throws(() => assertBoundaryClaims(statusPromoted), /boundary status promotion refused/);

  const exposed = structuredClone(record);
  exposed.recorded_boundary.generated_client_exposes_routes = true;
  assert.throws(() => assertBoundaryClaims(exposed), /generated client exposes routes/);

  const sdkBound = structuredClone(record);
  sdkBound.resale_read_routes.routes[0].route_bound_by_sdk_action = true;
  assert.throws(() => assertBoundaryClaims(sdkBound), /route claimed SDK-bound/);

  const grantChanged = structuredClone(record);
  grantChanged.grants["read-model-reference-1"] = "read";
  assert.throws(() => assertBoundaryClaims(grantChanged), /grant change refused/);

  const droppedRoute = structuredClone(record);
  droppedRoute.resale_read_routes.routes.pop();
  assert.throws(() => assertBoundaryClaims(droppedRoute), /route set drift/);

  assert.throws(
    () => assertRouteNamesAreNotSdkActions(
      routeNames,
      new Set([...readActions, "list_open_listings"]),
      COMMANDS,
      ACTION_BODY_MAP,
    ),
    /route name is an SDK action: list_open_listings/,
  );

  // The generated client has no action for an exclusive route name.
  const calls = [];
  const client = createLocalCallClient({ transport: (envelope) => calls.push(envelope) });
  for (const name of exclusiveNames) {
    assert.equal(Object.hasOwn(READ_COMMAND_MACHINES, name), false, name);
    assert.equal(
      rejectionCode(() => client.invoke({
        operationId: "sdk-boundary-1", actor: "fixture-public", action: name, body: {},
      })),
      "UNKNOWN_ACTION",
      name,
    );
  }
  assert.equal(calls.length, 0);

  // Standalone vector: same derived sets, no manifest or profile binding.
  const vector = JSON.parse(read(vectorPath));
  assert.equal(vector.normative, false);
  assert.equal(vector.status_record, recordPath);
  assert.equal(vector.integration_gate, LIVE_GATE_PATH);
  assert.equal(vector.generated_catalogue, cataloguePath);
  assert.deepEqual(vector.sdk_read_actions, readActions);
  assert.deepEqual(vector.shared_names, sharedNames);
  assert.deepEqual(vector.exclusive_names, exclusiveNames);
  assert.deepEqual(
    vector.routes.map(({ name, path, operation_id }) => ({ name, path, operation_id })),
    derivedRoutes,
  );
  assert.deepEqual(vector.routes.map(({ shared_name_with_point_query }) => shared_name_with_point_query),
    routeNames.map((name) => sharedNames.includes(name)));
  assert.deepEqual(vector.negative_claims.map(({ id }) => id), [
    "sdk-action-binds-resale-route",
    "read-command-machines-binds-resale-route",
    "contract-only-catalogue-entry-binds-resale-route",
    "exclusive-route-name-is-sdk-action",
  ]);
  for (const path of [MANIFEST_PATH, PROFILE_PATH, RESALE_MANIFEST, RESALE_PROFILE]) {
    const published = JSON.parse(read(path));
    assert.equal(published.vectors.some(({ path: bound }) => bound === vectorPath), false, path);
  }

  // The recorded NOT_BOUND set is unchanged and contains no route name.
  const coverage = JSON.parse(read("docs/status/COMMERCE_READ_NAME_COVERAGE_V1.json"));
  const notBound = coverage.owner_decided_reads.filter(({ status }) => status === "NOT_BOUND");
  assert.deepEqual(
    record.not_bound.owner_decided_reads.map(({ name, status, owner, blocker }) => ({ name, status, owner, blocker })),
    notBound.map(({ name, status, owner, blocker }) => ({ name, status, owner, blocker })),
  );
  assert.equal(record.not_bound.product_reads.length, 7);
  assert.equal(record.not_bound.unchanged, true);
  for (const name of routeNames) {
    assert.equal(notBound.some((row) => row.name === name), false, name);
  }
});

const NUMERIC_BOUNDARY_VECTOR_PATH = "sdk/conformance/vectors/command-numeric-boundaries.vectors.json";
const SAFE_INTEGER_WINDOW = { minimum: -9007199254740991, maximum: 9007199254740991 };

function schemaTypes(property) {
  return Array.isArray(property.type) ? property.type : [property.type];
}

// Build a schema-valid body containing every declared property, required or optional.
function fullBody(schema) {
  const body = {};
  for (const key of Object.keys(schema.properties ?? {})) {
    body[key] = minimalValue(schema.properties[key], key);
  }
  return body;
}

function commandSchemaFields() {
  const rows = [];
  for (const action of COMMANDS) {
    const schema = COMMAND_SCHEMAS[action];
    for (const [field, property] of Object.entries(schema.properties ?? {})) {
      rows.push({ action, field, property, schema });
    }
  }
  return rows;
}

function integerInventoryRow({ action, field, property }) {
  return { action, field, minimum: property.minimum ?? null, maximum: property.maximum ?? null };
}

function boundedStringInventoryRow({ action, field, property, schema }) {
  return {
    action,
    field,
    minLength: property.minLength,
    maxLength: property.maxLength,
    client_domain_equality: field === "domain" && (schema.required ?? []).includes("domain"),
  };
}

function integerFieldScope(row) {
  return row.minimum === null && row.maximum === null ? "unbounded" : "bounded";
}

// JSON cannot carry -0 without losing it, so the vector names case values
// symbolically and the test constructs the exact JavaScript value here.
function resolveBoundaryValue(valueKind, row) {
  switch (valueKind) {
    case "declared-minimum":
      return row.minimum;
    case "declared-maximum":
      return row.maximum;
    case "minimum-minus-one":
      return row.minimum - 1;
    case "maximum-plus-one":
      return row.maximum + 1;
    case "safe-integer-minimum":
      return SAFE_INTEGER_WINDOW.minimum;
    case "safe-integer-maximum":
      return SAFE_INTEGER_WINDOW.maximum;
    case "safe-integer-minimum-minus-one":
      return SAFE_INTEGER_WINDOW.minimum - 1;
    case "safe-integer-maximum-plus-one":
      return SAFE_INTEGER_WINDOW.maximum + 1;
    case "fraction":
      return 1.5;
    case "numeric-string":
      return "1";
    case "boolean-true":
      return true;
    case "null":
      return null;
    case "negative-zero":
      return -0;
    case "min-length":
      return "x";
    case "max-length":
      return "x".repeat(300);
    case "min-length-minus-one":
      return "";
    case "max-length-plus-one":
      return "x".repeat(301);
    default:
      throw new Error(`unknown boundary value kind ${valueKind}`);
  }
}

function countingClient() {
  const calls = [];
  const client = createLocalCallClient({
    transport(envelope) {
      calls.push(envelope);
    },
  });
  return { calls, client };
}

function boundaryEnvelope(action, body) {
  return { operationId: "boundary-op-1", actor: "actor-1", action, body };
}

test("command numeric boundary conformance: pin and field inventory", () => {
  const vector = JSON.parse(read(NUMERIC_BOUNDARY_VECTOR_PATH));
  assert.equal(vector.record_schema_version, "kix-command-numeric-boundary-conformance/1");
  assert.equal(vector.normative, false);
  assert.equal(vector.standalone, true);
  assert.equal(vector.domain, DOMAIN);
  assert.equal(vector.grants, "none");
  assert.equal(vector.semantic_consumer_status, "HOLD_SEMANTIC");
  assert.deepEqual(vector.safe_integer_window, SAFE_INTEGER_WINDOW);
  assert.deepEqual(vector.integer_bound_semantics.unbounded_value_window, SAFE_INTEGER_WINDOW);
  assert.ok(vector.non_claims.length >= 5);
  assert.ok(vector.non_claims.some((line) => line.includes("HOLD_SEMANTIC")));

  // The pinned catalogue is the 94-action tuple: 40 core, 44 FSM, 10 point query.
  assert.equal(COMMANDS.length, 94);
  assert.equal(OPENAPI_PIN.commandCount, 94);
  assert.equal(OPENAPI_PIN.coreCommandCount, 40);
  assert.equal(OPENAPI_PIN.fsmCommandCount, 44);
  assert.equal(OPENAPI_PIN.readCommandCount, 10);
  assert.equal(Object.keys(FSM_COMMAND_MACHINES).length, 44);
  assert.equal(Object.keys(READ_COMMAND_MACHINES).length, 10);
  const fsmNames = Object.keys(FSM_COMMAND_MACHINES);
  const readNames = Object.keys(READ_COMMAND_MACHINES);
  const coreNames = COMMANDS.filter((name) => !fsmNames.includes(name) && !readNames.includes(name));
  assert.equal(coreNames.length, 40);
  assert.equal(new Set([...fsmNames, ...readNames]).size, 54);
  for (const name of fsmNames) {
    assert.equal(readNames.includes(name), false, name);
    assert.equal(COMMANDS.includes(name), true, name);
  }
  for (const name of readNames) {
    assert.equal(COMMANDS.includes(name), true, name);
  }

  // The vector pins the catalogue and every pinned source byte.
  const openapiBytes = read(OPENAPI_PATH);
  const sourceBytes = read(SOURCE_PATH);
  const fsmBytes = read(OPENAPI_PIN.fsmSourcePath);
  assert.deepEqual(vector.catalogue_pin, {
    generated_catalogue: "sdk/generated/catalogue.ts",
    command_count: COMMANDS.length,
    core_command_count: OPENAPI_PIN.coreCommandCount,
    fsm_command_count: OPENAPI_PIN.fsmCommandCount,
    read_command_count: OPENAPI_PIN.readCommandCount,
    openapi_path: OPENAPI_PATH,
    openapi_sha256: sha256Hex(openapiBytes),
    openapi_git_blob: gitBlobId(openapiBytes),
    source_path: SOURCE_PATH,
    source_sha256: sha256Hex(sourceBytes),
    source_git_blob: gitBlobId(sourceBytes),
    fsm_source_path: OPENAPI_PIN.fsmSourcePath,
    fsm_source_sha256: sha256Hex(fsmBytes),
    fsm_source_git_blob: gitBlobId(fsmBytes),
  });
  assert.equal(vector.catalogue_pin.openapi_sha256, OPENAPI_PIN.sha256);
  assert.equal(vector.catalogue_pin.openapi_git_blob, OPENAPI_PIN.gitBlob);
  assert.equal(vector.catalogue_pin.source_sha256, OPENAPI_PIN.sourceSha256);
  assert.equal(vector.catalogue_pin.fsm_source_sha256, OPENAPI_PIN.fsmSourceSha256);

  // The recorded field inventory is re-derived from the pinned schemas.
  const fields = commandSchemaFields();
  const derivedIntegers = fields
    .filter(({ property }) => schemaTypes(property).includes("integer"))
    .map(integerInventoryRow);
  const derivedStrings = fields
    .filter(({ property }) => schemaTypes(property).includes("string")
      && (property.minLength !== undefined || property.maxLength !== undefined))
    .map(boundedStringInventoryRow);
  assert.deepEqual(vector.integer_fields, derivedIntegers);
  assert.deepEqual(vector.bounded_string_fields, derivedStrings);

  const boundedIntegers = derivedIntegers.filter(({ minimum, maximum }) => minimum !== null || maximum !== null);
  const unboundedIntegers = derivedIntegers.filter(({ minimum, maximum }) => minimum === null && maximum === null);
  assert.deepEqual(vector.expected_counts, {
    integer: derivedIntegers.length,
    bounded_integer: boundedIntegers.length,
    unbounded_integer: unboundedIntegers.length,
    bounded_string: derivedStrings.length,
  });
  assert.deepEqual(vector.expected_counts, {
    integer: 99,
    bounded_integer: 41,
    unbounded_integer: 58,
    bounded_string: 177,
  });
  for (const row of boundedIntegers) {
    assert.equal(row.minimum, 0, `${row.action}.${row.field}`);
    assert.equal(row.maximum, 1000000000000, `${row.action}.${row.field}`);
  }
  for (const row of unboundedIntegers) {
    assert.equal(row.minimum, null, `${row.action}.${row.field}`);
    assert.equal(row.maximum, null, `${row.action}.${row.field}`);
  }
  for (const row of derivedStrings) {
    assert.equal(row.minLength, 1, `${row.action}.${row.field}`);
    assert.equal(row.maxLength, 300, `${row.action}.${row.field}`);
  }

  const integerActions = new Set(derivedIntegers.map(({ action }) => action));
  const stringActions = new Set(derivedStrings.map(({ action }) => action));
  const inventoryActions = new Set([...integerActions, ...stringActions]);
  assert.deepEqual(vector.inventory_action_counts, {
    integer: integerActions.size,
    bounded_string: stringActions.size,
    union: inventoryActions.size,
    core_in_union: coreNames.filter((name) => inventoryActions.has(name)).length,
    fsm_in_union: fsmNames.filter((name) => inventoryActions.has(name)).length,
    read_in_union: readNames.filter((name) => inventoryActions.has(name)).length,
  });
  assert.deepEqual(vector.inventory_action_counts, {
    integer: 50,
    bounded_string: 40,
    union: 64,
    core_in_union: 40,
    fsm_in_union: 22,
    read_in_union: 2,
  });

  assert.deepEqual(vector.integer_case_classes.map(({ id }) => id), [
    "declared-minimum",
    "declared-maximum",
    "minimum-minus-one",
    "maximum-plus-one",
    "safe-integer-minimum",
    "safe-integer-maximum",
    "safe-integer-minimum-minus-one",
    "safe-integer-maximum-plus-one",
    "fraction",
    "numeric-string",
    "boolean",
    "null",
    "negative-zero",
    "above-safe-integer",
  ]);
  assert.deepEqual(vector.string_case_classes.map(({ id }) => id), [
    "minimum-length",
    "maximum-length",
    "below-minimum-length",
    "above-maximum-length",
  ]);
  for (const entry of [...vector.integer_case_classes, ...vector.string_case_classes]) {
    if (entry.kind === "reject") {
      assert.ok(["CONSTRAINT", "WRONG_TYPE"].includes(entry.expected_sdk_code), entry.id);
    }
  }

  // Standalone companion: no manifest or profile binds this vector.
  const boundVectors = [];
  for (const directory of ["sdk/compat/manifests", "sdk/compat/profiles"]) {
    for (const entry of readdirSync(resolve(ROOT, directory))) {
      if (!entry.endsWith(".json")) {
        continue;
      }
      const document = JSON.parse(read(`${directory}/${entry}`));
      for (const reference of document.vectors ?? []) {
        boundVectors.push({ path: reference.path, source: `${directory}/${entry}` });
      }
    }
  }
  assert.equal(
    boundVectors.some(({ path }) => path === NUMERIC_BOUNDARY_VECTOR_PATH),
    false,
  );
});

test("command numeric boundary conformance: rejected values never reach transport", () => {
  const vector = JSON.parse(read(NUMERIC_BOUNDARY_VECTOR_PATH));
  assert.equal(vector.integer_fields.length, 99);
  let rejections = 0;
  for (const row of vector.integer_fields) {
    const schema = COMMAND_SCHEMAS[row.action];
    const scope = integerFieldScope(row);
    const classes = vector.integer_case_classes.filter(
      (entry) => entry.kind === "reject" && (entry.applies_to === "all" || entry.applies_to === scope),
    );
    assert.equal(classes.length, 8, `${row.action}.${row.field}`);
    for (const entry of classes) {
      const value = resolveBoundaryValue(entry.value_kind, row);
      if (entry.value_kind === "negative-zero") {
        assert.ok(Object.is(value, -0), `${row.action}.${row.field} ${entry.id}`);
      }
      const body = fullBody(schema);
      body[row.field] = value;
      const { calls, client } = countingClient();
      assert.equal(
        rejectionCode(() => client.invoke(boundaryEnvelope(row.action, body))),
        entry.expected_sdk_code,
        `${row.action}.${row.field} ${entry.id}`,
      );
      assert.equal(calls.length, 0, `${row.action}.${row.field} ${entry.id}`);
      rejections += 1;
    }
  }
  assert.equal(rejections, 99 * 8);
});

test("command numeric boundary conformance: accepted boundaries forward unchanged", () => {
  const vector = JSON.parse(read(NUMERIC_BOUNDARY_VECTOR_PATH));
  assert.equal(vector.integer_fields.length, 99);
  let dispatches = 0;
  for (const row of vector.integer_fields) {
    const scope = integerFieldScope(row);
    const classes = vector.integer_case_classes.filter(
      (entry) => entry.kind === "accept" && (entry.applies_to === "all" || entry.applies_to === scope),
    );
    assert.equal(classes.length, 2, `${row.action}.${row.field}`);
    const schema = COMMAND_SCHEMAS[row.action];
    for (const entry of classes) {
      const value = resolveBoundaryValue(entry.value_kind, row);
      assert.ok(Number.isSafeInteger(value), `${row.action}.${row.field} ${entry.id}`);
      const body = fullBody(schema);
      body[row.field] = value;
      const expected = { ...body };
      const marker = { opaque: true };
      const calls = [];
      const client = createLocalCallClient({
        transport(envelope) {
          calls.push(envelope);
          return marker;
        },
      });
      assert.equal(
        client.invoke(boundaryEnvelope(row.action, body)),
        marker,
        `${row.action}.${row.field} ${entry.id}`,
      );
      assert.equal(calls.length, 1, `${row.action}.${row.field} ${entry.id}`);
      const forwarded = calls[0];
      assert.deepEqual(Object.keys(forwarded).sort(), ["action", "actor", "body", "operationId"]);
      assert.equal(forwarded.operationId, "boundary-op-1");
      assert.equal(forwarded.actor, "actor-1");
      assert.equal(forwarded.action, row.action);
      assert.equal(forwarded.body, body);
      assert.ok(Object.is(forwarded.body[row.field], value), `${row.action}.${row.field} ${entry.id}`);
      assert.deepEqual(forwarded.body, expected);
      dispatches += 1;
    }
  }
  assert.equal(dispatches, 99 * 2);
});

test("command bounded string boundary conformance: length boundaries", () => {
  const vector = JSON.parse(read(NUMERIC_BOUNDARY_VECTOR_PATH));
  const rows = vector.bounded_string_fields;
  assert.equal(rows.length, 177);
  const domainRows = rows.filter((row) => row.client_domain_equality);
  assert.equal(domainRows.length, 40);
  assert.equal(rows.filter((row) => row.field === "domain").length, 40);
  const acceptClasses = vector.string_case_classes.filter((entry) => entry.kind === "accept");
  const rejectClasses = vector.string_case_classes.filter((entry) => entry.kind === "reject");
  assert.equal(acceptClasses.length, 2);
  assert.equal(rejectClasses.length, 2);
  let dispatches = 0;
  let rejections = 0;
  for (const row of rows) {
    const schema = COMMAND_SCHEMAS[row.action];
    const property = schema.properties[row.field];
    assert.equal(property.minLength, 1, `${row.action}.${row.field}`);
    assert.equal(property.maxLength, 300, `${row.action}.${row.field}`);
    const minValue = resolveBoundaryValue("min-length", row);
    const maxValue = resolveBoundaryValue("max-length", row);
    assert.equal(Array.from(minValue).length, row.minLength);
    assert.equal(Array.from(maxValue).length, row.maxLength);

    if (row.client_domain_equality) {
      // The client pins the domain value, so schema-valid boundary lengths of a
      // non-pinned domain are proven at validateSchema level only.
      for (const value of [minValue, maxValue]) {
        const body = fullBody(schema);
        body[row.field] = value;
        assert.doesNotThrow(
          () => validateSchema(body, schema),
          `${row.action}.${row.field} length=${Array.from(value).length}`,
        );
      }
      const body = fullBody(schema);
      const { calls, client } = countingClient();
      assert.doesNotThrow(() => client.invoke(boundaryEnvelope(row.action, body)));
      assert.equal(calls.length, 1, `${row.action}.${row.field}`);
      assert.equal(calls[0].body, body);
      assert.ok(Object.is(calls[0].body[row.field], DOMAIN));
      dispatches += 1;
      for (const value of [minValue, maxValue]) {
        const other = fullBody(schema);
        other[row.field] = value;
        const { calls: domainCalls, client: domainClient } = countingClient();
        assert.equal(
          rejectionCode(() => domainClient.invoke(boundaryEnvelope(row.action, other))),
          "DOMAIN_MISMATCH",
          `${row.action}.${row.field} schema-valid length=${Array.from(value).length}`,
        );
        assert.equal(domainCalls.length, 0, `${row.action}.${row.field} domain mismatch`);
      }
    } else {
      for (const value of [minValue, maxValue]) {
        const body = fullBody(schema);
        body[row.field] = value;
        const expected = { ...body };
        const { calls, client } = countingClient();
        assert.doesNotThrow(
          () => client.invoke(boundaryEnvelope(row.action, body)),
          `${row.action}.${row.field} length=${Array.from(value).length}`,
        );
        assert.equal(calls.length, 1, `${row.action}.${row.field}`);
        assert.equal(calls[0].body, body);
        assert.ok(Object.is(calls[0].body[row.field], value), `${row.action}.${row.field}`);
        assert.equal(typeof calls[0].body[row.field], "string");
        assert.deepEqual(calls[0].body, expected);
        dispatches += 1;
      }
    }

    for (const entry of rejectClasses) {
      const value = resolveBoundaryValue(entry.value_kind, row);
      const body = fullBody(schema);
      body[row.field] = value;
      const { calls, client } = countingClient();
      assert.equal(
        rejectionCode(() => client.invoke(boundaryEnvelope(row.action, body))),
        entry.expected_sdk_code,
        `${row.action}.${row.field} ${entry.id}`,
      );
      assert.equal(calls.length, 0, `${row.action}.${row.field} ${entry.id}`);
      rejections += 1;
    }
  }
  assert.equal(dispatches, (177 - 40) * 2 + 40);
  assert.equal(rejections, 177 * 2);
});
