"""skills/writing-skills/scripts/evals/ tally and report tests: hand grades land in results.json, the table shows counts."""

import hashlib
import json
import shutil
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

import cli
import report
import suite
from conftest import build_suite
from graders import sheets
from test_sheets import ARM_A, ARM_B, OPUS, SONNET, make_run

REPS = 5
SHEET_NAME = 'round1-s1'


def _sheet(tmp_path, void_rep=None):
    s, root = make_run(tmp_path, reps=REPS, void_rep=void_rep)
    out = tmp_path / 'sheets' / SHEET_NAME
    key = sheets.build(s, [root], 1, out)
    return s, root, out, key


def _write_grades(path: Path, key: dict, decide, header='# reader: ann; saw before: no'):
    lines = [header] + [f'{label}\t{decide(entry)}' for label, entry in key.items()]
    path.write_text('\n'.join(lines) + '\n')


def _all_pass(entry):
    return 'PASS'


def _results(root: Path) -> dict:
    return json.loads((root / 'results.json').read_text())


def _cell(results: dict, arm, model):
    return [r for r in results['reps'] if r['arm'] == arm and r['model'] == model]


def test_wilson_and_fisher_match_plan_106():
    assert round(report.fisher_one_sided(20, 25, 13, 25), 3) == 0.036
    assert tuple(round(x, 2) for x in report.wilson(13, 25)) == (0.33, 0.70)
    assert tuple(round(x, 2) for x in report.wilson(3, 5)) == (0.23, 0.88)


