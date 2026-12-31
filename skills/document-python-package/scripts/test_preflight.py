'''Tests for preflight.py: stdlib and pytest only, no network.

The fetch tests clone a local bare repository through a file:// URL, so that
git applies --depth and --filter as it does against GitHub. PATH holds only a
link to git and a fake quarto, so a test can take Quarto away.
'''
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import preflight

GIT = shutil.which('git')
SLEEP = shutil.which('sleep')
STALL_S = 30  # longer than any timeout a test sets, so only the timeout ends the call
QUARTO_VERSION = '1.10.19'
TAG = 'v0.17.0'
NAMES = ('great-docs', 'configure-site', 'revise-docstrings', 'write-user-guide', 'author-skills')
STOP_FETCH = 'next: stop: fetching the official skills failed: '


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(['git', *args], cwd=cwd, check=True, capture_output=True,
                          text=True).stdout.strip()


def fake_quarto(bin_dir: Path, version: str) -> None:
    quarto = bin_dir / 'quarto'
    quarto.write_text(f'#!/bin/sh\necho {version}\n')
    quarto.chmod(0o755)


@pytest.fixture(autouse=True)
def pkg(tmp_path, monkeypatch):
    '''An empty package root as the working directory, a scratch cache, git
    with no user or system config, and a PATH of git and a fake quarto.'''
    root = tmp_path / 'pkg'
    root.mkdir()
    monkeypatch.chdir(root)
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('GIT_ALLOW_PROTOCOL', 'file')
    monkeypatch.setenv('XDG_CACHE_HOME', str(tmp_path / 'cache'))
    (tmp_path / 'gitconfig').write_text('')
    monkeypatch.setenv('GIT_CONFIG_GLOBAL', str(tmp_path / 'gitconfig'))
    monkeypatch.setenv('GIT_CONFIG_NOSYSTEM', '1')
    for role in ('AUTHOR', 'COMMITTER'):
        monkeypatch.setenv(f'GIT_{role}_NAME', 'Test')
        monkeypatch.setenv(f'GIT_{role}_EMAIL', 'test@example.com')
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    (bin_dir / 'git').symlink_to(GIT)
    fake_quarto(bin_dir, QUARTO_VERSION)
    monkeypatch.setenv('PATH', str(bin_dir))
    return root


@pytest.fixture
def bare(tmp_path) -> Path:
    '''A bare repository with an annotated tag v0.17.0 on a tree that holds
    skills/ and one file outside it.'''
    work = tmp_path / 'work'
    for name in NAMES:
        folder = work / 'skills' / name
        folder.mkdir(parents=True)
        (folder / 'SKILL.md').write_text(f'---\nname: {name}\n---\n')
    (work / 'README.md').write_text('outside skills/\n')
    git('init', '--quiet', '--initial-branch', 'main', cwd=work)
    git('add', '.', cwd=work)
    git('commit', '--quiet', '--message', 'skills', cwd=work)
    git('tag', '--annotate', TAG, '--message', TAG, cwd=work)
    (tmp_path / 'expected').write_text(git('rev-parse', 'HEAD', cwd=work))
    remote = tmp_path / 'remote.git'
    git('clone', '--quiet', '--bare', str(work), str(remote), cwd=tmp_path)
    git('config', 'uploadpack.allowFilter', 'true', cwd=remote)
    return remote


def lock(root: Path, version: str | None) -> None:
    '''Write root/uv.lock; None leaves great-docs out of it.'''
    entries = ['[[package]]\nname = "polars"\nversion = "1.0.0"\n']
    if version is not None:
        entries.append(f'[[package]]\nname = "great-docs"\nversion = "{version}"\n')
    (root / 'uv.lock').write_text('version = 1\n\n' + '\n'.join(entries))


def cache_dir(tmp_path: Path) -> Path:
    return tmp_path / 'cache' / 'agent-skills' / 'great-docs' / '0.17.0'


def report(version: str = 'none', in_range: str = 'none', layout: str = 'none', config: str = 'none',
           quarto: str = QUARTO_VERSION, skills: str = 'none', step: str = 'pin') -> list[str]:
    return [f'great-docs: {version}', 'range: >=0.17.0,<0.18', f'in-range: {in_range}',
            f'layout: {layout}', f'config: {config}', f'quarto: {quarto}', f'skills: {skills}',
            f'next: {step}']


def run(capsys, *argv: str) -> tuple[int, list[str]]:
    code = preflight.main(list(argv))
    return code, capsys.readouterr().out.splitlines()


