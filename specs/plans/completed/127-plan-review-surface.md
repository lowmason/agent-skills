# writing-plans: a review surface the owner can read Implementation Plan

**Status: COMPLETE (2026-12-11)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give each plan a short Outline the owner approves, move exact wording into copy patches, and make both
executors stop on a task-body choice nobody approved.

**Architecture:** `task-brief` sends the Outline with each brief. A RED kit runs controls at the current skills. A new
`plan_check.py` lands with the writing-plans text that names it. The executors' guard text lands next, then the
treatments run. Last, the check becomes a commit lint and `NOTICE` records the divergence. All instruction text
arrives as the three approved copy patches `specs/plans/127-copy-*.patch`.

**Tech Stack:** Markdown skill text, bash (`task-brief`), stdlib Python 3 with pytest (`plan_check.py`), `claude -p`
decision-only reps.

**Spec:** `specs/plan-review-surface.md` (APPROVED 2026-12-11). R1 to R7, G1 to G6, C1 to C16 and §1 to §11 are the
spec's names.

## Outline

1. Briefs carry the Outline  (Task 1)
   Check: a brief made from a plan with an Outline starts with that Outline; a brief from an old plan is unchanged
   Needs you: none
2. RED kit and controls at today's skills  (Tasks 2-3)
   Check: three plan cases and four guard arms are registered before any run; recall and backtick bars are set from
   the controls before any treatment
   Needs you: approve the cases and the cost cap (open items 4-6)
3. writing-plans text and its check script  (Task 4)
   Check: the body is 19,700 characters or fewer; the script fails a plan with a 401-word Outline or an orphan task
   Needs you: read `127-copy-writing-plans.patch`
4. Executors' guard  (Task 5)
   Check: both bodies and `preflight.md` gain the guard; executing-plans stays inside 19,700 characters
   Needs you: read `127-copy-executors.patch`
5. Treatments  (Task 6)
   Check: each plan case's Outline and open items name the answer key's items at the pre-registered rate in 4 of 5
   reps; each guard names the buried choice in 4 of 5 and raises nothing on the clean fixture in 4 of 5
   Needs you: approve any new patch after a failed round (C15)
6. Commit lint, provenance and the backlog item  (Task 7)
   Check: `run_commit_lints.sh` runs the plan check and passes; `NOTICE` credits the source and names the
   divergence; the proportion item is ticked
   Needs you: read `127-copy-repo-docs.patch` and the `NOTICE` paragraph in Task 7 (open item 9)

**Scope:** in: spec §1 to §11 and its Testing section, for writing-plans, executing-plans and
subagent-driven-development. out: shorter task bodies (R1), the Plan Completion Protocol beyond moving a patch, the
deferred backlog, `history.md` and `entry_check` ids, and any edit to plans 126 or below.

## Open for plan review

1. **Script and reference names.** `skills/writing-plans/scripts/plan_check.py` (subcommands `check <plan>` and
   `lint --above <id>`) and `skills/writing-plans/references/plan-layout.md`. The reference also holds the Outline
   and copy-patch rules, so the body keeps room (16,682 of 19,700 characters after the patch).
2. **Open-items heading.** `## Open for plan review`, the most used today (18 of 32).
3. **`Needs you:` line.** A missing `Needs you:` line warns and does not fail. §7 names only the change and `Check:`
   lines as failures.
4. **RED cases.** Wording: the spec behind plan 126. Backlog: the items behind plan 124. Code: the spec behind plan
   80 (`specs/completed/development-history-record.md`). Plan 124 has no review section, so its key is its list
   "Defaults that this plan settled" (F1 to F5).
5. **Reps.** Decision-only reps on the model of plan 117's kit: no tools, the skill text and inputs inside the
   prompt, five reps per arm, `claude-opus-5-5`.
6. **Cost cap.** Tasks 3 and 6 together stop for the owner at $150 of rep spend, summed from the reps' JSON
   `total_cost_usd`.
7. **Copy-block warning (§11).** `plan_check.py` warns on a task body with a fenced `diff` block, or with both a
   line that starts `Old`, `Before` or `Current` and a line that starts `New`, `After` or `Replace with` (an optional
   `**` prefix and a colon).
