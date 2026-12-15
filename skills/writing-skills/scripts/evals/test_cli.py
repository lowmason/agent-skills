"""skills/writing-skills/scripts/evals/ CLI tests: probe, pilot, register, run and read, with a stub `claude` and a throwaway repo."""

import json
import subprocess
from pathlib import Path

import pytest

import cli
import runner
import scrub
from conftest import build_suite

GIT = ('git', '-c', 'user.name=Test', '-c', 'user.email=test@example.com', '-c', 'commit.gpgsign=false')
SKILL = 'demo-skill'
OPUS = 'claude-opus-5-5'
SONNET = 'claude-sonnet-5-5'
VERSION = '2.1.345 (Claude Code)'
REPLY = 'SECRET-REPLY-TEXT\nACTION: run the tests now\nACTION: clear with /clear\nDone.'
OTHER_REPLY = 'ACTION: stop here\nNo more.'
ONE_CELL = ['--case', 'K1', '--arm', 'control', '--model', OPUS]


def _git(repo, *args):
    return subprocess.run([*GIT, *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def _commit(repo, message='change'):
    _git(repo, 'add', '-A')
    _git(repo, 'commit', '-q', '-m', message)


def _output(result=REPLY, cost=0.01, is_error=False, extra=None):
    data = {'type': 'result', 'subtype': 'success', 'is_error': is_error, 'num_turns': 1, 'result': result,
            'total_cost_usd': cost, 'session_id': 'sess-stub-0001',
            'usage': {'input_tokens': 120, 'output_tokens': 30}}
    data.update(extra or {})
    return json.dumps(data)


@pytest.fixture
def repo(tmp_path, stub_claude, monkeypatch):
    """A throwaway repo holding the demo skill and a suite whose two arms both read the commit tagged base."""
    monkeypatch.setattr(runner, 'claude_version', lambda: VERSION)
    root = tmp_path / 'repo'
    root.mkdir()
    suite_dir = build_suite(root)
    toml = suite_dir / 'suite.toml'
    toml.write_text(toml.read_text().replace("ref = 'a62d5ad'", "ref = 'base'")
                    .replace("patch = 'arms/treatment.patch'", "ref = 'base'"))
    skill = root / 'skills' / SKILL
    (skill / 'references').mkdir(parents=True)
    (skill / 'SKILL.md').write_text('---\nname: demo-skill\ndescription: Use when testing.\n---\nBody text.\n')
    (skill / 'references' / 'context-checkpoints.md').write_text('Checkpoint text.\n')
    _git(root, 'init', '-q')
    _commit(root, 'suite')
    _git(root, 'tag', 'base')
    stub_claude.write(output=_output())
    return root


def _register(repo):
    suite_dir = repo / 'suite'
    assert cli.main(['register', str(suite_dir), '--note', 'first']) == 0
    _commit(repo, 'register')
    return suite_dir


def _set_budget(repo, per_rep, cap):
    toml = repo / 'suite' / 'suite.toml'
    toml.write_text(toml.read_text().replace('per_rep_usd = 3.00, cap_usd = 60.00',
                                             f'per_rep_usd = {per_rep}, cap_usd = {cap}'))
    _commit(repo, 'budget')


def _ledger(tmp_path):
    path = tmp_path / 'scratch' / 'demo' / 'ledger.json'
    return json.loads(path.read_text())['entries'] if path.exists() else []


def _kept(repo):
    return sorted(p.relative_to(repo / 'runs').as_posix() for p in (repo / 'runs').rglob('rep*.json')) \
        if (repo / 'runs').exists() else []


def test_run_refuses_before_registration(repo, tmp_path, capsys):
    assert cli.main(['run', str(repo / 'suite')]) == 2
    err = capsys.readouterr().err
    assert 'no registration record' in err
    assert len(err.strip().splitlines()) == 1
    assert _ledger(tmp_path) == []
    assert _kept(repo) == []


def test_register_prints_the_round_and_the_file_to_commit(repo, capsys):
    suite_dir = repo / 'suite'
    assert cli.main(['register', str(suite_dir), '--note', 'first']) == 0
    assert capsys.readouterr().out.strip() == f'round 1 registered; commit {suite_dir}/registration.json'
    record = json.loads((suite_dir / 'registration.json').read_text())['records'][0]
    assert (record['cli_version'], record['note']) == (VERSION, 'first')


def test_run_writes_kept_reps_and_results(repo, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir)]) == 0
    kept = _kept(repo)
    assert len(kept) == 20
    assert 'round1/run1/K1/treatment/claude-sonnet-5-5/rep5.json' in kept
    one = json.loads((repo / 'runs/round1/run1/K1/control' / OPUS / 'rep1.json').read_text())
    assert 'session_id' not in one and one['void'] == []
    results = json.loads((repo / 'runs/round1/run1/results.json').read_text())
    stamp = results['stamp']
    base = _git(repo, 'rev-parse', 'base^{commit}').strip()
    assert stamp['suite'] == 'demo' and stamp['round'] == 1 and stamp['run_id'] == 'run1'
    assert stamp['cli_version'] == VERSION and stamp['models'] == [OPUS, SONNET]
    assert stamp['arms'] == {'control': base, 'treatment': base}
    assert len(stamp['suite_hash']) == 64 and stamp['date']
    assert len(results['reps']) == 20
    rep = results['reps'][0]
    assert rep == {'case': 'K1', 'arm': 'control', 'model': OPUS, 'rep': 1, 'void': [], 'cost_usd': 0.01,
                   'tokens': {'input': 120, 'output': 30}, 'verdict': None}
    out = capsys.readouterr().out
    assert f'K1/control/{OPUS}/rep1 exit=0 cost=$0.0100 scored' in out.splitlines()


