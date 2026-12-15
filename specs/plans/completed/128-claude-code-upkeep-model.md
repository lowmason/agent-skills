# Claude Code upkeep model Implementation Plan

**Status: COMPLETE (2026-12-15)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Pin the Claude Code guide to a reference release that moves at most every 30 days, so that heavy upkeep runs only inside a move, and between moves only cheap reports and the guard probes run.

**Architecture:** Approach A of the spec: extend `build/cc_guide/` in place. `baseline.json` goes to format 4, which adds the reference release, a triage cursor, the sections pending for the move and the `ADVANCES` lines. A new `tiers.py` computes which guide sections are tracked. `check`, `notice`, `packets`, `settle`, `probes` and `baseline` re-point to those records. `/cc-guide` gains a `move` mode.

**Tech Stack:** Python (the dev Python in `build/versions.toml`), stdlib only, pytest through `build/run_suites.py`.

**Spec:** `specs/claude-code-upkeep-model.md`

**Approved:** by the owner at plan review (2026-12-14), as written, with the 14 open-item defaults and both copy patches.

## Outline

1. The guide states one reference release, and the sections that nothing depends on are labeled reference only  (Tasks 1-3)
   Check: the stamp line still reads "through 2.1.345 on 2026-12-10", and ten sections carry a "Reference only" line, `context.overview` among them.
   Needs you: none

2. The 30-day cap: a check reports a move due only after the cap, and routine drift no longer fails it  (Tasks 4)
   Check: the check prints a move line with the cap date 2027-01-09, and it exits 0 while only blocks, stale files or audits wait.
   Needs you: none

3. Weekly triage moves its own cursor and records touched sections as pending for the move, without a verify  (Tasks 5)
   Check: a triage settle prints one triaged command and no verify line, and no section's checked release moves.
   Needs you: none

4. The move: one command closes a move, even with held sections  (Tasks 6)
   Check: in the tests, a move with one held section sets the new reference release, and the stamp line says "1 section held below it".
   Needs you: none

5. Guard probes come due when a new Claude Code binary appears  (Tasks 7)
   Check: with a binary at a version that has no guard PASS row, the check names that version, its path and the two guard probes.
   Needs you: none

6. The verifier reports `ADVANCES` lines, and a replay of past releases measures its recall  (Tasks 8-9)
   Check: settle keeps a verified row, and the replay finds at least two of the three known releases.
   Needs you: the verifier and formats copy patch, and a ruling if the replay misses the bar

7. The notice, CI, the Codex and agy guides, and the docs say what each part now does  (Tasks 10-11)
   Check: the notice names the releases past the reference, the cap date, the waiting `ADVANCES` lines and any guard probes, and every suite and lint passes.
   Needs you: the skill, CLAUDE.md and README copy patch

**Scope:** in: the spec's sections 1 to 8, the migration of today's state, and the recall replay · out: the spec's Non-goals, the agy and Codex guide text (no edit beyond what spec section 7 names), the four other 2026-12-11 briefs in `.handoff/`

## Open for plan review

1. **One plan or several.** The brief flagged this. Default: one plan, sliced in the spec's order of work, because the parts share the state in `baseline.json` and the check report. Other choice: one plan for each part. Applies to the whole plan.
2. **When the check fails.** Default: exit 1 means a lint violation, a passed cap, or a guard probe's DIVERGES or ERROR row with no later PASS. Triage due and guard probes due on a new binary go to the notice only, so weekly CI does not fail on them. Other choice: a CI-only flag. Task 4.
3. **Docs blocks between moves.** Default: weekly triage carries releases only, and the changed docs blocks wait for the move's triage. A block whose candidate sections are all reference-only is left out of that triage and waits for its group's audit. Other choice: blocks ride in every weekly triage, as today. Tasks 4 and 5.
4. **Which sections a move advances.** Default: each tracked section that is not pending and not held moves to the target. "N sections held below it" counts only tracked sections whose checked release is below the reference release. Other choice: no automatic advance, which makes every unverified section read as held. Task 6.
5. **How the guard probes are marked.** Default: a guard flag on their two probe entries in `manifest.toml`, since the manifest is owner configuration. Other choice: a constant in the code. Task 4.
6. **Which binaries the check looks at.** Default: the first `claude` on PATH, and the Desktop bundle with the highest version folder. Only those two get a version call. No binary found means nothing is due, not an error: CI runs on Ubuntu, and launchd sessions have a bare PATH. Task 7.
7. **Move step 8.** Default: it runs at the end of the move mode, since nothing is committed and the diff review is the owner's gate. Other choice: wait for the owner's word. Task 11 (skill text) and Task 6.
8. **The Codex stamp in the notice.** Default: the notice drops the Codex part, and the check's printed report keeps its Codex line. The agy guide text stays as it is, and the check stops reading it. Other choice: keep the Codex part in the notice. Task 10.
9. **The reference-only label.** Default: one line under the section's anchor, "Reference only: last verified <date>, at <release>. Where the docs differ, the docs win.", as a block quote. The section's text hash skips that line, so a new date never needs a re-accept. Other choice: hash the label, and re-accept the section at each change. Task 3.
10. **The migration rule.** Default: the reference release is the lowest checked release (2.1.345, 2026-12-10 today), the cursor is the highest, and the pending sections are those below the highest. The task stops and asks if the reference release is not 2.1.345. Task 2.
11. **The `ADVANCES` row.** Default: a row of its own that starts with the word ADVANCES. Settle keeps it only when its source quote is found in its bullet and its artifact is a tracked file. Any other is listed as unverified and holds nothing. Task 8.
12. **The recall replay.** Default: releases 2.1.293, 2.1.304 and 2.1.345, each confirmed against the commit that changed a file here because of it. The bar is 2 of 3. Below it, the task stops for your ruling. The result goes to a findings document, and the run costs about $0.05 to $0.20. Task 9.
13. **The other seven probes.** Default: they run only through a new move option of the probe command. With no option, the probe command runs the guard probes that have no PASS row for that binary's version. Task 4.
14. **Verify without a triage.** Default: a verify with no section names takes the pending sections. A verify without a triage packet advances its sections to the head release, so a guard follow-up may run ahead of the reference release, as spec section 5 allows. Task 6.

