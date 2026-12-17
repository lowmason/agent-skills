# Skill Usage Subagent Flags Implementation Plan

**Status: COMPLETE (2026-12-16)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The skill usage scan counts a subagent's load toward a flag when the controller's dispatch prompt did not name the skill, and it reads workflow agent files as subagents.

**Architecture:** Three changes to one stdlib module. `find_sessions` also finds workflow agent files. `extract_events` stamps each event with a prompt state read from the subagent file's first user message. `flag_rows` applies the new counting rule and reports two extra columns, and the footer gains three counts.

**Tech Stack:** Python 3.13 stdlib, pytest.

**Spec:** `specs/skill-usage-subagent-flags.md`

## Outline

1. The scan finds workflow agent files and knows which subagent prompts name a skill  (Tasks 1-2)
   Check: the tests show a workflow agent file read as a subagent and its journal skipped; a prompt that names a skill marked named, one that does not marked unnamed; a longer name, a case difference and a metadata first record handled; and an unreadable prompt refused with its file and line.
   Needs you: none

2. The flag counts subagent loads the description drove, and the report shows the rest  (Tasks 3-4)
   Check: the tests show that an unprompted subagent load clears a flag, a prompt-named one does not, an unreadable one does neither, and a slash start still skips the session. The flag table shows two new columns and the footer three new counts.
   Needs you: none

3. Your real history shows the change  (Task 5)
   Check: a run over your real history exits 0, writes outside the repo and leaves the repo clean. The repos whose subagents load a skill unprompted lose that flag. The build suite passes. The retired scan spec gains one pointer line.
   Needs you: after the plan, read the new report.

**Scope:** in: the locate, extract, flag and report units of the scan, with their tests · out: the expected map, the ranking and matrix rules, any skill text, any subagent prompt template, and a per-skill relevant-work signal

## Open for plan review

1. **When the prompt is read.** Default: only for a subagent file that holds at least one skill event, because 11,000 subagent files exist and most hold none. Other choice: every subagent file, which can stop a run on an empty or odd file that no skill touches. Task 2.
2. **Which message is the prompt.** Default: the first user record that is not marked as metadata, and its text must be non-empty. If that record has no text, the prompt is unreadable. The scan does not look at later records. Task 2.
3. **The footer's three counts.** Default: always printed, as counts only: subagent files with no readable prompt, subagent events inside main files, and subagent files with no `skill_listing`. The third counts only files that hold at least one skill event, and it tests only that a listing attachment exists. Task 4.
4. **Where the new columns sit.** Default: after `counted sessions`, named `subagent-driven sessions` and `prompt-named sessions`. They are totals over the window, with no since-change versions. Task 3.
5. **Subagent-driven.** Default: a counted session where every counting event was in a subagent. A session with a main load and an unprompted subagent load counts once and is not subagent-driven. Task 3.
6. **Workflow file shape.** Default: only `agent-*.jsonl` files exactly one folder below `subagents/workflows/`. Any other name there, the journals included, is ignored. Task 1.
7. **Lenient runs.** Default: under the lenient flag an unreadable prompt marks the file's events unreadable, adds a line to the skipped list, and counts in the footer. Task 2.

## Global Constraints

- Python: the dev interpreter of `build/versions.toml` (3.13). Stdlib only in `build/skill_usage.py`. Single quotes, f-strings, named constants.
- Portable: no `/Users/...` literal in code or tests. No OS-specific tool.
- Private data never enters the tree: no real repo name, user name, session id or transcript text in code, tests, fixtures, the plan's ticks or commit messages. Fixtures use the invented user `tester` and invented repos (`repo-one`, `repo-two`) and invented skill names. The report and the map are never committed.
- An unknown transcript shape fails loudly (`ScanError` naming `<path>:<line>`), never counts zero, except under `--lenient`.
- A load that the scan cannot trace to a readable prompt never counts toward a flag, and a prompt-named load never counts.
- Tests: `build/test_skill_usage.py`, bare `import skill_usage`, run in the existing `build` suite. Before Task 1 record what `uv run python build/run_suites.py build` reports.
- One test run command: `uv run python build/run_suites.py build -- -q test_skill_usage.py` (add `-k <name>` for one test).
- `bash build/run_commit_lints.sh` passes before each commit.
- `build/CLAUDE.md` stays under 200 lines.

## Review Focus

