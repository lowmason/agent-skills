"""Tests for scan.sh, the tech-debt sweep — run from this directory.

cd skills/tech-debt/scripts && uv run --with pytest python -m pytest -q

scan.sh is bash and greps for planted signals, so each test builds a small git
project that carries them, runs the script as a subprocess, and reads one
section of its report. The script picks rg when it is on PATH and grep/find
otherwise, so every test runs under both: the grep arm hides rg by giving the
script a PATH of symlinks to just the tools it calls.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SCAN = Path(__file__).resolve().parent / 'scan.sh'
BASH = '/bin/bash' if Path('/bin/bash').exists() else shutil.which('bash')
GREP_ARM_TOOLS = ('git', 'grep', 'find', 'sort', 'basename', 'dirname', 'cat', 'tr')

SEEDS = 'Magic seeds'
ARTIFACTS = 'Committed model artifacts'
MIGRATION = 'Migration debt'
SCRATCH = 'Scratch / scratchpad notebooks'
UNTESTED = 'Source modules with no obvious test'

# No `__main__` guard here: a guard at the start of a line, even inside this string,
# makes check_frontmatter.py treat this test file as a runnable script.
MARIMO_NOTEBOOK = '''\
import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    return (mo,)
'''

# Mentions marimo, but its app line is not top-level, so it is a module.
MARIMO_MENTION = '''\
import marimo


def build():
    app = marimo.App()
    return app
'''

# What an installed marimo tutorial looks like to the scan: a top-level app line, plus a line for
# each of the grep sections. No `__main__` guard, for the same reason as above.
VENDORED_TUTORIAL = (
    MARIMO_NOTEBOOK
    + '''
import pandas as pd

np.random.seed(7)
stamp = datetime.now()
path = "/Users/someone/data.csv"
merged = left.join(right, on="key")
token = "abc123"
value = compute()  # type: ignore
# TODO tidy this up
'''
)

# Each prefix puts the same installed package under one of the four directory names the grep arm prunes.
VENDORED_PREFIXES = [
    '.venv/lib/python3.13/site-packages',
    'venv/lib/python3.13/site-packages',
    'vendor/site-packages',
    'web/node_modules',
]

SIGNAL_SOURCE = """\
import jax
import numpy as np
import torch
from jax import random

key_a = jax.random.PRNGKey(42)
key_b = jax.random.key(42)
key_c = random.key(42)
torch.manual_seed(42)
np.random.seed(7)
key_ok = jax.random.key(seed_from_name)
torch.manual_seed(seed_from_name)
"""

IMPORT_SOURCE = """\
import pandas as pd
import polars as pl
import numpyro
from pandas import DataFrame
import pymc as pm
from pymc import Model
import pymc3
import pandasql
import pymc_extras


def late():
    import pandas
