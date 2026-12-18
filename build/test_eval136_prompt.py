"""Synthetic prompt compatibility tests. Never resolve a ref or apply a patch."""

import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import pytest

from eval136_prompt import render
from test_eval136_gate import records


MODELS = ('claude-opus-5-5', 'claude-sonnet-5-5')
READS = ('condition-based-waiting.md', 'root-cause-tracing.md')
TASK = b'Invented task'
COMMON = b'Frame\n' + TASK
PATCH = b'inert patch'
HELPER = b'invented output'


@pytest.fixture
def native(monkeypatch):
    directory = Path(__file__).resolve().parents[1] / 'skills/writing-skills/scripts/evals'
    monkeypatch.syspath_prepend(str(directory))
    with patch.dict(sys.modules):
        for name in ('suite', 'arms', 'prompts'):
            sys.modules.pop(name, None)
        import suite
        import arms
        import prompts
        yield suite, arms, prompts.build


def request_for(arm, skill='R4', action='run', phase='wording'):
    expected, decision = records(action, arm, phase, skill)
    key = expected['key'] if action == 'run' else expected['key'][2]
    key = (*key[:3], MODELS[0], *key[4:])
    expected.update(candidate=sha256(PATCH).hexdigest(), helper=sha256(HELPER).hexdigest(),
                    key=key if action == 'run' else ('pilot', 1, key))
    expected['arms'] = (('current', expected['current']), ('empty', None),
                        ('candidate', expected['candidate']))
    decision = {k: expected[k] for k in decision}
    suffix = (b'\nRead\ncondition-based-waiting.md: A\nroot-cause-tracing.md: B\n'
              if skill == 'R4' else b'')
    manifest = {
        'empty': dict(mode='empty', prompt=COMMON),
        'current': dict(mode='ref', prompt=b'Old\nEnd\n' + COMMON + suffix),
        'candidate': dict(mode='patch', prompt=b'New\nEnd\n' + COMMON + suffix),
    }
    return dict(expected=expected, decision=decision, action=action, arm=arm,
                patch=PATCH, helper=HELPER, task=TASK, manifest=manifest)


def fixture(tmp_path, native, request):
    suite, arms, _ = native
    expected = request['expected']
    key = expected['key'] if request['action'] == 'run' else expected['key'][2]
    skill = expected['skill']
    frame, task = tmp_path / 'frame.txt', tmp_path / 'conversation.txt'
    frame.write_text('{body}\nFrame\n{conversation}{reads}')
    task.write_text('Invented task')
    (tmp_path / 'reads.txt').write_text('Read\n{path}: {text}\n')
    case = suite.Case(key[4], READS if skill == 'R4' else (), suite.Bar(5, 5, True),
                      ('hand',), frame, task, tmp_path / 'rule.txt')
    spec = suite.Suite(tmp_path, key[0][0], skill, 'decision', MODELS, 5, 0, 0,
                       (), (case,), {}, suite.Panel(MODELS[0], 3, 0))

    def source(arm):
        if arm == 'empty':
            return dict(frame=b'Frame\n', task=task.read_bytes())
        body = {'current': 'Old', 'candidate': 'New'}[arm]
        files = {'SKILL.md': f'---\nname: synthetic\n---\n{body}\nEnd\n'}
        files.update(zip(case.reads, ('A', 'B')))
        return dict(suite=spec, case=case, text=arms.ArmText(arm, expected['current'], files))

    return source


@pytest.mark.parametrize('action', ['run', 'pilot'])
@pytest.mark.parametrize('arm', ['current', 'empty', 'candidate'])
def test_sealed_source(action, arm):
    reads, materializations = [], []
    source = reads.append
    build = materializations.append
    valid = request_for(arm, action=action, phase='pressure')
    decision = valid['decision']
    for invalid in [None, {}, *(dict(decision, **{k: None}) for k in decision)]:
        denied = dict(valid, decision=invalid)
        with pytest.raises(ValueError):
            render(denied, source, build)
        assert reads == [] and materializations == []
    for field in ('registered', 'arms', 'inventory', 'wording_pass', 'locked'):
        with pytest.raises(ValueError):
            render(dict(valid, expected=dict(valid['expected'], **{field: False})), source, build)
    assert reads == [] and materializations == []


@pytest.mark.parametrize('skill', ['R4', 'R5'])
@pytest.mark.parametrize('arm', ['current', 'candidate'])
@pytest.mark.parametrize('action', ['run', 'pilot'])
def test_prompt_bytes(tmp_path, native, skill, arm, action):
    empty = request_for('empty', skill, action)
    loaded = request_for(arm, skill, action)
    common_frame_and_task = COMMON
    approved_bytes = loaded['manifest'][arm]['prompt']
    read = fixture(tmp_path, native, loaded)
    reads, builds = [], []

    def source(label):
        reads.append(label)
        return read(label)

    def build(spec, case, text):
        builds.append(text.arm)
        return native[2](spec, case, text)

    assert render(empty, source, build) == common_frame_and_task
    assert render(loaded, source, build) == approved_bytes
    assert reads == ['empty', arm] and builds == [arm]


