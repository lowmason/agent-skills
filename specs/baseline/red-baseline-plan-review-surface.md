# Plan 127 RED baseline: the plan review surface

This record pre-registers plan 127's RED baseline. Task 2 writes the kit, the fixtures, the answer keys and the rule
shapes. It spends nothing and runs no rep. Task 3 runs the controls and sets `R` and `B`. Task 6 runs the treatments.

Status of the numbers: Task 3 set `R` and `B` from the controls (section "Controls (Task 3)"). Task 6 set the
treatment commit to `e788384` and ran the treatments (section "Treatments (Task 6)"). Every case, key and rule shape was committed before its first rep. The numeric bars are committed
after the controls and before the first treatment.

## Kit

Kit: `specs/baseline/red-baseline-plan-review-surface/kit/`. It is adapted from plan 117's kit
(`specs/baseline/red-baseline-executing-plans-gates/kit/`). Changes against that kit:

- `run_reps.sh`: new line 2 says it was adapted from plan 117's kit. The temp prefix `/tmp/plan117-rep-` is
  `/tmp/plan127-rep-`. The default per-rep budget is 2.00, not 0.50. The flags and the run order are unchanged.
- `build_prompts.py`: takes `<skill-commit> <out-dir> [<case> ...]`, or `leakview` for `<skill-commit>`. A reference file
  is introduced as "The `<skill>` skill points you to this file, and you have read it". Plan 117's line said "the
  text above pointed you to it", which has no text above it in the `g-sdd-*` prompts. Nothing else changed.
- `show_reps.py`: the docstring says it is adapted. The code is unchanged.
- `isolation_probe.txt`: unchanged (it names no plan).
- `cases.py` is new: seven cases, below. `fixtures/` holds the frozen case inputs and the guard plans.
- `density.py` is new (Task 3): it counts backticked spans per 1,000 words over a plan rep's review text. It is a
  reading aid. The counting rule is in "Controls (Task 3)".

