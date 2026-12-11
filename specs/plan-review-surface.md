# writing-plans: a review surface the owner can read

**Status:** DRAFT (2026-12-11), awaiting the owner's spec review. Next skill: writing-plans, in a fresh session.
**Skills changed:** `skills/writing-plans/` (body, a new reference, a new script),
`skills/executing-plans/SKILL.md` (pre-flight), `skills/subagent-driven-development/` (`references/preflight.md`,
`scripts/task-brief`).
**Brief:** `.handoff/2026-12-11-plan-review-surface.md` (read at `8d7e7b1`).

## Intent

At plan review the owner cannot review the plan. writing-plans writes for the implementer, so the plan reads like the
change itself, and reviewing it is code review with some context added. The owner's words:

- 2026-12-10: "I do agree that the plans are too specific. They are impossible to read (as it is just reading code
  essentially)."
- 2026-12-11: "The writing-plans skill tends to produce plans written down to the code level. They are difficult to
  review, given it is essentially code review with some context and they tend to be really long."

The evidence agrees. Plans 74 to 126 average 6,835 words and 922 words per task. Plan 126 runs 8,285 words against a
2,960-word spec, and its Task 3 is mostly old and new copy plus a nine-row table of phrase counts. The code did not
leave when upstream's "a plan is not a transcript" rewrite landed (plan 73). It moved from fenced blocks into prose:
fenced lines fell from a median of 60% of a plan (plans 41 to 73) to 17% (plans 74 to 126), and backticked spans rose
from 47 to 72 per 1,000 words. Most plans since 74 already improvise a review section (32 of 51, under seven
headings). The need is real, and it has no fixed home.

This design gives the owner one short part of each plan to read and approve. It does not set out to shorten what
implementers get.

Terms used below:

- **Outline.** A new `## Outline` section, the first `## ` section of a plan. It lists slices.
- **Slice.** One piece of work the owner can check on their own: what changes, how the owner sees that it worked,
  and any decision it needs from them. A slice covers one or more tasks.
- **Review surface.** What the owner approves at plan review: the Outline, the open-items section, `## Decisions`,
  and any copy patch.
- **Copy patch.** A `git diff` file beside the plan that holds exact wording, for example
  `specs/plans/<id>-copy.patch`.
- **Task body.** Everything under a `### Task N` heading. It stays agent-facing.

## Owner rulings (2026-12-11)

These were put to the owner in the brainstorming conversation and chosen there.

- **R1 (brief default 9).** Only the review surface changes. Task bodies keep about their present size. They hold about
  two-thirds of a plan (a median of 4,693 of 6,879 words in plans 74 to 126), and implementers and reviewers work
  from them.
- **R2 (brief default 4, option a).** The owner approves the review surface. Task bodies are spot-checked, not
  approved line by line. A new pre-flight check in both executors closes the gap this opens (Design §5).
- **R3 (brief default 5, option a).** Exact wording lives in a copy patch. The owner reviews it as a diff at plan
  review, and its task applies it.
- **R4 (brief default 3, option a).** The Outline has a hard cap of 400 words. A script checks it, and it checks the
  Outline's shape too.
- **R5 (approach).** Approach A, below: the planner writes the Outline into the plan.
- **R6 (scope of R3).** A copy patch holds every edit to text that an agent or a person reads as instructions: skill,
  agent, command and rule text, and any wording the spec fixes word for word. Code and test edits stay in task
  bodies.