1. A prompt that holds a skill's name only inside a longer name (such as the name followed by `-notes`) must not count as naming the skill, or a real unprompted load is hidden. Task 2, `test_prompt_boundary`.
2. A subagent file whose first record is metadata must still give its prompt from the next user record. Task 2, `test_prompt_skips_a_meta_record`.
3. A workflow run's journal must never be read as a transcript, because a strict run would stop on it. Task 1, `test_find_sessions_ignores_workflow_files_that_are_not_agents`.
4. A subagent load with an unreadable prompt must give no credit and must not show as prompt-named. Task 3, `test_unreadable_subagent_load_neither_counts_nor_is_prompt_named`.
5. A slash start still skips the session when a subagent load is unprompted. Task 3, `test_slash_session_skips_an_unnamed_subagent_load`.

## Decisions

None.

---

### Task 1: Find workflow agent files

**Files:**
- Modify: `build/skill_usage.py` (`find_sessions`)
- Test: `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `SessionFile(path, session_id, repo, in_subagent)` and `find_sessions(claude_dir, projects_root, exclude, aliases) -> list[SessionFile]`, unchanged.
- Produces: `find_sessions` also returns each `<folder>/<session>/subagents/workflows/<run>/agent-*.jsonl` as a `SessionFile` with `in_subagent=True`, the session id of the folder that holds `subagents`, and the repo of that session. Constants `WORKFLOWS_DIR = 'workflows'` and `AGENT_GLOB = 'agent-*.jsonl'`.

- [x] **Step 1: Write the failing tests.**
  - `test_find_sessions_reads_workflow_agent_files`: a tree with `folder-one/sid-1.jsonl` (a `cwd` under `repo-one`) and `folder-one/sid-1/subagents/workflows/wf-1/agent-a.jsonl`; assert `find_sessions` returns `('agent-a.jsonl', 'sid-1', 'repo-one', True)` beside the main file's entry.
  - `test_find_sessions_ignores_workflow_files_that_are_not_agents`: the same tree with `journal.jsonl` and `notes.jsonl` in `wf-1`, and an `agent-b.jsonl` two folders below `workflows`; assert none of the three is returned.
- [x] **Step 2: Run** the two tests with `-k workflow`. Expected: FAIL.
- [x] **Step 3: Implement** the extra glob in `find_sessions`: `folder.glob(f'*/{SUBAGENTS_DIR}/{WORKFLOWS_DIR}/*/{AGENT_GLOB}')`, where a match's session id is `path.parents[3].name`. Keep the existing direct glob unchanged.
- [x] **Step 4: Run** the test command. Expected: all pass.
- [x] **Step 5: Commit** `feat(build): read workflow agent files in the skill usage scan`.

### Task 2: Stamp each event with a prompt state

**Files:**
- Modify: `build/skill_usage.py` (`Event`, `extract_events`, `_record_events`, new `named_skills`, `names_skill`)
- Test: `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `SessionFile`, `Event`, `_read_records(path, skipped)`, `_user_text(record) -> str`.
- Produces:
  - `PROMPT_STATES = ('main', 'unnamed', 'named', 'unreadable')`, and `Event.prompt_state: str = 'main'` as a last field with that default, so existing constructors still work.
  - `names_skill(prompt: str, skill: str) -> bool`: true when the whole skill name appears in `prompt`, bounded on both sides by a character that is not a letter, digit, underscore or hyphen (`(?<![\w-])` and `(?![\w-])` around `re.escape(skill)`), ignoring case.
  - `named_skills(path: Path, skills: frozenset[str], skipped: list[str] | None = None) -> frozenset[str] | None`: the personal skills that the prompt of the subagent file at `path` names. The prompt is the first user record without `isMeta` true, and its text (`_user_text`) must be non-empty. With no such record or text it raises `ScanError` with `<path>:<line>: subagent file has no readable first user message` when `skipped` is `None` (the line is the record's line, or 1 when the file has no user record). Otherwise it appends that text to `skipped` and returns `None`.
  - `extract_events` sets `prompt_state` on every event: `'main'` for a main file's own record; `'unreadable'` for a record flagged `isSidechain` inside a main file; and, for a subagent file that holds at least one event, `'named'`, `'unnamed'` or `'unreadable'` from `named_skills`.

- [x] **Step 1: Write the failing tests** in `build/test_skill_usage.py`, using the existing `session_file`, `dispatch`, `record` and `write_jsonl` helpers. Add a helper `subagent_file(tmp_path, prompt_record, events) -> SessionFile` that writes a subagent file whose first record is `prompt_record`.
  - `test_main_session_events_have_the_main_prompt_state`.
  - `test_subagent_event_is_unnamed_when_the_prompt_does_not_name_the_skill`.
  - `test_subagent_event_is_named_when_the_prompt_names_the_skill`.
  - `test_prompt_naming_another_skill_leaves_this_one_unnamed`: the prompt names `writing-plans`, the event loads `brainstorming`; assert `'unnamed'`.
  - `test_prompt_boundary`, parametrized over `(prompt, named)`: `'use brainstorming first'` true, `'(brainstorming)'` true, `'Brainstorming.'` true, `'brainstorming-notes'` false, `'pre-brainstorming'` false, `'brainstorming2'` false, `'xbrainstorming'` false, `'brainstorming_x'` false. Assert the event's `prompt_state` from a file whose prompt is that text.
  - `test_prompt_skips_a_meta_record`: a first user record with `isMeta` true that names the skill, then a real prompt that does not; assert `'unnamed'`.
  - `test_prompt_reads_text_blocks`: the prompt as a list of text blocks.
  - `test_unreadable_prompt_raises_with_file_and_line`, parametrized over a first user record that holds only a tool-result block, and a file with no user record; assert `ScanError` matching the file name and `subagent file has no readable first user message`.
  - `test_unreadable_prompt_under_lenient_is_marked_and_recorded`: pass `skipped=[]`; assert `'unreadable'` events and one skipped line.
  - `test_file_with_no_events_needs_no_prompt`: a subagent file with an unreadable prompt and no skill event returns `[]` under strict mode.
  - `test_sidechain_record_in_a_main_file_is_unreadable`: a main-file record with `isSidechain` true.
  - `test_bad_line_before_the_prompt_is_listed_once_under_lenient`.
- [x] **Step 2: Run** the new tests with `-k "prompt or sidechain_record"`. Expected: FAIL (`prompt_state` missing).
- [x] **Step 3: Implement** `Event.prompt_state`, `names_skill`, `named_skills` and the stamping. `_record_events` sets `'unreadable'` for an `isSidechain` record in a main file and `'main'` otherwise. `extract_events` then replaces the state of each event of a subagent file once, through `dataclasses.replace`, calling `named_skills` only when the file has events. In lenient mode pass `named_skills` a throwaway list, so a bad line is listed once, by the existing pass.
  > Deviation: in lenient mode `extract_events` passes `named_skills` a temporary list and copies only the unreadable-prompt line to the real `skipped` list, so a lenient run still names the file whose prompt it could not read; a bad line before the prompt is still listed once. Ledger ruling, Task 2.
- [x] **Step 4: Run** the test command. Expected: all pass.
- [x] **Step 5: Commit** `feat(build): mark subagent skill events by whether the prompt named the skill`.

### Task 3: The flag rule and its two columns

**Files:**
- Modify: `build/skill_usage.py` (`FlagRow`, `flag_rows`, `_flag_section`)
- Test: `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `Event.prompt_state` and `Event.in_subagent` from Task 2; `flag_rows(result, expectations, changes, threshold) -> tuple[list[FlagRow], list[NeverListed]]`.
- Produces:
  - `FlagRow` gains `subagent_driven: int = 0` and `prompt_named: int = 0` as last fields.
  - An event counts toward a flag when its kind is `dispatch` or `read` and either `in_subagent` is false or `prompt_state` is `'unnamed'`.
  - For each described session, with no `slash` event for the skill: it is counted when it has at least one counting event; it is `subagent_driven` when every counting event was in a subagent; it is `prompt_named` when it is not counted and holds at least one `dispatch` or `read` event with `prompt_state` `'named'`.
  - The flag table's header order is `repo, skill, counted sessions, subagent-driven sessions, prompt-named sessions, described sessions, last counted, counted since change, described since change`.

- [x] **Step 1: Write the failing tests.** Extend the `make_event` helper with a `prompt='main'` argument that sets `prompt_state`. Add:
  - `test_unnamed_subagent_load_counts_and_is_subagent_driven`.
  - `test_named_subagent_load_does_not_count_and_is_prompt_named`.
  - `test_unreadable_subagent_load_neither_counts_nor_is_prompt_named`.
  - `test_main_and_unnamed_subagent_load_counts_once_and_is_not_subagent_driven`.
  - `test_slash_session_skips_an_unnamed_subagent_load`.
  - `test_session_with_named_and_unnamed_loads_is_counted_and_not_prompt_named`.
  - `test_prompt_named_load_in_a_name_only_session_is_not_counted`.
  - `test_unnamed_subagent_session_counts_in_the_since_change_columns`.
  - `test_flag_table_shows_the_two_new_columns`: render a report and assert the header line and one row's cells in the order above.
  Update the existing tests that build `FlagRow` or read the flag table header so they match the new columns.
- [x] **Step 2: Run** the new tests with `-k "subagent_load or prompt_named or flag_table"`. Expected: FAIL.
- [x] **Step 3: Implement** the rule in `flag_rows` and the columns in `_flag_section`. A one-line helper `_counts_toward_flag(event) -> bool` holds the rule.
  > Deviation: a session is `prompt_named` only when every `dispatch` or `read` event of the skill is `'named'` (and there is at least one), not when it holds at least one named event, because spec lines 88 and 99 count only sessions whose only loads were prompt-named. Ledger ruling, Task 3.
- [x] **Step 4: Run** the test command. Expected: all pass.
- [x] **Step 5: Commit** `feat(build): count subagent loads that the dispatch prompt did not name`.

### Task 4: The footer counts

**Files:**
- Modify: `build/skill_usage.py` (`ScanResult`, `scan`, `_footer_section`)
- Test: `build/test_skill_usage.py`

**Interfaces:**
- Consumes: `Event.prompt_state` from Task 2; `_attachments(path, kind, skipped)`; `LISTING_ATTACHMENT`.
- Produces:
  - `ScanResult` gains `unreadable_prompt_files: int = 0`, `sidechain_main_events: int = 0` and `unlisted_subagent_files: int = 0`.
  - `scan` counts, for each subagent file that holds at least one event: one unreadable file when its events are `'unreadable'`, and one unlisted file when it carries no `skill_listing` attachment (existence only, with no shape check). It counts each event of a main file whose state is `'unreadable'` as a sidechain main event.
  - The footer prints three lines, always, after the read-calls line: `Subagent files with no readable prompt: N`, `Subagent events inside main files, with no prompt of their own: N` and `Subagent files with no skill_listing: N`.

- [x] **Step 1: Write the failing tests** on a tree built with `make_tree` and `place`:
  - `test_footer_counts_a_subagent_file_with_no_listing`: one subagent file with a skill event and no listing attachment, one with a listing; assert the third line reads `1`.
  - `test_footer_counts_a_file_without_events_as_nothing`: a subagent file with no event is in no count.
  - `test_footer_counts_sidechain_events_inside_a_main_file`.
  - `test_footer_counts_an_unreadable_prompt_file_under_lenient`.
  - `test_footer_counts_are_zero_when_nothing_applies`: all three lines print `0`.
- [x] **Step 2: Run** the new tests with `-k footer`. Expected: FAIL.
- [x] **Step 3: Implement** the counters in `scan` and the lines in `_footer_section`.
- [x] **Step 4: Run** the test command. Expected: all pass.
- [x] **Step 5: Commit** `feat(build): count weak subagent evidence in the skill usage footer`.

### Task 5: Close out and run on real history

**Files:**
- Modify: `specs/completed/skill-usage-scan.md` (one line)

**Interfaces:**
- Consumes: the scan from Tasks 1-4.
- Produces: nothing for later tasks.

- [x] **Step 1: Add the pointer.** Insert this line in `specs/completed/skill-usage-scan.md` directly after its `Status:` line, with a blank line before it: `Amended 2026-12-16 by specs/completed/skill-usage-subagent-flags.md: the flag rule now counts a subagent load that its dispatch prompt did not name.`
- [x] **Step 2: Doc check.** Run `grep -n "main-session\|main session" build/CLAUDE.md CLAUDE.md`. Expected: no line that states the old flag rule. If one appears, change only that sentence to match the spec.
- [x] **Step 3: Lints.** `uv run --with pyyaml python build/check_conformance.py`, then `bash build/run_commit_lints.sh`. Expected: both pass.
- [x] **Step 4: Full suite.** `uv run python build/run_suites.py build`. Expected: no failure. The two `cc_guide` signal tests may fail under load only; rerun them alone with `-k signal` and expect a pass.
- [x] **Step 5: Real run.** From the repo root: `uv run python build/skill_usage.py --out /tmp/skill-usage-check.md`. Expected: exit 0 and the printed path. A `ScanError` on real data is a stop: report its message without transcript text, and do not loosen a rule to pass. The report must show the new flag columns and the three new footer lines. Then run `git status --short`: it must show no report and no map in the repo. Delete the file in `/tmp`.
- [x] **Step 6: Commit** `docs(specs): point the scan spec at the subagent flag amendment`.
