"""skills/writing-skills/scripts/evals/ tests for suite.py: the loader and the suite hash."""

import pytest

import suite


def test_valid_suite_loads(tmp_path, make_suite):
    s = suite.load(make_suite(tmp_path))
    assert s.shape == 'decision' and s.control.name == 'control' and len(s.models) == 2
    assert s.cases[0].bar == suite.Bar(4, 5, False)
    assert s.panel == suite.Panel('claude-opus-5-5', 3, 1.00)
    assert s.cases[0].frame == s.dir / 'frame.txt'
    assert s.cases[0].graders == ('hand',)


@pytest.mark.parametrize('override, message', [
    ({'extra_key': 1}, 'unknown key extra_key'),
    ({'models': ['claude-opus-5-5']}, 'at least 2 models'),
    ({'reps': 4}, 'at least 5 reps'),
    ({'shape': 'tools'}, "reserved shape 'tools'"),
    ({'case_graders': []}, 'case K1 has no grader'),
    ({'case_graders': ['panel']}, 'case K1 needs the hand grader'),
    ({'case_graders': ['script:x']}, 'case K1 needs the hand grader'),
    ({'drop_file': 'cases/K1/rule.txt'}, 'missing file cases/K1/rule.txt'),
    ({'stop': 'never'}, "stop must be 'cap'"),
    ({'first_arm_patch': True}, 'the first arm needs a ref'),
])
def test_loader_refuses(tmp_path, make_suite, override, message):
    with pytest.raises(suite.SuiteError, match=message):
        suite.load(make_suite(tmp_path, **override))


def test_hash_changes_on_rule_edit_and_ignores_registration(tmp_path, make_suite):
    d = make_suite(tmp_path)
    h = suite.suite_hash(d)
    (d / 'registration.json').write_text('{}')
    (d / 'calibration.json').write_text('{}')
    assert suite.suite_hash(d) == h
    (d / 'cases/K1/rule.txt').write_text('changed')
    assert suite.suite_hash(d) != h
