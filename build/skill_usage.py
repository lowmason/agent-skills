'''Scan Claude Code transcripts for personal-skill usage: build/skill_usage.py.

This unit locates the transcript files of work repos and maps each one to its repo,
then extracts the skill usage events from each file.
'''
import collections
import json
import re
from dataclasses import dataclass
from pathlib import Path

ALWAYS_EXCLUDED = frozenset({'agent-skills'})
ARCHIVE_DIR = 'archive'
WORKTREE_MARKER = '--claude-worktrees-'
ARCHIVE_PREFIX = f'{ARCHIVE_DIR}-'
SUBAGENTS_DIR = 'subagents'
KINDS = ('dispatch', 'slash', 'read')
SKILL_TOOL = 'Skill'
READ_TOOL = 'Read'
SKILLS_PART = 'skills'
PLUGIN_PARTS = ('.claude', 'plugins')
COMMAND_PATTERN = re.compile(r'<command-name>/?([^<>]+)</command-name>')


class ScanError(Exception):
    '''A transcript has a shape the scan does not know.'''


@dataclass(frozen=True)
class SessionFile:
    path: Path
    session_id: str
    repo: str
    in_subagent: bool


def personal_skills(skills_dir: Path) -> frozenset[str]:
    return frozenset(
        child.name for child in skills_dir.iterdir() if (child / 'SKILL.md').is_file()
    )


def encode_path(path: str) -> str:
    return re.sub(r'[^A-Za-z0-9-]', '-', path)


def repo_for_cwd(cwd: str, projects_root: Path) -> str | None:
    try:
        parts = Path(cwd).relative_to(projects_root).parts
    except ValueError:
        return None
    if parts[:1] == (ARCHIVE_DIR,):
        parts = parts[1:]
    return parts[0] if parts else None


def _longest_match(rest: str, parent: Path, skip: frozenset[str] = frozenset()) -> str | None:
    best = None
    if not parent.is_dir():
        return None
    for child in parent.iterdir():
        if not child.is_dir() or child.name in skip:
            continue
        encoded = encode_path(child.name)
        if rest == encoded or rest.startswith(f'{encoded}-'):
            if best is None or len(encoded) > len(encode_path(best)):
                best = child.name
    return best


def repo_for_folder(folder: str, projects_root: Path) -> str | None:
    prefix = f'{encode_path(str(projects_root))}-'
    if not folder.startswith(prefix):
        return None
    rest = folder[len(prefix):].split(WORKTREE_MARKER)[0]
    if rest.startswith(ARCHIVE_PREFIX):
        rest = rest[len(ARCHIVE_PREFIX):]
        parent = projects_root / ARCHIVE_DIR
        skip = frozenset()
    else:
        parent = projects_root
        skip = frozenset({ARCHIVE_DIR})
    return _longest_match(rest, parent, skip) or rest or None


def _first_cwd(path: Path) -> str | None:
    with path.open(encoding='utf-8') as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict) and isinstance(record.get('cwd'), str):
                return record['cwd']
    return None


def _main_repo(folder: Path, session_id: str, projects_root: Path) -> str | None:
    main = folder / f'{session_id}.jsonl'
    cwd = _first_cwd(main) if main.is_file() else None
    if cwd is not None:
        return repo_for_cwd(cwd, projects_root)
    return repo_for_folder(folder.name, projects_root)


def find_sessions(
    claude_dir: Path,
    projects_root: Path,
    exclude: frozenset[str] = frozenset(),
    aliases: dict[str, str] | None = None,
) -> list[SessionFile]:
    aliases = aliases or {}
    dropped = ALWAYS_EXCLUDED | exclude
    sessions = []
    for folder in sorted(p for p in claude_dir.iterdir() if p.is_dir()):
        candidates = [(path, path.stem, False) for path in folder.glob('*.jsonl')]
        for subdir in folder.glob(f'*/{SUBAGENTS_DIR}'):
            candidates += [(path, subdir.parent.name, True) for path in subdir.glob('*.jsonl')]
        repos: dict[str, str | None] = {}
        for path, session_id, in_subagent in candidates:
            if session_id not in repos:
                repos[session_id] = _main_repo(folder, session_id, projects_root)
            repo = repos[session_id]
            if repo is None:
                continue
            repo = aliases.get(repo, repo)
            if repo in dropped:
                continue
            sessions.append(SessionFile(path, session_id, repo, in_subagent))
    return sorted(sessions, key=lambda session: session.path)


