'''Tests for build/skill_usage.py: the personal-skill usage scan.'''
import json
import os
import re
import subprocess
from collections import Counter
from datetime import date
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
    assert skill_usage.encode_path('/home/tester/.cache') == '-home-tester--cache'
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


def test_find_sessions_reads_workflow_agent_files(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    folder_one = claude_dir / 'folder-one'
    write_jsonl(folder_one / 'sid-1.jsonl', [{'cwd': str(root / 'repo-one/src')}])
    write_jsonl(folder_one / 'sid-1/subagents/workflows/wf-1/agent-a.jsonl', [{'type': 'x'}])
    found = {(s.path.name, s.session_id, s.repo, s.in_subagent)
             for s in skill_usage.find_sessions(claude_dir, root)}
    assert found == {
        ('sid-1.jsonl', 'sid-1', 'repo-one', False),
        ('agent-a.jsonl', 'sid-1', 'repo-one', True),
    }


def test_find_sessions_ignores_workflow_files_that_are_not_agents(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    folder_one = claude_dir / 'folder-one'
    write_jsonl(folder_one / 'sid-1.jsonl', [{'cwd': str(root / 'repo-one/src')}])
    workflow = folder_one / 'sid-1/subagents/workflows/wf-1'
    write_jsonl(workflow / 'journal.jsonl', [{'type': 'x'}])
    write_jsonl(workflow / 'notes.jsonl', [{'type': 'x'}])
    write_jsonl(workflow / 'deeper/more/agent-b.jsonl', [{'type': 'x'}])
    names = {s.path.name for s in skill_usage.find_sessions(claude_dir, root)}
    assert names == {'sid-1.jsonl'}


def test_find_sessions_ignores_deep_workflow_agents_whose_folder_names_the_repo(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    folder = claude_dir / f'{folder_for(root)}-repo-two'
    write_jsonl(folder / 'sid-1/subagents/workflows/wf-1/agent-a.jsonl', [{'type': 'x'}])
    write_jsonl(folder / 'sid-1/subagents/workflows/wf-1/deeper/agent-b.jsonl', [{'type': 'x'}])
    write_jsonl(folder / 'sid-1/subagents/workflows/agent-c.jsonl', [{'type': 'x'}])
    write_jsonl(folder / 'sid-1/subagents/workflows/wf-1/journal.jsonl', [{'type': 'x'}])
    write_jsonl(folder / 'sid-1/subagents/workflows/wf-1/notes.jsonl', [{'type': 'x'}])
    found = {(s.path.name, s.session_id, s.repo, s.in_subagent)
             for s in skill_usage.find_sessions(claude_dir, root)}
    assert found == {('agent-a.jsonl', 'sid-1', 'repo-two', True)}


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
    sf = session_file(tmp_path, [record('user', 'u-p', 'do the work'), dispatch('t1', 'writing-plans')], in_subagent=True)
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


FIXTURE = Path(__file__).parent / 'fixtures' / 'skill_usage' / 'session.jsonl'
SKILLS3 = frozenset({'brainstorming', 'writing-plans', 'clean-code'})
ROOT_TOKEN = '{ROOT}'


def attachment(kind: str, ts: str = STAMP, **fields) -> dict:
    return {'type': 'attachment', 'uuid': f'a-{kind}', 'timestamp': ts, 'attachment': {'type': kind, **fields}}


def listing(names: list, content: str, initial: bool = True) -> dict:
    return attachment('skill_listing', isInitial=initial, names=names, content=content)


def invoked(*names: str) -> dict:
    return attachment('invoked_skills', skills=[{'name': name, 'path': 'p', 'content': 'x'} for name in names])


def place(tmp_path: Path, records: list, session_id: str = 's1', folder: str = 'f1') -> tuple[Path, Path]:
    claude_dir, root = make_tree(tmp_path)
    write_jsonl(claude_dir / folder / f'{session_id}.jsonl', records)
    return claude_dir, root


def repo_record(root: Path, ts: str = STAMP) -> dict:
    return {'type': 'user', 'uuid': 'u-first', 'timestamp': ts, 'cwd': str(root / 'repo-one'),
            'message': {'content': 'hello'}}


def test_fixture_listing_states(tmp_path):
    states = skill_usage.listing_state(
        FIXTURE, frozenset({'brainstorming', 'writing-plans', 'clean-code', 'tune-hyperparameters'}))
    assert states == {
        'brainstorming': 'described', 'writing-plans': 'name-only',
        'clean-code': 'described', 'tune-hyperparameters': 'absent'}
    assert skill_usage.STATES == ('described', 'name-only', 'absent', 'unknown')


def test_no_listing_is_unknown(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [repo_record(tmp_path), listing(['writing-plans'], '- writing-plans: d', initial=False)])
    assert skill_usage.listing_state(path, SKILLS3) is None


def test_listing_without_names_raises(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [attachment('skill_listing', isInitial=True, content='- x: y')])
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1'):
        skill_usage.listing_state(path, SKILLS3)


def test_listing_without_content_raises(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [attachment('skill_listing', isInitial=True, names=['x'])])
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1'):
        skill_usage.listing_state(path, SKILLS3)


def test_namespaced_description_does_not_describe_the_bare_name(tmp_path):
    path = tmp_path / 'a.jsonl'
    content = '- brainstorming\n- superpowers:brainstorming: A described plugin entry.'
    write_jsonl(path, [listing(['brainstorming', 'superpowers:brainstorming'], content)])
    assert skill_usage.listing_state(path, frozenset({'brainstorming'})) == {'brainstorming': 'name-only'}


def test_wrapped_description_line_does_not_make_an_entry(tmp_path):
    path = tmp_path / 'a.jsonl'
    content = '- brainstorming: first line\nwrapped: text\n- writing-plans'
    write_jsonl(path, [listing(['brainstorming', 'writing-plans', 'wrapped'], content)])
    assert skill_usage.listing_state(path, frozenset({'brainstorming', 'writing-plans'})) == {
        'brainstorming': 'described', 'writing-plans': 'name-only'}
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1: wrapped is in names but has no entry'):
        skill_usage.listing_state(path, frozenset({'wrapped'}))


def test_listed_skill_without_an_entry_raises(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [repo_record(tmp_path), listing(['brainstorming'], 'brainstorming: no dash prefix')])
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:2: brainstorming is in names but has no entry'):
        skill_usage.listing_state(path, frozenset({'brainstorming'}))


def test_description_holding_the_separator_splits_at_the_first_one(tmp_path):
    path = tmp_path / 'a.jsonl'
    content = '- brainstorming: Use when: a feature is proposed'
    write_jsonl(path, [listing(['brainstorming'], content)])
    assert skill_usage.listing_state(path, frozenset({'brainstorming'})) == {'brainstorming': 'described'}


def test_names_that_is_not_a_list_raises(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [attachment('skill_listing', isInitial=True, names='brainstorming', content='- brainstorming')])
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1'):
        skill_usage.listing_state(path, frozenset({'brainstorming'}))


def test_fixture_later_listing_does_not_override_the_initial_one(tmp_path):
    states = skill_usage.listing_state(FIXTURE, frozenset({'writing-plans'}))
    assert states == {'writing-plans': 'name-only'}


def test_listed_name_decides_not_the_content(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [listing(['writing-plans'], '- brainstorming: described in text only\n- writing-plans: d')])
    assert skill_usage.listing_state(path, frozenset({'brainstorming', 'writing-plans'})) == {
        'brainstorming': 'absent', 'writing-plans': 'described'}


def test_first_initial_listing_wins(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [
        listing(['writing-plans'], '- writing-plans: later', initial=False),
        listing(['writing-plans'], '- writing-plans'),
        listing(['writing-plans'], '- writing-plans: second initial'),
    ])
    assert skill_usage.listing_state(path, frozenset({'writing-plans'})) == {'writing-plans': 'name-only'}


def test_listing_bad_line_raises_with_file_and_line(tmp_path):
    path = tmp_path / 'a.jsonl'
    path.write_bytes(b'{"type": "x"}\n\xff\xfe\n')
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:2'):
        skill_usage.listing_state(path, SKILLS3)


def test_invoked_skills_unions_and_keeps_personal_names(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [invoked('brainstorming', 'superpowers:systematic-debugging'), invoked('writing-plans')])
    assert skill_usage.invoked_skills(path, SKILLS3) == frozenset({'brainstorming', 'writing-plans'})
    assert skill_usage.invoked_skills(FIXTURE, SKILLS3) == frozenset({'brainstorming'})


def test_invoked_skills_bad_shapes_raise(tmp_path):
    path = tmp_path / 'a.jsonl'
    write_jsonl(path, [attachment('invoked_skills', skills='nope')])
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1'):
        skill_usage.invoked_skills(path, SKILLS3)
    write_jsonl(path, [attachment('invoked_skills', skills=[{'path': 'p'}])])
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1'):
        skill_usage.invoked_skills(path, SKILLS3)
    path.write_bytes(b'not json\n')
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1'):
        skill_usage.invoked_skills(path, SKILLS3)


def test_scan_fixture_end_to_end(tmp_path):
    claude_dir, root = make_tree(tmp_path)
    text = FIXTURE.read_text(encoding='utf-8').replace(ROOT_TOKEN, str(root))
    target = claude_dir / folder_for(root / 'repo-one') / 's1.jsonl'
    target.parent.mkdir(parents=True)
    target.write_text(text, encoding='utf-8')
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert list(r.sessions) == ['s1'] and r.sessions['s1'].repo == 'repo-one'
    assert sorted(e.kind for e in r.events) == ['dispatch', 'read'] and r.canary == []
    assert r.sessions['s1'].start == '2026-01-02T03:04:05.000Z'
    assert r.sessions['s1'].listing == {
        'brainstorming': 'described', 'writing-plans': 'name-only', 'clean-code': 'described'}
    assert r.skipped == [] and r.read_stats == {'reads': 1, 'bad_reads': 0}


def test_session_without_listing_has_none_and_earliest_start(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path), '2026-05-02T00:00:00Z'),
                                        repo_record(root_of(tmp_path), '2026-04-01T00:00:00Z')])
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert r.sessions['s1'].listing is None and r.sessions['s1'].start == '2026-04-01T00:00:00Z'


