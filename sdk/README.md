# KIX 비운영 TypeScript 0.x 클라이언트

안정 1.0이 아니다. 공개 배포나 레지스트리 발행물이 아니다. 운영 엔드포인트, 인증, 재시도, 전송 성공을 만들지 않는다.

이 디렉터리는 `docs/contracts/openapi/kix-protocol.contract-only.openapi.json`에서 결정적으로 생성한 로컬 호출 클라이언트다. 전송 함수는 호출자가 넣는다. base URL은 없다. 계약 전용 문서에 `servers`가 없기 때문이다.

`actor`는 참조 모형의 픽스처 문자열이다. v0.1 통합명세 §9.1의 `actorContext`는 인증·서명 검증 결과를 부르는 이름이고, 현재 Python `Core.execute`는 그 인자를 받지 않는다. 이 클라이언트는 그 Python 인자 목록(`operationId`, `actor`, `action`, `body`)을 따른다. `actor`를 인증 결과로 쓰지 않는다.

## 상거래 앱이 나중에 읽는 방법

`docs/contracts/openapi/README.md`의 소비자 규칙이다.

1. 파일 경로와 `x-kix-source.sha256`을 핀으로 고정한다. `servers`가 없으므로 base URL을 만들지 않는다.
2. 계약 전용 파일의 경로를 공개 서비스 주소로 쓰지 않는다. 개발자가 비운영 통합 관문 프로세스를 루프백에 띄운 경우에만 같은 경로가 그 프로세스의 POST를 받는다.
3. 로컬 호출 준비 형태는 `operationId`, `actor`, `action`, `body`다. `action`으로 `components.schemas`의 명령 스키마를 고른다.
4. 본문의 알려지지 않은 필드는 거절한다 (`additionalProperties: false`, `unknownFields: REJECT`).
5. `actor`를 인증 결과로 믿지 않는다. 인증 구현은 이 문서에 없다.
6. 재시도, 전송 성공, 운영 엔드포인트를 이 문서에서 추론하지 않는다.
7. 비운영 루프백 통합 관문은 아래 절이 적는다. 그 관문은 운영 엔드포인트가 아니고, 상거래 앱 결합도 아니다.

7번의 "아래 절"은 OpenAPI README의 통합 관문 절이다. 이 SDK는 그 프로세스를 띄우지 않는다.

### Scoped Commerce fixture qualification

`bootstrap-2` grants catalogue and schema binding for 84 commands (40 core and
44 FSM). `commerce-fixture-8ba7f6c-1` grants `SEMANTIC_CONFORMANCE` for the
listed synthetic in-memory fixture steps and outcomes across 28 actions at
producer `8ba7f6c36373ac0ec49246f51f7471c164ac3a28`. The other 56 actions,
unlisted contexts or steps and mismatched tuples remain `HOLD_SEMANTIC`.
The Commerce fixture grant leaves all 13 approved read names and the
proposed uncertain-operation recovery lookup at `NOT_BOUND`. External `kix-commerce-apps` acceptance
remains `UNVERIFIED`.
[Qualification table](../docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json) ·
[Semantic manifest](compat/manifests/manifest.commerce-fixture-8ba7f6c-1.json)

Run the verifier with Node 24 from the root of the historical producer file set,
with every input at its pinned path.

```sh
node sdk/compat/verify_compat.mjs \
  --manifest sdk/compat/manifests/manifest.commerce-fixture-8ba7f6c-1.json \
  --expect-kind SEMANTIC_CONFORMANCE --expect-revision commerce-fixture-8ba7f6c-1
```

The conformance suite verifies the historical `bootstrap-2` and Commerce
manifests offline. It reads the archived UTF-8 inputs from
`conformance/fixtures/bootstrap-2-inputs.json.gz` and verifies them against the
original pins. The archive contains the pinned paths that changed in this
merge, with bytes copied from the pre-merge main tree. Other inputs come from
their original paths in the checkout.

