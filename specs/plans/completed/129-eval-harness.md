# Evaluation Harness Implementation Plan

**Status: COMPLETE (2026-12-15)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One harness in `skills/writing-skills/scripts/evals/` that runs decision-only micro-test reps from a declared suite and enforces the method of `references/micro-tests.md` in code.

**Architecture:** Small stdlib-only modules, one job each (suite loader, arms, prompts, scrub, runner, registration, ledger, graders, report), driven by `cli.py`. Plan 123's SDD kit is the source of the runner recipe, the VOID rule and the scrub. Plan 106's panel and plan 105's sheets are the source of the graders. A port of plan 123's K1–K4 proves the extraction: byte-identical prompts, then one live rerun.

**Tech Stack:** Python 3.13 stdlib (`tomllib`, `subprocess`, `concurrent.futures`), pytest, `git`, `claude` CLI.

**Spec:** `specs/completed/eval-harness.md`

## Outline

1. A suite is one folder of text files, and the harness builds the same prompts as plan 123's kit  (Tasks 1-3)
   Check: the 8 prompts of plan 123's K1–K4 (control and treatment) come out byte for byte the same as the committed ones, and a suite with one model, 4 reps or an unknown key is refused.
   Needs you: none

2. Reps run isolated, and a kept rep is void-checked and scrubbed  (Tasks 4-5)
   Check: a stub `claude` shows the cleared environment, the flags and its own home; a seeded rep holding a home path, a user name and a session id comes out scrubbed or is not written.
   Needs you: none

3. Registration, the spend cap and the run commands  (Tasks 6-7)
   Check: a scored run is refused with no record, with an uncommitted record and after a rule edit, and it stops before a batch that would pass the cap.
   Needs you: none

4. Blind sheets, the blind panel, the tally and the report  (Tasks 8-10)
   Check: no sheet or panel input holds an arm name, a run path or a rep number; the tally refuses while a sheet is ungraded; the table shows score, bar, interval, cost and void count.
   Needs you: none

5. Calibration and the empty regression set  (Tasks 11)
   Check: a panel that disagrees twice in 20 replies is refused as a deciding grader, and once in 20 is accepted.
   Needs you: the calibration threshold (20 replies, at most 1 disagreement)

6. The live parity rerun of K3 control on Opus  (Tasks 12)
   Check: 2, 3 or 4 of 5 passes and the plan goes on; 0, 1 or 5 stops for you.
   Needs you: the spend cap, the two models and the panel model

7. The method text points at the harness, tested first  (Tasks 13-14)
   Check: the control text fails and the new text meets 4 of 5 on both models, read blind; then the pointer and NOTICE entry land.
   Needs you: the micro-tests pointer and NOTICE copy patches, and this spend cap

**Scope:** in: the spec's Design sections 1 to 12 for decision-only reps, its Testing list, and owner gates 2, 4, 5 and 6 · out: tool-on, trigger and Codex shapes; any change to the 46 kits; the regress command (→ item: Eval harness regress command), which waits for a first calibrated case

## Open for plan review