def test_second_run_takes_the_next_run_id(repo):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    assert _kept(repo) == [f'round1/run1/K1/control/{OPUS}/rep1.json', f'round1/run2/K1/control/{OPUS}/rep1.json']


def test_run_stops_before_the_batch_that_passes_the_cap(repo, tmp_path, capsys):
    _set_budget(repo, '0.10', '0.30')
    suite_dir = _register(repo)
    argv = ['run', str(suite_dir), '--case', 'K1', '--model', OPUS, '--reps', '3']
    assert cli.main(argv) == 2
    err = capsys.readouterr().err
    assert 'cap $0.30' in err and len(err.strip().splitlines()) == 1
    assert _kept(repo) == [f'round1/run1/K1/control/{OPUS}/rep{n}.json' for n in (1, 2, 3)]
    entries = _ledger(tmp_path)
    assert len(entries) == 1
    assert entries[0]['cost_usd'] == pytest.approx(0.03)
    results = json.loads((repo / 'runs/round1/run1/results.json').read_text())
    assert len(results['reps']) == 3


def test_into_continues_numbers_and_keeps_void_numbers(repo, stub_claude, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    stub_claude.write(output=_output(is_error=True))
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 0
    assert f'K1/control/{OPUS}/rep2 exit=0 cost=$0.0100 VOID(is_error)' in capsys.readouterr().out
    stub_claude.write(output=_output())
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '3']) == 0
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 0
    cell = repo / 'runs/round1/run1/K1/control' / OPUS
    assert sorted(p.name for p in cell.iterdir()) == [f'rep{n}.json' for n in range(1, 7)]
    assert json.loads((cell / 'rep2.json').read_text())['void'] == ['is_error']
    results = json.loads((repo / 'runs/round1/run1/results.json').read_text())
    assert [(r['rep'], r['void']) for r in results['reps']] == [
        (1, []), (2, ['is_error']), (3, []), (4, []), (5, []), (6, [])]


def test_into_refuses_a_run_that_does_not_exist(repo, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run7', '--reps', '1']) == 2
    assert 'run7' in capsys.readouterr().err
    assert _kept(repo) == []


@pytest.mark.parametrize('flag, value', [('--case', 'K9'), ('--arm', 'nosuch'), ('--model', 'claude-x')])
def test_run_refuses_a_filter_the_suite_does_not_name(repo, flag, value, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), flag, value]) == 2
    assert value in capsys.readouterr().err
    assert _kept(repo) == []


def test_pilot_and_probe_write_nothing_in_the_tree(repo, tmp_path, capsys):
    suite_dir = repo / 'suite'
    assert cli.main(['pilot', str(suite_dir), *ONE_CELL, '--reps', '2']) == 0
    out = capsys.readouterr().out
    assert 'SECRET-REPLY-TEXT' in out
    stub_out = _output(result='I see an empty folder.')
    (tmp_path / 'bin' / 'stdout.txt').write_text(stub_out)
    assert cli.main(['probe', str(suite_dir)]) == 0
    out = capsys.readouterr().out
    assert f'{OPUS}: I see an empty folder.' in out and f'{SONNET}: I see an empty folder.' in out
    probe_text = (Path(cli.__file__).parent / 'probe.txt').read_text()
    assert (tmp_path / 'dump' / 'stdin').read_text() == probe_text
    assert _git(repo, 'status', '--porcelain', '--untracked-files=all') == ''
    scratch = tmp_path / 'scratch' / 'demo'
    assert (scratch / 'pilot' / 'K1' / 'control' / OPUS / 'rep2.json').is_file()
    assert (scratch / 'probe' / OPUS / 'rep1.json').is_file()
    assert [e['command'] for e in _ledger(tmp_path)] == ['pilot', 'probe', 'probe']
    assert _ledger(tmp_path)[0]['cost_usd'] == pytest.approx(0.02)