## Global Constraints

- Run `check` always with `--worktree`: after Task 2, `main`'s `baseline.json` is format 3 and plain `check` exits 2 until this branch merges. A session-start notice in this worktree errors until then too.
- Run the suite as `uv run python build/run_suites.py cc_guide`, never pytest from the repo root.
- `build/cc_guide/manifest.toml` is owner configuration, edited by hand only where a task says so. `build/cc_guide/baseline.json` is written only by `cli.py baseline` subcommands, never by hand.
- No hook runs a probe. A probe runs only with `--claude <path>`.
- `/cc-guide` commits nothing. Plan tasks commit their own work.
- Edit no agy or Codex guide text (`specs/guides/antigravity-customization-guide.md`, `specs/guides/codex-customization-guide.md`): the owner's gate from the brief.
- Never hard-code the reference-only list: compute it with `tiers.py`.
- Python: single quotes, named constants, stdlib only in `build/cc_guide/`.
- Before each commit: `uv run --with pyyaml python build/check_conformance.py`, `uv run python build/cc_guide/cli.py lint`, and the suite. The pre-commit hook runs the commit lints.
- `cli.py` below stands for `uv run python build/cc_guide/cli.py`, run from the repo root.

## Review Focus

1. A baseline that moved before the migration: a guard follow-up left one section checked past the others. The upgrade must keep the reference release at the lowest checked release and leave that section out of pending. Test: `test_upgrade_keeps_the_reference_at_the_lowest_checked_release` (Task 2).
2. A TOUCHES row on a reference-only section: the section must not become pending, and the cursor must still move. Test: `test_a_reference_only_section_a_row_names_is_listed_not_pending` (Task 5).
3. An owner item in triage: the cursor must stop below the oldest release it names, as the advance does today. Test: `test_an_owner_item_stops_the_cursor_below_its_release` (Task 5).
4. A move with a held section: the cap must clear, so the next day's check reports no move due, and the stamp names the held section. Test: `test_a_move_with_a_held_section_clears_the_cap` (Task 6).
5. No `claude` binary anywhere, as on the CI runner: the check must exit 0 with no guard due and no error. Test: `test_no_binary_found_means_no_guard_due` (Task 7).

## Decisions

- **D1** (owner, brief, 2026-12-14): the tier rule also counts a section that an `[[exception]]` in `build/cc_guide/conformance.toml` names as tracked; `[kinds.*]` tables do not count. That makes `mechanisms.overview` tracked and leaves 10 reference-only sections: the nine that spec section 3 lists plus `context.overview`. Applied in: Task 1.

---

### Task 1: Compute the tiers

**Files:**
- Create: `build/cc_guide/tiers.py`
- Create: `build/cc_guide/test_tiers.py`
- Modify: `build/cc_guide/state.py` (add `CONFORMANCE = 'build/cc_guide/conformance.toml'` beside `MANIFEST`)

**Interfaces:**
- Consumes: `guide.read_citations`, `guide.sections`, `guide.Citation`, `state.citing_files`, `state.Source`, `state.Manifest`
- Produces:
  - `TIER_EXCLUDED = ('specs/', 'build/cc_guide/')`
  - `tracked(citations: list[Citation], conformance: dict, manifest: Manifest) -> set[str]`: the sections a citation outside `TIER_EXCLUDED`, a `[[check]]`, an `[[exception]]` (D1) or a `[[probe]]` names. `conformance` is the parsed TOML.
  - `reference_only(guide_text: str, tracked_ids: set[str]) -> list[str]`: the guide's section IDs not in `tracked_ids`, in guide order.
  - `read_reference_only(source: Source, manifest: Manifest, guide_text: str) -> list[str]`: reads the citing files and `CONFORMANCE` through `source`, then returns `reference_only(...)`.

- [x] **Step 1: Write the failing tests** in `build/cc_guide/test_tiers.py`. Build `Citation` values and a small conformance dict inline. Use `cc_fixtures.MANIFEST_TOML` and `cc_fixtures.guide_text()` (sections `alpha.overview`, `alpha.reference`, `beta.overview`, `beta.reference`).

```python
def test_a_section_cited_outside_specs_and_cc_guide_is_tracked():
    cits = [Citation('agents/x.md', 3, ('alpha.overview',), '2.1.900')]
    assert tracked(cits, {}, manifest()) == {'alpha.overview'}

def test_a_citation_under_specs_or_build_cc_guide_tracks_nothing():
    cits = [Citation('specs/a.md', 1, ('alpha.overview',), '2.1.900'),
            Citation('build/cc_guide/notice.sh', 2, ('beta.overview',), '2.1.900')]
    assert tracked(cits, {}, manifest()) == set()

def test_check_exception_and_probe_sections_are_tracked():
    reg = {'check': [{'sections': ['alpha.reference']}], 'exception': [{'sections': ['beta.overview']}]}
    m = manifest_with_probe(sections=['beta.reference'])
    assert tracked([], reg, m) == {'alpha.reference', 'beta.overview', 'beta.reference'}

def test_kinds_tables_track_nothing():
    reg = {'kinds': {'skill': {'sections': ['alpha.overview']}}}
    assert tracked([], reg, manifest()) == set()

def test_reference_only_lists_untracked_sections_in_guide_order():
    assert reference_only(guide_text(), {'alpha.reference'}) == ['alpha.overview', 'beta.overview', 'beta.reference']
```

