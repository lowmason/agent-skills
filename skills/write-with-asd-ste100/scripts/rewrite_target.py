# /// script
# requires-python = '>=3.11'
# dependencies = []
# ///
"""Read-only destination checks for document rewrites in a trusted directory."""

from contextlib import ExitStack, contextmanager
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import stat
import sys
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
    directories = (*Path.cwd().parts, *parts[:-1])
    if (parts[-1].casefold() == 'skill.md'
            or any(p.casefold() in ('agents', 'commands') for p in directories)):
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


def _sibling(path):
    stem, ext = os.path.splitext(path)
    return stem + '.ste' + ext


def copy_path(path: str) -> str:
    """Require an absent sibling, including absence of dangling symlinks."""
    with _scope() as (walk, _):
        parts = _parts(path)
        _protect(parts)
        parent = walk(parts[:-1])
        sibling = _sibling(path)
        try:
            os.lstat(os.path.basename(sibling), dir_fd=parent)
        except FileNotFoundError:
            return sibling
        raise Unsafe('occupied sibling')


def _git(directory, *args, allowed=(0,), stderr=b''):
    with open(os.devnull, 'rb') as empty:
        result = subprocess.run(
            ['git', '--literal-pathspecs', '--no-optional-locks', '--no-lazy-fetch',
             '--no-replace-objects', '-c', 'core.fsmonitor=false', *args],
            cwd=directory, stdin=empty, capture_output=True,
            env={'PATH': os.environ.get('PATH', os.defpath), 'LC_ALL': 'C',
                 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
                 'GIT_TERMINAL_PROMPT': '0', 'GIT_ALLOW_PROTOCOL': ''},
        )
    if result.returncode not in allowed or result.stderr != stderr:
        raise Unsafe('git check failed')
    return result