@pytest.mark.parametrize(('version', 'expected'), [
    ('0.16.9', False), ('0.17.0', True), ('0.17.5', True), ('0.18.0', False),
    ('0.18.0rc1', False), ('0.17.1.dev0', False), ('0.17.1+local', False),
])
def test_only_a_final_release_inside_the_range_passes(version, expected):
    assert preflight.in_range(version) is expected


def test_no_lock_gives_pin(capsys):
    assert run(capsys) == (0, report())


def test_a_lock_without_great_docs_gives_pin(pkg, capsys):
    lock(pkg, None)
    assert run(capsys) == (0, report())


def test_a_version_outside_the_range_stops(pkg, capsys):
    lock(pkg, '0.18.0')
    assert run(capsys) == (1, report(
        version='0.18.0', in_range='no',
        step='stop: great-docs 0.18.0 is outside >=0.17.0,<0.18; pin it back into the range and run uv lock'))


@pytest.mark.parametrize(('files', 'expected'), [
    ([], ('none', [])),
    (['great-docs.yml'], ('root', ['great-docs.yml'])),
    (['docs/great-docs.yml'], ('docs', ['docs/great-docs.yml'])),
    (['great-docs.yml', 'docs/great-docs.yml'], ('both', ['great-docs.yml', 'docs/great-docs.yml'])),
])
def test_the_config_layout(pkg, files, expected):
    for rel in files:
        (pkg / rel).parent.mkdir(parents=True, exist_ok=True)
        (pkg / rel).write_text('parser: numpy\n')
    assert preflight.config_layout(pkg) == expected


@pytest.mark.parametrize(('files', 'layout'), [
    (['docs/great-docs.yml'], 'docs'),
    (['great-docs.yml', 'docs/great-docs.yml'], 'both'),
])
def test_a_docs_or_both_layout_stops_with_the_paths(pkg, capsys, files, layout):
    for rel in files:
        (pkg / rel).parent.mkdir(parents=True, exist_ok=True)
        (pkg / rel).write_text('parser: numpy\n')
    config = ', '.join(files)
    assert run(capsys) == (1, report(
        layout=layout, config=config,
        step=f'stop: config layout {layout} ({config}) is not supported; '
             'great-docs 0.17.x reads great-docs.yml at the project root'))


def test_a_fresh_fetch_writes_source_with_the_tag_commit(pkg, tmp_path, bare, capsys):
    lock(pkg, '0.17.0')
    cache = cache_dir(tmp_path)
    assert run(capsys, '--remote', bare.as_uri()) == (0, report(
        version='0.17.0', in_range='yes', skills=str(cache / 'skills'), step='init'))
    commit = (tmp_path / 'expected').read_text()
    assert commit != git('rev-parse', TAG, cwd=bare)  # the tag is annotated
    source = (cache / 'SOURCE').read_text().splitlines()
    assert source[:2] == [f'tag: {TAG}', f'commit: {commit}']
    assert re.fullmatch(r'fetched: \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', source[2])
    assert len(source) == 3
    assert (cache / 'skills' / 'great-docs' / 'SKILL.md').is_file()
    assert sorted(p.name for p in cache.iterdir()) == ['MANIFEST.json', 'SOURCE', 'skills']
    assert json.loads((cache / 'MANIFEST.json').read_bytes()) == manifest(tmp_path, bare)


def manifest(tmp_path, bare):
    files = [f'skills/{name}/SKILL.md' for name in NAMES]
    return {
        'remote_sha256': hashlib.sha256(bare.as_uri().encode()).hexdigest(),
        'tag': TAG,
        'commit': (tmp_path / 'expected').read_text(),
        'files': {f: hashlib.sha256((tmp_path / 'work' / f).read_bytes()).hexdigest()
                  for f in files},
    }


@pytest.fixture
def cached(pkg, tmp_path, bare):
    lock(pkg, '0.17.0')
    cache = cache_dir(tmp_path)
    shutil.copytree(tmp_path / 'work' / 'skills', cache / 'skills')
    data = manifest(tmp_path, bare)
    (cache / 'SOURCE').write_text(
        f"tag: {TAG}\ncommit: {data['commit']}\nfetched: 2026-10-19T00:00:00Z\n")
    (cache / 'MANIFEST.json').write_text(json.dumps(data))
    return cache


@pytest.fixture
def offline(monkeypatch):
    monkeypatch.setattr(preflight, '_git', lambda *args: pytest.fail('unexpected Git call'))


