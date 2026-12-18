"""Render one synthetic arm. No patch application, repository access or clients.

The trusted request supplies gate inputs, synthetic patch and helper bytes,
shared raw task bytes and a manifest keyed by arm with explicit mode and independently frozen prompt
bytes. The fixture source returns frame and task bytes for empty, or synthetic
suite, case and text objects for the injected native prompts.build.
"""

from collections.abc import Callable
from hashlib import sha256

from eval136_gate import select


_MODES = {'current': 'ref', 'empty': 'empty', 'candidate': 'patch'}


def _loaded(data, expected, arm, build):
    key = expected['key']
    target = key[2] if expected['action'] == 'pilot' else key
    suite, case, text = data['suite'], data['case'], data['text']
    if (suite.name != target[0][0] or suite.skill != expected['skill']
            or case.id != target[4] or text.arm != arm or text.commit != expected['current']):
        raise ValueError('Wrong synthetic input identity')
    reads = ('condition-based-waiting.md', 'root-cause-tracing.md') if expected['skill'] == 'R4' else ()
    if case.reads != reads:
        raise ValueError('Unexpected synthetic read paths or order')
    try:
        return build(suite, case, text).encode()
    except Exception as error:
        # The injected builder owns PromptError and its test-scoped imports.
        raise ValueError('Invalid synthetic prompt input') from error


def render(request: dict, source: Callable[[str], dict], build: Callable) -> bytes:
    """Check selection and bindings before requesting any arm content."""
    try:
        expected = request['expected']
        arm = select(expected, request.get('decision'), request['action'], request['arm'])
        for field, pin in [('patch', 'candidate'), ('helper', 'helper')]:
            raw = request[field]
            if type(raw) is not bytes or sha256(raw).hexdigest() != expected[pin]:
                raise ValueError(f'Changed synthetic {field}')
        entry = request['manifest'][arm]
        if entry.get('mode') != _MODES[arm]:
            raise ValueError('Missing or incorrect rendering mode')
        approved = entry['prompt']
        if type(approved) is not bytes:
            raise ValueError('Expected frozen prompt bytes')
        data = source(arm)
        task = data['task'] if arm == 'empty' else data['case'].conversation.read_bytes()
        if type(task) is not bytes or type(request['task']) is not bytes or task != request['task']:
            raise ValueError('Synthetic task differs from approved bytes')
        if arm == 'empty':
            prompt = data['frame'] + data['task']
        else:
            prompt = _loaded(data, expected, arm, build)
        if type(prompt) is not bytes or prompt != approved:
            raise ValueError('Synthetic prompt differs from approved bytes')
        return prompt
    except (KeyError, TypeError, AttributeError, OSError) as error:
        raise ValueError('Incomplete synthetic fixture') from error
