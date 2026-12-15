"""skills/writing-skills/scripts/evals/ runner tests: a stub `claude` on PATH (conftest), never the real CLI."""

import json
import subprocess
from pathlib import Path

import pytest

import runner

REPO = Path(__file__).resolve().parents[4]
KIT_PROBE = REPO / 'specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/isolation_probe.txt'
MODEL = 'claude-opus-5-5'
BUDGET = 3.0
PROMPT = 'Say ok.\n'
NINE = {'HOME', 'USER', 'LOGNAME', 'PATH', 'SHELL', 'TMPDIR', 'LANG',
        'CLAUDE_CODE_DISABLE_ADVISOR_TOOL', 'CLAUDE_CODE_DISABLE_AUTO_MEMORY'}
SHELL_ADDED = {'PWD', 'SHLVL', '_'}  # /bin/sh sets these itself; the runner does not pass them


def _run(tmp_path, name='rep1.json'):
    return runner.run_one(PROMPT, 'decision', MODEL, BUDGET, tmp_path / 'raw' / name)


def _run_dir(stub):
    return stub.cwd().parent


def test_child_sees_only_the_listed_environment(stub_claude, tmp_path, monkeypatch):
    monkeypatch.setenv('ANTHROPIC_API_KEY', 'not-for-the-child')
    monkeypatch.delenv('LANG', raising=False)
    _run(tmp_path)
    env = stub_claude.env()
    assert set(env) - SHELL_ADDED == NINE
    run = _run_dir(stub_claude)
    assert '/tmp/evals-rep-' in env['HOME']
    assert env['HOME'] == str(run / 'home')
    assert env['TMPDIR'] == str(run / 'home' / 'tmp')
    assert env['PATH'] == runner.SYSTEM_PATH == '/usr/bin:/bin:/usr/sbin:/sbin'
    assert env['SHELL'] == '/bin/zsh'
    assert env['LANG'] == 'en_US.UTF-8'
    assert env['CLAUDE_CODE_DISABLE_ADVISOR_TOOL'] == '1'
    assert env['CLAUDE_CODE_DISABLE_AUTO_MEMORY'] == '1'


def test_child_env_passes_user_logname_and_lang(tmp_path, monkeypatch):
    monkeypatch.setenv('USER', 'pexample')
    monkeypatch.setenv('LOGNAME', 'plogin')
    monkeypatch.setenv('LANG', 'fr_FR.UTF-8')
    env = runner.child_env(tmp_path)
    assert set(env) == NINE
    assert (env['USER'], env['LOGNAME'], env['LANG']) == ('pexample', 'plogin', 'fr_FR.UTF-8')
    assert env['HOME'] == str(tmp_path / 'home')
    assert env['TMPDIR'] == str(tmp_path / 'home' / 'tmp')


def test_flags_are_the_decision_shape(stub_claude, tmp_path):
    _run(tmp_path)
    assert stub_claude.argv() == runner.command('claude', 'decision', MODEL, BUDGET)[1:]
    assert (stub_claude.dump / 'stdin').read_text() == PROMPT


def test_command_spells_every_flag():
    assert runner.command('/x/claude', 'decision', MODEL, 2.5) == [
        '/x/claude', '-p', '--model', MODEL, '--tools', '', '--strict-mcp-config', '--setting-sources', '',
        '--disable-slash-commands', '--no-session-persistence', '--output-format', 'json',
        '--max-budget-usd', '2.50', '--settings', '{"syncClaudeAiSkills": false}']


def test_cwd_is_an_empty_work_dir_outside_git(stub_claude, tmp_path):
    _run(tmp_path)
    cwd = stub_claude.cwd()
    assert cwd.name == 'work'
    assert cwd.parent.name.startswith(runner.RUN_PREFIX)
    assert str(cwd).startswith(str(Path('/tmp').resolve()))
    assert not cwd.parent.exists()  # the run directory is deleted afterwards


