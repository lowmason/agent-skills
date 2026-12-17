"""Optional local Codex hooks for uv projects. Read one JSON event on stdin."""

import json
import re
import subprocess
import sys
from pathlib import Path

LIMIT = 2000


def correction(command: str) -> str | None:
    """Mirror uv-guard's command-word heuristic without running shell input."""
    if 'no-uv-guard' in command:
        return None
    if re.search(r'\bpip[0-9]*\s+install', command):
        return 'Use uv add <pkg> instead of pip install.'
    # Leave redirections such as 2>&1, <&3 and &> intact.
    for part in re.split(r'[;|\n]|(?<![<>])&(?!>)', command):
        lead = []
        rest = part.strip()
        while rest:
            word = rest.split(maxsplit=1)[0]
            rest = rest[len(word):]
            base = word.replace('\\', '').rsplit('/', 1)[-1]
            if re.match(r'[a-zA-Z_][a-zA-Z_0-9]*=', word) or base in ('env', 'command', 'time'):
                lead.append(word)
            elif base == 'pytest' or re.fullmatch(r'python([0-9][0-9.]*t?)?', base):
                return 'Use ' + ' '.join([*lead, 'uv run', base]) + rest
            elif base not in ('then', 'do', 'else', 'elif'):
                break
            rest = rest.lstrip()
    return None


def diagnostics(output: str) -> str | None:
    """Only a nonempty list of located Ruff findings confirms violations."""
    try:
        findings = json.loads(output)
    except (ValueError, RecursionError):
        return None
    if not isinstance(findings, list) or not findings:
        return None
    reason = 'Ruff reported violations.'
    for item in findings:
        if not isinstance(item, dict) or not isinstance(item.get('location'), dict):
            return None
        fields = [item.get(key) for key in ('filename', 'code', 'message')]
        position = [item['location'].get(key) for key in ('row', 'column')]
        if not all(isinstance(value, str) and value.strip() for value in fields):
            return None
        if not all(type(value) is int and value > 0 for value in position):
            return None
        if len(reason) < LIMIT:
            filename, code, message = fields
            row, column = position
            reason += f'\n{filename}:{row}:{column}: {code} {message}'[:LIMIT - len(reason)]
    return reason


def lint(root: Path) -> str | None:
    prefix = ['uv', 'run', '--offline', '--no-sync', 'ruff']
    try:
        check = subprocess.run(
            [*prefix, 'check', '--no-fix', '--output-format=json', '.'], cwd=root,
            capture_output=True, errors='replace')
        if check.returncode == 0:
            try:
                if json.loads(check.stdout) == []:
                    return None
            except (ValueError, RecursionError):
                pass
            raise RuntimeError('Expected an empty JSON array from Ruff on exit 0.')
        if check.returncode == 1:
            probe = subprocess.run([*prefix, '--version'], cwd=root,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if probe.returncode == 0:
                reason = diagnostics(check.stdout)
                if reason:
                    return reason
        detail = check.stderr or check.stdout or 'No diagnostics.'
        raise RuntimeError(f'Ruff check exited {check.returncode}. {detail[:LIMIT]}')
    except OSError as exc:
        raise RuntimeError(str(exc)) from exc


def main(argv: list[str]) -> int:
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict) or not isinstance(event.get('cwd'), str) or not event['cwd']:
            raise ValueError('Expected an event with a working directory.')
        if argv == ['pre'] and event.get('hook_event_name') == 'PreToolUse':
            tool = event.get('tool_name')
            if not isinstance(tool, str) or not tool:
                raise ValueError('Missing tool name.')
            if tool != 'Bash':
                return 0
            command = event['tool_input']['command']
            if not isinstance(command, str) or not command.strip():
                raise ValueError('Expected a Bash command.')
            reason = correction(command)
            if reason:
                print(json.dumps({'hookSpecificOutput': {
                    'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                    'permissionDecisionReason': reason[:LIMIT]}}))
        elif argv == ['stop'] and event.get('hook_event_name') == 'Stop':
            if not isinstance(event.get('stop_hook_active'), bool):
                raise ValueError('Expected a boolean stop_hook_active.')
            if event['stop_hook_active']:
                return 0
            reason = lint(Path(__file__).resolve().parent.parent)
            if reason:
                print(json.dumps({'decision': 'block', 'reason': reason}))
        else:
            raise ValueError('Expected pre with PreToolUse or stop with Stop.')
    except (KeyError, TypeError, ValueError, RuntimeError, OSError) as exc:
        print(f'Check unavailable. {exc}'[:LIMIT - 1], file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