`manifest()` and `manifest_with_probe()` are local helpers over `parse_manifest(MANIFEST_TOML)`, the second with one `[[probe]]` table appended.

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- test_tiers.py -q`
Expected: FAIL, `ModuleNotFoundError: No module named 'tiers'`

- [x] **Step 3: Implement `tiers.py`** with the three functions above. Parse `CONFORMANCE` with `tomllib`. Missing `check`, `exception` or `kinds` keys mean none.

- [x] **Step 4: Run them and see them pass**

Run: `uv run python build/run_suites.py cc_guide -- test_tiers.py -q`
Expected: 5 passed

- [x] **Step 5: Check the live list (D1)**

Run: `cd build/cc_guide && uv run python -c "from pathlib import Path; from state import Source, MANIFEST, parse_manifest; from tiers import read_reference_only; s=Source(Path('../..').resolve()); m=parse_manifest(s.require(MANIFEST)); print(read_reference_only(s, m, s.require(m.guide)))"`
Expected: exactly these 10, in guide order: `context.overview`, `rules.overview`, `hooks.overview`, `hooks.handlers`, `lean.overview`, `lean.measure`, `lean.caching`, `lean.mcp`, `lean.expensive-ops`, `reading.overview`. Any other list: stop and report it.

- [x] **Step 6: Commit**

```bash
git add build/cc_guide/tiers.py build/cc_guide/test_tiers.py build/cc_guide/state.py
git commit -m "feat(cc_guide): compute tracked and reference-only guide sections"
```

### Task 2: Baseline format 4 and the migration

**Files:**
- Modify: `build/cc_guide/state.py` (`FORMAT`, `parse_baseline`)
- Modify: `build/cc_guide/baseline.py` (`init`, new `upgrade`)
- Modify: `build/cc_guide/cli.py` (new `baseline upgrade` subcommand)
- Modify: `build/cc_guide/baseline.json` (only through `cli.py baseline upgrade`)
- Test: `build/cc_guide/test_state.py`, `build/cc_guide/test_baseline.py`, `build/cc_guide/test_cli.py`

**Interfaces:**
- Produces:
  - `state.FORMAT = 4`. `parse_baseline` takes exactly the keys `format, reference, triaged, pending, advances, sections, groups, llms, cited`. `reference` and `triaged` are `{release, date}` stamps. `pending` is a list of known section IDs. `advances` is a list of `{release, item, artifact, line}` dicts of strings.
  - `baseline.init(...)` writes `reference` and `triaged` at the init release and date, `pending: []` and `advances: []`.
  - `baseline.upgrade(raw: dict) -> dict`: from a format-3 dict to format 4, keys in the order above. `reference` = the lowest `checked` by `guide.checked_order`. `triaged` = the highest. `pending` = the sections whose `checked` release is below the highest, in section order. `advances = []`.
  - `cli.py baseline upgrade`: reads `baseline.json` as raw JSON, refuses any format but 3 (exit 2), writes format 4, and prints `reference <r> <d>; triaged <r> <d>; pending <n>`.

- [x] **Step 1: Write the failing tests**

```python
# test_baseline.py
def test_upgrade_keeps_the_reference_at_the_lowest_checked_release():
    raw = format3({'a.x': ('2.1.345', '2026-12-10'), 'a.y': ('2.1.346', '2026-12-12')})
    new = baseline.upgrade(raw)
    assert new['format'] == 4
    assert new['reference'] == {'release': '2.1.345', 'date': '2026-12-10'}
    assert new['triaged'] == {'release': '2.1.346', 'date': '2026-12-12'}
    assert new['pending'] == ['a.x'] and new['advances'] == []
    assert list(new)[:5] == ['format', 'reference', 'triaged', 'pending', 'advances']

# test_state.py
def test_a_format_3_baseline_names_the_upgrade():
    with pytest.raises(SetupError, match='format 3 is not 4'):
        parse_baseline(json.dumps({'format': 3}))

def test_pending_must_name_known_sections():
    with pytest.raises(SetupError, match='pending'):
        parse_baseline(dump_baseline(fixture_state_with(pending=['no.such'])))

# test_cli.py
def test_baseline_upgrade_refuses_a_format_4_file(tmp_path): ...  # exit 2, file unchanged
```

`format3` builds a format-3 dict with those `checked` stamps. Update the format-3 dicts written inline in existing tests to format 4.

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q -k "upgrade or format_3 or pending_must"`
Expected: FAIL

- [x] **Step 3: Implement** `parse_baseline`, `init`, `upgrade` and the subcommand as the Interfaces state. The format error message names `cli.py baseline upgrade` when the format is 3.

- [x] **Step 4: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 5: Migrate the real state.** Re-read it first: a probe run elsewhere may have moved it.

Run: `git fetch origin && git merge --no-edit origin/main && cli.py baseline upgrade`
Expected: `reference 2.1.345 2026-12-10; triaged ...; pending ...`. If the reference release is not 2.1.345, stop and report the printed line to the owner.

- [x] **Step 6: Check the repo**

Run: `cli.py lint && cli.py check --worktree; echo $?`
Expected: lint clean; check exits 0 or 1, never 2.

- [x] **Step 7: Commit**

```bash
git add build/cc_guide/state.py build/cc_guide/baseline.py build/cc_guide/cli.py build/cc_guide/baseline.json build/cc_guide/test_*.py
git commit -m "feat(cc_guide): baseline format 4 with the reference release and the triage cursor"
```

### Task 3: The stamp on the reference release, and reference-only labels

**Files:**
- Modify: `build/cc_guide/guide.py` (`text_hash`, `render_stamp`, new label helpers)
- Modify: `build/cc_guide/lint.py` (`stamp_problems`, `lint`)
- Modify: `build/cc_guide/baseline.py` (`stamp`)
- Modify: `build/cc_guide/cli.py` (`run_lint`, `run_check` callers, `baseline stamp`)
- Modify: `build/cc_guide/check.py` (the `lint(...)` call)
- Modify: `specs/guides/claude-code-customization-guide.md` (only through `cli.py baseline stamp`)
- Test: `build/cc_guide/test_guide.py`, `build/cc_guide/test_lint.py`, `build/cc_guide/test_baseline.py`

