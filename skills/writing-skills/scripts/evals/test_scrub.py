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


GOOD = {'type': 'result', 'subtype': 'success', 'is_error': False, 'num_turns': 1, 'result': 'ok',
        'result_index': 0, 'origin': None, 'usage': {'iterations': [{'type': 'message'}]},
        'modelUsage': {'claude-opus-5-5': {}}}
FAKE_HOME = '/hx/pat'
ALL_PAIRS = [('pat.example@mail.test', scrub.EMAIL), ('pat.example', scrub.LOCAL),
             ('Pat Example', scrub.NAME), ('pexample', scrub.USER)]


def _bent(**changes):
    data = dict(GOOD)
    for key, value in changes.items():
        if value is ...:
            data.pop(key)
        else:
            data[key] = value
    return json.dumps(data)


@pytest.fixture
def fake_home(monkeypatch):
    monkeypatch.setenv('HOME', FAKE_HOME)
    return FAKE_HOME


def test_good_rep_has_no_void_reason():
    assert scrub.void_reasons(json.dumps(GOOD)) == []
    assert scrub.void_reasons(_bent(result_index=..., origin=..., usage=..., modelUsage=...)) == []


@pytest.mark.parametrize('raw', ['', 'not json', 'null', '[]', '"x"', '3', '[{"origin": 1}]'])
def test_non_object_json_is_unreadable(raw):
    assert scrub.void_reasons(raw) == ['unreadable JSON']


@pytest.mark.parametrize('raw', ['[]', '"x"', 'not json'])
def test_non_object_json_is_kept_void(raw):
    assert scrub.keep(raw, RUN, PAIRS) == {'void': ['unreadable JSON'], 'result': ''}


@pytest.mark.parametrize(('changes', 'reason'), [
    ({'result': ''}, 'empty result'),
    ({'result': ' \n'}, 'empty result'),
    ({'result': ...}, 'empty result'),
    ({'is_error': True}, 'is_error'),
    ({'subtype': 'error_max_turns'}, 'subtype=error_max_turns'),
    ({'subtype': ...}, 'subtype=None'),
    ({'result_index': 2}, 'result_index=2'),
    ({'result_index': 1}, 'result_index=1'),
    ({'result_index': 1.5}, 'result_index=1.5'),
    ({'result_index': -1}, 'result_index=-1'),
    ({'result_index': '0'}, 'result_index=0'),
    ({'result_index': True}, 'result_index=True'),
    ({'result_index': False}, 'result_index=False'),
    ({'result_index': None}, 'result_index=None'),
    ({'origin': {'kind': 'peer'}}, 'origin non-null'),
    ({'origin': 'peer'}, 'origin non-null'),
    ({'deep': [{'a': [{'b': {'origin': {'kind': 'peer'}}}]}]}, 'origin non-null'),
    ({'num_turns': 2}, 'num_turns=2'),
    ({'num_turns': 0}, 'num_turns=0'),
    ({'num_turns': ...}, 'num_turns=None'),
    ({'usage': {'iterations': [{'type': 'message'}, {'type': 'tool_use'}, {'type': 'compact'}]}},
     'iterations=compact,tool_use'),
    ({'modelUsage': {'a': {}, 'b': {}}}, 'models=2'),
])
def test_each_void_reason_alone(changes, reason):
    assert scrub.void_reasons(_bent(**changes)) == [reason]


def test_null_origin_at_any_depth_is_not_void():
    assert scrub.void_reasons(_bent(deep=[{'a': {'origin': None}}])) == []


@pytest.mark.parametrize('key', ['origin', 'session_id', 'uuid', 'credential_expires_at'])
def test_each_drop_key_goes_at_top_and_nested(key, fake_home):
    raw = _bent(**{key: None, 'nested': [{'inner': {key: 'v', 'keep': 1}}]})
    kept = scrub.keep(raw, RUN, PAIRS)
    assert not _has_key(kept, key)
    assert kept['nested'] == [{'inner': {'keep': 1}}]
    assert kept['num_turns'] == 1
    assert kept['void'] == (['origin non-null'] if key == 'origin' else [])


@pytest.mark.parametrize(('run_dir', 'text'), [
    ('/tmp/evals-rep-Ab', '/tmp/evals-rep-Ab/w /private/tmp/evals-rep-Ab/w'),
    ('/private/tmp/evals-rep-Ab', '/tmp/evals-rep-Ab/w /private/tmp/evals-rep-Ab/w'),
    ('/private/tmp/evals-rep-Ab/', '/tmp/evals-rep-Ab/w /private/tmp/evals-rep-Ab/w'),
])
def test_both_run_forms_become_reprun(run_dir, text, fake_home):
    assert scrub.scrub_text(text, run_dir, PAIRS) == '$REPRUN/w $REPRUN/w'


def test_home_becomes_tilde(fake_home):
    assert scrub.scrub_text(f'at {FAKE_HOME}/x', RUN, []) == 'at ~/x'


def test_each_identity_form_becomes_its_token(fake_home):
    text = 'PAT.EXAMPLE@mail.test, pat.example; (Pat Example) PEXAMPLE.'
    assert scrub.scrub_text(text, RUN, ALL_PAIRS) == '<USER-EMAIL>, <USER-EMAIL-LOCAL>; (<USER-NAME>) $USER.'


@pytest.mark.parametrize('text', ['xpexample', 'pexample9', 'Pat Examples', '1Pat Example', 'patXexample'])
def test_each_side_of_a_longer_word_is_kept(text, fake_home):
    assert scrub.scrub_text(text, RUN, ALL_PAIRS) == text


