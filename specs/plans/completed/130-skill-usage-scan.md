# Skill Usage Scan Implementation Plan

**Status: COMPLETE (2026-12-16)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** One command, `build/skill_usage.py`, that reads Claude Code transcripts and reports each personal skill's use per work repo, with flags for expected skills that seldom load from their description.

**Architecture:** One stdlib module with four pure units (locate, extract, expect, report) and a thin CLI. Every unit takes its roots as parameters (`claude_dir`, `projects_root`, `skills_dir`), so tests run on invented trees under `tmp_path`; only the CLI defaults read `Path.home()`.

**Tech Stack:** Python 3.13 stdlib (`json`, `tomllib`, `argparse`, `subprocess` for `git`, `dataclasses`), pytest.

**Spec:** `specs/completed/skill-usage-scan.md`

## Outline

1. The scan finds work-repo sessions and counts each skill use once  (Tasks 1-3)
   Check: the tests show each kind of use counted once per tool call; agent-skills, scratch and test sessions left out; reads inside a plugin's same-named skill folder ignored; a broken line or an unknown shape stops the scan and names the file and line; and the cross-check stops on a session that the scan under-counts.
   Needs you: none

2. The expected map, the description-change dates and the flag rules  (Tasks 4-5)
   Check: the tests show that only main-session dispatches and reads, in sessions that listed the skill with its description, count toward a flag; that a skill never listed with a description goes to its own list; and that a typo in the map is refused.
   Needs you: none

3. The command writes the report outside the repo, and the docs name it  (Tasks 6-7)
   Check: a run over your real history writes a dated report under your home's state folder, the repo gains no report or map, and the build suite passes.
   Needs you: the copy patch that adds the command to both CLAUDE.md files; after the plan, read the first report and write the expected map

**Scope:** in: the spec's Design units 1 to 4, its CLI, its tests and the two CLAUDE.md entries · out: the expected map's content (the owner writes it after the first report), any skill text, a logging hook, an LLM judge, plugin skills

## Open for plan review

Numbers below come from a read-only survey of all transcripts on 2026-12-15 (aggregate counts only, nothing kept).

1. **Which repo a session belongs to when it moves.** Default: the first working directory the session records. All its events count there. 57 of 912 work sessions change repo or leave the projects folder partway. Other choice: each event takes its own record's directory. Tasks 1, 3.
2. **Which listing sets the state.** Default: the first listing marked initial. Listings not marked initial (484 exist) are ignored. The listing's name list decides listed or absent; its text decides described or name-only. Task 3.
3. **The cross-check's reach.** Default: the whole session (main and subagent files) and every kind of use. A miss stops the run, or goes to the footer under the lenient flag. It found no miss in 346 sessions. Other choice: footer only. Task 3.
4. **Plugin copies of skill names.** Default: a read under the plugin cache never counts, even when the folder carries a personal skill's name (21 such reads exist). Task 2.
5. **The description-change date.** Default: walk each skill file's history and compare the parsed description at each commit, because descriptions span several lines. Task 4.
6. **The time window.** Default: a session's start is its earliest timestamp, and the since flag keeps sessions that start on or after that date. Task 3.
7. **Stdlib only.** Default: no Polars. The counts are small dictionaries. All tasks.
8. **Command flags beyond the spec's three.** Default: projects root (from the spec), lenient, threshold (default zero) and a transcripts folder for tests. Task 6.
9. **Map typos.** Default: the map is refused when it has an unknown top-level key, a group without its two lists, or an expected skill that is not a personal skill. Task 4.
10. **Subagent share in the ranking.** Default: the share of a skill's sessions that had at least one subagent use. Task 5.
11. **Slash forms.** Default: both `/name` and a bare name count inside a command-name tag (75 bare tags exist, none for a personal skill yet). Task 2.
12. **Exit codes.** Default: 0 when the report is written, 1 on a scan error with the message on stderr, 2 on bad flags. Task 6.
13. **A slash start followed by reads.** Several skills tell the agent to read their references, so a slash start makes main-session reads. Default: in a session that slash-started a skill, that skill's dispatches and reads do not count toward its flag. Other choice: they count, and one such session hides the flag. Task 5.
14. **Read calls with no file path.** 17 real Read calls carry no usable path: the model's bad input, which the harness rejected. Default: they are counted, not fatal, and the footer shows the count. The scan stops only when they pass 1% of all Read calls, which points to a renamed field. Tasks 2, 3.

