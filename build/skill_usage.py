'''Scan Claude Code transcripts for personal-skill usage: build/skill_usage.py.

This unit locates the transcript files of work repos and maps each one to its repo,
then extracts the skill usage events from each file.
'''
import collections
import json
import re
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path

ALWAYS_EXCLUDED = frozenset({'agent-skills'})
ARCHIVE_DIR = 'archive'
WORKTREE_MARKER = '--claude-worktrees-'
ARCHIVE_PREFIX = f'{ARCHIVE_DIR}-'
SUBAGENTS_DIR = 'subagents'
KINDS = ('dispatch', 'slash', 'read')
STATES = ('described', 'name-only', 'absent', 'unknown')
BAD_READ_SHARE = 0.01
LISTING_ATTACHMENT = 'skill_listing'
INVOKED_ATTACHMENT = 'invoked_skills'
ENTRY_PREFIX = '- '
DESCRIPTION_SEPARATOR = ': '
DATE_LENGTH = 10
SKILL_TOOL = 'Skill'
READ_TOOL = 'Read'
SKILLS_PART = 'skills'
PLUGIN_PARTS = ('.claude', 'plugins')
MAP_KEYS = ('exclude', 'aliases', 'groups')
GROUP_KEYS = ('repos', 'expect')
FRONTMATTER_FENCE = '---'
DESCRIPTION_KEY = 'description:'
BLOCK_INDICATORS = frozenset({'>', '|'})
COMMIT_LINE = re.compile(r'^([0-9a-f]{40}) (\d{4}-\d{2}-\d{2})$')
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
    with path.open(encoding='utf-8', errors='replace') as handle:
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


def _read_records(path: Path, skipped: list[str] | None = None):
    with path.open('rb') as handle:
        for lineno, raw in enumerate(handle, start=1):
            where = f'{path}:{lineno}'
            try:
                record = json.loads(raw.decode('utf-8'))
            except UnicodeDecodeError:
                problem = f'{where}: invalid UTF-8'
            except ValueError:
                problem = f'{where}: invalid JSON'
            else:
                if isinstance(record, dict):
                    yield where, record
                    continue
                problem = f'{where}: not a JSON object'
            if skipped is None:
                raise ScanError(problem)
            skipped.append(problem)


def _attachments(path: Path, kind: str, skipped: list[str] | None = None):
    for where, record in _read_records(path, skipped):
        attachment = record.get('attachment')
        if record.get('type') == 'attachment' and isinstance(attachment, dict) \
                and attachment.get('type') == kind:
            yield where, attachment


def _listed_names(content: str) -> dict[str, str]:
    states = {}
    for line in content.splitlines():
        if not line.startswith(ENTRY_PREFIX):
            continue
        entry = line[len(ENTRY_PREFIX):]
        if DESCRIPTION_SEPARATOR in entry:
            states[entry.split(DESCRIPTION_SEPARATOR, 1)[0]] = 'described'
        else:
            states[entry] = 'name-only'
    return states


def listing_state(
    path: Path, skills: frozenset[str], skipped: list[str] | None = None,
) -> dict[str, str] | None:
    for where, attachment in _attachments(path, LISTING_ATTACHMENT, skipped):
        if attachment.get('isInitial') is not True:
            continue
        names = attachment.get('names')
        content = attachment.get('content')
        if not isinstance(names, list):
            raise ScanError(f'{where}: skill_listing without a names list')
        if not isinstance(content, str):
            raise ScanError(f'{where}: skill_listing without a content string')
        entries = _listed_names(content)
        states = {}
        for skill in skills:
            if skill not in names:
                states[skill] = 'absent'
            elif skill not in entries:
                raise ScanError(f'{where}: {skill} is in names but has no entry in content')
            else:
                states[skill] = entries[skill]
        return states
    return None


