import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def log(tmp_path):
    tmp_path.chmod(0o700)
    return tmp_path / 'attempts.jsonl'


def test_private_durable_attempts(log):
    from attempts import Recorder

    recorder = Recorder(log, 'synthetic')
    assert log.stat().st_mode & 0o777 == 0o600
    with pytest.raises(FileExistsError):
        Recorder(log, 'synthetic')
    expected = []
    for tool in ('exec', 'embedded\nprivate text'):
        recorder.record(tool)
        expected.append(dict(model='synthetic', count=len(expected) + 1,
                             tool_sha256=hashlib.sha256(tool.encode()).hexdigest()))
        assert list(map(json.loads, log.read_text().splitlines())) == expected
    assert recorder.finish() == expected
    with pytest.raises(ValueError):
        recorder.record('again')


def test_silence_is_only_an_empty_list(log):
    from attempts import Recorder

    assert Recorder(log, 'synthetic').finish() == []


@pytest.mark.parametrize('change', ['truncate', 'replace', 'edit', 'append'])
def test_integrity(log, change):
    from attempts import Recorder

    recorder = Recorder(log, 'synthetic')
    recorder.record('test')
    data = log.read_bytes()
    if change == 'replace':
        log.unlink()
        log.write_bytes(data)
        log.chmod(0o600)
    else:
        log.write_bytes({'truncate': b'', 'edit': data.upper(), 'append': data * 2}[change])
    with pytest.raises(ValueError):
        recorder.finish()


def hook(log, payload):
    result = subprocess.run([sys.executable, str(Path(__file__).with_name('attempts.py')), str(log)],
                            input=payload, text=True, capture_output=True)
    assert result.returncode == 2
    assert not result.stdout and 'sensitive' not in result.stderr


def test_hook_denies_and_records_even_malformed_input(log):
    hook(log, '{"tool_name":"exec","tool_input":"sensitive"}')
    hook(log, 'sensitive')
    hook(log, '{}')
    rows = list(map(json.loads, log.read_text().splitlines()))
    assert rows == [dict(count=1, tool_sha256=hashlib.sha256(b'exec').hexdigest()),
                    dict(count=2, tool_sha256=None), dict(count=3, tool_sha256=None)]
    assert log.stat().st_mode & 0o777 == 0o600


def test_unprotected_parent_or_link_blocks(log):
    from attempts import Recorder

    log.parent.chmod(0o755)
    with pytest.raises(ValueError):
        Recorder(log, 'synthetic')
    hook(log, '{}')
    assert not log.exists()
    log.parent.chmod(0o700)
    target = log.with_name('target')
    target.touch(mode=0o600)
    log.symlink_to(target)
    hook(log, '{}')
    assert target.read_bytes() == b''


def test_failed_sync_invalidates_recording(log, monkeypatch):
    import os
    from attempts import Recorder

    def fail_sync(fd):
        raise OSError('sync failed')

    recorder = Recorder(log, 'synthetic')
    monkeypatch.setattr(os, 'fsync', fail_sync)
    with pytest.raises(OSError):
        recorder.record('exec')
    with pytest.raises(ValueError):
        recorder.finish()
