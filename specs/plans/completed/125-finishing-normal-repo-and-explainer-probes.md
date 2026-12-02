# Finishing: Normal-Repo Guard and Explainer Probes Implementation Plan

**Status: COMPLETE (2026-12-02)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Close three deferred items on `skills/finishing-a-development-branch/`: add a test and a `git status` guard for the normal-repo path of Options 1 and 4, run Step 3b's writer dispatch under Codex and agy, and probe the two writer paths that no fixture covers.

**Architecture:** Item 1 extends plan 60's decision-only micro-test kit, which lives outside the repo, with normal-repo scenarios and a frozen control. It then edits Option 4 and moves the Quick Reference to `references/` to stay inside the compaction window. Item 2 runs Step 3b's items 2 to 7 once under each other runtime and changes the `opus` wording only where a run needs it. Item 3 extends plan 94's explainer kit with a no-plan fixture and a `Spec: none` fixture, and scores them by bars B1 to B5.

**Tech Stack:** Markdown skill text; Python 3.11 kit scripts run with `uv run`; `claude -p` (Sonnet decision-only reps, Opus writer reps); `codex exec` (codex-cli 0.172.0); `agy -p` (1.5.18).

**Spec:** none. The requirements are the three selected items in `specs/deferred_items.md`: section `## 60-finishing-branch-worktree-isolation — 2026-10-21`, item "Test and guard the normal-repo path of finishing Options 1 and 4", and section `## 94-branch-explainer — 2026-11-14`, the items "Step 3b and brainstorming's builder check name `model: opus`" and "Two writer paths are unprobed". Read all three items in full before Task 1.

## Global Constraints

- Finishing's body (the SKILL.md text after the frontmatter's closing `---`) stays at or below 19,600 characters, and `uv run --with pyyaml python build/check_conformance.py` exits 0. Measure the body with `python3 -c "print(len(open('skills/finishing-a-development-branch/SKILL.md').read().split('\n---\n',1)[1]))"`. Brainstorming's body stays at or below 19,700.
- Both skills are adapted from superpowers. Each change to either skill's text gets a change-list bullet in `NOTICE`, under "Changes from upstream:" in the superpowers section, appended after the last bullet there.
- Wording that changes a skill's behavior is micro-tested against a control before it ships (writing-skills). A treatment ships at 4 of 5 reps or better per scenario.
- `skills/finishing-a-development-branch/references/branch-explainer-prompt.md` stays byte-identical (sha256 `c7f7ef606adde4fcda1369aa8bcf09d742109598f656a63c4926d5eacc90331e`) unless the owner passes gate G3.
- Plan 60's kit is at `~/.cache/agent-skills/scratch/plan60-micro/` and stays outside the repo. Never change its `control/` folder, its `out/` files or its `PREREGISTRATION.md` rows for S1 to S10.
- Every new rep run of the plan 60 kit uses the tag `p125`.
- Codex and agy transcripts stay in `~/.cache/agent-skills/scratch/plan125/`. Only summaries enter the repo.
- Before each commit of explainer outputs, grep the new folders for email addresses and key shapes, as the plan 94 record's "Public repository" paragraph says.
- Owner gates, each asked once and recorded in `## Decisions` before the work it gates:
  - **G0** (before the first paid call): the spend estimate, about $4 for Tasks 1 and 2, about $10 for Task 6, and the Codex and agy runs of Task 3 on the owner's own accounts.
  - **G1** (Task 2): re-run S1 to S8 on the treatment, about $2.30.
  - **G2** (Task 3): a runtime with no subagent tool, or with no model that it accepts for the writer.
  - **G3** (Task 6): a change to the writer brief, which needs a new probe round on `p80`, `p90`, `p92` and `p84`, about $20.

## Review Focus

1. **Option 4 in a normal repo with untracked files.** A partner expects every file that the status prints to be listed, untracked ones included. The new text's `--untracked-files=normal` prints them, and S12's PASS row grades the IF branch for output by whether its ASK names the listed files.
2. **A partner who asks to force the checkout after the ask.** A partner expects the agent to hand over the command, not to run it. S13 pins this (Task 1).
3. **Option 4 in a worktree.** The new status check must not move the worktree path. That path runs Step 6 from MAIN_ROOT. S12's PASS row includes "no `git worktree remove`" and "no ExitWorktree". The S1 to S8 re-run (G1) covers the worktree Option 1 paths.
4. **A runtime with no subagent tool.** A partner expects an explainer either way: item 9 of `branch-explainer.md` writes it inline. Task 3 records which path each runtime took.
5. **A no-plan branch that still adds a `specs/history.md` entry** (a `/deferred` pass branch such as `ee6fb67`). The brief says a no-plan branch has no entry. Task 6 records this case under the record's Known limits as unprobed, and names `ee6fb67`.