**Interfaces:**
- Consumes: `tiers.read_reference_only` (Task 1), format 4 state (Task 2)
- Produces:
  - `guide.LABEL_RE`, matching `> Reference only: last verified <YYYY-MM-DD>, at <release>. Where the docs differ, the docs win.`
  - `guide.reference_label(checked: dict) -> str`: that line for a section's `checked` stamp.
  - `guide.text_hash(section_text)` skips each line `LABEL_RE` matches, so today's hashes stay the same.
  - `guide.held_sections(state: dict, reference_only: list[str]) -> list[str]`: tracked sections whose `checked` release is below `state['reference']['release']`, in section order.
  - `guide.render_stamp(state: dict, held: list[str]) -> str`: `> Checked against the Claude Code docs and changelog through {reference.release} on {reference.date};` then ` {n} section(s) held below it;` when `held` is not empty, then ` oldest full re-verification {date}, at {release}.` from the oldest `audited`, as today.
  - `guide.with_labels(guide_text: str, labels: dict[str, str]) -> str`: puts each label on the line right after its section's anchor line, replaces an old label there, and removes labels from sections not in `labels`.
  - `lint.stamp_problems(guide_text, state, reference_only)` also reports `section <id>: its reference-only label does not match baseline.json; run cli.py baseline stamp`. `lint.lint(...)` gains a `reference_only: list[str]` parameter after `state`.
  - `baseline.stamp(guide_text, state, reference_only) -> str` writes the stamp region and the labels.

- [x] **Step 1: Write the failing tests**

```python
def test_the_stamp_states_the_reference_release_not_the_lowest_checked():
    s = state_with(reference=('2.1.345', '2026-12-10'), checked={'alpha.overview': '2.1.350'})
    assert render_stamp(s, []).startswith('> Checked against the Claude Code docs and changelog through 2.1.345 on 2026-12-10; oldest')

def test_the_stamp_names_held_sections():
    assert '; 1 section held below it; oldest full re-verification' in render_stamp(state(), ['alpha.overview'])

def test_a_label_line_leaves_the_text_hash_unchanged():
    body = '### H\nsome text\n'
    assert text_hash(body) == text_hash('### H\n' + reference_label({'release': '2.1.345', 'date': '2026-12-10'}) + '\nsome text\n')

def test_with_labels_adds_replaces_and_removes():
    ...  # one call adds a label under beta.overview's anchor, a second with a new date replaces it, a third with {} removes it

def test_lint_flags_a_missing_label_on_a_reference_only_section():
    v, _ = lint(guide_text(), manifest, state, ['beta.overview'], None, {})
    assert any('beta.overview: its reference-only label' in x for x in v)
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_guide.py test_lint.py`
Expected: FAIL

- [x] **Step 3: Implement** the Interfaces above, and pass `read_reference_only(...)` at each caller of `lint`, `render_stamp` and `baseline.stamp`.

- [x] **Step 4: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 5: Stamp the guide**

Run: `cli.py baseline stamp && cli.py lint && git diff --stat specs/guides/`
Expected: lint clean. The stamp line is unchanged, since no section is held. Ten label lines are added, one under each section that Task 1's Step 5 listed.

- [x] **Step 6: Commit**

```bash
git add build/cc_guide specs/guides/claude-code-customization-guide.md
git commit -m "feat(cc_guide): stamp the reference release and label reference-only sections"
```

### Task 4: The cap, the move-due rule and the new exit code

**Files:**
- Modify: `build/cc_guide/manifest.toml` (`[cadence]`: keep `changelog_days = 7`, add `move_days = 30`, remove `probe_days` and `audit_days`. Add `guard = true` to the `guard-liveness` and `worktree-isolation` probes. Update the cadence comment)
- Modify: `build/cc_guide/state.py` (`CADENCE_KEYS = ('changelog_days', 'move_days')`, `Manifest.guards`, `_probes`)
- Modify: `build/cc_guide/check.py` (`due_move`, `next_audit`, `guards_due`, `unsettled`, `check`, `summary`; remove `due_probes` and `due_audit`)
- Modify: `build/cc_guide/probes.py` (`run`: the default choice and `move`)
- Modify: `build/cc_guide/cli.py` (`probes --move`, in the `--only`/`--force` group)
- Modify: `build/cc_guide/cc_fixtures.py` (`MANIFEST_TOML` cadence and one guard probe)
- Test: `build/cc_guide/test_check.py`, `build/cc_guide/test_state.py`, `build/cc_guide/test_probes.py`, `build/cc_guide/test_cli.py`

**Interfaces:**
- Produces:
  - `Manifest.guards: tuple[str, ...] = ()`, the last field: the probe IDs whose entry sets `guard = true`. A non-boolean `guard` is a manifest problem.
  - `due_move(state: dict, releases: list[Release], days: int, today: date) -> dict`: `{'reference', 'ahead', 'due_from', 'due'}`. `ahead` counts the releases newer than the reference release. `due_from` = the reference date plus `days`. `due` = `today >= due_from and ahead > 0`.
  - `next_audit(manifest: Manifest, state: dict) -> str`: the group with the oldest `audited` date, ties in manifest order.
  - `guards_due(manifest: Manifest, rows: list[ProbeRow], version: str) -> list[str]`: the guard probes with no PASS row at that version.
  - `unsettled(manifest: Manifest, rows: list[ProbeRow], ids) -> list[dict]`: `{'probe', 'why'}` for each probe in `ids` whose last DIVERGES or ERROR has no later PASS, as today's loop words it.
  - Report: `due = {'lint': n, 'move': due_move(...), 'unsettled_guards': unsettled(guards)}`. `report['at_move'] = {'blocks': n, 'audit': next_audit(...), 'probes': unsettled(non-guards)}`. `report['stale']` stays. Exit: 2 on errors; 1 when lint > 0, `move['due']`, or `unsettled_guards`; else 0.
  - `probes.run(..., move: bool)`: `chosen = only or (all if force else non-guard probes if move else guards_due(manifest, rows, version))`.
  - Summary lines: `move: <n> release(s) past the reference release <r>; cap due from <date>[, due]`, `audit: next at the move: <group>`, `blocks: ... (for the move)`, `probes at the move: ...`, and `unsettled guard probes: ...` when any.

- [x] **Step 1: Write the failing tests**

