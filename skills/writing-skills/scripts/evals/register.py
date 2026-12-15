"""skills/writing-skills/scripts/evals/ registration: appends and checks the suite's round records in registration.json."""

import json
import subprocess
from datetime import date
from pathlib import Path

from suite import suite_hash

REGISTRATION_FILE = 'registration.json'
NOT_COMMITTED = 'registration.json is not committed at HEAD'


class RegisterError(Exception):
    pass


def _read(suite_dir: Path) -> list[dict]:
    path = Path(suite_dir) / REGISTRATION_FILE
    if not path.exists():
        return []
    return json.loads(path.read_text())['records']


def append(suite_dir: Path, cli_version: str, note: str, today: date) -> dict:
    suite_dir = Path(suite_dir)
    records = _read(suite_dir)
    current = suite_hash(suite_dir)
    if records and records[-1]['suite_hash'] == current:
        raise RegisterError(f'suite unchanged since round {records[-1]["round"]}')
    record = {'round': len(records) + 1, 'suite_hash': current, 'cli_version': cli_version,
              'date': today.isoformat(), 'note': note}
    records.append(record)
    (suite_dir / REGISTRATION_FILE).write_text(json.dumps({'records': records}, indent=2) + '\n')
    return record


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(['git', *args], cwd=repo, capture_output=True)


def _committed(suite_dir: Path, repo: Path) -> bool:
    try:
        rel_suite = suite_dir.resolve().relative_to(repo.resolve())
    except ValueError:
        return False
    shown = _git(repo, 'show', f'HEAD:{(rel_suite / REGISTRATION_FILE).as_posix()}')
    if shown.returncode != 0:
        return False
    if (suite_dir / REGISTRATION_FILE).read_bytes() != shown.stdout:
        return False
    status = _git(repo, 'status', '--porcelain', '--', str(rel_suite))
    return status.returncode == 0 and not status.stdout.strip()


def check(suite_dir: Path, repo: Path) -> dict:
    suite_dir, repo = Path(suite_dir), Path(repo)
    records = _read(suite_dir)
    if not records:
        raise RegisterError('no registration record')
    if not _committed(suite_dir, repo):
        raise RegisterError(NOT_COMMITTED)
    newest = records[-1]
    if newest['suite_hash'] != suite_hash(suite_dir):
        raise RegisterError(f'suite changed since round {newest["round"]}')
    return newest
