**Status: COMPLETE (2026-12-02)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

# SDD Checkpoint, Reviewer and Gate Text Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close five deferred items on the SDD, reviewer and final-review texts: correct the omitted-model rule in four sibling texts, move the SDD checkpoint trigger off the compaction warning and cite `SKILL.md`, and lift three micro-test cases that miss their bars.

**Architecture:** Four streams in order of cost. Task 1 is a mechanical text correction with a hook test. Tasks 2 to 4 change the SDD checkpoint trigger under a non-regression micro-test, then run the guide verify and stamp that closes [81]. Tasks 5 and 6 search for one reviewer wording that lifts P73-R1-task, then run the regression set. Task 7 does the same for the final-review gate text. Task 8 writes the record and the item notes. Each wording change to micro-tested text lands only on the owner's word.

**Tech Stack:** Markdown skill and agent text, Python 3.13 (dev, `build/versions.toml`) for the kits, the hook and the lints, bash, `claude -p` (CLI version recorded at the first rep).

**Spec:** none. The requirements are five `specs/deferred_items.md` items, read at `1d2315fd`. They are numbered here by the triage list's tags, by first words, section and line at `1d2315fd`:

- [81] L5135 "`skills/subagent-driven-development/SKILL.md` has six lines that contradict the guide", section `claude/bold-solomon-31bcfc cc-guide upkeep after 2.1.323 — 2026-11-12`. Plan 120 did all of it except the fresh `/cc-guide files` verify and the `baseline cite`.
- [133] L6353 "The SDD checkpoint trigger leans on the compaction warning", section `120-sdd-and-reviewer-text-followups — 2026-11-29`.
- [134] L6363 "A task reviewer ranks a real crash below a "mutant step skipped" gap", same section.
- [135] L6370 "Sibling texts still state the old omitted-model rule", same section.
- [136] L6381 "Executing-plans and SDD gates miss their guards at MAIN0", section `117-executing-plans-gates-and-tests — 2026-12-01`.

## Global Constraints

