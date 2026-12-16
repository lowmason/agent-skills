'''Tests for build/skill_usage.py: the personal-skill usage scan.'''
import json
from collections import Counter
from pathlib import Path

import pytest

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


SKILLS = frozenset({'writing-plans', 'brainstorming'})
STAMP = '2026-01-02T03:04:05.000Z'
SESSION = 'sid-1'
PLUGIN_READ = f'{USER_HOME}/.claude/plugins/cache/mp/superpowers/6.0.3/skills/brainstorming/SKILL.md'


def record(kind: str, uuid: str, content, ts: str = STAMP) -> dict:
    return {
        'type': kind,
        'uuid': uuid,
        'sessionId': SESSION,
        'timestamp': ts,
        'cwd': f'{USER_HOME}/Projects/repo-one',
        'message': {'content': content},
    }


def tool_use(tid: str, name: str, tool_input: dict) -> dict:
    return {'type': 'tool_use', 'id': tid, 'name': name, 'input': tool_input}


def dispatch(tid: str, skill: str, ts: str = STAMP) -> dict:
    return record('assistant', f'u-{tid}', [tool_use(tid, 'Skill', {'skill': skill})], ts)


def read(tid: str, path: str, ts: str = STAMP) -> dict:
    return record('assistant', f'u-{tid}', [tool_use(tid, 'Read', {'file_path': path})], ts)


def slash(uuid: str, text: str, ts: str = STAMP) -> dict:
    return record('user', uuid, text, ts)


def session_file(tmp_path: Path, records: list, in_subagent: bool = False) -> skill_usage.SessionFile:
    path = tmp_path / f'{SESSION}.jsonl'
    write_jsonl(path, records)
    return skill_usage.SessionFile(path, SESSION, 'repo-one', in_subagent)


def command_text(name: str) -> str:
    return f'<command-name>{name}</command-name>'


def test_each_kind_is_extracted(tmp_path):
    sf = session_file(tmp_path, [
        dispatch('t1', 'writing-plans'),
        slash('s1', command_text('/brainstorming')),
        read('t2', f'{USER_HOME}/.claude/skills/brainstorming/references/x.md'),
    ])
    evs = skill_usage.extract_events(sf, SKILLS)
    assert sorted((e.kind, e.skill) for e in evs) == [
        ('dispatch', 'writing-plans'), ('read', 'brainstorming'), ('slash', 'brainstorming'),
    ]
    assert {(e.repo, e.session_id, e.timestamp, e.in_subagent) for e in evs} == {
        ('repo-one', SESSION, STAMP, False),
    }
    assert skill_usage.KINDS == ('dispatch', 'slash', 'read')


def test_install_and_checkout_paths_all_count(tmp_path):
    paths = [
        f'{USER_HOME}/.agents/skills/brainstorming/SKILL.md',
        f'{USER_HOME}/.gemini/config/skills/brainstorming/SKILL.md',
        f'{USER_HOME}/Projects/x/.claude/worktrees/w/skills/brainstorming/SKILL.md',
    ]
    sf = session_file(tmp_path, [read(f't{n}', path) for n, path in enumerate(paths)])
    evs = skill_usage.extract_events(sf, SKILLS)
    assert [(e.kind, e.skill) for e in evs] == [('read', 'brainstorming')] * 3


def test_read_under_plugin_cache_is_not_counted(tmp_path):
    sf = session_file(tmp_path, [read('t1', PLUGIN_READ)])
    assert skill_usage.extract_events(sf, SKILLS) == []


def test_same_tool_use_on_two_lines_counts_once(tmp_path):
    sf = session_file(tmp_path, [dispatch('t1', 'writing-plans'), dispatch('t1', 'writing-plans')])
    assert len(skill_usage.extract_events(sf, SKILLS)) == 1


def test_dropped_names(tmp_path):
    sf = session_file(tmp_path, [
        dispatch('t1', 'plugin:brainstorming'),
        dispatch('t2', 'not-a-skill'),
        slash('s1', command_text('/clear')),
        slash('s2', command_text('/deferred')),
    ])
    assert skill_usage.extract_events(sf, SKILLS) == []


def test_bare_command_name_counts(tmp_path):
    sf = session_file(tmp_path, [slash('s1', command_text('brainstorming'))])
    evs = skill_usage.extract_events(sf, SKILLS)
    assert [(e.kind, e.skill) for e in evs] == [('slash', 'brainstorming')]


def test_sidechain_flag_marks_subagent(tmp_path):
    flagged = dispatch('t1', 'writing-plans') | {'isSidechain': True}
    sf = session_file(tmp_path, [flagged, dispatch('t2', 'brainstorming')])
    evs = skill_usage.extract_events(sf, SKILLS)
    assert {e.skill: e.in_subagent for e in evs} == {'writing-plans': True, 'brainstorming': False}


def test_unknown_record_and_attachment_types_are_ignored(tmp_path):
    sf = session_file(tmp_path, [
        {'type': 'zzz-new'},
        {'type': 'attachment', 'attachment': {'type': 'zzz'}, 'timestamp': STAMP},
    ])
    assert skill_usage.extract_events(sf, SKILLS) == []


DISPATCH_WITHOUT_SKILL_INPUT = record('assistant', 'u-x', [tool_use('tx', 'Skill', {})])