def root_of(tmp_path: Path) -> Path:
    return tmp_path / USER_HOME / 'Projects'


def test_canary_stops_on_undercount(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path)), invoked('writing-plans')])
    with pytest.raises(skill_usage.ScanError, match=r's1\.jsonl: invoked_skills names writing-plans but'):
        skill_usage.scan(claude_dir, root, SKILLS3)


def test_canary_is_satisfied_by_any_event_kind(tmp_path):
    claude_dir, root = place(tmp_path, [
        repo_record(root_of(tmp_path)), invoked('writing-plans'),
        read('t1', f'{USER_HOME}/.claude/skills/writing-plans/SKILL.md')])
    assert skill_usage.scan(claude_dir, root, SKILLS3).canary == []


def test_canary_counts_subagent_events(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path)), invoked('writing-plans')])
    write_jsonl(claude_dir / 'f1/s1/subagents/agent-a.jsonl', [record('user', 'u-p', 'do the work'), dispatch('t1', 'writing-plans')])
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert [e.in_subagent for e in r.events] == [True] and r.canary == []


def test_canary_reads_invoked_skills_from_subagent_files(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path))])
    write_jsonl(claude_dir / 'f1/s1/subagents/agent-a.jsonl', [invoked('clean-code')])
    with pytest.raises(skill_usage.ScanError, match='clean-code'):
        skill_usage.scan(claude_dir, root, SKILLS3)


def test_canary_lenient_goes_to_footer_list(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path)), invoked('writing-plans')])
    r = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert len(r.canary) == 1 and 'writing-plans' in r.canary[0] and 's1' in r.sessions


def test_many_bad_reads_stop_the_scan(tmp_path):
    def bad_read(n: int) -> dict:
        return record('assistant', f'u{n}', [tool_use(f'b{n}', 'Read', {})])
    good = [read(f'g{n}', '/x/y.txt') for n in range(8)]
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path)), *good, bad_read(1), bad_read(2)])
    with pytest.raises(skill_usage.ScanError, match='2 of 10 Read calls'):
        skill_usage.scan(claude_dir, root, SKILLS3)
    lenient = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert lenient.skipped == ['2 of 10 Read calls have no file_path']
    assert lenient.read_stats == {'reads': 10, 'bad_reads': 2}
    claude_dir, root = place(tmp_path / 'ok', [repo_record(root_of(tmp_path / 'ok')), *good, read('g9', '/x/z')])
    assert skill_usage.scan(claude_dir, root, SKILLS3).skipped == []


def test_one_bad_read_in_a_hundred_passes_and_two_stop(tmp_path):
    good = [read(f'g{n}', '/x/y.txt') for n in range(99)]
    bad = [record('assistant', 'ub', [tool_use('bb', 'Read', {})])]
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path)), *good, *bad])
    assert skill_usage.scan(claude_dir, root, SKILLS3).read_stats == {'reads': 100, 'bad_reads': 1}
    assert skill_usage.BAD_READ_SHARE == 0.01


def test_since_drops_earlier_sessions(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path), '2026-01-01T00:00:00Z')], 'old')
    write_jsonl(claude_dir / 'f1/new.jsonl', [repo_record(root_of(tmp_path), '2026-06-01T00:00:00Z')])
    r = skill_usage.scan(claude_dir, root, SKILLS3, since='2026-03-01')
    assert list(r.sessions) == ['new']
    assert sorted(skill_usage.scan(claude_dir, root, SKILLS3).sessions) == ['new', 'old']


def test_since_keeps_a_session_that_starts_on_the_day(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path), '2026-03-01T00:00:00Z')])
    assert list(skill_usage.scan(claude_dir, root, SKILLS3, since='2026-03-01').sessions) == ['s1']


def test_since_drops_the_events_and_the_canary_of_an_early_session(tmp_path):
    claude_dir, root = place(tmp_path, [
        repo_record(root_of(tmp_path), '2026-01-01T00:00:00Z'), invoked('writing-plans'),
        dispatch('t1', 'brainstorming')])
    r = skill_usage.scan(claude_dir, root, SKILLS3, since='2026-03-01')
    assert r.sessions == {} and r.events == [] and r.canary == []


def test_strict_scan_names_a_bad_line_and_lenient_goes_on(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path)), dispatch('t1', 'writing-plans')])
    with (claude_dir / 'f1/s1.jsonl').open('ab') as handle:
        handle.write(b'\xff\xfe\n')
    with pytest.raises(skill_usage.ScanError, match=r's1\.jsonl:3'):
        skill_usage.scan(claude_dir, root, SKILLS3)
    r = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert len(r.skipped) == 1 and 's1.jsonl:3' in r.skipped[0] and len(r.events) == 1


def test_scan_excludes_and_aliases_pass_through(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path))])
    assert skill_usage.scan(claude_dir, root, SKILLS3, exclude=frozenset({'repo-one'})).sessions == {}
    r = skill_usage.scan(claude_dir, root, SKILLS3, aliases={'repo-one': 'new-repo'})
    assert r.sessions['s1'].repo == 'new-repo'


def test_session_without_a_timestamp_is_a_problem(tmp_path):
    claude_dir, root = place(tmp_path, [{'type': 'user', 'cwd': str(root_of(tmp_path) / 'repo-one')}])
    with pytest.raises(skill_usage.ScanError, match='no record has a timestamp'):
        skill_usage.scan(claude_dir, root, SKILLS3)
    lenient = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert lenient.sessions == {} and len(lenient.skipped) == 1 and 'no record has a timestamp' in lenient.skipped[0]


def test_start_comes_from_the_main_file_not_a_subagent_file(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path), '2026-05-01T00:00:00Z')])
    write_jsonl(claude_dir / 'f1/s1/subagents/agent-a.jsonl', [repo_record(root_of(tmp_path), '2026-01-01T00:00:00Z')])
    r = skill_usage.scan(claude_dir, root, SKILLS3, since='2026-03-01')
    assert r.sessions['s1'].start == '2026-05-01T00:00:00Z'


def test_a_bad_line_in_a_session_before_since_still_stops_a_strict_scan(tmp_path):
    claude_dir, root = place(tmp_path, [repo_record(root_of(tmp_path), '2026-01-01T00:00:00Z')])
    with (claude_dir / 'f1/s1.jsonl').open('ab') as handle:
        handle.write(b'not json\n')
    with pytest.raises(skill_usage.ScanError, match=r's1\.jsonl:2'):
        skill_usage.scan(claude_dir, root, SKILLS3, since='2026-03-01')
    lenient = skill_usage.scan(claude_dir, root, SKILLS3, since='2026-03-01', lenient=True)
    assert lenient.sessions == {} and lenient.skipped == []


def test_invalid_utf8_inside_a_json_string_is_a_problem_in_a_listing_read(tmp_path):
    path = tmp_path / 'a.jsonl'
    path.write_bytes(b'{"type": "x", "text": "\xff"}\n')
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1: invalid UTF-8'):
        skill_usage.listing_state(path, SKILLS3)
    with pytest.raises(skill_usage.ScanError, match=r'a\.jsonl:1: invalid UTF-8'):
        skill_usage.invoked_skills(path, SKILLS3)


def write_map(tmp_path: Path, text: str) -> Path:
    path = tmp_path / 'skill-usage.toml'
    path.write_text(text, encoding='utf-8')
    return path


MAP_TEXT = """
exclude = ['repo-x']

[aliases]
old-repo = 'new-repo'

[groups.alpha]
repos = ['repo-one', 'repo-two']
expect = ['brainstorming']

[groups.beta]
repos = ['repo-one']
expect = ['writing-plans']
"""


def test_map_groups_union(tmp_path):
    e = skill_usage.load_expectations(write_map(tmp_path, MAP_TEXT), SKILLS)
    assert e.exclude == frozenset({'repo-x'})
    assert e.aliases == {'old-repo': 'new-repo'}
    assert e.expected['repo-one'] == {'brainstorming', 'writing-plans'}
    assert e.expected['repo-two'] == {'brainstorming'}
    assert set(e.expected) == {'repo-one', 'repo-two'}


def test_missing_map_is_none(tmp_path):
    assert skill_usage.load_expectations(tmp_path / 'none.toml', SKILLS) is None


@pytest.mark.parametrize('toml_text, fragment', [
    ("colour = 1\n", 'colour'),
    ("[groups.alpha]\nrepos = ['r']\n", 'alpha'),
])
def test_bad_map_is_refused(tmp_path, toml_text, fragment):
    with pytest.raises(skill_usage.ScanError, match=fragment):
        skill_usage.load_expectations(write_map(tmp_path, toml_text), SKILLS)


def test_map_with_unknown_skill_is_refused(tmp_path):
    text = "[groups.alpha]\nrepos = ['r']\nexpect = ['brainstormin']\n"
    with pytest.raises(skill_usage.ScanError, match='brainstormin'):
        skill_usage.load_expectations(write_map(tmp_path, text), SKILLS)


