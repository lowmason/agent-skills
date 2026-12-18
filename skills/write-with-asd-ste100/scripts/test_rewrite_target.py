"""Filesystem checks for the document rewrite selector."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace

import pytest

from rewrite_target import Unsafe, copy_path, inspect_source, select


@pytest.fixture
def manual_link(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path('docs').mkdir()
    Path('docs/manual.md').write_bytes(b'local edit\n')
    link = Path('docs/guide.md')
    link.symlink_to('manual.md')
    return link


def test_link(manual_link):
    assert inspect_source('docs/guide.md').is_link
    assert copy_path('docs/guide.md') == 'docs/guide.ste.md'
    assert manual_link.readlink() == Path('manual.md')


@pytest.mark.parametrize('name, expected', [
    ('docs/release.notes.md', 'docs/release.notes.ste.md'),
    ('README', 'README.ste'),
    ('.hidden', '.hidden.ste'),
    ('-a Ω*[1]?.txt', '-a Ω*[1]?.ste.txt'),
])
@pytest.mark.usefixtures('manual_link')
def test_suffix(name, expected):
    assert copy_path(name) == expected


@pytest.fixture(params=['file', 'directory', 'link', 'dangling', 'fifo'])
def occupied_sibling(request, manual_link):
    sibling = Path('docs/guide.ste.md')
    if request.param == 'file':
        sibling.touch()
    elif request.param == 'directory':
        sibling.mkdir()
    elif request.param == 'fifo':
        os.mkfifo(sibling)
    else:
        sibling.symlink_to('missing' if request.param == 'dangling' else 'manual.md')
    return sibling


def test_occupied(occupied_sibling):
    with pytest.raises(Unsafe):
        copy_path('docs/guide.md')


@pytest.fixture(params=[
    '', '.', 'docs/', 'docs', 'missing', 'docs/../docs/manual.md',
    'absolute', 'bad\nname', 'bad\x00name', 'bad\udcff', 'fifo', 'alias/manual.md',
    'link:/absolute', 'link:../../outside', 'link:missing', 'link:guide.md',
    'link:cycle', 'link:../alias/manual.md', 'link:../fifo', 'link:manual.md/',
])
def bad_source(request, manual_link):
    name = request.param
    os.mkfifo('fifo')
    Path('alias').symlink_to('docs')
    if name == 'absolute':
        return str(manual_link.absolute())
    if name.startswith('link:'):
        Path('docs/cycle').symlink_to(name[5:])
        return 'docs/cycle'
    if name == 'bad\nname':
        Path(name).touch()
    return name


def test_unsafe(bad_source):
    with pytest.raises(Unsafe):
        inspect_source(bad_source)


@pytest.mark.parametrize('name', ['SKILL.md', 'nested/agents/a.toml', 'commands/x.md'])
@pytest.mark.parametrize('alias', [True, False])
def test_protected_before_open(name, alias, manual_link, monkeypatch):
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()
    if alias:
        Path('alias').symlink_to(path)
    real_open = os.open

    def guard(entry, flags, **kwargs):
        assert flags & os.O_DIRECTORY
        return real_open(entry, flags, **kwargs)

    monkeypatch.setattr(os, 'open', guard)
    with pytest.raises(Unsafe):
        inspect_source('alias' if alias else name)


def test_hard_link_and_literal_name(manual_link):
    name = '-a Ω*[1]?.txt'
    Path(name).hardlink_to('docs/manual.md')
    Path('-a Ω*[1]?.ste.txt').touch()
    source = inspect_source(name)
    assert source.path == name
    assert not source.is_link
    assert source.entry.nlink == 2
    assert source.entry.ino == Path('docs/manual.md').stat().st_ino


def test_in_tree_relative_hop(manual_link):
    Path('docs/other').symlink_to('../docs/./manual.md')
    source = inspect_source('docs/other')
    assert source.link_text == '../docs/./manual.md'
    assert source.target.ino == Path('docs/manual.md').stat().st_ino
    assert source.digest == hashlib.sha256(b'local edit\n').hexdigest()


@pytest.mark.parametrize('fault', ['denied', 'replacement', 'parent', 'read'])
def test_failed_or_changed_open(fault, manual_link, monkeypatch):
    real_open = os.open

    def interfere(entry, flags, **kwargs):
        assert flags & os.O_NOFOLLOW
        if entry == 'manual.md':
            if fault == 'denied':
                raise PermissionError
            if fault == 'replacement':
                Path('docs/other').write_bytes(b'local edit\n')
                Path('docs/other').replace('docs/manual.md')
            if fault == 'parent':
                Path('docs').rename('moved')
                Path('docs').mkdir()
        return real_open(entry, flags, **kwargs)

    def change(fd, size):
        Path('docs/manual.md').write_bytes(b'altered')
        return b''

    monkeypatch.setattr(os, 'open', interfere)
    if fault == 'read':
        monkeypatch.setattr(os, 'read', change)
    with pytest.raises(Unsafe):
        inspect_source('docs/guide.md')


def test_fifo_never_opened(manual_link, monkeypatch):
    os.mkfifo('pipe')
    real_open = os.open

    def guard(entry, flags, **kwargs):
        assert entry != 'pipe'
        return real_open(entry, flags, **kwargs)

    monkeypatch.setattr(os, 'open', guard)
    with pytest.raises(Unsafe):
        inspect_source('pipe')


def test_cannot_cancel_symlink_parent(manual_link):
    Path('alias').symlink_to('docs')
    Path('other').symlink_to('alias/../docs/manual.md')
    with pytest.raises(Unsafe):
        inspect_source('other')


def test_unsupported_checks(manual_link, monkeypatch):
    monkeypatch.delattr(os, 'O_NOFOLLOW')
    with pytest.raises(Unsafe):
        inspect_source('docs/manual.md')


def test_replaced_regular_source_never_read(manual_link, monkeypatch):
    original = Path('docs/manual.md')
    replacement = Path('docs/replacement')
    replacement.write_bytes(b'other content')
    lstat = os.lstat

    def swap_after_inspection(name, **kwargs):
        info = lstat(name, **kwargs)
        if name == original.name and replacement.exists():
            replacement.replace(original)
        return info

    def reject_read(fd, size):
        pytest.fail('read replacement before rejecting identity mismatch')

    monkeypatch.setattr(os, 'lstat', swap_after_inspection)
    monkeypatch.setattr(os, 'read', reject_read)
    with pytest.raises(Unsafe):
        inspect_source(str(original))
    assert not replacement.exists()


DIRTY_GUIDE = b'author edit\n'


def _fixture_git(*args, data=None):
    return subprocess.run(
        ['git', '--literal-pathspecs', '-c', 'user.name=Fixture',
         '-c', 'user.email=fixture@example.invalid', '-c', 'core.hooksPath=/dev/null',
         '-c', 'maintenance.auto=false', *args],
        input=data, capture_output=True, check=True,
        env={'PATH': os.environ['PATH'], 'GIT_CONFIG_NOSYSTEM': '1',
             'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_NO_LAZY_FETCH': '1'},
    ).stdout


@pytest.fixture(scope='module')
def template(tmp_path_factory):
    root = tmp_path_factory.mktemp('repo')
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        _fixture_git('init', '--template=', '-b', 'fixture')
        Path('docs').mkdir()
        Path('docs/manual.md').write_bytes(b'original\n')
        Path('docs/guide.md').symlink_to('manual.md')
        for name in ['a.md', '-a.md', '*.md', '[a].md', '?.md', 'a space.md']:
            Path(name).write_bytes(b'original\n')
        Path('.gitignore').write_text('ignored.md\n')
        _fixture_git('add', '.')
        _fixture_git('commit', '-m', 'fixture')
    return root


@pytest.fixture
def repo(template, tmp_path, monkeypatch):
    shutil.copytree(template, tmp_path, symlinks=True, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def tracked_link(repo):
    manual = Path('docs/manual.md')
    manual.write_bytes(DIRTY_GUIDE)
    return manual


def test_tracked_link(tracked_link):
    result = select('docs/guide.md')
    assert (result['decision'], result['destination']) == ('COPY', 'docs/guide.ste.md')
    assert tracked_link.read_bytes() == DIRTY_GUIDE


@pytest.fixture(params=['*.md', '?.md', '[a].md', '-a.md', 'a space.md'])
def dirty_literal(request, repo):
    Path(request.param).write_bytes(DIRTY_GUIDE)
    return request.param


def test_literal(dirty_literal):
    assert select(dirty_literal)['decision'] == 'COPY'


@pytest.fixture
def state(request, repo, monkeypatch):
    case = request.param
    path = Path('a.md')
    trap = Path('trap')
    if case == 'clean':
        Path('a.ste.md').touch()
        monkeypatch.setenv('GIT_DIR', '/nonexistent')
        monkeypatch.setenv('GIT_INDEX_FILE', '/nonexistent')
    elif case == 'nested':
        monkeypatch.chdir('docs')
        path = Path('manual.md')
    elif case in ('dirty', 'staged', 'occupied'):
        path.write_bytes(DIRTY_GUIDE)
        if case == 'staged':
            _fixture_git('add', 'a.md')
        if case == 'occupied':
            Path('a.ste.md').symlink_to('missing')
    elif case == 'staged-mode':
        _fixture_git('update-index', '--chmod=+x', 'a.md')
        path.chmod(0o755)
    elif case == 'mode':
        path.chmod(0o755)
    elif case == 'hard':
        Path('alias').hardlink_to(path)
    elif case == 'normalized':
        Path('.gitattributes').write_text('a.md text eol=crlf\n')
        path.write_bytes(b'original\r\n')
        assert not _fixture_git('diff', '--', 'a.md')
    elif case == 'trap':
        Path('.gitattributes').write_text('a.md filter=trap\n')
        with Path('.git/config').open('a') as config:
            config.write('[filter "trap"]\n clean = touch trap && cat\n'
                         '[core]\n fsmonitor = touch trap && echo\n')
        path.write_bytes(DIRTY_GUIDE)
    elif case in ('untracked', 'ignored'):
        path = Path(case + '.md')
        path.touch()
    elif case in ('link', 'wrong-type'):
        path.unlink()
        path.symlink_to('docs/manual.md')
        if case == 'link':
            _fixture_git('rm', '--cached', 'a.md')
    elif case == 'was-link':
        path = Path('docs/guide.md')
        path.unlink()
        path.touch()
    elif case == 'no-repo':
        Path('.git').rename('old')
        path.touch()
    elif case == 'missing':
        monkeypatch.setenv('PATH', '/nonexistent')
    elif case == 'bare':
        monkeypatch.chdir('.git')
        path.touch()
    elif case == 'broken':
        Path('.git').rename('old')
        Path('.git').write_text('gitdir: missing\n')
    elif case == 'index':
        Path('.git/index').write_bytes(b'bad')
    elif case == 'bad-head':
        Path('.git/refs/heads/fixture').write_text('f' * 40 + '\n')
    elif case == 'unborn':
        _fixture_git('symbolic-ref', 'HEAD', 'refs/heads/new')
    elif case in ('skip-worktree', 'assume-unchanged'):
        _fixture_git('update-index', '--' + case, 'a.md')
    elif case in ('conflict', 'link-conflict'):
        if case == 'link-conflict':
            path = Path('docs/guide.md')
        mode, oid, *_ = _fixture_git('ls-files', '-s', '--', str(path)).split()
        record = b'%s %s 2\t%s\n' % (mode, oid, bytes(path))
        _fixture_git('rm', '--cached', str(path))
        _fixture_git('update-index', '--index-info', data=record)
    else:
        pytest.fail(case)
    return SimpleNamespace(path=str(path), trap=trap)


@pytest.mark.parametrize('state, expected, destination', [
    ('clean', 'IN_PLACE', 'a.md'), ('nested', 'IN_PLACE', 'manual.md'),
    ('ignored', 'COPY', 'ignored.ste.md'), ('untracked', 'COPY', 'untracked.ste.md'),
    *((case, 'COPY', 'a.ste.md') for case in (
        'dirty', 'staged', 'staged-mode', 'mode', 'hard', 'normalized', 'trap',
        'link', 'unborn', 'no-repo')),
    *((case, 'STOP', None) for case in (
        'missing', 'broken', 'bare', 'index', 'bad-head', 'occupied', 'conflict',
        'link-conflict', 'skip-worktree', 'assume-unchanged', 'wrong-type', 'was-link')),
], indirect=['state'])
def test_state(state, expected, destination):
    result = select(state.path)
    assert (result['decision'], result['destination']) == (expected, destination)
    assert not state.trap.exists()


def test_git_isolation(repo, monkeypatch):
    run = subprocess.run
    monkeypatch.setenv('GIT_PROXY_COMMAND', 'unexpected')

    def observe(args, **kwargs):
        env = kwargs['env']
        assert 'GIT_PROXY_COMMAND' not in env
        assert env['GIT_TERMINAL_PROMPT'] == '0'
        assert env['GIT_ALLOW_PROTOCOL'] == ''
        assert {'--no-lazy-fetch', '--no-optional-locks', 'core.fsmonitor=false'} <= set(args)
        assert 'status' not in args and 'diff' not in args
        return run(args, **kwargs)

    monkeypatch.setattr(subprocess, 'run', observe)
    assert select('a.md')['decision'] == 'IN_PLACE'


@pytest.mark.parametrize('command', ['ls-files', 'ls-tree', 'cat-file', 'bad-stage'])
def test_git_unexpected_output(repo, command, monkeypatch):
    run = subprocess.run

    def corrupt(args, **kwargs):
        result = run(args, **kwargs)
        if command == 'bad-stage' and 'ls-files' in args:
            result.stdout = result.stdout.replace(b' 0\t', b' 2\t')
        elif command in args:
            result.stdout *= 2
        return result

    monkeypatch.setattr(subprocess, 'run', corrupt)
    assert select('a.md')['decision'] == 'STOP'


def test_git_missing_commit_on_link(tracked_link):
    Path('.git/refs/heads/fixture').write_text('f' * 40 + '\n')
    assert select('docs/guide.md')['decision'] == 'STOP'


def test_git_ancestor_access_denied(repo, monkeypatch):
    lstat = Path.lstat
    marker = Path.cwd() / '.git'

    def deny_marker(path):
        if path == marker:
            raise PermissionError
        return lstat(path)

    monkeypatch.setattr(Path, 'lstat', deny_marker)
    result = select('docs/manual.md')
    assert (result['decision'], result['destination']) == ('STOP', None)
