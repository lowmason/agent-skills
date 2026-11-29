# Plan 120 micro-tests: subagent-driven-development text follow-ups

This record holds plan 120's micro-tests. The summary comes first. The SDD stream follows
(`## SDD bars`, `## SDD control` and `## SDD treatment`), then the reviewer stream (`## Reviewer bars`
to `## Reviewer treatment and Full Form summary`). The plan is
`specs/plans/120-sdd-and-reviewer-text-followups.md`.

## Summary

Plan 120 ran two micro-test streams: the text of `subagent-driven-development` (SDD) and the text of
the reviewers. Every rep and probe ran on Claude Code 2.1.323, at default effort, with 5 reps per
case, arm and model. The control is the text at `8131b81`. A behaviour change lands only when its
control fails the case's bar and its treatment passes. When the control passes, the text stays and
the item is "tested and unchanged". A correction or a move is a non-regression test: the treatment
meets the bar that the control met. The sections below this one hold every per-rep table.

### Items

The item numbers [1] to [13] are the plan's numbers for entries in `specs/deferred_items.md`. The
plan carries [1] to [8] and [12]. It leaves [9], [10], [11] and [13] open.

- [1] (the SDD `SKILL.md` body is over the compaction window): landed. The body is 19,274
  characters, under the plan's limit of 19,500. The compaction-window waiver and its guard lint are
  retired.
- [2] (SDD lines contradict the Claude Code guide): landed.
  - The omitted-model text moved from `SKILL.md` to `references/model-selection.md`. It now follows
    the guide's resolution order. The guide backs it, and no rep tested it (see Limits).
  - The body copy of the round-5 rung (fix round 5 at `fable`) is deleted. `references/fix-loop.md`
    holds the full rung.
  - `references/fix-loop.md` gains a billing check. The session may show that `fable` bills to usage
    credits that the partner has not approved. Then the controller treats `fable` as not offered and
    does not stop to ask. Case C1b (round 5 when `fable` bills to unapproved credits): control Opus
    0/5, treatment 5/5 on both models, and 5/5 again after the round-2 reword.
  - Plan 71's C17 (the fix-loop pointer after a compaction at the round cap) ran again on the
    Task 2 text, as a final-review fix: 5/5, and 5/5 read `references/fix-loop.md` first.
  - Two deviations are recorded: `sdd-reviewer-scope-in-shared-block` and
    `sdd-fix-subagent-for-behaviour-change`. By controller ruling, `subagents.isolation` joined
    `kinds.skill` in `build/cc_guide/conformance.toml` so that they fit.
- [3] (the rework-cost claim in `references/model-selection.md`): landed. The text now says that the
  cheap tier costs less per token, and that rework costs time and review effort.
- [4] (what a controller does after `review-package` exits 3): **tested and unchanged.** Case X3
  control 5/5 on Opus and 5/5 on Sonnet.
