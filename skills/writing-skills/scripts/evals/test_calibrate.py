"""skills/writing-skills/scripts/evals/ tests for calibrate.py: the panel against hand verdicts, and the regression file."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

import calibrate
import cli
import suite
from graders import panel, sheets

CLI = '1.0.0 (Claude Code)'
NEW_CLI = '1.1.0 (Claude Code)'
DATE = '2026-01-02'
REGRESSION = Path(__file__).resolve().parents[4] / 'specs' / 'baseline' / 'regression.toml'


def _labels(count, case='K1', start=1):
    return [(f'{i:06x}', case) for i in range(start, start + count)]


def _setup(tmp_path, make_suite, count=20, flips=(), undecided=(), other=0):
    """Write a sheet folder (key and grades) and a panel folder; the panel flips the given positions."""
    s = suite.load(make_suite(tmp_path))
    sheet_dir = tmp_path / 'sheets' / 'round1-s1'
    sheet_dir.mkdir(parents=True)
    labels = _labels(count) + _labels(other, case='K2', start=0x100)
    key = {label: {'run': 'run1', 'case': case, 'arm': 'control', 'model': 'm', 'rep': 1} for label, case in labels}
    sheet_dir.with_name(sheet_dir.name + sheets.KEY_SUFFIX).write_text(json.dumps(key))
    rows = ['# reader: ann; saw before: no'] + [f'{label}\tPASS' for label, _ in labels]
    (sheet_dir / sheets.GRADES_FILE).write_text('\n'.join(rows) + '\n')
    verdicts = {}
    for position, (label, case) in enumerate(labels):
        if case != 'K1':
            continue
        machine = 'F' if position in flips else 'U' if position in undecided else 'P'
        verdicts[label] = {'votes': [machine] * 3, 'reasons': ['r'] * 3, 'panel': machine}
    panel_dir = tmp_path / 'panel' / 'out'
    panel_dir.mkdir(parents=True)
    (panel_dir / panel.VERDICTS_FILE).write_text(json.dumps(verdicts))
    return s, sheet_dir, panel_dir


def _run(s, sheet_dir, panel_dir, cli_version=CLI):
    return calibrate.calibrate(s, 'K1', sheet_dir, panel_dir, cli_version=cli_version, today=DATE)


def test_one_disagreement_in_20_meets(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, flips=(3,))
    record = _run(s, sheet_dir, panel_dir)
    assert record['n'] == 20 and record['agreements'] == 19 and record['meets'] is True
    assert record['disagreements'] == [{'label': '000004', 'hand': 'P', 'machine': 'F'}]
    on_disk = json.loads((s.dir / 'cases' / 'K1' / calibrate.CALIBRATION_FILE).read_text())
    assert on_disk == record
    assert record['grader'] == 'panel' and record['model'] == s.panel.model and record['votes'] == s.panel.votes
    assert record['rule_sha256'] == hashlib.sha256((s.dir / 'cases/K1/rule.txt').read_bytes()).hexdigest()
    assert record['cli_version'] == CLI and record['date'] == DATE


def test_two_disagreements_in_20_do_not_meet(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, flips=(3, 9))
    record = _run(s, sheet_dir, panel_dir)
    assert record['agreements'] == 18 and record['meets'] is False


def test_19_replies_do_not_meet(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, count=19)
    record = _run(s, sheet_dir, panel_dir)
    assert record['n'] == 19 and record['agreements'] == 19 and record['meets'] is False


def test_an_undecided_panel_majority_is_a_disagreement(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, undecided=(0, 1))
    record = _run(s, sheet_dir, panel_dir)
    assert record['agreements'] == 18 and record['meets'] is False
    assert {d['machine'] for d in record['disagreements']} == {'U'}


def test_disagreements_are_listed_in_label_order(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, flips=(9, 3))
    record = _run(s, sheet_dir, panel_dir)
    assert [d['label'] for d in record['disagreements']] == ['000004', '00000a']


def test_a_fail_hand_grade_agrees_with_a_panel_f(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, flips=(0, 1, 2))
    rows = (sheet_dir / sheets.GRADES_FILE).read_text().splitlines()
    fixed = [r.replace('PASS', 'FAIL') if i in (1, 2) else r for i, r in enumerate(rows)]
    (sheet_dir / sheets.GRADES_FILE).write_text('\n'.join(fixed) + '\n')
    record = _run(s, sheet_dir, panel_dir)
    assert record['agreements'] == 19 and [d['label'] for d in record['disagreements']] == ['000003']


def test_other_cases_on_the_sheet_are_ignored(tmp_path, make_suite):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, other=4)
    assert _run(s, sheet_dir, panel_dir)['n'] == 20


@pytest.mark.parametrize('drop', ['panel', 'hand'])
def test_an_unpaired_label_is_refused_and_nothing_is_written(tmp_path, make_suite, drop):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite)
    if drop == 'panel':
        path = panel_dir / panel.VERDICTS_FILE
        verdicts = json.loads(path.read_text())
        verdicts.pop('000005')
        path.write_text(json.dumps(verdicts))
    else:
        path = panel_dir / panel.VERDICTS_FILE
        verdicts = json.loads(path.read_text())
        verdicts['ffffff'] = {'votes': ['P'], 'reasons': ['r'], 'panel': 'P'}
        path.write_text(json.dumps(verdicts))
    with pytest.raises(calibrate.CalibrationError, match='000005|ffffff'):
        _run(s, sheet_dir, panel_dir)
    assert not (s.dir / 'cases' / 'K1' / calibrate.CALIBRATION_FILE).exists()


def _calibrated(tmp_path, make_suite, flips=(3,)):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, flips=flips)
    _run(s, sheet_dir, panel_dir)
    case_dir = s.dir / 'cases' / 'K1'
    return s, case_dir, (case_dir / 'rule.txt').read_text()


def test_model_or_rule_change_voids_and_cli_change_warns(tmp_path, make_suite):
    s, case_dir, rule = _calibrated(tmp_path, make_suite)
    assert calibrate.valid(case_dir, s.panel.model, rule, CLI) == (True, '')
    assert calibrate.valid(case_dir, 'other-model', rule, CLI) == (False, 'model changed')
    assert calibrate.valid(case_dir, s.panel.model, rule + 'x', CLI) == (False, 'rule changed')
    ok, warning = calibrate.valid(case_dir, s.panel.model, rule, NEW_CLI)
    assert ok is True and CLI in warning and NEW_CLI in warning


def test_valid_refuses_a_missing_file_and_a_miss_in_order(tmp_path, make_suite):
    s, case_dir, rule = _calibrated(tmp_path, make_suite, flips=(3, 9))
    assert calibrate.valid(case_dir, s.panel.model, rule, CLI) == (False, 'below threshold')
    assert calibrate.valid(case_dir, 'other', rule + 'x', CLI) == (False, 'model changed')
    assert calibrate.valid(case_dir, s.panel.model, rule + 'x', CLI) == (False, 'rule changed')
    (case_dir / calibrate.CALIBRATION_FILE).unlink()
    assert calibrate.valid(case_dir, s.panel.model, rule, CLI) == (False, 'no calibration.json')


def test_loader_refuses_panel_only_case_even_when_calibrated(tmp_path, make_suite):
    s, case_dir, _ = _calibrated(tmp_path, make_suite)
    suite_dir = make_suite(tmp_path / 'again', case_graders=['panel'])
    shutil.copy(case_dir / calibrate.CALIBRATION_FILE, suite_dir / 'cases' / 'K1' / calibrate.CALIBRATION_FILE)
    with pytest.raises(suite.SuiteError, match='needs the hand grader'):
        suite.load(suite_dir)


def test_regression_file_loads_empty():
    assert suite.load_regression(REGRESSION) == []


def test_regression_file_loads_entries(tmp_path):
    path = tmp_path / 'r.toml'
    path.write_text("[[case]]\nsuite = 'specs/baseline/x'\ncase = 'K1'\n\n[[case]]\nsuite = 'y'\ncase = 'K2'\n")
    assert suite.load_regression(path) == [(Path('specs/baseline/x'), 'K1'), (Path('y'), 'K2')]


@pytest.mark.parametrize('text, message', [
    ("[[case]]\nsuite = 'x'\ncase = 'K1'\nbar = 1\n", 'unknown key case.bar'),
    ("[[case]]\nsuite = 'x'\n", 'missing key case'),
    ("[[case]]\ncase = 'K1'\n", 'missing key suite'),
    ("extra = 1\n", 'unknown key extra'),
    ('not toml [', 'not valid TOML'),
])
def test_regression_loader_refuses(tmp_path, text, message):
    path = tmp_path / 'r.toml'
    path.write_text(text)
    with pytest.raises(suite.SuiteError, match=message):
        suite.load_regression(path)


def test_calibrate_command_prints_and_refuses(tmp_path, make_suite, monkeypatch, capsys):
    s, sheet_dir, panel_dir = _setup(tmp_path, make_suite, flips=(3, 9))
    monkeypatch.setattr(cli.runner, 'claude_version', lambda: CLI)
    argv = ['calibrate', str(s.dir), '--sheets', str(sheet_dir), '--case', 'K1', '--panel', str(panel_dir)]
    assert cli.main(argv) == 0
    assert 'n=20 agreements=18 meets=False' in capsys.readouterr().out
    assert json.loads((s.dir / 'cases' / 'K1' / calibrate.CALIBRATION_FILE).read_text())['cli_version'] == CLI
    path = panel_dir / panel.VERDICTS_FILE
    verdicts = json.loads(path.read_text())
    verdicts.pop('000005')
    path.write_text(json.dumps(verdicts))
    assert cli.main(argv) == 2
    assert capsys.readouterr().err.startswith('refused:')