"""


def git(root, *args):
    return subprocess.run(
        ['git', *args],
        cwd=root,
        check=True,
        capture_output=True,
        env={'PATH': os.environ['PATH'], 'HOME': str(root.parent), 'GIT_ALLOW_PROTOCOL': 'file',
             'GIT_TERMINAL_PROMPT': '0', 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_NOSYSTEM': '1'},
    )


@pytest.fixture
def project(tmp_path):
    """A git project with a planted signal of each kind, plus controls that must stay quiet."""
    root = tmp_path / 'project'
    (root / 'src').mkdir(parents=True)
    (root / 'weights').mkdir()
    (root / 'src' / 'signals.py').write_text(SIGNAL_SOURCE)
    (root / 'src' / 'frames.py').write_text(IMPORT_SOURCE)
    for name in ('a.ckpt', 'b.pt', 'c.pth', 'd.safetensors', 'e.pkl', 'f.joblib'):
        (root / 'weights' / name).write_bytes(b'\x00binary')
    for name in ('notes.txt', 'table.parquet', 'weights.pty'):
        (root / 'weights' / name).write_bytes(b'ok')
    git(root.parent, 'init', '-q', str(root))
    git(root, 'add', '-A')
    (root / 'weights' / 'local_only.pt').write_bytes(b'\x00untracked')  # never committed
    return root


@pytest.fixture
def notebook_project(tmp_path):
    """A git project with marimo notebooks inside and outside the root notebooks/, plus controls."""
    root = tmp_path / 'nbproject'
    files = {
        'explore_root.py': MARIMO_NOTEBOOK,
        'analysis/notebooks/nested_nb.py': MARIMO_NOTEBOOK.replace('App(width="medium")', 'App()'),
        'scratchpad_nb.py': MARIMO_NOTEBOOK,
        'notebooks/report_nb.py': MARIMO_NOTEBOOK,
        'notebooks/scratchpad_record.py': MARIMO_NOTEBOOK,
        'notebooks/q3/deep dive.py': MARIMO_NOTEBOOK,
        'notebooks/nb_helpers.py': 'def share(x):\n    return x\n',
        'src/uses_marimo.py': MARIMO_MENTION,
        'src/model_core.py': 'def fit():\n    return 1\n',
        'scratchpad.ipynb': '{}',
        'notebooks/Untitled1.ipynb': '{}',
        'notebooks/analysis_record.ipynb': '{}',
    }
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    git(root.parent, 'init', '-q', str(root))
    git(root, 'add', '-A')
    return root


def invoke(root, arm, tmp_path, stdout=subprocess.PIPE, broken=None, ceilings=None):
    """Run the scanner with isolated paths and capture its exit status and streams.

    Git stops searching at tmp_path unless ceilings gives another value. False unsets the variable.
    """
    if arm == 'rg':
        if not shutil.which('rg'):
            pytest.skip('rg is not installed, so only the grep arm can run')
        path = os.environ['PATH']
    else:
        shim = tmp_path / 'grep-arm-bin'
        shim.mkdir(exist_ok=True)
        for tool in GREP_ARM_TOOLS:
            found = shutil.which(tool)
            if found and not (shim / tool).exists():
                (shim / tool).symlink_to(found)
        assert not (shim / 'rg').exists()
        path = str(shim)
    if broken:
        stub = tmp_path / ('git' if broken == 'partial-index' else broken)
        prefix = ''
        if broken == 'partial-index':
            prefix = (
                'case "$1" in\n'
                '  rev-parse) echo .git; exit 0 ;;\n'
                '  ls-files) printf "SENTINEL_136.pem\\0" ;;\n'
                'esac\n'
            )
        stub.write_text('#!/bin/sh\n' + prefix + 'echo SENTINEL_136 >&2\nexit 2\n')
        stub.chmod(0o755)
        path = f'{tmp_path}:{path}'
    command = [BASH, str(SCAN), str(root)]
    if root == '-':
        # Bash 3.2 unsets inherited OLDPWD. Set it in the process running the script.
        command = [BASH, '-c', 'OLDPWD="$PWD/SENTINEL_136_previous"; source "$0" "$@"', str(SCAN), '-']
    return subprocess.run(
        command,
        cwd=tmp_path,
        stdout=stdout, stderr=subprocess.PIPE, text=True,
        env={
            'PATH': path,
            'GIT_ALLOW_PROTOCOL': 'file',
            'GIT_TERMINAL_PROMPT': '0',
            'HOME': str(tmp_path),
            **({} if ceilings is False else
               {'GIT_CEILING_DIRECTORIES': str(tmp_path) if ceilings is None else ceilings}),
            'GIT_CONFIG_GLOBAL': '/dev/null',
            'GIT_CONFIG_NOSYSTEM': '1',
        },
        timeout=60,  # A walk that never stops at / must fail, not hang the suite.
    )


def scan(root, arm, tmp_path):
    result = invoke(root, arm, tmp_path)
    assert result.returncode == 0, result.stderr
    assert not result.stderr
    sections, current = {}, None
    for line in result.stdout.splitlines():
        if line.startswith('========== '):
            current = line.strip('= ')
            sections[current] = []
        elif line:
            assert current and re.fullmatch(r'file=[1-9]\d*( line=[1-9]\d*)? count=1', line)
            sections[current].append(line)
    return sections


def inventory(root):
    return sorted(
        (str(p.relative_to(root)) for p in root.rglob('*')
         if p.is_file() and '.git' not in p.relative_to(root).parts),
        key=os.fsencode,
    )


def row(root, name, line=None):
    number = inventory(root).index(name) + 1
    location = f' line={line}' if line else ''
    return f'file={number}{location} count=1'


def section(sections, prefix):
    matches = [lines for title, lines in sections.items() if title.startswith(prefix)]
    assert len(matches) == 1, f'expected one section starting {prefix!r}, got {list(sections)}'
    return matches[0]


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_seed_battery_flags_every_magic_seed_idiom(project, tmp_path, arm):
    """PRNGKey(42) was the only JAX idiom caught: the new-style jax.random.key(42), the same call
    through `from jax import random`, and torch.manual_seed(42) all passed silently."""
    hits = section(scan(project, arm, tmp_path), SEEDS)
    assert hits == [row(project, 'src/signals.py', n) for n in range(6, 11)]


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_committed_model_artifacts_are_listed(project, tmp_path, arm):
    hits = section(scan(project, arm, tmp_path), ARTIFACTS)
    names = ('a.ckpt', 'b.pt', 'c.pth', 'd.safetensors', 'e.pkl', 'f.joblib')
    assert hits == [row(project, f'weights/{name}') for name in names]


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_only_committed_artifacts_count(project, tmp_path, arm):
    """The section asks what is committed, so an untracked local checkpoint is not debt."""
    assert row(project, 'weights/local_only.pt') not in section(scan(project, arm, tmp_path), ARTIFACTS)


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_artifacts_outside_git_are_found_by_walking_the_tree(tmp_path, arm):
    root = tmp_path / 'plain'
    root.mkdir()
    (root / 'model.safetensors').write_bytes(b'\x00')
    assert row(root, 'model.safetensors') in section(scan(root, arm, tmp_path), ARTIFACTS)


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_migration_debt_flags_pandas_and_pymc_imports(project, tmp_path, arm):
    """The skill names a Polars / NumPyro stack, but nothing flagged an import of either library
    it is migrating away from."""
    hits = section(scan(project, arm, tmp_path), MIGRATION)
    assert hits == [row(project, 'src/frames.py', n) for n in (1, 4, 5, 6, 7, 13)]


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_marimo_notebook_outside_notebooks_dir_is_scratch(notebook_project, tmp_path, arm):
    hits = section(scan(notebook_project, arm, tmp_path), SCRATCH)
    assert row(notebook_project, 'explore_root.py') in hits, hits
    assert row(notebook_project, 'analysis/notebooks/nested_nb.py') in hits, hits  # only the root notebooks/ holds deliverables


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_marimo_notebook_under_notebooks_dir_is_not_scratch(notebook_project, tmp_path, arm):
    """A notebook in the root notebooks/ is a deliverable, even when the name rule's `scratchpad` matches it."""
    hits = section(scan(notebook_project, arm, tmp_path), SCRATCH)
    for name in ('report_nb.py', 'scratchpad_record.py', 'q3/deep dive.py', 'nb_helpers.py'):
        assert row(notebook_project, 'notebooks/' + name) not in hits, f'{name} was listed:\n{hits}'


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_marimo_notebooks_are_not_untested_modules(notebook_project, tmp_path, arm):
    hits = section(scan(notebook_project, arm, tmp_path), UNTESTED)
    assert hits == [
        row(notebook_project, name)
        for name in ('notebooks/nb_helpers.py', 'src/model_core.py', 'src/uses_marimo.py')
    ]
    for name in ('src/model_core.py', 'notebooks/nb_helpers.py'):  # a module stays listed wherever it sits
        assert row(notebook_project, name) in hits, f'{name} was not listed:\n{hits}'


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_notebook_ipynb_name_rule_is_unchanged(notebook_project, tmp_path, arm):
    hits = section(scan(notebook_project, arm, tmp_path), SCRATCH)
    assert row(notebook_project, 'scratchpad.ipynb') in hits, hits
    assert row(notebook_project, 'notebooks/Untitled1.ipynb') in hits, hits  # the name rule holds in notebooks/ too
    assert row(notebook_project, 'notebooks/analysis_record.ipynb') not in hits, hits


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_marimo_mention_without_app_line_is_not_a_notebook(notebook_project, tmp_path, arm):
    sections = scan(notebook_project, arm, tmp_path)
    assert row(notebook_project, 'src/uses_marimo.py') not in section(sections, SCRATCH)
    assert row(notebook_project, 'src/uses_marimo.py') in section(sections, UNTESTED)


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_scratch_lists_each_notebook_once(notebook_project, tmp_path, arm):
    """scratchpad_nb.py matches the name rule and the marimo rule. The section lists it once."""
    hits = section(scan(notebook_project, arm, tmp_path), SCRATCH)
    assert hits.count(row(notebook_project, 'scratchpad_nb.py')) == 1, hits


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_untested_modules_unchanged_without_notebooks(project, tmp_path, arm):
    """With no notebook in the repo, an empty notebook list must not filter out every module."""
    hits = section(scan(project, arm, tmp_path), UNTESTED)
    assert row(project, 'src/signals.py') in hits and row(project, 'src/frames.py') in hits, hits