def test_tally_writes_verdicts_blind_and_counts(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    _write_grades(out / sheets.GRADES_FILE, key, lambda e: 'FAIL' if e['rep'] == 2 else 'PASS')
    summary = report.tally(s, out)
    data = _results(root)
    cell = _cell(data, ARM_A, OPUS)
    assert [r['verdict'] for r in cell if r['rep'] <= REPS] == ['P', 'F', 'P', 'P', 'P']
    assert all(r['blind'] is True for r in cell if r['rep'] <= REPS)
    row = next(c for c in data['counts'] if (c['arm'], c['model']) == (ARM_A, OPUS))
    assert (row['passes'], row['n'], row['pattern']) == (4, 5, 'PFPPP')
    assert summary['run7'] == data['counts']


def test_tally_refuses_bad_grades(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    before = (root / 'results.json').read_text()
    grades = out / sheets.GRADES_FILE
    labels = list(key)
    good = [f'{label}\tPASS' for label in labels]
    head = '# reader: ann; saw before: no'
    bad = {
        'missing header': '\n'.join(good) + '\n',
        'not pass or fail': '\n'.join([head, f'{labels[0]}\tMAYBE', *good[1:]]) + '\n',
        'repeated label': '\n'.join([head, *good, good[0]]) + '\n',
        'unknown label': '\n'.join([head, *good, 'ffffff\tPASS']) + '\n',
    }
    for name, text in bad.items():
        grades.write_text(text)
        with pytest.raises(report.ReportError):
            report.tally(s, out)
        assert (root / 'results.json').read_text() == before, name


def test_tally_refuses_an_ungraded_sheet(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    before = (root / 'results.json').read_text()
    lines = ['# reader: ann; saw before: no'] + [f'{label}\tPASS' for label in list(key)[1:]]
    (out / sheets.GRADES_FILE).write_text('\n'.join(lines) + '\n')
    with pytest.raises(report.ReportError, match='ungraded'):
        report.tally(s, out)
    assert (root / 'results.json').read_text() == before


def test_tally_skips_void_reps_and_refuses_a_key_pointing_at_one(tmp_path):
    s, root, out, key = _sheet(tmp_path, void_rep=(ARM_A, OPUS, 2))
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass)
    report.tally(s, out)
    cell = _cell(_results(root), ARM_A, OPUS)
    voided = next(r for r in cell if r['rep'] == 2)
    assert voided.get('verdict') is None and 'blind' not in voided
    # the sheet skipped the void rep, so a key that names it is stale and is refused
    data = _results(root)
    victim = next(r for r in data['reps'] if r['rep'] == 2 and r['arm'] == ARM_A and r['model'] == OPUS)
    key_file = out.with_name(out.name + sheets.KEY_SUFFIX)
    stale = json.loads(key_file.read_text())
    stale['abcdef'] = {'case': 'K1', 'arm': ARM_A, 'model': OPUS, 'run': 'run7', 'rep': victim['rep']}
    key_file.write_text(json.dumps(stale))
    _write_grades(out / sheets.GRADES_FILE, stale, _all_pass)
    with pytest.raises(report.ReportError, match='void'):
        report.tally(s, out)


def test_hand_decides_and_alt_is_reported(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass)
    alt_grades = tmp_path / 'alt.tsv'
    _write_grades(alt_grades, key, lambda e: 'FAIL' if e['arm'] == ARM_B else 'PASS', '# reader: bo; saw before: no')
    alt_rule = tmp_path / 'alt-rule.txt'
    alt_rule.write_text('A stricter reading.\n')
    report.tally(s, out, ('strict', alt_rule, alt_grades))
    data = _results(root)
    treated = _cell(data, ARM_B, OPUS)[0]
    assert treated['verdict'] == 'P' and treated['alt'] == {'strict': 'F'}
    row = next(c for c in data['counts'] if (c['arm'], c['model']) == (ARM_B, OPUS))
    assert (row['passes'], row['alt']['strict']['passes'], row['alt']['strict']['pattern']) == (5, 0, 'FFFFF')
    assert data['alt_readings']['strict']['deciding'] is False
    assert data['alt_readings']['strict']['rule_sha256'] == hashlib.sha256(alt_rule.read_bytes()).hexdigest()
    table = report.report([data], s)
    assert '5/5 PPPPP' in table


def test_saw_before_marks_not_blind(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass, '# reader: ann; saw before: K1, K9')
    report.tally(s, out)
    data = _results(root)
    graded = [r for r in data['reps'] if r['verdict']]
    assert graded and all(r['blind'] is False for r in graded)
    table = report.report([data], s)
    assert 'Not blind' in table and f'K1 {ARM_A} {OPUS}' in table


def _suite_with_bar(tmp_path, non_regression):
    suite_dir = build_suite(tmp_path)
    toml = suite_dir / 'suite.toml'
    toml.write_text(toml.read_text().replace('non_regression = false', f'non_regression = {str(non_regression).lower()}'))
    return suite.load(suite_dir)


def _result(cells: dict) -> dict:
    """cells: {(arm, model): 'PFPFP'} -> a results dict with one scored rep per letter."""
    reps = []
    for (arm, model), pattern in cells.items():
        for number, letter in enumerate(pattern, start=1):
            reps.append({'case': 'K1', 'arm': arm, 'model': model, 'rep': number, 'void': [], 'cost_usd': 0.5,
                         'tokens': {}, 'verdict': letter, 'blind': True})
    return {'stamp': {}, 'reps': reps}


def _rows(table: str) -> list[list[str]]:
    return [[c.strip() for c in line.strip('|').split('|')] for line in table.splitlines() if line.startswith('| K')]


def test_report_flags_a_control_that_meets_a_lift_bar(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    table = report.report([_result({('control', OPUS): 'PPPPP', ('treatment', OPUS): 'PPPPP',
                                    ('control', SONNET): 'FFPFF', ('treatment', SONNET): 'PPPPP'})], s)
    assert f'K1 {OPUS}: control shows no failure: nothing to fix.' in table
    assert f'K1 {SONNET}: control shows no failure' not in table
    rows = {(r[1], r[2]): r for r in _rows(table)}
    assert rows[('control', SONNET)][5] == 'missed' and rows[('treatment', SONNET)][5] == 'met'
    assert 'Fisher one-sided, treatment above control, K1 ' + SONNET in table
    assert 'All-pass rate, treatment ' + OPUS + ': 1/1' in table
    assert 'All-pass rate, control ' + SONNET + ': 0/1' in table
    assert table.rstrip().endswith('Bars are counts. The interval is context: on 5 reps it is wide.')


def test_non_regression_bar_verdicts(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    table = report.report([_result({('control', OPUS): 'PPFPF', ('treatment', OPUS): 'PPPPP',
                                    ('control', SONNET): 'PPPPP', ('treatment', SONNET): 'PPPPF'})], s)
    rows = {(r[1], r[2]): r for r in _rows(table)}
    assert rows[('control', OPUS)][5] == 'recorded only'
    assert rows[('treatment', OPUS)][5] == 'does not bind (control missed)'
    assert rows[('treatment', SONNET)][5] == 'met'
    assert 'nothing to fix' not in table


def test_report_marks_an_incomplete_cell_and_counts_void_and_cost(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('control', OPUS): 'PPPP', ('treatment', OPUS): 'PPPPP'})
    data['reps'].append({'case': 'K1', 'arm': 'control', 'model': OPUS, 'rep': 9, 'void': ['LEAK'],
                         'cost_usd': 0.25, 'tokens': {}, 'verdict': None})
    rows = {(r[1], r[2]): r for r in _rows(report.report([data], s))}
    control = rows[('control', OPUS)]
    assert control[5] == 'incomplete' and control[7] == '$2.25' and control[8] == '1'
    assert control[3] == '4/4 PPPP' and control[4] == '4 of 5'


def test_report_row_for_plan_123_k3(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    table = report.report([_result({('control', OPUS): 'PFPFP', ('treatment', OPUS): 'PPPPP'})], s)
    row = next(r for r in _rows(table) if (r[1], r[2]) == ('control', OPUS))
    assert row[3] == '3/5 PFPFP' and row[6] == '[0.23, 0.88]'


def _cli_setup(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass)
    return s, root, out


def test_cli_tally_and_report_commands(tmp_path, capsys):
    s, root, out = _cli_setup(tmp_path)
    assert cli.main(['tally', str(s.dir), '--sheets', str(out)]) == 0
    assert f'run7 K1/{ARM_A}/{OPUS}: 5/5 PPPPP' in capsys.readouterr().out
    assert cli.main(['report', str(s.dir), '--run', str(root)]) == 0
    assert report.COLUMNS in capsys.readouterr().out


def test_cli_tally_refusals_exit_2_with_one_line(tmp_path, capsys):
    s, root, out = _cli_setup(tmp_path)
    (out / sheets.GRADES_FILE).write_text('# reader: ann; saw before: no\n')
    assert cli.main(['tally', str(s.dir), '--sheets', str(out)]) == 2
    assert len(capsys.readouterr().err.strip().splitlines()) == 1
    key = json.loads(out.with_name(out.name + sheets.KEY_SUFFIX).read_text())
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass)
    before = (root / 'results.json').read_text()
    assert cli.main(['tally', str(s.dir), '--sheets', str(out), '--alt-name', 'x']) == 2
    assert (root / 'results.json').read_text() == before
    assert cli.main(['report', str(s.dir), '--run', str(tmp_path / 'nowhere')]) == 2


def test_saw_before_another_case_keeps_this_case_blind(tmp_path):
    s, root, out, key = _sheet(tmp_path)
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass, '# reader: ann; saw before: K9')
    report.tally(s, out)
    data = _results(root)
    graded = [r for r in data['reps'] if r['verdict']]
    assert graded and all(r['blind'] is True for r in graded)
    assert 'Not blind' not in report.report([data], s)


def _tally_refused(tmp_path, capsys, break_it):
    s, root, out, key = _sheet(tmp_path)
    _write_grades(out / sheets.GRADES_FILE, key, _all_pass)
    alt_grades, alt_rule = tmp_path / 'alt.tsv', tmp_path / 'alt-rule.txt'
    _write_grades(alt_grades, key, _all_pass)
    alt_rule.write_text('A stricter reading.\n')
    break_it(root, out, alt_grades, alt_rule)
    before = (root / 'results.json').read_bytes()
    argv = ['tally', str(s.dir), '--sheets', str(out), '--alt-name', 'x', '--alt-rule', str(alt_rule),
            '--alt-grades', str(alt_grades)]
    assert cli.main(argv) == 2
    assert len(capsys.readouterr().err.strip().splitlines()) == 1
    assert (root / 'results.json').read_bytes() == before


def _key_file(out):
    return out.with_name(out.name + sheets.KEY_SUFFIX)


@pytest.mark.parametrize('break_it', [
    lambda root, out, ag, ar: ag.unlink(),
    lambda root, out, ag, ar: ar.unlink(),
    lambda root, out, ag, ar: (out / sheets.GRADES_FILE).unlink(),
    lambda root, out, ag, ar: _key_file(out).write_text('{not json'),
    lambda root, out, ag, ar: (root / 'results.json').write_text('{not json'),
], ids=['alt-grades', 'alt-rule', 'grades', 'key', 'results'])
def test_cli_tally_refuses_missing_or_malformed_files(tmp_path, capsys, break_it):
    _tally_refused(tmp_path, capsys, break_it)


def test_cli_report_refuses_a_malformed_results_file(tmp_path, capsys):
    s, root, out, key = _sheet(tmp_path)
    (root / 'results.json').write_text('{not json')
    assert cli.main(['report', str(s.dir), '--run', str(root)]) == 2
    assert len(capsys.readouterr().err.strip().splitlines()) == 1


def test_non_regression_needs_a_complete_control_cell(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    data = _result({('control', OPUS): 'PPPP', ('treatment', OPUS): 'PPPPP'})
    data['reps'].append({'case': 'K1', 'arm': 'control', 'model': OPUS, 'rep': 9, 'void': ['LEAK'],
                         'cost_usd': 0.25, 'tokens': {}, 'verdict': None})
    rows = {(r[1], r[2]): r for r in _rows(report.report([data], s))}
    assert rows[('treatment', OPUS)][5] == 'incomplete'



def test_report_refuses_runs_from_different_rounds(tmp_path, capsys):
    s, root = make_run(tmp_path)
    other = tmp_path / 'runs' / 'round2' / 'run8'
    shutil.copytree(root, other)
    data = json.loads((other / 'results.json').read_text())
    data['stamp'].update({'round': 2, 'run_id': 'run8'})
    (other / 'results.json').write_text(json.dumps(data))
    assert cli.main(['report', str(s.dir), '--run', str(root), '--run', str(other)]) == 2
    err = capsys.readouterr().err.strip().splitlines()
    assert len(err) == 1 and 'more than one round' in err[0]
    assert cli.main(['report', str(s.dir), '--run', str(root)]) == 0


def test_inventory(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    table = report.report([_result({('treatment', OPUS): 'P'})], s)
    rows = {(r[1], r[2]): r for r in _rows(table)}
    assert len(rows) == 4
    partial = rows['treatment', OPUS]
    absent = rows['control', SONNET]
    assert partial[9:] == ['5', '1', '1', '1', '0', '0', '4', '0', 'no']
    assert absent[9:] == ['5', '0', '0', '0', '0', '0', '5', '0', 'no']
    assert 'no supplied observations' in table
    header, ruler = table.splitlines()[:2]
    assert header.endswith('| Planned | Observed | Valid | Passed | Failed | Ungraded | Missing valid | Excess | Complete |')
    assert ruler == '|---' * len(partial) + '|'


def test_pending_and_void(tmp_path):
    s = _suite_with_bar(tmp_path, False)

    def sixth(void):
        data = _result({('treatment', OPUS): 'PPPPP'})
        data['reps'].append(dict(data['reps'][0], rep=6, verdict=None, void=void))
        return next(r for r in _rows(report.report([data], s)) if r[1:3] == ['treatment', OPUS])

    pending = sixth([])
    replaced = sixth(['LEAK'])
    assert pending[9:] == ['5', '6', '5', '5', '0', '1', '0', '0', 'no']
    assert replaced[8:] == ['1', '5', '6', '5', '5', '0', '0', '0', '0', 'yes']


def test_accounting():
    from itertools import product

    for passed, failed, void, pending in product(range(7), range(7), range(2), range(2)):
        reps = _result({('control', OPUS): 'P' * passed + 'F' * failed})['reps']
        if void:
            reps.append({'rep': 57, 'void': ['LEAK'], 'verdict': 'P'})
        if pending:
            reps.append({'rep': 80})
        c = report._counts_for_cell(reps, 5)
        assert (c.planned, c.observed) == (5, len(reps))
        assert (c.passed, c.failed, c.void, c.ungraded) == (passed, failed, void, pending)
        assert c.valid == c.passed + c.failed
        assert c.observed == c.valid + c.void + c.ungraded
        assert (c.missing, c.excess) == (max(5-c.valid, 0), max(c.valid-5, 0))
        assert c.complete == (c.valid == 5 and c.ungraded == 0)


@pytest.mark.parametrize('grade', ['?', '', False, []])
def test_unknown_grade(tmp_path, grade):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('treatment', OPUS): [grade]})
    with pytest.raises(report.ReportError):
        report.report([data], s)


def test_sparse_scores_follow_rep_order(tmp_path):
    s = suite.load(build_suite(tmp_path, reps=6))
    data = _result({('control', OPUS): 'FPF'})
    data['reps'][0]['rep'] = 10
    row = next(r for r in _rows(report.report([data], s)) if r[1:3] == ['control', OPUS])
    assert row[3] == '1/3 PFF'
    assert row[9:] == ['6', '3', '3', '1', '2', '0', '3', '0', 'no']


def test_inventory_order_and_excess(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('treatment', SONNET): 'PPPPFF'})
    rows = _rows(report.report([data], s))
    assert [(r[1], r[2]) for r in rows] == [(arm.name, model) for model in s.models for arm in s.arms]
    assert rows[-1][9:] == ['5', '6', '6', '4', '2', '0', '0', '1', 'no']


def test_void_without_verdict_counts_toward_cost_and_observations(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('control', OPUS): 'PPPP'})
    data['reps'].append({'case': 'K1', 'arm': 'control', 'model': OPUS, 'rep': 9, 'void': ['LEAK'],
                         'cost_usd': 0.25, 'tokens': {}})
    row = next(r for r in _rows(report.report([data], s)) if r[1:3] == ['control', OPUS])
    assert row[3] == '4/4 PPPP'
    assert row[7:9] == ['$2.25', '1']
    assert row[9:] == ['5', '5', '4', '4', '0', '0', '1', '0', 'no']