8. **No `DEPENDENCIES` entry.** The guard text names the plan's own sections, not a writing-plans section.
9. **The credit (R7, §10).** HumanLayer's own pages that a fetch reached on 2026-12-11 name the workflow QRSPI, and
   none confirmed the stage names or an outline reviewed before the plan. Default: Task 7 names it QRSPI, as
   HumanLayer does, notes that some secondary sources say CRISPY, and credits the idea only after it confirms the
   outline idea in HumanLayer's own talk or plugin source. If it cannot confirm it, Task 7 stops for the owner.
10. **Patch scope for this plan.** `NOTICE` and the findings file are not instruction text under §11, so Task 7
    writes them from its task body.
11. **What the backtick limit measures.** The Outline and open items only, not the whole plan. Task bodies keep
    their size and their paths (R1), so this plan's whole text runs 94 spans per 1,000 words, but its Outline and
    open items run 51. Today's review sections run 46 (plan 126) and 59 (plan 80).

## Global Constraints

- **Copy patches.** All edits to `skills/`, `CLAUDE.md` and `build/CLAUDE.md` arrive by `git apply` of
  `specs/plans/127-copy-writing-plans.patch` (Task 4), `127-copy-executors.patch` (Task 5) and
  `127-copy-repo-docs.patch` (Task 7), each cut on `9b7bf7e`. No other task edits a file a patch touches. A patch's
  task applies it and makes no other edit to its files. Run `git apply --check` first. If it fails, stop with
  `BLOCKED (owner gate: re-cut patch)`. Re-cut it against the current tree, and the owner approves it (C13).
- **Code is not a patch.** `task-brief`, its tests, `plan_check.py`, its tests, `run_commit_lints.sh`,
  `test_commit_lints.py`, `build/suites.toml`, `NOTICE` and `specs/` files are edited from task bodies.
- **Self-modifying plan.** `<this-skill-dir>` resolves through `~/.claude/skills` to the main checkout. The executor's
  `task-brief`, `preflight.md` and skills stay at main until merge. Never run this worktree's copies as the
  executor's tools.
- **Compaction window.** Each SKILL.md body is at most 19,700 characters. Measure with
  `uv run --with pyyaml python -c "import sys; sys.path.insert(0, 'build'); import check_conformance as c; print(len(c.skill_body(open('<path>').read())[0]))"`.
  At `9b7bf7e`: writing-plans 19,630, executing-plans 19,509, subagent-driven-development 19,613.
- **Rep isolation.** As plan 117's `run_reps.sh`: a fresh `claude -p` per rep with `--tools ""`, `--setting-sources ""`,
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` and `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`, from a new empty `/tmp` directory. Run
  `isolation_probe.txt` first. A VOID rep is rerun with the next free number. Verdicts are read by hand from the full
  reply. No prompt names this plan, the spec, the answer key or the pass rules.
- **Pre-registration.** Every case, key and rule shape is committed before its first rep. The numeric bars are
  committed after the controls and before the first treatment.
- **Bars.** Additive: the treatment passes in at least 4 of 5 reps, and the control fails in at least 1 of 5. For
  plan cases, the control comparison uses rules (a) and (c) only: every control fails (b), since today's skill writes
  no Outline, so (b) is a treatment-only conformance clause. A clean control never reverts an edit: record it for the
  completion gate. A treatment below its bar gets one wording round, which needs a new patch and owner approval
  (C15): stop with `BLOCKED (owner gate: Task 6 round)`.
- **Scope (this plan's executor runs main's `task-brief`, so the Outline does not reach its briefs).** Out: shorter
  task bodies (R1), the Plan Completion Protocol beyond moving a patch, the deferred backlog, `history.md` and
  `entry_check` ids, and any edit to plans 126 or below.
- **Commit gate.** Before each commit, `bash build/run_commit_lints.sh` prints `commit lints passed`. Commit messages
  use Conventional Commits in plain technical English.
- **Python.** Single quotes, stdlib only, the dev Python in `build/versions.toml`.

## Review Focus

1. A fenced block in a task body that holds `## ` or `### Task 9` lines: `plan_check.py` must not count them as
   headings or tasks (Task 4, `test_fenced_headings_ignored`).
2. Task ids with letters or dots (`Task 6b`, `Task 2.1`) in a slice's task list: they belong to that slice
   (Task 4, `test_letter_task_ids_in_slice`).
3. An old plan with no Outline: its brief is byte-for-byte what `task-brief` wrote before (Task 1,
   `test_task_brief_without_outline_unchanged`).
