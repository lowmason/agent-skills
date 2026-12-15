"""skills/writing-skills/scripts/evals/ test fixtures: a valid suite on disk that tests bend one way at a time."""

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
