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


def _edit_toml(d, old, new):
    path = d / 'suite.toml'
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))


@pytest.mark.parametrize('shape', ['tools', 'trigger', 'codex'])
def test_loader_refuses_each_reserved_shape_as_reserved(tmp_path, make_suite, shape):
    with pytest.raises(suite.SuiteError, match=f"reserved shape '{shape}'"):
        suite.load(make_suite(tmp_path, shape=shape))


def test_loader_refuses_an_unknown_shape_as_unknown(tmp_path, make_suite):
    with pytest.raises(suite.SuiteError, match="unknown shape 'bogus'") as err:
        suite.load(make_suite(tmp_path, shape='bogus'))
    assert 'reserved shape' not in str(err.value)


def test_reserved_shape_refusal_names_all_reserved(tmp_path, make_suite):
    with pytest.raises(suite.SuiteError) as err:
        suite.load(make_suite(tmp_path, shape='tools'))
    for name in ('tools', 'trigger', 'codex'):
        assert name in str(err.value)


@pytest.mark.parametrize('old, new, message', [
    ("name = 'control'", "name = 'control'\nextra = 1", 'unknown key arm.extra'),
    ("id = 'K1'", "id = 'K1'\nextra = 1", 'unknown key case.extra'),
    ('per_rep_usd = 3.00', 'per_rep_usd = 3.00, extra = 1', 'unknown key budget.extra'),
    ('non_regression = false', 'non_regression = false, extra = 1', 'unknown key bar.extra'),
])
def test_loader_refuses_unknown_nested_keys(tmp_path, make_suite, old, new, message):
    d = make_suite(tmp_path)
    _edit_toml(d, old, new)
    with pytest.raises(suite.SuiteError, match=message):
        suite.load(d)


def test_loader_refuses_unknown_panel_key(tmp_path, make_suite):
    d = make_suite(tmp_path)
    (d / 'suite.toml').write_text((d / 'suite.toml').read_text() + "\n[panel]\nextra = 1\n")
    with pytest.raises(suite.SuiteError, match='unknown key panel.extra'):
        suite.load(d)


@pytest.mark.parametrize('rel', [
    'suite.toml', 'frame.txt', 'reads.txt', 'cases/K1/conversation.txt', 'arms/treatment.patch',
])
def test_loader_refuses_each_missing_file(tmp_path, make_suite, rel):
    with pytest.raises(suite.SuiteError, match=f'missing file {rel}'):
        suite.load(make_suite(tmp_path, drop_file=rel))


def test_loader_refuses_no_models_and_no_reps(tmp_path, make_suite):
    with pytest.raises(suite.SuiteError, match='at least 2 models'):
        suite.load(make_suite(tmp_path, models=[]))
    with pytest.raises(suite.SuiteError, match='at least 5 reps'):
        suite.load(make_suite(tmp_path, reps=0))


def test_loader_accepts_more_than_the_minimum(tmp_path, make_suite):
    s = suite.load(make_suite(tmp_path, models=['a', 'b', 'c'], reps=6))
    assert len(s.models) == 3 and s.reps == 6 and s.cases[0].bar.of == 6


def test_loader_refuses_missing_grader_key(tmp_path, make_suite):
    d = make_suite(tmp_path)
    _edit_toml(d, "graders = ['hand']\n", '')
    with pytest.raises(suite.SuiteError, match='case K1 has no grader'):
        suite.load(d)


def test_loader_refuses_bar_of_not_reps(tmp_path, make_suite):
    d = make_suite(tmp_path)
    _edit_toml(d, 'of = 5', 'of = 6')
    with pytest.raises(suite.SuiteError, match='bar of 6 must equal reps 5'):
        suite.load(d)


def test_arm_needs_exactly_one_of_ref_and_patch(tmp_path, make_suite):
    d = make_suite(tmp_path)
    _edit_toml(d, "patch = 'arms/treatment.patch'", "patch = 'arms/treatment.patch'\nref = 'abc'")
    with pytest.raises(suite.SuiteError, match='arm treatment needs exactly one of ref and patch'):
        suite.load(d)
    d2 = make_suite(tmp_path / 'two')
    _edit_toml(d2, "patch = 'arms/treatment.patch'", '')
    with pytest.raises(suite.SuiteError, match='arm treatment needs exactly one of ref and patch'):
        suite.load(d2)