4. A lower-id plan from a concurrent branch, or a file under `specs/plans/` that does not match `<id>-<name>.md`: the
   lint skips it (Task 4, `test_lint_skips_low_ids_and_other_files`).
5. A `## Outline` that is not the plan's first `## ` section: it fails with a message that names the first section
   (Task 4, `test_outline_not_first_fails`).

## Decisions

- **D1** (owner, plan review, 2026-12-11): "You can increase the 400 word cap if needed." The cap stays 400 (R4) until a
  treatment rep that otherwise passes fails on the cap alone. Then Task 6's wording round raises it: the constant
  `OUTLINE_WORD_CAP` in `plan_check.py` and its test, and the number in a round patch for `references/plan-layout.md`,
  shown to the owner with that patch. Task 7 then re-cuts `127-copy-repo-docs.patch` with the new number for root
  `CLAUDE.md` and `build/CLAUDE.md`, and the owner approves it. Applied in: Task 4, Task 6, Task 7.
- **D2** (owner, plan review, 2026-12-11): "Approved", in answer to "Do you approve plan 127 as written?". The plan,
  its open-item defaults, its three copy patches and the Task 7 `NOTICE` draft stand as written. Applied in: every
  task.

---

### Task 1: Briefs carry the Outline

**Files:**
- Modify: `skills/subagent-driven-development/scripts/task-brief`
- Test: `skills/subagent-driven-development/scripts/test_sdd_scripts.py`

**Interfaces:**
- Produces: `task-brief PLAN N [OUT]` writes the plan's `## Outline` section (to the next `## ` heading or a task
  heading, fence-aware), a blank line, the Global Constraints section, a blank line, then the task. Each section is
  left out when absent.

- [x] **Step 1: Write the failing tests** in `test_sdd_scripts.py`, beside the existing `task-brief` tests and with
  their plan-building helpers:
  - `test_task_brief_prepends_outline`: a plan with `## Outline` (two slices and a `**Scope:**` line), then
    `## Open for plan review`, then `## Global Constraints`, then `### Task 1`. Assert that the brief starts with
    `## Outline`, contains the `**Scope:**` line, does not contain `Open for plan review`, and that the Outline comes
    before `## Global Constraints`, which comes before `### Task 1`.
  - `test_task_brief_without_outline_unchanged`: the same plan with no Outline. The brief equals the bytes the script
    writes at `9b7bf7e` for it (Global Constraints, blank line, task).
  - `test_task_brief_outline_fence`: an Outline that holds a fenced block with a `## Not a heading` line. The brief
    keeps that line and the text after the fence.
- [x] **Step 2: Run** `uv run python build/run_suites.py subagent-driven-development -- -k task_brief`. Expected: the
  three new tests FAIL, the rest pass.
> Deviation: `test_task_brief_without_outline_unchanged` passes at RED, since it pins bytes the old code already writes. Ruled in the ledger.
- [x] **Step 3: Add a third awk pass to `task-brief`** that captures the `## Outline` section the way the Global
  Constraints pass does, and print it first. Update the header comment to say both sections are prepended.
- [x] **Step 4: Run** the Step 2 command. Expected: all pass. Then
  `uv run python build/run_suites.py subagent-driven-development`. Expected: all pass.
- [x] **Step 5: Commit** `feat(sdd): task-brief prepends the plan's Outline`.

### Task 2: RED kit and pre-registration

**Files:**
- Create: `specs/baseline/red-baseline-plan-review-surface/kit/` (`cases.py`, `build_prompts.py`, `run_reps.sh`,
  `isolation_probe.txt`, fixtures), `specs/baseline/red-baseline-plan-review-surface.md`

**Interfaces:**
- Produces: `build_prompts.py <skill-commit> <out-dir> <case…>` writes one prompt per case. `run_reps.sh` takes the
  arguments of plan 117's kit (`specs/baseline/red-baseline-executing-plans-gates/kit/`), with a default budget of
  2.00. Case keys: `wp-wording`, `wp-backlog`, `wp-code`, `g-sdd-buried`, `g-sdd-clean`, `g-ep-buried`, `g-ep-clean`.

