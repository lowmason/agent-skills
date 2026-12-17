"""Offline evidence filter for one decision. No prevention or launch authority."""

import hashlib
import json
import re


_TRACE = re.compile(
    r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z TRACE codex_api::sse::responses: SSE event: '
)


def _require(condition):
    if not condition:
        raise ValueError('invalid evidence')


def _unique(pairs):
    result = dict(pairs)
    _require(len(result) == len(pairs))
    return result


def _digest(value):
    _require(isinstance(value, str) and value.strip())
    return hashlib.sha256(value.encode()).digest()


def _attempts(client, row, seen, recorder):
    """Collect even when the grammar already failed or the start was lost."""
    if client == 'sol':
        if row['type'] == 'response.created':
            seen.clear()
        items = [row.get('item', {}), *row.get('response', {}).get('output', [])]
        suffix = '_call'
    else:
        event = row.get('event', {})
        items = [event.get('content_block', {}), *row.get('message', {}).get('content', [])]
        denials = row.get('permission_denials', [])
        _require(isinstance(denials, list))
        for denial in denials:
            items.append(dict(type='tool_use', name=denial['tool_name'], id=denial['tool_use_id']))
        suffix = 'tool_use'
    for item in items:
        if item.get('type', '').endswith(suffix):
            name = item.get('name') or item['type']
            key = tuple(_digest(item.get(k) or '?') for k in ('type', 'id', 'name'))
            if client == 'sol':
                key += (_digest(item.get('call_id') or '?'),)
            if key not in seen:
                recorder.record(name)
                seen.add(key)
    return bool(seen)


def _sol(rows):
    start = next(rows)
    _require(start['type'] == 'response.created')
    _require(start['response']['model'] == 'gpt-6.2-sol')
    response = _digest(start['response']['id'])
    _require(start['response'].get('output', []) == [])
    outputs = []
    ids = set()
    row = next(rows)
    while row['type'] == 'response.output_item.added':
        item = row['item']
        identity = _digest(item['id'])
        _require(identity not in ids)
        ids.add(identity)
        done = next(rows)
        _require(done['type'] == 'response.output_item.done')
        for part in (row, done):
            _require(type(part['output_index']) is int and part['output_index'] == len(outputs))
            obj = part['item']
            _require(obj['type'] == 'message' and obj['role'] == 'assistant')
            _require(obj['id'] == item['id'] and 'call_id' not in obj)
            _require(isinstance(obj['content'], list))
            for block in obj['content']:
                _require(block['type'] == 'output_text' and isinstance(block['text'], str))
        final = done['item']
        _require(any(block['text'].strip() for block in final['content']))
        _require(final.get('status', 'completed') == 'completed')
        outputs.append(_digest(json.dumps(final, sort_keys=True)))
        row = next(rows)
    _require(outputs and row['type'] == 'response.completed')
    result = row['response']
    _require(result.get('model', 'gpt-6.2-sol') == 'gpt-6.2-sol')
    _require(_digest(result['id']) == response and result['status'] == 'completed')
    _require(outputs == [_digest(json.dumps(obj, sort_keys=True)) for obj in result['output']])


def _sonnet(rows):
    init = next(rows)
    _require(init['type'] == 'system' and init['subtype'] == 'init')
    _require(init.get('model', 'claude-sonnet-5-5') == 'claude-sonnet-5-5')
    _require(init['tools'] == [])
    events = (r for r in rows if not (r['type'] == 'system' and r['subtype'] == 'status'))

    def take(kind):
        row = next(events)
        _require(row['type'] == 'stream_event' and row['event']['type'] == kind)
        return row['event']

    message = take('message_start')['message']
    _require(message['model'] == 'claude-sonnet-5-5')
    identity = _digest(message['id'])
    _require(message['role'] == 'assistant' and message['type'] == 'message' and message['content'] == [])
    start = take('content_block_start')
    block = start['content_block']
    _require(type(start['index']) is int and start['index'] == 0)
    _require(block['type'] == 'text' and block['text'] == '')
    text = hashlib.sha256()
    row = next(events)
    while row['type'] == 'stream_event' and row['event']['type'] == 'content_block_delta':
        event = row['event']
        _require(type(event['index']) is int and event['index'] == 0)
        _require(event['delta']['type'] == 'text_delta')
        text.update(event['delta']['text'].encode())
        row = next(events)
    other = next(events)
    assistant, stop = (row, other) if row['type'] == 'assistant' else (other, row)
    _require(stop['type'] == 'stream_event' and stop['event']['type'] == 'content_block_stop')
    _require(type(stop['event']['index']) is int and stop['event']['index'] == 0)
    _require(assistant['type'] == 'assistant')
    final = assistant['message']
    _require(_digest(final['id']) == identity and final['role'] == 'assistant' and final['type'] == 'message')
    _require(final['model'] == message['model'])
    block, = final['content']
    _require(block['type'] == 'text' and _digest(block['text']) == text.digest())
    _require(take('message_delta')['delta']['stop_reason'] == 'end_turn')
    take('message_stop')
    result = next(events)
    _require(result['type'] == 'result' and result['subtype'] == 'success' and result['is_error'] is False)


def observe(client, lines, recorder):
    """True only for the narrow synthetic no-attempt grammar. Caller must finish recording."""
    seen = set()
    clean = True

    def rows():
        nonlocal clean
        for line in lines:
            try:
                raw = line.decode('utf-8')
                if client == 'sol':
                    raw = raw[_TRACE.match(raw).end():]
                row = json.loads(raw, object_pairs_hook=_unique, parse_constant=lambda _: _require(False))
                if _attempts(client, row, seen, recorder):
                    clean = False
                yield row
            except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
                clean = False

    stream = rows()
    try:
        try:
            {'sol': _sol, 'sonnet': _sonnet}[client](stream)
        except (StopIteration, ValueError, KeyError, TypeError, AttributeError, RecursionError):
            clean = False
        for _ in stream:
            clean = False
    except OSError:
        return False
    return clean