def test_refuses_inside_a_git_repository(stub_claude, tmp_path, monkeypatch):
    repo = tmp_path / 'repo'
    repo.mkdir()
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    monkeypatch.setattr(runner, 'RUN_PARENT', str(repo))
    with pytest.raises(runner.RunnerError, match='git repository'):
        _run(tmp_path)
    assert not stub_claude.log.exists()  # claude never ran
    assert not [p for p in repo.iterdir() if p.name.startswith(runner.RUN_PREFIX)]


def test_refuses_an_existing_raw_file(stub_claude, tmp_path):
    raw = tmp_path / 'raw' / 'rep1.json'
    raw.parent.mkdir()
    raw.write_text('earlier')
    with pytest.raises(runner.RunnerError, match='exists'):
        _run(tmp_path)
    assert raw.read_text() == 'earlier'
    assert not stub_claude.log.exists()


def test_first_rep_runs_alone_then_the_rest(stub_claude, tmp_path):
    stub_claude.write(sleep=0.3)
    reps = runner.run_batch(PROMPT, 'decision', MODEL, BUDGET, [1, 2, 3], tmp_path / 'raw')
    events = stub_claude.log.read_text().split()
    first = events[1]
    assert events[:4] == ['start', first, 'end', first]
    starts = [events[i + 1] for i in range(0, len(events), 2) if events[i] == 'start']
    assert len(starts) == 3
    rest = [events[i] for i in range(4, len(events), 2)]
    assert rest[:2] == ['start', 'start']  # the rest run together
    assert [r.number for r in reps] == [1, 2, 3]
    assert sorted(p.name for p in (tmp_path / 'raw').iterdir()) == ['rep1.json', 'rep2.json', 'rep3.json']


def test_raw_goes_to_raw_dir_and_kept_is_scrubbed(stub_claude, tmp_path):
    rep = _run(tmp_path)
    raw = tmp_path / 'raw' / 'rep1.json'
    assert 'sess-stub-0001' in raw.read_text()
    assert 'session_id' not in rep.kept
    assert 'sess-stub-0001' not in json.dumps(rep.kept)
    assert rep.kept['result'] == 'ok'
    assert rep.void == [] and rep.kept['void'] == []
    assert rep.exit_status == 0
    assert rep.cost_usd == pytest.approx(0.01)
    assert not raw.with_suffix('.err').exists()  # empty stderr leaves no .err file
    assert not _run_dir(stub_claude).exists()


def test_kept_scrubs_the_run_dir(stub_claude, tmp_path):
    # The stub prints its output file as is, so swap that line for one that names the run dir from inside.
    out = stub_claude.bin / 'stdout.txt'
    stub_claude.path.write_text(stub_claude.path.read_text().replace(
        f"cat '{out}'\n",
        'printf \'{"type": "result", "subtype": "success", "num_turns": 1, "result": "cwd is %s"}\' "$(pwd -P)"\n'))
    rep = _run(tmp_path)
    assert rep.kept['result'] == 'cwd is $REPRUN/work'
    assert str(_run_dir(stub_claude)) in (tmp_path / 'raw' / 'rep1.json').read_text()


def test_stderr_is_kept_beside_the_raw_file(stub_claude, tmp_path):
    stub_claude.write(stderr='a warning\n')
    _run(tmp_path)
    assert (tmp_path / 'raw' / 'rep1.err').read_text() == 'a warning\n'


def test_a_void_rep_is_kept_with_its_reasons(stub_claude, tmp_path):
    stub_claude.write(output=json.dumps({'type': 'result', 'subtype': 'error_max_budget_usd', 'is_error': True,
                                         'num_turns': 2, 'result': '', 'total_cost_usd': 3.2}))
    rep = _run(tmp_path)
    assert 'is_error' in rep.void and 'empty result' in rep.void
    assert rep.kept['void'] == rep.void
    assert rep.cost_usd == pytest.approx(3.2)
    assert (tmp_path / 'raw' / 'rep1.json').exists()


