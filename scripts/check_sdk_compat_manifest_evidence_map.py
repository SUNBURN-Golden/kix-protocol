#!/usr/bin/env python3
"""Check bootstrap SDK manifest clause citations offline, using only stdlib.

Citation existence is not semantic coverage. Self-test mutations stay in memory;
this checker never invokes Node, generators, git or network services.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = 'docs/status/SDK_COMPAT_MANIFEST_EVIDENCE_MAP.md'
CONTRACT = 'docs/contracts/sdk/COMPATIBILITY_MANIFEST_V1.md'
VERIFIER = 'sdk/compat/verify_compat.mjs'
REPRO = 'validation/2026-10-26-plan-sdk-compat-manifest-clause-evidence/repro_c4_check_order.py'
TEST = 'sdk/conformance/conformance.test.mjs'
CHECK = 'scripts/check_sdk_client.py'
MANIFEST_GEN = 'sdk/generate/generate_manifest.mjs'
ORDER_TEST = TEST + '::manifest verifier reports failures in contract order'
NEGATIVE_TEST = TEST + '::manifest-v1 verifier negative vectors reject exactly one fault each'
MANIFEST_GEN_TEST = TEST + '::manifest generator refuses a drifted core source'
NEGATIVE_VECTORS = 'sdk/conformance/vectors/manifest-verifier-negative.vectors.json'
BOOTSTRAP_2_DIGEST = 'eec1750532d319ea06d8ae61bafa77316067088a84a9b70d20a1f6966dfba1e0'


def _format_errors(errors):
    quoted = [f'`{error}`' for error in errors]
    if len(quoted) == 1:
        return quoted[0]
    return ', '.join(quoted[:-1]) + ' and ' + quoted[-1]


def _spec(surface, op, errors, *, path=None, key=None, extra=None, pairs=None):
    errors = (errors,) if isinstance(errors, str) else tuple(errors)
    extra = {} if extra is None else dict(extra)
    if pairs is None:
        rendered = _format_errors(errors)
        if key is not None:
            container = path or surface
            pairs = (f'`{key}` in `{container}` gives {rendered}',)
        elif path is not None:
            pairs = (f'`{path}` gives {rendered}',)
        else:
            pairs = (rendered,)
    else:
        pairs = (pairs,) if isinstance(pairs, str) else tuple(pairs)
    return {
        'surface': surface,
        'op': op,
        'path': path,
        'key': key,
        'errors': errors,
        'extra': extra,
        'pairs': pairs,
    }


# Shared specs for companion cases cited on more than one clause row.
_PROFILE_REV_FORMAT = _spec(
    'manifest', 'set',
    ('profile_revision drift', 'profile_revision mismatch',
     'profile unreadable: <root>/sdk/compat/profiles/Bootstrap-2.profile.json'),
    path='profile_revision', extra={'value': 'Bootstrap-2'},
)
_PROFILE_REV_TRAVERSAL = _spec(
    'manifest', 'set',
    ('profile_revision drift', 'profile_revision mismatch',
     'profile unreadable: <root>/sdk/compat/bootstrap-2.profile.json'),
    path='profile_revision', extra={'value': '../bootstrap-2'},
)
_PROFILE_REV_BACKSLASH = _spec(
    'manifest', 'set',
    ('profile_revision drift', 'profile_revision mismatch',
     'profile unreadable: <root>/sdk/compat/profiles/sub\\bootstrap-2.profile.json'),
    path='profile_revision', extra={'value': 'sub\\bootstrap-2'},
)
_PROFILE_FILE_MISSING = _spec(
    'profile', 'absent',
    'profile unreadable: <root>/sdk/compat/profiles/bootstrap-2.profile.json',
    extra={'absent': True},
)
_PROFILE_SELF_REF_SHA256 = _spec(
    'profile', 'add',
    ('profile field set drift', 'profile self-reference field profile_sha256'),
    path='', key='profile_sha256',
)

# Each case pins surface, op, path, key, exact expect_errors, distinguishing
# vector fields (extra), and required clause-text pairs.
MANIFEST_NEGATIVE_CASES = {
    'C2-SCHEMA-VERSION': {
        'manifest-schema-version-drift': _spec(
            'manifest', 'set', 'manifest_schema_version drift',
            path='manifest_schema_version',
        ),
    },
    'C2-FIELD-SET-CLOSED': {
        'manifest-field-set-drift': _spec(
            'manifest', 'add', 'manifest field set drift',
            path='', key='unexpected',
        ),
        'manifest-missing-required-field': _spec(
            'manifest', 'delete', ('manifest field set drift', 'generator field set drift'),
            path='', key='generator',
        ),
    },
    'C2-PROFILE-REVISION': {
        'manifest-profile-revision-format-drift': _PROFILE_REV_FORMAT,
        'manifest-profile-revision-mismatch': _spec(
            'manifest', 'set',
            ('profile_revision mismatch',
             'profile unreadable: <root>/sdk/compat/profiles/bootstrap-9.profile.json'),
            path='profile_revision', extra={'value': 'bootstrap-9'},
        ),
        'manifest-profile-revision-traversal': _PROFILE_REV_TRAVERSAL,
        'profile-file-missing': _PROFILE_FILE_MISSING,
    },
    'C2-PROFILE-SHA256': {
        'manifest-profile-digest-format-drift': _spec(
            'manifest', 'set', ('profile_sha256 drift', 'profile bytes drift'),
            path='profile_sha256',
        ),
        'profile-self-reference-profile-sha256': _PROFILE_SELF_REF_SHA256,
    },
    'C2-PRODUCER': {
        'producer-field-set-drift': _spec(
            'manifest', 'add', 'producer field set drift',
            path='producer', key='unexpected',
        ),
        'producer-repository-drift': _spec(
            'manifest', 'set', 'repository drift',
            path='producer.repository',
        ),
        'producer-source-commit-drift': _spec(
            'manifest', 'set', 'source commit or tree is not a git id',
            path='producer.source_commit',
        ),
        'producer-source-tree-drift': _spec(
            'manifest', 'set', 'source commit or tree is not a git id',
            path='producer.source_tree',
        ),
        'producer-protocol-domain-drift': _spec(
            'manifest', 'set', 'protocol_domain drift',
            path='producer.protocol_domain',
        ),
        'producer-contract-schema-version-drift': _spec(
            'manifest', 'set', 'contract_schema_version drift',
            path='producer.contract_schema_version',
        ),
    },
    'C2-CONTRACT-REFS': {
        'contract-only-path-unsafe': _spec(
            'manifest', 'set', 'contract_only path drift',
            path='contract.contract_only.path', extra={'value': '../escape.json'},
        ),
        'integration-gate-path-unsafe': _spec(
            'manifest', 'set', 'integration_gate path drift',
            path='contract.integration_gate.path', extra={'value': '../escape.json'},
        ),
        'contract-only-path-mismatch': _spec(
            'manifest', 'set', ('contract_only bytes drift', 'contract-only JSON drift'),
            path='contract.contract_only.path',
            extra={'value': 'sdk/compat/manifests/manifest.bootstrap-2.json.sha256'},
        ),
        'integration-gate-path-mismatch': _spec(
            'manifest', 'set', 'integration_gate bytes drift',
            path='contract.integration_gate.path',
            extra={'value': 'docs/contracts/openapi/kix-protocol.contract-only.openapi.json'},
        ),
        'contract-only-bytes-drift': _spec(
            'manifest', 'set', ('contract_only bytes drift', 'catalogue openapi binding drift'),
            path='contract.contract_only.sha256',
        ),
        'integration-gate-bytes-drift': _spec(
            'manifest', 'set', 'integration_gate bytes drift',
            path='contract.integration_gate.sha256',
        ),
        'contract-only-git-blob-drift': _spec(
            'manifest', 'set', 'contract_only bytes drift',
            path='contract.contract_only.gitBlob',
        ),
        'integration-gate-git-blob-drift': _spec(
            'manifest', 'set', 'integration_gate bytes drift',
            path='contract.integration_gate.gitBlob',
        ),
    },
    'C2-GENERATOR': {
        'generator-field-set-drift': _spec(
            'manifest', 'add', 'generator field set drift',
            path='generator', key='unexpected',
        ),
        'generator-path-drift': _spec(
            'manifest', 'set', ('generator path drift', 'generator bytes drift'),
            path='generator.path',
        ),
        'generator-bytes-drift': _spec(
            'manifest', 'set', 'generator bytes drift',
            path='generator.sha256',
        ),
        'generator-toolchain-drift': _spec(
            'manifest', 'set', 'toolchain drift',
            path='generator.toolchain', extra={'value': 'node-25', 'toolchains_node_major': None},
        ),
        'generator-running-node-major-mismatch': _spec(
            'manifest', 'set', 'running node does not match toolchains.json',
            path='generator.toolchain', extra={'value': 'node-25', 'toolchains_node_major': 25},
        ),
    },
    'C2-SDK-OUTPUT': {
        'sdk-output-field-set-drift': _spec(
            'manifest', 'add', 'sdk_output field set drift',
            path='sdk_output', key='unexpected',
        ),
        'sdk-output-path-drift': _spec(
            'manifest', 'set', 'sdk_output path drift',
            path='sdk_output.path',
        ),
        'sdk-output-bytes-drift': _spec(
            'manifest', 'set', 'sdk_output bytes drift',
            path='sdk_output.sha256',
        ),
    },
    'C2-VECTORS': {
        'vectors-shape-not-array': _spec(
            'manifest', 'set', ('vectors drift', 'profile and manifest vectors differ'),
            path='vectors',
        ),
        'vector-field-set-drift': _spec(
            'manifest', 'add', ('vector field set drift', 'profile and manifest vectors differ'),
            path='vectors.0', key='unexpected',
        ),
        'vector-path-unsafe': _spec(
            'manifest', 'set',
            ('vector path drift: canonical-encoding', 'profile and manifest vectors differ'),
            path='vectors.0.path', extra={'value': '../other.vectors.json'},
        ),
        'vector-path-malformed': _spec(
            'manifest', 'set',
            ('vector path drift: canonical-encoding', 'profile and manifest vectors differ'),
            path='vectors.0.path', extra={'value': 7},
        ),
        'vector-path-missing-file': _spec(
            'manifest', 'set',
            ('canonical-encoding unreadable: <root>/sdk/conformance/vectors/absent.vectors.json',
             'profile and manifest vectors differ'),
            path='vectors.0.path',
            extra={'value': 'sdk/conformance/vectors/absent.vectors.json'},
        ),
        'vector-digest-drift': _spec(
            'manifest', 'set',
            ('vector bytes drift: canonical-encoding', 'profile and manifest vectors differ'),
            path='vectors.0.sha256',
        ),
    },
    'C2-SIDECAR': {
        'sidecar-missing': _spec(
            'sidecar', 'sidecar',
            'manifest sidecar unreadable: <root>/sdk/compat/manifests/manifest.bootstrap-2.json.sha256',
            extra={'absent': True},
        ),
        'sidecar-form-drift': _spec(
            'sidecar', 'sidecar', 'manifest sidecar form drift',
            extra={'text': 'NOT-A-DIGEST\n'},
        ),
        'sidecar-missing-newline': _spec(
            'sidecar', 'sidecar', 'manifest sidecar form drift',
            extra={'text': BOOTSTRAP_2_DIGEST},
        ),
        'sidecar-digest-drift': _spec(
            'sidecar', 'sidecar', 'manifest sidecar digest drift',
            extra={'text': '0' * 64 + '\n'},
        ),
        'sidecar-repeats-manifest-field': _spec(
            'sidecar', 'sidecar',
            ('manifest sidecar digest drift', 'manifest contains its sidecar digest'),
            extra={'from': 'profile_sha256'},
        ),
    },
    'C2-FORBIDDEN-KEYS': {
        'manifest-self-reference-manifest-digest': _spec(
            'manifest', 'add', ('manifest field set drift', 'self-reference field manifest_digest'),
            path='', key='manifest_digest',
        ),
        'manifest-self-reference-manifest-sha256': _spec(
            'manifest', 'add', ('manifest field set drift', 'self-reference field manifest_sha256'),
            path='', key='manifest_sha256',
        ),
        'manifest-self-reference-final-commit': _spec(
            'manifest', 'add', ('manifest field set drift', 'self-reference field final_commit'),
            path='', key='final_commit',
        ),
        'manifest-self-reference-delivery-head': _spec(
            'manifest', 'add', ('manifest field set drift', 'self-reference field delivery_head'),
            path='', key='delivery_head',
        ),
        'manifest-self-reference-consumer-head': _spec(
            'manifest', 'add', ('manifest field set drift', 'self-reference field consumer_head'),
            path='', key='consumer_head',
        ),
    },
    'C3-PROFILE-PATH': {
        'manifest-profile-revision-format-drift': _PROFILE_REV_FORMAT,
        'manifest-profile-revision-traversal': _PROFILE_REV_TRAVERSAL,
        'manifest-profile-revision-backslash': _PROFILE_REV_BACKSLASH,
        'profile-file-missing': _PROFILE_FILE_MISSING,
    },
    'C3-PROFILE-FIELDS': {
        'profile-field-set-drift': _spec(
            'profile', 'add', 'profile field set drift',
            path='', key='unexpected',
        ),
        'profile-missing-field': _spec(
            'profile', 'delete', 'profile field set drift',
            path='', key='non_claims',
        ),
    },
    'C3-GRANTS': {
        'profile-grants-drift': _spec(
            'profile', 'set', 'BOOTSTRAP grants drift',
            path='grants', extra={'value': 'other-grants'},
            pairs=('`grants` gives `BOOTSTRAP grants drift`', '`other-grants`'),
        ),
        'profile-grants-semantic-none': _spec(
            'profile', 'set', 'BOOTSTRAP grants drift',
            path='grants', extra={'value': 'none'},
            pairs=('`grants` gives `BOOTSTRAP grants drift`', '`none`'),
        ),
    },
    'C3-SCHEMA-DIGESTS': {
        'catalogue-openapi-binding-drift': _spec(
            'profile', 'set', 'catalogue openapi binding drift',
            path='catalogue.openapi_path',
        ),
        'catalogue-openapi-sha256-drift': _spec(
            'profile', 'set', 'catalogue openapi binding drift',
            path='catalogue.openapi_sha256',
        ),
        'schema-digest-map-drift': _spec(
            'profile', 'delete', 'schema digest map drift',
            path='catalogue.schema_digests', key='abort_effect',
        ),
        'schema-digest-map-extra': _spec(
            'profile', 'add', 'schema digest map drift',
            path='catalogue.schema_digests', key='unexpected_command',
        ),
        'schema-digest-value-drift': _spec(
            'profile', 'set', 'schema digest drift: abort_effect',
            path='catalogue.schema_digests.abort_effect',
        ),
    },
    'C3-PROFILE-NO-SELF-REF': {
        'profile-self-reference-profile-sha256': _PROFILE_SELF_REF_SHA256,
        'profile-self-reference-commit': _spec(
            'profile', 'add', ('profile field set drift', 'profile self-reference field commit'),
            path='', key='commit',
        ),
        'profile-self-reference-final-commit': _spec(
            'profile', 'add',
            ('profile field set drift', 'profile self-reference field final_commit'),
            path='', key='final_commit',
        ),
    },
}
TEST_BINDINGS = {
    'C5-SOURCE-PIN-GUARD': {
        'test': MANIFEST_GEN_TEST,
        'diagnostic': 'protocol_contract.json drifted from the core pin',
        'source': MANIFEST_GEN,
        'anchors': (
            CHECK + '::source_pin_errors',
            MANIFEST_GEN + '::EXPECTED_SOURCE_SHA256',
        ),
    },
}
ENCODING_TEST = TEST + '::manifest, profile, vector and OpenAPI bytes keep their contract encodings'
CATALOGUE_TEST = TEST + '::historical and current profile catalogues stay sorted with their declared command counts'
NON_CLAIMS_TEST = TEST + '::historical bootstrap profiles disclaim semantic, N/N-1, production, audit and approval grants'
GENERATION_OUTSET_TEST = (TEST + '::manifest generation emits only the read-model-reference-1 triple '
                          'and leaves historical revisions byte-identical')
# Rows whose clause is bound to a named conformance test and literal test
# anchors. A citation alone is not enough: the anchors must still be present.
ROW_TEST_BINDINGS = {
    'C1-APPLIES-TO': {
        'test': ENCODING_TEST,
        'anchors': (
            'canonicalStringify(parseStrict(manifestBytes))',
            'JSON.stringify(JSON.parse(text))',
        ),
    },
    'C3-CATALOGUE-COUNTS': {
        'test': CATALOGUE_TEST,
        'anchors': (
            'profile.catalogue.schema_digests',
            'compareCodePoints',
            'command_set_sha256',
        ),
    },
    'C3-NON-CLAIMS': {
        'test': NON_CLAIMS_TEST,
        'anchors': (
            'no semantic qualification',
            'no N/N-1 qualification',
            'no production qualification',
            'not audit or approval evidence',
        ),
    },
    'C5-B1-NOT-REGENERATED': {
        'test': GENERATION_OUTSET_TEST,
        'anchors': ('filesUnder(outputRoot)',),
    },
    'C5-NO-REWRITE-OLD-MANIFEST': {
        'test': GENERATION_OUTSET_TEST,
        'anchors': ('HISTORICAL_PATHS', 'sha256Hex(read(path))'),
    },
}
ORDER_ANCHORS = (
    b'manifest = parseStrict(manifestBytes)',
    b'errors.push("manifest field set drift")',
    b'errors.push("unknown profile_kind")',
    b'errors.push("profile bytes drift")',
    b'errors.push(`${label} bytes drift`)',
    b'errors.push("toolchain drift")',
    b'errors.push("generator bytes drift")',
    b'errors.push("sdk_output bytes drift")',
    b'errors.push(`vector bytes drift: ${vector.name}`)',
    b'errors.push("manifest sidecar digest drift")',
)
VECTORS = {
    NEGATIVE_VECTORS,
    'sdk/conformance/vectors/canonical-encoding.vectors.json',
    'sdk/conformance/vectors/mixed-input.vectors.json',
}
CODE = {VERIFIER, 'sdk/generate/generate_client.mjs',
        'sdk/generate/generate_manifest.mjs', 'sdk/package.json'}
JSON_FILES = {f'sdk/compat/{folder}/{name}.json'
              for rev in ('bootstrap-1', 'bootstrap-2')
              for folder, name in (('manifests', f'manifest.{rev}'),
                                   ('profiles', f'{rev}.profile'))}
EXPECTED = {'C1-PROFILE-NAME': (1, 'kix-canonical-json/1'),
 'C1-OBJECT-FORM': (1, '키를 유니코드 코드 포인트 순으로 정렬'),
 'C1-ARRAY-ORDER': (1, '요소 순서는 유지'),
 'C1-STRING-ESCAPE': (1, '`JSON.stringify` 이스케이프'),
 'C1-NUMBER-FORM': (1, '선행 0, `-0`, 소수, 지수 표기 없음'),
 'C1-INT-RANGE-BOUNDS': (1, '`-9007199254740991` 이상 `9007199254740991` 이하'),
 'C1-NO-FINAL-NEWLINE': (1, '마지막 newline 없음'),
 'C1-DEPTH-LIMIT': (1, '검증기 구현 한도 32'),
 'C1-APPLIES-TO': (1, '정규 형식은 manifest, profile, golden vector에 적용'),
 'C1-PARSESTRICT-BODIES': (1, '명령 본문을 바이트로 읽을 때는 `parseStrict`'),
 'C1-R-DUPLICATE-KEY': (1, '`duplicate-key`'),
 'C1-R-UNSORTED-KEYS': (1, '`unsorted-keys`'),
 'C1-R-NON-INTEGER': (1, '`non-integer`'),
 'C1-R-INTEGER-RANGE': (1, '`integer-range`'),
 'C1-R-TRUNCATED': (1, '`truncated`'),
 'C1-R-TRAILING-BYTES': (1, '`trailing-bytes`'),
 'C1-R-WHITESPACE': (1, '`whitespace`'),
 'C1-R-INVALID-UTF8': (1, '`invalid-utf8`'),
 'C2-SCHEMA-VERSION': (2, 'kix-compat-manifest/1'),
 'C2-FIELD-SET-CLOSED': (2, '다른 키는 거부'),
 'C2-PROFILE-KIND': (2, '`BOOTSTRAP` 또는 `SEMANTIC_CONFORMANCE`'),
 'C2-PROFILE-REVISION': (2, '프로파일 파일을 찾지 못하면 거절'),
 'C2-PROFILE-SHA256': (2, 'profile 파일 바이트의 SHA-256'),
 'C2-PRODUCER': (2,
                 '`repository`, `source_commit`, `source_tree`, `protocol_domain`, '
                 '`contract_schema_version`'),
 'C2-CONTRACT-REFS': (2, '각각 `path`, `gitBlob`, `sha256`'),
 'C2-GENERATOR': (2, '`toolchain` (`node-24`)'),
 'C2-SDK-OUTPUT': (2, '생성 카탈로그의 `path`, `sha256`'),
 'C2-VECTORS': (2, '`{name, path, sha256}` 배열'),
 'C2-SOURCE-REFS': (2, '`bootstrap-1`의 `extension_profile`은 `false`'),
 'C2-B1-SOURCE-PIN': (2, '7481b0e16ce9b903abbffa62249bb91cd9e63cfe'),
 'C2-B2-SOURCE-PIN': (2, 'c2cde86e21a6e5ba6f24a56548636db6d0a34c6f'),
 'C2-SIDECAR': (2, '소문자 hex와 newline으로만 둔다'),
 'C2-FORBIDDEN-KEYS': (2,
                       '`manifest_digest`, `manifest_sha256`, `final_commit`, `delivery_head`, '
                       '`consumer_head`'),
 'C3-PROFILE-PATH': (3, 'sdk/compat/profiles/<profile_revision>.profile.json'),
 'C3-PROFILE-FIELDS': (3, '`catalogue`, `vectors`, `grants`, `non_claims`만 가진다'),
 'C3-GRANTS': (3, '`catalogue-schema-binding only`'),
 'C3-CATALOGUE-COUNTS': (3, '정렬한 84개 명령'),
 'C3-SCHEMA-DIGESTS': (3, '명령별 스키마 digest와 OpenAPI 경로·sha256'),
 'C3-PROFILE-NO-SELF-REF': (3, 'profile에 `profile_sha256`, commit, 최종 HEAD를 넣지 않는다'),
 'C3-NON-CLAIMS': (3, '감사·승인을 부여하지 않는다고 적는다'),
 'C3-SEMANTIC-KIND-DEFERRED': (3, '후속 `contract-compatibility-profile`의 일'),
 'C4-CLI': (4, '[--expect-kind K] [--expect-revision R]'),
 'C4-CHECK-ORDER': (4, 'profile 바이트 해시, 두 OpenAPI 파일'),
 'C4-FAIL-CLOSED-EXIT': (4, '0이 아닌 상태로 끝난다'),
 'C4-JSON-ONE-LINE': (4, '판정은 JSON 한 줄이다'),
 'C4-READ-ONLY-NO-ANCESTRY': (4, '검증기는 읽기 전용이다'),
 'C5-GENERATE-CLIENT': (5, 'sdk/generate/generate_client.mjs'),
 'C5-GENERATE-MANIFEST': (5, '`read-model-reference-1` profile·manifest·sidecar를 만든다'),
 'C5-B1-NOT-REGENERATED': (5, '역사 핀으로 두고 다시 생성하지 않는다'),
 'C5-SOURCE-PIN-GUARD': (5, 'ed827de1a8bfe7c48612473965793dcaab65137e575f862761fd160f77ae4c1e'),
 'C5-NO-REWRITE-OLD-MANIFEST': (5, '새 바이트에 이전 manifest를 다시 쓰지 않는다')}

LOCKED_BLOBS = {
    'runtime/crates/kix-kernel/src/lib.rs': '69564b166f0c27f9af5d8422f0a466b18d74c20f',
    'runtime/crates/kix-kernel/tests/quarantine_capacity.rs': 'b607996c83a119c349f1cc90469ac1ba82764e20',
}
HEADINGS = ('## 1. Scope', '## 2. Map',
            '## 3. Contract discrepancies (AGENTS §8 class C)',
            '## 4. Characterizations (AGENTS §8 class B)', '## 5. Non-claims')
HEADER = ['ID', 'Section', 'Clause', 'Evidence', 'Status', 'Gap', 'Owner']
SECTION, CLAUSE, EVIDENCE, STATUS, GAP, OWNER = range(1, 7)
STATUSES = ('COVERED', 'PARTIAL', 'NOT_COVERED')
OWNERS = {'p-sdk follow-up', 'contract-compatibility-profile', 'User', 'none'}
NON_CLAIMS = ('no semantic conformance', 'no N/N−1', 'no production fitness',
              'catalogue-schema-binding only', 'no regeneration',
              'no verifier ordering', 'no waiver', 'no policy value')
CITATION = re.compile(r'`([^`]+)`')
CITE_CELL = re.compile(r'`[^`]+`(?:,\s*`[^`]+`)*')


def split_row(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def _row_line(text, ident):
    return next(line for line in text.splitlines()
                if line.startswith('|') and split_row(line)[0] == ident)


def _with_cell(text, ident, col, value):
    line = _row_line(text, ident)
    cells = split_row(line)
    cells[col] = value
    return text.replace(line, '| ' + ' | '.join(cells) + ' |', 1)


def section_text(text, heading):
    if text.splitlines().count(heading) != 1:
        return None
    return re.split(r'^## ', text.split(heading, 1)[1].removeprefix('\n'),
                    maxsplit=1, flags=re.M)[0]


def table_rows(text, problems):
    section = section_text(text, HEADINGS[1])
    if section is None:
        return []
    cells = [split_row(line) for line in section.splitlines() if line.startswith('|')]
    if cells.count(HEADER) != 1:
        problems.append('bad table header')
    return [r for r in cells if r != HEADER and
            not all(re.fullmatch(r'[-:]+', c) for c in r)]


def normalized(text):
    return ' '.join(text.split())


def git_blob_sha(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def negative_case_problem(document, matches, expected):
    if expected is None:
        return 'companion case is not bound to this row'
    if not matches:
        return 'missing vector case'
    if len(matches) != 1:
        return 'vector case is not unique'
    if document.get('expect') != {'kind': 'BOOTSTRAP', 'revision': 'bootstrap-2'}:
        return 'expected BOOTSTRAP bootstrap-2 vector context'
    case = matches[0]
    actual = (
        case.get('surface'),
        case.get('op'),
        case.get('path'),
        case.get('key'),
        case.get('expect_errors'),
    )
    want = (
        expected['surface'],
        expected['op'],
        expected['path'],
        expected['key'],
        list(expected['errors']),
    )
    if actual != want:
        return (
            f"expected {expected['surface']} {expected['op']} at {expected['path']}, "
            f"key={expected['key']!r}, with diagnostics {list(expected['errors'])!r}"
        )
    for field, want_value in expected['extra'].items():
        if case.get(field) != want_value:
            return f'expected {field}={want_value!r}, got {case.get(field)!r}'
    return None


def find_problems(map_text, contract, root=ROOT, files=None):
    """Inject repo-relative bytes/None via files without any disk mutation."""
    files = {} if files is None else files
    cache, problems = {}, []

    def read(path):
        if path in files:
            return files[path]
        if path not in cache:
            try:
                cache[path] = (root / path).read_bytes()
            except OSError:
                cache[path] = None
        return cache[path]

    for path, want in LOCKED_BLOBS.items():
        data = read(path)
        if data is None or git_blob_sha(data) != want:
            problems.append('locked blob mismatch: ' + path)
    for heading in HEADINGS:
        if map_text.splitlines().count(heading) != 1:
            problems.append('expected one section: ' + heading)
    headings = list(re.finditer(r'^## ([^\n]+)', contract, re.M))
    numbers, sections = [], {}
    for index, match in enumerate(headings):
        number = re.fullmatch(r'(\d+)\. .+', match[1])
        if number is None:
            problems.append('unmapped contract heading: ' + match[1])
            continue
        number = int(number[1])
        numbers.append(number)
        sections[number] = contract[match.end():
            headings[index + 1].start() if index + 1 < len(headings) else len(contract)]
    if numbers != list(range(1, 6)):
        problems.append('contract headings must be exactly 1..5 in order')
    for ident, (number, anchor) in EXPECTED.items():
        if normalized(anchor) not in normalized(sections.get(number, '')):
            problems.append(ident + ': contract anchor is gone')

    def citations(ident, cell):
        if cell != 'none' and not CITE_CELL.fullmatch(cell):
            problems.append(ident + ': bad evidence-cell grammar')
        cites = CITATION.findall(cell)
        executable = False
        for cite in cites:
            path, sep, name = cite.partition('::')
            where = ident + ': ' + cite
            if (Path(path).is_absolute() or '\\' in path or
                    any(p in ('', '.', '..') for p in path.split('/'))):
                problems.append(where + ' is not repo-relative')
                continue
            if path.startswith('reference/'):
                problems.append(where + ' is forbidden reference')
                continue
            if path not in {TEST, CHECK} | VECTORS | CODE | JSON_FILES:
                problems.append(where + ' is outside evidence paths')
                continue
            if not sep or not name.strip():
                problems.append(where + ' needs a nonempty symbol')
                continue
            data = read(path)
            if data is None:
                problems.append(where + ' file missing')
                continue
            try:
                source = data.decode('utf-8')
            except UnicodeDecodeError:
                problems.append(where + ' is not UTF-8')
                continue
            valid = False
            if path == TEST:
                valid = bool(re.search(r'^test\(' + re.escape(json.dumps(name)) + r'\s*,', source, re.M))
                diagnostic = 'missing cited test'
                executable |= valid
            elif path == CHECK:
                valid = bool(re.fullmatch(r'[A-Za-z_]\w*', name) and
                             re.search(r'^def ' + re.escape(name) + r'\(', source, re.M))
                diagnostic = 'missing cited def'
                executable |= valid
            elif path in VECTORS or path in JSON_FILES:
                diagnostic = 'missing vector case' if path in VECTORS else 'missing JSON key'
                try:
                    document = json.loads(source)
                    if path in VECTORS:
                        matches = [case for case in document['cases'] if case['name'] == name]
                        if path == NEGATIVE_VECTORS:
                            expected = MANIFEST_NEGATIVE_CASES.get(ident, {}).get(name)
                            diagnostic = negative_case_problem(document, matches, expected)
                            valid = diagnostic is None
                        else:
                            valid = bool(matches)
                        executable |= valid
                    else:
                        valid = isinstance(document, dict) and name in document
                except (ValueError, KeyError, TypeError):
                    valid = False
            else:
                valid = name in source
                diagnostic = 'missing code anchor'
            if not valid:
                problems.append(where + ': ' + diagnostic)
        return cites, executable

    rows = table_rows(map_text, problems)
    ids = [r[0] for r in rows]
    for ident in EXPECTED:
        if ident not in ids:
            problems.append('missing row: ' + ident)
        elif ids.count(ident) != 1:
            problems.append('duplicated row: ' + ident)
    for ident in sorted(set(ids) - EXPECTED.keys()):
        problems.append('invented row: ' + ident)
    present = {r[SECTION] for r in rows if len(r) == len(HEADER)}
    for number in range(1, 6):
        if '§' + str(number) not in present:
            problems.append('missing section coverage: §' + str(number))
    counts = dict.fromkeys(STATUSES, 0)
    for cells in rows:
        ident = cells[0]
        if len(cells) != len(HEADER):
            problems.append(ident + ': expected seven cells')
            continue
        if ident not in EXPECTED:
            continue
        if cells[SECTION] != '§' + str(EXPECTED[ident][0]) or not cells[CLAUSE]:
            problems.append(ident + ': section/clause mismatch')
        cites, executable = citations(ident, cells[EVIDENCE])
        status, gap, owner = cells[STATUS:OWNER + 1]
        if not gap or '`' in gap:
            problems.append(ident + ': Gap must be nonempty text without backticks')
        if owner not in OWNERS:
            problems.append(ident + ': unknown owner: ' + owner)
        if status not in STATUSES:
            problems.append(ident + ': bad status')
        else:
            counts[status] += 1
            if status == 'COVERED' and (not executable or gap != 'none' or owner != 'none'):
                problems.append(ident + ': COVERED needs executable evidence and no gap/owner')
            if status == 'PARTIAL' and (not cites or gap == 'none' or owner == 'none'):
                problems.append(ident + ': PARTIAL needs citations, gap and owner')
            if status == 'NOT_COVERED' and (cells[EVIDENCE] != 'none' or gap == 'none' or owner == 'none'):
                problems.append(ident + ': NOT_COVERED needs no evidence, gap and owner')
        if ident == 'C4-CHECK-ORDER' and (status != 'COVERED' or ORDER_TEST not in cites):
            problems.append(ident + ': requires COVERED and the order regression citation')
        if ident in MANIFEST_NEGATIVE_CASES:
            if status != 'COVERED' or NEGATIVE_TEST not in cites:
                problems.append(ident + ': requires COVERED and the manifest negative-vector test citation')
            prefix = NEGATIVE_VECTORS + '::'
            names = {cite.removeprefix(prefix) for cite in cites if cite.startswith(prefix)}
            expected = MANIFEST_NEGATIVE_CASES[ident]
            for name in sorted(expected.keys() - names):
                problems.append(f'{ident}: missing companion citation {name}')
            clause = normalized(cells[CLAUSE])
            for name, spec in expected.items():
                if any(pair not in clause for pair in spec['pairs']):
                    problems.append(f'{ident}: missing field/diagnostic pair for {name}')
        if ident in TEST_BINDINGS:
            binding = TEST_BINDINGS[ident]
            if status != 'COVERED' or binding['test'] not in cites:
                problems.append(f"{ident}: requires COVERED and test citation {binding['test']}")
            for anchor in binding['anchors']:
                if anchor not in cites:
                    problems.append(f'{ident}: missing required anchor {anchor}')
            diagnostic = binding['diagnostic']
            if f'`{diagnostic}`' not in normalized(cells[CLAUSE]):
                problems.append(f'{ident}: missing diagnostic `{diagnostic}` in clause')
            for relpath in (binding['source'], TEST):
                raw = read(relpath)
                if raw is not None and diagnostic.encode('utf-8') not in raw:
                    problems.append(f'{ident}: diagnostic `{diagnostic}` missing from {relpath}')
        if ident in ROW_TEST_BINDINGS:
            binding = ROW_TEST_BINDINGS[ident]
            if status != 'COVERED' or binding['test'] not in cites:
                problems.append(
                    f"{ident}: requires COVERED and test citation {binding['test']}")
            test_raw = read(TEST)
            try:
                test_source = test_raw.decode('utf-8') if test_raw is not None else ''
            except UnicodeDecodeError:
                test_source = ''
            for anchor in binding['anchors']:
                if anchor not in test_source:
                    problems.append(f'{ident}: missing required test anchor {anchor}')
        if ident == 'C3-SEMANTIC-KIND-DEFERRED':
            if owner != 'contract-compatibility-profile':
                problems.append(ident + ': owner must stay contract-compatibility-profile')
            if status != 'NOT_COVERED':
                problems.append(ident + ': status must stay NOT_COVERED')
    want = 'Counts: rows=%d ' % len(rows) + ' '.join('%s=%d' % (s, counts[s]) for s in STATUSES)
    if [line for line in map_text.splitlines() if line.startswith('Counts:')] != [want]:
        problems.append('counts mismatch: expected ' + want)
    class_c = section_text(map_text, HEADINGS[2]) or ''
    for cite in (VERIFIER, REPRO):
        if '`' + cite + '`' not in class_c:
            problems.append('missing check-order resolution citation: ' + cite)
        if read(cite) is None:
            problems.append('check-order resolution file missing: ' + cite)
    source = read(VERIFIER) or b''
    offsets = [source.find(anchor) for anchor in ORDER_ANCHORS]
    if offsets[0] < 0 or any(a >= b for a, b in zip(offsets, offsets[1:])):
        problems.append('C4-CHECK-ORDER: verifier stage anchors missing or out of order')
    class_b = section_text(map_text, HEADINGS[3]) or ''
    for reason in ('depth', 'non-canonical', 'invalid-string', 'unsupported-value'):
        if '`' + reason + '`' not in class_b:
            problems.append('missing class-B reason: ' + reason)
    for phrase in NON_CLAIMS:
        if phrase not in (section_text(map_text, HEADINGS[4]) or ''):
            problems.append('missing non-claim: ' + phrase)
    return problems


def self_test(map_text, contract):
    """Each negative must produce its own diagnostic, not merely fail."""
    ident = 'C1-PROFILE-NAME'
    good = '`' + TEST + '::injected positive title`'
    injected = {TEST: (ROOT / TEST).read_bytes() + b'\ntest("injected positive title", () => {});\n'}
    if find_problems(_with_cell(map_text, ident, EVIDENCE, good), contract, files=injected):
        print('self-test: injected positive rejected', file=sys.stderr)
        return 1
    cases = []

    def case(label, text=map_text, source=contract, files=None, reason=''):
        cases.append((label, text, source, files, reason))

    def cell(label, row, col, value, reason):
        case(label, _with_cell(map_text, row, col, value), reason=reason)

    line = _row_line(map_text, ident)
    for label, text, reason in (
        ('duplicate clause ID', map_text.replace(line, line + '\n' + line), 'duplicated row: ' + ident),
        ('missing clause', map_text.replace(line + '\n', ''), 'missing row: ' + ident),
        ('invented clause', map_text.replace(ident, 'C1-INVENTED'), 'invented row: C1-INVENTED'),
        ('wrong count', re.sub(r'Counts: rows=\d+', 'Counts: rows=999', map_text), 'counts mismatch'),
        ('bad header', map_text.replace('| Evidence |', '| Tests |'), 'bad table header'),
        ('wrong row width', map_text.replace(line, line + ' extra |'), 'expected seven cells'),
        ('duplicate counts', map_text + '\nCounts: rows=999\n', 'counts mismatch'),
    ):
        case(label, text, reason=reason)
    for label, value, reason in (
        ('missing cited test', '`' + TEST + '::fabricated title`', 'missing cited test'),
        ('non-test helper', '`' + TEST + '::runVerifier`', 'missing cited test'),
        ('missing vector case', '`sdk/conformance/vectors/canonical-encoding.vectors.json::absent`', 'missing vector case'),
        ('missing def', '`' + CHECK + '::absent`', 'missing cited def'),
        ('missing JSON key', '`sdk/compat/profiles/bootstrap-2.profile.json::absent`', 'missing JSON key'),
        ('missing code anchor', '`' + VERIFIER + '::absent anchor`', 'missing code anchor'),
        ('absolute path', '`/tmp/probe::test`', 'not repo-relative'),
        ('traversal path', '`sdk/../probe::test`', 'not repo-relative'),
        ('reference path', '`reference/v0.3-rc1/probe::test`', 'forbidden reference'),
        ('outside path', '`scripts/other.py::test`', 'outside evidence paths'),
        ('bare path', '`' + TEST + '`', 'needs a nonempty symbol'),
        ('empty symbol', '`' + TEST + '::`', 'needs a nonempty symbol'),
        ('prose in citations', '`' + TEST + '::canonical encoding vectors` extra', 'bad evidence-cell grammar'),
        ('covered anchors only', '`' + VERIFIER + '::profile bytes drift`', 'COVERED needs executable'),
    ):
        cell(label, ident, EVIDENCE, value, reason)
    for label, row, col, value, reason in (
        ('NOT_COVERED cites tests', 'C3-SEMANTIC-KIND-DEFERRED', EVIDENCE,
         '`' + TEST + '::canonical encoding vectors`', 'NOT_COVERED needs no evidence'),
        ('PARTIAL without owner', 'C1-PARSESTRICT-BODIES', OWNER, 'none', 'PARTIAL needs'),
        ('PARTIAL without gap', 'C1-PARSESTRICT-BODIES', GAP, 'none', 'PARTIAL needs'),
        ('PARTIAL without evidence', 'C1-PARSESTRICT-BODIES', EVIDENCE, 'none', 'PARTIAL needs'),
        ('unknown owner', ident, OWNER, 'Somebody', 'unknown owner'),
        ('covered gap', ident, GAP, 'unfinished', 'COVERED needs'),
        ('covered owner', ident, OWNER, 'User', 'COVERED needs'),
        ('covered no evidence', ident, EVIDENCE, 'none', 'COVERED needs'),
        ('uncovered no gap', 'C3-SEMANTIC-KIND-DEFERRED', GAP, 'none', 'NOT_COVERED needs'),
        ('uncovered no owner', 'C3-SEMANTIC-KIND-DEFERRED', OWNER, 'none', 'NOT_COVERED needs'),
        ('empty gap', ident, GAP, '', 'Gap must be nonempty'),
        ('gap citation', ident, GAP, '`unfinished`', 'Gap must be nonempty'),
        ('wrong section', ident, SECTION, '§5', 'section/clause mismatch'),
        ('empty clause', ident, CLAUSE, '', 'section/clause mismatch'),
        ('unknown status', ident, STATUS, 'OPEN', 'bad status'),
        ('order status pin', 'C4-CHECK-ORDER', STATUS, 'PARTIAL', 'requires COVERED'),
        ('order regression citation', 'C4-CHECK-ORDER', EVIDENCE,
         '`' + TEST + '::canonical encoding vectors`', 'requires COVERED and the order regression citation'),
        ('semantic owner pin', 'C3-SEMANTIC-KIND-DEFERRED', OWNER, 'User', 'owner must stay'),
        ('semantic status pin', 'C3-SEMANTIC-KIND-DEFERRED', STATUS, 'PARTIAL', 'status must stay NOT_COVERED'),
    ):
        cell(label, row, col, value, reason)
    for heading in HEADINGS:
        case('missing heading ' + heading, map_text.replace(heading, 'omitted'), reason='expected one section: ' + heading)
        case('duplicate heading ' + heading, map_text + '\n' + heading + '\n', reason='expected one section: ' + heading)
    for path in (VERIFIER, REPRO):
        case('check-order resolution citation ' + path,
             map_text.replace('`' + path + '`', 'omitted'),
             reason='missing check-order resolution citation: ' + path)
    for phrase in NON_CLAIMS:
        # Mutate only the non-claims section, preserving scope/table references.
        prefix, tail = map_text.split(HEADINGS[4], 1)
        case('non-claim ' + phrase, prefix + HEADINGS[4] + tail.replace(phrase, 'omitted'), reason='missing non-claim: ' + phrase)
    for reason in ('depth', 'non-canonical', 'invalid-string', 'unsupported-value'):
        case('class B reason ' + reason, map_text.replace('`' + reason + '`', 'omitted'), reason='missing class-B reason: ' + reason)
    for label, source, reason in (
        ('new contract heading', contract + '\n## 6. New\n', 'contract headings must be exactly'),
        ('missing contract heading', contract.replace('## 1.', '## Missing'), 'contract headings must be exactly'),
        ('duplicate contract heading', contract + '\n## 5. Duplicate\n', 'contract headings must be exactly'),
        ('contract anchor drift', contract.replace(EXPECTED[ident][1], 'changed'), ident + ': contract anchor is gone'),
    ):
        case(label, source=source, reason=reason)
    source = (ROOT / VERIFIER).read_bytes()
    profile = b'errors.push("profile bytes drift")'
    output = b'errors.push("sdk_output bytes drift")'
    reordered = source.replace(profile, b'').replace(output, output + b'\n' + profile)
    anchor_error = 'C4-CHECK-ORDER: verifier stage anchors missing or out of order'
    case('profile hash reordered after output', files={VERIFIER: reordered}, reason=anchor_error)
    case('missing sidecar stage anchor', files={VERIFIER: source.replace(ORDER_ANCHORS[-1], b'')},
         reason=anchor_error)
    for path in LOCKED_BLOBS:
        case('locked blob ' + path, files={path: b'changed in memory'}, reason='locked blob mismatch: ' + path)
    for label, data, reason in (('missing file', None, 'file missing'),
                                ('non-UTF8 file', b'\xff', 'is not UTF-8')):
        case(label, files={TEST: data}, reason=reason)
    path = 'sdk/conformance/vectors/canonical-encoding.vectors.json'
    case('invalid vector JSON', files={path: b'{'}, reason='missing vector case')

    schema = 'C2-SCHEMA-VERSION'
    producer = 'C2-PRODUCER'
    schema_case = 'manifest-schema-version-drift'
    commit_case = 'producer-source-commit-drift'
    schema_cite = NEGATIVE_VECTORS + '::' + schema_case
    commit_cite = NEGATIVE_VECTORS + '::' + commit_case
    output_path_cite = NEGATIVE_VECTORS + '::sdk-output-path-drift'
    unbound_case = f'{output_path_cite}: companion case is not bound to this row'
    schema_evidence = split_row(_row_line(map_text, schema))[EVIDENCE]
    cell('wrong companion case on schema row', schema, EVIDENCE,
         schema_evidence.replace(schema_cite, output_path_cite), f'{schema}: {unbound_case}')
    cell('companion case on unmapped profile-name row', ident, EVIDENCE,
         f'`{output_path_cite}`', f'{ident}: {unbound_case}')
    cell('missing companion citation', schema, EVIDENCE,
         ', '.join(f'`{cite}`' for cite in CITATION.findall(schema_evidence) if cite != schema_cite),
         schema + ': missing companion citation ' + schema_case)
    cell('missing executing test citation', schema, EVIDENCE,
         ', '.join(f'`{cite}`' for cite in CITATION.findall(schema_evidence) if cite != NEGATIVE_TEST),
         schema + ': requires COVERED and the manifest negative-vector test citation')
    cell('wrong documented schema diagnostic', schema, CLAUSE,
         split_row(_row_line(map_text, schema))[CLAUSE].replace('manifest_schema_version drift', 'other drift'),
         schema + ': missing field/diagnostic pair for ' + schema_case)

    negative_vectors = json.loads((ROOT / NEGATIVE_VECTORS).read_bytes())
    vector_cases = negative_vectors['cases']
    schema_vector = next(item for item in vector_cases if item['name'] == schema_case)

    def mutate_vectors(target_name, **updates):
        mutated = []
        for item in vector_cases:
            if item['name'] == target_name:
                copy = dict(item)
                for key_name, val in updates.items():
                    if val is None:
                        copy.pop(key_name, None)
                    else:
                        copy[key_name] = val
                mutated.append(copy)
            else:
                mutated.append(item)
        return {**negative_vectors, 'cases': mutated}

    for label, document, reason in (
        ('missing cited companion case',
         {**negative_vectors, 'cases': [item for item in vector_cases if item['name'] != schema_case]},
         f'{schema}: {schema_cite}: missing vector case'),
        ('duplicated cited companion case', {**negative_vectors, 'cases': vector_cases + [schema_vector]},
         f'{schema}: {schema_cite}: vector case is not unique'),
        ('wrong companion revision', {**negative_vectors, 'expect': {'kind': 'BOOTSTRAP', 'revision': 'bootstrap-1'}},
         f'{schema}: {schema_cite}: expected BOOTSTRAP bootstrap-2 vector context'),
        ('commit case exercises tree with the same diagnostic',
         mutate_vectors(commit_case, path='producer.source_tree'),
         f'{producer}: {commit_cite}: expected manifest set at producer.source_commit'),
        ('missing-field case downgraded from delete to add',
         mutate_vectors('manifest-missing-required-field', op='add'),
         'C2-FIELD-SET-CLOSED: ' + NEGATIVE_VECTORS + '::manifest-missing-required-field: expected manifest delete'),
        ('multi-error set drops second diagnostic',
         mutate_vectors('manifest-missing-required-field', expect_errors=['manifest field set drift']),
         'C2-FIELD-SET-CLOSED: ' + NEGATIVE_VECTORS + '::manifest-missing-required-field: expected manifest delete'),
        ('absent-profile case loses absent flag',
         mutate_vectors('profile-file-missing', absent=None),
         'C2-PROFILE-REVISION: ' + NEGATIVE_VECTORS + '::profile-file-missing: expected absent=True'),
        ('traversal revision replaced with uppercase format drift',
         mutate_vectors('manifest-profile-revision-traversal', value='Bootstrap-2'),
         "C2-PROFILE-REVISION: " + NEGATIVE_VECTORS + "::manifest-profile-revision-traversal: expected value='../bootstrap-2'"),
        ('backslash revision replaced with traversal',
         mutate_vectors('manifest-profile-revision-backslash', value='../bootstrap-2'),
         "C3-PROFILE-PATH: " + NEGATIVE_VECTORS + "::manifest-profile-revision-backslash: expected value='sub\\\\bootstrap-2'"),
        ('running-node case loses toolchains_node_major',
         mutate_vectors('generator-running-node-major-mismatch', toolchains_node_major=None),
         'C2-GENERATOR: ' + NEGATIVE_VECTORS + '::generator-running-node-major-mismatch: expected toolchains_node_major=25'),
        ('sidecar missing-newline case regains newline',
         mutate_vectors('sidecar-missing-newline', text=BOOTSTRAP_2_DIGEST + '\n'),
         'C2-SIDECAR: ' + NEGATIVE_VECTORS + '::sidecar-missing-newline: expected text='),
        ('malformed vector path becomes string',
         mutate_vectors('vector-path-malformed', value='../other.vectors.json'),
         'C2-VECTORS: ' + NEGATIVE_VECTORS + '::vector-path-malformed: expected value=7'),
        ('profile grants semantic-none changed to other-grants',
         mutate_vectors('profile-grants-semantic-none', value='other-grants'),
         "C3-GRANTS: " + NEGATIVE_VECTORS + "::profile-grants-semantic-none: expected value='none'"),
        ('profile delete case mutated to manifest surface',
         mutate_vectors('profile-missing-field', surface='manifest'),
         'C3-PROFILE-FIELDS: ' + NEGATIVE_VECTORS + '::profile-missing-field: expected profile delete'),
    ):
        case(label, files={NEGATIVE_VECTORS: json.dumps(document).encode()}, reason=reason)

    forbidden_row = 'C2-FORBIDDEN-KEYS'
    forbidden_ev = split_row(_row_line(map_text, forbidden_row))[EVIDENCE]
    delivery_cite = NEGATIVE_VECTORS + '::manifest-self-reference-delivery-head'
    cell('missing one of five forbidden manifest keys', forbidden_row, EVIDENCE,
         ', '.join(f'`{cite}`' for cite in CITATION.findall(forbidden_ev) if cite != delivery_cite),
         f'{forbidden_row}: missing companion citation manifest-self-reference-delivery-head')
    cell('sidecar case placed on vector row', 'C2-VECTORS', EVIDENCE,
         split_row(_row_line(map_text, 'C2-VECTORS'))[EVIDENCE] + f', `{NEGATIVE_VECTORS}::sidecar-missing`',
         f'C2-VECTORS: {NEGATIVE_VECTORS}::sidecar-missing: companion case is not bound to this row')

    c5_row = 'C5-SOURCE-PIN-GUARD'
    c5_ev = split_row(_row_line(map_text, c5_row))[EVIDENCE]
    c5_clause = split_row(_row_line(map_text, c5_row))[CLAUSE]
    c5_diag = TEST_BINDINGS[c5_row]['diagnostic']
    cell('C5 downgraded to PARTIAL', c5_row, STATUS, 'PARTIAL',
         f'{c5_row}: requires COVERED and test citation {MANIFEST_GEN_TEST}')
    cell('C5 missing generator negative test citation', c5_row, EVIDENCE,
         ', '.join(f'`{cite}`' for cite in CITATION.findall(c5_ev) if cite != MANIFEST_GEN_TEST),
         f'{c5_row}: requires COVERED and test citation {MANIFEST_GEN_TEST}')
    cell('C5 missing EXPECTED_SOURCE_SHA256 anchor', c5_row, EVIDENCE,
         ', '.join(f'`{cite}`' for cite in CITATION.findall(c5_ev)
                   if cite != MANIFEST_GEN + '::EXPECTED_SOURCE_SHA256'),
         f'{c5_row}: missing required anchor {MANIFEST_GEN}::EXPECTED_SOURCE_SHA256')
    cell('C5 missing diagnostic in clause', c5_row, CLAUSE,
         c5_clause.replace(c5_diag, 'other diagnostic'),
         f'{c5_row}: missing diagnostic `{c5_diag}` in clause')
    test_bytes = (ROOT / TEST).read_bytes()
    gen_bytes = (ROOT / MANIFEST_GEN).read_bytes()
    case('C5 cited generator test removed in memory',
         files={TEST: test_bytes.replace(b'test("manifest generator refuses a drifted core source"', b'test("other"')},
         reason=f'{c5_row}: {MANIFEST_GEN_TEST}: missing cited test')
    case('C5 diagnostic removed from generator source in memory',
         files={MANIFEST_GEN: gen_bytes.replace(c5_diag.encode('utf-8'), b'other message')},
         reason=f'{c5_row}: diagnostic `{c5_diag}` missing from {MANIFEST_GEN}')
    case('C5 diagnostic removed from conformance test in memory',
         files={TEST: test_bytes.replace(c5_diag.encode('utf-8'), b'other message')},
         reason=f'{c5_row}: diagnostic `{c5_diag}` missing from {TEST}')

    bound_row = 'C3-CATALOGUE-COUNTS'
    bound_ev = split_row(_row_line(map_text, bound_row))[EVIDENCE]
    cell('bound row downgraded to PARTIAL', bound_row, STATUS, 'PARTIAL',
         f'{bound_row}: requires COVERED and test citation {CATALOGUE_TEST}')
    cell('bound row missing test citation', bound_row, EVIDENCE,
         ', '.join(f'`{cite}`' for cite in CITATION.findall(bound_ev) if cite != CATALOGUE_TEST),
         f'{bound_row}: requires COVERED and test citation {CATALOGUE_TEST}')
    case('bound row cited test removed in memory',
         files={TEST: test_bytes.replace(
             b'test("historical and current profile catalogues stay sorted with their declared command counts"',
             b'test("other"')},
         reason=f'{bound_row}: {CATALOGUE_TEST}: missing cited test')
    case('bound test anchor removed in memory',
         files={TEST: test_bytes.replace(
             b'profile.catalogue.schema_digests', b'profile.catalogue.other')},
         reason=f'{bound_row}: missing required test anchor profile.catalogue.schema_digests')

    for label, text, source, files, reason in cases:
        problems = find_problems(text, source, files=files)
        if not any(reason in p for p in problems):
            print('self-test FAILED: ' + label + ': expected ' + reason, file=sys.stderr)
            return 1
        print('self-test: detected ' + label)
    print('self-test: pass (%d negative fixtures, injected positive control; memory only)' % len(cases))
    return 0


def main(argv):
    if argv not in ([], ['--self-test']):
        print('usage: check_sdk_compat_manifest_evidence_map.py [--self-test]', file=sys.stderr)
        return 2
    try:
        map_text = (ROOT / MAP).read_text(encoding='utf-8')
        contract = (ROOT / CONTRACT).read_text(encoding='utf-8')
    except (OSError, UnicodeError) as error:
        print('sdk compat evidence map: ' + str(error), file=sys.stderr)
        return 1
    problems = find_problems(map_text, contract)
    if problems:
        print('sdk compat evidence map failed:', file=sys.stderr)
        for problem in problems:
            print('- ' + problem, file=sys.stderr)
        return 1
    if argv == ['--self-test']:
        return self_test(map_text, contract)
    counts = next(line for line in map_text.splitlines() if line.startswith('Counts:'))
    print('sdk compat evidence map ok: ' + counts)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
