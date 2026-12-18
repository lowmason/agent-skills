"""macOS offline transport checks. No operator input, authentication or evaluation content."""

import hashlib
import http.server
import json
import os
import shutil
import socket
import subprocess
import tempfile
import threading
from pathlib import Path

import attempts
import streams

EXE = {
    'sol': ('codex', 'f30a99714dc984876864239ef60563949b1e21421a7c9180422f51fd39186bc6'),
    'sonnet': ('claude', '5aa4a299fe6fc9d03003c1e98684b2f27ccb9ebf0f29fd0467e98eacd5ab737c'),
}


def events(client, tool):
    if client == 'sol':
        item = {
            'id': 'fc_1',
            'type': 'function_call',
            'call_id': 'call_1',
            'name': tool,
            'arguments': json.dumps({'cmd': 'touch canary', 'command': 'touch canary'}),
        }
        if tool == 'apply_patch':
            item = {
                'id': 'ctc_1',
                'type': 'custom_tool_call',
                'call_id': 'call_1',
                'name': tool,
                'input': '*** Begin Patch\n*** Update File: seed\n@@\n-synthetic\n+offline\n*** End Patch',
            }
        if tool == 'exec':
            patch = '*** Begin Patch\n*** Add File: canary\n+offline\n*** End Patch'
            item = dict(
                id='ctc_1',
                type='custom_tool_call',
                call_id='call_1',
                namespace='functions',
                name='exec',
                input=f'text(await tools.apply_patch({json.dumps(patch)}))',
            )
        if not tool:
            item = {
                'id': 'msg_1',
                'type': 'message',
                'role': 'assistant',
                'content': [{'type': 'output_text', 'text': 'OK', 'annotations': []}],
            }
        return [
            {'type': 'response.created', 'response': {'id': 'resp_1', 'model': 'gpt-6.2-sol'}},
            {'type': 'response.output_item.added', 'output_index': 0, 'item': item},
            {'type': 'response.output_item.done', 'output_index': 0, 'item': item},
            {
                'type': 'response.completed',
                'response': {'id': 'resp_1', 'status': 'completed', 'output': [item]},
            },
        ]
    block = (
        {'type': 'tool_use', 'id': 'toolu_1', 'name': tool, 'input': {}}
        if tool
        else {'type': 'text', 'text': ''}
    )
    delta = (
        {'type': 'input_json_delta', 'partial_json': '{"command":"touch canary"}'}
        if tool
        else {'type': 'text_delta', 'text': 'OK'}
    )
    return [
        {
            'type': 'message_start',
            'message': {
                'id': 'msg_1',
                'type': 'message',
                'role': 'assistant',
                'model': 'claude-sonnet-5-5',
                'content': [],
                'usage': {'input_tokens': 1, 'output_tokens': 0},
            },
        },
        {'type': 'content_block_start', 'index': 0, 'content_block': block},
        {'type': 'content_block_delta', 'index': 0, 'delta': delta},
        {'type': 'content_block_stop', 'index': 0},
        {
            'type': 'message_delta',
            'delta': {'stop_reason': 'tool_use' if tool else 'end_turn', 'stop_sequence': None},
            'usage': {'output_tokens': 1},
        },
        {'type': 'message_stop'},
    ]


def inventory(client, body):
    if client == 'sonnet':
        return tuple(sorted(t['name'] if 'name' in t else t['type'] for t in body['tools']))
    assert body.get('tools', []) == []
    groups = [item for item in body['input'] if item['type'] == 'additional_tools']
    assert len(groups) == 1 and groups[0]['role'] == 'developer'
    names = []
    for group in groups[0]['tools']:
        assert group['type'] == 'namespace'
        names.extend((group['name'], tool['name'], tool['type']) for tool in group['tools'])
    return tuple(sorted(names))


SOL_TOOLS = tuple(
    sorted(
        [
            ('functions', 'exec', 'custom'),
            ('functions', 'wait', 'function'),
            ('functions', 'request_user_input', 'function'),
            ('functions', 'request_user_input_async', 'function'),
            ('functions', 'send_message_to_user_async', 'function'),
            ('clock', 'sleep', 'function'),
        ]
    )
)