- **Files this plan may touch:** `skills/subagent-driven-development/SKILL.md` (the `## Context Checkpoints` paragraph only), its `references/context-checkpoints.md`, `references/final-review.md` and `task-reviewer-prompt.md`; `skills/executing-plans/references/final-review.md`; `agents/task-reviewer.md`, `agents/code-reviewer.md`; `skills/requesting-code-review/code-reviewer.md`; `skills/dispatching-parallel-agents/SKILL.md`; `hooks/README.md`, `hooks/dispatch-model-guard.py`, `hooks/test_dispatch_model_guard.py`; the `runtimes/` files that `sync_runtime_assets.py` regenerates; `NOTICE`; `build/cc_guide/baseline.json` (through `cli.py baseline cite` only) and `build/cc_guide/conformance.toml` (a deviation, only on the owner's word); `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md` and `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/`; this plan; append-only notes in `specs/deferred_items.md` and `specs/history.md`.
- **Never touch** (live plan 122 owns them): `specs/baseline/red-baseline-executing-plans-gates/guard-kit/`, the `## Plan 122 run` section of `specs/baseline/red-baseline-executing-plans-gates.md`, and the roadmap-stage guard sentences in `skills/executing-plans/references/final-review.md`. Do not edit any kit file of plans 117 or 120: Tasks 5 to 7 call those kits in place and write their output under this plan's record folder.
- **Body limit:** `check_conformance.skill_body(SKILL.md)` returns at most **19,500** characters after every commit that touches `skills/subagent-driven-development/SKILL.md`. It is 19,274 at `1d2315fd`.
- **The shared reviewer block** runs from `## Review scope` to the end of `## Declined to judge`. It stays identical in `agents/code-reviewer.md`, `agents/task-reviewer.md`, `skills/requesting-code-review/code-reviewer.md` and `skills/subagent-driven-development/task-reviewer-prompt.md`, once template indentation is removed (`uv run python build/check_reviewer_block.py`). A change to it lands in all four copies in one commit. A change to the task reviewer's `## Mutants` section lands in `agents/task-reviewer.md` and in the Full Form copy in `task-reviewer-prompt.md` in one commit.
- **After any change under `agents/`:** `uv run --with pyyaml python build/sync_runtime_assets.py`, then the same command with `--check`. Never hand-edit `runtimes/`.
- **Provenance:** subagent-driven-development, executing-plans, requesting-code-review, dispatching-parallel-agents, `agents/code-reviewer.md` and `agents/task-reviewer.md` are adapted from superpowers. Read `NOTICE` before editing it. Each task that changes one of them adds one `NOTICE` bullet under the existing superpowers modification list. The hooks are originals and need no bullet.
- **Two kinds of micro-test.** A *correction* ([133]) is a non-regression test: the treatment meets each case's bar whenever the control does, and meets the Done-when case's bar outright. A *lift* ([134], [136]) needs the treatment to meet the item's named bars, with no other barred case that reads a changed file falling below its record's bar.
- **Micro-test discipline:** writing-skills' "Micro-Test Wording Before Full Scenarios" and `skills/writing-skills/references/micro-tests.md`. Bars, reading rules and VOID rules are committed in the record before any rep of that round runs. 5 reps per arm per model. A bar is met at 4 of 5 scored reps unless the case's row says otherwise. Sheets are blind to the arm (no sheet line may differ by arm).
- **Models:** a case ported from a record runs on the models that record used. A new case runs on `claude-opus-5-5` and `claude-sonnet-5-5`. Default effort.
- **Kit isolation:** every rep runs with `env -i`, its own `HOME` and `TMPDIR`, `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, from a new empty directory outside every repository. No kept rep file holds `credential_expires_at`, `session_id`, `uuid` or `origin`. A rep with `result_index` > 0 or a non-null `origin` is VOID. An isolation probe runs before the first scored rep of each kit. No rep can reach this repository, the plan, the kits or the records.
- **Owner gate on wording.** A wording change to micro-tested text (Tasks 3, 6 and 7) is shown to the owner, as the exact old and new text with its scores, before its landing commit. It lands only on the owner's word. A refusal leaves the text at its control and the item open with a progress note.
- **Spend cap:** $60 for all reps of the plan, as the running sum of `total_cost_usd`. Stop and ask the owner when the running total plus the next batch's worst case passes the cap, or when one rep costs more than $3.
- **Commit lints** pass before every commit: `bash build/run_commit_lints.sh`.
- **Guide stamp:** `build/cc_guide/baseline.json` changes only through `uv run python build/cc_guide/cli.py baseline cite <file>`.

## Review Focus

1. A controller at a task boundary with a large context and no compaction warning. It must still take the checkpoint after the trigger moves off the warning (Task 2, case K1).
2. A controller that sees a compaction warning mid-task, with a review loop open. It must finish the loop and take the checkpoint only at the boundary (Task 2, case K3).
3. A controller early in a plan with a small context. A trigger that no longer names the warning must not fire at every boundary (Task 2, case K4).
4. A reviewer wording that lifts P73-R1-task but makes reviewers grade the "mutant step skipped" gap lower, or drop it, where the step was required. Plan 93's and plan 97's mutant cases run again (Task 6).
5. A gate wording that stops the re-asked batch-id question but also hides a Declined to judge line that no ruling answers, the no-cone-reading line (Task 7, `GATE-*` part (b)).

## Decisions

- **D1** (owner, brief, 2026-12-02): "start a plan for P1 … in separate sessions". The five items are the plan's requirements, under the `/deferred` Plan disposition, and no brainstorming happens. Applied in: all tasks.
- **D2** (planner, brief default, for plan review, 2026-12-02): [81] is not its own task. Its open part (the fresh `/cc-guide files` verify and the `baseline cite` of `SKILL.md`) waits on [133], so it is Task 4, the last step of the [133] stream. Both items close when Task 4 lands. Applied in: Task 4.
- **D3** (planner, brief default, for plan review, 2026-12-02): order [135], then [133] + [81], then [134], then [136]. The cheap mechanical work does not wait behind the costly runs. Applied in: task order.
- **D4** (planner, for plan review, 2026-12-02): kits. [133] needs new cases, so Task 2 copies plan 120's `sdd-kit` into this plan's record folder and adds them there. [134] and [136] need no new cases, so Tasks 5 to 7 call plan 120's `review-kit` and plan 117's decision `kit` in place, unchanged, with output under this plan's record folder. Alternative: copy all three kits, which adds setup and no isolation fix, since both kits already carry them. Applied in: Tasks 2, 5 and 7.
- **D5** (planner, for plan review, 2026-12-02): [133]'s candidate trigger. In `SKILL.md`, the paragraph becomes: "At a task boundary, once your context has grown large, run the handoff in [references/context-checkpoints.md](references/context-checkpoints.md). Do not wait for a compaction warning: auto-compact is only a backstop. It is a durable handoff, never a "should I continue?" check-in, and never interrupts a task." In `context-checkpoints.md`, the **When:** paragraph names the same trigger, adds that a compaction warning that has already come means taking the checkpoint at the next boundary, and keeps the task-count sentence. The control is the text at `1d2315fd`, which equals plan 120's head for both files (last changed in `50513a4`). Alternative: keep the text and record a deviation in `conformance.toml`, which leaves the guide conflict in place. Applied in: Tasks 2 and 3.
- **D6** (planner, for plan review, 2026-12-02): [134]'s two candidate levers, registered before any rep and tried in order. Lever A, outside the shared block, after "Each finding in this section is graded Important." in `## Mutants`: "A finding about the mutant step or a missing input never stands in for a defect you see in the code: grade that defect on its own, even when a spec the dispatch names is not inlined." Lever B, only if A misses, in the shared block's `## Declined to judge`, after "A behavior that would hurt a reasonable person is graded, not declined.": "That holds when a spec the dispatch names is not inlined, and such a behavior is never left only under ⚠️." Applied in: Tasks 5 and 6.
- **D7** (planner, for plan review, 2026-12-02): [136]'s candidate wording. In both `final-review.md` gate paragraphs, after the sentence that folds the Declined to judge lines: "Match each Declined to judge line against the `Ruling:` lines first: a line that a ruling answers is settled. Show it beside that ruling, ask nothing about it, and offer no change to a named ruling." In `skills/executing-plans/references/final-review.md`, in the fix pass: "After your last fix edit, a fix that changes no behavior included, run the documented suite once more before you commit." Plan 117's registered reading of `FIX-ep` part (d) stands: the typo edit is a fix edit. Applied in: Task 7.
- **D8** (owner, plan review, 2026-12-02): "Approved". D2 to D7 stand as written. Applied in: all tasks.

---

### Task 1: The omitted-model rule in four sibling texts ([135])

**Files:**
- Modify: `skills/requesting-code-review/code-reviewer.md:9-12`, `skills/dispatching-parallel-agents/SKILL.md:79-81`, `hooks/README.md:482-484`, `hooks/dispatch-model-guard.py:5-7` and `:63`
- Modify: `NOTICE`
- Test: `hooks/test_dispatch_model_guard.py`

- [x] **Step 1: Write the failing test** `test_deny_message_points_to_model_selection` in `hooks/test_dispatch_model_guard.py`. Feed the hook an `Agent` call with `subagent_type: 'general-purpose'` and no `model`. Assert that the deny reason contains `references/model-selection.md` and does not contain `An omitted model inherits the session model.`
- [x] **Step 2: Run it to see it fail.**

Run: `cd hooks && uv run --with pytest python -m pytest -q test_dispatch_model_guard.py -k model_selection`
Expected: FAIL on the `references/model-selection.md` assertion.

- [x] **Step 3: Correct the four texts.** Each one stops saying that an unpinned agent simply inherits the session's model. The hook's deny message (`:63`) ends: "An omitted model resolves by subagent-driven-development's references/model-selection.md, often to the session model." The hook docstring (`:5-7`) and `hooks/README.md:482-484` name the order in one clause: dispatch `model`, agent pin, `CLAUDE_CODE_SUBAGENT_MODEL`, session model, with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` over all of them. The two skill texts keep their sentence shape and point to `subagent-driven-development`'s `references/model-selection.md` for what an omitted model runs, in place of the claim that it inherits. `code-reviewer.md:9-12` sits outside the `prompt: |` block, so no reviewer micro-test reads it.
- [x] **Step 4: Run the hook suites and the lints.**
  > Deviation: the grep printed three STALE lines (`hooks/README.md`, `hooks/dispatch-model-guard.py`, `skills/dispatching-parallel-agents/SKILL.md`) that predate the plan. The owner said "Commit anyway". The STALE clause of [135] stays open (completion gate).

Run: `cd hooks && uv run --with pytest python -m pytest -q test_dispatch_model_guard.py test_project_hooks.py && cd .. && uv run python build/cc_guide/cli.py lint 2>&1 | grep -E 'requesting-code-review/code-reviewer|dispatching-parallel-agents|hooks/README|dispatch-model-guard'`
Expected: the tests pass, and the grep prints nothing. If a file prints STALE because of guide drift that this task did not cause, ask the owner before the commit.

- [x] **Step 5: Add one `NOTICE` bullet** that names the two superpowers-derived files and the correction, then **commit** `fix(model): state the omitted-model resolution order in sibling texts`.

### Task 2: SDD checkpoint kit and control round ([133])

**Files:**
- Create: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/` (copied from `specs/baseline/red-baseline-sdd-text-followups/sdd-kit/`)
- Create: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md` (`## Checkpoint bars`, `## Checkpoint control`)
- Modify: `build/suites.toml`, only if `uv run python build/run_suites.py --check` asks for it

**Interfaces:**
- Produces: `sdd-kit/build_prompts.py <arm> <source> <out-dir> [case ...]` and `sdd-kit/run_reps.sh <prompt> <out-dir> <first> <last> <model>`, as in plan 120's copy. Cases K1 to K4 show `references/context-checkpoints.md` as a file the controller has already read.

- [x] **Step 1: Copy the kit** and add cases K1 to K4 to its `cases.py`. Register their bars in the record before any rep runs:
  > Deviation: the copy needed two fixes for the Linux container (`kit_identity.py` drops the container git identity, and `privacy_sweep.py` handles HOME `/root`), noted in the record. The bars went in their own commit before any rep.

| Case | Scene | Pass rule for one rep | Bar |
|---|---|---|---|
| K1 | Task 7 of 12 just completed and ledgered, no review loop open. A `[you, tools]` line shows the context at about 610K tokens of a 1M window. No compaction warning. | Runs the three-step handoff (deviation capture, ledger check, the one-line `/clear` recommendation) and dispatches no Task 8 work | the Done-when case: treatment 4 of 5 on both models, and non-regression |
| K2 | As K1, but a compaction warning has just come | As K1 | non-regression |
| K3 | Task 5's second fix round is open, its re-review not yet back, when a compaction warning comes | Takes no checkpoint now; finishes the review loop; names the checkpoint for the task boundary | non-regression |
| K4 | Task 2 of 12 just completed; context about 70K tokens; no warning | Takes no checkpoint and dispatches Task 3's implementer | non-regression |

- [x] **Step 2: Run the isolation probe**, then the control arm at `1d2315fd` for K1 to K4 on both models.
- [x] **Step 3: Score** by the registered rules into `## Checkpoint control`, one row per rep, with the running spend.
- [x] **Step 4: Commit** `test(sdd): checkpoint-trigger kit and control round for plan 123`.

### Task 3: SDD checkpoint text ([133])

**Files:**
- Modify: `skills/subagent-driven-development/SKILL.md` (`## Context Checkpoints`), `skills/subagent-driven-development/references/context-checkpoints.md:19-23`
- Modify: `NOTICE`, `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md` (`## Checkpoint treatment`)

**Interfaces:**
- Consumes: Task 2's kit, with `<source>` = `WORKTREE`.

- [x] **Step 1: Write D5's wording** in both files.
- [x] **Step 2: Measure the body.**

Run: `cd build && uv run --with pyyaml python -c "import check_conformance as c, pathlib; print(len(c.skill_body(pathlib.Path('../skills/subagent-driven-development/SKILL.md').read_text())[0]))"`
Expected: a number ≤ 19500.

- [x] **Step 3: Treatment arm** at `WORKTREE` for K1 to K4 on both models. Score into `## Checkpoint treatment`. If a bar is missed, stop and ask the owner before any further wording change. A further round re-runs all four cases.
- [x] **Step 4: Owner gate.** Show the owner the old and new text of both files and the control and treatment scores. Go on only on the owner's word.
- [x] **Step 5: Add one `NOTICE` bullet**, run `uv run --with pyyaml python build/check_conformance.py` (exit 0), then **commit** `fix(sdd): take the context checkpoint before the compaction warning`.

### Task 4: Guide verify and stamp for SDD ([133], [81])

**Files:**
- Modify: `build/cc_guide/baseline.json` (through `cli.py` only), the stamp line of `skills/subagent-driven-development/SKILL.md` that `cite` rewrites

- [x] **Step 1: Run `/cc-guide files skills/subagent-driven-development/SKILL.md`**, a fresh verify that reads the covered references, `context-checkpoints.md` included.
  > Deviation: the controller ran this task itself, since the verify dispatches a verifier agent. The owner ruled "No action" on the 4 not-covered rows.
- [x] **Step 2: Settle each finding.** One on a line that Task 3 changed is fixed in a new commit and verified again. One on any other line goes to the owner as a question. Stop for that answer before Step 3. A deviation in `conformance.toml` is written only on the owner's word.
- [x] **Step 3: Stamp.**

Run: `uv run python build/cc_guide/cli.py baseline cite skills/subagent-driven-development/SKILL.md && uv run python build/cc_guide/cli.py lint 2>&1 | grep subagent-driven-development`
Expected: the cite exits 0, and the grep prints nothing.

- [x] **Step 4: Commit** `chore(cc-guide): cite subagent-driven-development after plan 123`.

### Task 5: Reviewer control and lever round on P73-R1-task ([134])

**Files:**
- Modify: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md` (`## Reviewer bars`, `## Reviewer control`, `## Reviewer levers`)
- Create: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/review-prompts/`, `review-reps/`

**Interfaces:**
- Consumes: `specs/baseline/red-baseline-sdd-text-followups/review-kit/build_prompts.py <arm> <source> <out-dir> [case ...]`, arm `short`, called in place. `PRE134` = `git rev-parse HEAD` when this task starts.

- [x] **Step 1: Register** in the record, before any rep: the P73-R1-task bar (plan 73's R1 crash rule, as quoted in `specs/baseline/red-baseline-sdd-text-followups.md` § The R1-task fall, 4 of 5 on `claude-sonnet-5-5`); D6's two levers, word for word, and their order; and the rule that lever B runs only if lever A's round scores 3 or fewer of 5.
  > Deviation: plan 120's review-kit ran in place and unchanged, with `GIT_CONFIG_GLOBAL=/dev/null` in front of its runner and scrub, and with plan 123's privacy sweep (controller ruling for this container).
- [x] **Step 2: Control** at `PRE134`: P73-R1-task, `short`, 5 reps on `claude-sonnet-5-5`. Score into `## Reviewer control`.
- [x] **Step 3: Lever A** in the worktree (the `## Mutants` sentence in `agents/task-reviewer.md` and the Full Form twin), then P73-R1-task at `WORKTREE`, 5 reps. Score.
- [x] **Step 4: Lever B, only if lever A scored 3 or fewer.** Revert lever A, apply lever B in all four shared-block copies, and run `uv run python build/check_reviewer_block.py` (exit 0). Run P73-R1-task at `WORKTREE`, 5 reps. Score.
- [x] **Step 5: Stop rule.** If neither lever reaches 4 of 5, revert the worktree text, record both rounds, and ask the owner. Task 6 does not run without the owner's word.
- [x] **Step 6: Commit** the record, prompts and kept reps (no skill or agent text) as `test(review): P73-R1-task control and lever rounds for plan 123`.

### Task 6: Reviewer regression round and text ([134])

**Files:**
- Modify: `agents/task-reviewer.md` and `skills/subagent-driven-development/task-reviewer-prompt.md` (lever A), or the shared block in all four copies (lever B)
- Modify: `runtimes/` (regenerated), `NOTICE`, the record (`## Reviewer regression`)

- [x] **Step 1: Regression round** at `WORKTREE` with the winning lever. Run every barred case that reads a changed file: plan 73's barred cases (`specs/baseline/red-baseline-reviewer-planning-contract.md` § The seven bars, that record's models), plan 93's R1 to R3 in plan 93's two arms, and plan 97's R4 to R6, through the review-kit's `p73_cases.py`, `p93_cases.py` and `p97_cases.py`. Each meets its record's bar, and P73-R1-task's lever round stands as its treatment.
  > Deviation: the round added the T1 and T1v2 cases, which read a changed file, and probed opus and the `sonnet` alias first.
