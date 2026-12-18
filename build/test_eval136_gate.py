"""Offline identity checks with invented pins and custodian records."""
from hashlib import sha256

import pytest

from eval136_gate import select


def records(action='run', arm='candidate', phase='wording', skill='R4'):
    inventory = {
        (s, p): (s + p, sha256((s + p).encode()).hexdigest())
        for s in ('R4', 'R5') for p in ('wording', 'pressure')
    }
    key = (inventory[skill, phase], 1, phase, 'model', skill + '.1', 1, arm)
    expected = dict(skill=skill, action=action, current='a' * 40,
                    candidate='b' * 64, helper='c' * 64,
                    key=('pilot', 1, key) if action == 'pilot' else key)
    if phase == 'pressure' or arm == 'candidate':
        expected.update(locked=True, allowed=True,
                        evidence=sha256(b'locked synthetic record').hexdigest())
    if phase == 'pressure':
        expected.update(wording_suite=inventory[skill, 'wording'], wording_round=1,
                        wording_locked=True, wording_pass=True)
    arms = (('current', 'a' * 40), ('empty', None), ('candidate', 'b' * 64))
    decision = expected.copy()
    expected.update(inventory=inventory, arms=arms, registered=True)
    return expected, decision


def test_examples():
    screen, _ = records(arm='current')
    screen_candidate, locked = records('pilot')
    assert select(screen, None, 'run', 'current') == 'current'
    assert select(screen_candidate, locked, 'pilot', 'candidate') == 'candidate'
    with pytest.raises(ValueError):
        select(records()[0], locked, 'run', 'candidate')


@pytest.mark.parametrize('action', ['run', 'pilot'])
@pytest.mark.parametrize('field,value', [
    ('skill', 'R5'), ('action', 'unknown'), ('current', 'f' * 40),
    ('candidate', 'f' * 64), ('helper', 'f' * 64), ('evidence', 'f' * 64),
    ('locked', False), ('allowed', False), ('allowed', 1), ('key', None),
])
def test_selection_identity(action, field, value):
    arm = 'candidate'
    expected, decision = records(action)
    assert select(expected, decision, action, arm) == arm
    for mutated in (None, {}, dict(decision, **{field: value})):
        with pytest.raises(ValueError):
            select(expected, mutated, action, arm)
    del decision[field]
    with pytest.raises(ValueError):
        select(expected, decision, action, arm)
    del expected[field]
    with pytest.raises(ValueError):
        select(expected, decision, action, arm)


@pytest.mark.parametrize('action', ['run', 'pilot'])
@pytest.mark.parametrize('arm', ['current', 'empty', 'candidate'])
@pytest.mark.parametrize('field,value', [
    ('wording_suite', ('wrong', sha256(b'R5wording').hexdigest())), ('wording_suite', ('R5wording', 'f' * 64)),
    ('wording_round', 2), ('wording_round', True),
    ('wording_locked', False), ('wording_pass', False), ('wording_pass', 1),
])
def test_pressure_requires_locked_pass(action, arm, field, value):
    expected, decision = records(action, arm, 'pressure', 'R5')
    assert select(expected, decision, action, arm) == arm
    for mutated in (None, dict(decision, **{field: value})):
        with pytest.raises(ValueError):
            select(expected, mutated, action, arm)
    if value != 2:
        with pytest.raises(ValueError):
            select(dict(expected, **{field: value}), mutated, action, arm)
    del decision[field]
    del expected[field]
    with pytest.raises(ValueError):
        select(expected, decision, action, arm)


@pytest.mark.parametrize('action', ['run', 'pilot'])
@pytest.mark.parametrize('index,value', [
    (0, ('other', sha256(b'R4pressure').hexdigest())), (0, ('R4pressure', 'e' * 64)), (1, 2),
    (1, True), (2, 'wording'), (3, 'another'), (4, 'R4.2'), (5, 5),
    (5, True), (6, 'empty'),
])
def test_scheduled_observation(action, index, value):
    expected, decision = records(action, phase='pressure')
    key = list(decision['key'] if action == 'run' else decision['key'][2])
    key[index] = value
    decision['key'] = tuple(key) if action == 'run' else ('pilot', 1, tuple(key))
    with pytest.raises(ValueError):
        select(expected, decision, action, 'candidate')


@pytest.mark.parametrize('arm', ['current', 'empty', 'candidate'])
def test_authority(arm):
    expected, decision = records(arm=arm)
    if arm != 'candidate':
        decision = None
        assert select(expected, decision, 'run', arm) == arm
    for action, requested in [('pilot', arm), ('other', arm), ('run', 'bogus'),
                              ('run', 'empty' if arm == 'current' else 'current')]:
        with pytest.raises(ValueError):
            select(expected, decision, action, requested)
    for field in ('inventory', 'arms', 'registered'):
        incomplete = expected.copy()
        del incomplete[field]
        with pytest.raises(ValueError):
            select(incomplete, decision, 'run', arm)
    for flag in (False, 1, None):
        with pytest.raises(ValueError):
            select(dict(expected, registered=flag), decision, 'run', arm)


def test_inventory():
    expected, decision = records()
    inventory = expected['inventory']
    current, empty, candidate = expected['arms']
    for arms in ((empty, current, candidate), (current, candidate),
                 (current, ('empty', ''), candidate), (current, empty, ('candidate', 'f' * 64)),
                 (('current', 'f' * 40), empty, candidate)):
        with pytest.raises(ValueError):
            select(dict(expected, arms=arms), decision, 'run', 'candidate')
    del inventory['R5', 'pressure']
    with pytest.raises(ValueError):
        select(expected, decision, 'run', 'candidate')
    for suite in (inventory['R4', 'pressure'], ('x', 'z' * 64), ('', 'd' * 64)):
        inventory['R5', 'pressure'] = suite
        with pytest.raises(ValueError):
            select(expected, decision, 'run', 'candidate')


@pytest.mark.parametrize('field,value', [
    ('current', 'HEAD'), ('helper', 'a'), ('candidate', 'x' * 64),
    ('evidence', None), ('locked', 1), ('allowed', False), ('action', 'other'),
])
def test_matching_invalid_records(field, value):
    expected, decision = records()
    expected[field] = decision[field] = value
    with pytest.raises(ValueError):
        select(expected, decision, expected['action'], 'candidate')


@pytest.mark.parametrize('index,value', [(0, ('x', 'd' * 64)), (1, 0), (1, True),
                                         (3, ''), (4, 'R5.1'), (5, 6), (5, True)])
def test_invalid_key(index, value):
    expected, decision = records()
    key = list(expected['key'])
    key[index] = value
    expected['key'] = decision['key'] = tuple(key)
    with pytest.raises(ValueError):
        select(expected, decision, 'run', 'candidate')


def test_pilot_boundary():
    expected, decision = records('pilot')
    key = decision['key'][2]
    for bad in (key, ('pilot', True, key), ('pilot', 2, key)):
        with pytest.raises(ValueError):
            select(expected, dict(decision, key=bad), 'pilot', 'candidate')