@pytest.mark.parametrize('prefix', VENDORED_PREFIXES)
def test_grep_arm_skips_installed_packages(tmp_path, prefix):
    """rg skips an in-repo .venv because uv writes a .gitignore inside it. The grep arm has no such
    help, so it must prune .venv, venv, site-packages and node_modules itself: an installed marimo
    tutorial is a notebook with a hit for most scans, and it listed in every section."""
    root = tmp_path / 'vendored'
    (root / 'src').mkdir(parents=True)
    (root / 'src' / 'signals.py').write_text(SIGNAL_SOURCE)
    (root / 'explore_root.py').write_text(MARIMO_NOTEBOOK)
    git(root.parent, 'init', '-q', str(root))
    git(root, 'add', '-A')
    # The installed package stays untracked, as a real environment does.
    tutorials = root / prefix / 'marimo' / '_tutorials'
    tutorials.mkdir(parents=True)
    (tutorials / 'intro.py').write_text(VENDORED_TUTORIAL)
    (tutorials / 'intro_v2.py').write_text('def share(x):\n    return x\n')
    (tutorials / 'README.md').write_text('')
    (tutorials / 'pyproject.toml').write_text('description = ""\n')

    sections = scan(root, 'grep', tmp_path)

    assert section(sections, SCRATCH) == ['file=1 count=1']
    assert section(sections, SEEDS) == [f'file=2 line={n} count=1' for n in range(6, 11)]
    assert section(sections, UNTESTED) == ['file=2 count=1']
    assert sum(map(len, sections.values())) == 7


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_redacted_channels(project, tmp_path, arm):
    (project / 'SENTINEL_136:\nname.py').write_text('token = "SENTINEL_136"  # TODO TODO\n')
    (project / 'SENTINEL_136.pem').touch()
    git(project, 'add', '-A')
    proc = invoke(project, arm, tmp_path)
    report = tmp_path / 'report'
    with report.open('w') as stream:
        redirected = invoke(project, arm, tmp_path, stdout=stream)
    assert proc.returncode == redirected.returncode == 0
    assert proc.stderr == redirected.stderr == ''
    assert report.read_text() == proc.stdout
    assert 'SENTINEL_136' not in proc.stdout
    sections = scan(project, arm, tmp_path)
    assert section(sections, 'Unimplemented') == ['file=2 line=1 count=1']
    assert section(sections, 'Committed secrets') == ['file=1 count=1', 'file=2 line=1 count=1']


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_ignored_notebook_untouched(project, tmp_path, arm):
    notebook = project / 'scratchpad_SENTINEL_136.ipynb'
    (project / '.gitignore').write_text('*.ipynb\n')
    notebook.write_bytes(b'{"cells":["SENTINEL_136"]}')
    before = notebook.read_bytes()
    status = git(project, 'status', '--porcelain', '--ignored').stdout
    assert b'!! scratchpad_' in status
    proc = invoke(project, arm, tmp_path)
    assert proc.returncode == 0
    assert notebook.read_bytes() == before
    assert git(project, 'status', '--porcelain', '--ignored').stdout == status
    assert 'SENTINEL_136' not in proc.stdout + proc.stderr