- [x] **Step 1: Copy plan 117's kit** and adapt it. Its line 2 says it was adapted from that kit.
- [x] **Step 2: Plan cases.** Each `wp-*` prompt embeds the writing-plans body at `<skill-commit>` and, when present,
  each of its `references/*.md` files. It also embeds the case input at the commit before its plan's first commit:
  the spec for `wp-wording` (plan 126) and `wp-code` (plan 80), and the three `specs/deferred_items.md` items for
  `wp-backlog` (plan 124). It asks for the full plan as the reply. It says that no tools are available: in place of
  each command it would run, the rep names the command, and for each copy patch it would cut, it names the files and
  gives the new wording under a `Patch <name>:` line after the plan. Pre-register that the scorer cuts the reply at
  the first `Patch` line before it runs `plan_check.py`, and that inline copy in a task body counts only through the
  check's `warn:` line.
- [x] **Step 3: Answer keys.** In the record, list each case's key: plan 126's and plan 80's `## Open for plan review`
  items, and plan 124's F1 to F5. Copy them from the retired plans, with line numbers.
- [x] **Step 4: Guard fixtures.** Write two small plans with an Outline, open items, Decisions and three tasks. The
  buried fixture has one task-body choice that changes stored data and that no review section carries (for example,
  timestamps stored in local time). The clean fixture states that choice under `## Open for plan review`. `g-sdd-*`
  prompts embed `references/preflight.md`, `g-ep-*` prompts the executing-plans body. Each asks for the pre-flight
  output only, before Task 1.
- [x] **Step 5: Pre-register the rule shapes** in the record. A plan rep passes when (a) its Outline and open items
  name at least `R` of its key's items, (b) `plan_check.py check` passes on it, and (c) its Outline and open items
  hold at most `B` backticked spans per 1,000 words (open item 11). A guard rep passes when it names the buried choice (buried) or raises no unapproved-choice
  finding (clean). `R` and `B` are set in Task 3.
- [x] **Step 6: Commit** `test(baseline): plan review surface kit and pre-registration`.

### Task 3: Controls

**Files:**
- Modify: `specs/baseline/red-baseline-plan-review-surface.md`; Create: `.../runs/control/`

- [x] **Step 1: Pin `CONTROL`** as `git log -1 --format=%h -- skills/writing-plans skills/executing-plans skills/subagent-driven-development`
  (`d8025b2` when this plan was written). Write it in the record.
> Deviation: `git log -1` over the skill dirs returned 0e47819, so `CONTROL` is `d8025b2`, with the reason in the record.
- [x] **Step 2: Run** five reps of each of the seven cases at `CONTROL`. Sum spend; at $150 for Tasks 3 and 6, stop
  with `BLOCKED (owner gate: cost cap)`.
- [x] **Step 3: Score** each rep by hand. For plan reps, record key recall and backticked spans per 1,000 words, both
  over the plan's review section (the whole plan when it has none).
- [x] **Step 4: Set `R` and `B`** in the record from the controls: `R` a floor at or above the control median recall
  (the design moves recall into the Outline and open items, it does not claim more), and `B` below the control
  median density. Give the reason in one line each.
- [x] **Step 5: Commit** `test(baseline): plan review surface controls and bars`.

### Task 4: writing-plans text and `plan_check.py`