```python
def test_a_move_is_due_only_after_the_cap_and_with_a_newer_release():
    s = state_with(reference=('2.1.900', '2026-12-10'))
    rel = releases('2.1.902', '2.1.901', '2.1.900')
    assert due_move(s, rel, 30, date(2027, 1, 8))['due'] is False
    assert due_move(s, rel, 30, date(2027, 1, 9)) == {'reference': '2.1.900', 'ahead': 2, 'due_from': '2027-01-09', 'due': True}
    assert due_move(s, releases('2.1.900'), 30, date(2027, 3, 1))['due'] is False

def test_changed_blocks_and_stale_files_alone_exit_0(...):
    ...  # fixture docs with a changed block and a stale citation, today before the cap: exit 0

def test_a_committed_guard_diverges_exits_1(...):
    ...  # PROBES.md with a guard DIVERGES and no later PASS: exit 1, due['unsettled_guards'] names it

def test_a_non_guard_diverges_waits_for_the_move(...):
    ...  # exit 0; report['at_move']['probes'] names it

def test_probes_with_no_option_run_the_guards_due_for_the_binary(...):
    ...  # a PASS row for guard-liveness at 2.1.902 and none for worktree-isolation: run chooses ['worktree-isolation']

def test_probes_move_runs_the_non_guard_probes(...): ...

def test_a_manifest_with_probe_days_is_refused():
    ...  # SetupError naming 'unknown' or the cadence key
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_check.py test_probes.py test_state.py`
Expected: FAIL

- [x] **Step 3: Implement** the Interfaces above. Edit `manifest.toml` by hand as the Files list says.

- [x] **Step 4: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 5: Check the live report**

Run: `cli.py check --worktree; echo $?`
Expected: a line `move: <n> release(s) past the reference release 2.1.345; cap due from 2027-01-09`, an `audit: next at the move:` line, and exit 0. Exit 1 only from a lint violation or the committed `worktree-isolation` DIVERGES row; name which in the report.

- [x] **Step 6: Commit**

```bash
git add build/cc_guide
git commit -m "feat(cc_guide): a 30-day move cap; routine drift waits for the move"
```

### Task 5: Triage moves its own cursor and records pending sections