@pytest.mark.parametrize('toml_text, fragment', [
    ("[groups.alpha]\nexpect = ['brainstorming']\n", 'repos'),
    ("[groups.alpha]\nrepos = ['r']\nexpect = ['brainstorming']\ncolour = 1\n", 'colour'),
    ("[groups.alpha]\nrepos = ['r']\nexpect = 'brainstorming'\n", 'expect must be a list'),
    ("[groups.alpha]\nrepos = 'r'\nexpect = []\n", 'repos must be a list'),
    ("[groups.alpha]\nrepos = [1]\nexpect = []\n", 'repos must be a list'),
    ("[groups.alpha]\nrepos = ['r']\nexpect = [1]\n", 'expect must be a list'),
    ("groups = 3\n", 'groups'),
    ("[groups]\nalpha = 3\n", 'alpha'),
    ("exclude = 'repo-x'\n", 'exclude must be a list'),
    ("exclude = [1]\n", 'exclude must be a list'),
    ("aliases = ['a']\n", 'aliases'),
    ("[aliases]\nold = 3\n", 'aliases'),
])
def test_other_bad_map_shapes_are_refused(tmp_path, toml_text, fragment):
    with pytest.raises(skill_usage.ScanError, match=fragment):
        skill_usage.load_expectations(write_map(tmp_path, toml_text), SKILLS)


def test_malformed_toml_is_refused_naming_the_path(tmp_path):
    path = write_map(tmp_path, 'exclude = [\n')
    with pytest.raises(skill_usage.ScanError, match='skill-usage.toml'):
        skill_usage.load_expectations(path, SKILLS)


def test_undecodable_map_is_refused_naming_the_path(tmp_path):
    path = tmp_path / 'skill-usage.toml'
    path.write_bytes(b'exclude = [\'\xff\']\n')
    with pytest.raises(skill_usage.ScanError, match='skill-usage.toml'):
        skill_usage.load_expectations(path, SKILLS)


def test_empty_map_and_empty_lists_are_valid(tmp_path):
    empty = skill_usage.load_expectations(write_map(tmp_path, ''), SKILLS)
    assert empty == skill_usage.Expectations(frozenset(), {}, {})
    text = "exclude = []\n[aliases]\n[groups.alpha]\nrepos = ['repo-one']\nexpect = []\n"
    e = skill_usage.load_expectations(write_map(tmp_path, text), SKILLS)
    assert e.exclude == frozenset() and e.aliases == {}
    assert e.expected == {'repo-one': frozenset()}
    no_repos = "[groups.alpha]\nrepos = []\nexpect = ['brainstorming']\n"
    e = skill_usage.load_expectations(write_map(tmp_path, no_repos), SKILLS)
    assert e.expected == {}


def test_read_description_plain_and_folded():
    assert skill_usage.read_description('---\nname: a\ndescription: Use when x.\n---\n') == 'Use when x.'
    assert skill_usage.read_description('---\nname: a\ndescription: >\n  Use when\n  x happens.\n---\nbody') == 'Use when x happens.'


@pytest.mark.parametrize('text, expected', [
    ('---\nname: a\ndescription: |\n  Use when\n  x happens.\n---\n', 'Use when x happens.'),
    ('---\nname: a\ndescription: >-\n  Use when\n\n  x happens.\n---\n', 'Use when x happens.'),
    ('---\nname: a\ndescription: Use when\n  x happens\n  and more.\nname2: b\n---\n', 'Use when x happens and more.'),
    ('---\ndescription: >\n  Use   when\tx.\nname: a\n---\n', 'Use when x.'),
    ('---\nname: a\ndescription:   Use   when  x.  \n---\n', 'Use when x.'),
    ('---\nname: a\ndescription: Use when: x.\n---\n', 'Use when: x.'),
    ('---\r\nname: a\r\ndescription: >\r\n  Use when\r\n  x.\r\n---\r\n', 'Use when x.'),
    ('---\nname: a\ndescription: Use when x.\n---\ndescription: body text\n', 'Use when x.'),
])
def test_read_description_forms(text, expected):
    assert skill_usage.read_description(text) == expected


@pytest.mark.parametrize('text', [
    '---\nname: a\n---\nbody',
    '---\nname: a\ndescription: Use when x.\n',
    'name: a\ndescription: Use when x.\n',
    '',
    '\n---\nname: a\ndescription: Use when x.\n---\n',
    'name: a\ndescription: Use when x.\n---\nbody',
    '---\nname: a\n---\ndescription: Use when x.\n',
    '---\nname: a\n---\ndescription: Use when x.\n---\n',
])
def test_read_description_is_none_without_frontmatter_or_description(text):
    assert skill_usage.read_description(text) is None


GIT_NAME = 'Tester'
GIT_EMAIL = 'tester@example.invalid'
AUTHOR_DATE = '2025-06-01T12:00:00+0000'


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch):
    # Keep the owner's git config out of every test, whether it runs git or the module does.
    for key, value in {
        'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_SYSTEM': os.devnull,
        'GIT_CONFIG_NOSYSTEM': '1',
        'GIT_AUTHOR_NAME': GIT_NAME, 'GIT_AUTHOR_EMAIL': GIT_EMAIL,
        'GIT_COMMITTER_NAME': GIT_NAME, 'GIT_COMMITTER_EMAIL': GIT_EMAIL,
    }.items():
        monkeypatch.setenv(key, value)


def run_git(repo: Path, *args: str, date: str | None = None) -> None:
    env = dict(os.environ)
    if date is not None:
        # The author date differs from the committer date, so a test shows which one is read.
        env['GIT_AUTHOR_DATE'] = AUTHOR_DATE
        env['GIT_COMMITTER_DATE'] = f'{date}T12:00:00+0000'
    subprocess.run(
        ['git', '-c', 'commit.gpgsign=false', *args],
        cwd=repo, env=env, check=True, capture_output=True, text=True,
    )


def init_repo(tmp_path: Path) -> Path:
    repo = tmp_path / 'git-repo'
    repo.mkdir()
    run_git(repo, 'init', '-q')
    return repo


def skill_text(description: str, body: str = 'body') -> str:
    return f'---\nname: x\ndescription: {description}\n---\n{body}\n'


def commit_skill(repo: Path, name: str, text: str, date: str) -> None:
    path = repo / 'skills' / name / 'SKILL.md'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    run_git(repo, 'add', '-A')
    run_git(repo, 'commit', '-q', '-m', f'edit {name}', date=date)


def test_description_changes_ignores_body_edits(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'a', skill_text('Use when A.'), '2026-01-02')
    commit_skill(repo, 'a', skill_text('Use when A.', 'edited body'), '2026-02-03')
    folded = '---\nname: a\ndescription: >\n  Use when\n  B.\n---\nedited body\n'
    commit_skill(repo, 'a', folded, '2026-03-04')
    assert skill_usage.description_changes(repo, frozenset({'a'})) == {'a': '2026-03-04'}


def test_description_changes_after_a_later_body_edit_keeps_the_description_date(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'a', skill_text('Use when A.'), '2026-01-02')
    commit_skill(repo, 'a', skill_text('Use when B.'), '2026-02-03')
    commit_skill(repo, 'a', skill_text('Use when B.', 'edited body'), '2026-03-04')
    assert skill_usage.description_changes(repo, frozenset({'a'})) == {'a': '2026-02-03'}


def test_description_changes_counts_the_oldest_commit(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'a', skill_text('Use when A.'), '2026-01-02')
    commit_skill(repo, 'a', skill_text('Use when A.', 'edited body'), '2026-02-03')
    assert skill_usage.description_changes(repo, frozenset({'a'})) == {'a': '2026-01-02'}


def test_description_changes_compares_with_the_commit_before_not_the_oldest(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'a', skill_text('Use when A.'), '2026-01-02')
    commit_skill(repo, 'a', skill_text('Use when B.'), '2026-02-03')
    commit_skill(repo, 'a', skill_text('Use when A.'), '2026-03-04')
    assert skill_usage.description_changes(repo, frozenset({'a'})) == {'a': '2026-03-04'}


def test_description_changes_treats_a_reformatted_description_as_unchanged(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'a', skill_text('Use when A happens.'), '2026-01-02')
    folded = '---\nname: a\ndescription: >\n  Use when\n  A   happens.\n---\nbody\n'
    commit_skill(repo, 'a', folded, '2026-02-03')
    assert skill_usage.description_changes(repo, frozenset({'a'})) == {'a': '2026-01-02'}


def test_description_changes_per_skill_and_omits_a_skill_with_no_history(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'a', skill_text('Use when A.'), '2026-01-02')
    commit_skill(repo, 'b', skill_text('Use when B.'), '2026-02-03')
    commit_skill(repo, 'a', skill_text('Use when A2.'), '2026-03-04')
    skill_dir = repo / 'skills' / 'c'
    skill_dir.mkdir(parents=True)
    (skill_dir / 'SKILL.md').write_text(skill_text('Use when C.'), encoding='utf-8')
    got = skill_usage.description_changes(repo, frozenset({'a', 'b', 'c', 'd'}))
    assert got == {'a': '2026-03-04', 'b': '2026-02-03'}


def test_description_changes_follows_a_rename(tmp_path):
    repo = init_repo(tmp_path)
    commit_skill(repo, 'old-name', skill_text('Use when A.'), '2026-01-02')
    run_git(repo, 'mv', 'skills/old-name', 'skills/new-name')
    run_git(repo, 'commit', '-q', '-m', 'rename', date='2026-02-03')
    assert skill_usage.description_changes(repo, frozenset({'new-name'})) == {'new-name': '2026-01-02'}
    commit_skill(repo, 'new-name', skill_text('Use when B.'), '2026-03-04')
    assert skill_usage.description_changes(repo, frozenset({'new-name'})) == {'new-name': '2026-03-04'}


def test_description_changes_with_no_skills_is_empty(tmp_path):
    repo = init_repo(tmp_path)
    assert skill_usage.description_changes(repo, frozenset()) == {}


def test_description_changes_outside_a_git_repo_is_a_scan_error(tmp_path):
    plain = tmp_path / 'plain'
    plain.mkdir()
    with pytest.raises(skill_usage.ScanError, match='git'):
        skill_usage.description_changes(plain, frozenset({'a'}))