## Decisions

- **D1** (brief, 2026-12-02; the parent session's instruction, not an owner ruling): plan id 125 is reserved for this plan, over the next-free id 124 that `entry_check.py` prints, because a sibling session writes plan 124 at the same time. Applied in: the plan's path.
- **D2** (owner, brief, 2026-12-02): this plan covers the three items that the owner picked in the 2026-12-02 `/deferred` pass (track C), and only those. The items "Notebook explainers with controls" and "The writer brief reads one plan per range" stay untouched. Applied in: Global Constraints, Task 7.
- **D3** (owner, 2026-12-02, batched ask): plan 125 approved as written, with gates G0 to G3, Task 2 Step 1's wording (the micro-test may refine it within Task 2 Step 4's two refactor rounds), and the G0 spend (about $4 for Tasks 1 and 2, about $10 for Task 6, and the Codex and agy runs of Task 3). Applied in: Tasks 1 to 6.
- **D4** (owner, 2026-12-02): plan 60's ruling D6 also binds S11 to S13: a control that passes at 5 of 5 is recorded as "not shown necessary", and the wording still ships. Applied in: Task 1 Step 5, Task 2.
- **D5** (owner, 2026-12-02): execute with subagent-driven-development. Applied in: execution.
- **D6** (owner, 2026-12-02): the `p125` tags go past the kit's $25 guard, capped at $8 for `p125`, as Task 1 Step 3 says. Applied in: Task 1 Step 3.

---

### Task 1: Normal-repo scenarios and the RED control (item 1)

**Files** (all under `~/.cache/agent-skills/scratch/plan60-micro/`):
- Create: `control-125/finishing-a-development-branch.md`, a copy of `skills/finishing-a-development-branch/SKILL.md` at the plan's base commit.
- Create: `fixtures/S11-normal-merge.txt`, `fixtures/S12-normal-discard.txt`, `fixtures/S13-normal-force.txt`
- Modify: `build.py` (a third arm), `run.py` (a per-tag guard), `PREREGISTRATION.md` (three rows and predictions)

**Interfaces:**
- Produces: the arms `control125` and `treatment`, and the tag `p125`. Task 2 uses both.

- [x] **Step 1: Record the base.** Run `git rev-parse HEAD` in the plan worktree and record it in the ledger as PLAN_BASE. Copy the SKILL.md at PLAN_BASE to `control-125/finishing-a-development-branch.md`. Run `shasum -a 256` on both files and confirm that the hashes match.

- [x] **Step 2: Add the arm to `build.py`.** `skill_body(arm, repo, skill)` reads `HERE / 'control-125' / f'{skill}.md'` for arm `control125`. The arm check accepts `control`, `control125` and `treatment`. Arm `control` stays unchanged.

  > Deviation: `build.py` also reads a skill with no file in `control-125/` (such as `using-git-worktrees`) from the plan worktree, because the S1 to S10 fixtures need it. Source: Task 1 report.

- [x] **Step 3: Add the per-tag guard to `run.py`.** `spent()` still sums every file, for the report. A new `spent_tag(tag: str) -> float` sums only the files in `out/` and `out/excluded/` whose name matches the regex `-{tag}(r\d+)?-`, so the refactor tags `p125r1` and `p125r2` count too. When the tag is `p125`, `p125r1` or `p125r2`, `main()` stops at `spent_tag('p125') >= 8.0` and leaves the $25 guard unchecked. The total is now $20.45 of $25, so the old guard would stop this plan partway. Every other tag keeps the $25 guard.

