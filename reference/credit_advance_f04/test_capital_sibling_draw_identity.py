"""Source-informed F04 replay companion. Cross-advance uniqueness is undetermined."""
import copy
import unittest

from test_capital_operation_replay_vectors import (
    FIXTURE as ORIGINAL, HERE, PROVENANCE, SOURCE_PATHS, CreditError, canonical,
    dispatch, load, read_bootstrap_2_input, replay_scenario_with_state, same, sha,
    snapshot,
)

FIXTURE = HERE / 'fixtures/capital_sibling_draw_identity_v1.json'
VECTORS = HERE / 'fixtures/capital_sibling_draw_identity_vectors_v1.json'
VERSION = 'capital-sibling-draw-identity/1'
IDS = ('R4_same_draw_id_across_advances', 'R5_distinct_draw_ids_control')
PINS = SOURCE_PATHS + (
    'reference/credit_advance_f04/fixtures/capital_operation_replay_v1.json',
    'reference/credit_advance_f04/test_capital_operation_replay_vectors.py',
)


def requests():
    """Move both R1 draws after both approvals. Only the second note varies."""
    fixture = load(ORIGINAL)
    original = fixture['scenarios'][0]
    fixture.update(fixture_version=VERSION, scenarios=[])
    for identifier, second in zip(IDS, ('draw-1', 'draw-2')):
        case = copy.deepcopy(original)
        setup = case['setup_steps']
        draws = [step for step in setup if step['operation'] == 'draw']
        case['setup_steps'] = [step for step in setup if step['operation'] != 'draw']
        for step in draws:
            same('credit', step.pop('target'))
        draws[1]['arguments']['draw_id'] = second
        steps = draws + [dict(step, step_id=f'replay-{i}') for i, step in enumerate(draws, 1)]
        case.update(scenario_id=identifier, steps=steps, expected_arithmetic=[])
        case['contracts'][:0] = [f'docs/contracts/CREDIT_ADVANCE_F04.md#{s}' for s in (2, 3)]
        for label, count, total in zip(['initial'] + [s['step_id'] for s in steps],
                                       [0, 1, 2, 2, 2], [0, 40000, 70000, 70000, 70000]):
            case['expected_arithmetic'].append(dict(
                step_id=label, advance_count=count, claim_count=int(count > 0),
                outstanding=total, reserved=total, residual=100000 - total,
                within_limit=total <= 60000 if count else None))
        fixture['scenarios'].append(case)
    return fixture


def replay(case):
    setup, settlement, credit = replay_scenario_with_state({'steps': case['setup_steps']})
    claim_id = case['claim_id']
    try:
        credit.view_claim(claim_id)
    except CreditError as error:
        claim = {'error': {'type': type(error).__name__, 'code': error.code}}
    else:
        raise AssertionError('unexpected pre-draw claim')
    # F04 §7.12 excludes empty groups. This reason belongs only to the fixture.
    initial = {
        'credit': {'views': [credit.view(a) for a in case['advance_ids']], 'claim': claim,
                   'journal': credit.export_journal(), 'canonical_state': credit.canonical_state(),
                   'state_digest': credit.state_digest()},
        'settlement': {'view': settlement.view(claim_id), 'journal': settlement.export_journal(),
                       'canonical_state': settlement.canonical_state(),
                       'state_digest': settlement.state_digest()},
        'shared_exposure': None, 'absence_reason': 'NO_DRAWN_ADVANCES',
    }
    history = []
    for step in case['steps']:
        result = copy.deepcopy(dispatch(credit, step))
        history.append(dict(step_id=step['step_id'], result=result,
                            snapshot=snapshot(case, settlement, credit)))
    return dict(scenario_id=case['scenario_id'], setup_results=setup,
                initial_snapshot=initial, history=history)


def vectors(fixture):
    return dict(vector_version=VERSION, fixture_sha256=sha(canonical(fixture)),
                source_pins=[dict(path=p, sha256=sha(read_bootstrap_2_input(p))) for p in PINS],
                scenarios=[replay(case) for case in fixture['scenarios']])