def invoked_skills(
    path: Path, skills: frozenset[str], skipped: list[str] | None = None,
) -> frozenset[str]:
    found: set[str] = set()
    for where, attachment in _attachments(path, INVOKED_ATTACHMENT, skipped):
        entries = attachment.get('skills')
        if not isinstance(entries, list):
            raise ScanError(f'{where}: invoked_skills without a skills list')
        for entry in entries:
            name = entry.get('name') if isinstance(entry, dict) else None
            if not isinstance(name, str):
                raise ScanError(f'{where}: invoked_skills entry without a name')
            if name in skills:
                found.add(name)
    return frozenset(found)


@dataclass(frozen=True)
class Session:
    session_id: str
    repo: str
    start: str
    listing: dict[str, str] | None


@dataclass
class ScanResult:
    sessions: dict[str, Session]
    events: list[Event]
    skipped: list[str]
    canary: list[str]
    read_stats: dict[str, int]


def _start(path: Path, skipped: list[str] | None = None) -> str:
    stamps = [
        record['timestamp'] for _, record in _read_records(path, skipped)
        if isinstance(record.get('timestamp'), str)
    ]
    if not stamps:
        raise ScanError(f'{path}: no record has a timestamp')
    return min(stamps)


def scan(
    claude_dir: Path,
    projects_root: Path,
    skills: frozenset[str],
    exclude: frozenset[str] = frozenset(),
    aliases: dict[str, str] | None = None,
    since: str | None = None,
    lenient: bool = False,
) -> ScanResult:
    result = ScanResult({}, [], [], [], {})
    stats: collections.Counter = collections.Counter()
    files = find_sessions(claude_dir, projects_root, exclude, aliases)
    by_session: dict[str, list[SessionFile]] = {}
    for sf in files:
        by_session.setdefault(sf.session_id, []).append(sf)
    for session_id, group in by_session.items():
        mains = [sf for sf in group if not sf.in_subagent]
        if not mains:
            continue
        main = mains[0]
        # Only extract_events records line problems, so a bad line is listed once.
        quiet = None if not lenient else []
        try:
            start = _start(main.path, quiet)
            if since is not None and start[:DATE_LENGTH] < since:
                continue
            listing = listing_state(main.path, skills, quiet)
            invoked: set[str] = set()
            for sf in group:
                invoked |= invoked_skills(sf.path, skills, quiet)
        except ScanError as error:
            if not lenient:
                raise
            result.skipped.append(str(error))
            continue
        used: set[str] = set()
        for sf in group:
            events = extract_events(
                sf, skills, result.skipped if lenient else None, stats,
            )
            result.events += events
            used |= {event.skill for event in events}
        result.sessions[session_id] = Session(session_id, main.repo, start, listing)
        for skill in sorted(invoked - used):
            message = f'{main.path}: invoked_skills names {skill} but the scan found no use'
            if not lenient:
                raise ScanError(message)
            result.canary.append(message)
    reads, bad = stats['reads'], stats['bad_reads']
    result.read_stats = {'reads': reads, 'bad_reads': bad}
    if bad > BAD_READ_SHARE * reads:
        message = f'{bad} of {reads} Read calls have no file_path'
        if not lenient:
            raise ScanError(message)
        result.skipped.append(message)
    return result


@dataclass(frozen=True)
class Expectations:
    exclude: frozenset[str]
    aliases: dict[str, str]
    expected: dict[str, frozenset[str]]