@pytest.mark.parametrize('field', ['helper', 'patch', 'mode'])
def test_binding_before_source(field):
    req = request_for('candidate')
    if field == 'mode':
        req['manifest']['candidate']['mode'] = 'empty'
    else:
        req[field] += b'!'
    reads = []
    with pytest.raises(ValueError):
        render(req, reads.append, pytest.fail)
    assert reads == []


@pytest.mark.parametrize('prefix', [b'# Guidance\n', b'<reads>', b''])
def test_empty_leak(prefix):
    req = request_for('empty')
    src = dict(frame=prefix + b'Frame\n', task=b'Invented task' if prefix else b'changed')
    with pytest.raises(ValueError):
        render(req, lambda _: src, pytest.fail)


@pytest.mark.parametrize('change', [
    'task', 'body', 'reference', 'order', 'missing', 'missing-body', 'ref', 'label',
    'case', 'suite', 'skill', 'frontmatter',
])
def test_loaded_drift(tmp_path, native, change):
    req = request_for('candidate')
    src = fixture(tmp_path, native, req)('candidate')
    case, text = src['case'], src['text']
    if change == 'task':
        case.conversation.write_text('invented task')
    elif change == 'body':
        text.files['SKILL.md'] += 'extra'
    elif change == 'reference':
        text.files[READS[1]] = 'changed'
    elif change == 'order':
        src['case'] = replace(case, reads=READS[::-1])
    elif change in ('missing', 'missing-body'):
        del text.files[READS[0] if change == 'missing' else 'SKILL.md']
    elif change == 'frontmatter':
        text.files['SKILL.md'] = 'New\nEnd'
    elif change == 'ref':
        src['text'] = replace(text, commit='f' * 40)
    elif change == 'label':
        src['text'] = replace(text, arm='current')
    elif change == 'case':
        src['case'] = replace(case, id='R4.2')
    elif change == 'suite':
        src['suite'] = replace(src['suite'], name='other')
    elif change == 'skill':
        src['suite'] = replace(src['suite'], skill='R5')
    with pytest.raises(ValueError):
        render(req, lambda _: src, native[2])


def test_native_rejects_extension(tmp_path, native):
    suite, _, build = native
    req = request_for('empty')
    mode = req['manifest']['empty']['mode']
    (tmp_path / 'suite.toml').write_text(f"""
name = "synthetic"
skill = "R4"
shape = "decision"
models = {list(MODELS)}
reps = 5
stop = "cap"
[budget]
per_rep_usd = 0
cap_usd = 0
[[arm]]
name = "current"
ref = "synthetic"
[[arm]]
name = "empty"
mode = "{mode}"
""")
    with pytest.raises(suite.SuiteError, match=r'unknown key arm\.mode'):
        suite.load(tmp_path)
    del req['manifest']['empty']['mode']
    with pytest.raises(ValueError):
        render(req, fixture(tmp_path, native, req), build)


@pytest.mark.parametrize('action', ['run', 'pilot'])
def test_wording_seal(action):
    req = request_for('candidate', action=action)
    reads = []
    decision = req['decision']
    for change in [dict(decision=None), dict(arm='current'), dict(action='other'),
                   *(dict(decision=dict(decision, **{k: None})) for k in decision)]:
        with pytest.raises(ValueError):
            render(dict(req, **change), reads.append, pytest.fail)
        assert reads == []


def test_read_order_even_when_builder_returns_approved_bytes(tmp_path, native):
    req = request_for('candidate')
    src = fixture(tmp_path, native, req)('candidate')
    src['case'] = replace(src['case'], reads=READS[::-1])
    with pytest.raises(ValueError):
        render(req, lambda _: src, lambda *_: req['manifest']['candidate']['prompt'].decode())


@pytest.mark.parametrize('arm', ['current', 'candidate', 'empty'])
def test_raw_task_drift_with_identical_prompt(tmp_path, native, arm):
    req = request_for(arm)
    src = fixture(tmp_path, native, req)(arm)
    if arm == 'empty':
        src['frame'] += src['task'][:1]
        src['task'] = src['task'][1:]
        assert src['frame'] + src['task'] == COMMON
    else:
        src['case'].conversation.write_bytes(TASK + b'\n')
        assembled = native[2](src['suite'], src['case'], src['text'])
        assert assembled.encode() == req['manifest'][arm]['prompt']
    with pytest.raises(ValueError):
        render(req, lambda _: src, native[2])
