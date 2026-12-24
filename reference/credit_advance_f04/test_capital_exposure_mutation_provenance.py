"""Exposure-mutation provenance invariants (I1-I5) over the Capital companions.

Stdlib-only regression over the 56 indexed Capital companion families
(separate from the merged C1-C8 frozen-claim suite).  It walks the published
companion index references, decodes JSON-encoded ``canonical_state`` strings
in place, excludes historical duplicate receipts (F04 §7.3), compares the
committed JSON and Markdown records to a fresh recomputation, and verifies
detached-view negative controls for I1-I5 without editing any fixture,
contract, index or policy value.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import capital_exposure_mutation_provenance_support as support
import capital_frozen_claim_invariant_support as c_support
from capital_exposure_mutation_provenance_support import (
    CLASS_B_REQUIRED_KEYS,
    CONTRACTS,
    CROSS_PACK_LINKS,
    INDEX_GIT_BLOB,
    INDEX_PATH,
    INDEX_SHA256,
    INVARIANTS,
    LOCKED_KERNEL_BLOBS,
    MAP_MD_PATH,
    MAP_PATH,
    PROVENANCE_FIELDS,
    RECORD_DATE,
    RECORD_KIND,
    RECORD_SCHEMA,
    ROOT,
    STATUS_COLUMNS,
    STATUSES,
    TASK,
    ClassBObservation,
    build_cross_pack_links,
    build_map,
    build_report,
    classify_step,
    evaluate_transition,
    extract_snapshot,
    family_cell,
    git_blob_sha,
    load_documents,
    load_index,
    render_human_map,
    resolve,
    unit_refs,
    validate_class_b_record,
    validate_cross_pack_link_pins,
    validate_linked_coverage,
)

EXPECTED_COUNTS = {
    'packs': 56,
    'units_total': 1093,
    'units_checked': 295,
    'units_skipped': 798,
    'findings': 0,
    'class_b': 0,
}

EXPECTED_INVARIANT_CHECKED = {
    'I1_exposure_only_on_credit_transition': 293,
    'I2_repaid_monotone_on_repayment': 293,
    'I3_observation_leaves_exposure_unchanged': 84,
    'I4_frozen_face_unchanged_on_observation': 86,
    'I5_required_fields_explicit': 295,
}

_INDEX = None
_DOCUMENTS = None
_REPORT = None
_MAP = None
_COMMITTED_MAP = None
_COMMITTED_MD = None


def setUpModule():
    global _INDEX, _DOCUMENTS, _REPORT, _MAP, _COMMITTED_MAP, _COMMITTED_MD
    _INDEX = load_index(ROOT)
    _DOCUMENTS = load_documents(_INDEX, ROOT)
    _REPORT = build_report(_INDEX, _DOCUMENTS, root=ROOT)
    _MAP = build_map(_REPORT)
    _COMMITTED_MAP = json.loads((ROOT / MAP_PATH).read_text(encoding='utf-8'))
    _COMMITTED_MD = (ROOT / MAP_MD_PATH).read_text(encoding='utf-8')


def _pack(pack_id: str) -> dict:
    for pack in _INDEX['packs']:
        if pack['id'] == pack_id:
            return pack
    raise AssertionError('unknown pack %s' % pack_id)


def _single_pack_index(pack_id: str) -> dict:
    return {'packs': [_pack(pack_id)]}


def _detached_pack_docs(pack_id: str) -> tuple:
    pack = _pack(pack_id)
    out_path = pack['output']['path']
    docs = {out_path: copy.deepcopy(_DOCUMENTS[out_path])}
    for entry in pack.get('entries', []):
        path = entry['result_ref'].partition('#')[0]
        if path not in docs:
            docs[path] = copy.deepcopy(_DOCUMENTS[path])
    for observation in pack.get('observations') or []:
        path = observation['ref'].partition('#')[0]
        if path not in docs:
            docs[path] = copy.deepcopy(_DOCUMENTS[path])
    return pack, docs


def _finding_invariants(report: dict) -> set:
    return {finding.invariant for finding in report['findings']}


class MapCoverageTests(unittest.TestCase):
    def test_invariants_are_separate_from_c1_through_c8(self):
        self.assertEqual(len(INVARIANTS), 5)
        self.assertEqual(
            [inv.split('_', 1)[0] for inv in INVARIANTS],
            ['I1', 'I2', 'I3', 'I4', 'I5'])
        self.assertTrue(set(INVARIANTS).isdisjoint(set(c_support.INVARIANTS)))

    def test_map_has_all_56_packs_in_index_order(self):
        ids = [pack['id'] for pack in _COMMITTED_MAP['packs']]
        expected_ids = [pack['id'] for pack in _INDEX['packs']]
        self.assertEqual(ids, expected_ids)
        self.assertEqual(len(ids), 56)
        self.assertEqual(len(set(ids)), 56)

    def test_map_matches_recomputation(self):
        self.assertEqual(
            _COMMITTED_MAP, _MAP,
            'committed map differs from a fresh walk of index + fixtures')

    def test_map_header(self):
        self.assertEqual(
            _COMMITTED_MAP['record_schema_version'], RECORD_SCHEMA)
        self.assertEqual(_COMMITTED_MAP['record_kind'], RECORD_KIND)
        self.assertIs(_COMMITTED_MAP['normative'], False)
        self.assertEqual(_COMMITTED_MAP['record_date'], RECORD_DATE)
        self.assertEqual(_COMMITTED_MAP['task'], TASK)

    def test_source_index_and_contract_pins_recomputed(self):
        source = _COMMITTED_MAP['source_index']
        raw = (ROOT / INDEX_PATH).read_bytes()
        self.assertEqual(source['path'], INDEX_PATH)
        self.assertEqual(source['sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(source['sha256'], INDEX_SHA256)
        self.assertEqual(source['gitBlob'], git_blob_sha(raw))
        self.assertEqual(source['gitBlob'], INDEX_GIT_BLOB)
        for contract in CONTRACTS:
            contract_raw = (ROOT / contract['path']).read_bytes()
            self.assertEqual(
                hashlib.sha256(contract_raw).hexdigest(),
                contract['sha256'], contract['path'])
            self.assertEqual(
                git_blob_sha(contract_raw),
                contract['gitBlob'], contract['path'])

    def test_locked_kernel_blobs_match_agents_md_section_4(self):
        for path, expected in LOCKED_KERNEL_BLOBS:
            self.assertEqual(
                git_blob_sha((ROOT / path).read_bytes()), expected, path)

    def test_report_counts_reconcile(self):
        total = checked = skipped = 0
        for pack in _COMMITTED_MAP['packs']:
            counts = pack['counts']
            self.assertEqual(
                counts['checked'] + counts['skipped'], counts['units'])
            section_units = sum(
                section['counts']['units'] for section in pack['sections'])
            self.assertEqual(section_units, counts['units'])
            for invariant in INVARIANTS:
                self.assertEqual(
                    sum(pack['status_counts'][invariant].values()),
                    counts['units'])
            total += counts['units']
            checked += counts['checked']
            skipped += counts['skipped']
        self.assertEqual(total, _COMMITTED_MAP['counts']['units_total'])
        self.assertEqual(checked, _COMMITTED_MAP['counts']['units_checked'])
        self.assertEqual(skipped, _COMMITTED_MAP['counts']['units_skipped'])
        self.assertEqual(checked + skipped, total)
        self.assertEqual(_COMMITTED_MAP['counts'], EXPECTED_COUNTS)

        for invariant, expected in EXPECTED_INVARIANT_CHECKED.items():
            self.assertEqual(
                _COMMITTED_MAP['status_counts'][invariant]['checked'],
                expected, invariant)
            self.assertEqual(
                sum(_COMMITTED_MAP['status_counts'][invariant].values()),
                EXPECTED_COUNTS['units_total'], invariant)

        expected_skip_records = sum(
            count
            for status_map in _COMMITTED_MAP['status_counts'].values()
            for status, count in status_map.items()
            if status != 'checked'
        )
        self.assertEqual(
            len(_COMMITTED_MAP['skipped_units']), expected_skip_records)

    def test_every_skipped_unit_has_named_status(self):
        non_checked_statuses = set(STATUSES) - {'checked'}
        seen = set()
        for item in _COMMITTED_MAP['skipped_units']:
            self.assertEqual(
                set(item.keys()), {'pack_id', 'ref', 'invariant', 'status'})
            self.assertIn(item['invariant'], INVARIANTS)
            self.assertIn(item['status'], non_checked_statuses)
            key = (item['pack_id'], item['ref'], item['invariant'])
            self.assertNotIn(key, seen, 'duplicate skipped_units row %r' % (key,))
            seen.add(key)

        # Every unit whose I5 status is not checked must be skipped across
        # all five invariants (never silently counted as a pass).
        for pack in _INDEX['packs']:
            for unit in unit_refs(pack):
                i5_skipped = (pack['id'], unit.ref, INVARIANTS[4]) in seen
                i1_to_i4_all_skipped = all(
                    (pack['id'], unit.ref, inv) in seen
                    for inv in INVARIANTS[:4])
                self.assertEqual(i5_skipped, i1_to_i4_all_skipped, unit.ref)

    def test_missing_field_is_never_a_pass(self):
        for pack in _COMMITTED_MAP['packs']:
            fields = set(pack['fields'])
            self.assertLessEqual(fields, PROVENANCE_FIELDS)
            if 'outstanding_exposure' not in fields:
                self.assertEqual(
                    pack['status_counts'][INVARIANTS[0]]['checked'], 0,
                    pack['id'])
                self.assertEqual(
                    pack['status_counts'][INVARIANTS[2]]['checked'], 0,
                    pack['id'])
            if 'repaid_exposure' not in fields:
                self.assertEqual(
                    pack['status_counts'][INVARIANTS[1]]['checked'], 0,
                    pack['id'])
                self.assertEqual(
                    pack['status_counts'][INVARIANTS[2]]['checked'], 0,
                    pack['id'])
            if 'open_face' not in fields or 'reserved_open' not in fields:
                self.assertEqual(
                    pack['status_counts'][INVARIANTS[3]]['checked'], 0,
                    pack['id'])

    def test_map_findings_and_class_b_are_empty(self):
        self.assertEqual(_COMMITTED_MAP['findings'], [])
        self.assertEqual(_COMMITTED_MAP['classBObservations'], [])
        self.assertEqual(_REPORT['findings'], [])
        self.assertEqual(_COMMITTED_MAP['counts']['findings'], 0)
        self.assertEqual(_COMMITTED_MAP['counts']['class_b'], 0)

    def test_class_b_record_has_required_fields(self):
        sample = ClassBObservation(
            date=RECORD_DATE,
            pack_id='synthetic_pack',
            ref='fixtures/synthetic.json#/cases/0',
            node_pointer='/ok/credit',
            contract_clause='CREDIT_ADVANCE_F04.md §7.11',
            owner='Astra',
            detail='Synthetic contract-undefined observation shape.',
        ).as_record()
        self.assertEqual(tuple(sample.keys()), CLASS_B_REQUIRED_KEYS)
        self.assertEqual(validate_class_b_record(sample), [])
        for key in CLASS_B_REQUIRED_KEYS:
            broken = dict(sample)
            broken.pop(key)
            self.assertTrue(validate_class_b_record(broken), key)

    def test_human_map_is_rendered_from_record(self):
        self.assertEqual(_COMMITTED_MD, render_human_map(_COMMITTED_MAP))

    def test_human_map_counts_and_tables_match_record(self):
        match = re.search(
            r'`Counts: units_total=(\d+) units_checked=(\d+) '
            r'units_skipped=(\d+) findings=(\d+) class_b=(\d+) '
            r'packs=(\d+)`', _COMMITTED_MD)
        self.assertIsNotNone(match)
        counts = _COMMITTED_MAP['counts']
        self.assertEqual(
            tuple(int(group) for group in match.groups()),
            (counts['units_total'], counts['units_checked'],
             counts['units_skipped'], counts['findings'],
             counts['class_b'], counts['packs']))

        inv_rows = re.findall(r'^\| (I\d) \| (.*?) \|$', _COMMITTED_MD, re.M)
        parsed_inv = {}
        for short, rest in inv_rows:
            cells = [cell.strip() for cell in rest.split('|')]
            if len(cells) == len(STATUS_COLUMNS):
                parsed_inv[short] = cells
        for definition in _COMMITTED_MAP['invariants']:
            short = definition['id'].split('_', 1)[0]
            expected = [
                str(_COMMITTED_MAP['status_counts'][definition['id']][col])
                for col in STATUS_COLUMNS
            ]
            self.assertEqual(parsed_inv[short], expected, short)

        family_rows = re.findall(
            r'^\| \d+ \| `([^`]+)` \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| '
            r'(.*?) \|$', _COMMITTED_MD, re.M)
        parsed_families = {row[0]: row[1:] for row in family_rows}
        self.assertEqual(
            set(parsed_families),
            {pack['id'] for pack in _COMMITTED_MAP['packs']})
        for pack in _COMMITTED_MAP['packs']:
            units, checked, skipped, field_count, rest = parsed_families[
                pack['id']]
            self.assertEqual(int(units), pack['counts']['units'])
            self.assertEqual(int(checked), pack['counts']['checked'])
            self.assertEqual(int(skipped), pack['counts']['skipped'])
            self.assertEqual(int(field_count), len(pack['fields']))
            cells = [cell.strip() for cell in rest.split('|')]
            expected = [
                family_cell(pack, definition['id'])
                for definition in _COMMITTED_MAP['invariants']
            ]
            self.assertEqual(cells, expected, pack['id'])

    def test_limitations_name_open_items(self):
        limitations = ' '.join(_COMMITTED_MAP['limitations'])
        for token in (
            'UNDETERMINED', 'NOT_BOUND', 'Astra', 'User/legal', 'UNVERIFIED',
            'durability', 'exactly-once', 'kix-capital', 'canonical_state',
        ):
            self.assertIn(token, limitations)

    def test_fixture_pins_and_v03_rc1_untouched(self):
        pins = {}
        for pack in _INDEX['packs']:
            pins[pack['input']['path']] = pack['input']['sha256']
            pins[pack['output']['path']] = pack['output']['sha256']
            for unit in unit_refs(pack):
                self.assertFalse(
                    unit.ref.startswith('reference/v0.3-rc1/'), unit.ref)
        for path, expected in pins.items():
            raw = (ROOT / path).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), expected, path)


class TimelineAndClassificationTests(unittest.TestCase):
    def test_canonical_state_is_decoded_in_place(self):
        packs_with_canonical = [
            pack['id'] for pack in _COMMITTED_MAP['packs']
            if 'canonical_state' in pack['fields']
        ]
        self.assertGreaterEqual(len(packs_with_canonical), 10)
        self.assertIn('capital_operation_replay', packs_with_canonical)
        self.assertIn(
            'capital_shared_exposure_reconcile_completeness',
            packs_with_canonical)

    def test_all_four_observation_categories_are_exercised(self):
        by_id = {pack['id']: pack for pack in _COMMITTED_MAP['packs']}
        for pack_id in (
            # refund acceptance / movement / binding / evidence gate
            'capital_refund_composition',
            'capital_refund_identity',
            'capital_refund_effect_checkpoints',
            'capital_split_refund_movements',
            'capital_refund_movement_identity',
            'capital_refund_movement_overage',
            'capital_refund_leg_order',
            'capital_refund_evidence_gate',
            'capital_refund_after_resale_exposure',
            # payout / effect
            'capital_payout_exposure',
            'capital_payout_conflict_exposure',
            'capital_cross_payee_movement',
            # distribution
            'economics_credit_consumer',
            'capital_later_statement',
            # reconcile / restore
            'capital_reconcile_freshness',
            'capital_operation_replay',
            'capital_terminal_capacity',
            'capital_shared_exposure_reconcile_completeness',
        ):
            self.assertGreater(
                by_id[pack_id]['status_counts'][INVARIANTS[2]]['checked'], 0,
                '%s did not check I3' % pack_id)
            self.assertGreater(
                by_id[pack_id]['status_counts'][INVARIANTS[3]]['checked'], 0,
                '%s did not check I4' % pack_id)

    def test_historical_duplicate_receipts_excluded_from_timeline(self):
        # capital_operation_replay has late-draw-replay and late-repay-replay
        # with duplicate=True / applied=None returning historical snapshots.
        pack = _pack('capital_operation_replay')
        late_draw = next(
            entry for entry in pack['entries']
            if entry.get('step_id') == 'late-draw-replay')
        doc = resolve(ROOT, late_draw['result_ref'], _DOCUMENTS)
        self.assertIs(doc['ok']['duplicate'], True)
        self.assertIsNone(doc['ok']['applied'])
        # Historical receipt extracts zero current-state advances/claims.
        snap = extract_snapshot(doc)
        self.assertEqual(snap.advances, ())
        self.assertEqual(snap.claims, ())
        # Full pack walk still has zero findings (reads step_snapshot instead).
        report = build_report(
            _single_pack_index('capital_operation_replay'),
            _DOCUMENTS, root=ROOT)
        self.assertEqual(report['findings'], [])

    def test_unclassified_step_is_skipped_never_passed(self):
        step_class, _ = classify_step('unknown_mystery_op', True, False)
        self.assertEqual(step_class, 'unclassified')
        prev_snap = extract_snapshot({
            'advance_id': 'adv-1', 'claim_id': 'claim-1', 'phase': 'DRAWN',
            'snapshot_frozen': True, 'outstanding_exposure': 5000,
            'repaid_exposure': 0, 'open_face': 10000, 'reserved_open': 5000,
        })
        pa, pc = {}, {}
        support._update_timeline(pa, pc, prev_snap)
        statuses, findings = evaluate_transition(
            'synthetic', 'ref#/a', pa, pc, prev_snap, 'unclassified',
            'unknown_mystery_op')
        self.assertEqual(findings, [])
        for inv in INVARIANTS:
            self.assertEqual(statuses[inv], 'skipped_unclassified_step', inv)

    def test_missing_field_and_missing_identifier_are_explicit_skips(self):
        prev_snap = extract_snapshot({
            'advance_id': 'adv-1', 'claim_id': 'claim-1', 'phase': 'DRAWN',
            'snapshot_frozen': True, 'outstanding_exposure': 5000,
            'repaid_exposure': 0, 'open_face': 10000, 'reserved_open': 5000,
        })
        pa, pc = {}, {}
        support._update_timeline(pa, pc, prev_snap)

        # Missing advance_id and claim_id while carrying amounts ->
        # skipped_missing_identifier, never checked.
        no_id_snap = extract_snapshot({
            'outstanding_exposure': 5000, 'repaid_exposure': 0,
            'open_face': 10000, 'reserved_open': 5000,
        })
        statuses, findings = evaluate_transition(
            'synthetic', 'ref#/noid', pa, pc, no_id_snap,
            'observation', 'bind_refund')
        self.assertEqual(findings, [])
        for inv in INVARIANTS:
            self.assertEqual(statuses[inv], 'skipped_missing_identifier', inv)

        # Missing exposure/face fields -> skipped_missing_field, never checked.
        empty_snap = extract_snapshot({'advance_id': 'adv-1', 'claim_id': 'c'})
        statuses, findings = evaluate_transition(
            'synthetic', 'ref#/empty', pa, pc, empty_snap,
            'observation', 'bind_refund')
        self.assertEqual(findings, [])
        for inv in INVARIANTS:
            self.assertEqual(statuses[inv], 'skipped_missing_field', inv)


class DetachedMutationTests(unittest.TestCase):
    def test_i1_detached_mutation_on_non_mutation_step_detected(self):
        pack, docs = _detached_pack_docs('settlement_credit_boundary')
        approve_entry = next(
            entry for entry in pack['entries']
            if entry.get('operation') == 'approve')
        doc = resolve(ROOT, approve_entry['result_ref'], docs)
        doc['ok']['credit']['outstanding_exposure'] += 1
        report = build_report(
            _single_pack_index('settlement_credit_boundary'), docs, root=ROOT)
        self.assertIn(INVARIANTS[0], _finding_invariants(report))

    def test_i1_detached_mutation_on_duplicate_replay_snapshot_detected(self):
        pack, docs = _detached_pack_docs('capital_operation_replay')
        obs = next(
            item for item in pack['observations']
            if item.get('kind') == 'step_snapshot'
            and item.get('step_id') == 'late-draw-replay')
        snap_doc = resolve(ROOT, obs['ref'], docs)
        snap_doc['credit']['views'][0]['outstanding_exposure'] += 1
        report = build_report(
            _single_pack_index('capital_operation_replay'), docs, root=ROOT)
        self.assertIn(INVARIANTS[0], _finding_invariants(report))

    def test_i2_detached_repaid_decrease_detected(self):
        pack, docs = _detached_pack_docs('capital_operation_replay')
        obs = next(
            item for item in pack['observations']
            if item.get('kind') == 'step_snapshot'
            and item.get('step_id') == 'repay-2')
        snap_doc = resolve(ROOT, obs['ref'], docs)
        snap_doc['credit']['views'][0]['repaid_exposure'] = 0
        report = build_report(
            _single_pack_index('capital_operation_replay'), docs, root=ROOT)
        self.assertIn(INVARIANTS[1], _finding_invariants(report))

    def test_i2_detached_repaid_increase_outside_repay_detected(self):
        pack, docs = _detached_pack_docs('settlement_credit_boundary')
        draw_entry = next(
            entry for entry in pack['entries']
            if entry.get('operation') == 'draw'
            and 'ok' in resolve(ROOT, entry['result_ref'], docs))
        doc = resolve(ROOT, draw_entry['result_ref'], docs)
        doc['ok']['credit']['repaid_exposure'] += 100
        report = build_report(
            _single_pack_index('settlement_credit_boundary'), docs, root=ROOT)
        self.assertIn(INVARIANTS[1], _finding_invariants(report))

    def test_i3_detached_mutation_on_refund_observation_detected(self):
        pack, docs = _detached_pack_docs('economics_credit_consumer')
        after_refund = next(
            entry for entry in pack['entries']
            if entry.get('step_id') == 'after_refund')
        doc = resolve(ROOT, after_refund['result_ref'], docs)
        doc['ok']['credit']['views'][0]['outstanding_exposure'] -= 1
        report = build_report(
            _single_pack_index('economics_credit_consumer'), docs, root=ROOT)
        self.assertIn(INVARIANTS[2], _finding_invariants(report))
        self.assertIn(INVARIANTS[0], _finding_invariants(report))

    def test_i3_detached_mutation_on_payout_observation_detected(self):
        pack, docs = _detached_pack_docs('capital_payout_exposure')
        entry = pack['entries'][0]
        doc = resolve(ROOT, entry['result_ref'], docs)
        doc['ok']['checkpoints'][5]['credit']['views'][0][
            'outstanding_exposure'] -= 100
        report = build_report(
            _single_pack_index('capital_payout_exposure'), docs, root=ROOT)
        self.assertIn(INVARIANTS[2], _finding_invariants(report))

    def test_i3_detached_mutation_on_distribution_observation_detected(self):
        pack, docs = _detached_pack_docs('capital_refund_composition')
        obs = next(
            item for item in pack['observations']
            if item.get('kind') == 'step_snapshot'
            and item.get('step_id') == 'distribute')
        snap_doc = resolve(ROOT, obs['ref'], docs)
        snap_doc['credit']['views'][0]['repaid_exposure'] += 1
        report = build_report(
            _single_pack_index('capital_refund_composition'), docs, root=ROOT)
        self.assertIn(INVARIANTS[2], _finding_invariants(report))
        self.assertIn(INVARIANTS[1], _finding_invariants(report))

    def test_i3_detached_mutation_on_reconcile_and_restore_detected(self):
        pack, docs = _detached_pack_docs('capital_reconcile_freshness')
        obs = next(
            item for item in pack['observations']
            if item.get('kind') == 'step_snapshot'
            and item.get('step_id') == 'credit-fresh')
        snap_doc = resolve(ROOT, obs['ref'], docs)
        snap_doc['credit']['views'][0]['outstanding_exposure'] += 1
        report = build_report(
            _single_pack_index('capital_reconcile_freshness'), docs, root=ROOT)
        self.assertIn(INVARIANTS[2], _finding_invariants(report))

        pack2, docs2 = _detached_pack_docs('capital_operation_replay')
        restore_obs = next(
            item for item in pack2['observations']
            if item.get('kind') == 'restore_checks')
        rdoc = resolve(ROOT, restore_obs['ref'], docs2)
        rdoc['after']['credit']['views'][0]['outstanding_exposure'] += 1
        report2 = build_report(
            _single_pack_index('capital_operation_replay'), docs2, root=ROOT)
        self.assertIn(INVARIANTS[2], _finding_invariants(report2))

    def test_i3_detached_mutation_inside_encoded_canonical_state_detected(self):
        pack, docs = _detached_pack_docs('capital_reconcile_freshness')
        obs = next(
            item for item in pack['observations']
            if item.get('kind') == 'step_snapshot'
            and item.get('step_id') == 'refund-full')
        snap_doc = resolve(ROOT, obs['ref'], docs)
        decoded = json.loads(snap_doc['credit']['canonical_state'])
        decoded['cases'][0]['outstanding_exposure'] -= 1
        snap_doc['credit']['canonical_state'] = json.dumps(decoded)
        report = build_report(
            _single_pack_index('capital_reconcile_freshness'), docs, root=ROOT)
        self.assertIn(INVARIANTS[2], _finding_invariants(report))
        self.assertTrue(any(
            '/canonical_state' in finding.node_pointer
            for finding in report['findings']))

    def test_i4_detached_open_face_mutation_on_observation_detected(self):
        pack, docs = _detached_pack_docs('capital_refund_evidence_gate')
        entry = pack['entries'][0]
        case_doc = resolve(ROOT, entry['input_ref'], docs)
        case_doc['after']['credit']['claim']['open_face'] -= 1
        report = build_report(
            _single_pack_index('capital_refund_evidence_gate'), docs,
            root=ROOT)
        self.assertIn(INVARIANTS[3], _finding_invariants(report))

    def test_i4_detached_reserved_open_mutation_on_observation_detected(self):
        pack, docs = _detached_pack_docs(
            'capital_shared_exposure_reconcile_completeness')
        entry = pack['entries'][1]
        doc = resolve(ROOT, entry['result_ref'], docs)
        doc['ok']['snapshot']['credit']['claim']['reserved_open'] -= 1
        report = build_report(
            _single_pack_index(
                'capital_shared_exposure_reconcile_completeness'),
            docs, root=ROOT)
        self.assertIn(INVARIANTS[3], _finding_invariants(report))

    def test_i4_detached_mutation_inside_encoded_canonical_state_detected(self):
        pack, docs = _detached_pack_docs('capital_later_statement')
        obs = next(
            item for item in pack['observations']
            if item.get('kind') == 'step_snapshot'
            and item.get('step_id') == 'distribute-later')
        snap_doc = resolve(ROOT, obs['ref'], docs)
        decoded = json.loads(snap_doc['credit']['canonical_state'])
        decoded['cases'][0]['reserved_open'] -= 1
        snap_doc['credit']['canonical_state'] = json.dumps(decoded)
        report = build_report(
            _single_pack_index('capital_later_statement'), docs, root=ROOT)
        self.assertIn(INVARIANTS[3], _finding_invariants(report))
        self.assertTrue(any(
            '/canonical_state' in finding.node_pointer
            for finding in report['findings']))

    def test_non_int_and_bool_amounts_detected(self):
        pack, docs = _detached_pack_docs('capital_refund_leg_order')
        entry = pack['entries'][0]
        doc = resolve(ROOT, entry['result_ref'], docs)
        doc['ok']['refund_bound']['credit']['views'][0][
            'outstanding_exposure'] = True
        report = build_report(
            _single_pack_index('capital_refund_leg_order'), docs, root=ROOT)
        self.assertIn(INVARIANTS[0], _finding_invariants(report))
        self.assertIn(INVARIANTS[2], _finding_invariants(report))


class DefaultSiblingProvenanceTests(unittest.TestCase):
    def test_checkpoints_and_consumed_descendants(self):
        rows = [r for r in _REPORT['linked_unit_resolutions']
                if r['pack_id'] == support.T2_PACK]
        self.assertEqual(len(rows), 18)
        self.assertEqual(sum(r['resolution'] == 'checked' for r in rows), 3)
        links = [link for link in _REPORT['cross_pack_links']
                 if link['source_pack'] == support.T2_PACK]
        self.assertEqual(len(links), 3)
        for link, h, step, journal in zip(links, (0, 1, 9),
                                         ('repay-part', 'default-a', 'repay-b-later'),
                                         (12, 13, 14)):
            self.assertEqual(link['target_pin_role'], 'output')
            self.assertTrue(link['target_ref'].endswith(f'/scenarios/1/history/{h}/snapshot'))
            self.assertEqual(resolve(ROOT, link['operation_ref'], _DOCUMENTS)['step_id'], step)
            receipt = resolve(ROOT, link['result_ref'], _DOCUMENTS)['ok']
            self.assertIs(receipt['duplicate'], False)
            self.assertEqual(receipt['applied'], link['step_op'])
            for key, count in [('predecessor_ref', journal - 1), ('target_ref', journal)]:
                credit = resolve(ROOT, link[key], _DOCUMENTS)['credit']
                self.assertEqual(len(credit['journal']), count)
                self.assertEqual(credit['claim']['reserved_open'], 100000)
            self.assertEqual([v['outstanding_exposure'] for v in credit['views']],
                             [50000, 20000 if h == 9 else 30000, 0])
            matching = [r for r in rows if r['target_ref'] == link['target_ref']]
            self.assertEqual(len(matching), 6)
            for row in matching:
                if row['ref'] == link['source_unit_ref']:
                    self.assertEqual([row['statuses'][k] for k in INVARIANTS],
                                     ['checked', 'checked', 'skipped_no_observation_pair',
                                      'skipped_no_observation_pair', 'checked'])
                else:
                    self.assertEqual(row['resolution'], 'retained_skip')
        self.assertIn('Group membership and aggregate reads remain NOT_BOUND', _COMMITTED_MD)
        self.assertIn('visibility remain UNDETERMINED with Astra', _COMMITTED_MD)

    def test_detached_t2_corruption(self):
        source = support.T2_PATH + '#/cases/2'
        ok = source + '/expected_result/ok'
        output = support.TERMINAL_OUTPUT + '#/scenarios/1/history'
        step = support.TERMINAL_INPUT + '#/scenarios/1/steps/9'
        receipt = output + '/9/result/ok'
        controls = [
            (ok + '/reads/1/response/result', 'outstanding_exposure', 30000, 'stale checkpoint'),
            (ok + '/reads/1/request/body', 'advance_id', 'adv-1', 'read identity'),
            (ok + '/reads/3/response/accepted_through', 'journal_entries', 13, 'watermark'),
            (ok + '/projection', 'reserved_open', 200000, 'single reservation'),
            (ok + '/projection', 'shared_exposure_ref', 'crossed', 'projection'),
            (step + '/arguments', 'advance_id', 'adv-1', 'operation subject'),
            (step + '/arguments', 'amount', 20000, 'journal extension'),
            (receipt + '/effect', 'amount', 20000, 'receipt effect'),
            (receipt, 'applied', 'draw', 'accepted receipt'),
            (output + '/9/result', 'ok', resolve(ROOT, output + '/8/result/ok', _DOCUMENTS),
             'unverified operation'),
            (output + '/9/snapshot/credit/views/0', 'outstanding_exposure', 40000,
             'outstanding exposure drift'),
            (output + '/9/snapshot/credit/views/1', 'repaid_exposure', 0, 'repaid exposure drift'),
            (output + '/7/snapshot/credit/views/0', 'outstanding_exposure', 70000,
             'current state changed'),
            (output + '/10/result/ok', 'duplicate', False, 'historical receipt'),
        ]
        for ref, key, value, diagnostic in controls:
            with self.subTest(ref=ref, field=key):
                path = ref.partition('#')[0]
                docs = dict(_DOCUMENTS)
                docs[path] = copy.deepcopy(_DOCUMENTS[path])
                resolve(ROOT, ref, docs)[key] = value
                report = build_report({'packs': [_pack('capital_terminal_capacity'),
                                                  _pack(support.T2_PACK)]}, docs)
                self.assertTrue(any(f.pack_id == support.T2_PACK and diagnostic in f.detail
                                    for f in report['findings']), diagnostic)

    def test_t2_crossed_snapshot_and_operation_pin(self):
        docs = {support.T2_PATH: copy.deepcopy(_DOCUMENTS[support.T2_PATH])}
        cases = docs[support.T2_PATH]['cases']
        cases[1]['snapshot_ref'] = cases[0]['snapshot_ref']
        _, problems = build_cross_pack_links(_INDEX, documents=docs)
        self.assertTrue(any('T2 snapshot_ref' in problem for problem in problems))
        stale = dict(support.T2_LINKS[2], operation_gitBlob='0' * 40)
        self.assertTrue(validate_cross_pack_link_pins([stale]))

    def test_t2_incomplete_evidence_never_passes(self):
        link = support.T2_LINKS[2]
        for ref, field, status in [
                (link['predecessor_ref'], 'credit', 'skipped_linked_predecessor_mismatch'),
                (link['operation_ref'], 'operation', 'skipped_unclassified_step'),
                (link['target_ref'] + '/credit/views/1', 'advance_id', 'skipped_missing_identifier'),
                (link['target_ref'] + '/credit/views/1', 'repaid_exposure', 'skipped_missing_field')]:
            with self.subTest(field=field):
                path = ref.partition('#')[0]
                docs = dict(_DOCUMENTS)
                docs[path] = copy.deepcopy(_DOCUMENTS[path])
                del resolve(ROOT, ref, docs)[field]
                ok = resolve(ROOT, link['source_unit_ref'], _DOCUMENTS)['ok']
                statuses, findings = support._t2_transition(link, ok, docs, ROOT)
                self.assertEqual(set(statuses.values()), {status})
                self.assertTrue(findings)


class CrossPackLinkTests(unittest.TestCase):
    LINKED_PACKS = (
        support.T2_PACK,
        'capital_draw_restore_checkpoints',
        'capital_overlapping_line_refunds',
        'capital_refund_by_asset_group',
        'capital_frozen_face_after_close',
    )
    TARGET_UNITS = (
        ('capital_frozen_face_after_close',
         'reference/credit_advance_f04/fixtures/'
         'capital_frozen_face_after_close_vectors_v1.json'
         '#/after_close/credit/claim'),
        ('capital_frozen_face_after_close',
         'reference/credit_advance_f04/fixtures/'
         'capital_frozen_face_after_close_vectors_v1.json'
         '#/after_close/shared_exposure'),
    )

    def test_link_table_matches_index_checkpoint_refs(self):
        index_refs = []
        for pack in _INDEX['packs']:
            for entry in pack.get('entries', []):
                checkpoint_ref = entry.get('checkpoint_ref')
                if pack['id'] == support.T2_PACK:
                    checkpoint_ref = resolve(ROOT, entry['input_ref'], _DOCUMENTS)['snapshot_ref']
                if isinstance(checkpoint_ref, str) and checkpoint_ref:
                    index_refs.append(
                        (pack['id'], entry['result_ref'], checkpoint_ref))
        self.assertEqual(len(index_refs), len(CROSS_PACK_LINKS))
        table = {
            (link['source_pack'], link['source_unit_ref']): link
            for link in CROSS_PACK_LINKS
        }
        for pack_id, result_ref, checkpoint_ref in index_refs:
            self.assertIn((pack_id, result_ref), table)
            self.assertEqual(
                table[(pack_id, result_ref)]['target_ref'], checkpoint_ref)
        links, problems = build_cross_pack_links(_INDEX)
        self.assertEqual(problems, [])
        self.assertEqual(len(links), len(index_refs))

    def test_link_pins_match_live_bytes(self):
        links, problems = build_cross_pack_links(_INDEX)
        self.assertEqual(problems, [])
        self.assertEqual(validate_cross_pack_link_pins(links, ROOT), [])
        for link in links:
            source_raw = (ROOT / link['source_path']).read_bytes()
            self.assertEqual(
                hashlib.sha256(source_raw).hexdigest(),
                link['source_sha256'], link['source_path'])
            self.assertEqual(
                git_blob_sha(source_raw),
                link['source_gitBlob'], link['source_path'])
            target_raw = (ROOT / link['target_path']).read_bytes()
            self.assertEqual(
                hashlib.sha256(target_raw).hexdigest(),
                link['target_sha256'], link['target_path'])
            self.assertEqual(
                git_blob_sha(target_raw),
                link['target_gitBlob'], link['target_path'])

    def test_linked_families_have_no_no_preceding_checkpoint(self):
        by_id = {pack['id']: pack for pack in _COMMITTED_MAP['packs']}
        for pack_id in self.LINKED_PACKS:
            for invariant in INVARIANTS:
                self.assertEqual(
                    by_id[pack_id]['status_counts'][invariant][
                        'skipped_no_preceding_checkpoint'],
                    0, (pack_id, invariant))

    def test_linked_units_have_resolution(self):
        resolutions = {}
        for resolution in _COMMITTED_MAP['linked_unit_resolutions']:
            resolutions.setdefault(resolution['pack_id'], {})[
                resolution['ref']] = resolution
        for pack_id in self.LINKED_PACKS:
            for unit in unit_refs(_pack(pack_id)):
                self.assertIn(
                    unit.ref, resolutions.get(pack_id, {}), unit.ref)
                resolution = resolutions[pack_id][unit.ref]
                self.assertIn(
                    resolution['resolution'], ('checked', 'retained_skip'))
                if resolution['resolution'] == 'retained_skip':
                    self.assertTrue(resolution['pointer'], unit.ref)
                    self.assertTrue(
                        resolution['retained_skip_reasons'], unit.ref)
        self.assertEqual(
            validate_linked_coverage(_COMMITTED_MAP, _INDEX), [])

    def test_link_target_units_are_named(self):
        by_ref = {
            (resolution['pack_id'], resolution['ref']): resolution
            for resolution in _COMMITTED_MAP['linked_unit_resolutions']
        }
        for pack_id, ref in self.TARGET_UNITS:
            resolution = by_ref[(pack_id, ref)]
            self.assertTrue(resolution['link_target'])
            self.assertEqual(
                set(resolution['statuses'].values()),
                {'skipped_link_target'})
            self.assertEqual(resolution['resolution'], 'retained_skip')
            self.assertIn('skipped_link_target',
                          resolution['retained_skip_reasons'])

    def test_cross_pack_counts_reconcile(self):
        counts = _COMMITTED_MAP['cross_pack_counts']
        self.assertEqual(counts['links'], len(CROSS_PACK_LINKS))
        self.assertEqual(counts['packs'], len(self.LINKED_PACKS))
        self.assertEqual(
            counts['linked_units_total'],
            len(_COMMITTED_MAP['linked_unit_resolutions']))
        self.assertEqual(
            counts['linked_units_checked']
            + counts['linked_units_retained_skip'],
            counts['linked_units_total'])
        self.assertEqual(counts['link_target_units'],
                         len(self.TARGET_UNITS))
        self.assertEqual(_COMMITTED_MAP['link_problems'], [])

    def test_swapped_checkpoint_pointer_is_detected(self):
        swapped = copy.deepcopy(_INDEX)
        pack = next(
            item for item in swapped['packs']
            if item['id'] == 'capital_draw_restore_checkpoints')
        first, second = pack['entries'][1], pack['entries'][2]
        first['checkpoint_ref'], second['checkpoint_ref'] = (
            second['checkpoint_ref'], first['checkpoint_ref'])
        _, problems = build_cross_pack_links(swapped)
        self.assertTrue(
            any('target_ref drift' in problem for problem in problems),
            problems)

    def test_unpinned_target_pointer_is_rejected(self):
        table = [dict(link) for link in CROSS_PACK_LINKS]
        table[0]['target_path'] = (
            'reference/credit_advance_f04/fixtures/not_pinned.json')
        table[0]['target_ref'] = (
            'reference/credit_advance_f04/fixtures/not_pinned.json#/node')
        _, problems = build_cross_pack_links(_INDEX, link_table=table)
        self.assertTrue(problems)
        self.assertTrue(
            any('not pinned' in problem for problem in problems), problems)

    def _synthetic_link_case(self):
        source_path = 'fixtures/synthetic_link_source.json'
        target_path = 'fixtures/synthetic_link_target.json'
        source_ref = source_path + '#/cases/0/expected_result'
        target_ref = target_path + '#/after'
        state = {
            'advance_id': 'adv-link-1',
            'claim_id': 'claim-link-1',
            'phase': 'DRAWN',
            'snapshot_frozen': True,
            'outstanding_exposure': 6000,
            'repaid_exposure': 0,
            'open_face': 10000,
            'reserved_open': 6000,
        }
        index = {
            'packs': [
                {
                    'id': 'synthetic_linked',
                    'shape': 'self_contained_comparisons',
                    'input': {'path': source_path, 'sha256': '0' * 64,
                              'gitBlob': '0' * 40},
                    'output': {'path': source_path, 'sha256': '0' * 64,
                               'gitBlob': '0' * 40},
                    'entries': [{
                        'case_id': 'linked-case',
                        'input_ref': source_path + '#/cases/0',
                        'result_ref': source_ref,
                        'checkpoint_ref': target_ref,
                    }],
                    'observations': [],
                },
                {
                    'id': 'synthetic_target',
                    'shape': 'self_contained_comparisons',
                    'input': {'path': target_path, 'sha256': '0' * 64,
                              'gitBlob': '0' * 40},
                    'output': {'path': target_path, 'sha256': '0' * 64,
                               'gitBlob': '0' * 40},
                    'entries': [],
                    'observations': [],
                },
            ],
        }
        link = {
            'link_kind': 'cross_pack',
            'source_pack': 'synthetic_linked',
            'source_path': source_path,
            'source_sha256': '0' * 64,
            'source_gitBlob': '0' * 40,
            'source_pointer': '/cases/0/expected_result',
            'source_unit_ref': source_ref,
            'case_id': 'linked-case',
            'target_pack': 'synthetic_target',
            'target_path': target_path,
            'target_sha256': '0' * 64,
            'target_gitBlob': '0' * 40,
            'target_pin_role': 'input',
            'target_pointer': '/after',
            'target_ref': target_ref,
            'step_class': 'observation',
            'step_op': 'refund_lines',
            'classification_basis': 'synthetic linked-predecessor control',
        }
        docs = {
            source_path: {'cases': [{
                'case_id': 'linked-case',
                'expected_result': {'ok': dict(state)},
            }]},
            target_path: {'after': dict(state)},
        }
        return index, docs, link, state

    def test_matching_linked_predecessor_is_checked(self):
        index, docs, link, _ = self._synthetic_link_case()
        report = build_report(index, docs, link_table=[link])
        self.assertEqual(report['findings'], [])
        self.assertEqual(report['link_problems'], [])
        self.assertEqual(len(report['linked_unit_resolutions']), 1)
        resolution = report['linked_unit_resolutions'][0]
        self.assertEqual(resolution['resolution'], 'checked')
        self.assertEqual(resolution['retained_skip_reasons'], [])
        self.assertEqual(
            set(resolution['statuses'].values()), {'checked'})

    def test_linked_predecessor_mutation_is_detected(self):
        index, docs, link, state = self._synthetic_link_case()
        state = dict(state, outstanding_exposure=5999)
        docs['fixtures/synthetic_link_source.json']['cases'][0][
            'expected_result']['ok'] = dict(state)
        report = build_report(index, docs, link_table=[link])
        self.assertTrue(report['findings'])
        self.assertIn(
            INVARIANTS[0],
            {finding.invariant for finding in report['findings']})

    def test_retained_resolution_without_pointer_or_reason_is_rejected(self):
        report = build_map(_REPORT)
        broken = copy.deepcopy(report)
        for resolution in broken['linked_unit_resolutions']:
            if resolution['resolution'] == 'retained_skip':
                resolution['pointer'] = ''
                resolution['retained_skip_reasons'] = []
                break
        problems = validate_linked_coverage(broken, _INDEX)
        self.assertTrue(
            any('has no pointer' in problem for problem in problems), problems)
        self.assertTrue(
            any('has no reason' in problem for problem in problems), problems)


if __name__ == '__main__':
    unittest.main()