def _string_list(value: object, where: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ScanError(f'{where} must be a list of strings')
    return value


def load_expectations(path: Path, skills: frozenset[str]) -> Expectations | None:
    if not path.exists():
        return None
    try:
        with path.open('rb') as handle:
            data = tomllib.load(handle)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ScanError(f'{path}: not a valid TOML file: {error}') from error
    for key in data:
        if key not in MAP_KEYS:
            raise ScanError(f'{path}: unknown key {key!r}; allowed keys are {", ".join(MAP_KEYS)}')
    exclude = frozenset(_string_list(data.get('exclude', []), f'{path}: exclude'))
    raw_aliases = data.get('aliases', {})
    if not isinstance(raw_aliases, dict) or not all(
        isinstance(value, str) for value in raw_aliases.values()
    ):
        raise ScanError(f'{path}: aliases must be a table of old name = new name strings')
    groups = data.get('groups', {})
    if not isinstance(groups, dict):
        raise ScanError(f'{path}: groups must be a table of groups')
    expected: dict[str, frozenset[str]] = {}
    for name, group in groups.items():
        if not isinstance(group, dict):
            raise ScanError(f'{path}: group {name!r} must be a table')
        for key in group:
            if key not in GROUP_KEYS:
                raise ScanError(f'{path}: group {name!r} has unknown key {key!r}')
        for key in GROUP_KEYS:
            if key not in group:
                raise ScanError(f'{path}: group {name!r} has no {key} list')
        repos = _string_list(group['repos'], f'{path}: group {name!r} repos')
        expect = _string_list(group['expect'], f'{path}: group {name!r} expect')
        for skill in expect:
            if skill not in skills:
                raise ScanError(f'{path}: group {name!r} expects {skill!r}, which is not a personal skill')
        for repo in repos:
            expected[repo] = expected.get(repo, frozenset()) | frozenset(expect)
    return Expectations(exclude, dict(raw_aliases), expected)


def read_description(text: str) -> str | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != FRONTMATTER_FENCE:
        return None
    try:
        end = next(
            index for index, line in enumerate(lines[1:], start=1)
            if line.strip() == FRONTMATTER_FENCE
        )
    except StopIteration:
        return None
    front = lines[1:end]
    for index, line in enumerate(front):
        if not line.startswith(DESCRIPTION_KEY):
            continue
        value = line[len(DESCRIPTION_KEY):].strip()
        if value.rstrip('+-') in BLOCK_INDICATORS:
            value = ''
        parts = [value]
        for follow in front[index + 1:]:
            if follow.strip() and not follow[0].isspace():
                break
            parts.append(follow)
        return ' '.join(' '.join(parts).split())
    return None


def _git(repo_root: Path, *args: str) -> str:
    command = ['git', *args]
    try:
        done = subprocess.run(
            command, cwd=repo_root, capture_output=True, text=True, encoding='utf-8',
        )
    except (OSError, UnicodeDecodeError) as error:
        raise ScanError(f'{" ".join(command)} failed in {repo_root}: {error}') from error
    if done.returncode != 0:
        raise ScanError(
            f'{" ".join(command)} failed in {repo_root}: exit {done.returncode}: {done.stderr.strip()}'
        )
    return done.stdout


def _skill_history(repo_root: Path, name: str) -> list[tuple[str, str, str]]:
    """Newest first: (sha, date, path at that commit)."""
    out = _git(
        repo_root, 'log', '--follow', '--format=%H %cs', '--name-only',
        '--', f'skills/{name}/SKILL.md',
    )
    history: list[tuple[str, str, str]] = []
    current: tuple[str, str] | None = None
    for line in out.splitlines():
        match = COMMIT_LINE.match(line)
        if match:
            current = (match.group(1), match.group(2))
        elif line.strip() and current is not None:
            history.append((current[0], current[1], line))
            current = None
    return history


def description_changes(repo_root: Path, skills: frozenset[str]) -> dict[str, str]:
    changes: dict[str, str] = {}
    for name in sorted(skills):
        history = _skill_history(repo_root, name)
        descriptions = [
            read_description(_git(repo_root, 'show', f'{sha}:{path}'))
            for sha, _date, path in history
        ]
        for index, (_sha, date, _path) in enumerate(history):
            if index == len(history) - 1 or descriptions[index] != descriptions[index + 1]:
                changes[name] = date
                break
    return changes


NO_SESSIONS = 'no sessions'
DEFAULT_THRESHOLD = 0


@dataclass(frozen=True)
class FlagRow:
    repo: str
    skill: str
    counted: int
    described: int
    last_counted: str | None
    counted_since_change: int
    described_since_change: int


@dataclass(frozen=True)
class NeverListed:
    repo: str
    skill: str
    common_state: str


@dataclass(frozen=True)
class RankRow:
    skill: str
    sessions: int
    dispatch: int
    slash: int
    read: int
    subagent_share: float
    last_use: str
    last_change: str | None


def _state(session: Session, skill: str) -> str:
    if session.listing is None:
        return 'unknown'
    return session.listing.get(skill, 'absent')


def _events_by_session(result: ScanResult) -> dict[str, list[Event]]:
    # Events of a session the scan dropped (for example by since) are ignored.
    grouped: dict[str, list[Event]] = {}
    for event in result.events:
        if event.session_id in result.sessions:
            grouped.setdefault(event.session_id, []).append(event)
    return grouped


def _common_state(sessions: list[Session], skill: str) -> str:
    if not sessions:
        return NO_SESSIONS
    tally = collections.Counter(_state(session, skill) for session in sessions)
    # A tie goes to the state that comes first in STATES.
    return max(STATES, key=lambda state: (tally[state], -STATES.index(state)))


def flag_rows(
    result: ScanResult,
    expectations: Expectations,
    changes: dict[str, str],
    threshold: int = DEFAULT_THRESHOLD,
) -> tuple[list[FlagRow], list[NeverListed]]:
    by_session = _events_by_session(result)
    rows: list[FlagRow] = []
    never: list[NeverListed] = []
    for repo, skills in expectations.expected.items():
        sessions = [s for s in result.sessions.values() if s.repo == repo]
        for skill in skills:
            described = [s for s in sessions if _state(s, skill) == 'described']
            if not described:
                never.append(NeverListed(repo, skill, _common_state(sessions, skill)))
                continue
            counted: list[tuple[Session, str]] = []
            for session in described:
                events = [e for e in by_session.get(session.session_id, []) if e.skill == skill]
                if any(e.kind == 'slash' for e in events):
                    continue
                uses = [e for e in events if e.kind in ('dispatch', 'read') and not e.in_subagent]
                if uses:
                    counted.append((session, max(e.timestamp for e in uses)))
            if len(counted) > threshold:
                continue
            since = changes.get(skill)
            rows.append(FlagRow(
                repo, skill, len(counted), len(described),
                max((stamp for _, stamp in counted), default=None),
                sum(1 for s, _ in counted if since is None or s.start[:DATE_LENGTH] >= since),
                sum(1 for s in described if since is None or s.start[:DATE_LENGTH] >= since),
            ))
    rows.sort(key=lambda row: (row.repo, row.skill))
    never.sort(key=lambda row: (row.repo, row.skill))
    return rows, never


def ranking_rows(result: ScanResult, changes: dict[str, str]) -> list[RankRow]:
    per_skill: dict[str, dict[str, list[Event]]] = {}
    for session_id, events in _events_by_session(result).items():
        for event in events:
            per_skill.setdefault(event.skill, {}).setdefault(session_id, []).append(event)
    rows = []
    for skill, sessions in per_skill.items():
        kinds = {
            kind: sum(1 for evs in sessions.values() if any(e.kind == kind for e in evs))
            for kind in KINDS
        }
        in_subagent = sum(1 for evs in sessions.values() if any(e.in_subagent for e in evs))
        newest = max(e.timestamp for evs in sessions.values() for e in evs)
        rows.append(RankRow(
            skill, len(sessions), kinds['dispatch'], kinds['slash'], kinds['read'],
            in_subagent / len(sessions), newest[:DATE_LENGTH], changes.get(skill),
        ))
    rows.sort(key=lambda row: (-row.sessions, row.skill))
    return rows


def usage_matrix(result: ScanResult) -> dict[str, dict[str, int]]:
    seen: dict[str, dict[str, set[str]]] = {}
    for session_id, events in _events_by_session(result).items():
        repo = result.sessions[session_id].repo
        for event in events:
            seen.setdefault(repo, {}).setdefault(event.skill, set()).add(session_id)
    return {
        repo: {skill: len(ids) for skill, ids in skills.items()}
        for repo, skills in seen.items()
    }