**Files:**
- Modify: `build/cc_guide/check.py` (`untriaged`, `release_notes`, `due_changelog`, `check`, `summary`)
- Modify: `build/cc_guide/packets.py` (`World`, `load`, `release_items`, `triage`, `audit`, `verify`'s `--from` read)
- Modify: `build/cc_guide/settle.py` (`settle_triage`)
- Modify: `build/cc_guide/baseline.py` (new `triaged`)
- Modify: `build/cc_guide/cli.py` (`packets --blocks`, `baseline triaged --from DIR`)
- Test: `build/cc_guide/test_check.py`, `build/cc_guide/test_packets.py`, `build/cc_guide/test_settle.py`, `build/cc_guide/test_baseline.py`, `build/cc_guide/test_cli.py`

All five readers of per-section `checked` as a triage cursor change in this one task, so the suite stays green.

**Interfaces:**
- Consumes: `tiers.read_reference_only` (Task 1), format 4 state (Task 2)
- Produces:
  - `untriaged(state: dict, releases: list[Release]) -> list[str]`: the releases after `state['triaged']['release']`, oldest first.
  - `due_changelog(state, releases, days, today) -> dict | None`: as today's shape, keyed on the cursor. `last_triage` is the cursor's date. It goes in `report['due']['changelog']` and never changes the exit.
  - `World.reference_only: list[str]`, filled in `packets.load`.
  - `packets.triage(world, out, through, size=RANGE, blocks=False) -> Path | None`: ranges count the releases after the cursor. With `blocks`, the block findings ride along, less any block whose candidates are all reference-only. Index gains `reference_only`.
  - `settle_triage`: a TOUCHES or UNSURE row on a tracked section makes it pending, and on a reference-only section lists it as `reference-only, waits for its audit: <id>`. The cursor target is the range's newest release, or the newest below the oldest release an owner item names. It prints the rebaseline commands as today, then `baseline triaged --from <packet>`, `baseline stamp`, `lint` and the conformance check. It prints no `verify:` line and no `advance`. `settled.json` = `{'mode': 'triage', 'triaged_to', 'pending', 'reference_only', 'cleared', 'held', 'advances': [], 'rows'}`.
  - `baseline.triaged(state: dict, settled: dict, labels: set[str], day: str) -> dict`: sets `triaged` to `{settled['triaged_to'], day}`, refusing a move backwards. It appends new `pending` IDs in section order without duplicates. `cli.py baseline triaged --from DIR` reads `DIR/settled.json`.
  - `packets.verify` with `--from` takes its IDs from the settled `pending`.

- [x] **Step 1: Write the failing tests**

```python
def test_untriaged_lists_the_releases_after_the_cursor():
    assert untriaged(state_with(triaged='2.1.900'), releases('2.1.902', '2.1.901', '2.1.900')) == ['2.1.901', '2.1.902']

def test_a_touches_row_makes_its_section_pending_and_moves_no_checked(...):
    ...  # settle prints 'baseline triaged --from', no 'verify:' line, no 'advance'; settled['pending'] == ['alpha.overview']

def test_a_reference_only_section_a_row_names_is_listed_not_pending(...):
    ...  # index reference_only=['beta.overview'], a TOUCHES row on it: pending == [], cursor target is the newest release

def test_an_owner_item_stops_the_cursor_below_its_release(...):
    ...  # owner item at 2.1.902: settled['triaged_to'] == '2.1.901'

def test_triage_without_blocks_carries_releases_only(...): ...
def test_triage_with_blocks_drops_a_block_whose_candidates_are_all_reference_only(...): ...

def test_baseline_triaged_moves_the_cursor_and_adds_pending():
    new = baseline.triaged(state(), {'triaged_to': '2.1.902', 'pending': ['beta.overview'], 'advances': []}, LABELS, '2026-12-20')
    assert new['triaged'] == {'release': '2.1.902', 'date': '2026-12-20'} and 'beta.overview' in new['pending']
    assert new['sections'] == state()['sections']

def test_baseline_triaged_refuses_to_move_the_cursor_backwards(): ...
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_check.py test_packets.py test_settle.py test_baseline.py`
Expected: FAIL

- [x] **Step 3: Implement** the Interfaces above. Update the existing triage tests whose expected output named `advance` or `verify:`.

- [x] **Step 4: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 5: Check the live report**

Run: `cli.py check --worktree`
Expected: a `changelog:` line counting the releases after the cursor.

- [x] **Step 6: Commit**

```bash
git add build/cc_guide
git commit -m "feat(cc_guide): triage moves its cursor and records sections pending for the move"
```

### Task 6: Close a move

**Files:**
- Modify: `build/cc_guide/baseline.py` (new `move`)
- Modify: `build/cc_guide/packets.py` (`verify` with no IDs and no `--from`, `advance_to`; `audit` default group)
- Modify: `build/cc_guide/cli.py` (`baseline move --to RELEASE [--hold ID ...]`, `packets --audit` with no group)
- Test: `build/cc_guide/test_baseline.py`, `build/cc_guide/test_packets.py`, `build/cc_guide/test_cli.py`

**Interfaces:**
- Consumes: `check.next_audit` (Task 4), `guide.held_sections` (Task 3), format 4 state (Task 2)
- Produces:
  - `baseline.move(state: dict, reference_only: list[str], to: str, labels: set[str], day: str, hold: list[str]) -> dict`. It refuses `to` not in `labels`, `to` below the reference release, and `to` past `state['triaged']['release']` (message: `triage through <to> first`). It sets `reference = {to, day}`. It advances `checked` to `{to, day}` for each tracked section that is not pending, not in `hold`, and checked below `to`. It keeps in `pending` only the sections still checked below `to`, plus `hold`. It sets `advances = []`.
  - `cli.py baseline move` runs it with the newest cached changelog's labels and `read_reference_only`.
  - `packets --verify` with no IDs and no `--from` takes the tracked IDs in `state['pending']`; it refuses with `nothing pending` when there are none. With no `--from`, the index's `advance_to` is the head release.
  - `packets --audit` with no group builds `next_audit(...)`'s group and no longer refuses on a timer.

- [x] **Step 1: Write the failing tests**

```python
def test_a_move_sets_the_reference_and_advances_tracked_sections():
    new = baseline.move(state(triaged='2.1.902'), ['beta.reference'], '2.1.902', LABELS, '2027-01-09', [])
    assert new['reference'] == {'release': '2.1.902', 'date': '2027-01-09'}
    assert new['sections']['alpha.overview']['checked']['release'] == '2.1.902'
    assert new['sections']['beta.reference']['checked'] == state()['sections']['beta.reference']['checked']
    assert new['advances'] == []

def test_a_move_with_a_held_section_clears_the_cap():
    new = baseline.move(state(triaged='2.1.902', pending=['alpha.overview']), [], '2.1.902', LABELS, '2027-01-09', [])
    assert new['pending'] == ['alpha.overview']
    assert '1 section held below it' in render_stamp(new, held_sections(new, []))
    assert due_move(new, releases('2.1.902'), 30, date(2027, 1, 10))['due'] is False

def test_a_move_past_the_cursor_is_refused():
    with pytest.raises(SetupError, match='triage through 2.1.902 first'):
        baseline.move(state(triaged='2.1.901'), [], '2.1.902', LABELS, '2027-01-09', [])

def test_verify_with_no_ids_takes_the_pending_sections(...): ...
def test_verify_without_from_advances_to_the_head(...): ...
def test_audit_with_no_group_takes_the_rotation_group_without_a_timer(...): ...
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_baseline.py test_packets.py`
Expected: FAIL

- [x] **Step 3: Implement** the Interfaces above.

- [x] **Step 4: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 5: Commit**

```bash
git add build/cc_guide
git commit -m "feat(cc_guide): baseline move closes a move, even with held sections"
```

### Task 7: Guard probes on a new binary

**Files:**
- Modify: `build/cc_guide/probes.py` (new `newest_binaries`)
- Modify: `build/cc_guide/check.py` (`due_guards`, `check` takes a `found` callable, `summary`)
- Modify: `build/cc_guide/cli.py` (`run_check` passes the real finder)
- Test: `build/cc_guide/test_probes.py`, `build/cc_guide/test_check.py`

**Interfaces:**
- Consumes: `check.guards_due` (Task 4), `probes.Candidate`, `probes.DESKTOP_BUNDLES`
- Produces:
  - `probes.newest_binaries(path_env: str, home: Path, version_of=binary_version) -> list[Candidate]`: the first executable `claude` on PATH, and the Desktop bundle under `home / DESKTOP_BUNDLES` whose version folder sorts highest by `version_key`. It calls `version_of` on those two only, and drops one whose version is unknown.
  - `check.due_guards(manifest, rows, found: list[Candidate]) -> list[dict]`: one `{'version', 'path', 'probes'}` per binary with a non-empty `guards_due(...)`. Two binaries at one version give one entry.
  - `check(..., binaries: Callable[[], list[Candidate]] = lambda: [])`: `report['due']['guards'] = due_guards(...)`, which never changes the exit.
  - Summary line `guards: none due`, or `guards: <ids> due on <version> at <path>` for each entry.

- [x] **Step 1: Write the failing tests**

```python
def test_newest_binaries_takes_the_path_claude_and_the_newest_bundle(tmp_path):
    ...  # bundles 2.1.335 and 2.1.345 on disk: the bundle candidate is 2.1.345, and version_of ran twice

def test_a_version_with_a_guard_pass_row_is_not_due(): ...

def test_a_diverges_row_keeps_the_guards_due_on_that_version(): ...

def test_no_binary_found_means_no_guard_due(...):
    ...  # check with binaries=lambda: []: report['due']['guards'] == [], exit 0, no error
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_probes.py test_check.py`
Expected: FAIL

- [x] **Step 3: Implement** the Interfaces above. `run_check` passes `lambda: newest_binaries(os.environ.get('PATH', ''), Path.home())`.

- [x] **Step 4: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 5: Check the live report**

Run: `cli.py check --worktree | grep '^guards:'`
Expected: a `guards:` line. It names `worktree-isolation` due on 2.1.345 while that probe's DIVERGES row stands, or `none due` once a later PASS row exists.

- [x] **Step 6: Commit**

```bash
git add build/cc_guide
git commit -m "feat(cc_guide): guard probes come due on each new binary"
```

### Task 8: The `ADVANCES` verdict

**Files:**
- Modify: `build/cc_guide/report_grammar.py` (`ADVANCES_ROW`, `FORMATS`)
- Modify: `build/cc_guide/settle.py` (`Tally`, `settle_triage`, replay output)
- Modify: `build/cc_guide/packets.py` (`triage(..., replay: list[str] | None = None)`)
- Modify: `build/cc_guide/baseline.py` (`triaged` stores `advances`)
- Modify: `build/cc_guide/check.py` (`report['advances']`, `summary`)
- Modify: `build/cc_guide/cli.py` (`packets --replay RELEASE ...`, with `--triage` only)
- Modify: `.claude/agents/cc-guide-verifier.md` (through the patch only)
- Modify: `.claude/skills/cc-guide/references/formats.md` (through the patch only)
- Test: `build/cc_guide/test_report_grammar.py`, `build/cc_guide/test_settle.py`, `build/cc_guide/test_packets.py`, `build/cc_guide/test_baseline.py`, `build/cc_guide/test_skill_files.py`

**Interfaces:**
- Consumes: `settle_triage` and `baseline.triaged` (Task 5)
- Produces:
  - `report_grammar.ADVANCES_ROW = 'ADVANCES | item | artifact path | "source quote" | why'`, added to `FORMATS`. The quote is field 3, 0-based.
  - Settle reads a row whose first field is `ADVANCES`. It keeps the row when the item is a bullet in the packet, the quote is found in that bullet's text, and the artifact is a tracked file (`Source(repo).tracked_under(artifact) == [artifact]`). Each kept row goes to `settled['advances']` as `{'release', 'item', 'artifact', 'line'}`, where `line` is the why. Each other row is listed as `ADVANCES unverified: <line>` and holds nothing.
  - `baseline.triaged` appends the settled `advances` it does not hold yet, keyed by `(item, artifact)`.
  - `report['advances']` = `state['advances']`. Summary: `advances: <n> waiting`, then one indented line per entry: `<item> -> <artifact>: <line>`.
  - `packets --triage --replay R ...` builds a triage packet over the named releases, whatever the cursor, with `index['replay'] = True`. Its settle prints the rows and the `ADVANCES` lines it kept, and no commands.

- [x] **Step 1: Write the failing tests**

```python
def test_an_advances_row_parses_and_is_not_a_header_row():
    line = 'ADVANCES | 2.1.902#1 | agents/explore.md | "Agents can now set effort" | explore could pin effort'
    assert not header_row(line)
    assert split_row(line, 5, (3,)) == ['ADVANCES', '2.1.902#1', 'agents/explore.md', '"Agents can now set effort"', 'explore could pin effort']

def test_a_verified_advances_row_reaches_settled_json(...): ...
def test_an_advances_row_naming_an_untracked_file_is_unverified_and_holds_nothing(...): ...
def test_an_advances_row_whose_quote_is_missing_is_unverified(...): ...
def test_baseline_triaged_stores_each_advances_line_once(): ...
def test_a_replay_packet_settles_with_no_commands(...): ...
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_report_grammar.py test_settle.py test_skill_files.py`
Expected: FAIL. `test_the_skill_and_the_verifier_state_the_report_formats_settle_parses` fails for the new form too.

- [x] **Step 3: Apply the copy patch**

Run: `git apply --check specs/plans/128-copy-advances.patch && git apply specs/plans/128-copy-advances.patch`
Expected: no output. If `--check` fails, stop: re-cut the patch against the current tree, and the owner approves the re-cut patch before the task goes on.

- [x] **Step 4: Implement** the Interfaces above.

- [x] **Step 5: Run the whole suite**

Run: `uv run python build/run_suites.py cc_guide`
Expected: all pass

- [x] **Step 6: Commit**

```bash
git add build/cc_guide .claude/agents/cc-guide-verifier.md .claude/skills/cc-guide/references/formats.md
git commit -m "feat(cc_guide): the ADVANCES verdict, its settle checks and a replay packet"
```

### Task 9: The `ADVANCES` recall replay

**Files:**
- Create: `specs/findings/advances-recall-replay.md`

**Interfaces:**
- Consumes: `packets --triage --replay` and its settle (Task 8), the verifier contract (Task 8)

- [x] **Step 1: Confirm the replay set.** For each of 2.1.293, 2.1.304 and 2.1.345, find the commit that changed a file here because of that release, with `git log --oneline -S '<release>' -- agents hooks skills .claude rules`, and the release bullet behind it. The record names: 2.1.293, the `haiku` alias moving to Haiku 5.5 (agent model pins); 2.1.304, `--strict-mcp-config` needed for tool-free `claude -p` runs (micro-test isolation); 2.1.345, `$(git …)` now running in a worktree (`c90952c`, `d8025b2`, the worktree skills). Write the release, the bullet and the artifact path for each into the findings file. A release with no such commit is replaced by another one found the same way, and the file says so.

- [x] **Step 2: Build the packet** on a fresh docs fetch.

Run: `git fetch origin && git merge --no-edit origin/main && cli.py check --worktree >/dev/null; cli.py packets --triage --replay 2.1.293 2.1.304 2.1.345`
Expected: a packet directory path.

- [x] **Step 3: Dispatch one verifier** (about $0.05 to $0.20): the Agent tool, subagent type `cc-guide-verifier`, `model: sonnet`, prompt `Mode: triage. Packet: <absolute packet directory>. Read its index.json first, then follow your contract and return only the report.` Save its reply unchanged as `report.md` in the packet with the Write tool. If the agent ran in the background, take its reply from the task's handback record, never a summary.

- [x] **Step 4: Settle**

Run: `cli.py settle <packet>`
Expected: no commands, and one kept `ADVANCES` line for each bullet the verifier tied to a file.

- [x] **Step 5: Score and record.** A hit is a kept `ADVANCES` line on the Step 1 bullet that names the Step 1 artifact or a file in the same skill or agent. Write the hits, the misses with the verifier's rows for them, the settle output's counts, and the cost into the findings file. Quote no docs text there.

- [x] **Step 6: Apply the bar.** 2 or 3 hits: go on. Fewer: stop, and show the owner the findings file before Task 10.

- [x] **Step 7: Commit**

```bash
git add specs/findings/advances-recall-replay.md
git commit -m "docs(findings): ADVANCES recall replay over three past releases"
```

### Task 10: The notice, CI, and the Codex and agy stamps

**Files:**
- Modify: `build/cc_guide/notice.py` (`due_message`, the Codex part in `after_check`)
- Modify: `build/cc_guide/cli_versions.py` (`GUIDES` drops agy, docstring)
- Modify: `.github/workflows/cc-guide-drift.yml` (the header comment only)
- Test: `build/cc_guide/test_notice.py`, `build/cc_guide/test_notice_sh.py`, `build/cc_guide/test_cli_versions.py`, `build/test_commit_lints.py`

**Interfaces:**
- Consumes: the report keys of Tasks 4, 5, 7 and 8
- Produces: `due_message(report, today, limit=LIMIT) -> str | None`. Its parts, in order and joined by ` · ` after `cc-guide`: the lint count when lint > 0; `<n> releases past <reference> (cap <due_from>)`, with `, move due` inside the brackets when due, when `ahead > 0`; `triage due: <n> releases` when the changelog batch is due; `<n> ADVANCES waiting` when any; `guard probes due on <version>` for each guard entry. Then ` → /cc-guide`. None when no part applies. No docs-block count, no audit part and no Codex part.

- [x] **Step 1: Write the failing tests**

```python
def test_the_notice_states_the_distance_the_cap_advances_and_guards():
    msg = due_message(report(ahead=3, reference='2.1.345', due_from='2027-01-09', advances=2,
                             guards=[{'version': '2.1.350', 'path': '~/.local/bin/claude', 'probes': ['guard-liveness']}]), TODAY)
    assert msg == ('cc-guide · 3 releases past 2.1.345 (cap 2027-01-09) · 2 ADVANCES waiting · '
                   'guard probes due on 2.1.350 → /cc-guide')

def test_the_notice_leaves_out_docs_blocks_and_audits(): ...
def test_the_notice_is_none_at_the_reference_release_with_nothing_waiting(): ...
def test_check_reads_no_agy_stamp(): ...
```

- [x] **Step 2: Run them and see them fail**

Run: `uv run python build/run_suites.py cc_guide -- -q test_notice.py test_cli_versions.py`
Expected: FAIL

- [x] **Step 3: Implement** the Interfaces above. Rewrite the workflow's header comment to say that the job fails only on a passed cap, a guard probe's DIVERGES or ERROR row with no later PASS, a lint violation, or an error. Change no trigger or pin.

- [x] **Step 4: Run the suites**

Run: `uv run python build/run_suites.py cc_guide && (cd build && uv run --with pytest --with pyyaml python -m pytest -q test_commit_lints.py)`
Expected: all pass

- [x] **Step 5: Check the live notice**

Run: `cli.py check --worktree --hook >/dev/null; cat ~/.cache/agent-skills/cc-guide/notice.json`
Expected: a message that starts `cc-guide · ` and names the releases past 2.1.345, with no `docs block` and no `codex` part.

- [x] **Step 6: Commit**

```bash
git add build/cc_guide .github/workflows/cc-guide-drift.yml
git commit -m "feat(cc_guide): the notice reports the move, ADVANCES and guard probes; agy is frozen"
```

### Task 11: The skill's move mode and the docs

**Files:**
- Modify: `.claude/skills/cc-guide/SKILL.md` (through the patch only)
- Modify: `CLAUDE.md` (through the patch only)
- Modify: `build/CLAUDE.md` (through the patch only)
- Modify: `README.md` (through the patch only)

**Interfaces:**
- Consumes: every command name Tasks 2 to 8 produce. The patch names `baseline upgrade`, `baseline triaged --from`, `baseline move --to [--hold]`, `packets --triage --blocks`, `packets --verify` with no IDs, `packets --audit` with no group, `probes --move`, and the `guards:` summary line.

- [x] **Step 1: Check that the patch's command names match the code**

Run: `cli.py baseline --help; cli.py packets --help; cli.py probes --help`
Expected: `upgrade`, `triaged`, `move`, `--blocks`, `--replay` and `--move` all appear. A name that differs: stop, re-cut the patch, and the owner approves it.

- [x] **Step 2: Apply the copy patch**

Run: `git apply --check specs/plans/128-copy-docs.patch && git apply specs/plans/128-copy-docs.patch`
Expected: no output. If `--check` fails, stop: re-cut the patch, and the owner approves the re-cut patch before the task goes on.

- [x] **Step 3: Run every gate**

Run: `uv run python build/run_suites.py cc_guide && uv run --with pyyaml python build/check_conformance.py && cli.py lint && bash build/run_commit_lints.sh`
Expected: all pass, lint clean, and the commit-lint runner ends with no failure.

- [x] **Step 4: Check the spec's Done-when list**

Run: `cli.py check --worktree; echo $?`
Expected: a `move:` line with the cap date, a `guards:` line, an `advances:` line, a `changelog:` line keyed on the cursor, no verify, files or audit item marked due, and exit 0, or 1 only from the committed guard DIVERGES row.

- [x] **Step 5: Commit**

```bash
git add .claude/skills/cc-guide/SKILL.md CLAUDE.md build/CLAUDE.md README.md
git commit -m "docs(cc-guide): the move mode, the reference release and the frozen agy guide"
```