@dataclass(frozen=True)
class Event:
    repo: str
    session_id: str
    timestamp: str
    skill: str
    kind: str
    in_subagent: bool


def _skill_of_read(file_path: str, skills: frozenset[str]) -> str | None:
    parts = Path(file_path).parts
    if any(parts[i:i + 2] == PLUGIN_PARTS for i in range(len(parts))):
        return None
    for i in range(len(parts) - 2):
        if parts[i] == SKILLS_PART and parts[i + 1] in skills:
            return parts[i + 1]
    return None


def _blocks(record: dict) -> list[dict]:
    message = record.get('message')
    content = message.get('content') if isinstance(message, dict) else None
    if not isinstance(content, list):
        return []
    return [block for block in content if isinstance(block, dict)]


def _user_text(record: dict) -> str:
    message = record.get('message')
    content = message.get('content') if isinstance(message, dict) else None
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ''
    return '\n'.join(
        block['text'] for block in content
        if isinstance(block, dict) and block.get('type') == 'text' and isinstance(block.get('text'), str)
    )


def extract_events(
    sf: SessionFile,
    skills: frozenset[str],
    skipped: list[str] | None = None,
    read_stats: collections.Counter | None = None,
) -> list[Event]:
    events: list[Event] = []
    seen_tool_ids: set[str] = set()
    seen_slash_uuids: set[str] = set()
    with sf.path.open('rb') as handle:
        for lineno, raw in enumerate(handle, start=1):
            where = f'{sf.path}:{lineno}'
            try:
                record = json.loads(raw.decode('utf-8'))
            except UnicodeDecodeError:
                problem = f'{where}: invalid UTF-8'
            except ValueError:
                problem = f'{where}: invalid JSON'
            else:
                problem = None if isinstance(record, dict) else f'{where}: not a JSON object'
            if problem is None:
                try:
                    events += _record_events(
                        record, sf, skills, where, seen_tool_ids, seen_slash_uuids, read_stats,
                    )
                    continue
                except ScanError as error:
                    problem = str(error)
            if skipped is None:
                raise ScanError(problem)
            skipped.append(problem)
    return events


def _record_events(
    record: dict,
    sf: SessionFile,
    skills: frozenset[str],
    where: str,
    seen_tool_ids: set[str],
    seen_slash_uuids: set[str],
    read_stats: collections.Counter | None,
) -> list[Event]:
    in_subagent = sf.in_subagent or record.get('isSidechain') is True
    found: list[tuple[str, str]] = []
    record_type = record.get('type')
    if record_type == 'assistant':
        for block in _blocks(record):
            if block.get('type') != 'tool_use' or block.get('name') not in (SKILL_TOOL, READ_TOOL):
                continue
            tool_id = block.get('id')
            if isinstance(tool_id, str):
                if tool_id in seen_tool_ids:
                    continue
                seen_tool_ids.add(tool_id)
            tool_input = block.get('input')
            tool_input = tool_input if isinstance(tool_input, dict) else {}
            if block['name'] == SKILL_TOOL:
                name = tool_input.get('skill')
                if not isinstance(name, str):
                    raise ScanError(f'{where}: Skill tool_use without input.skill')
                found.append(('dispatch', name))
                continue
            if read_stats is not None:
                read_stats['reads'] += 1
            file_path = tool_input.get('file_path')
            if not isinstance(file_path, str):
                if read_stats is not None:
                    read_stats['bad_reads'] += 1
                continue
            name = _skill_of_read(file_path, skills)
            if name is not None:
                found.append(('read', name))
    elif record_type == 'user':
        uuid = record.get('uuid')
        if not (isinstance(uuid, str) and uuid in seen_slash_uuids):
            found += [('slash', match.strip()) for match in COMMAND_PATTERN.findall(_user_text(record))]
            if isinstance(uuid, str):
                seen_slash_uuids.add(uuid)
    found = [(kind, name) for kind, name in found if name in skills]
    if not found:
        return []
    timestamp = record.get('timestamp')
    if not isinstance(timestamp, str):
        raise ScanError(f'{where}: event record without timestamp')
    return [Event(sf.repo, sf.session_id, timestamp, name, kind, in_subagent) for kind, name in found]