After a successful verdict, compare its `manifest_sha256` with the digest
pinned independently by the consumer. A missing or different pin yields
`HOLD_SEMANTIC` with `vector_id: null`.
[Consumer handoff](../docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.md#consumer-handoff)

Then match the producer, HTTP method and path, action, machine, operation,
subject field and body schema digest. Select the exact fixture context, step
and outcome before consuming the evidence. Keep unresolved `UNKNOWN` fenced
without polling, retry or replacement writes. The caller supplies the SDK's
transport. [Consumer lookup and offline replay](../docs/status/CONSUMER_SURFACE_BOUNDARY_MAP.md#scoped-commerce-fixture-qualification)

## 생성물

| 파일 | 역할 |
|---|---|
| `generate/generate_client.mjs` | 카탈로그를 다시 만든다 |
| `generated/catalogue.ts` | 94개 명령과 본문 스키마, FSM 기계 맵, 점 조회 기계 맵. 바이트 동일 재생성의 대상 |
| `sdk-pin.json` | OpenAPI·원본 계약의 git blob과 sha256 |
| `src/client.ts` | `createLocalCallClient({ transport })` |
| `src/jsonschema.ts` | 엄격 JSON과 스키마 부분집합 |
| `compat/` | manifest-v1, 역사 BOOTSTRAP 및 Commerce fixture profile, 현재 생산자 profile, 최소 검증기 |
| `conformance/` | 명령별 적합성과 golden vectors |

현재 생성물 `read-model-reference-1`은 94개 명령의 생산자 입력을 결합한다. v1의 `SEMANTIC_CONFORMANCE` kind를 사용하며 profile의 `grants`는 `none`이다. 확대 카탈로그의 소비자는 해당 tuple의 의미 적합성 증거가 확보될 때까지 HOLD다. `bootstrap-1`과 `bootstrap-2`는 각각 40개와 84개 명령의 역사 핀이다. [호환 manifest 형식](../docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md)

N/N−1 compatibility, production qualification, stable release, audit and User
approval remain outside the scoped grant. The consumer surface map documents
the local-call, calculator, ticket and token-tool envelopes.
[Consumer surface map](../docs/status/CONSUMER_SURFACE_BOUNDARY_MAP.md)

타입 검사는 Node 24의 타입 제거로 돌린다. `tsc`와 패키지 의존성은 없다. 지울 수 있는 구문만 쓴다.

## Manifest-v1 verifier negative vectors

`conformance/vectors/manifest-verifier-negative.vectors.json` is a companion to
the archived `bootstrap-2` manifest. It is tracked independently of the
manifest’s pinned vectors and preserves the original 56 cases plus 22 appended
single-fault cases (78 total). `conformance/conformance.test.mjs` copies the
verifier and its fixtures into a temporary root, resets the manifest,
`bootstrap-2` profile and `toolchains.json` on each iteration, applies exactly
one mutation per case to the manifest, the `bootstrap-2` profile (including
absent profile), the manifest sidecar (including a no-newline digest), or
temporary `toolchains.json` (testing a running Node major mismatch on Node 24),
and requires a non-zero exit with the exact expected error set.

Where one fault makes several checks fail, the test compares the whole error
set after sorting. The same companion file also carries a top-level
`readProfiles` block exercising both published `SEMANTIC_CONFORMANCE` read
revisions (`read-model-reference-1` and `commerce-resale-read-transport-1`,
36 revision-specific single-fault cases each, 72 total) through
`manifest-v1 verifier negative vectors reject revision-specific faults for both published read profiles`.
A companion revision-parameterized block adds three two-fault cases per revision
(profile digest drift with contract-only or integration-gate SHA-256 drift, and a
resealed grants promotion with a first-vector digest drift) through
`manifest-v1 verifier rejects two simultaneous faults with diagnostic precedence on both published read profiles`;
it requires exit 1, `ok=false`, one JSON line, the exact diagnostic set and the
§4 order (profile bytes before its OpenAPI-linked diagnostic, grants before the
vector diagnostic).
Each read-profile run checks the unmutated tuple first at its pinned manifest
SHA-256 and revision, verifies `SEMANTIC_CONFORMANCE grants drift` against the
published grants map in `compat/verify_compat.mjs`, and rejects single-fault
mutations to revision, digest, grants, `semanticConsumerStatus`, vectors,
catalogue OpenAPI bindings, command/schema digests, sidecars, forbidden
self-reference keys and profile fields without modifying any pinned repository
bytes. This companion suite supplies producer-identity evidence only; semantic
status remains `HOLD_SEMANTIC`, `read-model-reference-1` keeps `grants: "none"`,
`commerce-resale-read-transport-1` keeps `grants: "local fixture resale reads only"`,
and semantic qualification, N/N−1, production and audit qualification remain
deferred. A companion test (`manifest generator refuses a drifted core source`)
also drives `generate/generate_manifest.mjs`'s core-source SHA-256/Git-blob pin
guard inside a disposable temporary root without modifying repository outputs.

## SD1 verifier check order

JunTae's November 18 option 1 authorization (`[pt224u]`) answered the October
SD1 class C stop. See the [October stop](../docs/status/OPEN_USER_DECISIONS_20261026_SDK_COMPAT_ADDENDUM.md)
and the [owner decision record](../docs/decisions/SDK_COMPAT_CHECK_ORDER_OWNER_DECISION_20261118.md).

The current verifier checks the profile byte hash before either OpenAPI
reference. The ordered regression asserts canonical parse gating and the
contract's diagnostic sequence. See [manifest contract §4](../docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md#4-최소-검증기),
the [profile hash block](compat/verify_compat.mjs#L146-L150) and
[`manifest verifier reports failures in contract order`](conformance/conformance.test.mjs#L619).

The producer tuple records the October `OPEN` / `User` snapshot. Formal
ledger disposition belongs to JunTae. See the [producer handoff and byte evidence](../docs/status/PRODUCER_QUALIFICATION_TUPLE_V1.md#sd1-verifier-evidence-and-ledger-status).

## 재생과 검사

```bash
npm --prefix sdk run generate
python3 scripts/check_sdk_client.py
python3 scripts/check_sdk_client.py --self-test
npm --prefix sdk run conformance
npm --prefix sdk run verify-compat
```

Node는 `toolchains.json`의 `nodeMajor` 24다.

The `verify-compat` script checks `read-model-reference-1` against the gate
bytes it bound, archived at
`sdk/compat/inputs/integration-gate.read-model-reference-1.openapi.json`. The
live gate document later gained the resale read routes. The verifier still
checks the archive's Git blob and SHA-256 against the manifest. Historical
`bootstrap-2` inputs stay in `sdk/conformance/fixtures/bootstrap-2-inputs.json.gz`.
The local read transport has its own tuple and does not add commands to this
TypeScript client.
[Read transport handoff](../docs/status/COMMERCE_RESALE_READ_TRANSPORT.md)
