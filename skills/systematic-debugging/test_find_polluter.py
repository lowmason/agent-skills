"""Tests for find-polluter.sh — run from this directory.

cd skills/systematic-debugging && uv run --with pytest python -m pytest -q

The script is bash, so each test drives it as a subprocess in a throwaway git
project and asserts on the exit code, stdout, and the files a stub test runner
was handed. Most cases use that stub. Others invoke pytest directly. The stub logs every file it is given and
creates the pollution marker only for the file a test names as the polluter.
Every test runs under each distinct bash found, because /bin/bash is 3.2 on
macOS while the shebang's `env bash` may resolve to a newer one.
"""

import os
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent / 'find-polluter.sh'
MARKER = 'SENTINEL_136.marker'
BASHES = sorted(
    {os.path.realpath(b) for b in ('/bin/bash', shutil.which('bash')) if b and os.path.exists(b)}
)

# Sanitised so `git init` doesn't inherit the user's global/system git config
# (init.templateDir and the like).
GIT_ENV = {**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_NOSYSTEM': '1'}


@pytest.fixture
def project(tmp_path):
    """A throwaway git project: a top-level and a nested TypeScript test, and
    a pytest file at the top level and one a directory down."""
    root = tmp_path / 'project'
    (root / 'src' / 'sub').mkdir(parents=True)
    (root / 'tests').mkdir()
    (root / 'src' / 'top.test.ts').write_text("test('top')\n")
    (root / 'src' / 'sub' / 'b.test.ts').write_text("test('nested')\n")
    (root / 'test_root.py').write_text('def test_root():\n    pass\n')
    (root / 'tests' / 'test_a.py').write_text('def test_a():\n    pass\n')
    subprocess.run(['git', 'init', '-q', str(root)], check=True, env=GIT_ENV)
    return root


def make_runner(tmp_path, polluter=None):
    """Write a TEST_CMD stub outside the project. It appends each file it is
    handed to a log and, for the polluter, creates the marker in the working
    directory, as a polluting test would."""
    log = tmp_path / 'ran.log'
    runner = tmp_path / 'bin' / 'fake-test-runner'
    runner.parent.mkdir(exist_ok=True)
    lines = ['#!/bin/sh', f'printf "%s\\n" "$1" >> {shlex.quote(str(log))}']
    if polluter:
        lines.append(f'case "$1" in */{polluter}) touch {MARKER} ;; esac')
    runner.write_text('\n'.join(lines) + '\n')
    runner.chmod(0o755)
    return runner, log


def find_polluter(bash, project, pattern, runner):
    result = subprocess.run(
        [bash, str(SCRIPT), MARKER, pattern],
        cwd=project,
        capture_output=True,
        text=True,
        env=runner_env(project, runner),
    )

    assert_private(result, pattern)
    if runner != 'pytest':
        assert_private(result, str(runner))
    return result


def runner_env(project, runner):
    return {
        'HOME': str(project.parent),
        'PATH': os.environ['PATH'],
        'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
        'TEST_CMD': str(runner),
    }


def assert_private(result, *names):
    for name in ('SENTINEL_136', *names):
        assert name not in result.stdout + result.stderr


def ran(log):
    """The files the stub runner was handed in order; none if it never ran."""
    return log.read_text().splitlines() if log.exists() else []


@pytest.mark.parametrize('bash', BASHES)
@pytest.mark.parametrize('pattern', ['src/**/*.test.ts', './src/**/*.test.ts'])
def test_globstar_pattern_runs_top_level_and_nested_tests(bash, project, tmp_path, pattern):
    """The header's own example. find prints ./-prefixed paths, and its -path
    cannot match '**/' against zero directories, so before the fix the bare
    form matched nothing and the ./ form skipped src/top.test.ts. The count
    line is printed from a variable; the runner's log proves each file ran."""
    runner, log = make_runner(tmp_path)
    result = find_polluter(bash, project, pattern, runner)
    assert 'Found 2 test files' in result.stdout
    assert ran(log) == ['./src/sub/b.test.ts', './src/top.test.ts']
    assert result.returncode == 0


@pytest.mark.parametrize('bash', BASHES)
def test_documented_pytest_pattern_still_matches(bash, project, tmp_path):
    """root-cause-tracing.md's '*/test_*.py' worked before the fix, top-level
    files included: its leading '*' takes the '.' of ./test_root.py. That is
    why the bug hid on a pytest stack, and why the ./ prefix alone, which
    makes '*/' mean "at least one directory", would drop top-level tests."""
    runner, log = make_runner(tmp_path)
    result = find_polluter(bash, project, '*/test_*.py', runner)
    assert 'Found 2 test files' in result.stdout
    assert ran(log) == ['./test_root.py', './tests/test_a.py']
    assert result.returncode == 0


@pytest.mark.parametrize('bash', BASHES)
def test_unmatched_pattern_says_nothing_ran_instead_of_all_clear(bash, project, tmp_path):
    """An empty find result counted as one line: "Found 1 test files", no
    test run, then "No polluter found - all tests clean!" and exit 0, a
    false all-clear on any typo. Upstream's fix reports "Found 0" and still
    leaves through that clean line; this port says no test ran and exits 2."""
    runner, log = make_runner(tmp_path)
    result = find_polluter(bash, project, 'nomatch/**/*.test.ts', runner)
    assert 'Found 0 test files' in result.stdout
    assert 'No test files match' in result.stdout
    assert 'No polluter found' not in result.stdout
    assert 'all tests clean' not in result.stdout
    assert ran(log) == []
    assert result.returncode == 2


@pytest.mark.parametrize('bash', BASHES)
def test_names_the_polluter_after_running_clean_tests_first(bash, project, tmp_path):
    """The sequential search, over the corrected list: b.test.ts sorts first
    and runs clean, then top.test.ts, a top-level file the old pattern
    handling never reached, creates the marker."""
    runner, log = make_runner(tmp_path, polluter='top.test.ts')
    result = find_polluter(bash, project, 'src/**/*.test.ts', runner)
    assert 'FOUND POLLUTER: test #2' in result.stdout
    assert_private(result, 'top.test.ts', 'b.test.ts')
    assert (project / MARKER).exists()
    assert ran(log) == ['./src/sub/b.test.ts', './src/top.test.ts']
    assert result.returncode == 1


@pytest.mark.parametrize('bash', BASHES)
def test_pollution_that_exists_before_the_first_test_is_not_an_all_clear(bash, project, tmp_path):
    """A '.git' check run from a repository root, the documented example until
    2026-10-19, hits this: the marker is there before any test runs. Before the fix every test was
    skipped with a warning and the run ended on "No polluter found - all
    tests clean!" with exit 0, the same all-clear a typo'd pattern once got.
    No test can be blamed for a marker it did not create, so the script
    stops before running any test, says why, and exits 3."""
    (project / MARKER).write_text('left over\n')
    runner, log = make_runner(tmp_path)
    result = find_polluter(bash, project, 'src/**/*.test.ts', runner)
    assert 'already exists' in result.stdout
    assert 'No polluter found' not in result.stdout
    assert 'all tests clean' not in result.stdout
    assert ran(log) == []
    assert (project / MARKER).read_text() == 'left over\n'
    assert result.returncode == 3
    # The marker may belong there (a repository's own .git at its root), so the
    # message must not tell the reader to delete it outright.
    assert 'Remove it and run again' not in result.stdout
    assert 'before you remove it' in result.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_runner_that_cannot_start_is_not_an_all_clear(bash, project, tmp_path):
    proc = find_polluter(bash, project, '*/test_*.py', tmp_path / 'no-such-runner')
    assert proc.returncode == 2
    assert 'No polluter found' not in proc.stdout
    assert 'could not start' in proc.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_test_path_with_a_space_runs_as_one_file(bash, project, tmp_path):
    spaced = project / 'my tests'
    spaced.mkdir()
    (spaced / 'test_spaced.py').write_text('def test_s():\n    pass\n')
    runner, log = make_runner(tmp_path, polluter='test_spaced.py')
    proc = find_polluter(bash, project, '*/test_*.py', runner)
    assert_private(proc, 'test_spaced.py')
    assert proc.returncode == 1
    assert './my tests/test_spaced.py' in log.read_text().splitlines()


def assert_inconclusive(result):
    assert result.returncode == 2
    assert_private(result)
    assert 'all tests clean' not in result.stdout
    assert 'FOUND POLLUTER' not in result.stdout


@pytest.mark.parametrize('bash', BASHES)
@pytest.mark.parametrize('status', [1, 2, 3, 4, 5, 126, 127, 130])
def test_runner_inconclusive(bash, project, tmp_path, status):
    (project / 'tests/test_b.py').touch()
    (project / 'tests/test_c.py').touch()
    runner, log = make_runner(tmp_path)
    with runner.open('a') as stub:
        stub.write('echo SENTINEL_136; echo SENTINEL_136 >&2\n')
        stub.write(f'case "$1" in */test_b.py) exit {status} ;; esac\n')
    result = find_polluter(bash, project, 'tests/*.py', runner)
    assert_inconclusive(result)
    assert ran(log) == ['./tests/test_a.py', './tests/test_b.py']
    assert_private(result, 'test_a.py', 'test_b.py')
    assert f'[2/3] custom test #2 marker absent exit {status}' in result.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_default_runner_ignores_project_pathlib_during_startup(bash, project):
    (project / 'pathlib.py').write_text('raise RuntimeError("SENTINEL_136")\n')
    result = find_polluter(bash, project, 'tests/*.py', 'pytest')
    assert result.returncode == 0 and 'all tests clean' in result.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_empty_after_clean(bash, project):
    passing = find_polluter(bash, project, 'tests/*.py', 'pytest')
    assert passing.returncode == 0 and 'all tests clean' in passing.stdout
    path = 'tests/test_b_SENTINEL_136.py'
    (project / path).touch()
    direct = subprocess.run(
        ['pytest', path], cwd=project, env=runner_env(project, 'pytest'), capture_output=True
    )
    assert direct.returncode == 5
    empty = find_polluter(bash, project, 'tests/*.py', 'pytest')
    assert_inconclusive(empty)
    assert '[1/2] pytest test #1 marker absent exit 0' in empty.stdout
    assert '[2/2] pytest test #2 marker absent exit 5' in empty.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_failed_setup_with_marker(bash, project):
    (project / 'tests/test_a.py').write_text(
        'from pathlib import Path\n'
        'def setup_function():\n'
        f'    Path("{MARKER}").touch()\n'
        '    raise RuntimeError("SENTINEL_136")\n'
        'def test_a(): pass\n'
    )
    result = find_polluter(bash, project, 'tests/*.py', 'pytest')
    assert_inconclusive(result)
    assert 'marker present exit 1' in result.stdout
    assert (project / MARKER).exists()


@pytest.mark.parametrize('bash', BASHES)
def test_newline_filename(bash, project, tmp_path):
    path = 'tests/test_SENTINEL_136\nprivate_fragment.py'
    (project / path).touch()
    runner, log = make_runner(tmp_path)
    runner.write_text(f'#!/bin/sh\nprintf "%s\\0" "$@" >> {shlex.quote(str(log))}\n')
    cmd = f'{runner} SENTINEL_136 *'
    result = find_polluter(bash, project, 'tests/test_S*.py', cmd)
    assert_private(result, 'private_fragment', str(runner))
    assert result.returncode == 0
    assert log.read_bytes() == f'SENTINEL_136\0*\0./{path}\0'.encode()
    assert 'custom [redacted] [redacted] test #1' in result.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_bad_arity(bash, project):
    script = project / 'SENTINEL_136.sh'
    script.symlink_to(SCRIPT)
    result = subprocess.run(
        [bash, str(script), MARKER], cwd=project, capture_output=True, text=True,
        env=runner_env(project, 'pytest'),
    )
    assert_inconclusive(result)


@pytest.mark.parametrize('bash', BASHES)
def test_failed_discovery(bash, project, tmp_path, monkeypatch):
    runner, log = make_runner(tmp_path)
    find = runner.with_name('find')
    find.write_text('#!/bin/sh\necho SENTINEL_136 >&2\nprintf "./tests/test_a.py\\0"\nexit 1\n')
    find.chmod(0o755)
    monkeypatch.setenv('PATH', f"{runner.parent}:{os.environ['PATH']}")
    result = find_polluter(bash, project, 'tests/*.py', runner)
    assert_inconclusive(result)
    assert not log.exists()


@pytest.mark.parametrize('bash', BASHES)
@pytest.mark.parametrize('source', ['environment', 'config', 'skipped'])
def test_no_pytest_execution(bash, project, source):
    env = runner_env(project, 'pytest')
    if source == 'environment':
        env['PYTEST_ADDOPTS'] = '--collect-only'
    elif source == 'config':
        (project / 'pytest.ini').write_text('[pytest]\naddopts = --co\n')
    else:
        (project / 'tests/test_a.py').write_text(
            'import pytest\n@pytest.mark.skip\ndef test_a(): pass\n'
        )
    result = subprocess.run(
        [bash, str(SCRIPT), MARKER, 'tests/*.py'], cwd=project,
        env=env, capture_output=True, text=True,
    )
    assert_inconclusive(result)
    assert 'pytest test #1 marker absent exit 0' in result.stdout
    assert_private(result, 'test_a.py')


@pytest.mark.parametrize('bash', BASHES)
@pytest.mark.parametrize('kind', ['loop', 'file', 'long', 'after'])
def test_uncheckable_marker(bash, project, tmp_path, kind):
    runner, log = make_runner(tmp_path)
    parent = project / MARKER
    marker = f'{MARKER}/child'
    if kind == 'loop':
        parent.symlink_to(MARKER)
    elif kind == 'file':
        parent.touch()
    elif kind == 'long':
        marker = MARKER * 300
    else:
        with runner.open('a') as stub:
            stub.write(f'touch {MARKER}\n')
    result = subprocess.run(
        [bash, str(SCRIPT), marker, 'tests/*.py'], cwd=project,
        env=runner_env(project, runner), capture_output=True, text=True,
    )
    assert_inconclusive(result)
    assert ran(log) == (['./tests/test_a.py'] if kind == 'after' else [])
    if kind == 'after':
        assert 'marker unknown exit 0' in result.stdout


@pytest.mark.parametrize('bash', BASHES)
def test_dangling_marker_is_present(bash, project, tmp_path):
    (project / MARKER).symlink_to('missing')
    runner, log = make_runner(tmp_path)
    result = find_polluter(bash, project, 'tests/*.py', runner)
    assert result.returncode == 3
    assert not log.exists()


@pytest.mark.parametrize('bash', BASHES)
@pytest.mark.parametrize('pollutes', [False, True])
def test_interrupted_pytest_zero_status(bash, project, pollutes):
    (project / 'tests/test_a.py').write_text(
        'from pathlib import Path\n'
        'import pytest\n'
        'def test_first(): pass\n'
        'def test_stop():\n'
        f'    if {pollutes}: Path("{MARKER}").touch()\n'
        '    pytest.exit("SENTINEL_136", returncode=0)\n'
        'def test_last(): Path("last").touch()\n'
    )
    result = find_polluter(bash, project, 'tests/*.py', 'pytest')
    assert not (project / 'last').exists()
    assert (project / MARKER).exists() == pollutes
    assert 'exit 0' in result.stdout
    assert_inconclusive(result)
