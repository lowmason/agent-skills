#!/usr/bin/env python3
# /// script
# requires-python = '>=3.11'
# dependencies = []
# ///
'''Preflight for the document-python-package skill. Run it from a package root:

    uv run <this-skill-dir>/scripts/preflight.py

It reads the great-docs version that uv.lock pins and checks it against the
tested range. It finds where great-docs.yml sits and which Quarto is on PATH.
Then it fetches Posit's official Great Docs skills from the matching release
tag into a version-keyed cache. It prints one `key: value` line per fact and
a last `next:` line that names the next step: pin, init or ready. It exits 0
when the package is ready for that step, and 1 on a stop, where `next:` gives
the reason. --remote replaces the GitHub URL, so the tests can pass a local
repository.
'''
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib
from datetime import datetime, timezone
from pathlib import Path

REMOTE = 'https://github.com/posit-dev/great-docs'
PACKAGE = 'great-docs'
# The tested range: 0.17.0 included, 0.18.0 excluded. Only a final release
# (X.Y.Z, digits only) can fall inside it.
LOWEST = (0, 17, 0)
FIRST_EXCLUDED = (0, 18, 0)
RANGE = '>=0.17.0,<0.18'
FINAL_RELEASE_RE = re.compile(r'(\d+)\.(\d+)\.(\d+)')
CONFIG = 'great-docs.yml'
CONFIG_PATHS = {'root': CONFIG, 'docs': f'docs/{CONFIG}'}
QUARTO_INSTALL = 'https://quarto.org/docs/get-started/'
QUARTO_TIMEOUT_S = 60
GIT_TIMEOUT_S = 60
NONE = 'none'
STOP = 'stop: '
REQUIRED = ('great-docs', 'configure-site', 'revise-docstrings', 'write-user-guide', 'author-skills')


class FetchError(Exception):
    '''The official skills could not be fetched or verified.'''


def locked_version(root: Path) -> str | None:
    '''The great-docs version that root/uv.lock pins, or None.'''
    lock = root / 'uv.lock'
    if not lock.is_file():
        return None
    with lock.open('rb') as f:
        packages = tomllib.load(f).get('package', [])
    return next((p.get('version') for p in packages if p.get('name') == PACKAGE), None)


def in_range(version: str) -> bool:
    '''Whether version is a final release inside the tested range.'''
    m = FINAL_RELEASE_RE.fullmatch(version)
    return m is not None and LOWEST <= tuple(map(int, m.groups())) < FIRST_EXCLUDED


def config_layout(root: Path) -> tuple[str, list[str]]:
    '''The config layout (root, docs, both or none) and the config paths found.'''
    found = [name for name, rel in CONFIG_PATHS.items() if (root / rel).is_file()]
    if len(found) == len(CONFIG_PATHS):
        layout = 'both'
    else:
        layout = found[0] if found else NONE
    return layout, [CONFIG_PATHS[name] for name in found]


def quarto_version() -> str | None:
    '''The version that `quarto --version` prints, or None when Quarto is missing.'''
    quarto = shutil.which('quarto')
    if quarto is None:
        return None
    try:
        proc = subprocess.run([quarto, '--version'], capture_output=True, text=True,
                              timeout=QUARTO_TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired):
        return None
    words = proc.stdout.split()
    return words[0] if proc.returncode == 0 and words else None


def cache_root() -> Path:
    '''${XDG_CACHE_HOME:-~/.cache}/agent-skills/great-docs'''
    base = os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache'
    return Path(base) / 'agent-skills' / PACKAGE