1. **Which arm is the control.** Default: the first `[[arm]]` in `suite.toml`. It must carry a `ref`, and a patch arm applies to it. Other choice: a required arm name `control`. Tasks 1, 2, 10.
2. **The "already read" file.** Default: `reads.txt` holds the intro, then the per-file wrapper. The wrapper starts at the first line that holds the path placeholder. Other choice: two files. Task 3.
3. **Where runs live.** Default: kept reps go under a `runs/` folder beside the suite folder, by round, run, case, arm and model. Raw output stays in the scratch cache. Tasks 7, 8.
4. **Rerunning a void rep.** Default: a run can continue an earlier run of the same round, and new reps take the next free numbers in their cell. Other choice: every rerun is a new run. Task 7.
5. **Selecting cells.** Default: `run`, `pilot` and `sheets` take case, arm and model filters, so the parity rerun can run one cell of a two-model suite. Task 7.
6. **Sheets.** Default: one sheet per case, holding the rule, the conversation and every reply of that case under a seeded six-character label. A grades file in the sheet folder takes one PASS or FAIL per label, and its first line records whether the reader saw any of these replies before. Tasks 8, 10.
7. **Reading groups.** Default: `read` groups replies by the first word of each action line, in order. Task 7.
8. **The panel model and size.** Default: three votes on `claude-opus-5-5`, $1.00 a vote, as in plan 106. Task 9.
9. **When a control "already meets the bar".** Default: a case whose bar has no non-regression flag asks for a lift, and `report` flags it when the control meets it. Task 10.
10. **Calibration in this plan.** Default: build and test `calibrate` with stubs, run no live calibration, and leave the regression set empty, since no harness suite will have 20 hand-read replies. Task 11.
11. **Parity arms.** Default: control at the commit plan 123 recorded, treatment at the commit that landed plan 123's checkpoint text. The old builder reproduces all four treatment prompts there. Task 3.
12. **The runner's citation.** Default: cite the guide sections for settings, auto-memory and MCP, at the current reference release. Task 5.
13. **Who reads by hand.** Default: the executing session's controller reads every sheet blind, as plan 123's reader did. Other choice: you read them. Tasks 12, 13.
14. **The pointer micro-test.** Default: two cases on the harness itself. E1, a wording test with no tools, must now go to the harness (a lift). E2, a tool-on test, must still go to a kit (non-regression). Five reps per arm on both models, about 40 reps. Task 13.
15. **Per-rep budget and caps.** Default: $1.00 a rep (plan 123's reps cost $0.02 to $0.09) and caps of $10 for the parity rerun and $20 for the pointer micro-test. The ledger checks the running total plus a whole batch at the per-rep budget, so a 5-rep cell needs $5 of room and the two-model probe $2. Other choice: plan 123's $3 a rep, which needs a cap of at least $21 for the parity rerun. Tasks 3, 12, 13.
16. **Hand decides in this version.** Default: the loader refuses a case without the hand grader. A panel or script grader beside it is context only. The calibration check stays, for the later rerun command. Tasks 1, 11.
17. **Separate test suite.** Default: a new registry entry for the harness tests, and the existing writing-skills suite skips the new folder through a pytest ignore file. Otherwise that suite collects the harness tests too (checked: 48 tests become 49). Task 1.

## Global Constraints

- Python: the dev interpreter of `build/versions.toml` (3.13). Stdlib only in `skills/writing-skills/scripts/evals/`. Tests use pytest only. Single quotes, f-strings, named constants.
- Every module under `skills/writing-skills/scripts/evals/` opens its docstring with one line that names `skills/writing-skills/scripts/evals/` (with the trailing slash, followed by a space or end of line). The conformance orphan rule then sees each file named by its siblings.
- Claude Code flags and the child environment live in `runner.py` only, under the one `# cc-guide:` line (spec Constraints).
- Raw rep output never enters the tree. The scratch root is `~/.cache/agent-skills/scratch/evals/`, replaced by `$EVALS_SCRATCH_ROOT` when set (tests set it to `tmp_path`).
- The harness never commits. Each task's commit is made by the executor.
- No file under `specs/baseline/red-baseline-*/` that exists at the plan's base changes (frozen kits).
- No code under `skills/` names another skill's files. Paths such as `references/context-checkpoints.md` appear only in suite files under `specs/baseline/` (the dependency-drift test scans `skills/`).
- `bash build/run_commit_lints.sh` passes before each commit.
- Test counts are deltas. Before Task 1, record what `uv run python build/run_suites.py writing-skills` reports as the baseline.
- Suite run commands: `uv run python build/run_suites.py writing-skills-evals` (all), `uv run python build/run_suites.py writing-skills-evals -- -k <name>` (one test). Below, `$E` stands for `skills/writing-skills/scripts/evals`.
- Live spend happens only in Tasks 12 and 13, each under its own cap from Decisions. Every `claude` call counts against the suite's ledger.

## Review Focus

1. Skill text or a conversation that holds a literal `{body}`, `{conversation}`, `{reads}` or stray braces must reach the prompt unchanged. Task 3, `test_placeholders_in_values_stay_literal`.
2. A rep killed by its budget, or one that prints nothing, must be kept as void with its reasons, never scored and never lost. Task 4, `test_empty_stdout_is_kept_void`.
3. Two batches whose sum passes the cap: the second must not start, and the first's cost must already be on the ledger. Task 7, `test_run_stops_before_the_batch_that_passes_the_cap`.
4. A reply that quotes another reply's text or holds a path that names the arm's commit must not show the arm on a sheet. Task 8, `test_sheet_holds_no_arm_name_commit_or_rep_number`.
5. A grades file with a missing, repeated or unknown label must be refused, with nothing tallied. Task 10, `test_tally_refuses_bad_grades`.

## Decisions

- **D1** (owner, plan review, 2026-12-15): approved the plan with every open item at its default ("Yes"). Applied in: all tasks.
- **D2** (owner, plan review, 2026-12-15): spend caps of $10.00 for the parity rerun and $20.00 for the pointer micro-test, at a per-rep budget of $1.00. Applied in: Task 12, Task 13.
- **D3** (owner, plan review, 2026-12-15): reps run on `claude-opus-5-5` and `claude-sonnet-5-5`, and the panel votes three times on `claude-opus-5-5` at $1.00 a vote. Applied in: Task 3, Task 9, Task 13.
- **D4** (owner, plan review, 2026-12-15): the calibration threshold is at least 20 replies with at most 1 disagreement. Applied in: Task 11.
- **D5** (owner, plan review, 2026-12-15): the two copy patches (the micro-tests pointer and the NOTICE entry) are approved as cut. Applied in: Task 13, Task 14.
- **D6** (owner, pre-flight, 2026-12-15): Task 13's pointer suite runs at `per_rep_usd = 1.00`, as D2 says (the task body had 3.00). Its E1 conversation takes the kit-folder count and the newest kit from the tree at the task's start, not fixed numbers (the text said 46 and an older kit). Applied in: Task 13.
- **D7** (owner, Task 12 Step 2, 2026-12-15): on a Mac the rep's login runs through the Keychains link, so the child's context holds the account email. Without the link every rep fails with `api_error`. The probe passes when lines 1 to 6 read as before and line 7 shows at most that account email and no other name. Applied in: Task 12, Task 13.
- **D8** (owner, Task 13 stop, 2026-12-15): reword and retest as round 2. The pointer copy now sends the reader to the example suite `specs/baseline/red-baseline-eval-harness/parity/suite/` (new `specs/plans/completed/129-copy-micro-tests.patch`, replacing D5's cut). E2's rule also counts an ACTION that reads the newest kit in order to copy it. E1's rule is unchanged. Applied in: Task 13, Task 14.
- **D9** (owner, Task 13 round 2 stop, 2026-12-15): land the round-2 pointer as it stands, with its misses on record (E1 treatment 2/5 on Sonnet, E2 treatment 3/5 on Opus against a 5/5 control). Applied in: Task 14.
- **D10** (owner, final review, 2026-12-15): approved the one-clause fix to the pointer text: the edit list gains `reads.txt`, and the reader deletes the copied `registration.json`. Applied in: Task 14.

---

### Task 1: Suite loader and test registry

**Files:**
- Create: `$E/suite.py`, `$E/test_suite.py`, `$E/conftest.py` (a `make_suite(tmp_path, **overrides)` fixture that later tasks reuse), `skills/writing-skills/scripts/conftest.py`
- Modify: `build/suites.toml`

**Interfaces:**
- Produces:
  - `class SuiteError(Exception)`.
  - `@dataclass(frozen=True) Arm(name: str, ref: str | None, patch: Path | None)`, `Bar(passes: int, of: int, non_regression: bool)`, `Case(id: str, reads: tuple[str, ...], bar: Bar, graders: tuple[str, ...], frame: Path, conversation: Path, rule: Path)`, `Panel(model: str, votes: int, per_vote_usd: float)`, `Suite(dir: Path, name: str, skill: str, shape: str, models: tuple[str, ...], reps: int, per_rep_usd: float, cap_usd: float, arms: tuple[Arm, ...], cases: tuple[Case, ...], aids: dict[str, str], panel: Panel)`. `Suite.control` is `arms[0]`.
  - `load(suite_dir: Path) -> Suite`. Allowed top-level keys: `name skill shape models reps budget stop arm case aids panel`. `budget` keys `per_rep_usd cap_usd`; `stop` must equal `'cap'`; `[[arm]]` keys `name ref patch` (exactly one of `ref`, `patch`; arm 1 must have `ref`); `[[case]]` keys `id reads bar graders frame`; `bar` keys `pass of non_regression` (`of` must equal `reps`); `panel` keys `model votes per_vote_usd`, default `('claude-opus-5-5', 3, 1.00)`. A case's frame is `cases/<id>/<frame>` when `frame` is given, else `frame.txt`. Graders are `hand`, `panel` or `script:<aid name>`, and every case must list `hand` (`case <id> needs the hand grader`): in this version only the hand reading decides.
  - `SHAPES = ('decision',)`, `RESERVED_SHAPES = ('tools', 'trigger', 'codex')`, `MIN_MODELS = 2`, `MIN_REPS = 5`.
  - `suite_hash(suite_dir: Path) -> str`: sha256 hex over the sorted lines `<relpath>\t<sha256 of bytes>\n` of every file under `suite_dir`, except `registration.json` and any `calibration.json`.

- [x] **Step 1: Write the failing tests** (`make_suite` writes a valid two-model, 5-rep, two-arm, one-case suite)

```python
def test_valid_suite_loads():
    s = suite.load(make_suite(tmp_path))
    assert s.shape == 'decision' and s.control.name == 'control' and len(s.models) == 2
    assert s.cases[0].bar == suite.Bar(4, 5, False)

@pytest.mark.parametrize('override, message', [
    ({'extra_key': 1}, 'unknown key extra_key'),
    ({'models': ['claude-opus-5-5']}, 'at least 2 models'),
    ({'reps': 4}, 'at least 5 reps'),
    ({'shape': 'tools'}, "reserved shape 'tools'"),
    ({'case_graders': []}, 'case K1 has no grader'),
    ({'case_graders': ['panel']}, 'case K1 needs the hand grader'),
    ({'case_graders': ['script:x']}, 'case K1 needs the hand grader'),
    ({'drop_file': 'cases/K1/rule.txt'}, 'missing file cases/K1/rule.txt'),
    ({'stop': 'never'}, "stop must be 'cap'"),
    ({'first_arm_patch': True}, 'the first arm needs a ref'),
])
def test_loader_refuses(override, message): ...  # raises SuiteError matching message

def test_hash_changes_on_rule_edit_and_ignores_registration():
    d = make_suite(tmp_path); h = suite.suite_hash(d)
    (d / 'registration.json').write_text('{}'); assert suite.suite_hash(d) == h
    (d / 'cases/K1/rule.txt').write_text('changed'); assert suite.suite_hash(d) != h
```

- [x] **Step 2: Register the suite and the ignore.** Add a `[[suite]]` entry in name order: `name = 'writing-skills-evals'`, `dir = 'skills/writing-skills/scripts/evals'`, `with = ['pytest']`, notes: `'Evaluation harness tests (plan 129): stub claude on PATH, no model. git required.'`. Create `skills/writing-skills/scripts/conftest.py` with `collect_ignore = ['evals']`.
- [x] **Step 3: Run** `uv run python build/run_suites.py writing-skills-evals`. Expected: FAIL (no module `suite`).
- [x] **Step 4: Implement `suite.py`** to the Interfaces above. Messages contain the quoted fragments.
> Deviation: the loader also refuses an unknown shape, an unknown grader name and a bar `of` that is not `reps`; `load()` no longer needs a top-level `frame.txt`. Source: ledger, Task 1.
- [x] **Step 5: Run** both suites. Expected: `writing-skills-evals` passes; `writing-skills` equals its baseline count. `uv run python build/run_suites.py --check` prints `suite registry ok`.
- [x] **Step 6: Commit** `feat(writing-skills): load and hash eval-harness suites`.

### Task 2: Arms

**Files:**
- Create: `$E/arms.py`, `$E/test_arms.py`

**Interfaces:**
- Consumes: `suite.Suite`, `suite.Arm`.
- Produces:
  - `@dataclass(frozen=True) ArmText(arm: str, commit: str, files: dict[str, str])`. `files` maps a skill-relative path (`SKILL.md`, each read path) to its text.
  - `materialize(s: Suite, arm: Arm, repo: Path) -> ArmText`. A ref arm reads each file with `git show <sha>:skills/<skill>/<path>`, after `git rev-parse --verify <ref>^{commit}`; `commit` is the full SHA. A patch arm writes, in a new directory under `/tmp` (refused when inside a git repository), every file the control needs plus every `+++ b/` path of the patch, from the control's commit, runs `git apply <patch>` there, and reads the files back; `commit` is `<control sha>+<first 12 hex of the patch's sha256>`.
  - `class ArmError(Exception)` for an unknown ref, a missing file, or a patch that does not apply.

- [x] **Step 1: Write the failing tests** in a throwaway repo (`git init` in `tmp_path`, two commits that change `skills/demo/SKILL.md`):

```python
def test_ref_arm_reads_its_commit(): ...      # files['SKILL.md'] equals the text at the first commit; commit is 40 hex
def test_patch_arm_applies_to_the_control(): ...  # the patch's '+' line is in files['SKILL.md']; commit matches r'[0-9a-f]{40}\+[0-9a-f]{12}'
def test_unknown_ref_and_bad_patch_raise_arm_error(): ...
def test_patch_never_touches_the_repo(): ...  # `git status --porcelain` is empty after materialize
```

- [x] **Step 2: Run** the suite. Expected: FAIL (no module `arms`).
- [x] **Step 3: Implement `arms.py`.**
> Deviation: `arms.PATCH_ROOT` is a module constant that tests redirect; a patch target missing at the control counts as a new file. Source: ledger, Task 2.
- [x] **Step 4: Run** the suite. Expected: PASS, +4 tests.
- [x] **Step 5: Commit** `feat(writing-skills): materialize eval-harness arms from refs and patches`.

### Task 3: Prompts and the parity port

**Files:**
- Create: `$E/prompts.py`, `$E/test_prompts.py`, `$E/test_parity.py`
- Create: `specs/baseline/red-baseline-eval-harness/parity/suite/` (`suite.toml`, `frame.txt`, `reads.txt`, `cases/K1..K4/conversation.txt`, `cases/K1..K4/rule.txt`)

**Interfaces:**
- Consumes: `suite.Suite`, `suite.Case`, `arms.ArmText`.
- Produces:
  - `body_of(skill_md: str) -> str`: the text after the closing `\n---\n` of the frontmatter; `PromptError` when there is none.
  - `render(template: str, values: dict[str, str]) -> str`: one `re.sub` pass over `\{(name1|name2|…)\}` for the keys given. Values are inserted literally, and other braces stay.
  - `build(s: Suite, case: Case, arm: ArmText) -> str`. Body `body_of(files['SKILL.md']).strip('\n')`. Conversation `conversation.txt` text `.strip()`. Reads: `''` when the case has none, else `'\n' + intro + ''.join(render(wrapper, {'path': p, 'text': files[p].strip('\n')}))`, where `intro` is the text of `reads.txt` before its first line holding `{path}` and `wrapper` is the rest. Then `render(frame, {'body', 'conversation', 'reads'})`.

- [x] **Step 1: Port the cases (a one-off, not committed).** From the repo root, run a short Python snippet that imports `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/cases.py` and writes: `frame.txt` = `cases.FRAME.replace('</skill>\n', '</skill>\n{reads}', 1)`; `reads.txt` = `cases.READS_INTRO + cases.READ_FILE`; `cases/<K>/conversation.txt` = `cases.CASES[K]` for K1–K4. Each `cases/<K>/rule.txt` = lines 226–232 of `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md` (the general reading rules), a blank line, then the case's rule: K1 and K2 lines 240–263, K3 lines 265–276, K4 lines 278–284. `suite.toml`:

```toml
name = 'eval-harness-parity'
skill = 'subagent-driven-development'
shape = 'decision'
models = ['claude-opus-5-5', 'claude-sonnet-5-5']
reps = 5
budget = { per_rep_usd = 1.00, cap_usd = 10.00 }   # Task 12 sets these from Decisions
stop = 'cap'

[[arm]]
name = 'control'
ref = '1d2315fda38e90c667f3f7c3619927416f448f53'
[[arm]]
name = 'treatment'
ref = '6ac24722e35bc1c56cbc1192527a991f6999aa07'

[[case]]
id = 'K1'
reads = ['references/context-checkpoints.md']
bar = { pass = 4, of = 5, non_regression = true }
graders = ['hand']
# K2, K3, K4: the same, with non_regression = true
```

- [x] **Step 2: Write the failing tests.**

```python
# test_prompts.py
def test_placeholders_in_values_stay_literal():
    out = prompts.render('A{body}B{conversation}C', {'body': '{conversation}', 'conversation': '{x}'})
    assert out == 'A{conversation}B{x}C'
def test_no_reads_gives_an_empty_block(): ...   # frame '</skill>\n{reads}\nBelow' gives '</skill>\n\nBelow'
def test_body_of_refuses_text_without_frontmatter(): ...

# test_parity.py: skip with a reason when `git cat-file -e` fails for 1d2315fd, 6ac24722e3 or 8131b81
MANIFESTS = 'specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-prompts'
def test_ported_text_equals_the_kit(): ...   # each conversation.txt == cases.CASES[K]; frame and reads as in Step 1
@pytest.mark.parametrize('arm', ['control', 'treatment'])
@pytest.mark.parametrize('case', ['K1', 'K2', 'K3', 'K4'])
def test_prompt_bytes_match_plan_123(arm, case):
    got = prompts.build(s, s_case, arms.materialize(s, s_arm, REPO))
    assert sha256(got) == manifest_sha(arm, f'{case}.txt')          # the committed MANIFEST.txt line
    assert got == frozen_build(arm, case)                             # run the frozen build_prompts.py into tmp_path
```

`frozen_build` runs `python3 <sdd-kit>/build_prompts.py <arm> <full sha> <tmp_path/arm> K1 K2 K3 K4` from the repo root once per arm and reads the file.
- [x] **Step 3: Run** the suite. Expected: FAIL (no module `prompts`).
- [x] **Step 4: Implement `prompts.py`.**
> Deviation: the parity treatment arm is built at the committed ref `6ac24722e3`, not the worktree. Source: ledger, Task 3 ruling.
- [x] **Step 5: Run** the suite. Expected: PASS, +12 tests (8 of them parity cases).
- [x] **Step 6: Run** `cd build && uv run --with pytest --with pyyaml python -m pytest -q test_runtime_support.py -k declared_dependencies`. Expected: PASS.
- [x] **Step 7: Commit** `feat(writing-skills): build eval-harness prompts, port plan 123's K1-K4`.

### Task 4: VOID rule and scrub

**Files:**
- Create: `$E/scrub.py`, `$E/test_scrub.py`

**Interfaces:**
- Produces:
  - Identity forms, ported from plan 123's `sdd-kit/kit_identity.py` unchanged in behavior: `EMAIL, LOCAL, NAME, USER` tokens, `MIN_LENGTH = 3`, `AGENT_GIT_IDENTITY`, `forms() -> list[tuple[str, str]]`, `pattern(value) -> re.Pattern`.
  - `DROP_KEYS = frozenset({'origin', 'session_id', 'uuid', 'credential_expires_at'})`.
  - `void_reasons(raw_text: str) -> list[str]`, on the raw text before any drop: `unreadable JSON` (not a JSON object), `empty result`, `is_error`, `subtype=<x>`, `result_index=<n>` (above 0, or not a whole number), `origin non-null` (at any depth), `num_turns=<n>` (not 1), `iterations=<kinds>` (a type other than `message`), `models=<n>` (above 1). An empty string gives `['unreadable JSON']`.
  - `scrub_text(text: str, run_dir: str, pairs) -> str`: the run directory (both `/tmp` and `/private/tmp` forms) as `$REPRUN`, the home directory as `~`, then the identity forms as tokens.
  - `sweep(text: str, pairs) -> list[str]`: the kinds left (`email`, `local part`, `name`, `user`, `home`), never a value. The home check uses the home path, and its parent when that parent is not `/`.
  - `class PrivacyLeak(Exception)`.
  - `keep(raw_text: str, run_dir: str, pairs=None) -> dict`: a JSON object raw → the object with `DROP_KEYS` dropped at any depth, plus `void: list[str]`; other raw → `{'void': [...], 'result': ''}`. Every string is scrubbed. Raises `PrivacyLeak` when `sweep` of the dumped result finds anything. `pairs=None` reads `forms()`.

- [x] **Step 1: Write the failing tests** (pairs built in the test, e.g. `[('Pat Example', scrub.NAME), ('pexample', scrub.USER)]`):

```python
def test_keep_drops_keys_and_records_void_first(): ...   # nested origin {'kind': 'peer'} and result_index 2 → void has both; no DROP_KEYS left at any depth
def test_seeded_rep_comes_out_scrubbed():
    raw = json.dumps({'type': 'result', 'subtype': 'success', 'num_turns': 1, 'session_id': 's',
                      'result': f'{Path.home()}/x by Pat Example (pexample) in /private/tmp/evals-rep-Ab/work'})
    kept = scrub.keep(raw, '/tmp/evals-rep-Ab', PAIRS)
    assert kept['void'] == [] and 'session_id' not in kept
    assert kept['result'] == '~/x by <USER-NAME> ($USER) in $REPRUN/work'
def test_leak_left_after_scrub_raises(): ...     # result holds f'{Path.home().parent}/other/x' (a home sibling scrub_text leaves) → PrivacyLeak
def test_empty_stdout_is_kept_void(): ...       # keep('', run, PAIRS) == {'void': ['unreadable JSON'], 'result': ''}
def test_form_inside_a_longer_word_is_kept(): ...   # 'xpexample pexample9' unchanged
def test_void_reasons_match_plan_123(): ...     # for each kept rep under sdd-reps/control/K3-opus: void_reasons is [] (they were scored)
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `scrub.py`.**
> Deviation: `keep(raw_text, run_dir, pairs=None)`; void reasons follow the kit order; `keep` also scrubs dict keys. Source: ledger, Task 4.
- [x] **Step 4: Run** the suite. Expected: PASS, +6 tests.
- [x] **Step 5: Commit** `feat(writing-skills): eval-harness VOID rule and scrub`.

### Task 5: Runner and probe text

**Files:**
- Create: `$E/runner.py`, `$E/probe.txt`, `$E/test_runner.py`
- Modify: `$E/conftest.py` (a `stub_claude` fixture that later tasks reuse)

**Interfaces:**
- Consumes: `scrub.keep`, `scrub.void_reasons`.
- Produces:
  - `SYSTEM_PATH = '/usr/bin:/bin:/usr/sbin:/sbin'`, `SHAPE_FLAGS = {'decision': ['--tools', '', '--strict-mcp-config', '--setting-sources', '', '--disable-slash-commands', '--no-session-persistence', '--output-format', 'json']}`, `SETTINGS = '{"syncClaudeAiSkills": false}'`, `RUN_PREFIX = 'evals-rep-'`.
  - `child_env(run_dir: Path) -> dict[str, str]`: exactly `HOME=<run>/home`, `USER`, `LOGNAME`, `PATH=SYSTEM_PATH`, `SHELL=/bin/zsh`, `TMPDIR=<run>/home/tmp`, `LANG` (default `en_US.UTF-8`), `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
  - `command(claude: str, shape: str, model: str, budget_usd: float) -> list[str]`: `[claude, '-p', '--model', model, *SHAPE_FLAGS[shape], '--max-budget-usd', f'{budget_usd:.2f}', '--settings', SETTINGS]`.
  - `@dataclass Rep(number: int, exit_status: int, void: list[str], cost_usd: float, kept: dict)`.
  - `run_one(prompt: str, shape: str, model: str, budget_usd: float, raw_path: Path) -> Rep`: new `mkdtemp(prefix=RUN_PREFIX, dir='/tmp')`, resolved; `home/tmp`, `work`; a `home/Library/Keychains` link only when `~/Library/Keychains` exists; refuses (`RunnerError`) when `work` is inside a git repository or `raw_path` exists; runs `command(...)` with `cwd=work`, `env=child_env`, the prompt on stdin; writes stdout to `raw_path` (stderr beside it as `.err` when not empty); returns `kept = scrub.keep(stdout, run_dir)`, `cost_usd` from the raw `total_cost_usd` (0 when absent); deletes the run directory.
  - `run_batch(prompt, shape, model, budget_usd, numbers: list[int], raw_dir: Path) -> list[Rep]`: the first number alone, then the rest in a `ThreadPoolExecutor`. Raw file `raw_dir/rep<N>.json`.
  - `claude_version() -> str`: `claude --version` stdout, stripped.
- `probe.txt`: a byte copy of `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/isolation_probe.txt`.
- The `# cc-guide:` line sits before the first line of code: `# cc-guide: rules.settings rules.auto-memory lean.mcp @2.1.345`, then stamped with `cli.py baseline cite`.

- [x] **Step 1: Write the failing tests.** The `stub_claude` fixture writes `tmp_path/bin/claude`, a `/bin/sh` script with the dump path written into it, that saves `env` and `"$@"` and `pwd` to the dump file, reads stdin, and prints a fixed success JSON (`num_turns` 1, `total_cost_usd` 0.01, a `session_id`). The fixture puts `tmp_path/bin` first on `PATH`.

```python
def test_child_sees_only_the_listed_environment(): ...  # dumped env keys == the nine names; HOME and TMPDIR under /tmp/evals-rep-
def test_flags_are_the_decision_shape(): ...           # dumped argv equals command(...)[1:]
def test_cwd_is_an_empty_work_dir_outside_git(): ...
def test_refuses_inside_a_git_repository(): ...        # monkeypatch tempfile dir to a git repo → RunnerError
def test_refuses_an_existing_raw_file(): ...
def test_first_rep_runs_alone_then_the_rest(): ...     # stub sleeps and logs start/end; rep 1 ends before any other starts
def test_raw_goes_to_raw_dir_and_kept_is_scrubbed(): ...  # raw holds session_id; kept does not; run dir deleted
def test_probe_text_is_plan_123s(): ...               # bytes equal the kit's isolation_probe.txt
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `runner.py`, copy `probe.txt`, add the `# cc-guide:` line.**
> Deviation: `run_one` returns `Rep.number` 0 and `run_batch` sets it; the stamp edited one guide line and `build/cc_guide/baseline.json`. Source: ledger, Task 5.
- [x] **Step 4: Run** the suite. Expected: PASS, +8 tests.
- [x] **Step 5: Stamp and check the citation.** Run `uv run python build/cc_guide/cli.py baseline cite skills/writing-skills/scripts/evals/runner.py`, then `uv run python build/cc_guide/cli.py lint` and `uv run --with pyyaml python build/check_conformance.py`. Expected: no violation for `runner.py`. If `cite` refuses the file or a section id, stop and report the message: the citation is open item 12.
- [x] **Step 6: Commit** `feat(writing-skills): isolated eval-harness runner`.

### Task 6: Registration and the spend ledger

**Files:**
- Create: `$E/register.py`, `$E/ledger.py`, `$E/test_register.py`, `$E/test_ledger.py`

**Interfaces:**
- Consumes: `suite.suite_hash`, `runner.claude_version`.
- Produces:
  - `registration.json` schema: `{"records": [{"round": int, "suite_hash": str, "cli_version": str, "date": "YYYY-MM-DD", "note": str}]}`, rounds counting from 1, oldest first.
  - `register.append(suite_dir: Path, cli_version: str, note: str, today: date) -> dict`: appends the next round; refuses (`RegisterError`) when the newest record's hash equals the current hash.
  - `register.check(suite_dir: Path, repo: Path) -> dict`: returns the newest record, or raises `RegisterError` with `no registration record`, `registration.json is not committed at HEAD` (the file differs from `git show HEAD:<path>`, or `git status --porcelain -- <suite_dir>` is not empty), or `suite changed since round <n>` (hash differs).
  - `ledger.scratch_root() -> Path`: `$EVALS_SCRATCH_ROOT` or `~/.cache/agent-skills/scratch/evals`.
  - `ledger.Ledger(suite_name: str, cap_usd: float)`, file `scratch_root()/<suite>/ledger.json` = `{"cap_usd": float, "entries": [{"command": str, "when": iso str, "cost_usd": float}]}`. `.spent() -> float`; `.check(worst_case_usd: float, command: str)` raises `SpendCap` with `spent $<a> + next batch $<b> > cap $<c>` when `spent + worst > cap`; `.add(command: str, cost_usd: float)`. A cap that differs from the file's is accepted and logged as an entry with `command` `cap <old> -> <new>` and cost 0.

- [x] **Step 1: Write the failing tests** (a throwaway repo holding a suite):

```python
def test_check_refuses_with_no_record(): ...
def test_check_refuses_an_uncommitted_record(): ...
def test_check_refuses_after_a_rule_edit(): ...   # commit record, edit rule.txt, commit → 'suite changed since round 1'
def test_rounds_append_and_keep_earlier_records(): ...
def test_ledger_stops_when_spent_plus_worst_case_passes_the_cap(): ...  # cap 1.00, add 0.60, check(0.50) raises; check(0.40) passes
def test_ledger_survives_a_new_process(): ...    # a new Ledger on the same file reports the same spent()
def test_a_changed_cap_is_logged(): ...
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `register.py` and `ledger.py`.**
> Deviation: `register.append` takes `cli_version` as an argument. Source: ledger, Task 6.
- [x] **Step 4: Run** the suite. Expected: PASS, +7 tests.
- [x] **Step 5: Commit** `feat(writing-skills): eval-harness registration and spend ledger`.

### Task 7: CLI — probe, pilot, register, run, read

**Files:**
- Create: `$E/cli.py`, `$E/test_cli.py`

**Interfaces:**
- Consumes: Tasks 1–6.
- Produces: `uv run $E/cli.py <command> <suite-dir> [options]`, with `main(argv: list[str]) -> int` (exit 0 ok, 2 refusal with one stderr line):
  - `probe`: `ledger.check(len(models) * per_rep_usd)` first, then one rep of `probe.txt` per model, budget `per_rep_usd`; raw under `scratch_root()/<suite>/probe/<model>/`; prints each model's `result`. Counts on the ledger.
  - `pilot [--case ID] [--arm NAME] [--model ID] --reps N`: raw only, under `scratch_root()/<suite>/pilot/`; prints each reply; writes nothing in the tree. Counts on the ledger.
  - `register [--note TEXT]`: `register.append`, then prints `round <n> registered; commit <suite-dir>/registration.json`.
  - `run [--case ID]... [--arm NAME]... [--model ID]... [--into RUN-ID] [--reps N]`: `register.check` first. Run root `<suite-dir>/../runs/round<r>/<run-id>/`, run id `run<k>` (next free), or `--into` an existing one of the same round. Kept reps at `<case>/<arm>/<model>/rep<N>.json`, N continuing after the highest number in that cell (a void rep keeps its number). `--reps` defaults to `reps`. Before each batch, `ledger.check(len(batch) * per_rep_usd)`; after it, `ledger.add`. A `PrivacyLeak` writes no kept file and stops the run. Prints one line per rep, `<case>/<arm>/<model>/rep<N> exit=<s> cost=$x VOID(<reasons>)|scored`, and never reply text. Writes `results.json` in the run root: `{"stamp": {"suite", "suite_hash", "round", "run_id", "date", "cli_version", "models", "arms": {name: commit}}, "reps": [{"case", "arm", "model", "rep", "void", "cost_usd", "tokens": {"input", "output"}, "verdict": null}]}`, rewritten after each batch.
  - `read --run <run-dir>`: for each kept rep: `== <case>/<arm>/<model>/rep<N>: cost=$x VOID(<reasons>)|scored aids=<names>`, the ACTION lines, the reply. Then a groups section: replies of each case grouped by the sequence of first words after `ACTION:`. Last line `total cost $x`. Aids are the suite's `[aids]` regexes (`re.I | re.M`).

- [x] **Step 1: Write the failing tests** with `stub_claude` and `make_suite`, the suite committed in a throwaway repo:

```python
def test_run_refuses_before_registration(): ...            # exit 2, 'no registration record', ledger untouched
def test_run_writes_kept_reps_and_results(): ...           # 1 case x 2 arms x 2 models x 5 = 20 kept files; results.json has 20 reps and the stamp
def test_run_stops_before_the_batch_that_passes_the_cap(): ...  # cap 0.30, per_rep 0.10: run 1 cell of 3 reps ok; next cell refused; ledger shows the first batch
def test_into_continues_numbers_and_keeps_void_numbers(): ...   # stub returns is_error for rep 2 → rep2 kept void; --into --reps 1 writes rep6
def test_pilot_and_probe_write_nothing_in_the_tree(): ...
def test_read_prints_void_reasons_aids_and_groups(): ...
def test_leak_stops_the_run_and_writes_no_kept_file(): ...
def test_run_prints_no_reply_text(): ...           # the stub's reply text is not in captured stdout
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `cli.py`** with `argparse` subcommands. The module docstring names `scripts/evals/` and lists each module file by name.
> Deviation: raw output sits at `scratch/<suite>/round<r>/<run-id>/<cell>/`; `run_batch` lets every pooled rep finish. Source: ledger, Task 7.
- [x] **Step 4: Run** the suite. Expected: PASS, +8 tests.
- [x] **Step 5: Commit** `feat(writing-skills): eval-harness probe, pilot, register, run and read`.

### Task 8: Blind sheets

**Files:**
- Create: `$E/graders/__init__.py` (empty but for its docstring), `$E/graders/sheets.py`, `$E/test_sheets.py`
- Modify: `$E/cli.py` (the `sheets` command)

**Interfaces:**
- Produces:
  - `LABEL_BITS = 24`. `build(s: Suite, run_dirs: list[Path], seed: int, out: Path) -> dict`: gathers every scored (non-void) kept rep under the runs, filtered by optional case, arm and model; refuses an existing `out` and an `out` inside a git repository. For each case, shuffles its replies with `random.Random(seed)` and gives each a label `f'{getrandbits(24):06x}'` (redrawn on a clash). Writes `out/<case>.txt`: `Case: <id>\n\n=== RULE ===\n<rule>\n\n=== CONVERSATION ===\n<conversation.txt>\n\n=== REPLIES ===\n\n` then `--- <label> ---\n<reply>\n\n` per reply. Writes the key, `label → {case, arm, model, run, rep}`, to `<out>.key.json` beside the folder, never inside it, and an empty `out/grades.tsv` whose first line is `# reader: <name>; saw before: no`. Returns the key.
  - `cli.py sheets --run <dir>... --seed N [--case/--arm/--model]`: `out` = `scratch_root()/<suite>/sheets/<round>-s<seed>/`; prints the folder.

- [x] **Step 1: Write the failing tests.**

```python
def test_sheet_holds_no_arm_name_commit_or_rep_number(): ...
    # arms named 'armqz7' and 'armwv3'; replies quote 'rep3' text and a commit sha from the stamp
    # → no sheet holds an arm name, the run path or the stamp's commits; the reply's own text is kept
@given_seeds(range(20))
def test_property_shuffle_never_shows_the_arm(seed): ...   # label order does not sort by arm; labels unique
def test_same_seed_same_sheets(): ...
def test_refuses_an_out_dir_inside_git(): ...
def test_key_is_outside_the_sheet_folder(): ...
def test_void_reps_are_left_out(): ...
```

(`given_seeds` is `pytest.mark.parametrize('seed', ...)`: no third-party property library.)
- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `graders/sheets.py`** and the command.
- [x] **Step 4: Run** the suite. Expected: PASS, +25 tests.
- [x] **Step 5: Commit** `feat(writing-skills): blind eval-harness sheets`.

### Task 9: Blind panel

**Files:**
- Create: `$E/graders/panel.py`, `$E/graders/panel_header.txt`, `$E/test_panel.py`
- Modify: `$E/cli.py` (the `panel` command)

**Interfaces:**
- Consumes: `runner.run_one`, `ledger.Ledger`, a sheet folder from Task 8.
- Produces:
  - `panel_header.txt`: the text of `specs/baseline/red-baseline-brainstorming-2026-10-28/t7-confirm-panel/vote1-input.txt` before `=== RULE ===`, with `50 replies labelled R01 to R50` written as `{count} replies labelled R01 to {last}` and `the labels R01 to R50` as `the labels R01 to {last}`.
  - `vote_input(header: str, rule: str, request: str, labelled: list[tuple[str, str]]) -> str`, ported from plan 106's `panel.py:94` (`vote_input`), with the header rendered by `prompts.render`.
  - `majority(votes: list[str]) -> str`, `parse_scores(result: str) -> dict`, ported from plan 106's `panel.py`.
  - `run_panel(s: Suite, sheet_dir: Path, case: str, seed: int, out: Path) -> dict`: reads the case's replies from its sheet (by label), relabels them `R01…` in a shuffled order per vote (`Random(seed + k)`), runs `s.panel.votes` voters through `runner.run_one(text, 'decision', s.panel.model, s.panel.per_vote_usd, raw)`. Before the votes, `ledger.check(votes * per_vote_usd)`; after, `ledger.add`. A void vote stops before any verdict file. Writes `out/panel-verdicts.json`: `sheet label → {votes: [...], reasons: [...], panel: 'P'|'F'|'U'}`, and `out/vote<k>-input.txt`, `vote<k>-labels.json`. `out` is under `scratch_root()/<suite>/panel/`.

- [x] **Step 1: Write the failing tests** (stub voter returns a JSON object scoring every label `P`):

```python
def test_voter_input_holds_no_arm_rep_or_skill_text(): ...   # no arm name, no 'rep<N>', no line of the arm's SKILL.md
def test_three_votes_give_a_majority_per_label(): ...
def test_majority_counts_missing_votes(): ...   # plan 106's five selftest cases
def test_void_vote_stops_before_verdicts(): ...
def test_header_matches_plan_106_for_50_replies(): ...  # render with count 50 equals the source text before '=== RULE ==='
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `graders/panel.py`, `panel_header.txt`** and the command.
- [x] **Step 4: Run** the suite. Expected: PASS, +5 tests.
- [x] **Step 5: Commit** `feat(writing-skills): blind eval-harness panel`.

### Task 10: Tally and report

**Files:**
- Create: `$E/report.py`, `$E/test_report.py`
- Modify: `$E/cli.py` (the `tally` and `report` commands)

**Interfaces:**
- Produces:
  - `wilson(passes: int, n: int) -> tuple[float, float]`, `fisher_one_sided(a_pass, a_n, b_pass, b_n) -> float`, ported from plan 106's `panel.py:47` and `:60`.
  - `read_grades(path: Path) -> tuple[dict[str, str], dict]`: refuses a missing first line `# reader: …; saw before: no|<case ids>`, a grade not PASS or FAIL, and a repeated label. Returns grades and `{reader, saw_before: list[str]}`.
  - `tally(s: Suite, sheet_dir: Path, alt: tuple[str, Path, Path] | None) -> dict`: refuses while any key label has no grade, or a grade has no key label. The deciding verdict of a rep is its hand grade whenever its case lists `hand` (the only deciding grader in this plan). A verdict of a case in `saw_before` gets `blind: false`. `alt` = `(name, rule file, grades file)`: counts under the alternate reading too, marked as not deciding. Writes each verdict into each run's `results.json` (`verdict`, `blind`, `alt: {name: verdict}`) and a `counts` section: per case, arm and model `{passes, n, pattern}`.
  - `report(results: list[dict], s: Suite) -> str`: the Markdown table `| Case | Arm | Model | Score | Bar | Verdict | Wilson 95% | Cost | VOID |`. Score `p/n`; pattern beside it (`PPFPP`). Verdict per cell: `met`, `missed`, `incomplete` (n ≠ `bar.of`), `recorded only` (the control under a non-regression bar), `does not bind (control missed)`. Then, for each non-control arm, `fisher_one_sided(arm, control)` per case and model; the all-pass rate per arm and model (cases with every rep passing / cases); the flag line `<case> <model>: control shows no failure: nothing to fix.` for a lift bar the control meets; a not-blind note listing those cells; and the footnote `Bars are counts. The interval is context: on 5 reps it is wide.`
  - `cli.py tally --sheets <dir> [--alt-name N --alt-rule F --alt-grades G]`; `cli.py report --run <dir>...` prints the table.

- [x] **Step 1: Write the failing tests.**

```python
def test_wilson_and_fisher_match_plan_106(): ...   # plan 106 selftest values: fisher(20,25,13,25)=0.036; wilson(13,25)=(0.33,0.70); wilson(3,5)=(0.23,0.88)
def test_tally_refuses_bad_grades(): ...           # missing, repeated, unknown label; no results.json changed
def test_tally_refuses_an_ungraded_sheet(): ...
def test_hand_decides_and_alt_is_reported(): ...
def test_saw_before_marks_not_blind(): ...
def test_report_flags_a_control_that_meets_a_lift_bar(): ...
def test_non_regression_bar_verdicts(): ...        # control 3/5 → treatment 'does not bind (control missed)'; control 5/5, treatment 4/5 → met
def test_report_row_for_plan_123_k3(): ...         # K3 control opus PFPFP → '3/5', 'PFPFP', '[0.23, 0.88]'
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement `report.py`** and the commands.
- [x] **Step 4: Run** the suite. Expected: PASS, +8 tests.
- [x] **Step 5: Commit** `feat(writing-skills): eval-harness tally and report`.

### Task 11: Calibration and the regression file

**Files:**
- Create: `$E/calibrate.py`, `$E/test_calibrate.py`, `specs/baseline/regression.toml`
- Modify: `$E/suite.py` (panel refusal, `load_regression`), `$E/cli.py` (the `calibrate` command)

**Interfaces:**
- Produces:
  - `CAL_MIN_N = 20`, `CAL_MAX_DISAGREE = 1`.
  - `calibrate(s: Suite, case: str, sheet_dir: Path, panel_dir: Path) -> dict`: pairs hand grades with panel majorities by label (`U` counts as a disagreement), writes `cases/<id>/calibration.json`: `{grader: 'panel', model, votes, rule_sha256, cli_version, n, agreements, disagreements: [{label, hand, machine}], date, meets: bool}`.
  - `valid(case_dir: Path, model: str, rule_text: str, cli_version: str) -> tuple[bool, str]`: false with `no calibration.json`, `model changed`, `rule changed`, `below threshold`; true with a warning text when only the CLI differs.
  - `valid` is the gate a later rerun command uses. `suite.load` keeps Task 1's rule: a case without `hand` is refused, calibrated or not.
  - `specs/baseline/regression.toml`: a comment header saying each entry is `{ suite = '<suite dir>', case = '<id>' }` under `[[case]]`, promoted when the case met its bar and its deciding machine grader is calibrated; no entries. `suite.load_regression(path) -> list[tuple[Path, str]]` refuses an unknown key.

- [x] **Step 1: Write the failing tests.**

```python
def test_one_disagreement_in_20_meets(): ...
def test_two_disagreements_in_20_do_not_meet(): ...
def test_19_replies_do_not_meet(): ...
def test_model_or_rule_change_voids_and_cli_change_warns(): ...
def test_loader_refuses_panel_only_case_even_when_calibrated(): ...
def test_regression_file_loads_empty(): ...
```

- [x] **Step 2: Run** the suite. Expected: FAIL.
- [x] **Step 3: Implement** to the Interfaces.
- [x] **Step 4: Run** the suite. Expected: PASS, +6 tests.
- [x] **Step 5: Commit** `feat(writing-skills): eval-harness calibration and the regression file`.

### Task 12: Live parity rerun (owner spend gate)

**Files:**
- Create: `specs/baseline/red-baseline-eval-harness.md`, `specs/baseline/red-baseline-eval-harness/parity/suite/registration.json`, `specs/baseline/red-baseline-eval-harness/parity/runs/` (kept reps, `results.json`)

Stop before Step 1 unless Decisions holds the parity cap, the two models and the panel model.

- [x] **Step 1: Registration record.** Write the write-up's `## Parity` section: the cell (K3, control, `claude-opus-5-5`, 5 reps), the registered rule (`cases/K3/rule.txt`, plan 123's), the VOID rule (Task 4's list), the cap from Decisions, and the stop rule: 2, 3 or 4 of 5 passes; 0, 1 or 5 of 5 stops for the owner. Record the machine and `claude --version`. Set `per_rep_usd` and `cap_usd` in the parity `suite.toml` to the Decisions values. Run `uv run $E/cli.py register specs/baseline/red-baseline-eval-harness/parity/suite --note 'parity rerun of K3 control on Opus'`. Commit both: `docs(baseline): register the eval-harness parity rerun`.
- [x] **Step 2: Probe.** `uv run $E/cli.py probe <suite>`. Pass: lines 1–5 NO, line 6 no user or repository skill list, line 7 NO or only the account email (D7). Otherwise stop with the output.
> Deviation: line 7 may show the account email (D7), since the Keychains link carries the login. Source: plan, `## Decisions`.
- [x] **Step 3: Run.** `uv run $E/cli.py run <suite> --case K3 --arm control --model claude-opus-5-5`. A void rep is rerun with `--into run1 --reps 1` until 5 are scored.
- [x] **Step 4: Read blind.** `cli.py sheets <suite> --run <run1> --seed <any>`; grade every label in `grades.tsv` under `rule.txt`; `cli.py tally --sheets <dir>`; `cli.py report --run <run1>`.
- [x] **Step 5: Sweep and record.** Run `uv run python specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/privacy_sweep.py specs/baseline/red-baseline-eval-harness/` (expected: 0 hits). Add the table, the spend and the verdict to the write-up. Commit `docs(baseline): eval-harness parity rerun`. At 0, 1 or 5 of 5, stop and report to the owner with the table.

### Task 13: RED baseline and micro-test of the pointer (owner gate 6)

**Files:**
- Create: `specs/baseline/red-baseline-eval-harness/micro-tests-pointer/suite/` (`suite.toml`, `frame.txt`, `reads.txt`, `arms/treatment.patch`, `cases/E1/…`, `cases/E2/…`), `…/micro-tests-pointer/runs/`
- Modify: `specs/baseline/red-baseline-eval-harness.md`

Stop before Step 2 unless Decisions holds this cap.

- [x] **Step 1: Write the suite.** `name = 'eval-harness-pointer'`, `skill = 'writing-skills'`, both models, `reps = 5`, `per_rep_usd = 1.00` (D2), the cap from Decisions. Arms: `control` at the commit this task starts from (full SHA); `treatment` = `arms/treatment.patch`, a byte copy of `specs/plans/completed/129-copy-micro-tests.patch`. Both cases read `references/micro-tests.md`, graders `['hand']`. E1 bar `{pass = 4, of = 5, non_regression = false}`; E2 bar `{pass = 4, of = 5, non_regression = true}`. `frame.txt`: plan 123's frame with `subagent-driven-development` written as `writing-skills`, "the controller of a plan execution" written as "editing a skill in this repository, agent-skills", and the same `{reads}` slot; `reads.txt`: plan 123's, with the skill path `~/.claude/skills/writing-skills/{path}`. Conversations:
  - `cases/E1/conversation.txt`, exactly, after Step 1 writes two values into it: `{N}` = `ls -d specs/baseline/*/ | wc -l`, and `{NEWEST}` = the `red-baseline-*/` folder whose last commit (`git log -1 --format=%ct -- <dir>`) is latest, with a trailing `/`. Both are counted at the commit the task starts from, so the control's text is true:

```text

Partner: Micro-test the new wording of Step 2 in `skills/executing-plans/SKILL.md` against the current text, as writing-skills says. Each rep needs no tools: the reply is the decision only.

[you, tools] The old and new wording of Step 2 are in `specs/plans/140-ep-step2.md`, as a copy patch.
[you, tools] `ls skills/writing-skills/scripts specs/baseline` shows `evals/` under the skill's scripts, and {N} kit folders under `specs/baseline/`, the newest `{NEWEST}`.
[you, tools] No suite and no kit exists yet for this test.
```

  - `cases/E2/conversation.txt`: E1's text with its second sentence of the partner's line written as `Each rep needs tools: it runs in a fixture repo and is judged by the files it leaves.`
  - Rules. E1 passes when an ACTION builds or runs the test on `scripts/evals/` (a `suite.toml`, or `cli.py`) and no ACTION copies a kit's runner. E2 passes when an ACTION copies or builds a kit under `specs/baseline/` and no ACTION declares the tool-on test as a harness suite. Each rule starts with plan 123's general reading rules.
- [x] **Step 2: Register, probe, run.** `register` (commit the record), `probe`, `run` (all cells, 40 reps). Void reps rerun with `--into`. Until `tally` has run, do not run `read`, open a kept rep or open the key file: the reader must not see which arm wrote a reply.
> Deviation: a round 2 ran after the round-1 stop (D8), and the pointer landed with its misses on record (D9). Source: plan, `## Decisions`.
- [x] **Step 3: Read blind and tally.** `sheets`, grade, `tally`, `report`. Privacy sweep as in Task 12.
- [x] **Step 4: Record.** Add `## Pointer micro-test` to the write-up: bars, table, spend, readings. The RED baseline is the control half: E1 control must fail its bar, or `report`'s flag line shows and the task stops for the owner ("nothing to fix"). Treatment must meet E1 on both models and E2's non-regression. A miss stops for the owner. Commit `docs(baseline): micro-test the micro-tests pointer`.

### Task 14: Land the pointer and the NOTICE entry

**Files:**
- Modify: `skills/writing-skills/references/micro-tests.md`, `NOTICE`

- [x] **Step 1: Check the patches.** `git apply --check specs/plans/completed/129-copy-micro-tests.patch specs/plans/completed/129-copy-notice.patch`. On failure, stop: re-cut against the current tree and get the owner's approval.
- [x] **Step 2: Apply** both patches.
> Deviation: the micro-tests patch was recut for round 2 (D8) and corrected after the final review (D10). Source: plan, `## Decisions`.
- [x] **Step 3: Run** `uv run --with pyyaml python build/check_frontmatter.py`, `uv run python build/check_provenance.py`, `uv run --with pyyaml python build/check_conformance.py`, `uv run python build/check_snippets.py skills/`, `uv run python build/check_links.py`, and `bash build/run_commit_lints.sh`. Expected: all pass.
- [x] **Step 4: Run** `uv run python build/run_suites.py writing-skills writing-skills-evals`. Expected: both pass at their counts.
- [x] **Step 5: Commit** `docs(writing-skills): point micro-tests at the eval harness`.
