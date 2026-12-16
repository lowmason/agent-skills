'''Scan Claude Code transcripts for personal-skill usage: build/skill_usage.py.

This unit locates the transcript files of work repos and maps each one to its repo.
'''
import json
import re
from dataclasses import dataclass
from pathlib import Path

ALWAYS_EXCLUDED = frozenset({'agent-skills'})
ARCHIVE_DIR = 'archive'
WORKTREE_MARKER = '--claude-worktrees-'
ARCHIVE_PREFIX = f'{ARCHIVE_DIR}-'
SUBAGENTS_DIR = 'subagents'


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