- **R7 (brief's new gate, O1).** The divergence and the credit are recorded in `NOTICE` and in the drift findings
  file (Design §10).

## Goals

- **G1 (brief D1).** At plan review the owner reads a short Outline they can judge without reading code, and approves
  the plan from it.
- **G2.** Each slice names how the owner sees that it worked, in words that need no code to check.
- **G3.** Every decision the plan asks of the owner is in one fixed place, directly under the Outline.
- **G4.** Exact wording reaches the owner as a diff, not as copy quoted in task prose.
- **G5.** A task-body choice that nobody approved stops before Task 1, not at the final review.
- **G6.** The proportion check stops firing on almost every small plan. This closes the open backlog item "Watch the
  Proportion check's 'cut it before you save it'" (`specs/deferred_items.md:4212`).

## Non-goals

- **A compound or lesson-capture step (brief D2).** The owner already has this as handoff briefs.
- **Shorter task bodies (R1).** The words-per-task figure in Design §7 guards against transcripts. It is not a cut.
- **Changes to the Plan Completion Protocol, the deferred backlog, `history.md` entries or `entry_check` ids.** The one
  exception is that retirement moves a copy patch with its plan (Design §4).
- **The content rules for Review Focus and Decisions.**
- **The describe-critique-methodology → derive-roadmap loop, Claude Code upkeep, and a size budget for skill
  bodies.
- **R7 (brief's new gate, O1).** The divergence and the credit are recorded in `NOTICE` and in the drift findings
  file (Design §10).** Each has its own brief. This design frees only the body room it needs.

## Anti-goals

- **An Outline that restates the task list.** Slices drawn by file, by layer or by phase fail G1. Plan 126's first
  five tasks run pre-register, controls, text, treatments, guards. Phases like these tell the owner nothing they can
  check.
- **An Outline that reads as code.** If its lines are mostly paths and identifiers, the problem has only moved.
- **A review surface that hides choices.** If the owner approves the Outline and a task body then decides something
  else, the design has made review worse than today.
- **A second copy that drifts.** The Outline is written by the planner and lives in the plan. Nothing regenerates it.

## Constraints

- **Body size.** The compaction window is 19,700 characters (20,000 minus a 300-character reserve,
  `build/cc_guide/conformance.toml:286`, `:298`, checked by `build/check_conformance.py:595`). Size for 19,700, even
  though the PATH CLI at 2.1.345 kept 32,000 (`build/cc_guide/PROBES.md:37`). The last Desktop-bundled probe kept
  19,741 (`:27`), and the cause of the difference is not known.
  - writing-plans: about 70 characters of room.
  - executing-plans: 191 characters of room. Its pre-flight scan is in the body (`SKILL.md:188`).
  - subagent-driven-development: 87 characters of room. Its pre-flight is `references/preflight.md`, which costs no
    body room.
- **Plan parsers.** Each of these reads the plan's structure, and the design must keep each one working:
  - `history_entry.py` reads `**Spec:**` and `Roadmap:` only above the first `## ` heading (`:180`), and it reads
    every `- **D<n>**` bullet as a decision (`:84`, `:286`).
  - `entry_check.py` treats each `<id>-<name>.md` under `specs/plans/` as a plan (`PLAN_RE`, `:56`), and it reads
    `- Create:`, `- Modify:` and `- Test:` lines to find plans that touch the same file (`:58`).
  - `deferral_scan.py` reads only `.md` files (`:446`), and at retirement it reads the plan's prose, the Outline
    included.
  - `task-brief` prepends Global Constraints to every brief (`:4`, `:129`–`:144`).
  - The test run and `mutant-run` take the focused test command from a brief's `Run:` lines
    (`skills/subagent-driven-development/references/test-run.md:11`, `:23`). executing-plans passes "the brief's
    focused test command" (`SKILL.md:258`).
- **Provenance.** writing-plans and both executors are superpowers-derived (`CLAUDE.md:31`). A template moved to
  `references/` stays adapted upstream text. The new script is an original, and `NOTICE` lists each such file of the
  planning skills (`NOTICE:397` onward).
- **Install dependencies.** A new named-section reference from one skill to another goes in `install.py`'s
  `DEPENDENCIES` or in `SOFT_REFERENCES` (`CLAUDE.md`, "Editing skills"). A new file under `skills/` must be named
  by its skill's `SKILL.md`, or the orphan-file lint fails.
- **Discipline-skill testing.** writing-plans and executing-plans need a pressure test and a micro-test against a
  no-guidance control, with the RED-baseline record in `specs/baseline/` (`CLAUDE.md:47`, `:55`).

## Approaches

The owner chose A on 2026-12-11.

- **A. The planner writes the Outline into the plan (chosen).** The Outline, the open-items section and the copy patch
  sit at the top of the plan. The Outline goes into every brief. A pre-flight guard runs in both executors, and one
  script checks the Outline and words per task. The planner writes the Outline while the spec is still in front of
  it, so the Outline carries its judgment: why each slice exists and what the owner must decide. The cost is body
  room in three full skills, and one new script.
- **B. A script or subagent generates the Outline from the finished plan.** This is like the branch explainer's
  Step 3b. The templates hardly change, so there is no body-room problem. Rejected: a summary drawn from task bodies
  inherits their code-level framing. It cannot surface a choice the planner never marked, and it is a second copy
  that can drift.
- **C. Two reviews, as in HumanLayer's CRISPY.** The owner approves the Outline, then the planner writes the tasks.
  Rejected: most decisions come up while tasks are drafted. In plans 74 to 126, 207 of the 352 decision bullets name
  plan review on their first line. The first open item of plan 126 came from wording its Task 3 (`:117`). The owner
  would review twice.

## Design

### 1. Plan layout

A plan reads, top to bottom:

1. The header lines, unchanged (`**Goal:**`, `**Spec:**`, any `Roadmap:` line). They stay above the first `## `, so
   `history_entry.py` still finds them.
2. `## Outline`: the slices (§2), then a `**Scope:**` line block (§3).
3. One fixed heading for open items, for example `## Open for plan review`. It holds the planner's own calls and open
   questions, each with its default. The instruction "settle each default the brief flags in the plan, and list it"
   (`skills/writing-plans/SKILL.md:47`) now names this place.
4. `## Global Constraints`, `## Review Focus` and `## Decisions`, as today.
5. The tasks.

Text sketch:

```
## Outline
1. Label rule in derive-roadmap §5  (Tasks 1-3)
   Check: a resumed roadmap shows "provisional" on unsettled stages; 5/5 reps pass against the control
   Needs you: none
2. Cut eight duplicate summary lines  (Task 4)
   Check: the body is 19,700 characters or fewer, and each cut rule is still stated once elsewhere
   Needs you: approve cuts C1-C8, and read the copy patch
**Scope:** in: … · out: …
## Open for plan review
…
```

### 2. Slices

- Each slice has a line saying what changes, a `Check:` line, and a `Needs you:` line (`none` when it needs nothing).
  It names the tasks it covers.
- A slice is good when the owner can check its `Check:` line without reading code.
- **Wording plan.** One slice per edit, with its cases and pass bar.
- **Plan with `**Spec:** none`.** One slice per backlog item. 17 of the 51 plans from 74 on are of this kind.
- **Larger plans.** A slice may group tasks. 13 of the 51 plans have more than 8 tasks, and one has 23. The 400-word
  cap forces grouping there.
- **No `- **D<n>**` bullets in the Outline.** `history_entry.py` would read each one as a decision.
- **Deferral wording.** A slice line that defers work needs its `→ item:` or `→ dropped:` marker, because the
  deferral lint reads the Outline at retirement.

### 3. Scope moves into the Outline

The in-scope and out-of-scope lines move from Global Constraints into the Outline's `**Scope:**` block. Today they sit
in Global Constraints (plan 124 keeps its out-of-scope line there, `:26`), and under R2 the owner no longer reviews
that section. Global Constraints has a median of 681 words in plans 74 to 126.

This depends on §6. Implementers and the task reviewer see the scope lines only if `task-brief` sends the Outline. A
planner cannot take one change without the other.

### 4. Copy patches

- **Making it.** The planner makes the patch with `git diff` from a throwaway edit in a worktree. The patch is never
  typed by hand, and the main checkout is never edited, because it is the live skill source (`CLAUDE.md:10`).
- **Base.** A patch is cut against the tree as it will stand when its task runs. If a plan has more than one patch,
  they apply in plan order, and each is cut after the earlier ones. No task outside the patch's own task may modify a
  file the patch touches, from the start of the plan until that task. Tasks that apply an earlier patch are exempt.
  A patch's own task applies the patch and makes no other edit to the files it touches: any other change to those
  files goes into the patch. The check script enforces this from the `- Modify:` lines (§7).
- **Checking it.** `git apply --check` runs at self-review and again in the task. If it fails in the task, the task
  stops. The patch is re-cut against the current tree, and the owner approves the re-cut patch before the task goes
  on, as for a new wording round. A clean
  apply replaces the phrase-count table that plan 126 needed (`:378`–`:388`).
- **Order.** The task applies the patch at its place in the plan. RED-baseline control runs at the old text still
  happen before the new text lands. A draft commit made at planning time would break that order.
- **Rounds.** A later wording round needs its own patch and its own approval.
- **The task's `- Modify:` line stays.** `entry_check.py` reads it.
- **Retirement.** Step 5 (Retire) of the Plan Completion Protocol moves the patch with the plan, in the same commit.
  This is the one protocol change. No script would notice a patch left behind, since a `.patch` file matches neither
  `PLAN_RE` nor the deferral lint, so the new script (§7) reports a `<id>-*.patch` under `specs/plans/` whose plan has
  retired.

### 5. Pre-flight guard

Both executors' pre-flight scans get one more bullet. It lists each task-body choice that no section of the review
surface carries and that changes behavior, an interface, data or cost. These go to the owner in the existing batched
question before Task 1.

- subagent-driven-development: a bullet in `references/preflight.md`.
- executing-plans: a sentence in the body's pre-flight paragraph (`SKILL.md:188`). It must fit the 191 characters of
  room, or the plan names what moves to a reference.

A plan with no Outline (written before this design, or in a repo whose plans predate it) skips this bullet. Under the
old model the owner approved its task bodies.

Today neither scan asks this. Pre-flight looks only for conflicts between tasks and for rubric defects
(`preflight.md:5`–`:9`, `skills/executing-plans/SKILL.md:188`–`:195`). The task reviewer takes the brief as its
requirements (`agents/task-reviewer.md:17`).

### 6. Briefs carry the Outline

`task-brief` prepends the Outline as well as Global Constraints, so each implementer sees the plan's shape and its
scope lines. The task reviewer reads the same brief, so it sees them too. The change is a second section grab in
`skills/subagent-driven-development/scripts/task-brief` (`:129`–`:144`) and its tests. Each brief grows by up to about
400 words.

### 7. The check script

One new script in `skills/writing-plans/scripts/`, not in `build/`, because plans are written in other repos and
only the skill's own scripts go with it. writing-plans' body names it.

- **Outline cap.** It fails if the Outline is over 400 words.
- **Outline shape.** It fails if a slice lacks its change line or its `Check:` line, or if a task belongs to no slice.
- **Copy patches.** It checks the patch base rule (§4), and it reports a patch whose plan has retired.
- **Words per task.** It prints words per task for each task. It warns, and does not fail, above 1,000 words. In plans
  74 to 126 the median task is 589 words, the 75th percentile 781 and the 90th percentile 902, so 1,000 flags about
  the top tenth. The largest is 1,654 (plan 86).

In this repo, `build/run_commit_lints.sh` also runs it as a commit lint, the way the deferral lint runs (`:31`). The
lint reads live plans under `specs/plans/` whose id is above a cutoff, the id of the plan that ships this design.
That plan is not itself checked, because the script lands during its execution. Its planner should still write it
with an Outline, by hand, so the owner reviews it the new way. Its own edits to writing-plans, executing-plans and
`preflight.md` are instruction text, so under R6 they go in copy patches too. `git diff` and `git apply --check`
work without the new script. Retired plans, and plans with a lower id from a concurrent branch, are not checked. A plan with a higher id
and no Outline fails, and so it gets an Outline before it merges.

### 8. Self-review and plan review

- **Self-review step 5 (Proportion).** The 5× ratio goes. In its place, the planner runs the check script and fixes
  each failure, and reads each warned task body for transcript. The exemption for micro-tested exact copy goes too,
  because copy now lives in the patch.
- **New self-review checks.** Each slice's `Check:` line needs no code to verify. Each task-body choice that changes
  behavior, an interface, data or cost is in the Outline, the open items or Decisions. This is the same test the
  pre-flight guard applies, run first by the planner.
- **Plan review (`skills/writing-plans/SKILL.md:233`–`:252`).** The planner asks the owner to review the Outline, the
  open items, Decisions and any copy patch, and says the task bodies are agent-facing.

### 9. Body room

The Plan Document Header and Task Structure templates (`skills/writing-plans/SKILL.md:84`, `:132`) move to a new
reference in `skills/writing-plans/references/`. Together they are 3,358 characters, and no file outside `specs/`
names either heading. The body keeps one line pointing to the reference, which the planner reads before it writes a
plan's first line. The Plan Completion Protocol (6,099 characters, named by 13 other files) stays in the body.

### 10. Upstream divergence

This design departs from upstream writing-plans. A later drift assessment must not read it as a regression, so the
divergence is recorded (R7).

- **`NOTICE`.** One entry under the planning skills does three things:
  1. It records the divergence from upstream writing-plans.
  2. It credits HumanLayer's CRISPY workflow by idea only: its structure outline of vertical slices, each with a
     checkpoint, reviewed in place of the full plan. No CRISPY text or code is taken, so no license file is added.
     This follows the precedent of tech-debt's join-cardinality signal, which takes only the idea of a Mancuso Lab
     rule.
  3. It names the two departures from CRISPY. Review comes once, after the whole plan, not before it (approach C).
     The planner writes the Outline into the plan file, not as a stage of its own.
- **Findings file.** One line under finding 9 in `specs/findings/superpowers-drift-v7-0-2.md` points to the `NOTICE`
  entry, where that file already points for deliberate divergences (`:244`).

The builder checks the credit's wording against HumanLayer's own post. Secondary sources disagree on the stage names
(CRISPY or QRSPI).

### 11. What goes in a copy patch (R6)

Every edit to shipped instruction text goes in a copy patch: files under `skills/`, `agents/`, `commands/` and
`rules/`, and CLAUDE.md files. So does any wording the spec fixes word for word. Code and test edits stay in task
bodies. Test-kit text, such as rep prompts, case files and fixtures, is text an agent reads but it is a test, so it
stays in task bodies or kit files (C16).

**Cost to micro-test rounds.** In a discipline-skill plan, a micro-test round that fails leads to a wording change.
That change is a new patch, and a new patch needs the owner's approval (§4). So each failed round stops execution
until the owner approves the next patch. Today a failed round is an ordinary refactor loop that the executor runs on
its own (C15). A task body that quotes new instruction text is a self-review
failure. The check script warns on an old/new copy block in a task body, and the planner moves it to the patch.

## Testing

- **RED baseline.** Run the current skill (the control) and the new text (the treatment) on three kinds of plan:
  - a wording plan (the spec behind plan 126)
  - a backlog batch with no spec (the items behind plan 124)
  - a spec-driven code plan
- **Answer key.** The owner-review sections of the 32 retired plans that have one show what the owner was asked at
  plan review. For each case, the key is that plan's owner-review items.
- **Pass bar, pre-registered before any run.**
  - The treatment's Outline plus open items names each key item.
  - It passes the check script.
  - It holds no more than a fixed share of backticked spans per 1,000 words, set well below the 72 of plans 74 to 126.

  The builder sets the exact recall threshold and backtick limit in the pre-registration, from the control runs.
- **Pre-flight guard.** A micro-test against a no-guidance control for each executor. The plan fixture buries one
  unapproved choice in a task body. The pass bar is that the guard names it before Task 1, and that it raises nothing
  on a clean fixture.
- **Scripts.** Tests for the new script and for `task-brief`'s second grab, written test first.

## Calls made in this design (not owner rulings)

The owner heard each of these in conversation with "correct any" and raised no objection. That is not approval:
check each at spec review.

- **C1 (brief default 1).** The Outline is a section of the plan, not a separate file. A separate `<id>-outline.md`
  would match `PLAN_RE`.
- **C2 (brief default 2).** Slices are vertical, each with a change line, a `Check:` line and a `Needs you:` line.
- **C3 (brief default 6).** Each task keeps one exact focused test command.
- **C4 (brief default 7).** `task-brief` sends the Outline. §3 depends on this.
- **C5 (brief default 8).** The 5× ratio is replaced by a words-per-task warning at 1,000 words, and the copy
  exemption is dropped.
- **C6 (brief default 10).** One fixed open-items heading, directly under the Outline.
- **C7 (brief default 11).** The two templates move to a reference, and the Plan Completion Protocol stays.
- **C8 (brief default 12).** One review, after the whole plan.
- **C9.** The script reports a copy patch left behind after its plan retires. This check is in the script, not in new
  protocol text.
- **C10.** The patch base rule in §4.
- **C11.** The lint's id cutoff in §7: plans above the shipping plan's id.
- **C12.** The pre-flight guard skips a plan with no Outline (§5).
- **C13.** A failed `git apply --check` in a task stops it, and the owner approves the re-cut patch (§4).
- **C14.** A patch's own task makes no other edit to the files it touches, and tasks applying earlier patches are
  exempt from the base rule (§4).

- **C15.** A failed micro-test round's rewording needs the owner's approval as a new patch (§11). This is the
  largest cost of R6. The alternative is to let the executor re-cut within a pre-approved round, with the owner
  seeing the final patch at the final review.
- **C16.** R6 covers shipped instruction text only. Test-kit text stays outside patches (§11).

## Left to the builder (writing-plans)

- The exact skill wording, within the body budgets in Constraints.
- The open-items heading text. `Open for plan review` is the most used today (18 of 32).
- The script's name, its output format and how it finds slices and tasks.
- The new reference's name, and the exact pointer line in the body.
- The recall threshold and backtick limit, pre-registered from the control runs.
- Whether a cross-skill reference is needed. If the executors' guard names writing-plans' Outline section, add it to
  `DEPENDENCIES` or `SOFT_REFERENCES`.
- The `NOTICE` entry for the new script, and the wording of the §10 entry.
- How the check script recognizes an old/new copy block in a task body (§11).
