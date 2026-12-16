'''Tests for build/skill_usage.py: the personal-skill usage scan.'''
import json
from pathlib import Path

import skill_usage

USER_HOME = 'home/tester'


def write_jsonl(path: Path, records: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(record) + '\n' for record in records), encoding='utf-8')


def make_tree(tmp_path: Path) -> tuple[Path, Path]:
    projects_root = tmp_path / USER_HOME / 'Projects'
    for name in ('repo-one', 'repo-two', 'my-repo', 'archive/old-repo'):
        (projects_root / name).mkdir(parents=True)
    claude_dir = tmp_path / USER_HOME / '.claude' / 'projects'
    claude_dir.mkdir(parents=True)
    return claude_dir, projects_root


def folder_for(path: Path) -> str:
    return skill_usage.encode_path(str(path))


def test_repo_for_cwd(tmp_path):
    root = tmp_path / 'Projects'
    assert skill_usage.repo_for_cwd(str(root / 'repo-one/src'), root) == 'repo-one'
    assert skill_usage.repo_for_cwd(str(root / 'repo-one/.claude/worktrees/x'), root) == 'repo-one'
    assert skill_usage.repo_for_cwd(str(root / 'archive/old-repo'), root) == 'old-repo'
    assert skill_usage.repo_for_cwd(str(tmp_path / '.cache/scratch'), root) is None
    assert skill_usage.encode_path('/Users/tester/.cache') == '-Users-tester--cache'
    assert skill_usage.repo_for_cwd(str(root), root) is None
    assert skill_usage.repo_for_cwd(str(root / 'archive'), root) is None


def test_repo_for_folder_matches_hyphenated_dirs(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    prefix = folder_for(root)
    assert skill_usage.repo_for_folder(f'{prefix}-my-repo', root) == 'my-repo'
    assert skill_usage.repo_for_folder(f'{prefix}-my-repo--claude-worktrees-a-b', root) == 'my-repo'
    assert skill_usage.repo_for_folder(f'{prefix}-gone-repo', root) == 'gone-repo'
    assert skill_usage.repo_for_folder(f'{prefix}-gone-repo--claude-worktrees-a-b', root) == 'gone-repo'
    elsewhere = folder_for(tmp_path / 'elsewhere/Projects')
    assert skill_usage.repo_for_folder(f'{elsewhere}-repo-one', root) is None
    assert skill_usage.repo_for_folder(f'{folder_for(tmp_path)}--cache-x', root) is None
    assert skill_usage.repo_for_folder(f'{prefix}-archive-old-repo', root) == 'old-repo'
    # The longest match wins, and a match must end at a hyphen.
    (root / 'my').mkdir()
    assert skill_usage.repo_for_folder(f'{prefix}-my-repo', root) == 'my-repo'
    assert skill_usage.repo_for_folder(f'{prefix}-my', root) == 'my'
    assert skill_usage.repo_for_folder(f'{prefix}-my-repository', root) == 'my'


def test_find_sessions_uses_cwd_then_folder_and_parents_subagents(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    folder_one = claude_dir / 'folder-one'
    write_jsonl(folder_one / 'sid-1.jsonl', [{'type': 'x'}, {'cwd': str(root / 'repo-one/src')}])
    write_jsonl(folder_one / 'sid-1/subagents/agent-a.jsonl', [{'type': 'x'}])
    folder_two = claude_dir / f'{folder_for(root)}-repo-two'
    write_jsonl(folder_two / 'sid-2.jsonl', [{'type': 'x'}])
    write_jsonl(folder_two / 'sid-3/subagents/agent-b.jsonl', [{'type': 'x'}])
    found = {(s.path.name, s.session_id, s.repo, s.in_subagent)
             for s in skill_usage.find_sessions(claude_dir, root)}
    assert found == {
        ('sid-1.jsonl', 'sid-1', 'repo-one', False),
        ('agent-a.jsonl', 'sid-1', 'repo-one', True),
        ('sid-2.jsonl', 'sid-2', 'repo-two', False),
        ('agent-b.jsonl', 'sid-3', 'repo-two', True),
    }
    paths = [s.path for s in skill_usage.find_sessions(claude_dir, root)]
    assert paths == sorted(paths)


def test_find_sessions_excludes(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    write_jsonl(claude_dir / 'f1/a.jsonl', [{'cwd': str(tmp_path / '.cache/scratch')}])
    write_jsonl(claude_dir / 'f2/b.jsonl', [{'cwd': str(root / 'agent-skills')}])
    write_jsonl(claude_dir / 'f3/c.jsonl', [{'cwd': str(root / 'repo-two')}])
    assert skill_usage.find_sessions(claude_dir, root, exclude=frozenset({'repo-two'})) == []
    kept = skill_usage.find_sessions(claude_dir, root)
    assert [s.repo for s in kept] == ['repo-two']


def test_agent_skills_worktree_is_excluded(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    cwd = root / 'agent-skills/.claude/worktrees/x'
    write_jsonl(claude_dir / 'f/a.jsonl', [{'cwd': str(cwd)}])
    assert skill_usage.find_sessions(claude_dir, root) == []


def test_aliases_merge_old_name(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    write_jsonl(claude_dir / 'f/a.jsonl', [{'cwd': str(root / 'archive/old-repo')}])
    found = skill_usage.find_sessions(claude_dir, root, aliases={'old-repo': 'new-repo'})
    assert [s.repo for s in found] == ['new-repo']
    # The alias applies before exclusion: the new name is the one excluded.
    assert skill_usage.find_sessions(
        claude_dir, root, exclude=frozenset({'new-repo'}), aliases={'old-repo': 'new-repo'}) == []


def test_personal_skills(tmp_path):
    for name in ('a', 'b'):
        (tmp_path / name).mkdir()
        (tmp_path / name / 'SKILL.md').write_text('x', encoding='utf-8')
    (tmp_path / 'c').mkdir()
    (tmp_path / 'file.txt').write_text('x', encoding='utf-8')
    assert skill_usage.personal_skills(tmp_path) == frozenset({'a', 'b'})