def snapshot(root):
    return {p.relative_to(root): p.readlink() if p.is_symlink() else
            p.read_bytes() if p.is_file() else None for p in root.rglob('*')}


def assert_stops(cache, capsys, remote):
    before = snapshot(cache.parent)
    code, lines = run(capsys, '--remote', remote.as_uri())
    assert code == 1 and lines[-1].startswith(STOP_FETCH)
    assert snapshot(cache.parent) == before


def test_verified_hit_offline(pkg, cached, bare, capsys, offline):
    assert run(capsys, '--remote', bare.as_uri()) == (0, report(
        version='0.17.0', in_range='yes', skills=str(cached / 'skills'), step='init'))
    (pkg / 'great-docs.yml').write_text('parser: numpy\n')
    code, lines = run(capsys, '--remote', bare.as_uri())
    assert code == 0 and lines[-1] == 'next: ready'


def test_marker_only_stops(pkg, tmp_path, bare, capsys, offline):
    lock(pkg, '0.17.0')
    cache = cache_dir(tmp_path)
    (cache / 'skills').mkdir(parents=True)
    (cache / 'SOURCE').write_text('tag: v0.17.0\ncommit: abc\nfetched: 2026-10-19T00:00:00Z\n')
    assert_stops(cache, capsys, bare)


@pytest.mark.parametrize('name', NAMES)
@pytest.mark.parametrize('defect', ['absent', 'blank', 'unreadable', 'link', 'changed', 'directory'])
def test_invalid_cache_stops(cached, bare, capsys, offline, name, defect, monkeypatch):
    file = cached / 'skills' / name / 'SKILL.md'
    if defect == 'unreadable':
        read = Path.read_bytes

        def deny(path):
            if path == file:
                raise PermissionError
            return read(path)

        before = snapshot(cached.parent)
        with monkeypatch.context() as patch:
            patch.setattr(Path, 'read_bytes', deny)
            code, lines = run(capsys, '--remote', bare.as_uri())
        assert code == 1 and lines[-1].startswith(STOP_FETCH)
        assert snapshot(cached.parent) == before
        return
    if defect == 'link':
        file.symlink_to(file.rename(file.with_suffix('.original')))
    elif defect == 'absent':
        file.unlink()
    elif defect == 'directory':
        file.unlink()
        file.mkdir()
    elif defect == 'blank':
        file.write_text(' \n\t')
        data = json.loads((cached / 'MANIFEST.json').read_bytes())
        data['files'][f'skills/{name}/SKILL.md'] = hashlib.sha256(file.read_bytes()).hexdigest()
        (cached / 'MANIFEST.json').write_text(json.dumps(data))
    else:
        file.write_text('changed')
    assert_stops(cached, capsys, bare)


@pytest.mark.parametrize('path', ['.', 'skills', 'skills/great-docs', 'SOURCE', 'MANIFEST.json'])
def test_linked_path_stops(cached, bare, capsys, offline, path):
    entry = cached / path
    entry.symlink_to(entry.rename(entry.with_suffix('.original')))
    assert_stops(cached, capsys, bare)


@pytest.mark.parametrize('defect', [
    'legacy', 'duplicate-tag', 'bad-date', 'missing-date', 'short-id', 'wrong-id',
    'stale', 'malformed', 'duplicate-key', 'extra-file', 'missing-file', 'wrong-source',
])
def test_invalid_metadata(cached, bare, capsys, offline, defect, tmp_path):
    source = cached / 'SOURCE'
    record = cached / 'MANIFEST.json'
    data = json.loads(record.read_bytes())
    if defect == 'legacy':
        record.unlink()
    elif defect == 'duplicate-tag':
        source.write_text(source.read_text() + f'tag: {TAG}\n')
    elif defect == 'bad-date':
        source.write_text(source.read_text().replace('10-19', '02-31'))
    elif defect == 'missing-date':
        source.write_text(source.read_text().split('fetched')[0])
    elif defect == 'short-id':
        source.write_text(source.read_text().replace(data['commit'], 'abc'))
        data['commit'] = 'abc'
        record.write_text(json.dumps(data))
    elif defect == 'wrong-id':
        data['commit'] = '1' * 40
        record.write_text(json.dumps(data))
    elif defect == 'stale':
        for path in (source, record):
            path.write_text(path.read_text().replace(TAG, 'v0.17.1'))
    elif defect == 'malformed':
        record.write_text('{')
    elif defect == 'duplicate-key':
        record.write_text('{"tag": "wrong",' + record.read_text()[1:])
    elif defect == 'extra-file':
        data['files']['extra'] = '0' * 64
        record.write_text(json.dumps(data))
    elif defect == 'missing-file':
        data['files'].popitem()
        record.write_text(json.dumps(data))
    elif defect == 'wrong-source':
        bare = tmp_path / 'work'  # same annotated tag, different URI
    assert_stops(cached, capsys, bare)


