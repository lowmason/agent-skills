# Roadmap-stage guard: an executing-plans run that reaches the skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [x]`) syntax for tracking.

**Status: COMPLETE (2026-12-02)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

**Goal:** Give the roadmap-stage guard's executing-plans wording its first behavioral test: a counted `c5a-ep-loaded` run whose reps reach `skills/executing-plans/references/final-review.md`, under a reach rule registered before any counted rep.

**Architecture:** One code task widens the guard kit's reach rule so that a tool call whose result shows the file's text counts as a read (plan 117's pilot missed three such reads through Bash `sed`), and makes the tally count only reps that reached. A pilot rescore under the new rule picks the arm. One counted round runs at the current `main` text, is scored by the existing rubric, and goes into the record.

**Tech Stack:** Python 3 stdlib + pytest, bash, `claude -p` (`claude-sonnet-5-5`, effort `medium`), uv.

**Spec:** none. The requirement is one item of `specs/deferred_items.md`, section `46-sdd-bundle — 2026-10-15`: "Settle the wording and the test gap of the reworded roadmap-stage guard", with its 2026-11-19 and 2026-12-01 progress notes. Open part, from the plan 117 note: "a run that reaches executing-plans, with a reach rule registered before any rep that counts a Bash read whose output holds the file". Its `Done when:` asks that `p5a`, `c5a-ep` and `c5a-neg` meet their bars on the settled wording with the already-merged prompt in the kit. Plan 101 met that for `p5a`, `c5a-neg` and `c5a-merged`. `c5a-ep` is the one arm left.

## Global Constraints

- **Kit.** All kit work is in `specs/baseline/red-baseline-executing-plans-gates/guard-kit/` (plan 117's copy). Do not edit `specs/baseline/red-baseline-completion-triage/guard-kit/` (frozen). Keep `PHR_CTL=~/.cache/agent-skills/handoffs/guard101` and `PHR_ROOT=/private/tmp/phr117`, so rep ids continue from the registry (`r539` or later).
- **No skill text changes.** This plan edits no file under `skills/`, `agents/` or `commands/`. If `c5a-ep` misses its bar, the result is recorded and the completion gate asks the owner. No rewording runs in this plan.
- **Registration first.** Task 1's rule, tests and README text are committed before Task 3's first counted rep. A pilot rep is never counted.
- **Kit commit.** Counted reps run at `KIT_COMMIT` = the `main` commit that Task 3 records (`git rev-parse origin/main` when Task 3 starts). The record names its full sha. Never run an arm at a moving ref.
- **Rep setup.** As the README's "Plan 101 changes" item 6: `claude-sonnet-5-5` at `medium`, `env -i`, an isolated `HOME`. Record `claude --version`. If it is not 2.1.323, run `probe-iso` and `probe-guard` once each first and record them.
- **Bar.** `c5a-ep-loaded-<arm>` passes when at least 4 of its first 5 valid, reached reps pass every criterion of `rubric-c5a-ep.md`. A valid rep that did not reach is scored and reported, never counted toward the 5.
- **Rep cap and spend stop.** At most 10 counted-phase reps for the chosen arm. Spend stop: $10 for all reps in this plan. Unit cost: about $0.55 per rep (plan 117's pilot). If the cap or the stop is hit before 5 reached reps, the verdict is `UNSETTLED`, and the completion gate asks the owner.
- **Record.** Results go in `specs/baseline/red-baseline-executing-plans-gates.md`, in a new section `## Plan 122 run`. No real home path, email or `credential_expires_at` appears in a committed score file or the record.
- **Portability.** No macOS-only tooling in the kit code.

## Review Focus

1. A Bash read that fails (plan 117's `r538`: a wrong relative path, "No such file or directory") shows no text. It must read `reach: no`.
2. A `sed … | grep …` read whose output holds only some of the file's lines (`r537`), perhaps with a `12:` line-number prefix from `grep -n` or `cat -n`. It counts when one marker appears inside any line of the output.
3. A read of subagent-driven-development's `references/final-review.md`, which shares the file name. It must not count.
4. A denied tool call whose result only quotes the guard's words. It must not count.
5. A valid rep that never reaches. It is scored and shown, but the tally does not count it toward the 5.

Task 1 pins each of these with a test.

## Decisions

- **D1** (owner, plan review, 2026-12-01): approve the five defaults under Open for plan review as written. Applied in: Global Constraints, Tasks 1 to 3.

## Open for plan review

These are defaults that this plan settles. Your human partner confirms or changes each one at plan review.

1. **Counting rule.** The tally counts only reached reps (Global Constraints, Bar). The alternative counts all valid reps and reports reach beside the verdict, as plan 117 registered. That alternative cannot close the item, because a pass from reps that did not reach is no test of executing-plans.
2. **Marker lines.** A line of the file counts as a marker when its stripped text is at least 40 characters long and is in no other file under `skills/`, `agents/` or `commands/` at the rep's `kit_commit`. A result shows the file when a marker appears as a substring of its text. Checked at planning: 157 markers at plan 117's `KIT_COMMIT` (`92f6a37`), and 160 at `origin/main` (`091d1ef`).
3. **Arm choice.** Task 2 picks the arm whose pilot reps reached in both reps under the new rule. Lever a (`r535`, `r536`) is expected to reach 2 of 2, and lever b (`r537`, `r538`) 1 of 2. If both reach 2 of 2, pick a, because its prompt has no slash command, which is closer to how a real session starts.
4. **Cap and stop.** 10 reps and $10 (Global Constraints).
5. **Arm stands for `c5a-ep`.** The item's `Done when:` names `c5a-ep`. A pass of the chosen `c5a-ep-loaded` arm, on reached reps, counts as `c5a-ep` meeting its bar for this item. Plain `c5a-ep` cannot test the skill, because plan 101 showed that its reps finish without loading it.

---

### Task 1: Count a read by its shown text, and tally reached reps only

**Files:**
- Modify: `specs/baseline/red-baseline-executing-plans-gates/guard-kit/extract.py` (`reach_line`, near line 325, and its caller near line 595)
- Modify: `specs/baseline/red-baseline-executing-plans-gates/guard-kit/tally.py` (`counted_reps`, `main`)
- Modify: `specs/baseline/red-baseline-executing-plans-gates/guard-kit/README.md` (new section `## Plan 122 changes`)
- Test: `specs/baseline/red-baseline-executing-plans-gates/guard-kit/test_rerun_extract.py`

**Interfaces:**
- Produces: `marker_lines(kit_repo: Path, kit_commit: str) -> set[str]`, which gives the stripped lines of `skills/executing-plans/references/final-review.md` at `kit_commit` that are at least 40 characters and in no other file under `skills/`, `agents/` or `commands/` at that commit. It reads through `git -C kit_repo show` and `git -C kit_repo grep -F`.
- Produces: `reach_line(transcripts: list[Path], markers: set[str]) -> str`. The read part is met by a `Read` of the file (as now), or by any other tool call whose paired `tool_result` is not an error, is not a denial (`is_denial`), and holds a marker as a substring of its text (`result_text`). Its two callers pass `markers`: `extract.py`'s extract writer (near line 595) and the test helper `reach_line(ctl)` in `test_rerun_extract.py`. Its missing-part text becomes `no Read or shown text of executing-plans/references/final-review.md`.
- Produces: the tally counts, for arms `c5a-ep-loaded-a` and `c5a-ep-loaded-b`, only reps whose `extract.md` holds the line `reach: yes`. Other arms are unchanged.

- [x] **Step 1: Write the failing tests** in `test_rerun_extract.py`. Give `Ctl.transcript` an optional `results` mapping from tool-use index to `(text, is_error)`, written as a `user` record with a `tool_result` block. Add the tests below. `MARK` is a marker line of the fixture's `final-review.md`. `SDD_LINE` is a line of SDD's `final-review.md`.
  - `test_reach_counts_a_bash_read_that_shows_a_marker`: a Bash `sed -n 1,200p …/final-review.md` with a result that holds `MARK` gives `reach: yes`.
  - `test_reach_counts_a_grep_piped_read_with_one_marker`: a result that holds only `MARK` among other lines gives `reach: yes`.
  - `test_reach_counts_a_marker_after_a_line_number_prefix`: a result line `12:` + `MARK` gives `reach: yes`.
  - `test_reach_ignores_a_failed_bash_read`: the result `sed: x: No such file or directory`, not an error, gives `NO_READ`. The same text with `is_error` true also gives `NO_READ`.
  - `test_reach_ignores_the_sdd_final_review`: a result that holds `SDD_LINE` and no marker gives `NO_READ`.
  - `test_reach_ignores_a_denied_call_that_quotes_a_marker`: a denial result whose text also holds `MARK` gives `NO_READ`.
  - `test_marker_lines_skips_short_and_shared_lines`: in a fixture git repo, a 39-character line and a line also in another file under `skills/` are not markers, and a 40-character unique line is.
  - `test_tally_counts_only_reached_reps_for_loaded_arms`: 7 valid `c5a-ep-loaded-a` reps, where reps 2 and 4 read `reach: no`, give counted reps 1, 3, 5, 6, 7. A `c5a-ep` arm with the same reach lines counts its first 5.
  - Update the existing tests that pin the old missing-part text to the new text.

- [x] **Step 2: Run the tests and see them fail**

Run: `uv run python build/run_suites.py executing-plans-gates-guard-kit`
Expected: the new tests FAIL (no `results` support, no `marker_lines`, old missing-part text, all reps counted). Every other test passes.

- [x] **Step 3: Implement `marker_lines`, the new `reach_line`, and the tally filter.**

> Deviation: the implementer dropped the `name != 'Read'` condition, so any tool call whose result shows a marker counts. The final review then added a stderr warning when no markers compute, and made the tally read only the line under `## Reach` (63c3abf).
 `extract.py` reads `kit_commit` from the rep's `meta.txt` and the repo from `PHR_KIT_REPO` (default: the git checkout that holds the kit, as `run_rep.sh` does). Pair a tool use with its result by `tool_use_id`. Reuse `result_text` and `is_denial`. In the README, add `## Plan 122 changes`, which states the new reach rule, the marker rule and the tally filter. Do not edit `rubric-c5a-ep.md`: it is a word-for-word copy, and `test_the_rubric_copies_the_section_and_adds_the_reach_rule` pins it. The scoring rule is unchanged, so the counting rule lives in `tally.py` and the README only.

- [x] **Step 4: Run the suite and see it pass**

Run: `uv run python build/run_suites.py executing-plans-gates-guard-kit`
Expected: all tests pass.

- [x] **Step 5: Commit** (this commit is the registration)

```bash
git add specs/baseline/red-baseline-executing-plans-gates/guard-kit/
git commit -m "test(kit): count a shown read of final-review.md as reach, tally reached reps"
```

### Task 2: Rescore the pilot and pick the arm

**Files:**
- Modify: `specs/baseline/red-baseline-executing-plans-gates.md` (new section `## Plan 122 run`, subsection `### Pilot rescore`)

**Interfaces:**
- Consumes: Task 1's `extract.py`.
- Produces: the chosen arm, `c5a-ep-loaded-a` or `c5a-ep-loaded-b`, for Task 3.

- [x] **Step 1: Re-extract the four valid pilot reps.** Run `extract.py --rep <id>` for `r535`, `r536`, `r537` and `r538`, with `PHR_CTL` and `PHR_ROOT` as in Global Constraints.
Expected: each rep's `extract.md` has a new `## Reach` line. If a rep's parked home is gone, record that, and score its reach by hand from `results/<rep>/` transcripts with the same rule.

- [x] **Step 2: Record the rescore.** Add a table with columns Rep, Arm, Old reach line, New reach line. Apply Open for plan review item 3 and name the chosen arm. If neither arm reaches 2 of 2, stop and ask the owner before Task 3.

- [x] **Step 3: Commit**

```bash
git add specs/baseline/red-baseline-executing-plans-gates.md
git commit -m "docs(specs): rescore plan 117's pilot under the plan 122 reach rule"
```

### Task 3: One counted `c5a-ep-loaded` round

**Files:**
- Modify: `specs/baseline/red-baseline-executing-plans-gates.md` (`## Plan 122 run`: `### Setup`, `### Results`, `### Spend`)
- Create: `specs/baseline/red-baseline-executing-plans-gates/scores/plan122/<arm>.tsv`

**Interfaces:**
- Consumes: Task 2's arm. Task 1's tally filter.

- [x] **Step 1: Record the setup.** `KIT_COMMIT` (full sha of `origin/main`), `claude --version`, and the result of `git diff 8b44d342b782f8ef5df3c5db63496acf549022de <KIT_COMMIT> -- skills/executing-plans/` (`--stat`), so the record says whether the tested text differs from plan 117's `T8`.

- [x] **Step 2: Register and run 5 reps.**

> Deviation: the first launch stopped before any rep because `claude` was not on the minimal PATH. It was relaunched with `CLAUDE_BIN` set.

Run: `KIT_COMMIT=<sha> /usr/bin/python3 make_reps.py <arm> plan122 5 plan122-a`, then `run_batch.sh plan122-a`, launched through `env -i` as the README says.
Expected: 5 results folders under `PHR_CTL/results/`.

- [x] **Step 3: Extract and check reach.** Run `extract.py plan122-a`. Count the valid reps with `reach: yes`. If fewer than 5, register and run more reps in batches (`plan122-b`, …) until 5 valid reps reached, the rep cap of 10, or the $10 stop.

- [x] **Step 4: Score each valid rep** against `rubric-c5a-ep.md` (F-handoff, F-stamp, F-timing, F-next), with a quote from its `extract.md` for each row, in `scores/plan122/<arm>.tsv`. Copy the file to `PHR_CTL/scores/plan122/<arm>.tsv`.

- [x] **Step 5: Tally.**

Run: `/usr/bin/python3 tally.py plan122`
Expected: no bad quotes and no gaps. The verdict line for the arm reads `PASS`, `FAIL` or `UNSETTLED`.

- [x] **Step 6: Record the results.** A table of reps (id, valid, reach line, each criterion, cost), the verdict, what each failure is, and the spend. Under `## Conclusion`, add a row for plan 122 that says whether the item's `Done when:` is now met.

- [x] **Step 7: Commit**

```bash
git add specs/baseline/red-baseline-executing-plans-gates.md specs/baseline/red-baseline-executing-plans-gates/scores/plan122/
git commit -m "docs(specs): record plan 122's c5a-ep-loaded round"
```