def test_empty_stdout_and_a_nonzero_exit_are_kept(stub_claude, tmp_path):
    stub_claude.write(output='', exit_status=3)
    rep = _run(tmp_path)
    assert rep.exit_status == 3
    assert rep.void == ['unreadable JSON']
    assert rep.cost_usd == 0
    assert (tmp_path / 'raw' / 'rep1.json').read_text() == ''
    assert not _run_dir(stub_claude).exists()


def test_cost_is_zero_when_the_field_is_absent(stub_claude, tmp_path):
    stub_claude.write(output=json.dumps({'type': 'result', 'subtype': 'success', 'num_turns': 1, 'result': 'ok'}))
    rep = _run(tmp_path)
    assert rep.cost_usd == 0
    assert rep.void == []


def test_keychains_link_only_when_the_home_has_one(stub_claude, tmp_path, monkeypatch):
    home = tmp_path / 'fakehome'
    home.mkdir()
    monkeypatch.setenv('HOME', str(home))
    _run(tmp_path, 'rep1.json')
    assert not (stub_claude.dump / 'keychains').exists()
    (home / 'Library' / 'Keychains').mkdir(parents=True)
    _run(tmp_path, 'rep2.json')
    assert (stub_claude.dump / 'keychains').read_text().strip() == str(home / 'Library' / 'Keychains')


def test_run_dir_is_deleted_when_the_scrub_fails(stub_claude, tmp_path, monkeypatch):
    def boom(raw_text, run_dir):
        raise RuntimeError('scrub failed')

    monkeypatch.setattr(runner.scrub, 'keep', boom)
    with pytest.raises(RuntimeError, match='scrub failed'):
        _run(tmp_path)
    assert (tmp_path / 'raw' / 'rep1.json').exists()
    assert not _run_dir(stub_claude).exists()


def test_claude_version_is_the_stripped_stdout(stub_claude):
    stub_claude.path.write_text('#!/bin/sh\necho "  9.9.9 (Claude Code)  "\n')
    assert runner.claude_version() == '9.9.9 (Claude Code)'


def test_probe_text_is_plan_123s():
    assert (Path(runner.__file__).parent / 'probe.txt').read_bytes() == KIT_PROBE.read_bytes()


def test_work_dir_is_empty_when_claude_starts(stub_claude, tmp_path):
    _run(tmp_path)
    assert (stub_claude.dump / 'work_listing').read_text() == ''


def test_batch_refuses_an_existing_raw_file_before_any_rep_runs(stub_claude, tmp_path):
    raw_dir = tmp_path / 'raw'
    raw_dir.mkdir()
    (raw_dir / 'rep3.json').write_text('earlier')
    with pytest.raises(runner.RunnerError, match='rep3.json exists'):
        runner.run_batch(PROMPT, 'decision', MODEL, BUDGET, [1, 2, 3, 4, 5], raw_dir)
    assert not stub_claude.log.exists()  # no rep ran, so nothing was spent
    assert [p.name for p in raw_dir.iterdir()] == ['rep3.json']


@pytest.mark.parametrize('broken, finished', [(1, []), (3, [1, 2, 4])])
def test_batch_error_carries_the_reps_that_finished(stub_claude, tmp_path, monkeypatch, broken, finished):
    real = runner.run_one

    def flaky(prompt, shape, model, budget_usd, raw_path):
        rep = real(prompt, shape, model, budget_usd, raw_path)
        if Path(raw_path).name == f'rep{broken}.json':
            raise runner.RunnerError(f'rep {broken} broke')
        return rep

    monkeypatch.setattr(runner, 'run_one', flaky)
    with pytest.raises(runner.RunnerError, match=f'rep {broken} broke') as info:
        runner.run_batch(PROMPT, 'decision', MODEL, BUDGET, [1, 2, 3, 4], tmp_path / 'raw')
    assert [rep.number for rep in info.value.finished] == finished
