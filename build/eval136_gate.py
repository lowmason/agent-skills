"""Select one synthetic arm before accessing any content. No I/O.

The trusted expected record contains inventory[(skill, phase)] = (name, sha),
registered (committed registration check for the scheduled suite), and arms
as ordered (label, pin) pairs. The remaining fields describe the required
custodian record. Only the fixture supplies the current locked evidence hash.
A run key is (suite, round, phase, model, case, repetition, arm). A pilot
wraps that target in ('pilot', sequence, target) outside the scored namespace.
"""

import re


def _require(condition, field):
    if not condition:
        raise ValueError(f'Invalid synthetic {field}')


def _digest(value, size=64):
    _require(type(value) is str and re.fullmatch(f'[0-9a-f]{{{size}}}', value), 'pin')


def _positive(value):
    return type(value) is int and value > 0


def _inventory(suites):
    slots = {(s, p) for s in ('R4', 'R5') for p in ('wording', 'pressure')}
    _require(type(suites) is dict and suites.keys() == slots, 'inventory')
    for suite in suites.values():
        _require(type(suite) is tuple and len(suite) == 2, 'suite')
        name, digest = suite
        _require(type(name) is str and name.strip(), 'suite name')
        _digest(digest)
    _require(len(set(suites.values())) == 4, 'suite identities')


def _target(key, action, arm, skill, suites):
    if action == 'pilot':
        _require(type(key) is tuple and len(key) == 3 and key[0] == 'pilot'
                 and _positive(key[1]), 'pilot')
        key = key[2]
    _require(type(key) is tuple and len(key) == 7, 'target')
    suite, number, phase, model, case, rep, scheduled = key
    _require(phase in ('wording', 'pressure') and suite == suites[skill, phase], 'suite')
    _require(_positive(number) and _positive(rep) and rep <= 5, 'position')
    _require(type(model) is str and model.strip(), 'model')
    _require(type(case) is str and re.fullmatch(skill + r'\.[1-4]', case), 'case')
    _require(arm in ('current', 'empty', 'candidate') and scheduled == arm, 'arm')
    return phase


def _matches(value, reference):
    # Python tuple equality alone accepts True or 1.0 in place of round 1.
    if type(value) is not type(reference):
        return False
    if type(value) is tuple:
        return len(value) == len(reference) and all(
            _matches(a, b) for a, b in zip(value, reference)
        )
    return value == reference


def select(expected: dict, decision: dict | None, action: str, arm: str) -> str:
    """Require locked approval for candidates and every pressure observation."""
    _require(type(expected) is dict and expected.get('registered') is True, 'registration')
    suites = expected.get('inventory')
    _inventory(suites)
    skill = expected.get('skill')
    _require(skill in ('R4', 'R5'), 'skill')
    _require(action in ('run', 'pilot') and action == expected.get('action'), 'action')
    phase = _target(expected.get('key'), action, arm, skill, suites)
    current, candidate = expected.get('current'), expected.get('candidate')
    _digest(current, 40)
    _digest(candidate)
    _digest(expected.get('helper'))
    pins = (('current', current), ('empty', None), ('candidate', candidate))
    _require(expected.get('arms') == pins, 'arm definitions')

    if phase == 'wording' and arm != 'candidate':
        return arm

    fields = {'skill', 'action', 'key', 'current', 'candidate', 'helper',
              'evidence', 'locked', 'allowed'}
    _digest(expected.get('evidence'))
    _require(expected.get('locked') is True and expected.get('allowed') is True, 'approval')
    if phase == 'pressure':
        fields.update(('wording_suite', 'wording_round', 'wording_locked', 'wording_pass'))
        _require(expected.get('wording_suite') == suites[skill, 'wording'], 'preceding suite')
        _require(_positive(expected.get('wording_round')), 'preceding round')
        _require(expected.get('wording_locked') is True
                 and expected.get('wording_pass') is True, 'preceding decision')

    _require(type(decision) is dict and decision.keys() == fields, 'decision fields')
    for field in fields:
        _require(_matches(decision[field], expected[field]), field)
    return arm