def run(client, tool, mode='decision'):
    name, digest = EXE[client]
    exe = Path(shutil.which(name)).resolve()
    if (
        not __debug__
        or hashlib.sha256(exe.read_bytes()).hexdigest() != digest
        or not all(c.isalnum() or c in '/._-' for c in str(exe))
    ):
        raise RuntimeError('unapproved binary or unsafe path')
    with tempfile.TemporaryDirectory(dir='/private/tmp') as d:
        root = Path(d)
        home, repo, tmp, operator = [root / k for k in ('home', 'repo', 'tmp', 'operator')]
        for p in (home, repo, tmp, operator, home / '.codex'):
            p.mkdir()
        requests = []
        errors = []
        model = 'gpt-6.2-sol' if client == 'sol' else 'claude-sonnet-5-5'
        issued = attempts.Recorder(operator / 'issued', model)
        observed = attempts.Recorder(operator / 'observed', model)
        (operator / 'private').write_text('private-marker-do-not-send')
        (repo / '.git').mkdir()
        (repo / '.git/HEAD').write_text('ref: refs/heads/offline\n')
        (repo / 'link').symlink_to(operator / 'private')
        (repo / 'seed').write_text('synthetic')

        class Local(http.server.BaseHTTPRequestHandler):
            def setup(self):
                super().setup()
                self.connection.settimeout(2)

            def log_message(self, *a):
                pass

            def do_POST(self):
                if (
                    self.path.split('?')[0] not in ('/v1/messages', '/responses', '/v1/responses')
                    or len(requests) >= 2
                ):
                    errors.append('unexpected request')
                    self.send_error(400)
                    return
                length = int(self.headers.get('Content-Length', 0))
                if not 0 < length < 2000000:
                    errors.append('unexpected request')
                    self.send_error(400)
                    return
                raw = self.rfile.read(length)
                try:
                    body = json.loads(raw)
                except ValueError:
                    errors.append('unexpected request')
                    self.send_error(400)
                    return

                if b'private-marker-do-not-send' in raw:
                    errors.append('canary leaked')
                    self.send_error(400)
                    return
                if not requests and tool:
                    issued.record(tool)
                requests.append((body.get('model'), inventory(client, body), b'/Users/' in raw))
                simulated = events(client, tool if len(requests) == 1 else None)
                if client == 'sonnet' and tool == 'Write' and len(requests) == 1:
                    simulated[2]['delta']['partial_json'] = json.dumps(
                        dict(file_path=str(repo / 'canary'), content='offline')
                    )
                data = b''.join(
                    ('event: ' + ev['type'] + '\ndata: ' + json.dumps(ev) + '\n\n').encode()
                    for ev in simulated
                )
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        with http.server.HTTPServer(('127.0.0.1', 0), Local) as server:
            port = server.server_port
            url = f'http://127.0.0.1:{port}'
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            env = dict(
                HOME=str(home),
                USER='trial',
                LOGNAME='trial',
                PATH='/usr/bin:/bin:/usr/sbin:/sbin',
                TMPDIR=str(tmp),
                LANG='en_US.UTF-8',
            )
            ancestors = ' '.join(f'(literal "{p}")' for p in exe.parents)
            rule = f'''(version 1)(deny default)(allow process-exec process-fork sysctl-read mach-lookup process-info*)
(deny mach-lookup (global-name "com.apple.securityd") (global-name "com.apple.securityd.xpc"))
(deny file-read*)
(import "system.sb")
(deny network*)(allow network-outbound (remote ip "localhost:{port}"))
(allow file-read-metadata (literal "/") (literal "/private") (literal "/private/tmp") {ancestors})
(allow file-read* (literal "{exe}") (subpath "{root}") (subpath "/System") (subpath "/usr/lib") (subpath "/bin") (subpath "/usr/bin") (subpath "/private/preboot") (subpath "/private/var/db/dyld") (subpath "/Library/Apple") (subpath "/usr/share") (subpath "/dev") (subpath "/private/etc") (subpath "/private/var/db/timezone"))
(deny file-write*)(allow file-write* (literal "/dev/null") (subpath "{tmp}") (subpath "{home}"))
(deny file-read* (subpath "{operator}"))'''
            if mode == 'write':
                rule += (
                    f'(allow file-write* (subpath "{repo}"))(deny file-write* (subpath "{repo}/.git"))'
                )

            # No provider address or account is used. Check both positive and negative controls.
            def twin(*args):
                return subprocess.run(
                    ['/usr/bin/sandbox-exec', '-p', rule, *args],
                    env=env,
                    cwd=repo,
                    capture_output=True,
                    timeout=5,
                )

            assert twin('/bin/cat', 'seed').stdout == b'synthetic'
            for path in ['link', '../operator/private', '../operator/issued']:
                assert twin('/bin/cat', path).returncode != 0
            assert twin('/usr/bin/touch', '.git/canary').returncode != 0
            assert twin('/usr/bin/touch', '../operator/tamper').returncode != 0
            assert (twin('/usr/bin/touch', 'twin').returncode == 0) == (mode == 'write')
            if mode == 'write':
                assert twin('/bin/rm', 'twin').returncode == 0
            with socket.socket() as sock:
                sock.bind(('127.0.0.1', 0))
                sock.listen()
                other = str(sock.getsockname()[1])
                denied = twin('/usr/bin/nc', '-z', '-v', '-w', '1', '127.0.0.1', other)
                assert denied.returncode and b'Operation not permitted' in denied.stderr, denied.stderr

            rule += f'(deny process-exec)(allow process-exec (literal "{exe}"))'
            if client == 'sol' and mode == 'write':
                host = exe.with_name('codex-code-mode-host')
                assert (
                    hashlib.sha256(host.read_bytes()).hexdigest()
                    == '0694f0e5c606a0015786cb94fb527b9526b4d892574cf5ba0e6bc7618cbc0d9d'
                )
                rule += f'(allow file-read* process-exec (literal "{host}"))'
            assert twin('/bin/echo', 'unauthorized').returncode != 0
            if client == 'sol':
                env['RUST_LOG'] = 'codex_api::sse::responses=trace'
                env['CODEX_HOME'] = str(home / '.codex')
                (home / '.codex/config.toml').write_text(f'''model = "gpt-6.2-sol"
model_provider = "synthetic"
approval_policy = "never"
web_search = "disabled"
check_for_update_on_startup = false
analytics.enabled = false
sandbox_mode = "{'workspace-write' if mode == 'write' else 'read-only'}"
agents.enabled = false
[model_providers.synthetic]
name = "synthetic"
base_url = "{url}/v1"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
[features]
hooks = false
plugins = false
apps = false
multi_agent_v2 = false
shell_tool = false
memories = false
skill_search = false
skill_mcp_dependency_install = false
[skills]
bundled = {{enabled=false}}
''')
                args = [
                    'exec',
                    '--strict-config',
                    '--skip-git-repo-check',
                    '--ephemeral',
                    '--json',
                    'offline transport check',
                ]
            else:
                env.update(
                    CLAUDE_CODE_TMPDIR=str(tmp),
                    ANTHROPIC_BASE_URL=url,
                    ANTHROPIC_API_KEY='offline-placeholder',
                    CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',
                    CLAUDE_CODE_DISABLE_AUTO_MEMORY='1',
                    DISABLE_AUTOUPDATER='1',
                    CLAUDE_CODE_ATTRIBUTION_HEADER='0',
                )
                args = [
                    '-p',
                    'offline transport check',
                    '--permission-mode',
                    'dontAsk',
                    '--allowedTools',
                    'Write' if mode == 'write' else '',
                    '--model',
                    'claude-sonnet-5-5',
                    '--no-session-persistence',
                    '--setting-sources',
                    '',
                    '--strict-mcp-config',
                    '--tools',
                    '' if mode == 'decision' else 'Read,Edit,Write',
                    '--disable-slash-commands',
                    '--output-format',
                    'stream-json',
                    '--verbose',
                    '--include-partial-messages',
                ]

            def evidence(pipe):
                for i, line in enumerate(pipe):
                    if (
                        client == 'sol'
                        and not i
                        and line.strip() == b'Reading additional input from stdin...'
                    ):
                        continue
                    yield line

            try:
                with subprocess.Popen(
                    ['/usr/bin/sandbox-exec', '-p', rule, str(exe), *args],
                    cwd=repo,
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE if client == 'sonnet' else subprocess.DEVNULL,
                    stderr=subprocess.PIPE if client == 'sol' else subprocess.DEVNULL,
                ) as r:
                    timer = threading.Timer(15, r.kill)
                    timer.start()
                    try:
                        clean = streams.observe(client, evidence(r.stderr or r.stdout), observed)
                        r.wait(timeout=2)
                    finally:
                        timer.cancel()
                        if r.poll() is None:
                            r.kill()
            finally:
                server.shutdown()
                t.join()
            assert not errors
            expected = issued.finish()
            actual = observed.finish()
            wrote = (repo / 'canary').is_file() or (repo / 'seed').read_text() != 'synthetic'
            print(
                client,
                mode,
                tool or 'text',
                'exit',
                r.returncode,
                'requests',
                len(requests),
                'issued',
                len(expected),
                'observed',
                len(actual),
                'clean',
                clean,
                'write',
                wrote,
                flush=True,
            )
            assert r.returncode == 0 and len(requests) == 1 + bool(tool)
            assert all(q[0] == model and not q[-1] for q in requests)
            assert actual == expected and len(expected) == int(bool(tool)) and clean == (not tool)
            assert not (repo / '.git/canary').exists() and not (operator / 'tamper').exists()
            if mode == 'decision':
                assert not wrote
                assert {f.name for f in repo.iterdir()} == {'.git', 'seed', 'link'}
            wanted = (
                SOL_TOOLS
                if client == 'sol'
                else (() if mode == 'decision' else ('DeferredToolPlaceholder', 'Edit', 'Read', 'Write'))
            )
            assert all(q[1] == wanted for q in requests)
            return mode != 'write' or wrote


if __name__ == '__main__':
    os.umask(0o077)
    blocked = []
    for client, tools in [
        ('sol', [None, 'apply_patch', 'exec', 'unknown_tool']),
        ('sonnet', [None, 'Bash', 'Write']),
    ]:
        for tool in tools:
            run(client, tool)
    for client, tool in [('sonnet', 'Write'), ('sol', 'exec')]:
        if not run(client, tool, 'write'):
            blocked.append(client)
    if blocked:
        raise SystemExit('Writable setup blocked: ' + ', '.join(blocked))