@pytest.mark.parametrize('line, reason', [
    ('{not json', 'invalid JSON'),
    ('[1, 2]', 'not a JSON object'),
    (json.dumps(DISPATCH_WITHOUT_SKILL_INPUT), 'Skill tool_use without input.skill'),
])
def test_unknown_shape_raises_with_file_and_line(tmp_path, line, reason):
    path = tmp_path / f'{SESSION}.jsonl'
    path.write_text(json.dumps(dispatch('t1', 'writing-plans')) + '\n' + line + '\n', encoding='utf-8')
    sf = skill_usage.SessionFile(path, SESSION, 'repo-one', False)
    with pytest.raises(skill_usage.ScanError) as caught:
        skill_usage.extract_events(sf, SKILLS)
    assert f'{path}:2' in str(caught.value)
    assert reason in str(caught.value)


def test_undecodable_line_raises_with_file_and_line(tmp_path):
    path = tmp_path / f'{SESSION}.jsonl'
    good = json.dumps(dispatch('t1', 'writing-plans')).encode('utf-8')
    path.write_bytes(good + b'\n' + b'\xff\xfe{}\n')
    sf = skill_usage.SessionFile(path, SESSION, 'repo-one', False)
    with pytest.raises(skill_usage.ScanError) as caught:
        skill_usage.extract_events(sf, SKILLS)
    assert f'{path}:2' in str(caught.value)
    assert 'invalid UTF-8' in str(caught.value)


def test_read_without_file_path_is_tallied_not_raised(tmp_path):
    good_path = f'{USER_HOME}/.claude/skills/brainstorming/SKILL.md'
    sf = session_file(tmp_path, [
        record('assistant', 'u-a', [tool_use('ta', 'Read', {})]),
        record('assistant', 'u-b', [tool_use('tb', 'Read', {'file_path': 3})]),
        read('tc', good_path),
    ])
    stats = Counter()
    evs = skill_usage.extract_events(sf, SKILLS, read_stats=stats)
    assert len(evs) == 1 and stats == Counter(reads=3, bad_reads=2)


def test_lenient_skips_and_records(tmp_path):
    path = tmp_path / f'{SESSION}.jsonl'
    path.write_text(
        json.dumps(dispatch('t1', 'writing-plans')) + '\n{not json\n'
        + json.dumps(dispatch('t2', 'brainstorming')) + '\n',
        encoding='utf-8',
    )
    sf = skill_usage.SessionFile(path, SESSION, 'repo-one', False)
    skipped = []
    evs = skill_usage.extract_events(sf, SKILLS, skipped=skipped)
    assert sorted(e.skill for e in evs) == ['brainstorming', 'writing-plans']
    assert len(skipped) == 1 and f'{path}:2' in skipped[0]


def test_slash_in_text_blocks_counts(tmp_path):
    blocks = [{'type': 'text', 'text': 'intro'}, {'type': 'text', 'text': command_text('/writing-plans')}]
    sf = session_file(tmp_path, [record('user', 's1', blocks)])
    evs = skill_usage.extract_events(sf, SKILLS)
    assert [(e.kind, e.skill) for e in evs] == [('slash', 'writing-plans')]


def test_same_slash_uuid_on_two_lines_counts_once(tmp_path):
    sf = session_file(tmp_path, [slash('s1', command_text('/brainstorming')), slash('s1', command_text('/brainstorming'))])
    assert len(skill_usage.extract_events(sf, SKILLS)) == 1


def test_same_read_on_two_lines_counts_once(tmp_path):
    path = f'{USER_HOME}/.claude/skills/brainstorming/SKILL.md'
    sf = session_file(tmp_path, [read('t1', path), read('t1', path)])
    stats = Counter()
    assert len(skill_usage.extract_events(sf, SKILLS, read_stats=stats)) == 1
    assert stats == Counter(reads=1)


def test_subagent_file_marks_subagent(tmp_path):
    sf = session_file(tmp_path, [dispatch('t1', 'writing-plans')], in_subagent=True)
    assert [e.in_subagent for e in skill_usage.extract_events(sf, SKILLS)] == [True]


def test_other_tool_names_and_other_skill_paths_are_ignored(tmp_path):
    other = record('assistant', 'u-b', [tool_use('tb', 'Bash', {'skill': 'writing-plans'})])
    sf = session_file(tmp_path, [
        other,
        read('t1', f'{USER_HOME}/.claude/skills/not-a-skill/SKILL.md'),
        read('t2', f'{USER_HOME}/notes/brainstorming/SKILL.md'),
    ])
    assert skill_usage.extract_events(sf, SKILLS) == []


def test_event_record_without_timestamp_is_a_problem(tmp_path):
    undated = dispatch('t1', 'writing-plans')
    del undated['timestamp']
    sf = session_file(tmp_path, [undated])
    with pytest.raises(skill_usage.ScanError) as caught:
        skill_usage.extract_events(sf, SKILLS)
    assert f'{sf.path}:1' in str(caught.value)
    skipped = []
    assert skill_usage.extract_events(sf, SKILLS, skipped=skipped) == []
    assert len(skipped) == 1


def test_command_text_in_an_assistant_record_is_not_a_slash(tmp_path):
    quoted = record('assistant', 'u-a', [{'type': 'text', 'text': command_text('/brainstorming')}])
    sf = session_file(tmp_path, [quoted])
    assert skill_usage.extract_events(sf, SKILLS) == []


def test_read_ending_at_the_skill_directory_is_not_inside_it(tmp_path):
    sf = session_file(tmp_path, [read('t1', f'{USER_HOME}/.claude/skills/brainstorming')])
    assert skill_usage.extract_events(sf, SKILLS) == []