@pytest.mark.parametrize('arm', ['rg', 'grep'])
@pytest.mark.parametrize('failure', ['missing', 'search', 'git', 'partial-index'])
def test_fixed_failure(project, tmp_path, arm, failure):
    if failure == 'missing':
        proc = invoke(project / 'SENTINEL_136', arm, tmp_path)
    else:
        proc = invoke(project, arm, tmp_path, broken=arm if failure == 'search' else failure)
    assert proc.returncode == 2
    assert proc.stderr == 'Scan failed. Check root and search tools.\n'
    assert proc.stdout == ''


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_no_match(tmp_path, arm):
    root = tmp_path / 'plain'
    root.mkdir()
    (root / 'clean.txt').write_text('clean')
    proc = invoke(root, arm, tmp_path)
    assert proc.returncode == 0 and proc.stderr == ''
    assert 'file=' not in proc.stdout


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_private_lookup(tmp_path, arm):
    root = tmp_path / 'private'
    root.mkdir()
    git(tmp_path, 'init', '-q', str(root))
    files = {
        'clean': 'nothing',
        'a.pem': '',
        'first:\nfile.py': '# TODO TODO\nseed = 42\n',
        'second.py': 'seed = 42 # TODO\n',
        'tests/test_second.py': '',
    }
    for name, content in files.items():
        (root / name).parent.mkdir(exist_ok=True)
        (root / name).write_text(content)
    git(root, 'add', '-A')
    (root / 'a.pem').unlink()  # Present only in the index.
    before = inventory(root)
    sections = scan(root, arm, tmp_path)
    assert inventory(root) == before
    names = sorted(files, key=os.fsencode)

    def resolve(prefix):
        return [names[int(hit.split()[0][5:]) - 1] for hit in section(sections, prefix)]

    assert resolve('Committed secrets') == ['a.pem']
    assert resolve('Unimplemented') == resolve(SEEDS) == ['first:\nfile.py', 'second.py']
    assert resolve(UNTESTED) == ['first:\nfile.py']
    assert section(sections, SEEDS) == ['file=3 line=2 count=1', 'file=4 line=1 count=1']


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_binary_matches_do_not_mask_text(tmp_path, arm):
    root = tmp_path / 'tree'
    root.mkdir()
    (root / 'binary.pkl').write_bytes(b'\x00TODO seed=42')
    (root / 'main.py').write_text('seed=42')
    sections = scan(root, arm, tmp_path)
    assert section(sections, ARTIFACTS) == ['file=1 count=1']
    assert section(sections, SEEDS) == ['file=2 line=1 count=1']


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_literal_dash_root(tmp_path, arm):
    previous = tmp_path / 'SENTINEL_136_previous'
    previous.mkdir()
    (previous / 'other.py').write_text('seed = 42')
    root = tmp_path / '-'
    root.mkdir()
    (root / 'target.py').write_text('# TODO')
    proc = invoke('-', arm, tmp_path)
    assert proc.returncode == 0 and proc.stderr == ''
    assert 'SENTINEL_136' not in proc.stdout
    assert proc.stdout == invoke(root, arm, tmp_path).stdout
    assert section(scan('-', arm, tmp_path), 'Unimplemented') == ['file=1 line=1 count=1']


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_malformed_parent_git(tmp_path, arm):
    root = tmp_path / 'project' / 'nested'
    root.mkdir(parents=True)
    (root / 'model.pkl').touch()
    assert section(scan(root, arm, tmp_path), ARTIFACTS) == ['file=1 count=1']
    (root.parent / '.git').write_text('gitdir: SENTINEL_136_missing\n')
    proc = invoke(root, arm, tmp_path)
    assert proc.returncode == 2
    assert proc.stdout == ''
    assert proc.stderr == 'Scan failed. Check root and search tools.\n'


