"""Read-only destination checks for document rewrites in a trusted directory."""

from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import hashlib
import os
import stat
from typing import NamedTuple
import unicodedata


class Unsafe(ValueError):
    """A check failed or the path is outside the rewrite policy."""


class FileFacts(NamedTuple):
    dev: int
    ino: int
    mode: int
    nlink: int
    size: int
    ctime_ns: int
    mtime_ns: int


def _facts(info):
    return FileFacts(info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
                     info.st_size, info.st_ctime_ns, info.st_mtime_ns)


@dataclass(frozen=True)
class Source:
    path: str
    parents: tuple[tuple[int, int], ...]
    entry: FileFacts
    link_text: str | None
    target: FileFacts
    digest: str
    git_sha1: str
    git_sha256: str

    @property
    def is_link(self):
        return self.link_text is not None


def _parts(path, *, link=False):
    if not path or path.startswith('/') or path.split('/')[-1] in ('', '.', '..'):
        raise Unsafe('invalid path')
    if any(unicodedata.category(c) in ('Cc', 'Cs', 'Cf') for c in path):
        raise Unsafe('ambiguous name')
    if os.fsencode(path) != path.encode('utf-8'):
        raise Unsafe('ambiguous encoding')
    parts = [p for p in path.split('/') if p not in ('', '.')]
    if not link and '..' in parts:
        raise Unsafe('parent traversal')
    return parts


def _protect(parts):
    if (parts[-1].casefold() == 'skill.md'
            or any(p.casefold() in ('agents', 'commands') for p in parts[:-1])):
        raise Unsafe('protected definition')


@contextmanager
def _scope():
    if os.name != 'posix':
        raise Unsafe('unsupported platform')
    try:
        with ExitStack() as stack:
            directories = []

            def enter(parent, name):
                info = os.lstat(name, dir_fd=parent)
                if not stat.S_ISDIR(info.st_mode):
                    raise Unsafe('unsafe parent')
                fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                             dir_fd=parent)
                stack.callback(os.close, fd)
                if not os.path.samestat(info, os.fstat(fd)):
                    raise Unsafe('parent changed')
                directories.append((parent, name, info))
                return fd

            root = enter(None, '.')

            def walk(parts):
                fd = root
                for part in parts:
                    fd = enter(fd, part)
                return fd

            yield walk, directories
            for parent, name, info in directories:
                if not os.path.samestat(info, os.lstat(name, dir_fd=parent)):
                    raise Unsafe('parent changed')
    except (OSError, UnicodeError, AttributeError, NotImplementedError) as exc:
        raise Unsafe('filesystem check failed') from exc


def _digests(parent, name, expected):
    if not stat.S_ISREG(expected.mode):
        raise Unsafe('not regular')
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(name, flags, dir_fd=parent)
    try:
        if _facts(os.fstat(fd)) != expected:
            raise Unsafe('source replaced')
        header = f'blob {expected.size}\0'.encode()
        hashes = (hashlib.sha256(), hashlib.sha1(header, usedforsecurity=False),
                  hashlib.sha256(header))
        size = 0
        while chunk := os.read(fd, 128 * 1024):
            size += len(chunk)
            for digest in hashes:
                digest.update(chunk)
        if size != expected.size or _facts(os.fstat(fd)) != expected:
            raise Unsafe('source changed')
        return tuple(digest.hexdigest() for digest in hashes)
    finally:
        os.close(fd)


def inspect_source(path: str) -> Source:
    """Inspect one literal entry, following at most one scoped relative link."""
    with _scope() as (walk, directories):
        parts = _parts(path)
        _protect(parts)
        parent = walk(parts[:-1])
        entry = _facts(os.lstat(parts[-1], dir_fd=parent))
        link_text = None
        target = entry
        target_parent, name = parent, parts[-1]
        if stat.S_ISLNK(entry.mode):
            link_text = os.readlink(name, dir_fd=parent)
            relative = _parts(link_text, link=True)
            # Validate directories before cancelling '..', including symlinks.
            resolved = parts[:-1]
            for part in relative[:-1]:
                if part == '..':
                    if not resolved:
                        raise Unsafe('link escapes root')
                    walk(resolved)
                    resolved.pop()
                else:
                    resolved.append(part)
            name = relative[-1]
            _protect([*resolved, name])
            target_parent = walk(resolved)
            target = _facts(os.lstat(name, dir_fd=target_parent))
        digests = _digests(target_parent, name, target)
        if (_facts(os.lstat(name, dir_fd=target_parent)) != target
                or _facts(os.lstat(parts[-1], dir_fd=parent)) != entry):
            raise Unsafe('entry changed')
        parents = tuple((s.st_dev, s.st_ino) for _, _, s in directories)
        return Source(path, parents, entry, link_text, target, *digests)


def copy_path(path: str) -> str:
    """Require an absent sibling, including absence of dangling symlinks."""
    with _scope() as (walk, _):
        parts = _parts(path)
        _protect(parts)
        parent = walk(parts[:-1])
        stem, ext = os.path.splitext(path)
        sibling = stem + '.ste' + ext
        try:
            os.lstat(os.path.basename(sibling), dir_fd=parent)
        except FileNotFoundError:
            return sibling
        raise Unsafe('occupied sibling')