def test_description_changes_on_a_missing_directory_is_a_scan_error(tmp_path):
    with pytest.raises(skill_usage.ScanError, match='git'):
        skill_usage.description_changes(tmp_path / 'nowhere', frozenset({'a'}))


def test_description_changes_without_git_installed_is_a_scan_error(tmp_path, monkeypatch):
    repo = init_repo(tmp_path)
    monkeypatch.setenv('PATH', str(tmp_path / 'empty-bin'))
    with pytest.raises(skill_usage.ScanError, match='git'):
        skill_usage.description_changes(repo, frozenset({'a'}))


FlagRow = skill_usage.FlagRow
NeverListed = skill_usage.NeverListed
RankRow = skill_usage.RankRow
SKILL = 'brainstorming'


def make_session(sid, repo='repo-one', start='2026-05-01T00:00:00Z', state='described', skill=SKILL):
    listing = None if state == 'unknown' else {skill: state}
    return skill_usage.Session(sid, repo, start, listing)


def make_event(sid, kind='dispatch', skill=SKILL, ts='2026-05-01T10:00:00Z', sub=False, repo='repo-one',
               prompt='main'):
    return skill_usage.Event(repo, sid, ts, skill, kind, sub, prompt)


def make_result(sessions, events):
    return skill_usage.ScanResult({s.session_id: s for s in sessions}, list(events), [], [], {})


def expecting(**repos):
    return skill_usage.Expectations(frozenset(), {}, {r: frozenset(s) for r, s in repos.items()})


def one_repo():
    return expecting(**{'repo-one': [SKILL]})


def test_flag_counts_only_main_dispatch_and_read_in_described_sessions():
    res = make_result(
        [make_session('s1'), make_session('s2'), make_session('s3'), make_session('s4', state='name-only')],
        [
            make_event('s1', ts='2026-05-01T10:00:00Z'),
            make_event('s2', 'slash'),
            make_event('s3', sub=True),
            make_event('s4'),
        ],
    )
    rows, never = skill_usage.flag_rows(res, one_repo(), {}, threshold=1)
    assert rows == [FlagRow('repo-one', SKILL, 1, 3, '2026-05-01T10:00:00Z', 1, 3)] and never == []


def flag_one(events, sessions=None, changes=None, threshold=5):
    res = make_result(sessions or [make_session('s1')], events)
    rows, _ = skill_usage.flag_rows(res, one_repo(), changes or {}, threshold=threshold)
    return rows[0]


