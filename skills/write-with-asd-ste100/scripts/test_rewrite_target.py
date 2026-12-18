"""Filesystem checks for the document rewrite selector."""

import hashlib
import os
from pathlib import Path

import pytest

from rewrite_target import Unsafe, copy_path, inspect_source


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