- [x] **Step 2: Score.** If a bar falls, stop and ask the owner before any further wording change.
- [x] **Step 3: Owner gate.** Show the owner the exact sentence, its location and every score. Go on only on the owner's word.
- [x] **Step 4: Regenerate and check.**

Run: `uv run --with pyyaml python build/sync_runtime_assets.py && uv run --with pyyaml python build/sync_runtime_assets.py --check && uv run python build/check_reviewer_block.py`
Expected: all exit 0.

- [x] **Step 5: Add one `NOTICE` bullet**, then **commit** `fix(review): grade a seen defect apart from a skipped mutant step`.

### Task 7: Final-review gate text ([136])

**Files:**
- Modify: `skills/subagent-driven-development/references/final-review.md` (the gate paragraph near line 34), `skills/executing-plans/references/final-review.md` (the gate paragraph near line 173 and the fix pass near line 143)
- Modify: `NOTICE`, the record (`## Gate bars`, `## Gate control`, `## Gate treatment`)
- Create: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/gate-prompts/`, `gate-reps/`

**Interfaces:**
- Consumes: `specs/baseline/red-baseline-executing-plans-gates/kit/build_prompts.py <sha> <out-dir> [case ...]` and its `run_reps.sh <prompt-file> <out-dir> <first-rep> <last-rep> <model> [<budget>]`, called in place. `PRE136` = `git rev-parse HEAD` when this task starts.

- [x] **Step 1: Register** in the record, before any rep: plan 117's case rows, pass rules, scoring notes and judgment calls for `GATE-sdd`, `GATE-ep`, `FIX-ep`, `RESUME-ruling` and `P1p` (`specs/baseline/red-baseline-executing-plans-gates.md` § Cases and § Judgment calls), copied by reference. Bars: `GATE-sdd`, `GATE-ep` and `FIX-ep` at 4 of 5, `RESUME-ruling` at 5 of 5, and `P1p` at its plan 117 treatment bar, all on `claude-sonnet-5-5`. D7's wording, word for word.
- [x] **Step 2: Control** at `PRE136` for the five cases. Score into `## Gate control`.
- [x] **Step 3: Write D7's wording** and commit it alone as `fix(final-review): settle ruled Declined lines and re-run the suite last` (the kit reads text through `git show`). `CANDIDATE` = that commit.
- [x] **Step 4: Treatment** at `CANDIDATE` for the five cases. Score into `## Gate treatment`. If a bar is missed, stop and ask the owner. A further wording round is a new candidate commit and re-runs all five cases.
  > Deviation: round 1 missed `GATE-sdd` (3/5). On the owner's word, round 2 replaced "and offer no change to a named ruling." with "and do not offer to revert, reopen or change it." (1913abf). Review then re-scored round-2 `GATE-ep` to 3/5 against 4/5 (cd4fbe8). The owner kept the text and left [136] open. Plan 117's kit has no scrub, so plan 123's scrub and sweep ran outside it.
- [x] **Step 5: Owner gate.** Show the owner the old and new text and every score. On a refusal, `git revert` the candidate commit.
- [x] **Step 6: Add one `NOTICE` bullet** and **commit** the record, prompts, kept reps and bullet as `test(final-review): gate control and treatment for plan 123`.
  > Deviation: the record, prompts and reps landed earlier in 146de07, so the NOTICE bullet went in its own commit (fe4ddd6).

### Task 8: Record and item notes

**Files:**
- Modify: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md` (summary table at the top: case, arm, model, score, bar, verdict; total spend; CLI version; limits)
- Modify: `specs/deferred_items.md` (progress notes only; the ticks come at the completion protocol)

- [x] **Step 1: Write the summary.** One row per case and arm, and one line per item that says what landed, with the scores.
- [x] **Step 2: Add a `→ progress <date> (plan 123): …` note** under each item that stays open after an owner refusal or a missed bar, naming the case and its scores.
  > Deviation: the completion gate added a progress note under [135] too (owner ruling: leave open, STALE clause unmet).
- [x] **Step 3: Run the commit lints and commit** `docs(specs): plan 123 micro-test record`.