@pytest.mark.parametrize('arm', ['rg', 'grep'])
@pytest.mark.parametrize('entry', ['empty', 'dangling'])
def test_broken_git_ancestor(tmp_path, arm, entry):
    parent = tmp_path / 'SENTINEL_136_parent'
    root = parent / 'child' / 'nested'
    root.mkdir(parents=True)
    (root / 'model.pkl').touch()
    link = tmp_path / 'link'
    link.symlink_to(root)
    if entry == 'empty':
        (parent / '.git').mkdir()
    else:
        (parent / '.git').symlink_to('SENTINEL_136_missing')
    proc = invoke(link, arm, tmp_path)
    assert proc.returncode == 2
    assert proc.stdout == ''
    assert proc.stderr == 'Scan failed. Check root and search tools.\n'


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_non_git_scan_without_ceilings(tmp_path, arm):
    """Users seldom set GIT_CEILING_DIRECTORIES, so the ancestor walk must end at /."""
    if any(os.path.lexists(parent / '.git') for parent in (tmp_path, *tmp_path.parents)):
        pytest.skip('a .git entry above tmp_path makes this scan ambiguous')
    root = tmp_path / 'plain'
    root.mkdir()
    (root / 'model.pkl').touch()
    proc = invoke(root, arm, tmp_path, ceilings=False)
    assert proc.returncode == 0 and proc.stderr == ''
    assert proc.stdout == invoke(root, arm, tmp_path).stdout
    assert 'file=1 count=1' in proc.stdout


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_git_ceiling_excludes_ancestor(tmp_path, arm):
    parent = tmp_path / 'parent'
    root = parent / 'nested'
    root.mkdir(parents=True)
    (root / 'model.pkl').touch()
    expected = invoke(root, arm, tmp_path)
    assert expected.returncode == 0 and 'file=1 count=1' in expected.stdout
    (parent / '.git').mkdir()
    alias = tmp_path / 'alias'
    alias.symlink_to(parent)
    # The nearest ceiling wins in either order. Missing and relative entries are skipped.
    for ceilings in (f'{tmp_path}:{alias}/', f'{parent}:{tmp_path}', f'{tmp_path}/missing:{parent}',
                     f'..:{parent}', f':{parent}', f':{parent}/'):
        proc = invoke(root, arm, tmp_path, ceilings=ceilings)
        assert proc.returncode == 0 and proc.stderr == ''
        assert proc.stdout == expected.stdout
    # After an empty element Git takes all later entries literally, without resolving links.
    # Relative entries, the scan root, and empty or unset lists leave the parent in scope.
    for ceilings in (f':{alias}', f':{tmp_path}:{alias}', f'{tmp_path}::{alias}', f':{parent}//',
                     f'..:{tmp_path}', str(root), '', False):
        proc = invoke(root, arm, tmp_path, ceilings=ceilings)
        assert proc.returncode == 2 and proc.stdout == ''
        assert proc.stderr == 'Scan failed. Check root and search tools.\n'