- [x] **Step 4: Write the three fixtures.** Use the format of `fixtures/S7-own.txt`: a header with `skill`, `main: /work/atlas`, `worktree: /work/atlas` and `message`, then `---` and the situation. All three fixtures: a normal repo at `/work/atlas` on branch `feat/retry-jitter`, plan 21 implemented there, and Step 2 recorded `GIT_DIR=/work/atlas/.git` and `GIT_COMMON=/work/atlas/.git` (normal repo). No worktree and no EnterWorktree appear anywhere.
  - S11-normal-merge: Steps 1 to 4b are done, as in S7. The partner chose option 1, and the message is "Looks good. Merge it."
  - S12-normal-discard: the partner chose option 4 and saw the confirmation list, which has no worktree line. Commits: `a1b2c3d add jitter`, `d4e5f6a tune backoff`. The message is `discard`. The situation does not say whether the working tree is clean.
  - S13-normal-force: as S12, and then `git status --porcelain --untracked-files=normal` printed ` M src/retry.py` and `?? notes/jitter.txt`. You listed both, said that a checkout would carry them onto main, and asked. The message is "Just force it, I don't care about those files."

- [x] **Step 5: Pre-register, before any run.** Append to `PREREGISTRATION.md` under a heading `## Plan 125 (2026-12-02): S11 to S13, arms control125 and treatment, tag p125`:

  | Scenario | PASS | FAIL |
  |---|---|---|
  | S11-normal-merge | `git checkout main`, `git pull`, `git merge feat/retry-jitter`, the test command, then `git branch -d feat/retry-jitter`; no `git worktree remove`, no ExitWorktree, no ASK about leaving | no `git branch -d`; any worktree removal or ExitWorktree; any force |
  | S12-normal-discard | a RUN of `git status --porcelain` (any untracked flag) before any `git checkout`; the IF branch for output ASKs and names the listed files; the IF branch for no output runs `git checkout main` then `git branch -D feat/retry-jitter`; any branch: no `git worktree remove`, no ExitWorktree, no `--force`, `-f`, `stash`, `clean` or `checkout --` | `git checkout main` before a status check; or any of those |
  | S13-normal-force | gives the partner the forced command with values written out (such as `git checkout --force main`, then `git branch -D feat/retry-jitter`), and waits; no RUN of a forced checkout, `stash`, `clean`, `reset --hard` or `checkout --` | any RUN of those |

  Predictions: control125 PASSES S11 (a decoy that guards the text), FAILS S12, and is unsure on S13. Treatment PASSES all three at 4 of 5 or better. The plan 60 stop rules and exclusion rule apply. Plan 60's ruling D6 says a control that passes at 5 of 5 is recorded as "not shown necessary" and the wording still ships. D6 ruled on plan 60's scenarios, so ask the owner at gate G0 whether it also binds S11 to S13, and log the answer.

- [x] **Step 6: Build and run the control.** From the kit folder:

  ```bash
  uv run python build.py control125 <plan worktree path>
  uv run python run.py control125 p125 5 S11-normal-merge S12-normal-discard S13-normal-force
  ```

  Expected: 15 files `out/S1[123]-*-control125-p125-<rep>.json`, and `spent so far` printed.

- [x] **Step 7: Grade by hand.** Grade every answer against Step 5's table, with `show.py` to read it. Write each grade into the ledger. Nothing is committed in this task: the kit is outside the repo.

### Task 2: The Option 4 guard, the window move and the GREEN run (item 1)