def _git(*args: str) -> str:
    # GIT_TERMINAL_PROMPT=0: a bad URL fails at once instead of asking for a password.
    # The timeout turns a stalled connection into a stop instead of a hang.
    env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0'}
    try:
        proc = subprocess.run(['git', *args], capture_output=True, text=True, env=env,
                              timeout=GIT_TIMEOUT_S)
    except FileNotFoundError:
        raise FetchError('git is not installed') from None
    except subprocess.TimeoutExpired:
        raise FetchError(f'git timed out after {GIT_TIMEOUT_S} s') from None
    if proc.returncode != 0:
        raise FetchError(' '.join(proc.stderr.split()) or f'git exited {proc.returncode}')
    return proc.stdout.strip()


def _read_file(path: Path) -> bytes:
    if not stat.S_ISREG(path.lstat().st_mode):
        raise FetchError('expected a regular file')
    content = path.read_bytes()
    if not content.decode('utf-8').strip():
        raise FetchError('empty cache file')
    return content


def _require_directory(path: Path) -> None:
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise FetchError('expected a real directory')


def _source(remote: str) -> str:
    """Bind local paths to the caller without contacting the repository."""
    if not remote:
        raise FetchError('empty repository source')
    # Git treats a colon before the first slash as URL or scp-like syntax.
    if ':' in remote.partition('/')[0] or os.path.isabs(remote):
        return remote
    return str(Path(remote).absolute())


def _manifest(root: Path, tag: str, commit: str, remote: str) -> dict:
    _require_directory(root / 'skills')
    files = {}
    for name in REQUIRED:
        folder = root / 'skills' / name
        _require_directory(folder)
        path = folder / 'SKILL.md'
        files[path.relative_to(root).as_posix()] = hashlib.sha256(_read_file(path)).hexdigest()
    return {'remote_sha256': hashlib.sha256(_source(remote).encode()).hexdigest(),
            'tag': tag, 'commit': commit, 'files': files}


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise FetchError('duplicate metadata field')
    return fields


def validate_cache(dest: Path, version: str, remote: str) -> Path:
    """Detect local drift. Coordinated file and metadata replacement is undetectable."""
    try:
        _require_directory(dest)
        source = _read_file(dest / 'SOURCE').decode('utf-8')
        fields = _unique_fields([line.split(': ', 1) for line in source.splitlines()])
        tag = f'v{version}'
        if (not in_range(version) or fields.keys() != {'tag', 'commit', 'fetched'}
                or fields['tag'] != tag
                or not re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', fields['commit'])):
            raise FetchError('invalid release metadata')
        timestamp = '%Y-%m-%dT%H:%M:%SZ'
        if datetime.strptime(fields['fetched'], timestamp).strftime(timestamp) != fields['fetched']:
            raise FetchError('invalid fetch timestamp')
        manifest = json.loads(_read_file(dest / 'MANIFEST.json'), object_pairs_hook=_unique_fields)
        if manifest != _manifest(dest, tag, fields['commit'], remote):
            raise FetchError('cache does not match the expected source and files')
    except (OSError, ValueError, RecursionError) as exc:
        raise FetchError('incomplete or unreadable cache') from exc
    return dest / 'skills'


def fetch_skills(version: str, remote: str) -> Path:
    """The caller must authorize the source (including overrides) and locked release."""
    if not in_range(version):
        raise FetchError('unsupported release')
    dest = cache_root() / version
    try:
        remote = _source(remote)
        try:
            dest.lstat()
        except FileNotFoundError:
            return _fetch_missing(dest, version, remote)
        return validate_cache(dest, version, remote)
    except (OSError, UnicodeError) as exc:
        raise FetchError('could not read or write the skills cache') from exc


def _fetch_missing(dest: Path, version: str, remote: str) -> Path:
    parent = dest.parent
    parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f'.{version}-', dir=parent))
    tag = f'v{version}'
    try:
        repo, out = staging / 'repo', staging / 'out'
        _git('clone', '--quiet', '--depth', '1', '--filter=blob:none', '--sparse',
             '--branch', tag, remote, str(repo))
        _git('-C', str(repo), 'sparse-checkout', 'set', 'skills')
        if not (repo / 'skills').is_dir():
            raise FetchError(f'tag {tag} has no skills/ folder')
        commit = _git('-C', str(repo), 'rev-parse', 'HEAD')
        if commit != _git('-C', str(repo), 'rev-parse', '--verify', f'refs/tags/{tag}^{{commit}}'):
            raise FetchError('checkout does not match the release tag')
        # core.symlinks=false makes a Git link look like a regular text file.
        entries = _git('-C', str(repo), 'ls-tree', '-r', commit, '--', 'skills')
        if any(entry.startswith('120000 ') for entry in entries.splitlines()):
            raise FetchError('release contains a symbolic link')
        manifest = _manifest(repo, tag, commit, remote)
        for root, dirs, files in os.walk(repo / 'skills'):
            if any((Path(root) / name).is_symlink() for name in dirs + files):
                raise FetchError('release contains a symbolic link')
        out.mkdir()
        shutil.copytree(repo / 'skills', out / 'skills')
        fetched = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        (out / 'SOURCE').write_text(f'tag: {tag}\ncommit: {commit}\nfetched: {fetched}\n')
        (out / 'MANIFEST.json').write_text(json.dumps(manifest))
        return publish_cache(out, dest, version, remote)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def publish_cache(staged: Path, dest: Path, version: str, remote: str) -> Path:
    """Serialize first publication. A competing writer may have won during fetch."""
    validate_cache(staged, version, remote)
    lock = dest.with_name(f'.{dest.name}.lock')
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise FetchError('cache publication already in progress') from exc
    except OSError as exc:
        raise FetchError('cannot lock the skills cache') from exc

    try:
        try:
            dest.lstat()
        except FileNotFoundError:
            staged.rename(dest)
        else:
            return validate_cache(dest, version, remote)
    except OSError as exc:
        raise FetchError('cannot publish the skills cache') from exc
    finally:
        try:
            lock.rmdir()
        except OSError as exc:
            raise FetchError('cannot release the skills cache lock') from exc
    return dest / 'skills'