def test_second_arm_may_use_a_ref_and_arm_fields_load(tmp_path, make_suite):
    d = make_suite(tmp_path)
    _edit_toml(d, "patch = 'arms/treatment.patch'", "ref = 'b5c6d7e'")
    s = suite.load(d)
    assert [(a.name, a.ref, a.patch) for a in s.arms] == [('control', 'a62d5ad', None), ('treatment', 'b5c6d7e', None)]


def test_patch_arm_resolves_to_a_path(tmp_path, make_suite):
    s = suite.load(make_suite(tmp_path))
    assert s.arms[1].patch == s.dir / 'arms/treatment.patch' and s.arms[1].ref is None


def test_case_frame_override_and_paths(tmp_path, make_suite):
    d = make_suite(tmp_path)
    (d / 'cases/K1/neutral.txt').write_text('{body}')
    _edit_toml(d, "id = 'K1'", "id = 'K1'\nframe = 'neutral.txt'")
    case = suite.load(d).cases[0]
    assert case.frame == d / 'cases/K1/neutral.txt'
    assert case.conversation == d / 'cases/K1/conversation.txt' and case.rule == d / 'cases/K1/rule.txt'
    assert case.reads == ('references/context-checkpoints.md',)


def test_case_frame_override_must_exist(tmp_path, make_suite):
    d = make_suite(tmp_path)
    _edit_toml(d, "id = 'K1'", "id = 'K1'\nframe = 'neutral.txt'")
    with pytest.raises(suite.SuiteError, match='missing file cases/K1/neutral.txt'):
        suite.load(d)


def test_hand_with_other_graders_loads_and_unknown_grader_refused(tmp_path, make_suite):
    s = suite.load(make_suite(tmp_path, case_graders=['hand', 'panel', 'script:slash']))
    assert s.cases[0].graders == ('hand', 'panel', 'script:slash')
    with pytest.raises(suite.SuiteError, match='unknown grader oracle'):
        suite.load(make_suite(tmp_path / 'two', case_graders=['hand', 'oracle']))


def test_budget_aids_and_panel_load(tmp_path, make_suite):
    d = make_suite(tmp_path)
    (d / 'suite.toml').write_text((d / 'suite.toml').read_text() + "\n[panel]\nmodel = 'm'\nvotes = 5\nper_vote_usd = 2.5\n")
    s = suite.load(d)
    assert (s.per_rep_usd, s.cap_usd) == (3.0, 60.0)
    assert s.aids == {'slash': '/clear'} and (s.name, s.skill) == ('demo', 'demo-skill')
    assert s.panel == suite.Panel('m', 5, 2.5)


def test_hash_matches_the_stated_algorithm(tmp_path, make_suite):
    import hashlib
    d = make_suite(tmp_path)
    (d / 'a').mkdir()
    (d / 'a/b.txt').write_text('b')
    (d / 'a.txt').write_text('a')
    lines = sorted(
        f'{p.relative_to(d).as_posix()}\t{hashlib.sha256(p.read_bytes()).hexdigest()}\n'
        for p in d.rglob('*') if p.is_file()
    )
    assert suite.suite_hash(d) == hashlib.sha256(''.join(lines).encode()).hexdigest()


def test_hash_ignores_nested_calibration_and_sees_new_and_renamed_files(tmp_path, make_suite):
    d = make_suite(tmp_path)
    h = suite.suite_hash(d)
    (d / 'cases/K1/calibration.json').write_text('{}')
    assert suite.suite_hash(d) == h
    (d / 'extra.txt').write_text('x')
    added = suite.suite_hash(d)
    assert added != h
    (d / 'extra.txt').rename(d / 'other.txt')
    assert suite.suite_hash(d) != added


def test_hash_skips_only_ds_store_and_sees_hidden_files(tmp_path, make_suite):
    d = make_suite(tmp_path)
    h = suite.suite_hash(d)
    (d / '.DS_Store').write_bytes(b'junk')
    (d / 'cases/K1/.DS_Store').write_bytes(b'junk')
    assert suite.suite_hash(d) == h
    (d / '.frame.txt').write_text('x')
    hidden_file = suite.suite_hash(d)
    assert hidden_file != h
    (d / '.hidden').mkdir()
    (d / '.hidden/note.txt').write_text('x')
    assert suite.suite_hash(d) != hidden_file
    (d / 'extra.txt').write_text('x')
    assert suite.suite_hash(d) != hidden_file
