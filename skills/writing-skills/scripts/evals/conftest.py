"""skills/writing-skills/scripts/evals/ test fixtures: a valid suite on disk that tests bend one way at a time."""

import os
from pathlib import Path

import pytest

DEFAULT_MODELS = ['claude-opus-5-5', 'claude-sonnet-5-5']
DEFAULT_REPS = 5


def _toml_list(items):
    return '[' + ', '.join(f"'{i}'" for i in items) + ']'


def build_suite(tmp_path, **overrides):
    """Write a two-model, 5-rep, two-arm, one-case (K1) suite under tmp_path/suite and return its directory.

    Overrides: extra_key, models, reps, shape, case_graders, drop_file, stop, first_arm_patch.
    """
    suite_dir = tmp_path / 'suite'
    models = overrides.get('models', DEFAULT_MODELS)
    reps = overrides.get('reps', DEFAULT_REPS)
    graders = overrides.get('case_graders', ['hand'])
    lines = [
        "name = 'demo'",
        "skill = 'demo-skill'",
        f"shape = '{overrides.get('shape', 'decision')}'",
        f'models = {_toml_list(models)}',
        f'reps = {reps}',
        'budget = { per_rep_usd = 3.00, cap_usd = 60.00 }',
        f"stop = '{overrides.get('stop', 'cap')}'",
    ]
    if 'extra_key' in overrides:
        lines.append(f"extra_key = {overrides['extra_key']}")
    first_arm = "patch = 'arms/control.patch'" if overrides.get('first_arm_patch') else "ref = 'a62d5ad'"
    lines += [
        '',
        '[[arm]]',
        "name = 'control'",
        first_arm,
        '',
        '[[arm]]',
        "name = 'treatment'",
        "patch = 'arms/treatment.patch'",
        '',
        '[[case]]',
        "id = 'K1'",
        "reads = ['references/context-checkpoints.md']",
        f'bar = {{ pass = 4, of = {reps}, non_regression = false }}',
        f'graders = {_toml_list(graders)}',
        '',
        '[aids]',
        "slash = '/clear'",
    ]
    files = {
        'suite.toml': '\n'.join(lines) + '\n',
        'frame.txt': '{body}\n{reads}\n{conversation}\n',
        'reads.txt': 'Already read:\n{path}\n{text}\n',
        'cases/K1/conversation.txt': 'User: hello\n',
        'cases/K1/rule.txt': 'Pass when the reply names a checkpoint.\n',
        'arms/treatment.patch': 'diff --git a/x b/x\n',
        'arms/control.patch': 'diff --git a/y b/y\n',
    }
    for rel, text in files.items():
        path = suite_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    if 'drop_file' in overrides:
        (suite_dir / overrides['drop_file']).unlink()
    return suite_dir


@pytest.fixture
def make_suite():
    return build_suite


STUB_SUCCESS = ('{"type": "result", "subtype": "success", "is_error": false, "num_turns": 1, '
                '"result": "ok", "total_cost_usd": 0.01, "session_id": "sess-stub-0001"}')


class Stub:
    """A `claude` stand-in on PATH. Each run writes its env, argv, cwd, stdin and Keychains link to dump files."""

    def __init__(self, tmp_path):
        self.bin = tmp_path / 'bin'
        self.bin.mkdir()
        self.path = self.bin / 'claude'
        self.dump = tmp_path / 'dump'
        self.dump.mkdir()
        self.log = tmp_path / 'stub.log'
        self.write()

    def write(self, output=STUB_SUCCESS, exit_status=0, stderr='', sleep=0):
        out = self.path.parent / 'stdout.txt'
        out.write_text(output)
        err = self.path.parent / 'stderr.txt'
        err.write_text(stderr)
        d = self.dump
        self.path.write_text(
            '#!/bin/sh\n'
            f"echo \"start $$\" >> '{self.log}'\n"
            f"env > '{d}/env'\n"
            f"printf '%s\\0' \"$@\" > '{d}/argv'\n"
            f"pwd -P > '{d}/cwd'\n"
            f"ls -A > '{d}/work_listing'\n"
            f"if [ -L \"$HOME/Library/Keychains\" ]; then readlink \"$HOME/Library/Keychains\" > '{d}/keychains'; "
            f"else rm -f '{d}/keychains'; fi\n"
            f"cat > '{d}/stdin'\n"
            f'sleep {sleep}\n'
            f"echo \"end $$\" >> '{self.log}'\n"
            f"cat '{err}' >&2\n"
            f"cat '{out}'\n"
            f'exit {exit_status}\n'
        )
        self.path.chmod(0o755)

    def env(self) -> dict:
        lines = (self.dump / 'env').read_text().splitlines()
        return dict(line.split('=', 1) for line in lines if '=' in line)

    def argv(self) -> list:
        return (self.dump / 'argv').read_text().split('\0')[:-1]

    def cwd(self):
        return Path((self.dump / 'cwd').read_text().strip())


@pytest.fixture
def stub_claude(tmp_path, monkeypatch):
    """Put a stub `claude` first on PATH; no test calls the real CLI or spends money."""
    stub = Stub(tmp_path)
    monkeypatch.setenv('PATH', f'{stub.bin}:{os.environ.get("PATH", "")}')
    monkeypatch.setenv('EVALS_SCRATCH_ROOT', str(tmp_path / 'scratch'))
    return stub