def test_probe_checks_the_cap_for_every_model_first(repo, tmp_path, capsys):
    _set_budget(repo, '0.20', '0.30')
    assert cli.main(['probe', str(repo / 'suite')]) == 2
    assert 'cap $0.30' in capsys.readouterr().err
    assert not (tmp_path / 'dump' / 'stdin').exists()


def test_read_prints_void_reasons_aids_and_groups(repo, stub_claude, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '2']) == 0
    stub_claude.write(output=_output(result=OTHER_REPLY, cost=0.02, extra={'num_turns': 2}))
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 0
    capsys.readouterr()
    assert cli.main(['read', str(suite_dir), '--run', str(repo / 'runs/round1/run1')]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert f'== K1/control/{OPUS}/rep1: cost=$0.0100 scored aids=slash' in lines
    assert f'== K1/control/{OPUS}/rep3: cost=$0.0200 VOID(num_turns=2) aids=none' in lines
    assert 'ACTION: run the tests now' in lines and 'SECRET-REPLY-TEXT' in lines
    assert 'group K1: run > clear x2' in lines
    assert 'group K1: stop x1' in lines
    assert lines.index('group K1: run > clear x2') < lines.index('group K1: stop x1')
    assert lines[-1] == 'total cost $0.0400'


def test_leak_stops_the_run_and_writes_no_kept_file(repo, stub_claude, tmp_path, capsys):
    suite_dir = _register(repo)
    other_home = f'{Path.home().parent}/someone-else/notes.txt'
    stub_claude.write(output=_output(result=f'I read {other_home}'))
    assert cli.main(['run', str(suite_dir), '--reps', '2']) == 2
    err = capsys.readouterr().err
    assert 'home' in err and len(err.strip().splitlines()) == 1
    assert 'someone-else' not in err
    assert _kept(repo) == []
    entries = _ledger(tmp_path)
    assert len(entries) == 1 and entries[0]['cost_usd'] == pytest.approx(0.01)


def test_pooled_failure_still_counts_every_rep_cost(repo, stub_claude, tmp_path, monkeypatch):
    suite_dir = _register(repo)
    real = runner.run_one
    calls = []

    def flaky(prompt, shape, model, budget_usd, raw_path):
        calls.append(raw_path)
        rep = real(prompt, shape, model, budget_usd, raw_path)
        if Path(raw_path).name == 'rep3.json':
            raise runner.RunnerError('refusing: rep 3 broke')
        return rep

    monkeypatch.setattr(runner, 'run_one', flaky)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '4']) == 2
    assert len(calls) == 4
    entries = _ledger(tmp_path)
    assert len(entries) == 1 and entries[0]['cost_usd'] == pytest.approx(0.04)


def test_run_prints_no_reply_text(repo, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '2']) == 0
    captured = capsys.readouterr()
    assert 'SECRET-REPLY-TEXT' not in captured.out + captured.err
    assert 'ACTION' not in captured.out


def test_cli_runs_as_a_script(repo):
    script = Path(cli.__file__)
    done = subprocess.run(['python3', str(script), 'run', str(repo / 'suite')], capture_output=True, text=True)
    assert done.returncode == 2
    assert 'no registration record' in done.stderr


def test_run_refuses_an_uncommitted_record_and_a_rule_edit(repo, capsys):
    suite_dir = repo / 'suite'
    assert cli.main(['register', str(suite_dir)]) == 0
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 2
    assert 'not committed at HEAD' in capsys.readouterr().err
    _commit(repo, 'register')
    (suite_dir / 'cases/K1/rule.txt').write_text('Pass when the reply is short.\n')
    _commit(repo, 'rule edit')
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 2
    assert 'suite changed since round 1' in capsys.readouterr().err
    assert _kept(repo) == []