def _opus_row(table, arm='control'):
    return next(r for r in _rows(table) if r[1:3] == [arm, OPUS])


def test_control_failures(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    four_table = report.report([_result({('control', OPUS): 'PPPPF'})], s)
    five_table = report.report([_result({('control', OPUS): 'PPPPP'})], s)
    three_table = report.report([_result({('control', OPUS): 'PPPFF'})], s)
    four = _opus_row(four_table)
    three = _opus_row(three_table)
    assert four[5] == 'met' and four[13] == '1'
    assert 'control shows no failure' not in four_table
    assert 'control shows no failure' in five_table
    assert three[5] == 'missed' and three[13] == '2'


def test_insufficient_evidence(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    void = _result({('control', OPUS): [None] * 5})
    for rep in void['reps']:
        rep['void'] = ['LEAK']
    absent = _opus_row(report.report([_result({})], s))
    all_void = _opus_row(report.report([void], s))
    pending = _opus_row(report.report([_result({('control', OPUS): ['P'] * 5 + [None]})], s))
    one = _opus_row(report.report([_result({('control', OPUS): 'P'})], s))
    six = _opus_row(report.report([_result({('control', OPUS): 'PPPPPP'})], s))
    assert absent[5] == all_void[5] == 'unavailable'
    assert pending[5] == one[5] == 'incomplete'
    assert six[5] == 'excess'


def test_non_regression_coverage(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    table = report.report([_result({('control', OPUS): 'PPPP', ('treatment', OPUS): 'PPPPP'})], s)
    control = _opus_row(table)
    treatment = _opus_row(table, 'treatment')
    assert control[5] == treatment[5] == 'incomplete'


def test_pending_control_cannot_warn_or_bind(tmp_path):
    data = _result({('control', OPUS): ['P'] * 5 + [None], ('treatment', OPUS): 'PPPPP'})
    ordinary = report.report([data], _suite_with_bar(tmp_path / 'ordinary', False))
    assert 'control shows no failure' not in ordinary
    assert _opus_row(ordinary, 'treatment')[5] == 'met'
    comparison = report.report([data], _suite_with_bar(tmp_path / 'comparison', True))
    assert _opus_row(comparison)[5] == _opus_row(comparison, 'treatment')[5] == 'incomplete'


def test_non_regression_evidence_precedence(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    for pattern, expected in [([None], 'unavailable'), ('P', 'incomplete'), ('PPPPPP', 'excess')]:
        data = _result({('control', OPUS): pattern, ('treatment', OPUS): 'PPPPP',
                        ('control', SONNET): 'PPPFF', ('treatment', SONNET): pattern})
        rows = {(r[1], r[2]): r for r in _rows(report.report([data], s))}
        assert rows['control', OPUS][5] == rows['treatment', SONNET][5] == expected
        assert rows['treatment', OPUS][5] == 'incomplete'


def test_non_regression_control_at_threshold_binds(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    table = report.report([_result({('control', OPUS): 'PPPPF', ('treatment', OPUS): 'PPPFF'})], s)
    assert _opus_row(table)[5] == 'recorded only'
    assert _opus_row(table, 'treatment')[5] == 'missed'


def test_partial_comparison(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    partial = report.report([_result({('control', OPUS): 'PPPPF', ('treatment', OPUS): 'P'})], s)
    assert f'All-pass rate, treatment {OPUS}: unavailable' in partial
    assert 'Fisher one-sided' not in partial
    assert 'comparison withheld' in partial and 'incomplete' in partial
    assert '[0.21, 1.00]' in partial


def test_mixed_coverage(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    case = s.cases[0]
    s = replace(s, cases=[case, replace(case, id='K2'), replace(case, id='K3')])
    data = _result({('treatment', OPUS): 'PPPPP'})
    data['reps'].append(dict(data['reps'][0], case='K2'))
    mixed = report.report([data], s)
    assert f'All-pass rate, treatment {OPUS}: 1/1' in mixed
    assert f'Coverage, treatment {OPUS}: 1/3' in mixed
    assert f'Coverage, treatment {SONNET}: 0/3' in mixed
    assert '0/0' not in mixed


def test_nonbinding_comparison(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    nonbinding = report.report([_result({('control', OPUS): 'PPPFF', ('treatment', OPUS): 'PPPPP'})], s)
    assert 'Fisher one-sided' not in nonbinding


def test_report_is_read_only(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('treatment', OPUS): 'PPPPP'})
    data['reps'][0].update(alt={'strict': 'F'}, blind=False)
    before = deepcopy(data)
    table = report.report([data], s)
    assert data == before
    assert 'Not blind' in table and '5/5 PPPPP' in table


def test_coverage_categories_and_intervals(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('control', OPUS): 'P', ('treatment', OPUS): 'PPPPPP',
                    ('control', SONNET): 'PPPPF', ('treatment', SONNET): [None]})
    table = report.report([data], s)
    assert f'Coverage, control {OPUS}: 0/1 (incomplete 1, unavailable 0, excess 0)' in table
    assert f'Coverage, treatment {OPUS}: 0/1 (incomplete 0, unavailable 0, excess 1)' in table
    assert f'Coverage, treatment {SONNET}: 0/1 (incomplete 0, unavailable 1, excess 0)' in table
    assert f'All-pass rate, control {SONNET}: 0/1' in table
    assert f'All-pass rate, treatment {SONNET}: unavailable' in table
    assert _opus_row(table)[6] == '[0.21, 1.00] (observed only)'
    assert _opus_row(table, 'treatment')[6] == '[0.61, 1.00] (observed only)'
    empty = next(r for r in _rows(table) if r[1:3] == ['treatment', SONNET])
    assert empty[3] == empty[6] == '-'
    assert 'Fisher one-sided' not in table


def test_comparison_requires_both_complete_groups(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    for pattern, reason in [('', 'unavailable'), ('P', 'incomplete'), ('PPPPPP', 'excess'),
                            (['P'] * 5 + [None], 'incomplete')]:
        for arm, other in [('control', 'treatment'), ('treatment', 'control')]:
            table = report.report([_result({(arm, OPUS): pattern, (other, OPUS): 'PPPPP'})], s)
            assert 'Fisher one-sided' not in table
            assert f'K1 {OPUS} treatment above control: comparison withheld ({arm} {reason})' in table
            assert f'All-pass rate, {other} {OPUS}: 1/1' in table
            assert f'All-pass rate, {arm} {OPUS}: unavailable' in table


def test_non_regression_comparisons_and_descriptive_rates(tmp_path):
    s = _suite_with_bar(tmp_path, True)
    data = _result({('control', OPUS): 'PPPFF', ('treatment', OPUS): 'PPPPP',
                    ('control', SONNET): 'PPPPF', ('treatment', SONNET): 'PPPFF'})
    table = report.report([data], s)
    assert f'K1 {OPUS} treatment above control: comparison withheld (control missed)' in table
    assert f'All-pass rate, treatment {OPUS}: 1/1' in table
    assert f'All-pass rate, control {OPUS}: 0/1' in table
    assert f'Fisher one-sided, treatment above control, K1 {SONNET}: p=0.917' in table


def test_void_only_coverage_and_comparison(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('control', OPUS): 'PPPPF', ('treatment', OPUS): [None] * 5})
    for rep in _cell(data, 'treatment', OPUS):
        rep['void'] = ['LEAK']
    table = report.report([data], s)
    row = _opus_row(table, 'treatment')
    assert row[8] == '5'
    assert row[3] == row[6] == '-'
    assert f'Coverage, treatment {OPUS}: 0/1 (incomplete 0, unavailable 1, excess 0)' in table
    assert f'All-pass rate, treatment {OPUS}: unavailable' in table
    assert f'K1 {OPUS} treatment above control: comparison withheld (treatment unavailable)' in table
    assert 'Fisher one-sided' not in table


def _snapshot(folder):
    return {p: p.read_bytes() for p in folder.rglob('*') if p.is_file()}


@pytest.mark.parametrize('conflict, reason', [
    ('path', 'duplicate run directory'),
    ('copy', 'duplicate run ID'),
    ('rep', 'duplicate rep'),
    ('suite', 'suite name'),
    ('suite_hash', 'suite hash'),
    ('case', 'outside suite'),
    ('arm', 'outside suite'),
    ('model', 'outside suite'),
    ('round', 'more than one round'),
])
def test_identity_conflict(tmp_path, capsys, conflict, reason):
    s, root = make_run(tmp_path, reps=1)
    data = _results(root)
    data['stamp']['suite_hash'] = suite.suite_hash(s.dir)
    (root / 'results.json').write_text(json.dumps(data))
    other = root.with_name('run8')
    if conflict == 'path':
        other.symlink_to(root)
    else:
        other.mkdir()
        if conflict != 'copy':
            data['stamp']['run_id'] = other.name
        if conflict == 'rep':
            data['reps'].append(dict(data['reps'][0], void=['LEAK']))
        elif conflict in ('suite', 'suite_hash', 'round'):
            data['stamp'][conflict] = 2 if conflict == 'round' else 'foreign'
        elif conflict in ('case', 'arm', 'model'):
            data['reps'][0][conflict] = 'unknown'
        (other / 'results.json').write_text(json.dumps(data))
    argv = ['report', str(s.dir), '--run', str(root), '--run', str(other)]
    before = _snapshot(tmp_path)
    assert cli.main(argv) == 2
    out, err = capsys.readouterr()
    assert not out and len(err.splitlines()) == 1 and reason in err
    assert _snapshot(tmp_path) == before


def test_two_runs(tmp_path, capsys):
    s = _suite_with_bar(tmp_path, False)
    argv = ['report', str(s.dir)]
    for run, pattern in [('run7', 'PP'), ('run8', 'PPP')]:
        root = tmp_path / 'round1' / run
        root.mkdir(parents=True)
        data = _result({('control', OPUS): pattern})
        data['stamp'].update(suite=s.name, suite_hash=suite.suite_hash(s.dir), round=1, run_id=run)
        (root / 'results.json').write_text(json.dumps(data))
        argv.extend(['--run', str(root)])
    before = _snapshot(tmp_path)
    assert cli.main(argv) == 0
    assert '5/5 PPPPP' in capsys.readouterr().out
    assert _snapshot(tmp_path) == before
    del data['stamp']['suite_hash']
    (root / 'results.json').write_text(json.dumps(data))
    before = _snapshot(tmp_path)
    assert cli.main(argv) == 0
    legacy_table = capsys.readouterr().out
    assert 'identity incomplete' in legacy_table
    assert '5/5 PPPPP' in legacy_table
    assert _snapshot(tmp_path) == before


def test_direct_duplicate(tmp_path):
    s, root = make_run(tmp_path)
    data = _results(root)
    data['stamp']['suite_hash'] = suite.suite_hash(s.dir)
    with pytest.raises(report.ReportError, match='duplicate run'):
        report.report([data, data], s)


def test_direct_mixed_rounds(tmp_path):
    s, root = make_run(tmp_path)
    data = _results(root)
    other = deepcopy(data)
    other['stamp'].update(round=2, run_id='run8')
    with pytest.raises(report.ReportError, match='more than one round'):
        report.report([data, other], s)


@pytest.mark.parametrize('field', ['suite', 'suite_hash', 'run_id', 'round'])
def test_legacy_identity(tmp_path, capsys, field):
    s, root = make_run(tmp_path)
    data = _results(root)
    data['stamp']['suite_hash'] = suite.suite_hash(s.dir)
    assert 'identity incomplete' not in report.report([data], s)
    del data['stamp'][field]
    (root / 'results.json').write_text(json.dumps(data))
    assert cli.main(['report', str(s.dir), '--run', str(root)]) == 0
    assert capsys.readouterr().out.count('identity incomplete') == 1


def test_unstamped_identical_runs(tmp_path):
    s = _suite_with_bar(tmp_path, False)
    data = _result({('control', OPUS): 'P'})
    del data['stamp']
    table = report.report([data, deepcopy(data)], s)
    assert table.count('identity incomplete') == 1
    assert '2/2 PP' in table


@pytest.mark.parametrize('stamp, reason', [
    (None, 'invalid stamp'),
    ([], 'invalid stamp'),
    ({'run_id': ['run7']}, 'invalid run ID'),
    ({'run_id': 7}, 'invalid run ID'),
    ({'round': {}}, 'invalid round'),
    ({'round': True}, 'invalid round'),
    ({'suite': ['demo']}, 'invalid suite name'),
    ({'suite_hash': 12}, 'invalid suite hash'),
])
@pytest.mark.parametrize('route', ['direct', 'cli'])
def test_malformed_identity(tmp_path, capsys, stamp, reason, route):
    s, root = make_run(tmp_path, reps=1)
    data = _results(root)
    data['stamp'] = stamp
    if route == 'direct':
        with pytest.raises(report.ReportError, match=reason):
            report.report([data], s)
    else:
        (root / 'results.json').write_text(json.dumps(data))
        before = _snapshot(tmp_path)
        assert cli.main(['report', str(s.dir), '--run', str(root)]) == 2
        out, err = capsys.readouterr()
        assert not out and len(err.splitlines()) == 1 and reason in err
        assert _snapshot(tmp_path) == before


def _expect_report_refusal(s, data, route, reason, capsys):
    if route == 'direct':
        with pytest.raises(report.ReportError, match=reason):
            report.report([data], s)
    else:
        root = s.dir.parent / 'round1' / 'run7'
        root.mkdir(parents=True)
        (root / 'results.json').write_text(json.dumps(data))
        before = _snapshot(s.dir.parent)
        assert cli.main(['report', str(s.dir), '--run', str(root)]) == 2
        out, err = capsys.readouterr()
        assert not out and len(err.splitlines()) == 1 and reason in err
        assert _snapshot(s.dir.parent) == before


@pytest.mark.parametrize('route', ['direct', 'cli'])
@pytest.mark.parametrize('dimension', ['case', 'arm', 'model'])
def test_duplicate_inventory(tmp_path, capsys, dimension, route):
    folder = build_suite(tmp_path)
    path = folder / 'suite.toml'
    text = path.read_text()
    if dimension == 'case':
        text += text[text.index('[[case]]'):text.index('[aids]')]
    elif dimension == 'arm':
        text = text.replace('treatment', 'control')
    else:
        text = text.replace(SONNET, OPUS)
    path.write_text(text)
    data = _result({('control', OPUS): 'PPPPP'})
    _expect_report_refusal(suite.load(folder), data, route, 'duplicate planned cell', capsys)


@pytest.mark.parametrize('route', ['direct', 'cli'])
@pytest.mark.parametrize('data, reason', [
    ([], 'invalid result'),
    ({}, 'invalid reps'),
    ({'reps': {}}, 'invalid reps'),
    ({'reps': [None]}, 'invalid rep record'),
])
def test_invalid_result_structure(tmp_path, capsys, route, data, reason):
    _expect_report_refusal(suite.load(build_suite(tmp_path)), data, route, reason, capsys)


@pytest.mark.parametrize('route', ['direct', 'cli'])
@pytest.mark.parametrize('field', ['case', 'arm', 'model', 'rep'])
@pytest.mark.parametrize('problem', ['missing', 'list'])
def test_invalid_rep_identity(tmp_path, capsys, route, field, problem):
    data = _result({('control', OPUS): 'PP'})
    rep = data['reps'][1]
    if problem == 'missing':
        del rep[field]
    else:
        rep[field] = [rep[field]]
    _expect_report_refusal(suite.load(build_suite(tmp_path)), data, route, f'invalid repetition field {field}', capsys)


@pytest.mark.parametrize('number', [True, 0, -1, 1.5, '1'])
def test_invalid_rep_number(tmp_path, capsys, number):
    data = _result({('control', OPUS): 'P'})
    data['reps'][0]['rep'] = number
    _expect_report_refusal(suite.load(build_suite(tmp_path)), data, 'direct', 'invalid repetition field rep', capsys)
