"""Operator-only attempt evidence. Neither log establishes event coverage.

Use a fresh, isolated operator directory per run. Keep controller and hook
logs separate. Never grant participants write access to either directory.
"""

import fcntl
import hashlib
import json
import os
import stat
import sys
from pathlib import Path


def _check(info, mode):
    if info.st_uid != os.geteuid() or info.st_mode != mode:
        raise ValueError('unsafe attempt log or directory')
    if stat.S_ISREG(mode) and info.st_nlink != 1:
        raise ValueError('linked attempt log')


def _open(path, exclusive):
    directory = os.open(path.parent, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        _check(os.fstat(directory), stat.S_IFDIR | 0o700)
        flags = os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
        fd = os.open(path.name, flags | (os.O_EXCL if exclusive else 0), 0o600,
                     dir_fd=directory)
    finally:
        os.close(directory)
    stream = os.fdopen(fd, 'a+b', buffering=0)
    try:
        _check(os.fstat(fd), stat.S_IFREG | 0o600)
        return stream
    except Exception:
        stream.close()
        raise


def _row(count, tool):
    digest = hashlib.sha256(tool.encode()).hexdigest() if tool else None
    return dict(count=count, tool_sha256=digest)


def _line(row):
    return (json.dumps(row) + '\n').encode()


def _append(stream, row):
    data = _line(row)
    if stream.write(data) != len(data):
        raise OSError('short attempt write')
    os.fsync(stream.fileno())


class Recorder:
    """Call record before denial. Any error invalidates evidence for the run."""

    def __init__(self, path, model):
        self._path = Path(path).absolute()
        self._model = model
        self._rows = []
        self._stream = _open(self._path, exclusive=True)

    def record(self, tool):
        row = dict(model=self._model, **_row(len(self._rows) + 1, tool))
        try:
            _append(self._stream, row)
        except Exception:
            self._stream.close()
            raise
        self._rows.append(row)

    def finish(self):
        with self._stream as stream:
            info = os.fstat(stream.fileno())
            _check(info, stat.S_IFREG | 0o600)
            _check(self._path.parent.lstat(), stat.S_IFDIR | 0o700)
            stream.seek(0)
            expected = b''.join(map(_line, self._rows))
            if (not os.path.samestat(info, self._path.lstat())
                    or stream.read(len(expected) + 1) != expected):
                raise ValueError('attempt log changed')
            return self._rows


def _hook():
    path = Path(sys.argv[1])
    if len(sys.argv) != 2 or not path.is_absolute():
        raise ValueError('expected an absolute hook log path')
    try:
        tool = json.load(sys.stdin).get('tool_name')
        row = _row(0, tool if isinstance(tool, str) else None)
    except (ValueError, AttributeError, RecursionError):
        row = _row(0, None)
    with _open(path, exclusive=False) as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        row['count'] = 1 + sum(1 for _ in stream)
        _append(stream, row)


if __name__ == '__main__':
    try:
        _hook()
    except Exception:
        print('Attempt recording failed. Stop the run.', file=sys.stderr)
    else:
        print('Tool use denied.', file=sys.stderr)
    sys.exit(2)