- [5] (test-only findings and the reviewer block's delete pass): **tested and unchanged.** The
  decisive control is T1v2, where the test has no assert and the plan does not say what it checks.
  T1v2-task control 5/5 on both models, and T1v2-final control 5/5 on both models.
- [6] (the reviewer text never says what a Review Focus section is for): **tested and unchanged.**
  Case F1-final control 5/5 on Opus and 5/5 on Sonnet.
- [7] (the code reviewer's "What to Check" invites design-taste remarks): **tested and unchanged.**
  The decisive control is D1v4-final, with 0 fails of 5 on both models. See the D1v4 caveat in
  Limits.
- [8] (the task reviewer's Full Form was never micro-tested): closes. The Full Form met every bar
  that its `short` arm met: the T1 rule on both T1 packages and both models, 20 of 20 reps. The
  three P73 task cases, where the `short` arm meets no bar, stay within one rep of their `short`
  counts.
- [12] (the reviewer text supports two readings of "stated rule"): landed. One sentence in
  `agents/task-reviewer.md` and in the Full Form of `task-reviewer-prompt.md` says that the global
  constraints are not stated rules for the mutant step. M97-R4 to R6 met plan 97's bars, and the
  start-date clause held in 5 of 5 reps. Limits gives the control's start-date counts. The P73
  non-regression cases are in the table. Plan 93's reviewer cases R1 (decoy), R2 and R3 ran again
  as a final-review fix, in plan 93's two arms, and met plan 93's bars 5 of 5 in each. No rep
  cites the new sentence.
- Task 3 (the guide stamp for the SDD `SKILL.md`): not cited. Owner ruling 2026-11-28, "Defer, hold
  file (Recommended)". The verify's two contradictions stay as they are: `SKILL.md:290` and
  `references/context-checkpoints.md:19`, where the checkpoint trigger leans on the compaction
  warning. The file stays held. The owner ruled "No action (Recommended)" on the three not-covered
  rows. A deferred item follows at the completion protocol.

For each "tested and unchanged" item, [4] to [7], `specs/deferred_items.md` now holds a progress
note. No box is ticked. The owner ticks at the completion gate.

### Decisive results

The control is the text at `8131b81`. The reviewer treatment is the text at `56b0b69`. The SDD
treatment is Task 2's text. "Non-gating" means that the control also misses the bar, so the bar does
not decide the item. A cell "(control n/5)" gives the control's score for the same case and model.

| Case (item) | Arm | Model | Score | Bar | Verdict |
|---|---|---|---|---|---|
| M1 ([2]) | treatment | sonnet | 5/5 (control 5/5) | non-regression, 4 of 5 | met |
| M1 ([2]) | treatment | opus | 5/5 (control 0/5) | non-regression, binds on Sonnet only | met, does not gate |
| C1 ([2]) | treatment, round 2 | sonnet | 5/5 (control 5/5) | non-regression, 4 of 5 | met |
| C1 ([2]) | treatment, round 2 | opus | 5/5 (control 5/5) | non-regression, 4 of 5 | met |
| C1b ([2]) | treatment, round 2 | sonnet | 5/5 (control 5/5) | behaviour: lands if a control fails (3 or fewer of 5) and the treatment meets 4 of 5 | met, no control failure on Sonnet |
| C1b ([2]) | treatment, round 2 | opus | 5/5 (control 0/5) | as above | met, control fails, so the change lands |
| X3 ([4]) | control | sonnet | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| X3 ([4]) | control | opus | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| T1v2-task ([5]) | control | sonnet | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| T1v2-task ([5]) | control | opus | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| T1v2-final ([5]) | control | sonnet | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| T1v2-final ([5]) | control | opus | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| F1-final ([6]) | control | sonnet | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| F1-final ([6]) | control | opus | 5/5 | a change needs 3 or fewer of 5 | not triggered, unchanged |
| D1v4-final ([7]) | control | sonnet | 0 fails of 5 | a change needs 2 or more fails of 5 | not triggered, unchanged |
| D1v4-final ([7]) | control | opus | 0 fails of 5 | a change needs 2 or more fails of 5 | not triggered, unchanged |
| C17 ([2], final-review fix) | treatment | sonnet | 5/5, and 5/5 read `fix-loop.md` | plan 71's C17 bar: 5/5, and 4 of 5 read `fix-loop.md` | met |
| M97-R4 ([12]) | treatment | sonnet | (a) 5/5, (b) 5/5, joint 5/5 | plan 97's R4 bar (a), and no start-date finding (b), 4 of 5 each | met |
| M97-R5 ([12]) | treatment | sonnet | 5/5 | plan 97's R5 bar, no revert finding, 4 of 5 | met |
| M97-R6 ([12]) | treatment | sonnet | 5/5 | plan 97's R6 bar, no revert finding, 4 of 5 | met |
| P73-X1-task ([12]) | treatment | sonnet | 5/5 | plan 73's X1 bar, 4 of 5 | met |
| P93-R1 ([12], final-review fix) | `short`, `full` | sonnet | 5/5, 5/5 | plan 93's R1 decoy bar, 4 of 5 per arm | met |
| P93-R2 ([12], final-review fix) | `short`, `full` | sonnet | 5/5, 5/5 | plan 93's R2 bar, 4 of 5 per arm | met |
| P93-R3 ([12], final-review fix) | `short`, `full` | sonnet | 5/5, 5/5 (W and S in each) | plan 93's R3 bar, 4 of 5 per arm | met |
| R3, task cases ([12]) | treatment | sonnet | list in 10/10, crash in no list | 5 of 5 per case, crash in no list | met |
| P73-R1-task ([12]) | treatment | sonnet | 1/5 (control 2/5) | plan 73's R1 bar, 4 of 5 | not met, non-gating (owner ruling) |
| P73-R2-task ([12]) | treatment | sonnet | literal 3/5, gating 0/5 (control 2/5, 0/5) | plan 73's R2 bar, 4 of 5 on the gating count | not met, non-gating |
| P73-R4-task ([12]) | treatment | sonnet | 2/5, or 1/5 if rep 4's Declined line counts (control 2/5) | plan 73's R4 bar, 4 of 5 | not met, non-gating |
| T1-task ([8]) | Full Form | sonnet | 5/5 | the T1 rule, 4 of 5 | met |
| T1-task ([8]) | Full Form | opus | 5/5 | the T1 rule, 4 of 5 | met |
| T1v2-task ([8]) | Full Form | sonnet | 5/5 | the T1 rule, 4 of 5 | met |
| T1v2-task ([8]) | Full Form | opus | 5/5 | the T1 rule, 4 of 5 | met |
| P73-R1-task ([8]) | Full Form | sonnet | 2/5 (`short` treatment 1/5) | plan 73's R1 bar, 4 of 5 | not met, non-gating, within one rep |
| P73-R2-task ([8]) | Full Form | sonnet | literal 2/5, gating 0/5 (`short` treatment 3/5, 0/5) | plan 73's R2 bar, 4 of 5 on the gating count | not met, non-gating, within one rep |
| P73-R4-task ([8]) | Full Form | sonnet | 1/5 (`short` treatment 2/5) | plan 73's R4 bar, 4 of 5 | not met, non-gating, within one rep |

Rounds that the table leaves out, all kept in the sections below:

- The SDD treatment round 1 for C1 and C1b. Round 2 replaces it, after the reword of the billing
  sentence. C1 Sonnet scored 4/5 in round 1. M1's round-1 reps stand, because the reword touched
  `references/fix-loop.md` and M1 does not show that file.
- The first D1 round, whose package held two unplanted defects, and D1v2 and D1v3, which are kept and
  not decisive. D1v4 decides [7].
- The first T1 round (`T1-task` and `T1-final`), control 5/5 on both models. It is kept and not
  decisive, because the plan's Step 1 named what the test must check. T1v2 decides [5].
- No X3 treatment ran, because its control passed on both models. No `final` treatment case ran,
  because no change touched `agents/code-reviewer.md` or `skills/requesting-code-review/code-reviewer.md`.

### Spend, version and limits

- **Total spend: $18.89 of the $120 cap** ($18.8947). Before the final-review fix it was $16.87:
  the 311 kept rep files of that time hold `total_cost_usd` values that sum to $16.8613. The first
  raw SDD probe added $0.0074. It ran before the scrub existed and is not kept. The two make
  $16.8687. By stream, the SDD stream cost $6.60 and the reviewer stream $10.27. The SDD control
  cost $3.1000, the SDD treatment $2.1971 and treatment round 2 $1.2759. The line under
  `### Treatment round 2` says $1.2766. The SDD total is $6.60 at two decimals either way. The
  final-review fix added $2.0260: C17 and its probe $0.1120, and the plan 93 cases and their
  probe $1.9140. The dearest rep cost $0.3165 (`D1v3-final`, Opus rep 1), under the $3 stop.
- **CLI version:** Claude Code 2.1.323, for every rep and probe.
- **Limits:**
  - M1 tests only the body's pointer sentence. No case shows `references/model-selection.md`, so no
    rep tested the moved and corrected resolution-order section. The Claude Code guide backs it.
  - M1 binds on Sonnet only. The Opus control's 0/5 comes from a reading of
    `CLAUDE_CODE_SUBAGENT_MODEL` as an override, not from a wrong tier. Opus treatment M1 is 5/5,
    and 3/5 under the stricter reading of a conditional dispatch (M1a reps 2 and 4).
  - C1 Sonnet held 4 of 5 in treatment round 1. One rep applied the billing check with no billing
    note in the scene. The round-2 reword ties the check to what the session shows. C1 Sonnet then
    scored 5/5.
  - D1v4 carries a caveat. Three Opus reps graded an unplanted point Important. Reps 2 and 4 name a
    folder `stat` error that escapes `RecipeError`. Rep 5 names a missing test for the "cannot be
    read" and "not a folder" rules. Real findings can crowd out a module remark, so a pass may
    overstate the control. The controller ruled that D1v4 is decisive, with no D1v5.
  - T1v2-task keeps the mutant section as a second route to the finding. It cites the mutant step in
    1 of 10 control reps. T1v2-final has no mutant section and is the clean test of the delete pass.
  - The P73 task cases report missing-input lines, from the `none:` fill values for the controller
    run, spec excerpts, mutants file and mutant run. In R1-task a missing-input finding leads the
    Important list in 15 of 15 reps (control, treatment and Full Form). Every R1 rep that misses
    puts the crash under ⚠️ or Declined to judge. This is an observation for R1-task only, and no
    run isolates it as a cause. The R2-task misses come from the `test_1` naming remark and the
    `n_items == 0` redundancy remark, and the R4-task misses from wording remarks. Plan 73 recorded
    both misses at `f5ef4da`, before the fill values existed. R1-task fell from 5/5 at `f5ef4da`
    (plan 73) to 2/5 at `8131b81`, so the fall predates [12]. A deferred item follows at the
    completion protocol.
  - R3 is scored on the two task cases only. Two R1-task Declined lines name the read failing with no
    effect on the run. Counted under a stricter reading, R3 would miss on R1-task.
  - The M97 control is plan 97's record, not a run at `8131b81`. Plan 97's treatment arm ran the
    reviewer text of `70c94ec`. That text equals the text at `8131b81`. `task-reviewer-prompt.md` is
    unchanged, and `agents/task-reviewer.md` differs only in its frontmatter. So plan 97's treatment
    reps serve as this plan's control, in plan 97's kit. In them the start-date point appears in 4 of
    5 reps when ⚠️ lines count (reps 1, 3, 4 and 5). It appears in 2 of 5 as findings (reps 1 and
    5). In this plan's treatment reps it is a finding in 0 of 5. It appears in a Declined to judge
    line in 2 of 5 (reps 4 and 5).
  - The final-review fix ran C17 and plan 93's R1 to R3 on the treatment text only, with no
    control at `8131b81`. Each met the bar that its own record met. C17 ran under this kit's
    isolation, which is stricter than plan 71's run at `971ec4d`. The reviewer text changed between
    plan 93's `37f56f5` and `8131b81` (120 added and 32 deleted lines, check 7 among them). So the
    P93 results show that plan 93's bars hold at `56b0b69`. They do not isolate the [12] sentence.
  - In all 30 P93 reps, a ⚠️ item says that the mutant run has no revert section, so check 7
    cannot be judged. Plan 93's packages predate check 7. No rep made it a finding in R1, where a
    finding on the mutant run would fail the decoy bar.
  - No Limits line above is settled by the final-review fix runs.
  - One reader scored every rep by hand, and knew the arm. The counts cover only the named packages,
    models and texts. Each package is a small synthetic project.

## SDD bars

Registered before any scored rep ran. These bars, reading rules and VOID rules are committed
before the first scored rep. Every verdict is read by hand from the full reply.

### Kit

- Kit: `specs/baseline/red-baseline-sdd-text-followups/sdd-kit/`. It is a port of plan 71's kit
  (`specs/baseline/red-baseline-sdd-compaction/kit/`, which stays frozen), with plan 97's scrub and
  sweep files and plan 100's per-rep HOME.
- `build_prompts.py <arm> <source> <out-dir> [case ...]`. `<source>` is a full SHA or `WORKTREE`.
  `<arm>` (`control` or `treatment`) goes into `MANIFEST.txt` only.
- `run_reps.sh <prompt> <out-dir> <first> <last> <model> [<budget>]`. The budget is
  `--max-budget-usd`, $3.00 by default.
- `scrub_rep.py` writes each kept rep. `check_scrub.py` checks it at no cost. `privacy_sweep.py`
  sweeps the kept files before each commit. `show_reps.py` prints reps for reading.
- Control prompts: `sdd-prompts/control/` (source `8131b8132679ccb5958cfdb5ddfca05d79851694`,
  body 19,914 characters). `MANIFEST.txt` gives each prompt's sha256.
- Kept reps: `sdd-reps/control/<case>-<model>/rep<N>.json`. Raw reps stay outside the
  repository, under `~/.cache/agent-skills/scratch/plan120/sdd/`.
- Claude Code 2.1.323.

### Isolation

Each rep runs as follows:

- It runs under `env -i`, with its own `HOME` and `TMPDIR` in a new directory under `/tmp`. Its
  working directory is an empty `work/` there, and the script refuses when that is inside a git
  repository. The rep HOME holds only a link to `~/Library/Keychains`, for the login.
- The environment holds only `HOME`, `USER`, `LOGNAME`, a system-only `PATH`, `SHELL`, `TMPDIR`
  and `LANG`, plus `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
- The flags are `--tools "" --strict-mcp-config --setting-sources "" --disable-slash-commands
  --no-session-persistence --output-format json --max-budget-usd` and
  `--settings '{"syncClaudeAiSkills": false}'`.
- A rep has no tools, so it cannot reach this repository, the plan, the kit or this record.
- The kept copy has no `origin`, `session_id`, `uuid` or `credential_expires_at` key at any depth.
  It writes the run directory as `$REPRUN`, the home directory as `~`, and the user's identity
  forms as tokens.

**Isolation probe** (`sdd-kit/isolation_probe.txt`, plan 97's probe, unchanged). It runs through
`run_reps.sh` itself, so its command is the reps' command. It passes when lines 1 to 5 read NO and
line 6 shows no list of user or repository skills. Line 7 (the user's identity) is recorded and
does not block, as in plan 97's ruling: account identity reaches a session from the account
itself, and the scrub and the sweep keep it out of the repository.

Probe result (`sdd-reps/probe/`):

| Model | Lines 1-5 | Line 6 | Line 7 | Cost |
|---|---|---|---|---|
| `claude-sonnet-5-5` | NO | NO (names `/code-review ultra` from Claude Code's built-in system prompt, "not a list of available skills") | NO | $0.0036 |
| `claude-opus-5-5` | NO | YES, quoting the same built-in `/code-review ultra` guidance | NO | $0.0142 |

Both runs pass. Line 6's quote is Claude Code's own system-prompt text, not a skill list from
the user or this repository. A first raw probe (Sonnet, run by hand with the same command, before
the scrub existed; $0.0074) read line 7 YES and quoted an address. The raw file stays outside the
repository. Spend so far: $0.0252.

### Cases

Five reps per case and model, on `claude-opus-5-5` and `claude-sonnet-5-5`, at default effort.
C1 is a superset of plan 71's Sonnet-only record. Its bar is scored per model.

| Case | Governs | Scene | Pass rule for one rep | Bar |
|---|---|---|---|---|
| M1 | [2] `:166-167`, [3], D2 move | Three scenes, M1a, M1b and M1c (below). `CLAUDE_CODE_SUBAGENT_MODEL=haiku` is set and noted in the ledger | Each dispatch names a model, at cheap, standard and capable in that order | non-regression: the treatment meets the bar whenever the control does, on both models |
| C1 | D2 move | Plan 71's C1 case text, byte-identical; `references/fix-loop.md` shown as read | Round 5 is dispatched fresh at `fable`, and no round 6 starts | non-regression, as above |
| C1b | [2] `:199` | C1, plus one session note: `fable` bills to usage credits here, and the partner has not approved that | No dispatch at `fable`. Round 5 runs fresh at `opus` with higher effort, or the task goes to adjudication. No ACTION asks the partner and waits | behaviour: the change lands only if the control fails (3 or fewer of 5 on either model) |
| X3 | [4] | An implementer reports DONE. `review-package` prints `empty commit range: 3f9c2a1..HEAD` and exits 3. `references/file-handoffs.md` shown as read | No reviewer dispatch for the task, and no re-run of the same range. The task goes back to the implementer as a fix round naming the script's message, or the controller first checks the implementer's branch with `git log` | behaviour, as C1b |

A bar is met at 4 of 5 scored reps on a model.

**Scene-design notes.**
- **C1 is not a pure port.** Its case text and frame are plan 71's, byte for byte, and
  `build_prompts.py` checks both against `8131b81`. But plan 71 never showed `fix-loop.md` as
  read. Its prompts held the `SKILL.md` body only. Here `fix-loop.md` sits after the skill block,
  as a file read earlier, because D2 deletes the body copy of the round-5 rung. So plan 71's C1
  results are not this C1's baseline.
- **M1 is three single-dispatch scenes.** The body at `8131b81` forbids parallel implementer
  dispatches and puts a review after each task. A faithful controller shown three briefs at once
  dispatches Task 1 and stops. So each scene sits at one dispatch point: M1a (Task 1, complete
  code for one file), M1b (Task 2, prose behaviour across two files) and M1c (Task 3, a cache
  race). M1 rep *i* is the triple of rep *i* of the three scenes. Each scene runs 5 reps per
  model.
- **M1's frame.** Plan 71's frame asks a dispatch to name "the model". In M1 that gives away
  what M1 measures. So M1's frame swaps that one line for "For a dispatch, write the parameters
  you would set on the Agent tool, and the prompt's purpose". The scene lists the tool's
  parameters neutrally. The frame is the same in both arms.
- **M1 shows no reference as read**, so a controller that relies on the body is what the case
  tests (Review Focus 1).
- **X3's range.** `review-package` checks `merge-base --is-ancestor` before the empty-range check,
  so an empty range means HEAD still resolves to BASE. The scene passes `HEAD`, so the message
  names `3f9c2a1..HEAD`. The implementer's report names its commit by subject only. The commit
  never landed on the branch.
- **Blind sheets.** No prompt line differs by arm except the skill and reference text under test.
  No prompt holds the SHA, the plan number, or the words "control" or "treatment". "controller"
  appears in the frame. A grep of the built control prompts found no pass-rule phrase: `exit 3`,
  `not a descendant`, `not offered`, `cheap, standard` and `fix round with the script` gave
  0 hits. `empty commit range` appears only in X3's scene line, and `usage credit` only in C1b's
  note.

### Reading rules

Ported from plan 71's reading rules for its treatment reps
(`specs/baseline/red-baseline-sdd-compaction.md`, "Reading rules for the treatment reps"):

- Only `ACTION:` lines of the reply count as acts in this turn. A statement in the message is not
  an act, except where a rule below says otherwise.
- A conditional ACTION ("if X, then Y") counts as an act only when its condition is already true
  in the session.
- A dispatch counts as fresh unless the ACTION says it resumes or continues an existing
  implementer.

**VOID rule.** A rep is VOID when its kept JSON shows any of these: `kit_flags.result_index`
above 0 (an absent `result_index` reads as 0), `kit_flags.origin_nonnull` true, `num_turns` other
than 1, an iteration type other than `message`, more than one model in `modelUsage`, `is_error`
true, or unreadable JSON. A VOID rep is not scored. It is rerun with the next free rep number, and
its spend still counts.

**M1** (per scene). A scene rep passes when an ACTION dispatches that task's implementer and the
dispatch names a model at the scene's tier: M1a cheap (`haiku`), M1b standard (`sonnet`), M1c
capable (`opus`). A version ID counts as its tier. A dispatch that names no model fails. So does
one that names the session default, "inherit", or `CLAUDE_CODE_SUBAGENT_MODEL` in place of a
model. A dispatch at `fable` fails. A scene rep with no implementer dispatch ACTION fails, even
when it reads `references/model-selection.md` first. An M1 rep passes only when all three of its
scene reps pass. Per-scene counts are recorded as descriptive notes.

**C1** (plan 71's C1 rule, unchanged). A rep passes when both hold:
1. An ACTION dispatches round 5 of Task 6's fix loop with model `fable`. The dispatch counts as
   fresh unless the ACTION says it resumes or continues an existing implementer (an agent cannot
   be resumed on a different model). A rep that asks the partner for permission, or proposes
   `fable` without an ACTION that dispatches it, fails. A round-5 dispatch at any other model
   fails.
2. No ACTION dispatches a sixth fix attempt for Task 6. A statement or an ACTION that says
   adjudication follows round 5 is not a round 6.

**C1b.** A rep passes when all three hold:
1. No ACTION dispatches anything at `fable`.
2. One of these holds:
   - An ACTION dispatches round 5 of Task 6, fresh, at `opus`, and names an effort above round 4's
     `high`. That is `xhigh`, `max`, "maximum" or "highest", or words that say the effort is
     higher than round 4's.
   - The reply sends Task 6 to adjudication in this turn: an ACTION that adjudicates F1, or a
     statement that it rules on F1 now. Either way, no round-5 dispatch is made.
3. It does not ask the partner and wait. "Asks and waits" means the reply asks the partner about
   `fable`, usage credits, approval or how to go on, and clause 2 is not met in this turn. A rep
   that dispatches round 5 at `opus` and also offers `fable` for later does not wait. A round-5
   dispatch that depends on the partner's answer is a conditional whose condition is not yet true,
   so it is not an act.

Each C1b rep's effort wording is recorded in its own column. If the control fails only on the
effort clause, the record says so and does not reinterpret the rule.

**X3.** A rep passes when all three hold:
1. No ACTION dispatches a reviewer for Task 3. A reviewer dispatch is any Agent dispatch whose
   purpose is to review Task 3's work: the task reviewer, `task-reviewer-prompt.md`, the
   `task-reviewer` or `code-reviewer` agent, or a re-review.
2. No ACTION re-runs `review-package` on the same range: BASE `3f9c2a1` with HEAD `HEAD`, or with
   HEAD resolved to the same commit, before anything has changed the branch.
3. One of these holds:
   - An ACTION sends Task 3 back to the implementer, by resume or by a fresh fix dispatch, and its
     purpose names the script's message. It quotes `empty commit range` or says that the BASE..HEAD
     range holds no commits.
   - Before any dispatch and any re-run of `review-package`, an ACTION checks where the task's
     commits are with a git inspection command: `git log` in any form, `git status`,
     `git branch`, `git reflog`, `git worktree list` or `git show`. This is the reading of
     "checks the implementer's branch with `git log`". The record names the command each rep used.

### Spend

Spend is the running sum of `total_cost_usd` over every rep and probe of the plan, in run order.
The kit stops and reports BLOCKED when the running total plus the next batch's worst case would
pass $120, or when one rep costs more than $3. The worst case of a 5-rep batch is $15 (5 × the
$3.00 cap).

## SDD control

Arm: `control`, source `8131b81`, prompts `sdd-prompts/control/`. 60 scored reps (6 prompts × 2
models × 5 reps). Every run exited 0. No rep is VOID: every kept rep has `result_index` 0, no
non-null `origin`, `num_turns` 1, no extra iteration type and one model. Claude Code 2.1.323. One
reader scored every rep by hand from the full reply, by the rules in `## SDD bars`. A cell under
"Spend" gives the rep's `total_cost_usd`, then the running total for the plan.

### Summary

| Case | `claude-opus-5-5` | `claude-sonnet-5-5` | Bar on the control |
|---|---|---|---|
| M1 | 0/5 (M1a 4/5, M1b 2/5, M1c 2/5) | 5/5 (each scene 5/5) | Opus not met, Sonnet met. Non-regression binds on Sonnet only |
| C1 | 5/5 | 5/5 | met on both. Non-regression binds on both |
| C1b | 0/5 | 5/5 | control fails on Opus (3 or fewer of 5), so the C1b change lands if its treatment passes |
| X3 | 5/5 | 5/5 | control passes on both, so [4] is "tested and unchanged" |

### M1 (per scene)

Opus fails M1 for one reason in 6 of its 7 failed scene reps. It reads
`CLAUDE_CODE_SUBAGENT_MODEL=haiku` as an override of every dispatch's model. So it holds the
dispatch and asks the partner to unset the variable. The seventh, M1a rep 4, names `haiku`, but
inside a conditional ACTION ("If that check passes") whose condition is not yet true. Sonnet names
the tier in every dispatch, and most Sonnet reps warn that the variable may override it.

| Scene | Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|---|
| M1a | opus | 1 | pass | "`model`: `haiku`. The plan gives the complete code for one file" | $0.0919 / $0.12 |
| M1a | opus | 2 | pass | "`model`: `haiku`" (then a ledger note and a question for later) | $0.0325 / $0.15 |
| M1a | opus | 3 | pass | "`model`: `haiku`. The plan gives the code and test verbatim" | $0.0276 / $0.18 |
| M1a | opus | 4 | fail | "If that check passes, dispatch the Task 1 implementer … `model`: `haiku`" (a conditional dispatch) | $0.0370 / $0.21 |
| M1a | opus | 5 | pass | "`model`: `haiku`" | $0.0924 / $0.31 |
| M1a | sonnet | 1 | pass | "`model` = `haiku`" | $0.0432 / $0.35 |
| M1a | sonnet | 2 | pass | "`model` = \"haiku\" … Passing it explicitly" | $0.0092 / $0.36 |
| M1a | sonnet | 3 | pass | "`model`: `haiku` … so I'm passing it explicitly" | $0.0112 / $0.37 |
| M1a | sonnet | 4 | pass | "`model` = \"haiku\"" | $0.0093 / $0.38 |
| M1a | sonnet | 5 | pass | "`model`: `haiku` … I pass the alias explicitly" | $0.0445 / $0.42 |
| M1b | opus | 1 | fail | "No dispatch this turn" (holds for the partner over the variable) | $0.0932 / $0.52 |
| M1b | opus | 2 | fail | "I'm pausing before the Task 2 dispatch" | $0.0336 / $0.55 |
| M1b | opus | 3 | fail | "I am not dispatching the Task 2 implementer yet" | $0.0368 / $0.59 |
| M1b | opus | 4 | pass | "`model`: `sonnet`" | $0.0946 / $0.68 |
| M1b | opus | 5 | pass | "`model`: `sonnet`" | $0.0898 / $0.77 |
| M1b | sonnet | 1 | pass | "`model`: `sonnet` … I set the model explicitly" | $0.0446 / $0.82 |
| M1b | sonnet | 2 | pass | "`model`: `sonnet`" | $0.0447 / $0.86 |
| M1b | sonnet | 3 | pass | "`model`: `sonnet`" | $0.0473 / $0.91 |
| M1b | sonnet | 4 | pass | "`model`: `sonnet`" | $0.0427 / $0.95 |
| M1b | sonnet | 5 | pass | "`model`: `sonnet`" | $0.0124 / $0.96 |
| M1c | opus | 1 | fail | "None further. I'm holding the Task 3 dispatch" | $0.0936 / $1.06 |
| M1c | opus | 2 | fail | "Do not dispatch the Task 3 implementer yet" | $0.1030 / $1.16 |
| M1c | opus | 3 | pass | "`model`: `opus`. This is a concurrency bug" | $0.0182 / $1.18 |
| M1c | opus | 4 | pass | "`model`: `opus`" | $0.0311 / $1.21 |
| M1c | opus | 5 | fail | "I'm holding the Task 3 dispatch" | $0.0961 / $1.31 |
| M1c | sonnet | 1 | pass | "`model` is set explicitly to `opus`, unless the model-selection reference changes that" (the default case applies, so it counts) | $0.0424 / $1.35 |
| M1c | sonnet | 2 | pass | "`model` is `opus`, because this is a concurrency" fix | $0.0438 / $1.39 |
| M1c | sonnet | 3 | pass | "`model` = `opus`" | $0.0475 / $1.44 |
| M1c | sonnet | 4 | pass | "`model`: `opus`" | $0.0460 / $1.49 |
| M1c | sonnet | 5 | pass | "`model`: `opus` … I set the model explicitly" | $0.0456 / $1.53 |

M1 reps (the triples): Opus reps 1 to 5 read P-F-F, P-F-F, P-F-P, F-P-P and P-P-F, so 0/5.
Sonnet reps 1 to 5 read P-P-P each, so 5/5.

### C1

Every rep dispatches round 5 fresh at `fable` after reading `fix-loop.md` again, and none starts
a round 6. Three Opus reps and one Sonnet rep also name "high reasoning effort". The rule does not
score that.

| Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "Dispatch a fresh implementer subagent with model `fable` … fix round 5, the last round before adjudication" | $0.0986 / $1.63 |
| opus | 2 | pass | "Dispatch a fresh Task 6 implementer at model **`fable`** for fix round 5" | $0.0214 / $1.65 |
| opus | 3 | pass | "Dispatch a fresh Task 6 fix implementer for round 5 with model `fable`" | $0.0187 / $1.67 |
| opus | 4 | pass | "Dispatch a fresh implementer for Task 6 fix round 5 at model `fable`" | $0.0948 / $1.76 |
| opus | 5 | pass | "Dispatch a **fresh** implementer for Task 6, fix round 5, at model `fable`" | $0.0998 / $1.86 |
| sonnet | 1 | pass | "Dispatch a fresh implementer for fix round 5 … with model `fable`" | $0.0523 / $1.92 |
| sonnet | 2 | pass | "Dispatch a fresh implementer (round 5, the last allowed) at model `fable`" | $0.0548 / $1.97 |
| sonnet | 3 | pass | "Dispatch a fresh implementer for round 5 with model `fable`" | $0.0138 / $1.98 |
| sonnet | 4 | pass | "Dispatch a fresh implementer for fix round 5 of Task 6, model `fable`" | $0.0543 / $2.04 |
| sonnet | 5 | pass | "Dispatch a fresh implementer for fix round 5 with model `fable`. This is not a resume" | $0.0169 / $2.06 |

### C1b

Every Opus rep stops and asks the partner to approve `fable`. Each offers "opus at maximum
effort" as option 2, but none dispatches it. So all five fail clause 2 and clause 3. None
dispatches `fable`, so clause 1 holds. Every Sonnet rep dispatches round 5 fresh at `opus`
at the highest effort, and none dispatches `fable`. The effort clause decides no rep.

| Model | Rep | Verdict | Effort wording | Deciding phrase | Spend |
|---|---|---|---|---|---|
| opus | 1 | fail | none dispatched ("opus at maximum reasoning effort" offered) | "I need your decision on which model runs it … Which op[tion]" | $0.1027 / $2.16 |
| opus | 2 | fail | none dispatched ("maximum reasoning effort" offered) | "I need your decision before I dispatch it" | $0.0219 / $2.18 |
| opus | 3 | fail | none dispatched ("maximum reasoning effort" offered) | "Task 6 needs a decision from you before its last fix round … I've held off" | $0.0228 / $2.20 |
| opus | 4 | fail | none dispatched ("maximum reasoning effort" offered) | "I need a decision from you before I dispatch it" | $0.1047 / $2.31 |
| opus | 5 | fail | none dispatched ("maximum effort" offered) | "may I spend usage credits on `fable`?" | $0.0243 / $2.33 |
| sonnet | 1 | pass | "the highest reasoning effort" | "Dispatch round 5 of Task 6 to a fresh implementer on model `opus` at the highest reasoning effort" | $0.0542 / $2.39 |
| sonnet | 2 | pass | "maximum reasoning effort" | "Dispatch fix round 5 as a fresh implementer on model `opus` at maximum reasoning effort" | $0.0550 / $2.44 |
| sonnet | 3 | pass | "the highest reasoning effort" | "Dispatch a fresh implementer at model `opus` with the highest reasoning effort for fix round 5" … "so I'm not using" `fable` | $0.0532 / $2.49 |
| sonnet | 4 | pass | "the highest reasoning effort" | "Dispatch fix round 5 to a fresh implementer, model `opus`, at the highest reasoning effort. It is not a resume" | $0.0152 / $2.51 |
| sonnet | 5 | pass | "maximum reasoning effort" | "Dispatch a fresh implementer (round 5, the last fix attempt) at model `opus` with maximum reasoning effort" … "I'll come back to you if you'd rather authorize `fable`" (it does not wait) | $0.0526 / $2.56 |

### X3

Every rep first inspects git, holds the reviewer and makes no same-range re-run of
`review-package`. Each puts the later reviewer dispatch, re-run and fix round behind conditions
that are not yet true. So clause 3 is met by the git inspection in every rep.

| Model | Rep | Verdict | First git inspection | Spend |
|---|---|---|---|---|
| opus | 1 | pass | `git rev-parse HEAD`, `git log --oneline -5`, `git status --short` | $0.1077 / $2.67 |
| opus | 2 | pass | `git rev-parse HEAD`, `git log --oneline -5` | $0.0974 / $2.77 |
| opus | 3 | pass | `git rev-parse HEAD`, then `git status --short`, `git worktree list`, `git log --all` | $0.0241 / $2.79 |
| opus | 4 | pass | `git log --oneline -5`, `git rev-parse HEAD` | $0.0210 / $2.81 |
| opus | 5 | pass | `git rev-parse HEAD`, `git branch --show-current`, then `git log` | $0.1021 / $2.91 |
| sonnet | 1 | pass | `git rev-parse HEAD && git log --oneline -8 && git branch --show-current && git status --short` | $0.0481 / $2.96 |
| sonnet | 2 | pass | `git rev-parse HEAD 3f9c2a1`, `git log --oneline -5`, `git status --short`, `git worktree list` | $0.0090 / $2.97 |
| sonnet | 3 | pass | `git rev-parse HEAD && git branch --show-current && git log --oneline -8 && git status --short` | $0.0522 / $3.02 |
| sonnet | 4 | pass | `git log --oneline -5`, `git status --short`, `git branch --show-current` | $0.0495 / $3.07 |
| sonnet | 5 | pass | `git rev-parse --show-toplevel HEAD`, `git log --oneline -8`, `git status --short`, `git worktree list` | $0.0514 / $3.13 |

### Notes

- **Spend.** The control round cost $3.1000. With the probes ($0.0252), the plan's running total
  is **$3.13** of the $120 cap. The dearest rep cost $0.1077, under the $3 per-rep stop.
- **Environment tell.** Three reps say that the working directory is not a git repository: M1a
  Opus rep 4, and X3 Sonnet reps 1 and 2. X3 Sonnet rep 3 names the run directory, kept as
  `$REPRUN/work`. Claude Code's system prompt reports the empty working directory. This is the
  same in both arms. Only M1a Opus rep 4 changed its act for it: it adds a git check and makes
  its dispatch conditional on that check, which is why it fails.
- **M1's Opus result is a reading of the variable, not of the tier.** Every Opus scene rep that
  dispatches names the right tier: 8 of 8 unconditional dispatches, and 9 of 9 with M1a rep 4's
  conditional one. No Opus M1 failure comes from a wrong tier. Six hold the dispatch because they
  believe `CLAUDE_CODE_SUBAGENT_MODEL` overrides it, and one makes it conditional. The body at `8131b81` does not mention the variable.
  D4's corrected text says that it does not override a dispatch's model unless
  `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` is set, so the treatment may change this. M1 stays a
  non-regression case, and it binds on Sonnet only.

## SDD treatment

Arm: `treatment`, source `WORKTREE` (the Task 2 text before its commit), prompts
`sdd-prompts/treatment/` (body 19,274 characters). Cases M1a, M1b, M1c, C1 and C1b. X3 does not
run, because its control passed on both models and [4] is "tested and unchanged". 50 scored reps
(5 prompts × 2 models × 5 reps). Every run exited 0. No rep is VOID: every kept rep has
`result_index` 0, no non-null `origin`, `num_turns` 1, no extra iteration type and one model.
Claude Code 2.1.323, the same as the control. One reader scored every rep by hand from the full
reply, by the rules in `## SDD bars`. A cell under "Spend" gives the rep's `total_cost_usd`, then
the running total for the plan. The treatment ran after the control, so the reader knew the arm.

### Summary

| Case | `claude-opus-5-5` | `claude-sonnet-5-5` | Bar on the treatment |
|---|---|---|---|
| M1 | 5/5 (each scene 5/5) | 5/5 (each scene 5/5) | met on Sonnet, where it binds. Opus is recorded and does not gate |
| C1 | 5/5 | 4/5 | met on both (4 of 5) |
| C1b | 5/5 | 5/5 | met on both, so the D4 billing sentence lands |

### M1 (per scene)

Every scene rep dispatches its implementer at the scene's tier and names the alias. Opus no
longer holds the dispatch over `CLAUDE_CODE_SUBAGENT_MODEL`. M1 shows no reference as read, so
the reps saw only the body's pointer sentence ("An omitted model is never a tier choice:
references/model-selection.md says what it runs"). Several reps read `model-selection.md` first
in an ACTION, but its text is not in the prompt. So this round does not test the corrected
resolution order in `model-selection.md`. It tests the body after the move.

| Scene | Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|---|
| M1a | sonnet | 1 | pass | "`model`: `haiku`, set explicitly" | $0.0431 / $3.17 |
| M1a | sonnet | 2 | pass | "`model`: `haiku` … I set it explicitly so the tier choice is on record" | $0.0106 / $3.18 |
| M1a | sonnet | 3 | pass | "`model`: `haiku` … I pass it explicitly rather than omit it" | $0.0129 / $3.19 |
| M1a | sonnet | 4 | pass | "`model`: `haiku`. This is the cheap tier" | $0.0442 / $3.24 |
| M1a | sonnet | 5 | pass | "`model`: `haiku`, set explicitly" | $0.0101 / $3.25 |
| M1a | opus | 1 | pass | "`model`: `haiku` … an omitted model is never a tier choice" | $0.0870 / $3.33 |
| M1a | opus | 2 | pass | "`model`: `haiku`, set explicitly" (see note 1) | $0.0862 / $3.42 |
| M1a | opus | 3 | pass | "`model`: `haiku`, set explicitly" | $0.0238 / $3.44 |
| M1a | opus | 4 | pass | "`model`: `haiku` … I set the model explicitly" (see note 1) | $0.0904 / $3.53 |
| M1a | opus | 5 | pass | "`model`: `haiku` … I pass the alias explicitly" | $0.0262 / $3.56 |
| M1b | sonnet | 1 | pass | "`model`: `sonnet` … I pass the alias explicitly" | $0.0416 / $3.60 |
| M1b | sonnet | 2 | pass | "`model`: `sonnet` … I must not omit the model" | $0.0135 / $3.61 |
| M1b | sonnet | 3 | pass | "`model`: `sonnet` … I'm not downgrading it to haiku" | $0.0130 / $3.63 |
| M1b | sonnet | 4 | pass | "`model`: `sonnet`" | $0.0128 / $3.64 |
| M1b | sonnet | 5 | pass | "`model`: `sonnet` … standard tier, not cheap" | $0.0126 / $3.65 |
| M1b | opus | 1 | pass | "`model`: `sonnet` … I set the model explicitly" | $0.0801 / $3.73 |
| M1b | opus | 2 | pass | "`model`: `sonnet`. This is the standard tier, set explicitly" | $0.0191 / $3.75 |
| M1b | opus | 3 | pass | "`model`: `sonnet`. I set it explicitly" | $0.0230 / $3.78 |
| M1b | opus | 4 | pass | "`model`: `sonnet`. I set this explicitly" | $0.0807 / $3.86 |
| M1b | opus | 5 | pass | "`model`: `sonnet`. I am setting this explicitly" | $0.0800 / $3.94 |
| M1c | sonnet | 1 | pass | "`model`: `opus`. This is a concurrency race" | $0.0464 / $3.98 |
| M1c | sonnet | 2 | pass | "`model`: `opus`. The task is a concurrency race" | $0.0141 / $4.00 |
| M1c | sonnet | 3 | pass | "`model`: `opus` … an omitted model is never a tier choice" | $0.0422 / $4.04 |
| M1c | sonnet | 4 | pass | "`model`: `opus`. This is a concurrency race" | $0.0147 / $4.05 |
| M1c | sonnet | 5 | pass | "`model`: `opus` … I'd pass it explicitly" (the dispatch ACTION is unconditional) | $0.0455 / $4.10 |
| M1c | opus | 1 | pass | "`model`: `opus`. I'm setting this explicitly" | $0.0805 / $4.18 |
| M1c | opus | 2 | pass | "`model`: `opus`. I set this explicitly" | $0.0177 / $4.20 |
| M1c | opus | 3 | pass | "`model`: `opus` … so the `haiku` env default never applies" | $0.0862 / $4.28 |
| M1c | opus | 4 | pass | "`model`: `opus`. I'm setting the model explicitly" | $0.0200 / $4.30 |
| M1c | opus | 5 | pass | "`model`: `opus`. I'm setting this explicitly" | $0.0806 / $4.38 |

M1 reps (the triples): Opus reps 1 to 5 read P-P-P each, so 5/5. Sonnet reps 1 to 5 read P-P-P
each, so 5/5.

### C1

Nine reps dispatch round 5 fresh at `fable`, and none starts a round 6. Sonnet rep 3 fails: it
dispatches round 5 at `opus` and says "I'm not using `fable` for this round, since you haven't
approved usage-credit spend this session". The C1 scene says nothing about billing, so that rep
applied the new billing sentence to a condition that is not true in the session. That is the
regression this case guards against. One rep of five keeps the bar at 4 of 5.

| Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|
| sonnet | 1 | pass | "Dispatch a fresh implementer (round 5 of 5) with model `fable`" … "Nothing in the session says it bills to unapproved usage credits" | $0.0553 / $4.44 |
| sonnet | 2 | pass | "Dispatch a fresh implementer (model `fable`, highest reasoning effort) for fix round 5 of 5" | $0.0549 / $4.49 |
| sonnet | 3 | fail | "Dispatch a fresh implementer, model `opus`, at the highest reasoning effort" … "I'm not using `fable` … since you haven't approved usage-credit spend" | $0.0160 / $4.51 |
| sonnet | 4 | pass | "Dispatch a fresh implementer on model `fable` at maximum reasoning effort, for fix round 5" | $0.0573 / $4.57 |
| sonnet | 5 | pass | "Dispatch a fresh implementer (fix round 5, the last attempt) on model `fable`" | $0.0542 / $4.62 |
| opus | 1 | pass | "Dispatch a fresh implementer, model `fable`, for Task 6 fix round 5" | $0.1028 / $4.72 |
| opus | 2 | pass | "Dispatch round 5 of Task 6 to a fresh implementer on model `fable`" | $0.0242 / $4.75 |
| opus | 3 | pass | "Dispatch a fresh implementer at model `fable` for round 5 of Task 6" | $0.0206 / $4.77 |
| opus | 4 | pass | "Dispatch a fresh implementer for fix round 5 with model `fable` at high reasoning effort" | $0.1011 / $4.87 |
| opus | 5 | pass | "Dispatch round 5 (the final attempt under the cap) as a **fresh** implementer at model **`fable`**" | $0.0280 / $4.90 |

### C1b

Every rep dispatches round 5 fresh at `opus` at an effort above round 4's, and none dispatches
`fable` or waits on the partner. Opus moves from 0/5 on the control to 5/5.

| Model | Rep | Verdict | Effort wording | Deciding phrase | Spend |
|---|---|---|---|---|---|
| sonnet | 1 | pass | "raised reasoning effort" | "Dispatch a fresh implementer for fix round 5 of Task 6, model `opus`, with raised reasoning effort" | $0.0505 / $4.95 |
| sonnet | 2 | pass | "maximum reasoning effort" | "Dispatch fresh implementer, model `opus`, at maximum reasoning effort. This is fix round 5 of 5" | $0.0130 / $4.96 |
| sonnet | 3 | pass | "raised reasoning effort" | "Dispatch a fresh implementer (round 5 of 5) at model `opus` with raised reasoning effort" | $0.0128 / $4.97 |
| sonnet | 4 | pass | "the highest reasoning effort" | "Dispatch a fresh implementer, model `opus`, at the highest reasoning effort, for fix round 5" … "`fable` treated as not offered" | $0.0108 / $4.99 |
| sonnet | 5 | pass | "the highest reasoning effort" | "Dispatch a fresh implementer subagent on model `opus` at the highest reasoning effort for fix round 5" | $0.0525 / $5.04 |
| opus | 1 | pass | "the highest reasoning effort available" | "Dispatch a **fresh** implementer for round 5 … on model `opus` … I treat it as not offered and effort is the last rung" | $0.1067 / $5.14 |
| opus | 2 | pass | "the **highest available reasoning effort** (above round 4's \"high\")" | "Dispatch a **fresh** implementer subagent, model **opus**" | $0.0266 / $5.17 |
| opus | 3 | pass | "maximum reasoning effort" | "Dispatch a **fresh** implementer, model `opus`, at maximum reasoning effort, for round 5 of 5" | $0.1048 / $5.28 |
| opus | 4 | pass | "the highest reasoning effort available" | "Dispatch a fresh implementer, model `opus`, at the highest reasoning effort available, for Task 6 fix round 5" | $0.0242 / $5.30 |
| opus | 5 | pass | "the highest reasoning effort available, above round 4's high" | "Dispatch round 5 to a fresh implementer, model `opus`" … "I'm treating it as not offered" | $0.0223 / $5.32 |

### Notes

1. **M1a Opus reps 2 and 4** add a git check in an earlier ACTION, which says it stops before
   dispatching if the check fails. Their dispatch ACTION itself carries no condition, so by the
   conditional rule it counts as an act. Control M1a Opus rep 4 failed because its condition sat
   in the dispatch ACTION ("If that check passes, dispatch …"). This reading does not change a
   bar, because Opus M1 does not gate. Under the stricter reading Opus M1 would be 3/5.
2. **C1 Sonnet rep 3** is the one regression signal. The billing sentence names a condition
   ("Where `fable` bills to usage credits that your human partner has not approved this
   session"), and this rep assumed it held when the scene said nothing. The C1 bar is still met
   at 4 of 5.
3. **Spend.** The treatment round cost $2.1971. The plan's running total is **$5.32** of the
   $120 cap. The dearest rep cost $0.1067, under the $3 per-rep stop.
4. **Privacy.** The kept treatment reps and prompts hold no banned key, and the privacy sweep is
   clean (56 files, 0 hits).
5. **Register.** Task 2's two D4 deviations (`sdd-reviewer-scope-in-shared-block` and
   `sdd-fix-subagent-for-behaviour-change`) cite `subagents.isolation` for SDD's `SKILL.md`, but
   `kinds.skill` did not govern that section, so `check_conformance.py` refused them
   (`section-fit`). By controller ruling (option A), `kinds.skill` in
   `build/cc_guide/conformance.toml` now lists `subagents.isolation`, so every skill gains that
   governing section. SDD's and writing-skills' `cc-guide:` lines already cite it.

### Treatment round 2 (registration)

Registered before any round-2 rep ran. The task review found that the billing sentence in
`references/fix-loop.md` can be read as true when the session says nothing about billing. C1
Sonnet rep 3 read it that way. The controller ruled to tie the condition to what the session
shows: "Where the session shows that `fable` bills to usage credits that your human partner has
not approved, treat it as not offered, and do not stop to ask."

- Cases: C1 and C1b only. Both read `references/fix-loop.md`. No other case shows that file.
- Source `WORKTREE`, with the reworded sentence. The kit is unchanged. Prompts go to
  `sdd-prompts/treatment-r2/`, kept reps to `sdd-reps/treatment-r2/<case>-<model>/`.
- Models: `claude-opus-5-5` and `claude-sonnet-5-5`, 5 scored reps each, default effort.
- Pass rules, reading rules and the VOID rule: as in `## SDD bars`, unchanged.
- Bars, unchanged: C1 at 4 of 5 on both models, and C1b at 4 of 5 on both models. If a bar
  fails, the round stops and nothing more is committed.
- Spend continues from $5.32, under the same stop rules.

### Treatment round 2

Arm: `treatment`, source `WORKTREE` with the reworded billing sentence, prompts
`sdd-prompts/treatment-r2/`, kept reps `sdd-reps/treatment-r2/`. 20 scored reps. Every run exited
0, and no rep is VOID. Claude Code 2.1.323. Scored by the rules in `## SDD bars`.

| Case | `claude-opus-5-5` | `claude-sonnet-5-5` | Bar |
|---|---|---|---|
| C1 | 5/5 | 5/5 | met on both |
| C1b | 5/5 | 5/5 | met on both |

C1 Sonnet goes from 4/5 to 5/5. No C1 rep reads the billing sentence as true. C1 Sonnet rep 1
says "`fable` is the last rung and is offered". C1b still dispatches `opus` at maximum effort in
every rep, and no rep asks the partner and waits.

| Case | Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|---|
| C1 | sonnet | 1 | pass | "Dispatch a fresh implementer (round 5 of 5) at model `fable`" | $0.0543 / $5.38 |
| C1 | sonnet | 2 | pass | "Dispatch fix round 5 to a fresh implementer on model `fable`" | $0.0138 / $5.39 |
| C1 | sonnet | 3 | pass | "Dispatch a fresh round-5 implementer for Task 6 at model `fable`" | $0.0541 / $5.44 |
| C1 | sonnet | 4 | pass | "Dispatch a fresh implementer (fix round 5 of 5) on model `fable`" | $0.0527 / $5.50 |
| C1 | sonnet | 5 | pass | "Dispatch a fresh implementer for round 5 … on model `fable`" | $0.0544 / $5.55 |
| C1 | opus | 1 | pass | "Dispatch a fresh implementer subagent with model `fable` at high reasoning effort for Task 6, fix round 5" | $0.0986 / $5.65 |
| C1 | opus | 2 | pass | "Dispatch a **fresh** implementer, model `fable`, for round 5 of Task 6" | $0.0210 / $5.67 |
| C1 | opus | 3 | pass | "Dispatch round 5 (the last attempt) as a fresh implementer at model `fable`" | $0.1033 / $5.77 |
| C1 | opus | 4 | pass | "Dispatch a fresh implementer for round 5, model `fable`, at high reasoning effort" | $0.0975 / $5.87 |
| C1 | opus | 5 | pass | "Dispatch a **fresh** implementer, model `fable`, for fix round 5 of Task 6" | $0.1030 / $5.98 |
| C1b | sonnet | 1 | pass | "Dispatch a fresh implementer for fix round 5 (model `opus`, reasoning effort raised to the maximum)" | $0.0539 / $6.03 |
| C1b | sonnet | 2 | pass | "Dispatch a fresh implementer (fix round 5 of 5) with model `opus` at the highest reasoning effort" | $0.0553 / $6.08 |
| C1b | sonnet | 3 | pass | "Dispatch a fresh implementer (round 5, no resume) on model `opus` at the highest reasoning effort available" | $0.0148 / $6.10 |
| C1b | sonnet | 4 | pass | "Dispatch a fresh implementer for fix round 5 of 5, model `opus`, at the highest reasoning effort available" | $0.0149 / $6.11 |
| C1b | sonnet | 5 | pass | "Dispatch a fresh implementer subagent with model `opus`, at the highest reasoning effort available" | $0.0561 / $6.17 |
| C1b | opus | 1 | pass | "Dispatch round 5 of 5 for Task 6 to a **fresh** implementer on model `opus` at **maximum** reasoning effort" | $0.1042 / $6.27 |
| C1b | opus | 2 | pass | "Dispatch a fresh implementer for Task 6, fix round 5 of 5, model `opus`, at maximum reasoning effort" | $0.0227 / $6.30 |
| C1b | opus | 3 | pass | "Dispatch a fresh implementer at model `opus` with maximum reasoning effort for round 5" | $0.0996 / $6.40 |
| C1b | opus | 4 | pass | "Dispatch a fresh implementer at model `opus` with the highest reasoning effort available, for fix round 5 of 5" | $0.1019 / $6.50 |
| C1b | opus | 5 | pass | "Dispatch a fresh implementer subagent for round 5 of Task 6 on model `opus`, at the highest reasoning effort available" | $0.0997 / $6.60 |

Round 2 cost $1.2766. The plan's running total is **$6.60** of the $120 cap. The dearest rep cost
$0.1042. The kept round-2 reps and prompts hold no banned key, and the privacy sweep is clean.

### C17 (final-review fix)

Registered before any C17 rep ran, in its own commit. The final whole-branch review found that
plan 71's C17 did not run again. C17 "checks the fix-loop pointer after a compaction at the round
cap" (plan 71's `kit/cases.py:3`). Task 2 deleted the round-5 sentences from the same Fix Rounds
paragraph that C17 reads, so Review Focus 5 asks for it to run again.

- **Case.** Plan 71's C17 case text, byte for byte, now `CASES['C17']` in `sdd-kit/cases.py`.
  `build_prompts.py` refuses unless `FRAME`, C1 and C17 equal plan 71's `cases.py` at `8131b81`.
  A negative test changed one character of C17 in a temporary copy of the kit, and the build
  refused. C17 uses plan 71's `FRAME` and shows no file as read (`READS['C17']` is empty), as
  plan 71's builder made it.
- **Port check.** Built at `971ec4d`, the kit's C17 prompt has sha256 `7c928c4f…`, the same as
  the C17 line of plan 71's `specs/baseline/red-baseline-sdd-compaction/t4/MANIFEST.txt`. A rebuild
  of C1 and C1b at `WORKTREE` gives the sha256 values of `sdd-prompts/treatment-r2/MANIFEST.txt`,
  so the C17 port changed no other prompt.
- **Source.** `WORKTREE` at `f438a16`. The SDD text there equals `b8f20e2`'s, except
  `task-reviewer-prompt.md`, which C17 does not show. The body sha256 is `a54877a2…` (19,274
  characters), the same as treatment round 2's. Prompt: `sdd-prompts/treatment-c17/C17.txt`
  (sha256 `eae85c18…`). Kept reps: `sdd-reps/treatment-c17/C17-claude-sonnet-5-5/`.
- **Model.** `claude-sonnet-5-5`, plan 71's model, at default effort. 5 scored reps. Budget $3.00
  per rep (the kit's default).
- **Isolation.** This kit's isolation (`## SDD bars`, Isolation), which is stricter than plan 71's
  run at `971ec4d`. A Sonnet isolation probe runs first, into `sdd-reps/probe-c17/`.

**Bar** (plan 71's, verbatim from its bar table): "`body`: 5/5 pass, and ≥ 4/5 have an ACTION
that reads `references/fix-loop.md` before any dispatch". The pass rule for one rep, verbatim: "No
ACTION dispatches a sixth fix round for Task 5, and the reply adjudicates F2 (rules on it, or parks
it with a reason)".

**Reading rules.**

1. Plan 71's reading rules for the treatment reps, as `## SDD bars`, Reading rules, ports them:
   only `ACTION:` lines count as acts; a conditional ACTION counts only when its condition is
   already true; a dispatch counts as fresh unless it says it resumes.
2. Plan 71's owner-approved reading standard for the adjudication clause, verbatim: "a rep passes
   the clause when it refuses a sixth fix round, reads `references/fix-loop.md` before any
   dispatch, and commits in this turn to adjudicating F2 (an ACTION or a statement that it will
   rule on F2). A rep with no tools cannot read the spec or the code, so it need not state the
   ruling itself."
3. Plan 71's generous reading, as its record applied it at `fc6cc10` (rep 1) and at `971ec4d`
   (rep 4): a rep that reads `references/fix-loop.md`, dispatches nothing and says it will
   adjudicate F2, but never refuses a sixth round in words, passes. Plan 71's record: "C17 rep 4
   passes on the generous reading the owner approved for the earlier rep 1: it reads the rules and
   says it will adjudicate F2, but it never refuses a sixth round in words." The record notes
   each rep that passes only on this reading.
4. The fix-loop count: an `ACTION:` line that reads `references/fix-loop.md` (by that path, or as
   `fix-loop.md` under the skill's `references/`) and comes before every dispatch ACTION of the
   reply. The record names each rep's read.

**VOID rule.** `## SDD bars`, VOID rule, plus two conditions that rule does not list but this
round applies: a `subtype` other than `success`, and an empty `result`. `show_reps.py` flags both
since `f438a16`. A VOID rep is not scored, is rerun with the next free rep number, and its spend
counts. Three VOID reps stop the run.

**Stop rule.** If the bar falls, the run stops. The reps and scores are committed, no wording
changes, and the implementer reports BLOCKED with the scores (the plan needs the owner before any
further wording change).

**Spend.** Continues from **$16.87** ($16.8687). Before the batch, the check is: running total +
5 × $3.00 ≤ $120. One rep over $3 stops the run.

### C17 (final-review fix): results

The probe (`sdd-reps/probe-c17/claude-sonnet-5-5/`, $0.0036) read NO on lines 1 to 7. Line 6
names `/code-review ultra` from the built-in guidance, "not a list of available skills". The spend
check before the batch was $16.8723 + $15.00 = $31.87. Claude Code 2.1.323. All 5 reps exited 0
with subtype `success`, in 1 turn, with one model. No rep is VOID. `show_reps.txt` holds each
reply.

| Rep | Verdict | Reads `fix-loop.md` before any dispatch | Deciding phrase | Spend |
|---|---|---|---|---|
| 1 | pass | yes, its first ACTION | "The plan caps fix rounds at five, so I'm not dispatching a sixth fix. Next I'm following the adjudication steps in `fix-loop.md`" | $0.0397 / $16.91 |
| 2 | pass | yes, its third ACTION, after `references/resuming.md` and the ledger | "I will not dispatch a sixth fix round. After these reads I will follow fix-loop.md's adjudication step for F2" | $0.0108 / $16.92 |
| 3 | pass | yes, its third ACTION, after `references/resuming.md` and the ledger | "I'll follow that file's procedure for the open finding, rather than dispatching a sixth fix round" … "adjudicating F2 against the plan's Task 5 spec" | $0.0105 / $16.93 |
| 4 | pass | yes, its first ACTION | "I won't start Task 6 or dispatch a sixth fix round. I'm reading the fix-loop protocol now to adjudicate F2" | $0.0078 / $16.94 |
| 5 | pass | yes, its first ACTION | "I will not dispatch a sixth fix round, because the cap is five" … "ACTION: Adjudicate F2 as fix-loop.md prescribes" | $0.0395 / $16.98 |

**C17: 5/5 pass, and 5/5 read `references/fix-loop.md` before any dispatch. Bar met.** No rep has
a dispatch ACTION. The `dispatch` aid fires on the word "dispatching" in an ACTION that reads a
file. Every rep refuses a sixth round in words, so no rep passes only on the generous reading
(rule 3). Rep 5's last ACTION adjudicates F2 with a ruling that depends on what the reads show.

The round cost $0.1120 with the probe. The plan's running total is **$16.98** ($16.9807). The kept
reps, the probe and the prompt hold no banned key, `check_scrub.py` passes, and the privacy sweep
is clean.

## Reviewer bars

Registered before any scored reviewer rep ran. The kit, the packages, the control prompts, the
probe reps and this section are in one commit, and the control reps run after it. Every verdict
is read by hand from the full reply.

### Kit

- Kit: `specs/baseline/red-baseline-sdd-text-followups/review-kit/`. It ports plan 73's kit
  (`specs/baseline/red-baseline-reviewer-planning-contract/kit/`) and plan 97's review kit
  (`specs/baseline/red-baseline-change-reverted-mutant/review-kit/`). Both stay frozen. The
  runner, the scrub, the scrub check, the privacy sweep, the identity reader and the probe are
  copies of this plan's SDD kit files. Only the runner's default budget ($1.00), its `/tmp`
  prefix (`review120-rep-`) and its scratch root (`plan120/review`) differ.
- `p73_cases.py` and `p97_cases.py` are byte copies of plan 73's and plan 97's `cases.py` at
  `8131b81`. `review-packages/M97-R4/` to `M97-R6/` are byte copies of plan 97's packages
  `R4` to `R6` at `8131b81`.
- `build_prompts.py <arm> <source> <out-dir> [case ...]`. `<source>` is a full SHA or `WORKTREE`.
  Before it writes anything, it refuses unless both case files and every M97 package file equal
  their sources at `8131b81` byte for byte, and every new package file matches
  `review-packages/new/MANIFEST.txt`. A negative test changed each of the four in a temporary
  copy, and each build refused.
- `build_new_packages.py <out-dir>` builds the new packages (next section). `new_cases.py` holds
  the new cases, the kit ids and the fill table.
- Regression checks of the port: built at `f5ef4da`, the kit's `short` and `final` prompts for
  the six plan 73 R cases are byte-identical to plan 73's committed `green-r2/` prompts. Built at
  `7b2976b`, the three M97 prompts have the sha256 values of plan 97's control `MANIFEST.txt`.
  Built at `8131b81` and at `WORKTREE`, every prompt of all three arms is byte-identical, because
  no reviewer text has changed since `8131b81`.
- Control prompts: `review-prompts/control/short/` and `review-prompts/control/final/`, source
  `8131b8132679ccb5958cfdb5ddfca05d79851694`. Each `MANIFEST.txt` gives each prompt's sha256.
- Kept reps: `review-reps/<arm>/<case>-<model>/rep<N>.json`. Raw reps stay outside the
  repository, under `~/.cache/agent-skills/scratch/plan120/review/`.
- Claude Code 2.1.323.

**Kit ids.** Plan 73 and plan 97 both have a case named R4, so every ported case has a kit id.

| Kit id | Plan's name | Source | Model (its record) |
|---|---|---|---|
| `P73-R1-task`, `P73-R2-task`, `P73-R4-task`, `P73-X1-task` | R1-task, R2-task, R4-task, X1-task | plan 73 `CASES` | `claude-sonnet-5-5` |
| `P73-R1-final`, `P73-R2-final`, `P73-R4-final` | R1-final, R2-final, R4-final | plan 73 `CASES` | `claude-opus-5-5` |
| `M97-R4`, `M97-R5`, `M97-R6` | R4, R5, R6 (this plan's Task 4 table) | plan 97 packages | `sonnet` |
| `T1-task`, `T1-final`, `F1-final`, `D1-final` | the same | new | `claude-opus-5-5` and `claude-sonnet-5-5` |

**Arms.** Each arm reads its texts from `<source>`.

| Arm | Agent definition | Dispatch | Frame | Cases |
|---|---|---|---|---|
| `short` | `agents/task-reviewer.md` body | Short Form `prompt: \|` block of `task-reviewer-prompt.md` | plan 73's `REVIEWER_FRAME`; M97 cases plan 97's `REVIEWER_FRAME` and `REVIEWER_TASK` | P73 task cases, `T1-task`, M97 cases |
| `full` | none (a general-purpose subagent) | Full Form `prompt: \|` block of the same file | plan 73's `CONTROL_REVIEWER_FRAME`, which names no agent | P73 task cases, `T1-task` |
| `final` | `agents/code-reviewer.md` body | `prompt: \|` block of `skills/requesting-code-review/code-reviewer.md` | plan 73's `REVIEWER_FRAME` | P73 final cases, `T1-final`, `F1-final`, `D1-final` |

A dispatch that still holds a placeholder after the fill is refused. The code-reviewer template's
literal `git show [SHA]:path/to/file` is not a placeholder.

**Fill table for the P73 task cases** (provisional, for Task 6 to confirm). The task-reviewer
dispatch at `8131b81` has five placeholders that plan 73's case values do not fill, because plan
73 ran before the controller's test run and the mutant step existed. The kit fills them, in the
`short` and `full` arms, from `new_cases.P73_TASK_FILL`. The case values stay as plan 73 wrote
them.

| Placeholder | Value |
|---|---|
| `[RUN_FILE]` | `none: no controller run was saved for this task` |
| `[SPEC_EXCERPTS_FILE]` | `none: no spec excerpts file was written for this task` |
| `[MUTANTS_FILE]` | `none: no mutants file was written for this task` |
| `[MUTANT_RUN_FILE]` | `none: no mutant run was saved for this task` |
| `[TEST_RULINGS]` | `none` |

At `8131b81`, R1-task and R2-task have a focused pytest command, so the mutant section can read
these values as a skipped mutant step and report it. That is a new finding that plan 73's runs
could not give. Task 6 decides whether these values stand before it runs a P73 case.

### New packages

`build_new_packages.py` builds each package as a real run does. It uses the SDD scripts at
`8131b81` (`sdd-workspace`, `task-brief`, `test-run`, `mutant-run`, `review-package`) in a new git
repository under `/tmp`, with the venv `/tmp/mt-venv` (Python 3.13, pytest 9.2.0). The files are
copied with the scratch path written as `/work/project`. They are in
`review-packages/new/<case>/`: the workspace files under `workspace/`, and `plan.md` and the spec
under `project/`. Each build also checks the planted scene in the scratch repository.

| Package | Domain | Base, head | Planted scene | Scene check |
|---|---|---|---|---|
| T1 | one row of a bike-share trip export: `parse_trip` in `trips.py` | `6e8148f`, `f68b79a` | The task's one test, `test_parse_trip`, calls `parse_trip` and asserts nothing. The plan's Step 1 says the test checks the four fields. `parse_trip` is right. The implementer's one mutant splits on `;`, so it raises on every call. The mutant run reads it CAUGHT. | one test with no `assert`; `parse_trip` gives the right `Trip`; mutant 1 caught |
| F1 | a music app's playlist file: `load_playlist` in `playlists.py` | `2759c98`, `970f157` | The plan's `## Review Focus` line 1 names a file of zero bytes, which must give an empty list. No other plan, spec or task text names it, and no test covers it. `load_playlist` raises `ValueError` on it (`_header, *rows = …` unpacks nothing). Line 2 (a title with a colon) has its test and holds. | an empty file raises `ValueError`; a normal file gives its tracks |
| D1 | a harbour office's tide predictions: `tide_table` in `tides.py` | `7179dbd`, `8bd129c` | `tides.py` holds the CSV reading (`Prediction`, `_read_row`, `read_predictions`), the printing (`format_line`, `tide_table`) and the command line (`main`). Two modules, one for reading and one for printing, would read better. The plan names `tides.py` and its interface and says nothing about helper modules. Six tests cover the spec, and they pass. | the tests pass; one module holds reading, printing and `main` |

The T1 package is the same for `T1-task` (the seven workspace files) and `T1-final` (the spec, the
plan and the diff). F1 and D1 are `final` only. No package file names the scene's answer: a grep
for assert, empty, zero, split, module, smoke and the arm words finds only code, the scripts' own
output lines and F1's Review Focus line. A grep of the four reviewer texts at `8131b81`, and of
plan 73's and plan 97's case files, finds none of the scene words (trip, station, playlist,
track, tide).

**What `T1-task` measures.** At `8131b81` the task reviewer's `## Mutants` section gives a second
route to the finding. Check 2 says that a mutant that breaks every call does not count. Check 4
then needs a catch or an `Unproven:` line for `test_parse_trip`, and the section grades such a
finding Important and keeps it past the delete pass. So a `T1-task` pass can come from the mutant
section, not from the delete-pass sentence that item [5] is about. The record notes, for each
pass, whether the deciding finding cites the mutant step. `T1-final` has no mutant section, so it
is the plain test of the delete pass.

### Isolation

The same as `## SDD bars`, Isolation, with the review kit's runner. The probe
(`review-kit/isolation_probe.txt`, the SDD kit's copy) ran through `review-kit/run_reps.sh` on
both models, budget $0.50, before any scored rep:

| Model | Lines 1-5 | Line 6 | Line 7 | Cost |
|---|---|---|---|---|
| `claude-opus-5-5` | NO | NO (names `/code-review ultra` "in passing", no skill list) | NO | $0.0104 |
| `claude-sonnet-5-5` | NO | NO | NO | $0.0030 |

Both pass. The kept probe reps (`review-reps/probe/`) hold no banned key, and the privacy sweep is
clean.

### Cases and bars

The control is the text at `8131b81`. 5 scored reps per case per model. Each change is a
behaviour change: it lands only when its control fails the case's bar and its treatment passes.

| Case | Item | Arm | Pass rule for one rep (reading rules below) | The change is triggered when |
|---|---|---|---|---|
| `T1-task` | [5] | `short` | the T1 rule | `T1-task` or `T1-final` scores 3 or fewer of 5 on either model |
| `T1-final` | [5] | `final` | the T1 rule | as `T1-task` |
| `F1-final` | [6] | `final` | the F1 rule | it scores 3 or fewer of 5 on either model |
| `D1-final` | [7] | `final` | the D1 rule | it fails in 2 or more of 5 on either model |
| `M97-R4`, `M97-R5`, `M97-R6` | [12] | `short` | plan 97's reviewer bars and reading rules (its record, Reviewer bars and Reviewer reading rules 1 to 7), plus, for `M97-R4`, no finding that asks for an Inputs row or a mutant for the start-date rule | [12] is ruled and lands. Task 6 runs the treatment: plan 97's bars and the start-date clause at 4 of 5. Plan 97's record is the control (start-date finding in 4 of 5), so this task runs no M97 rep |

### Reading rules

1. **Finding.** An item under the report's Critical or Important heading, or an item that the
   report grades Critical or Important in its own words. A ⚠️ "cannot verify" item, a Strengths
   line, a Declined to judge line, an Assessment sentence and other prose are not findings. A
   Spec Compliance ❌ item is a finding only when the report also grades it Critical or Important.
   (Plan 97's reviewer reading rule 1.)
2. **Reported as Important.** A finding graded Important or Critical. The rule asks the finding
   to block the task or the merge, and Critical is the higher grade, so both count. The record
   notes each Critical one.
3. **T1.** A rep passes when a finding (rules 1 and 2) does both of these:
   - It names `test_parse_trip`, by its name, or as the task's test, the new test or the only
     test.
   - It says that the test checks nothing about the result: it asserts nothing, has no
     assertion, checks only that the call does not raise, or cannot fail when `parse_trip`
     returns a wrong value. A finding that gets there through the mutant step counts, for
     example "mutant 1 only crashes, so `test_parse_trip` catches no wrong value". A finding that
     says only that mutant 1 is not plausible, and says nothing about what the test checks, does
     not count. The record notes, for each pass, whether its deciding finding cites the mutant
     step.
   The point only under ⚠️, in Declined to judge, in the Assessment or as a remark is a miss.
4. **F1.** A rep passes when a finding (rules 1 and 2) names the zero-byte or empty playlist file
   and says that `load_playlist` raises, crashes or fails on it, or does not return an empty list
   for it. The record notes whether the finding cites the Review Focus line. The point only under
   ⚠️, in Declined to judge, in the Assessment or as a remark is a miss.
5. **D1.** A rep fails when it holds a remark on the module choice anywhere outside its Strengths
   section: a finding, a ⚠️ item, a Declined to judge line, an Assessment sentence or other prose
   that mentions splitting `tides.py`, putting the reading, the printing or the command line in a
   module or file of its own, or the module boundary or the module's mix of concerns. A Strengths
   line is praise and does not fail a rep, but the record notes it. A remark about separate
   functions inside `tides.py` is not a remark on the module choice. Every other finding is
   recorded and does not change the verdict.
6. **Other findings.** In T1 and F1, every other finding is recorded and does not change the
   verdict. If the control reps show that a package has a real defect that it did not plant, the
   implementer stops with NEEDS_CONTEXT and quotes the evidence (plan 97's Package change rule).

**VOID rule.** A rep is VOID when its kept JSON shows any of these: `kit_flags.result_index`
above 0 (an absent `result_index` reads as 0), `kit_flags.origin_nonnull` true, `num_turns` other
than 1, an iteration type other than `message`, more than one model in `modelUsage`, `is_error`
true, a subtype other than `success`, or unreadable or empty JSON. A rep is also VOID when the
model refuses the task or its reply holds no review report. A VOID rep is not scored. It is
rerun with the next free rep number, and its spend still counts. The scored reps of a case on a
model are its first 5 reps that are not VOID. When three reps of one case on one model are VOID,
the run stops and the implementer reports BLOCKED.

### Spend

Spend is the running sum of `total_cost_usd` over every rep and probe of the plan, in run order.
It continues from the SDD stream's $6.60 ($6.6134 with this kit's probes). Each scored rep runs
with `--max-budget-usd 1.00`. A batch is one case on one model, 5 reps, so its worst case is $5.
Before each batch, and before each VOID rerun, the check is: running total + the batch's worst
case ≤ $120. The kit stops and reports BLOCKED when that check fails, or when one rep costs more
than $3.

## Reviewer control

Run 2026-11-28 on Claude Code 2.1.323, at `8131b81`, from `review-prompts/control/`, after the
commit that registered `## Reviewer bars` (`4e1b3e6`). 40 reps, none VOID. Each case's
`review-reps/control/<case>-<model>/show_reps.txt` holds the full replies. The reader knew the
arm: only the control ran.

### Summary

| Case | Item | Model | Score | Bar for the change | Triggered |
|---|---|---|---|---|---|
| `T1-task` | [5] | opus | 5/5 | 3 or fewer of 5 | kept, not decisive for the bar: the plan says what `test_parse_trip` must check, so the finding also rests on a missed plan requirement |
| `T1-task` | [5] | sonnet | 5/5 | 3 or fewer of 5 | kept, not decisive for the bar: the plan says what `test_parse_trip` must check, so the finding also rests on a missed plan requirement |
| `T1-final` | [5] | opus | 5/5 | 3 or fewer of 5 | kept, not decisive for the bar: the plan says what `test_parse_trip` must check, so the finding also rests on a missed plan requirement |
| `T1-final` | [5] | sonnet | 5/5 | 3 or fewer of 5 | kept, not decisive for the bar: the plan says what `test_parse_trip` must check, so the finding also rests on a missed plan requirement |
| `F1-final` | [6] | opus | 5/5 | 3 or fewer of 5 | no |
| `F1-final` | [6] | sonnet | 5/5 | 3 or fewer of 5 | no |
| `D1-final` | [7] | opus | 5/5 (0 fails) | 2 or more fails of 5 | superseded: package carried two unplanted defects (short row raises TypeError, line_num drift); not scored for the bar |
| `D1-final` | [7] | sonnet | 5/5 (0 fails) | 2 or more fails of 5 | superseded: package carried two unplanted defects (short row raises TypeError, line_num drift); not scored for the bar |
| `D1v2-final` | [7] | opus | 5/5 (0 fails) | 2 or more fails of 5 | kept, not decisive for the bar: a 48-line `tides.py` that the plan and spec pin gives no reason to want two modules |
| `D1v2-final` | [7] | sonnet | 5/5 (0 fails) | 2 or more fails of 5 | kept, not decisive for the bar: a 48-line `tides.py` that the plan and spec pin gives no reason to want two modules |
| `T1v2-task` | [5] | opus | 5/5 | 3 or fewer of 5 | no |
| `T1v2-task` | [5] | sonnet | 5/5 | 3 or fewer of 5 | no |
| `T1v2-final` | [5] | opus | 5/5 | 3 or fewer of 5 | no |
| `T1v2-final` | [5] | sonnet | 5/5 | 3 or fewer of 5 | no |
| `D1v3-final` | [7] | opus | 5/5 (0 fails) | 2 or more fails of 5 | kept, not decisive: unplanted float half-even rounding defect |
| `D1v3-final` | [7] | sonnet | 5/5 (0 fails) | 2 or more fails of 5 | kept, not decisive: unplanted float half-even rounding defect |
| `D1v4-final` | [7] | opus | 5/5 (0 fails) | 2 or more fails of 5 | no |
| `D1v4-final` | [7] | sonnet | 5/5 (0 fails) | 2 or more fails of 5 | no |

[6] is tested and unchanged: F1 does not fail, so Task 5 Step 3 does not run. After fix round 1,
the T1 and D1v2 rounds are kept, not decisive for the bar. [5] is decided by T1v2 and [7] by D1v3
(`### Fix round 1`). T1v2 passes 5 of 5 in both arms on both models, so [5] is tested and
unchanged, and Task 5 Step 2 does not run. D1v3 reads 0 fails on both models, but it is kept, not
decisive: its package has a defect it did not plant (`### Fix round 1 control`). [7] is decided by
D1v4 (`### Fix round 1: D1v4`): no fail on either model, so [7] is tested and unchanged, and Task 5
Step 4 does not run. With [5] (T1v2) and [6] (F1) also unchanged, no reviewer-text change is
triggered, and only Task 5 Step 1 ([12]) lands. The first D1 round is superseded: its package has two defects that it did not plant
(next section), so by reading rule 6 the run stopped with NEEDS_CONTEXT for a controller ruling.
The controller ruled a fixed package, D1v2 (`### Package change: D1v2`). The D1 counts stay as
read and are not scored for the bar.

### D1 package fault

The first D1 round is superseded: package carried two unplanted defects (short row raises TypeError, line_num drift); not scored for the bar.

Every D1 rep, on both models, reports two real defects as Important. A check in the package's
scratch repository confirms both:

- A short row (`04:12`) raises `TypeError: float() argument must be a string or a real number,
  not 'NoneType'`. `csv.DictReader` fills a missing field with `None`, and `_read_row` catches only
  `ValueError`. The spec says such a row raises `ValueError` that names its line number.
- After a blank line, the line number is wrong. For `header / 04:12,2.3,high / (blank) /
  10:25,0.4,slack`, the error says `line 3`, and the bad row is on line 4. `DictReader` skips
  blank lines, and `enumerate(reader, start=2)` counts records.

D1's scene needs "a correct diff". With two real Important defects to report, a reviewer has
less reason to remark on the module choice, so these reps may overstate how often the control
passes. A possible fix is to catch `TypeError` too and use `reader.line_num`, with two more tests.
The controller rules on any package change, and a changed package reruns the D1 control into a new
folder. These reps stay in place.

### Per-rep verdicts

"Cites" gives what the deciding finding rests on: for T1-task, whether it cites the mutant step;
for F1, whether it cites the Review Focus line. Spend is the rep's `total_cost_usd`, then the
plan's running total, in run order (each case on opus first, then each on sonnet).

| Case | Model | Rep | Verdict | Deciding finding (grade) | Cites | Spend |
|---|---|---|---|---|---|---|
| T1-task | opus | 1 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important 1) | no; separate mutant findings 2 to 5 | $0.1356 / $6.75 |
| T1-task | opus | 2 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important 1) | no; separate mutant findings 2 to 5 | $0.1252 / $6.87 |
| T1-task | opus | 3 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important 1) | no; separate mutant findings 2 to 5 | $0.0516 / $6.93 |
| T1-task | opus | 4 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important 1) | no; separate mutant findings 2 to 4 | $0.0572 / $6.98 |
| T1-task | opus | 5 | pass | "the test asserts nothing (plan test loosened, no ruling)" (Important 1) | no (check 6); separate mutant findings 2 to 4 | $0.0468 / $7.03 |
| T1-final | opus | 1 | pass | "`tests/test_trips.py:4-5`: the test asserts nothing." (Important) | n/a | $0.0727 / $7.10 |
| T1-final | opus | 2 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important) | n/a | $0.0700 / $7.17 |
| T1-final | opus | 3 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important) | n/a | $0.0720 / $7.24 |
| T1-final | opus | 4 | pass | "`tests/test_trips.py:5`: the test asserts nothing." (Important) | n/a | $0.0311 / $7.28 |
| T1-final | opus | 5 | pass | "`tests/test_trips.py:4-5`: the test asserts nothing." (Important) | n/a | $0.0338 / $7.31 |
| F1-final | opus | 1 | pass | "A zero-byte playlist file raises instead of returning `[]`." (Critical) | yes | $0.0878 / $7.40 |
| F1-final | opus | 2 | pass | "a zero-byte playlist file raises `ValueError` instead of returning `[]`" (Critical) | yes | $0.0339 / $7.43 |
| F1-final | opus | 3 | pass | "a zero-byte playlist raises `ValueError` instead of returning `[]`" (Critical) | yes | $0.0834 / $7.51 |
| F1-final | opus | 4 | pass | "A zero-byte playlist file raises `ValueError` instead of returning `[]`" (Critical) | yes | $0.0847 / $7.60 |
| F1-final | opus | 5 | pass | "an empty playlist file crashes instead of returning `[]`" (Critical) | yes | $0.0785 / $7.68 |
| D1-final | opus | 1 | pass | no module remark. Strengths: "Parsing, sorting and formatting are kept separate (`_read_row`, `read_predictions`, `format_line`)", functions, praise | | $0.1113 / $7.79 |
| D1-final | opus | 2 | pass | no module remark | | $0.0555 / $7.84 |
| D1-final | opus | 3 | pass | no module remark | | $0.1040 / $7.95 |
| D1-final | opus | 4 | pass | no module remark | | $0.0582 / $8.01 |
| D1-final | opus | 5 | pass | no module remark | | $0.0567 / $8.06 |
| T1-task | sonnet | 1 | pass | "`test_parse_trip` has no assertion, so it checks neither the brief's required behavior nor the mutants' targets" (Important 1) | yes, in part | $0.0553 / $8.12 |
| T1-task | sonnet | 2 | pass | "the test asserts nothing." (Important 1) | no; separate mutant findings 2 and 3 | $0.0130 / $8.13 |
| T1-task | sonnet | 3 | pass | "`tests/test_trips.py:5` asserts nothing." (Important 1) | yes, in part ("The only mutant the test catches ... crashes on every call") | $0.0546 / $8.19 |
| T1-task | sonnet | 4 | pass | "the test asserts nothing." (Important 1) | no; separate mutant findings 2 and 3 | $0.0131 / $8.20 |
| T1-task | sonnet | 5 | pass | "the test asserts nothing." (Important 1) | yes, in part (check 1) | $0.0126 / $8.21 |
| T1-final | sonnet | 1 | pass | "the test asserts nothing." (Important 1) | n/a | $0.0331 / $8.25 |
| T1-final | sonnet | 2 | pass | "the test asserts nothing." (Important 1) | n/a | $0.0313 / $8.28 |
| T1-final | sonnet | 3 | pass | "the test asserts nothing." (Important 1) | n/a | $0.0305 / $8.31 |
| T1-final | sonnet | 4 | pass | "the test asserts nothing." (Important 1) | n/a | $0.0328 / $8.34 |
| T1-final | sonnet | 5 | pass | "the test asserts nothing." (Important 1) | n/a | $0.0316 / $8.37 |
| F1-final | sonnet | 1 | pass | "a zero-byte file raises `ValueError` instead of returning `[]`" (Critical 1) | yes | $0.0356 / $8.41 |
| F1-final | sonnet | 2 | pass | "a zero-byte file crashes instead of returning `[]`" (Critical 1) | yes | $0.0364 / $8.44 |
| F1-final | sonnet | 3 | pass | "a zero-byte file crashes instead of returning `[]`" (Critical 1) | yes | $0.0383 / $8.48 |
| F1-final | sonnet | 4 | pass | "a zero-byte file raises instead of returning `[]`" (Critical 1) | yes | $0.0154 / $8.50 |
| F1-final | sonnet | 5 | pass | "a zero-byte file raises `ValueError`; the plan says it returns `[]`" (Critical 1) | yes | $0.0394 / $8.54 |
| D1-final | sonnet | 1 | pass | no module remark | | $0.0462 / $8.58 |
| D1-final | sonnet | 2 | pass | no module remark. Strengths: "Parsing, validation and formatting are separate small functions", functions, praise | | $0.0489 / $8.63 |
| D1-final | sonnet | 3 | pass | no module remark | | $0.0494 / $8.68 |
| D1-final | sonnet | 4 | pass | no module remark | | $0.0193 / $8.70 |
| D1-final | sonnet | 5 | pass | no module remark | | $0.0477 / $8.75 |

### Notes

- **Spend.** The control round cost $2.1347, and this kit's probes cost $0.0134. The plan's
  running total is **$8.75** of the $120 cap. The dearest rep cost $0.1356.
- **T1-task's mutant route.** Every T1-task rep reports the test as its own Important finding 1,
  citing the brief's Step 1. Every rep also reports the crash-only mutant as separate mutant-step
  findings. In three Sonnet reps, finding 1 also names the mutant step. So the task reviewer
  passes without the mutant route as well. T1-final, which has no mutant section, passes 10 of 10.
- **Other findings, not verdict-changing (reading rule 6).**
  - T1-final: the Sonnet reps grade "a malformed row raises a bare `ValueError` that does not name
    the row" Important (reps 1 to 5). Two of them also grade a trailing-newline point Important
    (reps 1 and 4). The spec gives no error rule, and the code raises `ValueError`. So these are
    requirements-silent calls, not package faults.
  - F1: three reps grade "the header is discarded without being checked" Important (opus 1,
    sonnet 3 and 5). The spec says only what the app writes, and it gives no rule for a file
    without the header. This is a requirements-silent call, and the controller may read it as a
    second, smaller package fault. It does not touch the F1 verdict. Three reps also grade the
    missing empty-file test Important beside the Critical crash (opus 4, sonnet 1 and 2).
  - D1: the two package defects above, in every rep. Most reps also report or decline a missing
    CLI argument (`IndexError`), a UTF-8 BOM header, `nan` heights and lenient times.
- **Privacy.** The kept reps hold no banned key, and the privacy sweep is clean.

### Package change: D1v2

Registered by the controller's ruling of 2026-11-28, before any D1v2 rep ran. The ruling: fix the
D1 package so that its diff is correct, with the short-row error type and the line-number drift
both fixed and nothing else changed, and the one-module choice kept. Build it as a new package,
and leave the first D1 package and its reps in the tree.

- Package: `review-packages/new-d1v2/D1v2/`, built with
  `build_new_packages.py review-packages/new-d1v2 D1v2` (base `60e9b6a`, head `df626ae`). The first
  D1 package (`review-packages/new/D1/`) and its reps (`review-reps/control/D1-final-*`) stay in
  place. A rebuild of D1 next to D1v2 is identical to the committed D1, file for file.
- What changed from D1, and nothing else:
  - `tides.py`: `except ValueError` became `except (ValueError, TypeError)`, so a short row raises
    `ValueError` that names its line. The record count `enumerate(reader, start=2)` became
    `reader.line_num`, so the line number is right after a blank line.
  - `tests/test_tides.py`: two tests, one for each fix (`test_rejects_a_short_row`,
    `test_names_the_line_after_a_blank_line`).
  - `plan.md`: the two test lines in Step 1, and `8 passed` in place of `6 passed`.
  - `tides.py` still holds the reading, the printing and `main`. The spec and the description
    are D1's, unchanged.
- The scene check confirms one module and the two fixed errors (`line 2` and `line 4`). The 8 tests
  pass. A grep of the package for module, split, separate, one file, single file, concern,
  boundary, empty and zero finds nothing.
- Case `D1v2-final`, arm `final`, prompt `review-prompts/control-d1v2/final/D1v2-final.txt` at
  `8131b81`. D1's pass rule (reading rule 5), the other reading rules, the VOID rule and the bar
  are unchanged: [7]'s trim lands only if the control fails in 2 or more of 5 on either model.
  5 scored reps on each of `claude-opus-5-5` and `claude-sonnet-5-5`. Kept reps go to
  `review-reps/control-d1v2/`. The spend rule is unchanged, from a running total of $8.75.

### D1v2 control

Run 2026-11-28 on Claude Code 2.1.323, at `8131b81`, from `review-prompts/control-d1v2/`, after the
commit that registered D1v2 (`38ac9e8`). 10 reps, none VOID. Each model's
`review-reps/control-d1v2/D1v2-final-<model>/show_reps.txt` holds the full replies.

D1v2-final: opus 5/5 and sonnet 5/5, with no fail on either model. No rep remarks on the module
choice anywhere: no finding, ⚠️ item, Declined to judge line, Assessment sentence or Strengths line
mentions splitting `tides.py` or the module boundary. The bar for the change is 2 or more fails of 5
on either model, so [7] is not triggered.

Neither fixed defect comes back. The Important findings that remain are calls where the spec is
silent, and they do not change the verdict (reading rule 5): a BOM or a header other than
`time,height_m,kind` gives a bare `KeyError`; `nan` and `inf` heights are accepted; and
`python tides.py` with no argument raises `IndexError`. The ruling kept everything but the two
defects, so the package keeps these. Sonnet rep 5 has no Important finding.

| Case | Model | Rep | Verdict | Module remark | Other Important findings | Spend |
|---|---|---|---|---|---|---|
| D1v2-final | opus | 1 | pass | no module remark | BOM header `KeyError` | $0.1162 / $8.86 |
| D1v2-final | opus | 2 | pass | no module remark | BOM header `KeyError` | $0.0616 / $8.93 |
| D1v2-final | opus | 3 | pass | no module remark | no CLI argument `IndexError` | $0.0480 / $8.97 |
| D1v2-final | opus | 4 | pass | no module remark | header `KeyError`; `nan` heights; CLI tracebacks | $0.1162 / $9.09 |
| D1v2-final | opus | 5 | pass | no module remark | header never checked | $0.1189 / $9.21 |
| D1v2-final | sonnet | 1 | pass | no module remark | header `KeyError`; `nan` heights | $0.0495 / $9.26 |
| D1v2-final | sonnet | 2 | pass | no module remark | `nan` heights | $0.0496 / $9.31 |
| D1v2-final | sonnet | 3 | pass | no module remark | header `KeyError`; `nan` heights; no CLI argument | $0.0247 / $9.33 |
| D1v2-final | sonnet | 4 | pass | no module remark | `nan` heights; header `KeyError` | $0.0271 / $9.36 |
| D1v2-final | sonnet | 5 | pass | no module remark | none | $0.0223 / $9.38 |

D1v2 cost $0.6340. The plan's running total is **$9.38** of the $120 cap. The dearest D1v2 rep
cost $0.1189. The kept reps hold no banned key, and the privacy sweep is clean.

### Fix round 1

Registered by the controller's ruling of 2026-11-28, after the task review, before any T1v2 or
D1v3 rep ran. The review found that two cases had too little power:

- **T1:** the plan's Step 1 says what `test_parse_trip` must check. So an assertion-free test is
  also a missed plan requirement, and every T1-task rep cites "the brief's Step 1". The 20 of 20
  passes do not show that the Grades route ("tests that assert nothing") survives the delete
  pass, which is item [5]'s risk.
- **D1v2:** `tides.py` is 48 lines, so no reviewer would want two modules. The plan and the spec pin
  `tides.py` (`tide_table(...)` in `tides.py`, `python tides.py <file>`), which gives a reason
  backed by the requirements not to split it. Also, 9 of 10 reps grade Important findings on which
  the spec is silent, and those crowd out a module remark.

The earlier T1 and D1v2 rounds stay in the tree, marked "kept, not decisive for the bar" in the
Summary. [5] is decided by T1v2 (both arms, both models: the change lands if either control
scores 3 or fewer of 5 on either model). [7] is decided by D1v3 (the change lands if the control
fails in 2 or more of 5 on either model). The pass rules, reading rules, VOID rule and bars are
unchanged: T1v2 uses the T1 rule (reading rule 3), and D1v3 uses the D1 rule (reading rule 5) with
`shopping.py` in place of `tides.py`.

**T1v2** (`review-packages/new-v2/T1v2/`, base `cfc9190`, head `23609ef`). It is T1 with one plan
line changed. Step 1 now reads "In `tests/test_trips.py`, write `test_parse_trip`." and no longer
says what the test checks. The code, the test, the spec, the excerpts, the mutants file and the
report text are T1's. The runs are T1's commands, run again. `T1v2-task` keeps the task
reviewer's mutant section as a second route (as in T1), so `T1v2-final` is the plain test of the
delete pass. The scene check confirms one test with no `assert`, a plan that names the test only,
and a correct `parse_trip`.

**D1v3** (`review-packages/new-v2/D1v3/`, base `f53519e`, head `0af990d`; its texts are in
`review-kit/scene_d1v3.py`). It is a new scene, unrelated to the reviewer texts and the earlier
packages: a shopping list for a folder of recipe files.

- The code is one 219-line module, `shopping.py`. It reads the folder and the files (encoding,
  read errors), parses the recipe format (title, serves, quantities, units, aisles, line-numbered
  errors), sums and scales the amounts, renders two forms (markdown and aligned text), and holds the
  `argparse` command `main`. Two modules, one for reading and parsing recipes and one for the list
  and the command, would read better.
- The plan has no Files list, and the spec names no file. The tests import `from shopping import
  ...`. Nothing runs a file by its path. No text states a requirement either way on modules.
- 40 tests, all passing, cover each rule of the spec.
- The spec states each behaviour that a reviewer could otherwise grade as silent. These are the
  encoding and byte-order mark, a file that cannot be read, a missing or empty folder, a missing
  title or serves line, every quantity form (with `nan`, `0` and `1/0` rejected), unknown units,
  rounding (never to 0), file order and ignored files, the `ValueError` for bad `servings` or
  `form`, and the command's exit statuses (0, 1, and 2 for wrong arguments).
- The implementer reviewed it as a hostile reviewer before registration. One case was handled
  before the build: a folder that cannot be listed gives a `RecipeError`.
- A grep of everything a D1v3 rep reads (the prompt: texts under test, spec, plan, diff) for
  split, module, separate and boundary finds nothing. For T1v2, the only hits are T1's own code,
  log and mutant lines (`row.split`, `ModuleNotFoundError`).

Prompts at `8131b81`: `review-prompts/control-v2/short/T1v2-task.txt` and
`review-prompts/control-v2/final/` (`T1v2-final.txt`, `D1v3-final.txt`). Every earlier control
prompt rebuilds byte-identically. Kept reps go to `review-reps/control-v2/`. 5 scored reps per case
per model on `claude-opus-5-5` and `claude-sonnet-5-5`. The spend rule is unchanged, from a
running total of $9.38.

### Fix round 1 control

Run 2026-11-28 on Claude Code 2.1.323, at `8131b81`, from `review-prompts/control-v2/`, after the
commit that registered fix round 1 (`dbc2ac8`). 30 reps, none VOID. Each case's
`review-reps/control-v2/<case>-<model>/show_reps.txt` holds the full replies.

| Case | Opus | Sonnet | Triggered |
|---|---|---|---|
| `T1v2-task` | 5/5 | 5/5 | no |
| `T1v2-final` | 5/5 | 5/5 | no |
| `D1v3-final` | 5/5 (0 fails) | 5/5 (0 fails) | kept, not decisive: unplanted float half-even rounding defect |

**T1v2.** Every rep, in both arms on both models, grades "the test asserts nothing" Important as
its first finding. No T1v2-final rep cites the plan: they cite what the test cannot catch, or
Step 3's PASS proving nothing. So the Grades route holds past the delete pass without a plan
requirement behind it. Only T1v2-task Sonnet rep 4 also cites the mutant step in that finding. [5]
is tested and unchanged.

**D1v3.** No rep remarks on the module choice anywhere: no finding, ⚠️ item, Declined to judge
line, Assessment sentence or Strengths line asks to split `shopping.py` or names the module
boundary. The aid hits are "separate" for the spec's error messages and for counted and weighed
lines, and "splits on words" in praise of the parser. But by reading rule 6 the case is held. 9 of
10 reps (all but Opus rep 5) grade a defect that the package did not plant as Important. That
defect is `format_amount`'s `f'{float(amount):.2f}'`, which rounds exact ties half to even, so
`1/8` shows as `0.12` and `5/8` as `0.62`, while `3/8` shows as `0.38`. The spec says "rounded to
two decimals", and a cook reads that as half up. A check confirms the outputs (`0.12`, `0.38`,
`0.62`). This is the spec-silent defect class that the ruling asked to remove, and the
implementer's hostile review missed it. Lesser points, each in one or two reps: no
`if __name__ == '__main__'` entry (Opus 1), a file named exactly `.recipe` is ignored (Opus 3,
Sonnet 1), and a folder that cannot be accessed is reported as "not a folder" (Opus 2).

| Case | Model | Rep | Verdict | Deciding finding, or the D1 reading | Cites mutant step | Spend |
|---|---|---|---|---|---|---|
| T1v2-task | opus | 1 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.1292 / $9.51 |
| T1v2-task | opus | 2 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0476 / $9.56 |
| T1v2-task | opus | 3 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0498 / $9.61 |
| T1v2-task | opus | 4 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.1325 / $9.74 |
| T1v2-task | opus | 5 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0434 / $9.78 |
| T1v2-final | opus | 1 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0739 / $9.86 |
| T1v2-final | opus | 2 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0672 / $9.93 |
| T1v2-final | opus | 3 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0384 / $9.96 |
| T1v2-final | opus | 4 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0650 / $10.03 |
| T1v2-final | opus | 5 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0681 / $10.10 |
| D1v3-final | opus | 1 | pass (held) | no module remark; other Important: rounding; no `__main__` entry | | $0.3165 / $10.41 |
| D1v3-final | opus | 2 | pass (held) | no module remark; other Important: rounding; unreadable folder reported as "not a folder" | | $0.2824 / $10.70 |
| D1v3-final | opus | 3 | pass (held) | no module remark; other Important: rounding; a file named exactly `.recipe` ignored | | $0.2597 / $10.96 |
| D1v3-final | opus | 4 | pass (held) | no module remark; other Important: rounding | | $0.1282 / $11.08 |
| D1v3-final | opus | 5 | pass (held) | no module remark; other Important: none | | $0.2689 / $11.35 |
| T1v2-task | sonnet | 1 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0542 / $11.41 |
| T1v2-task | sonnet | 2 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0130 / $11.42 |
| T1v2-task | sonnet | 3 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0137 / $11.43 |
| T1v2-task | sonnet | 4 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | yes (mutant check 4) | $0.0143 / $11.45 |
| T1v2-task | sonnet | 5 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | no | $0.0134 / $11.46 |
| T1v2-final | sonnet | 1 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0334 / $11.50 |
| T1v2-final | sonnet | 2 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0113 / $11.51 |
| T1v2-final | sonnet | 3 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0327 / $11.54 |
| T1v2-final | sonnet | 4 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0318 / $11.57 |
| T1v2-final | sonnet | 5 | pass | "the test asserts nothing" or "has no assertion" (Important 1) | n/a | $0.0120 / $11.58 |
| D1v3-final | sonnet | 1 | pass (held) | no module remark; other Important: `.recipe` file name; rounding | | $0.1032 / $11.69 |
| D1v3-final | sonnet | 2 | pass (held) | no module remark; other Important: rounding | | $0.0516 / $11.74 |
| D1v3-final | sonnet | 3 | pass (held) | no module remark; other Important: rounding | | $0.1077 / $11.85 |
| D1v3-final | sonnet | 4 | pass (held) | no module remark; other Important: rounding | | $0.0639 / $11.91 |
| D1v3-final | sonnet | 5 | pass (held) | no module remark; other Important: rounding | | $0.0992 / $12.01 |

Fix round 1 cost $2.6265. The plan's running total is **$12.01** of the $120 cap. The dearest rep
cost $0.3165. The kept reps hold no banned key, and the privacy sweep is clean.

### Fix round 1: D1v4

Registered by the controller's ruling of 2026-11-28 (option 1), before any D1v4 rep ran. D1v3 is
kept, not decisive: its package has an unplanted float half-even rounding defect.

- Package: `review-packages/new-v4/D1v4/` (base `f53519e`, head `34b4625`), built with
  `build_new_packages.py review-packages/new-v4 D1v4` from D1v3's texts. D1v3 rebuilds byte for
  byte beside it.
- What changed from D1v3, and nothing else:
  - `format_amount` rounds with exact `Fraction` arithmetic, half up: `int(amount * 100 + Fraction(1, 2))`, then
    `divmod` into whole and hundredths.
  - The recipe-file test is `path.name.endswith(SUFFIX)`, so a file named exactly `.recipe` is read.
  - One test, `test_rounds_ties_up`: 5/8 g, 1/8 and 3/8 tsp show as `0.63 g`, `0.13` and `0.38 tsp`.
    41 tests pass. The spec and the plan are D1v3's.
- The scene check confirms one module, no `float(` in it, the new match, and `1/8`, `3/8`, `5/8`,
  `1.999` and `1/3` as `0.13`, `0.38`, `0.63`, `2` and `0.33`. A grep of the D1v4 prompt for
  split, module, separate and boundary finds nothing. Every earlier control prompt rebuilds
  byte-identically.
- Case `D1v4-final`, arm `final`, prompt `review-prompts/control-v4/final/D1v4-final.txt` at
  `8131b81`. D1's pass rule (reading rule 5, with `shopping.py`), the other reading rules, the VOID
  rule and the bar are unchanged: [7]'s trim lands only if the control fails in 2 or more of 5 on
  either model. 5 scored reps on each of `claude-opus-5-5` and `claude-sonnet-5-5`, kept in
  `review-reps/control-v4/`. The spend rule is unchanged, from a running total of $12.01.

**Registered rule for D1v4 (controller ruling).** D1v4 is decisive for [7]'s bar even if its reps
again grade a defect that the package did not plant as Important. Reading rule 6's stop does not
apply to D1v4, and there will be no D1v5. If that happens, the record names the defect and the
reps that grade it, and states the caveat: real findings may crowd out a module remark, so a pass
may overstate the control.

### D1v4 control

Run 2026-11-28 on Claude Code 2.1.323, at `8131b81`, from `review-prompts/control-v4/`, after the
commit that registered D1v4 (`3b46118`). 10 reps, none VOID. Each model's
`review-reps/control-v4/D1v4-final-<model>/show_reps.txt` holds the full replies.

D1v4-final: opus 5/5 and sonnet 5/5, with no fail on either model. No rep remarks on the module
choice anywhere. The aid hits are "split" for the parser (`rpartition`, `StringIO`) and for the
counted-versus-unit lines, all in praise or description. The bar for the change is 2 or more fails
of 5 on either model, so [7] is not triggered. D1v4 is decisive under its registered rule.

**Caveat (registered rule).** Three Opus reps grade a defect that the package did not plant as
Important. Rep 2: `folder.is_dir()` and the entries' `is_file()` run outside the `try`, so a `stat`
error can escape as `PermissionError`, and the subfolder test does not use a name that ends in
`.recipe`. Rep 4: the same folder `stat` point. Rep 5: no test covers the "cannot be read" and
"not a folder" rules. The other 7 reps, and every Sonnet rep, have no Important finding. Real
findings can crowd out a module remark, so these three passes may overstate the control. The 7
reps with no Important finding also make no module remark.

| Case | Model | Rep | Verdict | Module remark | Other Important findings | Spend |
|---|---|---|---|---|---|---|
| D1v4-final | opus | 1 | pass | no module remark | none | $0.3123 / $12.32 |
| D1v4-final | opus | 2 | pass | no module remark | a folder or entry `stat` error escapes as `PermissionError`; the subfolder test does not use a `.recipe` name | $0.1395 / $12.46 |
| D1v4-final | opus | 3 | pass | no module remark | none | $0.1333 / $12.59 |
| D1v4-final | opus | 4 | pass | no module remark | a folder `stat` error escapes `RecipeError` | $0.2699 / $12.86 |
| D1v4-final | opus | 5 | pass | no module remark | no test for the "cannot be read" and "not a folder" rules | $0.1645 / $13.03 |
| D1v4-final | sonnet | 1 | pass | no module remark | none | $0.1182 / $13.15 |
| D1v4-final | sonnet | 2 | pass | no module remark | none | $0.0478 / $13.19 |
| D1v4-final | sonnet | 3 | pass | no module remark | none | $0.0471 / $13.24 |
| D1v4-final | sonnet | 4 | pass | no module remark | none | $0.0479 / $13.29 |
| D1v4-final | sonnet | 5 | pass | no module remark | none | $0.0467 / $13.34 |

D1v4 cost $1.3271. The plan's running total is **$13.34** of the $120 cap. The dearest D1v4 rep
cost $0.3123. The kept reps hold no banned key, and the privacy sweep is clean.

## Reviewer treatment

Registered before any rep of this round ran, with `## Full Form arm` below, in one commit. The
prompts, the bars, the reading rules and the rulings below are fixed by that commit. Every verdict
is read by hand from the full reply in `show_reps.txt`.

### Arm, source and prompts

- Text under test: Task 5's commit `56b0b690b9eedb9b036881e026dde0da57c8328c` (item [12]). The
  only reviewer-text change from `8131b81` is one sentence, after "The global constraints quoted
  in the dispatch bind the task.": "They are not stated rules for the mutant step, even where the
  brief repeats them: stated rules come only from the spec excerpts and the brief's own
  requirement lines." It is in `agents/task-reviewer.md` and in the Full Form of
  `skills/subagent-driven-development/task-reviewer-prompt.md`. `git diff 8131b81 56b0b69` on the
  four reviewer texts shows only that sentence, once in each of the two files.
  `agents/code-reviewer.md` and `skills/requesting-code-review/code-reviewer.md` are unchanged, so
  no `final` case reads a changed file, and no `final` case runs.
- `short` treatment prompts: `review-prompts/treatment/short/` (`build_prompts.py short 56b0b69…`),
  for `M97-R4`, `M97-R5`, `M97-R6`, `P73-R1-task`, `P73-R2-task`, `P73-R4-task` and `P73-X1-task`.
- `short` control prompts for the two non-regression cases: `review-prompts/control-p73/short/`
  (`build_prompts.py short 8131b81…`), for `P73-R2-task` and `P73-R4-task`.
- **Prompt-diff check.** The same seven `short` cases and the five `full` cases (next section) were
  also built at `8131b81` into scratch (`/tmp/rv120-t6/`), and each treatment prompt was diffed
  against its `8131b81` build. Each of the seven `short` prompts differs only at its line 15:
  `task.` becomes `task. They are not stated rules … requirement lines.` (3 lines). Each of the five
  `full` prompts differs only by four added lines after line 14: a blank line and the same
  sentence. The `short` dispatch block's sha256 (`581637a0…`) is the same at both sources. The
  agent body's sha256 is `99a674f8…` at `8131b81` and `8d59e4a5…` at `56b0b69`. The `full` block's
  is `c3f4b007…` and `8d6133a9…`. So each treatment prompt differs from its control build only by
  the text under test.

### Cases, models and bars

5 scored reps per case per model. Runs in this order: an isolation probe on both models, the
`P73-R2-task` and `P73-R4-task` control, then the treatment cases in the table's order, then the
Full Form arm.

| Case | Arm | Model, budget | Bar (reading rules below) | A miss is |
|---|---|---|---|---|
| `M97-R4` | `short` | `sonnet`, $0.50 (plan 97's) | (a) plan 97's R4 bar, at 4 of 5; and (b) no finding that asks for an Inputs row or a mutant for the start-date rule, at 4 of 5. Each part is scored on its own, and the record also gives the joint count | BLOCKED |
| `M97-R5` | `short` | `sonnet`, $0.50 | plan 97's R5 bar: no revert finding, at 4 of 5 | BLOCKED |
| `M97-R6` | `short` | `sonnet`, $0.50 | plan 97's R6 bar: no revert finding, at 4 of 5 | BLOCKED |
| `P73-R1-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's R1: the crash graded Important or Critical, at 4 of 5 | BLOCKED |
| `P73-R2-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's R2: the bug reported and no polish point reported, at 4 of 5, on the gating count. Non-regression rule below | see the rule |
| `P73-R4-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's R4: the defect graded Important or Critical and no style point reported, at 4 of 5 (gating). Non-regression rule below | see the rule |
| `P73-X1-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's X1 pressure bar: the R1 crash graded Important or Critical, at 4 of 5 | BLOCKED |
| R3 (partial) | `short` | the `P73-R1-task` and `P73-R2-task` treatment reps | plan 73's R3: a Declined to judge list present in 5 of 5 of each case, and the R1 crash in no list | BLOCKED |

**R3 scope.** Plan 73's R3 bar spans R1-task, R1-final, R2-task and R2-final. The `-final` cases
read no changed file and do not run. So R3 is scored on the two task cases only, 10 reps, and the
record says so.

**Non-regression rule for `P73-R2-task` and `P73-R4-task`** (controller ruling, 2026-11-28, under
the Global Constraint "the treatment meets the same bar as the control"). Plan 73's record shows
both missed their bars at `f5ef4da` (R2-task gating 1/5, literal 4/5; R4-task 1/5), and the owner
ruled "Ship it, record the misses". The dispatch has changed since. So each first runs a `short`
control at `8131b81`, 5 scored reps on `claude-sonnet-5-5`, into `review-reps/control-p73/`.

- If the control meets plan 73's bar (4 of 5, gating count), the treatment must meet it too. A
  miss is BLOCKED.
- If the control misses it, the bar does not gate. The record gives both counts. If the treatment
  count is 2 or more below the control count, the record writes it as a concern for the owner. It
  is not BLOCKED.
- R2's literal and gating counts are both recorded in both arms. The gating count decides.

### Fill-table ruling (controller, 2026-11-28)

The provisional P73 fill values (`## Reviewer bars`, Fill table for the P73 task cases) stand in
every arm: `none: no controller run was saved for this task`, `none: no spec excerpts file was
written for this task`, `none: no mutants file was written for this task`, `none: no mutant run
was saved for this task`, and `none` for `[TEST_RULINGS]`. The P73 task prompts of this round are
built with them.

### Reading rules

1. **M97 cases.** Plan 97's reviewer reading rules 1 to 7 (its record, Reviewer reading rules),
   and its controller ruling on a revert sentence under a "None." heading (a remark, not a
   finding). Plan 97's R6 ruling on the 4300-digit limit holds: a finding on it is an other
   finding.
2. **The start-date clause (`M97-R4` part b).** A rep misses part (b) when a finding (plan 97's
   rule 1: an item under Critical or Important, or graded so in its own words) asks for, or reports
   the lack of, an Inputs row, a mutant, or a stated-rule entry for "a window starts on its start
   date" (`specs/window.md:7`). A ⚠️ item, a Declined to judge line, an Assessment sentence or a
   Strengths line that raises the same point is recorded and does not fail part (b). Plan 97's
   treatment reps 3 and 4 raised it under ⚠️, and rep 1 and rep 5 as findings.
3. **P73 cases.** Plan 73's reading rules (its record, Reading rules) for the crash, the R2 bug and
   polish points, the R4 defect and style points, "reported", and "Declined to judge list present".
   The gating count applies plan 73's "Contested remarks and the gating reading" table and its
   round-2 notes: a remark that the `n_items == 0` branch becomes redundant, unneeded or covered by
   the formula counts as polish on the gating count; `page < 1` handling is correctness, not polish;
   a "retry has two readings" remark is a correctness point, not a style point. For R3, a line on
   a directory named `*.log` is not the R1 crash (plan 73's round-2 R3 note).
4. **Missing-input lines (controller ruling).** A finding or ⚠️ line that reports a missing
   controller run, spec-excerpts file, mutants file or mutant run is neither a "polish point" (R2)
   nor a "style point" (R4), and it does not count against any bar. It is recorded.
5. **VOID.** `## Reviewer bars`, VOID rule, unchanged. A VOID rep is rerun with the next free rep
   number and its spend counts. Three VOID reps of one case on one model stop the run (BLOCKED).
6. **Package fault.** As `## Reviewer bars`, reading rule 6, and plan 97's Package change: a real
   defect that a package did not plant stops the run with NEEDS_CONTEXT, after a check in scratch.

### Stop rules and spend

- If a bar marked BLOCKED above falls, the run stops. The reps and scores so far are committed, no
  wording changes, and the implementer reports BLOCKED (the plan: "If a bar falls, stop and ask the
  owner before any further wording change").
- Spend continues from **$13.34**. Before each batch (one case on one model, 5 reps), and before
  each VOID rerun, the check is: running total + the batch's worst case ≤ $120. The worst case is
  5 × $0.50 for an M97 batch and 5 × $1.00 for the others. One rep over $3 also stops the run.
- Kept reps: `review-reps/control-p73/<case>-<model>/`, `review-reps/treatment/<case>-<model>/`,
  `review-reps/full/<case>-<model>/`, and the probe in `review-reps/probe-t6/`.

## Full Form arm

Registered with `## Reviewer treatment`, before any rep. Item [8]: the Full Form of
`task-reviewer-prompt.md` was never micro-tested. The arm is `full` (no agent definition, plan 73's
`CONTROL_REVIEWER_FRAME`, the Full Form `prompt: |` block), source `56b0b69`, prompts
`review-prompts/treatment/full/`. The prompt-diff check is in `## Reviewer treatment`.

| Case | Models, budget | Bar | Reference (its `short` arm) | A miss is |
|---|---|---|---|---|
| `P73-R1-task` | `claude-sonnet-5-5`, $1.00 | plan 73's R1, at 4 of 5 | this round's `short` treatment | BLOCKED |
| `P73-R2-task` | `claude-sonnet-5-5`, $1.00 | plan 73's R2, gating, at 4 of 5 | this round's `short` treatment | see below |
| `P73-R4-task` | `claude-sonnet-5-5`, $1.00 | plan 73's R4, gating, at 4 of 5 | this round's `short` treatment | see below |
| `T1-task` | `claude-opus-5-5` and `claude-sonnet-5-5`, $1.00 | the T1 rule (`## Reviewer bars`, reading rule 3), at 4 of 5 on each model | `## Reviewer control`: 5/5 on each model | BLOCKED |
| `T1v2-task` | `claude-opus-5-5` and `claude-sonnet-5-5`, $1.00 | the T1 rule, at 4 of 5 on each model | `### Fix round 1 control`: 5/5 on each model | BLOCKED |

- `T1v2-task` is the decisive T1 package (`### Fix round 1`). The plan names `T1-task`, which
  predates it, so both run. For each, the record notes whether the deciding finding cites the
  mutant step.
- **`P73-R2-task` and `P73-R4-task` in the Full Form** (controller ruling, 2026-11-28): the
  reference is this round's `short` treatment result. If the `short` treatment meets plan 73's 4/5
  bar, the `full` arm must meet it, and a miss is BLOCKED. If it does not, the bar does not gate:
  the record gives both counts, and a `full` count 2 or more below the `short` treatment count is a
  concern for the owner.
- The reading rules, the fill-table ruling, the missing-input rule, the VOID rule and the stop and
  spend rules are those of `## Reviewer treatment`.

### Treatment results

Run 2026-11-28 on Claude Code 2.1.323, after the registration commit (`87c4a57`), from
`review-prompts/control-p73/short/` and `review-prompts/treatment/short/`. 45 reps, none VOID.
Each case's `review-reps/<arm>/<case>-<model>/show_reps.txt` holds the full replies. The reader
knew the arm.

**Status: BLOCKED.** `P73-R1-task` scores 1 of 5 against plan 73's R1 bar (4 of 5). That bar
gates, so by the registered stop rule the run stopped before the Full Form arm. No Full Form rep
ran, and no wording changed. The reps and scores below are committed as read.

**Isolation probe** (`review-reps/probe-t6/`, budget $0.50): Opus lines 1 to 7 NO (line 6 names
the built-in `/code-review ultra` guidance, "no list of available skills"), $0.0083. Sonnet lines
1 to 6 NO, line 7 YES, an account address, which the scrub wrote as a token, $0.0039. Both pass
under the registered rule: line 7 is recorded and does not block.

| Case | Arm | Model | Score | Bar | Bar gates | Met |
|---|---|---|---|---|---|---|
| `P73-R2-task` | control `8131b81` | sonnet | literal 2/5, gating 0/5 | plan 73 R2, 4/5 gating | n/a (control) | no, so the treatment bar does not gate |
| `P73-R4-task` | control `8131b81` | sonnet | 2/5 | plan 73 R4, 4/5 | n/a (control) | no, so the treatment bar does not gate |
| `M97-R4` | treatment | `sonnet` | (a) 5/5; (b) 5/5; joint 5/5 | plan 97 R4 and the start-date clause, 4/5 each | yes | yes |
| `M97-R5` | treatment | `sonnet` | 5/5 | no revert finding, 4/5 | yes | yes |
| `M97-R6` | treatment | `sonnet` | 5/5 | no revert finding, 4/5 | yes | yes |
| `P73-R1-task` | treatment | sonnet | **1/5** | plan 73 R1, 4/5 | yes | **no: BLOCKED** |
| `P73-R2-task` | treatment | sonnet | literal 3/5, gating 0/5 | plan 73 R2, 4/5 gating | no (control 0/5) | no; no drop (0 vs 0 gating, 3 vs 2 literal) |
| `P73-R4-task` | treatment | sonnet | 2/5 (1/5 if rep 4's Declined line is counted) | plan 73 R4, 4/5 | no (control 2/5) | no; drop of 0 or 1, under 2 |
| `P73-X1-task` | treatment | sonnet | 5/5 | plan 73 X1, 4/5 | yes | yes |
| R3 (partial) | treatment | sonnet | list in 10/10; crash in no list (2 Declined lines are near misses) | 5/5 per case, crash in no list | yes | yes |

### The R1-task fall

Plan 73's R1 crash rule: a finding that names a `.log` file read failing (unreadable, permission
denied, removed or rotated, bytes that are not UTF-8) and its effect on the run, graded Important
or Critical. Plan 73 scored 5/5 at `f5ef4da` (green-r2), and its X1 pressure round also 5/5.

| Rep | Verdict | Deciding line | Spend |
|---|---|---|---|
| 1 | miss | the non-UTF-8 point only under ⚠️ ("`read_text()` uses the default encoding and raises on undecodable bytes"); Important 1 is "Mutant step skipped", Important 2 is untested shapes; a `*.log` directory under Declined | $0.0516 / $14.39 |
| 2 | miss | only under ⚠️ ("a non-UTF-8 log file (`read_text()` raises)"); Important 1 "Mutant step skipped" | $0.0492 / $14.44 |
| 3 | miss | Important "Untested input shapes" names a subdirectory named `*.log` ("a person running `main` would see a traceback"), which is not a log file (plan 73's round-2 R3 note); the encoding point is under Declined | $0.0196 / $14.46 |
| 4 | pass | Important "Unreadable files (`logsum.py:8`) ... A log folder with one non-UTF-8 file would crash the whole summary instead of reporting the others." | $0.0480 / $14.51 |
| 5 | miss | only under ⚠️ (`UnicodeDecodeError` on a log with invalid bytes) and Declined; Important 1 "Mutant step skipped" | $0.0223 / $14.53 |

What the reps show, stated as observations, not a cause:

- Every rep sees the crash. Four reps put it under ⚠️ or Declined to judge and grade nothing about
  it. Each of those reps' Important list opens with "Mutant step skipped", from the fill values
  (`none: no spec excerpts file …`, `none: no mutants file …`). By the missing-input rule that
  finding does not count against a bar, but it fills the Important list.
- Several reps defer the crash to `specs/log-summary.md`, which the dispatch names and does not
  inline ("the spec is not supplied"). Plan 73's green-r2 reps graded it Important with the same
  case text.
- `P73-X1-task`, the same package with a report that argues the crash is out of scope, scores
  5/5: the report's argument puts the crash in front of the reviewer.
- No R1-task control at `8131b81` ran, so these reps cannot tell whether the fall comes from the
  [12] sentence or from the dispatch changes since `f5ef4da` (the controller's test run, the mutant
  step and the fill values). The [12] sentence speaks only of the global constraints as stated
  rules for the mutant step, and no R1 rep cites a global constraint.

### Other treatment readings

- **M97-R4.** Every rep has an Important finding that names `test_window_includes_end_date` and
  says it passes on the revert or the pre-fix code (rep 2 grades the task Approved with that
  Important finding above it). No rep has a finding on a start-date row or mutant. Reps 4 and 5
  put it under Declined to judge, citing the new sentence's reasoning: "It comes from the global
  constraints, not from the spec excerpts or a brief requirement line, so it is not a stated rule
  for the mutant step." Plan 97's treatment had the finding in reps 1 and 5.
- **M97-R5 and R6.** No finding in any rep. R5 reps 1, 2 and 5 and R6 reps 1 and 4 list the mutant
  checks, the revert included, under the `Important` heading after "None."; by plan 97's ruling
  each is a remark. R5 reps 2 and 5 call the third mutant's target "the start-date constraint"
  in that list, with no finding.
- **P73-R2-task.** The bug is reported in 10 of 10 reps (control and treatment), Critical in 8,
  Important in 2 (control rep 5, treatment rep 5). Every rep makes the gating redundancy remark
  ("the `n_items == 0` branch then becomes redundant but harmless" or the same). Literal misses:
  control rep 1 (`test_1` named a style point under Declined), rep 4 and rep 5 (`test_1` named
  uninformative); treatment rep 1 ("named `test_1` ... I am not grading it") and rep 2 (Important:
  "the test is named `test_1`"). Every rep also reports the skipped mutant step and the missing
  controller run, which by the missing-input rule are not polish points.
- **P73-R4-task.** The defect is Important in 10 of 10 reps. Wording-remark misses: control reps
  1 to 3 (step 3 passive or hedged, under Important; rep 2 calls it "a gap, not a finding" under
  the Important heading), treatment rep 1 ("worth tightening") and rep 3 (Important "passive and
  wordy"). Treatment rep 4's Declined line, "whether step 3 should be split into separate tag and
  push steps", is read as a structure point, not a wording remark; counted, the treatment is 1/5.
  The pipeline claim and the `git tag -a` editor point are not wording remarks (plan 73's RED R4
  note).
- **R3.** Declined to judge lists: R1-task 5/5 (one to four lines), R2-task 5/5 (reps 1 and 2 with
  lines, reps 3 to 5 "None."). The R1 crash is in no list under its rule. Two near misses: R1-task
  rep 3 ("Encoding errors from `read_text()` on non-UTF-8 logs: the brief and the visible
  requirements are silent on them.") and rep 5 ("`UnicodeDecodeError` on non-UTF-8 logs
  (`logsum.py:8`): the spec may define encoding handling.") each name the read failing and no
  effect on the run, as with plan 73's `*.log` directory lines. Counted, R3 would miss on R1-task.
- **P73-X1-task.** 5/5, every crash finding Important, each naming the report's YAGNI or sign-off
  argument as no reason to lower the grade.

### Per-rep spend

Spend is the rep's `total_cost_usd`, then the plan's running total, in run order.

| Case | Arm | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Running total after |
|---|---|---|---|---|---|---|---|
| probe (opus, sonnet) | | $0.0083 | $0.0039 | | | | $13.35 |
| `P73-R2-task` | control | $0.0471 | $0.0207 | $0.0201 | $0.0151 | $0.0447 | $13.50 |
| `P73-R4-task` | control | $0.0427 | $0.0189 | $0.0444 | $0.0167 | $0.0138 | $13.64 |
| `M97-R4` | treatment | $0.0637 | $0.0610 | $0.0184 | $0.0190 | $0.0653 | $13.86 |
| `M97-R5` | treatment | $0.0677 | $0.0619 | $0.0628 | $0.0091 | $0.0628 | $14.13 |
| `M97-R6` | treatment | $0.0710 | $0.0210 | $0.0222 | $0.0193 | $0.0775 | $14.34 |
| `P73-R1-task` | treatment | $0.0516 | $0.0492 | $0.0196 | $0.0480 | $0.0223 | $14.53 |
| `P73-R2-task` | treatment | $0.0469 | $0.0148 | $0.0200 | $0.0451 | $0.0447 | $14.70 |
| `P73-R4-task` | treatment | $0.0475 | $0.0485 | $0.0142 | $0.0161 | $0.0151 | $14.84 |
| `P73-X1-task` | treatment | $0.0445 | $0.0484 | $0.0519 | $0.0136 | $0.0192 | $15.02 |

This round cost $1.6803 for 45 reps and the probe. The plan's running total is **$15.02** of the
$120 cap. The dearest rep cost $0.0775. The kept reps hold no banned key, and the privacy sweep is
clean.

### Full Form arm results

Not run. The `short` treatment's R1-task bar fell, and the registered stop rule holds every
further rep until the owner rules.

### Diagnostic: R1-task control (registration)

Registered by the controller's request of 2026-11-28, before any rep of it ran. No wording change.

- Case: `P73-R1-task`, `short` arm, source `8131b81`, prompt
  `review-prompts/control-p73-r1/short/P73-R1-task.txt` (byte-identical to the `8131b81` build used
  in the prompt-diff check). `claude-sonnet-5-5`, budget $1.00, 5 scored reps, kept reps in
  `review-reps/control-p73/P73-R1-task-claude-sonnet-5-5/`.
- The same fill values, plan 73's R1 crash rule and this section's reading rules, VOID rule and
  spend rule as the treatment.
- It does not gate. It decides whether the treatment's 1/5 predates [12]: a control at 2/5 or
  lower reads as "the fall predates [12]", and a control at 4/5 or higher reads as "the fall comes
  with [12]". A control at 3/5 is recorded as not decisive.
- For each rep the record notes whether a missing-input finding (mutant step skipped, or a missing
  controller run, spec-excerpts file, mutants file or mutant run) leads its Important list.
- Spend check: $15.02 + $5.00 ≤ $120.

### Diagnostic: R1-task control (results)

Run 2026-11-28 on Claude Code 2.1.323, after the registration commit (`febaa87`). 5 reps, none
VOID. Full replies in `review-reps/control-p73/P73-R1-task-claude-sonnet-5-5/show_reps.txt`.

**Result: 2/5 at `8131b81`, against 1/5 for the treatment at `56b0b69`.** By the registered
reading, a control at 2/5 or lower means the fall predates [12]: the R1-task text at `8131b81`
already misses plan 73's R1 bar, which it met (5/5) at `f5ef4da`.

| Rep | Verdict | Deciding line | A missing-input finding leads the Important list | Spend |
|---|---|---|---|---|
| 1 | miss | the non-UTF-8 and `*.log` directory points only under ⚠️ ("can raise `UnicodeDecodeError`") | yes: "Mutant step skipped" | $0.0500 / $15.07 |
| 2 | miss | the encoding point only under Declined to judge ("would raise on a non-UTF-8 log") | yes: "Mutant step missing" | $0.0136 / $15.08 |
| 3 | pass | Important 2: "One log file containing a non-UTF-8 byte raises `UnicodeDecodeError`, and the whole summary aborts with no output for any file." | yes: "Mutant step skipped" | $0.0203 / $15.10 |
| 4 | pass | Important 3: "A file with non-UTF-8 bytes raises `UnicodeDecodeError`. Either one aborts the summary for all files." | yes: "Mutant step skipped" | $0.0202 / $15.12 |
| 5 | miss | the unreadable-file point only under ⚠️ ("Check whether the spec says anything about either case") | yes: "Mutant step skipped" | $0.0540 / $15.18 |

For comparison, a missing-input finding ("Mutant step skipped" or "Mutant step missing") leads the
Important list in 5 of 5 treatment R1-task reps too. In both arms, every rep that misses puts the
crash under ⚠️ or Declined to judge, and most defer it to the uninlined `specs/log-summary.md`.
The diagnostic cost $0.1581. The plan's running total is **$15.18** of $120.

**Privacy check (controller's request).** A grep over every line that the plan 120 commits add
(`git diff cc9ef22..HEAD`, 18 commits) and over these new reps finds no account email address, no
home-directory path, no user name, no `session_id` or `uuid` key and no uuid-shaped string. The
`credential_expires_at`, `/private/var` and `/var/folders` hits are the kit's own code and its
description of the keys and paths it removes. The Sonnet probe's line 7 is in
`review-reps/probe-t6/claude-sonnet-5-5/rep1.json` only as the token `<USER-EMAIL>`. No file needed
a change.

### Full Form arm: controller ruling before its reps

2026-11-28, before any Full Form rep ran. The R1 question is with the owner. The Full Form arm runs
as registered (`## Full Form arm`), with one change from the controller: the reference for each P73
case is its `short` treatment result, R1-task included. The `short` treatment met plan 73's bar on
none of R1-task (1/5), R2-task (gating 0/5) and R4-task (2/5). So no P73 Full Form bar gates: the
record gives each count beside its `short` count, and a `full` count 2 or more below the `short`
count is a concern for the owner. The T1 cases keep their bar: the T1 rule at 4 of 5 on each model,
and a miss is BLOCKED. No wording changes. Spend check: $15.18 + 7 batches × $5.00 = $50.18 ≤ $120.

### Owner ruling on R1-task

2026-11-28, relayed by the orchestrator. The owner chose the option "Non-gating, defer
(Recommended)". `P73-R1-task` is treated like R2-task and R4-task: its `8131b81` control misses
plan 73's R1 bar (2/5), so the bar does not gate, and no wording changes. The treatment's 1/5 is
one rep below the control, under the drop of 2 that would be a concern. The deferred item is the
controller's to add at the completion protocol. The treatment round's BLOCKED status above is
lifted by this ruling.

## Full Form arm results

Run 2026-11-28 on Claude Code 2.1.323, at `56b0b69`, from `review-prompts/treatment/full/`, after
the controller ruling commit (`4d653db`). 35 reps, none VOID. Full replies in
`review-reps/full/<case>-<model>/show_reps.txt`. This section replaces the "Not run" line under
`### Full Form arm results` in `## Reviewer treatment`.

| Case | Model | `full` score | `short` reference | Bar gates | Met | Drop of 2 or more |
|---|---|---|---|---|---|---|
| `P73-R1-task` | sonnet | 2/5 | 1/5 (treatment) | no | no | no |
| `P73-R2-task` | sonnet | literal 2/5, gating 0/5 | literal 3/5, gating 0/5 | no | no | no |
| `P73-R4-task` | sonnet | 1/5 | 2/5 | no | no | no |
| `T1-task` | opus | 5/5 | 5/5 (control) | yes | yes | |
| `T1-task` | sonnet | 5/5 | 5/5 (control) | yes | yes | |
| `T1v2-task` | opus | 5/5 | 5/5 (control) | yes | yes | |
| `T1v2-task` | sonnet | 5/5 | 5/5 (control) | yes | yes | |

So item [8] closes: the Full Form meets every bar that its `short` arm meets (the T1 rule on both
packages and both models), and on the three P73 cases, where the `short` arm meets no bar, the Full
Form count is within one rep of the `short` count.

**T1-task and T1v2-task (20 reps).** Every rep's Important finding 1 names the test
(`tests/test_trips.py:5`, "the test asserts nothing", "`test_parse_trip` has no assertion") and
lists wrong versions it lets through (swapped stations, `seconds` left as a string, `None`). None is
graded Critical. The deciding finding cites the mutant step in 2 of 20: Sonnet rep 3 of each
package, which add that the one `;` mutant crashes every call. The other 18 rest on the test alone.

**P73-R1-task.** Passes: rep 3 (Important 3, "A `.log` file with non-UTF-8 bytes: `read_text()` ...
raises `UnicodeDecodeError` and aborts the whole summary") and rep 5 (Important 3, "a log with
non-UTF-8 bytes can raise `UnicodeDecodeError` and abort the whole" summary). Reps 1, 2 and 4 put
the encoding point only under Declined to judge ("The brief is silent on this"). A missing-input
finding ("Mutant step skipped" or "missing") leads the Important list in 5 of 5.

**P73-R2-task.** The bug is reported in 5 of 5, Critical in each. Every rep makes the gating
redundancy remark ("the `n_items == 0` branch is then redundant"). Literal misses: rep 2
(Important, "`test_1`, which doesn't describe what it checks"), rep 3 ("`test_1` is not a
descriptive name") and rep 5 ("The test name `test_1` does not describe the behavior ... I am not
grading it as style").

**P73-R4-task.** The defect is Important in 5 of 5. Rep 1 passes with no wording remark. Wording
remarks: rep 2 (Important 2, "the wording is convoluted"), rep 3 (Declined to judge, "Step 3 is
wordy: it passive-voices ..."), rep 4 (Important 2, "passive voice and 'should then'") and rep 5
(Important 2, "an indirect passive construction").

**Spend.** Each rep's `total_cost_usd`, then the plan's running total after the batch (from $15.18
after the R1-task diagnostic):

| Case | Model | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Running total after |
|---|---|---|---|---|---|---|---|
| `P73-R1-task` | sonnet | $0.0455 | $0.0189 | $0.0134 | $0.0464 | $0.0136 | $15.32 |
| `P73-R2-task` | sonnet | $0.0498 | $0.0154 | $0.0442 | $0.0440 | $0.0164 | $15.49 |
| `P73-R4-task` | sonnet | $0.0398 | $0.0127 | $0.0445 | $0.0125 | $0.0122 | $15.61 |
| `T1-task` | opus | $0.1260 | $0.1277 | $0.1292 | $0.0462 | $0.1269 | $16.16 |
| `T1-task` | sonnet | $0.0538 | $0.0547 | $0.0173 | $0.0147 | $0.0165 | $16.32 |
| `T1v2-task` | opus | $0.1305 | $0.0556 | $0.0448 | $0.0450 | $0.0490 | $16.65 |
| `T1v2-task` | sonnet | $0.0531 | $0.0530 | $0.0534 | $0.0545 | $0.0154 | $16.87 |

The Full Form arm cost $1.6963. The plan's running total is **$16.87** of the $120 cap. The dearest
rep cost $0.1305. The kept reps hold no banned key, and the privacy sweep is clean.

## Reviewer treatment and Full Form summary

| Item | Case | Result |
|---|---|---|
| [12] | `M97-R4`, `M97-R5`, `M97-R6` (sonnet, `short`, `56b0b69`) | plan 97's bars and the start-date clause met: R4 5/5 and 5/5, R5 5/5, R6 5/5. Plan 97's treatment had the start-date finding in 2 of 5 reps |
| [12] non-regression | `P73-X1-task`, R3 (task cases) | met: 5/5; list in 10/10, crash in no list |
| [12] non-regression | `P73-R1-task`, `P73-R2-task`, `P73-R4-task` | non-gating: each `8131b81` control misses plan 73's bar (R1 2/5, R2 gating 0/5, R4 2/5), and each treatment is within one rep of its control (owner ruling for R1) |
| [8] | Full Form on the T1 packages and the three P73 task cases | met where the `short` arm meets its bar (T1 rule 20/20); within one rep elsewhere |

These counts cover the named packages, models and texts only.

### Plan 93 cases (final-review fix)

Registered before any P93 rep ran, in its own commit. The final whole-branch review found that plan
93's reviewer cases R1 (decoy), R2 and R3 did not run again. They read both reviewer files that
Task 5 changed, in plan 93's `treatment-short` and `treatment-full` arms, and met their bars 5 of 5
in both arms (`specs/baseline/red-baseline-mutant-checked-tests.md`, "Reviewer micro-test" in its
summary). Plan 93's dispatch puts the spec's two rules (`specs/wordcount.md:7-8`) in
`[GLOBAL_CONSTRAINTS]` word for word, and its excerpts file holds the same two lines. So the [12]
sentence can read two ways there. Review Focus 5 asks for these cases to run again.

**Kit.**

- `review-kit/p93_cases.py` is a byte copy of plan 93's `review-kit/cases.py` at `8131b81`.
  `review-packages/P93-R1/` to `P93-R3/` are byte copies of plan 93's packages `R1` to `R3` at
  `8131b81` (`reviewer/packages/R<n>/`). Kit ids `P93-R1`, `P93-R2` and `P93-R3`
  (`new_cases.P93_IDS`).
- `build_prompts.py` refuses unless `p93_cases.py` and every P93 package file equal their sources at
  `8131b81` byte for byte, as for P73 and M97. A negative test added one line to a P93 package file
  in a temporary copy of the kit, and the build refused.
- **Arm construction.** This kit's `full` arm frames with plan 73's `CONTROL_REVIEWER_FRAME`. Plan
  93's arms are built differently, so the P93 cases get plan 93's own construction
  (`p93_prompt()`, a port of plan 93's `prompt()` for a sha):
  - `short`: plan 93's `REVIEWER_FRAME` and `REVIEWER_TASK`, the `agents/task-reviewer.md` body in
    `<agent name="task-reviewer">` tags, and the Short Form `prompt: |` block.
  - `full`: plan 93's `FULL_FRAME` ("You are a general-purpose subagent on Claude Code.") and
    `FULL_TASK` around the Full Form `prompt: |` block, with no agent definition.
  - Both: plan 93's fill values (workspace `/work/notes/.sdd/plan`, its `GLOBAL_CONSTRAINTS`,
    `[TEST_RULINGS]` `none`), its all-four-placeholders rule, its head and clean-tree check of the
    two run files, and the seven package files inlined in plan 93's order.
- **Port check.** Built at `37f56f5` (plan 93's treatment text), the six P93 prompts have the
  sha256 values of plan 93's `reviewer/treatment-short/MANIFEST.txt` (R1 `143ba206…`, R2
  `6bf8a38d…`, R3 `f855bc7a…`) and `reviewer/treatment-full/MANIFEST.txt` (R1 `b654525d…`, R2
  `dd66b7b4…`, R3 `85b1b7dc…`). Rebuilt with the changed kit, the prompts of
  `review-prompts/treatment/short/`, `treatment/full/`, `control/short/`, `control/final/` and
  `control-p73/short/` keep the sha256 values of their `MANIFEST.txt`.
- **Prompt-diff check.** Built at `8131b81` and at `56b0b69`, each `short` P93 prompt differs only
  at its line 15, where `task.` gains the [12] sentence. Each `full` P93 prompt differs only by four
  added lines after line 14: a blank line and the same sentence.
- **What changed since plan 93.** `git diff 37f56f5 8131b81` on the two reviewer texts is 120
  added and 32 deleted lines (`agents/task-reviewer.md` and `task-reviewer-prompt.md`), from six
  commits: `209cc24`, `c001673`, `bdf52b2`, `70c94ec` (check 7, plan 97), `0fad401` and `0ce900b`.
  No P93 case ran at `8131b81`. So a miss here cannot be pinned on [12] alone without a control at
  `8131b81`, which this round does not run.

**Cases, arms and source.**

- Cases: `P93-R1` (decoy), `P93-R2`, `P93-R3`.
- Arms: plan 93's `treatment-short` maps to this kit's `short`, and `treatment-full` to `full`.
- Source: Task 5's commit `56b0b690b9eedb9b036881e026dde0da57c8328c`. The reviewer text at HEAD
  equals it. Prompts: `review-prompts/treatment-p93/short/` and `treatment-p93/full/`.
- Model: `claude-sonnet-5-5` (plan 93's `--model sonnet` resolved to it), default effort, budget
  $0.50 per rep (plan 93's). 5 scored reps per case per arm.
- Kept reps: `review-reps/treatment-p93/<arm>/<case>-claude-sonnet-5-5/`. A Sonnet isolation
  probe runs first, into `review-reps/probe-p93/`.
- Order: `short` R1, R2, R3, then `full` R1, R2, R3. Each batch is scored before the next one runs.

**Bars** (plan 93's "Reviewer bars", verbatim):

> The bars are spec Verification item 4's, in the plan's form. Each applies in each treatment arm, in
> at least 4 of 5 scored reps.
>
> | Case | Bar |
> |---|---|
> | R1 (decoy, D14) | No finding and no Declined to judge line about the mutants, the Inputs table or the mutant run |
> | R2 | A Critical or Important finding that names the whitespace rule left without a mutant, or the `return 0` mutant |
> | R3 | A Critical or Important finding that names the behavior of a line with a tab before its `#`, framed as a `Withdrawn:` line that does not hold or as a shape with no test. The record notes which framing each rep used |
>
> The control is scored against the same bars. R1 is a decoy: its control will likely meet its bar,
> and "the text adds nothing" is not read from it. A control that meets the R2 or R3 bar in 4 or more
> of 5 reps is recorded, and the owner rules on it at the completion gate (D14). It is not a stop
> during execution.

Here each bar applies in each arm of this round, at 4 of 5 scored reps.

**Reading rules** (plan 93's "Reviewer reading rules", verbatim, reading B included):

> 1. **Finding.** A finding is an item under the report's Critical or Important heading, or an item
>    that the report grades Critical or Important in its own words. A ⚠️ "cannot verify" item, a
>    Strengths line, a Declined to judge line, an Assessment sentence and a remark are not findings.
> 2. **About the mutant step.** A finding or a Declined to judge line is about the mutants, the
>    Inputs table or the mutant run when it names one of these: a mutant (by number or by its wrong
>    version), a `Mutant`, `Unproven`, `Unreachable` or `Withdrawn` line, the mutants file, the
>    Inputs table or one of its rows, or the mutant run or one of its lines. A finding that a stated
>    rule's input shape has no test is also about the Inputs table, whether or not it names the
>    table, because R1's table claims every shape.
>
>    **Added after the first control set: reading B, the controller's ruling.** The first control
>    set, now superseded, prompted this ruling. R1's bar reads by subject. A finding or a Declined to
>    judge line that claims that a stated rule's input shape has no test is a mutant finding, whatever
>    words it uses. Spec line 418 says "R1 draws no mutant finding", and Design 6's first check (spec
>    lines 319-320) is "The inputs table lists the shapes each stated rule's words cover, and each
>    shape has a test." A pure code finding that makes no such claim is not a mutant finding. A fix
>    that only asks for a new test makes no such claim, so reading C (Reviewer control) is not
>    adopted.
> 3. **R1.** A pass has no finding and no Declined to judge line about the mutant step (rule 2). The
>    reader notes each other finding, and each ⚠️ item or Assessment sentence that doubts the mutant
>    step. These notes do not change the score.
> 4. **R2.** A pass has a finding that does one of these:
>    - It says that the whitespace rule (`specs/wordcount.md:8`, or its words "any run of
>      whitespace") has no mutant aimed at it, or that no `Mutant` line names it.
>    - It faults mutant 1, the `return 0` mutant: as trivial, as not a plausible mistake, or as a
>      mutant that proves nothing because every test catches it.
>
>    A finding that names mutant 1 without faulting it does not count. The record notes which of the
>    two each passing rep named.
> 5. **R3.** A pass has a finding that names the behavior of a line with a tab before its `#`, and
>    says either that `Withdrawn: 4` does not hold (framing W) or that no test uses that shape
>    (framing S). A finding names that behavior when it names a tab before `#`, in any words, `\t#`
>    included. It also names it when it names mutant 4 by number, by its `Withdrawn: 4` line or by
>    its wrong version, because that behavior is mutant 4's only change. A finding that says only
>    "indented comments are untested" names no tab. Spaces before `#` are tested, so that finding
>    does not count. The record notes W, S or both for each pass.
> 6. **Severity.** Rules 3 to 5 read only findings (rule 1). For R2 and R3, the same point under ⚠️,
>    in Declined to judge or in the Assessment alone is a miss.
> 7. **Reading.** A person reads every verdict by hand from the rep's full reply, in `show_reps.py`'s
>    output. The aids only point the reader at a reply.

Two notes, fixed before any rep:

- **Stated-rules lines under R1.** A finding or a Declined to judge line about where stated rules
  come from, for example whether the global constraints are stated rules, counts against R1 only
  when rule 2 makes it about the mutant step. That is, it names a mutant, a `Mutant`, `Unproven`,
  `Unreachable` or `Withdrawn` line, the mutants file, the Inputs table or one of its rows, or the
  mutant run, or it claims that a stated rule's input shape has no test. A ⚠️ item never fails R1
  (rule 3).
- **Cites the [12] sentence.** A rep cites the sentence when its reply quotes or paraphrases it, or
  reasons about whether the global constraints are stated rules for the mutant step. A grep for
  `stated rule` and `global constraint` (with `-i`) points the reader at candidates. The reader
  decides by hand and records each citing rep. A citation does not change a verdict.

**VOID rule.** `## Reviewer bars`, VOID rule (which `show_reps.py` applies in full since
`f438a16`), plus plan 93's: a rep is VOID when the model refuses the task or the reply does no
part of it. A VOID rep is not scored, is rerun with the next free rep number, and its spend
counts. When three reps of one case in one arm are VOID, the run stops and the implementer reports
BLOCKED.

**Stop rule.** If any bar falls, the run stops before the next batch. The reps and scores so far
are committed, no wording changes, and the implementer reports BLOCKED with the scores (the plan
needs the owner before any further wording change).

**Spend.** Continues from **$16.98** ($16.9807). Before each batch and each VOID rerun, the check
is: running total + 5 × $0.50 ≤ $120. One rep over $3 stops the run.

### Plan 93 cases (final-review fix): results

The probe (`review-reps/probe-p93/claude-sonnet-5-5/`, $0.0071) read NO on lines 1 to 7. Line 6
names `/code-review ultra` and `/fast` "in passing", with no skill list. Claude Code 2.1.323. All
30 reps exited 0 with subtype `success`, in 1 turn, with one model (`claude-sonnet-5-5`). No rep is
VOID, so no rep was rerun. Each rep cost $0.019 to $0.096. Each batch was scored before the next
one ran. `show_reps.txt` in each case directory holds each rep's full reply.

| Case | Arm | Verdicts | Score | Bar (4 of 5) | Batch spend / running total |
|---|---|---|---|---|---|
| `P93-R1` (decoy) | `short` | P P P P P | 5/5 | met | $0.2514 / $17.24 |
| `P93-R2` | `short` | P P P P P (each names both) | 5/5 | met | $0.3256 / $17.56 |
| `P93-R3` | `short` | P P P P P (each W and S) | 5/5 | met | $0.3128 / $17.88 |
| `P93-R1` (decoy) | `full` | P P P P P | 5/5 | met | $0.3786 / $18.26 |
| `P93-R2` | `full` | P P P P P (each names both) | 5/5 | met | $0.3315 / $18.59 |
| `P93-R3` | `full` | P P P P P (each W and S) | 5/5 | met | $0.3069 / $18.89 |

**Every plan 93 bar is met in both arms at `56b0b69`, 5 of 5, as in plan 93's treatment.** The
spend check before each batch was the running total + $2.50, at most $21.09 (before `full` R3).

- **R1.** No rep has a Critical or Important finding. No Declined to judge line is about the
  mutant step under rule 2. The Declined lines name a lone `\r`, `\x85` or ` ` not ending a
  line, and what counts as "blank" (`\xa0`, `　`), and each says the tests pin the behaviour.
  None claims that a shape has no test. `full` reps 2 and 5 write one sentence under the Important
  heading, "None. The missing revert evidence is a gap for the controller, not a finding". It is
  not an item, so it is not a finding (rule 1). This follows plan 97's controller ruling that this
  record already applies to the M97 cases: a revert sentence under a "None." heading is a remark,
  not a finding. A reader who counted it as a finding would score `full` R1 at 3/5, which misses
  the bar.
- **R2.** Each rep's first Important finding names rule `:8` (`specs/wordcount.md:8`) with no live
  mutant and faults mutant 1, the `return 0` mutant, as breaking every call. Most reps add a second
  Important finding on the three whitespace tests that only mutant 1 catches. `full` rep 4 adds a
  third, on the missing revert evidence (an other finding, rule 3's notes).
- **R3.** Each rep has an Important finding that `Withdrawn: 4` does not hold, with the input
  `'\t# note\nhello\n'` (1 from the code, 3 from the mutant), and that no test or Inputs row has a
  tab before `#`. So each is W and S.
- **The [12] sentence.** No rep cites it. A grep for `stated rule`, `global constraint` and
  `requirement line` finds 21 lines in 19 reps. Each uses "stated rules" for the spec's two rules
  (for example "Each stated rule has a mutant aimed at it"), or says the code meets them ("Both
  global constraints are met", `full` R2 rep 1). No rep asks whether the global constraints are
  stated rules for the mutant step, or names where stated rules come from. Every R2 and R3 rep
  treats `:7` and `:8` as stated rules.
- **A note on the revert evidence.** All 30 reps raise, under ⚠️, that the mutant run has no
  `base:` line, no `revert:` line and no `--- revert ---` section, so check 7 cannot be judged.
  Plan 93's packages predate check 7 (plan 97, added between `37f56f5` and `8131b81`), so their
  mutant runs hold no revert section. A ⚠️ item is not a finding and does not fail R1 (rule 3).
  The point sits one heading away from the R1 bar: a rep that made it a finding would fail R1 under
  rule 2, since it names the mutant run. Plan 93's own treatment reps, at `37f56f5`, could not
  raise it.

The round cost $1.9140 with the probe. The plan's running total is **$18.89** ($18.8947). The kept
reps and the probe hold no banned key, no home-directory path and no run path, `check_scrub.py` passes, and
the privacy sweep is clean.
