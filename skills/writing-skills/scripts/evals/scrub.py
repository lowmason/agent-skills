"""skills/writing-skills/scripts/evals/ VOID rule and scrub for one kept rep: void reasons first, then the drop and the scrub.

The identity forms are ported unchanged in behavior from plan 123's kit
(specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/kit_identity.py). They come from local
config only: `git config --global user.name` and `user.email`, $USER, and the login account's
`emailAddress`, `fullName` and `displayName` in ~/.claude.json (`oauthAccount`). They live in memory.
Nothing here writes a value to a file or prints one.

The forms, each matched without regard to case and only where no letter or digit touches it:
- each email address, as `<USER-EMAIL>`;
- each address's local part (the text before `@`), as `<USER-EMAIL-LOCAL>`;
- each full name, as `<USER-NAME>`;
- each part of a name or of a local part (split on blanks, `.`, `_`, `-` and `+`), as `<USER-NAME>`;
- $USER, as `$USER`.
A value shorter than three characters is left out. Longer values are replaced first, and a value
met twice keeps its first token.

The VOID rule is ported from the same kit's show_reps.py, read on the raw rep before any key is dropped.
"""

import json
import os
import re
import subprocess
from pathlib import Path

MIN_LENGTH = 3
EMAIL = '<USER-EMAIL>'
LOCAL = '<USER-EMAIL-LOCAL>'
NAME = '<USER-NAME>'
USER = '$USER'
PART_SPLIT = re.compile(r'[\s._+\-]+')

# Plan 123: in a cloud container, the global git identity is the agent's commit identity, not the
# user's. As a form it would rewrite every model name (`claude-opus-5-5`) in a kept rep, so it is
# left out. The user's identity still comes from the login account.
AGENT_GIT_IDENTITY = frozenset({'claude', 'noreply@anthropic.com'})

DROP_KEYS = frozenset({'origin', 'session_id', 'uuid', 'credential_expires_at'})
KINDS = {EMAIL: 'email', LOCAL: 'local part', NAME: 'name', USER: 'user'}
KIND_ORDER = ('email', 'local part', 'name', 'user', 'home')
RUN_TOKEN = '$REPRUN'
HOME_TOKEN = '~'
PRIVATE_PREFIX = '/private'
ROOT = '/'
SUCCESS = 'success'
MESSAGE = 'message'
ONE_TURN = 1
MAX_MODELS = 1


class PrivacyLeak(Exception):
    pass


def _git(key: str) -> str:
    result = subprocess.run(['git', 'config', '--global', key], capture_output=True, text=True)
    return result.stdout.strip()


def _account() -> dict:
    try:
        return json.loads((Path.home() / '.claude.json').read_text()).get('oauthAccount') or {}
    except (OSError, ValueError):
        return {}


def _git_user(key: str) -> str:
    value = _git(key)
    return '' if value.strip().lower() in AGENT_GIT_IDENTITY else value


def forms() -> list[tuple[str, str]]:
    """Return (value, token) pairs, longest value first. The values are private: never print them."""
    account = _account()
    emails = [_git_user('user.email'), account.get('emailAddress') or '']
    names = [_git_user('user.name'), account.get('fullName') or '', account.get('displayName') or '']
    locals_ = [email.split('@', 1)[0] for email in emails if '@' in email]
    pairs = [(email, EMAIL) for email in emails] + [(local, LOCAL) for local in locals_]
    pairs += [(name, NAME) for name in names]
    pairs += [(part, NAME) for value in names + locals_ for part in PART_SPLIT.split(value)]
    pairs.append((os.environ.get('USER', ''), USER))
    chosen = {}
    for value, token in pairs:
        value = value.strip()
        if len(value) >= MIN_LENGTH and value.lower() not in chosen:
            chosen[value.lower()] = (value, token)
    return sorted(chosen.values(), key=lambda pair: -len(pair[0]))


def pattern(value: str) -> re.Pattern:
    return re.compile(rf'(?<![A-Za-z0-9]){re.escape(value)}(?![A-Za-z0-9])', re.I)


def _origin_nonnull(value) -> bool:
    if isinstance(value, dict):
        if value.get('origin') is not None:
            return True
        return any(_origin_nonnull(v) for v in value.values())
    if isinstance(value, list):
        return any(_origin_nonnull(v) for v in value)
    return False