## Global Constraints

- Python: the dev interpreter of `build/versions.toml` (3.13). Stdlib only in `build/skill_usage.py`. Single quotes, f-strings, named constants. The module docstring opens with one line naming `build/skill_usage.py`.
- Portable: no `/Users/...` literal in code or tests; `Path.home()` only in CLI defaults. No OS-specific tool.
- Private data never enters the tree: no real repo name, user name, session id or transcript text in code, tests, fixtures, the plan's ticks or commit messages. Fixtures use the invented user `tester` and invented repos (`repo-one`, `repo-two`, `old-repo`, `new-repo`). The report and the map are never committed.
- An unknown transcript shape fails loudly (`ScanError` naming `<path>:<line>`), never counts zero, except under `--lenient`.
- Tests: `build/test_skill_usage.py`, bare `import skill_usage`, run in the existing `build` suite. Before Task 1 record what `uv run python build/run_suites.py build` reports; each task states its test delta.
- One test run command: `uv run python build/run_suites.py build -- -q test_skill_usage.py` (add `-k <name>` for one test).
- `bash build/run_commit_lints.sh` passes before each commit.

## Review Focus

1. A map that names a misspelled skill would expect a skill that never exists, so no flag ever fires. The load must refuse it by name. Task 4, `test_map_with_unknown_skill_is_refused`.
2. Sessions with no listing (`unknown`) must neither count in a flag's denominator nor raise a flag. Task 5, `test_unknown_state_sessions_neither_count_nor_flag`.
3. A worktree of agent-skills must stay excluded, like agent-skills itself. Task 1, `test_agent_skills_worktree_is_excluded`.
4. A run that finds no work session (wrong projects root, fresh machine) must say so in the report header, not read as "nothing flagged". Task 6, `test_report_with_no_sessions_says_so`.
5. A read of a plugin's same-named skill must not count as personal use. Task 2, `test_read_under_plugin_cache_is_not_counted`.

## Decisions

- **D1** (owner, plan review, 2026-12-15): approved the plan with every open item at its default, and the docs copy patch as cut ("Approve defaults"). Applied in: all tasks.

---

### Task 1: Locate sessions and map them to repos

**Files:**
- Create: `build/skill_usage.py`, `build/test_skill_usage.py`