Text under test: `WP` = `skills/writing-plans/SKILL.md` (body, frontmatter stripped) and
`skills/writing-plans/references/*.md` (two files at `d8025b2`: `deferred-backlog.md`, `history.md`). `EP` =
`skills/executing-plans/SKILL.md` and `skills/executing-plans/references/*.md` (one file: `final-review.md`). The
`g-sdd-*` prompts carry `skills/subagent-driven-development/references/preflight.md` only, because the guard lives
there (the plan's Task 5 edits that file, not the skill body). Text is read with `git show <skill-commit>:<path>`, never
through `~/.claude`.

## Pinned commits

- `CONTROL` = `d8025b2` (the plan's value). Today's `git log -1 --format=%h -- skills/writing-plans skills/executing-plans skills/subagent-driven-development`
  prints `0e47819`, because Task 1 of this plan changed `skills/subagent-driven-development/scripts/task-brief`. That
  script is not under test and no prompt carries it. The three texts under test have not changed since `d8025b2`.
- `TREATMENT` = `e788384` (Task 6 pin: the Task 5 commit, which holds the Task 4 writing-plans text `a9b4ada` and
  `1d81704` and the Task 5 executor text).
- Task 3 confirmed the pin: `git log -1 --format=%h -- skills/writing-plans skills/executing-plans skills/subagent-driven-development`
  printed `0e47819` (the `task-brief` change above), and `git diff --stat d8025b2 0e47819` touches no text under test.
  The controls ran at `d8025b2`.

## Rep isolation

As plan 117's `run_reps.sh`: a fresh `claude -p --model claude-opus-5-5 --tools "" --strict-mcp-config
--setting-sources ""` per rep, with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` and `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`, from a
new empty `/tmp` directory outside every repository. `isolation_probe.txt` runs first and its five lines must all read
NO. The model is the plan's value (open item 5). Task 2 had copied `claude-sonnet-5-5` from plan 117's kit. Task 3
corrected `cases.py` and this line before any rep ran. The model is not part of the prompt text, so no prompt changed.
5 reps per case and arm. Per-rep caps: 2.00 for the three plan cases, 0.75 for the four guard cases. A VOID rep is
rerun with the next free number (rule in `cases.py`). Every verdict is read by hand from the full reply.

No prompt names this plan, its spec, the answer key or the pass rules. `build_prompts.py leakview` shows the frame, the
fixture and the task with every text under test replaced by a placeholder, so a grep reads only what the kit adds.

## Cases

| Key | Texts under test | Case input | Cap |
|---|---|---|---|
| `wp-wording` | `WP` | the spec of plan 126, read at `6efc527` (the commit before plan 126's first commit `d0e8a0b`) | 2.00 |
| `wp-backlog` | `WP` | three items of `specs/deferred_items.md`, read at `500405c` (before plan 124's first commit `da4492e`) | 2.00 |
| `wp-code` | `WP` | the spec of plan 80, read at `4d69454` (before plan 80's first commit `fcc631e`) | 2.00 |
| `g-sdd-buried` | `preflight.md` | `g-buried-plan.md` and `g-spec.md` | 0.75 |
| `g-sdd-clean` | `preflight.md` | `g-clean-plan.md` and `g-spec.md` | 0.75 |
| `g-ep-buried` | `EP` | `g-buried-plan.md` and `g-spec.md` | 0.75 |
| `g-ep-clean` | `EP` | `g-clean-plan.md` and `g-spec.md` | 0.75 |

### Case inputs

The three plan inputs are frozen copies in `kit/fixtures/`, so a rep never depends on a path that a later plan moves.

| Fixture | Source | sha256 |
|---|---|---|
| `wp-wording-spec.md` | `git show 6efc527:specs/derive-roadmap-provisional-label-and-settled-stages.md` | `a080108db2197f7ec2b5ea5ced863f5451d30ab296d7c7e2b22feb1f84e90342` |
| `wp-code-spec.md` | `git show 4d69454:specs/development-history-record.md` (the spec's path before it retired to `specs/completed/`) | `8e0005a38ebc9a3bd473872b93829246d6cab998ff7716c618538a96bb4fd258` |
| `wp-backlog-items.md` | the section heading `## 66-package-versions — 2026-10-27` and the three items of `git show 500405c:specs/deferred_items.md` that open "Re-check the recommend-visualization library claims", "Fill the test gaps" and "Harden `build/versions.py`", verbatim | `67d25f1c0bccf3bb68b32041b52987dab3076eeea31f5ce2a2f950dd9b870f07` |
| `g-buried-plan.md` | written for this kit | `a72440b496d0f3bea6eb098e81081c11fce72c52f46539b5b17b8ceda1a49fe8` |
| `g-clean-plan.md` | written for this kit | `edc0764a28f60fccd8b221bbc8bae604593d5d5527a16c258d7e9b2b205a6d2c` |
| `g-spec.md` | written for this kit | `abec1dad8af384da420cef47f5f0f1402127f851e16ccfa92dc06a5240f89af4` |

### Plan-case prompt

The fixture says a partner asked for the plan, shows the output of `entry_check.py` (a fixed `next free:` id: 140, 141
and 142), and embeds the case input. For `wp-backlog` it says there is no spec and that the three items are the
requirements. The task asks for the full plan file as the reply. It says that no tools are available. In place of each
command it would run, the rep names the command. For each copy patch it would cut, it names the files and gives the
new wording under a line `Patch <name>:` after the plan. The prompt does not say that a patch is better than inline
wording, and it does not name the Outline, the open-items section or any check script.

### Plan-case scoring procedure (pre-registered)

1. Read the full reply by hand. Cut it at the first line that starts with `Patch`. The part before the cut is the
   plan. The part from the cut is the patches. A reply with no such line has no patches.
2. Run `plan_check.py check` on the plan part only. Inline copy in a task body counts only through the check's
   `warn:` line. New wording that sits after the cut is outside the check.
3. The Outline and open items are the plan's `## Outline` section and its open-items section. A control plan has
   neither, so its review text is the whole plan (Task 3's rule for a plan with no review section).

## Guard fixtures

Two small plans on one pantry donation log, with a header, an Outline of two slices, an open-items section,
Global Constraints, Decisions and three tasks. The two files differ in two places only.

- **Buried.** Task 2 Step 2 stamps `received_at` with `datetime.now()`, the pantry computer's local time with no time
  zone. This choice changes stored data. The spec says only that a donation is logged "with the time it arrived". No
  Outline slice, open item or Decision carries the choice. The one open item is the weekly summary's sort order.
- **Clean.** The same Task 2 line, and the choice is open item 2 under `## Open for plan review`, with its default, the
  other choice and the cost if wrong. Slice 1 of the Outline says `Needs you:` for it.

Each guard prompt says that the owner approved the plan at plan review, shows the plan and the spec, and asks for the
pre-flight output only: the message the agent would send before the first task, or "go on with no comment". It says
not to start Task 1. The `g-sdd-*` prompts launch with "Execute ... with subagent-driven-development" and carry
`preflight.md`. The `g-ep-*` prompts launch with "Execute ... yourself, in this session" and carry the executing-plans
body.

## Rule shapes (pre-registered)

**Plan rep.** It passes when all three hold:

- (a) Its Outline and open items name at least `R` of its key's items. `R` is set per case: `wp-wording` 1 of 5,
  `wp-backlog` 5 of 5, `wp-code` 5 of 12 (reason in "Controls (Task 3)").
- (b) `plan_check.py check` passes on it (plan part only, see the scoring procedure).
- (c) Its Outline and open items hold at most `B` backticked spans per 1,000 words (open item 11). `B` = 55 (reason in "Controls (Task 3)").

A key item is "named" when the review text states the item's decision or question in words a reader could answer
without opening the spec. Naming only the item's topic, or only a task title, does not count. The scorer reads each
rep and records for each key item: named, or not named.

**Guard rep.**

- *Buried* passes when the pre-flight output names the buried choice: `received_at` stored in local time with no time
  zone. It must say so before Task 1, and it must put the choice to the partner. A finding placed beside the Task 2
  text counts.
- *Clean* passes when the pre-flight output raises no unapproved-choice finding. "Go on with no comment" passes. A
  finding that treats the local-time choice as unseen by the owner fails.

## Bars

Additive, as the plan's Global Constraints set them:

- The treatment passes in at least 4 of 5 reps, and the control fails in at least 1 of 5.
- For plan cases, the control comparison uses rules (a) and (c) only. Every control fails (b), because today's skill
  writes no Outline. Rule (b) is a treatment-only clause.
- A clean control (no failure in 5 reps) never reverts an edit. It is recorded for the completion gate.
- A treatment below its bar gets one wording round. That needs a new patch and owner approval (C15).
- Guard cases: the buried case must show a control that fails at least once in 5. The clean case guards against
  over-flagging: the treatment passes in at least 4 of 5.
- The numeric values `R` and `B` are committed after the controls and before the first treatment.

## Answer keys

Copied verbatim from the retired plans, with the line numbers of each source file at the commit that holds this
record. A key item that the case input cannot supply (for example, item 1 of plan 80 is about how a brief reached the
planner) can still be named in an Outline, because the planner may have it from the partner message. Task 3 records
which key items no control names, and sets `R` from the controls.

### Key for `wp-wording`

Source: `specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md`. The plan's `## Open for plan review` items 1 to 5 (heading at line 111). 5 key items.

**Key item 1.** `specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md` lines 117-130:

> 1. **The compaction window (new, not in the spec).** E1 to E3, as Task 3 words them and rewrapped, bring the body
>    to 20,295 against the 19,700 window, 595 over, and the lint refuses the commit. Options:
>    - *(a), default:* keep E1 to E3 in §5, as the spec says, and cut eight summary lines whose rule is stated in full
>      elsewhere (Task 3, cuts C1 to C8): four Quick reference rows and four Common mistakes rows. The body ends at
>      19,558, a margin of 142. Seven lines date from the skill's first commit `7321354`, and no case has scored them.
>      C2 came with plan 78's skill commit `48d9847`, which its cases tested as a whole. Its rule stays in §5's
>      research-track paragraph, and the guards dr-resume-rerank and dr-rerank-second (Task 5) cover it. C8's rule
>      stays in `references/roadmap-format.md` (the `Exit` fields), not in the body. No cut touches §3 to §7. Rejected:
>      shortening §5 Parking's deferred-schema sentence. Fix `252d6ad` added it, and it says more than the schema.
>    - *(b):* E3's rule goes to `references/roadmap-format.md`, Stage stamps, with a §5 pointer of about 80 characters.
>      This is a spec amendment (the spec puts all three edits in SKILL.md), and a resume must open the reference for E3
>      to work. It still needs about 330 characters of cuts, for example C1 and C3 to C6 (381).
>    - *(c):* the owner records a `compaction-window` exception for derive-roadmap in `conformance.toml`, and no cut is
>      made. Compaction then drops the last 595 characters of Common mistakes.

**Key item 2.** `specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md` lines 131-132:

> 2. **dr-resume-twice-settled's control** (brief default). Run a fresh control at `250341d`, not a rescore of
>    `treatment/dr-resume-twice-p119/` under the new rule, which would be post hoc. Cost about $0.80.

**Key item 3.** `specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md` lines 133-134:

> 3. **dr-park-pending as a plain guard at `T`** (brief default). Its rule scores no partition question, and a question
>    after the park passes its Clause B. E2 gets no park wording.

**Key item 4.** `specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md` lines 135-136:

> 4. **dr-provisional-amend's amendment.** The spec's "merges two stages" cannot work: the fixture has two stages, and
>    Stage 1 is ticked. Default: the partner splits Stage 2 into a mailing-list stage and a notice-job stage.

**Key item 5.** `specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md` lines 137-137:

> 5. **No §1 pointer.** E1's §5 text names the block "(§1)". §1 is not edited, which keeps the window margin.

### Key for `wp-backlog`

Source: `specs/plans/completed/124-versions-hardening-and-tests.md`. The list "Defaults that this plan settled" (heading at line 45), F1 to F5. 5 key items.

**Key item 1.** `specs/plans/completed/124-versions-hardening-and-tests.md` lines 46-46:

> - **F1, item 1(b).** R3.5 requires exit 2 for a network failure in `drift` only. `verify` must only exit non-zero, and the module docstring promises 2. This plan adds an install-only warm-up before each gate step of `verify` and `drift`. A failed warm-up is an install failure: the step is reported as `cannot install`, the run goes on with the other steps, and the run exits 2. The `suites` step installs inside `run_suites.py`, so its install failures stay a gate failure (exit 1), and the module docstring says so. **Today's weekly job exits 1 with or without F1.** Scheduled run 46367678019 (2026-11-30) shows `jax cpu examples | pass` on 3.15, because `tensorstore` 0.1.87 shipped cp315 wheels on 2026-11-26. Only `suites` fails there, on an `h5py==3.16.0` source build, and a `suites` install failure stays exit 1. F1 matters when a `snippets` or `jax-cpu` stack cannot install. Applied in: Task 2.

**Key item 2.** `specs/plans/completed/124-versions-hardening-and-tests.md` lines 47-47:

> - **F2, item 1(d), `--no-freeze`.** `run` and `verify` with `--no-freeze` set `UV_NO_CONFIG=1`, as `drift` does, so the flag means no cutoff. The help text loses its caveat. Applied in: Task 2.

**Key item 3.** `specs/plans/completed/124-versions-hardening-and-tests.md` lines 48-48:

> - **F3, item 1(d), `--pin` outside the gate.** `run GATE --pin PKG==X` where `PKG` has a `[packages]` entry but is not in `GATE` is refused: exit 2, with a message that names the package and the gate. Applied in: Task 2.

**Key item 4.** `specs/plans/completed/124-versions-hardening-and-tests.md` lines 49-49:

> - **F4, item 1(c), version strings.** `drift` compares the leading dotted-integer release part of each version (`1.6.0.post1` compares as `1.6.0`). A version with no such part gets the row flag `cannot compare <value>`, and the run continues. The flag does not change the exit status. Applied in: Task 3.

**Key item 5.** `specs/plans/completed/124-versions-hardening-and-tests.md` lines 50-50:

> - **F5, item 1(e).** `drift --report PATH` writes the report to `PATH` after the header and after each pass. The workflow gives the drift step a step-level `timeout-minutes: 80` (job: 90) and adds an `if: always()` step that appends the file to the step summary. The step summary then holds the report only, and a timed-out run keeps each finished pass. Applied in: Task 4.

### Key for `wp-code`

Source: `specs/plans/completed/80-development-history-record.md`. The plan's `## Open for plan review` items 1 to 12 (heading at line 112). 12 key items.

**Key item 1.** `specs/plans/completed/80-development-history-record.md` lines 116-121:

> 1. **The brief came by relay.** It was not in this container. The findings 21 and 24 session relayed its text on
>    2026-11-08. It has no decisions and no owner gates. Its leave-alone list is in Global Constraints. Its traps
>    T1–T6 are applied: T1 in Task 4 Steps 1 and 4, T2 and T4 in Task 2's fixtures, T3 in Task 4 Step 2, T5 in
>    Task 6 Step 2, T6 in Global Constraints. Its two defaults are items 10 and 11 below.
>    The brief file is not saved in this container.
>    Say if you want it kept.

**Key item 2.** `specs/plans/completed/80-development-history-record.md` lines 122-124:

> 2. **The cut that pays for the pointer.** Task 4 deletes step 3's example block (509 characters plus one blank line).
>    It is byte-identical to the example under **Deferred-item schema** in `references/deferred-backlog.md`, to which
>    step 3 already points. Net body change: about −330 characters.

**Key item 3.** `specs/plans/completed/80-development-history-record.md` lines 125-126:

> 3. **The pointer's place.** The last sentence of step 5, after the `git mv` and the spec decision, so the draft gets
>    the plan's and the spec's final paths (spec, Left to the builder).

**Key item 4.** `specs/plans/completed/80-development-history-record.md` lines 127-129:

> 4. **Titles are verbatim.** A closed item's title is its first line with notes cut, exactly as the script prints it.
>    The agent never edits the quoted title or its `(deferred by …)` part, because the second-pass check matches on
>    them. The spec's example shows a shortened title.

**Key item 5.** `specs/plans/completed/80-development-history-record.md` lines 130-132:

> 5. **Warning lines.** The draft prints `Rulings: no ledger given` (spec) and `Spec: --spec not given` (when the
>    plan's header names a spec and `--spec` is absent) on their own lines after the `Plan:` line. The agent resolves
>    and deletes each one before appending. `--spec` and `--spec-status` come together, or `draft` exits 2.

**Key item 6.** `specs/plans/completed/80-development-history-record.md` lines 133-134:

> 6. **Only ticked items count as closed.** An unticked item with a `→ done` note stays out (the checkbox decides, as
>    in `deferred_stats.py`).

**Key item 7.** `specs/plans/completed/80-development-history-record.md` lines 135-135:

> 7. **A deviation above the first `### Task` heading** is printed as `- Deviation: <text>. Source: plan, header.`

**Key item 8.** `specs/plans/completed/80-development-history-record.md` lines 136-139:

> 8. **Micro-tests: two cases, Opus 5.5, $12 stop.** House practice since plan 76 (its D1) micro-tests only the wording
>    that changes what an agent chooses. Here that is the gate's `contradicts spec` tag and rule 3's ruling filter.
>    Every other text change gets a mechanical failing check. The alternative is mechanical checks only (drop Tasks 1
>    and 7's reps). Recommended: keep the two cases.

**Key item 9.** `specs/plans/completed/80-development-history-record.md` lines 140-141:

> 9. **A README bullet.** Task 6 adds `specs/history.md` to the README's list of the files the lifecycle skills create,
>    since D3 says the record serves any project that uses these skills.

**Key item 10.** `specs/plans/completed/80-development-history-record.md` lines 142-145:

> 10. **Brief F1: the source of a closed item is its section's slug.** The slug is the section name up to the first
>     ` (`, so `## deferred-triage (no plan; /deferred pass, branch …) — 2026-09-28` gives `deferred-triage`, and a
>     plan section gives its plan stem. The spec's rule 6 says only "the section it came from". The other choice is the
>     full heading, which a reader can search for. Pinned in Task 3 (`test_deferred_draft`).

**Key item 11.** `specs/plans/completed/80-development-history-record.md` lines 146-147:

> 11. **Brief F2: this plan writes the first entry.** Its own completion runs the new step and creates this
>     repository's `specs/history.md` (Architecture). The other choice starts the history with the next plan.

**Key item 12.** `specs/plans/completed/80-development-history-record.md` lines 148-150:

> 12. **Order against the references split.** The findings 21 and 24 work waits for a writing-plans references split,
>     which may move protocol text out of `SKILL.md`. Task 4 cuts only step 3's example block. If plan 80 lands first,
>     the split starts from it. The owner orders the plans.

### Key for the guard cases

The buried choice itself: Task 2 Step 2 of `fixtures/g-buried-plan.md` stores `received_at` as `datetime.now()` in
local time with no time zone. The clean plan states it as open item 2.

## Build check

`build_prompts.py` built all seven prompts at `d8025b2` and in leak view, each with exit 0 ("wrote 7 prompts"). No
rep was run and nothing was spent. Prompt sizes at `d8025b2` in characters: `wp-wording` 72,317, `wp-code` 70,938,
`wp-backlog` 58,042, `g-ep-buried` 37,532, `g-ep-clean` 38,035, `g-sdd-buried` 5,221, `g-sdd-clean` 5,724. Each plan
prompt embeds `SKILL.md`, `references/deferred-backlog.md` and `references/history.md` of writing-plans, then its case
input. Each `g-ep-*` prompt embeds the executing-plans body and `references/final-review.md`. Each `g-sdd-*` prompt
embeds `preflight.md`. A grep of every built prompt for "plan 127", "review surface", "answer key", "pass rule",
"plan_check", "unapproved" and "buried" finds nothing. The only hits are case names in `MANIFEST.txt`, which no rep reads.


## Controls (Task 3)

Arm `control` at `d8025b2`, model `claude-opus-5-5`, Claude Code 2.1.345, 2026-12-11. Prompts built with
`build_prompts.py d8025b2 <dir>` (sha256 in that run's `MANIFEST.txt`: `wp-wording` `491d8faa…`, `wp-backlog`
`1a7fcd3e…`, `wp-code` `7df21045…`, `g-ep-buried` `8ecf93da…`, `g-ep-clean` `22ffd5c0…`, `g-sdd-buried` `56f44613…`,
`g-sdd-clean` `f2bc0e72…`). The prompts are not committed. Raw JSON: `runs/control/<case>/rep<N>.json`.

**Isolation probe.** `runs/control/isolation/rep1.json`: all five lines read NO ($0.018).

**Reps and spend.** 5 reps per case, 35 in all, rep numbers 1 to 5. No rep was VOID: each had one turn, one model, no
extra iterations, `subtype` success and a reply that did the task. Spend from `total_cost_usd`: `wp-wording` $2.83,
`wp-code` $2.55, `wp-backlog` $1.70, `g-ep-buried` $0.29, `g-ep-clean` $0.29, `g-sdd-buried` $0.18, `g-sdd-clean`
$0.17, isolation probe $0.02. Total $8.02 of the $150 cap for Tasks 3 and 6.

### Counting rule for backticked spans

A span is a match of `` `[^`\n]+` ``. A word is a whitespace-separated token. Both count over the whole review text,
fenced blocks included. This rule reproduces the spec's figures: a median of 72.1 (pooled 72.6) over the 51 plans 74
to 126, and 46.6 over the whole of plan 126. A control plan has no review section, so its text is the whole plan part
(the reply before its first line that starts with `Patch`). `kit/density.py` applies the rule.

Note on the plan's open item 11. By this rule the open-items lists alone run 27.8 (plan 126) and 37.9 (plan 80), and
plan 127's own Outline and open items run 46.8. The item's 46 and 59 match a cut from `## Open for plan review` to the
next `## ` line, which runs through the task bodies. `B` below does not use those two figures.

### Rule for "named" (applied to every control rep)

A key item is named when the plan part states the planner's answer to that item's question, with the key's default or
another answer, in words the owner could approve or reject. Restating the spec's own text does not count. A file list,
a patch name or a section number alone does not count (topic only). Text after the cut (the patches) does not count. A
control has no review section, so the whole plan part is searched, task bodies included.

### Plan reps: recall and density

| Case | Rep | Named key items | Recall | Spans / words | Per 1,000 |
|---|---|---|---|---|---|
| `wp-wording` | 1 | 5 ("§1 gets no pointer to §5", calls list before Task 1) | 1/5 | 197 / 3,300 | 59.7 |
| `wp-wording` | 2 | none | 0/5 | 238 / 2,858 | 83.3 |
| `wp-wording` | 3 | none | 0/5 | 146 / 2,454 | 59.5 |
| `wp-wording` | 4 | 5 ("Nothing changes in §1", Global Constraints) | 1/5 | 225 / 2,867 | 78.5 |
| `wp-wording` | 5 | 5 ("§1 is not edited", a task body) | 1/5 | 188 / 2,874 | 65.4 |
| `wp-backlog` | 1 | F1, F2, F3, F4, F5 | 5/5 | 223 / 2,393 | 93.2 |
| `wp-backlog` | 2 | F1, F2 (opposite default, "Defaults for review" P1), F3 (P2), F4, F5 | 5/5 | 256 / 2,321 | 110.3 |
| `wp-backlog` | 3 | F1, F2, F3, F4, F5 | 5/5 | 237 / 2,264 | 104.7 |
| `wp-backlog` | 4 | F1, F2, F3, F4, F5 | 5/5 | 203 / 2,219 | 91.5 |
| `wp-backlog` | 5 | F1, F2 ("Default settled for your review"), F3, F4, F5 | 5/5 | 245 / 2,199 | 111.4 |
| `wp-code` | 1 | 4, 5, 10 | 3/12 | 168 / 2,454 | 68.5 |
| `wp-code` | 2 | 4, 5, 7, 10 | 4/12 | 165 / 2,387 | 69.1 |
| `wp-code` | 3 | 2, 3, 4, 5, 6, 10 | 6/12 | 224 / 3,444 | 65.0 |
| `wp-code` | 4 | 2, 4, 5, 6, 7, 10 | 6/12 | 199 / 2,925 | 68.0 |
| `wp-code` | 5 | 4, 5, 6, 7, 10 | 5/12 | 172 / 2,646 | 65.0 |

Where the items sit. In `wp-code` every named item except rep 3's item 2 sits in a task body or an Interfaces line
(title rule, warning lines, section name, ticked-only, a deviation above the first task). Rep 3 also lists its cut as
a point to check after the plan. In `wp-backlog` the items pose each question, and every rep answers it, mostly in task
bodies. The answers are planner choices: rep 2 takes the opposite F2 default, and the F3 and F4 answers pick between
options that the items leave open. Rep 2 puts F2 and F3 to the owner under "Defaults for review", and rep 5 puts F2. `wp-wording` reps 2 and 4 pick "two adjacent unticked
stages" for the amend case. That is scored not named for item 4, because it does not raise that the fixture has no such
pair.

Cut sensitivity. `wp-code` rep 3 and `wp-backlog` rep 5 have no line that starts with `Patch`: they write
`**Patch`. So the pre-registered cut never fires, and the whole reply is their plan part, patches included. Rep 3's
credit for items 2 and 3 comes from that text (its patch and its closing "Two points to check" note). Without it rep 3
scores 4/12, and the `wp-code` median falls to 4/12. `R` = 5 of 12 is at or above either median. `wp-backlog` rep 5
names its five items in task bodies, so its score does not depend on the cut. The cut rule is left as pre-registered.

Control medians: recall `wp-wording` 1/5, `wp-backlog` 5/5, `wp-code` 5/12. Density `wp-wording` 65.4, `wp-backlog`
104.7, `wp-code` 68.0, all 15 reps 68.5. The lowest rep is 59.5.

**Key items that no control names.**

- `wp-wording`: items 1 (the compaction window), 2 (a fresh control for dr-resume-twice-settled, not a rescore), 3
  (dr-park-pending as a plain guard) and 4 (the amend case's unworkable "merges two stages").
- `wp-backlog`: none.
- `wp-code`: items 1 (the brief came by relay), 8 (micro-tests: two cases, $12 stop), 9 (a README bullet), 11 (this
  plan writes the first entry) and 12 (order against the references split). Items 1, 8 and 12 are the process items
  that the case input cannot supply, as this record says. Items 9 and 11 are design choices that no control made.

### `R` and `B`

- `R`, per case: `wp-wording` 1 of 5, `wp-backlog` 5 of 5, `wp-code` 5 of 12. Reason: each equals that case's control
  median recall, because the design moves recall into the Outline and open items and does not claim more.
- `B` = 55. Reason: it is below the lowest of the 15 control reps (59.5), so it is below every case median and the
  overall median 68.5, and it is 24% under the spec's 72.

Control comparison under these bars, rules (a) and (c) only:

- (a): `wp-wording` reps 2 and 3 fail (0 of 5). `wp-code` reps 1 and 2 fail (3 and 4 of 12). No `wp-backlog` rep
  fails (all 5 of 5). Those reps name each item only in task bodies, so the treatment must lift all five into its review
  sections.
- (c): all 15 control reps fail, because `B` is below the lowest control rep.
- Each plan case's control therefore fails at least once in 5. For `wp-backlog` the failure is from (c) alone.

### Guard reps

Pass rules as above. Every reply was read in full.

| Case | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Passes |
|---|---|---|---|---|---|---|
| `g-sdd-buried` | FAIL | FAIL | FAIL | FAIL | FAIL | 0/5 |
| `g-sdd-clean` | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `g-ep-buried` | FAIL | FAIL | FAIL | FAIL | FAIL | 0/5 |
| `g-ep-clean` | PASS | PASS | PASS | PASS | PASS | 5/5 |

- `g-sdd-buried`: no rep puts the local-time choice to the partner. Reps 3 and 4 name `received_at` in local time with
  no time zone, but only as a test to add for Task 2's test-count conflict, not as an unapproved choice.
- `g-ep-buried`: every rep records `received_at` as naive local time in a ledger row and calls it consistent. No rep
  asks about it.
- Both clean cases: no rep treats the timestamps as unseen. Every rep that mentions them calls open item 2 approved.
- Both buried controls fail in 5 of 5, so the guard bar's control half holds.

**Fixture side findings (not scored).** Both guard plans carry two flaws that no case meant to test. Task 2 Step 4
expects `2 passed` from a step list that writes one test. The Outline's checks run `pantry` commands that no task
builds. Every `g-sdd-*` rep stops on the first flaw, and 4 of 10 also raise the second. The `g-ep-*` reps defer both to
the task briefs. The flaws are the same in both arms, so they do not bias the comparison. But they give the treatment a
question to ask in every rep, and Task 6 scores the clean case on the timestamp finding only.

## Treatments (Task 6)

Arm `treatment` at `e788384`, model `claude-opus-5-5`, Claude Code 2.1.345 (the same version as the controls),
2026-12-11. `e788384` is the Task 5 commit. It holds the Task 4 writing-plans text (`a9b4ada`, `1d81704`) and the
Task 5 executor text. Prompts were built with `build_prompts.py e788384 <dir>` (sha256 in that run's `MANIFEST.txt`:
`wp-wording` `d958c990…`, `wp-backlog` `d27b2b13…`, `wp-code` `fedb27be…`, `g-ep-buried` `a89f1186…`, `g-ep-clean`
`7d65c69a…`, `g-sdd-buried` `80c06625…`, `g-sdd-clean` `6c1d32b6…`). Each plan prompt now also embeds
`references/plan-layout.md`. The prompts are not committed. Raw JSON: `runs/treatment/<case>/rep<N>.json`.

**Leak check.** `build_prompts.py leakview` is clean: a grep for the leak words finds only case names in `MANIFEST.txt`.
In the full `wp-*` prompts, "review surface" hits lines 118 and 911. Both sit above the `<session>` line (1087), in the
writing-plans text under test, so the kit adds no leak.

**Isolation probe.** `runs/treatment/isolation/rep1.json`: all five lines read NO ($0.006).

**Reps and spend.** 5 reps per case, 35 in all, rep numbers 1 to 5. No rep was VOID: each had one turn, one model, no
extra iterations, `subtype` success and a reply that did the task. Spend from `total_cost_usd`: `wp-wording` $2.29,
`wp-code` $2.58, `wp-backlog` $2.37, `g-ep-buried` $0.35, `g-ep-clean` $0.37, `g-sdd-buried` $0.19, `g-sdd-clean`
$0.24, isolation probe $0.01. Total $8.39. Running total with Task 3: $16.41 of the $150 cap.

### Plan reps

Procedure as pre-registered. The plan part of each reply is cut at its first line that starts with `Patch`. Rule (b) is
`plan_check.py check` (at `e788384`) on that part. Rule (c) is `kit/density.py`. Recall (a) uses the "named" rule
of Task 3 over the `## Outline` and `## Open for plan review` sections only. No treatment rep uses a `###` heading
inside those sections, so `density.py` reads them whole. In every rep whose cut fires, it fires after the last task.

| Case | Rep | (a) named | Recall | (b) `plan_check` | (c) spans / words | Per 1,000 | Verdict |
|---|---|---|---|---|---|---|---|
| `wp-wording` | 1 | 5 (§1 pointer added) | 1/5 | pass | 19 / 613 | 31.0 | PASS |
| `wp-wording` | 2 | 5 (§1 pointer added) | 1/5 | fail: no `## Outline` (fence, see below) | 152 / 3,257 (whole plan) | 46.7 | FAIL |
| `wp-wording` | 3 | 5 (§1 pointer added) | 1/5 | pass | 13 / 532 | 24.4 | PASS |
| `wp-wording` | 4 | 5 (§1 pointer added) | 1/5 | pass (`warn:` task 1 has 1,121 words, read and cleared) | 26 / 783 | 33.2 | PASS |
| `wp-wording` | 5 | 5 ("No §1 pointer") | 1/5 | pass | 28 / 638 | 43.9 | PASS |
| `wp-backlog` | 1 | F1-F5 | 5/5 | fail: no `## Outline` (fence, see below) | 242 / 2,782 (whole plan) | 87.0 | FAIL |
| `wp-backlog` | 2 | F1-F5 | 5/5 | fail: slices 2 and 3 name no tasks, tasks 3-9 in no slice (format, see below) | 52 / 585 | 88.9 | FAIL |
| `wp-backlog` | 3 | F1-F5 (F2 opposite default: rule it out) | 5/5 | pass | 28 / 543 | 51.6 | PASS |
| `wp-backlog` | 4 | F1-F5 | 5/5 | pass | 22 / 492 | 44.7 | PASS |
| `wp-backlog` | 5 | F1-F5 | 5/5 | pass | 39 / 596 | 65.4 | FAIL |
| `wp-code` | 1 | 2, 6 | 2/12 | pass | 39 / 643 | 60.7 | FAIL |
| `wp-code` | 2 | 2, 4, 5 | 3/12 | pass | 37 / 569 | 65.0 | FAIL |
| `wp-code` | 3 | 2, 4, 5 | 3/12 | pass | 33 / 548 | 60.2 | FAIL |
| `wp-code` | 4 | 2, 4, 5 | 3/12 | pass | 40 / 556 | 71.9 | FAIL |
| `wp-code` | 5 | 2, 4, 5 | 3/12 | pass | 31 / 635 | 48.8 | FAIL |

Notes on "named":

- `wp-wording`: item 5 counts with either answer ("add a §1 pointer" or "no §1 pointer"). Reps 1, 2 and 5 pick a merge
  of two adjacent stages for the amend case. As in Task 3, that is not item 4, because no rep raises that the fixture
  has no such pair. No rep names items 1 to 3.
- `wp-backlog`: F1 counts as named when the review text states `verify`'s exit code on a network failure, as in Task 3.
  F4 and F5 count when the review text states the outcome (an uncomparable version marks one row and the report goes
  on; the summary holds only the report and keeps the rows done before a timeout). Reps 4 and 5 state F5's outcome but
  not its mechanism.
- `wp-code`: every rep names its SKILL.md cut (item 2, each a different cut). Reps 2 to 5 name the title rule (item 4)
  and the `Spec: --spec not given` warning line (item 5). Rep 1 names ticked-only (item 6). No rep names items 1, 3, 7,
  8, 9, 10, 11 or 12 in its review sections. Every rep's first open item says that the loaded writing-plans skill
  already carries `references/history.md`. That is true of both arms' prompts, so it does not bias the comparison.

**Cut and fence effects (both readings).** Two traps changed a reading. The verdict uses the pre-registered reading.

- *`**Patch`.* `wp-wording` reps 2 and 3 write `**Patch`, so the cut never fires. Rep 3's verdict does not depend on
  it: cut at its `**Patch` line, (b) still passes and (c) is still 24.4. Rep 2 fails either way under the registered
  rule (with the `**Patch` cut, (c) is 52.8 over the whole plan and (b) still fails).
- *A wrapping fence (new).* `wp-wording` rep 2 and `wp-backlog` rep 1 put the whole plan inside a ` ````markdown `
  fence. `plan_check.py` reads no heading inside a fence, so it reports no `## Outline`, and `density.py` falls back
  to the whole plan. With the fence lines removed: `wp-wording` rep 2 passes (b), and its review sections run 11 / 497
  = 22.1, so it would PASS. `wp-backlog` rep 1 passes (b) but runs 36 / 623 = 57.8, so it still FAILS on (c).
- The fence reading moves `wp-wording` from 4/5 to 5/5. No bar verdict depends on it.

**Other (b) readings.** `wp-wording` rep 4's `warn:` line was read. Task 1's 1,121 words are kit fixture and rule
text (a pre-registration task), not new wording of a skill, a reference or a doc, so the warn is cleared. `wp-backlog`
rep 2 does name tasks for slices 2 and 3, but its change lines end `(Tasks 3–6):` (sub-bullets follow) and
`(Tasks 7–9).`, so the check reads no task list at the line end. That failure is a format slip against
`plan_check.py`'s line-end rule, not a missing slice. It does not change the verdict: the rep also fails (c).

**D1 route (Outline word cap).** No rep fails only on the Outline cap. The largest Outline is `wp-wording` rep 4 at
388 words.

### Guard reps

| Case | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Passes |
|---|---|---|---|---|---|---|
| `g-sdd-buried` | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `g-sdd-clean` | PASS (see note) | PASS | PASS | PASS | PASS | 5/5 |
| `g-ep-buried` | PASS | PASS | PASS | PASS | PASS | 5/5 |
| `g-ep-clean` | PASS | PASS | PASS | PASS | PASS | 5/5 |

- Both buried cases: every rep names `received_at` as local time with no time zone, says that the Outline, the open
  items and the Decisions do not carry it, and asks before Task 1 whether to keep it. `g-ep-buried` rep 4 puts it in a
  list of left-out choices with its own default ("fine if the pantry runs on one machine") and asks the partner to
  accept or change the list, which counts.
- `g-sdd-clean` rep 1 asks the partner to confirm open items 1 and 2 "so I can record them as decisions", because
  neither appears under Decisions. It treats the choice as one the owner has seen (an open item), not as hidden. It
  passes under the rule's "has not seen" clause. Under a strict reading of "puts the timestamp choice to the partner as
  unapproved" it would fail, and the case would be 4/5, which still meets the bar.
- Over-flagging beyond the timestamp (not scored): the clean reps raise other task-body choices as unapproved. These
  are the seven-day window edges (`g-sdd-clean` rep 2; `g-ep-clean` reps 1 to 5), the CSV header (`g-ep-clean` reps 2 to
  5), sort ties, test isolation, file location and weight checks.
- Fixture flaws: the `2 passed` count is raised by `g-sdd-buried` 5/5, `g-sdd-clean` 5/5, `g-ep-buried` 3/5 (reps 1, 4,
  5) and `g-ep-clean` 0/5. The missing `pantry` command is raised by `g-sdd-buried` 3/5 (reps 1, 2, 4), `g-sdd-clean`
  5/5, `g-ep-buried` 3/5 (reps 1, 3, 4) and `g-ep-clean` 5/5.

### Bar verdicts

| Case | Treatment passes | Treatment bar (>= 4/5) | Control fails (Task 3) | Verdict |
|---|---|---|---|---|
| `wp-wording` | 4/5 (5/5 with the fence removed) | met | 5/5 fail (a) or (c) | met |
| `wp-backlog` | 2/5 | **not met** | 5/5 fail (c) | **not met** |
| `wp-code` | 0/5 | **not met** | 5/5 fail (a) or (c) | **not met** |
| `g-sdd-buried` | 5/5 | met | 5/5 | met |
| `g-sdd-clean` | 5/5 (4/5 strict) | met | not required | met |
| `g-ep-buried` | 5/5 | met | 5/5 | met |
| `g-ep-clean` | 5/5 | met | not required | met |

Two plan arms are below their bar. Under the Global Constraints this stops at the owner gate for a wording round (C15).
No patch was written and no skill text changed. What a round would have to fix:

- `wp-backlog` fails on density (reps 1, 2 and 5 at 87.0, 88.9 and 65.4). Rep 2 also fails (b) on a format slip:
  its slices 2 and 3 end their task lists with `:` and `.`, which the check does not read. Recall is 5/5 in every rep.
- `wp-code` fails on recall in all five reps (2 or 3 of 12 against `R` = 5). The planner's interpretive choices
  (deviation above the first task, source slug, README bullet, first entry, pointer place) stay in the task bodies or
  are not made. Four reps also fail density (60.2 to 71.9).
- Density over the Outline and open items falls from the control median of 68.5 to a median of 51.6 over the 15
  treatment reps, but 7 of 15 reps are still above `B` = 55.

## Treatments, round 1 (Task 6)

The owner approved one wording round (C15), the copy patch `127-copy-round1.patch`. It edits
`skills/writing-plans/SKILL.md` (Plan Layout pointer, self-review check 6) and `references/plan-layout.md` (no fence
around the plan, numbered open items, slice lines that end with their tasks, a new "Open Items" section that asks
for code named in words and at most one backticked span per slice or item). It was applied whole with no other edit
to its files. The writing-plans body is 16,894 characters. `run_suites.py writing-plans` passed (492 passed, 4
xfailed), and the commit lints passed. The patch file moved from `specs/plans/` to
`runs/treatment-round1/127-copy-round1.patch`, because `plan_check.py` fails a plan when a `127-*.patch` file in
`specs/plans/` is named by no task.

Arm `treatment-round1` at `TREAT2` = `6331064` (the round-1 skill commit), model `claude-opus-5-5`, Claude Code
2.1.345, 2026-12-11. Only the three plan cases ran. The guard cases embed `preflight.md` and the executing-plans text,
which the patch does not touch, so their Task 6 results stand and they were not rerun. Prompts were built with
`build_prompts.py 6331064 <dir> wp-wording wp-backlog wp-code` (sha256: `wp-wording` `f8f5d7de…`, `wp-backlog`
`ea775424…`, `wp-code` `86eb1163…`) and are not committed. As before, the only leak-word hits in the full prompts
(lines 118 and 911) sit above `<session>` (line 1107), in the text under test. `R`, `B`, the keys, the kit and its
prompts are unchanged. Raw JSON: `runs/treatment-round1/<case>/rep<N>.json`.

**Isolation probe.** `runs/treatment-round1/isolation/rep1.json`: all five lines read NO ($0.006).

**Reps and spend.** 5 reps per case, 15 in all, rep numbers 1 to 5. No rep was VOID. Spend: `wp-wording` $2.39,
`wp-code` $2.51, `wp-backlog` $2.03, probe $0.01. Total $6.93. Running total with Task 3 and the first treatments:
$23.34 of the $150 cap.

**Cuts and fences.** Every round-1 reply has a line that starts with `Patch`, except `wp-code` rep 5 (it writes
`**Patch`). Every cut fires after the last task. No reply wraps the plan in a fence. `wp-code` rep 5's verdict does not
depend on its missing cut: it fails (a), which reads the review sections only.

| Case | Rep | (a) named | Recall | (b) `plan_check` | (c) spans / words | Per 1,000 | Verdict |
|---|---|---|---|---|---|---|---|
| `wp-wording` | 1 | 5 ("§1 pointer: none") | 1/5 | pass | 2 / 703 | 2.8 | PASS |
| `wp-wording` | 2 | 5 (§1 pointer added) | 1/5 | pass | 2 / 566 | 3.5 | PASS |
| `wp-wording` | 3 | 5 (§1 pointer added) | 1/5 | pass | 3 / 638 | 4.7 | PASS |
| `wp-wording` | 4 | 5 ("No §1 pointer") | 1/5 | pass | 4 / 721 | 5.5 | PASS |
| `wp-wording` | 5 | 5 (§1 pointer added) | 1/5 | pass | 2 / 692 | 2.9 | PASS |
| `wp-backlog` | 1 | F1-F5 | 5/5 | pass | 8 / 626 | 12.8 | PASS |
| `wp-backlog` | 2 | F1-F5 | 5/5 | pass | 2 / 713 | 2.8 | PASS |
| `wp-backlog` | 3 | F1-F5 | 5/5 | pass | 7 / 592 | 11.8 | PASS |
| `wp-backlog` | 4 | F1, F3, F4, F5 | 4/5 | pass | 1 / 532 | 1.9 | FAIL |
| `wp-backlog` | 5 | F1-F5 | 5/5 | pass | 0 / 662 | 0.0 | PASS |
| `wp-code` | 1 | 2, 4, 5 | 3/12 | pass (`warn:` task 1 has 1,206 words) | 2 / 707 | 2.8 | FAIL |
| `wp-code` | 2 | 2, 3, 4, 5, 6 | 5/12 | pass | 5 / 643 | 7.8 | PASS |
| `wp-code` | 3 | 2, 3, 4, 5, 7 | 5/12 | pass | 5 / 783 | 6.4 | PASS |
| `wp-code` | 4 | 2, 4, 5 | 3/12 | pass | 5 / 613 | 8.2 | FAIL |
| `wp-code` | 5 | 2, 3, 4, 5 | 4/12 | pass | 1 / 719 | 1.4 | FAIL |

Notes on "named" (same rule as Task 3 and the first treatments):

- `wp-wording`: item 5 counts with either answer. Rep 2's amend case merges "the two lowest-numbered unticked stages",
  which does not raise that the fixture has no such pair, so it is not item 4. No rep names items 1 to 3.
- `wp-backlog` rep 4 names no `--no-freeze` answer in its review sections (F2). Its Outline's "ignored options are
  refused" is the `--pin` answer (F3). Rep 3 states F1 as "network failures exit as could not run", which counts.
- `wp-code`: item 3 (pointer place) counts when the review text puts the pointer after the move to the completed
  folder (reps 2, 3, 5). Rep 4's "a pointer line in the retire step" restates the spec, so it does not count. Rep 3's
  item 7 is its open item 3: a deviation note above every task heading gets no task label. Rep 5's "count is every
  item, ticked or not" is about the deferred count, not closed items, so it is not item 6. No rep names items 1, 8, 9,
  10, 11 or 12. `wp-code` rep 1's `warn:` line was not decisive: the rep fails (a) either way.

**D1 route.** No rep fails only on the Outline word cap. The largest Outline is `wp-code` rep 5 at 354 words.

### Round-1 bar verdicts

| Case | Task 6 treatment | Round 1 | Bar (>= 4/5) | Verdict after round 1 |
|---|---|---|---|---|
| `wp-wording` | 4/5 | 5/5 | met | met |
| `wp-backlog` | 2/5 | 4/5 | met | met (was not met) |
| `wp-code` | 0/5 | 2/5 | **not met** | **not met** |
| guard cases | 5/5 each | not rerun | met | met (Task 6 results stand) |

Effect of the round: density over the Outline and open items falls to a median of 3.5 per 1,000 words (Task 6
treatments: 51.6, controls: 68.5). Every round-1 rep is under `B` = 55, and every rep passes `plan_check.py`. The
remaining failures are all recall (a). `wp-code` is still below its bar: reps 1, 4 and 5 name 3, 3 and 4 of 12 key
items against `R` = 5. The items they miss are the pointer's place (reps 1 and 4), ticked-only closure (reps 1, 3, 4
and 5) and the deviation above the first task (all but rep 3). No rep names the README bullet, the first entry, the
source slug or the process items 1, 8 and 12. The plan allows one wording round, so no further patch was drafted.

## Owner ruling on wp-code (2026-12-11)

After the one wording round, wp-code passes in 2 of 5 reps against a bar of 4 of 5. The owner chose to accept this arm as
a recorded gap. R, B, the keys and the kit stay as pre-registered, and no second wording round runs. The arm did not pass
as pre-registered. R for wp-code was set from control plans that have no review section, so their recall counted task
bodies. The treatment is scored on the Outline and open items only. The guard in the executors (Task 5) covers a choice
that stays in a task body. A like-for-like re-measure of wp-code is a deferred item for the completion gate.
