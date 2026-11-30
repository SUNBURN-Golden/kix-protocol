"""Replay L1's accepted draw journal against three genuine settlement views."""
from pathlib import Path
import unittest

from settlement_credit_boundary_vectors import canonical, replay_scenario_with_state
from credit_fsm import CreditError, CreditMachine
from test_capital_later_statement_vectors import (
    CREDIT_CONTRACT, FIXTURE, FIXTURE_SHA256, ROOT, SCENARIO_ID, VECTORS, VECTORS_SHA256,
    check_execution_flags, validate_fixture,
)
from test_capital_operation_replay_vectors import PROVENANCE, load, same, sha
from test_capital_refund_composition_vectors import snapshot


PACK = Path(__file__).with_name('fixtures') / 'capital_draw_restore_checkpoints_vectors_v1.json'
L1_OUTPUT = VECTORS.relative_to(ROOT).as_posix()
CHECKPOINTS = (
    ('capture', 'setup_results', 2, 3, 'CAPTURED', 0),
    ('commit', 'setup_results', 3, 4, 'COMMITTED', 60_000),
    ('statement-later', 'history', 2, 7, 'COMMITTED', 97_000),
)


class CapitalDrawRestoreCheckpointTests(unittest.TestCase):
    def test_draw_restore_checkpoints(self):
        source_pins = []
        for path, digest in ((FIXTURE, FIXTURE_SHA256), (VECTORS, VECTORS_SHA256)):
            self.assertEqual(sha(path.read_bytes()), digest, path.name)
            source_pins.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': digest})
        inputs = validate_fixture(load(FIXTURE))
        published = load(VECTORS)['scenarios'][0]
        same(SCENARIO_ID, published['scenario_id'])

        setup, original_settlement, original = replay_scenario_with_state({'steps': inputs['setup_steps']})
        same(published['setup_results'], setup)
        original_snapshot = published['initial_snapshot']
        same(original_snapshot, snapshot(inputs, original_settlement, original))
        journal = original.export_journal()
        journal_bytes = canonical(journal)
        same(original_snapshot['credit']['journal'], journal)
        same(['offer', 'approve', 'bind_settlement', 'draw'], [entry['op'] for entry in journal])
        same(['adv-1'] * 4, [entry['advance_id'] for entry in journal])
        first_commit = published['setup_results'][3]['result']['ok']['settlement']
        same(first_commit['claim'], journal[0]['body']['face'])

        settlement_steps = [step for step in inputs['setup_steps'] if step['target'] == 'settlement']
        settlement_steps += inputs['steps'][:3]
        cases = []
        for case_id, section, index, count, phase, cash in CHECKPOINTS:
            with self.subTest(case_id=case_id):
                _, checkpoint, _ = replay_scenario_with_state({'steps': settlement_steps[:count]})
                before = snapshot(inputs, checkpoint, original)['settlement']
                view = before['view']
                same(published[section][index]['result']['ok']['settlement'], view)
                same([count, phase, cash], [len(before['journal']), view['phase'], view['claim']['confirmed_cash']])
                before_bytes = canonical(before)
                check_execution_flags(self, view)

                if phase == 'CAPTURED':
                    with self.assertRaises(CreditError) as refusal:
                        CreditMachine.restore(journal, settlement_source=checkpoint)
                    error = refusal.exception
                    same(['CreditError', 'SETTLEMENT_NOT_COMMITTED'], [type(error).__name__, error.code])
                    result = {'error': {'type': type(error).__name__, 'code': error.code}}
                else:
                    restored = CreditMachine.restore(journal, settlement_source=checkpoint)
                    restored_snapshot = snapshot(inputs, checkpoint, restored)
                    credit = restored_snapshot['credit']
                    same(original_snapshot['credit'], credit)
                    same(original_snapshot['shared_exposure'], restored_snapshot['shared_exposure'])
                    same('7d44431af668ec525d380448c5a6bffdbcd89ee3085a6b0e650c054d975ea4ee',
                         credit['state_digest'])
                    claim = credit['claim']
                    same([True, 60_000], [claim['snapshot_frozen'], claim['confirmed_cash_on_face']])
                    advance = credit['views'][0]
                    same(['DRAWN', 15_000, 0, 15_000], [advance[k] for k in (
                        'phase', 'drawn_exposure', 'repaid_exposure', 'outstanding_exposure')])
                    check_execution_flags(self, credit)
                    result = {'ok': credit}

                after = snapshot(inputs, checkpoint, original)['settlement']
                self.assertEqual(before_bytes, canonical(after))
                same(original_snapshot, snapshot(inputs, original_settlement, original))
                self.assertEqual(journal_bytes, canonical(journal))
                cases.append({
                    'case_id': case_id,
                    'checkpoint_ref': f'{L1_OUTPUT}#/scenarios/0/{section}/{index}/result/ok/settlement',
                    'expected_result': result,
                })

        same(load(PACK), {
            'fixture_version': 'capital-draw-restore-checkpoints/1',
            'fixture_kind': 'SYNTHETIC_DRAW_RESTORE_CHECKPOINTS',
            'synthetic_only': True,
            'provenance': PROVENANCE,
            'source_pins': source_pins,
            'scenario_id': SCENARIO_ID,
            'contracts': [f'{CREDIT_CONTRACT}#7.4', f'{CREDIT_CONTRACT}#7.5'],
            'journal_ref': L1_OUTPUT + '#/scenarios/0/initial_snapshot/credit/journal',
            'cases': cases,
        })