@pytest.mark.parametrize(('text', 'kinds'), [
    ('mail pat.example@mail.test', ['email', 'local part']),
    ('local pat.example', ['local part']),
    ('name pat example', ['name']),
    ('user PEXAMPLE', ['user']),
    (f'home {FAKE_HOME}/x', ['home']),
    ('sibling /hx/other', ['home']),
    ('clean text xpexample', []),
    (f'all {FAKE_HOME} Pat Example pexample', ['name', 'user', 'home']),
])
def test_sweep_names_each_kind_never_a_value(text, kinds, fake_home):
    assert scrub.sweep(text, ALL_PAIRS) == kinds


def test_sweep_skips_a_root_parent(monkeypatch):
    monkeypatch.setenv('HOME', '/hroot')
    assert scrub.sweep('/etc/x and /usr/y', []) == []
    assert scrub.sweep('/hroot/x', []) == ['home']


def test_leak_message_names_kinds_only(fake_home):
    pairs = [('Zed Quux', scrub.NAME)]
    raw = _bent(result='/hx/other/x')
    with pytest.raises(scrub.PrivacyLeak) as err:
        scrub.keep(raw, RUN, pairs)
    assert 'home' in str(err.value) and '/hx' not in str(err.value)


def test_keep_scrubs_keys_void_and_non_ascii(fake_home):
    pairs = [('José Exämple', scrub.NAME)]
    raw = _bent(subtype='José Exämple', result='ok', extra={f'{FAKE_HOME}/k': ['José Exämple']})
    kept = scrub.keep(raw, RUN, pairs)
    assert kept['void'] == ['subtype=<USER-NAME>']
    assert kept['extra'] == {'~/k': ['<USER-NAME>']}


def test_keep_sweeps_non_ascii_unescaped(monkeypatch, fake_home):
    pairs = [('José Exämple', scrub.NAME)]
    monkeypatch.setattr(scrub, 'scrub_text', lambda text, run_dir, pairs=None: text)
    with pytest.raises(scrub.PrivacyLeak):
        scrub.keep(_bent(result='by José Exämple'), RUN, pairs)


def test_keep_reads_forms_when_pairs_is_none(monkeypatch, fake_home):
    monkeypatch.setattr(scrub, 'forms', lambda: [('Pat Example', scrub.NAME)])
    assert scrub.keep(_bent(result='by Pat Example'), RUN)['result'] == 'by <USER-NAME>'
    assert scrub.scrub_text('Pat Example', RUN) == '<USER-NAME>'
    assert scrub.sweep('Pat Example') == ['name']


def _fake_identity(monkeypatch, git, account, user='pexample'):
    monkeypatch.setattr(scrub, '_git', lambda key: git.get(key, ''))
    monkeypatch.setattr(scrub, '_account', lambda: account)
    monkeypatch.setenv('USER', user)


def test_forms_reads_every_source_longest_first(monkeypatch):
    _fake_identity(monkeypatch, {'user.name': 'Pat Example', 'user.email': 'pat.example@mail.test'},
                   {'emailAddress': 'pex+work@corp.test', 'fullName': 'Patricia Example', 'displayName': 'Pat-E Ex'})
    got = scrub.forms()
    assert got == sorted(got, key=lambda pair: -len(pair[0]))
    assert dict(got) == {
        'pat.example@mail.test': scrub.EMAIL, 'pex+work@corp.test': scrub.EMAIL,
        'pat.example': scrub.LOCAL, 'pex+work': scrub.LOCAL,
        'Patricia Example': scrub.NAME, 'Pat Example': scrub.NAME, 'Pat-E Ex': scrub.NAME,
        'Pat': scrub.NAME, 'Example': scrub.NAME, 'Patricia': scrub.NAME, 'pex': scrub.NAME,
        'work': scrub.NAME, 'pexample': scrub.USER,
    }


def test_forms_drops_short_values_and_keeps_the_first_token(monkeypatch):
    _fake_identity(monkeypatch, {'user.name': 'Al Bo', 'user.email': 'abc@x.test'}, {}, user='ABC')
    assert scrub.MIN_LENGTH == 3
    assert scrub.forms() == [('abc@x.test', scrub.EMAIL), ('Al Bo', scrub.NAME), ('abc', scrub.LOCAL)]


def test_forms_leaves_out_the_agent_git_identity(monkeypatch):
    _fake_identity(monkeypatch, {'user.name': ' Claude ', 'user.email': 'NoReply@Anthropic.com'},
                   {'fullName': 'Pat Example'}, user='')
    assert scrub.forms() == [('Pat Example', scrub.NAME), ('Example', scrub.NAME), ('Pat', scrub.NAME)]


def test_account_reads_oauth_account_of_home(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    assert scrub._account() == {}
    (tmp_path / '.claude.json').write_text('not json')
    assert scrub._account() == {}
    (tmp_path / '.claude.json').write_text(json.dumps({'oauthAccount': {'fullName': 'Pat Example'}}))
    assert scrub._account() == {'fullName': 'Pat Example'}


def test_git_reads_global_config_of_home(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.delenv('XDG_CONFIG_HOME', raising=False)
    monkeypatch.delenv('GIT_CONFIG_GLOBAL', raising=False)
    (tmp_path / '.gitconfig').write_text('[user]\n\tname = Pat Example\n')
    assert scrub._git('user.name') == 'Pat Example'
    assert scrub._git('user.email') == ''


def test_leak_on_a_void_rep_raises(fake_home):
    with pytest.raises(scrub.PrivacyLeak):
        scrub.keep(_bent(result='/hx/other/x', num_turns=2), RUN, PAIRS)