def _parse(raw_text: str):
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def _bad_result_index(value) -> bool:
    return isinstance(value, bool) or not isinstance(value, int) or value != 0


def void_reasons(raw_text: str) -> list[str]:
    """Return why a raw rep is VOID, read before any key is dropped; [] for a scored rep."""
    data = _parse(raw_text)
    if data is None:
        return ['unreadable JSON']
    reasons = []
    if data.get('is_error'):
        reasons.append('is_error')
    if data.get('subtype') != SUCCESS:
        reasons.append(f'subtype={data.get("subtype")}')
    if not str(data.get('result') or '').strip():
        reasons.append('empty result')
    result_index = data.get('result_index', 0)
    if _bad_result_index(result_index):
        reasons.append(f'result_index={result_index}')
    if _origin_nonnull(data):
        reasons.append('origin non-null')
    if data.get('num_turns') != ONE_TURN:
        reasons.append(f'num_turns={data.get("num_turns")}')
    iterations = (data.get('usage') or {}).get('iterations')
    if isinstance(iterations, list):
        kinds = sorted({str(i.get('type')) for i in iterations if isinstance(i, dict)} - {MESSAGE})
        if kinds:
            reasons.append(f'iterations={",".join(kinds)}')
    models = len(data.get('modelUsage') or {})
    if models > MAX_MODELS:
        reasons.append(f'models={models}')
    return reasons


def _drop_keys(value):
    if isinstance(value, dict):
        return {k: _drop_keys(v) for k, v in value.items() if k not in DROP_KEYS}
    if isinstance(value, list):
        return [_drop_keys(v) for v in value]
    return value


def scrub_text(text: str, run_dir: str, pairs=None) -> str:
    """Write the run directory (both /tmp forms) as $REPRUN, the home as ~, then the identity forms as tokens."""
    run_dir = run_dir.rstrip('/')
    run_forms = {run_dir}
    if run_dir.startswith(f'{PRIVATE_PREFIX}/'):
        run_forms.add(run_dir[len(PRIVATE_PREFIX):])
    else:
        run_forms.add(PRIVATE_PREFIX + run_dir)
    for form in sorted(run_forms, key=len, reverse=True):
        text = text.replace(form, RUN_TOKEN)
    text = text.replace(str(Path.home()), HOME_TOKEN)
    for value, token in forms() if pairs is None else pairs:
        text = pattern(value).sub(token, text)
    return text


def sweep(text: str, pairs=None) -> list[str]:
    """Return the kinds of identity form or home path left in text, never a value."""
    found = {KINDS[token] for value, token in (forms() if pairs is None else pairs) if pattern(value).search(text)}
    home = str(Path.home())
    homes = str(Path.home().parent).rstrip('/') + '/'
    if homes == ROOT:  # plan 123: a home just under the root has `/` as parent, which every path holds
        homes = home
    if home in text or homes in text:
        found.add('home')
    return [kind for kind in KIND_ORDER if kind in found]


def _scrub_all(value, run_dir: str, pairs):
    if isinstance(value, str):
        return scrub_text(value, run_dir, pairs)
    if isinstance(value, dict):
        return {scrub_text(k, run_dir, pairs): _scrub_all(v, run_dir, pairs) for k, v in value.items()}
    if isinstance(value, list):
        return [_scrub_all(v, run_dir, pairs) for v in value]
    return value


def keep(raw_text: str, run_dir: str, pairs=None) -> dict:
    """Return the kept form of one raw rep: void reasons, DROP_KEYS dropped, every string scrubbed.

    Raises PrivacyLeak, naming only kinds, when the sweep finds a form left in the kept result.
    """
    if pairs is None:
        pairs = forms()
    void = void_reasons(raw_text)
    data = _parse(raw_text)
    kept = {'void': void, 'result': ''} if data is None else {**_drop_keys(data), 'void': void}
    kept = _scrub_all(kept, run_dir, pairs)
    left = sweep(json.dumps(kept, ensure_ascii=False), pairs)
    if left:
        raise PrivacyLeak(f'kept rep still holds: {", ".join(left)}')
    return kept