def next_step(layout: str, configs: list[str], quarto: str | None, version: str | None,
              remote: str) -> tuple[str, Path | None]:
    '''The `next:` value and the cached skills folder. Stops come first: an
    unsupported layout, then a missing Quarto. Then a missing pin, a version
    outside the range and a failed fetch, in that order.'''
    if layout not in ('root', NONE):
        return (f'{STOP}config layout {layout} ({", ".join(configs)}) is not supported; '
                f'great-docs 0.17.x reads {CONFIG} at the project root', None)
    if quarto is None:
        return f'{STOP}quarto is missing; install it from {QUARTO_INSTALL}', None
    if version is None:
        return 'pin', None
    if not in_range(version):
        return (f'{STOP}great-docs {version} is outside {RANGE}; '
                'pin it back into the range and run uv lock', None)
    try:
        skills = fetch_skills(version, remote)
    except FetchError as exc:
        return f'{STOP}fetching the official skills failed: {exc}', None
    return ('init' if layout == NONE else 'ready'), skills


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Preflight for the document-python-package skill.')
    parser.add_argument('--remote', default=REMOTE, help='the great-docs git repository to fetch from')
    args = parser.parse_args(argv)
    root = Path.cwd()
    version = locked_version(root)
    layout, configs = config_layout(root)
    quarto = quarto_version()
    step, skills = next_step(layout, configs, quarto, version, args.remote)
    facts = {
        'great-docs': version or NONE,
        'range': RANGE,
        'in-range': NONE if version is None else ('yes' if in_range(version) else 'no'),
        'layout': layout,
        'config': ', '.join(configs) or NONE,
        'quarto': quarto or 'missing',
        'skills': str(skills) if skills else NONE,
        'next': step,
    }
    for key, value in facts.items():
        print(f'{key}: {value}')
    return 1 if step.startswith(STOP) else 0


if __name__ == '__main__':
    sys.exit(main())