def test_unnamed_subagent_load_counts_and_is_subagent_driven():
    row = flag_one([make_event('s1', sub=True, prompt='unnamed', ts='2026-05-02T10:00:00Z')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (1, 1, 0)
    assert row.last_counted == '2026-05-02T10:00:00Z'


def test_named_subagent_load_does_not_count_and_is_prompt_named():
    row = flag_one([make_event('s1', sub=True, prompt='named')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (0, 0, 1)
    assert row.last_counted is None


def test_unreadable_subagent_load_neither_counts_nor_is_prompt_named():
    row = flag_one([make_event('s1', 'read', sub=True, prompt='unreadable')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (0, 0, 0)


def test_main_and_unnamed_subagent_load_counts_once_and_is_not_subagent_driven():
    row = flag_one([make_event('s1'), make_event('s1', sub=True, prompt='unnamed')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (1, 0, 0)


def test_slash_session_skips_an_unnamed_subagent_load():
    row = flag_one([make_event('s1', 'slash'), make_event('s1', sub=True, prompt='unnamed')])
    assert (row.counted, row.subagent_driven, row.prompt_named, row.described) == (0, 0, 0, 1)
    row = flag_one([make_event('s1', 'slash'), make_event('s1', sub=True, prompt='named')])
    assert (row.counted, row.prompt_named) == (0, 0)


def test_session_with_named_and_unnamed_loads_is_counted_and_not_prompt_named():
    row = flag_one([make_event('s1', sub=True, prompt='named'), make_event('s1', 'read', sub=True, prompt='unnamed')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (1, 1, 0)


def test_named_load_beside_an_unreadable_load_is_not_prompt_named():
    row = flag_one([make_event('s1', sub=True, prompt='named'), make_event('s1', 'read', sub=True, prompt='unreadable')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (0, 0, 0)


def test_described_session_with_no_load_is_not_prompt_named():
    row = flag_one([], [make_session('s1'), make_session('s2')])
    assert (row.counted, row.subagent_driven, row.prompt_named, row.described) == (0, 0, 0, 2)


def test_prompt_named_load_in_a_name_only_session_is_not_counted():
    res = make_result(
        [make_session('s1', state='name-only'), make_session('s2')],
        [make_event('s1', sub=True, prompt='named'), make_event('s1', sub=True, prompt='unnamed'),
         make_event('s2', sub=True, prompt='named')])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {}, threshold=5)
    assert (rows[0].counted, rows[0].prompt_named, rows[0].described) == (0, 1, 1)


def test_unnamed_subagent_session_counts_in_the_since_change_columns():
    sessions = [make_session('s1', start='2026-03-01T00:00:00Z'), make_session('s2', start='2026-05-01T00:00:00Z')]
    row = flag_one(
        [make_event('s1', sub=True, prompt='unnamed'), make_event('s2', sub=True, prompt='unnamed')],
        sessions, {SKILL: '2026-04-01'})
    assert (row.counted, row.counted_since_change, row.described_since_change) == (2, 1, 1)


def test_prompt_named_counts_sessions_and_subagent_driven_counts_sessions():
    sessions = [make_session('s1'), make_session('s2'), make_session('s3'), make_session('s4')]
    row = flag_one(
        [make_event('s1', sub=True, prompt='named'), make_event('s2', sub=True, prompt='named'),
         make_event('s3', sub=True, prompt='unnamed'), make_event('s4', sub=True, prompt='unnamed'),
         make_event('s4', 'read', sub=True, prompt='unnamed')],
        sessions)
    assert (row.counted, row.subagent_driven, row.prompt_named, row.described) == (2, 2, 2, 4)


def test_last_counted_ignores_a_later_prompt_named_load():
    row = flag_one([
        make_event('s1', sub=True, prompt='unnamed', ts='2026-05-02T10:00:00Z'),
        make_event('s1', 'read', sub=True, prompt='named', ts='2026-05-09T10:00:00Z'),
        make_event('s1', 'read', sub=True, prompt='unreadable', ts='2026-05-10T10:00:00Z')])
    assert row.last_counted == '2026-05-02T10:00:00Z'


def test_slash_inside_a_subagent_skips_the_session_for_every_column():
    row = flag_one([make_event('s1', 'slash', sub=True, prompt='unnamed'), make_event('s1'),
                    make_event('s1', sub=True, prompt='named')])
    assert (row.counted, row.subagent_driven, row.prompt_named) == (0, 0, 0)


def test_flag_table_shows_the_two_new_columns():
    result = make_result(
        [make_session('s1'), make_session('s2'), make_session('s3'), make_session('s4')],
        [make_event('s1', sub=True, prompt='unnamed', ts='2026-05-02T10:00:00Z'),
         make_event('s2', sub=True, prompt='unnamed'), make_event('s3', sub=True, prompt='named'),
         make_event('s4')])
    flags = section(render(result, one_repo(), threshold=3), '## Flags')
    assert ('| repo | skill | counted sessions | subagent-driven sessions | prompt-named sessions '
            '| described sessions | last counted | counted since change | described since change |') in flags
    assert '| repo-one | brainstorming | 3 | 2 | 1 | 4 | 2026-05-02T10:00:00Z | 3 | 4 |' in flags


def test_slash_start_then_read_is_not_counted():
    res = make_result([make_session('s1')], [make_event('s1', 'slash'), make_event('s1', 'read')])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [FlagRow('repo-one', SKILL, 0, 1, None, 0, 1)]


def test_a_read_alone_counts():
    res = make_result([make_session('s1')], [make_event('s1', 'read')])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {}, threshold=1)
    assert rows[0].counted == 1


def test_slash_in_another_session_does_not_cancel_a_dispatch():
    res = make_result(
        [make_session('s1'), make_session('s2')],
        [make_event('s1', 'slash'), make_event('s2')],
    )
    rows, _ = skill_usage.flag_rows(res, one_repo(), {}, threshold=1)
    assert (rows[0].counted, rows[0].described) == (1, 2)


def test_threshold_zero_flags_only_zero():
    res = make_result([make_session('s1')], [make_event('s1')])
    assert skill_usage.flag_rows(res, one_repo(), {}, threshold=0)[0] == []
    assert skill_usage.flag_rows(res, one_repo(), {})[0] == []


def test_threshold_is_inclusive_and_above_zero_flags_more():
    res = make_result(
        [make_session('s1'), make_session('s2'), make_session('s3')],
        [make_event('s1'), make_event('s2')],
    )
    assert skill_usage.flag_rows(res, one_repo(), {}, threshold=1)[0] == []
    assert skill_usage.flag_rows(res, one_repo(), {}, threshold=2)[0][0].counted == 2


def test_a_session_with_many_uses_counts_once():
    res = make_result([make_session('s1')], [make_event('s1'), make_event('s1', 'read'), make_event('s1')])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {}, threshold=1)
    assert rows[0].counted == 1


def test_last_counted_is_the_newest_counted_event():
    res = make_result(
        [make_session('s1'), make_session('s2'), make_session('s3')],
        [
            make_event('s1', ts='2026-05-01T10:00:00Z'),
            make_event('s1', 'read', ts='2026-05-03T10:00:00Z'),
            make_event('s2', ts='2026-05-02T10:00:00Z'),
            make_event('s3', 'slash', ts='2026-06-01T10:00:00Z'),
            make_event('s3', ts='2026-06-02T10:00:00Z'),
            make_event('s2', sub=True, ts='2026-07-01T10:00:00Z'),
        ],
    )
    rows, _ = skill_usage.flag_rows(res, one_repo(), {}, threshold=5)
    assert rows[0].last_counted == '2026-05-03T10:00:00Z'


def test_since_change_counts():
    res = make_result(
        [make_session('s1', start='2026-03-01T00:00:00Z'), make_session('s2', start='2026-05-01T00:00:00Z')],
        [make_event('s1')],
    )
    rows, _ = skill_usage.flag_rows(res, one_repo(), {SKILL: '2026-04-01'}, threshold=1)
    row = rows[0]
    assert (row.counted, row.described, row.counted_since_change, row.described_since_change) == (1, 2, 0, 1)


def test_since_change_includes_the_change_day():
    res = make_result([make_session('s1', start='2026-04-01T00:00:00Z')], [make_event('s1')])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {SKILL: '2026-04-01'}, threshold=1)
    assert (rows[0].counted_since_change, rows[0].described_since_change) == (1, 1)


def test_since_change_uses_only_this_skills_date():
    res = make_result([make_session('s1', start='2026-03-01T00:00:00Z')], [])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {'other': '2026-04-01'})
    assert (rows[0].counted_since_change, rows[0].described_since_change) == (0, 1)


def test_never_described_goes_to_its_own_list():
    res = make_result([make_session('s1', state='name-only'), make_session('s2', state='name-only')], [make_event('s1')])
    rows, never = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [] and never == [NeverListed('repo-one', SKILL, 'name-only')]


def test_never_listed_state_is_the_most_common_with_a_stable_tie_break():
    res = make_result(
        [make_session('s1', state='absent'), make_session('s2', state='absent'), make_session('s3', state='name-only')], [],
    )
    assert skill_usage.flag_rows(res, one_repo(), {})[1][0].common_state == 'absent'
    tie = make_result([make_session('s1', state='unknown'), make_session('s2', state='absent')], [])
    assert skill_usage.flag_rows(tie, one_repo(), {})[1][0].common_state == 'absent'
    tie = make_result([make_session('s1', state='unknown'), make_session('s2', state='name-only')], [])
    assert skill_usage.flag_rows(tie, one_repo(), {})[1][0].common_state == 'name-only'


def test_listing_without_the_skill_is_absent():
    session = skill_usage.Session('s1', 'repo-one', '2026-05-01T00:00:00Z', {'other': 'described'})
    never = skill_usage.flag_rows(make_result([session], []), one_repo(), {})[1]
    assert never == [NeverListed('repo-one', SKILL, 'absent')]


def test_repo_with_no_sessions_is_never_listed_with_no_sessions():
    res = make_result([make_session('s1', repo='repo-two')], [])
    rows, never = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [] and never == [NeverListed('repo-one', SKILL, 'no sessions')]


def test_unknown_state_sessions_neither_count_nor_flag():
    res = make_result([make_session('s1', state='unknown'), make_session('s2', state='unknown')], [make_event('s1')])
    rows, never = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [] and never == [NeverListed('repo-one', SKILL, 'unknown')]


def test_unknown_and_absent_sessions_do_not_enter_the_denominator():
    res = make_result(
        [make_session('s1'), make_session('s2', state='unknown'), make_session('s3', state='absent'),
         make_session('s4', state='name-only')],
        [make_event('s2'), make_event('s3')],
    )
    rows, _ = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [FlagRow('repo-one', SKILL, 0, 1, None, 0, 1)]


def test_skill_with_only_subagent_events_is_flagged():
    res = make_result([make_session('s1')], [make_event('s1', sub=True), make_event('s1', 'read', sub=True)])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [FlagRow('repo-one', SKILL, 0, 1, None, 0, 1)]


def test_empty_expected_set_means_no_expectation():
    res = make_result([make_session('s1')], [])
    assert skill_usage.flag_rows(res, expecting(**{'repo-one': []}), {}) == ([], [])


def test_flags_are_per_repo_and_sorted_by_repo_then_skill():
    sessions = [
        make_session('a1', repo='repo-two', skill='b'), make_session('b1', repo='repo-one', skill='b'),
    ]
    sessions[0] = skill_usage.Session('a1', 'repo-two', '2026-05-01T00:00:00Z', {'a': 'described', 'b': 'described'})
    sessions[1] = skill_usage.Session('b1', 'repo-one', '2026-05-01T00:00:00Z', {'a': 'name-only', 'b': 'described'})
    res = make_result(sessions, [make_event('a1', skill='a', repo='repo-two')])
    rows, never = skill_usage.flag_rows(res, expecting(**{'repo-two': ['b', 'a'], 'repo-one': ['b', 'a']}), {}, threshold=1)
    assert [(r.repo, r.skill, r.counted) for r in rows] == [
        ('repo-one', 'b', 0), ('repo-two', 'a', 1), ('repo-two', 'b', 0),
    ]
    assert never == [NeverListed('repo-one', 'a', 'name-only')]


def test_never_listed_is_sorted_by_repo_then_skill():
    res = make_result([], [])
    _, never = skill_usage.flag_rows(res, expecting(**{'repo-two': ['a'], 'repo-one': ['b', 'a']}), {})
    assert [(n.repo, n.skill) for n in never] == [('repo-one', 'a'), ('repo-one', 'b'), ('repo-two', 'a')]


def test_events_of_a_dropped_session_neither_crash_nor_count():
    res = make_result([make_session('s1')], [make_event('gone'), make_event('gone', 'slash', skill='x')])
    rows, _ = skill_usage.flag_rows(res, one_repo(), {})
    assert rows == [FlagRow('repo-one', SKILL, 0, 1, None, 0, 1)]
    assert skill_usage.ranking_rows(res, {}) == []
    assert skill_usage.usage_matrix(res) == {}


def test_ranking_unit_is_sessions():
    reads = [make_event('s1', 'read', skill='a') for _ in range(20)]
    slashes = [make_event(f't{i}', 'slash', skill='b', sub=(i == 2)) for i in range(3)]
    res = make_result(
        [make_session('s1')] + [make_session(f't{i}') for i in range(3)], reads + slashes,
    )
    rows = skill_usage.ranking_rows(res, {})
    assert [(r.skill, r.sessions) for r in rows] == [('b', 3), ('a', 1)]
    assert rows[0].slash == 3 and rows[0].subagent_share == pytest.approx(1 / 3)
    assert (rows[1].read, rows[1].dispatch, rows[1].slash, rows[1].subagent_share) == (1, 0, 0, 0.0)


def test_ranking_counts_each_kind_in_sessions_and_a_subagent_session_once():
    res = make_result(
        [make_session('s1')],
        [make_event('s1'), make_event('s1'), make_event('s1', 'read'), make_event('s1', sub=True),
         make_event('s1', sub=True)],
    )
    row = skill_usage.ranking_rows(res, {})[0]
    assert (row.sessions, row.dispatch, row.slash, row.read, row.subagent_share) == (1, 1, 0, 1, 1.0)


def test_ranking_last_use_last_change_and_order():
    res = make_result(
        [make_session('s1'), make_session('s2'), make_session('s3')],
        [make_event('s1', skill='b', ts='2026-05-01T10:00:00Z'), make_event('s2', skill='b', ts='2026-06-09T10:00:00Z'),
         make_event('s1', skill='a', ts='2026-05-02T10:00:00Z'), make_event('s3', skill='a', ts='2026-04-02T10:00:00Z'),
         make_event('s3', skill='c', ts='2026-04-02T10:00:00Z')],
    )
    rows = skill_usage.ranking_rows(res, {'b': '2026-01-01'})
    assert [r.skill for r in rows] == ['a', 'b', 'c']
    assert [r.last_use for r in rows] == ['2026-05-02', '2026-06-09', '2026-04-02']
    assert [r.last_change for r in rows] == [None, '2026-01-01', None]


def test_matrix():
    res = make_result(
        [make_session('s1'), make_session('s2', repo='repo-two'), make_session('s3', repo='repo-two')],
        [make_event('s1', skill='a'), make_event('s1', 'read', skill='a'),
         make_event('s2', skill='b', repo='repo-two'), make_event('s3', 'slash', skill='b', repo='repo-two')],
    )
    assert skill_usage.usage_matrix(res) == {'repo-one': {'a': 1}, 'repo-two': {'b': 2}}


REPORT_SKILLS = frozenset({'brainstorming', 'writing-plans'})
TODAY = '2026-12-16'
MAP_PATH = Path('maps/skill-usage.toml')
PROJECTS = Path('projects-root')
REMINDER = 'Zero use is not a signal to remove a skill.'
LISTING_TEXT = '- brainstorming: a description\n- writing-plans: another'
HEADINGS = ('## Flags', '### Expected but never listed with a description here',
            '## Effort ranking', '## Matrix', '## Footer')


def render(result, expectations=None, changes=None, **overrides):
    options = {
        'map_path': MAP_PATH, 'projects_root': PROJECTS, 'since': None,
        'threshold': 0, 'today': TODAY,
    }
    options.update(overrides)
    return skill_usage.render_report(
        result, expectations, changes or {}, REPORT_SKILLS, **options)


def section(text: str, heading: str) -> str:
    # The body between a heading and the next heading of any level.
    start = text.index(heading) + len(heading)
    rest = text[start:]
    ends = [rest.index(mark) for mark in ('\n## ', '\n### ') if mark in rest]
    return rest[:min(ends)] if ends else rest


@pytest.fixture
def cli(tmp_path, monkeypatch):
    # Run main over a tmp tree. The repo's own skills and git history stay out of it.
    claude_dir, root = make_tree(tmp_path)
    calls = []

    def fake_personal(skills_dir):
        calls.append(skills_dir)
        return REPORT_SKILLS

    monkeypatch.setattr(skill_usage, 'personal_skills', fake_personal)
    monkeypatch.setattr(skill_usage, 'description_changes', lambda repo_root, skills: {})
    monkeypatch.setenv('HOME', str(tmp_path / USER_HOME))

    def argv(*extra):
        return ['--claude-dir', str(claude_dir), '--projects-root', str(root),
                '--map', str(tmp_path / 'map.toml'), '--out', str(tmp_path / 'out' / 'r.md'), *extra]

    class Cli:
        pass

    tool = Cli()
    tool.claude_dir, tool.root, tool.argv, tool.calls = claude_dir, root, argv, calls
    tool.out = tmp_path / 'out' / 'r.md'
    tool.map = tmp_path / 'map.toml'
    tool.tmp = tmp_path
    return tool


def one_session(tool, extra=()):
    records = [repo_record(tool.root), listing(['brainstorming'], LISTING_TEXT),
               dispatch('t1', 'brainstorming'), *extra]
    write_jsonl(tool.claude_dir / 'f1' / 's1.jsonl', records)


def test_main_writes_report_outside_repo(cli, capsys):
    one_session(cli)
    cli.map.write_text("exclude = ['repo-x']\n", encoding='utf-8')
    assert skill_usage.main(cli.argv()) == 0
    text = cli.out.read_text(encoding='utf-8')
    positions = [text.index(heading) for heading in HEADINGS]
    assert positions == sorted(positions)
    assert REMINDER in text
    assert 'all history, through ' in text
    assert f'map read: {cli.map}' in text
    assert 'Repos: 1; sessions: 1' in text
    assert re.search(r'repo-one \| brainstorming \| 1 \|', section(text, '## Matrix'))
    footer = section(text, '## Footer')
    assert 'zero use in every repo: 1 of 2' in footer
    assert 'writing-plans' not in footer
    assert 'brainstorming' not in footer
    # The command prints the path alone; repo names go to the file only.
    assert capsys.readouterr().out == f'{cli.out}\n'
    assert not cli.out.is_relative_to(Path(skill_usage.__file__).resolve().parent.parent)


def test_main_reads_the_repos_own_skills_folder(cli):
    one_session(cli)
    skill_usage.main(cli.argv())
    assert cli.calls == [Path(skill_usage.__file__).resolve().parent.parent / 'skills']


def test_missing_map_reports_counts_only(cli):
    one_session(cli)
    assert skill_usage.main(cli.argv()) == 0
    text = cli.out.read_text(encoding='utf-8')
    assert f'no map found at {cli.map}; counts only' in text
    assert 'map read:' not in text


def test_report_with_no_sessions_says_so(cli):
    assert skill_usage.main(cli.argv()) == 0
    text = cli.out.read_text(encoding='utf-8')
    assert f'no work-repo sessions found under {cli.root}' in text
    assert 'Repos: 0; sessions: 0' in text


def test_report_with_sessions_does_not_claim_none_found():
    text = render(make_result([make_session('s1')], []))
    assert 'no work-repo sessions found' not in text


def test_scan_error_exits_1(cli, capsys):
    path = cli.claude_dir / 'f1' / 's1.jsonl'
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(repo_record(cli.root)) + '\nnot json\n', encoding='utf-8')
    assert skill_usage.main(cli.argv()) == 1
    captured = capsys.readouterr()
    assert f'{path}:2' in captured.err
    assert captured.out == ''
    assert not cli.out.exists()


def test_bad_map_exits_1(cli, capsys):
    cli.map.write_text('surprise = 1\n', encoding='utf-8')
    assert skill_usage.main(cli.argv()) == 1
    assert 'unknown key' in capsys.readouterr().err


def test_lenient_footer_lists_skipped(cli):
    path = cli.claude_dir / 'f1' / 's1.jsonl'
    one_session(cli)
    with path.open('a', encoding='utf-8') as handle:
        handle.write('not json\n')
    assert skill_usage.main(cli.argv('--lenient')) == 0
    footer = section(cli.out.read_text(encoding='utf-8'), '## Footer')
    assert 'Skipped lines' in footer
    assert re.search(r'\.jsonl:\d+: invalid JSON', footer)


def test_strict_footer_has_no_skipped_heading(cli):
    one_session(cli)
    skill_usage.main(cli.argv())
    footer = section(cli.out.read_text(encoding='utf-8'), '## Footer')
    assert 'Skipped lines' not in footer
    assert 'Cross-check misses' not in footer


def test_bad_since_is_usage_error(cli, capsys):
    with pytest.raises(SystemExit) as exit_info:
        skill_usage.main(cli.argv('--since', '2026-13-01'))
    assert exit_info.value.code == 2
    assert '2026-13-01' in capsys.readouterr().err


def test_since_limits_the_window(cli):
    one_session(cli)
    assert skill_usage.main(cli.argv('--since', '2026-06-01')) == 0
    text = cli.out.read_text(encoding='utf-8')
    assert f'since 2026-06-01, through {skill_usage_today()}' in text
    assert 'Repos: 0; sessions: 0' in text
    assert f'- no work-repo sessions found under {cli.root} since 2026-06-01\n' in text


def test_no_sessions_line_has_no_window_without_since():
    text = render(make_result([], []), projects_root=Path('root-x'))
    assert '- no work-repo sessions found under root-x\n' in text
    assert 'since' not in text.split('no work-repo sessions found')[1].splitlines()[0]
    windowed = render(make_result([], []), projects_root=Path('root-x'), since='2026-06-01')
    assert '- no work-repo sessions found under root-x since 2026-06-01\n' in windowed


def skill_usage_today():
    return date.today().isoformat()


def test_map_exclude_drops_a_repo(cli):
    one_session(cli)
    cli.map.write_text("exclude = ['repo-one']\n", encoding='utf-8')
    assert skill_usage.main(cli.argv()) == 0
    assert 'Repos: 0; sessions: 0' in cli.out.read_text(encoding='utf-8')


def test_map_aliases_rename_a_repo(cli):
    write_jsonl(cli.claude_dir / 'f1' / 's1.jsonl', [
        {'type': 'user', 'uuid': 'u', 'timestamp': STAMP, 'cwd': str(cli.root / 'archive/old-repo'),
         'message': {'content': 'hi'}},
        listing(['brainstorming'], LISTING_TEXT), dispatch('t1', 'brainstorming')])
    cli.map.write_text("[aliases]\nold-repo = 'new-repo'\n", encoding='utf-8')
    assert skill_usage.main(cli.argv()) == 0
    assert 'new-repo | brainstorming | 1' in section(cli.out.read_text(encoding='utf-8'), '## Matrix')


def test_default_paths_sit_under_home(cli, capsys):
    argv = ['--claude-dir', str(cli.claude_dir), '--projects-root', str(cli.root)]
    home = cli.tmp / USER_HOME
    assert skill_usage.main(argv) == 0
    out = home / '.local/state/agent-skills/skill-usage' / f'{skill_usage_today()}.md'
    assert capsys.readouterr().out == f'{out}\n'
    text = out.read_text(encoding='utf-8')
    assert f'no map found at {home / ".config/agent-skills/skill-usage.toml"}' in text


def test_default_claude_dir_and_projects_root(cli):
    home = cli.tmp / USER_HOME
    assert home / '.claude' / 'projects' == cli.claude_dir
    assert home / 'Projects' == cli.root
    assert skill_usage.main(['--map', str(cli.map), '--out', str(cli.out)]) == 0
    assert f'no work-repo sessions found under {cli.root}' in cli.out.read_text(encoding='utf-8')
    one_session(cli)
    assert skill_usage.main(['--map', str(cli.map), '--out', str(cli.out)]) == 0
    assert 'Repos: 1; sessions: 1' in cli.out.read_text(encoding='utf-8')


def test_threshold_flag_reaches_the_flag_rule(cli):
    one_session(cli)
    cli.map.write_text("[groups.g]\nrepos = ['repo-one']\nexpect = ['brainstorming']\n", encoding='utf-8')
    skill_usage.main(cli.argv())
    assert 'No flags.' in section(cli.out.read_text(encoding='utf-8'), '## Flags')
    skill_usage.main(cli.argv('--threshold', '1'))
    flags = section(cli.out.read_text(encoding='utf-8'), '## Flags')
    assert 'repo-one | brainstorming | 1 | 0 | 0 | 1' in flags


def test_help_lists_every_flag(capsys):
    with pytest.raises(SystemExit) as exit_info:
        skill_usage.main(['--help'])
    assert exit_info.value.code == 0
    out = capsys.readouterr().out
    for flag in ('--since', '--map', '--out', '--projects-root', '--claude-dir', '--lenient', '--threshold'):
        assert flag in out


def test_report_header_states_the_window():
    result = make_result([make_session('s1'), make_session('s2', repo='repo-two')], [])
    assert f'Window: all history, through {TODAY}' in render(result)
    assert f'Window: since 2026-05-01, through {TODAY}' in render(result, since='2026-05-01')
    assert 'Repos: 2; sessions: 2' in render(result)
    same_repo = make_result([make_session('s1'), make_session('s2')], [])
    assert 'Repos: 1; sessions: 2' in render(same_repo)


def test_report_header_counts_sessions_with_no_listing():
    result = make_result(
        [make_session('s1'), make_session('s2', state='unknown'), make_session('s3', state='unknown')], [])
    assert 'Sessions with no skill_listing: 2' in render(result)
    assert 'Sessions with no skill_listing: 0' in render(make_result([make_session('s1')], []))


def test_report_flags_section_lists_flag_and_never_listed_rows():
    result = make_result(
        [make_session('s1'), make_session('s2', repo='repo-two', state='name-only')],
        [make_event('s1')])
    text = render(
        result, expecting(**{'repo-one': [SKILL], 'repo-two': [SKILL]}),
        changes={SKILL: '2026-01-01'}, threshold=1)
    flags = section(text, '## Flags')
    assert 'repo-one | brainstorming | 1 | 0 | 0 | 1 | 2026-05-01T10:00:00Z | 1 | 1' in flags
    never = section(text, '### Expected but never listed with a description here')
    assert 'repo-two | brainstorming | name-only' in never
    assert 'repo-two' not in flags
    assert 'repo-one' not in never


def test_report_flags_empty_cases():
    result = make_result([make_session('s1')], [make_event('s1')])
    text = render(result, one_repo())
    assert 'No flags.' in section(text, '## Flags')
    assert 'None.' in section(text, '### Expected but never listed with a description here')


def test_report_without_a_map_says_the_map_is_needed():
    text = render(make_result([make_session('s1')], [make_event('s1')]))
    assert 'map is needed' in section(text, '## Flags')
    assert 'map is needed' in section(text, '### Expected but never listed with a description here')
    assert 'No flags.' not in text


def test_report_ranking_and_matrix_rows():
    result = make_result(
        [make_session('s1'), make_session('s2', repo='repo-two')],
        [make_event('s1'), make_event('s2', 'slash', repo='repo-two', sub=True)])
    text = render(result, changes={SKILL: '2026-01-01'})
    ranking = section(text, '## Effort ranking')
    assert 'brainstorming | 2 | 1 | 1 | 0 | 50% | 2026-05-01 | 2026-01-01' in ranking
    matrix = section(text, '## Matrix')
    assert 'repo-one | brainstorming | 1' in matrix
    assert 'repo-two | brainstorming | 1' in matrix


def test_report_with_no_use_says_so_in_ranking_and_matrix():
    text = render(make_result([make_session('s1')], []))
    assert 'No skill use found.' in section(text, '## Effort ranking')
    assert 'No skill use found.' in section(text, '## Matrix')


def test_report_footer_counts_zero_use_skills_without_naming_them():
    result = make_result([make_session('s1')], [make_event('s1')])
    footer = section(render(result), '## Footer')
    assert 'zero use in every repo: 1 of 2' in footer
    assert 'writing-plans' not in footer
    assert REMINDER in footer
    all_used = make_result([make_session('s1')], [make_event('s1'), make_event('s1', skill='writing-plans')])
    assert 'zero use in every repo: 0 of 2' in section(render(all_used), '## Footer')


def test_missing_claude_dir_means_no_sessions(cli):
    missing = cli.tmp / 'no-such-dir'
    argv = ['--claude-dir', str(missing), '--projects-root', str(cli.root),
            '--map', str(cli.map), '--out', str(cli.out)]
    assert skill_usage.main(argv) == 0
    text = cli.out.read_text(encoding='utf-8')
    assert f'no work-repo sessions found under {cli.root}' in text
    assert skill_usage.find_sessions(missing, cli.root) == []


def test_report_footer_counts_reads_without_a_path():
    result = make_result([make_session('s1')], [])
    result.read_stats = {'reads': 40, 'bad_reads': 3}
    assert 'Read calls with no file path: 3 of 40' in section(render(result), '## Footer')
    assert 'Read calls with no file path: 0 of 0' in section(render(make_result([], [])), '## Footer')


def test_report_footer_lists_skipped_lines_and_cross_check_misses():
    result = make_result([make_session('s1')], [])
    result.skipped = ['a.jsonl:3: invalid JSON']
    result.canary = ['b.jsonl: invoked_skills names x but the scan found no use']
    footer = section(render(result), '## Footer')
    assert 'Skipped lines' in footer
    assert 'a.jsonl:3: invalid JSON' in footer
    assert 'Cross-check misses' in footer
    assert 'b.jsonl: invoked_skills names x' in footer
    only_skipped = make_result([make_session('s1')], [])
    only_skipped.skipped = ['a.jsonl:3: invalid JSON']
    assert 'Cross-check misses' not in section(render(only_skipped), '## Footer')


def test_report_states_no_remove_advice():
    result = make_result([make_session('s1')], [])
    text = render(result, one_repo())
    assert text.lower().count('remove') == 1
    assert REMINDER in text


EMPTY_FOLDER_NAME = 'repo-one'


def empty_main(tmp_path: Path, session_id: str, content: str = '') -> tuple[Path, Path]:
    # The folder name carries the repo, since an empty file holds no cwd.
    claude_dir, root = make_tree(tmp_path)
    path = claude_dir / folder_for(root / EMPTY_FOLDER_NAME) / f'{session_id}.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
    return claude_dir, root


def test_empty_main_file_is_skipped_and_counted_in_strict_mode(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1')
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert r.sessions == {} and r.events == [] and r.skipped == [] and r.empty_files == 1


def test_blank_lines_only_main_file_is_skipped_and_counted(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1', '\n  \n\t\n')
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert r.sessions == {} and r.skipped == [] and r.empty_files == 1


def test_empty_main_file_is_not_a_lenient_skip(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1')
    r = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert r.skipped == [] and r.empty_files == 1


def test_empty_files_are_judged_before_the_since_filter(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1')
    r = skill_usage.scan(claude_dir, root, SKILLS3, since='2999-01-01')
    assert r.empty_files == 1


def test_empty_count_is_exact_with_two_empty_files(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1')
    (claude_dir / folder_for(root / EMPTY_FOLDER_NAME) / 'e2.jsonl').write_text('\n', encoding='utf-8')
    assert skill_usage.scan(claude_dir, root, SKILLS3).empty_files == 2


def test_empty_file_does_not_hide_a_normal_session_beside_it(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1')
    write_jsonl(claude_dir / 'f1' / 's1.jsonl', [repo_record(root), dispatch('t1', 'writing-plans')])
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert list(r.sessions) == ['s1'] and len(r.events) == 1 and r.empty_files == 1


def test_orphan_subagent_files_of_an_empty_main_are_dropped(tmp_path):
    claude_dir, root = empty_main(tmp_path, 'e1')
    sub = claude_dir / folder_for(root / EMPTY_FOLDER_NAME) / 'e1' / 'subagents' / 'agent-a.jsonl'
    write_jsonl(sub, [dispatch('t1', 'writing-plans')])
    r = skill_usage.scan(claude_dir, root, SKILLS3)
    assert r.events == [] and r.sessions == {} and r.empty_files == 1


def test_non_empty_main_without_timestamp_still_raises_in_strict_mode(tmp_path):
    claude_dir, root = place(tmp_path, [{'type': 'user', 'cwd': str(root_of(tmp_path) / 'repo-one')}])
    with pytest.raises(skill_usage.ScanError, match='no record has a timestamp'):
        skill_usage.scan(claude_dir, root, SKILLS3)


def test_non_empty_main_without_timestamp_is_skipped_in_lenient_mode(tmp_path):
    claude_dir, root = place(tmp_path, [{'type': 'user', 'cwd': str(root_of(tmp_path) / 'repo-one')}])
    r = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert r.sessions == {} and r.empty_files == 0
    assert len(r.skipped) == 1 and 'no record has a timestamp' in r.skipped[0]


def test_report_header_states_empty_files_only_when_there_are_some():
    result = make_result([make_session('s1')], [])
    assert 'empty transcript files' not in render(result)
    result.empty_files = 2
    assert 'empty transcript files skipped: 2' in render(result)


def test_main_over_a_tree_with_an_empty_file_exits_zero(cli):
    one_session(cli)
    path = cli.claude_dir / folder_for(cli.root / EMPTY_FOLDER_NAME) / 'e1.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('', encoding='utf-8')
    assert skill_usage.main(cli.argv()) == 0
    assert 'empty transcript files skipped: 1' in cli.out.read_text(encoding='utf-8')


def subagent_file(tmp_path: Path, prompt_record, events: list) -> skill_usage.SessionFile:
    records = events if prompt_record is None else [prompt_record, *events]
    path = tmp_path / 'subagents' / 'agent-1.jsonl'
    write_jsonl(path, records)
    return skill_usage.SessionFile(path, SESSION, 'repo-one', True)


def prompt_record(content, **extra) -> dict:
    return record('user', 'u-prompt', content) | extra


def test_main_session_events_have_the_main_prompt_state(tmp_path):
    sf = session_file(tmp_path, [dispatch('t1', 'brainstorming')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['main']


def test_subagent_event_is_unnamed_when_the_prompt_does_not_name_the_skill(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('do the work'), [dispatch('t1', 'brainstorming')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['unnamed']


def test_subagent_event_is_named_when_the_prompt_names_the_skill(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('use brainstorming'), [dispatch('t1', 'brainstorming')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['named']


def test_prompt_naming_another_skill_leaves_this_one_unnamed(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('use writing-plans'), [dispatch('t1', 'brainstorming')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['unnamed']


@pytest.mark.parametrize('prompt, named', [
    ('use brainstorming first', True),
    ('brainstorming', True),
    ('(brainstorming)', True),
    ('Brainstorming.', True),
    ('BRAINSTORMING', True),
    ('brainstorming-notes', False),
    ('pre-brainstorming', False),
    ('brainstorming2', False),
    ('brainstormingx', False),
    ('brainstormingnotes', False),
    ('xbrainstorming', False),
    ('brainstorming_x', False),
])
def test_prompt_boundary(tmp_path, prompt, named):
    sf = subagent_file(tmp_path, prompt_record(prompt), [dispatch('t1', 'brainstorming')])
    expected = 'named' if named else 'unnamed'
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == [expected]


def test_prompt_skips_a_meta_record(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('use brainstorming', isMeta=True), [
        prompt_record('do the work'), dispatch('t1', 'brainstorming'),
    ])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['unnamed']


def test_prompt_with_meta_false_is_the_prompt(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('use brainstorming', isMeta=False), [dispatch('t1', 'brainstorming')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['named']


def test_prompt_reads_text_blocks(tmp_path):
    blocks = [{'type': 'text', 'text': 'intro'}, {'type': 'text', 'text': 'use brainstorming'}]
    sf = subagent_file(tmp_path, prompt_record(blocks), [dispatch('t1', 'brainstorming')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['named']


def result_prompt():
    return prompt_record([{'type': 'tool_result', 'tool_use_id': 'x', 'content': 'ok'}])


@pytest.mark.parametrize('first', [result_prompt(), None])
def test_unreadable_prompt_raises_with_file_and_line(tmp_path, first):
    sf = subagent_file(tmp_path, first, [dispatch('t1', 'brainstorming')])
    with pytest.raises(skill_usage.ScanError, match=r'agent-1\.jsonl:1: subagent file has no readable first user message'):
        skill_usage.extract_events(sf, SKILLS)


def test_unreadable_prompt_names_the_record_line(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('x', isMeta=True), [result_prompt(), dispatch('t1', 'brainstorming')])
    with pytest.raises(skill_usage.ScanError, match=r'agent-1\.jsonl:2: subagent file has no readable'):
        skill_usage.extract_events(sf, SKILLS)


def test_unreadable_prompt_under_lenient_is_marked_and_recorded(tmp_path):
    sf = subagent_file(tmp_path, result_prompt(), [dispatch('t1', 'brainstorming')])
    skipped = []
    evs = skill_usage.extract_events(sf, SKILLS, skipped=skipped)
    assert [e.prompt_state for e in evs] == ['unreadable']
    assert len(skipped) == 1 and 'no readable first user message' in skipped[0]


def test_named_skills_records_the_unreadable_prompt_line(tmp_path):
    sf = subagent_file(tmp_path, result_prompt(), [dispatch('t1', 'brainstorming')])
    skipped = []
    assert skill_usage.named_skills(sf.path, SKILLS, skipped) is None
    assert len(skipped) == 1 and 'agent-1.jsonl:1: subagent file has no readable first user message' in skipped[0]


def test_file_with_no_events_needs_no_prompt(tmp_path):
    sf = subagent_file(tmp_path, result_prompt(), [])
    assert skill_usage.extract_events(sf, SKILLS) == []


def test_sidechain_record_in_a_main_file_is_unreadable(tmp_path):
    flagged = dispatch('t1', 'writing-plans') | {'isSidechain': True}
    sf = session_file(tmp_path, [flagged, dispatch('t2', 'brainstorming')])
    states = {e.skill: e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)}
    assert states == {'writing-plans': 'unreadable', 'brainstorming': 'main'}


def test_bad_line_before_the_prompt_is_listed_once_under_lenient(tmp_path):
    path = tmp_path / 'subagents' / 'agent-1.jsonl'
    path.parent.mkdir()
    path.write_text(
        '{not json\n' + json.dumps(prompt_record('use brainstorming')) + '\n'
        + json.dumps(dispatch('t1', 'brainstorming')) + '\n',
        encoding='utf-8',
    )
    sf = skill_usage.SessionFile(path, SESSION, 'repo-one', True)
    skipped = []
    evs = skill_usage.extract_events(sf, SKILLS, skipped=skipped)
    assert [e.prompt_state for e in evs] == ['named']
    assert len(skipped) == 1 and f'{path}:1' in skipped[0]


def test_hyphenated_skill_name_in_a_prompt_is_a_match(tmp_path):
    sf = subagent_file(tmp_path, prompt_record('use writing-plans'), [dispatch('t1', 'writing-plans')])
    assert [e.prompt_state for e in skill_usage.extract_events(sf, SKILLS)] == ['named']


def test_short_name_inside_a_longer_skill_name_is_not_a_match():
    assert not skill_usage.names_skill('use bayesian-workflow', 'bayes')
    assert skill_usage.names_skill('use writing-plans', 'writing-plans')
    assert not skill_usage.names_skill('use writing', 'writing-plans')


FOOTER_PROMPT_LINE = 'Subagent files with no readable prompt: '
FOOTER_SIDECHAIN_LINE = 'Subagent events inside main files, with no prompt of their own: '
FOOTER_LISTING_LINE = 'Subagent files with no skill_listing: '


def footer_of(result) -> str:
    return section(render(result), '## Footer')


def footer_number(text: str, prefix: str) -> str:
    line = next(line for line in text.splitlines() if line.startswith(prefix))
    return line[len(prefix):]


def put_subagent(claude_dir: Path, name: str, records: list) -> None:
    write_jsonl(claude_dir / f'f1/s1/subagents/{name}.jsonl', records)


def main_records(tmp_path: Path) -> list:
    return [repo_record(root_of(tmp_path))]


def test_footer_counts_a_subagent_file_with_no_listing(tmp_path):
    claude_dir, root = place(tmp_path, main_records(tmp_path))
    put_subagent(claude_dir, 'agent-a', [record('user', 'u-a', 'go'), dispatch('t1', 'writing-plans')])
    put_subagent(claude_dir, 'agent-b', [record('user', 'u-b', 'go'), dispatch('t2', 'writing-plans')])
    put_subagent(claude_dir, 'agent-c', [
        record('user', 'u-c', 'go'), listing(['writing-plans'], '- writing-plans: d'), dispatch('t3', 'writing-plans')])
    result = skill_usage.scan(claude_dir, root, SKILLS3)
    assert result.unlisted_subagent_files == 2
    assert footer_number(footer_of(result), FOOTER_LISTING_LINE) == '2'


def test_footer_counts_a_non_initial_listing_as_a_listing(tmp_path):
    claude_dir, root = place(tmp_path, main_records(tmp_path))
    put_subagent(claude_dir, 'agent-a', [
        record('user', 'u-a', 'go'), listing(['writing-plans'], '- x: d', initial=False), dispatch('t1', 'writing-plans')])
    assert skill_usage.scan(claude_dir, root, SKILLS3).unlisted_subagent_files == 0


def test_footer_counts_a_file_without_events_as_nothing(tmp_path):
    claude_dir, root = place(tmp_path, main_records(tmp_path))
    put_subagent(claude_dir, 'agent-a', [prompt_record_for_footer()])
    put_subagent(claude_dir, 'agent-b', [{'type': 'user', 'uuid': 'u-b', 'timestamp': STAMP,
                                           'message': {'content': [{'type': 'tool_result', 'tool_use_id': 'x', 'content': 'ok'}]}}])
    result = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert (result.unreadable_prompt_files, result.unlisted_subagent_files) == (0, 0)
    text = footer_of(result)
    assert footer_number(text, FOOTER_PROMPT_LINE) == '0'
    assert footer_number(text, FOOTER_LISTING_LINE) == '0'


def prompt_record_for_footer() -> dict:
    return record('user', 'u-a', 'go')


def test_footer_counts_sidechain_events_inside_a_main_file(tmp_path):
    side = [dispatch(f't{i}', 'writing-plans') | {'isSidechain': True} for i in range(3)]
    claude_dir, root = place(tmp_path, [*main_records(tmp_path), *side, dispatch('t9', 'brainstorming')])
    result = skill_usage.scan(claude_dir, root, SKILLS3)
    assert result.sidechain_main_events == 3
    assert (result.unreadable_prompt_files, result.unlisted_subagent_files) == (0, 0)
    assert footer_number(footer_of(result), FOOTER_SIDECHAIN_LINE) == '3'


def test_footer_counts_a_main_file_with_no_sidechain_as_nothing(tmp_path):
    claude_dir, root = place(tmp_path, [*main_records(tmp_path), dispatch('t1', 'brainstorming')])
    assert skill_usage.scan(claude_dir, root, SKILLS3).sidechain_main_events == 0


def test_footer_counts_an_unreadable_prompt_file_under_lenient(tmp_path):
    result_first = record('user', 'u-a', [{'type': 'tool_result', 'tool_use_id': 'x', 'content': 'ok'}])
    claude_dir, root = place(tmp_path, [*main_records(tmp_path), dispatch('t0', 'brainstorming') | {'isSidechain': True}])
    put_subagent(claude_dir, 'agent-a', [result_first, dispatch('t1', 'writing-plans'), dispatch('t2', 'clean-code')])
    put_subagent(claude_dir, 'agent-b', [result_first, dispatch('t3', 'writing-plans')])
    put_subagent(claude_dir, 'agent-c', [record('user', 'u-c', 'go'), dispatch('t4', 'writing-plans')])
    result = skill_usage.scan(claude_dir, root, SKILLS3, lenient=True)
    assert result.unreadable_prompt_files == 2
    assert result.sidechain_main_events == 1
    assert result.unlisted_subagent_files == 3
    text = footer_of(result)
    assert footer_number(text, FOOTER_PROMPT_LINE) == '2'
    assert footer_number(text, FOOTER_SIDECHAIN_LINE) == '1'
    assert footer_number(text, FOOTER_LISTING_LINE) == '3'


def test_footer_counts_are_zero_when_nothing_applies(tmp_path):
    claude_dir, root = place(tmp_path, [*main_records(tmp_path), dispatch('t1', 'brainstorming')])
    text = footer_of(skill_usage.scan(claude_dir, root, SKILLS3))
    for prefix in (FOOTER_PROMPT_LINE, FOOTER_SIDECHAIN_LINE, FOOTER_LISTING_LINE):
        assert footer_number(text, prefix) == '0'


def test_footer_prints_the_three_lines_after_the_read_calls_line():
    lines = footer_of(make_result([make_session('s1')], [])).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith('Read calls with no file path'))
    assert [line.split(':')[0] for line in lines[start + 1:start + 4]] == [
        'Subagent files with no readable prompt',
        'Subagent events inside main files, with no prompt of their own',
        'Subagent files with no skill_listing']


def test_footer_prints_each_count_from_its_own_field():
    result = make_result([make_session('s1')], [])
    result.unreadable_prompt_files, result.sidechain_main_events, result.unlisted_subagent_files = 4, 5, 6
    text = footer_of(result)
    assert footer_number(text, FOOTER_PROMPT_LINE) == '4'
    assert footer_number(text, FOOTER_SIDECHAIN_LINE) == '5'
    assert footer_number(text, FOOTER_LISTING_LINE) == '6'
