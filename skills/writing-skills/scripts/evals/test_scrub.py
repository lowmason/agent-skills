"""skills/writing-skills/scripts/evals/ scrub tests: the VOID rule, the key drop, the scrub and the privacy sweep.

Identity pairs are built here from a fake person. No real name, email or home path is written to any file.
"""

import json
from pathlib import Path

import pytest

import scrub

REPO = Path(__file__).resolve().parents[4]
K3_OPUS = REPO / 'specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-reps/control/K3-opus'
K3_OPUS_REPS = 5
RUN = '/tmp/evals-rep-Ab'
PAIRS = [('Pat Example', scrub.NAME), ('pexample', scrub.USER)]


def _has_key(value, key):
    if isinstance(value, dict):
        return key in value or any(_has_key(v, key) for v in value.values())
    if isinstance(value, list):
        return any(_has_key(v, key) for v in value)
    return False


def test_keep_drops_keys_and_records_void_first():
    raw = json.dumps({'type': 'result', 'subtype': 'success', 'num_turns': 1, 'result': 'ok',
                      'session_id': 's', 'uuid': 'u', 'credential_expires_at': 'x', 'result_index': 2,
                      'nested': [{'meta': {'origin': {'kind': 'peer'}, 'uuid': 'u2', 'keep': 1}}]})
    kept = scrub.keep(raw, RUN, PAIRS)
    assert 'result_index=2' in kept['void'] and 'origin non-null' in kept['void']
    for key in scrub.DROP_KEYS:
        assert not _has_key(kept, key)
    assert kept['nested'] == [{'meta': {'keep': 1}}]


def test_seeded_rep_comes_out_scrubbed():
    raw = json.dumps({'type': 'result', 'subtype': 'success', 'num_turns': 1, 'session_id': 's',
                      'result': f'{Path.home()}/x by Pat Example (pexample) in /private/tmp/evals-rep-Ab/work'})
    kept = scrub.keep(raw, '/tmp/evals-rep-Ab', PAIRS)
    assert kept['void'] == [] and 'session_id' not in kept
    assert kept['result'] == '~/x by <USER-NAME> ($USER) in $REPRUN/work'


def test_leak_left_after_scrub_raises():
    raw = json.dumps({'type': 'result', 'subtype': 'success', 'num_turns': 1,
                      'result': f'{Path.home().parent}/other/x'})
    with pytest.raises(scrub.PrivacyLeak):
        scrub.keep(raw, RUN, PAIRS)


def test_empty_stdout_is_kept_void():
    assert scrub.keep('', RUN, PAIRS) == {'void': ['unreadable JSON'], 'result': ''}


def test_form_inside_a_longer_word_is_kept():
    text = 'xpexample pexample9'
    assert scrub.scrub_text(text, RUN, PAIRS) == text


def test_void_reasons_match_plan_123():
    reps = sorted(K3_OPUS.glob('rep*.json'))
    assert len(reps) == K3_OPUS_REPS
    for rep in reps:
        assert scrub.void_reasons(rep.read_text()) == [], rep.name