def _exists(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def _worktree(directory):
    for parent in (directory, *directory.parents):
        marker = parent / '.git'
        if _exists(marker):
            if marker.is_symlink() or not (marker.is_file() or marker.is_dir()):
                raise Unsafe('invalid repository')
            return parent
        if parent.name == '.git' or (_exists(parent / 'HEAD') and (
                _exists(parent / 'objects') or _exists(parent / 'refs'))):
            raise Unsafe('possible bare repository')
    return None


def _head(directory, width):
    result = _git(directory, 'rev-parse', '--verify', '--quiet', 'HEAD^{commit}', allowed=(0, 1))
    if result.returncode == 0:
        if not re.fullmatch(rb'[0-9a-f]{%d}\n' % width, result.stdout):
            raise Unsafe('invalid head')
        return result.stdout[:-1].decode(), None
    ref = _git(directory, 'symbolic-ref', 'HEAD').stdout
    if result.stdout or not re.fullmatch(rb'refs/heads/[^\n]+\n', ref):
        raise Unsafe('uncertain head')
    name = ref[:-1].decode()
    if _git(directory, 'show-ref', '--exists', name, allowed=(2,),
            stderr=b'error: reference does not exist\n').stdout:
        raise Unsafe('uncertain branch')
    return None, name


def _record(raw, name, width, *, index):
    if not raw:
        return None
    prefix = rb'H (100644|100755|120000) ' if index else rb'(100644|100755|120000) blob '
    suffix = rb' 0' if index else b''
    match = re.fullmatch(prefix + rb'([0-9a-f]{%d})' % width + suffix
                         + b'\t' + re.escape(os.fsencode(name)) + b'\0', raw)
    if not match:
        raise Unsafe('unexpected git entry')
    return tuple(field.decode() for field in match.groups())


def _git_decision(source):
    path = Path(source.path).absolute()
    directory, name = path.parent, path.name
    root = _worktree(directory)
    if root is None:
        if not _git(directory, '--version').stdout.startswith(b'git version '):
            raise Unsafe('git unavailable')
        return False, ('outside repository',)
    metadata = _git(directory, 'rev-parse', '--show-toplevel', '--absolute-git-dir',
                    '--is-inside-work-tree', '--show-object-format').stdout
    fields = metadata.split(b'\n')
    if (len(fields) != 5 or fields[0] != bytes(root) or not fields[1].startswith(b'/')
            or fields[2] != b'true' or fields[3] not in (b'sha1', b'sha256') or fields[4]):
        raise Unsafe('invalid worktree')
    algorithm = fields[3].decode()
    digest = source.git_sha1 if algorithm == 'sha1' else source.git_sha256
    width = len(digest)
    head, unborn = _head(directory, width)
    raw = _git(directory, 'ls-files', '-v', '--stage', '-z', '--', name).stdout
    index = _record(raw, name, width, index=True)
    facts = (metadata.decode(), head, unborn, index)
    if index is None:
        return False, facts
    mode, oid = index
    if (mode == '120000') != source.is_link:
        raise Unsafe('index type mismatch')
    if source.is_link:
        return False, facts
    tree = None
    if head:
        raw = _git(directory, 'ls-tree', '-z', head, '--', name).stdout
        tree = _record(raw, name, width, index=False)
    blob = _git(directory, 'cat-file', 'blob', oid).stdout
    header = f'blob {len(blob)}\0'.encode()
    if hashlib.new(algorithm, header + blob, usedforsecurity=False).hexdigest() != oid:
        raise Unsafe('invalid blob')
    actual_mode = '100755' if source.entry.mode & stat.S_IXUSR else '100644'
    clean = index == tree == (actual_mode, digest) and source.entry.nlink == 1
    return clean, (*facts, tree)


def _select(source):
    clean, facts = _git_decision(source)
    destination = source.path if clean else copy_path(source.path)
    return {
        'decision': 'IN_PLACE' if clean else 'COPY',
        'source': source.path,
        'destination': destination,
        'reason': 'clean tracked file' if clean else 'preserve original',
    }, facts


def select(path: str) -> dict:
    try:
        result, _ = _select(inspect_source(path))
        return result
    except (Unsafe, OSError, UnicodeError):
        return {'decision': 'STOP', 'source': path, 'destination': None,
                'reason': 'check failed'}


def _fingerprint(value):
    canonical = json.dumps(value, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('ascii')).hexdigest()


def _decision(path, expected):
    source = inspect_source(path)
    result, git = _select(source)
    if (result, git) != _select(source) or source != inspect_source(path):
        raise Unsafe('changed during selection')
    if result['decision'] == 'COPY':
        copy_path(path)
    result['source_fingerprint'] = _fingerprint(asdict(source))
    result['fingerprint'] = _fingerprint((result, git))
    if expected is not None and expected != result['fingerprint']:
        raise Unsafe('stale decision')
    return result


def _copy_facts(source):
    with _scope() as (walk, _):
        parts = _parts(_sibling(source.path))
        info = _facts(os.lstat(parts[-1], dir_fd=walk(parts[:-1])))
        if not stat.S_ISREG(info.mode) or info.nlink != 1:
            raise Unsafe('unsafe copy')
        for original in (source.entry, source.target):
            if (info.dev, info.ino) == (original.dev, original.ino):
                raise Unsafe('aliased copy')
        return info


def _preserved(path, expected):
    source = inspect_source(path)
    copy = _copy_facts(source)
    return (_fingerprint(asdict(source)) == expected
            and source == inspect_source(path)
            and copy == _copy_facts(source))


def main(argv: list[str]) -> int:
    """Print one decision or a verification-only status. Never write a file."""
    verify = argv[:1] == ['--verify-copy']
    path = argv[-1] if len(argv) >= 2 and argv[-2] == '--' else None
    try:
        if path is None:
            raise Unsafe('missing path')
        if len(argv) == 2:
            expected = None
        elif (len(argv) == 4 and argv[0] in ('--expect', '--verify-copy')
              and re.fullmatch('[0-9a-f]{64}', argv[1])):
            expected = argv[1]
        else:
            raise Unsafe('invalid arguments')
        if verify:
            if not _preserved(path, expected):
                raise Unsafe('preservation failed')
            output = {'preserved': True}
        else:
            output = _decision(path, expected)
    except (ValueError, OSError, NotImplementedError):
        output = {'preserved': False} if verify else {
            'decision': 'STOP', 'source': path, 'destination': None,
            'reason': 'check failed', 'fingerprint': None, 'source_fingerprint': None,
        }
        print(json.dumps(output))
        return 2
    print(json.dumps(output))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
