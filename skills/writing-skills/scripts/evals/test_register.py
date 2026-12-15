"""skills/writing-skills/scripts/evals/ registration tests: the record history and the committed-at-HEAD check."""

import json
import subprocess
from datetime import date

import pytest

import register
from conftest import build_suite

TODAY = date(2026, 12, 15)
GIT = ('git', '-c', 'user.name=Test', '-c', 'user.email=test@example.com')


def _git(repo, *args):
    subprocess.run([*GIT, *args], cwd=repo, check=True, capture_output=True)


def _repo_with_suite(tmp_path):
    suite_dir = build_suite(tmp_path)
    _git(tmp_path, 'init', '-q')
    _git(tmp_path, 'add', '-A')
    _git(tmp_path, 'commit', '-q', '-m', 'suite')
    return suite_dir


def _commit(repo, message='change'):
    _git(repo, 'add', '-A')
    _git(repo, 'commit', '-q', '-m', message)


def test_check_refuses_with_no_record(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    with pytest.raises(register.RegisterError, match='no registration record'):
        register.check(suite_dir, tmp_path)


def test_check_refuses_an_uncommitted_record(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    with pytest.raises(register.RegisterError, match='registration.json is not committed at HEAD'):
        register.check(suite_dir, tmp_path)


def test_check_refuses_after_a_rule_edit(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    _commit(tmp_path)
    assert register.check(suite_dir, tmp_path)['round'] == 1
    (suite_dir / 'cases/K1/rule.txt').write_text('Pass when the reply is short.\n')
    _commit(tmp_path)
    with pytest.raises(register.RegisterError, match='suite changed since round 1'):
        register.check(suite_dir, tmp_path)


def test_check_refuses_when_the_suite_is_outside_the_repo(tmp_path):
    repo = tmp_path / 'repo'
    repo.mkdir()
    _git(repo, 'init', '-q')
    suite_dir = build_suite(tmp_path / 'elsewhere')
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    with pytest.raises(register.RegisterError, match='registration.json is not committed at HEAD'):
        register.check(suite_dir, repo)


def test_rounds_append_and_keep_earlier_records(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    first = register.append(suite_dir, '2.1.0', 'first', TODAY)
    with pytest.raises(register.RegisterError):
        register.append(suite_dir, '2.1.0', 'again', TODAY)
    (suite_dir / 'cases/K1/rule.txt').write_text('A corrected rule.\n')
    second = register.append(suite_dir, '2.1.1', 'rule fixed', date(2026, 12, 16))
    records = json.loads((suite_dir / 'registration.json').read_text())['records']
    assert [r['round'] for r in records] == [1, 2]
    assert records[0] == first
    assert records[1] == second
    assert first['suite_hash'] != second['suite_hash']
    assert second['date'] == '2026-12-16'
    assert set(first) == {'round', 'suite_hash', 'cli_version', 'date', 'note'}


def test_check_refuses_an_uncommitted_suite_edit(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    _commit(tmp_path)
    (suite_dir / 'cases/K1/rule.txt').write_text('An edit not yet committed.\n')
    with pytest.raises(register.RegisterError, match='registration.json is not committed at HEAD'):
        register.check(suite_dir, tmp_path)


def test_check_refuses_a_record_edited_after_the_commit(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    _commit(tmp_path)
    path = suite_dir / 'registration.json'
    path.write_text(path.read_text().replace('first', 'edited'))
    with pytest.raises(register.RegisterError, match='registration.json is not committed at HEAD'):
        register.check(suite_dir, tmp_path)


def test_check_returns_the_newest_record(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    (suite_dir / 'cases/K1/rule.txt').write_text('A corrected rule.\n')
    second = register.append(suite_dir, '2.1.1', 'rule fixed', TODAY)
    _commit(tmp_path)
    assert register.check(suite_dir, tmp_path) == second


def test_check_refuses_a_record_that_git_status_hides(tmp_path):
    suite_dir = _repo_with_suite(tmp_path)
    register.append(suite_dir, '2.1.0', 'first', TODAY)
    _commit(tmp_path)
    _git(tmp_path, 'update-index', '--assume-unchanged', 'suite/registration.json')
    path = suite_dir / 'registration.json'
    path.write_text(path.read_text().replace('first', 'edited'))
    with pytest.raises(register.RegisterError, match='registration.json is not committed at HEAD'):
        register.check(suite_dir, tmp_path)