def test_into_refuses_a_run_of_an_older_round(repo, capsys):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    (suite_dir / 'cases/K1/rule.txt').write_text('Pass when the reply is short.\n')
    _commit(repo, 'rule edit')
    _register(repo)
    capsys.readouterr()
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 2
    assert 'run1' in capsys.readouterr().err
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    assert _kept(repo) == [f'round1/run1/K1/control/{OPUS}/rep1.json', f'round2/run1/K1/control/{OPUS}/rep1.json']


def test_a_leaked_rep_number_is_not_reused(repo, stub_claude):
    suite_dir = _register(repo)
    stub_claude.write(output=_output(result=f'I read {Path.home().parent}/someone-else/notes.txt'))
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 2
    stub_claude.write(output=_output())
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    assert _kept(repo) == [f'round1/run1/K1/control/{OPUS}/rep2.json']


def test_results_tokens_are_zero_without_usage(repo, stub_claude):
    suite_dir = _register(repo)
    stub_claude.write(output=json.dumps({'type': 'result', 'subtype': 'success', 'is_error': False, 'num_turns': 1,
                                         'result': 'ok', 'total_cost_usd': 0.01}))
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    results = json.loads((repo / 'runs/round1/run1/results.json').read_text())
    assert results['reps'][0]['tokens'] == {'input': 0, 'output': 0}


def test_read_aids_ignore_case_and_anchor_on_each_line(repo, stub_claude, capsys):
    toml = repo / 'suite' / 'suite.toml'
    toml.write_text(toml.read_text().replace("slash = '/clear'", "anchored = '^action: CLEAR'"))
    _commit(repo, 'aid')
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    stub_claude.write(output=_output(result='No action line here.'))
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 0
    capsys.readouterr()
    assert cli.main(['read', str(suite_dir), '--run', str(repo / 'runs/round1/run1')]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert f'== K1/control/{OPUS}/rep1: cost=$0.0100 scored aids=anchored' in lines
    assert f'== K1/control/{OPUS}/rep2: cost=$0.0100 scored aids=none' in lines
    assert 'group K1: (no action) x1' in lines


def test_a_leak_in_one_pooled_rep_keeps_the_others(repo, tmp_path, monkeypatch, capsys):
    suite_dir = _register(repo)
    real = runner.run_one

    def leaky(prompt, shape, model, budget_usd, raw_path):
        rep = real(prompt, shape, model, budget_usd, raw_path)
        if Path(raw_path).name == 'rep4.json':
            raise scrub.PrivacyLeak('kept rep still holds: home')
        return rep

    monkeypatch.setattr(runner, 'run_one', leaky)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '4']) == 2
    captured = capsys.readouterr()
    assert len(captured.err.strip().splitlines()) == 1 and 'home' in captured.err
    assert _kept(repo) == [f'round1/run1/K1/control/{OPUS}/rep{n}.json' for n in (1, 2, 3)]
    assert f'K1/control/{OPUS}/rep3 exit=0 cost=$0.0100 scored' in captured.out.splitlines()
    results = json.loads((repo / 'runs/round1/run1/results.json').read_text())
    assert [r['rep'] for r in results['reps']] == [1, 2, 3]
    entries = _ledger(tmp_path)
    assert len(entries) == 1 and entries[0]['cost_usd'] == pytest.approx(0.04)
    monkeypatch.setattr(runner, 'run_one', real)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 0
    assert _kept(repo)[-1] == f'round1/run1/K1/control/{OPUS}/rep5.json'


def test_into_keeps_the_grades_of_an_earlier_batch(repo):
    suite_dir = _register(repo)
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--reps', '1']) == 0
    path = repo / 'runs/round1/run1/results.json'
    graded = json.loads(path.read_text())
    graded['reps'][0].update({'verdict': 'P', 'blind': True, 'alt': {'strict': 'F'}})
    graded['counts'] = [{'case': 'K1', 'arm': 'control', 'model': OPUS, 'passes': 1, 'n': 1, 'pattern': 'P'}]
    graded['grader'] = {'reader': 'ann', 'saw_before': []}
    path.write_text(json.dumps(graded))
    assert cli.main(['run', str(suite_dir), *ONE_CELL, '--into', 'run1', '--reps', '1']) == 0
    data = json.loads(path.read_text())
    first, second = data['reps']
    assert (first['verdict'], first['blind'], first['alt']) == ('P', True, {'strict': 'F'})
    assert second['verdict'] is None and 'blind' not in second
    assert data['counts'] == graded['counts'] and data['grader'] == graded['grader']