**Interfaces:**
- Produces:
  - `class ScanError(Exception)`.
  - `ALWAYS_EXCLUDED = frozenset({'agent-skills'})`.
  - `@dataclass(frozen=True) SessionFile(path: Path, session_id: str, repo: str, in_subagent: bool)`.
  - `personal_skills(skills_dir: Path) -> frozenset[str]`: names of subfolders that hold a `SKILL.md`.
  - `encode_path(path: str) -> str`: `re.sub(r'[^A-Za-z0-9-]', '-', path)` (Claude Code's folder naming: `/home/tester/.cache` → `-home-tester--cache`).
  - `repo_for_cwd(cwd: str, projects_root: Path) -> str | None`: `None` outside `projects_root`; else the first path part under it, or the second under `archive/`.
  - `repo_for_folder(folder: str, projects_root: Path) -> str | None`: `None` unless `folder` starts with `encode_path(str(projects_root)) + '-'`. Strip that prefix, then cut at the first `--claude-worktrees-`. When the rest starts with `archive-`, match what follows against the encoded names of `archive/`'s child folders. Otherwise match the rest against the encoded names of `projects_root`'s child folders other than `archive`. Take the longest match that equals the rest or is followed by `-`, and return that folder's real name. With no match, the rest is the repo.
  - `find_sessions(claude_dir: Path, projects_root: Path, exclude: frozenset[str] = frozenset(), aliases: dict[str, str] | None = None) -> list[SessionFile]`: main files are `claude_dir/<folder>/<sid>.jsonl`; their repo is `repo_for_cwd` of the first record that has a `cwd`, else `repo_for_folder`. Subagent files are `claude_dir/<folder>/<sid>/subagents/*.jsonl` and take their main file's repo and `sid` (`repo_for_folder` when the main file is missing). Aliases map an old name to the new one before exclusion. Drop `None`, `ALWAYS_EXCLUDED` and `exclude`. Sorted by path.

- [x] **Step 1: Write the failing tests.** Add helpers in the test file that later tasks reuse: `write_jsonl(path, records)`, `make_tree(tmp_path) -> (claude_dir, projects_root)` with `projects_root = tmp_path/'home/tester/Projects'` holding folders `repo-one`, `repo-two`, `my-repo`, `archive/old-repo`.

```python
def test_repo_for_cwd(tmp_path):
    root = tmp_path / 'Projects'
    assert skill_usage.repo_for_cwd(str(root / 'repo-one/src'), root) == 'repo-one'
    assert skill_usage.repo_for_cwd(str(root / 'repo-one/.claude/worktrees/x'), root) == 'repo-one'
    assert skill_usage.repo_for_cwd(str(root / 'archive/old-repo'), root) == 'old-repo'
    assert skill_usage.repo_for_cwd(str(tmp_path / '.cache/scratch'), root) is None

def test_repo_for_folder_matches_hyphenated_dirs(tmp_path):   # my-repo exists; 'my' does not
    # '<enc root>-my-repo' -> 'my-repo'; '<enc root>-my-repo--claude-worktrees-a-b' -> 'my-repo'
    # '<enc root>-gone-repo' (no dir) -> 'gone-repo'; '<enc tmp>--cache-x' -> None
    # '<enc root>-archive-old-repo' -> 'old-repo' (never 'archive')

def test_find_sessions_uses_cwd_then_folder_and_parents_subagents(tmp_path): ...
    # main file with cwd in repo-one -> repo-one; main file with no cwd in folder of repo-two -> repo-two;
    # <sid>/subagents/agent-a.jsonl -> same sid and repo as its main file, in_subagent True

def test_find_sessions_excludes(tmp_path): ...
    # cwd under tmp/.cache, cwd = agent-skills, map exclude {'repo-two'} -> none returned

def test_agent_skills_worktree_is_excluded(tmp_path): ...
    # cwd = <root>/agent-skills/.claude/worktrees/x -> excluded

def test_aliases_merge_old_name(tmp_path): ...
    # cwd in old-repo with aliases {'old-repo': 'new-repo'} -> repo 'new-repo'

def test_personal_skills(tmp_path): ...   # a/SKILL.md, b/SKILL.md, c/ (no SKILL.md) -> {'a', 'b'}
```

- [x] **Step 2: Run** the test command. Expected: FAIL (`No module named 'skill_usage'`).
- [x] **Step 3: Implement** the Interfaces above in `build/skill_usage.py`.
  > Deviation: the `encode_path` example now reads `/home/tester/.cache`, so no `/Users/` literal stays in the module, tests or fixtures (final review).
- [x] **Step 4: Run** the test command. Expected: 7 passed. The full `build` suite is its baseline +7.
- [x] **Step 5: Commit** `feat(build): locate work-repo transcripts for the skill usage scan`.

### Task 2: Extract usage events

**Files:**
- Modify: `build/skill_usage.py`, `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `SessionFile`, `ScanError`.
- Produces:
  - `KINDS = ('dispatch', 'slash', 'read')`.
  - `@dataclass(frozen=True) Event(repo: str, session_id: str, timestamp: str, skill: str, kind: str, in_subagent: bool)`.
  - `extract_events(sf: SessionFile, skills: frozenset[str], skipped: list[str] | None = None, read_stats: collections.Counter | None = None) -> list[Event]`. `skipped is None` means strict: a problem raises `ScanError(f'{path}:{lineno}: <reason>')`. With a list, append that message and go on.
  - Rules:
    - `dispatch`: an `assistant` record's `message.content` block with `type == 'tool_use'` and `name == 'Skill'`. Its `input.skill` must be a string, else a problem.
    - `slash`: a `user` record's `message.content` (a string, or the `text` of its text blocks) holding `<command-name>/?NAME</command-name>`.
    - `read`: a `tool_use` named `Read`. When `read_stats` is given, every Read adds 1 to `read_stats['reads']`. One whose `input.file_path` is missing or not a string adds 1 to `read_stats['bad_reads']` and yields no event: it is not a problem line. A read counts when the path holds a `skills/NAME/` pair of parts and has no `.claude/plugins` pair of parts.
    - Keep only `NAME in skills`, so a namespaced name (`x:y`) drops.
    - De-duplicate tool uses on the block `id`, and slash events on the record `uuid`.
    - `in_subagent = sf.in_subagent or record.get('isSidechain') is True`. `timestamp` is the record's `timestamp` (a problem if missing on an event record).
    - Not a problem: other record types, attachment types or tool names. A problem: a line that is not JSON, or not a JSON object.

- [x] **Step 1: Write the failing tests.** Add record builders: `dispatch(tid, skill, ts)`, `read(tid, path, ts)`, `slash(uuid, text, ts)`, each returning a dict in Claude Code's shape (`type`, `uuid`, `sessionId`, `timestamp`, `cwd`, `message.content`).

```python
SKILLS = frozenset({'writing-plans', 'brainstorming'})

def test_each_kind_is_extracted(tmp_path):
    # one dispatch('t1', 'writing-plans'), one slash with '<command-name>/brainstorming</command-name>',
    # one read of '<home>/.claude/skills/brainstorming/references/x.md'
    assert sorted((e.kind, e.skill) for e in evs) == [('dispatch', 'writing-plans'), ('read', 'brainstorming'), ('slash', 'brainstorming')]

def test_install_and_checkout_paths_all_count(tmp_path):
    # .agents/skills/NAME/SKILL.md, .gemini/config/skills/NAME/SKILL.md, Projects/x/.claude/worktrees/w/skills/NAME/SKILL.md -> 3 reads

def test_read_under_plugin_cache_is_not_counted(tmp_path):
    # '<home>/.claude/plugins/cache/mp/superpowers/6.0.3/skills/brainstorming/SKILL.md' -> []

def test_same_tool_use_on_two_lines_counts_once(tmp_path): ...   # dispatch t1 written twice -> 1 event

def test_dropped_names(tmp_path): ...
    # Skill input 'plugin:brainstorming', Skill input 'not-a-skill', slash '/clear', slash '/deferred' -> []

def test_bare_command_name_counts(tmp_path): ...   # '<command-name>brainstorming</command-name>' -> 1 slash

def test_sidechain_flag_marks_subagent(tmp_path): ...   # record isSidechain True in a main file -> in_subagent True

def test_unknown_record_and_attachment_types_are_ignored(tmp_path): ...   # {'type': 'zzz-new'}, attachment type 'zzz' -> []

@pytest.mark.parametrize('line, reason', [
    ('{not json', 'invalid JSON'),
    ('[1, 2]', 'not a JSON object'),
    (json.dumps(dispatch_without_skill_input), 'Skill tool_use without input.skill'),
])
def test_unknown_shape_raises_with_file_and_line(tmp_path, line, reason):
    # line 2 of the file -> ScanError whose message contains f'{path}:2' and reason

def test_read_without_file_path_is_tallied_not_raised(tmp_path):
    # Read input {} and Read input {'file_path': 3} plus one good read; stats = Counter()
    assert len(evs) == 1 and stats == Counter(reads=3, bad_reads=2)

def test_lenient_skips_and_records(tmp_path):
    # same bad line with skipped=[] -> no raise, len(skipped) == 1, good lines still extracted
```

- [x] **Step 2: Run** the test command. Expected: FAIL (`AttributeError: ... 'extract_events'`).
- [x] **Step 3: Implement** `Event` and `extract_events` per the Interfaces.
- [x] **Step 4: Run** the test command. Expected: all pass; delta +13 over Task 1.
- [x] **Step 5: Commit** `feat(build): extract skill usage events from transcripts`.

### Task 3: Listing state, the cross-check and the scan

**Files:**
- Create: `build/fixtures/skill_usage/session.jsonl`
- Modify: `build/skill_usage.py`, `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `find_sessions`, `extract_events`, `Event`, `SessionFile`.
- Produces:
  - `STATES = ('described', 'name-only', 'absent', 'unknown')`.
  - `listing_state(path: Path, skills: frozenset[str]) -> dict[str, str] | None`. Take the first attachment with `type == 'skill_listing'` and `isInitial is True`. Return `None` when there is none, which means `unknown`. A skill missing from `names` is `absent`. For a skill in `names`, look in `content` at the lines that start with `'- '`. The entry is the rest of the line. When it holds `': '`, the name is the part before the first `': '`, and the state is `described`. Otherwise the name is the whole entry, and the state is `name-only`. A listing without a `names` list, or without a `content` string, raises `ScanError`.
  - `invoked_skills(path: Path, skills: frozenset[str]) -> frozenset[str]`: the union of `skills[].name` over all `invoked_skills` attachments, kept to personal names.
  - `@dataclass(frozen=True) Session(session_id: str, repo: str, start: str, listing: dict[str, str] | None)`. `start` is the earliest record `timestamp` in the main file.
  - `@dataclass ScanResult(sessions: dict[str, Session], events: list[Event], skipped: list[str], canary: list[str], read_stats: dict[str, int])`.
  - `BAD_READ_SHARE = 0.01`.
  - `scan(claude_dir: Path, projects_root: Path, skills: frozenset[str], exclude: frozenset[str] = frozenset(), aliases: dict[str, str] | None = None, since: str | None = None, lenient: bool = False) -> ScanResult`.
    - A session is a main file. Its subagent files add events only.
    - Drop a session whose `start[:10] < since`.
    - One `Counter` collects `read_stats` over all files. When `bad_reads > BAD_READ_SHARE * reads`, strict raises `ScanError(f'{bad} of {reads} Read calls have no file_path')`; lenient appends that message to `skipped`.
    - Cross-check, per session: when `invoked_skills` over all its files names a skill with no event of any kind in that session, strict raises `ScanError(f'{main_path}: invoked_skills names {skill} but the scan found no use')`. Lenient appends that message to `canary`.

- [x] **Step 1: Write the fixture.** `session.jsonl` copies a real transcript's record shapes with invented content. It is one main session in `repo-one`, with `cwd` given as the literal `{ROOT}/repo-one`, which the test replaces with the projects root. It holds:
  - a `skill_listing` attachment with `isInitial: true`, `names: ['brainstorming', 'writing-plans', 'clean-code', 'superpowers:brainstorming']` and a `content` string: a described `brainstorming` entry whose description wraps onto a second line with no `- `, a name-only `- writing-plans`, a described `- clean-code: …` and a described `- superpowers:brainstorming: …`;
  - a second `skill_listing` with `isInitial: false` that marks `writing-plans` described;
  - one `Skill` dispatch of `brainstorming` and one `Read` of `brainstorming/references/x.md`;
  - an `invoked_skills` attachment naming `brainstorming` and `superpowers:systematic-debugging`;
  - extra keys real records carry (`parentUuid`, `version`, `gitBranch`, `entrypoint`, `requestId`) and two attachment types the scan ignores (`hook_success`, `date`).

```python
def test_fixture_listing_states(tmp_path):
    assert skill_usage.listing_state(fixture_path, frozenset({'brainstorming', 'writing-plans', 'clean-code', 'tune-hyperparameters'})) == {
        'brainstorming': 'described', 'writing-plans': 'name-only', 'clean-code': 'described', 'tune-hyperparameters': 'absent'}

def test_no_listing_is_unknown(tmp_path): ...   # -> None

def test_listing_without_names_raises(tmp_path): ...   # ScanError

def test_scan_fixture_end_to_end(tmp_path):
    # copy fixture into claude_dir/<encoded repo-one folder>/s1.jsonl with {ROOT} replaced
    r = skill_usage.scan(claude_dir, projects_root, SKILLS3)
    assert list(r.sessions) == ['s1'] and r.sessions['s1'].repo == 'repo-one'
    assert sorted(e.kind for e in r.events) == ['dispatch', 'read'] and r.canary == []

def test_canary_stops_on_undercount(tmp_path):
    # session whose invoked_skills names writing-plans with no event -> ScanError naming writing-plans

def test_canary_counts_subagent_events(tmp_path): ...   # the dispatch sits in the subagent file -> no error

def test_canary_lenient_goes_to_footer_list(tmp_path): ...   # lenient=True -> len(r.canary) == 1

def test_many_bad_reads_stop_the_scan(tmp_path): ...   # 2 bad of 10 reads -> ScanError containing '2 of 10 Read calls'; 0 of 10 -> no error

def test_since_drops_earlier_sessions(tmp_path): ...   # starts 2026-01-01 and 2026-06-01, since '2026-03-01' -> one left
```

- [x] **Step 2: Run** the test command. Expected: FAIL on the new tests.
- [x] **Step 3: Implement** `listing_state`, `invoked_skills`, `Session`, `ScanResult`, `scan`.
  > Deviation: `listing_state` raises `ScanError` for a listed skill with no `- ` entry instead of reading it as name-only (ruling, Task 3 review); tests exceed the +9 delta.
- [x] **Step 4: Run** the test command. Expected: all pass; delta +9 over Task 2.
- [x] **Step 5: Commit** `feat(build): read listing state and cross-check the skill usage scan`.

### Task 4: The expected map and description-change dates

**Files:**
- Modify: `build/skill_usage.py`, `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `ScanError`.
- Produces:
  - `@dataclass(frozen=True) Expectations(exclude: frozenset[str], aliases: dict[str, str], expected: dict[str, frozenset[str]])` (repo → expected skills, unioned over groups).
  - `load_expectations(path: Path, skills: frozenset[str]) -> Expectations | None`: `None` when the file is missing. Top-level keys allowed: `exclude`, `aliases`, `groups`. Each `groups.<name>` needs `repos` and `expect` lists. Any other key, a missing list, or an `expect` name not in `skills` raises `ScanError` that names the key, group or skill.
  - `read_description(text: str) -> str | None`: the `description` value of the `---` frontmatter, plain or folded (`>` / `|` with indented continuation lines), whitespace-normalised to single spaces.
  - `description_changes(repo_root: Path, skills: frozenset[str]) -> dict[str, str]`: per skill, the `%cs` date of the newest commit whose `read_description` differs from the one in the commit before it on `git log --follow --format='%H %cs' --name-only -- skills/<name>/SKILL.md` (path per commit from `--name-only`; file contents from `git show <sha>:<path>`). The oldest commit counts as a change. A skill with no history is omitted.

- [x] **Step 1: Write the failing tests.**

```python
def test_map_groups_union(tmp_path):
    # exclude=['repo-x'], aliases={'old-repo'='new-repo'}, group alpha: repos [repo-one, repo-two] expect [brainstorming];
    # group beta: repos [repo-one] expect [writing-plans]
    assert e.expected['repo-one'] == {'brainstorming', 'writing-plans'} and e.expected['repo-two'] == {'brainstorming'}

def test_missing_map_is_none(tmp_path): assert skill_usage.load_expectations(tmp_path / 'none.toml', SKILLS) is None

@pytest.mark.parametrize('toml_text, fragment', [
    ("colour = 1\n", 'colour'),
    ("[groups.alpha]\nrepos = ['r']\n", 'alpha'),
])
def test_bad_map_is_refused(tmp_path, toml_text, fragment): ...

def test_map_with_unknown_skill_is_refused(tmp_path):
    # expect = ['brainstormin'] -> ScanError containing 'brainstormin'

def test_read_description_plain_and_folded():
    assert skill_usage.read_description('---\nname: a\ndescription: Use when x.\n---\n') == 'Use when x.'
    assert skill_usage.read_description('---\nname: a\ndescription: >\n  Use when\n  x happens.\n---\nbody') == 'Use when x happens.'

def test_description_changes_ignores_body_edits(tmp_path):
    # temp git repo: commit 1 (2026-01-02) desc A; commit 2 (2026-02-03) body edit; commit 3 (2026-03-04) folded desc B
    # GIT_COMMITTER_DATE set per commit
    assert skill_usage.description_changes(repo, frozenset({'a'})) == {'a': '2026-03-04'}
```

- [x] **Step 2: Run** the test command. Expected: FAIL on the new tests.
- [x] **Step 3: Implement** the Interfaces.
- [x] **Step 4: Run** the test command. Expected: all pass; delta +7 over Task 3.
- [x] **Step 5: Commit** `feat(build): load the expected map and description-change dates`.

### Task 5: Flags, ranking and matrix

**Files:**
- Modify: `build/skill_usage.py`, `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `ScanResult`, `Session`, `Event`, `Expectations`.
- Produces:
  - `@dataclass(frozen=True) FlagRow(repo: str, skill: str, counted: int, described: int, last_counted: str | None, counted_since_change: int, described_since_change: int)`.
  - `@dataclass(frozen=True) NeverListed(repo: str, skill: str, common_state: str)` (`'no sessions'` when the repo has none).
  - `@dataclass(frozen=True) RankRow(skill: str, sessions: int, dispatch: int, slash: int, read: int, subagent_share: float, last_use: str, last_change: str | None)`.
  - `flag_rows(result: ScanResult, expectations: Expectations, changes: dict[str, str], threshold: int = 0) -> tuple[list[FlagRow], list[NeverListed]]`.
    - A **counted session** for (repo, skill) has state `described`, at least one `dispatch` or `read` event for the skill with `in_subagent` False, and no `slash` event for the skill.
    - `described` counts the repo's sessions in state `described`.
    - The `*_since_change` counts keep sessions with `start[:10] >= changes[skill]`; with no date they equal the totals.
    - A row is emitted when `described > 0 and counted <= threshold`. An expected skill with `described == 0` goes to `NeverListed`, with the most common state of the repo's sessions (`unknown` included).
    - Both lists are sorted by (repo, skill).
  - `ranking_rows(result: ScanResult, changes: dict[str, str]) -> list[RankRow]`: skills with at least one session. Each count is a number of sessions. Sorted by `-sessions`, then name. `last_use` is the date part of the newest event.
  - `usage_matrix(result: ScanResult) -> dict[str, dict[str, int]]`: repo → skill → sessions with any event.

- [x] **Step 1: Write the failing tests.** Build a `ScanResult` by hand (helper `make_result(sessions, events)`).

```python
def test_flag_counts_only_main_dispatch_and_read_in_described_sessions():
    # repo-one, skill brainstorming expected; sessions: s1 described + main dispatch; s2 described + slash only;
    # s3 described + subagent dispatch only; s4 name-only + main dispatch
    rows, never = skill_usage.flag_rows(res, exp, {}, threshold=1)
    assert rows == [FlagRow('repo-one', 'brainstorming', 1, 3, '2026-05-01T…', 1, 3)] and never == []

def test_slash_start_then_read_is_not_counted():
    # s1 described, slash brainstorming + main read of brainstorming -> counted 0, described 1

def test_threshold_zero_flags_only_zero(): ...   # same data, threshold 0 -> rows == []

def test_since_change_counts():   # threshold=1; change date 2026-04-01; s1 starts 2026-03-01 counted, s2 starts 2026-05-01 described only
    assert (row.counted, row.described, row.counted_since_change, row.described_since_change) == (1, 2, 0, 1)

def test_never_described_goes_to_its_own_list(): ...   # all sessions name-only -> NeverListed('repo-one', 'brainstorming', 'name-only')

def test_unknown_state_sessions_neither_count_nor_flag():
    # s1 unknown with main dispatch, s2 unknown without -> rows == [], never == [NeverListed(..., 'unknown')]

def test_ranking_unit_is_sessions():
    # skill a: one session with 20 reads; skill b: 3 sessions with one slash each, one of them in a subagent
    assert [(r.skill, r.sessions) for r in rows] == [('b', 3), ('a', 1)]
    assert rows[0].slash == 3 and rows[0].subagent_share == pytest.approx(1 / 3)

def test_matrix(): ...   # {'repo-one': {'a': 1}, 'repo-two': {'b': 2}}
```

- [x] **Step 2: Run** the test command. Expected: FAIL on the new tests.
- [x] **Step 3: Implement** the Interfaces.
- [x] **Step 4: Run** the test command. Expected: all pass; delta +8 over Task 4.
- [x] **Step 5: Commit** `feat(build): compute skill usage flags, ranking and matrix`.

### Task 6: Report and command line

**Files:**
- Modify: `build/skill_usage.py`, `build/test_skill_usage.py`

**Interfaces:**
- Consumes: everything above.
- Produces:
  - `render_report(result: ScanResult, expectations: Expectations | None, changes: dict[str, str], skills: frozenset[str], *, map_path: Path, projects_root: Path, since: str | None, threshold: int, today: str) -> str`. Markdown, in this order:
    - The header states the window (`all history` or `since <date>`, through `today`), the repo and session counts, and the map path read. With no map, it says `no map found at <path>; counts only`. It gives the number of sessions with no `skill_listing`. When there are zero sessions, it says `no work-repo sessions found under <projects root>`.
    - `## Flags`, then `### Expected but never listed with a description here`. With no map, this section says the map is needed.
    - `## Effort ranking` and `## Matrix`.
    - `## Footer`: the zero-use skills, the line `Zero use is not a signal to remove a skill.`, the count of Read calls with no file path, then the skipped lines and the cross-check misses, each when present.
    - The table layout is the builder's choice.
  - `main(argv: list[str] | None = None) -> int`. The flags:
    - `--since YYYY-MM-DD` (validated by `date.fromisoformat`; bad input is an argparse error).
    - `--map` (default `~/.config/agent-skills/skill-usage.toml`) and `--out` (default `~/.local/state/agent-skills/skill-usage/<today>.md`, parents created).
    - `--projects-root` (default `~/Projects`) and `--claude-dir` (default `~/.claude/projects`).
    - `--lenient` and `--threshold N` (default 0).
    - With `repo_root = Path(__file__).resolve().parent.parent`, it takes `skills = personal_skills(repo_root / 'skills')`, loads the map, scans with the map's `exclude` and `aliases`, and reads `description_changes(repo_root, skills)`. It writes the report and prints its path.
    - It returns 0. On a `ScanError` it prints the message to stderr and returns 1.
  - `if __name__ == '__main__': sys.exit(main())`.

- [x] **Step 1: Write the failing tests.**

```python
def test_main_writes_report_outside_repo(tmp_path):   # make_tree + one session; --claude-dir, --projects-root, --map, --out under tmp_path
    assert skill_usage.main([...]) == 0
    text = out.read_text()
    for heading in ('## Flags', '## Effort ranking', '## Matrix', '## Footer'): assert heading in text
    assert 'Zero use is not a signal to remove a skill.' in text

def test_missing_map_reports_counts_only(tmp_path): ...   # 'no map found at' in text, exit 0

def test_report_with_no_sessions_says_so(tmp_path): ...   # empty claude_dir -> 'no work-repo sessions found under' in text

def test_scan_error_exits_1(tmp_path, capsys): ...   # bad JSON line -> 1, stderr names '<path>:<line>'

def test_lenient_footer_lists_skipped(tmp_path): ...   # --lenient -> 0, footer holds the skipped line's '<path>:<line>'

def test_bad_since_is_usage_error(tmp_path): ...   # --since 2026-13-01 -> SystemExit code 2
```

- [x] **Step 2: Run** the test command. Expected: FAIL on the new tests.
- [x] **Step 3: Implement** `render_report` and `main`.
  > Deviation: a missing `--claude-dir` means zero sessions, and the footer gives a zero-use count only, with no skill names, per the spec's "counts only" (Task 6 review).
- [x] **Step 4: Run** the test command. Expected: all pass; delta +6 over Task 5. Then `uv run python build/skill_usage.py --help` exits 0 and lists every flag.
- [x] **Step 5: Commit** `feat(build): write the skill usage report from the command line`.

### Task 7: Docs, lints and the first real run

**Files:**
- Modify: `CLAUDE.md`, `build/CLAUDE.md` (by `specs/plans/130-copy-docs.patch` only)

- [x] **Step 1: Apply the patch.** `git apply --check specs/plans/130-copy-docs.patch && git apply specs/plans/130-copy-docs.patch`. If the check fails, stop: re-cut the patch against the current tree and get the owner's approval before going on.
  > Deviation: the patch took `build/CLAUDE.md` to 209 lines, past the 200-line `claude-md-size` lint. The owner chose a shorter one-paragraph entry, and four wrapped lines were joined without changing a word, giving 199 lines.
- [x] **Step 2: Lints.** `uv run --with pyyaml python build/check_conformance.py`, then `bash build/run_commit_lints.sh`. Expected: both pass.
- [x] **Step 3: Full suite.** `uv run python build/run_suites.py build`. Expected: baseline +50, no failure.
- [x] **Step 4: Real run.** From the repo root: `uv run python build/skill_usage.py`. Expected: exit 0, and it prints a path under `~/.local/state/agent-skills/skill-usage/`. The header shows roughly 880 or more work-repo sessions and says no map was found. A `ScanError` or a cross-check miss on real data is a stop: report the message to the owner, without the transcript text. Do not loosen a rule to pass. `git status --short` must show no report and no map in the repo.
  > Deviation: the first real run stopped on one 0-byte transcript. The owner chose to skip empty files and count them in the header; Task 8 (45822ee) did it, and the second run exited 0. Task 9 (5edc5a6) fixed two final-review findings: a `/Users/` literal in the tests and a false "no sessions" header line when `--since` empties the window.
- [x] **Step 5: Commit** `docs: name the skill usage scan in CLAUDE.md and build/CLAUDE.md`.