@pytest.mark.parametrize('defect', ['wrong-tag', 'partial', 'link', 'materialized-link'])
def test_invalid_fresh_source_never_publishes(pkg, tmp_path, bare, capsys, defect):
    lock(pkg, '0.17.0')
    work = tmp_path / 'work'
    file = work / 'skills' / 'author-skills' / 'SKILL.md'
    if defect == 'partial':
        file.unlink()
    elif defect in ('link', 'materialized-link'):
        file.symlink_to(file.rename(file.with_suffix('.original')).name)
    else:
        (work / 'README.md').write_text('other commit')
    git('add', '.', cwd=work)
    git('commit', '-qm', 'new tree', cwd=work)
    if defect == 'wrong-tag':
        git('branch', TAG, cwd=work)
    else:
        git('tag', '-f', TAG, cwd=work)
    if defect == 'materialized-link':
        (tmp_path / 'gitconfig').write_text('[core]\nsymlinks = false\n')
    code, lines = run(capsys, '--remote', work.as_uri())
    assert code == 1 and lines[-1].startswith(STOP_FETCH)
    assert not cache_dir(tmp_path).exists()


def test_a_failed_clone_leaves_no_cache_folder(pkg, tmp_path, capsys):
    lock(pkg, '0.17.0')
    code, lines = run(capsys, '--remote', (tmp_path / 'no-such-remote.git').as_uri())
    assert code == 1
    assert lines[:-1] == report(version='0.17.0', in_range='yes')[:-1]
    assert lines[-1].startswith(STOP_FETCH)
    assert len(lines[-1]) > len(STOP_FETCH)  # git's error follows
    parent = cache_dir(tmp_path).parent
    assert (list(parent.iterdir()) if parent.exists() else []) == []


def test_git_missing_stops(pkg, tmp_path, capsys):
    lock(pkg, '0.17.0')
    (tmp_path / 'bin' / 'git').unlink()
    code, lines = run(capsys, '--remote', (tmp_path / 'no-such-remote.git').as_uri())
    assert (code, lines[-1]) == (1, f'{STOP_FETCH}git is not installed')


def test_a_stalled_git_stops_and_leaves_no_cache_folder(pkg, tmp_path, monkeypatch, capsys):
    lock(pkg, '0.17.0')
    stalled = tmp_path / 'bin' / 'git'
    stalled.unlink()
    stalled.write_text(f'#!/bin/sh\nexec {SLEEP} {STALL_S}\n')
    stalled.chmod(0o755)
    monkeypatch.setattr(preflight, 'GIT_TIMEOUT_S', 1)
    code, lines = run(capsys, '--remote', (tmp_path / 'no-such-remote.git').as_uri())
    assert (code, lines[-1]) == (1, f'{STOP_FETCH}git timed out after 1 s')
    parent = cache_dir(tmp_path).parent
    assert (list(parent.iterdir()) if parent.exists() else []) == []


def test_a_tag_without_skills_stops(pkg, tmp_path, capsys):
    lock(pkg, '0.17.0')
    work = tmp_path / 'work-no-skills'
    work.mkdir()
    (work / 'README.md').write_text('no skills/ here\n')
    git('init', '--quiet', '--initial-branch', 'main', cwd=work)
    git('add', '.', cwd=work)
    git('commit', '--quiet', '--message', 'no skills', cwd=work)
    git('tag', '--annotate', TAG, '--message', TAG, cwd=work)
    code, lines = run(capsys, '--remote', work.as_uri())
    assert (code, lines[-1]) == (1, f'{STOP_FETCH}tag {TAG} has no skills/ folder')
    assert list(cache_dir(tmp_path).parent.iterdir()) == []


def test_missing_source_stops_without_refetch(pkg, tmp_path, bare, capsys, offline):
    lock(pkg, '0.17.0')
    cache = cache_dir(tmp_path)
    cache.mkdir(parents=True)
    (cache / 'partial').write_text('left by an interrupted fetch\n')
    assert_stops(cache, capsys, bare)


