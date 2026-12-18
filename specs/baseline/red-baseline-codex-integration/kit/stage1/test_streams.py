"""Synthetic transport fixtures only."""

import hashlib
import json

import pytest

from attempts import Recorder
import streams


PREFIX = b'2026-12-17T19:31:35.341560Z TRACE codex_api::sse::responses: SSE event: '


def sol():
    item = dict(id='m', type='message', role='assistant',
                content=[dict(type='output_text', text='OK')])
    return [
        dict(type='response.created', response=dict(id='r', model='gpt-6.2-sol')),
        dict(type='response.output_item.added', output_index=0, item=item.copy()),
        dict(type='response.output_item.done', output_index=0, item=item.copy()),
        dict(type='response.completed', response=dict(id='r', status='completed', output=[item])),
    ]


def sonnet():
    def event(kind, **data):
        return dict(type='stream_event', event=dict(type=kind, **data))

    message = dict(model='claude-sonnet-5-5', id='m', type='message', role='assistant', content=[])
    return [
        dict(type='system', subtype='init', tools=[]),
        event('message_start', message=message),
        event('content_block_start', index=0, content_block=dict(type='text', text='')),
        event('content_block_delta', index=0, delta=dict(type='text_delta', text='OK')),
        event('content_block_stop', index=0),
        dict(type='assistant', message=message | dict(content=[dict(type='text', text='OK')])),
        event('message_delta', delta=dict(stop_reason='end_turn')),
        event('message_stop'),
        dict(type='result', subtype='success', is_error=False),
    ]


def encoded(client, events):
    prefix = PREFIX if client == 'sol' else b''
    for event in events:
        yield prefix + json.dumps(event).encode() + b'\n'


def check(tmp_path, client, events, expected, names=()):
    path = tmp_path / 'attempts'
    recorder = Recorder(path, client)
    assert streams.observe(client, encoded(client, events), recorder) is expected
    assert [row['tool_sha256'] for row in recorder.finish()] == [
        hashlib.sha256(name.encode()).hexdigest() for name in names
    ]
    assert b'private' not in path.read_bytes()
    path.unlink()


@pytest.mark.parametrize('factory', [sol, sonnet])
def test_requires_one_complete_stream(tmp_path, factory):
    events = factory()
    client = factory.__name__
    check(tmp_path, client, events, True)
    for i in range(len(events)):
        check(tmp_path, client, events[:i] + events[i+1:], False)
    for extra in [events, [dict(type='new')], [None], [dict(type=[])]]:
        check(tmp_path, client, events + extra, False)


@pytest.mark.parametrize('kind', ['function_call', 'custom_tool_call'])
def test_records_first_sol_attempt_even_when_incomplete(tmp_path, kind):
    events = sol()[:1]
    names = []
    for i in range(2):
        item = dict(type=kind, id=str(i), call_id=f'call{i}', name='private', status='denied')
        names.append(item['name'])
        events.append(dict(type='response.output_item.added', item=item, output_index=i))
        check(tmp_path, 'sol', events, False, names)
        events.append(dict(type='response.output_item.done', item=item, output_index=i))
    check(tmp_path, 'sol', events, False, names)


def test_claude_attempt_survives_missing_start_or_summary(tmp_path):
    events = sonnet()
    tool = dict(type='tool_use', name='private', id='t', input={})
    events[2]['event']['content_block'] = tool
    events[3]['event']['delta'] = dict(type='input_json_delta', partial_json='{}')
    events[5]['message']['content'] = [tool]
    events[6]['event']['delta']['stop_reason'] = 'tool_use'
    for sample in [events, events[:3], events[:2] + events[3:]]:
        check(tmp_path, 'sonnet', sample, False, ['private'])


def test_mismatches_and_unsupported_items(tmp_path):
    for index, change in [(1, dict(id='other')), (2, dict(role='user')),
                          (2, dict(type='computer_call'))]:
        events = sol()
        events[index]['item'].update(change)
        check(tmp_path, 'sol', events, False, ['computer_call'] if change.get('type') else [])
    events = sol()
    events[-1]['response']['output'].append(dict(type='function_call', id='f',
                                                call_id='c', name='private'))
    check(tmp_path, 'sol', events, False, ['private'])
    events = sonnet()
    events[5]['message']['content'][0]['text'] = 'different'
    check(tmp_path, 'sonnet', events, False)


@pytest.mark.parametrize('bad', [b'\xff', b'{}', b'null', b'{"type":"x","type":"system","subtype":"init"}'])
def test_bad_or_mixed_transport(tmp_path, bad):
    recorder = Recorder(tmp_path / 'log', 'sol')
    assert not streams.observe('sol', [bad, *encoded('sol', sol())], recorder)
    assert not streams.observe('sonnet', [bad, *encoded('sonnet', sonnet()[1:])], recorder)
    assert not streams.observe('invalid', encoded('sonnet', sonnet()), recorder)
    assert recorder.finish() == []


def test_observed_aggregate_order_and_status(tmp_path):
    events = sonnet()
    events[4], events[5] = events[5], events[4]
    status = dict(type='system', subtype='status')
    events.insert(1, status)
    events.insert(-1, status)
    check(tmp_path, 'sonnet', events, True)


def test_missing_call_id_still_records_name(tmp_path):
    events = sol()[:2]
    events[1]['item'] = dict(type='function_call', name='private', id='f')
    check(tmp_path, 'sol', events, False, ['private'])


def test_model_and_tool_drift(tmp_path):
    for value in (None, 'gpt-6'):
        rows = sol()
        rows[0]['response']['model'] = value
        check(tmp_path, 'sol', rows, False)
        rows = sonnet()
        rows[1]['event']['message']['model'] = value
        check(tmp_path, 'sonnet', rows, False)
    rows = sonnet()
    rows[0]['tools'] = ['Bash']
    check(tmp_path, 'sonnet', rows, False)


def test_other_call_types_are_not_silent(tmp_path):
    rows = sol()
    rows[1]['item'] = dict(type='web_search_call', id='f')
    check(tmp_path, 'sol', rows, False, ['web_search_call'])
    rows = sonnet()
    rows[2]['event']['content_block'] = dict(type='server_tool_use', name='search', id='foo')
    check(tmp_path, 'sonnet', rows, False, ['search'])


def test_denial_only_and_conflicting_models(tmp_path):
    for field in [None, {}, 'unknown', [None]]:
        rows = sonnet()
        rows[-1]['permission_denials'] = field
        check(tmp_path, 'sonnet', rows, False)
    rows = sonnet()
    rows[-1]['permission_denials'] = [dict(tool_name='Bash', tool_use_id='a')]
    check(tmp_path, 'sonnet', rows, False, ['Bash'])
    rows[2]['event']['content_block'] = dict(type='tool_use', id='a', name='Bash')
    check(tmp_path, 'sonnet', rows, False, ['Bash'])
    rows = sonnet()
    rows[0]['model'] = 'other'
    check(tmp_path, 'sonnet', rows, False)
    rows = sol()
    rows[-1]['response']['model'] = 'other'
    check(tmp_path, 'sol', rows, False)
