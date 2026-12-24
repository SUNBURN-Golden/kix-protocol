#!/usr/bin/env python3
"""Check the Capital exposure-mutation provenance map (I1-I5) using stdlib only.

Plain mode recomputes the I1-I5 exposure-mutation provenance report over all
Capital companion families in ``docs/status/CAPITAL_COMPANION_EVIDENCE_INDEX_V1.json``
(decoding ``canonical_state`` in place and excluding historical duplicate
receipts per F04 §7.3), validates the documented cross-pack ``checkpoint_ref``
link table by path plus sha256/git-blob, confirms every linked single-checkpoint
unit is checked or retained with a named reason and pointer, checks all
source-index/contract/locked-blob pins, verifies zero findings and valid class B
entries, and compares the result to the committed JSON record
(``docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.json``) and Markdown
mirror (``docs/status/CAPITAL_EXPOSURE_MUTATION_PROVENANCE_MAP_V1.md``).

``--self-test`` runs synthetic negative controls using only in-memory copies
and temporary fixtures; it never mutates repository files.

This is a non-normative offline assertion checker.  It does not establish
durability, bank exactly-once, chain finality, external ``kix-capital``
acceptance or production readiness.
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F04_DIR = str(ROOT / 'reference/credit_advance_f04')
if F04_DIR not in sys.path:
    sys.path.insert(1, F04_DIR)

import capital_exposure_mutation_provenance_support as support  # noqa: E402


def verify_record(record: dict, human_md: str, report: dict,
                  expected_source_index: dict,
                  check_pins_root: Path = None,
                  index: dict = None) -> list:
    """Compare recomputed report against committed JSON and Markdown mirror."""
    problems = []
    if report['findings']:
        for finding in report['findings']:
            problems.append(
                'finding: %s %s %s %s: %s'
                % (finding.pack_id, finding.ref, finding.node_pointer,
                   finding.invariant, finding.detail))

    for problem in report.get('link_problems', []):
        problems.append('link: ' + problem)
    for problem in record.get('link_problems', []):
        problems.append('committed link: ' + problem)

    expected_map = support.build_map(
        report, source_index=expected_source_index)
    if record != expected_map:
        problems.append(
            'record drift: committed JSON differs from recomputed I1-I5 map')

    expected_md = support.render_human_map(expected_map)
    if human_md != expected_md:
        problems.append(
            'markdown drift: committed Markdown differs from rendered map')

    for idx_obs, obs in enumerate(record.get('classBObservations', [])):
        for err in support.validate_class_b_record(obs):
            problems.append('class B [%d]: %s' % (idx_obs, err))

    if check_pins_root is not None:
        raw_index = (check_pins_root / support.INDEX_PATH).read_bytes()
        if (hashlib.sha256(raw_index).hexdigest()
                != expected_source_index['sha256']
                or support.git_blob_sha(raw_index)
                != expected_source_index['gitBlob']):
            problems.append('source_index pin mismatch')
        for contract in support.CONTRACTS:
            raw = (check_pins_root / contract['path']).read_bytes()
            if (hashlib.sha256(raw).hexdigest() != contract['sha256']
                    or support.git_blob_sha(raw) != contract['gitBlob']):
                problems.append('contract pin mismatch: ' + contract['path'])
        for locked_path, expected_blob in support.LOCKED_KERNEL_BLOBS:
            actual_blob = support.git_blob_sha(
                (check_pins_root / locked_path).read_bytes())
            if actual_blob != expected_blob:
                problems.append('locked blob mismatch: ' + locked_path)
        problems.extend(support.validate_cross_pack_link_pins(
            expected_map.get('cross_pack_links', []), check_pins_root))

    if index is not None:
        problems.extend(support.validate_linked_coverage(
            expected_map, index))

    return problems


def _synthetic_fixture():
    """Return a minimal synthetic 1-pack index and fixture document."""
    fixture_path = 'fixtures/synthetic_provenance.json'
    base_adv = {
        'advance_id': 'adv-syn-1',
        'claim_id': 'claim-syn-1',
        'phase': 'DRAWN',
        'snapshot_frozen': True,
        'drawn_exposure': 10000,
        'outstanding_exposure': 10000,
        'repaid_exposure': 0,
        'open_face': 100000,
        'reserved_open': 10000,
    }
    repaid_adv = dict(base_adv, outstanding_exposure=6000, repaid_exposure=4000)

    def snap(adv):
        return {
            'credit': {
                'views': [dict(adv)],
                'claim': {
                    'claim_id': adv['claim_id'],
                    'snapshot_frozen': True,
                    'open_face': adv['open_face'],
                    'reserved_open': adv['reserved_open'],
                },
                'canonical_state': json.dumps({'cases': [dict(adv)], 'journal': []}),
            },
        }

    doc = {
        'scenarios': [
            {
                'scenario_id': 'SYN_1',
                'setup_results': [
                    {
                        'step_id': 'offer-1',
                        'result': {
                            'ok': {
                                'applied': 'offer',
                                'duplicate': False,
                                'credit': dict(
                                    base_adv, phase='OFFERED',
                                    snapshot_frozen=False,
                                    drawn_exposure=0,
                                    outstanding_exposure=0,
                                    reserved_open=0),
                            },
                        },
                    },
                    {
                        'step_id': 'draw-1',
                        'result': {
                            'ok': {
                                'applied': 'draw',
                                'duplicate': False,
                                'credit': dict(base_adv),
                            },
                        },
                    },
                ],
                'initial_snapshot': snap(base_adv),
                'history': [
                    {
                        'step_id': 'repay-1',
                        'result': {'ok': {'applied': 'repay', 'duplicate': False}},
                        'snapshot': snap(repaid_adv),
                    },
                    {
                        'step_id': 'refund-1',
                        'result': {'ok': {'applied': 'bind_refund', 'duplicate': False}},
                        'snapshot': snap(repaid_adv),
                    },
                    {
                        'step_id': 'reconcile-1',
                        'result': {'ok': {'applied': 'reconcile', 'duplicate': False}},
                        'snapshot': snap(repaid_adv),
                    },
                ],
            },
        ],
    }
    index = {
        'packs': [
            {
                'id': 'synthetic_provenance',
                'shape': 'setup_and_history',
                'input': {'path': fixture_path, 'sha256': '0' * 64},
                'output': {'path': fixture_path, 'sha256': '0' * 64},
                'entries': [
                    {
                        'scenario_id': 'SYN_1',
                        'section': 'setup_steps',
                        'step_id': 'offer-1',
                        'target': 'credit',
                        'operation': 'offer',
                        'result_ref': fixture_path + '#/scenarios/0/setup_results/0/result',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'section': 'setup_steps',
                        'step_id': 'draw-1',
                        'target': 'credit',
                        'operation': 'draw',
                        'result_ref': fixture_path + '#/scenarios/0/setup_results/1/result',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'section': 'steps',
                        'step_id': 'repay-1',
                        'target': 'credit',
                        'operation': 'repay',
                        'result_ref': fixture_path + '#/scenarios/0/history/0/result',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'section': 'steps',
                        'step_id': 'refund-1',
                        'target': 'settlement',
                        'operation': 'bind_refund',
                        'result_ref': fixture_path + '#/scenarios/0/history/1/result',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'section': 'steps',
                        'step_id': 'reconcile-1',
                        'target': 'credit',
                        'operation': 'reconcile',
                        'result_ref': fixture_path + '#/scenarios/0/history/2/result',
                    },
                ],
                'observations': [
                    {
                        'scenario_id': 'SYN_1',
                        'kind': 'initial_snapshot',
                        'ref': fixture_path + '#/scenarios/0/initial_snapshot',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'step_id': 'repay-1',
                        'kind': 'step_snapshot',
                        'ref': fixture_path + '#/scenarios/0/history/0/snapshot',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'step_id': 'refund-1',
                        'kind': 'step_snapshot',
                        'ref': fixture_path + '#/scenarios/0/history/1/snapshot',
                    },
                    {
                        'scenario_id': 'SYN_1',
                        'step_id': 'reconcile-1',
                        'kind': 'step_snapshot',
                        'ref': fixture_path + '#/scenarios/0/history/2/snapshot',
                    },
                ],
            },
        ],
    }
    return index, {fixture_path: doc}, fixture_path


def self_test() -> int:
    """Run synthetic in-memory and temp-dir negative controls."""
    index, docs, fixture_path = _synthetic_fixture()
    fake_source = {
        'path': support.INDEX_PATH,
        'sha256': 'a' * 64,
        'gitBlob': 'b' * 40,
    }

    baseline_report = support.build_report(index, docs)
    baseline_map = support.build_map(baseline_report, source_index=fake_source)
    baseline_md = support.render_human_map(baseline_map)
    baseline_problems = verify_record(
        baseline_map, baseline_md, baseline_report, fake_source)
    if baseline_problems:
        print('self-test FAIL: synthetic baseline failed: %r'
              % (baseline_problems,), file=sys.stderr)
        return 1

    controls = []

    # 1. I1: outstanding_exposure mutated on non-mutation step (reconcile).
    d1 = copy.deepcopy(docs)
    d1[fixture_path]['scenarios'][0]['history'][2]['snapshot']['credit'][
        'views'][0]['outstanding_exposure'] = 5000
    r1 = support.build_report(index, d1)
    controls.append((
        'I1 outstanding_exposure mutation outside draw/repay/close',
        any(f.invariant == support.INVARIANTS[0] for f in r1['findings']),
    ))

    # 2. I2: repaid_exposure decreases on reconcile.
    d2 = copy.deepcopy(docs)
    d2[fixture_path]['scenarios'][0]['history'][2]['snapshot']['credit'][
        'views'][0]['repaid_exposure'] = 1000
    r2 = support.build_report(index, d2)
    controls.append((
        'I2 repaid_exposure decrease',
        any(f.invariant == support.INVARIANTS[1] for f in r2['findings']),
    ))

    # 3. I3: refund observation mutates exposure inside encoded canonical_state.
    d3 = copy.deepcopy(docs)
    snap3 = d3[fixture_path]['scenarios'][0]['history'][1]['snapshot']['credit']
    decoded3 = json.loads(snap3['canonical_state'])
    decoded3['cases'][0]['outstanding_exposure'] = 5999
    snap3['canonical_state'] = json.dumps(decoded3)
    r3 = support.build_report(index, d3)
    controls.append((
        'I3 refund mutation inside decoded canonical_state',
        any(f.invariant == support.INVARIANTS[2]
            and '/canonical_state' in f.node_pointer
            for f in r3['findings']),
    ))

    # 4. I4: refund observation mutates frozen open_face / reserved_open.
    d4 = copy.deepcopy(docs)
    d4[fixture_path]['scenarios'][0]['history'][1]['snapshot']['credit'][
        'claim']['open_face'] = 90000
    r4 = support.build_report(index, d4)
    controls.append((
        'I4 frozen open_face mutation on refund observation',
        any(f.invariant == support.INVARIANTS[3] for f in r4['findings']),
    ))

    # 5. I5: missing advance_id becomes skipped_missing_identifier, never pass.
    d5 = copy.deepcopy(docs)
    snap5 = d5[fixture_path]['scenarios'][0]['history'][2]['snapshot']['credit']
    snap5['views'][0].pop('advance_id')
    decoded5 = json.loads(snap5['canonical_state'])
    decoded5['cases'][0].pop('advance_id')
    snap5['canonical_state'] = json.dumps(decoded5)
    r5 = support.build_report(index, d5)
    controls.append((
        'I5 missing advance_id skipped explicitly, never passed',
        r5['status_counts'][support.INVARIANTS[0]][
            'skipped_missing_identifier'] == 1,
    ))

    # 6. Unclassified step token becomes skipped_unclassified_step, never pass.
    i6 = copy.deepcopy(index)
    i6['packs'][0]['entries'][4]['operation'] = 'mystery_unclassified_op'
    r6 = support.build_report(i6, docs)
    controls.append((
        'unclassified step token skipped explicitly',
        r6['status_counts'][support.INVARIANTS[0]][
            'skipped_unclassified_step'] == 1,
    ))

    # 7. JSON record drift detected.
    drifted_map = copy.deepcopy(baseline_map)
    drifted_map['counts']['units_checked'] += 1
    p7 = verify_record(drifted_map, baseline_md, baseline_report, fake_source)
    controls.append((
        'committed JSON record drift',
        any(item.startswith('record drift:') for item in p7),
    ))

    # 8. Markdown mirror drift detected.
    p8 = verify_record(
        baseline_map, baseline_md.replace('packs=1', 'packs=99'),
        baseline_report, fake_source)
    controls.append((
        'committed Markdown mirror drift',
        any(item.startswith('markdown drift:') for item in p8),
    ))

    # 9. Malformed class B record missing owner detected.
    cb_map = copy.deepcopy(baseline_map)
    cb_map['classBObservations'] = [{
        'date': '2026-12-08',
        'pack_id': 'synthetic_provenance',
        'ref': fixture_path + '#/scenarios/0',
        'node_pointer': '/credit',
        'contract_clause': 'CREDIT_ADVANCE_F04.md §7.11',
        'owner': '',
        'detail': 'missing owner control',
    }]
    p9 = verify_record(cb_map, baseline_md, baseline_report, fake_source)
    controls.append((
        'malformed class B observation without owner',
        any(item.startswith('class B [0]:') for item in p9),
    ))

    # 10. A swapped cross-pack checkpoint pointer must be rejected.
    real_index = support.load_index(ROOT)
    swapped = copy.deepcopy(real_index)
    draw_pack = next(
        pack for pack in swapped['packs']
        if pack['id'] == 'capital_draw_restore_checkpoints')
    first, second = draw_pack['entries'][1], draw_pack['entries'][2]
    first['checkpoint_ref'], second['checkpoint_ref'] = (
        second['checkpoint_ref'], first['checkpoint_ref'])
    _, swapped_problems = support.build_cross_pack_links(swapped)
    controls.append((
        'swapped cross-pack checkpoint pointer',
        any('target_ref drift' in item for item in swapped_problems),
    ))

    # 11. A target pin that disagrees with the companion index must fail.
    mutated_table = [dict(link) for link in support.CROSS_PACK_LINKS]
    mutated_table[0]['target_sha256'] = '0' * 64
    _, pin_problems = support.build_cross_pack_links(
        real_index, link_table=mutated_table)
    controls.append((
        'cross-pack target pin mismatch',
        any('target pin mismatch' in item for item in pin_problems),
    ))

    # 12. An undocumented checkpoint_ref must fail.
    undocumented = copy.deepcopy(real_index)
    draw_pack = next(
        pack for pack in undocumented['packs']
        if pack['id'] == 'capital_draw_restore_checkpoints')
    draw_pack['entries'].append({
        'case_id': 'ghost-case',
        'input_ref': (support.DRAW_RESTORE_PATH + '#/cases/9'),
        'result_ref': (support.DRAW_RESTORE_PATH + '#/cases/9/expected_result'),
        'checkpoint_ref': (
            support.LATER_STATEMENT_PATH
            + '#/scenarios/0/setup_results/0/result/ok/settlement'),
    })
    _, undocumented_problems = support.build_cross_pack_links(undocumented)
    controls.append((
        'undocumented checkpoint_ref',
        any('undocumented checkpoint_ref' in item
            for item in undocumented_problems),
    ))

    # 13. A linked file whose bytes no longer match the pin must fail.
    stale_links = [dict(link) for link in support.CROSS_PACK_LINKS]
    stale_links[0]['target_sha256'] = '0' * 64
    file_pin_problems = support.validate_cross_pack_link_pins(
        stale_links, ROOT)
    controls.append((
        'cross-pack file pin mismatch',
        any('sha256 pin mismatch' in item for item in file_pin_problems),
    ))

    # 14. Linked coverage must reject a retained no-preceding checkpoint and a
    # missing unit resolution.
    linked_links = {
        link['source_pack']: link for link in support.CROSS_PACK_LINKS
    }
    fake_map = {
        'packs': [{
            'id': 'capital_draw_restore_checkpoints',
            'status_counts': {
                invariant: {'skipped_no_preceding_checkpoint': 1}
                for invariant in support.INVARIANTS
            },
        }],
        'cross_pack_links': [linked_links['capital_draw_restore_checkpoints']],
        'linked_unit_resolutions': [],
        'cross_pack_counts': {},
    }
    coverage_problems = support.validate_linked_coverage(
        fake_map, real_index)
    controls.append((
        'linked coverage retains no-preceding checkpoint and misses units',
        any('skipped_no_preceding_checkpoint' in item
            for item in coverage_problems)
        and any('has no link resolution' in item
                for item in coverage_problems),
    ))

    # 15. A retained link resolution without pointer/reasons must fail.
    empty_map = copy.deepcopy(fake_map)
    for counts in empty_map['packs'][0]['status_counts'].values():
        counts['skipped_no_preceding_checkpoint'] = 0
    empty_map['linked_unit_resolutions'] = [{
        'pack_id': 'capital_draw_restore_checkpoints',
        'ref': support.DRAW_RESTORE_PATH + '#/cases/1/expected_result',
        'resolution': 'retained_skip',
        'pointer': '',
        'retained_skip_reasons': [],
    }]
    empty_problems = support.validate_linked_coverage(empty_map, real_index)
    controls.append((
        'retained link resolution without pointer/reason',
        any('has no pointer' in item for item in empty_problems)
        and any('has no reason' in item for item in empty_problems),
    ))

    t2_index = {'packs': [pack for pack in real_index['packs']
                          if pack['id'] in (support.T2_PACK, 'capital_terminal_capacity')]}
    detached = support.load_documents(t2_index, ROOT)
    cases = detached[support.T2_PATH]['cases']
    cases[0]['snapshot_ref'] = cases[1]['snapshot_ref']
    _, problems = support.build_cross_pack_links(t2_index, documents=detached)
    controls.append(('crossed T2 snapshot_ref',
                     any('T2 snapshot_ref' in problem for problem in problems)))
    detached = support.load_documents(t2_index, ROOT)
    step = detached[support.TERMINAL_INPUT]['scenarios'][1]['steps'][9]
    step['arguments']['advance_id'] = 'adv-1'
    report = support.build_report(t2_index, detached)
    controls.append(('fabricated T2 repayment attribution',
                     any(f.pack_id == support.T2_PACK and 'operation subject' in f.detail
                         for f in report['findings'])))

    for label, ok in controls:
        if not ok:
            print('self-test FAIL: did not detect ' + label, file=sys.stderr)
            return 1
        print('self-test: detected ' + label)

    # Temp-directory round-trip via load_index / load_documents / build_report.
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        idx_file = tmp_root / support.INDEX_PATH
        idx_file.parent.mkdir(parents=True, exist_ok=True)
        idx_file.write_text(json.dumps(index), encoding='utf-8')
        fix_file = tmp_root / fixture_path
        fix_file.parent.mkdir(parents=True, exist_ok=True)
        fix_file.write_text(json.dumps(docs[fixture_path]), encoding='utf-8')
        loaded_idx = support.load_index(tmp_root)
        loaded_docs = support.load_documents(loaded_idx, tmp_root)
        tmp_report = support.build_report(
            loaded_idx, loaded_docs, root=tmp_root)
        if tmp_report['findings'] or tmp_report['counts']['units_checked'] <= 0:
            print('self-test FAIL: temporary directory round-trip failed',
                  file=sys.stderr)
            return 1

    print('self-test: pass (%d negative controls)' % len(controls))
    return 0


def main(argv: list) -> int:
    if argv not in ([], ['--self-test']):
        print('usage: check_capital_exposure_mutation_provenance.py '
              '[--self-test]', file=sys.stderr)
        return 2
    if argv == ['--self-test']:
        return self_test()

    try:
        index = support.load_index(ROOT)
        documents = support.load_documents(index, ROOT)
        report = support.build_report(index, documents, root=ROOT)
        record = json.loads(
            (ROOT / support.MAP_PATH).read_text(encoding='utf-8'))
        human_md = (ROOT / support.MAP_MD_PATH).read_text(encoding='utf-8')
        raw_index = (ROOT / support.INDEX_PATH).read_bytes()
    except (OSError, UnicodeError, ValueError) as error:
        print('capital exposure mutation provenance input error: %s' % error,
              file=sys.stderr)
        return 1

    expected_source = {
        'path': support.INDEX_PATH,
        'sha256': hashlib.sha256(raw_index).hexdigest(),
        'gitBlob': support.git_blob_sha(raw_index),
    }
    problems = verify_record(
        record, human_md, report, expected_source, check_pins_root=ROOT,
        index=index)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1

    counts = report['counts']
    print('capital exposure mutation provenance ok: '
          'packs=%d units_total=%d units_checked=%d units_skipped=%d '
          'findings=%d class_b=%d'
          % (counts['packs'], counts['units_total'], counts['units_checked'],
             counts['units_skipped'], counts['findings'], counts['class_b']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
