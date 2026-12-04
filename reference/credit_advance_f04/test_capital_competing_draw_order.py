"""Replay two sequential draws against the same committed synthetic face."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import unittest

from credit_fixture import exact_fields
from settlement_credit_boundary_vectors import PROVENANCE, replay_scenario_with_state
from test_capital_operation_replay_vectors import dispatch, load, same, snapshot


FIXTURES = Path(__file__).resolve().parent / 'fixtures'
PACK = FIXTURES / 'capital_competing_draw_order_vectors_v1.json'
SOURCE_NAMES = ('settlement_credit_boundary_v1.json', 'settlement_credit_boundary_vectors_v1.json')
SOURCE_PREFIX = 'reference/credit_advance_f04/fixtures/'
SOURCE_SCENARIO = 'S2_committed_face_no_derivation'
ADVANCE_IDS = ('adv-a', 'adv-b')
CASES = (('a_then_b', ADVANCE_IDS), ('b_then_a', ADVANCE_IDS[::-1]))
SCENARIO = {'advance_ids': list(ADVANCE_IDS), 'claim_id': 'stl-s2',
            'group_id': 'fixture-competing-draw-order', 'limit': 70_000}
CAPACITY_FIELDS = ('open_face', 'reserved_open', 'residual_unreserved')
EXPOSURE_FIELDS = ('drawn_exposure', 'repaid_exposure', 'outstanding_exposure')
REFUSAL = {'error': {'type': 'CreditError', 'code': 'ADVANCE_EXCEEDS_OPEN_FACE'}}


def credit_setup(face):
    return [
        {'step_id': f'{advance_id}-{op}', 'target': 'credit', 'operation': op,
         'arguments': {'advance_id': advance_id, 'idempotency_key': f'{advance_id}-{op}', **body}}
        for advance_id in ADVANCE_IDS
        for op, body in (
            ('offer', {'face': face, 'amount': 70_000, 'beneficiary_role': 'fixture-beneficiary'}),
            ('approve', {}),
            ('bind_settlement', {'settlement_id': SCENARIO['claim_id']}),
        )
    ]


def draw_request(advance_id):
    return {'operation': 'draw', 'arguments': {
        'advance_id': advance_id, 'draw_id': f'draw-{advance_id}',
        'idempotency_key': f'{advance_id}-draw',
    }}


def pre_draw_snapshot(settlement, credit):
    return {
        'settlement': {'view': settlement.view(SCENARIO['claim_id']), 'journal': settlement.export_journal()},
        'credit': {'views': [credit.view(advance_id) for advance_id in ADVANCE_IDS],
                   'journal': credit.export_journal()},
    }


class CapitalCompetingDrawOrderTests(unittest.TestCase):
    def _source_setup(self, pins):
        same([SOURCE_PREFIX + name for name in SOURCE_NAMES], [pin['path'] for pin in pins])
        sources = []
        for name, pin in zip(SOURCE_NAMES, pins, strict=True):
            exact_fields(pin, {'path', 'sha256'}, 'source pin')
            path = FIXTURES / name
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), pin['sha256'], name)
            source = load(path)['scenarios'][1]
            self.assertEqual(source['scenario_id'], SOURCE_SCENARIO, name)
            sources.append(source['steps'][:4])
        setup, receipts = sources
        self.assertEqual(receipts[3]['step_id'], 's2-commit')
        claim = receipts[3]['result']['ok']['settlement']['claim']
        same(('stl-s2', 'trd-s2', 'KRW', 97_000, 100_000),
             (claim['claim_id'], claim['trade_id'], claim['currency'], claim['confirmed_cash'],
              sum(row['outstanding'] for row in claim['obligations'])))
        return setup + credit_setup(claim), receipts

    def _check_view(self, view, draw_id, exposure, capacity):
        same(('stl-s2', 'stl-s2', 'trd-s2', 'KRW', 70_000),
             tuple(view[key] for key in ('settlement_id', 'claim_id', 'trade_id', 'currency', 'amount')))
        same(('DRAWN' if draw_id else 'APPROVED', draw_id), (view['phase'], view['draw_id']))
        same(capacity, tuple(view[key] for key in CAPACITY_FIELDS))
        same((exposure, 0, exposure), tuple(view[key] for key in EXPOSURE_FIELDS))
        self.assertIs(view['funds_executed'], False)

    def _check_identity(self, result, order):
        winner, refused = order
        history, after = result['history'], result['after']
        self.assertEqual([row['advance_id'] for row in history], list(order), 'draw request identity')
        self.assertEqual(history[0]['result']['ok']['credit']['advance_id'], winner, 'draw receipt identity')
        self.assertEqual(after['credit']['journal'][-1]['advance_id'], winner, 'accepted journal identity')
        self.assertEqual(after['shared_exposure']['claims'][0]['advance_ids'], [winner],
                         'shared exposure member identity')
        views = after['credit']['views']
        self.assertEqual([view['advance_id'] for view in views], list(ADVANCE_IDS), 'credit view order')
        self.assertEqual({view['phase']: view['advance_id'] for view in views},
                         {'DRAWN': winner, 'APPROVED': refused}, 'credit view identity')

    def test_competing_draw_order(self):
        pack = load(PACK)
        exact_fields(pack, {'fixture_version', 'fixture_kind', 'synthetic_only', 'provenance', 'source_pins',
                            'group_id', 'limit', 'setup_steps', 'draw_requests', 'before', 'cases'}, 'pack')
        same(('capital-competing-draw-order/1', 'SYNTHETIC_COMPETING_DRAW_ORDER', True, PROVENANCE,
              SCENARIO['group_id'], SCENARIO['limit']),
             tuple(pack[key] for key in ('fixture_version', 'fixture_kind', 'synthetic_only', 'provenance',
                                         'group_id', 'limit')))
        setup, settlement_receipts = self._source_setup(pack['source_pins'])
        same(setup, pack['setup_steps'])
        same({advance_id: draw_request(advance_id) for advance_id in ADVANCE_IDS}, pack['draw_requests'])
        final_states = []
        for case, (case_id, order) in zip(pack['cases'], CASES, strict=True):
            with self.subTest(case=case_id):
                exact_fields(case, {'case_id', 'draw_order', 'expected_result'}, case_id)
                same((case_id, order), (case['case_id'], case['draw_order']))
                winner, refused = order
                records, settlement, credit = replay_scenario_with_state({'steps': pack['setup_steps']})
                same(settlement_receipts, records[:4])
                self.assertTrue(all(set(row['result']) == {'ok'} for row in records[4:]))
                before = pre_draw_snapshot(settlement, credit)
                same(pack['before'], before)
                self.assertEqual(len(before['credit']['journal']), 6)
                self.assertEqual([view['advance_id'] for view in before['credit']['views']], list(ADVANCE_IDS))
                for view in before['credit']['views']:
                    self._check_view(view, None, 0, (100_000, 0, 100_000))
                    self.assertIs(view['snapshot_frozen'], False)

                first_request = pack['draw_requests'][winner]['arguments']
                first = dispatch(credit, pack['draw_requests'][winner])
                self.assertEqual(set(first), {'ok'})
                after_draw = snapshot(SCENARIO, settlement, credit)
                second = dispatch(credit, pack['draw_requests'][refused])
                same(REFUSAL, second)
                after = snapshot(SCENARIO, settlement, credit)
                same(after_draw, after)
                result = {'history': [{'advance_id': winner, 'result': first},
                                      {'advance_id': refused, 'result': second}], 'after': after}
                self._check_identity(result, order)
                same(case['expected_result'], {'ok': result})

                receipt = first['ok']
                self.assertEqual(receipt['applied'], 'draw')
                self.assertIs(receipt['duplicate'], False)
                self.assertIs(receipt['funds_executed'], False)
                self.assertIs(receipt['credit']['mock_settlement_commit_observed'], True)
                same(before['credit']['journal'] + [{
                    'op': 'draw', 'advance_id': winner, 'idempotency_key': first_request['idempotency_key'],
                    'body': {'draw_id': first_request['draw_id']},
                }], after['credit']['journal'])
                views = {view['advance_id']: view for view in after['credit']['views']}
                capacity = (100_000, 70_000, 30_000)
                same(views[winner], receipt['credit'])
                self._check_view(views[winner], first_request['draw_id'], 70_000, capacity)
                self._check_view(views[refused], None, 0, capacity)
                self.assertIsNone(views[refused]['note_status'])
                self.assertIs(views[refused]['mock_settlement_commit_observed'], False)
                same(before['settlement']['view'], after['settlement']['view'])
                same(before['settlement']['journal'], after['settlement']['journal'])
                claim = after['credit']['claim']
                self.assertIs(claim['snapshot_frozen'], True)
                same(('stl-s2', 'trd-s2', 'KRW', 97_000),
                     tuple(claim[key] for key in ('claim_id', 'trade_id', 'currency', 'confirmed_cash_on_face')))
                same(capacity, tuple(claim[key] for key in CAPACITY_FIELDS))
                exposure = after['shared_exposure']
                same((1, 1), (exposure['advance_count'], exposure['claim_count']))
                same({'group_' + field: amount for field, amount in zip(
                    CAPACITY_FIELDS + EXPOSURE_FIELDS, capacity + (70_000, 0, 70_000), strict=True,
                )}, exposure['observable'])
                self.assertIs(exposure['within_limit'], True)
                self.assertIs(exposure['authorizes_exposure'], False)
                final_states.append(after)

        first, second = final_states
        same(first['settlement'], second['settlement'])
        same(first['credit']['claim'], second['credit']['claim'])
        same(first['shared_exposure']['observable'], second['shared_exposure']['observable'])

    def test_exchanged_winner_ids_fail(self):
        original = load(PACK)['cases']
        for locate, field, diagnostic in (
            (lambda r: r['history'][0], 'advance_id', 'draw request identity'),
            (lambda r: r['history'][0]['result']['ok']['credit'], 'advance_id', 'draw receipt identity'),
            (lambda r: r['after']['credit']['journal'][-1], 'advance_id', 'accepted journal identity'),
            (lambda r: r['after']['shared_exposure']['claims'][0], 'advance_ids', 'shared exposure member identity'),
        ):
            with self.subTest(identity=diagnostic):
                left, right = results = [deepcopy(case['expected_result']['ok']) for case in original]
                left_id, right_id = locate(left), locate(right)
                left_id[field], right_id[field] = right_id[field], left_id[field]
                same(left['after']['shared_exposure']['observable'], right['after']['shared_exposure']['observable'])
                for result, (_, order) in zip(results, CASES, strict=True):
                    with self.assertRaisesRegex(AssertionError, diagnostic):
                        self._check_identity(result, order)