def checkpoints(result):
    return [result['initial_snapshot']] + [row['snapshot'] for row in result['history']]


def check_members(ledger, observation):
    claim, = observation['claims']
    same(list(ledger), claim['advance_ids'])
    same(len(ledger), observation['advance_count'])
    same(sum(ledger.values()), observation['observable']['group_outstanding_exposure'])


class CapitalSiblingDrawIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = load(FIXTURE)
        same(requests(), fixture)
        cls.actual = vectors(fixture)
        cls.pairs = list(zip(fixture['scenarios'], cls.actual['scenarios']))

    def test_complete_history_vectors(self):
        same(load(VECTORS), self.actual)
        for case, result in self.pairs:
            same(['APPROVED', 'APPROVED'],
                 [v['phase'] for v in result['initial_snapshot']['credit']['views']])
            same(10, len(result['setup_results']))
            for request, receipt in zip(case['setup_steps'], result['setup_results']):
                self.assertIn('ok', receipt['result'])
                if request['operation'] == 'offer':
                    same(result['initial_snapshot']['settlement']['view']['claim'],
                         request['arguments']['face'])

    def test_paired_draw_identity(self):
        for (case, result), second in zip(self.pairs, ['draw-1', 'draw-2']):
            same(['adv-1', 'adv-2'], case['advance_ids'])
            for i, note in enumerate(['draw-1', second]):
                args = case['steps'][i]['arguments']
                same(dict(advance_id=case['advance_ids'][i], idempotency_key=f'draw-{i+1}',
                          draw_id=note), args)
                ok = result['history'][i]['result']['ok']
                same([False, 'draw', args['advance_id'], note, note],
                     [ok['duplicate'], ok['applied'], ok['credit']['advance_id'],
                      ok['credit']['draw_id'], ok['effect']['draw_id']])
        for left, right in zip(*(checkpoints(r) for _, r in self.pairs)):
            same(left['shared_exposure'], right['shared_exposure'])
            same(left['credit']['claim'], right['credit']['claim'])

    def test_exposure_by_advance(self):
        for case, result in self.pairs:
            amounts = {s['arguments']['advance_id']: s['arguments']['amount']
                       for s in case['setup_steps'] if s['operation'] == 'offer'}
            ledger = {}
            for i, (expected, state) in enumerate(zip(case['expected_arithmetic'], checkpoints(result))):
                if i and result['history'][i - 1]['result']['ok']['applied'] == 'draw':
                    aid = case['steps'][i - 1]['arguments']['advance_id']
                    self.assertNotIn(aid, ledger)
                    ledger[aid] = amounts[aid]
                views = state['credit']['views']
                same(list(amounts), [v['advance_id'] for v in views])
                total = sum(ledger.values())
                same([expected['outstanding'], expected['reserved'], expected['residual']],
                     [total, total, 100000 - total])
                for v in views:
                    drawn = ledger.get(v['advance_id'], 0)
                    same([drawn, 0, drawn, expected['reserved'], expected['residual']],
                         [v['drawn_exposure'], v['repaid_exposure'], v['outstanding_exposure'],
                          v['reserved_open'], v['residual_unreserved']])
                    same(v['outstanding_exposure'], v['drawn_exposure'] - v['repaid_exposure'])
                obs = state['shared_exposure']
                if not i:
                    self.assertIsNone(obs)
                    continue
                check_members(ledger, obs)
                same([expected[k] for k in ('advance_count', 'claim_count', 'within_limit')],
                     [obs['advance_count'], obs['claim_count'], obs['within_limit']])
                same(['claim-1', 60000], [obs['claims'][0]['claim_id'], obs['limit']])
                same(dict(group_open_face=100000, group_reserved_open=total,
                          group_residual_unreserved=100000 - total, group_drawn_exposure=total,
                          group_repaid_exposure=0, group_outstanding_exposure=total), obs['observable'])

    def test_original_draw_replays(self):
        for case, result in self.pairs:
            for i in range(2):
                same(case['steps'][i]['arguments'], case['steps'][i + 2]['arguments'])
                first = copy.deepcopy(result['history'][i]['result']['ok'])
                first.update(duplicate=True, applied=None)
                same(first, result['history'][i + 2]['result']['ok'])

    def test_frozen_claim_and_replay_state(self):
        for case, result in self.pairs:
            initial, first, second, replay1, replay2 = checkpoints(result)
            same({'error': {'type': 'CreditError', 'code': 'UNKNOWN_CLAIM'}}, initial['credit']['claim'])
            same(second, replay1)
            same(replay1, replay2)
            same('COMMITTED', initial['settlement']['view']['phase'])
            for state, expected in zip(checkpoints(result), case['expected_arithmetic']):
                same(initial['settlement'], state['settlement'])
                for machine in ('settlement', 'credit'):
                    same(sha(state[machine]['canonical_state'].encode()), state[machine]['state_digest'])
                for view in state['credit']['views']:
                    same([100000, 97000, 'claim-1', state is not initial],
                         [view['open_face'], view['confirmed_cash_on_face'], view['claim_id'],
                          view['snapshot_frozen']])
                if state is not initial:
                    same(dict(first['credit']['claim'], open_face=100000, confirmed_cash_on_face=97000,
                              snapshot_frozen=True, reserved_open=expected['reserved'],
                              residual_unreserved=expected['residual']), state['credit']['claim'])

    def test_synthetic_boundaries(self):
        fixture = load(FIXTURE)
        same([True, PROVENANCE], [fixture['synthetic_only'], fixture['provenance']])

        def visit(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    if key in {'funds_executed', 'bank_debit_observed', 'economic_finality_claimed',
                               'repayment_observed', 'legal_debtor_bound', 'durable', 'kyc_executed',
                               'underwriting_executed', 'interest_defined', 'collateral_perfected',
                               'priority_bound', 'ownership_mutated', 'ticket_ownership_authoritative',
                               'admission_granted', 'license_granted', 'regulated_product'}:
                        self.assertIs(item, False, key)
                    visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)
        visit(self.actual)
        for _, result in self.pairs:
            for row in result['history']:
                same(PROVENANCE['credit'], row['result']['ok']['provenance'])
            for state in checkpoints(result):
                same(PROVENANCE['settlement'], state['settlement']['view']['claim']['provenance'])
                for view in state['credit']['views']:
                    same([PROVENANCE['credit'], 'MOCK_EXPOSURE', 'IN_MEMORY_FSM'],
                         [view['provenance'], view['exposure_ledger'], view['lifecycle_authority']])
                if state['shared_exposure'] is None:
                    continue
                obs = state['shared_exposure']
                same([True, False, False, 'NOT_BOUND'], [obs['fail_closed'], obs['mutates_state'],
                     obs['authorizes_exposure'], obs['refund_component']])
                same(dict(code='SHARED_EXPOSURE_NOT_BOUND', contract_status='NOT_BOUND',
                          repair='NONE'), obs['mapping'])

    def test_rejects_collapsed_advance_identity(self):
        for (_, result), loss in zip(self.pairs, [30000, 0]):
            by_note = {}
            ledger = {}
            for row in result['history'][:2]:
                view = row['result']['ok']['credit']
                ledger[view['advance_id']] = view['drawn_exposure']
                by_note.setdefault(view['draw_id'], view['drawn_exposure'])
            same(70000, sum(ledger.values()))
            same(70000 - loss, sum(by_note.values()))
            obs = result['history'][1]['snapshot']['shared_exposure']
            check_members(ledger, obs)
            for members in (['adv-1'], ['adv-1', 'adv-1']):
                changed = copy.deepcopy(obs)
                changed['claims'][0]['advance_ids'] = members
                with self.assertRaises(AssertionError):
                    check_members(ledger, changed)