def test_a_root_config_with_the_skills_cached_is_ready(pkg, tmp_path, bare, capsys):
    lock(pkg, '0.17.0')
    (pkg / 'great-docs.yml').write_text('parser: numpy\n')
    assert run(capsys, '--remote', bare.as_uri()) == (0, report(
        version='0.17.0', in_range='yes', layout='root', config='great-docs.yml',
        skills=str(cache_dir(tmp_path) / 'skills'), step='ready'))


def test_another_quarto_version_is_reported_and_does_not_stop(tmp_path, capsys):
    fake_quarto(tmp_path / 'bin', '1.9.0')
    assert run(capsys) == (0, report(quarto='1.9.0'))


def test_quarto_missing_stops_with_the_install_page(tmp_path, capsys):
    (tmp_path / 'bin' / 'quarto').unlink()
    assert run(capsys) == (1, report(
        quarto='missing', step='stop: quarto is missing; install it from https://quarto.org/docs/get-started/'))


def test_an_unsupported_layout_stops_before_a_missing_quarto(pkg, tmp_path, capsys):
    (pkg / 'docs').mkdir()
    (pkg / 'docs' / 'great-docs.yml').write_text('parser: numpy\n')
    (tmp_path / 'bin' / 'quarto').unlink()
    assert run(capsys) == (1, report(
        layout='docs', config='docs/great-docs.yml', quarto='missing',
        step='stop: config layout docs (docs/great-docs.yml) is not supported; '
             'great-docs 0.17.x reads great-docs.yml at the project root'))


def test_the_cache_defaults_to_the_home_cache(monkeypatch, tmp_path):
    expected = tmp_path / 'home' / '.cache' / 'agent-skills' / 'great-docs'
    monkeypatch.setenv('HOME', str(tmp_path / 'home'))
    monkeypatch.delenv('XDG_CACHE_HOME')
    assert preflight.cache_root() == expected
    monkeypatch.setenv('XDG_CACHE_HOME', '')
    assert preflight.cache_root() == expected


def test_dangling_version_stops(cached, bare, capsys, offline):
    cached.rename(cached.with_name('original'))
    cached.symlink_to('absent')
    assert_stops(cached, capsys, bare)


def test_copy_corruption_stops(pkg, bare, tmp_path, capsys, monkeypatch):
    lock(pkg, '0.17.0')
    copy = shutil.copytree

    def corrupt(src, dst, *args, **kwargs):
        result = copy(src, dst, *args, **kwargs)
        if Path(src).name == 'skills':
            (Path(dst) / 'great-docs' / 'SKILL.md').write_bytes(b'altered')
        return result

    monkeypatch.setattr(shutil, 'copytree', corrupt)
    code, lines = run(capsys, '--remote', bare.as_uri())
    assert code == 1 and lines[-1].startswith(STOP_FETCH)
    assert not cache_dir(tmp_path).exists()


@pytest.mark.parametrize('winner', ['valid', 'empty', 'partial', 'locked', 'rename-error'])
def test_publish_race(cached, bare, tmp_path, monkeypatch, capsys, winner):
    """Another publisher can finish while this invocation is acquiring the tag."""
    remote = bare.as_uri()
    dest = cached
    candidate = dest.rename(tmp_path / 'candidate')
    sibling = dest.with_name('0.17.1')
    sibling.mkdir()
    (sibling / 'notes').write_bytes(b'untouched')
    before = snapshot(sibling)
    boundary = dest.with_name('.0.17.0.lock')
    original_git = preflight._git
    winning_files = {}

    def race(*args):
        result = original_git(*args)
        if args[0] == 'clone':
            if winner == 'valid':
                candidate.rename(dest)
                (dest / 'notes').write_bytes(b'concurrent writer')
                winning_files.update(snapshot(dest))
            elif winner in ('empty', 'partial'):
                dest.mkdir()
                if winner == 'partial':
                    (dest / 'notes').write_bytes(b'incomplete')
            elif winner == 'locked':
                boundary.mkdir()
            else:
                monkeypatch.setattr(Path, 'rename', refuse_publication(dest))
        return result

    monkeypatch.setattr(preflight, '_git', race)
    code, lines = run(capsys, '--remote', remote)
    if winner == 'valid':
        assert code == 0 and lines[-1] == 'next: init'
        assert winning_files and snapshot(dest) == winning_files
    else:
        assert code == 1 and lines[-1].startswith(STOP_FETCH)
        if winner in ('empty', 'partial'):
            assert dest.is_dir()
            assert snapshot(dest) == ({} if winner == 'empty' else {Path('notes'): b'incomplete'})
        else:
            assert not dest.exists()
    assert boundary.exists() == (winner == 'locked')
    assert snapshot(sibling) == before