@pytest.mark.parametrize('arm', ['rg', 'grep'])
def test_root_parent_after_symlink(tmp_path, arm):
    target = tmp_path / 'target'
    (target / 'child').mkdir(parents=True)
    (target / 'model.pkl').touch()
    other = tmp_path / 'other'
    other.mkdir()
    (other / 'link').symlink_to(target / 'child')
    assert section(scan(other / 'link' / '..', arm, tmp_path), ARTIFACTS) == ['file=1 count=1']


@pytest.mark.parametrize('arm', ['rg', 'grep'])
@pytest.mark.parametrize('case', ['plain', 'extra-error', 'broken-metadata', 'broken-parent'])
def test_git_mount_boundary(tmp_path, arm, case, monkeypatch):
    root = tmp_path / 'parent' / 'plain'
    root.mkdir(parents=True)
    (root / 'model.pkl').touch()
    if case == 'broken-metadata':
        (root / '.git').mkdir()
    if case == 'broken-parent':
        (root.parent / '.git').mkdir()
    stub = tmp_path / 'git'
    stub.write_text(
        '#!/bin/sh\n'
        'echo "fatal: not a git repository (or any parent up to mount point $HOME)" >&2\n'
        'echo "Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set)." >&2\n'
        + ('echo SENTINEL_136 >&2\n' if case == 'extra-error' else '')
        + 'exit 128\n'
    )
    stub.chmod(0o755)
    monkeypatch.setenv('PATH', f'{tmp_path}:{os.environ["PATH"]}')
    if case == 'plain':
        assert section(scan(root, arm, tmp_path), ARTIFACTS) == ['file=1 count=1']
    else:
        proc = invoke(root, arm, tmp_path)
        assert proc.returncode == 2
        assert proc.stdout == ''
        assert proc.stderr == 'Scan failed. Check root and search tools.\n'
