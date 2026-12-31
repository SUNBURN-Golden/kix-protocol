"""Offline gate evidence without starting listeners or workers."""
import ast
from collections import Counter
from contextlib import contextmanager
from copy import deepcopy
from email.message import Message
import hashlib
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path
import re
import socket
from tempfile import TemporaryDirectory
from threading import Lock
import unittest
from unittest.mock import Mock, patch

from reference.booking_resale_admission import commerce_tuple_assertions as commerce

ROOT = Path(__file__).resolve().parents[1]
COMMERCE_FIXTURES = ROOT / 'reference/booking_resale_admission/fixtures'
COMMERCE_BINDING_INDEX = ROOT / 'docs/status/COMMERCE_CONSUMER_BINDING_INDEX_V1.json'
COMMERCE_READ_TRANSPORT = 'docs/status/COMMERCE_READ_BINDING_BY_TRANSPORT_V1.json'
READ_MODEL_REFERENCE_MANIFEST_SHA256 = '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8'
COMMERCE_VECTORS = ROOT / 'sdk/conformance/vectors'
COMMERCE_REVISION = 'commerce-fixture-8ba7f6c-1'
SETTLEMENT_READ_ENVELOPE = {'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY'}
_SOCKET_ORIGINALS = {}


class _UnavailableSocket(socket.socket):
    # ssl subclasses socket.socket at import time, so retain a class here.
    def __new__(cls, *args, **kwargs):
        raise OSError('offline test: sockets unavailable')


def _unavailable(*args, **kwargs):
    raise OSError('offline test: sockets unavailable')


def setUpModule():
    # Install before importing the server, so import-time socket use also fails.
    for name in ('socket', 'create_connection', 'socketpair'):
        _SOCKET_ORIGINALS[name] = getattr(socket, name)
        setattr(socket, name, _UnavailableSocket if name == 'socket' else _unavailable)


def tearDownModule():
    for name, original in _SOCKET_ORIGINALS.items():
        setattr(socket, name, original)
    _SOCKET_ORIGINALS.clear()


class OfflineLimitsTests(unittest.TestCase):
    def test_socket_guard_is_active(self):
        for name in _SOCKET_ORIGINALS:
            with self.subTest(name=name):
                with self.assertRaisesRegex(OSError, 'offline test: sockets unavailable'):
                    getattr(socket, name)()

    def test_constants_match_readme_limits(self):
        from integration_gate import constants

        readme = (ROOT / 'docs/contracts/openapi/README.md').read_text(encoding='utf-8')
        matches = re.findall(
            r'본문 상한은 (\d+)바이트, 요청 시간 상한은 (\d+)초, 헤더 상한은 (\d+)바이트',
            readme,
        )
        self.assertEqual(len(matches), 1)
        actual = (constants.MAX_BODY_BYTES, constants.DEFAULT_TIMEOUT_SECONDS,
                  constants.HEADER_LIMIT_BYTES)
        self.assertEqual(actual, (65536, 5.0, 8192))
        self.assertEqual(tuple(map(int, matches[0])), actual)

    def test_server_uses_limit_constants_statically(self):
        tree = ast.parse((ROOT / 'integration_gate/server.py').read_bytes())
        functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
        build = functions['build_server']
        defaults = dict(zip((arg.arg for arg in build.args.args[-len(build.args.defaults):]),
                            build.args.defaults))
        for parameter, constant in (('timeout_seconds', 'DEFAULT_TIMEOUT_SECONDS'),
                                    ('max_body_bytes', 'MAX_BODY_BYTES')):
            self.assertIsInstance(defaults[parameter], ast.Name)
            self.assertEqual(defaults[parameter].id, constant)
            calls = [node for node in ast.walk(functions['parse_args'])
                     if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                     and node.func.attr == 'add_argument' and node.args
                     and isinstance(node.args[0], ast.Constant)
                     and node.args[0].value == '--' + parameter.replace('_', '-')]
            self.assertEqual(len(calls), 1)
            cli_default = next(kw.value for kw in calls[0].keywords if kw.arg == 'default')
            self.assertIsInstance(cli_default, ast.Name)
            self.assertEqual(cli_default.id, constant)

        handler = next(node for node in tree.body
                       if isinstance(node, ast.ClassDef) and node.name == 'GateHandler')
        methods = {node.name: node for node in handler.body if isinstance(node, ast.FunctionDef)}
        header_check = ast.parse('len(self.headers.as_string()) > HEADER_LIMIT_BYTES', mode='eval').body
        self.assertTrue(any(ast.dump(node) == ast.dump(header_check)
                            for node in ast.walk(methods['route'])))
        literals = [node for node in ast.walk(tree) if isinstance(node, ast.Constant)]
        self.assertFalse(any(node.value in (8192, 5.0) for node in literals))
        request_line_literals = [node for node in literals if node.value in (65536, 65537)]
        # Characterization: these separate request-line bounds are not the body limit.
        self.assertCountEqual([node.value for node in request_line_literals], [65536, 65537])
        request_line_nodes = list(ast.walk(methods['handle_one_request']))
        self.assertTrue(all(node in request_line_nodes for node in request_line_literals))

    def test_default_bind_is_loopback_8765_without_binding(self):
        from integration_gate import constants, server

        args = server.parse_args([])
        self.assertEqual(args.host, constants.LOOPBACK_HOST)
        self.assertEqual(args.host, '127.0.0.1')
        self.assertEqual(args.port, 8765)
        readme = (ROOT / 'docs/contracts/openapi/README.md').read_text(encoding='utf-8')
        self.assertIn('기본 바인드는 `127.0.0.1`과 포트 `8765`다.', readme)


EXPECTED_GATE_OPENAPI_SHA256 = '47bd95d249019adfe6cd04ccb52fd751e3279e5fa0fff658f1b8fd1bb66e3dbc'


class OfflineGapTests(unittest.TestCase):
    def test_gate_openapi_rendered_bytes_are_pinned(self):
        from integration_gate.openapi_doc import build_document, render
        from integration_gate.server import parse_args

        committed = (ROOT / 'docs/contracts/openapi/kix-protocol.integration-gate.openapi.json').read_bytes()
        self.assertTrue(committed.endswith(b'\n'))
        for argv, expected in (([], None),
                               (['--browser-origin', 'http://127.0.0.1:5173'],
                                ['http://127.0.0.1:5173'])):
            with self.subTest(argv=argv):
                self.assertEqual(parse_args(argv).browser_origin, expected)
                rendered = render(build_document(ROOT)).encode('utf-8')
                self.assertEqual(rendered, committed)
                for data in (committed, rendered):
                    self.assertEqual(hashlib.sha256(data).hexdigest(), EXPECTED_GATE_OPENAPI_SHA256)

    def _assert_transport_isolation(self, server_source, document_source):
        server = ast.parse(server_source)
        document = ast.parse(document_source)

        def functions(tree):
            return {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}

        def contains(tree, source):
            expected = ast.dump(ast.parse(source).body[0])
            self.assertTrue(any(ast.dump(node) == expected for node in ast.walk(tree)), source)

        funcs = functions(server)
        classes = {node.name: functions(node) for node in server.body if isinstance(node, ast.ClassDef)}
        # Pin every current browser-origin reference's scope, including CLI -> startup
        # -> server attribute -> Host/origin/preflight flow. Extra consumers fail.
        scopes = dict(funcs)
        for cls, methods in classes.items():
            scopes.update({cls + '.' + name: method for name, method in methods.items()})
        references = Counter({name: sum(
            (isinstance(node, ast.Name) and node.id in ('browser_origin', 'browser_origins'))
            or (isinstance(node, ast.Attribute) and node.attr == 'browser_origin')
            for node in ast.walk(scope)) for name, scope in scopes.items()})
        self.assertEqual(+references, Counter({
            'main': 8, 'build_server': 3, 'GateServer.__init__': 2,
            'GateHandler.route': 3, 'GateHandler._preflight': 1,
            '_origin_is_allowed': 2, '_preflight_acceptable': 1,
        }))
        contains(funcs['parse_args'], "parser.add_argument('--browser-origin', action='append')")
        contains(funcs['main'], 'browser_origins = args.browser_origin')
        contains(funcs['main'], 'browser_origin = None if browser_origins is None else browser_origins[0]')
        contains(funcs['build_server'], """if browser_origin is not None and browser_origin != BROWSER_ALLOWED_ORIGIN:
            raise GateStartupError('REFUSING_BROWSER_ORIGIN')""")
        for scope, callee in ((funcs['main'], 'build_server'), (funcs['build_server'], 'GateServer')):
            calls = [node for node in ast.walk(scope) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Name) and node.func.id == callee]
            self.assertEqual(len(calls), 1)
            self.assertEqual([(kw.arg, ast.unparse(kw.value)) for kw in calls[0].keywords
                              if kw.arg == 'browser_origin'], [('browser_origin', 'browser_origin')])
        contains(classes['GateServer']['__init__'], 'self.browser_origin = browser_origin')
        contains(classes['GateHandler']['route'], """if self.server.browser_origin is not None and not _loopback_host_header(
            self.headers, self.server.server_address[1]):
            self._send(400, _error('BAD_REQUEST'))
            return""")
        contains(classes['GateHandler']['route'], """if path not in READ_PATHS and _origin_is_allowed(self.headers, self.server.browser_origin):
            self._cors = True""")
        contains(classes['GateHandler']['route'], """if method == 'OPTIONS' and self.server.browser_origin is not None:
            if self._preflight(path):
                return
            self._cors = False""")
        contains(classes['GateHandler']['_preflight'], """if not _preflight_acceptable(self.headers, path, self.server.browser_origin):
            return False""")
        contains(classes['GateHandler']['_preflight'], 'self._send(204, None, allow=allow, preflight=True)')
        contains(funcs['_origin_is_allowed'], """if browser_origin is None:
            return False""")
        contains(funcs['_origin_is_allowed'], 'return _one_header(headers, ORIGIN_HEADER) == browser_origin')
        contains(funcs['_preflight_acceptable'], """if path in READ_PATHS or not _origin_is_allowed(headers, browser_origin):
            return False""")
        validators = [node for node in ast.walk(server) if isinstance(node, ast.Call)
                      and isinstance(node.func, ast.Name) and node.func.id == 'validate_gate_document']
        self.assertEqual([ast.unparse(node) for node in validators], ['validate_gate_document(root)'])

        # The document module can import only its existing data/stdlib dependencies.
        for node in ast.walk(document):
            if isinstance(node, ast.Import):
                self.assertTrue(all(alias.name in ('copy', 'json', 'sys') for alias in node.names))
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                self.assertIn(node.module, ('__future__', 'pathlib',
                                           'integration_gate.catalogue', 'integration_gate.constants',
                                           'integration_gate.read_schema'))
                self.assertFalse(any('browser' in alias.name.lower() or alias.name == '*'
                                     for alias in node.names))
        self.assertFalse(any(isinstance(node, ast.Name) and
                             ('browser' in node.id.lower() or node.id in ('server', 'args'))
                             or isinstance(node, ast.Attribute) and
                             ('browser' in node.attr.lower() or node.attr == 'environ')
                             for node in ast.walk(document)))
        doc_funcs = functions(document)
        self.assertEqual(ast.unparse(doc_funcs['build_document'].args), 'root=None')
        self.assertEqual(ast.unparse(doc_funcs['render'].args), 'document')
        for name in ('build_document', 'render'):
            self.assertFalse(any(isinstance(node, ast.Name) and node.id == 'sys'
                                 for node in ast.walk(doc_funcs[name])))

        send = classes['GateHandler']['_send']
        # CORS and preflight branches may append header lines only. Body is derived
        # from status/payload before either branch, then appended unchanged to packet.
        contains(send, """if self._cors:
            lines.append('Access-Control-Allow-Origin: ' + BROWSER_ALLOWED_ORIGIN)
            lines.append('Vary: Origin')""")
        contains(send, """if preflight:
            lines.append('Access-Control-Allow-Methods: ' + allow)
            lines.append('Access-Control-Allow-Headers: ' + ', '.join(BROWSER_ALLOWED_REQUEST_HEADERS))""")
        self.assertEqual(sum(isinstance(node, ast.Attribute) and node.attr == '_cors'
                             for node in ast.walk(send)), 1)
        self.assertEqual(sum(isinstance(node, ast.Name) and node.id == 'preflight'
                             for node in ast.walk(send)), 1)
        # Extra payload reads (including payload.update or item assignment) fail.
        self.assertEqual(sum(isinstance(node, ast.Name) and node.id == 'payload'
                             for node in ast.walk(send)), 4)
        body_branch = next(node for node in send.body if isinstance(node, ast.If)
                           and ast.unparse(node.test) == 'status == 204')
        contains(body_branch, "body = b''")
        contains(body_branch, "body = json.dumps(payload, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(',', ':')).encode('utf-8')")
        body_writes = [node for node in ast.walk(send) if isinstance(node, ast.Name)
                       and node.id in ('body', 'payload') and isinstance(node.ctx, ast.Store)]
        self.assertEqual(len(body_writes), 2)
        self.assertTrue(all(node in list(ast.walk(body_branch)) for node in body_writes))
        contains(send, "packet = ('\\r\\n'.join(lines) + '\\r\\n\\r\\n').encode('ascii') + body")
        contains(send, 'self.wfile.write(packet)')

    def test_browser_origin_is_transport_only_statically(self):
        server = (ROOT / 'integration_gate/server.py').read_text(encoding='utf-8')
        document = (ROOT / 'integration_gate/openapi_doc.py').read_text(encoding='utf-8')
        self._assert_transport_isolation(server, document)
        for label, bad_server, bad_document in (
            ('document dependency', server,
             document.replace('catalogue = load_catalogue(root)',
                              'catalogue = load_catalogue(args.browser_origin)')),
            ('CORS payload mutation', server.replace(
                "if self._cors:\n            lines.append",
                "if self._cors:\n            payload['cors'] = True\n            lines.append"), document),
        ):
            with self.subTest(label=label):
                self.assertNotEqual((bad_server, bad_document), (server, document))
                with self.assertRaises(AssertionError):
                    self._assert_transport_isolation(bad_server, bad_document)

    def _assert_core_conflict(self, alternate_actor, alternate_action):
        from integration_gate.catalogue import reference_types
        from integration_gate.test_http_gate import POLICY

        Core, Rejected = reference_types()
        core = Core(':memory:')
        self.addCleanup(core.db.close)
        core.execute('event', 'operator', 'create_event', {
            'domain': core.DOMAIN, 'eventId': 'show', 'organizer': 'organizer',
            'policy': dict(POLICY), 'seats': ['A1'],
        })
        body = {'domain': core.DOMAIN, 'eventId': 'show'}
        original = ('close', 'operator', 'close_sales', body)
        receipt = core.execute(*original)
        self.assertEqual(receipt['operationId'], 'close')
        self.assertEqual(receipt['action'], 'close_sales')
        self.assertEqual(receipt['sequence'], 2)
        self.assertIn('result', receipt)
        snapshot = core.snapshot()
        self.assertEqual(core.execute(*original), receipt)
        self.assertEqual(core.snapshot(), snapshot)
        with self.assertRaises(Rejected) as caught:
            core.execute('close', alternate_actor, alternate_action, body)
        self.assertEqual(str(caught.exception), 'OPERATION_ID_CONFLICT')
        self.assertEqual(core.snapshot(), snapshot)
        self.assertEqual(core.execute(*original), receipt)
        self.assertEqual(core.snapshot(), snapshot)
        # The alternate tuple is valid with a fresh identity: no schema/role
        # rejection can masquerade as the fingerprint conflict above.
        control = core.execute('fresh', alternate_actor, alternate_action, body)
        self.assertEqual(control['operationId'], 'fresh')
        self.assertEqual(control['action'], alternate_action)
        self.assertEqual(control['sequence'], receipt['sequence'] + 1)

    def test_core_actor_only_conflict_preserves_receipt(self):
        self._assert_core_conflict('organizer', 'close_sales')

    def test_core_action_only_conflict_preserves_receipt(self):
        self._assert_core_conflict('operator', 'open_admission')

    def test_unprefixed_admission_names_are_not_dispatchable(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.fsm_host import FsmHost

        catalogue = load_catalogue(ROOT)
        host = FsmHost()
        for name in ('authorize_admission', 'consume_admission'):
            with self.subTest(excluded=name):
                for surface in (catalogue.commands, catalogue.names,
                                catalogue.fsm_commands, catalogue.fsm_name_set):
                    self.assertNotIn(name, surface)
                # Implementation characterization: lookup fails before body access.
                # This is not an HTTP error contract or a new FsmRejected code.
                with self.assertRaises(KeyError) as caught:
                    host.call(name, {})
                self.assertEqual(caught.exception.args, (name,))
        for name, machine, op in (
            ('admission_consume', 'admission', 'consume'),
            ('reservation_authorize_admission', 'reservation', 'authorize_admission'),
        ):
            with self.subTest(included=name):
                for surface in (catalogue.commands, catalogue.names,
                                catalogue.fsm_commands, catalogue.fsm_name_set):
                    self.assertIn(name, surface)
                spec = catalogue.fsm['commands'][name]
                self.assertEqual((spec['machine'], spec['op']), (machine, op))


class CommerceJourneyEnvelopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from integration_gate.catalogue import load_catalogue

        cls.journey = json.loads(
            (COMMERCE_FIXTURES / 'commerce_journey_conformance_v1.json').read_bytes()
        )
        cls.fixture = json.loads(
            (COMMERCE_FIXTURES / 'commerce_journey_envelope_cases_v1.json').read_bytes()
        )
        catalogue = load_catalogue(ROOT)
        cls.commands = catalogue.commands
        cls.point_queries = catalogue.read_name_set

    def _envelope(self, step):
        return {
            'operationId': self.fixture['operation_id_prefix'] + step['id'],
            'actor': self.fixture['actor'],
            'action': step['action'],
            'body': step['body'],
        }

    def test_every_journey_envelope_is_preserved(self):
        from integration_gate.schema import parse_envelope

        steps = self.journey['steps']
        self.assertEqual(len(steps), 44)
        self.assertEqual(len({step['action'] for step in steps}), 27)
        for step in steps:
            with self.subTest(step=step['id']):
                envelope = self._envelope(step)
                expected = deepcopy(tuple(envelope.values()))
                parsed = parse_envelope(envelope, self.commands)
                self.assertEqual(parsed, expected)
                # JSON comparison also distinguishes booleans from equal-valued integers.
                self.assertEqual(
                    json.dumps(parsed[3], sort_keys=True), json.dumps(expected[3], sort_keys=True)
                )

    def test_shared_faults_are_rejected_by_the_parser(self):
        from integration_gate.schema import EnvelopeError, parse_envelope

        read_queries = json.loads(COMMERCE_BINDING_INDEX.read_bytes())['readQueries']
        count, items = read_queries['count'], read_queries['items']
        self.assertEqual(count, 13)
        self.assertEqual(len(items), count)
        read_names = []
        for item in items:
            self.assertEqual(item['status'], 'NOT_BOUND', item['name'])
            read_names.append(item['name'])
        self.assertEqual(len(set(read_names)), count)
        self.assertCountEqual(read_names, self.journey['final_expect']['read_queries'])

        baseline = self._envelope(next(
            step for step in self.journey['steps'] if step['id'] == self.fixture['base_step']
        ))
        self.assertEqual(baseline['action'], 'reservation_observe_payment')
        mutations = {
            '/body/idempotency_key': 'delete',
            '/body/amount': 'set',
            '/body/unexpected': 'set',
            '/action': 'set',
        }
        self.assertEqual(self.fixture['fixture_version'], 1)
        self.assertCountEqual(
            [case['mutation']['path'] for case in self.fixture['cases']], list(mutations)
        )
        read_case = next(case for case in self.fixture['cases'] if case['mutation']['path'] == '/action')
        self.assertEqual(read_case['id'], 'not-bound-read')
        self.assertEqual(read_case['gate_error'], 'UNKNOWN_ACTION')
        self.assertIsNone(read_case['gate_detail'])
        self.assertIn(read_case['mutation']['value'], read_names)
        cases = [case for case in self.fixture['cases'] if case is not read_case]
        cases.extend({
            **read_case,
            'id': f"{read_case['id']}:{name}",
            'mutation': {**read_case['mutation'], 'value': name},
        } for name in read_names)

        for case in cases:
            with self.subTest(case=case['id']):
                mutation = case['mutation']
                path = mutation['path']
                self.assertEqual(mutation['op'], mutations[path])
                envelope = deepcopy(baseline)
                parent, field = path.rsplit('/', 1)
                target = envelope['body'] if parent == '/body' else envelope
                if mutation['op'] == 'delete':
                    del target[field]
                else:
                    target[field] = mutation['value']
                with self.assertRaises(EnvelopeError) as caught:
                    parse_envelope(envelope, self.commands)
                if path == '/action' and envelope['action'] in self.point_queries:
                    self.assertEqual(caught.exception.error, 'SCHEMA_REJECTED')
                    self.assertIn('body: missing ', caught.exception.detail)
                else:
                    self.assertEqual(caught.exception.error, case['gate_error'])
                    self.assertEqual(caught.exception.detail, case['gate_detail'])

        expected = deepcopy(tuple(baseline.values()))
        parsed = parse_envelope(baseline, self.commands)
        self.assertEqual(parsed, expected)
        self.assertEqual(json.dumps(parsed[3], sort_keys=True), json.dumps(expected[3], sort_keys=True))


class _CommerceDispatchCase(unittest.TestCase):
    def _pointer_value(self, document, pointer):
        if pointer == '':
            return document
        self.assertTrue(pointer.startswith('/'), pointer)
        for segment in pointer[1:].split('/'):
            key = segment.replace('~1', '/').replace('~0', '~')
            document = document[int(key) if isinstance(document, list) else key]
        return document

    def _pinned_json(self, path, sha256):
        source = (ROOT / path).read_bytes()
        self.assertEqual(hashlib.sha256(source).hexdigest(), sha256, path)
        return json.loads(source)

    def _matches_schema(self, schema, value, document):
        # Evaluate the pinned OpenAPI independently of the gate.
        self.assertLessEqual(schema.keys(), {
            'type', 'properties', 'required', 'additionalProperties', 'allOf', 'oneOf',
            'const', 'minLength', 'maxLength', 'minimum', 'maximum', 'default', '$ref', 'enum', 'pattern',
            'if', 'then', 'else', 'not', 'description', 'items', 'maxItems',
        })

        def matches(subschema):
            return self._matches_schema(subschema, value, document)

        types = {'object': dict, 'string': str, 'integer': int, 'boolean': bool,
                 'null': type(None), 'array': list}
        if 'type' in schema:
            declared = schema['type']
            names = declared if isinstance(declared, list) else [declared]
            if type(value) not in [types[name] for name in names]:
                return False

        checks = []
        if '$ref' in schema:
            ref = schema['$ref']
            self.assertTrue(ref.startswith('#/'), ref)
            checks.append(matches(self._pointer_value(document, ref[1:])))
        if 'const' in schema:
            expected = schema['const']
            checks.append(type(value) is type(expected) and value == expected)
        if 'enum' in schema:
            checks.append(any(type(value) is type(option) and value == option for option in schema['enum']))
        if isinstance(value, dict):
            props = schema.get('properties', {})
            checks.append(set(schema.get('required', [])) <= value.keys())
            if 'additionalProperties' in schema:
                self.assertIs(schema['additionalProperties'], False)
                checks.append(value.keys() <= props.keys())
            checks.extend(self._matches_schema(props[key], value[key], document)
                          for key in props.keys() & value.keys())
        if isinstance(value, list):
            if 'maxItems' in schema:
                checks.append(len(value) <= schema['maxItems'])
            if 'items' in schema:
                checks.extend(self._matches_schema(schema['items'], item, document) for item in value)
        if isinstance(value, str):
            checks.append(schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', len(value)))
            if 'pattern' in schema:
                # The pinned schemas use fully anchored hexadecimal patterns.
                # Python's $ can match before a final newline, so require a full match.
                checks.append(re.fullmatch(schema['pattern'], value) is not None)
        if type(value) is int and 'minimum' in schema:
            checks.append(value >= schema['minimum'])
        if type(value) is int and 'maximum' in schema:
            checks.append(value <= schema['maximum'])
        if 'if' in schema:
            branch = 'then' if matches(schema['if']) else 'else'
            if branch in schema:
                checks.append(matches(schema[branch]))
        if 'not' in schema:
            checks.append(not matches(schema['not']))
        checks.extend(matches(branch) for branch in schema.get('allOf', []))
        if 'oneOf' in schema:
            checks.append(sum(matches(branch) for branch in schema['oneOf']) == 1)
        return all(checks)

    def _response_variant(self, variant, replies):
        op, path = variant['op'], variant['path']
        self.assertIn(op, {'remove', 'add', 'replace'})
        self.assertEqual(len(variant.keys() & {'value', 'value_from'}), int(op != 'remove'))
        if 'value_from' in variant:
            source = variant['value_from']
            value = self._pointer_value(replies[source['id']], source['path'])
        else:
            value = variant.get('value')
        if path == '':
            self.assertEqual(op, 'replace')
            return deepcopy(value)

        response = deepcopy(replies[variant['base']])
        parent, separator, key = path.rpartition('/')
        self.assertEqual(separator, '/')
        fields = self._pointer_value(response, parent)
        self.assertIsInstance(fields, dict)
        key = key.replace('~1', '/').replace('~0', '~')
        self.assertEqual(key in fields, op != 'add', path)
        if op == 'remove':
            del fields[key]
        else:
            fields[key] = deepcopy(value)
        return response

    def _dispatch_gate(self, store):
        from integration_gate.server import GateServer

        # Initialize the dispatch state on this thread without opening a listener.
        gate = GateServer.__new__(GateServer)
        gate.catalogue = self.catalogue
        gate.store = store
        gate.core = None
        gate._admit_lock = Lock()
        gate._accepting = gate._core_failed = gate._diverged = gate._draining = False
        gate._writes_fenced = False
        gate._ensure_core_on_worker()
        self.addCleanup(gate.core.db.close)
        return gate

    def _enable_inline_reads(self, gate, *, resale_only=True):
        from integration_gate.constants import DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT
        from readiness.policy import AdmitGate

        gate.browser_origin = None
        gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
        gate.max_body_bytes = MAX_BODY_BYTES
        gate.admit = AdmitGate(MAX_IN_FLIGHT)

        def run_inline(job, _timeout, *, read_only):
            if resale_only:
                self.assertTrue(read_only)
            return job()

        self.enterContext(patch.object(gate, 'on_core', side_effect=run_inline))
        return gate

    def _route_read(self, gate, method, path, request, *, request_id=None):
        raw = commerce.canonical(request).encode('utf-8')
        return self._route_read_bytes(gate, method, path, raw, request_id=request_id)

    def _route_read_bytes(self, gate, method, path, raw, *, request_id=None):
        from integration_gate.server import GateHandler, TRACE_HEADER

        handler = GateHandler.__new__(GateHandler)
        handler.server = gate
        handler.command = method
        handler.request_id = 'offline-read-request'
        handler._observation = {}
        handler.raw_requestline = f'{method} {path} HTTP/1.0\r\n'.encode('ascii')
        handler.headers = Message()
        handler.headers['Content-Type'] = 'application/json'
        handler.headers['Content-Length'] = str(len(raw))
        if request_id is not None:
            handler.headers[TRACE_HEADER] = request_id
            handler._adopt_trace_headers()
        handler.rfile = BytesIO(raw)
        with patch.object(handler, '_send') as send:
            handler.route()
        send.assert_called_once()
        status, reply = send.call_args.args
        return status, reply, handler._observation


class ReadRefusalTests(_CommerceDispatchCase):
    def _assert_reply(self, observed, expected):
        self.assertEqual(commerce.canonical(observed), commerce.canonical(expected), 'reply mismatch')

    def test_read_deadlines_preserve_writes_on_both_transports(self):
        from queue import SimpleQueue
        from threading import BoundedSemaphore
        from integration_gate.catalogue import load_catalogue
        from integration_gate.constants import LOCAL_CALL_PATH, MAX_BODY_BYTES
        from readiness.policy import AdmitGate

        self.catalogue = load_catalogue(ROOT)
        vectors = COMMERCE_VECTORS / 'commerce-read-refusals-by-transport.vectors.json'

        def stalled_gate():
            gate = self._dispatch_gate(store=None)
            gate.browser_origin = None
            gate.max_body_bytes = MAX_BODY_BYTES
            gate.admit = AdmitGate(1)
            # Run the real deadline path, but hold the queued job until after its response.
            gate._worker = Mock(ident=None)
            gate._jobs = SimpleQueue()
            gate._read_jobs = BoundedSemaphore(1)
            gate.request_timeout_seconds = 0
            return gate

        for row in json.loads(vectors.read_bytes())['vectors']:
            with self.subTest(query=row['query'], path=row['path']):
                gate = stalled_gate()
                status, reply, _ = self._route_read(gate, row['method'], row['path'], row['request'])
                self.assertEqual((status, reply['error']), (503, 'CORE_BUSY'))
                self.assertTrue(gate.commands_enabled())
                job = gate._jobs.get_nowait()
                job()
                self.assertTrue(gate.commands_enabled())

        gate = stalled_gate()
        write = {
            'operationId': 'write-deadline', 'actor': 'organizer', 'action': 'reservation_set_clock',
            'body': {'subject_id': 'clock', 'idempotency_key': 'clock-1', 'now_ms': 1},
        }
        status, reply, _ = self._route_read(gate, 'POST', LOCAL_CALL_PATH, write)
        self.assertEqual((status, reply['error']), (503, 'CORE_BUSY'))
        self.assertFalse(gate.commands_enabled())
        self.assertTrue(gate.blocked())

    def test_paired_read_refusals_by_transport(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.constants import (
            DEFAULT_TIMEOUT_SECONDS, LOCAL_CALL_PATH, MAX_BODY_BYTES, MAX_IN_FLIGHT,
        )
        from readiness.policy import AdmitGate

        vector_path = COMMERCE_VECTORS / 'commerce-read-refusals-by-transport.vectors.json'
        record = json.loads(vector_path.read_bytes())
        self.assertEqual(record['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())

        def binding_key(row):
            return (row['manifest_sha256'], row['method'], row['path'], row['query'])

        bindings = {binding_key(row): row for row in index['bindings']}
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        gate.browser_origin = None
        gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
        gate.max_body_bytes = MAX_BODY_BYTES
        gate.admit = AdmitGate(MAX_IN_FLIGHT)
        self.assertTrue(all(not journal for _, journal in commerce.snapshot(gate.fsm).values()))

        def run_inline(job, _timeout, *, read_only):
            return job()

        replies = {}
        self.assertEqual(len(record['vectors']), 8)
        with patch.object(gate, 'on_core', side_effect=run_inline):
            for row in record['vectors']:
                key = binding_key(row)
                with self.subTest(binding=key):
                    self.assertIn(key, bindings)
                    binding = bindings[key]
                    method, path, query = binding['method'], binding['path'], binding['query']
                    request = row['request']
                    before = commerce.snapshot(gate.fsm)
                    if path == LOCAL_CALL_PATH:
                        with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                            status, body, _ = self._route_read(gate, method, path, request)
                        dispatch.assert_called_once()
                        self.assertEqual(dispatch.call_args.args[:4], (
                            request['operationId'], request['actor'], query, request['body'],
                        ))
                    else:
                        with patch.object(gate, 'perform_read', wraps=gate.perform_read) as dispatch:
                            status, body, _ = self._route_read(gate, method, path, request)
                        dispatch.assert_called_once_with(query, request)
                    self.assertEqual(commerce.snapshot(gate.fsm), before)
                    observed = {'http_status': status, 'body': body}
                    self._assert_reply(observed, row['expected'])
                    pair = replies.setdefault(query, {})
                    self.assertNotIn(path, pair)
                    pair[path] = (observed, row['expected'])

        self.assertEqual(len(replies), 4)
        for query, pair in replies.items():
            with self.subTest(query=query, control='swapped replies'):
                self.assertEqual(len(pair), 2)
                local, resale = pair[LOCAL_CALL_PATH], pair[f'/x-kix-contract-only/read/{query}']
                for (observed, _), (_, other_expected) in ((local, resale), (resale, local)):
                    with self.assertRaisesRegex(AssertionError, 'reply mismatch'):
                        self._assert_reply(observed, other_expected)


class _BoundResaleReadCase(_CommerceDispatchCase):
    def _pinned_resale_replay(self, manifest, replay_ref):
        pins = {row['name']: row for row in manifest['vectors']}
        self.assertEqual(replay_ref, pins['resale-read-transport']['path'])
        replay = self._pinned_json(replay_ref, pins['resale-read-transport']['sha256'])
        self.assertEqual(replay['source'], pins['qualified-market-setup']['path'])
        source = self._pinned_json(replay['source'], pins['qualified-market-setup']['sha256'])
        return replay, source

    def _local_call(self, gate, request):
        from integration_gate.schema import parse_envelope

        status, result, _ = gate.perform(*parse_envelope(request, self.catalogue.commands))
        return status, result

    def _replay_resale_setup(self, replay, steps, *, checkpoint=None):
        from integration_gate.catalogue import load_catalogue

        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        for step_id in replay['setup']:
            step = steps[step_id]
            self.assertEqual(step['expected']['kind'], 'accept', step_id)
            status, result = self._local_call(gate, step['envelope'])
            self.assertEqual(status, 200, (step_id, result))
            if checkpoint is not None:
                checkpoint(gate, step_id)
        return gate

    def _replay_bound_resale_step(self, gate, actor, step):
        status, result = self._local_call(gate, {
            'operationId': 'bound-' + step['id'],
            'actor': actor,
            'action': step['action'],
            'body': step['body'],
        })
        if 'error' in step:
            self.assertEqual((status, result), (
                422, {'error': step['error'], 'rejected': True},
            ), step['id'])
        else:
            self.assertEqual(status, 200, (step['id'], result))
        return result

    def _replay_bound_resale(self, replay, source, *, checkpoint=None):
        steps = {row['id']: row for row in source['vectors']}
        gate = self._replay_resale_setup(replay, steps)
        for step in replay['bound_companion']:
            self._replay_bound_resale_step(gate, replay['recovery']['actor'], step)
            if checkpoint is not None and 'error' not in step:
                checkpoint(gate, step['id'])
        return gate


class ReadReadinessRefusalTests(_BoundResaleReadCase):
    @classmethod
    def setUpClass(cls):
        vector_path = COMMERCE_VECTORS / 'commerce-read-readiness-refusals.vectors.json'
        cls.record = json.loads(vector_path.read_bytes())

    def _dispatch_gate(self, store):
        return self._enable_inline_reads(super()._dispatch_gate(store), resale_only=False)

    def test_all_published_reads_refused(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.constants import LOCAL_CALL_PATH
        from readiness.store import JOURNAL_NAME, ReadinessStore

        self.assertEqual(self.record['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        rows, bindings = self.record['vectors'], index['bindings']
        key_fields = ('manifest_sha256', 'method', 'path', 'query')
        self.assertEqual(len(rows), 16)
        self.assertEqual(
            [tuple(row[field] for field in key_fields) for row in rows],
            [tuple(binding[field] for field in key_fields) for binding in bindings],
        )
        schema_paths = {binding['request_schema_ref'].split('#')[0] for binding in bindings}
        schemas = {path: json.loads((ROOT / path).read_bytes()) for path in schema_paths}
        self.catalogue = load_catalogue(ROOT)
        directory = self.enterContext(TemporaryDirectory())
        store = ReadinessStore.open(directory)
        self.addCleanup(store.close)
        journal = store.directory / JOURNAL_NAME
        baseline = journal.read_bytes()
        gate = self._dispatch_gate(store)
        refusal = {'http_status': 422, 'body': {'error': 'READINESS_FSM_REFUSED', 'rejected': True}}

        with (
            patch.object(gate.fsm, 'read', wraps=gate.fsm.read) as local_read,
            patch.object(gate.resale_reads, 'read', wraps=gate.resale_reads.read) as resale_read,
            patch.object(store, 'append', wraps=store.append) as append,
            patch.object(gate, 'perform', wraps=gate.perform) as local_dispatch,
            patch.object(gate, 'perform_read', wraps=gate.perform_read) as resale_dispatch,
        ):
            for row, binding in zip(rows, bindings, strict=True):
                digest, method, path, query = (row[field] for field in key_fields)
                with self.subTest(binding=(digest, method, path, query)):
                    request = row['request']
                    is_local = path == LOCAL_CALL_PATH
                    schema_path, pointer = binding['request_schema_ref'].split('#')
                    document = schemas[schema_path]
                    schema = self._pointer_value(document, pointer)
                    self.assertTrue(self._matches_schema(
                        schema, request['body'] if is_local else request, document,
                    ), request)

                    local_dispatch.reset_mock()
                    resale_dispatch.reset_mock()
                    status, body, observation = self._route_read(gate, method, path, request)
                    if is_local:
                        local_dispatch.assert_called_once()
                        self.assertEqual(local_dispatch.call_args.args[:4], (
                            request['operationId'], request['actor'], query, request['body'],
                        ))
                        resale_dispatch.assert_not_called()
                    else:
                        resale_dispatch.assert_called_once_with(query, request)
                        local_dispatch.assert_not_called()
                    observed = commerce.canonical({'http_status': status, 'body': body})
                    self.assertEqual(observed, commerce.canonical(row['expected']))
                    self.assertEqual(observed, commerce.canonical(refusal))
                    self.assertEqual(observation['journalDecision'], 'not_attempted')
                    local_read.assert_not_called()
                    resale_read.assert_not_called()
                    append.assert_not_called()
                    self.assertEqual(journal.read_bytes(), baseline)

    def test_in_memory_controls_reach_read_handlers(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        replay_path = 'reference/read_model/vectors/resale-read-transport.json'
        replay = json.loads((ROOT / replay_path).read_bytes())
        source = json.loads((ROOT / replay['source']).read_bytes())
        gate = self._replay_bound_resale(replay, source)
        controls = [row for row in self.record['vectors'] if row['query'] == 'get_listing']
        self.assertCountEqual(
            [row['path'] for row in controls],
            [LOCAL_CALL_PATH, '/x-kix-contract-only/read/get_listing'],
        )
        for row in controls:
            path, query, request = (row[field] for field in ('path', 'query', 'request'))
            with (
                self.subTest(path=path),
                patch.object(gate.fsm, 'read', wraps=gate.fsm.read) as local_read,
                patch.object(gate.resale_reads, 'read', wraps=gate.resale_reads.read) as resale_read,
            ):
                status, body, _ = self._route_read(gate, row['method'], path, request)
                self.assertEqual(status, 200, body)
                self.assertEqual(body['fixture_mode'], 'REFERENCE_IN_MEMORY')
                if path == LOCAL_CALL_PATH:
                    local_read.assert_called_once_with(query, request['body'])
                    resale_read.assert_not_called()
                    self.assertIsInstance(body['result'], dict)
                else:
                    resale_read.assert_called_once_with(query, request)
                    local_read.assert_not_called()
                    self.assertIsInstance(body['body'], dict)


class CrossedReadEnvelopeTests(_BoundResaleReadCase):
    def test_published_requests_on_both_routes(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        record = json.loads((COMMERCE_VECTORS / 'commerce-crossed-read-envelopes.vectors.json').read_bytes())
        self.assertEqual(record['record_schema_version'], 'kix-commerce-crossed-read-envelopes/1')
        self.assertIs(record['normative'], False)
        self.assertEqual(record['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        profiles = {row['profile_revision']: row for row in index['profiles']}
        resale = profiles['commerce-resale-read-transport-1']
        digests = {READ_MODEL_REFERENCE_MANIFEST_SHA256, resale['manifest_sha256']}
        queries = {'get_listing', 'get_right', 'get_presentation', 'get_settlement'}

        def binding_key(row):
            return tuple(row[field] for field in ('manifest_sha256', 'method', 'path', 'query'))

        routes = [
            binding_key(row) for row in index['bindings']
            if row['manifest_sha256'] in digests and row['query'] in queries
        ]
        self.assertEqual(len(routes), 8)
        source_path = 'sdk/conformance/vectors/commerce-read-query-digests.vectors.json'
        source_record = json.loads((ROOT / source_path).read_bytes())
        vectors = source_record['vectors']
        self.assertCountEqual([binding_key(vector) for vector in vectors], routes)
        self.assertEqual(len(set(routes)), len(routes))
        self.assertEqual({(route[0], route[3]) for route in routes}, {
            (digest, query) for digest in digests for query in queries
        })
        cases = record['cases']
        self.assertCountEqual(
            [(case['request_ref'], binding_key(case)) for case in cases],
            [(f'{source_path}#/vectors/{i}', route)
             for i, vector in enumerate(vectors) for route in routes if route[3] == vector['query']],
        )

        manifest = self._pinned_json(resale['manifest_path'], resale['manifest_sha256'])
        replay, source = self._pinned_resale_replay(
            manifest, 'reference/read_model/vectors/resale-read-transport.json',
        )
        gate = self._enable_inline_reads(self._replay_bound_resale(replay, source), resale_only=False)
        with (
            patch.object(gate, 'perform', wraps=gate.perform) as local_dispatch,
            patch.object(gate, 'perform_read', wraps=gate.perform_read) as resale_dispatch,
        ):
            for case in cases:
                request_ref = case['request_ref']
                vector = self._pointer_value(source_record, request_ref.split('#')[1])
                source_key = binding_key(vector)
                destination = binding_key(case)
                _, method, path, query = destination
                with self.subTest(request_ref=request_ref, source=source_key, destination=destination):
                    local_dispatch.reset_mock()
                    resale_dispatch.reset_mock()
                    gate.on_core.reset_mock()
                    before = commerce.snapshot(gate.fsm)
                    request = vector['request']
                    status, reply, observation = self._route_read(gate, method, path, request)
                    observed = {'http_status': status}
                    if source_key == destination:
                        self.assertEqual(status, 200, reply)
                        self.assertEqual(reply['fixture_mode'], 'REFERENCE_IN_MEMORY')
                        self.assertEqual(reply['query_digest'], vector['query_digest'])
                        if path == LOCAL_CALL_PATH:
                            local_dispatch.assert_called_once()
                            self.assertEqual(local_dispatch.call_args.args[:4], (
                                request['operationId'], request['actor'], query, request['body'],
                            ))
                            resale_dispatch.assert_not_called()
                        else:
                            resale_dispatch.assert_called_once_with(query, request)
                            local_dispatch.assert_not_called()
                    else:
                        error = 'ENVELOPE_UNKNOWN_FIELDS' if path == LOCAL_CALL_PATH else 'READ_REQUEST_INVALID'
                        self.assertEqual(status, 400, reply)
                        self.assertEqual(
                            commerce.canonical(reply), commerce.canonical({'error': error, 'rejected': True}),
                        )
                        observed['body'] = reply
                        local_dispatch.assert_not_called()
                        resale_dispatch.assert_not_called()
                        gate.on_core.assert_not_called()
                        self.assertEqual(observation['journalDecision'], 'not_attempted')
                    self.assertEqual(commerce.canonical(observed), commerce.canonical(case['expected']))
                    self.assertEqual(commerce.snapshot(gate.fsm), before)


class ReadQueryDigestTests(_BoundResaleReadCase):
    def test_paired_read_query_digests(self):
        from integration_gate.constants import LOCAL_CALL_PATH
        from integration_gate.read_schema import READ_PATHS, parse_read

        replay_path = ROOT / 'reference/read_model/vectors/resale-read-transport.json'
        replay = json.loads(replay_path.read_bytes())
        source = json.loads((ROOT / replay['source']).read_bytes())
        gate = self._replay_bound_resale(replay, source)

        read_ids = {'holder-listing', 'right-holder', 'presentation-current', 'settlement-organizer'}
        resale_requests = {
            row['query']: row['request'] for row in replay['bound_reads'] if row['id'] in read_ids
        }
        vector_path = COMMERCE_VECTORS / 'commerce-read-query-digests.vectors.json'
        vectors = json.loads(vector_path.read_bytes())['vectors']
        self.assertEqual(len(vectors), 8)
        for vector in vectors:
            path, query, request = (vector[field] for field in ('path', 'query', 'request'))
            with self.subTest(path=path, query=query, manifest_sha256=vector['manifest_sha256']):
                self.assertEqual(vector['method'], 'POST')
                if path == LOCAL_CALL_PATH:
                    self.assertEqual(query, request['action'])
                    status, result = self._local_call(gate, request)
                    result_field = 'result'
                    if query == 'get_settlement':
                        self.assertEqual(request['body'], {'settlement_id': 'settle-read-1'})
                else:
                    self.assertEqual(query, READ_PATHS[path])
                    self.assertEqual(request, resale_requests[query])
                    status, result, _ = gate.perform_read(query, parse_read(query, request))
                    result_field = 'body'
                    if query == 'get_settlement':
                        self.assertEqual(request, {'actor': 'organizer', 'listing_id': 'list-1'})

                self.assertEqual(status, 200, result)
                self.assertEqual(result['fixture_mode'], 'REFERENCE_IN_MEMORY')
                self.assertEqual(result['query_digest'], vector['query_digest'])
                self.assertIsInstance(result[result_field], dict)
                if query == 'get_settlement':
                    self.assertEqual(result[result_field]['settlement_id'], 'settle-read-1')

    def test_unicode_presentation_read_digests(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        vector_path = COMMERCE_VECTORS / 'commerce-unicode-read-digests.vectors.json'
        record = json.loads(vector_path.read_bytes())
        self.assertEqual(record['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        profiles = {row['profile_revision']: row for row in index['profiles']}
        resale = profiles['commerce-resale-read-transport-1']
        manifest = self._pinned_json(resale['manifest_path'], resale['manifest_sha256'])
        replay, source = self._pinned_resale_replay(
            manifest, 'reference/read_model/vectors/resale-read-transport.json',
        )
        gate = self._enable_inline_reads(self._replay_bound_resale(replay, source), resale_only=False)

        query = 'get_presentation'
        labels = {'current': 'buyer-2', 'hangul-nfc': '\uac00', 'hangul-nfd': '\u1100\u1161'}
        transports = (
            (profiles['read-model-reference-1'], LOCAL_CALL_PATH, 'result'),
            (resale, f'/x-kix-contract-only/read/{query}', 'body'),
        )
        key_fields = ('manifest_sha256', 'method', 'path', 'query')
        vectors = record['vectors']
        self.assertEqual(len(vectors), len(transports) * len(labels))
        control, = (row['request'] for row in replay['bound_reads'] if row['id'] == 'presentation-current')
        self.assertEqual(control, {'actor': 'buyer-2', 'right_id': 'issue-1', 'version': 2, 'holder_role': 'buyer-2'})
        for profile, path, result_field in transports:
            method = 'POST'
            key = (profile['manifest_sha256'], method, path, query)
            bindings = [row for row in index['bindings'] if tuple(row[field] for field in key_fields) == key]
            self.assertEqual(len(bindings), 1, key)
            cases = [row for row in vectors if tuple(row[field] for field in key_fields) == key]
            self.assertCountEqual([row['case_id'] for row in cases], list(labels), key)
            digests = {}
            for row in cases:
                case_id, request = row['case_id'], row['request']
                with self.subTest(binding=key, case=case_id):
                    label = labels[case_id]
                    expected_request = {**control, 'holder_role': label}
                    if path == LOCAL_CALL_PATH:
                        actor = expected_request.pop('actor')
                        expected_request = {
                            'operationId': 'query-digest-get_presentation',
                            'actor': actor,
                            'action': query,
                            'body': expected_request,
                        }
                    self.assertEqual(request, expected_request)
                    before = commerce.snapshot(gate.fsm)
                    status, reply, _ = self._route_read(gate, method, path, request)
                    self.assertEqual(commerce.snapshot(gate.fsm), before)
                    self.assertEqual(status, 200, reply)
                    self.assertEqual(reply['fixture_mode'], 'REFERENCE_IN_MEMORY')
                    self.assertEqual(reply['query_digest'], row['query_digest'])
                    presentation = reply[result_field]['presentation']
                    self.assertEqual(presentation['right_id'], control['right_id'])
                    self.assertEqual(presentation['version'], control['version'])
                    self.assertEqual(presentation['holder_role'], label)
                    self.assertEqual(presentation['current_version'], control['version'])
                    self.assertEqual(presentation['current_holder_role'], control['holder_role'])
                    matches = row['expected']['matches_current_right']
                    self.assertIs(matches, case_id == 'current')
                    self.assertIs(presentation['matches_current_right'], matches)
                    digests[case_id] = reply['query_digest']
            if 'hangul-nfc' in digests and 'hangul-nfd' in digests:
                self.assertNotEqual(digests['hangul-nfc'], digests['hangul-nfd'], key)


class ResalePointResponseTests(_BoundResaleReadCase):
    def test_bound_point_response_schemas(self):
        from integration_gate.constants import LOCAL_CALL_PATH
        from integration_gate.read_schema import READ_PATHS, parse_read

        vector_path = COMMERCE_VECTORS / 'commerce-resale-point-responses.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        digest, method = vector['manifest_sha256'], vector['method']
        self.assertEqual(method, 'POST')
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        replay, source = self._pinned_resale_replay(manifest, vector['replay_ref'])
        reads = {row['id']: row for row in replay['bound_reads']}
        gate = self._replay_bound_resale(replay, source)

        schemas, genuine = {}, {}
        for row in vector['genuine']:
            case, path, query, read_id = (row[key] for key in ('id', 'path', 'query', 'read_id'))
            with self.subTest(query=query, read_id=read_id):
                binding, = [entry for entry in index['bindings']
                            if (entry['manifest_sha256'], entry['method'], entry['path'], entry['query'])
                            == (digest, method, path, query)]
                response_ref = binding['response_ref']
                openapi_path, fragment = response_ref.split('#')
                self.assertEqual(openapi_path, openapi_pin['path'])
                schema = self._pointer_value(openapi, fragment)
                operation = openapi['paths'][path][method.lower()]
                self.assertEqual(operation['operationId'], query)
                self.assertIs(schema, operation['responses']['200']['content']['application/json']['schema'])

                read = reads[read_id]
                self.assertEqual(READ_PATHS[path], query)
                self.assertEqual(read['query'], query)
                request = read['request']
                status, reply, _ = gate.perform_read(query, parse_read(query, request))
                self.assertEqual(status, 200, reply)
                schemas[case], genuine[case] = schema, reply
                self.assertIs(row['expected_valid'], True)
                self.assertTrue(self._matches_schema(schema, reply, openapi), (response_ref, reply))
                if query == 'get_settlement':
                    self.assertEqual(request, {'actor': 'organizer', 'listing_id': 'list-1'})
                    self.assertEqual(reply['body']['settlement_id'], 'settle-read-1')

        original = {case: commerce.canonical(reply).encode('utf-8') for case, reply in genuine.items()}
        for row in vector['variants']:
            with self.subTest(variant=row['id'], base=row['base']):
                replies = genuine
                value_from = row.get('value_from')
                if value_from:
                    request_path, pointer = value_from['request_ref'].split('#')
                    digest_vectors = json.loads((ROOT / request_path).read_bytes())
                    local = self._pointer_value(digest_vectors, pointer)
                    self.assertEqual((local['method'], local['path'], local['query']),
                                     (method, LOCAL_CALL_PATH, 'get_listing'))
                    status, local_reply = self._local_call(gate, local['request'])
                    self.assertEqual(status, 200, local_reply)
                    self.assertIsInstance(local_reply['result'], dict)
                    self.assertEqual(local_reply['query_digest'], local['query_digest'])
                    replies = {**genuine, value_from['id']: local_reply}

                reply = self._response_variant(row, replies)
                self.assertNotEqual(commerce.canonical(reply).encode('utf-8'), original[row['base']])
                self.assertIs(row['expected_valid'], False)
                self.assertFalse(self._matches_schema(schemas[row['base']], reply, openapi), reply)

        for case, reply in genuine.items():
            with self.subTest(case=case, matcher='watermark generation with trailing newline'):
                malformed = deepcopy(reply)
                malformed['accepted_through']['generation'] += '\n'
                self.assertFalse(self._matches_schema(schemas[case], malformed, openapi))

        with self.subTest(matcher='FixtureClaim.obligations items'):
            malformed = deepcopy(genuine['settlement'])
            obligations = malformed['body']['claim']['obligations']
            self.assertTrue(obligations)
            obligations[0]['face'] = True
            self.assertFalse(self._matches_schema(schemas['settlement'], malformed, openapi))
        self.assertEqual({case: commerce.canonical(reply).encode('utf-8')
                          for case, reply in genuine.items()}, original)


class SettlementReadPhaseTests(_BoundResaleReadCase):
    def _route_contract(self, binding, profile, manifest, request):
        from integration_gate.constants import LOCAL_CALL_PATH

        gate_pin = manifest['contract']['integration_gate']
        gate_doc = self._pinned_json(profile['integration_gate_input'], gate_pin['sha256'])
        path, query = binding['path'], binding['query']
        operation = gate_doc['paths'][path][binding['method'].lower()]
        response_path, response_pointer = binding['response_ref'].split('#')
        request_path, request_pointer = binding['request_schema_ref'].split('#')
        self.assertEqual(request_path, response_path)
        if path == LOCAL_CALL_PATH:
            pin = manifest['contract']['contract_only']
            self.assertEqual(response_path, pin['path'])
            document = self._pinned_json(response_path, pin['sha256'])
            local_operation, = [row for row in gate_doc['x-kix-local-call-operations']
                                if row['operationId'] == query]
            self.assertEqual(local_operation['action'], request['action'])
            self.assertIs(local_operation['x-kix-read-only'], True)
            self.assertEqual(local_operation['requestBodySchema'],
                             f"{Path(request_path).name}#{request_pointer}")
            keys = self._pointer_value(document, response_pointer)['keys']
            schemas = {200: {
                'type': 'object', 'required': keys, 'additionalProperties': False,
                'properties': {key: {} for key in keys},
            }}
            request_body, payload_field = request['body'], 'result'
        else:
            self.assertEqual(response_path, gate_pin['path'])
            self.assertEqual(response_path, profile['integration_gate_input'])
            self.assertEqual(operation['operationId'], query)
            document = gate_doc
            schemas = {status: operation['responses'][str(status)]['content']['application/json']['schema']
                       for status in (200, 404)}
            self.assertIs(self._pointer_value(document, response_pointer), schemas[200])
            self.assertIs(self._pointer_value(document, request_pointer),
                          operation['requestBody']['content']['application/json']['schema'])
            request_body, payload_field = request, 'body'
        request_schema = self._pointer_value(document, request_pointer)
        self.assertTrue(self._matches_schema(request_schema, request_body, document), request)
        return document, schemas, payload_field, request_schema

    def _assert_checkpoint(self, expected, status, reply, payload_field):
        self.assertEqual(status, expected['http_status'], reply)
        if status == 404:
            self.assertEqual(reply, expected['body'])
            return

        view = reply[payload_field]
        self.assertEqual(view['settlement_id'], 'settle-read-1')
        self.assertEqual(view['trade_id'], 'list-1')
        self.assertEqual(view['currency'], 'KRW')
        self.assertIs(view['funds_executed'], False)
        for field, value in expected['view'].items():
            if field == 'claim' and value is not None:
                self.assertEqual({key: view['claim'][key] for key in value}, value)
            else:
                self.assertEqual(view[field], value, f'settlement checkpoint {field}')

    def _settlement_read_routes(self, record):
        self.assertEqual(record['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / record['binding_index']).read_bytes())
        key_fields = ('manifest_sha256', 'method', 'path', 'query')

        manifests, requests, contracts = {}, {}, {}
        for route in record['routes']:
            route_id = route['id']
            key = tuple(route[field] for field in key_fields)
            binding, = [row for row in index['bindings']
                        if tuple(row[field] for field in key_fields) == key]
            profile, = [row for row in index['profiles'] if row['manifest_sha256'] == key[0]]
            manifest = self._pinned_json(profile['manifest_path'], key[0])
            manifests[profile['profile_revision']] = manifest
            request_path, request_pointer = route['request_ref'].split('#')
            request_vector = self._pointer_value(json.loads((ROOT / request_path).read_bytes()), request_pointer)
            self.assertEqual(tuple(request_vector[field] for field in key_fields), key)
            requests[route_id] = request_vector
            contracts[route_id] = self._route_contract(binding, profile, manifest, request_vector['request'])

        return manifests['commerce-resale-read-transport-1'], requests, contracts

    def _settlement_replay(self, manifest, replay_ref):
        replay, source = self._pinned_resale_replay(manifest, replay_ref)
        self.assertEqual(replay['setup'][-1], 'resale-market/market-pay')
        steps = {step['id']: step for step in source['vectors']}
        gate = self._enable_inline_reads(self._replay_resale_setup(replay, steps), resale_only=False)
        return gate, replay

    def _apply_checkpoint_writes(self, gate, replay, write_ids):
        for write_id in write_ids:
            step, = [step for step in replay['bound_companion'] if step['id'] == write_id]
            status, receipt = self._local_call(gate, {
                'operationId': 'bound-' + write_id,
                'actor': replay['recovery']['actor'],
                'action': step['action'],
                'body': step['body'],
            })
            self.assertEqual(status, 200, (write_id, receipt))
            self.assertIs(receipt['duplicate'], False, write_id)

    def _read_settlement_without_changes(self, gate, vector, request):
        before = commerce.snapshot(gate.fsm)
        self.assertEqual(before.keys(), {'reservation', 'resale', 'settlement', 'admission', 'credit'})
        status, reply, _ = self._route_read(gate, vector['method'], vector['path'], request)
        self.assertEqual(commerce.snapshot(gate.fsm), before, (vector['path'], request))
        return status, reply, len(before['settlement'][1])

    def test_paired_settlement_read_phases(self):
        vector_path = COMMERCE_VECTORS / 'commerce-settlement-read-phases.vectors.json'
        record = json.loads(vector_path.read_bytes())
        manifest, requests, contracts = self._settlement_read_routes(record)
        gate, replay = self._settlement_replay(manifest, record['replay_ref'])

        genuine, expectations = {}, {}
        for checkpoint in record['checkpoints']:
            checkpoint_id = checkpoint['id']
            expectations[checkpoint_id] = checkpoint['expected']
            self._apply_checkpoint_writes(gate, replay, checkpoint['write_ids'])

            views = []
            for route_id, vector in requests.items():
                context = (checkpoint_id, route_id)
                document, schemas, payload_field, _ = contracts[route_id]
                status, reply, position = self._read_settlement_without_changes(gate, vector, vector['request'])
                expected = expectations[checkpoint_id][route_id]
                self.assertEqual(status, expected['http_status'], (context, reply))
                self.assertTrue(self._matches_schema(schemas[status], reply, document), (context, reply))
                self._assert_checkpoint(expected, status, reply, payload_field)
                genuine[context] = deepcopy(reply)
                if status == 200:
                    self.assertEqual({key: reply[key] for key in SETTLEMENT_READ_ENVELOPE},
                                     SETTLEMENT_READ_ENVELOPE, context)
                    self.assertEqual(reply['query_digest'], vector['query_digest'], context)
                    cut = reply['accepted_through']
                    if payload_field == 'result':
                        self.assertEqual(reply['query'], vector['query'], context)
                        self.assertEqual(cut, {'journal_entries': position}, context)
                    else:
                        self.assertEqual((cut['source'], cut['journal_entries']), ('settlement', position), context)
                        self.assertTrue(gate.resale_reads._covers(cut, cut), context)
                    views.append(reply[payload_field])

            if len(views) == 2:
                self.assertEqual(views[0], views[1], checkpoint_id)

        for swap in record['swaps']:
            route_id, target, source_id = (swap[field] for field in ('route', 'checkpoint', 'from_checkpoint'))
            with self.subTest(route=route_id, checkpoint=target, from_checkpoint=source_id):
                document, schemas, payload_field, _ = contracts[route_id]
                swapped = deepcopy(genuine[target, route_id])
                swapped[payload_field] = deepcopy(genuine[source_id, route_id][payload_field])
                self.assertTrue(self._matches_schema(schemas[200], swapped, document), swapped)
                with self.assertRaisesRegex(AssertionError, 'settlement checkpoint phase'):
                    self._assert_checkpoint(expectations[target][route_id], 200, swapped, payload_field)

    def test_settlement_subject_collision(self):
        vector_path = COMMERCE_VECTORS / 'commerce-settlement-subject-collision.vectors.json'
        record = json.loads(vector_path.read_bytes())
        checkpoint_path, pointer = record['checkpoint_ref'].split('#')
        phases = json.loads((ROOT / checkpoint_path).read_bytes())
        committed = self._pointer_value(phases, pointer)
        self.assertEqual(committed['id'], 'after-commit')
        manifest, requests, contracts = self._settlement_read_routes({
            'binding_index': record['binding_index'],
            'routes': phases['routes'],
        })
        gate, replay = self._settlement_replay(manifest, phases['replay_ref'])
        write_ids = []
        for checkpoint in phases['checkpoints']:
            write_ids.extend(checkpoint['write_ids'])
            if checkpoint is committed:
                break
        self.assertEqual(write_ids, ['initiate', 'bind', 'authorize', 'capture', 'commit'])
        self._apply_checkpoint_writes(gate, replay, write_ids)

        self.assertEqual([row['write_id'] for row in record['second_writes']],
                         ['initiate', 'authorize', 'capture', 'commit'])
        for row in record['second_writes']:
            step, = [step for step in replay['bound_companion'] if step['id'] == row['write_id']]
            status, receipt = self._local_call(gate, {
                'operationId': row['operationId'],
                'actor': replay['recovery']['actor'],
                'action': step['action'],
                'body': {**step['body'], **row['body_overrides']},
            })
            self.assertEqual(status, 200, (row['write_id'], receipt))
            self.assertIs(receipt['duplicate'], False, row['write_id'])

        def assert_claim_identity(claim, expected):
            self.assertEqual({key: claim[key] for key in ('claim_id', 'trade_id')},
                             expected, 'settlement claim identity')

        shared_view = record['shared_view']
        shared_claim = {field: shared_view[field] for field in ('gross', 'currency', 'funds_executed')}
        self.assertCountEqual([case['route'] for case in record['cases']], requests)
        replies, expectations = {}, {}
        for case in record['cases']:
            route, request, expected = (case[field] for field in ('route', 'request', 'expected'))
            with self.subTest(route=route):
                template = requests[route]
                document, schemas, payload_field, request_schema = contracts[route]
                if payload_field == 'result':
                    request_body = request['body']
                    digest_input = {'action': request['action'], 'body': request_body}
                else:
                    request_body = request
                    digest_input = {'query': template['query'], 'input': request}
                self.assertTrue(self._matches_schema(request_schema, request_body, document), request)
                status, reply, position = self._read_settlement_without_changes(gate, template, request)
                self.assertEqual(status, expected['http_status'], reply)
                self.assertTrue(self._matches_schema(schemas[200], reply, document), reply)
                self.assertEqual({key: reply[key] for key in SETTLEMENT_READ_ENVELOPE}, SETTLEMENT_READ_ENVELOPE)
                digest = hashlib.sha256(commerce.canonical(digest_input).encode('utf-8')).hexdigest()
                self.assertEqual(reply['query_digest'], digest)
                self.assertEqual(digest, expected['query_digest'])
                self.assertEqual(position, record['settlement_journal_entries'])
                cut = reply['accepted_through']
                if payload_field == 'result':
                    self.assertEqual(reply['query'], template['query'])
                    self.assertEqual(cut, {'journal_entries': position})
                    self.assertNotEqual(digest, template['query_digest'])
                else:
                    self.assertEqual((cut['source'], cut['journal_entries']), ('settlement', position))
                    self.assertTrue(gate.resale_reads._covers(cut, cut), cut)

                view = reply[payload_field]
                outer_identity = {key: expected[key] for key in ('settlement_id', 'trade_id', 'commit_movement_id')}
                expected_view = {**outer_identity, **shared_view}
                self.assertEqual({key: view[key] for key in expected_view}, expected_view)
                self.assertIs(view['funds_executed'], False)
                self.assertEqual({key: view['claim'][key] for key in shared_claim}, shared_claim)
                assert_claim_identity(view['claim'], expected['claim'])
                replies[route], expectations[route] = deepcopy(reply), expected

        self.assertCountEqual([swap['base'] for swap in record['swaps']], replies.keys())
        for swap in record['swaps']:
            route = swap['base']
            with self.subTest(swap=route):
                document, schemas, payload_field, _ = contracts[route]
                swapped = self._response_variant(swap, replies)
                self.assertTrue(self._matches_schema(schemas[200], swapped, document), swapped)
                view = swapped[payload_field]
                claim = view['claim']
                original = replies[route]
                self.assertEqual({
                    **swapped, payload_field: {**view, 'claim': original[payload_field]['claim']},
                }, original)
                self.assertEqual({key: claim[key] for key in shared_claim}, shared_claim)
                with self.assertRaisesRegex(AssertionError, 'settlement claim identity'):
                    assert_claim_identity(claim, expectations[route]['claim'])

    def test_settlement_trade_binding(self):
        from integration_gate.catalogue import load_catalogue

        record = json.loads((COMMERCE_VECTORS / 'commerce-settlement-trade-binding.vectors.json').read_bytes())
        route_path, pointer = record['routes_ref'].split('#')
        phases = json.loads((ROOT / route_path).read_bytes())
        manifest, requests, contracts = self._settlement_read_routes({
            'binding_index': record['binding_index'],
            'routes': self._pointer_value(phases, pointer),
        })
        _, source = self._pinned_resale_replay(manifest, phases['replay_ref'])
        steps = {step['id']: step for step in source['vectors']}
        setup = steps[record['setup_target']]['setup']
        bind_id = 'booking-resale/bind-resale'
        commit_id = 'booking-resale/settle-resale-commit'
        bind_position = setup.index(bind_id)
        self.assertGreater(setup.index(commit_id), bind_position)
        write_ids = [*setup[:bind_position + 1], commit_id]
        self.catalogue = load_catalogue(ROOT)
        actor = record['actor']

        for case in record['cases']:
            with self.subTest(case=case['id']):
                gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
                identifiers = {field: case[field] for field in ('listing_id', 'settlement_id', 'trade_id')}
                receipts = {}
                for write_id in write_ids:
                    step = steps[write_id]
                    self.assertEqual(step['expected']['kind'], 'accept', write_id)
                    envelope = deepcopy(step['envelope'])
                    body = envelope['body']
                    for field in body.keys() & identifiers.keys():
                        body[field] = identifiers[field]
                    status, receipt = self._local_call(gate, envelope)
                    self.assertEqual(status, 200, (write_id, receipt))
                    self.assertIs(receipt['duplicate'], False, write_id)
                    receipts[write_id] = receipt

                listing = receipts[bind_id]['listing']
                self.assertEqual(listing['listing_id'], case['listing_id'])
                self.assertEqual(listing['settlement_id'], case['settlement_id'])
                self.assertEqual(listing['settlement_gate'], 'BOUND')

                committed = receipts[commit_id]['settlement']
                self.assertEqual(committed['settlement_id'], case['settlement_id'])
                self.assertEqual(committed['trade_id'], case['trade_id'])
                self.assertEqual(committed['phase'], 'COMMITTED')
                self.assertEqual(committed['commit_movement_id'], 'mv-resale')
                self.assertIs(committed['funds_executed'], False)
                claim = committed['claim']
                self.assertEqual(claim['claim_id'], case['settlement_id'])
                self.assertEqual(claim['trade_id'], case['trade_id'])
                self.assertEqual(claim['confirmed_cash'], 12000)
                self.assertIs(claim['funds_executed'], False)

                self.assertEqual(case['expected'].keys(), requests.keys())
                for route_id, template in requests.items():
                    with self.subTest(route=route_id):
                        document, schemas, payload_field, request_schema = contracts[route_id]
                        request = deepcopy(template['request'])
                        request['actor'] = actor
                        if route_id == 'by-settlement-id':
                            request_body = request['body']
                            request_body['settlement_id'] = case['settlement_id']
                        else:
                            request_body = request
                            request_body['listing_id'] = case['listing_id']
                        self.assertTrue(self._matches_schema(request_schema, request_body, document), request)

                        expected = case['expected'][route_id]
                        status, reply, _ = self._read_settlement_without_changes(gate, template, request)
                        self.assertEqual(status, expected['http_status'], reply)
                        self.assertTrue(self._matches_schema(schemas[status], reply, document), reply)
                        if status == 200:
                            self.assertEqual(reply[payload_field], committed)
                        else:
                            self.assertEqual(reply, expected['body'])

    def test_cross_transport_settlement_watermarks(self):
        vector_path = COMMERCE_VECTORS / 'commerce-cross-transport-watermarks.vectors.json'
        record = json.loads(vector_path.read_bytes())
        manifest, requests, contracts = self._settlement_read_routes(record)
        checkpoint_path, pointer = record['checkpoint_ref'].split('#')
        phases = json.loads((ROOT / checkpoint_path).read_bytes())
        committed = self._pointer_value(phases, pointer)
        self.assertEqual(committed['id'], 'after-commit')
        write_ids = []
        for checkpoint in phases['checkpoints']:
            write_ids.extend(checkpoint['write_ids'])
            if checkpoint is committed:
                break
        self.assertEqual(write_ids, ['initiate', 'bind', 'authorize', 'capture', 'commit'])
        gate, replay = self._settlement_replay(manifest, phases['replay_ref'])
        self._apply_checkpoint_writes(gate, replay, write_ids)

        captures = {}
        self.assertCountEqual([row['id'] for row in record['captures']], requests)
        for capture in record['captures']:
            route = capture['id']
            vector = requests[route]
            document, schemas, payload_field, _ = contracts[route]
            status, reply, position = self._read_settlement_without_changes(gate, vector, vector['request'])
            self.assertEqual(status, 200, reply)
            self.assertTrue(self._matches_schema(schemas[200], reply, document), route)
            self._assert_checkpoint(committed['expected'][route], status, reply, payload_field)
            self.assertEqual({key: reply[key] for key in SETTLEMENT_READ_ENVELOPE}, SETTLEMENT_READ_ENVELOPE)
            self.assertEqual(reply['query_digest'], vector['query_digest'])
            watermark = reply['accepted_through']
            generated = set(capture['generated_watermark_fields'])
            self.assertEqual(watermark.keys() - generated, capture['accepted_through'].keys())
            self.assertTrue(generated <= watermark.keys())
            self.assertEqual({key: watermark[key] for key in capture['accepted_through']},
                             capture['accepted_through'])
            self.assertEqual(watermark['journal_entries'], position)
            captures[route] = deepcopy(reply)

        local, resale = captures['by-settlement-id'], captures['by-listing-id']
        self.assertEqual(local['query'], 'get_settlement')
        self.assertEqual(commerce.canonical(local['result']), commerce.canonical(resale['body']))
        self.assertEqual(local['accepted_through'], {'journal_entries': 4})
        signed = resale['accepted_through']
        self.assertEqual(signed.keys(), {'source', 'generation', 'journal_entries', 'token'})
        self.assertEqual((signed['source'], signed['journal_entries']), ('settlement', 4))

        def captured_value(ref):
            capture_id, pointer = ref.split('#')
            return self._pointer_value(captures[capture_id], pointer)

        for case in record['cases']:
            with self.subTest(case=case['id']):
                route = case['route']
                vector = requests[route]
                document, schemas, payload_field, request_schema = contracts[route]
                request = deepcopy(vector['request'])
                parent, field = case['path'].rsplit('/', 1)
                target = self._pointer_value(request, parent)
                self.assertNotIn(field, target)
                target[field] = deepcopy(captured_value(case['minimum_watermark_from']))
                expected = case['expected']
                status, reply, _ = self._read_settlement_without_changes(gate, vector, request)
                self.assertEqual(status, expected['http_status'], reply)
                request_body = request['body'] if payload_field == 'result' else request
                self.assertEqual(self._matches_schema(request_schema, request_body, document), status == 200)
                if status == 200:
                    self.assertTrue(self._matches_schema(schemas[200], reply, document), reply)
                    self.assertEqual(commerce.canonical(reply['body']),
                                     commerce.canonical(captured_value(expected['body_from'])))
                    self.assertEqual(reply['accepted_through'], captured_value(expected['accepted_through_from']))
                    canonical = commerce.canonical({'query': vector['query'], 'input': request})
                    self.assertEqual(reply['query_digest'], hashlib.sha256(canonical.encode('utf-8')).hexdigest())
                else:
                    self.assertEqual(commerce.canonical(reply), commerce.canonical(expected['body']))
                if route == 'by-settlement-id':
                    # The SDK test submits this same rejected envelope to the client.
                    self.cross_transport_replay = {'local_request': request, 'resale_watermark': signed}


class _RoutedResaleReadCase(_BoundResaleReadCase):
    def _dispatch_gate(self, store):
        return self._enable_inline_reads(super()._dispatch_gate(store))

    def _listing_page_contract(self, vector):
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        digest, method, path, query = (vector[key] for key in ('manifest_sha256', 'method', 'path', 'query'))
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        gate_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(gate_pin['path'], gate_pin['sha256'])
        binding, = [row for row in index['bindings']
                    if (row['manifest_sha256'], row['method'], row['path'], row['query'])
                    == (digest, method, path, query)]
        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, gate_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)
        return manifest, openapi, request_schema, response_schema

    def _accept_listing_fixture_write(self, gate, action, body):
        identity = body['idempotency_key']
        status, receipt = self._local_call(gate, {
            'operationId': identity, 'actor': 'fixture', 'action': action, 'body': body,
        })
        self.assertEqual(status, 200, (identity, receipt))
        self.assertIs(receipt['duplicate'], False, identity)
        return receipt

    def _listing_page_setup(self, vector, manifest, prefix):
        from integration_gate.catalogue import load_catalogue

        setup_pin, = [row for row in manifest['vectors'] if row['name'] == 'pagination-setup']
        self.assertEqual(vector['setup_ref'], setup_pin['path'])
        setup = self._pinned_json(setup_pin['path'], setup_pin['sha256'])
        steps = {row['id']: row for row in setup['steps']}
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)

        def write(step_id, suffix='', **overrides):
            step = steps[step_id]
            body = {**step['body'], **overrides, 'idempotency_key': f'{prefix}-{step_id}{suffix}'}
            self._accept_listing_fixture_write(gate, step['action'], body)
            return body

        write('reservation-clock')
        clock = write('resale-clock')['now_ms']
        shows = {show['show_id']: show for show in vector['shows']}
        for show_id, show in shows.items():
            write('register-show', f'-{show_id}', **show)

        def accept_listing(row, number):
            listing_id, show_id, slot = (row[key] for key in ('listing_id', 'show_id', 'slot'))
            suffix = f'-{listing_id}'
            reservation_id, order_id, right_id, quote_ref, holder = (
                f'{kind}{suffix}' for kind in ('reservation', 'order', 'issue', 'quote', 'holder')
            )
            payment_ref = f'{number:064x}'
            write('reserve-A', suffix, reservation_id=reservation_id, show_id=show_id,
                  slot=slot, buyer_role=holder)
            write('order-A', suffix, order_id=order_id, reservation_id=reservation_id, quote_ref=quote_ref)
            write('payment-A', suffix, order_id=order_id, payment_ref=payment_ref)
            write('issue-A', suffix, issuance_id=right_id, order_id=order_id)
            write('adopt-A', suffix, **shows[show_id], right_id=right_id, reservation_id=reservation_id,
                  slot=slot, buyer_role=holder, order_id=order_id, quote_ref=quote_ref, payment_ref=payment_ref)
            listing = write('list-A', suffix, listing_id=listing_id, right_id=right_id,
                            seller_role=holder, reservation_id=reservation_id)
            return {
                'listing_id': listing_id, 'show_id': show_id, 'amount': listing['amount'],
                'currency': steps['order-A']['expect']['paths']['reservation.currency'],
                'expires_ms': listing['expires_ms'], 'expired': False, 'phase': 'LISTED',
            }

        return gate, clock, accept_listing


class WatermarkRefusalPairTests(_RoutedResaleReadCase):
    def test_same_settlement_watermark_on_point_read_and_recovery(self):
        vector_path = COMMERCE_VECTORS / 'commerce-watermark-refusal-pair.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        digest, method = vector['manifest_sha256'], vector['method']
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        gate_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(gate_pin['path'], gate_pin['sha256'])
        replay, source = self._pinned_resale_replay(manifest, vector['replay_ref'])

        routes = {row['query']: row for row in vector['routes']}
        point, recovery = 'get_settlement', 'get_operation_recovery'
        self.assertCountEqual([row['query'] for row in vector['routes']], [point, recovery])
        operations = {}
        for query, route in routes.items():
            path = route['path']
            binding, = [row for row in index['bindings']
                        if (row['manifest_sha256'], row['method'], row['path'], row['query'])
                        == (digest, method, path, query)]
            operation = openapi['paths'][path][method.lower()]
            self.assertEqual(operation['operationId'], query)
            for ref, schema in (
                (binding['request_schema_ref'], operation['requestBody']['content']['application/json']['schema']),
                (binding['response_ref'], operation['responses']['200']['content']['application/json']['schema']),
            ):
                artifact, pointer = ref.split('#')
                self.assertEqual(artifact, gate_pin['path'])
                self.assertIs(self._pointer_value(openapi, pointer), schema)
            operations[query] = operation

        capture = vector['capture']
        read, = [row for row in replay['bound_reads'] if row['id'] == capture['read_id']]
        self.assertEqual(read['query'], point)
        steps = {row['id']: row for row in source['vectors']}
        gate = self._replay_resale_setup(replay, steps)
        actor = replay['recovery']['actor']
        recovery_request = routes[recovery]['request']
        for step in replay['bound_companion']:
            receipt = self._replay_bound_resale_step(gate, actor, step)
            if step['id'] == capture['after_step']:
                self.assertIs(receipt['duplicate'], False)
                first_receipt = commerce.canonical(receipt).encode('utf-8')
                subject = recovery_request['subject']
                self.assertEqual(recovery_request['actor'], actor)
                self.assertEqual(recovery_request['operation_id'], 'bound-' + step['id'])
                self.assertEqual(subject['action'], step['action'])
                self.assertEqual(subject['id'], step['body'][subject['field']])
                break
        else:
            self.fail(f"Missing capture step {capture['after_step']}")

        def route_read(query, request, expected_status, *, valid):
            operation = operations[query]
            request_schema = operation['requestBody']['content']['application/json']['schema']
            self.assertIs(self._matches_schema(request_schema, request, openapi), valid, request)
            before = commerce.snapshot(gate.fsm)
            self.assertEqual(before.keys(), {'reservation', 'resale', 'settlement', 'admission', 'credit'})
            gate.on_core.reset_mock()
            with patch.object(gate, 'perform_read', wraps=gate.perform_read) as dispatch:
                status, reply, observation = self._route_read(gate, method, routes[query]['path'], request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            if valid:
                gate.on_core.assert_called_once()
                dispatch.assert_called_once_with(query, request)
                self.assertEqual(observation['journalDecision'], 'read_only')
            else:
                gate.on_core.assert_not_called()
                dispatch.assert_not_called()
                self.assertEqual(observation['journalDecision'], 'not_attempted')
            self.assertEqual(status, expected_status, reply)
            schema = operation['responses'][str(status)]['content']['application/json']['schema']
            self.assertTrue(self._matches_schema(schema, reply, openapi), reply)
            return reply

        def assert_envelope(query, request, reply, cut):
            canonical_query = commerce.canonical({'query': query, 'input': request}).encode('utf-8')
            self.assertEqual(reply['query_digest'], hashlib.sha256(canonical_query).hexdigest())
            self.assertEqual(reply['accepted_through'], cut)

        captured = deepcopy(route_read(point, read['request'], 200, valid=True))
        for field, expected in read['expect'].items():
            self.assertEqual(self._pointer_value(captured, '/' + field.replace('.', '/')), expected, field)
        self.assertEqual(captured['body']['commit_movement_id'], 'move-read-1')
        cut = self._pointer_value(captured, capture['watermark_ref'][1:])
        self.assertEqual(cut, {**capture['expected_watermark'], 'generation': cut['generation'], 'token': cut['token']})
        self.assertEqual(cut['journal_entries'], len(commerce.snapshot(gate.fsm)['settlement'][1]))
        assert_envelope(point, read['request'], captured, cut)

        token = cut['token']
        tokens = {
            'unchanged': token,
            'replace-first-hex-digit': ('1' if token[0] == '0' else '0') + token[1:],
            'remove-last-character': token[:-1],
        }
        altered = tokens['replace-first-hex-digit']
        self.assertRegex(altered, r'\A[0-9a-f]{64}\Z')
        self.assertEqual(sum(left != right for left, right in zip(altered, token)), 1)
        self.assertEqual(len(tokens['remove-last-character']), 63)
        variants = {row['id']: {**deepcopy(cut), 'token': tokens[row['token_change']]}
                    for row in vector['variants']}
        self.assertCountEqual(variants, ('genuine', 'altered', 'truncated'))
        self.assertCountEqual([(row['variant'], row['query']) for row in vector['cases']],
                              [(variant, query) for variant in variants for query in routes])

        requests = {point: read['request'], recovery: recovery_request}
        for row in vector['cases']:
            query, variant, expected = row['query'], row['variant'], row['expected']
            with self.subTest(query=query, variant=variant):
                field = routes[query]['watermark_at'].removeprefix('/')
                request = {**requests[query], field: deepcopy(variants[variant])}
                reply = route_read(query, request, expected['http_status'], valid=variant != 'truncated')
                if variant == 'genuine':
                    assert_envelope(query, request, reply, cut)
                if 'body_from' in expected:
                    self.assertEqual(reply['body'], self._pointer_value(captured, expected['body_from'][1:]))
                elif 'receipt_from' in expected:
                    self.assertEqual(expected['receipt_from'], recovery_request['operation_id'])
                    body = dict(reply['body'])
                    receipt = body.pop('receipt')
                    self.assertEqual(body, expected['body'])
                    self.assertEqual(commerce.canonical(receipt).encode('utf-8'), first_receipt)
                else:
                    self.assertEqual(reply, expected['body'])


class ListingPageSchemaTests(_RoutedResaleReadCase):
    def test_published_listing_page_schema(self):
        vector_path = COMMERCE_VECTORS / 'commerce-listing-page-schema.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        digest, method, path, query = (vector[key] for key in ('manifest_sha256', 'method', 'path', 'query'))
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        binding, = [row for row in index['bindings']
                    if (row['manifest_sha256'], row['method'], row['path'], row['query'])
                    == (digest, method, path, query)]
        artifact, pointer = binding['response_ref'].split('#')
        self.assertEqual(artifact, openapi_pin['path'])
        schema = self._pointer_value(openapi, pointer)
        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        self.assertIs(schema, operation['responses']['200']['content']['application/json']['schema'])

        replay, source = self._pinned_resale_replay(manifest, vector['replay_ref'])
        read, = [row for row in replay['bound_reads'] if row['id'] == vector['read_id']]
        self.assertEqual(read['query'], query)
        request = read['request']
        query_bytes = commerce.canonical({'query': query, 'input': request}).encode('utf-8')
        query_digest = hashlib.sha256(query_bytes).hexdigest()
        listed, transferred = vector['genuine']
        self.assertEqual(transferred['after_step'], replay['original_transfer'])
        genuine = {}

        def capture(gate, row, journal_entries):
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, 200, reply)
            self.assertTrue(self._matches_schema(schema, reply, openapi), reply)
            self.assertEqual(reply['body'], row['expected_body'])
            self.assertEqual(reply['query_digest'], query_digest)
            watermark = reply['accepted_through']
            self.assertEqual(watermark['source'], 'resale')
            self.assertEqual(watermark['logical_time_ms'], 1000000)
            self.assertEqual(watermark['journal_entries'], len(before['resale'][1]))
            self.assertEqual(watermark['journal_entries'], journal_entries)
            # Authenticate the returned cut on the same live gate.
            self.assertTrue(gate.resale_reads._covers(watermark, watermark))
            genuine[row['id']] = reply

        def capture_after_list(gate, step_id):
            if step_id == listed['after_step']:
                capture(gate, listed, 3)

        steps = {row['id']: row for row in source['vectors']}
        gate = self._replay_resale_setup(replay, steps, checkpoint=capture_after_list)
        self.assertIn(listed['id'], genuine)
        transfer = steps[replay['original_transfer']]
        status, receipt = self._local_call(gate, transfer['envelope'])
        self.assertEqual(status, 200, receipt)
        self.assertIs(receipt['listing']['ownership_transferred'], True)
        capture(gate, transferred, 6)
        self.assertEqual(genuine[listed['id']]['accepted_through']['generation'],
                         genuine[transferred['id']]['accepted_through']['generation'])

        original = {case: commerce.canonical(reply).encode('utf-8') for case, reply in genuine.items()}
        for row in vector['variants']:
            with self.subTest(variant=row['id']):
                if 'repeat' in row:
                    entry, = self._pointer_value(genuine[row['base']], row['path'])
                    row = {**row, 'value': [deepcopy(entry) for _ in range(row['repeat'])]}
                reply = self._response_variant(row, genuine)
                self.assertIs(self._matches_schema(schema, reply, openapi), row['expected_valid'])
        self.assertEqual({case: commerce.canonical(reply).encode('utf-8')
                          for case, reply in genuine.items()}, original)


class DefaultListingPageTests(_RoutedResaleReadCase):
    def test_default_listing_page(self):
        vector_path = COMMERCE_VECTORS / 'commerce-default-listing-page.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        method, path, query = (vector[key] for key in ('method', 'path', 'query'))
        manifest, openapi, _, schema = self._listing_page_contract(vector)
        gate, clock, accept_listing = self._listing_page_setup(vector, manifest, 'default-page')

        completed = 0
        summaries, replies = {}, {}
        listings = vector['listings']
        for case in vector['cases']:
            with self.subTest(case=case['id']):
                target = case['after_listings']
                for number, row in enumerate(listings[completed:target], start=completed + 1):
                    summaries[row['listing_id']] = accept_listing(row, number)
                completed = target

                request = case['request']
                before = commerce.snapshot(gate.fsm)
                status, reply, observation = self._route_read(gate, method, path, request)
                self.assertEqual(commerce.snapshot(gate.fsm), before)
                self.assertEqual(observation['journalDecision'], 'read_only')
                self.assertEqual(status, 200, reply)
                self.assertTrue(self._matches_schema(schema, reply, openapi), reply)

                journal = before['resale'][1]
                self.assertEqual([entry['subject_id'] for entry in journal if entry['op'] == 'list_resale'],
                                 [row['listing_id'] for row in listings[:target]])
                body = reply['body']
                self.assertEqual(body['entries'], [summaries[listing_id] for listing_id in case['expected_ids']])
                self.assertIs(body['truncated'], case['truncated'])
                self.assertIs(body['next_cursor'] is not None, case['cursor_present'])

                query_bytes = commerce.canonical({'query': query, 'input': request}).encode('utf-8')
                self.assertEqual(reply['query_digest'], hashlib.sha256(query_bytes).hexdigest())
                cut = reply['accepted_through']
                self.assertEqual(cut['source'], 'resale')
                self.assertEqual(cut['logical_time_ms'], clock)
                self.assertEqual(cut['journal_entries'], len(journal))
                self.assertEqual(cut['journal_entries'], 1 + 2 * target)
                self.assertTrue(gate.resale_reads._covers(cut, cut))
                replies[case['id']] = reply

        omitted, explicit = replies['default-at-21'], replies['limit-20-at-21']
        self.assertEqual(omitted['body']['entries'], explicit['body']['entries'])
        self.assertNotEqual(omitted['query_digest'], explicit['query_digest'])


class FilteredListingPagesTests(_RoutedResaleReadCase):
    def test_filtered_listing_pages(self):
        vector_path = COMMERCE_VECTORS / 'commerce-filtered-listing-pages.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        method, path, query = (vector[key] for key in ('method', 'path', 'query'))
        manifest, openapi, request_schema, response_schema = self._listing_page_contract(vector)
        gate, clock, accept_listing = self._listing_page_setup(vector, manifest, 'filtered-page')
        self.assertEqual(clock, 1000000)

        listings = vector['listings']
        summaries = {row['listing_id']: accept_listing(row, number)
                     for number, row in enumerate(listings, start=1)}
        for write in vector['writes']:
            body = write['body']
            receipt = self._accept_listing_fixture_write(gate, write['action'], body)
            self.assertEqual(receipt['listing']['listing_id'], body['listing_id'])
            self.assertEqual(receipt['listing']['phase'], write['expected_phase'])

        resale = gate.fsm.machines['resale']
        journal = resale.export_journal()
        listing_ids = [entry['subject_id'] for entry in journal if entry['op'] == 'list_resale']
        self.assertEqual(listing_ids, [row['listing_id'] for row in listings])
        self.assertEqual(len(journal), 13)

        def assert_entries(reply, case):
            expected = [summaries[listing_id] for listing_id in case['expected_ids']]
            self.assertEqual(reply['body']['entries'], expected, f'{case["id"]}: ordered listing summaries')

        replies = {}
        for case in vector['cases']:
            request = dict(case['request'])
            if 'cursor_from' in case:
                source = case['cursor_from']
                request['cursor'] = self._pointer_value(replies[source['id']], source['path'])
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)

            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, 200, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            assert_entries(reply, case)
            self.assertIs(reply['body']['truncated'], case['truncated'])
            self.assertIs(reply['body']['next_cursor'] is not None, case['cursor_present'])

            query_bytes = commerce.canonical({'query': query, 'input': request}).encode('utf-8')
            self.assertEqual(reply['query_digest'], hashlib.sha256(query_bytes).hexdigest())
            cut = reply['accepted_through']
            self.assertEqual(cut['source'], 'resale')
            self.assertEqual(cut['logical_time_ms'], clock)
            self.assertEqual(cut['journal_entries'], len(journal))
            self.assertTrue(gate.resale_reads._covers(cut, cut))
            replies[case['id']] = reply

        self.assertEqual(replies['page-one']['accepted_through'], replies['page-two']['accepted_through'])

        control = vector['control']
        with self.subTest(control=control['id']):
            case, = [row for row in vector['cases'] if row['id'] == control['base']]
            sliced = [resale.view(listing_id) for listing_id in listing_ids[:case['request']['limit']]]
            eligible = [row['listing_id'] for row in sliced
                        if row['phase'] == 'LISTED' and row['attached'] and not row['expired']]
            self.assertEqual(eligible, control['expected_ids'])
            reply = deepcopy(replies[control['base']])
            reply['body']['entries'] = [summaries[listing_id] for listing_id in eligible]
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            with self.assertRaisesRegex(AssertionError, 'ordered listing summaries'):
                assert_entries(reply, case)


class ListingPageWatermarkTests(_RoutedResaleReadCase):
    def test_published_listing_page_watermarks(self):
        from integration_gate.schema import parse_envelope

        vector = json.loads((COMMERCE_VECTORS / 'commerce-listing-page-watermarks.vectors.json').read_bytes())
        write = vector['settlement_write']
        manifest, openapi, page_request, page_response = self._listing_page_contract(vector)
        recovery = {**vector, 'path': write['path'], 'query': 'get_operation_recovery'}
        _, recovery_api, cut_request, cut_response = self._listing_page_contract(recovery)

        def read(gate, route, request, api, request_schema, response_schema, source):
            self.assertTrue(self._matches_schema(request_schema, request, api), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, route['method'], route['path'], request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            if status == 200:
                self.assertTrue(self._matches_schema(response_schema, reply, api), reply)
                self.assertEqual(reply['read_schema_version'], '0.1')
                self.assertEqual(reply['fixture_mode'], 'REFERENCE_IN_MEMORY')
                encoded = commerce.canonical({'query': route['query'], 'input': request}).encode('utf-8')
                self.assertEqual(reply['query_digest'], hashlib.sha256(encoded).hexdigest())
                cut = reply['accepted_through']
                self.assertEqual(cut['source'], source)
                self.assertEqual(cut['journal_entries'], len(before[source][1]))
                self.assertTrue(gate.resale_reads._covers(cut, cut))
            return status, deepcopy(reply)

        def page(gate, request):
            return read(gate, vector, request, openapi, page_request, page_response, 'resale')

        checkpoints = {(row['gate'], row['after_step']): row for row in vector['captures']}
        gates, captures = {}, {}
        for gate_id in ('a', 'b'):
            gate, clock, accept_listing = self._listing_page_setup(vector, manifest, 'wm')
            gates[gate_id] = gate
            self.assertEqual(clock, 1000000)
            entries = []
            for number, listing in enumerate(vector['listings'], 1):
                entries.append(accept_listing(listing, number))
                row = checkpoints.get((gate_id, listing['listing_id']))
                if row is None:
                    continue
                self.assertEqual(row['query'], vector['query'])
                journal = gate.fsm.machines['resale'].export_journal()
                self.assertEqual([e['subject_id'] for e in journal if e['op'] == 'list_resale'],
                                 [entry['listing_id'] for entry in entries])
                status, reply = page(gate, vector['request'])
                self.assertEqual(status, 200, reply)
                self.assertEqual(reply['body'], {'entries': entries, 'next_cursor': None, 'truncated': False})
                cut = reply['accepted_through']
                self.assertEqual(cut['journal_entries'], 1 + 2 * number)
                self.assertEqual(cut['logical_time_ms'], clock)
                captures[row['id']] = reply

        gate = gates['a']
        pin, = [item for item in manifest['vectors'] if item['name'] == 'resale-read-transport']
        fixture = self._pinned_json(pin['path'], pin['sha256'])

        def resolve(document, ref):
            key, pointer = ref.split('#')
            return self._pointer_value(document[key], pointer)

        sources = {pin['path']: fixture}
        identity = resolve(sources, write['identity_ref'])
        body = resolve(sources, write['body_ref'])
        subject = identity['subject']
        self.assertEqual(subject['action'], write['action'])
        self.assertEqual(body[subject['field']], subject['id'])
        envelope = {'operationId': identity['operation_id'], 'actor': identity['actor'],
                    'action': write['action'], 'body': body}
        before = commerce.snapshot(gate.fsm)
        status, receipt, _ = gate.perform(
            *parse_envelope(envelope, self.catalogue.commands), trace_id=identity['trace_id'],
        )
        self.assertEqual(status, 200, receipt)
        self.assertIs(receipt['duplicate'], False)
        spec = self.catalogue.fsm['commands'][write['action']]
        commerce.check_journal(self, spec, body, before, commerce.snapshot(gate.fsm), {'settlement': 1})
        row = checkpoints['a', write['action']]
        self.assertEqual(row['query'], recovery['query'])
        request = {'actor': identity['actor'], 'subject': subject,
                   'operation_id': identity['operation_id'], 'request_cut': True}
        status, reply = read(gate, recovery, request, recovery_api, cut_request, cut_response, 'settlement')
        self.assertEqual(status, 200, reply)
        self.assertEqual(reply['body'], {'status': 'CUT_AVAILABLE', 'retry_granted': False})
        captures[row['id']] = reply
        self.assertCountEqual(captures, [row['id'] for row in vector['captures']])

        current = captures['a-current']['accepted_through']
        earlier = captures['a-earlier']['accepted_through']
        foreign = captures['b-current']['accepted_through']
        settlement = captures['a-settlement']['accepted_through']
        self.assertEqual(earlier['generation'], current['generation'])
        self.assertLess(earlier['journal_entries'], current['journal_entries'])
        self.assertLessEqual(earlier['logical_time_ms'], current['logical_time_ms'])
        self.assertEqual(settlement['generation'], current['generation'])
        self.assertNotIn('logical_time_ms', settlement)
        self.assertNotEqual(foreign['generation'], current['generation'])
        for field in ('source', 'journal_entries', 'logical_time_ms'):
            self.assertEqual(foreign[field], current[field])

        def assert_verdict(case, result):
            status, reply = result
            expected = case['expected']
            self.assertEqual(status, expected['http_status'], 'listing page HTTP verdict')
            if status == 200:
                self.assertEqual(reply['body'], resolve(captures, expected['body_from']))
                self.assertEqual(reply['accepted_through'], resolve(captures, expected['accepted_through_from']))
            else:
                self.assertEqual(reply, expected['body'])

        cases = {case['id']: case for case in vector['cases']}
        results = {}
        for name, case in cases.items():
            request = dict(vector['request'])
            if 'minimum_watermark_from' in case:
                request['minimum_watermark'] = deepcopy(resolve(captures, case['minimum_watermark_from']))
            results[name] = page(gate, request)
            assert_verdict(case, results[name])

        control = vector['control']
        mutated = deepcopy(cases[control['case']])
        mutated['expected'] = deepcopy(cases[control['replace_expected_from']]['expected'])
        with self.assertRaisesRegex(AssertionError, 'listing page HTTP verdict'):
            assert_verdict(mutated, results[mutated['id']])


class ResalePointWatermarkTests(_RoutedResaleReadCase):
    def test_minimum_watermarks_on_bound_point_reads(self):
        vector_path = COMMERCE_VECTORS / 'commerce-resale-point-watermarks.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        digest, method = vector['manifest_sha256'], vector['method']
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        replay, source = self._pinned_resale_replay(manifest, vector['replay_ref'])
        reads = {row['id']: row for row in replay['bound_reads']}
        routes = {row['query']: row for row in vector['routes']}
        schemas = {}
        for query, route in routes.items():
            path = route['path']
            binding, = [row for row in index['bindings']
                        if (row['manifest_sha256'], row['method'], row['path'], row['query'])
                        == (digest, method, path, query)]
            operation = openapi['paths'][path][method.lower()]
            self.assertEqual(operation['operationId'], query)
            self.assertEqual(reads[route['read_id']]['query'], query)
            request_schema = operation['requestBody']['content']['application/json']['schema']
            response_schema = operation['responses']['200']['content']['application/json']['schema']
            for ref, schema in ((binding['request_schema_ref'], request_schema),
                                (binding['response_ref'], response_schema)):
                artifact, pointer = ref.split('#')
                self.assertEqual(artifact, openapi_pin['path'])
                self.assertIs(self._pointer_value(openapi, pointer), schema)
            schemas[query] = request_schema, response_schema

        def read_point(gate, query, request):
            route = routes[query]
            request_schema, response_schema = schemas[query]
            self.assertTrue(self._matches_schema(request_schema, request, openapi), query)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, route['path'], request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            if status == 200:
                self.assertTrue(self._matches_schema(response_schema, reply, openapi), query)
                watermark = reply['accepted_through']
                self.assertEqual(watermark['source'], route['source'])
                self.assertEqual(watermark['journal_entries'], len(before[route['source']][1]))
                self.assertEqual('logical_time_ms' in watermark, route['source'] == 'resale')
                canonical_query = commerce.canonical({'query': query, 'input': request})
                self.assertEqual(reply['query_digest'], hashlib.sha256(canonical_query.encode('utf-8')).hexdigest())
            return status, reply

        captures, baselines = {}, {}

        def capture_at_step(gate_id, gate, step_id):
            for row in vector['captures']:
                if (row['gate'], row['after_step']) != (gate_id, step_id):
                    continue
                read = reads[row['read_id']]
                query, request = read['query'], read['request']
                self.assertNotIn('minimum_watermark', request)
                status, reply = read_point(gate, query, request)
                self.assertEqual(status, 200, (row['id'], reply))
                self.assertNotIn(row['id'], captures)
                reply = deepcopy(reply)
                captures[row['id']] = reply
                if step_id == 'accept':
                    self.assertEqual(row['read_id'], routes[query]['read_id'])
                    for field, expected in read['expect'].items():
                        self.assertEqual(self._pointer_value(reply, '/' + field.replace('.', '/')), expected, field)
                    baselines[gate_id, query] = reply

        gates = {}
        for gate_id in ('a', 'b'):
            gates[gate_id] = self._replay_bound_resale(
                replay, source, checkpoint=lambda gate, step: capture_at_step(gate_id, gate, step),
            )
        self.assertCountEqual(captures, [row['id'] for row in vector['captures']])
        kinds = ('current', 'earlier', 'other-source', 'other-gate')
        self.assertCountEqual([(row['query'], row['kind']) for row in vector['cases']],
                              [(query, kind) for query in routes for kind in kinds])

        for row in vector['cases']:
            query, kind = row['query'], row['kind']
            with self.subTest(query=query, kind=kind):
                capture_id, pointer = row['minimum_watermark_from'].split('#')
                self.assertEqual(pointer, '/accepted_through')
                minimum = self._pointer_value(captures[capture_id], pointer)
                baseline = baselines['a', query]
                current = baseline['accepted_through']
                if kind == 'current':
                    self.assertEqual(minimum, current)
                elif kind == 'earlier':
                    self.assertEqual(minimum['source'], current['source'])
                    self.assertEqual(minimum['generation'], current['generation'])
                    self.assertLess(minimum['journal_entries'], current['journal_entries'])
                elif kind == 'other-source':
                    self.assertNotEqual(minimum['source'], current['source'])
                    self.assertEqual(minimum['generation'], current['generation'])
                else:
                    self.assertEqual(minimum, baselines['b', query]['accepted_through'])
                    self.assertNotEqual(minimum['generation'], current['generation'])
                    for field in ('source', 'journal_entries', 'logical_time_ms'):
                        self.assertEqual(minimum.get(field), current.get(field), field)

                request = {**reads[routes[query]['read_id']]['request'], 'minimum_watermark': deepcopy(minimum)}
                status, reply = read_point(gates['a'], query, request)
                expected = row['expected']
                self.assertEqual(status, expected['http_status'], reply)
                if kind in ('current', 'earlier'):
                    self.assertEqual(status, 200)
                    body_id, pointer = expected['body_from'].split('#')
                    self.assertEqual(pointer, '/body')
                    self.assertIs(captures[body_id], baseline)
                    self.assertEqual(reply['body'], self._pointer_value(captures[body_id], pointer))
                    self.assertEqual(reply['accepted_through'], current)
                else:
                    self.assertEqual(status, 422)
                    self.assertEqual(expected['body'], {'error': 'READ_WATERMARK_UNMET', 'rejected': True})
                    self.assertEqual(commerce.canonical(reply), commerce.canonical(expected['body']))


class ReadIdentifierBoundaryTests(_RoutedResaleReadCase):
    def setUp(self):
        path = COMMERCE_VECTORS / 'commerce-read-identifier-boundaries.vectors.json'
        self.vector = json.loads(path.read_bytes())
        self.cases = {case['id']: case for case in self.vector['cases']}

    def _inventory(self, vector):
        self.assertEqual(vector['record_schema_version'], 'kix-commerce-read-identifier-boundaries/1')
        self.assertIs(vector['normative'], False)
        self.assertEqual(vector['profile_revision'], 'commerce-resale-read-transport-1')
        self.assertEqual(vector['manifest_sha256'], 'a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe')
        index = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        queries = [row['query'] for row in index['bindings'] if row['manifest_sha256'] == vector['manifest_sha256']]
        self.assertEqual(len(queries), 6)
        self.assertEqual(len(set(queries)), 6)
        self.assertCountEqual([route['query'] for route in vector['routes']], queries)
        required = {'minimum', 'maximum', 'empty', 'overlength', 'leading', 'trailing', 'unicode-edge',
                    'internal', 'multibyte', 'high', 'low', 'invalid-utf8'}
        self.assertCountEqual([case['id'] for case in vector['cases']], required)
        contracts = {}
        for route in vector['routes']:
            query = route['query']
            manifest, document, schema, _ = self._listing_page_contract({**vector, **route})
            contracts[query] = document, schema
            props = schema['properties']
            identifiers = {'/' + key: spec for key, spec in props.items()
                           if key not in ('cursor', 'minimum_watermark', 'through') and spec['type'] == 'string'}
            bases = route['base_requests']
            if query == 'get_operation_recovery':
                identifiers.update({'/subject/' + key: spec for key, spec in props['subject']['properties'].items()})
                path, pointer = vector['write_ref'].split('#')
                pin, = [row for row in manifest['vectors'] if row['name'] == 'resale-read-transport']
                self.assertEqual(path, pin['path'])
                write = self._pointer_value(self._pinned_json(path, pin['sha256']), pointer)
                self.assertEqual(bases, {
                    key: {'actor': write['actor'], 'subject': write['subject'], key: write[key], 'request_cut': True}
                    for key in ('operation_id', 'trace_id')
                })
            for base in bases.values():
                self.assertTrue(self._matches_schema(schema, base, document), base)
            self.assertCountEqual([field['pointer'] for field in route['fields']], identifiers.keys(), query)
            for field in route['fields']:
                pointer = field['pointer']
                spec = identifiers[pointer]
                self.assertIsInstance(self._pointer_value(bases[field['base']], pointer), str)
                self.assertEqual(spec['type'], 'string')
                for key in ('minLength', 'maxLength'):
                    self.assertEqual(field[key], spec[key])
                self.assertCountEqual(field['case_ids'], required, (query, pointer))
        return contracts

    def test_published_identifier_inventory(self):
        self._inventory(self.vector)
        self.assertEqual(sum(len(route['fields']) for route in self.vector['routes']), 16)
        # A case label alone cannot establish that its value exercises the boundary.
        for route, pointer, case, request, raw in self._requests(self.cases):
            name = case['id']
            with self.subTest(query=route['query'], pointer=pointer, case=name):
                if name == 'invalid-utf8':
                    self.assertIsNone(request)
                    self.assertIsNone(case['expected']['schema_valid'])
                    self.assertIsNone(case['expected']['parser_error'])
                    with self.assertRaises(UnicodeDecodeError):
                        raw.decode('utf-8')
                    continue
                value = self._pointer_value(request, pointer)
                maximum = 64 if pointer == '/trace_id' else 100
                lengths = {'empty': 0, 'minimum': 1, 'maximum': maximum, 'overlength': maximum + 1,
                           'multibyte': maximum}
                if name in lengths:
                    self.assertEqual(len(value), lengths[name])
                if name == 'multibyte':
                    self.assertTrue(all(ord(char) > 0xffff for char in value))
                if name in ('high', 'low'):
                    self.assertEqual(ord(value), 0xd800 if name == 'high' else 0xdc00)
                if name in ('leading', 'trailing', 'unicode-edge', 'internal'):
                    self.assertEqual(value, {'leading': ' a', 'trailing': 'a ', 'unicode-edge': '\u2003a',
                                             'internal': 'a b'}[name])

    def _requests(self, case_ids):
        for route in self.vector['routes']:
            for field in route['fields']:
                for name in field['case_ids']:
                    if name not in case_ids:
                        continue
                    case = self.cases[name]
                    request = deepcopy(route['base_requests'][field['base']])
                    parent, _, key = field['pointer'].rpartition('/')
                    target = self._pointer_value(request, parent)
                    value = case['value']
                    if case['representation'] == 'hex':
                        # Replace only the contents of the selected JSON string.
                        target[key] = 'WIRE_MARKER'
                        raw = json.dumps(request).encode('ascii')
                        self.assertEqual(raw.count(b'WIRE_MARKER'), 1)
                        raw = raw.replace(b'WIRE_MARKER', bytes.fromhex(value))
                        request = None
                    elif case['representation'] == 'code-unit':
                        target[key] = chr(int(value, 16))
                        raw = json.dumps(request, ensure_ascii=True).encode('ascii')
                    else:
                        self.assertEqual(case['representation'], 'text')
                        maximum = field['maxLength']
                        count = {None: 1, 'maxLength': maximum, 'maxLength+1': maximum + 1}[case.get('repeat')]
                        target[key] = value * count
                        raw = json.dumps(request, ensure_ascii=False).encode('utf-8')
                    yield route, field['pointer'], case, request, raw

    def _check_parser(self, contract, query, request, expected):
        from integration_gate.read_schema import parse_read
        from integration_gate.schema import EnvelopeError

        document, schema = contract
        self.assertIs(self._matches_schema(schema, request, document), expected['schema_valid'])
        if expected['parser_error'] is None:
            self.assertEqual(parse_read(query, deepcopy(request)), request)
        else:
            with self.assertRaises(EnvelopeError) as caught:
                parse_read(query, deepcopy(request))
            self.assertEqual(caught.exception.error, expected['parser_error'])

    def test_identifier_boundaries(self):
        contracts = self._inventory(self.vector)
        for route, pointer, case, request, _ in self._requests(self.cases):
            if request is not None:
                query = route['query']
                with self.subTest(query=query, pointer=pointer, case=case['id']):
                    self._check_parser(contracts[query], query, request, case['expected'])

    def _check_route(self, gate, route, request, raw, expected):
        from integration_gate.read_schema import parse_read

        query = route['query']
        before = commerce.snapshot(gate.fsm)
        with (
            patch('integration_gate.server.parse_read', wraps=parse_read) as parser,
            patch.object(gate, 'perform_read', wraps=gate.perform_read) as dispatch,
        ):
            status, reply, _ = self._route_read_bytes(gate, route['method'], route['path'], raw)
        self.assertEqual(commerce.snapshot(gate.fsm), before)
        if expected['error'] == 'INVALID_JSON':
            parser.assert_not_called()
        else:
            parser.assert_called_once_with(query, request)
        self.assertEqual(dispatch.call_count, expected['dispatch_count'])
        if expected['http_status'] == 'route':
            self.assertIsNone(expected['error'])
            dispatch.assert_called_once_with(query, request)
            self.assertEqual(status, route['accepted_http_status'])
            if status == 404:
                self.assertEqual(reply, {'error': 'NOT_FOUND', 'rejected': True})
            elif query == 'get_operation_recovery':
                self.assertEqual(reply, {'status': 'UNKNOWN', 'retry_granted': False})
        else:
            dispatch.assert_not_called()
            self.assertEqual(status, expected['http_status'])
            self.assertEqual(reply, {'error': expected['error'], 'rejected': True})

    def _replay(self, names):
        from integration_gate.catalogue import load_catalogue

        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        for route, pointer, case, request, raw in self._requests(names):
            with self.subTest(query=route['query'], pointer=pointer, case=case['id']):
                self._check_route(gate, route, request, raw, case['expected'])

    def test_identifier_unicode_layers(self):
        self._replay({'multibyte', 'unicode-edge', 'high', 'low', 'invalid-utf8'})

    def test_identifier_route_refusals(self):
        self._replay({'minimum', 'maximum', 'empty', 'overlength', 'leading', 'trailing', 'internal'})

    def test_missing_identifier_coverage_rejected(self):
        for pointer in ('/subject/id', '/trace_id'):
            vector = deepcopy(self.vector)
            recovery = next(route for route in vector['routes'] if route['query'] == 'get_operation_recovery')
            fields = recovery['fields']
            field = next(row for row in fields if row['pointer'] == pointer)
            if pointer == '/subject/id':
                fields.remove(field)
            else:
                field['case_ids'].remove('overlength')
            with self.subTest(pointer=pointer), self.assertRaises(AssertionError):
                self._inventory(vector)

    def test_wrong_identifier_verdict_rejected(self):
        from integration_gate.catalogue import load_catalogue

        contracts = self._inventory(self.vector)
        route, _, case, request, raw = next(self._requests({'leading'}))
        expected = case['expected']
        query = route['query']
        with self.assertRaises(AssertionError):
            self._check_parser(contracts[query], query, request, {**expected, 'schema_valid': False})
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        with self.assertRaises(AssertionError):
            self._check_route(gate, route, request, raw, {**expected, 'error': 'READ_REQUEST_INVALID'})


class RecoveryRequestShapeTests(_CommerceDispatchCase):
    def test_published_recovery_request_shapes(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.constants import DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT
        from integration_gate.schema import parse_envelope
        from readiness.policy import AdmitGate

        vector_path = COMMERCE_VECTORS / 'commerce-recovery-request-shapes.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        digest, method, path, query = (vector[key] for key in ('manifest_sha256', 'method', 'path', 'query'))
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings']
                    if (row['manifest_sha256'], row['method'], row['path'], row['query'])
                    == (digest, method, path, query)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi_path, fragment = binding['request_schema_ref'].split('#')
        self.assertEqual(openapi_path, openapi_pin['path'])
        openapi = self._pinned_json(openapi_path, openapi_pin['sha256'])
        schema = self._pointer_value(openapi, fragment)
        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        self.assertIs(schema, operation['requestBody']['content']['application/json']['schema'])

        write_path, fragment = vector['write_ref'].split('#')
        write_pin, = [row for row in manifest['vectors'] if row['path'] == write_path]
        write = self._pointer_value(self._pinned_json(write_path, write_pin['sha256']), fragment)
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        gate.browser_origin = None
        gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
        gate.max_body_bytes = MAX_BODY_BYTES
        gate.admit = AdmitGate(MAX_IN_FLIGHT)
        envelope = {
            'operationId': write['operation_id'], 'actor': write['actor'],
            'action': write['subject']['action'], 'body': write['first_body'],
        }
        status, receipt, _ = gate.perform(
            *parse_envelope(envelope, self.catalogue.commands), trace_id=write['trace_id'],
        )
        self.assertEqual(status, 200, receipt)
        self.assertIs(receipt['duplicate'], False)
        first_receipt = commerce.canonical(receipt)
        self.assertEqual(len(commerce.snapshot(gate.fsm)['resale'][1]), 1)

        def run_inline(job, _timeout, *, read_only):
            self.assertTrue(read_only)
            return job()

        base = {'actor': write['actor'], 'subject': write['subject']}
        fields = ('operation_id', 'trace_id', 'through', 'request_cut')
        presence_sets = [frozenset(shape) for size in range(len(fields) + 1)
                         for shape in combinations(fields, size)]
        cases, false_control = vector['cases'], vector['false_control']
        all_cases = [*cases, false_control]
        self.assertEqual(len({case['id'] for case in all_cases}), len(all_cases))
        self.assertEqual(set(false_control['present']), {'operation_id', 'request_cut'})
        cuts = {}
        seen = []
        outcomes = Counter()
        with patch.object(gate, 'on_core', side_effect=run_inline):
            for case in all_cases:
                with self.subTest(case=case['id']):
                    present = set(case['present'])
                    self.assertEqual(len(present), len(case['present']))
                    values = {key: write[key] for key in ('operation_id', 'trace_id')}
                    values['request_cut'] = case.get('request_cut', True)
                    if 'through' in present:
                        cut_id, pointer = case['through_from'].split('#')
                        self.assertEqual(pointer, '/accepted_through')
                        cut_identity, values['through'] = cuts[cut_id]
                    request = {**base, **{key: values[key] for key in present}}
                    if 'request_cut' in present:
                        self.assertIs(request['request_cut'], case is not false_control)
                    if case is not false_control:
                        seen.append(frozenset(request.keys() - base.keys()))

                    schema_valid = self._matches_schema(schema, request, openapi)
                    before = commerce.snapshot(gate.fsm)
                    with patch.object(gate, 'perform_read', wraps=gate.perform_read) as dispatch:
                        status, reply, observation = self._route_read(gate, method, path, request)
                    self.assertEqual(commerce.snapshot(gate.fsm), before)
                    expected = case['expected']
                    verdict = (schema_valid, status)
                    self.assertEqual(verdict, (expected['schema_valid'], expected['http_status']), reply)
                    self.assertIs(schema_valid, status == 200)
                    if status == 400:
                        dispatch.assert_not_called()
                        self.assertEqual(reply, {'error': 'READ_REQUEST_INVALID', 'rejected': True})
                        self.assertEqual(reply['error'], expected['error'])
                        outcomes[reply['error']] += 1
                        continue

                    dispatch.assert_called_once_with(query, request)
                    self.assertEqual(observation['journalDecision'], 'read_only')
                    body = reply['body']
                    self.assertIs(body['retry_granted'], False)
                    self.assertEqual(body['status'], expected['status'])
                    outcomes[body['status']] += 1
                    if 'request_cut' in present:
                        self.assertEqual(body, {'status': 'CUT_AVAILABLE', 'retry_granted': False})
                        cuts[case['id']] = (present - {'request_cut'}, reply['accepted_through'])
                    else:
                        self.assertEqual(present - {'through'}, cut_identity)
                        self.assertEqual(reply['accepted_through'], request['through'])
                        self.assertEqual(body['status'], 'ACCEPTED')
                        self.assertEqual(commerce.canonical(body['receipt']), first_receipt)

        self.assertCountEqual(seen, presence_sets)
        self.assertEqual(outcomes, {'CUT_AVAILABLE': 2, 'ACCEPTED': 2, 'READ_REQUEST_INVALID': 13})


class RecoveryRetentionBoundaryTests(_RoutedResaleReadCase):
    def test_published_recovery_retention_boundary(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector_path = COMMERCE_VECTORS / 'commerce-recovery-retention-boundary.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in keys)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        schemas = []
        for ref, route_schema in (
            ('request_schema_ref', operation['requestBody']['content']['application/json']['schema']),
            ('response_ref', operation['responses']['200']['content']['application/json']['schema']),
        ):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, openapi_pin['path'])
            schema = self._pointer_value(openapi, pointer)
            self.assertIs(schema, route_schema)
            schemas.append(schema)
        request_schema, response_schema = schemas

        write_path, pointer = vector['write_ref'].split('#')
        write_pin, = [row for row in manifest['vectors'] if row['path'] == write_path]
        write = self._pointer_value(self._pinned_json(write_path, write_pin['sha256']), pointer)
        actor, subject = write['actor'], write['subject']
        self.assertEqual(actor, 'fixture')
        self.assertEqual(subject, {'action': 'resale_set_clock', 'field': 'subject_id', 'id': 'clock'})
        self.assertEqual(write['first_body'][subject['field']], subject['id'])

        limit, write_count = vector['receipt_limit'], vector['write_count']
        self.assertEqual((limit, write_count), (128, 129))
        checkpoints = vector['checkpoints']
        self.assertEqual([row['after_acceptances'] for row in checkpoints], [limit, write_count])
        prefixes = vector['write_id_prefixes']
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        self.assertEqual(commerce.snapshot(gate.fsm)['resale'][1], [])

        def recover(request):
            request = {'actor': actor, 'subject': subject, **request}
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, 200, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        receipts = {}
        cuts = []
        accepted = 0
        for checkpoint in checkpoints:
            position = checkpoint['after_acceptances']
            for number in range(accepted + 1, position + 1):
                envelope = {
                    'operationId': f"{prefixes['operation_id']}{number}",
                    'actor': actor,
                    'action': subject['action'],
                    'body': {
                        **write['first_body'],
                        'idempotency_key': f"{prefixes['idempotency_key']}{number}",
                        'now_ms': number,
                    },
                }
                status, receipt, _ = gate.perform(
                    *parse_envelope(envelope, self.catalogue.commands),
                    trace_id=f"{prefixes['trace_id']}{number}",
                )
                self.assertEqual(status, 200, receipt)
                self.assertIs(receipt['duplicate'], False)
                self.assertEqual(receipt['applied'], 'set_clock')
                self.assertEqual(len(commerce.snapshot(gate.fsm)['resale'][1]), number)
                if number in (1, 2, write_count):
                    receipts[number] = commerce.canonical(receipt)
            accepted = position

            cut_receipt = checkpoint['cut_receipt']
            reply = recover({'operation_id': f"{prefixes['operation_id']}{cut_receipt}", 'request_cut': True})
            self.assertEqual(reply['body'], {'status': 'CUT_AVAILABLE', 'retry_granted': False})
            cut = reply['accepted_through']
            self.assertEqual(cut['source'], 'resale')
            self.assertEqual(cut['journal_entries'], position)
            self.assertEqual(cut['logical_time_ms'], position)
            cuts.append(cut)

            for lookup in checkpoint['lookups']:
                number, selector = lookup['receipt_number'], lookup['selector']
                with self.subTest(after_acceptances=position, receipt_number=number, selector=selector):
                    reply = recover({selector: f'{prefixes[selector]}{number}', 'through': cut})
                    expected = lookup['expected_status']
                    if expected == 'UNKNOWN':
                        self.assertEqual(reply, {'status': 'UNKNOWN', 'retry_granted': False})
                    else:
                        self.assertEqual(expected, 'ACCEPTED')
                        self.assertEqual(reply['accepted_through'], cut)
                        self.assertEqual(reply['body']['status'], expected)
                        self.assertIs(reply['body']['retry_granted'], False)
                        self.assertEqual(commerce.canonical(reply['body']['receipt']), receipts[number])

        self.assertEqual(cuts[0]['generation'], cuts[1]['generation'])


class RecoveryIdentityLimitTests(_RoutedResaleReadCase):
    def test_published_recovery_identity_limit(self):
        from integration_gate import resale_reads
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector_path = COMMERCE_VECTORS / 'commerce-recovery-identity-limit.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method = vector['manifest_sha256'], vector['method']
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        routes = {}
        recovery_query, cut_query = vector['query'], vector['cut_query']
        self.assertEqual((method, recovery_query, cut_query),
                         ('POST', 'get_operation_recovery', 'list_open_listings'))
        for query, path in ((recovery_query, vector['path']), (cut_query, vector['cut_path'])):
            self.assertEqual(path, f'/x-kix-contract-only/read/{query}')
            key = (digest, method, path, query)
            binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
            operation = openapi['paths'][path][method.lower()]
            self.assertEqual(operation['operationId'], query)
            schemas = []
            for ref, route_schema in (
                ('request_schema_ref', operation['requestBody']['content']['application/json']['schema']),
                ('response_ref', operation['responses']['200']['content']['application/json']['schema']),
            ):
                artifact, pointer = binding[ref].split('#')
                self.assertEqual(artifact, openapi_pin['path'])
                schema = self._pointer_value(openapi, pointer)
                self.assertIs(schema, route_schema)
                schemas.append(schema)
            routes[query] = (path, *schemas)

        write_path, pointer = vector['write_ref'].split('#')
        write_pin, = [row for row in manifest['vectors'] if row['path'] == write_path]
        write = self._pointer_value(self._pinned_json(write_path, write_pin['sha256']), pointer)
        actor, subject = write['actor'], write['subject']
        self.assertEqual(actor, 'fixture')
        self.assertEqual(subject, {'action': 'resale_set_clock', 'field': 'subject_id', 'id': 'clock'})
        self.assertEqual(write['first_body'][subject['field']], subject['id'])

        # The replay must exercise the published process bounds, not a patched pair.
        identity_limit, receipt_retention = vector['identity_limit'], vector['receipt_retention']
        identities_per_write = vector['identities_per_write']
        filled_writes, write_count = vector['filled_writes'], vector['write_count']
        retained, unrecoverable = vector['retained_receipt'], vector['unrecoverable_receipt']
        self.assertEqual((resale_reads.RECOVERY_IDENTITIES, resale_reads.RECOVERY_RECEIPTS),
                         (identity_limit, receipt_retention))
        selectors = {row['selector'] for row in vector['lookups']}
        self.assertEqual(selectors, {'operation_id', 'trace_id'})
        prefixes = vector['write_id_prefixes']
        self.assertEqual(set(prefixes), selectors | {'idempotency_key'})
        self.assertEqual(identities_per_write, len(selectors))
        self.assertEqual(filled_writes * identities_per_write, identity_limit)
        self.assertEqual((write_count, retained, unrecoverable),
                         (filled_writes + 1, filled_writes, write_count))
        # The positive control remains within the published receipt window.
        self.assertLess(write_count - retained, receipt_retention)
        self.assertEqual([(row['receipt_number'], row['selector'], row['expected_status'])
                          for row in vector['lookups']], [
            (retained, 'operation_id', 'ACCEPTED'),
            (retained, 'trace_id', 'ACCEPTED'),
            (unrecoverable, 'operation_id', 'UNKNOWN'),
            (unrecoverable, 'trace_id', 'UNKNOWN'),
        ])
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        self.assertEqual(commerce.snapshot(gate.fsm)['resale'][1], [])

        numbers = range(1, write_count + 1)
        idempotency_keys = [f"{prefixes['idempotency_key']}{number}" for number in numbers]
        first_receipt = None
        for number, idempotency_key in zip(numbers, idempotency_keys, strict=True):
            envelope = {
                'operationId': f"{prefixes['operation_id']}{number}",
                'actor': actor,
                'action': subject['action'],
                'body': {
                    **write['first_body'],
                    'idempotency_key': idempotency_key,
                    'now_ms': number,
                },
            }
            status, receipt, _ = gate.perform(
                *parse_envelope(envelope, self.catalogue.commands),
                trace_id=f"{prefixes['trace_id']}{number}",
            )
            self.assertEqual(status, 200, receipt)
            self.assertIs(receipt['duplicate'], False)
            self.assertEqual(receipt['applied'], 'set_clock')
            self.assertEqual(receipt['logical_time_ms'], number)
            if number == retained:
                first_receipt = commerce.canonical(receipt)

        journal = commerce.snapshot(gate.fsm)['resale'][1]
        self.assertEqual([entry['idempotency_key'] for entry in journal], idempotency_keys)

        def observe(query, request):
            path, request_schema, response_schema = routes[query]
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, 200, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            if 'query_digest' in reply:
                # Bare UNKNOWN carries no envelope; every envelope read pins its digest.
                self.assertEqual(reply['query_digest'], hashlib.sha256(
                    commerce.canonical({'query': query, 'input': request}).encode('utf-8'),
                ).hexdigest())
            return reply

        page = observe(cut_query, {'actor': actor})
        self.assertEqual(page['body'], {'entries': [], 'next_cursor': None, 'truncated': False})
        cut = page['accepted_through']
        self.assertEqual(cut['source'], 'resale')
        self.assertEqual(cut['journal_entries'], len(journal))
        self.assertEqual(cut['logical_time_ms'], write_count)

        for lookup in vector['lookups']:
            number, selector = lookup['receipt_number'], lookup['selector']
            with self.subTest(receipt_number=number, selector=selector):
                reply = observe(recovery_query, {
                    'actor': actor, 'subject': subject,
                    selector: f'{prefixes[selector]}{number}', 'through': cut,
                })
                expected = lookup['expected_status']
                if expected == 'UNKNOWN':
                    self.assertEqual(reply, {'status': 'UNKNOWN', 'retry_granted': False})
                else:
                    self.assertEqual(reply['accepted_through'], cut)
                    self.assertEqual(reply['body']['status'], expected)
                    self.assertIs(reply['body']['retry_granted'], False)
                    self.assertEqual(commerce.canonical(reply['body']['receipt']), first_receipt)


class RecoverySingleIdConflictTests(_RoutedResaleReadCase):
    def test_published_recovery_single_id_conflict(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector_path = COMMERCE_VECTORS / 'commerce-recovery-single-id-conflict.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in keys)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        schemas = []
        for ref, route_schema in (
            ('request_schema_ref', operation['requestBody']['content']['application/json']['schema']),
            ('response_ref', operation['responses']['200']['content']['application/json']['schema']),
        ):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, openapi_pin['path'])
            schema = self._pointer_value(openapi, pointer)
            self.assertIs(schema, route_schema)
            schemas.append(schema)
        request_schema, response_schema = schemas

        write_path, pointer = vector['write_ref'].split('#')
        write_pin, = [row for row in manifest['vectors'] if row['path'] == write_path]
        write = self._pointer_value(self._pinned_json(write_path, write_pin['sha256']), pointer)
        actor, subject = write['actor'], write['subject']
        selectors = ('operation_id', 'trace_id')
        original_ids = {selector: write[selector] for selector in selectors}
        self.assertCountEqual([case['reused_selector'] for case in vector['cases']], selectors)
        lookups = vector['lookups']
        self.assertEqual([row['identity'] for row in lookups],
                         ['untouched-original', 'reused-original', 'fresh-on-refused-write'])
        self.catalogue = load_catalogue(ROOT)

        def perform(gate, ids, body):
            envelope = {
                'operationId': ids['operation_id'], 'actor': actor,
                'action': subject['action'], 'body': body,
            }
            return gate.perform(*parse_envelope(envelope, self.catalogue.commands), trace_id=ids['trace_id'])

        def recover(gate, selector, evidence, expected):
            request = {'actor': actor, 'subject': subject, **selector, **evidence}
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, 200, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            if expected == 'UNKNOWN':
                self.assertEqual(reply, {'status': 'UNKNOWN', 'retry_granted': False})
            else:
                self.assertEqual(reply['body']['status'], expected)
                self.assertIs(reply['body']['retry_granted'], False)
            return reply

        for case in vector['cases']:
            with self.subTest(case=case['id']):
                reused = case['reused_selector']
                untouched, = [selector for selector in selectors if selector != reused]
                self.assertNotIn(case['fresh_id'], original_ids.values())
                refused_ids = {**original_ids, untouched: case['fresh_id']}
                lookup_ids = {
                    'untouched-original': {untouched: original_ids[untouched]},
                    'reused-original': {reused: original_ids[reused]},
                    'fresh-on-refused-write': {untouched: refused_ids[untouched]},
                }

                gate = self._dispatch_gate(store=None)
                self.assertEqual(commerce.snapshot(gate.fsm)['resale'][1], [])
                status, receipt, _ = perform(gate, original_ids, write['first_body'])
                self.assertEqual(status, 200, receipt)
                self.assertIs(receipt['duplicate'], False)
                self.assertEqual(receipt['applied'], 'set_clock')
                first_receipt = commerce.canonical(receipt)
                accepted = commerce.snapshot(gate.fsm)
                self.assertEqual(len(accepted['resale'][1]), 1)

                status, reply, _ = perform(gate, refused_ids, write['conflicting_body'])
                self.assertEqual(status, vector['conflict']['http_status'], reply)
                self.assertEqual(commerce.canonical(reply), commerce.canonical(vector['conflict']['body']))
                self.assertEqual(commerce.snapshot(gate.fsm), accepted)

                cut = None
                for lookup in lookups:
                    expected = lookup['request_cut_status']
                    reply = recover(gate, lookup_ids[lookup['identity']], {'request_cut': True}, expected)
                    if lookup['identity'] == 'untouched-original':
                        self.assertEqual(reply['body'], {'status': 'CUT_AVAILABLE', 'retry_granted': False})
                        cut = reply['accepted_through']
                        self.assertEqual(cut['source'], 'resale')
                        self.assertEqual(cut['journal_entries'], 1)
                        self.assertEqual(cut['logical_time_ms'], 1)

                for lookup in lookups:
                    expected = lookup['through_status']
                    reply = recover(gate, lookup_ids[lookup['identity']], {'through': cut}, expected)
                    if lookup['identity'] == 'untouched-original':
                        self.assertEqual(reply['accepted_through'], cut)
                        self.assertEqual(commerce.canonical(reply['body']['receipt']), first_receipt)


class RecoveryGenerationTests(_RoutedResaleReadCase):
    def test_recovery_cuts_stay_with_the_accepting_gate(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector_path = COMMERCE_VECTORS / 'commerce-recovery-generation.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in keys)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        write_path, pointer = vector['write_ref'].split('#')
        write_pin, = [row for row in manifest['vectors']
                      if (row['name'], row['path']) == ('resale-read-transport', write_path)]
        write = self._pointer_value(self._pinned_json(write_path, write_pin['sha256']), pointer)

        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, openapi_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)

        self.catalogue = load_catalogue(ROOT)
        actor, subject = write['actor'], write['subject']
        selectors = ('operation_id', 'trace_id')

        def accept_clock(gate, ids, body, position):
            envelope = {
                'operationId': ids['operation_id'], 'actor': actor,
                'action': subject['action'], 'body': body,
            }
            status, receipt, _ = gate.perform(
                *parse_envelope(envelope, self.catalogue.commands), trace_id=ids['trace_id'],
            )
            self.assertEqual(status, 200, receipt)
            self.assertIs(receipt['duplicate'], False)
            self.assertEqual(receipt['applied'], 'set_clock')
            self.assertEqual(receipt['logical_time_ms'], body['now_ms'])
            self.assertEqual(len(commerce.snapshot(gate.fsm)['resale'][1]), position)
            return commerce.canonical(receipt)

        def recover(gate, selector, evidence, expected_status):
            request = {'actor': actor, 'subject': subject, selector: write[selector], **evidence}
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, expected_status, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        def assert_first_receipt(receipt, receipt_from):
            self.assertEqual(commerce.canonical(receipt), receipts[receipt_from], 'first receipt mismatch')

        gates, receipts, initial_times = {}, {}, {}
        for row in vector['gates']:
            gate_id = row['id']
            gate = self._dispatch_gate(store=None)
            gates[gate_id] = gate
            body = write[row['initial_body_field']]
            receipts[row['receipt_id']] = accept_clock(gate, write, body, position=1)
            initial_times[gate_id] = body['now_ms']
        self.assertEqual(initial_times, {'a': 1, 'b': 2})
        receipt_a, receipt_b = (row['receipt_id'] for row in vector['gates'])
        swapped = {receipt_a: receipt_b, receipt_b: receipt_a}

        advance = vector['advance']
        body = {'subject_id': subject['id'], 'idempotency_key': advance['idempotency_key'], 'now_ms': advance['now_ms']}
        for gate in gates.values():
            accept_clock(gate, advance, body, position=2)

        captures, generations = {}, {}
        self.assertCountEqual([(row['gate'], row['selector']) for row in vector['captures']],
                              [(gate_id, selector) for gate_id in gates for selector in selectors])
        for row in vector['captures']:
            gate_id, selector = row['gate'], row['selector']
            with self.subTest(capture=row['id']):
                reply = recover(gates[gate_id], selector, {'request_cut': True}, 200)
                self.assertEqual(commerce.canonical(reply['body']), commerce.canonical({
                    'status': 'CUT_AVAILABLE', 'retry_granted': False,
                }))
                cut = reply['accepted_through']
                self.assertEqual(cut['source'], 'resale')
                self.assertEqual(cut['journal_entries'], 2)
                self.assertEqual(cut['logical_time_ms'], 3)
                self.assertEqual(cut['generation'], generations.setdefault(gate_id, cut['generation']))
                self.assertNotIn(row['id'], captures)
                captures[row['id']] = reply
        self.assertNotEqual(generations['a'], generations['b'])

        for row in vector['lookups']:
            gate_id, selector, expected = row['gate'], row['selector'], row['expected']
            capture_id, pointer = row['through_from'].split('#')
            with self.subTest(gate=gate_id, selector=selector, capture=capture_id):
                self.assertEqual(pointer, '/accepted_through')
                through = self._pointer_value(captures[capture_id], pointer)
                reply = recover(gates[gate_id], selector, {'through': through}, expected['http_status'])
                if 'receipt_from' in expected:
                    self.assertEqual(reply['accepted_through'], through)
                    body = dict(reply['body'])
                    receipt = body.pop('receipt')
                    self.assertEqual(commerce.canonical(body), commerce.canonical(expected['body']))
                    assert_first_receipt(receipt, expected['receipt_from'])
                    self.assertEqual(receipt['logical_time_ms'], initial_times[gate_id])
                    with self.assertRaisesRegex(AssertionError, 'first receipt mismatch'):
                        assert_first_receipt(receipt, swapped[expected['receipt_from']])
                else:
                    self.assertEqual(commerce.canonical(reply), commerce.canonical(expected['body']))


class RecoverySelectorIdentityTests(_RoutedResaleReadCase):
    def test_published_recovery_selector_identity(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector_path = COMMERCE_VECTORS / 'commerce-recovery-selector-identity.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in keys)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        write_path, write_pointer = vector['write_ref'].split('#')
        write_pin, = [row for row in manifest['vectors']
                      if (row['name'], row['path']) == ('resale-read-transport', write_path)]
        source = self._pinned_json(write_path, write_pin['sha256'])
        fixture = self._pointer_value(source, write_pointer)

        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, openapi_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)

        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        actor, subject = fixture['actor'], fixture['subject']
        self.assertEqual(commerce.snapshot(gate.fsm)['resale'][1], [])

        def recover(selector, value, evidence, expected_status=200):
            request = {'actor': actor, 'subject': subject, selector: value, **evidence}
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, expected_status, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        def assert_first_receipt(receipt, receipt_id):
            self.assertEqual(commerce.canonical(receipt).encode('utf-8'), receipts[receipt_id],
                             'first receipt mismatch')

        receipts, captures = {}, {}
        writes = vector['writes']
        first_write, second_write = writes
        for position, (write, capture) in enumerate(zip(writes, vector['captures'], strict=True), 1):
            with self.subTest(write=write['id'], capture=capture['id']):
                self.assertEqual(capture['after_write'], write['id'])
                body = {**fixture[write['body_field']], 'idempotency_key': write['idempotency_key']}
                envelope = {
                    'operationId': write['operation_id'], 'actor': actor,
                    'action': subject['action'], 'body': body,
                }
                status, receipt, _ = gate.perform(
                    *parse_envelope(envelope, self.catalogue.commands), trace_id=write['trace_id'],
                )
                self.assertEqual(status, 200, receipt)
                self.assertIs(receipt['duplicate'], False)
                self.assertEqual(receipt['applied'], 'set_clock')
                self.assertEqual(receipt['logical_time_ms'], position)
                receipts[write['receipt_id']] = commerce.canonical(receipt).encode('utf-8')
                self.assertEqual(len(commerce.snapshot(gate.fsm)['resale'][1]), position)

                selector = capture['selector']
                self.assertEqual(selector, 'operation_id')
                reply = recover(selector, write[selector], {'request_cut': True})
                self.assertEqual(reply['body'], {'status': 'CUT_AVAILABLE', 'retry_granted': False})
                cut = reply['accepted_through']
                self.assertEqual(cut['source'], 'resale')
                self.assertEqual((cut['journal_entries'], cut['logical_time_ms']), (position, position))
                captures[capture['id']] = reply

        self.assertNotEqual(receipts[first_write['receipt_id']], receipts[second_write['receipt_id']])
        self.assertEqual(captures['cut1']['accepted_through']['generation'],
                         captures['cut2']['accepted_through']['generation'])

        cut2_receipts = {}
        for row in vector['lookups']:
            selector, value, expected = row['selector'], row['value'], row['expected']
            capture_id, pointer = row['through_from'].split('#')
            with self.subTest(selector=selector, value=value, capture=capture_id):
                self.assertEqual(pointer, '/accepted_through')
                through = self._pointer_value(captures[capture_id], pointer)
                reply = recover(selector, value, {'through': through}, expected['http_status'])
                if 'receipt_from' in expected:
                    self.assertEqual(reply['accepted_through'], through)
                    body = dict(reply['body'])
                    receipt = body.pop('receipt')
                    self.assertEqual(body, expected['body'])
                    assert_first_receipt(receipt, expected['receipt_from'])
                    if capture_id == 'cut2':
                        cut2_receipts[selector, value] = receipt
                else:
                    self.assertEqual(reply, {'status': 'UNKNOWN', 'retry_granted': False})
                    self.assertEqual(reply, expected['body'])

        selectors = ('operation_id', 'trace_id')
        text_only_receipts = {}
        for write in writes:
            for selector in selectors:
                text_only_receipts.setdefault(write[selector], write['receipt_id'])
        for selector in selectors:
            value = second_write[selector]
            with self.subTest(control='text-only lookup', selector=selector, value=value):
                predicted = text_only_receipts[value]
                self.assertEqual(predicted, first_write['receipt_id'])
                with self.assertRaisesRegex(AssertionError, 'first receipt mismatch'):
                    assert_first_receipt(cut2_receipts[selector, value], predicted)


class RecoverySourceCutsTests(_RoutedResaleReadCase):
    def test_published_recovery_source_cuts(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector = json.loads((COMMERCE_VECTORS / 'commerce-recovery-source-cuts.vectors.json').read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in keys)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(openapi_pin['path'], openapi_pin['sha256'])
        fixture_pin, = [row for row in manifest['vectors'] if row['name'] == 'resale-read-transport']
        fixture = self._pinned_json(fixture_pin['path'], fixture_pin['sha256'])

        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, openapi_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)

        def fixture_value(ref):
            artifact, pointer = ref.split('#')
            self.assertEqual(artifact, fixture_pin['path'])
            return self._pointer_value(fixture, pointer)

        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        sources = {'resale_set_clock': 'resale', 'settlement_initiate': 'settlement'}
        initial = commerce.snapshot(gate.fsm)
        for source in sources.values():
            self.assertEqual(initial[source][1], [], source)
        identities, receipts = {}, {}
        for row in vector['writes']:
            action = row['id']
            with self.subTest(write=action):
                identity = identities[action] = fixture_value(row['identity_ref'])
                subject = identity['subject']
                body = fixture_value(row['body_ref'])
                self.assertEqual(subject['action'], action)
                self.assertEqual(body[subject['field']], subject['id'])
                envelope = {
                    'operationId': identity['operation_id'], 'actor': identity['actor'],
                    'action': action, 'body': body,
                }
                before = commerce.snapshot(gate.fsm)
                status, receipt, _ = gate.perform(
                    *parse_envelope(envelope, self.catalogue.commands), trace_id=identity['trace_id'],
                )
                self.assertEqual(status, 200, receipt)
                self.assertIs(receipt['duplicate'], False)
                receipts[row['receipt_id']] = commerce.canonical(receipt).encode('utf-8')
                spec = self.catalogue.fsm['commands'][action]
                commerce.check_journal(
                    self, spec, body, before, commerce.snapshot(gate.fsm), {sources[action]: 1},
                )

        def recover(write_id, selector, evidence, expected_status):
            identity = identities[write_id]
            request = {
                'actor': identity['actor'], 'subject': identity['subject'],
                selector: identity[selector], **evidence,
            }
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, expected_status, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        captures, cuts = {}, {}
        for row in vector['captures']:
            with self.subTest(capture=row['id']):
                reply = recover(row['write_id'], row['selector'], {'request_cut': True}, 200)
                self.assertEqual(reply['body'], {'status': 'CUT_AVAILABLE', 'retry_granted': False})
                cut = reply['accepted_through']
                source = sources[row['write_id']]
                self.assertEqual((cut['source'], cut['journal_entries']), (source, 1))
                captures[row['id']] = reply
                cuts[source] = cut
        self.assertEqual(cuts['resale']['generation'], cuts['settlement']['generation'])
        self.assertEqual(cuts['resale']['logical_time_ms'], 1)
        self.assertNotIn('logical_time_ms', cuts['settlement'])

        for row in vector['lookups']:
            write_id, selector, expected = row['write_id'], row['selector'], row['expected']
            capture_id, pointer = row['through_from'].split('#')
            with self.subTest(write=write_id, selector=selector, capture=capture_id):
                self.assertEqual(pointer, '/accepted_through')
                through = self._pointer_value(captures[capture_id], pointer)
                reply = recover(write_id, selector, {'through': through}, expected['http_status'])
                if 'receipt_from' in expected:
                    self.assertEqual(reply['accepted_through'], through)
                    body = dict(reply['body'])
                    receipt = body.pop('receipt')
                    self.assertEqual(body, expected['body'])
                    self.assertEqual(commerce.canonical(receipt).encode('utf-8'),
                                     receipts[expected['receipt_from']], 'first receipt mismatch')
                else:
                    self.assertEqual(reply, expected['body'])


class RecoveryActionBindingTests(_RoutedResaleReadCase):
    def test_published_recovery_action_binding(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector = json.loads((COMMERCE_VECTORS / 'commerce-recovery-action-binding.vectors.json').read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        keys = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in keys)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in keys) == key]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        gate_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(gate_pin['path'], gate_pin['sha256'])
        fixture_pin, = [row for row in manifest['vectors'] if row['name'] == 'resale-read-transport']
        self.assertEqual(vector['replay_ref'], fixture_pin['path'])
        fixture = self._pinned_json(fixture_pin['path'], fixture_pin['sha256'])

        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, gate_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)

        actor = self._pointer_value(fixture, vector['actor_ref'][1:])
        subject = vector['subject']
        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        before = commerce.snapshot(gate.fsm)
        self.assertEqual(before['settlement'][1], [])
        writes, receipts = {}, {}
        for position, row in enumerate(vector['writes'], start=1):
            write_id = row['id']
            with self.subTest(write=write_id):
                writes[write_id] = row
                step = self._pointer_value(fixture, row['step_ref'][1:])
                action, body = step['action'], step['body']
                self.assertEqual(action, write_id)
                self.assertEqual(body[subject['field']], subject['id'])
                envelope = {'operationId': row['operation_id'], 'actor': actor, 'action': action, 'body': body}
                status, receipt, _ = gate.perform(
                    *parse_envelope(envelope, self.catalogue.commands), trace_id=row['trace_id'],
                )
                self.assertEqual(status, 200, receipt)
                self.assertIs(receipt['duplicate'], False)
                if 'receipt_id' in row:
                    receipts[row['receipt_id']] = commerce.canonical(receipt).encode('utf-8')
                    self.assertEqual(receipt['settlement']['phase'], row['receipt_phase'])
                after = commerce.snapshot(gate.fsm)
                spec = self.catalogue.fsm['commands'][action]
                commerce.check_journal(self, spec, body, before, after, {'settlement': 1})
                self.assertEqual(len(after['settlement'][1]), position)
                before = after

        def recover(request, expected_status):
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            before_read = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, method, path, request)
            self.assertEqual(commerce.snapshot(gate.fsm), before_read)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, expected_status, reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        capture, = vector['captures']
        write_id, selector, expected = capture['write_id'], capture['selector'], capture['expected']
        cut_reply = recover({
            'actor': actor, 'subject': {**subject, 'action': write_id},
            selector: writes[write_id][selector], 'request_cut': capture['request_cut'],
        }, expected['http_status'])
        self.assertEqual(cut_reply['body'], expected['body'])
        watermark = cut_reply['accepted_through']
        self.assertEqual(watermark, {
            **expected['accepted_through'], 'generation': watermark['generation'], 'token': watermark['token'],
        })

        pairs = {}
        for row in vector['lookups']:
            write_id, selector, expected = row['write_id'], row['selector'], row['expected']
            action = row['subject_action']
            with self.subTest(write=write_id, selector=selector, subject_action=action):
                self.assertEqual(row['through_from'], f"{capture['id']}#/accepted_through")
                request = {
                    'actor': actor, 'subject': {**subject, 'action': action},
                    selector: writes[write_id][selector], 'through': watermark,
                }
                pairs.setdefault((write_id, selector), []).append(request)
                reply = recover(request, expected['http_status'])
                if 'receipt_from' in expected:
                    self.assertEqual(reply['accepted_through'], watermark)
                    body = dict(reply['body'])
                    receipt = body.pop('receipt')
                    self.assertEqual(body, expected['body'])
                    self.assertEqual(commerce.canonical(receipt).encode('utf-8'),
                                     receipts[expected['receipt_from']], 'first receipt mismatch')
                else:
                    self.assertEqual(reply, expected['body'])

        self.assertEqual(len(pairs), 4)
        for pair, requests in pairs.items():
            left, right = deepcopy(requests)
            self.assertNotEqual(left['subject'].pop('action'), right['subject'].pop('action'), pair)
            self.assertEqual(left, right, pair)


class ReadRecoveryIsolationTests(_BoundResaleReadCase):
    def test_published_read_recovery_isolation(self):
        from integration_gate.catalogue import load_catalogue

        vector_path = COMMERCE_VECTORS / 'commerce-read-recovery-isolation.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        key_fields = ('manifest_sha256', 'method', 'path', 'query')
        bindings, manifests = {}, {}
        for route in vector['routes']:
            query = route['query']
            key = tuple(route[field] for field in key_fields)
            binding, = [row for row in index['bindings']
                        if tuple(row[field] for field in key_fields) == key]
            profile, = [row for row in index['profiles']
                        if row['profile_revision'] == route['profile_revision']
                        and row['manifest_sha256'] == route['manifest_sha256']]
            bindings[query] = binding
            manifests[query] = self._pinned_json(profile['manifest_path'], route['manifest_sha256'])

        point = bindings['get_settlement']
        recovery = bindings['get_operation_recovery']
        manifest = manifests['get_operation_recovery']
        fixture_pin, = [row for row in manifest['vectors'] if row['name'] == 'resale-read-transport']
        self.assertEqual(vector['replay_ref'], fixture_pin['path'])
        fixture = self._pinned_json(vector['replay_ref'], fixture_pin['sha256'])
        actor = self._pointer_value(fixture, vector['actor_ref'][1:])
        subject = vector['subject']

        gate_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(gate_pin['path'], gate_pin['sha256'])
        operation = openapi['paths'][recovery['path']][recovery['method'].lower()]
        self.assertEqual(operation['operationId'], recovery['query'])
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = recovery[ref].split('#')
            self.assertEqual(artifact, gate_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)

        self.catalogue = load_catalogue(ROOT)
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        before = commerce.snapshot(gate.fsm)
        self.assertEqual(before.keys(), {'reservation', 'resale', 'settlement', 'admission', 'credit'})
        self.assertEqual(before['settlement'][1], [])
        receipts = {}
        for position, row in enumerate(vector['writes'], start=1):
            step = self._pointer_value(fixture, row['step_ref'][1:])
            action, body = step['action'], step['body']
            self.assertEqual(action, row['id'])
            self.assertEqual(body[subject['field']], subject['id'])
            status, receipt, _ = self._route_read(gate, point['method'], point['path'], {
                'operationId': row['operation_id'], 'actor': actor, 'action': action, 'body': body,
            }, request_id=row['trace_id'])
            self.assertEqual(status, 200, receipt)
            self.assertIs(receipt['duplicate'], False)
            if 'receipt_id' in row:
                receipts[row['receipt_id']] = commerce.canonical(receipt).encode('utf-8')
                self.assertEqual(receipt['settlement']['phase'], row['receipt_phase'])
            after = commerce.snapshot(gate.fsm)
            commerce.check_journal(self, self.catalogue.fsm['commands'][action], body, before, after,
                                   {'settlement': 1})
            self.assertEqual(len(after['settlement'][1]), position)
            before = after

        def read_without_changes(route, request, expected, journal_decision, *, request_id=None):
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(
                gate, route['method'], route['path'], request, request_id=request_id,
            )
            self.assertEqual(commerce.snapshot(gate.fsm), before, request)
            self.assertEqual(observation['journalDecision'], journal_decision)
            self.assertEqual(status, expected['http_status'], reply)
            return reply

        def recover(expected, **fields):
            request = {'actor': actor, 'subject': subject, **fields}
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            reply = read_without_changes(recovery, request, expected, 'read_only')
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        capture = vector['capture']
        expected = capture['expected']
        cut_reply = recover(expected, operation_id=capture['operation_id'], request_cut=capture['request_cut'])
        self.assertEqual(cut_reply['body'], expected['body'])
        watermark = cut_reply['accepted_through']
        self.assertEqual(watermark, {
            **expected['accepted_through'], 'generation': watermark['generation'], 'token': watermark['token'],
        })

        views = []
        for row in vector['point_reads']:
            with self.subTest(point_read=row['id']):
                request, expected = row['request'], row['expected']
                trace = row['headers']['X-Request-Id']
                with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                    reply = read_without_changes(point, request, expected, 'inactive', request_id=trace)
                dispatch.assert_called_once_with(
                    request['operationId'], request['actor'], point['query'], request['body'], trace,
                )
                body = expected['body']
                if expected['http_status'] == 200:
                    self.assertEqual(reply['query'], body['query'])
                    view = reply['result']
                    self.assertEqual({field: view[field] for field in body['result']}, body['result'])
                    views.append(view)
                else:
                    self.assertEqual(reply, body)
        original_view, point_only_trace_view = views
        self.assertEqual(point_only_trace_view, original_view)

        for row in vector['lookups']:
            selector, value, expected = row['selector'], row['value'], row['expected']
            with self.subTest(selector=selector, value=value):
                self.assertEqual(row['through_from'], f"{capture['id']}#/accepted_through")
                reply = recover(expected, through=watermark, **{selector: value})
                if 'receipt_from' in expected:
                    self.assertEqual(reply['accepted_through'], watermark)
                    body = dict(reply['body'])
                    receipt = body.pop('receipt')
                    self.assertEqual(body, expected['body'])
                    self.assertEqual(commerce.canonical(receipt).encode('utf-8'),
                                     receipts[expected['receipt_from']], 'first receipt mismatch')
                else:
                    self.assertEqual(reply, expected['body'])


class RecoverySourceCoverageTests(_RoutedResaleReadCase):
    def test_published_recovery_source_coverage(self):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.schema import parse_envelope

        vector = json.loads((COMMERCE_VECTORS / 'commerce-recovery-source-coverage.vectors.json').read_bytes())
        self.assertEqual(vector['binding_index'], COMMERCE_READ_TRANSPORT)
        index = json.loads((ROOT / vector['binding_index']).read_bytes())
        fields = ('manifest_sha256', 'method', 'path', 'query')
        digest, method, path, query = key = tuple(vector[field] for field in fields)
        profile, = [row for row in index['profiles']
                    if (row['profile_revision'], row['manifest_sha256']) == (vector['profile_revision'], digest)]
        binding, = [row for row in index['bindings'] if tuple(row[field] for field in fields) == key]
        manifest = self._pinned_json(profile['manifest_path'], digest)
        gate_pin = manifest['contract']['integration_gate']
        openapi = self._pinned_json(gate_pin['path'], gate_pin['sha256'])
        operation = openapi['paths'][path][method.lower()]
        self.assertEqual(operation['operationId'], query)
        request_schema = operation['requestBody']['content']['application/json']['schema']
        response_schema = operation['responses']['200']['content']['application/json']['schema']
        for ref, schema in (('request_schema_ref', request_schema), ('response_ref', response_schema)):
            artifact, pointer = binding[ref].split('#')
            self.assertEqual(artifact, gate_pin['path'])
            self.assertIs(self._pointer_value(openapi, pointer), schema)

        sources = {}
        for artifact, sha256 in vector['source_pins'].items():
            if artifact.endswith('.jsonl'):
                raw = (ROOT / artifact).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), sha256, artifact)
                sources[artifact] = [json.loads(line) for line in raw.splitlines()]
            else:
                sources[artifact] = self._pinned_json(artifact, sha256)
        for pin in manifest['vectors']:
            if pin['name'] in {'qualified-market-setup', 'resale-read-transport'}:
                sources[pin['path']] = self._pinned_json(pin['path'], pin['sha256'])

        def source_value(ref):
            artifact, pointer = ref.split('#')
            return self._pointer_value(sources[artifact], pointer)

        self.catalogue = load_catalogue(ROOT)
        gate = self._dispatch_gate(store=None)
        machines = {'reservation', 'admission', 'credit', 'resale', 'settlement'}
        self.assertEqual(commerce.snapshot(gate.fsm).keys(), machines)
        writes = {row['id']: row for row in vector['writes']}
        identifiers = [row[field] for row in vector['writes'] for field in ('operation_id', 'trace_id')]
        self.assertEqual(len(identifiers), 10)
        self.assertEqual(len(set(identifiers)), 10)
        receipts = {}

        def dispatch(envelope, trace_id=None):
            status, receipt, _ = gate.perform(
                *parse_envelope(deepcopy(envelope), self.catalogue.commands), trace_id=trace_id,
            )
            spec = self.catalogue.fsm['commands'][envelope['action']]
            self.assertEqual(status, 200, receipt)
            self.assertIs(receipt['duplicate'], False)
            self.assertEqual(receipt['applied'], spec['op'])
            return receipt

        def capture_write(row, body):
            action = row['id']
            self.assertNotIn(action, receipts, action)
            spec = self.catalogue.fsm['commands'][action]
            machine, field = spec['machine'], spec['subject_field']
            self.assertEqual(row['subject'], {'action': action, 'field': field, 'id': body[field]})
            before = commerce.snapshot(gate.fsm)
            receipt = dispatch({
                'operationId': row['operation_id'], 'actor': row['actor'], 'action': action, 'body': body,
            }, row['trace_id'])
            receipts[action] = commerce.canonical(receipt).encode('utf-8')
            after = commerce.snapshot(gate.fsm)
            if machine == 'credit':
                for other in machines - {'credit'}:
                    self.assertEqual(after[other], before[other], other)
                prior = before['credit'][1]
                journal = after['credit'][1]
                self.assertEqual(journal[:-1], prior)
                self.assertEqual(len(journal), len(prior) + 1)
                self.assertEqual(
                    (journal[-1]['op'], journal[-1]['advance_id'], journal[-1]['idempotency_key']),
                    (spec['op'], body[field], body['idempotency_key']),
                )
            else:
                deltas = {'admission': 1, 'reservation': 1} if machine == 'admission' else {machine: 1}
                commerce.check_journal(self, spec, body, before, after, deltas)
                if machine == 'admission':
                    entry = after['reservation'][1][-1]
                    self.assertEqual((entry['op'], entry['subject_id'], entry['idempotency_key']),
                                     (spec['op'], body[field], body['idempotency_key']))
            return receipt

        issue, consume = (source_value(writes[action]['step_ref'])
                          for action in ('reservation_issue', 'admission_consume'))
        steps = {row['id']: row for row in sources[commerce.VECTORS]['vectors']}
        for step_id in [*consume['setup'], consume['id']]:
            step = steps[step_id]
            envelope = step['envelope']
            self.assertEqual(step['expected']['kind'], 'accept', step_id)
            if step_id in {issue['id'], consume['id']}:
                row = writes[envelope['action']]
                self.assertEqual((row['operation_id'], row['actor']), (envelope['operationId'], envelope['actor']))
                capture_write(row, envelope['body'])
            else:
                dispatch(envelope)

        approval = writes['credit_approve']
        offer = source_value(vector['credit_offer_ref'])
        approve = source_value(approval['step_ref'])
        self.assertEqual((offer['operation'], approve['operation']), ('offer', 'approve'))
        dispatch({'operationId': 'coverage-credit-offer', 'actor': approval['actor'],
                  'action': 'credit_offer', 'body': offer['arguments']})
        capture_write(approval, approve['arguments'])

        clock = writes['resale_set_clock']
        clock_step = source_value(clock['step_ref'])
        for field in ('actor', 'operation_id', 'trace_id', 'subject'):
            self.assertEqual(clock[field], clock_step[field])
        capture_write(clock, clock_step['first_body'])

        capture = writes['settlement_capture']
        action_binding_ref, pointer = capture['step_ref'].split('#')
        action_binding = sources[action_binding_ref]
        self.assertEqual(capture['actor'], source_value(action_binding['replay_ref'] + action_binding['actor_ref']))
        settlement_steps = action_binding['writes'][:3]
        self.assertEqual(settlement_steps[-1], self._pointer_value(action_binding, pointer))
        self.assertEqual([row['id'] for row in settlement_steps],
                         ['settlement_initiate', 'settlement_authorize', 'settlement_capture'])
        for row in settlement_steps:
            step = source_value(action_binding['replay_ref'] + row['step_ref'])
            self.assertEqual(row['id'], step['action'])
            if row['id'] == capture['id']:
                self.assertEqual((capture['operation_id'], capture['trace_id']), (row['operation_id'], row['trace_id']))
                receipt = capture_write(capture, step['body'])
                self.assertEqual(receipt['settlement']['phase'], row['receipt_phase'])
            else:
                dispatch({'operationId': row['operation_id'], 'actor': capture['actor'],
                          'action': step['action'], 'body': step['body']}, row['trace_id'])

        self.assertEqual(receipts.keys(), writes.keys())
        admission = source_value(vector['admission_observation_ref'])
        self.assertEqual(admission['binding_key'], dict(zip(fields, key, strict=True)))
        self._replay_recovery_reads(vector, admission, receipts,
                                    openapi, request_schema, response_schema, gate)

    def _replay_recovery_reads(self, vector, admission, receipts, openapi, request_schema, response_schema, gate):
        writes = {row['id']: row for row in vector['writes']}
        unknown = {'status': 'UNKNOWN', 'retry_granted': False}

        def recover(row, evidence):
            write, selector = writes[row['write_id']], row['selector']
            request = {'actor': write['actor'], 'subject': write['subject'], selector: write[selector], **evidence}
            self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
            if (write['id'], selector) == ('admission_consume', 'operation_id') and 'request_cut' in evidence:
                self.assertEqual(request, admission['request'])
                self.assertEqual(row['expected'], {'http_status': admission['http_status'], 'body': admission['response']})
            before = commerce.snapshot(gate.fsm)
            status, reply, observation = self._route_read(gate, vector['method'], vector['path'], request)
            self.assertEqual(commerce.snapshot(gate.fsm), before)
            self.assertEqual(observation['journalDecision'], 'read_only')
            self.assertEqual(status, row['expected']['http_status'], reply)
            self.assertTrue(self._matches_schema(response_schema, reply, openapi), reply)
            return reply

        cuts = {}
        for row in vector['captures']:
            with self.subTest(cut=row['id']):
                expected = row['expected']
                reply = recover(row, {'request_cut': row['request_cut']})
                if 'accepted_through' not in expected:
                    self.assertEqual(reply, unknown)
                    continue
                self.assertEqual(reply['body'], expected['body'])
                cut = reply['accepted_through']
                self.assertEqual(cut, {
                    **expected['accepted_through'], 'generation': cut['generation'], 'token': cut['token'],
                })
                cuts[row['id'] + '#/accepted_through'] = cut

        proven_resale_cuts = set()
        for row in vector['lookups']:
            with self.subTest(write=row['write_id'], selector=row['selector']):
                expected = row['expected']
                ref = row['through_from']
                cut = cuts[ref]
                reply = recover(row, {'through': deepcopy(cut)})
                if 'receipt_from' not in expected:
                    self.assertIn(ref, proven_resale_cuts)
                    self.assertEqual(reply, unknown)
                    continue
                self.assertEqual(reply['accepted_through'], cut)
                body = dict(reply['body'])
                receipt = body.pop('receipt')
                self.assertEqual(body, expected['body'])
                self.assertEqual(commerce.canonical(receipt).encode('utf-8'), receipts[expected['receipt_from']])
                if row['write_id'] == 'resale_set_clock':
                    self.assertEqual(cut['source'], 'resale')
                    proven_resale_cuts.add(ref)


class CommerceReadinessTests(_CommerceDispatchCase):
    @classmethod
    def setUpClass(cls):
        from integration_gate.catalogue import load_catalogue

        table_path = ROOT / 'docs/status/COMMERCE_FIXTURE_TUPLE_CONFORMANCE_V1.json'
        cls.table = json.loads(table_path.read_bytes())
        cls.corpus = json.loads(
            (COMMERCE_VECTORS / 'commerce-fixture-tuple.vectors.json').read_bytes()
        )
        cls.catalogue = load_catalogue(ROOT)

    def _listed_vectors(self):
        self.assertEqual(
            self.table['record_schema_version'], 'kix-commerce-fixture-tuple-conformance/1'
        )
        self.assertEqual(self.corpus['record_schema_version'], 'kix-commerce-fixture-vectors/1')
        by_id = {vector['id']: vector for vector in self.corpus['vectors']}
        self.assertEqual(len(by_id), len(self.corpus['vectors']))

        tuples = self.table['tuples']
        self.assertEqual(len(tuples), 28)
        selected = {}
        for row in sorted(tuples, key=lambda row: row['action']):
            action = row['action']
            control_ids = {
                vector_id for entry in row['contexts'] for vector_id in entry['control_vector_ids']
            }
            vector_id, context, step = min(
                (vector_id, entry['context'], step)
                for entry in row['contexts']
                for step, ids in entry['steps'].items()
                for vector_id in ids
                if vector_id not in control_ids
            )
            vector = by_id[vector_id]
            self.assertEqual(
                (vector['context'], vector['commerce_step'], vector['envelope']['action']),
                (context, step, action), vector_id
            )
            selected[action] = vector
        self.assertEqual(len(selected), 28)
        self.assertEqual(len({vector['id'] for vector in selected.values()}), 28)
        return selected

    def test_all_listed_actions_refused(self):
        from integration_gate.schema import parse_envelope
        from readiness.store import ReadinessStore

        selected = self._listed_vectors()
        directory = self.enterContext(TemporaryDirectory())
        store = ReadinessStore.open(directory)
        self.addCleanup(store.close)
        committed_bytes = store.committed_bytes
        gate = self._dispatch_gate(store)

        cases = []
        with (
            patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call,
            patch.object(store, 'append', wraps=store.append) as append,
        ):
            for action, vector in selected.items():
                vector_id = vector['id']
                with self.subTest(action=action, vector_id=vector_id):
                    envelope = vector['envelope']
                    expected = deepcopy(tuple(
                        envelope[field] for field in ('operationId', 'actor', 'action', 'body')
                    ))
                    parsed = parse_envelope(envelope, self.catalogue.commands)
                    self.assertEqual(json.dumps(parsed, sort_keys=True),
                                     json.dumps(expected, sort_keys=True))
                    self.assertIn(action, self.catalogue.fsm_name_set)
                    status, payload, observation = gate.perform(*parsed)
                    self.assertEqual(status, 422)
                    self.assertEqual(payload['error'], 'READINESS_FSM_REFUSED')
                    self.assertIs(payload['rejected'], True)
                    self.assertEqual(observation['journalDecision'], 'not_attempted')
                    fsm_call.assert_not_called()
                    append.assert_not_called()
                    self.assertEqual(store.records, [])
                    self.assertEqual(store.committed_bytes, committed_bytes)
                    cases.append(dict(action=action, vector_id=vector_id,
                                      status=status, payload=payload))

        record = json.loads((COMMERCE_VECTORS / 'commerce-readiness-refusals.vectors.json').read_bytes())
        self.assertEqual(record, {'profile_revision': COMMERCE_REVISION, 'cases': cases})

    def test_listed_clock_without_readiness(self):
        from integration_gate.schema import parse_envelope

        vector = self._listed_vectors()['reservation_set_clock']
        self.assertEqual(vector['id'], 'booking-admission/reservation-clock')
        self.assertEqual(vector['setup'], [])
        receipts = json.loads((COMMERCE_FIXTURES / 'commerce_journey_receipts_v1.json').read_bytes())
        expected = receipts['steps'][0]['receipt']
        gate = self._dispatch_gate(store=None)

        parsed = parse_envelope(vector['envelope'], self.catalogue.commands)
        expected_body = deepcopy(vector['envelope']['body'])
        with patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call:
            status, receipt, observation = gate.perform(*parsed)
            fsm_call.assert_called_once_with('reservation_set_clock', expected_body)
        self.assertEqual(status, 200)
        self.assertEqual(observation['journalDecision'], 'inactive')
        self.assertEqual(json.dumps(receipt, sort_keys=True), json.dumps(expected, sort_keys=True))


class CommerceGateDispatchTests(_CommerceDispatchCase):
    # Consumer pin from docs/status/CONSUMER_SURFACE_BOUNDARY_MAP.md.
    MANIFEST_SHA256 = '76ea72c6249ec0f90cb426dfbb8efda8308610f79c4f0ac6ff0a2445cab59a4f'

    def setUp(self):
        from integration_gate.catalogue import load_catalogue

        table, files, self.schema_digests = self._verified_evidence()
        corpus = json.loads(files[commerce.VECTORS])
        self.assertEqual(corpus['record_schema_version'], 'kix-commerce-fixture-vectors/1')
        self.tuples = table['tuples']
        self.targets, self.controls = self._target_inventory(table, corpus['vectors'])
        self.golden_steps = json.loads(files[commerce.RECEIPTS])['steps']
        self.receipts = self._expected_receipts(files)
        self.catalogue = load_catalogue(ROOT)

    def _verified_evidence(self):
        from integration_gate.catalogue import git_blob_id
        from scripts.bootstrap_2_fixtures import read_bootstrap_2_input

        manifest_path = ROOT / f'sdk/compat/manifests/manifest.{COMMERCE_REVISION}.json'
        raw = manifest_path.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), self.MANIFEST_SHA256)
        self.assertEqual(manifest_path.with_suffix('.json.sha256').read_text(encoding='utf-8'),
                         self.MANIFEST_SHA256 + '\n')
        manifest = json.loads(raw)
        self.assertEqual(manifest['manifest_schema_version'], 'kix-compat-manifest/1')
        self.assertEqual(manifest['profile_kind'], 'SEMANTIC_CONFORMANCE')
        self.assertEqual(manifest['profile_revision'], COMMERCE_REVISION)
        profile_raw = (ROOT / f'sdk/compat/profiles/{COMMERCE_REVISION}.profile.json').read_bytes()
        self.assertEqual(hashlib.sha256(profile_raw).hexdigest(), manifest['profile_sha256'])
        profile = json.loads(profile_raw)
        for field in ('manifest_schema_version', 'profile_kind', 'profile_revision', 'vectors'):
            self.assertEqual(profile[field], manifest[field], field)
        self.assertEqual(profile['grants'],
                         'commerce-fixture-tuples-only: see commerce-fixture-qualification-table')
        self.assertEqual(Counter((ref['name'], ref['path']) for ref in manifest['vectors']), {
            ('commerce-fixture-qualification-table', commerce.TABLE): 1,
            ('commerce-fixture-request-to-receipt', commerce.VECTORS): 1,
            ('commerce-fixture-prior-inputs', commerce.INPUTS): 1,
            ('commerce-fixture-prior-receipts', commerce.RECEIPTS): 1,
        })
        files = {}
        for ref in manifest['vectors']:
            path = ref['path']
            files[path] = (ROOT / path).read_bytes()
            self.assertEqual(hashlib.sha256(files[path]).hexdigest(), ref['sha256'], path)

        table = json.loads(files[commerce.TABLE])
        self.assertEqual(table['record_schema_version'], 'kix-commerce-fixture-tuple-conformance/1')
        self.assertEqual(table['producer'], manifest['producer'])
        for group in ('producer', 'earlier_evidence'):
            for pin in table['pins'][group]:
                path = pin['path']
                data = files[path] if path in files else read_bootstrap_2_input(path, root=ROOT)
                self.assertEqual(hashlib.sha256(data).hexdigest(), pin['sha256'], path)
                self.assertEqual(git_blob_id(data), pin['gitBlob'], path)
        return table, files, profile['catalogue']['schema_digests']

    def _target_inventory(self, table, vectors):
        from integration_gate.constants import LOCAL_CALL_PATH

        by_id = {vector['id']: vector for vector in vectors}
        self.assertEqual(len(by_id), len(vectors), 'duplicate vector ID')
        rows = table['tuples']
        self.assertEqual(len(rows), 28)
        self.assertEqual(len({row['action'] for row in rows}), 28)
        targets = {}
        controls = {}
        for row in rows:
            self.assertEqual((row['method'], row['path']), ('POST', LOCAL_CALL_PATH))
            for context in row['contexts']:
                for vid in context['control_vector_ids']:
                    self.assertNotIn(vid, controls, f'duplicate control vector ID: {vid}')
                    vector = by_id[vid]
                    self.assertEqual(
                        (vector['context'], vector['envelope']['action']),
                        (context['context'], row['action']), vid,
                    )
                    self.assertNotIn('commerce_step', vector, vid)
                    controls[vid] = vector
                for step, ids in context['steps'].items():
                    for vid in ids:
                        self.assertNotIn(vid, targets, 'duplicate listed vector ID')
                        vector = by_id[vid]
                        self.assertEqual(
                            (vector['context'], vector['commerce_step'], vector['envelope']['action']),
                            (context['context'], step, row['action']), vid,
                        )
                        targets[vid] = vector
        self.assertEqual(len(targets), 63)
        self.assertEqual(len(controls), 53)
        self.assertFalse(controls.keys() & targets.keys(), 'control ID listed as a target')
        self.assertEqual(controls.keys() | targets.keys(), by_id.keys())
        return targets, controls

    def _expected_receipts(self, files):
        from integration_gate.catalogue import git_blob_id

        direct = {
            vid: commerce.resolve_receipt_ref(self, vector, self.golden_steps)
            for vid, vector in self.targets.items() if 'receipt_ref' in vector['expected']
        }
        corpus_raw = files[commerce.VECTORS]
        fixture_pin = {
            'path': commerce.VECTORS,
            'sha256': hashlib.sha256(corpus_raw).hexdigest(),
            'gitBlob': git_blob_id(corpus_raw),
        }
        market, booking = (
            json.loads((ROOT / path).read_bytes())
            for path in (commerce.MARKET_RECEIPTS, commerce.BOOKING_BRANCH_RECEIPTS)
        )
        self.assertEqual(market['fixture'], fixture_pin, commerce.MARKET_RECEIPTS)
        self.assertEqual(booking['fixture'], fixture_pin, commerce.BOOKING_BRANCH_RECEIPTS)
        market = market['receipts']
        booking = booking['receipts']
        self.assertEqual((len(direct), len(market), len(booking)), (32, 14, 10))
        self.assertEqual(
            Counter(direct.keys()) + Counter(market.keys()) + Counter(booking.keys()),
            Counter(vid for vid, v in self.targets.items() if v['expected']['kind'] == 'accept'),
            'each first acceptance must have exactly one receipt source',
        )
        return direct | market | booking

    def _expected_outcome(self, vector):
        expected = vector['expected']
        self.assertIn(expected['kind'], {'accept', 'business-reject', 'duplicate'})
        if expected['kind'] == 'accept':
            return 200, self.receipts[vector['id']]
        if expected['kind'] == 'duplicate':
            return 200, commerce.resolve_receipt_ref(self, vector, self.golden_steps)
        return 422, {'error': expected['code'], 'rejected': True}

    def _assert_outcome(self, observed, expected):
        self.assertEqual(
            commerce.canonical(observed), commerce.canonical(expected),
            'Commerce dispatch outcome differs',
        )

    def _parse_and_dispatch(self, gate, vector):
        from integration_gate.schema import parse_envelope

        fixture_envelope = vector['envelope']
        fixture_body = fixture_envelope['body']
        self.assertNotEqual(fixture_envelope['operationId'], fixture_body['idempotency_key'])
        expected_args = commerce.canonical(tuple(
            fixture_envelope[field] for field in ('operationId', 'actor', 'action', 'body')
        ))
        parsed = parse_envelope(deepcopy(fixture_envelope), self.catalogue.commands)
        self.assertEqual(commerce.canonical(parsed), expected_args)
        return gate.perform(*parsed)

    def _assert_unchanged(self, vector, before, after):
        vid = vector['id']
        self.assertEqual(after.keys(), before.keys(), vid)
        for name, (state, journal) in after.items():
            old_state, old_journal = before[name]
            self.assertEqual(commerce.canonical(journal), commerce.canonical(old_journal),
                             f'{vid}: {name} journal')
            self.assertEqual(state, old_state, f'{vid}: {name} state')

    def _check_dispatch(self, gate, vector):
        before = commerce.snapshot(gate.fsm)
        status, payload, observation = self._parse_and_dispatch(gate, vector)
        after = commerce.snapshot(gate.fsm)
        self._assert_outcome((status, payload), self._expected_outcome(vector))
        self.assertEqual(observation['journalDecision'], 'inactive')
        if vector['expected']['kind'] == 'accept':
            envelope = vector['envelope']
            spec = self.catalogue.fsm['commands'][envelope['action']]
            commerce.check_journal(
                self, spec, envelope['body'], before, after, vector['expected']['journal_delta'],
            )
        else:
            self._assert_unchanged(vector, before, after)
        return status, payload

    def _replay_setup(self, target):
        gate = self._dispatch_gate(store=None)
        setup = target['setup']
        outcomes = {}
        for index, vid in enumerate(setup):
            self.assertIn(vid, self.targets, 'setup must refer to a listed vector')
            entry = self.targets[vid]
            self.assertEqual(entry['context'], target['context'], vid)
            self.assertEqual(entry['setup'], setup[:index], vid)
            try:
                outcomes[vid] = deepcopy(self._check_dispatch(gate, entry))
            except AssertionError as error:
                error.add_note(f'Setup vector {vid}, after {setup[:index]}')
                raise
        self.assertEqual(set(gate.fsm.machines), {
            'reservation', 'resale', 'admission', 'settlement', 'credit',
        }, target['id'])
        return gate, outcomes

    def _replay_target(self, target):
        gate, _ = self._replay_setup(target)
        return self._check_dispatch(gate, target)

    def _read_handoff_source(self, pin):
        from integration_gate.catalogue import git_blob_id

        raw = (ROOT / pin['path']).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), pin['sha256'], pin['path'])
        self.assertEqual(git_blob_id(raw), pin['gitBlob'], pin['path'])
        return json.loads(raw)

    def _check_handoff_read_binding(self, binding):
        self.assertEqual(binding['index_path'], COMMERCE_READ_TRANSPORT)
        self.assertEqual(
            (binding['method'], binding['path'], binding['query']),
            ('POST', '/x-kix-contract-only/read/get_operation_recovery', 'get_operation_recovery'),
        )
        index = json.loads((ROOT / binding['index_path']).read_bytes())
        self.assertEqual(index['record_schema_version'], 'kix-commerce-read-binding-by-transport/1')
        key = ('manifest_sha256', 'method', 'path', 'query')
        row, = (row for row in index['bindings'] if all(row[field] == binding[field] for field in key))
        revision = binding['profile_revision']
        grant = 'local fixture resale reads only'
        self.assertEqual(revision, 'commerce-resale-read-transport-1')
        self.assertEqual((row['grants'], binding['grants']), (grant, grant))
        self.assertEqual(row['request_subject'], 'subject')
        paths, = (profile for profile in index['profiles'] if profile['profile_revision'] == revision)
        self.assertEqual(paths['manifest_sha256'], binding['manifest_sha256'])
        manifest = self._pinned_json(paths['manifest_path'], binding['manifest_sha256'])
        self.assertEqual(manifest['profile_kind'], 'SEMANTIC_CONFORMANCE')
        self.assertEqual(manifest['profile_revision'], revision)
        raw = (ROOT / paths['profile_path']).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), manifest['profile_sha256'])
        profile = json.loads(raw)
        self.assertEqual((profile['profile_revision'], profile['grants'], paths['grants']),
                         (revision, grant, grant))
        self.assertEqual(binding['read_envelope'], SETTLEMENT_READ_ENVELOPE)
        self.assertEqual(binding['process_local_cut_fields'], ['generation', 'token'])
        return row, manifest

    def _read_settlement_handoff(self, gate, name, path, request, http_status):
        from integration_gate.read_schema import READ_PATHS, parse_read

        query = READ_PATHS[path]
        before = commerce.snapshot(gate.fsm)
        status, result, observation = gate.perform_read(query, parse_read(query, deepcopy(request)))
        self._assert_unchanged({'id': name}, before, commerce.snapshot(gate.fsm))
        self.assertEqual(status, http_status, name)
        self.assertEqual(status, 200)
        self.assertEqual(observation['journalDecision'], 'read_only')
        if 'body' in result:
            self.assertEqual(set(result), {*SETTLEMENT_READ_ENVELOPE, 'query_digest',
                                           'accepted_through', 'body'})
            for key, expected in SETTLEMENT_READ_ENVELOPE.items():
                self.assertEqual(result[key], expected)
            query_bytes = commerce.canonical({'query': query, 'input': request}).encode('utf-8')
            self.assertEqual(result['query_digest'], hashlib.sha256(query_bytes).hexdigest())
            cut = result['accepted_through']
            self.assertEqual(set(cut), {'source', 'generation', 'journal_entries', 'token'})
            self.assertEqual(cut['source'], 'settlement')
            self.assertEqual(cut['journal_entries'], len(before['settlement'][1]))
            self.assertRegex(cut['generation'], r'^[0-9a-f]{32}$')
            self.assertRegex(cut['token'], r'^[0-9a-f]{64}$')
        return result

    def _check_resale_entry_reads(self, gate, observations, comparison):
        from integration_gate.constants import LOCAL_CALL_PATH
        from integration_gate.read_schema import READ_PATHS

        self._enable_inline_reads(gate, resale_only=False)
        self.assertEqual(set(observations), {'resale_presentation', 'venue_credential'})
        responses = {}
        for name, machine, payload_key in (
            ('resale_presentation', 'resale', 'body'),
            ('venue_credential', 'admission', 'result'),
        ):
            with self.subTest(observation=name):
                observed = observations[name]
                self.assertEqual(set(observed), {
                    'request', 'http_status', 'response', 'binding_key', 'binding_ref', 'journal_sha256',
                })
                request = deepcopy(observed['request'])
                binding = observed['binding_key']
                self.assertEqual(binding['method'], 'POST')
                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                status, response, dispatch = self._route_read(gate, binding['method'], binding['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': name}, before, after)
                self.assertEqual(status, 200)
                expected = deepcopy(observed['response'])
                if machine == 'resale':
                    self.assertEqual(request, {'actor': comparison['holder_role'], **comparison})
                    query = READ_PATHS[binding['path']]
                    self.assertEqual((query, binding['query']), ('get_presentation', 'get_presentation'))
                    digest_input = {'query': query, 'input': request}
                    self.assertEqual(dispatch['journalDecision'], 'read_only')
                    cut = response['accepted_through']
                    self.assertEqual(cut['source'], 'resale')
                    for field, length in (('generation', 32), ('token', 64)):
                        self.assertEqual(expected['accepted_through'][field], '<process-local>')
                        self.assertIsNotNone(re.fullmatch(r'[0-9a-f]{%d}' % length, cut[field]), field)
                        expected['accepted_through'][field] = cut[field]
                else:
                    self.assertEqual((binding['path'], binding['query']), (LOCAL_CALL_PATH, 'get_credential'))
                    self.assertEqual(request['actor'], 'gate-a')
                    self.assertEqual(request['action'], 'get_credential')
                    self.assertEqual(request['body'], comparison)
                    digest_input = {'action': request['action'], 'body': request['body']}
                    self.assertEqual(dispatch['journalDecision'], 'inactive')
                    self.assertEqual(response['query'], 'get_credential')
                    cut = response['accepted_through']
                    self.assertEqual(set(cut), {'journal_entries', 'logical_time_ms'})
                self.assertEqual(observed['journal_sha256'], {
                    label: {source: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for source, (_, journal) in state.items()}
                    for label, state in (('before', before), ('after', after))
                })
                self.assertEqual(response['read_schema_version'], '0.1')
                self.assertEqual(response['fixture_mode'], 'REFERENCE_IN_MEMORY')
                self.assertEqual(response['query_digest'], hashlib.sha256(
                    commerce.canonical(digest_input).encode()).hexdigest())
                state, journal = before[machine]
                self.assertEqual(cut['journal_entries'], len(journal))
                self.assertEqual(cut['logical_time_ms'], json.loads(state)['logical_time_ms'])
                self._assert_outcome((status, response), (observed['http_status'], expected))
                projection = response[payload_key]
                self.assertIs(projection['venue_credential_reissued'], False)
                self.assertIs(projection['presentation']['venue_credential_reissued'], False)
                self.assertEqual({field: projection['presentation'][field] for field in comparison}, comparison)
                responses[name] = projection
        return responses

    def test_presentation_after_consume(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_presentation_after_consume_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-presentation-after-consume/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        self.assertEqual(set(sources), {'input', 'outcome', 'binding_index'})
        fixture_dir = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual(sources['input']['path'], f'{fixture_dir}/commerce_entry_resale_order_inputs_v1.json')
        self.assertEqual(sources['outcome']['path'], f'{fixture_dir}/commerce_entry_resale_order_receipts_v1.json')
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        self._read_handoff_source(sources['binding_index'])
        inputs = self._read_handoff_source(sources['input'])['cases'][1]
        outcomes = self._read_handoff_source(sources['outcome'])
        self.assertEqual(outcomes['fixture'], sources['input'])
        outcomes = outcomes['cases'][1]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('entry-consumption-before-resale',) * 3)
        self.assertEqual((len(inputs['steps']), len(outcomes['steps'])), (14, 14))

        pointer = '#/cases/1/steps/'
        checkpoint = 12
        self.assertEqual(fixture['input_ref'], f"{sources['input']['path']}{pointer}{checkpoint}/body")
        self.assertEqual((inputs['steps'][checkpoint]['id'], inputs['steps'][checkpoint]['action']),
                         ('consume', 'admission_consume'))
        refusals = {11: ('list-authorized', 'ADMISSION_LOCKED'), 13: ('list-consumed', 'ALREADY_CONSUMED')}
        observations = fixture['observations']
        self.assertEqual(observations['venue_credential']['request']['operationId'], 'op-after-consume-credential')
        comparison = {'right_id': 'issue-1', 'version': 1, 'holder_role': 'buyer-1'}
        gate = self._dispatch_gate(store=None)
        paired = {}
        for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
            step_id, action = step['id'], step['action']
            self.assertEqual((golden['id'], golden['action']), (step_id, action))
            self.assertEqual(golden['input_ref'], f"{sources['input']['path']}{pointer}{number}/body")
            before = commerce.snapshot(gate.fsm)
            status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                'operationId': 'post-consume-' + step_id, 'actor': step['body'].get('gate_role', 'fixture-actor'),
                'action': action, 'body': step['body'],
            }})
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            if number in refusals:
                refusal = golden['rejection_code']
                self.assertEqual((step_id, refusal), refusals[number])
                self.assertEqual(step['expect_error'], refusal)
                self._assert_outcome((status, payload), (422, {'error': refusal, 'rejected': True}))
                self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
            else:
                self._assert_outcome((status, payload), (200, golden['receipt']))
            if number == checkpoint:
                paired = self._check_resale_entry_reads(gate, observations, comparison)

        resale = paired['resale_presentation']['presentation']
        self.assertIs(resale['matches_current_right'], True)
        self.assertEqual((resale['current_holder_role'], resale['current_version']), ('buyer-1', 1))
        venue = paired['venue_credential']
        self.assertIs(venue['presentation']['fresh'], False)
        self.assertEqual(venue['presentation']['decision'], 'RIGHT_NOT_ACTIVE')
        credential = venue['credential']
        self.assertEqual((credential['phase'], credential['version'], credential['consume_id']),
                         ('CONSUMED', 2, 'consume-1'))

    def test_entry_after_delisting(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_entry_after_delisting_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-entry-after-delisting/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        fixture_dir = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual({label: pin['path'] for label, pin in sources.items()}, {
            'input': f'{fixture_dir}/commerce_entry_resale_order_inputs_v1.json',
            'outcome': f'{fixture_dir}/commerce_entry_resale_order_receipts_v1.json',
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        inputs = self._read_handoff_source(sources['input'])['cases'][0]
        outcomes = self._read_handoff_source(sources['outcome'])
        self.assertEqual(outcomes['fixture'], sources['input'])
        outcomes = outcomes['cases'][0]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('listing-cancel-before-entry',) * 3)
        self.assertEqual((len(inputs['steps']), len(outcomes['steps'])), (15, 15))
        published = self._read_handoff_source(sources['binding_index'])
        openapi, contracts = self._release_replay_read_contracts(published)

        checkpoints = fixture['checkpoints']
        self.assertEqual([row['step_id'] for row in checkpoints],
                         ['authorize-listed', 'cancel-list', 'authorize-after-cancel'])
        refusals = {11: ('authorize-listed', 'LISTING_LOCKED'), 14: ('list-after-authorize', 'ADMISSION_LOCKED')}
        pointer = '#/cases/0/steps/'
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        accepted = {}
        for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
            with self.subTest(step=step['id']):
                step_id, action, body = step['id'], step['action'], step['body']
                input_ref = f"{sources['input']['path']}{pointer}{number}/body"
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']), (step_id, action, input_ref))
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'op-delisting-' + step_id, 'actor': body.get('gate_role', 'fixture-actor'),
                    'action': action, 'body': body,
                }})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                if number in refusals:
                    refusal = golden['rejection_code']
                    self.assertEqual((step_id, refusal), refusals[number])
                    self.assertEqual(step['expect_error'], refusal)
                    self._assert_outcome((status, payload), (422, {'error': refusal, 'rejected': True}))
                    self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                else:
                    self._assert_outcome((status, payload), (200, golden['receipt']))
                    accepted[step_id] = payload
                if number not in (11, 12, 13):
                    continue

                checkpoint = checkpoints[number - 11]
                self.assertEqual((checkpoint['step_id'], checkpoint['input_ref']), (step_id, input_ref))
                listing = accepted['list']['listing']
                summary = {field: listing[field] for field in (
                    'listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase',
                )}
                self._assert_outcome(summary, {
                    'listing_id': 'list-1', 'show_id': 'show-1', 'amount': 10001, 'currency': 'KRW',
                    'expires_ms': 1900000, 'expired': False, 'phase': 'LISTED',
                })
                listed = number == 11
                page = {'entries': [summary] if listed else [], 'next_cursor': None, 'truncated': False}
                if not listed:
                    self.assertEqual(accepted['cancel-list']['listing']['phase'], 'CANCELLED')
                counts = ((3, 2), (4, 2), (4, 3))[number - 11]
                view = self._check_listing_and_credential_reads(
                    gate, checkpoint, published, contracts, openapi, page, counts,
                    credential_prefix='op-delisting-credential-',
                )
                self._assert_outcome(view, golden['diagnostic_snapshot']['views']['presentation'])
                presentation, credential = view['presentation'], view['credential']
                self.assertIs(presentation['fresh'], not listed)
                self.assertEqual(presentation['decision'], 'LISTING_LOCKED' if listed else None)
                authorized = number == 13
                receipt_id = 'authorize-after-cancel' if authorized else 'admission-adopt'
                self._assert_outcome(credential, accepted[receipt_id]['credential'])
                self.assertEqual((credential['phase'], credential['admission_id'], credential['consume_id']),
                                 ('AUTHORIZED', 'admit-after', None) if authorized else ('ELIGIBLE', None, None))

    @contextmanager
    def _lost_resale_reply(self, gate, fixture, case, receipt, receipt_ref, recovery, openapi, queries):
        envelope, identity = fixture['envelope'], fixture['recovery_request']
        body = envelope['body']
        accepted = case['fault_point'] == 'after_dispatch'
        before = commerce.snapshot(gate.fsm)
        through = None
        first_receipt = None

        def drop_reply(request):
            nonlocal first_receipt
            if accepted:
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': request})
                self._assert_outcome((status, payload), (200, receipt))
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                first_receipt = commerce.canonical(payload).encode('utf-8')
            raise TimeoutError('resale reply lost')

        send = Mock(side_effect=drop_reply)
        with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
            with self.assertRaisesRegex(TimeoutError, 'resale reply lost'):
                send(deepcopy(envelope))
            self._assert_outcome(fixture['expected_caller'], {
                'operationId': envelope['operationId'], 'idempotency_key': body['idempotency_key'],
                'attempts': send.call_count, 'outcome': 'UNKNOWN', 'receipt': None,
                'follow_up_calls': send.call_count - 1,
            })
            after = commerce.snapshot(gate.fsm)
            self.assertEqual(dispatch.call_count, int(accepted))
            self._assert_outcome(case['producer_evidence'], {
                'dispatches': dispatch.call_count,
                'hidden_receipt_ref': receipt_ref if first_receipt is not None else None,
                'journal_delta': {name: len(journal) - len(before[name][1])
                                  for name, (_, journal) in after.items()},
                'appended_journal_entries': {'resale': [{
                    key: after['resale'][1][-1][key] for key in ('op', 'subject_id', 'idempotency_key')
                }]} if accepted else {},
            })
            if accepted:
                spec = self.catalogue.fsm['commands'][envelope['action']]
                commerce.check_journal(self, spec, body, before, after, {'resale': 1})
            else:
                self._assert_unchanged(case, before, after)

            observations = case['observations']
            names = {'request-cut', *queries}
            if accepted:
                names.add('recover-first-receipt')
            self.assertEqual(observations.keys(), names)
            request = {**identity, 'request_cut': True}
            point = observations['request-cut']
            if accepted:
                through = self._check_release_replay_read(
                    gate, point, request, {'status': 'CUT_AVAILABLE', 'retry_granted': False},
                    4, recovery, openapi, logical_time_ms=1000000,
                )
                lookup = deepcopy(observations['recover-first-receipt'])
                self.assertEqual(lookup['receipt_ref'], receipt_ref)
                self.assertEqual(lookup['through_from'],
                                 {'step': 'request-cut', 'response_pointer': '/accepted_through'})
                self._assert_outcome(lookup['request'], identity)
                live_request = {**identity, 'through': through}
                lookup['request'] = live_request
                response = lookup['response']
                self.assertEqual(response['query_digest'], '<request-digest>')
                digest_input = {'query': 'get_operation_recovery', 'input': live_request}
                response['query_digest'] = hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest()
                self._assert_outcome(response['body'], {'status': 'ACCEPTED', 'retry_granted': False})
                self.assertEqual(first_receipt, commerce.canonical(receipt).encode('utf-8'))
                response['body']['receipt'] = json.loads(first_receipt)
                echoed_cut = self._check_release_replay_read(
                    gate, lookup, live_request,
                    {'status': 'ACCEPTED', 'retry_granted': False, 'receipt': receipt},
                    4, recovery, openapi, logical_time_ms=1000000,
                )
                self._assert_outcome(echoed_cut, through)
            else:
                key, binding_ref, request_schema, response_schema = recovery
                self.assertEqual(point['binding_key'], key)
                self.assertEqual(point['binding_ref'], binding_ref)
                self._assert_outcome(point['request'], request)
                self.assertTrue(self._matches_schema(request_schema, request, openapi))
                status, response, read = self._route_read(gate, key['method'], key['path'], request)
                self._assert_unchanged({'id': 'request-cut'}, after, commerce.snapshot(gate.fsm))
                self.assertEqual(read['journalDecision'], 'read_only')
                self.assertTrue(self._matches_schema(response_schema, response, openapi))
                self._assert_outcome((status, response), (200, {'status': 'UNKNOWN', 'retry_granted': False}))
                self._assert_outcome((status, response), (point['http_status'], point['response']))

            yield through
            send.assert_called_once_with(envelope)
            self.assertEqual(sum(call.args[2] == envelope['action'] for call in dispatch.call_args_list),
                             int(accepted))

    def test_lost_delisting_receipt(self):
        path = COMMERCE_FIXTURES / 'commerce_lost_delisting_receipt_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-lost-delisting-receipt/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        parent = json.loads(path.with_name('commerce_entry_after_delisting_v1.json').read_bytes())
        sources = fixture['sources']
        self._assert_outcome(sources, parent['sources'])
        inputs, outputs, transport = (
            self._read_handoff_source(sources[name]) for name in ('input', 'outcome', 'binding_index')
        )
        source, golden = inputs['cases'][0], outputs['cases'][0]
        self.assertEqual(outputs['fixture'], sources['input'])
        self.assertEqual((fixture['case_id'], source['id'], golden['id']), ('listing-cancel-before-entry',) * 3)
        steps, outcomes = source['steps'], golden['steps']
        self.assertEqual([step['id'] for step in steps[11:14]],
                         ['authorize-listed', 'cancel-list', 'authorize-after-cancel'])
        self.assertEqual(outcomes[11]['rejection_code'], 'LISTING_LOCKED')
        input_steps = sources['input']['path'] + '#/cases/0/steps'
        self.assertEqual(fixture['input_ref'], outcomes[12]['input_ref'])
        self.assertEqual(fixture['input_ref'], f'{input_steps}/12/body')
        envelope = fixture['envelope']
        self._assert_outcome(envelope, {
            'operationId': 'op-delisting-cancel-list', 'actor': 'fixture-actor',
            'action': 'resale_cancel_listing', 'body': steps[12]['body'],
        })
        body = envelope['body']
        self.assertEqual((body['idempotency_key'], body['listing_id'], body['seller_role']),
                         ('cancel-list', 'list-1', 'buyer-1'))
        identity = fixture['recovery_request']
        self._assert_outcome(identity, {
            'actor': envelope['actor'], 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'listing_id', 'id': body['listing_id']},
        })
        receipt = outcomes[12]['receipt']
        receipt_ref = sources['outcome']['path'] + '#/cases/0/steps/12/receipt'
        openapi, contracts = self._release_replay_read_contracts(
            transport, ((15, 'get_operation_recovery'), (10, 'list_open_listings')),
        )
        recovery = contracts['get_operation_recovery']

        for case, fault in zip(fixture['cases'], ('before_dispatch', 'after_dispatch'), strict=True):
            with self.subTest(fault_point=fault):
                accepted = fault == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']), ('loss-' + fault.replace('_', '-'), fault))
                self.assertEqual(case['caller_observation_ref'], path.relative_to(ROOT).as_posix() + '#/expected_caller')
                gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
                for i, (step, outcome) in enumerate(zip(steps[:12], outcomes[:12], strict=True)):
                    step_id, action, step_body = step['id'], step['action'], step['body']
                    self.assertEqual((outcome['id'], outcome['action'], outcome['input_ref']),
                                     (step_id, action, f'{input_steps}/{i}/body'))
                    refusal = step.get('expect_error')
                    self.assertEqual(outcome.get('rejection_code'), refusal)
                    before = commerce.snapshot(gate.fsm)
                    status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                        'operationId': 'op-delisting-' + step_id, 'actor': step_body.get('gate_role', 'fixture-actor'),
                        'action': action, 'body': step_body,
                    }})
                    self.assertEqual(dispatch['journalDecision'], 'inactive')
                    if refusal:
                        self._assert_outcome((status, payload), (422, {'error': refusal, 'rejected': True}))
                        self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                    else:
                        self._assert_outcome((status, payload), (200, outcome['receipt']))

                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                self.assertEqual((len(before['resale'][1]), len(before['admission'][1])), (3, 2))
                observations = case['observations']
                with self._lost_resale_reply(gate, fixture, case, receipt, receipt_ref, recovery, openapi,
                                             ('list_open_listings', 'get_credential')):
                    checkpoint = parent['checkpoints'][int(accepted)]
                    market_and_venue = {name: observations[name] for name in ('list_open_listings', 'get_credential')}
                    self._assert_outcome(market_and_venue, checkpoint['observations'])
                    listing = outcomes[8]['receipt']['listing']
                    summary = {key: listing[key] for key in (
                        'listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase',
                    )}
                    self.assertEqual((summary['listing_id'], summary['phase']), ('list-1', 'LISTED'))
                    page = {'entries': [] if accepted else [summary], 'next_cursor': None, 'truncated': False}
                    view = self._check_listing_and_credential_reads(
                        gate, {'step_id': steps[11 + accepted]['id'], 'observations': market_and_venue},
                        transport, contracts, openapi, page, (3 + accepted, 2),
                        credential_prefix='op-delisting-credential-',
                    )
                    self._assert_outcome(view, outcomes[11 + accepted]['diagnostic_snapshot']['views']['presentation'])
                    self.assertIs(view['presentation']['fresh'], accepted)
                    self.assertEqual(view['presentation']['decision'], None if accepted else 'LISTING_LOCKED')
                    credential = view['credential']
                    self._assert_outcome(credential, outcomes[10]['receipt']['credential'])
                    self.assertEqual((credential['phase'], credential['admission_id'], credential['consume_id']),
                                     ('ELIGIBLE', None, None))

    def test_buyer_hold_recovery(self):
        path = COMMERCE_FIXTURES / 'commerce_buyer_hold_recovery_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-buyer-hold-recovery/1')
        self.assertEqual(fixture['case_id'], 'buyer-hold-recovery')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        base = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        parent_path = f'{base}/commerce_competing_resale_buyer_v1.json'
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'competing_buyer': parent_path, 'binding_index': COMMERCE_READ_TRANSPORT,
            'input': f'{base}/commerce_resale_buyer_release_inputs_v1.json',
            'outcome': f'{base}/commerce_resale_buyer_release_receipts_v1.json',
        })
        parent, inputs, outputs, transport = (
            self._read_handoff_source(sources[name])
            for name in ('competing_buyer', 'input', 'outcome', 'binding_index')
        )
        self._assert_outcome(sources, {**parent['sources'], 'competing_buyer': sources['competing_buyer']})
        self.assertEqual(outputs['fixture'], sources['input'])
        steps, outcomes = inputs['cases'][0]['steps'], outputs['cases'][0]['steps']
        prefix = sources['input']['path'] + '#/cases/0/steps'
        refused, hold = parent['steps'][:2]
        self.assertEqual(fixture['input_ref'], parent_path + '#/steps/1/envelope')
        self._assert_outcome(fixture['envelope'], hold['envelope'])
        self._assert_outcome(fixture['recovery_request'], {
            'actor': 'buyer-2', 'operation_id': hold['envelope']['operationId'],
            'subject': {'action': 'resale_hold_buy', 'field': 'hold_id', 'id': 'hold-1'},
        })
        receipt_ref = parent_path + '#/steps/1/receipt'
        openapi, contracts = self._release_replay_read_contracts(transport, (
            (15, 'get_operation_recovery'), (11, 'get_listing'), (10, 'list_open_listings'), (12, 'get_right'),
        ))
        requests = {
            'get_listing': {'actor': 'buyer-1', 'listing_id': 'list-1'},
            'list_open_listings': {'actor': 'viewer'},
            'get_right': {'actor': 'buyer-1', 'right_id': 'issue-1'},
        }
        listed = outcomes[8]['receipt']
        summary = {key: listed['listing'][key] for key in (
            'listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase',
        )}
        for case, fault in zip(fixture['cases'], ('before_dispatch', 'after_dispatch'), strict=True):
            with self.subTest(fault_point=fault):
                accepted = fault == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']), ('loss-' + fault.replace('_', '-'), fault))
                self.assertEqual(case['caller_observation_ref'], path.relative_to(ROOT).as_posix() + '#/expected_caller')
                gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
                for i in range(9):
                    self._dispatch_issuance_history_step(gate, steps[i], outcomes[i], f'{prefix}/{i}/body')
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': refused['envelope']})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self._assert_outcome((status, payload), (422, {'error': 'RECIPIENT_MISMATCH', 'rejected': True}))
                self._assert_outcome(payload, refused['rejection'])
                self._assert_unchanged(refused, before, commerce.snapshot(gate.fsm))
                self.assertEqual((len(before['resale'][1]), len(before['admission'][1])), (3, 0))

                with self._lost_resale_reply(gate, fixture, case, hold['receipt'], receipt_ref,
                                             contracts['get_operation_recovery'], openapi, requests) as cut:
                    checkpoint = parent['checkpoints'][int(accepted)]['observations']
                    page = {'entries': [] if accepted else [summary], 'next_cursor': None, 'truncated': False}
                    for query, request in requests.items():
                        point = case['observations'][query]
                        if query != 'list_open_listings':
                            self._assert_outcome(point, checkpoint[query])
                        expected = page if query == 'list_open_listings' else checkpoint[query]['response']['body']
                        observed = self._check_release_replay_read(
                            gate, point, request, expected, 3 + accepted, contracts[query], openapi,
                            logical_time_ms=1000000,
                        )
                        if cut is not None:
                            self._assert_outcome(observed, cut)
                        cut = observed
                    listing = checkpoint['get_listing']['response']['body']
                    right = checkpoint['get_right']['response']['body']
                    phase = 'BUY_HELD' if accepted else 'LISTED'
                    self.assertEqual((listing['phase'], right['ticket']['sale_phase']), (phase, phase))
                    self.assertEqual((listing['buyer_role'], listing['hold_id']),
                                     ('buyer-2', 'hold-1') if accepted else (None, None))
                    self._assert_outcome(right['right'], listed['right'])
                    self.assertEqual((right['right']['holder_role'], right['right']['version']), ('buyer-1', 1))
                    self._assert_outcome([listing['payment_ref'], listing['transfer_id'], right['right']['admission_id'],
                                          listing['ownership_transferred'], listing['funds_executed']],
                                         [None, None, None, False, False])

    def test_relisted_ticket_reads(self):
        path = COMMERCE_FIXTURES / 'commerce_relisted_ticket_reads_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-relisted-ticket-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        base = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual({key: pin['path'] for key, pin in sources.items()}, {
            'input': f'{base}/commerce_entry_resale_order_inputs_v1.json',
            'outcome': f'{base}/commerce_entry_resale_order_receipts_v1.json',
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        inputs = self._read_handoff_source(sources['input'])['cases'][0]
        output = self._read_handoff_source(sources['outcome'])
        self.assertEqual(output['fixture'], sources['input'])
        outcomes = output['cases'][0]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('listing-cancel-before-entry',) * 3)
        self.assertEqual((len(inputs['steps']), len(outcomes['steps'])), (15, 15))
        input_ref = sources['input']['path'] + '#/cases/0/steps'
        outcome_ref = sources['outcome']['path'] + '#/cases/0/steps'
        self.assertEqual(fixture['source_prefix'], {
            'input_steps_ref': input_ref, 'outcome_steps_ref': outcome_ref, 'through_step': 12,
        })

        published = self._read_handoff_source(sources['binding_index'])
        openapi, contracts = self._release_replay_read_contracts(published)
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        accepted = {}
        for number, (step, golden) in enumerate(zip(inputs['steps'][:13], outcomes['steps'][:13], strict=True)):
            step_id, action, body = step['id'], step['action'], step['body']
            with self.subTest(step=step_id):
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']),
                                 (step_id, action, f'{input_ref}/{number}/body'))
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'op-relisted-prefix-' + step_id, 'actor': body.get('gate_role', 'fixture-actor'),
                    'action': action, 'body': body,
                }})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                if number == 11:
                    self.assertEqual((step_id, step['expect_error'], golden['rejection_code']),
                                     ('authorize-listed', 'LISTING_LOCKED', 'LISTING_LOCKED'))
                    self._assert_outcome((status, payload), (422, {'error': 'LISTING_LOCKED', 'rejected': True}))
                    self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                else:
                    self._assert_outcome((status, payload), (200, golden['receipt']))
                    accepted[step_id] = payload

        fixture_ref = path.relative_to(ROOT).as_posix() + '#/relist_write'
        write_refs = {label: f'{outcome_ref}/{number}/receipt' for label, number in (
            ('payment_receipt', 4), ('issuance_receipt', 5), ('cancellation_receipt', 12),
        )}
        cancelled, relisted = fixture['checkpoints']
        self.assertEqual((cancelled['step_id'], cancelled['input_ref'], cancelled['write_outcome_refs']),
                         ('cancel-list', f'{input_ref}/12/body', write_refs))
        self.assertEqual((relisted['step_id'], relisted['input_ref'], relisted['write_outcome_refs']),
                         ('relist', f'{fixture_ref}/envelope/body',
                          {**write_refs, 'relist_receipt': f'{fixture_ref}/receipt'}))
        relist = fixture['relist_write']
        envelope = relist['envelope']
        action = 'resale_list_resale'
        self._assert_outcome(envelope, {
            'operationId': 'op-relisted-write', 'actor': 'buyer-1', 'action': action,
            'body': {**inputs['steps'][8]['body'], 'listing_id': 'list-2', 'idempotency_key': 'relist'},
        })
        for checkpoint in (cancelled, relisted):
            with self.subTest(checkpoint=checkpoint['step_id']):
                active = checkpoint is relisted
                listings = [accepted['cancel-list']['listing']]
                if active:
                    before = commerce.snapshot(gate.fsm)
                    status, receipt, dispatch = self._parse_and_dispatch(gate, relist)
                    self.assertEqual((status, relist['http_status'], dispatch['journalDecision']), (200, 200, 'inactive'))
                    self._assert_outcome(receipt, relist['receipt'])
                    spec = self.catalogue.fsm['commands'][action]
                    commerce.check_journal(self, spec, envelope['body'], before, commerce.snapshot(gate.fsm), {'resale': 1})
                    listings.append(receipt['listing'])
                self._check_relisted_ticket_checkpoint(gate, checkpoint, published, contracts, openapi,
                                                       accepted, listings)

    def _check_relisted_ticket_checkpoint(self, gate, checkpoint, published, contracts, openapi, accepted, listings):
        active_listing = 'list-2' if checkpoint['step_id'] == 'relist' else None
        self.assertEqual([(row['listing_id'], row['phase'], row['attached']) for row in listings],
                         [('list-1', 'CANCELLED', False)] + ([('list-2', 'LISTED', True)] if active_listing else []))
        fields = ('listing_id', 'show_id', 'amount', 'currency', 'expires_ms', 'expired', 'phase')
        page = {'entries': [{field: row[field] for field in fields} for row in listings if row['attached']],
                'next_cursor': None, 'truncated': False}
        view = self._check_listing_and_credential_reads(
            gate, checkpoint, published, contracts, openapi, page, (5 if active_listing else 4, 2),
            credential_prefix='op-relisted-credential-', listings=listings,
        )
        reservation = gate.fsm.machines['reservation'].view('reserve-1')
        payment = accepted['payment']['reservation']
        issuance = accepted['issue']['evidence']
        for record in (payment, reservation):
            self.assertEqual((record['order_id'], record['reservation_id'], record['payment_ref']),
                             ('order-1', 'reserve-1', payment['payment_ref']))
        self.assertEqual((reservation['phase'], reservation['issuance_id'], issuance['payment_ref']),
                         ('ISSUED', 'issue-1', payment['payment_ref']))
        self.assertEqual((reservation['admission_id'], reservation['consume_id']), (None, None))
        right = gate.fsm.machines['resale'].view_right('issue-1')['right']
        credential, presentation = view['credential'], view['presentation']
        for record in (issuance, reservation['right'], right, credential, presentation):
            self.assertEqual((record['right_id'], record['holder_role'], record['version']),
                             ('issue-1', 'buyer-1', 1))
        self.assertEqual((right['listing_id'], right['last_payment'], right['admission_id']),
                         (active_listing, payment['payment_ref'], None))
        self._assert_outcome(credential, accepted['admission-adopt']['credential'])
        self.assertEqual((credential['phase'], credential['admission_id'], credential['consume_id']),
                         ('ELIGIBLE', None, None))
        self.assertIs(presentation['fresh'], active_listing is None)
        self.assertEqual(presentation['decision'], 'LISTING_LOCKED' if active_listing else None)
        admission_journal = commerce.snapshot(gate.fsm)['admission'][1]
        self.assertEqual([entry['op'] for entry in admission_journal], ['set_clock', 'adopt_issued'])

    def _check_listing_and_credential_reads(self, gate, checkpoint, published, contracts, openapi, page, counts,
                                            *, credential_prefix, listings=()):
        from integration_gate.constants import LOCAL_CALL_PATH

        comparison = {'right_id': 'issue-1', 'version': 1, 'holder_role': 'buyer-1'}
        local_key = {
            'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256,
            'method': 'POST', 'path': LOCAL_CALL_PATH, 'query': 'get_credential',
        }
        local_request = {
            'operationId': credential_prefix + checkpoint['step_id'],
            'actor': 'gate-a', 'action': 'get_credential', 'body': comparison,
        }
        observations = checkpoint['observations']
        resale_reads = [('list_open_listings', 'list_open_listings', 10, {'actor': 'viewer'}, page)]
        resale_reads.extend(
            (f"listing-{listing['listing_id']}", 'get_listing', 11,
             {'actor': 'buyer-1', 'listing_id': listing['listing_id']}, listing)
            for listing in listings
        )
        reads = [
            (name, contracts[query][0], position, request, 'resale', counts[0], 'read_only', body)
            for name, query, position, request, body in resale_reads
        ]
        reads.append(('get_credential', local_key, 6, local_request, 'admission', counts[1], 'inactive', None))
        self.assertEqual(set(observations), {row[0] for row in reads})
        responses = {}
        for name, key, position, request, machine, count, decision, expected_body in reads:
            query = key['query']
            with self.subTest(read=name):
                observation = observations[name]
                self.assertEqual(observation['binding_key'], key)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                matches = [i for i, row in enumerate(published['bindings'])
                           if all(row[field] == value for field, value in key.items())]
                self.assertEqual(matches, [position])
                binding = published['bindings'][position]
                self._assert_outcome(observation['request'], request)

                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': name}, before, after)
                self.assertEqual(observation['journal_sha256'], {
                    label: {source: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for source, (_, journal) in state.items()}
                    for label, state in (('before', before), ('after', after))
                })
                self.assertEqual((status, observation['http_status']), (200, 200))
                self.assertEqual(dispatch['journalDecision'], decision)
                self.assertEqual(set(response), set(binding['response_envelope'][0]['keys']))
                self.assertEqual((response['read_schema_version'], response['fixture_mode']),
                                 ('0.1', 'REFERENCE_IN_MEMORY'))
                cut = response['accepted_through']
                state, journal = before[machine]
                self.assertEqual((cut['journal_entries'], len(journal)), (count, count))
                self.assertEqual((cut['logical_time_ms'], json.loads(state)['logical_time_ms']), (1000000, 1000000))
                if machine == 'resale':
                    _, _, request_schema, response_schema = contracts[query]
                    self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
                    self.assertTrue(self._matches_schema(response_schema, response, openapi), response)
                    self._assert_outcome(response['body'], expected_body)
                    self.assertEqual(cut['source'], 'resale')
                    self.assertTrue(gate.resale_reads._covers(cut, cut))
                    cut.update(generation='<process-local>', token='<process-local>')
                    digest_input = {'query': query, 'input': request}
                else:
                    self.assertEqual(response['query'], query)
                    self.assertEqual(set(cut), {'journal_entries', 'logical_time_ms'})
                    digest_input = {'action': query, 'body': comparison}
                self.assertEqual(response['query_digest'],
                                 hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
                self._assert_outcome(response, observation['response'])
                responses[name] = response
        return responses['get_credential']['result']

    def test_closed_resale_ticket(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_closed_resale_ticket_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-closed-resale-ticket/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        base = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'input': f'{base}/commerce_temporal_inputs_v1.json',
            'outcome': f'{base}/commerce_temporal_receipts_v1.json',
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        inputs = self._read_handoff_source(sources['input'])['cases'][1]
        output = self._read_handoff_source(sources['outcome'])
        self.assertEqual(output['fixture'], sources['input'])
        outcomes = output['cases'][1]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('transfer-stale-presentations',) * 3)
        self.assertEqual((len(inputs['steps']), len(outcomes['steps'])), (15, 15))
        input_steps = sources['input']['path'] + '#/cases/1/steps'
        self.assertEqual(fixture['source_prefix'], {
            'input_steps_ref': input_steps, 'outcome_steps_ref': sources['outcome']['path'] + '#/cases/1/steps',
            'through_step': 12,
        })

        published = self._read_handoff_source(sources['binding_index'])
        openapi, contracts = self._release_replay_read_contracts(published, ((11, 'get_listing'), (12, 'get_right')))
        profile, = (row for row in published['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))
        manifest = self._pinned_json(profile['manifest_path'], READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual(manifest['profile_revision'], 'read-model-reference-1')
        local_key = {
            'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256,
            'method': 'POST', 'path': LOCAL_CALL_PATH, 'query': 'get_credential',
        }
        self.assertEqual([i for i, row in enumerate(published['bindings'])
                          if all(row[field] == value for field, value in local_key.items())], [6])
        local_binding = published['bindings'][6]
        self.assertEqual((local_binding['grants'], local_binding['request_subject']), ('none', 'body.right_id'))
        contract_pin = manifest['contract']['contract_only']
        local_contract = self._read_handoff_source(contract_pin)
        path, pointer = local_binding['request_schema_ref'].split('#')
        self.assertEqual(path, contract_pin['path'])
        credential_schema = self._pointer_value(local_contract, pointer)

        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        accepted = {}
        for number, (step, golden) in enumerate(zip(inputs['steps'][:13], outcomes['steps'][:13], strict=True)):
            step_id, action, body = step['id'], step['action'], step['body']
            with self.subTest(step=step_id):
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']),
                                 (step_id, action, f'{input_steps}/{number}/body'))
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'op-closed-resale-prefix-' + step_id, 'actor': body.get('gate_role', 'fixture-actor'),
                    'action': action, 'body': body,
                }})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self._assert_outcome((status, payload), (200, golden['receipt']))
                accepted[step_id] = payload

        adopted, closed = fixture['checkpoints']
        self.assertEqual((adopted['step_id'], closed['step_id']), ('admission-adopt', 'close'))
        close_write = fixture['close_write']
        action = 'resale_close'
        body = {'listing_id': 'list-1', 'idempotency_key': 'close-list-1'}
        self._assert_outcome(close_write['envelope'], {
            'operationId': 'op-closed-resale-ticket', 'actor': 'fixture-actor', 'action': action, 'body': body,
        })
        transfer = accepted['transfer']
        previous_venue = None
        for checkpoint, phase, terminal, count in ((adopted, 'TRANSFERRED', False, 5), (closed, 'CLOSED', True, 6)):
            with self.subTest(checkpoint=checkpoint['step_id']):
                listing = transfer['listing']
                if terminal:
                    before = commerce.snapshot(gate.fsm)
                    status, receipt, dispatch = self._parse_and_dispatch(gate, close_write)
                    self.assertEqual(dispatch['journalDecision'], 'inactive')
                    self.assertEqual(close_write['http_status'], 200)
                    self._assert_outcome((status, receipt), (200, close_write['receipt']))
                    self.assertEqual(receipt['applied'], 'close')
                    self.assertIs(receipt['duplicate'], False)
                    commerce.check_journal(self, self.catalogue.fsm['commands'][action], body, before,
                                           commerce.snapshot(gate.fsm), {'resale': 1})
                    listing = receipt['listing']
                reads = self._check_closed_resale_ticket_reads(
                    gate, checkpoint, count, openapi, contracts, local_key, local_binding, local_contract,
                    credential_schema,
                )
                listing_view = reads['get_listing']['body']
                self._assert_outcome(listing_view, listing)
                self.assertEqual((listing_view['listing_id'], listing_view['phase'], listing_view['transfer_id']),
                                 ('list-1', phase, transfer['evidence']['transfer_id']))
                self.assertEqual(listing_view['transfer_id'], 'transfer-1')
                self.assertIs(listing_view['terminal'], terminal)
                right = reads['get_right']['body']['right']
                self._assert_outcome(right, transfer['right'])
                self.assertEqual((right['right_id'], right['holder_role'], right['version'], right['state']),
                                 ('issue-1', 'buyer-2', 2, 'ACTIVE'))
                venue = reads['get_credential']['result']
                credential, presentation = venue['credential'], venue['presentation']
                self._assert_outcome(credential, accepted['admission-adopt']['credential'])
                self.assertEqual((credential['right_id'], credential['holder_role'], credential['issued_version']),
                                 ('issue-1', 'buyer-1', 1))
                self.assertIs(credential['venue_credential_reissued'], False)
                self.assertEqual((presentation['right_id'], presentation['holder_role'], presentation['version']),
                                 ('issue-1', 'buyer-2', 2))
                self.assertIs(presentation['fresh'], False)
                self.assertEqual(presentation['decision'], 'STALE_VERSION')
                if terminal:
                    self._assert_outcome(venue, previous_venue)
                previous_venue = venue

    def _check_closed_resale_ticket_reads(self, gate, checkpoint, count, openapi, contracts, local_key,
                                          local_binding, local_contract, credential_schema):
        comparison = {'right_id': 'issue-1', 'version': 2, 'holder_role': 'buyer-2'}
        requests = {
            'get_listing': {'actor': 'buyer-2', 'listing_id': 'list-1'},
            'get_right': {'actor': 'buyer-2', 'right_id': 'issue-1'},
            'get_credential': {
                'operationId': 'op-closed-resale-credential-' + checkpoint['step_id'],
                'actor': 'gate-a', 'action': 'get_credential', 'body': comparison,
            },
        }
        observations = checkpoint['observations']
        self.assertEqual(observations.keys(), requests.keys())
        reads = {}
        for query, request in requests.items():
            with self.subTest(read=query):
                local = query == 'get_credential'
                if local:
                    key, binding_ref = local_key, f'{COMMERCE_READ_TRANSPORT}#/bindings/6'
                    self.assertTrue(self._matches_schema(credential_schema, comparison, local_contract))
                    digest_input = {'action': query, 'body': comparison}
                    source, entries, decision = 'admission', 2, 'inactive'
                else:
                    key, binding_ref, request_schema, response_schema = contracts[query]
                    self.assertTrue(self._matches_schema(request_schema, request, openapi))
                    digest_input = {'query': query, 'input': request}
                    source, entries, decision = 'resale', count, 'read_only'
                observation = observations[query]
                self.assertEqual((observation['binding_key'], observation['binding_ref']), (key, binding_ref))
                self._assert_outcome(observation['request'], request)
                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': query}, before, after)
                self.assertEqual(observation['journal_sha256'], {
                    label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for name, (_, journal) in snapshot.items()}
                    for label, snapshot in (('before', before), ('after', after))
                })
                self.assertEqual((status, observation['http_status'], dispatch['journalDecision']),
                                 (200, 200, decision))
                self.assertEqual((response['read_schema_version'], response['fixture_mode']),
                                 ('0.1', 'REFERENCE_IN_MEMORY'))
                self.assertEqual(response['query_digest'],
                                 hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
                cut = response['accepted_through']
                state, journal = before[source]
                self.assertEqual((cut['journal_entries'], len(journal)), (entries, entries))
                self.assertEqual((cut['logical_time_ms'], json.loads(state)['logical_time_ms']), (1000000, 1000000))
                if local:
                    self.assertEqual(set(response), set(local_binding['response_envelope'][0]['keys']))
                    self.assertEqual(response['query'], query)
                else:
                    self.assertTrue(self._matches_schema(response_schema, response, openapi))
                    self.assertEqual(cut, gate.resale_reads._watermark('resale'))
                    cut.update(generation='<process-local>', token='<process-local>')
                self._assert_outcome(response, observation['response'])
                reads[query] = response
        return reads

    def test_resale_entry_evidence(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_resale_entry_evidence_v1.json').read_bytes())
        self.assertEqual(set(fixture), {
            'record_schema_version', 'normative', 'consumer', 'case_id', 'sources', 'checkpoint',
            'source_evidence', 'observations', 'consumption',
        })
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-resale-entry-evidence/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        input_pin = fixture['sources']['input']
        output_pin = fixture['sources']['outcome']
        fixture_dir = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual(input_pin['path'], f'{fixture_dir}/commerce_temporal_inputs_v1.json')
        self.assertEqual(output_pin['path'], f'{fixture_dir}/commerce_temporal_receipts_v1.json')
        inputs = self._read_handoff_source(input_pin)['cases'][1]
        outputs = self._read_handoff_source(output_pin)
        self.assertEqual(outputs['fixture'], input_pin)
        outcomes = outputs['cases'][1]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('transfer-stale-presentations',) * 3)
        self.assertEqual(len(inputs['steps']), 15)
        self.assertEqual(len(outcomes['steps']), 15)
        checkpoint = 12
        source_records = {
            4: ('payment', 'reservation_observe_payment'),
            5: ('issue', 'reservation_issue'),
            9: ('resale-payment', 'resale_observe_resale_payment'),
            10: ('transfer', 'resale_accept_resale'),
            checkpoint: ('admission-adopt', 'admission_adopt_issued'),
            13: ('authorize-old', 'admission_authorize_admission'),
            14: ('authorize-transferred', 'admission_authorize_admission'),
        }
        pointer = '#/cases/1/steps/'
        self.assertEqual(fixture['checkpoint'], input_pin['path'] + pointer + str(checkpoint))
        gate = self._dispatch_gate(store=None)
        evidence = []
        observed_refusals = {}
        comparison = {'right_id': 'issue-1', 'version': 2, 'holder_role': 'buyer-2'}
        for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'])):
            with self.subTest(step=step['id']):
                step_id, action = step['id'], step['action']
                self.assertEqual((golden['id'], golden['action']), (step_id, action))
                input_ref = f"{input_pin['path']}{pointer}{number}/body"
                self.assertEqual(golden['input_ref'], input_ref)
                kind = 'receipt' if number <= checkpoint else 'rejection_code'
                if number in source_records:
                    self.assertEqual(source_records[number], (step_id, action))
                    evidence.append({
                        'step_id': step_id, 'action': action, 'input_ref': input_ref,
                        'outcome_ref': f"{output_pin['path']}{pointer}{number}/{kind}",
                    })
                before = commerce.snapshot(gate.fsm)
                status, payload, observation = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'resale-entry-' + step_id, 'actor': step['body'].get('gate_role', 'fixture-actor'),
                    'action': action, 'body': step['body'],
                }})
                self.assertEqual(observation['journalDecision'], 'inactive')
                if kind == 'receipt':
                    self._assert_outcome((status, payload), (200, golden['receipt']))
                else:
                    self.assertEqual(step['expect_error'], golden['rejection_code'])
                    self._assert_outcome((status, payload), (422, {'error': golden['rejection_code'], 'rejected': True}))
                    self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                    observed_refusals[step_id] = status, payload
                if number == checkpoint:
                    paired = self._check_resale_entry_reads(gate, fixture['observations'], comparison)

        self.assertEqual(fixture['source_evidence'], evidence)
        resale = paired['resale_presentation']['presentation']
        self.assertIs(resale['matches_current_right'], True)
        self.assertEqual((resale['current_holder_role'], resale['current_version']), ('buyer-2', 2))
        venue = paired['venue_credential']
        self.assertIs(venue['presentation']['fresh'], False)
        self.assertEqual(venue['presentation']['decision'], 'STALE_VERSION')
        credential = venue['credential']
        self.assertEqual((credential['right_id'], credential['holder_role'], credential['issued_version']),
                         ('issue-1', 'buyer-1', 1))
        self.assertIs(credential['venue_credential_reissued'], False)
        transferred = inputs['steps'][14]['body']
        self.assertEqual({field: transferred[field] for field in comparison}, comparison)
        actual = observed_refusals['authorize-transferred']
        self._assert_outcome(actual, (422, {'error': 'STALE_VERSION', 'rejected': True}))

        final = commerce.snapshot(gate.fsm)
        reservation = gate.fsm.machines['reservation'].view(credential['reservation_id'])
        self.assertEqual(reservation['issuance_id'], 'issue-1')
        consumption = {
            'accepted_entries': {name: sum(entry['op'] == 'consume' for entry in final[name][1])
                                 for name in ('admission', 'reservation')},
            'consume_ids': {'credential': credential['consume_id'], 'reservation': reservation['consume_id']},
        }
        self.assertEqual(fixture['consumption'], consumption)
        self.assertEqual(consumption, {
            'accepted_entries': {'admission': 0, 'reservation': 0},
            'consume_ids': {'credential': None, 'reservation': None},
        })

        projection = deepcopy(resale)
        predicted = (200, {'admitted': projection['matches_current_right']})
        with self.assertRaisesRegex(AssertionError, 'Commerce dispatch outcome differs'):
            self._assert_outcome(actual, predicted)

    def test_admission_read_after_loss(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_admission_read_after_loss_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-admission-read-after-loss/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        source_pin = fixture['source_write']
        source_path = fixture_path.with_name('commerce_admission_lost_reply_v1.json').relative_to(ROOT).as_posix()
        self.assertEqual(source_pin['path'], source_path)
        source = self._read_handoff_source(source_pin)
        self.assertEqual(source['record_schema_version'], 'kix-commerce-admission-lost-reply/1')
        vector_id = 'booking-admission/consume-B'
        self.assertEqual(source['source_vector'], {
            'path': commerce.VECTORS, 'id': vector_id,
            'sha256': hashlib.sha256((ROOT / commerce.VECTORS).read_bytes()).hexdigest(),
        })
        target = self.targets[vector_id]
        envelope = target['envelope']
        self.assertEqual(envelope['operationId'], 'op-booking-admission-consume-B')
        self.assertEqual(envelope['body']['idempotency_key'], 'key-consume-B')
        self.assertEqual(target['expected']['receipt_ref'], f'{commerce.RECEIPTS}#/steps/29/receipt')
        self.assertEqual((len(target['setup']), target['setup'][-1]), (9, 'booking-admission/authorize-B'))

        for index, (branch, history, fault_point) in enumerate(zip(
            fixture['cases'], source['cases'], ('before_dispatch', 'after_dispatch'), strict=True,
        )):
            with self.subTest(case=branch['id']):
                self.assertEqual(branch['fault_point'], fault_point)
                self.assertEqual(branch['id'], 'loss-' + fault_point.replace('_', '-'))
                self.assertEqual((history['id'], history['fault_point']), (branch['id'], fault_point))
                self.assertEqual(branch['caller_observation_ref'], source_path + '#/expected_caller')
                self.assertEqual(branch['producer_evidence_ref'], f'{source_path}#/cases/{index}/producer_evidence')
                gate, _ = self._replay_setup(target)
                evidence = history['producer_evidence']
                caller = self._replay_admission_loss(gate, target, fault_point, evidence)
                self.assertEqual(caller, source['expected_caller'])
                self._check_admission_loss_reads(gate, envelope, branch, evidence['admission'])

    def _replay_admission_loss(self, gate, target, fault_point, evidence):
        envelope = target['envelope']
        before = commerce.snapshot(gate.fsm)

        def drop_reply(request):
            if fault_point == 'after_dispatch':
                # Checks the complete receipt at the pinned journey step before withholding it.
                self._check_dispatch(gate, {**target, 'envelope': request})
            raise TimeoutError('admission consume reply lost')

        transport = Mock(side_effect=drop_reply)
        with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
            with self.assertRaisesRegex(TimeoutError, 'admission consume reply lost'):
                transport(deepcopy(envelope))
            self.assertEqual(dispatch.call_count, evidence['dispatches'])
        transport.assert_called_once_with(envelope)
        after = commerce.snapshot(gate.fsm)
        if fault_point == 'before_dispatch':
            self._assert_unchanged(target, before, after)
        for name, (_, journal) in after.items():
            prior = before[name][1]
            self.assertEqual(journal[:len(prior)], prior, name)
            appended = journal[len(prior):]
            self.assertEqual(len(appended), evidence['journal_delta'][name], name)
            self.assertEqual([
                {key: entry[key] for key in ('op', 'subject_id', 'idempotency_key')}
                for entry in appended
            ], evidence['appended_journal_entries'].get(name, []), name)

        sent = transport.call_args.args[0]
        return {
            'operationId': sent['operationId'], 'idempotency_key': sent['body']['idempotency_key'],
            'attempts': transport.call_count, 'outcome': 'UNKNOWN', 'receipt': None,
            'follow_up_calls': transport.call_count - 1,
        }

    def _check_admission_loss_reads(self, gate, envelope, branch, admission_evidence):
        from integration_gate.constants import LOCAL_CALL_PATH
        from integration_gate.read_schema import READ_PATHS, parse_read
        from integration_gate.schema import parse_envelope

        observations = branch['observations']
        self.assertEqual(set(observations), {'get_admission', 'get_operation_recovery'})
        point = observations['get_admission']
        recovery = observations['get_operation_recovery']
        point_request = {
            'operationId': 'op-get-admission-B-' + branch['id'], 'actor': 'gate-1',
            'action': 'get_admission', 'body': {'right_id': 'issue-B'},
        }
        self.assertEqual(point['request'], point_request)
        self.assertEqual(recovery['request'], {
            'actor': 'commerce-journey-fixture', 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'consume_id', 'id': 'consume-B'},
            'request_cut': True,
        })
        self.assertEqual((point['binding_key']['path'], point['binding_key']['query']),
                         (LOCAL_CALL_PATH, 'get_admission'))
        recovery_query = READ_PATHS[recovery['binding_key']['path']]
        self.assertEqual(recovery_query, recovery['binding_key']['query'])
        self.assertEqual(recovery_query, 'get_operation_recovery')

        with patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call:
            before = commerce.snapshot(gate.fsm)
            point_args = parse_envelope(deepcopy(point['request']), self.catalogue.commands)
            point_status, point_response, point_dispatch = gate.perform(*point_args)
            after_point = commerce.snapshot(gate.fsm)
            self._assert_unchanged({'id': 'get_admission'}, before, after_point)

            recovery_args = parse_read(recovery_query, deepcopy(recovery['request']))
            recovery_status, recovery_response, recovery_dispatch = gate.perform_read(recovery_query, recovery_args)
            after_recovery = commerce.snapshot(gate.fsm)
            self._assert_unchanged({'id': recovery_query}, after_point, after_recovery)
            fsm_call.assert_not_called()

        for observation, status, response, prior, current in (
            (point, point_status, point_response, before, after_point),
            (recovery, recovery_status, recovery_response, after_point, after_recovery),
        ):
            self._assert_outcome((status, response), (observation['http_status'], observation['response']))
            self.assertEqual(status, 200)
            self.assertEqual(observation['journal_sha256'], {
                label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in snapshot.items()}
                for label, snapshot in (('before', prior), ('after', current))
            })
        self.assertEqual(point_dispatch['journalDecision'], 'inactive')
        self.assertEqual(recovery_dispatch['journalDecision'], 'read_only')
        consumed = branch['fault_point'] == 'after_dispatch'
        self.assertEqual(point_response['accepted_through'], {
            'journal_entries': 4 if consumed else 3, 'logical_time_ms': 1000000,
        })
        result = point_response['result']
        self.assertEqual({field: result[field] for field in admission_evidence}, admission_evidence)
        self.assertEqual(
            (result['phase'], result['version'], result['admission_id'], result['consume_id']),
            ('CONSUMED', 2, None, 'consume-B') if consumed else ('AUTHORIZED', 1, 'admit-B', None),
        )
        self._assert_outcome((recovery_status, recovery_response), (200, {
            'status': 'UNKNOWN', 'retry_granted': False,
        }))
        if consumed:
            predicted = (200, {'body': {
                'status': 'ACCEPTED', 'retry_granted': False, 'receipt': deepcopy(result),
            }})
            with self.assertRaisesRegex(AssertionError, 'Commerce dispatch outcome differs'):
                self._assert_outcome((recovery_status, recovery_response), predicted)

    def test_issuance_read_after_loss(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_issuance_read_after_loss_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-issuance-read-after-loss/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        source_path = fixture_path.with_name('commerce_issuance_lost_reply_v1.json').relative_to(ROOT).as_posix()
        self.assertEqual(fixture['source_write']['path'], source_path)
        source = self._read_handoff_source(fixture['source_write'])
        self.assertEqual(source['record_schema_version'], 'kix-commerce-issuance-lost-reply/1')
        self.assertEqual(source['recovery_lookup'], 'NOT_BOUND')
        vector_id = 'booking-admission/issue-B'
        payment_id = 'booking-admission/payment-B'
        self.assertEqual((source['source_vector']['path'], source['source_vector']['id']),
                         (commerce.VECTORS, vector_id))
        self._read_handoff_source(source['source_vector'])
        booking_pin = source['source_booking_branch_receipts']
        self.assertEqual(booking_pin['path'], commerce.BOOKING_BRANCH_RECEIPTS)
        receipts = self._read_handoff_source(booking_pin)['receipts']
        target = self.targets[vector_id]
        envelope = target['envelope']
        self.assertEqual((envelope['operationId'], envelope['body']['idempotency_key']),
                         ('op-booking-admission-issue-B', 'key-issue-B'))
        self.assertEqual(target['setup'], [
            'booking-admission/reservation-clock', 'booking-admission/register-show',
            'booking-admission/reserve-B', 'booking-admission/order-B', payment_id,
        ])
        payment_ref = self.targets[payment_id]['envelope']['body']['payment_ref']

        for index, (case, history, fault_point) in enumerate(zip(
            fixture['cases'], source['cases'], ('before_dispatch', 'after_dispatch'), strict=True,
        )):
            with self.subTest(case=case['id']):
                after_dispatch = fault_point == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']),
                                 ('loss-' + fault_point.replace('_', '-'), fault_point))
                self.assertEqual((history['id'], history['fault_point']), (case['id'], fault_point))
                self.assertEqual(case['caller_observation_ref'], source_path + '#/expected_caller')
                self.assertEqual(case['producer_evidence_ref'], f'{source_path}#/cases/{index}/producer_evidence')
                evidence = history['producer_evidence']
                self.assertEqual(evidence['dispatches'], int(after_dispatch))
                self.assertEqual(evidence['hidden_receipt_id'], vector_id if after_dispatch else None)
                gate, _ = self._replay_setup(target)
                with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                    caller = self._replay_write_loss(gate, target, after_dispatch, evidence)
                    self._assert_outcome(caller, source['expected_caller'])
                    self.assertEqual(dispatch.call_count, int(after_dispatch))
                    receipt = receipts[vector_id if after_dispatch else payment_id]
                    self._check_reserve_b_reads(gate, case, receipt, payment_ref, 5 + int(after_dispatch))
                    actions = [call.args[2] for call in dispatch.call_args_list]
                    self.assertEqual(actions, [envelope['action']] * int(after_dispatch) +
                                     ['get_booking', 'get_credential'])

    def test_payment_to_entry_reads(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_payment_to_entry_reads_v1.json').read_bytes())
        self.assertEqual((fixture['record_schema_version'], fixture['consumer'], fixture['case_id']),
                         ('kix-commerce-payment-to-entry-reads/1', 'kix-commerce-apps', 'order-B'))
        self.assertIs(fixture['normative'], False)
        source_paths = {
            'vectors': commerce.VECTORS,
            'booking_receipts': commerce.BOOKING_BRANCH_RECEIPTS,
            'journey_receipts': commerce.RECEIPTS,
            'binding_index': COMMERCE_READ_TRANSPORT,
        }
        self.assertEqual(fixture['sources'].keys(), source_paths.keys())
        for name, path in source_paths.items():
            self.assertEqual(fixture['sources'][name]['path'], path)
        sources = {name: self._read_handoff_source(pin) for name, pin in fixture['sources'].items()}
        bindings = sources['binding_index']['bindings']
        vectors = sources['vectors']['vectors']

        cuts = {
            'wrong-primary-amount': (4, 0, ('get_booking', 'get_credential')),
            'payment-B': (5, 0, ('get_booking', 'get_credential')),
            'wrong-adoption-payment': (7, 1, ('get_booking', 'get_credential')),
            'adopt-B': (7, 2, ('get_credential', 'get_admission')),
            'authorize-B': (8, 3, ('get_booking', 'get_admission')),
            'consume-B': (9, 4, ('get_booking', 'get_admission')),
        }
        self.assertEqual([point['step_id'] for point in fixture['checkpoints']], list(cuts))
        checkpoints = {point['step_id']: point for point in fixture['checkpoints']}

        def journal_hashes(before, after):
            return {
                label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in snapshot.items()}
                for label, snapshot in (('before', before), ('after', after))
            }

        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        order = ('reservation-clock', 'register-show', 'reserve-B', 'order-B', 'wrong-primary-amount',
                 'payment-B', 'issue-B', 'admission-clock', 'wrong-adoption-payment', 'adopt-B',
                 'authorize-B', 'consume-B')
        for step, name in zip(fixture['steps'], order, strict=True):
            with self.subTest(step=name):
                vector_id = f'booking-admission/{name}'
                self.assertEqual(step['vector_id'], vector_id)
                refusal = name in ('wrong-primary-amount', 'wrong-adoption-payment')
                vector = (self.controls if refusal else self.targets)[vector_id]
                position = next(i for i, entry in enumerate(vectors) if entry['id'] == vector_id)
                self.assertEqual(step['input_ref'], f'{commerce.VECTORS}#/vectors/{position}/envelope')
                before = commerce.snapshot(gate.fsm)
                status, response = self._check_dispatch(gate, vector)
                after = commerce.snapshot(gate.fsm)
                self.assertEqual(status, step['http_status'])
                if refusal:
                    self._assert_outcome(response, step['response'])
                    self._assert_outcome(step['journal_entries_appended'], 0)
                    self._assert_outcome(step['journal_sha256'], journal_hashes(before, after))

                if name not in cuts:
                    continue
                reservation_count, admission_count, queries = cuts[name]
                self.assertEqual({machine: len(journal) for machine, (_, journal) in after.items()}, {
                    'reservation': reservation_count, 'admission': admission_count,
                    'resale': 0, 'settlement': 0, 'credit': 0,
                })
                point = checkpoints[name]
                self.assertEqual(point['input_ref'], step['input_ref'])
                self.assertEqual(set(point['observations']), set(queries))
                for query in queries:
                    observation = point['observations'][query]
                    key = {
                        'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256,
                        'method': 'POST', 'path': '/x-kix-contract-only/local-call', 'query': query,
                    }
                    position = {'get_booking': 1, 'get_admission': 5, 'get_credential': 6}[query]
                    self.assertEqual(observation['binding_key'], key)
                    self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                    self.assertEqual([i for i, binding in enumerate(bindings)
                                      if all(binding[field] == value for field, value in key.items())], [position])
                    before_read = commerce.snapshot(gate.fsm)
                    status, response, dispatch = self._route_read(gate, key['method'], key['path'],
                                                                  observation['request'])
                    after_read = commerce.snapshot(gate.fsm)
                    self._assert_unchanged({'id': query}, before_read, after_read)
                    self.assertEqual(dispatch['journalDecision'], 'inactive')
                    self._assert_outcome((status, response), (observation['http_status'], observation['response']))
                    self._assert_outcome(observation['journal_sha256'], journal_hashes(before_read, after_read))

    def test_payment_loss_booking_reads(self):
        from integration_gate.server import AdmitGate, DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT

        fixture_path = COMMERCE_FIXTURES / 'commerce_payment_loss_booking_reads_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-payment-loss-booking-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        source_path = fixture_path.with_name('commerce_payment_observation_lost_reply_v1.json')
        source_path = source_path.relative_to(ROOT).as_posix()
        self.assertEqual(fixture['source_write']['path'], source_path)
        source = self._read_handoff_source(fixture['source_write'])
        self.assertEqual((source['record_schema_version'], source['recovery_lookup']),
                         ('kix-commerce-payment-observation-lost-reply/1', 'NOT_BOUND'))
        payment_id = 'booking-admission/payment-B'
        order_id = 'booking-admission/order-B'
        self.assertEqual((source['source_vector']['path'], source['source_vector']['id']),
                         (commerce.VECTORS, payment_id))
        self._read_handoff_source(source['source_vector'])
        booking_pin = source['source_booking_branch_receipts']
        self.assertEqual(booking_pin['path'], commerce.BOOKING_BRANCH_RECEIPTS)
        receipts = self._read_handoff_source(booking_pin)['receipts']
        target = self.targets[payment_id]
        envelope = target['envelope']
        self.assertEqual(envelope['action'], 'reservation_observe_payment')
        self.assertEqual(target['setup'], [
            'booking-admission/reservation-clock', 'booking-admission/register-show',
            'booking-admission/reserve-B', order_id,
        ])
        expected_caller = {
            'operationId': 'op-booking-admission-payment-B', 'idempotency_key': 'key-payment-B',
            'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
        }
        self._assert_outcome(source['expected_caller'], expected_caller)

        def run_inline(job, _timeout, *, read_only):
            return job()

        for index, (case, history, fault_point) in enumerate(zip(
            fixture['cases'], source['cases'], ('before_dispatch', 'after_dispatch'), strict=True,
        )):
            with self.subTest(case=case['id']):
                after_dispatch = fault_point == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']),
                                 ('loss-' + fault_point.replace('_', '-'), fault_point))
                self.assertEqual((history['id'], history['fault_point']), (case['id'], fault_point))
                self.assertEqual(case['caller_observation_ref'], source_path + '#/expected_caller')
                self.assertEqual(case['producer_evidence_ref'], f'{source_path}#/cases/{index}/producer_evidence')
                evidence = history['producer_evidence']
                self.assertEqual(evidence['dispatches'], int(after_dispatch))
                self.assertEqual(evidence['hidden_receipt_id'], payment_id if after_dispatch else None)

                gate, _ = self._replay_setup(target)
                gate.browser_origin = None
                gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
                gate.max_body_bytes = MAX_BODY_BYTES
                gate.admit = AdmitGate(MAX_IN_FLIGHT)
                with (patch.object(gate, 'perform', wraps=gate.perform) as dispatch,
                      patch.object(gate, 'on_core', side_effect=run_inline)):
                    caller = self._replay_write_loss(gate, target, after_dispatch, evidence)
                    self._assert_outcome(caller, expected_caller)
                    self.assertEqual(dispatch.call_count, int(after_dispatch))
                    receipt = receipts[payment_id if after_dispatch else order_id]
                    payment_ref = envelope['body']['payment_ref'] if after_dispatch else None
                    phase = 'PAYMENT_NOTED' if after_dispatch else 'CONFIRMED'
                    self._assert_outcome(
                        {field: receipt['reservation'][field] for field in evidence['reservation']},
                        evidence['reservation'],
                    )
                    booking = receipt['reservation']
                    self.assertEqual((booking['phase'], booking['slot'], booking['slot_state']),
                                     (phase, 1, 'RESERVED'))
                    for field in ('issuance_id', 'right', 'slot_right_id', 'admission_id', 'consume_id'):
                        self.assertIsNone(booking[field], field)
                    admission, journal = commerce.snapshot(gate.fsm)['admission']
                    self.assertEqual((json.loads(admission)['credentials'], journal), ([], []))
                    self._check_reserve_b_reads(
                        gate, case, receipt, payment_ref, 4 + int(after_dispatch),
                        route=('POST', '/x-kix-contract-only/local-call'),
                    )
                    actions = [call.args[2] for call in dispatch.call_args_list]
                    self.assertEqual(actions, [envelope['action']] * int(after_dispatch) +
                                     ['get_booking', 'get_credential'])
                    self._assert_outcome(caller, expected_caller)

    def _check_reserve_b_reads(self, gate, case, receipt, payment_ref, journal_entries, *, route=None):
        from integration_gate.schema import parse_envelope

        booking_body = {'reservation_id': 'reserve-B'}
        digest_input = {'action': 'get_booking', 'body': booking_body}
        expected_booking = {
            'read_schema_version': '0.1', 'query': 'get_booking',
            'query_digest': hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest(),
            'fixture_mode': 'REFERENCE_IN_MEMORY',
            'accepted_through': {'journal_entries': journal_entries, 'logical_time_ms': 1000000},
            'result': receipt['reservation'],
        }
        observations = case['observations']
        self.assertEqual(set(observations), {'get_booking', 'get_credential'})
        with patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call:
            for query, actor, body, expected in (
                ('get_booking', 'buyer-B', booking_body, (200, expected_booking)),
                ('get_credential', 'gate-1', {'right_id': 'issue-B', 'version': 1, 'holder_role': 'buyer-B'},
                 (422, {'error': 'UNKNOWN_RIGHT', 'rejected': True})),
            ):
                observation = observations[query]
                request = observation['request']
                self._assert_outcome(request, {
                    'operationId': f'op-{query.replace("_", "-")}-B-{case["id"]}',
                    'actor': actor, 'action': query, 'body': body,
                })
                before = commerce.snapshot(gate.fsm)
                if route is None:
                    args = parse_envelope(deepcopy(request), self.catalogue.commands)
                    status, response, dispatch = gate.perform(*args)
                else:
                    status, response, dispatch = self._route_read(gate, *route, request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': query}, before, after)
                self._assert_outcome((status, response), (observation['http_status'], observation['response']))
                self._assert_outcome((status, response), expected)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self.assertEqual(observation['journal_sha256'], {
                    label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for name, (_, journal) in snapshot.items()}
                    for label, snapshot in (('before', before), ('after', after))
                })
                if query == 'get_booking':
                    self.assertEqual(response['result']['payment_ref'], payment_ref)
            fsm_call.assert_not_called()

    def test_initial_hold_loss(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_initial_hold_loss_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-initial-hold-loss/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        vector_pin = fixture['source_vector']
        target_id = 'booking-resale/reserve-A'
        self.assertEqual((vector_pin['path'], vector_pin['id']), (commerce.VECTORS, target_id))
        target, = (row for row in self._read_handoff_source(vector_pin)['vectors'] if row['id'] == target_id)
        self._assert_outcome(target, self.targets[target_id])
        self.assertEqual(target['setup'], ['booking-resale/reservation-clock', 'booking-resale/register-show'])
        envelope = target['envelope']
        self.assertEqual(envelope['action'], 'reservation_hold')
        self._assert_outcome({key: value for key, value in envelope['body'].items()
                              if key not in ('expires_ms', 'idempotency_key')},
                             {'buyer_role': 'buyer-A', 'show_id': 'show-journey',
                              'reservation_id': 'reserve-A', 'slot': 0})

        receipt_pin = fixture['source_journey_receipts']
        self.assertEqual(receipt_pin['path'], commerce.RECEIPTS)
        receipts = self._read_handoff_source(receipt_pin)['steps']
        receipt_ref = f'{commerce.RECEIPTS}#/steps/2/receipt'
        receipt_index = json.loads((ROOT / 'docs/status/COMMERCE_FULL_RECEIPT_INDEX_V1.json').read_bytes())
        self.assertEqual(receipt_index['receipts'][target_id],
                         {'source_kind': 'direct', 'receipt_ref': receipt_ref})
        hold_receipt = commerce.resolve_receipt_ref(self, target, receipts)
        # _replay_write_loss checks the accepted dispatch against this complete outcome before dropping it.
        self._assert_outcome(self._expected_outcome(target), (200, hold_receipt))
        register_receipt = receipts[1]['receipt']
        caller_expected = {
            'operationId': 'op-booking-resale-reserve-A', 'idempotency_key': 'key-reserve-A',
            'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
        }
        self._assert_outcome(fixture['expected_caller'], caller_expected)
        transport = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        profile, = (row for row in transport['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))

        setup_snapshots = []
        for case, fault_point in zip(fixture['cases'], ('before_dispatch', 'after_dispatch'), strict=True):
            with self.subTest(case=case['id']):
                after_dispatch = fault_point == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']),
                                 ('loss-' + fault_point.replace('_', '-'), fault_point))
                gate, _ = self._replay_setup(target)
                self._enable_inline_reads(gate, resale_only=False)
                setup = commerce.snapshot(gate.fsm)
                self.assertEqual(len(setup['reservation'][1]), 2)
                setup_snapshots.append(setup)
                evidence = case['producer_evidence']
                self._assert_outcome(evidence['dispatches'], int(after_dispatch))
                self.assertEqual(evidence['hidden_receipt_ref'], receipt_ref if after_dispatch else None)
                self._assert_outcome(evidence['journal_delta'], {
                    machine: int(after_dispatch and machine == 'reservation') for machine in setup
                })
                with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                    caller = self._replay_write_loss(gate, target, after_dispatch, evidence)
                    self._assert_outcome(caller, caller_expected)
                    self.assertEqual(dispatch.call_count, int(after_dispatch))
                    receipt = hold_receipt if after_dispatch else register_receipt
                    self._check_initial_hold_loss_reads(gate, case, receipt, transport['bindings'])
                    self.assertEqual([call.args[2] for call in dispatch.call_args_list],
                                     ['reservation_hold'] * int(after_dispatch) + ['get_booking', 'get_show'])
                    self._assert_outcome(caller, caller_expected)
        before_setup, after_setup = setup_snapshots
        self._assert_unchanged(target, before_setup, after_setup)

    def _check_initial_hold_loss_reads(self, gate, case, receipt, bindings):
        from integration_gate.constants import LOCAL_CALL_PATH

        after_dispatch = case['fault_point'] == 'after_dispatch'
        booking = receipt.get('reservation')
        show = {key: value for key, value in receipt.items() if key != 'reservation'}
        show['applied'] = 'view_show'
        observations = case['observations']
        self.assertEqual(set(observations), {'get_booking', 'get_show'})
        with patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call:
            for query, actor, field, subject, position, result in (
                ('get_booking', 'buyer-A', 'reservation_id', 'reserve-A', 1, booking),
                ('get_show', 'organizer-1', 'show_id', 'show-journey', 0, show),
            ):
                observation = observations[query]
                key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                       'path': LOCAL_CALL_PATH, 'query': query}
                self.assertEqual(observation['binding_key'], key)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                matches = [i for i, row in enumerate(bindings)
                           if all(row[field] == value for field, value in key.items())]
                self.assertEqual(matches, [position])
                self.assertEqual((bindings[position]['request_subject'], bindings[position]['grants']),
                                 (f'body.{field}', 'none'))
                body = {field: subject}
                request = observation['request']
                self._assert_outcome(request, {
                    'operationId': f'op-{query.replace("_", "-")}-A-{case["id"]}',
                    'actor': actor, 'action': query, 'body': body,
                })
                before = commerce.snapshot(gate.fsm)
                status, response, read_dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': query}, before, after)
                self.assertEqual(read_dispatch['journalDecision'], 'inactive')
                self.assertEqual(observation['journal_sha256'], {
                    label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for name, (_, journal) in snapshot.items()}
                    for label, snapshot in (('before', before), ('after', after))
                })
                if query == 'get_booking' and not after_dispatch:
                    expected = (422, {'error': 'UNKNOWN_RESERVATION', 'rejected': True})
                else:
                    digest_input = {'action': query, 'body': body}
                    expected = (200, {
                        **SETTLEMENT_READ_ENVELOPE, 'query': query,
                        'query_digest': hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest(),
                        'accepted_through': {'journal_entries': 2 + int(after_dispatch),
                                             'logical_time_ms': 1000000},
                        'result': result,
                    })
                self._assert_outcome((status, response), expected)
                self._assert_outcome((status, response), (observation['http_status'], observation['response']))
            fsm_call.assert_not_called()

        self._assert_outcome(show['show']['slots'][0], {
            'slot': 0, 'state': 'RESERVED' if after_dispatch else 'FREE',
            'reservation_id': 'reserve-A' if after_dispatch else None, 'right_id': None,
        })
        self._assert_outcome(show['show']['payment_ref_count'], 0)
        if after_dispatch:
            self._assert_outcome(
                tuple(booking[field] for field in ('reservation_id', 'show_id', 'slot', 'phase', 'accepted_entries',
                                                   'terminal', 'slot_state', 'slot_reservation_id')),
                ('reserve-A', 'show-journey', 0, 'HELD', 1, False, 'RESERVED', 'reserve-A'),
            )
            for field in ('order_id', 'payment_ref', 'issuance_id', 'slot_right_id', 'right',
                          'admission_id', 'consume_id'):
                self.assertIsNone(booking[field], field)

    def test_cancel_loss_reads(self):
        from integration_gate.server import AdmitGate, DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT

        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_cancel_loss_reads_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-cancel-loss-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        source_path = (COMMERCE_FIXTURES / 'commerce_cancel_lost_reply_v1.json').relative_to(ROOT).as_posix()
        self.assertEqual(fixture['source_write']['path'], source_path)
        source = self._read_handoff_source(fixture['source_write'])
        self.assertEqual((source['record_schema_version'], source['recovery_lookup']),
                         ('kix-commerce-cancel-lost-reply/1', 'NOT_BOUND'))
        cancel_id, order_id = 'booking-refund/cancel-C', 'booking-refund/order-C'
        self.assertEqual((source['source_vector']['path'], source['source_vector']['id']),
                         (commerce.VECTORS, cancel_id))
        self._read_handoff_source(source['source_vector'])
        booking_pin = source['source_booking_branch_receipts']
        self.assertEqual(booking_pin['path'], commerce.BOOKING_BRANCH_RECEIPTS)
        receipts = self._read_handoff_source(booking_pin)['receipts']
        target = self.targets[cancel_id]
        self.assertEqual(target['envelope']['action'], 'reservation_cancel')
        self.assertEqual(target['setup'], [
            'booking-refund/reservation-clock', 'booking-refund/register-show', 'booking-refund/reserve-C', order_id,
        ])
        expected_caller = {
            'operationId': 'op-booking-refund-cancel-C', 'idempotency_key': 'key-cancel-C',
            'attempts': 1, 'outcome': 'UNKNOWN', 'receipt': None, 'follow_up_calls': 0,
        }
        self._assert_outcome(source['expected_caller'], expected_caller)
        published = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        profile, = (row for row in published['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))

        def run_inline(job, _timeout, *, read_only):
            return job()

        for index, (case, history, fault_point) in enumerate(zip(
            fixture['cases'], source['cases'], ('before_dispatch', 'after_dispatch'), strict=True,
        )):
            with self.subTest(case=case['id']):
                after_dispatch = fault_point == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']),
                                 ('loss-' + fault_point.replace('_', '-'), fault_point))
                self.assertEqual((history['id'], history['fault_point']), (case['id'], fault_point))
                self.assertEqual(case['caller_observation_ref'], f'{source_path}#/expected_caller')
                self.assertEqual(case['producer_evidence_ref'], f'{source_path}#/cases/{index}/producer_evidence')
                evidence = history['producer_evidence']
                self.assertEqual(evidence['dispatches'], int(after_dispatch))
                self.assertEqual(evidence['hidden_receipt_id'], cancel_id if after_dispatch else None)

                gate, _ = self._replay_setup(target)
                gate.browser_origin = None
                gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
                gate.max_body_bytes = MAX_BODY_BYTES
                gate.admit = AdmitGate(MAX_IN_FLIGHT)
                with (patch.object(gate, 'perform', wraps=gate.perform) as dispatch,
                      patch.object(gate, 'on_core', side_effect=run_inline)):
                    caller = self._replay_write_loss(gate, target, after_dispatch, evidence)
                    self._assert_outcome(caller, source['expected_caller'])
                    self.assertEqual(dispatch.call_count, int(after_dispatch))

                    receipt = receipts[cancel_id if after_dispatch else order_id]
                    self._check_cancel_loss_reads(gate, case, receipt, evidence, published['bindings'])
                    self.assertEqual([call.args[2] for call in dispatch.call_args_list],
                                     ['reservation_cancel'] * int(after_dispatch) + ['get_booking', 'get_show'])
                    self._assert_outcome(caller, source['expected_caller'])

    def _check_cancel_loss_reads(self, gate, case, receipt, evidence, bindings):
        from integration_gate.constants import LOCAL_CALL_PATH

        after_dispatch = case['fault_point'] == 'after_dispatch'
        booking = receipt['reservation']
        show = {key: value for key, value in receipt.items() if key != 'reservation'}
        show['applied'] = 'view_show'
        observations = case['observations']
        self.assertEqual(set(observations), {'get_booking', 'get_show'})
        with patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call:
            for query, actor, field, subject, position, result in (
                ('get_booking', 'buyer-C', 'reservation_id', 'reserve-C', 1, booking),
                ('get_show', 'organizer-1', 'show_id', 'show-journey', 0, show),
            ):
                observation = observations[query]
                key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                       'path': LOCAL_CALL_PATH, 'query': query}
                self.assertEqual(observation['binding_key'], key)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                matches = [i for i, row in enumerate(bindings)
                           if all(row[k] == value for k, value in key.items())]
                self.assertEqual(matches, [position])
                row = bindings[position]
                self.assertEqual((row['request_subject'], row['grants']), (f'body.{field}', 'none'))
                body = {field: subject}
                request = observation['request']
                self._assert_outcome(request, {
                    'operationId': f'op-{query.replace("_", "-")}-C-{case["id"]}',
                    'actor': actor, 'action': query, 'body': body,
                })
                before = commerce.snapshot(gate.fsm)
                status, response, read_dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': query}, before, after)
                self.assertEqual(read_dispatch['journalDecision'], 'inactive')
                self.assertEqual(observation['journal_sha256'], {
                    label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for name, (_, journal) in snapshot.items()}
                    for label, snapshot in (('before', before), ('after', after))
                })
                digest_input = {'action': query, 'body': body}
                self._assert_outcome((status, response), (200, {
                    **SETTLEMENT_READ_ENVELOPE, 'query': query,
                    'query_digest': hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest(),
                    'accepted_through': {'journal_entries': 4 + int(after_dispatch),
                                         'logical_time_ms': 1000000},
                    'result': result,
                }))
                self._assert_outcome((status, response), (observation['http_status'], observation['response']))
            fsm_call.assert_not_called()

        phase, slot_state, owner = (('CANCELLED', 'FREE', None) if after_dispatch else
                                    ('CONFIRMED', 'RESERVED', 'reserve-C'))
        self._assert_outcome(
            tuple(booking[field] for field in ('reservation_id', 'show_id', 'slot', 'phase', 'terminal',
                                               'slot_state', 'slot_reservation_id')),
            ('reserve-C', 'show-journey', 2, phase, after_dispatch, slot_state, owner),
        )
        self._assert_outcome({field: booking[field] for field in evidence['reservation']},
                             evidence['reservation'])
        for field in ('payment_ref', 'issuance_id', 'slot_right_id', 'right', 'admission_id', 'consume_id'):
            self.assertIsNone(booking[field], field)
        self.assertEqual((show['show']['show_id'], show['show']['payment_ref_count']), ('show-journey', 0))
        self.assertEqual(show['show']['slots'][2], {
            'slot': 2, 'state': slot_state, 'reservation_id': owner, 'right_id': None,
        })

    def test_release_replay_market_reads(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_release_replay_market_reads_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-release-replay-market-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        self.assertEqual(set(sources), {'input', 'outcome', 'binding_index'})
        input_pin, outcome_pin = sources['input'], sources['outcome']
        for pin, suffix in ((input_pin, 'inputs'), (outcome_pin, 'receipts')):
            path = fixture_path.with_name(f'commerce_resale_buyer_release_{suffix}_v1.json')
            self.assertEqual(pin['path'], path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs = self._read_handoff_source(input_pin)['cases'][0]
        output = self._read_handoff_source(outcome_pin)
        published = self._read_handoff_source(sources['binding_index'])
        self.assertEqual(output['fixture'], input_pin)
        outcomes = output['cases'][0]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('resale-buyer-release',) * 3)
        self.assertEqual((len(inputs['steps']), len(outcomes['steps'])), (16, 16))

        checkpoints = (
            ('release-hold', 'LISTED', None, None, 5),
            ('resale-hold-fresh', 'BUY_HELD', 'hold-2', 'buyer-2', 6),
            ('replay-release-hold', 'BUY_HELD', 'hold-2', 'buyer-2', 6),
            ('resale-payment', 'PAYMENT_NOTED', 'hold-2', 'buyer-2', 7),
            ('transfer', 'TRANSFERRED', None, None, 8),
        )
        self.assertEqual([row['step_id'] for row in fixture['checkpoints']], [row[0] for row in checkpoints])
        openapi, contracts = self._release_replay_read_contracts(published)

        page_entry = {'listing_id': 'list-1', 'show_id': 'show-1', 'amount': 10001, 'currency': 'KRW',
                      'expires_ms': 1900000, 'expired': False, 'phase': 'LISTED'}
        gate = self._enable_inline_reads(self._dispatch_gate(store=None))
        self.assertEqual(set(gate.fsm.machines), {'settlement', 'reservation', 'resale', 'admission', 'credit'})
        for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
            with self.subTest(step=step['id']):
                step_id, action, body = step['id'], step['action'], step['body']
                pointer = f'#/cases/0/steps/{number}'
                input_ref = input_pin['path'] + pointer + '/body'
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']), (step_id, action, input_ref))
                replay_of = step.get('replay_of')
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'op-release-market-' + (replay_of or step_id),
                    'actor': body.get('buyer_role', 'fixture-actor'), 'action': action, 'body': body,
                }})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                if number == 10:
                    self.assertEqual((step_id, step['expect_error'], golden['rejection_code']),
                                     ('release-wrong-buyer', 'BUYER_MISMATCH', 'BUYER_MISMATCH'))
                    self._assert_outcome((status, payload), (422, {'error': 'BUYER_MISMATCH', 'rejected': True}))
                    self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                else:
                    self._assert_outcome((status, payload), (200, golden['receipt']))
                if number < 11:
                    continue

                checkpoint = fixture['checkpoints'][number - 11]
                name, phase, hold, buyer, journal_entries = checkpoints[number - 11]
                self.assertEqual((step_id, checkpoint['step_id'], checkpoint['action']), (name, name, action))
                self.assertEqual(checkpoint['input_ref'], input_ref)
                self.assertEqual(checkpoint['source_receipt_ref'], outcome_pin['path'] + pointer + '/receipt')
                if step_id == 'replay-release-hold':
                    first_step, first_outcome = inputs['steps'][11], outcomes['steps'][11]
                    self.assertEqual(replay_of, first_step['id'])
                    self._assert_outcome(body, first_step['body'])
                    self._assert_outcome(payload, {**first_outcome['receipt'], 'duplicate': True, 'applied': None})
                    self.assertEqual(payload['listing']['phase'], 'LISTED')
                    self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))

                listing = golden['diagnostic_snapshot']['listing']
                self.assertEqual((listing['phase'], listing['hold_id'], listing['buyer_role']), (phase, hold, buyer))
                transferred = step_id == 'transfer'
                self.assertEqual((listing['right_id'], listing['holder_role'], listing['current_version']),
                                 ('issue-1', 'buyer-2', 2) if transferred else ('issue-1', 'buyer-1', 1))
                self.assertIs(listing['ownership_transferred'], transferred)
                self.assertEqual(listing['transfer_id'], 'transfer-1' if transferred else None)
                if step_id == 'resale-payment':
                    self.assertEqual(listing['payment_ref'], body['payment_ref'])

                page = {'entries': [page_entry] if number == 11 else [], 'next_cursor': None, 'truncated': False}
                observations = checkpoint['observations']
                self.assertEqual(observations.keys(), contracts.keys())
                page_cut, detail_cut = (
                    self._check_release_replay_read(gate, observations[query], request, expected_body,
                                                    journal_entries, contracts[query], openapi,
                                                    logical_time_ms=1000000)
                    for query, request, expected_body in (
                        ('list_open_listings', {'actor': 'viewer'}, page),
                        ('get_listing', {'actor': 'buyer-1', 'listing_id': 'list-1'}, listing),
                    )
                )
                self.assertEqual(page_cut, detail_cut)

    def test_expired_listing_reads(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_expired_listing_reads_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-expired-listing-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        self.assertEqual(set(sources), {'input', 'outcome', 'binding_index'})
        input_pin, outcome_pin = sources['input'], sources['outcome']
        for pin, suffix in ((input_pin, 'inputs'), (outcome_pin, 'receipts')):
            path = fixture_path.with_name(f'commerce_resale_expiry_{suffix}_v1.json')
            self.assertEqual(pin['path'], path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs = self._read_handoff_source(input_pin)
        outcomes = self._read_handoff_source(outcome_pin)
        self.assertEqual(outcomes['fixture'], input_pin)
        openapi, contracts = self._release_replay_read_contracts(self._read_handoff_source(sources['binding_index']))

        cases = (
            ('unpaid-listing-expiry', 12, (
                (8, 'list', 'LISTED', False, 3),
                (9, 'resale-expire', 'LISTED', True, 4),
                (10, 'replay-list', 'LISTED', True, 4),
            )),
            ('paid-listing-expiry', 15, (
                (8, 'list', 'LISTED', False, 3),
                (10, 'resale-expire', 'PAYMENT_NOTED', True, 5),
                (11, 'replay-list', 'PAYMENT_NOTED', True, 5),
                (12, 'replay-payment', 'PAYMENT_NOTED', True, 5),
            )),
        )
        page_entry = {'listing_id': 'list-1', 'show_id': 'show-1', 'amount': 10001, 'currency': 'KRW',
                      'expires_ms': 1900000, 'expired': False, 'phase': 'LISTED'}
        for case_index, (expected, input_case, outcome_case, case) in enumerate(
            zip(cases, inputs['cases'], outcomes['cases'], fixture['cases'], strict=True)
        ):
            case_id, step_count, expected_checkpoints = expected
            with self.subTest(case=case_id):
                self.assertEqual((input_case['id'], outcome_case['id'], case['id']), (case_id,) * 3)
                self.assertEqual((len(input_case['steps']), len(outcome_case['steps'])), (step_count,) * 2)
                self.assertEqual([row['step_id'] for row in case['checkpoints']],
                                 [step_id for _, step_id, *_ in expected_checkpoints])
                checkpoints = {
                    number: (checkpoint, name, phase, expired, count)
                    for (number, name, phase, expired, count), checkpoint in
                    zip(expected_checkpoints, case['checkpoints'], strict=True)
                }
                payment_ref = None
                if case_id == 'paid-listing-expiry':
                    payment = input_case['steps'][9]
                    self.assertEqual(payment['id'], 'resale-payment')
                    payment_ref = payment['body']['payment_ref']
                    self.assertEqual(payment_ref, 'cd' * 32)
                gate = self._enable_inline_reads(self._dispatch_gate(store=None))
                self.assertEqual(set(gate.fsm.machines), {'settlement', 'reservation', 'resale', 'admission', 'credit'})
                accepted = {}
                for number, (step, golden) in enumerate(zip(input_case['steps'], outcome_case['steps'], strict=True)):
                    with self.subTest(step=step['id']):
                        step_id, action, body = step['id'], step['action'], step['body']
                        pointer = f'#/cases/{case_index}/steps/{number}'
                        input_ref = input_pin['path'] + pointer + '/body'
                        self.assertEqual((golden['id'], golden['action'], golden['input_ref']),
                                         (step_id, action, input_ref))
                        replay_of = step.get('replay_of')
                        envelope = {
                            'operationId': 'op-expired-listing-' + (replay_of or step_id),
                            'actor': body.get('buyer_role', 'fixture-actor'), 'action': action, 'body': body,
                        }
                        before = commerce.snapshot(gate.fsm)
                        status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': envelope})
                        self.assertEqual(dispatch['journalDecision'], 'inactive')
                        if 'expect_error' in step:
                            code = step['expect_error']
                            self.assertEqual(golden['rejection_code'], code)
                            self._assert_outcome((status, payload), (422, {'error': code, 'rejected': True}))
                            self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                            continue

                        self._assert_outcome((status, payload), (200, golden['receipt']))
                        if replay_of:
                            first_envelope, first_receipt = accepted[replay_of]
                            self._assert_outcome(envelope, first_envelope)
                            self._assert_outcome(payload, {**first_receipt, 'duplicate': True, 'applied': None})
                            self.assertIs(payload['listing']['expired'], False)
                            self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                        else:
                            accepted[step_id] = envelope, deepcopy(payload)
                        if number not in checkpoints:
                            continue

                        checkpoint, name, phase, expired, journal_entries = checkpoints[number]
                        self.assertEqual((step_id, checkpoint['step_id'], checkpoint['action']), (name, name, action))
                        self.assertEqual(checkpoint['input_ref'], input_ref)
                        self.assertEqual(checkpoint['source_receipt_ref'], outcome_pin['path'] + pointer + '/receipt')
                        listing = golden['diagnostic_snapshot']['listing']
                        self.assertEqual(listing['phase'], phase)
                        self.assertIs(listing['expired'], expired)
                        self.assertEqual(listing['payment_ref'], payment_ref if expired else None)
                        self.assertEqual((listing['right_id'], listing['holder_role'], listing['current_version'],
                                          listing['transfer_id']), ('issue-1', 'buyer-1', 1, None))
                        page = {'entries': [] if expired else [page_entry], 'next_cursor': None, 'truncated': False}
                        observations = checkpoint['observations']
                        self.assertEqual(observations.keys(), contracts.keys())
                        page_cut, detail_cut = (
                            self._check_release_replay_read(gate, observations[query], request, expected_body,
                                                            journal_entries, contracts[query], openapi,
                                                            logical_time_ms=1900000 if expired else 1000000)
                            for query, request, expected_body in (
                                ('list_open_listings', {'actor': 'viewer'}, page),
                                ('get_listing', {'actor': 'buyer-1', 'listing_id': 'list-1'}, listing),
                            )
                        )
                        self.assertEqual(page_cut, detail_cut)

    def _release_replay_read_contracts(self, published, reads=((10, 'list_open_listings'), (11, 'get_listing'))):
        manifest_digest = 'a3fe9d4a96ee4d27881423f88de104aa77e44000c14890e75662e76f7d205bbe'
        revision = 'commerce-resale-read-transport-1'
        profile, = (row for row in published['profiles'] if row['profile_revision'] == revision)
        self.assertEqual(profile['manifest_sha256'], manifest_digest)
        manifest = self._pinned_json(profile['manifest_path'], manifest_digest)
        self.assertEqual((manifest['profile_kind'], manifest['profile_revision']), ('SEMANTIC_CONFORMANCE', revision))
        openapi_pin = manifest['contract']['integration_gate']
        openapi = self._read_handoff_source(openapi_pin)
        contracts = {}
        for position, query in reads:
            path = '/x-kix-contract-only/read/' + query
            key = {'manifest_sha256': manifest_digest, 'method': 'POST', 'path': path, 'query': query}
            matches = [i for i, row in enumerate(published['bindings'])
                       if all(row[field] == value for field, value in key.items())]
            self.assertEqual(matches, [position])
            binding = published['bindings'][position]
            self.assertEqual(binding['grants'], 'local fixture resale reads only')
            operation = openapi['paths'][path]['post']
            self.assertEqual(operation['operationId'], query)
            request_schema = operation['requestBody']['content']['application/json']['schema']
            response_schema = operation['responses']['200']['content']['application/json']['schema']
            for ref, schema in ((binding['request_schema_ref'], request_schema),
                                (binding['response_ref'], response_schema)):
                artifact, pointer = ref.split('#')
                self.assertEqual(artifact, openapi_pin['path'])
                self.assertIs(self._pointer_value(openapi, pointer), schema)
            binding_ref = f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}'
            contracts[query] = (key, binding_ref, request_schema, response_schema)
        return openapi, contracts

    def _check_release_replay_read(self, gate, observation, request, expected_body, journal_entries, contract, openapi,
                                   *, logical_time_ms):
        key, binding_ref, request_schema, response_schema = contract
        self.assertEqual(observation['binding_key'], key)
        self.assertEqual(observation['binding_ref'], binding_ref)
        self._assert_outcome(observation['request'], request)
        self.assertTrue(self._matches_schema(request_schema, request, openapi), request)
        query = key['query']
        before = commerce.snapshot(gate.fsm)
        status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
        self._assert_unchanged({'id': query}, before, commerce.snapshot(gate.fsm))
        self.assertEqual(dispatch['journalDecision'], 'read_only')
        self.assertEqual((status, observation['http_status']), (200, 200))
        self.assertTrue(self._matches_schema(response_schema, response, openapi), response)
        self._assert_outcome(response['body'], expected_body)
        digest_input = {'query': query, 'input': request}
        self.assertEqual(response['query_digest'], hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
        cut = response['accepted_through']
        self.assertEqual((cut['source'], cut['logical_time_ms']), ('resale', logical_time_ms))
        self.assertEqual(cut['journal_entries'], len(before['resale'][1]))
        self.assertEqual(cut['journal_entries'], journal_entries)
        self.assertTrue(gate.resale_reads._covers(cut, cut))
        expected = deepcopy(observation['response'])
        for field in ('generation', 'token'):
            self.assertEqual(expected['accepted_through'][field], '<process-local>')
            expected['accepted_through'][field] = cut[field]
        self._assert_outcome(response, expected)
        return cut

    def test_replacement_admission_reads(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_replacement_admission_reads_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-replacement-admission-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        base = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'input': f'{base}/commerce_replaced_admission_binding_inputs_v1.json',
            'outcome': f'{base}/commerce_replaced_admission_binding_receipts_v1.json',
            'temporal_receipts': f'{base}/commerce_temporal_receipts_v1.json',
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        inputs, = self._read_handoff_source(sources['input'])['cases']
        output = self._read_handoff_source(sources['outcome'])
        self.assertEqual(output['fixture'], sources['input'])
        outcomes, = output['cases']
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('replaced-admission-binding',) * 3)
        self.assertEqual(len(inputs['steps']), 15)
        self.assertEqual([step['id'] for step in inputs['steps'][8:]], [
            'authorize', 'admission-expire', 'consume-late', 'replace',
            'consume-old-gate', 'consume-old-request', 'consume',
        ])
        temporal = self._read_handoff_source(sources['temporal_receipts'])
        receipt_refs = {}
        for name, index in (('payment_receipt', 4), ('issuance_receipt', 5)):
            receipt_refs[name] = f'{sources["temporal_receipts"]["path"]}#/cases/2/steps/{index}/receipt'
            self._assert_outcome(outcomes['steps'][index]['receipt'], temporal['cases'][2]['steps'][index]['receipt'])
        self.assertEqual(inputs['evidence_refs'], receipt_refs)

        published = self._read_handoff_source(sources['binding_index'])
        profile, = (row for row in published['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
        checkpoints = {row['step_id']: row for row in fixture['checkpoints']}
        self.assertEqual([row['step_id'] for row in fixture['checkpoints']],
                         ['authorize', 'replace', 'consume-old-gate', 'consume-old-request', 'consume'])
        refusals = {
            'consume-late': 'ADMISSION_EXPIRED',
            'consume-old-gate': 'GATE_MISMATCH',
            'consume-old-request': 'ADMISSION_REQUEST_MISMATCH',
        }
        for index, gate_role, request in ((12, 'gate-a', '22' * 32), (13, 'gate-b', '11' * 32)):
            body = inputs['steps'][index]['body']
            self.assertEqual((body['gate_role'], body['request']), (gate_role, request))

        observed_reads = {}
        for index, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
            step_id, action = step['id'], step['action']
            with self.subTest(step=step_id):
                pointer = f'#/cases/0/steps/{index}'
                input_ref = sources['input']['path'] + pointer + '/body'
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']), (step_id, action, input_ref))
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': f'op-replacement-admission-{step_id}', 'actor': 'fixture-actor',
                    'action': action, 'body': step['body'],
                }})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                refusal = refusals.get(step_id)
                self.assertEqual(step.get('expect_error'), refusal)
                after = commerce.snapshot(gate.fsm)
                if refusal is None:
                    self._assert_outcome((status, payload), (200, golden['receipt']))
                else:
                    self.assertEqual(golden['rejection_code'], refusal)
                    self._assert_outcome((status, payload), (422, {'error': refusal, 'rejected': True}))
                    self._assert_unchanged(step, before, after)
                if step_id not in checkpoints:
                    continue

                original, consumed = step_id == 'authorize', step_id == 'consume'
                checkpoint = checkpoints[step_id]
                outcome_path = sources['outcome']['path']
                outcome_field = 'rejection_code' if refusal else 'receipt'
                authorization_index = 8 if original else 11
                self.assertEqual((checkpoint['action'], checkpoint['input_ref'], checkpoint['write_outcome_refs']),
                                 (action, input_ref, {
                                     **receipt_refs,
                                     'authorization_receipt': f'{outcome_path}#/cases/0/steps/{authorization_index}/receipt',
                                     'checkpoint': f'{outcome_path}{pointer}/{outcome_field}',
                                 }))
                if consumed:
                    self.assertEqual(payload['evidence']['decision'], 'CONSUMED_ONCE')
                counts = (8, 3) if original else (11, 6) if consumed else (10, 5)
                for machine, count in zip(('reservation', 'admission'), counts, strict=True):
                    journal = after[machine][1]
                    self.assertEqual(len(journal), count, machine)
                    self.assertEqual(sum(entry['op'] == 'consume' for entry in journal), int(consumed), machine)
                    if consumed:
                        body = step['body']
                        binding = {key: body[key] for key in ('right_id', 'version', 'gate_role', 'request')}
                        if machine == 'admission':
                            binding['external_dependency'] = None
                        self._assert_outcome(journal, before[machine][1] + [{
                            'op': 'consume', 'subject_id': 'consume-2',
                            'idempotency_key': body['idempotency_key'], 'body': binding,
                        }])

                responses = self._check_replacement_admission_read_pair(
                    gate, checkpoint, published['bindings'], golden['diagnostic_snapshot']['views'],
                    1000000 if original else 1120000,
                )
                observed_reads[step_id] = responses
                if refusal is not None:
                    self._assert_outcome(responses, observed_reads['replace'])
                booking, admission = (responses[query]['result'] for query in ('get_booking', 'get_admission'))
                admission_id = None if consumed else 'admit-1' if original else 'admit-2'
                consume_id, version = ('consume-2', 2) if consumed else (None, 1)
                self._assert_outcome(
                    (booking['admission_id'], booking['right']['admission_id'], booking['right']['version'],
                     booking['consume_id'], booking['phase'], booking['slot_state']),
                    (admission_id, admission_id, version, consume_id,
                     'CONSUMED' if consumed else 'ADMISSION_AUTHORIZED', 'ISSUED'),
                )
                self._assert_outcome(
                    (admission['admission_id'], admission['version'], admission['consume_id'],
                     admission['phase'], admission['gate_role'], admission['slot_state']),
                    (admission_id, version, consume_id, 'CONSUMED' if consumed else 'AUTHORIZED',
                     'gate-a' if original else 'gate-b', 'ISSUED'),
                )

    def _check_replacement_admission_read_pair(self, gate, checkpoint, bindings, views, logical_time_ms):
        from integration_gate.constants import LOCAL_CALL_PATH

        observations = checkpoint['observations']
        self.assertEqual(set(observations), {'get_booking', 'get_admission'})
        responses = {}
        for query, subject, value, position, machine, view in (
            ('get_booking', 'reservation_id', 'reserve-1', 1, 'reservation', 'reservation'),
            ('get_admission', 'right_id', 'issue-1', 5, 'admission', 'credential'),
        ):
            observation = observations[query]
            key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                   'path': LOCAL_CALL_PATH, 'query': query}
            self.assertEqual(observation['binding_key'], key)
            self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
            self.assertEqual([i for i, row in enumerate(bindings)
                              if all(row[field] == value for field, value in key.items())], [position])
            binding = bindings[position]
            self.assertEqual((binding['request_subject'], binding['grants']), (f'body.{subject}', 'none'))
            digest_input = {'action': query, 'body': {subject: value}}
            request = observation['request']
            self._assert_outcome(request, {
                'operationId': f'op-replacement-admission-{query.replace("_", "-")}',
                'actor': 'buyer-1', **digest_input,
            })
            before = commerce.snapshot(gate.fsm)
            status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
            after = commerce.snapshot(gate.fsm)
            self._assert_unchanged({'id': query}, before, after)
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            self.assertEqual(observation['journal_sha256'], {
                label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in state.items()}
                for label, state in (('before', before), ('after', after))
            })
            self._assert_outcome((status, response), (200, {
                'read_schema_version': '0.1', 'fixture_mode': 'REFERENCE_IN_MEMORY', 'query': query,
                'query_digest': hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest(),
                'accepted_through': {'journal_entries': len(before[machine][1]), 'logical_time_ms': logical_time_ms},
                'result': views[view],
            }))
            self._assert_outcome((status, response), (observation['http_status'], observation['response']))
            responses[query] = response
        return responses

    def test_admission_expiry_cutoff(self):
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_admission_expiry_cutoff_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-admission-expiry-cutoff/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        base = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'input': f'{base}/commerce_temporal_inputs_v1.json',
            'outcome': f'{base}/commerce_temporal_receipts_v1.json',
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        inputs = self._read_handoff_source(sources['input'])['cases'][2]
        outcome = self._read_handoff_source(sources['outcome'])
        self.assertEqual(outcome['fixture'], sources['input'])
        golden = outcome['cases'][2]
        self.assertEqual((fixture['case_id'], inputs['id'], golden['id']),
                         ('expired-authorization-replacement',) * 3)
        steps, outcomes = inputs['steps'], golden['steps']
        self.assertEqual([step['id'] for step in steps[:11]], [
            'reservation-clock', 'show', 'hold', 'confirm', 'payment', 'issue',
            'admission-clock', 'admission-adopt', 'authorize', 'admission-expire', 'consume-late',
        ])
        expires_ms = outcomes[8]['receipt']['admission']['expires_ms']
        self.assertEqual(steps[9]['body']['now_ms'], expires_ms)
        self.assertEqual(outcomes[10]['rejection_code'], 'ADMISSION_EXPIRED')

        published = self._read_handoff_source(sources['binding_index'])
        profile, = (row for row in published['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))

        def vector(step):
            return {'id': step['id'], 'envelope': {
                'operationId': 'op-admission-expiry-cutoff-' + step['id'],
                'actor': 'fixture-actor', 'action': step['action'], 'body': step['body'],
            }}

        def dispatch(gate, request, expected):
            status, payload, observation = self._parse_and_dispatch(gate, request)
            self._assert_outcome((status, payload), expected)
            self.assertEqual(observation['journalDecision'], 'inactive')
            return payload

        def read_pair(gate, checkpoint, now_ms):
            views = {
                'reservation': gate.fsm.machines['reservation'].view('reserve-1'),
                'credential': gate.fsm.machines['admission'].view('issue-1'),
            }
            return self._check_replacement_admission_read_pair(
                gate, checkpoint, published['bindings'], views, now_ms,
            )

        consume = vector(steps[10])
        self._assert_outcome(fixture['consume_request'], consume['envelope'])
        early_before, early_after, expiry_before, expiry_after = fixture['checkpoints']
        for branch, before_read, after_read in (
            ('before-expiry', early_before, early_after),
            ('at-expiry', expiry_before, expiry_after),
        ):
            with self.subTest(branch=branch):
                early = branch == 'before-expiry'
                gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
                self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                for step, result in zip(steps[:9], outcomes[:9], strict=True):
                    self.assertEqual((step['id'], step['action']), (result['id'], result['action']))
                    dispatch(gate, vector(step), (200, result['receipt']))

                now_ms = expires_ms - int(early)
                clock = deepcopy(steps[9])
                clock['body']['now_ms'] = now_ms
                branch_data = fixture['branches'][branch]
                if early:
                    self._assert_outcome(clock['body'], branch_data['clock_body'])
                clock_receipt = branch_data['clock_receipt'] if early else outcomes[9]['receipt']
                dispatch(gate, vector(clock), (200, clock_receipt))
                self.assertEqual(clock_receipt['logical_time_ms'], now_ms)

                before_responses = read_pair(gate, before_read, now_ms)
                before = commerce.snapshot(gate.fsm)
                for machine, count in (('reservation', 9), ('admission', 4)):
                    journal = before[machine][1]
                    self.assertEqual(len(journal), count, machine)
                    self.assertFalse(any(entry['op'] == 'consume' for entry in journal), machine)

                if early:
                    receipt = dispatch(gate, consume, (200, branch_data['consume_receipt']))
                    self._check_cross_ticket_consume_append(consume, receipt, before, commerce.snapshot(gate.fsm))
                else:
                    refusal = branch_data['consume_refusal']
                    self._assert_outcome(refusal, {
                        'http_status': 422, 'response': {'error': outcomes[10]['rejection_code'], 'rejected': True},
                    })
                    dispatch(gate, consume, (refusal['http_status'], refusal['response']))
                    self._assert_unchanged(consume, before, commerce.snapshot(gate.fsm))

                after_responses = read_pair(gate, after_read, now_ms)
                if not early:
                    self._assert_outcome(after_responses, before_responses)
                for responses, consumed in ((before_responses, False), (after_responses, early)):
                    booking = responses['get_booking']['result']
                    admission = responses['get_admission']['result']
                    consume_id = consume['envelope']['body']['consume_id'] if consumed else None
                    version = 2 if consumed else 1
                    self._assert_outcome(
                        (booking['phase'], booking['right']['version'], booking['consume_id'],
                         booking['admission_expired'], admission['phase'], admission['version'],
                         admission['consume_id'], admission['admission_expired']),
                        ('CONSUMED' if consumed else 'ADMISSION_AUTHORIZED', version, consume_id, not early,
                         'CONSUMED' if consumed else 'AUTHORIZED', version, consume_id, not early),
                    )

    def test_paid_expiry_reads(self):
        from integration_gate.server import AdmitGate, DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT

        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_paid_expiry_reads_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-paid-expiry-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'input': (COMMERCE_FIXTURES / 'commerce_temporal_inputs_v1.json').relative_to(ROOT).as_posix(),
            'outcome': (COMMERCE_FIXTURES / 'commerce_temporal_receipts_v1.json').relative_to(ROOT).as_posix(),
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        inputs = self._read_handoff_source(sources['input'])['cases'][0]
        output = self._read_handoff_source(sources['outcome'])
        self.assertEqual(output['fixture'], sources['input'])
        outcomes = output['cases'][0]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('paid-reservation-expiry',) * 3)
        self.assertEqual([step['id'] for step in inputs['steps']], [
            'reservation-clock', 'show', 'hold', 'confirm', 'payment', 'cancel-paid',
            'reservation-expire', 'issue-late', 'cancel-late',
        ])
        checkpoints = {
            'payment': (False, 5, 1000000),
            'reservation-expire': (True, 6, 1900000),
            'issue-late': (True, 6, 1900000),
            'cancel-late': (True, 6, 1900000),
        }
        refusals = {
            'cancel-paid': 'COMPENSATION_UNDEFINED',
            'issue-late': 'RESERVATION_EXPIRED',
            'cancel-late': 'COMPENSATION_UNDEFINED',
        }
        self.assertEqual([item['step_id'] for item in fixture['checkpoints']], list(checkpoints))
        fixture_checkpoints = iter(fixture['checkpoints'])
        published = self._read_handoff_source(sources['binding_index'])
        gate = self._dispatch_gate(store=None)
        gate.browser_origin = None
        gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
        gate.max_body_bytes = MAX_BODY_BYTES
        gate.admit = AdmitGate(MAX_IN_FLIGHT)

        def run_inline(job, _timeout, *, read_only):
            return job()

        paid = outcomes['steps'][4]['receipt']
        self.assertEqual(inputs['steps'][6]['body']['now_ms'], paid['reservation']['expires_ms'])
        self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
        observed_reads = {}
        with patch.object(gate, 'on_core', side_effect=run_inline):
            for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
                step_id, action = step['id'], step['action']
                with self.subTest(step=step_id):
                    pointer = f'#/cases/0/steps/{number}'
                    input_ref = sources['input']['path'] + pointer + '/body'
                    self.assertEqual((golden['id'], golden['action'], golden['input_ref']),
                                     (step_id, action, input_ref))
                    before = commerce.snapshot(gate.fsm)
                    status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                        'operationId': 'op-paid-expiry-' + step_id, 'actor': 'fixture-actor',
                        'action': action, 'body': step['body'],
                    }})
                    self.assertEqual(dispatch['journalDecision'], 'inactive')
                    refusal = refusals.get(step_id)
                    self.assertEqual(step.get('expect_error'), refusal)
                    if refusal is None:
                        self._assert_outcome((status, payload), (200, golden['receipt']))
                    else:
                        self.assertEqual(golden['rejection_code'], refusal)
                        self._assert_outcome((status, payload), (422, {'error': refusal, 'rejected': True}))
                        self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                    if step_id not in checkpoints:
                        continue

                    checkpoint = next(fixture_checkpoints)
                    self.assertEqual((checkpoint['step_id'], checkpoint['action'], checkpoint['input_ref'],
                                      checkpoint['outcome_ref']),
                                     (step_id, action, input_ref, sources['outcome']['path'] + pointer))
                    expired, journal_entries, logical_time_ms = checkpoints[step_id]
                    watermark = {'journal_entries': journal_entries, 'logical_time_ms': logical_time_ms}
                    observed_reads[step_id] = self._check_paid_expiry_read_pair(
                        gate, checkpoint, published['bindings'], paid, expired, watermark,
                    )
                    if refusal is not None:
                        self._assert_outcome(observed_reads[step_id], observed_reads['reservation-expire'])

    def _check_paid_expiry_read_pair(self, gate, checkpoint, bindings, paid, expired, watermark):
        from integration_gate.constants import LOCAL_CALL_PATH

        booking = {**paid['reservation'], 'expired': expired}
        show = {field: value for field, value in paid.items() if field != 'reservation'}
        show.update(applied='view_show', logical_time_ms=watermark['logical_time_ms'])
        observations = checkpoint['observations']
        self.assertEqual(set(observations), {'get_booking', 'get_show'})
        results = {}
        for query, actor, body, position, result in (
            ('get_booking', 'buyer-1', {'reservation_id': 'reserve-1'}, 1, booking),
            ('get_show', 'organizer', {'show_id': 'show-1'}, 0, show),
        ):
            observation = observations[query]
            key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                   'path': LOCAL_CALL_PATH, 'query': query}
            self.assertEqual(observation['binding_key'], key)
            self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
            self.assertEqual([i for i, row in enumerate(bindings)
                              if all(row[field] == value for field, value in key.items())], [position])
            self.assertEqual((bindings[position]['request_subject'], bindings[position]['grants']),
                             (f'body.{next(iter(body))}', 'none'))
            request = observation['request']
            self._assert_outcome(request, {
                'operationId': f'op-paid-expiry-{checkpoint["step_id"]}-{query.replace("_", "-")}',
                'actor': actor, 'action': query, 'body': body,
            })
            before = commerce.snapshot(gate.fsm)
            status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
            after = commerce.snapshot(gate.fsm)
            self._assert_unchanged({'id': query}, before, after)
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            self.assertEqual(len(before['reservation'][1]), watermark['journal_entries'])
            self.assertEqual(observation['journal_sha256'], {
                label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in state.items()}
                for label, state in (('before', before), ('after', after))
            })
            digest_input = {'action': query, 'body': body}
            self._assert_outcome((status, response), (200, {
                **SETTLEMENT_READ_ENVELOPE, 'query': query,
                'query_digest': hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest(),
                'accepted_through': watermark, 'result': result,
            }))
            self._assert_outcome((status, response), (observation['http_status'], observation['response']))
            results[query] = response

        booking = results['get_booking']['result']
        show = results['get_show']['result']['show']
        self.assertIs(booking['expired'], expired)
        self.assertEqual((booking['phase'], booking['order_id'], booking['payment_ref'],
                          booking['amount'], booking['currency']),
                         ('PAYMENT_NOTED', 'order-1', 'ab' * 32, 10001, 'KRW'))
        self.assertEqual((booking['show_id'], show['show_id'], show['payment_ref_count']), ('show-1', 'show-1', 1))
        self.assertEqual((booking['reservation_id'], booking['slot'], booking['slot_state'],
                          booking['slot_reservation_id']), ('reserve-1', 0, 'RESERVED', 'reserve-1'))
        for field in ('issuance_id', 'right', 'slot_right_id'):
            self.assertIsNone(booking[field], field)
        self.assertEqual(show['slots'], [
            {'slot': booking['slot'], 'state': booking['slot_state'],
             'reservation_id': booking['slot_reservation_id'], 'right_id': booking['slot_right_id']},
            {'slot': 1, 'state': 'FREE', 'reservation_id': None, 'right_id': None},
        ])
        return results

    def test_resale_payment_checkpoints(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        path = COMMERCE_FIXTURES / 'commerce_resale_payment_checkpoints_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-resale-payment-checkpoints/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        for name, suffix in (('input', 'inputs'), ('outcome', 'receipts')):
            expected_path = path.with_name(f'commerce_payment_ref_scope_{suffix}_v1.json')
            self.assertEqual(sources[name]['path'], expected_path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs, outputs, transport = (
            self._read_handoff_source(sources[name]) for name in ('input', 'outcome', 'binding_index')
        )
        self.assertEqual(outputs['fixture'], sources['input'])
        source, = inputs['cases']
        golden, = outputs['cases']
        self.assertEqual((fixture['case_id'], source['id'], golden['id']), ('payment-ref-scope',) * 3)
        self.assertEqual((len(source['steps']), len(golden['steps'])), (16, 16))
        outcomes = golden['steps']
        self.assertEqual(outcomes[9]['rejection_code'], 'PAYMENT_BINDING_CONFLICT')
        self.assertEqual([point['step_id'] for point in fixture['checkpoints']],
                         ['reuse-primary', 'resale-payment', 'transfer'])
        reservation = outcomes[5]['receipt']['reservation']
        self.assertEqual((reservation['phase'], reservation['payment_ref'], reservation['issuance_id']),
                         ('ISSUED', 'ab' * 32, 'issue-1'))

        booking_key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                       'path': LOCAL_CALL_PATH, 'query': 'get_booking'}
        matches = [i for i, row in enumerate(transport['bindings'])
                   if all(row[field] == value for field, value in booking_key.items())]
        self.assertEqual(matches, [1])
        booking_binding = transport['bindings'][1]
        self.assertEqual((booking_binding['request_subject'], booking_binding['grants']),
                         ('body.reservation_id', 'none'))
        profile, = (row for row in transport['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))
        openapi, listing_contracts = self._release_replay_read_contracts(transport, ((11, 'get_listing'),))
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'settlement', 'admission', 'credit'})

        def check_journal_hashes(observation, before, after):
            self.assertEqual(observation['journal_sha256'], {
                label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in snapshot.items()}
                for label, snapshot in (('before', before), ('after', after))
            })

        for position, (step, outcome) in enumerate(zip(source['steps'], outcomes, strict=True)):
            input_ref = f"{sources['input']['path']}#/cases/0/steps/{position}/body"
            self._dispatch_issuance_history_step(gate, step, outcome, input_ref)
            if position not in (9, 10, 11):
                continue
            with self.subTest(checkpoint=step['id']):
                checkpoint = fixture['checkpoints'][position - 9]
                self.assertEqual((checkpoint['step_id'], checkpoint['action'], checkpoint['input_ref']),
                                 (step['id'], step['action'], input_ref))
                self.assertEqual(checkpoint['write_outcome_refs'], {
                    outcomes[i]['id']: f"{sources['outcome']['path']}#/cases/0/steps/{i}/"
                                       + ('rejection_code' if i == 9 else 'receipt')
                    for i in (4, 5, 8, *range(9, position + 1))
                })
                observations = checkpoint['observations']
                self.assertEqual(set(observations), {'get_booking', 'get_listing'})
                booking = observations['get_booking']
                self.assertEqual(booking['binding_key'], booking_key)
                self.assertEqual(booking['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/1')
                query_input = {'action': 'get_booking', 'body': {'reservation_id': 'reserve-1'}}
                request = {'operationId': f"op-resale-payment-checkpoints-{step['id']}",
                           'actor': 'buyer-1', **query_input}
                self._assert_outcome(booking['request'], request)
                before = commerce.snapshot(gate.fsm)
                status, response, dispatch = self._route_read(gate, 'POST', LOCAL_CALL_PATH, request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged(step, before, after)
                check_journal_hashes(booking, before, after)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self.assertEqual(len(before['reservation'][1]), 6)
                self._assert_outcome((status, response), (200, {
                    **SETTLEMENT_READ_ENVELOPE, 'query': 'get_booking',
                    'query_digest': hashlib.sha256(commerce.canonical(query_input).encode()).hexdigest(),
                    'accepted_through': {'journal_entries': 6, 'logical_time_ms': 1000000},
                    'result': reservation,
                }))
                self._assert_outcome((status, response), (booking['http_status'], booking['response']))

                receipt = outcomes[8 if position == 9 else position]['receipt']
                listing = receipt['listing']
                expected = (
                    ('LISTED', None, 'buyer-1', 1, None, False),
                    ('PAYMENT_NOTED', 'cd' * 32, 'buyer-1', 1, None, False),
                    ('TRANSFERRED', 'cd' * 32, 'buyer-2', 2, 'transfer-1', True),
                )[position - 9]
                self._assert_outcome(tuple(listing[field] for field in (
                    'phase', 'payment_ref', 'holder_role', 'current_version', 'transfer_id', 'ownership_transferred',
                )), expected)
                listing_read = observations['get_listing']
                self._check_release_replay_read(
                    gate, listing_read, {'actor': 'buyer-1', 'listing_id': 'list-1'},
                    listing, position - 6, listing_contracts['get_listing'], openapi, logical_time_ms=1000000,
                )
                check_journal_hashes(listing_read, after, commerce.snapshot(gate.fsm))

    def test_resale_payment_recovery(self):
        path = COMMERCE_FIXTURES / 'commerce_resale_payment_recovery_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-resale-payment-recovery/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        for name, suffix in (('input', 'inputs'), ('outcome', 'receipts')):
            source_path = path.with_name(f'commerce_payment_ref_scope_{suffix}_v1.json')
            self.assertEqual(sources[name]['path'], source_path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs, outputs, transport = (
            self._read_handoff_source(sources[name]) for name in ('input', 'outcome', 'binding_index')
        )
        source, = inputs['cases']
        golden, = outputs['cases']
        self.assertEqual(outputs['fixture'], sources['input'])
        self.assertEqual((fixture['case_id'], source['id'], golden['id']), ('payment-ref-scope',) * 3)
        steps, outcomes = source['steps'], golden['steps']
        self.assertEqual([step['id'] for step in steps[8:12]], ['list', 'reuse-primary', 'resale-payment', 'transfer'])
        self.assertEqual(outcomes[9]['rejection_code'], 'PAYMENT_BINDING_CONFLICT')
        input_steps = sources['input']['path'] + '#/cases/0/steps'
        self.assertEqual(fixture['input_ref'], outcomes[10]['input_ref'])
        self.assertEqual(fixture['input_ref'], f'{input_steps}/10/body')
        envelope = fixture['envelope']
        self._assert_outcome(envelope, {
            'operationId': 'op-issuance-history-resale-payment', 'actor': 'fixture-actor',
            'action': 'resale_observe_resale_payment', 'body': steps[10]['body'],
        })
        body = envelope['body']
        self.assertEqual((body['idempotency_key'], body['listing_id'], body['buyer_role'], body['payment_ref']),
                         ('resale-payment', 'list-1', 'buyer-2', 'cd' * 32))
        identity = fixture['recovery_request']
        self._assert_outcome(identity, {
            'actor': envelope['actor'], 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'listing_id', 'id': 'list-1'},
        })
        receipt = outcomes[10]['receipt']
        receipt_ref = sources['outcome']['path'] + '#/cases/0/steps/10/receipt'
        openapi, contracts = self._release_replay_read_contracts(
            transport, ((15, 'get_operation_recovery'), (11, 'get_listing'), (12, 'get_right')),
        )
        recovery = contracts['get_operation_recovery']

        for case, fault in zip(fixture['cases'], ('before_dispatch', 'after_dispatch'), strict=True):
            with self.subTest(fault_point=fault):
                accepted = fault == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']), ('loss-' + fault.replace('_', '-'), fault))
                self.assertEqual(case['caller_observation_ref'], path.relative_to(ROOT).as_posix() + '#/expected_caller')
                gate = self._enable_inline_reads(self._dispatch_gate(store=None))
                for i, (step, outcome) in enumerate(zip(steps[:10], outcomes[:10], strict=True)):
                    self._dispatch_issuance_history_step(gate, step, outcome, f'{input_steps}/{i}/body')
                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                self.assertEqual(len(before['resale'][1]), 3)
                self.assertEqual(before['admission'][1], [])
                first_receipt = None

                def drop_reply(request):
                    nonlocal first_receipt
                    if accepted:
                        status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': request})
                        self._assert_outcome((status, payload), (200, receipt))
                        self.assertEqual(dispatch['journalDecision'], 'inactive')
                        first_receipt = commerce.canonical(payload).encode('utf-8')
                    raise TimeoutError('resale payment reply lost')

                send = Mock(side_effect=drop_reply)
                with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                    with self.assertRaisesRegex(TimeoutError, 'resale payment reply lost'):
                        send(deepcopy(envelope))
                    send.assert_called_once_with(envelope)
                    self._assert_outcome(fixture['expected_caller'], {
                        'operationId': envelope['operationId'], 'idempotency_key': body['idempotency_key'],
                        'attempts': send.call_count, 'outcome': 'UNKNOWN', 'receipt': None,
                        'follow_up_calls': send.call_count - 1,
                    })
                    after = commerce.snapshot(gate.fsm)
                    evidence = case['producer_evidence']
                    self.assertEqual(dispatch.call_count, int(accepted))
                    self._assert_outcome(evidence, {
                        'dispatches': dispatch.call_count,
                        'hidden_receipt_ref': receipt_ref if first_receipt is not None else None,
                        'journal_delta': {name: len(journal) - len(before[name][1])
                                          for name, (_, journal) in after.items()},
                        'appended_journal_entries': {
                            'resale': [{key: after['resale'][1][-1][key]
                                        for key in ('op', 'subject_id', 'idempotency_key')}],
                        } if accepted else {},
                    })
                    if accepted:
                        spec = self.catalogue.fsm['commands'][envelope['action']]
                        commerce.check_journal(self, spec, body, before, after, {'resale': 1})
                    else:
                        self._assert_unchanged(case, before, after)

                    observations = case['observations']
                    names = {'request-cut', 'get_listing', 'get_right'}
                    if accepted:
                        names.add('recover-first-receipt')
                    self.assertEqual(observations.keys(), names)
                    request = {**identity, 'request_cut': True}
                    point = observations['request-cut']
                    if accepted:
                        through = self._check_release_replay_read(
                            gate, point, request, {'status': 'CUT_AVAILABLE', 'retry_granted': False},
                            4, recovery, openapi, logical_time_ms=1000000,
                        )
                        lookup = deepcopy(observations['recover-first-receipt'])
                        self.assertEqual(lookup['receipt_ref'], receipt_ref)
                        self.assertEqual(lookup['through_from'],
                                         {'step': 'request-cut', 'response_pointer': '/accepted_through'})
                        self._assert_outcome(lookup['request'], identity)
                        live_request = {**identity, 'through': through}
                        lookup['request'] = live_request
                        response = lookup['response']
                        self.assertEqual(response['query_digest'], '<request-digest>')
                        digest_input = {'query': 'get_operation_recovery', 'input': live_request}
                        response['query_digest'] = hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest()
                        response['body']['receipt'] = json.loads(first_receipt)
                        # Compare the live reply with both the withheld bytes and the pinned source receipt.
                        echoed_cut = self._check_release_replay_read(
                            gate, lookup, live_request, {'status': 'ACCEPTED', 'retry_granted': False,
                                                         'receipt': receipt},
                            4, recovery, openapi, logical_time_ms=1000000,
                        )
                        self.assertEqual(echoed_cut, through)
                    else:
                        key, binding_ref, request_schema, response_schema = recovery
                        self.assertEqual(point['binding_key'], key)
                        self.assertEqual(point['binding_ref'], binding_ref)
                        self._assert_outcome(point['request'], request)
                        self.assertTrue(self._matches_schema(request_schema, request, openapi))
                        status, result, read = self._route_read(gate, key['method'], key['path'], request)
                        self._assert_unchanged({'id': 'request-cut'}, after, commerce.snapshot(gate.fsm))
                        self.assertEqual(read['journalDecision'], 'read_only')
                        self.assertTrue(self._matches_schema(response_schema, result, openapi))
                        self._assert_outcome((status, result), (200, {'status': 'UNKNOWN', 'retry_granted': False}))
                        self._assert_outcome((status, result), (point['http_status'], point['response']))

                    views = outcomes[9 + accepted]['diagnostic_snapshot']
                    listing, right = views['listing'], views['resale_right']
                    self._assert_outcome([listing[key] for key in (
                        'listing_id', 'right_id', 'phase', 'payment_ref', 'holder_role', 'current_version',
                        'transfer_id', 'ownership_transferred',
                    )], ['list-1', 'issue-1', 'PAYMENT_NOTED' if accepted else 'LISTED',
                         body['payment_ref'] if accepted else None, 'buyer-1', 1, None, False])
                    self._assert_outcome([right['right'][key] for key in ('right_id', 'holder_role', 'version')],
                                         ['issue-1', 'buyer-1', 1])
                    for query, request, view in (
                        ('get_listing', {'actor': 'buyer-1', 'listing_id': 'list-1'}, listing),
                        ('get_right', {'actor': 'buyer-1', 'right_id': 'issue-1'}, right),
                    ):
                        self._check_release_replay_read(
                            gate, observations[query], request, view, 3 + accepted,
                            contracts[query], openapi, logical_time_ms=1000000,
                        )
                    self.assertEqual(dispatch.call_count, int(accepted))
                    send.assert_called_once_with(envelope)

    def test_competing_resale_buyer(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        path = COMMERCE_FIXTURES / 'commerce_competing_resale_buyer_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-competing-resale-buyer/1')
        self.assertEqual(fixture['case_id'], 'competing-resale-buyer')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        for name, suffix in (('input', 'inputs'), ('outcome', 'receipts')):
            expected_path = path.with_name(f'commerce_resale_buyer_release_{suffix}_v1.json')
            self.assertEqual(sources[name]['path'], expected_path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs, outputs, transport = (
            self._read_handoff_source(sources[name]) for name in ('input', 'outcome', 'binding_index')
        )
        self.assertEqual(outputs['fixture'], sources['input'])
        source, = inputs['cases']
        golden, = outputs['cases']
        self.assertEqual((source['id'], golden['id']), ('resale-buyer-release',) * 2)
        input_steps, outcome_steps = source['steps'], golden['steps']
        input_prefix = f"{sources['input']['path']}#/cases/0/steps"
        outcome_prefix = f"{sources['outcome']['path']}#/cases/0/steps"
        self._assert_outcome(fixture['source_prefix'], {
            'input_steps_ref': input_prefix, 'outcome_steps_ref': outcome_prefix, 'through_step': 8,
        })
        self.assertEqual((input_steps[8]['id'], input_steps[9]['id']), ('list', 'resale-hold'))

        openapi, contracts = self._release_replay_read_contracts(
            transport, ((11, 'get_listing'), (12, 'get_right')),
        )
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'settlement', 'admission', 'credit'})
        for i, (step, outcome) in enumerate(zip(input_steps[:9], outcome_steps[:9], strict=True)):
            self._dispatch_issuance_history_step(gate, step, outcome, f'{input_prefix}/{i}/body')

        fixture_ref = path.relative_to(ROOT).as_posix()
        outcome_refs = {'list': f'{outcome_prefix}/8/receipt'}
        receipt = outcome_steps[8]['receipt']
        issued_right = receipt['right']
        expectations = (
            ('hold-before-recipient', 9, 'buyer-3', {'buyer_role': 'buyer-3', 'hold_id': 'hold-3'},
             'RECIPIENT_MISMATCH', 'LISTED', 3),
            ('recipient-hold', 9, 'buyer-2', {}, None, 'BUY_HELD', 4),
            ('competing-hold', 9, 'buyer-3', {'buyer_role': 'buyer-3', 'hold_id': 'hold-4'},
             'BUYER_HOLD_LOCKED', 'BUY_HELD', 4),
            ('competing-payment', 14, 'buyer-3', {'buyer_role': 'buyer-3', 'payment_ref': 'ef' * 32},
             'BUYER_MISMATCH', 'BUY_HELD', 4),
            ('recipient-payment', 14, 'buyer-2', {}, None, 'PAYMENT_NOTED', 5),
            ('transfer', 15, 'buyer-2', {}, None, 'TRANSFERRED', 6),
        )
        for i, (step, point, expected) in enumerate(
            zip(fixture['steps'], fixture['checkpoints'], expectations, strict=True)
        ):
            step_id, template, actor, overrides, error, phase, entries = expected
            with self.subTest(step=step_id):
                action = input_steps[template]['action']
                body = dict(input_steps[template]['body'], **overrides)
                body['idempotency_key'] = f'competing-resale-{step_id}'
                envelope = step['envelope']
                self._assert_outcome(envelope, {
                    'operationId': f'op-competing-resale-{step_id}', 'actor': actor, 'action': action, 'body': body,
                })
                kind = 'rejection' if error else 'receipt'
                self.assertEqual(set(step), {'id', 'envelope', 'http_status', kind})
                self.assertEqual(step['id'], step_id)
                outcome_refs[step_id] = f'{fixture_ref}#/steps/{i}/{kind}'
                self.assertEqual(set(point), {'step_id', 'input_ref', 'write_outcome_refs', 'observations'})
                self.assertEqual((point['step_id'], point['input_ref']),
                                 (step_id, f'{fixture_ref}#/steps/{i}/envelope'))
                self.assertEqual(point['write_outcome_refs'], outcome_refs)

                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._route_read(gate, 'POST', LOCAL_CALL_PATH, envelope)
                after = commerce.snapshot(gate.fsm)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self._assert_outcome((status, payload), (step['http_status'], step[kind]))
                if error:
                    self._assert_outcome((status, payload), (422, {'error': error, 'rejected': True}))
                    self._assert_unchanged(step, before, after)
                else:
                    self.assertEqual(status, 200)
                    self.assertIs(payload['duplicate'], False)
                    commerce.check_journal(self, self.catalogue.fsm['commands'][action], body, before, after,
                                           {'resale': 1})
                    receipt = payload
                self.assertEqual(len(after['resale'][1]), entries)

                listing, right = receipt['listing'], receipt['right']
                transferred = phase == 'TRANSFERRED'
                held = phase in ('BUY_HELD', 'PAYMENT_NOTED')
                holder, version = ('buyer-2', 2) if transferred else ('buyer-1', 1)
                self._assert_outcome({key: listing[key] for key in (
                    'listing_id', 'right_id', 'seller_role', 'recipient_role', 'phase', 'buyer_role', 'hold_id',
                    'holder_role', 'current_version', 'amount', 'payment_ref', 'transfer_id', 'ownership_transferred',
                )}, {
                    'listing_id': 'list-1', 'right_id': 'issue-1', 'seller_role': 'buyer-1',
                    'recipient_role': 'buyer-2', 'phase': phase, 'buyer_role': 'buyer-2' if held else None,
                    'hold_id': 'hold-1' if held else None, 'holder_role': holder, 'current_version': version,
                    'amount': 10001, 'payment_ref': 'cd' * 32 if phase in ('PAYMENT_NOTED', 'TRANSFERRED') else None,
                    'transfer_id': 'transfer-1' if transferred else None, 'ownership_transferred': transferred,
                })
                self._assert_outcome(tuple(right[key] for key in ('right_id', 'holder_role', 'version', 'generation')),
                                     ('issue-1', holder, version, 1))
                if not transferred:
                    self._assert_outcome(right, issued_right)

                observations = point['observations']
                self.assertEqual(set(observations), set(contracts))
                right_body = observations['get_right']['response']['body']
                ticket = right_body['ticket']
                identity_fields = ('right_id', 'show_id', 'slot', 'holder_role', 'version')
                self._assert_outcome(tuple(ticket[key] for key in identity_fields),
                                     tuple(right[key] for key in identity_fields))
                self.assertEqual((ticket['active_listing_id'], ticket['sale_phase']),
                                 (None, None) if transferred else ('list-1', phase))
                listing_cut = self._check_release_replay_read(
                    gate, observations['get_listing'], {'actor': 'buyer-1', 'listing_id': 'list-1'},
                    listing, entries, contracts['get_listing'], openapi, logical_time_ms=1000000,
                )
                right_cut = self._check_release_replay_read(
                    gate, observations['get_right'], {'actor': holder, 'right_id': 'issue-1'},
                    dict(right_body, right=right), entries, contracts['get_right'], openapi, logical_time_ms=1000000,
                )
                self.assertEqual(listing_cut, right_cut)

    def test_cross_show_payment_reads(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        path = COMMERCE_FIXTURES / 'commerce_cross_show_payment_reads_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-cross-show-payment-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        for name, suffix in (('input', 'inputs'), ('outcome', 'receipts')):
            expected_path = path.with_name(f'commerce_payment_ref_scope_{suffix}_v1.json')
            self.assertEqual(sources[name]['path'], expected_path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs, outcomes, transport = (
            self._read_handoff_source(sources[name]) for name in ('input', 'outcome', 'binding_index')
        )
        self.assertEqual(outcomes['fixture'], sources['input'])
        source, = inputs['cases']
        golden, = outcomes['cases']
        self.assertEqual((fixture['case_id'], source['id'], golden['id']), ('payment-ref-scope',) * 3)
        self.assertEqual((len(source['steps']), len(golden['steps'])), (16, 16))
        refused = golden['steps'][9]
        self.assertEqual((refused['id'], refused['rejection_code']), ('reuse-primary', 'PAYMENT_BINDING_CONFLICT'))
        checkpoint, = fixture['checkpoints']
        payment = golden['steps'][15]
        self.assertEqual((checkpoint['step_id'], checkpoint['action']), (payment['id'], payment['action']))
        self.assertEqual((payment['id'], payment['action']), ('payment-2', 'reservation_observe_payment'))
        self.assertEqual(checkpoint['input_ref'], payment['input_ref'])
        self.assertEqual(checkpoint['write_outcome_refs'], {
            step_id: f"{sources['outcome']['path']}#/cases/0/steps/{position}/receipt"
            for step_id, position in (('payment', 4), ('issue', 5), ('resale-payment', 10),
                                      ('transfer', 11), ('payment-2', 15))
        })

        gate = self._dispatch_gate(store=None)
        for position, (step, outcome) in enumerate(zip(source['steps'], golden['steps'], strict=True)):
            self._dispatch_issuance_history_step(
                gate, step, outcome, f"{sources['input']['path']}#/cases/0/steps/{position}/body",
            )
        self._enable_inline_reads(gate, resale_only=False)

        key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
               'path': LOCAL_CALL_PATH, 'query': 'get_booking'}
        matches = [i for i, row in enumerate(transport['bindings'])
                   if all(row[field] == value for field, value in key.items())]
        self.assertEqual(matches, [1])
        binding = transport['bindings'][1]
        self.assertEqual((binding['request_subject'], binding['grants']), ('body.reservation_id', 'none'))
        observations = checkpoint['observations']
        self.assertEqual(set(observations), {'reserve-1', 'reserve-2'})
        for name, actor, view, show, order, phase, issuance in (
            ('reserve-1', 'buyer-1', 'reservation', 'show-1', 'order-1', 'ISSUED', 'issue-1'),
            ('reserve-2', 'buyer-3', 'reservation_2', 'show-2', 'order-2', 'PAYMENT_NOTED', None),
        ):
            with self.subTest(reservation=name):
                observation = observations[name]
                self.assertEqual(observation['binding_key'], key)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/1')
                query_input = {'action': key['query'], 'body': {'reservation_id': name}}
                request = observation['request']
                self._assert_outcome(request, {'operationId': f'op-cross-show-payment-{name}',
                                               'actor': actor, **query_input})
                before = commerce.snapshot(gate.fsm)
                status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'settlement', 'admission', 'credit'})
                self._assert_unchanged({'id': name}, before, after)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self.assertEqual(len(before['reservation'][1]), 10)
                self.assertEqual(observation['journal_sha256'], {
                    label: {machine: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for machine, (_, journal) in snapshot.items()}
                    for label, snapshot in (('before', before), ('after', after))
                })
                self._assert_outcome((status, response), (200, {
                    **SETTLEMENT_READ_ENVELOPE, 'query': key['query'],
                    'query_digest': hashlib.sha256(commerce.canonical(query_input).encode()).hexdigest(),
                    'accepted_through': {'journal_entries': 10, 'logical_time_ms': 1000000},
                    'result': payment['diagnostic_snapshot'][view],
                }))
                self._assert_outcome((status, response), (observation['http_status'], observation['response']))
                result = response['result']
                self._assert_outcome(tuple(result[field] for field in (
                    'reservation_id', 'show_id', 'order_id', 'phase', 'issuance_id',
                    'payment_ref', 'amount', 'slot', 'admission_id', 'consume_id',
                )), (name, show, order, phase, issuance, 'ab' * 32, 10001, 0, None, None))

    def test_issuance_collision_reads(self):
        from integration_gate.constants import DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT
        from readiness.policy import AdmitGate

        path = COMMERCE_FIXTURES / 'commerce_issuance_collision_reads_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-issuance-collision-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        for key, suffix in (('input', 'inputs'), ('outcome', 'receipts')):
            expected_path = path.with_name(f'commerce_cross_order_issuance_{suffix}_v1.json')
            self.assertEqual(sources[key]['path'], expected_path.relative_to(ROOT).as_posix())
        self.assertEqual(sources['binding_index']['path'], COMMERCE_READ_TRANSPORT)
        inputs, outcomes, transport = (
            self._read_handoff_source(sources[key]) for key in ('input', 'outcome', 'binding_index')
        )
        self.assertEqual(outcomes['fixture'], sources['input'])
        self.assertEqual(outcomes['sources'], inputs['sources'])
        history_input, history_output = inputs['sources']
        for pin, suffix in ((history_input, 'inputs'), (history_output, 'receipts')):
            expected_path = path.with_name(f'commerce_payment_ref_scope_{suffix}_v1.json')
            self.assertEqual(pin['path'], expected_path.relative_to(ROOT).as_posix())
        history, = self._read_handoff_source(history_input)['cases']
        history_receipts = self._read_handoff_source(history_output)
        self.assertEqual(history_receipts['fixture'], history_input)
        history_outcomes, = history_receipts['cases']
        self.assertEqual((history['id'], history_outcomes['id']), ('payment-ref-scope',) * 2)
        steps, receipts = history['steps'], history_outcomes['steps']
        self.assertEqual((len(steps), len(receipts)), (16, 16))
        self.assertEqual((steps[9]['id'], receipts[9]['rejection_code']),
                         ('reuse-primary', 'PAYMENT_BINDING_CONFLICT'))
        payment = steps[-1]
        self.assertEqual((payment['id'], payment['action']), ('payment-2', 'reservation_observe_payment'))
        checkpoint = {
            'case_id': history['id'], 'step_id': payment['id'], 'action': payment['action'],
            'input_ref': history_input['path'] + '#/cases/0/steps/15/body',
            'outcome_ref': history_output['path'] + '#/cases/0/steps/15',
        }
        self.assertEqual(inputs['checkpoint'], checkpoint)
        self.assertEqual(outcomes['checkpoint'], checkpoint)

        for i, (case, branch_input, branch_outcome, branch) in enumerate(zip(
            fixture['cases'], inputs['cases'], outcomes['cases'],
            ('distinct-issuance', 'issuance-collision'), strict=True,
        )):
            with self.subTest(branch=branch):
                self.assertEqual((case['id'], branch_input['id'], branch_outcome['id']), (branch,) * 3)
                step, = branch_input['steps']
                outcome, = branch_outcome['steps']
                self.assertEqual((step['id'], step['action']), ('issue-order-2', 'reservation_issue'))
                input_ref = sources['input']['path'] + f'#/cases/{i}/steps/0/body'
                self.assertEqual((case['step_id'], case['action'], case['input_ref'], case['outcome_ref']), (
                    step['id'], step['action'], input_ref, sources['outcome']['path'] + f'#/cases/{i}/steps/0',
                ))
                collision = branch == 'issuance-collision'
                self.assertEqual(outcome.get('rejection_code'), 'ISSUANCE_BINDING_CONFLICT' if collision else None)
                gate = self._dispatch_gate(store=None)
                for j, (prior, receipt) in enumerate(zip(steps, receipts, strict=True)):
                    self._dispatch_issuance_history_step(
                        gate, prior, receipt, history_input['path'] + f'#/cases/0/steps/{j}/body',
                    )
                self._dispatch_issuance_history_step(gate, step, outcome, input_ref)

                # Local-call uses the ordinary dispatch lane. The resale route uses the read-only lane.
                gate.browser_origin = None
                gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
                gate.max_body_bytes = MAX_BODY_BYTES
                gate.admit = AdmitGate(MAX_IN_FLIGHT)
                with patch.object(gate, 'on_core', side_effect=lambda job, _timeout, *, read_only: job()):
                    booking, right = self._check_issuance_collision_reads(gate, case, transport, collision)

                views = outcome['diagnostic_snapshot']['views']
                self._assert_outcome(booking, views['reservation_2'])
                self._assert_outcome(right, views['resale_right'])
                self.assertEqual(
                    (booking['reservation_id'], booking['order_id'], booking['buyer_role'], booking['payment_ref'],
                     booking['show_id'], booking['slot'], booking['slot_reservation_id'], booking['consume_id']),
                    ('reserve-2', 'order-2', 'buyer-3', payment['body']['payment_ref'], 'show-2', 0, 'reserve-2', None),
                )
                self.assertEqual((booking['phase'], booking['slot_state'], booking['issuance_id'],
                                  booking['slot_right_id']),
                                 ('PAYMENT_NOTED', 'RESERVED', None, None) if collision else
                                 ('ISSUED', 'ISSUED', 'issue-2', 'issue-2'))
                if collision:
                    self.assertIsNone(booking['right'])
                else:
                    issued = booking['right']
                    self.assertEqual(tuple(issued[key] for key in ('right_id', 'holder_role', 'show_id',
                                                                   'state', 'version')),
                                     ('issue-2', 'buyer-3', 'show-2', 'ACTIVE', 1))
                ticket = right['ticket']
                self.assertEqual(tuple(ticket[key] for key in ('reservation_id', 'right_id', 'holder_role',
                                                               'show_id', 'version')),
                                 ('reserve-1', 'issue-1', 'buyer-2', 'show-1', 2))
                self.assertIsNone(views['reservation']['consume_id'])
                self.assertIsNone(views['reservation_2']['consume_id'])
                for machine in ('reservation', 'admission'):
                    self.assertNotIn('consume', [entry['op'] for entry in gate.fsm.machines[machine].export_journal()])

    def _dispatch_issuance_history_step(self, gate, step, outcome, input_ref):
        step_id, action = step['id'], step['action']
        self.assertEqual((outcome['id'], outcome['action'], outcome['input_ref']), (step_id, action, input_ref))
        refusal = step.get('expect_error')
        self.assertEqual(outcome.get('rejection_code'), refusal)
        expected = (422, {'error': refusal, 'rejected': True}) if refusal else (200, outcome['receipt'])
        before = commerce.snapshot(gate.fsm)
        with self.subTest(step=step_id):
            status, response, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                'operationId': 'op-issuance-history-' + step_id, 'actor': 'fixture-actor',
                'action': action, 'body': step['body'],
            }})
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            self._assert_outcome((status, response), expected)
            if refusal:
                self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))

    def _check_issuance_collision_reads(self, gate, case, transport, collision):
        observations = case['observations']
        self.assertEqual(set(observations), {'get_booking', 'right-buyer-2', 'right-buyer-3'})
        results = {}
        for name, position, actor, status in (
            ('get_booking', 1, 'buyer-3', 200),
            ('right-buyer-2', 12, 'buyer-2', 200),
            ('right-buyer-3', 12, 'buyer-3', 404),
        ):
            with self.subTest(read=name):
                observation = observations[name]
                binding = transport['bindings'][position]
                key = {field: binding[field] for field in ('manifest_sha256', 'method', 'path', 'query')}
                self.assertEqual(observation['binding_key'], key)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                self.assertEqual(sum(all(row[k] == v for k, v in key.items()) for row in transport['bindings']), 1)
                query = key['query']
                if name == 'get_booking':
                    request = {
                        'operationId': f"op-issuance-{case['id']}-get-booking",
                        'actor': actor, 'action': 'get_booking', 'body': {'reservation_id': 'reserve-2'},
                    }
                    digest_input = {'action': query, 'body': request['body']}
                    machine, count = 'reservation', 10 if collision else 11
                else:
                    request = {'actor': actor, 'right_id': 'issue-1'}
                    digest_input = {'query': query, 'input': request}
                    machine, count = 'resale', 5
                self._assert_outcome(observation['request'], request)
                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                observed_status, response, dispatch = self._route_read(
                    gate, key['method'], key['path'], observation['request'],
                )
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': name}, before, after)
                self.assertEqual(observation['journal_sha256'], {
                    label: {source: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for source, (_, journal) in state.items()}
                    for label, state in (('before', before), ('after', after))
                })
                self.assertEqual(dispatch['journalDecision'], 'inactive' if machine == 'reservation' else 'read_only')
                self.assertEqual((observed_status, observation['http_status']), (status, status))
                expected = deepcopy(observation['response'])
                if status == 200:
                    self.assertEqual(response['query_digest'], hashlib.sha256(
                        commerce.canonical(digest_input).encode()).hexdigest())
                    cut = response['accepted_through']
                    self.assertEqual((cut['journal_entries'], len(before[machine][1])), (count, count))
                    self.assertEqual(cut['logical_time_ms'], json.loads(before[machine][0])['logical_time_ms'])
                    if machine == 'resale':
                        self.assertEqual(cut['source'], machine)
                        self.assertRegex(cut['generation'], r'^[0-9a-f]{32}$')
                        self.assertTrue(gate.resale_reads._covers(cut, cut))
                        for field in ('generation', 'token'):
                            self.assertEqual(expected['accepted_through'][field], '<process-local>')
                            expected['accepted_through'][field] = cut[field]
                else:
                    self._assert_outcome(response, {'error': 'NOT_FOUND', 'rejected': True})
                self._assert_outcome(response, expected)
                results[name] = response
        return results['get_booking']['result'], results['right-buyer-2']['body']

    def test_cross_ticket_admission_id(self):
        path = COMMERCE_FIXTURES / 'commerce_cross_ticket_admission_id_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-cross-ticket-admission-id/1')
        self.assertEqual(fixture['case_id'], 'cross-ticket-admission-id')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'journey': commerce.INPUTS,
            'two_gate': path.with_name('commerce_two_gate_admission_inputs_v1.json').relative_to(ROOT).as_posix(),
            'binding_index': COMMERCE_READ_TRANSPORT,
        })
        journey, two_gate, transport = (
            self._read_handoff_source(sources[name]) for name in ('journey', 'two_gate', 'binding_index')
        )
        profile, = (row for row in transport['profiles']
                    if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))
        manifest = self._pinned_json(profile['manifest_path'], READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual(manifest['profile_revision'], 'read-model-reference-1')
        self.assertEqual([row['status'] for row in transport['pending_product_reads']], ['NOT_BOUND'] * 7)

        setup_ids = ('reservation-clock', 'register-show', 'reserve-A', 'reserve-B', 'order-A', 'order-B',
                     'payment-A', 'payment-B', 'issue-A', 'issue-B', 'admission-clock')
        checkpoint_ids = ('authorize-A', 'authorize-B-conflict', 'consume-A')
        steps = fixture['steps']
        self.assertEqual(tuple(step['id'] for step in steps), setup_ids + ('adopt-A', 'adopt-B') + checkpoint_ids)
        self.assertEqual(tuple(row['step_id'] for row in fixture['checkpoints']), checkpoint_ids)
        checkpoints = {row['step_id']: row for row in fixture['checkpoints']}
        envelopes = {step['id']: step['envelope'] for step in steps}
        self.assertEqual(len({envelope['operationId'] for envelope in envelopes.values()}), len(steps))
        self.assertEqual(len({envelope['body']['idempotency_key'] for envelope in envelopes.values()}), len(steps))
        originals = {step['id']: step for step in journey['steps']}
        for name in setup_ids:
            self._assert_outcome(
                (envelopes[name]['action'], envelopes[name]['body']),
                (originals[name]['action'], originals[name]['body']),
            )
        authorization = envelopes['authorize-A']['body']
        template = two_gate['cases'][0]['steps'][0]['body']
        self.assertEqual(envelopes['authorize-A']['action'], 'admission_authorize_admission')
        self.assertEqual(envelopes['authorize-B-conflict']['action'], 'admission_authorize_admission')
        self.assertEqual(envelopes['consume-A']['action'], 'admission_consume')
        self._assert_outcome(authorization, dict(template, admission_id='admit-A', right_id='issue-A',
                                                 holder_role='buyer-A', idempotency_key='key-authorize-A'))
        self._assert_outcome(envelopes['authorize-B-conflict']['body'], dict(
            authorization, right_id='issue-B', holder_role='buyer-B', idempotency_key='key-authorize-B-conflict',
        ))
        consume_binding = {key: authorization[key] for key in ('right_id', 'version', 'gate_role', 'request')}
        self._assert_outcome(envelopes['consume-A']['body'],
                             dict(consume_binding, consume_id='consume-A', idempotency_key='key-consume-A'))

        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
        receipts, reads = {}, {}
        for step in steps:
            name = step['id']
            with self.subTest(step=name):
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, step)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                after = commerce.snapshot(gate.fsm)
                if name == 'authorize-B-conflict':
                    rejection = {'error': 'ADMISSION_BINDING_CONFLICT', 'rejected': True}
                    self._assert_outcome((status, payload), (422, rejection))
                    self._assert_outcome((step['http_status'], step['rejection']), (422, rejection))
                    self._assert_unchanged(step, before, after)
                else:
                    self.assertEqual((status, step['http_status']), (200, 200))
                    self._assert_outcome(payload, step['receipt'])
                    self.assertIs(payload['duplicate'], False)
                    receipts[name] = payload
                if name in ('adopt-A', 'adopt-B'):
                    ticket = name[-1]
                    issued = receipts[f'issue-{ticket}']['reservation']
                    body = dict(originals['adopt-B']['body'], right_id=issued['right']['right_id'],
                                idempotency_key=f'key-{name}')
                    for key in ('reservation_id', 'slot', 'buyer_role', 'expires_ms', 'order_id', 'amount',
                                'quote_ref', 'payment_ref'):
                        body[key] = issued[key]
                    self._assert_outcome((step['envelope']['action'], step['envelope']['body']),
                                         ('admission_adopt_issued', body))
                    credential = payload['credential']
                    self.assertEqual((credential['phase'], credential['version']), ('ELIGIBLE', 1))
                    self.assertEqual(credential['right_id'], issued['right']['right_id'])
                if name == 'consume-A':
                    self._check_cross_ticket_consume_append(step, payload, before, after)
                if name in checkpoints:
                    outcomes = {'A': (None, 'consume-A', 'gate-1') if name == 'consume-A'
                                else ('admit-A', None, 'gate-1'), 'B': (None, None, None)}
                    reads[name] = self._check_cross_ticket_reads(
                        gate, checkpoints[name], transport['bindings'], receipts, outcomes,
                    )

        self.assertNotEqual(receipts['payment-A']['reservation']['payment_ref'],
                            receipts['payment-B']['reservation']['payment_ref'])
        self._assert_outcome(reads['authorize-B-conflict'], reads['authorize-A'])
        for label in ('booking-B', 'admission-B'):
            self._assert_outcome(reads['consume-A'][label]['result'], reads['authorize-B-conflict'][label]['result'])

    def test_cross_listing_transfer_id(self):
        from integration_gate.schema import parse_envelope

        path = COMMERCE_FIXTURES / 'commerce_cross_listing_transfer_id_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-cross-listing-transfer-id/1')
        self.assertEqual(fixture['case_id'], 'cross-listing-transfer-id')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        setup_path = path.with_name('commerce_cross_ticket_admission_id_v1.json').relative_to(ROOT).as_posix()
        sources = fixture['sources']
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'setup': setup_path, 'journey': commerce.INPUTS, 'binding_index': COMMERCE_READ_TRANSPORT,
        })
        setup_doc = self._read_handoff_source(sources['setup'])
        self.assertEqual(fixture['setup_refs'], [f'{setup_path}#/steps/{i}' for i in range(10)])
        setup = [self._pointer_value(setup_doc, ref.split('#', 1)[1]) for ref in fixture['setup_refs']]
        journey = {step['id']: step for step in self._read_handoff_source(sources['journey'])['steps']}
        published = self._read_handoff_source(sources['binding_index'])
        openapi, contracts = self._release_replay_read_contracts(published, ((11, 'get_listing'), (12, 'get_right')))

        steps = fixture['steps']
        step_ids = ('resale-clock', 'adopt-A', 'list-A', 'resale-payment-A',
                    'adopt-B', 'list-B', 'resale-payment-B', 'accept-A', 'accept-B-conflict')
        self.assertEqual(tuple(step['id'] for step in steps), step_ids)
        checkpoints = {checkpoint['step_id']: checkpoint for checkpoint in fixture['checkpoints']}
        self.assertEqual(tuple(checkpoint['step_id'] for checkpoint in fixture['checkpoints']), step_ids[-2:])
        identifiers = [
            identifier for step in setup + steps
            for identifier in (step['envelope']['operationId'], step['envelope']['body']['idempotency_key'])
        ]
        for step in steps[-2:]:
            self.assertIsInstance(step['trace_id'], str)
            self.assertTrue(step['trace_id'])
            identifiers.append(step['trace_id'])
        self.assertEqual(len(identifiers), len(set(identifiers)))

        gate = self._enable_inline_reads(self._dispatch_gate(store=None))
        self.assertEqual(set(gate.fsm.machines), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
        receipts = {}
        for step in setup:
            status, payload, dispatch = self._parse_and_dispatch(gate, step)
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            self.assertEqual(step['http_status'], 200)
            self._assert_outcome((status, payload), (200, step['receipt']))
            receipts[step['id']] = payload

        by_id = {step['id']: step['envelope'] for step in steps}
        clock = by_id['resale-clock']
        self.assertEqual(clock['action'], journey['resale-clock']['action'])
        self._assert_outcome(clock['body'], dict(journey['resale-clock']['body'],
                                                idempotency_key=clock['body']['idempotency_key']))
        logical_time = clock['body']['now_ms']
        primary_refs, resale_refs = set(), set()
        for ticket, slot in (('A', 0), ('B', 1)):
            issued = receipts[f'issue-{ticket}']['reservation']
            paid = receipts[f'payment-{ticket}']['reservation']
            right = issued['right']
            self.assertEqual((issued['reservation_id'], issued['slot'], right['right_id'], right['version']),
                             (f'reserve-{ticket}', slot, f'issue-{ticket}', 1))
            self.assertEqual((paid['phase'], paid['order_id'], paid['payment_ref']),
                             ('PAYMENT_NOTED', issued['order_id'], issued['payment_ref']))
            primary_refs.add(issued['payment_ref'])

            adoption = by_id[f'adopt-{ticket}']
            body = dict(journey['adopt-A']['body'], right_id=right['right_id'],
                        idempotency_key=adoption['body']['idempotency_key'])
            for field in ('reservation_id', 'slot', 'buyer_role', 'expires_ms', 'order_id', 'amount',
                          'quote_ref', 'payment_ref'):
                body[field] = issued[field]
            self._assert_outcome((adoption['action'], adoption['body']), ('resale_adopt_issued', body))
            listing_id, recipient = f'listing-{ticket}', f'recipient-{ticket}'
            listing = by_id[f'list-{ticket}']
            self._assert_outcome((listing['action'], listing['body']), ('resale_list_resale', dict(
                journey['list-A']['body'], listing_id=listing_id, right_id=right['right_id'],
                version=1, seller_role=right['holder_role'], recipient_role=recipient,
                reservation_id=issued['reservation_id'], idempotency_key=listing['body']['idempotency_key'],
            )))
            payment = by_id[f'resale-payment-{ticket}']
            payment_ref = payment['body']['payment_ref']
            self.assertRegex(payment_ref, r'^[0-9a-f]{64}$')
            resale_refs.add(payment_ref)
            self._assert_outcome((payment['action'], payment['body']), ('resale_observe_resale_payment', dict(
                journey['resale-payment-A']['body'], listing_id=listing_id, buyer_role=recipient,
                payment_ref=payment_ref, idempotency_key=payment['body']['idempotency_key'],
            )))
        self.assertEqual(len(primary_refs | resale_refs), 4)

        for step in steps:
            name, envelope = step['id'], step['envelope']
            before = commerce.snapshot(gate.fsm)
            if name in checkpoints:
                ticket = 'A' if name == 'accept-A' else 'B'
                body = envelope['body']
                self._assert_outcome((envelope['action'], body), ('resale_accept_resale', {
                    'transfer_id': 'transfer-A', 'listing_id': f'listing-{ticket}',
                    'idempotency_key': body['idempotency_key'],
                }))
                status, payload, dispatch = gate.perform(
                    *parse_envelope(deepcopy(envelope), self.catalogue.commands), trace_id=step['trace_id'],
                )
            else:
                status, payload, dispatch = self._parse_and_dispatch(gate, step)
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            after = commerce.snapshot(gate.fsm)
            if name == 'accept-B-conflict':
                rejection = {'error': 'TRANSFER_BINDING_CONFLICT', 'rejected': True}
                self._assert_outcome((status, payload), (422, rejection))
                self._assert_outcome((step['http_status'], step['rejection']), (422, rejection))
                self._assert_unchanged(step, before, after)
            else:
                self.assertEqual((status, step['http_status']), (200, 200), name)
                self._assert_outcome(payload, step['receipt'])
                self.assertIs(payload['duplicate'], False)
                receipts[name] = payload
            if name == 'accept-A':
                spec = self.catalogue.fsm['commands']['resale_accept_resale']
                commerce.check_journal(self, spec, body, before, after, {'resale': 1})
                self.assertEqual(after['resale'][1][-1]['body'], {'listing_id': 'listing-A'})
            if name in checkpoints:
                self._check_cross_listing_reads(gate, checkpoints[name]['observations'], receipts,
                                                contracts, openapi, logical_time)
        self._assert_outcome(checkpoints['accept-A']['observations'],
                             checkpoints['accept-B-conflict']['observations'])

    def _check_cross_listing_reads(self, gate, observations, receipts, contracts, openapi, logical_time):
        self.assertEqual(set(observations), {'listing-A', 'right-A', 'listing-B', 'right-B'})
        for ticket, receipt_id, phase, actor, version, transfer in (
            ('A', 'accept-A', 'TRANSFERRED', 'recipient-A', 2, 'transfer-A'),
            ('B', 'resale-payment-B', 'PAYMENT_NOTED', 'buyer-B', 1, None),
        ):
            listing, right = (receipts[receipt_id][view] for view in ('listing', 'right'))
            payment = receipts[f'resale-payment-{ticket}']['listing']
            self.assertEqual((payment['phase'], payment['listing_id']), ('PAYMENT_NOTED', f'listing-{ticket}'))
            self.assertEqual((listing['phase'], listing['transfer_id'], listing['version_after'],
                              listing['listing_id'], listing['right_id'], listing['payment_ref']),
                             (phase, transfer, 2 if transfer else None, f'listing-{ticket}', f'issue-{ticket}',
                              payment['payment_ref']))
            self.assertEqual((right['right_id'], right['holder_role'], right['version']),
                             (f'issue-{ticket}', actor, version))
            listing_request = {'actor': actor, 'listing_id': listing['listing_id']}
            self._check_release_replay_read(gate, observations[f'listing-{ticket}'], listing_request,
                                            listing, 8, contracts['get_listing'], openapi,
                                            logical_time_ms=logical_time)
            right_request = {'actor': actor, 'right_id': right['right_id']}
            observation = observations[f'right-{ticket}']
            self._check_release_replay_read(gate, observation, right_request,
                                            dict(observation['response']['body'], right=right),
                                            8, contracts['get_right'], openapi, logical_time_ms=logical_time)

    def test_cross_ticket_consume(self):
        path = COMMERCE_FIXTURES / 'commerce_cross_ticket_consume_v1.json'
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-cross-ticket-consume/1')
        self.assertEqual(fixture['case_id'], 'cross-ticket-consume')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        source_path = path.with_name('commerce_cross_ticket_admission_id_v1.json').relative_to(ROOT).as_posix()
        two_gate_path = path.with_name('commerce_two_gate_admission_inputs_v1.json').relative_to(ROOT).as_posix()
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'setup': source_path, 'two_gate': two_gate_path, 'binding_index': COMMERCE_READ_TRANSPORT,
        })
        predecessor, two_gate, transport = (
            self._read_handoff_source(sources[name]) for name in ('setup', 'two_gate', 'binding_index')
        )
        self.assertEqual(fixture['setup_refs'], [f'{source_path}#/steps/{i}' for i in range(14)])
        setup = [self._pointer_value(predecessor, ref.split('#', 1)[1]) for ref in fixture['setup_refs']]
        self.assertEqual(setup[-1]['id'], 'authorize-A')
        authorize_b, consume_a = fixture['common_steps']
        conflict_b, consume_b = fixture['cases']
        checkpoints = fixture['checkpoints']
        self.assertEqual(tuple(step['id'] for step in (authorize_b, consume_a, conflict_b, consume_b)),
                         ('authorize-B-gate-2', 'consume-A', 'consume-B-conflict', 'consume-B'))
        self.assertEqual([checkpoint['step_id'] for checkpoint in checkpoints],
                         [step['id'] for step in (authorize_b, consume_a, conflict_b, consume_b)])

        self.assertEqual(authorize_b['source_ref'], two_gate_path + '#/cases/1/steps/0')
        self.assertEqual(two_gate['cases'][1]['id'], 'gate-2-first')
        winner = self._pointer_value(two_gate, '/cases/1/steps/0')
        self._assert_outcome(authorize_b['envelope'], {
            key: winner[key] for key in ('operationId', 'actor', 'action', 'body')
        })
        for step, authorization, consume_id in (
            (consume_a, setup[-1], 'consume-A'), (conflict_b, authorize_b, 'consume-A'),
            (consume_b, authorize_b, 'consume-B'),
        ):
            auth = authorization['envelope']['body']
            envelope = step['envelope']
            self.assertEqual((envelope['action'], envelope['actor']), ('admission_consume', auth['gate_role']))
            binding = {key: auth[key] for key in ('right_id', 'version', 'gate_role', 'request')}
            self._assert_outcome(envelope['body'], dict(
                binding, consume_id=consume_id, idempotency_key=envelope['body']['idempotency_key'],
            ))
        self._assert_outcome(conflict_b['envelope'], dict(
            consume_b['envelope'], body=dict(consume_b['envelope']['body'], consume_id='consume-A'),
        ))

        authorized_a, authorized_b = ('admit-A', None, 'gate-1'), ('admit-B-gate-2', None, 'gate-2')
        consumed_a, consumed_b = (None, 'consume-A', 'gate-1'), (None, 'consume-B', 'gate-2')
        for case, target, outcome_b in ((conflict_b, checkpoints[2], authorized_b),
                                        (consume_b, checkpoints[3], consumed_b)):
            with self.subTest(case=case['id']):
                gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
                self.assertEqual(set(gate.fsm.machines), {'reservation', 'admission', 'resale', 'settlement', 'credit'})
                steps = [*setup, authorize_b, consume_a, case]
                for field in ('operationId', 'idempotency_key'):
                    identities = [step['envelope']['operationId'] if field == 'operationId'
                                  else step['envelope']['body'][field] for step in steps]
                    self.assertEqual(len(set(identities)), len(steps), field)
                receipts = {}
                for step in [*setup, authorize_b, consume_a]:
                    before = commerce.snapshot(gate.fsm) if step is consume_a else None
                    status, payload, dispatch = self._parse_and_dispatch(gate, step)
                    self.assertEqual(dispatch['journalDecision'], 'inactive')
                    self.assertEqual((status, step['http_status']), (200, 200), step['id'])
                    self._assert_outcome(payload, step['receipt'])
                    self.assertIs(payload['duplicate'], False)
                    receipts[step['id']] = payload
                    if step is authorize_b:
                        self._check_cross_ticket_reads(gate, checkpoints[0], transport['bindings'], receipts,
                                                       {'A': authorized_a, 'B': authorized_b},
                                                       operation_prefix='op-cross-ticket-consume')
                    if step is consume_a:
                        self._check_cross_ticket_consume_append(step, payload, before, commerce.snapshot(gate.fsm))
                self.assertNotEqual(receipts['payment-A']['reservation']['payment_ref'],
                                    receipts['payment-B']['reservation']['payment_ref'])
                after_a = self._check_cross_ticket_reads(gate, checkpoints[1], transport['bindings'], receipts,
                                                         {'A': consumed_a, 'B': authorized_b},
                                                         operation_prefix='op-cross-ticket-consume')
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, case)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                after = commerce.snapshot(gate.fsm)
                if case is conflict_b:
                    branch_point = before
                    expected = (422, {'error': 'CONSUME_BINDING_CONFLICT', 'rejected': True})
                    self._assert_outcome((status, payload), expected)
                    self._assert_outcome((case['http_status'], case['rejection']), expected)
                    self._assert_unchanged(case, before, after)
                else:
                    self._assert_unchanged(case, branch_point, before)
                    self.assertEqual((status, case['http_status']), (200, 200))
                    self._assert_outcome(payload, case['receipt'])
                    self._check_cross_ticket_consume_append(case, payload, before, after)
                reads = self._check_cross_ticket_reads(gate, target, transport['bindings'], receipts,
                                                      {'A': consumed_a, 'B': outcome_b},
                                                      operation_prefix='op-cross-ticket-consume')
                if case is conflict_b:
                    self._assert_outcome(reads, after_a)
                else:
                    for name in ('booking-A', 'admission-A'):
                        self._assert_outcome(reads[name]['result'], after_a[name]['result'])

    def _check_cross_ticket_consume_append(self, step, receipt, before, after):
        body = step['envelope']['body']
        evidence = receipt['evidence']
        self.assertIs(receipt['duplicate'], False)
        self.assertEqual(evidence['decision'], 'CONSUMED_ONCE')
        for field in ('right_id', 'consume_id', 'gate_role', 'request'):
            self.assertEqual(evidence[field], body[field], field)
        self.assertEqual(evidence['version_after'], 2)
        binding = {key: body[key] for key in ('right_id', 'version', 'gate_role', 'request')}
        for machine, entry_body in (
            ('reservation', binding), ('admission', dict(binding, external_dependency=None)),
        ):
            self._assert_outcome(after[machine][1], before[machine][1] + [{
                'op': 'consume', 'subject_id': body['consume_id'],
                'idempotency_key': body['idempotency_key'], 'body': entry_body,
            }])
        untouched = {'resale', 'settlement', 'credit'}
        self._assert_unchanged(step, {key: before[key] for key in untouched}, {key: after[key] for key in untouched})

    def _check_cross_ticket_reads(self, gate, checkpoint, bindings, receipts, outcomes,
                                  *, operation_prefix='op-cross-ticket'):
        from integration_gate.constants import LOCAL_CALL_PATH

        observations = checkpoint['observations']
        self.assertEqual(set(observations), {'booking-A', 'admission-A', 'booking-B', 'admission-B'})
        responses = {}
        for ticket, slot in (('A', 0), ('B', 1)):
            payment = receipts[f'payment-{ticket}']['reservation']
            issued = receipts[f'issue-{ticket}']['reservation']
            credential = receipts[f'adopt-{ticket}']['credential']
            holder, reservation_id, right_id = f'buyer-{ticket}', f'reserve-{ticket}', f'issue-{ticket}'
            admission_id, consume_id, gate_role = outcomes[ticket]
            authorized, consumed = admission_id is not None, consume_id is not None
            version = 2 if consumed else 1
            for label, query, subject, value, position, machine in (
                ('booking', 'get_booking', 'reservation_id', reservation_id, 1, 'reservation'),
                ('admission', 'get_admission', 'right_id', right_id, 5, 'admission'),
            ):
                name = f'{label}-{ticket}'
                observation = observations[name]
                key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                       'path': LOCAL_CALL_PATH, 'query': query}
                self.assertEqual(observation['binding_key'], key)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                self.assertEqual([i for i, row in enumerate(bindings)
                                  if all(row[field] == value for field, value in key.items())], [position])
                binding = bindings[position]
                self.assertEqual((binding['request_subject'], binding['grants']), (f'body.{subject}', 'none'))
                digest_input = {'action': query, 'body': {subject: value}}
                request = {'operationId': f"{operation_prefix}-{checkpoint['step_id']}-{name}",
                           'actor': holder, **digest_input}
                self._assert_outcome(observation['request'], request)
                before = commerce.snapshot(gate.fsm)
                status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': name}, before, after)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self.assertEqual((status, observation['http_status']), (200, 200))
                self._assert_outcome(response, observation['response'])
                self._assert_outcome(observation['journal_sha256'], {
                    label: {source: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for source, (_, journal) in state.items()}
                    for label, state in (('before', before), ('after', after))
                })
                self.assertEqual(response['query_digest'],
                                 hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
                self.assertEqual(response['accepted_through'], {
                    'journal_entries': len(before[machine][1]),
                    'logical_time_ms': json.loads(before[machine][0])['logical_time_ms'],
                })
                responses[name] = response

            booking = responses[f'booking-{ticket}']['result']
            admission = responses[f'admission-{ticket}']['result']
            for result in (booking, admission, issued, credential):
                self.assertEqual((result['show_id'], result['slot'], result['reservation_id']),
                                 ('show-journey', slot, reservation_id))
                self.assertEqual((result['slot_state'], result['slot_right_id']), ('ISSUED', right_id))
            self.assertEqual(booking['order_id'], issued['order_id'])
            self.assertEqual(booking['order_id'], payment['order_id'])
            self.assertEqual(booking['payment_ref'], issued['payment_ref'])
            self.assertEqual(booking['payment_ref'], payment['payment_ref'])
            self.assertEqual(booking['issuance_id'], issued['issuance_id'])
            self.assertEqual(booking['issuance_id'], right_id)
            self.assertEqual(booking['phase'],
                             'CONSUMED' if consumed else 'ADMISSION_AUTHORIZED' if authorized else 'ISSUED')
            self.assertEqual(admission['phase'], 'CONSUMED' if consumed else 'AUTHORIZED' if authorized else 'ELIGIBLE')
            for result in (booking['right'], admission):
                self.assertEqual((result['right_id'], result['holder_role'], result['version'],
                                  result['admission_id']), (right_id, holder, version, admission_id))
            self.assertEqual((booking['admission_id'], booking['consume_id'], admission['consume_id']),
                             (admission_id, consume_id, consume_id))
            self.assertEqual((admission['gate_role'], admission['version_after']),
                             (gate_role, 2 if consumed else None))
        return responses

    def test_reused_slot_booking_reads(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_reused_slot_booking_reads_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-reused-slot-booking-reads/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        input_pin, outcome_pin = (fixture['sources'][key] for key in ('input', 'outcome'))
        for pin, suffix in ((input_pin, 'inputs'), (outcome_pin, 'receipts')):
            path = fixture_path.with_name(f'commerce_late_payment_after_cancel_{suffix}_v1.json')
            self.assertEqual(pin['path'], path.relative_to(ROOT).as_posix())
        inputs = self._read_handoff_source(input_pin)['cases'][0]
        output = self._read_handoff_source(outcome_pin)
        self.assertEqual(output['fixture'], input_pin)
        outcomes = output['cases'][0]
        self.assertEqual((fixture['case_id'], inputs['id'], outcomes['id']), ('late-payment-after-cancel',) * 3)
        self.assertEqual((len(inputs['steps']), len(outcomes['steps'])), (16, 16))

        checkpoints = {
            10: ('payment-b', 'reservation_observe_payment', 'PAYMENT_NOTED', 8, None, None),
            11: ('issue-b', 'reservation_issue', 'ISSUED', 9, 1, None),
            15: ('consume-b', 'admission_consume', 'CONSUMED', 12, 2, 'consume-2'),
        }
        self.assertEqual([item['step_id'] for item in fixture['checkpoints']],
                         [step_id for step_id, *_ in checkpoints.values()])
        fixture_checkpoints = iter(fixture['checkpoints'])
        published = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        gate = self._dispatch_gate(store=None)
        for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
            with self.subTest(step=step['id']):
                step_id, action, body = step['id'], step['action'], step['body']
                pointer = f'#/cases/0/steps/{number}'
                input_ref = input_pin['path'] + pointer + '/body'
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']), (step_id, action, input_ref))
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'op-reused-slot-' + step_id, 'actor': body.get('gate_role', 'fixture-actor'),
                    'action': action, 'body': body,
                }})
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                if 'expect_error' in step:
                    self.assertEqual(step['expect_error'], golden['rejection_code'])
                    expected = (422, {'error': golden['rejection_code'], 'rejected': True})
                else:
                    expected = (200, golden['receipt'])
                self._assert_outcome((status, payload), expected)
                if 'expect_error' in step or 'replay_of' in step:
                    self._assert_unchanged(step, before, commerce.snapshot(gate.fsm))
                if number not in checkpoints:
                    continue

                name, write_action, phase, journal_entries, version, consume_id = checkpoints[number]
                self.assertEqual((step_id, action), (name, write_action))
                checkpoint = next(fixture_checkpoints)
                self.assertEqual((checkpoint['step_id'], checkpoint['action'], checkpoint['input_ref'],
                                  checkpoint['source_receipt_ref']),
                                 (name, write_action, input_ref, outcome_pin['path'] + pointer + '/receipt'))
                views = self._check_reused_slot_booking_reads(
                    gate, checkpoint, golden['diagnostic_snapshot']['views'], published, journal_entries,
                )
                slot_state, right_id = ('RESERVED', None) if version is None else ('ISSUED', 'issue-2')
                cancelled, replacement = views['reserve-1'], views['reserve-2']
                self.assertEqual((cancelled['reservation_id'], cancelled['phase']), ('reserve-1', 'CANCELLED'))
                for field in ('payment_ref', 'issuance_id', 'right', 'consume_id'):
                    self.assertIsNone(cancelled[field], field)
                for booking in (cancelled, replacement):
                    self.assertEqual((booking['show_id'], booking['slot'], booking['slot_reservation_id'],
                                      booking['slot_state'], booking['slot_right_id']),
                                     ('show-1', 0, 'reserve-2', slot_state, right_id))
                payment_ref = inputs['steps'][10]['body']['payment_ref']
                self.assertEqual((replacement['reservation_id'], replacement['phase'], replacement['payment_ref'],
                                  replacement['issuance_id'], replacement['consume_id']),
                                 ('reserve-2', phase, payment_ref, right_id, consume_id))
                if version is None:
                    self.assertIsNone(replacement['right'])
                else:
                    right = replacement['right']
                    self.assertEqual((right['right_id'], right['holder_role'], right['state'], right['version']),
                                     (right_id, 'buyer-2', 'ACTIVE' if version == 1 else 'CONSUMED', version))
                show = views['show-1']['show']
                self.assertEqual(show['show_id'], 'show-1')
                self.assertEqual(show['slots'][0], {
                    'slot': 0, 'reservation_id': 'reserve-2', 'right_id': right_id, 'state': slot_state,
                })

    def _check_reused_slot_booking_reads(self, gate, checkpoint, views, published, journal_entries):
        from integration_gate.schema import parse_envelope

        observations = checkpoint['observations']
        self.assertEqual(set(observations), {'reserve-1', 'reserve-2', 'show-1'})
        results = {}
        for subject, query, field, binding_index, expected_view in (
            ('reserve-1', 'get_booking', 'reservation_id', 1, views['reservations']['reserve-1']),
            ('reserve-2', 'get_booking', 'reservation_id', 1, views['reservations']['reserve-2']),
            ('show-1', 'get_show', 'show_id', 0, views['show']),
        ):
            observation = observations[subject]
            key = {
                'manifest_sha256': '3b4b8dafb0c9339f4a4e82866b1fb79d55fa61d4e73b0f9923a0e13aef6b2da8',
                'method': 'POST', 'path': '/x-kix-contract-only/local-call', 'query': query,
            }
            matches = [i for i, row in enumerate(published['bindings'])
                       if all(row[k] == value for k, value in key.items())]
            self.assertEqual(matches, [binding_index])
            self.assertEqual(observation['binding_key'], key)
            self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{binding_index}')
            self.assertEqual(published['bindings'][binding_index]['request_subject'], f'body.{field}')
            request = observation['request']
            self.assertEqual(set(request), {'operationId', 'actor', 'action', 'body'})
            self.assertEqual((request['action'], request['body']), (query, {field: subject}))

            before = commerce.snapshot(gate.fsm)
            args = parse_envelope(deepcopy(request), self.catalogue.commands)
            status, response, dispatch = gate.perform(*args)
            after = commerce.snapshot(gate.fsm)
            self._assert_unchanged({'id': subject}, before, after)
            self.assertEqual(dispatch['journalDecision'], 'inactive')
            self.assertEqual(observation['journal_sha256'], {
                label: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in state.items()}
                for label, state in (('before', before), ('after', after))
            })
            digest_input = {'action': query, 'body': {field: subject}}
            self._assert_outcome((status, response), (200, {
                **SETTLEMENT_READ_ENVELOPE, 'query': query,
                'query_digest': hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest(),
                'accepted_through': {'journal_entries': journal_entries, 'logical_time_ms': 1000000},
                'result': expected_view,
            }))
            self._assert_outcome((status, response), (observation['http_status'], observation['response']))
            results[subject] = response['result']
        return results

    def _replay_resale_commit_loss(self, gate, target, history):
        evidence = history['producer_evidence']
        envelope = target['envelope']
        before = commerce.snapshot(gate.fsm)
        first_receipt = None

        def drop_reply(request):
            nonlocal first_receipt
            if history['fault_point'] == 'after_dispatch':
                status, receipt = self._check_dispatch(gate, {**target, 'envelope': request})
                self.assertEqual(status, 200)
                first_receipt = commerce.canonical(receipt)
            raise TimeoutError('resale settlement commit reply lost')

        transport = Mock(side_effect=drop_reply)
        with self.assertRaisesRegex(TimeoutError, 'resale settlement commit reply lost'):
            transport(deepcopy(envelope))
        transport.assert_called_once_with(envelope)
        sent = transport.call_args.args[0]
        after = commerce.snapshot(gate.fsm)
        for name, (_, journal) in after.items():
            prior = before[name][1]
            self.assertEqual(journal, prior + evidence['appended_journal_entries'].get(name, []), name)
            self.assertEqual(len(journal) - len(prior), evidence['journal_delta'][name], name)
        if history['fault_point'] == 'before_dispatch':
            self._assert_unchanged(target, before, after)

        resale = gate.fsm.machines['resale']
        listing = resale.view(evidence['listing']['listing_id'])
        right = resale.view_right(listing['right_id'])['right']
        for key, actual in (('listing', listing), ('right', right)):
            self.assertEqual({field: actual[field] for field in evidence[key]}, evidence[key])
        self.assertEqual(right['holder_role'], listing['seller_role'])
        settlement = gate.fsm.machines['settlement'].view(envelope['body']['settlement_id'])
        self.assertEqual(
            (settlement['settlement_id'], settlement['phase'], settlement['claim']['distributed_cash']),
            (evidence['settlement']['settlement_id'], evidence['settlement']['phase'], 0),
        )
        observation = {
            'operationId': sent['operationId'], 'idempotency_key': sent['body']['idempotency_key'],
            'attempts': transport.call_count, 'outcome': 'UNKNOWN', 'receipt': None,
            'follow_up_calls': transport.call_count - 1,
        }
        return observation, first_receipt

    def _check_recovery_response_shapes(self, vector, schema, openapi, case, responses):
        def matching_branches(reply):
            return [index for index, branch in enumerate(schema['oneOf'])
                    if self._matches_schema(branch, reply, openapi)]

        genuine = {}
        self.assertEqual(len(vector['genuine']), len(schema['oneOf']))
        for row in vector['genuine']:
            with self.subTest(response=row['id']):
                self.assertEqual(row['case_id'], case['id'])
                self.assertNotIn(row['id'], genuine)
                reply = responses[row['read_id']]
                genuine[row['id']] = reply
                matches = matching_branches(reply)
                self.assertEqual(len(matches), 1, reply)
                self.assertEqual(matches, row['expected_branches'])

        original = {key: commerce.canonical(reply).encode('utf-8') for key, reply in genuine.items()}
        self.assertEqual(len(vector['variants']), 7)
        self.assertEqual(len({row['id'] for row in vector['variants']}), 7)
        for row in vector['variants']:
            with self.subTest(variant=row['id']):
                self.assertEqual(row['expected_branches'], [])
                reply = self._response_variant(row, genuine)
                self.assertNotEqual(commerce.canonical(reply).encode('utf-8'), original[row['base']])
                self.assertEqual(matching_branches(reply), row['expected_branches'])
        self.assertEqual({key: commerce.canonical(reply).encode('utf-8')
                          for key, reply in genuine.items()}, original)

    def test_resale_commit_recovery_handoff(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_resale_commit_recovery_handoff_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-resale-commit-recovery-handoff/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        self.assertEqual(fixture['qualifications'], {
            'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED',
            'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
            'external_commerce_acceptance': 'UNVERIFIED',
        })
        source_pin = fixture['source_write']
        self.assertEqual(source_pin['path'], str(
            (COMMERCE_FIXTURES / 'commerce_resale_commit_lost_reply_v1.json').relative_to(ROOT)
        ))
        historical = self._read_handoff_source(source_pin)
        self.assertEqual(historical['record_schema_version'], 'kix-commerce-resale-commit-lost-reply/1')
        self.assertEqual((source_pin['recovery_lookup'], historical['recovery_lookup']),
                         ('NOT_BOUND', 'NOT_BOUND'))
        self.assertEqual(source_pin['profile_revision'], COMMERCE_REVISION)
        vector_id = 'booking-resale/settle-resale-commit'
        for field, path in (('source_vector', commerce.VECTORS),
                            ('source_journey_receipts', commerce.RECEIPTS),
                            ('source_booking_branch_receipts', commerce.BOOKING_BRANCH_RECEIPTS)):
            self.assertEqual(historical[field]['path'], path)
            self._read_handoff_source(historical[field])
        self.assertEqual(historical['source_vector']['id'], vector_id)
        target = self.targets[vector_id]
        envelope = target['envelope']
        self.assertEqual(envelope['body']['idempotency_key'], 'key-settle-resale-commit')
        identity = fixture['recovery_request']
        self.assertEqual(identity, {
            'actor': envelope['actor'], 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'settlement_id',
                        'id': envelope['body']['settlement_id']},
        })
        gold_ref = f'{commerce.RECEIPTS}#/steps/23/receipt'
        self.assertEqual(target['expected']['receipt_ref'], gold_ref)
        binding = fixture['read_binding']
        row, manifest = self._check_handoff_read_binding(binding)
        vector_path = COMMERCE_VECTORS / 'commerce-recovery-response-shapes.vectors.json'
        vector = json.loads(vector_path.read_bytes())
        self.assertEqual(vector['record_schema_version'], 'kix-commerce-recovery-response-shapes/1')
        self.assertIs(vector['normative'], False)
        self.assertEqual(vector['replay_ref'], fixture_path.relative_to(ROOT).as_posix())
        self.assertEqual(vector['binding_index'], binding['index_path'])
        for key in ('profile_revision', 'manifest_sha256', 'method', 'path', 'query'):
            self.assertEqual(vector[key], binding[key], key)
        openapi_pin = manifest['contract']['integration_gate']
        openapi_path, fragment = row['response_ref'].split('#')
        self.assertEqual(openapi_path, openapi_pin['path'])
        openapi = self._pinned_json(openapi_path, openapi_pin['sha256'])
        schema = self._pointer_value(openapi, fragment)
        operation = openapi['paths'][vector['path']][vector['method'].lower()]
        self.assertEqual(operation['operationId'], vector['query'])
        self.assertIs(schema, operation['responses']['200']['content']['application/json']['schema'])
        self.assertEqual(len(target['setup']), 16)
        self.assertEqual(target['setup'][-1], 'booking-resale/accept-A-before-commit')

        for case, history in zip(fixture['cases'], historical['cases'], strict=True):
            with self.subTest(case=case['id']):
                self.assertEqual((case['id'], case['fault_point']), (history['id'], history['fault_point']))
                self.assertEqual(case['caller_observation_ref'], source_pin['path'] + '#/expected_caller')
                gate, setup = self._replay_setup(target)
                self._assert_outcome(setup[target['setup'][-1]], (
                    422, {'error': 'SETTLEMENT_NOT_COMMITTED', 'rejected': True},
                ))
                with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                    responses = self._check_resale_commit_recovery_reads(
                        gate, target, history, case, fixture, historical['expected_caller'],
                    )
                    self.assertEqual(dispatch.call_count, history['producer_evidence']['dispatches'])
                if case['fault_point'] == 'after_dispatch':
                    self._check_recovery_response_shapes(vector, schema, openapi, case, responses)

    def _check_resale_commit_recovery_reads(
        self, gate, target, history, case, fixture, expected_caller,
    ):
        binding = fixture['read_binding']
        identity = fixture['recovery_request']
        responses = {}
        committed = case['fault_point'] == 'after_dispatch'
        if committed:
            step = case['before_attempt_read']
            self.assertEqual(step['id'], 'pre-acceptance-settlement')
            self.assertEqual(step['path'], '/x-kix-contract-only/read/get_settlement')
            self.assertEqual(step['request'], {'actor': 'organizer-1', 'listing_id': 'listing-A'})
            pre_acceptance = self._read_settlement_handoff(
                gate, step['id'], step['path'], step['request'], step['expected']['http_status'],
            )
            self.assertEqual(step['expected']['body_fields'], {
                'settlement_id': identity['subject']['id'], 'phase': 'CAPTURED',
            })
            for field, expected in step['expected']['body_fields'].items():
                self.assertEqual(pre_acceptance['body'][field], expected)
            responses[step['id']] = pre_acceptance
        else:
            self.assertNotIn('before_attempt_read', case)

        observation, first_receipt = self._replay_resale_commit_loss(gate, target, history)
        self.assertEqual(commerce.canonical(observation), commerce.canonical(expected_caller))
        steps = [('request-cut', {'request_cut': True}, None, 'CUT_AVAILABLE' if committed else 'UNKNOWN')]
        if committed:
            steps += [
                ('recover-first-receipt', {}, 'request-cut', 'ACCEPTED'),
                ('stale-cut', {}, 'pre-acceptance-settlement', 'UNKNOWN'),
                ('wrong-actor-recovery', {'actor': 'outsider'}, 'request-cut', 'UNKNOWN'),
                ('wrong-actor-cut', {'actor': 'outsider', 'request_cut': True}, None, 'UNKNOWN'),
            ]
        for step, (step_id, fields, cut_step, status) in zip(case['recovery_reads'], steps, strict=True):
            with self.subTest(read=step_id):
                self.assertEqual((step['id'], step['request']), (step_id, fields))
                request = {**identity, **step['request']}
                if cut_step is None:
                    self.assertNotIn('through_from', step)
                else:
                    source = step['through_from']
                    self.assertEqual(source, {'step': cut_step, 'response_pointer': '/accepted_through'})
                    request['through'] = responses[source['step']][source['response_pointer'][1:]]
                result = self._read_settlement_handoff(
                    gate, step_id, binding['path'], request, step['expected']['http_status'],
                )
                body = {'status': status, 'retry_granted': False}
                shape = body if status == 'UNKNOWN' else {'body': body}
                self.assertEqual(commerce.canonical(step['expected']['response']), commerce.canonical(shape))
                if status == 'ACCEPTED':
                    self.assertEqual(step['expected']['receipt_ref'], target['expected']['receipt_ref'])
                    self.assertEqual(result['accepted_through'], request['through'])
                    self.assertEqual(commerce.canonical(result['body']['receipt']), first_receipt)
                    body['receipt'] = commerce.resolve_receipt_ref(self, target, self.golden_steps)
                else:
                    self.assertNotIn('receipt_ref', step['expected'])
                actual = result if status == 'UNKNOWN' else {'body': result['body']}
                self.assertEqual(commerce.canonical(actual).encode('utf-8'),
                                 commerce.canonical(shape).encode('utf-8'))
                responses[step_id] = result
        return responses

    def test_refund_receipt_recovery(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_refund_receipt_recovery_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-refund-receipt-recovery/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        self.assertEqual(fixture['qualifications'], {
            'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED',
            'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
            'external_commerce_acceptance': 'UNVERIFIED',
        })
        source_pin = fixture['source_write']
        source_path = fixture_path.with_name('commerce_refund_acceptance_lost_reply_v1.json')
        self.assertEqual(source_pin['path'], source_path.relative_to(ROOT).as_posix())
        historical = self._read_handoff_source(source_pin)
        self.assertEqual(historical['record_schema_version'], 'kix-commerce-refund-acceptance-lost-reply/1')
        self.assertEqual((source_pin['profile_revision'], source_pin['recovery_lookup'],
                          historical['recovery_lookup']), (COMMERCE_REVISION, 'NOT_BOUND', 'NOT_BOUND'))
        for field, path in (('source_vector', commerce.VECTORS),
                            ('source_journey_receipts', commerce.RECEIPTS),
                            ('source_booking_branch_receipts', commerce.BOOKING_BRANCH_RECEIPTS)):
            self.assertEqual(historical[field]['path'], path)
            self._read_handoff_source(historical[field])
        vector_id = 'booking-refund/observe-mock-acceptance'
        self.assertEqual(historical['source_vector']['id'], vector_id)
        target = self.targets[vector_id]
        envelope = target['envelope']
        self.assertEqual(envelope['body']['idempotency_key'], 'key-observe-acceptance')
        self.assertEqual((len(target['setup']), target['setup'][-1]), (13, 'booking-refund/bind-refund'))
        receipt_ref = f'{commerce.RECEIPTS}#/steps/38/receipt'
        self.assertEqual(target['expected']['receipt_ref'], receipt_ref)
        identity = fixture['recovery_request']
        self.assertEqual(identity, {
            'actor': envelope['actor'], 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'settlement_id',
                        'id': envelope['body']['settlement_id']},
        })

        transport = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        for index, (case, history, fault_point) in enumerate(zip(
            fixture['cases'], historical['cases'], ('before_dispatch', 'after_dispatch'), strict=True,
        )):
            with self.subTest(case=case['id']):
                after_dispatch = fault_point == 'after_dispatch'
                self.assertEqual((case['id'], case['fault_point']),
                                 ('loss-' + fault_point.replace('_', '-'), fault_point))
                self.assertEqual((history['id'], history['fault_point']), (case['id'], fault_point))
                self.assertEqual(case['caller_observation_ref'], source_pin['path'] + '#/expected_caller')
                self.assertEqual(case['producer_evidence_ref'],
                                 f"{source_pin['path']}#/cases/{index}/producer_evidence")
                evidence = history['producer_evidence']
                self.assertEqual(evidence['dispatches'], int(after_dispatch))
                self.assertEqual(evidence['hidden_receipt_ref'], receipt_ref if after_dispatch else None)
                gate, _ = self._replay_setup(target)
                with patch.object(gate, 'perform', wraps=gate.perform) as dispatch:
                    caller = self._replay_write_loss(gate, target, after_dispatch, evidence)
                    self._assert_outcome(caller, historical['expected_caller'])
                    self.assertEqual(dispatch.call_count, int(after_dispatch))
                    self._check_refund_receipt_reads(gate, case, transport, identity, target, after_dispatch)
                    actions = [call.args[2] for call in dispatch.call_args_list]
                    self.assertEqual(actions, [envelope['action']] * int(after_dispatch) + ['get_settlement'])

    def _replay_write_loss(self, gate, target, after_dispatch, evidence):
        envelope = target['envelope']
        before = commerce.snapshot(gate.fsm)

        def drop_reply(request):
            if after_dispatch:
                self._check_dispatch(gate, {**target, 'envelope': request})
            raise TimeoutError('write reply lost')

        transport = Mock(side_effect=drop_reply)
        with self.assertRaisesRegex(TimeoutError, 'write reply lost'):
            transport(deepcopy(envelope))
        transport.assert_called_once_with(envelope)
        after = commerce.snapshot(gate.fsm)
        if not after_dispatch:
            self._assert_unchanged(target, before, after)
        for name, (_, journal) in after.items():
            prior = before[name][1]
            self._assert_outcome(journal, prior + evidence['appended_journal_entries'].get(name, []))
            self.assertEqual(len(journal) - len(prior), evidence['journal_delta'][name], name)
        return {
            'operationId': envelope['operationId'], 'idempotency_key': envelope['body']['idempotency_key'],
            'attempts': transport.call_count, 'outcome': 'UNKNOWN', 'receipt': None,
            'follow_up_calls': transport.call_count - 1,
        }

    def _check_refund_receipt_reads(self, gate, case, transport, identity, target, after_dispatch):
        from integration_gate.constants import LOCAL_CALL_PATH
        from integration_gate.schema import parse_envelope

        observations = case['observations']
        names = ['request-cut', 'recover-first-receipt'] if after_dispatch else ['request-cut']
        self.assertEqual(set(observations), {*names, 'get_settlement'})
        fields = {'manifest_sha256', 'method', 'path', 'query'}
        for name, observation in observations.items():
            position = 7 if name == 'get_settlement' else 15
            row = transport['bindings'][position]
            key = observation['binding_key']
            self.assertEqual(set(key), fields)
            self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
            self.assertEqual([i for i, candidate in enumerate(transport['bindings'])
                              if {field: candidate[field] for field in fields} == key], [position])
            if name == 'get_settlement':
                self.assertEqual((key['method'], key['path'], key['query'], row['request_subject'], row['grants']),
                                 ('POST', LOCAL_CALL_PATH, 'get_settlement', 'body.settlement_id', 'none'))
                profile, = (profile for profile in transport['profiles']
                            if profile['manifest_sha256'] == key['manifest_sha256'])
                self.assertEqual((profile['profile_revision'], profile['semanticConsumerStatus']),
                                 ('read-model-reference-1', 'HOLD_SEMANTIC'))

        self._check_handoff_read_binding({
            **observations['request-cut']['binding_key'],
            'index_path': COMMERCE_READ_TRANSPORT, 'profile_revision': 'commerce-resale-read-transport-1',
            'grants': 'local fixture resale reads only', 'read_envelope': SETTLEMENT_READ_ENVELOPE,
            'process_local_cut_fields': ['generation', 'token'],
        })
        with (
            patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call,
            patch.object(gate.core, 'execute', wraps=gate.core.execute) as core_execute,
        ):
            cut_observation = observations['request-cut']
            self.assertEqual(cut_observation['request'], {**identity, 'request_cut': True})
            cut_result = self._check_refund_recovery_read(gate, 'request-cut', cut_observation,
                                                          cut_observation['request'])
            if after_dispatch:
                self.assertEqual(cut_result['body'], {'status': 'CUT_AVAILABLE', 'retry_granted': False})
                recovery = observations['recover-first-receipt']
                self.assertEqual(recovery['request'], identity)
                self.assertEqual(recovery['through_from'],
                                 {'step': 'request-cut', 'response_pointer': '/accepted_through'})
                self.assertEqual(recovery['receipt_ref'], target['expected']['receipt_ref'])
                through = cut_result['accepted_through']
                recovered = self._check_refund_recovery_read(
                    gate, 'recover-first-receipt', recovery, {**identity, 'through': through},
                    receipt=self.receipts[target['id']],
                )
                self.assertEqual(recovered['accepted_through'], through)
                self.assertEqual(recovered['body']['status'], 'ACCEPTED')
                self.assertIs(recovered['body']['retry_granted'], False)
            else:
                self._assert_outcome(cut_result, {'status': 'UNKNOWN', 'retry_granted': False})

            point = observations['get_settlement']
            self.assertEqual(point['request'], {
                'operationId': 'op-get-settlement-refund-' + case['id'], 'actor': identity['actor'],
                'action': 'get_settlement', 'body': {'settlement_id': identity['subject']['id']},
            })
            before = commerce.snapshot(gate.fsm)
            status, result, dispatch = gate.perform(*parse_envelope(deepcopy(point['request']),
                                                                     self.catalogue.commands))
            self._assert_unchanged({'id': 'get_settlement'}, before, commerce.snapshot(gate.fsm))
            fsm_call.assert_not_called()
            core_execute.assert_not_called()
        self.assertEqual(dispatch['journalDecision'], 'inactive')
        self.assertEqual(status, 200)
        self._assert_outcome((status, result), (point['http_status'], point['response']))
        self.assertEqual(result['accepted_through'], {'journal_entries': len(before['settlement'][1])})
        settlement = result['result']
        claim = settlement['claim']
        self.assertEqual((settlement['phase'], settlement['currency'], claim['currency']),
                         ('CAPTURED', 'KRW', 'KRW'))
        self.assertEqual((claim['refund_accepted'], claim['refund_outstanding']),
                         (12000, 0) if after_dispatch else (0, 12000))
        for record in (settlement, claim):
            self.assertIs(record['funds_executed'], False)
            self.assertIs(record['external_return_closed'], False)

    def _check_refund_recovery_read(self, gate, name, observation, request, receipt=None):
        result = self._read_settlement_handoff(
            gate, name, observation['binding_key']['path'], request, observation['http_status'],
        )
        expected = deepcopy(observation['response'])
        if 'accepted_through' in expected:
            for field in ('generation', 'token'):
                self.assertEqual(expected['accepted_through'][field], '<process-local>')
                expected['accepted_through'][field] = result['accepted_through'][field]
        if receipt is not None:
            self.assertEqual(expected['query_digest'], '<request-digest>')
            expected['query_digest'] = result['query_digest']  # Verified against the live request above.
            expected['body']['receipt'] = receipt
        self.assertEqual(commerce.canonical(result).encode('utf-8'),
                         commerce.canonical(expected).encode('utf-8'))
        return result

    def test_transfer_recovery_and_holder(self):
        from integration_gate.constants import DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT
        from readiness.policy import AdmitGate

        fixture_path = COMMERCE_FIXTURES / 'commerce_transfer_recovery_and_holder_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-transfer-recovery-and-holder/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        self.assertEqual(fixture['qualifications'], {
            'product_policy': 'UNDETERMINED', 'provider_facts': 'UNDETERMINED',
            'legal_and_accounting_effects': 'UNDETERMINED', 'economic_finality': 'UNDETERMINED',
            'external_commerce_acceptance': 'UNVERIFIED',
        })
        source = fixture['source_write']
        historical_path = fixture_path.with_name('commerce_transfer_lost_reply_v1.json').relative_to(ROOT)
        self.assertEqual(source['path'], historical_path.as_posix())
        historical = self._read_handoff_source(source)
        self.assertEqual(historical['record_schema_version'], 'kix-commerce-transfer-lost-reply/1')
        self.assertEqual((source['profile_revision'], source['recovery_lookup'], historical['recovery_lookup']),
                         (COMMERCE_REVISION, 'NOT_BOUND', 'NOT_BOUND'))
        vector_pin, market_pin = historical['source_vector'], historical['source_market_receipts']
        self.assertEqual((vector_pin['path'], market_pin['path']), (commerce.VECTORS, commerce.MARKET_RECEIPTS))
        vector_id = 'resale-market/market-accept'
        self.assertEqual(vector_pin['id'], vector_id)
        target = self.targets[vector_id]
        pinned_target, = (row for row in self._read_handoff_source(vector_pin)['vectors']
                          if row['id'] == vector_id)
        self._assert_outcome(target, pinned_target)
        market = self._read_handoff_source(market_pin)
        self.assertEqual(market['fixture'], {key: vector_pin[key] for key in ('path', 'sha256', 'gitBlob')})
        receipt_pointer = '/receipts/resale-market~1market-accept'
        receipt_ref = commerce.MARKET_RECEIPTS + '#' + receipt_pointer
        gold = self._pointer_value(market, receipt_pointer)
        payment = 'resale-market/market-pay'
        self.assertEqual(target['setup'][-1], payment)
        envelope = target['envelope']
        identity = fixture['recovery_request']
        self.assertEqual(identity, {
            'actor': envelope['actor'], 'operation_id': envelope['operationId'],
            'subject': {'action': envelope['action'], 'field': 'transfer_id',
                        'id': envelope['body']['transfer_id']},
        })

        transport = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        binding_fields = ('manifest_sha256', 'method', 'path', 'query')
        bindings = {tuple(row[field] for field in binding_fields): index
                    for index, row in enumerate(transport['bindings'])}
        self.assertEqual(len(bindings), len(transport['bindings']))
        for index, (case, history, fault) in enumerate(zip(
            fixture['cases'], historical['cases'], ('before_dispatch', 'after_dispatch'), strict=True,
        )):
            with self.subTest(fault_point=fault):
                expected_case = ('loss-' + fault.replace('_', '-'), fault)
                self.assertEqual((case['id'], case['fault_point']), expected_case)
                self.assertEqual((history['id'], history['fault_point']), expected_case)
                self.assertEqual(case['caller_observation_ref'], f'{historical_path}#/expected_caller')
                self.assertEqual(case['producer_evidence_ref'], f'{historical_path}#/cases/{index}/producer_evidence')
                evidence = history['producer_evidence']
                after_dispatch = fault == 'after_dispatch'
                self.assertEqual(evidence['dispatches'], int(after_dispatch))
                self.assertEqual(evidence['hidden_receipt_id'], vector_id if after_dispatch else None)

                gate, setup = self._replay_setup(target)
                listing = setup[payment][1]['listing']
                self.assertEqual((listing['phase'], listing['settlement_id'], listing['settlement_gate']),
                                 ('PAYMENT_NOTED', None, 'UNBOUND'))
                gate.browser_origin = None
                gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
                gate.max_body_bytes = MAX_BODY_BYTES
                gate.admit = AdmitGate(MAX_IN_FLIGHT)

                def run_inline(job, _timeout, *, read_only):
                    self.assertIs(read_only, True)
                    return job()

                with (
                    patch.object(gate, 'perform', wraps=gate.perform) as dispatch,
                    patch.object(gate, 'on_core', side_effect=run_inline),
                ):
                    caller, first_receipt = self._replay_transfer_loss(gate, target, after_dispatch, evidence)
                    self._assert_outcome(caller, historical['expected_caller'])
                    self.assertEqual(dispatch.call_count, evidence['dispatches'])
                    self._check_transfer_recovery_reads(
                        gate, case, identity, evidence['right'], bindings, receipt_ref, gold, first_receipt,
                    )
                    self.assertEqual(dispatch.call_count, evidence['dispatches'])

    def _replay_transfer_loss(self, gate, target, after_dispatch, evidence):
        envelope = target['envelope']
        before = commerce.snapshot(gate.fsm)
        first_receipt = None

        def drop_reply(request):
            nonlocal first_receipt
            if after_dispatch:
                _, receipt = self._check_dispatch(gate, {**target, 'envelope': request})
                first_receipt = commerce.canonical(receipt).encode('utf-8')
            raise TimeoutError('transfer reply lost')

        transport = Mock(side_effect=drop_reply)
        with self.assertRaisesRegex(TimeoutError, 'transfer reply lost'):
            transport(deepcopy(envelope))
        transport.assert_called_once_with(envelope)
        after = commerce.snapshot(gate.fsm)
        for name, (_, journal) in after.items():
            prior = before[name][1]
            self._assert_outcome(journal[:len(prior)], prior)
            appended = journal[len(prior):]
            self.assertEqual(len(appended), evidence['journal_delta'][name], name)
            self._assert_outcome([
                {key: entry[key] for key in ('op', 'subject_id', 'idempotency_key')}
                for entry in appended
            ], evidence['appended_journal_entries'].get(name, []))
        if not after_dispatch:
            self._assert_unchanged(target, before, after)
        caller = {
            'operationId': envelope['operationId'], 'idempotency_key': envelope['body']['idempotency_key'],
            'receipt': None, 'outcome': 'UNKNOWN',
            'attempts': transport.call_count, 'follow_up_calls': transport.call_count - 1,
        }
        return caller, first_receipt

    def _check_transfer_recovery_reads(self, gate, case, identity, right, bindings, receipt_ref, gold,
                                       first_receipt):
        after_dispatch = case['fault_point'] == 'after_dispatch'
        statuses = {'request-cut': 'CUT_AVAILABLE' if after_dispatch else 'UNKNOWN'}
        if after_dispatch:
            statuses['recover-first-receipt'] = 'ACCEPTED'
        observations = case['observations']
        self.assertEqual(set(observations), {*statuses, 'right-buyer-1', 'right-buyer-2'})
        responses = {}
        for name in (*statuses, 'right-buyer-1', 'right-buyer-2'):
            with self.subTest(read=name):
                observation = observations[name]
                request = deepcopy(observation['request'])
                expected = deepcopy(observation['response'])
                if name in statuses:
                    position, query = 15, 'get_operation_recovery'
                    self.assertEqual(observation['http_status'], 200)
                    if name == 'request-cut':
                        self.assertEqual(request, {**identity, 'request_cut': True})
                    else:
                        self.assertEqual(request, identity)
                        self.assertEqual(observation['receipt_ref'], receipt_ref)
                        source = observation['through_from']
                        self.assertEqual(source, {'step': 'request-cut', 'response_pointer': '/accepted_through'})
                        request['through'] = self._pointer_value(responses[source['step']], source['response_pointer'])
                    body = expected if statuses[name] == 'UNKNOWN' else expected['body']
                    self._assert_outcome(body, {'status': statuses[name], 'retry_granted': False})
                else:
                    position, query = 12, 'get_right'
                    buyer = name.removeprefix('right-')
                    self.assertEqual(request, {'actor': buyer, 'right_id': 'issue-1'})
                    self.assertEqual(observation['http_status'], 200 if buyer == right['holder_role'] else 404)

                key = observation['binding_key']
                self.assertEqual(set(key), {'manifest_sha256', 'method', 'path', 'query'})
                self.assertEqual((key['method'], key['path'], key['query']),
                                 ('POST', f'/x-kix-contract-only/read/{query}', query))
                self.assertEqual(bindings[tuple(key[field] for field in
                                                ('manifest_sha256', 'method', 'path', 'query'))], position)
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                before = commerce.snapshot(gate.fsm)
                status, result, dispatch = self._route_read(gate, key['method'], key['path'], request)
                self._assert_unchanged({'id': name}, before, commerce.snapshot(gate.fsm))
                self.assertEqual(dispatch['journalDecision'], 'read_only')

                if name in statuses:
                    recovery = result if statuses[name] == 'UNKNOWN' else result['body']
                    self.assertIs(recovery['retry_granted'], False)
                if 'accepted_through' in expected:
                    cut = result['accepted_through']
                    self.assertEqual(cut['journal_entries'], len(before['resale'][1]))
                    for field, length in (('generation', 32), ('token', 64)):
                        self.assertEqual(expected['accepted_through'][field], '<process-local>')
                        self.assertRegex(cut[field], rf'^[0-9a-f]{{{length}}}$')
                        expected['accepted_through'][field] = cut[field]
                    digest = hashlib.sha256(commerce.canonical({'query': query, 'input': request}).encode()).hexdigest()
                    self.assertEqual(result['query_digest'], digest)
                    if name == 'recover-first-receipt':
                        self.assertEqual(expected['query_digest'], '<request-digest>')
                        expected['query_digest'] = digest
                        self.assertEqual(cut, request['through'])
                        recovered = commerce.canonical(result['body']['receipt']).encode('utf-8')
                        self.assertEqual(recovered, first_receipt)
                        expected['body']['receipt'] = gold
                if query == 'get_right':
                    if buyer == right['holder_role']:
                        actual = result['body']['right']
                        self._assert_outcome({field: actual[field] for field in right}, right)
                    else:
                        self._assert_outcome(result, {'error': 'NOT_FOUND', 'rejected': True})
                self._assert_outcome((status, result), (observation['http_status'], expected))
                responses[name] = result

    def test_buyer_relist_after_close(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        base = COMMERCE_FIXTURES.relative_to(ROOT).as_posix()
        fixture = json.loads((COMMERCE_FIXTURES / 'commerce_buyer_relist_after_close_v1.json').read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-buyer-relist-after-close/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        sources = fixture['sources']
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'input': f'{base}/commerce_temporal_inputs_v1.json',
            'outcome': f'{base}/commerce_temporal_receipts_v1.json',
            'closed_resale': f'{base}/commerce_closed_resale_ticket_v1.json',
            'binding_index': COMMERCE_READ_TRANSPORT,
            'command_contract': 'docs/contracts/openapi/fsm-command-contract.json',
        })
        source = {name: self._read_handoff_source(pin) for name, pin in sources.items()}
        closed = source['closed_resale']
        self.assertEqual(closed['sources'], {name: sources[name] for name in closed['sources']})
        self.assertEqual(source['outcome']['fixture'], sources['input'])
        inputs, outcomes = (source[name]['cases'][1] for name in ('input', 'outcome'))
        self.assertEqual((fixture['case_id'], closed['case_id'], inputs['id'], outcomes['id']),
                         ('transfer-stale-presentations',) * 4)
        input_steps = sources['input']['path'] + '#/cases/1/steps'
        self.assertEqual(fixture['source_prefix'], closed['source_prefix'])
        self.assertEqual(fixture['source_prefix']['through_step'], 12)
        self.assertEqual(inputs['steps'][12]['id'], 'admission-adopt')

        self.enterContext(patch('socket.socket', side_effect=AssertionError('socket opened in relist replay')))
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        for number, (step, golden) in enumerate(zip(inputs['steps'][:13], outcomes['steps'][:13], strict=True)):
            step_id, action, body = step['id'], step['action'], step['body']
            with self.subTest(step=step_id):
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']),
                                 (step_id, action, f'{input_steps}/{number}/body'))
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': 'op-closed-resale-prefix-' + step_id,
                    'actor': body.get('gate_role', 'fixture-actor'), 'action': action, 'body': body,
                }})
                self._assert_outcome((status, payload), (200, golden['receipt']))
                self.assertEqual(dispatch['journalDecision'], 'inactive')
        close = closed['close_write']
        status, receipt, dispatch = self._parse_and_dispatch(gate, close)
        self._assert_outcome((status, receipt), (200, close['receipt']))
        self.assertEqual(dispatch['journalDecision'], 'inactive')
        listing = receipt['listing']
        self.assertEqual((listing['listing_id'], listing['phase'], listing['transfer_id']),
                         ('list-1', 'CLOSED', 'transfer-1'))
        self.assertIs(listing['terminal'], True)

        issued = outcomes['steps'][5]['receipt']['reservation']
        transferred = outcomes['steps'][10]['receipt']['right']
        self.assertEqual((issued['reservation_id'], issued['buyer_role'], issued['issuance_id'],
                          issued['right']['holder_role'], issued['right']['version']),
                         ('reserve-1', 'buyer-1', 'issue-1', 'buyer-1', 1))
        self.assertEqual((transferred['right_id'], transferred['holder_role'], transferred['version']),
                         ('issue-1', 'buyer-2', 2))
        transport = source['binding_index']
        openapi, resale_contracts = self._release_replay_read_contracts(
            transport, ((10, 'list_open_listings'), (11, 'get_listing'), (12, 'get_right')),
        )
        booking_key = {'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256, 'method': 'POST',
                       'path': LOCAL_CALL_PATH, 'query': 'get_booking'}
        matches = [i for i, row in enumerate(transport['bindings'])
                   if all(row[field] == value for field, value in booking_key.items())]
        self.assertEqual(matches, [1])
        binding = transport['bindings'][1]
        self.assertEqual((binding['grants'], binding['request_subject']), ('none', 'body.reservation_id'))
        profile, = (row for row in transport['profiles']
                    if row['manifest_sha256'] == booking_key['manifest_sha256'])
        self.assertEqual((profile['profile_revision'], profile['grants'], profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))

        def journal_hashes(before, after):
            return {
                point: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in snapshot.items()}
                for point, snapshot in (('before', before), ('after', after))
            }

        before_relist, after_relist = fixture['checkpoints']
        for checkpoint, step_id in ((before_relist, 'close'), (after_relist, 'relist-refused')):
            self.assertEqual(checkpoint['step_id'], step_id)
            requests = {
                'get_right': {'actor': 'buyer-2', 'right_id': 'issue-1'},
                'get_booking': {
                    'operationId': 'op-buyer-relist-booking-' + step_id, 'actor': 'buyer-1',
                    'action': 'get_booking', 'body': {'reservation_id': 'reserve-1'},
                },
            }
            if checkpoint is after_relist:
                relist = fixture['relist_write']
                action = 'resale_list_resale'
                body = {
                    **inputs['steps'][8]['body'], 'listing_id': 'list-2', 'version': 2, 'seller_role': 'buyer-2',
                    'recipient_role': 'buyer-3', 'idempotency_key': 'relist-list-2',
                }
                self._assert_outcome(relist['envelope'], {
                    'operationId': 'op-buyer-relist-after-close', 'actor': 'buyer-2', 'action': action, 'body': body,
                })
                self.assertEqual((relist['method'], relist['path']), ('POST', LOCAL_CALL_PATH))
                contract = source['command_contract']
                self.assertTrue(self._matches_schema(contract['commands'][action]['schema'], body, contract))
                before = commerce.snapshot(gate.fsm)
                status, payload, dispatch = self._route_read(gate, 'POST', LOCAL_CALL_PATH, relist['envelope'])
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': step_id}, before, after)
                refusal = (422, {'error': 'NOT_HOLDER', 'rejected': True})
                self._assert_outcome((status, payload), refusal)
                self._assert_outcome((relist['http_status'], relist['rejection']), refusal)
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                self._assert_outcome(relist['journal_entries_appended'], 0)
                self.assertEqual(relist['journal_sha256'], journal_hashes(before, after))
                requests.update(get_listing={'actor': 'buyer-2', 'listing_id': 'list-1'},
                                list_open_listings={'actor': 'viewer'})
            self.assertEqual(checkpoint['observations'].keys(), requests.keys())
            for query, request in requests.items():
                with self.subTest(checkpoint=step_id, read=query):
                    observation = checkpoint['observations'][query]
                    local = query == 'get_booking'
                    if local:
                        key, binding_ref = booking_key, f'{COMMERCE_READ_TRANSPORT}#/bindings/1'
                        machine, entries, decision = 'reservation', 7, 'inactive'
                        digest_input = {'action': query, 'body': request['body']}
                    else:
                        key, binding_ref, request_schema, response_schema = resale_contracts[query]
                        self.assertTrue(self._matches_schema(request_schema, request, openapi))
                        machine, entries, decision = 'resale', 6, 'read_only'
                        digest_input = {'query': query, 'input': request}
                    self.assertEqual((observation['binding_key'], observation['binding_ref']), (key, binding_ref))
                    self._assert_outcome(observation['request'], request)
                    before = commerce.snapshot(gate.fsm)
                    self.assertEqual(set(before), {'reservation', 'resale', 'admission', 'settlement', 'credit'})
                    status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                    after = commerce.snapshot(gate.fsm)
                    self._assert_unchanged({'id': query}, before, after)
                    self.assertEqual(observation['journal_sha256'], journal_hashes(before, after))
                    self.assertEqual((status, observation['http_status'], dispatch['journalDecision']),
                                     (200, 200, decision))
                    self.assertEqual(response['query_digest'],
                                     hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
                    cut = response['accepted_through']
                    state, journal = before[machine]
                    self.assertEqual((cut['journal_entries'], len(journal)), (entries, entries))
                    self.assertEqual(cut['logical_time_ms'], json.loads(state)['logical_time_ms'])
                    if local:
                        self.assertEqual(response['query'], query)
                        self._assert_outcome(response['result'], issued)
                    else:
                        self.assertTrue(self._matches_schema(response_schema, response, openapi))
                        self.assertEqual(cut['source'], machine)
                        self.assertTrue(gate.resale_reads._covers(cut, cut))
                        for field in ('generation', 'token'):
                            cut[field] = '<process-local>'
                        view = response['body']
                        if query == 'get_right':
                            self._assert_outcome(view['right'], transferred)
                            ticket = view['ticket']
                            self.assertEqual((ticket['right_id'], ticket['holder_role'], ticket['version'],
                                              ticket['reservation_id']), ('issue-1', 'buyer-2', 2, 'reserve-1'))
                            self.assertIs(ticket['eligible'], True)
                            self.assertIsNone(ticket['active_listing_id'])
                        elif query == 'get_listing':
                            self._assert_outcome(view, listing)
                        else:
                            self._assert_outcome(view, {'entries': [], 'next_cursor': None, 'truncated': False})
                    self._assert_outcome(response, observation['response'])

    def test_original_booking_after_resale(self):
        fixture_path = COMMERCE_FIXTURES / 'commerce_original_booking_after_resale_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-original-booking-after-resale/1')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        source_paths = {
            'vectors': commerce.VECTORS, 'input': commerce.INPUTS, 'outcome': commerce.RECEIPTS,
            'booking_receipts': commerce.BOOKING_BRANCH_RECEIPTS, 'binding_index': COMMERCE_READ_TRANSPORT,
        }
        self.assertEqual({key: pin['path'] for key, pin in fixture['sources'].items()}, source_paths)
        sources = {key: self._read_handoff_source(pin) for key, pin in fixture['sources'].items()}
        self.assertEqual(sources['booking_receipts']['fixture'], fixture['sources']['vectors'])
        branch = sources['booking_receipts']['receipts']
        payment = branch['booking-resale/payment-A']['reservation']['payment_ref']
        booking = branch['booking-resale/issue-A']['reservation']
        self.assertEqual(tuple(booking[key] for key in (
            'reservation_id', 'order_id', 'buyer_role', 'payment_ref', 'issuance_id',
        )), ('reserve-A', 'order-A', 'buyer-A', payment, 'issue-A'))
        self.assertEqual(payment, 'a1' * 32)

        prefix = 'booking-resale/'
        refused = self.targets[prefix + 'accept-A-before-commit']
        self.assertEqual(len(refused['setup']), 15)
        gate, setup = self._replay_setup(refused)
        for step_id in ('payment-A', 'issue-A'):
            self._assert_outcome(setup[prefix + step_id], (200, branch[prefix + step_id]))
        self._enable_inline_reads(gate, resale_only=False)
        checkpoints = (
            (22, 'accept-A-before-commit', 'buyer-A', 1, (6, 6, 3, 0, 0)),
            (23, 'settle-resale-commit', 'buyer-A', 1, (6, 6, 4, 0, 0)),
            (24, 'accept-A', 'buyer-B', 2, (6, 7, 4, 0, 0)),
        )
        executed = list(refused['setup'])
        for checkpoint, (index, step_id, holder, version, counts) in zip(
            fixture['checkpoints'], checkpoints, strict=True,
        ):
            with self.subTest(checkpoint=step_id):
                vector = self.targets[prefix + step_id]
                source_step = sources['input']['steps'][index]
                outcome = sources['outcome']['steps'][index]
                right_index = 24 if step_id == 'accept-A' else 21
                right = sources['outcome']['steps'][right_index]['receipt']['right']
                field = 'rejection_code' if step_id == 'accept-A-before-commit' else 'receipt'
                self.assertEqual(vector['setup'], executed)
                self.assertEqual((checkpoint['step_id'], source_step['id'], outcome['id']), (step_id,) * 3)
                self.assertEqual(vector['input_index'], index)
                self.assertEqual(checkpoint['input_ref'], outcome['input_ref'])
                self.assertEqual(checkpoint['input_ref'], f'{commerce.INPUTS}#/steps/{index}/body')
                self._assert_outcome(vector['envelope']['body'], source_step['body'])
                self.assertEqual(checkpoint['write_outcome_refs'], {
                    'checkpoint': f'{commerce.RECEIPTS}#/steps/{index}/{field}',
                    'primary_payment': f'{commerce.BOOKING_BRANCH_RECEIPTS}#/receipts/booking-resale~1payment-A',
                    'issuance': f'{commerce.BOOKING_BRANCH_RECEIPTS}#/receipts/booking-resale~1issue-A',
                    'current_right': f'{commerce.RECEIPTS}#/steps/{right_index}/receipt/right',
                })
                if step_id == 'settle-resale-commit':
                    self.assertEqual(outcome['receipt']['settlement']['phase'], 'COMMITTED')
                else:
                    transfer_number = 2 if step_id == 'accept-A' else 1
                    self.assertEqual((source_step['body']['transfer_id'], source_step['body']['idempotency_key']),
                                     (f'transfer-A-{transfer_number}', f'key-accept-{transfer_number}'))
                if field == 'rejection_code':
                    self.assertEqual(outcome[field], 'SETTLEMENT_NOT_COMMITTED')
                    expected = (422, {'error': outcome[field], 'rejected': True})
                else:
                    expected = (200, outcome[field])
                self._assert_outcome(self._check_dispatch(gate, vector), expected)
                executed.append(vector['id'])
                state = commerce.snapshot(gate.fsm)
                machines = ('reservation', 'resale', 'settlement', 'admission', 'credit')
                self.assertEqual(set(state), set(machines))
                self.assertEqual(tuple(len(state[machine][1]) for machine in machines), counts)
                self.assertEqual((right['right_id'], right['holder_role'], right['version']),
                                 ('issue-A', holder, version))
                payment_ref = 'c3' * 32 if version == 2 else payment
                self.assertEqual(right['last_payment'], payment_ref)
                self._check_original_booking_reads(gate, checkpoint, sources['binding_index'], booking, right)

    def _check_original_booking_reads(self, gate, checkpoint, transport, booking, right):
        observations = checkpoint['observations']
        self.assertEqual(set(observations), {'get_booking', 'right-buyer-A', 'right-buyer-B'})
        for name, observation in observations.items():
            with self.subTest(read=name):
                if name == 'get_booking':
                    position, query, path, machine = (1, 'get_booking', '/x-kix-contract-only/local-call', 'reservation')
                    body = {'reservation_id': 'reserve-A'}
                    request = {
                        'operationId': 'op-original-booking-' + checkpoint['step_id'],
                        'actor': 'buyer-A', 'action': query, 'body': body,
                    }
                    status = 200
                    digest_input = {'action': query, 'body': body}
                else:
                    position, query, path, machine = (12, 'get_right', '/x-kix-contract-only/read/get_right', 'resale')
                    buyer = name.removeprefix('right-')
                    request = {'actor': buyer, 'right_id': 'issue-A'}
                    status = 200 if buyer == right['holder_role'] else 404
                    digest_input = {'query': query, 'input': request}
                key = observation['binding_key']
                self.assertEqual(set(key), {'manifest_sha256', 'method', 'path', 'query'})
                self.assertEqual((key['method'], key['path'], key['query']), ('POST', path, query))
                binding, = (row for row in transport['bindings'] if all(row[k] == v for k, v in key.items()))
                self.assertIs(binding, transport['bindings'][position])
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                self._assert_outcome(observation['request'], request)

                before = commerce.snapshot(gate.fsm)
                observed_status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                after = commerce.snapshot(gate.fsm)
                self._assert_unchanged({'id': name}, before, after)
                self.assertEqual(observation['journal_sha256'], {
                    label: {source: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                            for source, (_, journal) in snapshot.items()}
                    for label, snapshot in (('before', before), ('after', after))
                })
                self.assertEqual(dispatch['journalDecision'], 'inactive' if machine == 'reservation' else 'read_only')
                expected = deepcopy(observation['response'])
                if status == 200:
                    self.assertEqual(response['query_digest'],
                                     hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
                    cut = response['accepted_through']
                    state, journal = before[machine]
                    self.assertEqual(cut['journal_entries'], len(journal))
                    self.assertEqual(cut['logical_time_ms'], json.loads(state)['logical_time_ms'])
                    if machine == 'reservation':
                        self._assert_outcome(response['result'], booking)
                    else:
                        self._assert_outcome(response['body']['right'], right)
                        ticket = response['body']['ticket']
                        self.assertEqual(ticket['reservation_id'], booking['reservation_id'])
                        self.assertEqual(tuple(ticket[field] for field in ('right_id', 'holder_role', 'version')),
                                         tuple(right[field] for field in ('right_id', 'holder_role', 'version')))
                        self.assertEqual(cut['source'], machine)
                        self.assertRegex(cut['generation'], r'^[0-9a-f]{32}$')
                        self.assertTrue(gate.resale_reads._covers(cut, cut))
                        for field in ('generation', 'token'):
                            self.assertEqual(expected['accepted_through'][field], '<process-local>')
                            expected['accepted_through'][field] = cut[field]
                else:
                    self._assert_outcome(response, {'error': 'NOT_FOUND', 'rejected': True})
                self._assert_outcome((observed_status, response), (status, expected))
                self._assert_outcome(observation['http_status'], status)

    def test_refused_transfer_recovery(self):
        from integration_gate.constants import DEFAULT_TIMEOUT_SECONDS, MAX_BODY_BYTES, MAX_IN_FLIGHT
        from readiness.policy import AdmitGate

        fixture_path = COMMERCE_FIXTURES / 'commerce_refused_transfer_recovery_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-refused-transfer-recovery/1')
        source = fixture['source_write']
        history_path = fixture_path.with_name('commerce_withheld_resale_refusal_v1.json').relative_to(ROOT)
        self.assertEqual(source['path'], history_path.as_posix())
        history = self._read_handoff_source(source)
        self.assertEqual((source['profile_revision'], source['recovery_lookup'], history['recovery_lookup']),
                         (COMMERCE_REVISION, 'NOT_BOUND', 'NOT_BOUND'))
        vector_pin = dict(history['source_vector'])
        refused_id = 'booking-resale/accept-A-before-commit'
        commit_id = 'booking-resale/settle-resale-commit'
        accept_id = 'booking-resale/accept-A'
        self.assertEqual(vector_pin.pop('id'), refused_id)
        self.assertEqual(vector_pin['path'], commerce.VECTORS)
        self.assertEqual(history['source_journey_receipts']['path'], commerce.RECEIPTS)
        self.assertEqual(history['source_booking_branch_receipts']['path'], commerce.BOOKING_BRANCH_RECEIPTS)
        vectors = {row['id']: row for row in self._read_handoff_source(vector_pin)['vectors']}
        steps = self._read_handoff_source(history['source_journey_receipts'])['steps']
        self._assert_outcome(steps, self.golden_steps)
        booking = self._read_handoff_source(history['source_booking_branch_receipts'])
        self._assert_outcome(booking['fixture'], vector_pin)
        refused, commit, accept = (self.targets[vid] for vid in (refused_id, commit_id, accept_id))
        for vector in (refused, commit, accept):
            self._assert_outcome(vector, vectors[vector['id']])
        self.assertEqual(len(refused['setup']), 15)
        self.assertEqual(refused['setup'][-1], 'booking-resale/bind-resale')
        self.assertEqual(commit['setup'], refused['setup'] + [refused_id])
        self.assertEqual(accept['setup'], commit['setup'] + [commit_id])
        self.assertEqual(commit['expected']['journal_delta'], {'settlement': 1})
        self.assertEqual(accept['expected']['journal_delta'], {'resale': 1})

        identities = {}
        for vector, transfer_id, write_key in (
            (refused, 'transfer-A-1', 'key-accept-1'), (accept, 'transfer-A-2', 'key-accept-2'),
        ):
            envelope = vector['envelope']
            self.assertEqual((envelope['body']['listing_id'], envelope['body']['transfer_id'],
                              envelope['body']['idempotency_key']), ('listing-A', transfer_id, write_key))
            identities[transfer_id] = {
                'actor': envelope['actor'], 'operation_id': envelope['operationId'],
                'subject': {'action': envelope['action'], 'field': 'transfer_id', 'id': transfer_id},
            }
        transport = json.loads((ROOT / COMMERCE_READ_TRANSPORT).read_bytes())
        for case, historical_index in zip(fixture['cases'], (2, 0), strict=True):
            with self.subTest(case=case['id']):
                historical = history['cases'][historical_index]
                self.assertEqual((case['id'], case['fault_point']), (historical['id'], historical['fault_point']))
                prefix = f'/cases/{historical_index}'
                for field, pointer in (('caller_observation_ref', '/expected_caller'),
                                       ('producer_evidence_ref', '/producer_evidence')):
                    self.assertEqual(case[field], f'{history_path}#{prefix}{pointer}')
                withheld = historical_index == 2
                writes = (refused,) if withheld else (refused, commit, accept)
                write_refs = {
                    vector['id']: f'{commerce.RECEIPTS}#/steps/{vector["input_index"]}/'
                                  + ('rejection_code' if vector is refused else 'receipt')
                    for vector in writes
                }
                self._assert_outcome(case['write_outcome_refs'], write_refs)
                gate, setup = self._replay_setup(refused)
                for step in ('order-A', 'payment-A', 'issue-A'):
                    vid = 'booking-resale/' + step
                    self._assert_outcome(setup[vid], (200, booking['receipts'][vid]))
                gate.browser_origin = None
                gate.request_timeout_seconds = DEFAULT_TIMEOUT_SECONDS
                gate.max_body_bytes = MAX_BODY_BYTES
                gate.admit = AdmitGate(MAX_IN_FLIGHT)

                def run_inline(job, _timeout, *, read_only):
                    self.assertIs(read_only, True)
                    return job()

                with (
                    patch.object(gate, 'perform', wraps=gate.perform) as dispatch,
                    patch.object(gate, 'on_core', side_effect=run_inline),
                ):
                    code = self._pointer_value({'steps': steps}, write_refs[refused_id].split('#')[1])
                    self.assertEqual(code, 'SETTLEMENT_NOT_COMMITTED')
                    self._check_refused_transfer_attempt(gate, refused, historical, code, withheld)
                    self.assertEqual(dispatch.call_count, historical['producer_evidence']['dispatches'])
                    receipt = None
                    for vector in writes[1:]:
                        write_ref = write_refs[vector['id']]
                        golden = self._pointer_value({'steps': steps}, write_ref.split('#')[1])
                        status, receipt = self._check_dispatch(gate, vector)
                        self._assert_outcome((status, receipt), (200, golden))
                    self.assertEqual(dispatch.call_count, len(writes))
                    self._check_refused_transfer_reads(
                        gate, case, transport, identities, receipt,
                        steps[24]['receipt'] if not withheld else None, dispatch, len(writes),
                    )

    def _check_refused_transfer_attempt(self, gate, target, historical, code, withheld):
        before = commerce.snapshot(gate.fsm)
        envelope = target['envelope']
        evidence = historical['producer_evidence']

        def send(request):
            outcome = self._check_dispatch(gate, {**target, 'envelope': request})
            self._assert_outcome(outcome, (422, {'error': code, 'rejected': True}))
            after = commerce.snapshot(gate.fsm)
            self._assert_outcome(evidence['refusal_codes'], [outcome[1]['error']])
            self._assert_outcome(evidence['journal_delta'], {
                name: len(journal) - len(before[name][1]) for name, (_, journal) in after.items()
            })
            resale = gate.fsm.machines['resale']
            listing = resale.view('listing-A')
            right = resale.view_right(listing['right_id'])['right']
            settlement = gate.fsm.machines['settlement'].view(listing['settlement_id'])
            for field, view in (('listing', listing), ('right', right), ('settlement', settlement)):
                self._assert_outcome({key: view[key] for key in evidence[field]}, evidence[field])
            if withheld:
                raise TimeoutError('resale refusal withheld')
            return outcome

        transport = Mock(side_effect=send)
        caller = {
            'operationId': envelope['operationId'], 'idempotency_key': envelope['body']['idempotency_key'],
            'receipt': None,
        }
        try:
            status, reply = transport(deepcopy(envelope))
        except TimeoutError as error:
            self.assertTrue(withheld)
            self.assertEqual(str(error), 'resale refusal withheld')
            caller['outcome'] = 'UNKNOWN'
        else:
            self.assertFalse(withheld)
            self.assertEqual(status, 422)
            caller.update(outcome='business-reject', rejection_code=reply['error'])
        transport.assert_called_once_with(envelope)
        caller.update(attempts=transport.call_count, follow_up_calls=transport.call_count - 1)
        self._assert_outcome(caller, historical['expected_caller'])

    def _check_refused_transfer_reads(self, gate, case, transport, identities, receipt, golden, dispatch, writes):
        refused, accepted = identities['transfer-A-1'], identities['transfer-A-2']
        recovery_requests = ({
            'request-cut-A-1': ({**refused, 'request_cut': True}, 'UNKNOWN'),
        } if receipt is None else {
            'request-cut-A-2': ({**accepted, 'request_cut': True}, 'CUT_AVAILABLE'),
            'recover-A-1': (refused, 'UNKNOWN'),
            'recover-A-2': (accepted, 'ACCEPTED'),
        })
        holder, version = ('buyer-A', 1) if receipt is None else ('buyer-B', 2)
        holder_read = 'right-' + holder
        self.assertEqual(set(case['observations']), {*recovery_requests, holder_read})
        cut = None
        for name in (*recovery_requests, holder_read):
            with self.subTest(read=name):
                observation = case['observations'][name]
                request = deepcopy(observation['request'])
                expected = deepcopy(observation['response'])
                if name == holder_read:
                    position, query = 12, 'get_right'
                    self._assert_outcome(request, {'actor': holder, 'right_id': 'issue-A'})
                else:
                    position, query = 15, 'get_operation_recovery'
                    expected_request, expected_status = recovery_requests[name]
                    self._assert_outcome(request, expected_request)
                    if name.startswith('recover-'):
                        self.assertEqual(observation['through_from'], {
                            'step': 'request-cut-A-2', 'response_pointer': '/accepted_through',
                        })
                        self.assertIsNotNone(cut)
                        request['through'] = cut
                    recovery = expected if expected_status == 'UNKNOWN' else expected['body']
                    self._assert_outcome(recovery, {'status': expected_status, 'retry_granted': False})
                key = observation['binding_key']
                binding_fields = ('manifest_sha256', 'method', 'path', 'query')
                bindings = transport['bindings']
                matches = [i for i, row in enumerate(bindings) if {f: row[f] for f in binding_fields} == key]
                self.assertEqual(matches, [position])
                self.assertEqual(observation['binding_ref'], f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}')
                self.assertEqual((key['method'], key['path'], key['query']),
                                 ('POST', f'/x-kix-contract-only/read/{query}', query))
                self.assertEqual(observation['http_status'], 200)

                before = commerce.snapshot(gate.fsm)
                status, result, audit = self._route_read(gate, key['method'], key['path'], request)
                self._assert_unchanged({'id': name}, before, commerce.snapshot(gate.fsm))
                self.assertEqual(audit['journalDecision'], 'read_only')
                self.assertEqual(dispatch.call_count, writes)
                if 'accepted_through' in expected:
                    watermark = result['accepted_through']
                    self.assertEqual(watermark['journal_entries'], len(before['resale'][1]))
                    for field, length in (('generation', 32), ('token', 64)):
                        self.assertEqual(expected['accepted_through'][field], '<process-local>')
                        self.assertRegex(watermark[field], rf'^[0-9a-f]{{{length}}}$')
                        expected['accepted_through'][field] = watermark[field]
                    digest = hashlib.sha256(
                        commerce.canonical({'query': query, 'input': request}).encode()
                    ).hexdigest()
                    self.assertEqual(result['query_digest'], digest)
                    if name == 'recover-A-2':
                        self.assertEqual(expected['query_digest'], '<request-digest>')
                        expected['query_digest'] = digest
                        self._assert_outcome(watermark, cut)
                        self.assertEqual(observation['receipt_ref'], case['write_outcome_refs']['booking-resale/accept-A'])
                        self._assert_outcome(result['body']['receipt'], receipt)
                        expected['body']['receipt'] = golden
                    elif name == 'request-cut-A-2':
                        cut = watermark
                if name == holder_read:
                    right = result['body']['right']
                    self._assert_outcome((right['right_id'], right['holder_role'], right['version']),
                                         ('issue-A', holder, version))
                self._assert_outcome((status, result), (observation['http_status'], expected))

    def test_refund_after_resale_transfer_reads(self):
        from integration_gate.constants import LOCAL_CALL_PATH

        fixture_path = COMMERCE_FIXTURES / 'commerce_refund_after_resale_transfer_reads_v1.json'
        fixture = json.loads(fixture_path.read_bytes())
        self.assertEqual(fixture['record_schema_version'], 'kix-commerce-refund-after-resale-transfer-reads/1')
        self.assertEqual(fixture['record_kind'], 'IN_PROCESS_MOCK_READ_VECTORS')
        self.assertIs(fixture['normative'], False)
        self.assertEqual(fixture['consumer'], 'kix-commerce-apps')
        self.assertEqual(fixture['case_id'], 'refund-after-resale-transfer')
        self.assertEqual(fixture['qualifications'], {
            'product_policy': 'UNDETERMINED',
            'provider_facts': 'UNDETERMINED',
            'legal_and_accounting_effects': 'UNDETERMINED',
            'economic_finality': 'UNDETERMINED',
            'external_commerce_acceptance': 'UNVERIFIED',
            'admission_during_refund': (
                'NOT_ASSERTED_CONTRACT_UNDEFINED_SECTION_8B_OWNED_BY_PLAN_COMMERCE_ADMISSION_DURING_REFUND'
            ),
            'refund_returns_ownership': (
                'NOT_ASSERTED_CONTRACT_UNDEFINED_SECTION_8B_OWNERSHIP_STAYS_WITH_BUYER_2_IN_MOCK'
            ),
            'post_resale_refund_eligibility': 'OBSERVED_MOCK_CHARACTERIZATION_ONLY_SECTION_8B',
        })
        sources = fixture['sources']
        input_path = 'reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_inputs_v1.json'
        outcome_path = (
            'reference/booking_resale_admission/fixtures/commerce_refund_after_resale_transfer_receipts_v1.json'
        )
        self.assertEqual({name: pin['path'] for name, pin in sources.items()}, {
            'input': input_path,
            'outcome': outcome_path,
            'binding_index': COMMERCE_READ_TRANSPORT,
            'command_contract': 'docs/contracts/openapi/fsm-command-contract.json',
        })
        source = {name: self._read_handoff_source(pin) for name, pin in sources.items()}
        self.assertEqual(source['outcome']['fixture'], sources['input'])
        inputs, outcomes = (source[name]['cases'][0] for name in ('input', 'outcome'))
        self.assertEqual((inputs['id'], outcomes['id']), ('refund-after-resale-transfer',) * 2)
        self.assertEqual(len(inputs['steps']), 20)
        self.assertEqual(len(outcomes['steps']), 20)

        transport = source['binding_index']
        self.assertEqual([row['status'] for row in transport['pending_product_reads']], ['NOT_BOUND'] * 7)
        resale_openapi, resale_contracts = self._release_replay_read_contracts(
            transport, ((10, 'list_open_listings'), (12, 'get_right')),
        )
        self.assertIsNone(transport['bindings'][10]['request_subject'])
        self.assertEqual(transport['bindings'][12]['request_subject'], 'right_id')

        local_profile, = (row for row in transport['profiles']
                          if row['manifest_sha256'] == READ_MODEL_REFERENCE_MANIFEST_SHA256)
        self.assertEqual((local_profile['profile_revision'], local_profile['grants'],
                          local_profile['semanticConsumerStatus']),
                         ('read-model-reference-1', 'none', 'HOLD_SEMANTIC'))
        local_manifest = self._pinned_json(local_profile['manifest_path'], READ_MODEL_REFERENCE_MANIFEST_SHA256)
        contract_only_pin = local_manifest['contract']['contract_only']
        contract_only = self._read_handoff_source(contract_only_pin)
        local_contracts = {}
        for position, query, subject in (
            (1, 'get_booking', 'body.reservation_id'),
            (6, 'get_credential', 'body.right_id'),
            (7, 'get_settlement', 'body.settlement_id'),
        ):
            key = {
                'manifest_sha256': READ_MODEL_REFERENCE_MANIFEST_SHA256,
                'method': 'POST', 'path': LOCAL_CALL_PATH, 'query': query,
            }
            matches = [i for i, row in enumerate(transport['bindings'])
                       if all(row[field] == value for field, value in key.items())]
            self.assertEqual(matches, [position])
            binding = transport['bindings'][position]
            self.assertEqual((binding['grants'], binding['request_subject']), ('none', subject))
            artifact, pointer = binding['request_schema_ref'].split('#')
            self.assertEqual(artifact, contract_only_pin['path'])
            request_schema = self._pointer_value(contract_only, pointer)
            local_contracts[query] = (key, f'{COMMERCE_READ_TRANSPORT}#/bindings/{position}', request_schema)

        self.enterContext(patch('socket.socket', side_effect=AssertionError('socket opened in refund transfer replay')))
        gate = self._enable_inline_reads(self._dispatch_gate(store=None), resale_only=False)
        contract = source['command_contract']
        input_steps = input_path + '#/cases/0/steps'
        outcome_steps = outcome_path + '#/cases/0/steps'
        checkpoints = {18: fixture['checkpoints'][0], 19: fixture['checkpoints'][1]}
        self.assertEqual(len(fixture['checkpoints']), 2)
        machines = ('reservation', 'resale', 'admission', 'settlement', 'credit')
        for number, (step, golden) in enumerate(zip(inputs['steps'], outcomes['steps'], strict=True)):
            step_id, action, body = step['id'], step['action'], step['body']
            with self.subTest(step=step_id):
                self.assertNotIn(action, ('admission_authorize_admission', 'admission_consume'))
                self.assertEqual((golden['id'], golden['action'], golden['input_ref']),
                                 (step_id, action, f'{input_steps}/{number}/body'))
                self.assertTrue(self._matches_schema(contract['commands'][action]['schema'], body, contract))
                before = commerce.snapshot(gate.fsm)
                self.assertEqual(set(before), set(machines))
                status, payload, dispatch = self._parse_and_dispatch(gate, {'envelope': {
                    'operationId': step['operationId'], 'actor': step['actor'],
                    'action': action, 'body': deepcopy(body),
                }})
                after = commerce.snapshot(gate.fsm)
                self._assert_outcome((status, payload), (200, golden['receipt']))
                self.assertEqual(dispatch['journalDecision'], 'inactive')
                expected_deltas = {row['machine']: row['delta'] for row in step['expect']['journal']}
                self.assertEqual(set(expected_deltas), set(machines))
                for machine in machines:
                    prev_state, prev_journal = before[machine]
                    curr_state, curr_journal = after[machine]
                    delta = expected_deltas[machine]
                    self.assertEqual(len(curr_journal), len(prev_journal) + delta, f'{step_id}/{machine}')
                    self.assertEqual(commerce.canonical(curr_journal[:len(prev_journal)]),
                                     commerce.canonical(prev_journal))
                    if delta == 0:
                        self.assertEqual((curr_state, curr_journal), (prev_state, prev_journal),
                                         f'{step_id}/{machine}')
                if number in (18, 19):
                    self.assertEqual(expected_deltas, {
                        'settlement': 1, 'reservation': 0, 'resale': 0, 'admission': 0, 'credit': 0,
                    })
                    for machine in ('admission', 'reservation'):
                        ops = [entry.get('op') for entry in after[machine][1]]
                        self.assertNotIn('authorize_admission', ops)
                        self.assertNotIn('consume', ops)
                    self._check_refund_after_resale_transfer_reads(
                        gate, checkpoints[number], number, step_id, action, input_steps, outcome_steps,
                        outcomes['steps'], local_contracts, contract_only, resale_contracts, resale_openapi,
                    )

    def _check_refund_after_resale_transfer_reads(
        self, gate, checkpoint, number, step_id, action, input_steps, outcome_steps, outcome_rows,
        local_contracts, contract_only, resale_contracts, resale_openapi,
    ):
        self.assertEqual((checkpoint['step_id'], checkpoint['action'], checkpoint['input_ref']),
                         (step_id, action, f'{input_steps}/{number}/body'))
        expected_refs = {
            'payment': f'{outcome_steps}/4/receipt',
            'settlement-commit': f'{outcome_steps}/9/receipt',
            'issue': f'{outcome_steps}/10/receipt',
            'resale-payment': f'{outcome_steps}/16/receipt',
            'transfer': f'{outcome_steps}/17/receipt',
            'bind-refund': f'{outcome_steps}/18/receipt',
        }
        if number == 19:
            expected_refs['observe-mock-acceptance'] = f'{outcome_steps}/19/receipt'
        self.assertEqual(checkpoint['write_outcome_refs'], expected_refs)

        expected_requests = {
            'get_booking': {
                'operationId': 'op-rart-read-booking-' + step_id,
                'actor': 'buyer-1', 'action': 'get_booking', 'body': {'reservation_id': 'reserve-1'},
            },
            'get_settlement': {
                'operationId': 'op-rart-read-settlement-' + step_id,
                'actor': 'fixture-merchant', 'action': 'get_settlement', 'body': {'settlement_id': 'claim-1'},
            },
            'get_right': {'actor': 'buyer-2', 'right_id': 'issue-1'},
            'get_credential': {
                'operationId': 'op-rart-read-credential-' + step_id,
                'actor': 'gate-a', 'action': 'get_credential',
                'body': {'right_id': 'issue-1', 'version': 2, 'holder_role': 'buyer-2'},
            },
            'list_open_listings': {'actor': 'viewer'},
        }
        observations = checkpoint['observations']
        self.assertEqual(list(observations.keys()), list(expected_requests.keys()))

        issued = outcome_rows[10]['receipt']['reservation']
        transferred = outcome_rows[17]['receipt']['right']
        settlement_view = outcome_rows[number]['diagnostic_snapshot']['views']['settlement']
        holder_presentation = outcome_rows[number]['diagnostic_snapshot']['views']['holder_presentation']

        def journal_hashes(before, after):
            return {
                point: {name: hashlib.sha256(commerce.canonical(journal).encode()).hexdigest()
                        for name, (_, journal) in snap.items()}
                for point, snap in (('before', before), ('after', after))
            }

        with (
            patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call,
            patch.object(gate.core, 'execute', wraps=gate.core.execute) as core_execute,
        ):
            for query, request in expected_requests.items():
                with self.subTest(checkpoint=step_id, read=query):
                    observation = observations[query]
                    local = query in local_contracts
                    if local:
                        key, binding_ref, request_schema = local_contracts[query]
                        self.assertTrue(self._matches_schema(request_schema, request['body'], contract_only), request)
                        machine = {'get_booking': 'reservation', 'get_settlement': 'settlement',
                                   'get_credential': 'admission'}[query]
                        decision = 'inactive'
                        digest_input = {'action': query, 'body': request['body']}
                    else:
                        key, binding_ref, request_schema, response_schema = resale_contracts[query]
                        self.assertTrue(self._matches_schema(request_schema, request, resale_openapi), request)
                        machine, decision = 'resale', 'read_only'
                        digest_input = {'query': query, 'input': request}
                    self.assertEqual((observation['binding_key'], observation['binding_ref']), (key, binding_ref))
                    self._assert_outcome(observation['request'], request)

                    before = commerce.snapshot(gate.fsm)
                    status, response, dispatch = self._route_read(gate, key['method'], key['path'], request)
                    after = commerce.snapshot(gate.fsm)
                    self._assert_unchanged({'id': f'{step_id}/{query}'}, before, after)
                    self.assertEqual(observation['journal_sha256'], journal_hashes(before, after))
                    self.assertEqual((status, observation['http_status'], dispatch['journalDecision']),
                                     (200, 200, decision))
                    self.assertEqual(response['query_digest'],
                                     hashlib.sha256(commerce.canonical(digest_input).encode()).hexdigest())
                    cut = response['accepted_through']
                    state, journal = before[machine]
                    self.assertEqual(cut['journal_entries'], len(journal))
                    if local:
                        self.assertEqual(response['query'], query)
                        if machine == 'settlement':
                            self.assertEqual(cut, {'journal_entries': 5 if number == 18 else 6})
                        else:
                            self.assertEqual(cut['logical_time_ms'], json.loads(state)['logical_time_ms'])
                        if query == 'get_booking':
                            self._assert_outcome(response['result'], issued)
                            self.assertEqual((response['result']['phase'], response['result']['buyer_role'],
                                              response['result']['settlement_id']),
                                             ('ISSUED', 'buyer-1', 'claim-1'))
                        elif query == 'get_settlement':
                            self._assert_outcome(response['result'], settlement_view)
                            claim = response['result']['claim']
                            accepted_amount = 0 if number == 18 else 1500
                            outstanding_amount = 4000 - accepted_amount
                            self.assertEqual((response['result']['phase'], claim['confirmed_cash'],
                                              claim['refund_face'], claim['refund_accepted'],
                                              claim['refund_outstanding'], claim['pg_adjustment_outstanding'],
                                              claim['refund_beneficiary']),
                                             ('COMMITTED', 10001, 4000, accepted_amount, outstanding_amount,
                                              accepted_amount, 'buyer-1'))
                            self.assertIs(response['result']['right_cancelled'], False)
                            self.assertIs(response['result']['external_return_closed'], False)
                            self.assertIs(response['result']['funds_executed'], False)
                        else:
                            self._assert_outcome(response['result'], holder_presentation)
                            cred = response['result']['credential']
                            pres = response['result']['presentation']
                            self.assertEqual((cred['phase'], cred['holder_role'], cred['version'],
                                              cred['admission_id'], cred['consume_id']),
                                             ('ELIGIBLE', 'buyer-1', 1, None, None))
                            self.assertEqual((pres['right_id'], pres['version'], pres['holder_role'],
                                              pres['fresh'], pres['decision']),
                                             ('issue-1', 2, 'buyer-2', False, 'STALE_VERSION'))
                        self._assert_outcome(response, observation['response'])
                    else:
                        self.assertTrue(self._matches_schema(response_schema, response, resale_openapi), response)
                        self.assertEqual((cut['source'], cut['logical_time_ms']),
                                         ('resale', json.loads(state)['logical_time_ms']))
                        self.assertRegex(cut['generation'], r'^[0-9a-f]{32}$')
                        self.assertRegex(cut['token'], r'^[0-9a-f]{64}$')
                        self.assertTrue(gate.resale_reads._covers(cut, cut))
                        expected = deepcopy(observation['response'])
                        for field in ('generation', 'token'):
                            self.assertEqual(expected['accepted_through'][field], '<process-local>')
                            expected['accepted_through'][field] = cut[field]
                        if query == 'get_right':
                            self._assert_outcome(response['body']['right'], transferred)
                            ticket = response['body']['ticket']
                            self.assertEqual((ticket['right_id'], ticket['holder_role'], ticket['version'],
                                              ticket['reservation_id']), ('issue-1', 'buyer-2', 2, 'reserve-1'))
                            self.assertIsNone(ticket['active_listing_id'])
                        else:
                            self._assert_outcome(response['body'],
                                                 {'entries': [], 'next_cursor': None, 'truncated': False})
                        self._assert_outcome(response, expected)

            # Confirm original buyer-1 is still non-holder on the resale read route (refund does not return ownership).
            right_key, _, _, _ = resale_contracts['get_right']
            before = commerce.snapshot(gate.fsm)
            nonholder_status, nonholder_reply, nonholder_dispatch = self._route_read(
                gate, right_key['method'], right_key['path'], {'actor': 'buyer-1', 'right_id': 'issue-1'},
            )
            self._assert_unchanged({'id': f'{step_id}/get_right-buyer-1'}, before, commerce.snapshot(gate.fsm))
            self.assertEqual(nonholder_dispatch['journalDecision'], 'read_only')
            self._assert_outcome((nonholder_status, nonholder_reply),
                                 (404, {'error': 'NOT_FOUND', 'rejected': True}))
            fsm_call.assert_not_called()
            core_execute.assert_not_called()

    def _check_duplicate_consume(self, vector, observed, setup_outcomes):
        self.assertEqual(vector['id'], 'booking-admission/replay-consume-B')
        first_id = 'booking-admission/consume-B'
        refused_id = 'booking-admission/double-consume'
        self.assertEqual(vector['replay_of'], first_id)
        self.assertEqual(vector['setup'][-2:], [first_id, refused_id])
        self._assert_outcome(setup_outcomes[refused_id], (
            422, {'error': 'ALREADY_CONSUMED', 'rejected': True},
        ))
        first = self.targets[first_id]['envelope']
        replay = vector['envelope']
        self.assertNotEqual(first['operationId'], replay['operationId'])
        self.assertEqual(commerce.canonical(replay), commerce.canonical({
            **first, 'operationId': replay['operationId'],
        }))
        self.assertEqual(vector['input_index'], 43)
        _, first_receipt = setup_outcomes[first_id]
        self._assert_outcome(observed, (200, {**first_receipt, 'duplicate': True, 'applied': None}))

    def _check_missing_payment_ref(self, gate, vector):
        from integration_gate.schema import EnvelopeError

        self.assertEqual(vector['id'], 'resale-market/missing-payment-ref')
        self.assertEqual(vector['envelope']['action'], 'resale_observe_resale_payment')
        self.assertNotIn('payment_ref', vector['envelope']['body'])
        with (
            patch.object(gate, 'perform', wraps=gate.perform) as perform,
            patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call,
        ):
            before = commerce.snapshot(gate.fsm)
            with self.assertRaises(EnvelopeError) as error:
                self._parse_and_dispatch(gate, vector)
            after = commerce.snapshot(gate.fsm)
            self.assertEqual(error.exception.error, 'SCHEMA_REJECTED')
            self.assertEqual(error.exception.error, vector['expected']['code'])
            perform.assert_not_called()
            fsm_call.assert_not_called()
        self._assert_unchanged(vector, before, after)

    def test_control_outcomes(self):
        executed = Counter()
        counts = Counter()
        for vid, vector in self.controls.items():
            with self.subTest(vector=vid, setup=vector['setup']):
                gate, setup_outcomes = self._replay_setup(vector)
                kind = vector['expected']['kind']
                if kind == 'schema-reject':
                    self._check_missing_payment_ref(gate, vector)
                else:
                    self.assertIn(kind, {'business-reject', 'duplicate'})
                    observed = self._check_dispatch(gate, vector)
                    if kind == 'duplicate':
                        self._check_duplicate_consume(vector, observed, setup_outcomes)
                executed[vid] += 1
                counts[vector['context'], kind] += 1
        self.assertEqual(executed, Counter(self.controls.keys()))
        self.assertEqual(counts, {
            ('booking-resale', 'business-reject'): 17,
            ('booking-admission', 'business-reject'): 9,
            ('booking-admission', 'duplicate'): 1,
            ('booking-refund', 'business-reject'): 12,
            ('resale-market', 'business-reject'): 13,
            ('resale-market', 'schema-reject'): 1,
        })

    def test_listed_outcomes(self):
        counts = Counter()
        for vid, vector in self.targets.items():
            with self.subTest(vector=vid, setup=vector['setup']):
                status, _ = self._replay_target(vector)
                counts[vector['context'], status] += 1
        self.assertEqual(counts, {
            ('booking-resale', 200): 18, ('booking-resale', 422): 4,
            ('booking-admission', 200): 10, ('booking-admission', 422): 2,
            ('booking-refund', 200): 14, ('booking-refund', 422): 1,
            ('resale-market', 200): 14,
        })

    def test_nullable_body_fields(self):
        from integration_gate.schema import ENVELOPE_FIELDS, EnvelopeError

        fixture = json.loads((COMMERCE_VECTORS / 'commerce-nullable-fields.vectors.json').read_bytes())
        self.assertEqual(fixture['profile_revision'], COMMERCE_REVISION)
        cases = fixture['cases']
        present_values = {'null': None, 'string': 'fixture-alternate', 'boolean': True}
        representations = ('omitted', *present_values)
        positions = {}
        for row in self.tuples:
            action = row['action']
            schema = self.catalogue.commands[action]
            digest = hashlib.sha256(commerce.canonical(schema).encode('utf-8')).hexdigest()
            self.assertEqual(digest, row['body_schema_sha256'], action)
            self.assertEqual(digest, self.schema_digests[action], action)
            nullable = []
            for field, spec in schema['properties'].items():
                declared = spec['type']
                types = declared if isinstance(declared, list) else [declared]
                if field not in schema['required'] and 'null' in types:
                    self.assertCountEqual(types, ('string', 'null'), f'{action}.{field}')
                    nullable.append(field)
            if not nullable:
                continue
            vector_id = min(vid for vid, vector in self.targets.items()
                            if vector['envelope']['action'] == action)
            for field in nullable:
                positions[action, field] = vector_id
        self.assertEqual(len(positions), 10)
        self.assertEqual(len({action for action, _ in positions}), 8)
        self.assertCountEqual(
            [(case['action'], case['field'], case['representation']) for case in cases],
            [(action, field, representation) for action, field in positions
             for representation in representations],
        )

        for case in cases:
            action, field = case['action'], case['field']
            representation, envelope = case['representation'], case['envelope']
            with self.subTest(action=action, field=field, representation=representation):
                vector_id = positions[action, field]
                self.assertEqual(case['vector_id'], vector_id)
                expected = deepcopy(self.targets[vector_id]['envelope'])
                self.assertNotEqual(expected['body'].get(field), present_values['string'])
                omitted = representation == 'omitted'
                if omitted:
                    expected['body'].pop(field, None)
                else:
                    expected['body'][field] = present_values[representation]
                self.assertEqual(commerce.canonical(envelope), commerce.canonical(expected))

                gate = Mock(spec=['perform'])
                if representation == 'boolean':
                    with self.assertRaises(EnvelopeError) as caught:
                        self._parse_and_dispatch(gate, case)
                    self.assertEqual(caught.exception.error, 'SCHEMA_REJECTED')
                    self.assertEqual(caught.exception.detail, f'body.{field}: expected string or null')
                    gate.perform.assert_not_called()
                else:
                    self._parse_and_dispatch(gate, case)
                    expected_args = tuple(expected[key] for key in ENVELOPE_FIELDS)
                    gate.perform.assert_called_once_with(*expected_args)
                    args = gate.perform.call_args.args
                    self.assertEqual(field in args[3], not omitted)
                    self.assertEqual(commerce.canonical(args), commerce.canonical(expected_args))

    def test_distribution_order(self):
        from integration_gate.schema import EnvelopeError

        fixture = json.loads(
            (COMMERCE_VECTORS / 'commerce-distribution-order.vectors.json').read_bytes()
        )
        vector_id = 'booking-resale/distribute-resale'
        self.assertEqual(fixture['profile_revision'], COMMERCE_REVISION)
        self.assertEqual(fixture['vector_id'], vector_id)
        self.assertEqual(fixture['cases'], [
            {'id': 'original', 'order': ['organizer-1', 'platform-1']},
            {'id': 'string', 'order': 'organizer-1'},
            {'id': 'duplicate', 'order': ['organizer-1', 'platform-1', 'organizer-1']},
            {'id': 'missing', 'order': ['organizer-1']},
            {'id': 'unknown', 'order': ['organizer-1', 'platform-1', 'unknown-1']},
        ])
        original = self.targets[vector_id]
        commit_id = 'booking-resale/settle-resale-commit'
        self.assertEqual(len(original['setup']), 18)
        self.assertEqual(original['setup'][-3:], [
            'booking-resale/accept-A-before-commit', commit_id, 'booking-resale/accept-A',
        ])
        self.assertEqual(original['expected']['receipt_ref'], f'{commerce.RECEIPTS}#/steps/25/receipt')
        self.assertEqual(original['expected']['journal_delta'], {'settlement': 1})
        refusal_codes = {
            'duplicate': 'DISTRIBUTION_ORDER_DUPLICATE',
            'missing': 'DISTRIBUTION_ORDER_MISMATCH',
            'unknown': 'DISTRIBUTION_ORDER_MISMATCH',
        }

        for case in fixture['cases']:
            case_id = case['id']
            with self.subTest(case=case_id):
                gate, setup_outcomes = self._replay_setup(original)
                status, commit = setup_outcomes[commit_id]
                self.assertEqual(status, 200)
                self.assertEqual(commit['settlement']['phase'], 'COMMITTED')
                self.assertIsNone(commit['settlement']['claim']['distribution_order'])

                vector = deepcopy(original)
                envelope = vector['envelope']
                envelope['body']['order'] = deepcopy(case['order'])
                self.assertEqual(envelope == original['envelope'], case_id == 'original')
                with (
                    patch.object(gate, 'perform', wraps=gate.perform) as perform,
                    patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call,
                ):
                    if case_id == 'string':
                        before = commerce.snapshot(gate.fsm)
                        with self.assertRaises(EnvelopeError) as caught:
                            self._parse_and_dispatch(gate, vector)
                        self.assertEqual(caught.exception.error, 'SCHEMA_REJECTED')
                        self.assertEqual(caught.exception.detail, 'body.order: expected array')
                        perform.assert_not_called()
                        fsm_call.assert_not_called()
                        self._assert_unchanged(vector, before, commerce.snapshot(gate.fsm))
                        continue

                    if case_id in refusal_codes:
                        vector['expected'] = {'kind': 'business-reject', 'code': refusal_codes[case_id]}
                    self._check_dispatch(gate, vector)
                    perform.assert_called_once_with(
                        envelope['operationId'], envelope['actor'], envelope['action'], envelope['body'],
                    )
                    fsm_call.assert_called_once_with(envelope['action'], envelope['body'])

    def test_rewritten_fsm_idempotency_key_fails(self):
        from integration_gate.server import GateServer

        vector = self.targets['resale-market/market-cancel-LISTED']
        target_operation_id = vector['envelope']['operationId']
        perform = GateServer.perform

        def rewrite_key(gate, operation_id, actor, action, body):
            if operation_id == target_operation_id:
                body['idempotency_key'] = operation_id
            return perform(gate, operation_id, actor, action, body)

        with patch.object(GateServer, 'perform', rewrite_key):
            with self.assertRaisesRegex(AssertionError, 'journal idempotency key'):
                self._replay_target(vector)

    def test_swapped_outcomes_fail(self):
        for left, right in (
            ('resale-market/market-cancel-LISTED', 'resale-market/market-cancel-BUY_HELD'),
            ('booking-resale/hold-over-capacity', 'booking-resale/hold-occupied-slot'),
        ):
            for vid, other in ((left, right), (right, left)):
                vector = self.targets[vid]
                with self.subTest(vector=vid, swapped_with=other, setup=vector['setup']):
                    observed = self._replay_target(vector)
                    swapped = deepcopy(self._expected_outcome(self.targets[other]))
                    with self.assertRaisesRegex(AssertionError, 'Commerce dispatch outcome differs'):
                        self._assert_outcome(observed, swapped)


# Standalone companion vector for the socket-free all-44 FSM refusal suite.
# It is not bound by any SDK manifest or profile and does not replace the
# 28-case commerce-readiness-refusals.vectors.json fixture.
FSM_READINESS_REFUSALS = ROOT / 'sdk/conformance/vectors/fsm-readiness-refusals.vectors.json'
FSM_READINESS_RECORD_VERSION = 'kix-fsm-readiness-refusals/1'
FSM_REFUSAL_ACTOR = 'fixture-fsm-readiness-refusal'
FSM_REFUSAL_OPERATION_PREFIX = 'fsm-readiness-refusal/'
FSM_CONTRACT_PATH = 'docs/contracts/openapi/fsm-command-contract.json'
# The 16 actions the recorded Commerce fixture does not reach.
NAMED_UNCOVERED_FSM_ACTIONS = frozenset({
    'settlement_observe_statement',
    'reservation_release',
    'reservation_bind_settlement',
    'reservation_authorize_admission',
    'reservation_consume',
    'resale_release_hold',
    'resale_close',
    'credit_approve',
    'credit_bind_settlement',
    'credit_cancel',
    'credit_close',
    'credit_default',
    'credit_draw',
    'credit_offer',
    'credit_reject',
    'credit_repay',
})


class _FsmValueUnderivable(Exception):
    """A required value the pinned contract cannot type without guessing."""


def _minimal_fsm_value(schema):
    declared = schema.get('type')
    if isinstance(declared, list):
        for name in ('string', 'integer', 'boolean', 'array', 'object', 'null'):
            if name in declared:
                declared = name
                break
    if declared == 'string':
        return 'x'
    if declared == 'integer':
        return schema.get('minimum', 0)
    if declared == 'boolean':
        return False
    if declared == 'array':
        return []
    if declared == 'object':
        return {}
    if declared == 'null':
        return None
    raise _FsmValueUnderivable('no supported type in the pinned schema')


def _minimal_fsm_body(schema):
    """Map exactly the schema's required fields through their pinned types."""
    properties = schema.get('properties', {})
    body = {}
    for field in schema.get('required', []):
        if field not in properties:
            raise _FsmValueUnderivable(field + ': required field has no pinned property schema')
        body[field] = _minimal_fsm_value(properties[field])
    return body


class FsmReadinessTests(_CommerceDispatchCase):
    """Every published FSM action is refused before execution under readiness."""

    @classmethod
    def setUpClass(cls):
        from integration_gate.catalogue import load_catalogue
        from integration_gate.constants import FSM_COMMAND_COUNT

        cls.catalogue = load_catalogue(ROOT)
        cls.fsm_command_count = FSM_COMMAND_COUNT
        if len(cls.catalogue.fsm_names) != FSM_COMMAND_COUNT:
            raise AssertionError('catalogue FSM count differs from published 44')

    def _derive_envelopes(self):
        from integration_gate.constants import FSM_COMMAND_COUNT

        self.assertEqual(self.fsm_command_count, FSM_COMMAND_COUNT)
        records, open_actions = [], []
        for action in sorted(self.catalogue.fsm_names):
            spec = self.catalogue.fsm['commands'][action]
            try:
                body = _minimal_fsm_body(spec['schema'])
            except _FsmValueUnderivable as exc:
                open_actions.append({'action': action, 'reason': str(exc)})
                continue
            records.append({
                'action': action,
                'machine': spec['machine'],
                'op': spec['op'],
                'subject_field': spec['subject_field'],
                'required': list(spec['schema'].get('required', [])),
                'envelope': {
                    'operationId': FSM_REFUSAL_OPERATION_PREFIX + action,
                    'actor': FSM_REFUSAL_ACTOR,
                    'action': action,
                    'body': body,
                },
            })
        return records, open_actions

    def _envelopes(self):
        return self._derive_envelopes()[0]

    def test_companion_vector_matches_derived_envelopes(self):
        record = json.loads(FSM_READINESS_REFUSALS.read_bytes())
        self.assertEqual(record['record_schema_version'], FSM_READINESS_RECORD_VERSION)
        self.assertIs(record['normative'], False)
        self.assertIs(record['standalone'], True)
        self.assertEqual(record['fsm_contract'], FSM_CONTRACT_PATH)
        self.assertEqual(record['fsm_domain'], self.catalogue.fsm_domain)
        self.assertEqual(record['command_count'], self.fsm_command_count)
        self.assertEqual(record['expected_outcome'], {
            'http_status': 422,
            'body': {'error': 'READINESS_FSM_REFUSED', 'rejected': True},
            'journalDecision': 'not_attempted',
        })
        records, open_actions = self._derive_envelopes()
        self.assertEqual(record['open_actions'], open_actions)
        self.assertEqual(record['actions'], records)
        actions = [row['action'] for row in record['actions']]
        self.assertEqual(actions, sorted(self.catalogue.fsm_names))
        self.assertEqual(len(actions), len(set(actions)))
        self.assertEqual(len(actions) + len(open_actions), self.fsm_command_count)

    def test_all_fsm_actions_refused(self):
        from integration_gate.constants import READINESS_FSM_REFUSED
        from integration_gate.schema import parse_envelope
        from readiness.store import ReadinessStore

        records, open_actions = self._derive_envelopes()
        self.assertEqual(open_actions, [])
        actions = [row['action'] for row in records]
        self.assertEqual(actions, sorted(self.catalogue.fsm_names))
        self.assertEqual(len(actions), self.fsm_command_count)
        self.assertEqual(len(actions), len(set(actions)))
        self.assertLessEqual(NAMED_UNCOVERED_FSM_ACTIONS, set(actions))

        directory = self.enterContext(TemporaryDirectory())
        store = ReadinessStore.open(directory)
        self.addCleanup(store.close)
        journal = store.directory / 'journal.v1'
        committed_bytes = store.committed_bytes
        journal_bytes = journal.read_bytes()
        gate = self._dispatch_gate(store)

        with (
            patch.object(gate.fsm, 'call', wraps=gate.fsm.call) as fsm_call,
            patch.object(store, 'append', wraps=store.append) as append,
        ):
            for row in records:
                action = row['action']
                with self.subTest(action=action):
                    envelope = row['envelope']
                    parsed = parse_envelope(envelope, self.catalogue.commands)
                    self.assertEqual(
                        parsed,
                        (envelope['operationId'], envelope['actor'], action, envelope['body']),
                    )
                    self.assertIn(action, self.catalogue.fsm_name_set)
                    status, payload, observation = gate.perform(*parsed)
                    self.assertEqual(status, 422)
                    self.assertEqual(payload, {
                        'error': READINESS_FSM_REFUSED,
                        'rejected': True,
                    })
                    self.assertEqual(observation['journalDecision'], 'not_attempted')
                    fsm_call.assert_not_called()
                    append.assert_not_called()
                    self.assertEqual(store.records, [])
                    self.assertEqual(store.committed_bytes, committed_bytes)
                    self.assertEqual(journal.read_bytes(), journal_bytes)


# F01 direct reservation admission guard (ADR-0004 §5). Setup bodies mirror the
# published journey fixture shapes with guard-scoped identities; every command
# goes through FsmHost.call on the product composition.
_GUARD_CLOCK_MS = 1000000
_GUARD_REQUEST = '11' * 32
_GUARD_SETUP_STEPS = (
    ('reservation_set_clock', {
        'subject_id': 'clock', 'idempotency_key': 'guard-clock', 'now_ms': _GUARD_CLOCK_MS}),
    ('reservation_register_show', {
        'show_id': 'show-guard', 'organizer_role': 'organizer-1', 'capacity': 4,
        'gate_roles': ['gate-1', 'gate-2'], 'primary_price': 12000, 'resale_cap': 15000,
        'resale_allowed': True, 'organizer_bps': 100, 'platform_bps': 100,
        'idempotency_key': 'guard-show'}),
    ('reservation_hold', {
        'reservation_id': 'reserve-G', 'idempotency_key': 'guard-hold',
        'show_id': 'show-guard', 'slot': 0, 'buyer_role': 'buyer-G1',
        'expires_ms': 1900000}),
    ('reservation_confirm', {
        'order_id': 'order-G', 'idempotency_key': 'guard-order',
        'reservation_id': 'reserve-G', 'amount': 12000, 'quote_ref': 'quote-G'}),
    ('reservation_observe_payment', {
        'order_id': 'order-G', 'idempotency_key': 'guard-payment',
        'payment_ref': 'a1' * 32, 'amount': 12000}),
    ('reservation_issue', {
        'issuance_id': 'issue-G', 'idempotency_key': 'guard-issue', 'order_id': 'order-G'}),
    ('resale_set_clock', {
        'subject_id': 'clock', 'idempotency_key': 'guard-resale-clock',
        'now_ms': _GUARD_CLOCK_MS}),
)
_GUARD_ADOPT_STEPS = (
    ('resale_adopt_issued', {
        'right_id': 'issue-G', 'idempotency_key': 'guard-adopt', 'show_id': 'show-guard',
        'organizer_role': 'organizer-1', 'capacity': 4, 'gate_roles': ['gate-1', 'gate-2'],
        'primary_price': 12000, 'resale_cap': 15000, 'resale_allowed': True,
        'organizer_bps': 100, 'platform_bps': 100, 'reservation_id': 'reserve-G',
        'slot': 0, 'buyer_role': 'buyer-G1', 'expires_ms': 1900000, 'order_id': 'order-G',
        'amount': 12000, 'quote_ref': 'quote-G', 'payment_ref': 'a1' * 32}),
)
_GUARD_LIST_STEP = ('resale_list_resale', {
    'listing_id': 'list-G', 'idempotency_key': 'guard-list', 'right_id': 'issue-G',
    'version': 1, 'seller_role': 'buyer-G1', 'recipient_role': 'buyer-G2',
    'amount': 12000, 'expires_ms': 1900000, 'reservation_id': 'reserve-G'})
_GUARD_TRANSFER_STEPS = (
    _GUARD_LIST_STEP,
    ('resale_observe_resale_payment', {
        'listing_id': 'list-G', 'idempotency_key': 'guard-resale-payment',
        'payment_ref': 'c3' * 32, 'amount': 12000, 'buyer_role': 'buyer-G2'}),
    ('resale_accept_resale', {
        'transfer_id': 'transfer-G', 'idempotency_key': 'guard-accept',
        'listing_id': 'list-G'}),
)


class ReservationOwnershipGuardTests(unittest.TestCase):
    """Direct reservation commands through FsmHost share the resale ownership.

    After a transfer the original purchaser's direct authorize/consume is
    STALE_VERSION with zero new consume effects; a live listing on an adopted
    right is LISTING_LOCKED; unadopted original issuance keeps the existing
    admission path and the first-result lookup stays effect-free.
    """

    def _host(self, *, adopt=True):
        from integration_gate.fsm_host import FsmHost

        host = FsmHost()
        steps = list(_GUARD_SETUP_STEPS) + (list(_GUARD_ADOPT_STEPS) if adopt else [])
        for action, body in steps:
            host.call(action, deepcopy(body))
        return host

    def _transfer(self, host):
        for action, body in _GUARD_TRANSFER_STEPS:
            host.call(action, deepcopy(body))

    def _snapshot(self, host):
        return {
            name: (machine.canonical_state(), machine.state_digest(), machine.export_journal())
            for name, machine in host.machines.items()
        }

    def _authorize_body(self, *, admission_id='admit-G', key='guard-admit'):
        return {
            'admission_id': admission_id, 'idempotency_key': key, 'right_id': 'issue-G',
            'version': 1, 'holder_role': 'buyer-G1', 'gate_role': 'gate-1',
            'request': _GUARD_REQUEST, 'expires_ms': 1100000,
        }

    def _consume_body(self, *, consume_id='consume-G', key='guard-consume'):
        return {
            'consume_id': consume_id, 'idempotency_key': key, 'right_id': 'issue-G',
            'version': 1, 'gate_role': 'gate-1', 'request': _GUARD_REQUEST,
        }

    def test_direct_authorize_after_transfer_is_stale(self):
        from integration_gate.fsm_host import FsmRejected

        host = self._host()
        self._transfer(host)
        before = self._snapshot(host)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission', self._authorize_body())
        self.assertEqual(caught.exception.code, 'STALE_VERSION')
        self.assertEqual(self._snapshot(host), before)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission',
                      self._authorize_body(admission_id='admit-G2', key='guard-admit-2'))
        self.assertEqual(caught.exception.code, 'STALE_VERSION')
        self.assertEqual(self._snapshot(host), before)
        booking = host.machines['reservation'].view('reserve-G')
        self.assertEqual(booking['phase'], 'ISSUED')
        self.assertIsNone(booking['admission_id'])
        self.assertEqual(booking['right']['version'], 1)
        moved = host.machines['resale'].view_right('issue-G')['right']
        self.assertEqual((moved['holder_role'], moved['version']), ('buyer-G2', 2))

    def test_direct_consume_after_transfer_is_stale(self):
        from integration_gate.fsm_host import FsmRejected

        host = self._host()
        self._transfer(host)
        before = self._snapshot(host)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_consume', self._consume_body())
        self.assertEqual(caught.exception.code, 'STALE_VERSION')
        self.assertEqual(self._snapshot(host), before)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_consume',
                      self._consume_body(consume_id='consume-G2', key='guard-consume-2'))
        self.assertEqual(caught.exception.code, 'STALE_VERSION')
        self.assertEqual(self._snapshot(host), before)
        reservation = host.machines['reservation']
        self.assertEqual(
            sum(entry['op'] == 'consume' for entry in reservation.export_journal()), 0)
        booking = reservation.view('reserve-G')
        self.assertEqual(booking['phase'], 'ISSUED')
        self.assertIsNone(booking['consume_id'])
        self.assertEqual(booking['right']['state'], 'ACTIVE')

    def test_active_listing_blocks_direct_authorization(self):
        from integration_gate.fsm_host import FsmRejected

        host = self._host()
        action, body = _GUARD_LIST_STEP
        host.call(action, deepcopy(body))
        before = self._snapshot(host)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission', self._authorize_body())
        self.assertEqual(caught.exception.code, 'LISTING_LOCKED')
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_consume', self._consume_body())
        self.assertEqual(caught.exception.code, 'LISTING_LOCKED')
        self.assertEqual(self._snapshot(host), before)

    def test_unadopted_original_issuance_admission_succeeds(self):
        host = self._host(adopt=False)
        authorized = host.call('reservation_authorize_admission', self._authorize_body())
        self.assertEqual(authorized['applied'], 'authorize_admission')
        self.assertEqual(authorized['reservation']['phase'], 'ADMISSION_AUTHORIZED')
        consumed = host.call('reservation_consume', self._consume_body())
        self.assertEqual(consumed['applied'], 'consume')
        self.assertEqual(consumed['evidence']['decision'], 'CONSUMED_ONCE')
        self.assertEqual(consumed['evidence']['version_after'], 2)
        self.assertEqual(host.machines['reservation'].view('reserve-G')['phase'], 'CONSUMED')

    def test_adopted_fresh_original_issuance_admission_succeeds(self):
        host = self._host()
        resale_before = self._snapshot(host)['resale']
        authorized = host.call('reservation_authorize_admission', self._authorize_body())
        self.assertEqual(authorized['applied'], 'authorize_admission')
        consumed = host.call('reservation_consume', self._consume_body())
        self.assertEqual(consumed['evidence']['decision'], 'CONSUMED_ONCE')
        self.assertEqual(host.machines['reservation'].view('reserve-G')['phase'], 'CONSUMED')
        # The ownership source is read only on the direct admission path.
        self.assertEqual(self._snapshot(host)['resale'], resale_before)

    def test_rejected_key_replays_original_error_without_new_effect(self):
        from integration_gate.fsm_host import FsmRejected

        host = self._host()
        self._transfer(host)
        body = self._authorize_body()
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission', deepcopy(body))
        self.assertEqual(caught.exception.code, 'STALE_VERSION')
        before = self._snapshot(host)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission', deepcopy(body))
        self.assertEqual(caught.exception.code, 'STALE_VERSION')
        self.assertEqual(self._snapshot(host), before)
        changed = deepcopy(body)
        changed['admission_id'] = 'admit-other'
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission', changed)
        self.assertEqual(caught.exception.code, 'IDEMPOTENCY_CONFLICT')
        self.assertEqual(self._snapshot(host), before)

    def test_first_result_replay_after_listing_has_no_new_effect(self):
        from integration_gate.fsm_host import FsmRejected

        host = self._host()
        body = self._authorize_body()
        first = host.call('reservation_authorize_admission', deepcopy(body))
        # Let the authorization expire, then open a listing on the same right.
        host.call('reservation_set_clock', {
            'subject_id': 'clock', 'idempotency_key': 'guard-clock-2', 'now_ms': 1200000})
        host.call('resale_set_clock', {
            'subject_id': 'clock', 'idempotency_key': 'guard-resale-clock-2',
            'now_ms': 1200000})
        action, list_body = _GUARD_LIST_STEP
        host.call(action, deepcopy(list_body))
        before = self._snapshot(host)
        replayed = host.call('reservation_authorize_admission', deepcopy(body))
        self.assertIs(replayed['duplicate'], True)
        self.assertIsNone(replayed['applied'])
        self.assertEqual(
            {k: v for k, v in replayed.items() if k not in ('duplicate', 'applied')},
            {k: v for k, v in first.items() if k not in ('duplicate', 'applied')})
        self.assertEqual(self._snapshot(host), before)
        with self.assertRaises(FsmRejected) as caught:
            host.call('reservation_authorize_admission',
                      self._authorize_body(admission_id='admit-G2', key='guard-admit-2'))
        self.assertEqual(caught.exception.code, 'LISTING_LOCKED')
        self.assertEqual(self._snapshot(host), before)


if __name__ == '__main__':
    unittest.main()