def refuse_publication(dest):
    rename = Path.rename

    def injected(path, target):
        if target == dest:
            raise OSError('simulated publication failure')
        return rename(path, target)

    return injected


@pytest.mark.parametrize('failure', ['invalid-winner', 'rename-error'])
def test_publish_cache_raises_fetch_error(cached, bare, monkeypatch, failure):
    dest = cached
    staged = dest.rename(dest.with_name('staged'))
    remote = bare.as_uri()
    assert preflight.validate_cache(staged, '0.17.0', remote) == staged / 'skills'
    sibling = dest.with_name('0.17.1')
    sibling.mkdir()
    (sibling / 'notes').write_bytes(b'untouched')
    other_version = snapshot(sibling)
    if failure == 'invalid-winner':
        dest.mkdir()
        (dest / 'notes').write_bytes(b'incomplete')
        competing_entry = snapshot(dest)
    else:
        monkeypatch.setattr(Path, 'rename', refuse_publication(dest))

    with pytest.raises(preflight.FetchError):
        preflight.publish_cache(staged, dest, '0.17.0', remote)

    if failure == 'invalid-winner':
        assert snapshot(dest) == competing_entry
    else:
        assert not dest.exists()
    assert snapshot(sibling) == other_version


@pytest.mark.parametrize('outcome', ['success', 'restored', 'backup-retained'])
def test_repair_preserves_prior(cached, bare, tmp_path, monkeypatch, capsys, outcome):
    """Simulate a maintainer's recovery entirely inside the disposable fixture."""
    remote = bare.as_uri()
    dest = cached
    assert preflight.validate_cache(dest, '0.17.0', remote) == dest / 'skills'
    (dest / 'notes').write_bytes(b'user work')
    (dest / 'SOURCE').write_bytes(b'partial')
    original = snapshot(dest)
    sibling = dest.with_name('0.17.1')
    sibling.mkdir()
    (sibling / 'notes').write_bytes(b'unrelated version')
    prior_sibling = snapshot(sibling)
    backup = dest.rename(dest.with_name(f'.preserved-{tmp_path.name}'))
    with monkeypatch.context() as context:
        if outcome != 'success':
            context.setattr(Path, 'rename', refuse_publication(dest))
        code, lines = run(capsys, '--remote', remote)
        if outcome == 'backup-retained':
            with pytest.raises(OSError, match='simulated publication failure'):
                backup.rename(dest)
    if outcome == 'success':
        assert code == 0 and lines[-1] == 'next: init'
        assert preflight.validate_cache(dest, '0.17.0', remote) == dest / 'skills'
    else:
        assert code == 1 and lines[-1].startswith(STOP_FETCH)
        assert not dest.exists()
        if outcome == 'restored':
            backup.rename(dest)
    assert snapshot(dest if outcome == 'restored' else backup) == original
    assert snapshot(sibling) == prior_sibling


@pytest.mark.parametrize('remote', ['./vendor.git', 'vendor.git'])
def test_relative_remote_is_bound_to_project(pkg, tmp_path, bare, capsys, monkeypatch, remote):
    other = tmp_path / 'other'
    other.mkdir()
    for root in (pkg, other):
        lock(root, '0.17.0')
        (root / 'great-docs.yml').write_text('parser: numpy\n')
    git('clone', '--quiet', '--bare', str(bare), 'vendor.git', cwd=pkg)
    work = tmp_path / 'work'
    (work / 'skills/great-docs/SKILL.md').write_text('different source\n')
    git('commit', '-am', 'other', cwd=work)
    git('tag', '-f', TAG, cwd=work)
    git('clone', '--quiet', '--bare', str(work), 'vendor.git', cwd=other)
    assert git('rev-parse', 'HEAD', cwd=work) != (tmp_path / 'expected').read_text()

    code, lines = run(capsys, '--remote', remote)
    assert code == 0 and lines[-1] == 'next: ready'
    before = snapshot(cache_dir(tmp_path))
    monkeypatch.setattr(preflight, '_git', lambda *args: pytest.fail('unexpected Git call'))
    assert run(capsys, '--remote', remote) == (code, lines)
    monkeypatch.chdir(other)
    code, lines = run(capsys, '--remote', remote)
    assert code == 1 and lines[-1].startswith(STOP_FETCH)
    assert snapshot(cache_dir(tmp_path)) == before