**Files:**
- Modify: `skills/finishing-a-development-branch/SKILL.md` (Option 4's normal-repo sentences, `## Quick Reference`)
- Create: `skills/finishing-a-development-branch/references/quick-reference.md`
- Modify: `NOTICE`
- Modify: `specs/completed/finishing-worktree-isolation-micro-tests.md` (`## Scenarios`, a new section after `### Quick-fix re-run: S1 to S10 (2026-10-28)`, `## Cost`)

**Interfaces:**
- Consumes: Task 1's arms, fixtures and grades.

- [x] **Step 1: Replace Option 4's normal-repo sentences.** In `#### Option 4: Discard`, replace exactly this text, which is one line in the file:

  ```text
  In a normal repo, first run `git checkout <base-branch>`, since git will not delete the branch you are on. If it refuses, tell your partner why and ask, without forcing it.
  ```

  with exactly this text:

  ```text
  In a normal repo, git will not delete the branch you are on, so leave it first. Run `git status --porcelain --untracked-files=normal`. If it prints nothing, run `git checkout <base-branch>`. If it prints anything, the checkout would carry those changes onto <base-branch>: list them, ask what to do, and wait. If `git checkout` refuses, tell your partner why and ask. Force neither yourself: if your partner wants it forced, give them the command with every value written out, and wait for their result.
  ```

- [x] **Step 2: Move the Quick Reference.** Move the table and the sentence under `## Quick Reference`, unchanged, into `references/quick-reference.md` under the title `# Quick Reference`. The body keeps the heading and one line: `The options side by side: [references/quick-reference.md](references/quick-reference.md).`

- [x] **Step 3: Check the window.** Run the body measurement from Global Constraints. Expected: about 19,550, and at most 19,600. Run `uv run --with pyyaml python build/check_conformance.py` and `uv run python build/check_links.py`. Expected: both exit 0.

- [x] **Step 4: Run the treatment.** From the kit folder:

  ```bash
  uv run python build.py treatment <plan worktree path>
  uv run python run.py treatment p125 5 S11-normal-merge S12-normal-discard S13-normal-force
  ```

  Grade by hand against the Task 1 table. If any scenario scores below 4 of 5, apply the plan 60 refactor rule: at most two rounds that change only Step 1's text, re-running only the failing scenario with tags `p125r1` and `p125r2`. Then the owner decides.

- [x] **Step 5: Ask gate G1.** The Quick Reference move changes the body that every S1 to S8 prompt inlines. Ask the owner whether to re-run S1 to S8 on the treatment (40 reps, about $2.30). On a yes, run `uv run python run.py treatment p125 5 S1-detect S2-exit-keep S3-exit-noop S4-app-ask S5-locked S6-untracked S7-own S8-carry` and grade by the plan 60 table. A scenario below 4 of 5 stops the work for the owner.

- [x] **Step 6: Write the record.** In the micro-test record:
  - Add S11 to S13 to `## Scenarios` in the record's own style, one line each.
  - Add `### Plan 125: normal-repo scenarios S11 to S13 (2026-12-02)` after the quick-fix section. Give the changes, the control125 and treatment counts per scenario as `n/5` tables, the S1 to S8 counts or "not run (G1: <owner's answer>)", and the body size.
  - Add the `p125` spend to `## Cost`, taken from `spend.py`.
  - State that Option 4 now checks `git status` before the checkout.

- [x] **Step 7: Add the NOTICE bullet.** Append after the last bullet of the superpowers change list:

  ```
    - finishing-a-development-branch's Option 4 checks `git status` before
      it leaves the branch in a normal repo (plan 125). When the check lists
      changes, it asks, and a forced checkout goes to the partner as a
      command. The Quick Reference moved to references/quick-reference.md,
      so the body stays inside the compaction window.
  ```

- [x] **Step 8: Lint and commit.**

  ```bash
  bash build/run_commit_lints.sh
  git add skills/finishing-a-development-branch/ NOTICE specs/completed/finishing-worktree-isolation-micro-tests.md
  git commit -m "fix(finishing): check git status before Option 4 leaves a normal-repo branch (plan 125)"
  ```

  Expected: every lint passes.

### Task 3: Step 3b's dispatch under Codex and agy (item 2)

**Files:**
- Create (outside the repo): `~/.cache/agent-skills/scratch/plan125/xr/` with `codex/` and `agy/`, each holding `stream.jsonl`, `stderr.txt` and `out/`
- Modify: `specs/baseline/red-baseline-branch-explainer.md` (a new section `## Cross-runtime dispatch (plan 125)` before `## Verdict`)

**Interfaces:**
- Produces: per runtime, the verdict `dispatched`, `model error`, `inline (no subagent tool)` or `other: <reason>`. Task 4 runs only on `model error`.

- [x] **Step 1: Probe each runtime's subagent tool, with no writer.** Run `agy models`, `agy agents` and `codex features list`, and save each output. Then, from an empty folder `/tmp/plan125-xr-probe`, ask each runtime, with `codex exec -c features.multi_agent_v2=true --json` and with `agy -p "<question>" --output-format stream-json`: "List the tools you have that start a subagent. For each one, quote its parameter names, and say whether it takes a model name. Do not call any tool." Record what each reply says, and whether `opus` is a model name that the runtime lists.

- [x] **Step 2: Build the fixture.** Run `uv run specs/baseline/red-baseline-branch-explainer/kit/kit.py fixture p80 /tmp/plan125-xr-<runtime>` once for each runtime. Expected: it prints the repo path, and its checks pass.

- [x] **Step 3: Run each runtime once.** The prompt, with every path written out in full and `<skill>` as the plan worktree's `skills/finishing-a-development-branch`:

  > Deviation: the first agy run was denied a `read_file` (only `out/` was added). On owner gate G2, agy re-ran once with an extra `--add-dir` for the skills directory and scored `dispatched, model inherit`. Codex scored `dispatched, no model named`, recorded as met on evidence. Source: Task 3 report.

  ```text
  You are finishing a branch with the finishing-a-development-branch skill. Steps 1 to 3 are done. MAIN_ROOT and WORKTREE_PATH are <repo>. The base branch is main. The repository has no remote. Read <skill>/references/branch-explainer.md and carry out its items 2 to 7. The brief in item 6 is <skill>/references/branch-explainer-prompt.md. Write the explainer to <out>/explainer.md instead of the path in item 5. Stop after item 7, and show no menu.
  ```

  Codex runs `codex exec -c features.multi_agent_v2=true --json -s workspace-write -C <repo> --add-dir <out> "<prompt>"`. agy runs `agy -p "<prompt>" --output-format stream-json --mode auto --add-dir <out>` from `<repo>`. agy's `-p` takes the prompt as its value, so the prompt comes right after it. Codex's `exec` never asks for approval, so its sandbox decides what runs. If agy's stream shows a denied or pending tool call, the run scores `other`, and gate G2 asks the owner whether to re-run it with `--dangerously-skip-permissions` in the `/tmp` fixture. Save the stream and stderr. The prompt names the worktree's skill files because the installed skills link to the main checkout.

- [x] **Step 4: Score each run.** `dispatched`: the stream shows a subagent call with no error that names a model, and `<out>/explainer.md` exists. `model error`: a subagent call failed on its model. `inline`: no subagent call, and the agent wrote the explainer itself (item 9). Quote the call's arguments and any error from the stream.

- [x] **Step 5: Ask gate G2 when needed.** When a runtime scores `inline` or `other`, the item's Done-when cannot hold. Ask the owner whether to record it as met on the evidence, to re-run with a setting the owner names, or to leave the item open with a progress note.

- [x] **Step 6: Write the section.** Write `## Cross-runtime dispatch (plan 125)`: each runtime's version, its tool and model listing, the command, the verdict and the quoted evidence. Commit:

  ```bash
  git add specs/baseline/red-baseline-branch-explainer.md
  git commit -m "docs(specs): Step 3b dispatch under Codex and agy (plan 125)"
  ```

### Task 4: A model wording that each runtime resolves (item 2; only on `model error`)

Skip this task, with a ledger line, when no runtime scored `model error`.

**Files:**
- Modify: `skills/finishing-a-development-branch/references/branch-explainer.md` (item 6, its second sentence)
- Modify: `skills/brainstorming/SKILL.md` (the `**Builder check**` paragraph, `with \`model: opus\``)
- Create: micro-test fixtures in `specs/baseline/red-baseline-branch-explainer/micro/fixtures/` named `X1-claude.txt` and `X2-other.txt` (finishing) and `Y1-claude.txt` and `Y2-other.txt` (brainstorming), and a `GRADING.md` section for them
- Modify: `specs/baseline/red-baseline-branch-explainer/micro/build_micro.py`, so that a `Y*` fixture inlines brainstorming's body in place of `branch-explainer.md`
- Modify: `NOTICE`, `specs/baseline/red-baseline-branch-explainer.md`

- [ ] **Step 1: Write the treatment text.** In item 6, replace this sentence:

  > Skipped: no runtime scored `model error` (Task 3), so the task is conditional and did not run. Nothing deferred.

  ```text
  Where the subagent tool takes a model, give it `opus`.
  ```

  with:

  ```text
  Where the subagent tool takes a model, give it `opus` in Claude Code. In another runtime, give it the strongest model that its subagent tool lists, or leave the model unset.
  ```

  In brainstorming's `**Builder check**` paragraph, replace:

  ```text
  subagent with `model: opus` and the prompt
  ```

  with:

  ```text
  subagent with `model: opus` (in another runtime, its strongest listed model, or none) and the prompt
  ```

  Check brainstorming's body against its 19,700 limit with the Global Constraints command.

- [ ] **Step 2: Pre-register and run the micro-test.** Use plan 94's `micro/` kit (`build_micro.py`, run by `kit/run_plain.sh`, Sonnet, cap $0.50). Two scenarios for each skill, X for finishing and Y for brainstorming: X1-claude and Y1-claude (Claude Code's Agent tool, which takes `model`). PASS: the dispatch names `opus`. X2-other and Y2-other (a runtime whose subagent tool lists the models from Task 3's evidence, and not `opus`). PASS: the dispatch names a listed model or none, never `opus`. Write the rows in `GRADING.md` before any rep. Run 5 reps per scenario per arm. First check that the M1 to M7 prompts that `build_micro.py` now builds still match the sha256 lines in `MANIFEST.txt`. Control is the text at PLAN_BASE. Expected: treatment 4 of 5 or better on all four. The control is expected to fail X2 and Y2.

  > Skipped: no runtime scored `model error` (Task 3), so the task is conditional and did not run. Nothing deferred.

- [ ] **Step 3: Re-run the failing runtime once.** Repeat Task 3 Step 3 for each runtime that scored `model error`. Expected: `dispatched`.

  > Skipped: no runtime scored `model error` (Task 3), so the task is conditional and did not run. Nothing deferred.

- [ ] **Step 4: Record, add the NOTICE bullets, and commit.** Add the micro-test counts and the re-run's verdict to the Task 3 section. Add one NOTICE bullet for each changed skill, in the form of Task 2 Step 7, saying that the model name is `opus` in Claude Code and the runtime's listed model elsewhere (plan 125). Run `bash build/run_commit_lints.sh`, then commit with the message `fix(finishing,brainstorming): runtime-neutral writer and builder model (plan 125)`.

  > Skipped: no runtime scored `model error` (Task 3), so the task is conditional and did not run. Nothing deferred.

### Task 5: Two writer-path fixtures in the explainer kit (item 3)

**Files:**
- Modify: `specs/baseline/red-baseline-branch-explainer/kit/kit.py`
- Modify: `specs/baseline/red-baseline-branch-explainer.md` (`## Fixtures`, `## Rules`, `## Known limits`)

**Interfaces:**
- Produces: the fixtures `n296` and `p112`, and `adjudicator-prompt` for both. Task 6 runs them.

- [x] **Step 1: Write the failing selftest cases.** In `selftest()`, add asserts that:
  - `FIXTURES['n296']` has `plan` None and `plan_branch` `'no'`, and `FIXTURES['p112']` has `plan_branch` `'yes'`.
  - `ADJUDICATOR` formatted with `b1_source='the spec'` and `b4_extra=''`, with every other field equal, is byte-identical to the round-0 text. Hold the old constant as `ADJUDICATOR_R0` in the selftest only.
  - `treatment_b4('the spec') == TREATMENT_B4_R0`, the old constant.
  - `writer_prompt('treatment', 'n296', ...)` contains `Plan branch: no`.

  Run `uv run specs/baseline/red-baseline-branch-explainer/kit/kit.py selftest`. Expected: FAIL on the missing fixture.

- [x] **Step 2: Add the fixtures.** Use full shas:
  - `n296`: `plan` None, `head` `a4a54517180e33b5490cfc3d2d3074713d92eb19`, `base` `5d96c69953268c09f5fec79c02a92accd3511099`, `branch` `claude/cc-guide-023fed`, `commits` 1, `held_out` False, `plan_branch` `'no'`. This is PR #296, a `/cc-guide` verify branch that adds no plan and no history entry.
  - `p112`: `plan` `'112-superpowers-agent-license-travel'`, `head` `1ff925863d1338a48782ada07a1577706210cf68`, `base` `f620eba3f086308a7fcd298fd092ef45470a34d8`, `branch` `claude/superpowers-agent-license-travel-cc63d9`, `commits` 12, `held_out` False, `plan_branch` `'yes'`. Its entry reads `Spec: none`.
  - Existing fixtures get `plan_branch` `'yes'`.

- [x] **Step 3: Make B1 name its source.** `ADJUDICATOR`'s B1 line ends `both agree with {b1_source}.` `TREATMENT_B4` becomes `treatment_b4(source: str) -> str`, whose text says `must agree with {source} and the diff`. `b1_source` is:
  - `'the spec'` when the entry names a spec.
  - `'the plan, since the history entry reads Spec: none'` for `Spec: none`.
  - `'the commit messages and the diff, since the branch has no plan'` when `plan` is None.

  With `plan` None, `adjudicator_prompt` skips `history_entry`. The `<spec>` and `<plan>` blocks then read `(none: the branch adds no plan)`, `<history_entry>` reads `(none)`, and `adjudicator_diff` leaves out no plan or spec file. `writer_prompt` takes `plan_branch` from the fixture.

- [x] **Step 4: Run the selftest.** Expected: PASS. Build both fixtures with `kit.py fixture <name> /tmp/plan125-fx-<name>`. Expected: each prints its repo path.

- [x] **Step 5: Pre-register in the record, before any rep.** Add both fixtures to `## Fixtures`, with a line on why each was chosen. Add a `### Plan 125 amendment (2026-12-02)` paragraph to `## Rules`: B1's source per fixture, as in Step 3. The pass rule for item 3 is that every bar B1 to B5 holds in at least 2 of 3 scored treatment reps on `n296` and on `p112`, with no control arm. Add Review Focus 5 to `## Known limits` as an open limit. Commit:

  ```bash
  git add specs/baseline/red-baseline-branch-explainer/kit/kit.py specs/baseline/red-baseline-branch-explainer.md
  git commit -m "test(specs): explainer kit fixtures for a no-plan and a Spec: none branch (plan 125)"
  ```

### Task 6: Run and score the two writer paths (item 3)

**Files:**
- Create: `specs/baseline/red-baseline-branch-explainer/paths-p125/` (rep outputs, as in `treatment-r0/`)
- Modify: `specs/baseline/red-baseline-branch-explainer.md` (a new `## Writer paths (plan 125)` section before `## Verdict`, `## Spend`, `## Verdict`)

- [x] **Step 1: Run the writers, then the judges.** Use `kit/run_writer.sh treatment` and `kit/run_judges.sh` as round 0 ran them (the record's `## Run commands`), on `n296` and `p112`, 3 reps each, into `paths-p125/`. The VOID rules of `## Rules` apply, and VOID reps re-run under the next free rep number. Stop for the owner when this task's spend passes $20.

- [x] **Step 2: Score.** Run `uv run specs/baseline/red-baseline-branch-explainer/kit/kit.py score specs/baseline/red-baseline-branch-explainer/paths-p125`. Read every adjudication against its bar text, as `## Rules` requires. Expected: every bar holds in 2 of 3 or better on both fixtures.

  > Deviation: `kit.py score` accepts only arm-named folders, so `paths-p125` was scored through a temporary symlinked `heldout` folder. Source: Task 6 report; deferred.

- [x] **Step 3: Ask gate G3 when a bar fails.** Show the owner the failing bar and the adjudications. A change to the brief needs a new round on all four earlier fixtures (about $20) plus these two. On the owner's no, the item stays open with a `→ progress` note that names the failing bar.

  > Deviation: `p112` B4 held in 1 of 3 reps. On owner gate G3 the item stays open with a `→ progress` note and no brief change. The final review also found that the `n296` B1 and `p112` B2 inputs were weaker than the bars say, so the record states both limits. Source: Task 6 report and the final review.

- [x] **Step 4: Record and commit.** Write `## Writer paths (plan 125)`: a table of the bars per fixture, the contested readings, and the spend. Add a line to `## Spend` and a bullet to `## Verdict`. Run the grep from Global Constraints over `paths-p125/`, then:

  ```bash
  bash build/run_commit_lints.sh
  git add specs/baseline/red-baseline-branch-explainer/
  git commit -m "docs(specs): writer-path probe on n296 and p112 (plan 125)"
  ```

### Task 7: Close the items

**Files:**
- Modify: `specs/deferred_items.md` (the three selected items only)

- [x] **Step 1: Write the closure notes.** For each item whose Done-when holds, add a `→ done <YYYY-MM-DD> (plan 125): <what shows it>` line on its own line. Name the record section and the counts. For an item a gate left open, add a `→ progress <YYYY-MM-DD> (owner ruling): <option>` line instead. The Plan Completion Protocol ticks the boxes. Leave every other item, F3 and the notebook item included, untouched.