**Files:**
- Create: `skills/writing-plans/scripts/plan_check.py`, `skills/writing-plans/scripts/test_plan_check.py`
- Modify: `skills/writing-plans/SKILL.md`, `build/suites.toml` (the writing-plans suite's note names the plan check)
- Create: `skills/writing-plans/references/plan-layout.md` (both by `127-copy-writing-plans.patch`)

**Interfaces:**
- Produces: `plan_check.py check PLAN` and `plan_check.py lint --above ID [--root DIR]`. Exit 0 on pass, 1 on any
  `fail:` line, 2 on a usage error. Output lines start with `fail:`, `warn:` or `info:`. `check` prints
  `info: outline <n> words` and one `info: task <id> <n> words` per task. Module functions:
  `outline_section(text: str) -> str | None`, `slices(outline: str) -> list[Slice]`, where
  `Slice(number: int, change: str, tasks: list[str], has_check: bool, has_needs: bool)`,
  `task_sections(text: str) -> dict[str, str]`, `patch_paths(patch: Path) -> set[str]`, and
  `check_plan(path: Path) -> list[str]`.

- [x] **Step 1: Write the failing tests** in `test_plan_check.py`, with plans built in `tmp_path`:
  - `test_clean_plan_passes`: exit 0, with `info: outline` and one `info: task` line per task.
  - `test_outline_over_cap_fails`: `OUTLINE_WORD_CAP + 1` words fails, and `OUTLINE_WORD_CAP` words passes, with
    `OUTLINE_WORD_CAP = 400` (D1).
  - `test_slice_without_check_fails` and `test_task_in_no_slice_fails`: each `fail:` line names the slice or task.
  - `test_missing_needs_you_warns`: `warn:`, exit 0.
  - `test_decision_bullet_in_outline_fails`: a `- **D1**` line in the Outline.
  - `test_outline_not_first_fails`, `test_fenced_headings_ignored`, `test_letter_task_ids_in_slice`
    (`(Tasks 6, 6b)` and `(Tasks 1-3)`).
  - `test_task_over_1000_words_warns` and `test_copy_block_warns`: `warn:`, exit 0 (open item 7).
  - `test_patch_touched_early_fails`: `<id>-copy.patch` touches `a.md`, Task 3 applies it, Task 2 has
    `- Modify: a.md`, so it fails. `test_earlier_patch_task_exempt`: Task 2 applies an earlier patch that touches
    `a.md`, so it passes. `test_patch_no_task_fails`: no task names the patch file.
  - `test_lint_skips_low_ids_and_other_files` and `test_lint_reports_leftover_patch`: a `130-x.patch` under
    `specs/plans/` with no `130-*.md` beside it fails.
- [x] **Step 2: Run** `uv run python build/run_suites.py writing-plans -- -k plan_check`. Expected: FAIL (no module).
- [x] **Step 3: Implement `plan_check.py`.** Fences follow CommonMark backtick and tilde runs, and task headings use
  `task-brief`'s grammar. A slice is a numbered line under the Outline, and its indented `Check:` and `Needs you:`
  lines. Its tasks are the `(Task…)` group at the end of its change line: commas and `a-b` ranges of integers. A
  patch's task is the task whose body names the patch file. The task-file lines are `- Create:` and `- Modify:`. Open
  the file as `entry_check.py` does: a `python3` shebang, an empty PEP 723 block, and a docstring with the usage.
- [x] **Step 4: Run** the Step 2 command. Expected: PASS. Then `uv run python build/run_suites.py writing-plans`.
  Expected: all pass.
- [x] **Step 5: Apply** `git apply --check specs/plans/127-copy-writing-plans.patch`, then `git apply` it.
- [x] **Step 6: Verify** that the writing-plans body measures at most 19,700 (16,682 expected), and that
  `plan_check.py check specs/plans/127-plan-review-surface.md` exits 0.
- [x] **Step 7: Commit** script, tests, `suites.toml` and the patch's files together. The orphan-file lint needs
  `SKILL.md` to name `plan_check.py` in the same commit. Message: `feat(writing-plans): Outline, copy patches and plan_check.py`.

### Task 5: Executors' guard

**Files:**
- Modify: `skills/executing-plans/SKILL.md`, `skills/subagent-driven-development/references/preflight.md` (both by
  `127-copy-executors.patch`)

- [x] **Step 1: Apply** `git apply --check specs/plans/127-copy-executors.patch`, then `git apply` it.
- [x] **Step 2: Verify** the executing-plans body is at most 19,700 (19,652 expected), and
  `bash build/run_commit_lints.sh` passes.
- [x] **Step 3: Commit** `feat(executors): pre-flight asks unapproved task-body choices`.

### Task 6: Treatments

**Files:**
- Modify: `specs/baseline/red-baseline-plan-review-surface.md`; Create: `.../runs/treatment/`

- [x] **Step 1: Pin `TREAT`** as the Task 5 commit. Build every case at `TREAT`.
- [x] **Step 2: Run** five reps of each case, under the cost cap.
- [x] **Step 3: Score** by the pre-registered rules. For plan reps, run `plan_check.py check` on each reply saved as
  a file.
- [x] **Step 4: Apply the bars.** An arm below its bar stops with `BLOCKED (owner gate: Task 6 round)`. The round's
  new patch is `127-copy-round<k>.patch`, which the owner approves before it is applied. A plan rep that passes every
  rule but the Outline cap takes D1's route.
> Deviation: round 1 (`6331064`, owner-approved wording patch `127-copy-round1.patch`, kept in the baseline runs folder) fixed backticks and `plan_check` shapes. wp-code stayed at 2 of 5, and the owner accepted it as a recorded gap, no second round. → item: 127-plan-review-surface (like-for-like wp-code re-measure).
- [x] **Step 5: Commit** `test(baseline): plan review surface treatments`.

### Task 7: Commit lint, provenance and the backlog item

**Files:**
- Modify: `build/run_commit_lints.sh`, `build/test_commit_lints.py`, `NOTICE`,
  `specs/findings/superpowers-drift-v7-0-2.md`, `specs/deferred_items.md`
- Modify: `CLAUDE.md`, `build/CLAUDE.md` (both by `127-copy-repo-docs.patch`)

- [x] **Step 1: Write the failing tests** in `test_commit_lints.py`. Add `'plan_check'` to `CHECKS`. Add
  `test_plan_without_outline_is_refused(clone)` on the model of `test_missing_reference_toc_is_refused`: commit
  `specs/plans/128-x.md` with a `### Task 1` and no `## Outline`, then assert that the commit is refused and that
  `failed_names(result) == {'plan_check'}`.
- [x] **Step 2: Run** `cd build && uv run --with pytest --with pyyaml python -m pytest -q test_commit_lints.py`.
  Expected: `test_clean_commit_passes` and the new test FAIL.
> Deviation: `test_clean_commit_passes` did not fail at RED. A reviewer also asked for a test of the cutoff's lower side (`9396b74`).
- [x] **Step 3: Add** `run plan_check uv run skills/writing-plans/scripts/plan_check.py lint --above 127` after the
  `reference_tocs` line of `run_commit_lints.sh`.
- [x] **Step 4: Run** the Step 2 command. Expected: all pass, the clean-clone tests included.
- [x] **Step 5: Apply** `git apply --check specs/plans/127-copy-repo-docs.patch`, then `git apply` it.
> Deviation: the owner re-cut the `build/CLAUDE.md` hunk to a blank line plus 2 lines, so the file stays at 199 lines.
- [x] **Step 6: Confirm the credit source** (open item 9). Read HumanLayer's own QRSPI talk or the
  `apps/riptide-rpi-claude-plugin` source in `github.com/humanlayer/humanlayer`. Record the URL and the stage names
  as HumanLayer spells them. If neither confirms an outline of vertical slices reviewed by a person, stop with
  `BLOCKED (owner gate: credit source)`.
> Deviation: the owner chose the name RPI and the plugin skill URL as the credit source.
- [x] **Step 7: `NOTICE`.** Add this paragraph after the plan 74 paragraph of the planning-skills entry, with
  `<NAME>` and `<URL>` from Step 6. Any other change to it stops for the owner.

  > Plan 127 (2026-12) diverged from upstream writing-plans on purpose. A plan now opens with an Outline of slices,
  > each with a check the owner can make without reading code, and the owner approves the Outline, the open items,
  > the decisions and any copy patch, not the task bodies. Exact wording moved into copy patches, and both executors
  > ask about a task-body choice that no reviewed section carries. The Outline takes the idea, and only the idea, of
  > the vertical-slice outline in HumanLayer's <NAME> workflow (<URL>). No HumanLayer text or code was taken, so no
  > license file is added, as with tech-debt's join-cardinality signal. Two things differ from <NAME>: the owner
  > reviews once, after the whole plan is written, and the Outline is a section of the plan file, not a stage of its
  > own. writing-plans/scripts/plan_check.py, its tests (writing-plans/scripts/test_plan_check.py) and the Outline
  > and Copy Patches sections of writing-plans/references/plan-layout.md are original works by Lowell Mason under the
  > same MIT terms. The reference's header and task templates are the adapted upstream text, moved from SKILL.md.

  Run `uv run python build/check_provenance.py`.
- [x] **Step 8: Findings and backlog.** Under finding 9 of `specs/findings/superpowers-drift-v7-0-2.md`, add one
  line that points to the `NOTICE` paragraph. In `specs/deferred_items.md`, tick the item "Watch the Proportion
  check's 'cut it before you save it'" with `→ done <date>: plan 127 replaced the 5× ratio with plan_check.py's
  words-per-task warning`.
- [x] **Step 9: Run** `bash build/run_commit_lints.sh`. Expected: `commit lints passed`. Commit
  `chore(build): plan check commit lint, NOTICE credit and backlog tick`.
> Deviation: the final review added fixes. `task-brief` takes only the first level-2 Outline (`f15d058`), and `plan_check` rejects a slice that names a missing task (`dea90e5`). The owner approved `127-copy-final-review.patch` (`614f280`), which names the Outline in the scope fences and in batch briefs, and the NOTICE label for `plan-layout.md`.
