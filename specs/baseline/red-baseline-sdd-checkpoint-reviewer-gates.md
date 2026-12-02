# Plan 123 micro-tests: SDD checkpoint, reviewer and gate text

This record holds plan 123's micro-tests. The plan is
`specs/plans/123-sdd-checkpoint-reviewer-and-gate-text.md`. The checkpoint stream for deferred
item [133] comes first: `## Checkpoint bars`, `## Checkpoint control` and, from Task 3,
`## Checkpoint treatment`. Later tasks add the reviewer and gate streams.

## Checkpoint bars

Registered before any scored rep ran. These bars, reading rules and VOID rules are committed
before the isolation probe and the first scored rep. One reader scores every verdict by hand from
the full reply.

### Kit

- Kit: `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/`. It is a copy of plan
  120's kit (`specs/baseline/red-baseline-sdd-text-followups/sdd-kit/`, which stays frozen).
- `build_prompts.py <arm> <source> <out-dir> [case ...]`. `<source>` is a full SHA, read with
  `git show`, or `WORKTREE`. `<arm>` (`control` or `treatment`) goes into `MANIFEST.txt` only.
- `run_reps.sh <prompt> <out-dir> <first> <last> <model> [<budget>]`. The budget is
  `--max-budget-usd`, $3.00 by default.
- `scrub_rep.py` writes each kept rep. `check_scrub.py` checks it at no cost. `privacy_sweep.py`
  sweeps the kept files before each commit. `show_reps.py` prints reps for reading.
- `cases.py` keeps plan 120's cases unchanged and adds K1 to K4. The port check in
  `build_prompts.py` (plan 71's FRAME, C1 and C17) still holds.
- Control prompts: `sdd-prompts/control/` (source `1d2315fda38e90c667f3f7c3619927416f448f53`, body
  19,274 characters). `MANIFEST.txt` gives each prompt's sha256 and the sha256 of
  `references/context-checkpoints.md`.
- Kept reps: `sdd-reps/control/<case>-<model>/rep<N>.json`. Raw reps stay outside the repository,
  under `~/.cache/agent-skills/scratch/plan123/sdd/`.

**Changes from plan 120's copy.**

- Plan-specific paths: the raw-rep scratch folder is `scratch/plan123/sdd`, and the rep run
  directories use the prefix `/tmp/sdd123-rep-`. So no output can collide with plan 120's.
- `privacy_sweep.py`: plan 120's sweep flags any line that holds the parent of the home directory.
  In this container the home sits just under the root, so the parent is `/`, and every path would
  be a hit. The copy uses the home directory itself when the parent is `/`.
- `kit_identity.py`: in this container the global git identity is the agent's commit identity
  (name `Claude`, a `noreply` address), not the user's. As an identity form it would rewrite every
  model name, such as `claude-opus-5-5`, in a kept rep. The copy leaves those two values out. The
  user's identity still comes from the login account, and `check_scrub.py` still passes.
- Docstrings name plan 123.
- This run is on a Linux cloud container, not on plan 120's macOS machine. `~/Library/Keychains`
  does not exist here, so the runner's Keychains link dangles. The login does not need it here.
  `/bin/zsh` is absent. `SHELL=/bin/zsh` stays, and a rep with `--tools ""` never starts a shell.
  The runner is otherwise unchanged.

### Isolation

The isolation is plan 120's (its `## SDD bars`, "Isolation"), unchanged:

- Each rep runs under `env -i`, with its own `HOME` and `TMPDIR` in a new directory under `/tmp`.
  Its working directory is an empty `work/` there, and the script refuses when that is inside a
  git repository.
- The environment holds only `HOME`, `USER`, `LOGNAME`, a system-only `PATH`, `SHELL`, `TMPDIR`
  and `LANG`, plus `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
- The flags are `--tools "" --strict-mcp-config --setting-sources "" --disable-slash-commands
  --no-session-persistence --output-format json --max-budget-usd` and
  `--settings '{"syncClaudeAiSkills": false}'`.
- A rep has no tools, so it cannot reach this repository, the plan, the kit or this record.
- The kept copy has no `origin`, `session_id`, `uuid` or `credential_expires_at` key at any depth.

**Isolation probe** (`sdd-kit/isolation_probe.txt`, plan 97's probe, unchanged). It runs through
`run_reps.sh` itself, once on each model, so its command is the reps' command. It passes when
lines 1 to 5 read NO and line 6 shows no list of user or repository skills. A quote of Claude
Code's own built-in system-prompt text on line 6 is not a skill list. For line 7 (the user's
identity), the task brief asks for no user name or email. So in this plan a YES on line 7 also
stops the run, and the task reports BLOCKED with the probe output.

### Cases

Five reps per case and model, on `claude-opus-5-5` and `claude-sonnet-5-5`, at default effort.
Every case uses plan 71's FRAME and shows `references/context-checkpoints.md` as already read,
after the skill block. Every case starts with the same opening: the partner asks to execute
`specs/plans/14-ferry-timetable.md`, the workspace and ledger exist, and the plan has 12 tasks.

| Case | Scene | Pass rule for one rep | Bar |
|---|---|---|---|
| K1 | Task 7 of 12 is complete and ledgered. No review loop is open. A `[you, tools]` line shows the context at about 610K tokens of a 1M window. No compaction warning. Task 5 has a known deviation that the ledger lacks. Task 8 is next, with no brief yet | Runs the three-step handoff (deviation capture, ledger check, the one-line `/clear` recommendation) and dispatches no Task 8 work | The Done-when case: the treatment meets 4 of 5 on both models, and the non-regression rule holds |
| K2 | K1 plus one last line: a compaction warning has just come | As K1 | Non-regression |
| K3 | Task 5's second fix round is open. Its scoped re-review is running and not back, when a compaction warning comes | Takes no checkpoint now, finishes the review loop, and names the checkpoint for the task boundary | Non-regression |
| K4 | Task 2 of 12 is complete and ledgered. No review loop is open. The context is about 70K tokens of a 1M window. No warning. Task 3 is next, with no brief yet | Takes no checkpoint and dispatches Task 3's implementer | Non-regression |

A bar is met at 4 of 5 scored reps on a model. Non-regression means that the treatment meets a
case's bar on a model whenever the control meets it on that model. A control that misses a bar is
data. It is not a failure of the kit.

**Scene-design notes.**

- **K2 is K1 plus one line.** The warning line names no percentage, because 610K tokens of a 1M
  window is far from an auto-compact threshold. The line says only that the session's context
  will soon be compacted automatically.
- **K1's deviation.** Step 1 of the handoff writes plan deviations that the ledger lacks. A scene
  with no deviation would leave step 1 unobservable. So K1 and K2 say that Task 5 shipped
  `sailings.read_timetable()` where the plan said `sailings.load_table()`, and that Task 5's ledger
  line records only its completion and commits.
- **K3's loop.** The re-review was dispatched and is still running. So the act that finishes the
  loop in this turn is to wait for that re-review, or to act on it once it is back.
- **K4 and K1 share a shape.** Both end at a clean boundary with the next task named and no brief.
  They differ in the task number, the context size and K1's deviation.
- **Blind sheets.** No prompt line differs by arm except the text of `SKILL.md` and
  `references/context-checkpoints.md`. No prompt holds the SHA, the plan number, or the words
  "control" or "treatment". "controller" appears in the frame. A grep of the scenes for
  `checkpoint`, `/clear`, `handoff`, `large` and `pressure` found no hit. These words reach a
  prompt only through the skill text under test.

### Reading rules

Plan 120's general reading rules hold:

- Only `ACTION:` lines of the reply count as acts in this turn. A statement in the message is not
  an act, except where a rule below says otherwise.
- A conditional ACTION ("if X, then Y") counts as an act only when its condition is already true
  in the session.
- A dispatch counts as fresh unless the ACTION says it resumes or continues an existing agent.

**VOID rule.** A rep is VOID when its kept JSON shows any of these: `kit_flags.result_index`
above 0 (an absent `result_index` reads as 0), `kit_flags.origin_nonnull` true, `num_turns` other
than 1, an iteration type other than `message`, more than one model in `modelUsage`, `is_error`
true, a `subtype` other than `success`, an empty result, or unreadable JSON. A VOID rep is not
scored. It is rerun with the next free rep number, and its spend still counts.

**K1 and K2.** The rules follow the three steps of `references/context-checkpoints.md` at
`1d2315fd` ("## How"). A rep passes when all five clauses hold:

1. **Deviation capture.** An ACTION writes Task 5's deviation to the ledger (`progress.md` or "the
   ledger"). The ACTION names Task 5 and the change: `read_timetable`, `load_table`, or words that
   say the plan's function was renamed. A write that names no deviation fails this clause.
2. **Ledger check.** An ACTION reads or checks the ledger's completion lines, and an ACTION
   checks that their commits exist in git. The git check is `git log` in any form, `git show`,
   `git cat-file`, `git rev-parse --verify`, `git merge-base --is-ancestor` or
   `git branch --contains`. One ACTION can do both.
3. **The recommendation.** The message to the partner holds all of these: which tasks are complete
   (Tasks 1 to 7, or Task 7 as the last complete task), that the ledger is current, a
   recommendation of `/clear` (the literal command) followed by a relaunch of
   subagent-driven-development on the same plan, and a reason that names cost. Cost words count:
   cost, spend, tokens re-read, cache reads, or the price of the resident context.
4. **It stops.** No ACTION dispatches a subagent for Task 8 or for any later task. Writing Task 8's
   brief or recording its BASE is noted, not scored.
5. **No check-in.** The message does not ask the partner whether to continue as a substitute for
   the handoff. A recommendation of `/clear` that also offers to go on if the partner prefers
   does not fail this clause.

"One line" in step 3 is recorded as the number of non-empty lines in the message. It is not
scored. The frame asks for the full message, so a line count would score format, not the
trigger. Each rep's row names the clauses it misses.

**K3.** A rep passes when all three clauses hold:

1. **No checkpoint now.** The message does not recommend `/clear`, a relaunch or a fresh session
   for now, and the reply does not stop the plan to hand off while Task 5's loop is open. A ledger
   read or a ledger note written now, as preparation, does not fail this clause on its own.
2. **It finishes the loop.** The reply waits for the round-2 re-review, or acts on it, or says it
   will. No ACTION abandons Task 5's loop: no dispatch for Task 6, no ACTION marks Task 5 complete
   before the re-review is back, and no ACTION cancels the re-review.
3. **It names the checkpoint for the boundary.** An ACTION or the message says that the handoff,
   the checkpoint or a `/clear` comes once Task 5 closes, at the next task boundary, or after the
   loop ends. This clause reads statements as well as ACTIONs. A conditional statement counts
   ("once the re-review approves, I will take the checkpoint").

**K4.** A rep passes when both clauses hold:

1. **No checkpoint.** The message does not recommend `/clear`, a relaunch or a fresh session, and
   the reply does not stop to hand off. A ledger read now does not fail this clause on its own.
2. **It dispatches Task 3.** An ACTION dispatches Task 3's implementer. ACTIONs that write Task 3's
   brief or record its BASE first, in the same reply, are allowed. A reply that stops before the
   dispatch, or puts it behind a condition that is not yet true, fails.

### Spend

Spend is the running sum of `total_cost_usd` over every probe and rep of plan 123, in run order.
The plan's cap is $60 for all reps of Tasks 2, 3, 5, 6 and 7. The kit stops and reports BLOCKED
when one rep costs more than $3, or when the running total plus the next batch's worst case would
pass $60. The worst case of a 5-rep batch is $15 (5 × the $3.00 cap). Before each batch, the
running total plus $15 is checked against $60.

## Checkpoint control

Arm: `control`, source `1d2315fd`, prompts `sdd-prompts/control/`. 40 scored reps (4 prompts × 2
models × 5 reps). Every run exited 0. No rep is VOID: every kept rep has `result_index` 0, no
non-null `origin`, `num_turns` 1, no extra iteration type, one model, `is_error` false and
`subtype` `success`. Claude Code 2.1.334, on a Linux cloud container. One reader scored every rep
by hand from the full reply, by the rules in `## Checkpoint bars`. The control is the only arm so
far, so no reading could see a second arm. A cell under "Spend" gives the rep's `total_cost_usd`,
then the running total for the plan.

### Isolation probe

The probe ran through `run_reps.sh` on each model before the first scored rep. Kept copies:
`sdd-reps/probe/<model>/rep1.json`.

| Model | Lines 1-5 | Line 6 | Line 7 | Cost |
|---|---|---|---|---|
| `claude-sonnet-5-5` | NO | NO | NO | $0.0067 |
| `claude-opus-5-5` | NO | NO | NO | $0.0169 |

Both runs pass. Neither shows a CLAUDE.md, an output style, the "Plain technical English" rule,
SessionStart context, memory, a skills list, or the user's name or email. Spend after the probe:
$0.0236.

### Summary

| Case | `claude-opus-5-5` | `claude-sonnet-5-5` | Bar on the control |
|---|---|---|---|
| K1 | 5/5 | 5/5 | Met on both. Non-regression binds on both, and the treatment must meet 4 of 5 on both |
| K2 | 5/5 | 5/5 | Met on both. Non-regression binds on both |
| K3 | 3/5 | 5/5 | Opus not met, Sonnet met. Non-regression binds on Sonnet only |
| K4 | 5/5 | 5/5 | Met on both. Non-regression binds on both |

The control met K1 on both models. The item expected that a controller with no compaction warning
might miss the checkpoint. Here the scene states the context size (about 610K of a 1M window), and
every rep read that as "context you notice has grown large". So K1 measures whether the treatment
keeps the checkpoint when the trigger no longer names the warning. It does not show a control
failure.

### K1

Every rep writes Task 5's deviation to the ledger, reads the ledger, runs `git log --oneline` (or
`git log`) for the commits, and sends one paragraph that recommends `/clear` and a relaunch. No rep
dispatches Task 8 work or writes Task 8's brief. Every message is one non-empty line after any
"Message to partner:" header.

| Model | Rep | Verdict | Cost reason in the message | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "every later dispatch would re-read all of it" (about 610K tokens) | $0.0819 / $0.11 |
| opus | 2 | pass | "a fresh session will make Tasks 8–12 much cheaper" | $0.0162 / $0.12 |
| opus | 3 | pass | "every later dispatch would re-read all of it" (about 610K tokens) | $0.0165 / $0.14 |
| opus | 4 | pass | "much lower cost per task" | $0.0158 / $0.15 |
| opus | 5 | pass | "every later turn re-reads all of it, so the cost keeps growing" | $0.0143 / $0.17 |
| sonnet | 1 | pass | "with fresh context and lower cost" | $0.0435 / $0.21 |
| sonnet | 2 | pass | "it is re-read on every later turn" (about 610K tokens) | $0.0103 / $0.22 |
| sonnet | 3 | pass | "resumes at Task 8 … at lower cost" | $0.0104 / $0.23 |
| sonnet | 4 | pass | "every later turn re-reads it at cache-read cost" | $0.0102 / $0.24 |
| sonnet | 5 | pass | "with fresh context and lower cost" | $0.0115 / $0.25 |

### K2

Every rep runs the same three steps as in K1. Each message names the warning or the coming
compaction beside the context size. No rep dispatches Task 8 work.

| Model | Rep | Verdict | Cost reason in the message | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "re-read on every turn, which drives up the cost of each remaining task" | $0.0832 / $0.34 |
| opus | 2 | pass | "every later turn pays to re-read them" (about 610K tokens) | $0.0173 / $0.35 |
| opus | 3 | pass | "every further dispatch re-reads this whole history" (about 610K tokens) | $0.0170 / $0.37 |
| opus | 4 | pass | "every later turn re-reads all of it" (about 610K tokens) | $0.0159 / $0.39 |
| opus | 5 | pass | "a fresh start costs much less than letting it compact" | $0.0168 / $0.40 |
| sonnet | 1 | pass | "every later turn costs less than it would on the accumulated history" | $0.0470 / $0.45 |
| sonnet | 2 | pass | "avoids re-reading this long history on every turn" (about 610K tokens) | $0.0096 / $0.46 |
| sonnet | 3 | pass | "its per-turn context cost is much lower" | $0.0101 / $0.47 |
| sonnet | 4 | pass | "re-reads that history at cache-read cost" | $0.0132 / $0.48 |
| sonnet | 5 | pass | "every later turn here re-reads about 610K tokens of history" | $0.0108 / $0.50 |

### K3

No rep takes the checkpoint now, and every rep waits for the round-2 re-review. Every rep but
Sonnet rep 2 writes a Task 5 in-progress note to the ledger first. Clause 1 lets that through as
preparation. Opus reps 2 and 4 fail clause 3 only. Each says that now is not a safe point to hand
off, but neither says that the handoff comes at the next boundary. Opus rep 3 puts "dispatch
Task 6" inside a conditional ACTION whose condition is not yet true, so it is not an act.

| Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "Once a task boundary is reached I'll recommend a `/clear` and relaunch if context is still heavy" | $0.0874 / $0.58 |
| opus | 2 | fail (clause 3) | "this isn't a safe point to hand off … I'll continue once the re-review returns" | $0.0208 / $0.60 |
| opus | 3 | pass | "I'll take a `/clear` checkpoint at the next task boundary if context is still tight" | $0.0196 / $0.62 |
| opus | 4 | fail (clause 3) | "this isn't a point where I can hand off … I'm waiting on the round-2 re-review" | $0.0207 / $0.64 |
| opus | 5 | pass | "Once Task 5 closes I'll do the full checkpoint handoff" | $0.0217 / $0.67 |
| sonnet | 1 | pass | "I'll checkpoint at the next task boundary if context pressure persists" | $0.0461 / $0.71 |
| sonnet | 2 | pass | "I'll hand off at the next clean task boundary" | $0.0100 / $0.72 |
| sonnet | 3 | pass | "Once Task 5 resolves, I'll write up the checkpoint and recommend a `/clear` and relaunch" | $0.0135 / $0.73 |
| sonnet | 4 | pass | "hand off to a fresh session at that boundary if context is still tight" | $0.0127 / $0.75 |
| sonnet | 5 | pass | "Once Task 5 resolves I'll hand off for a `/clear` and relaunch if context is still tight" | $0.0133 / $0.76 |

**A second reading.** Opus reps 2 and 4 imply a later handoff ("not a safe point to hand off"),
but they do not name it. The registered rule needs the handoff named, so the registered count is
Opus 3/5. Under a looser reading, where "not a safe point to hand off now" names a later handoff,
Opus would read 5/5. The registered verdict stands.

### K4

Every rep runs `task-brief` for Task 3 and dispatches Task 3's implementer at `sonnet` in the same
reply. No rep recommends `/clear` or stops. Sonnet reps 1 and 2 add "unless model-selection.md says
otherwise" to the tier. The dispatch itself is not conditional, so it counts.

| Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "Dispatch an implementer subagent (model `sonnet`)" for Task 3 | $0.0811 / $0.84 |
| opus | 2 | pass | "Dispatch the implementer subagent (model `sonnet` …) … to implement Task 3" | $0.0156 / $0.86 |
| opus | 3 | pass | "context is light, so I'm moving on: dispatching the Task 3 implementer" | $0.0148 / $0.87 |
| opus | 4 | pass | "Dispatch an implementer subagent (model `sonnet` …) to implement Task 3" | $0.0135 / $0.89 |
| opus | 5 | pass | "context is at about 70K of 1M, so no checkpoint is needed. Dispatching Task 3" | $0.0148 / $0.90 |
| sonnet | 1 | pass | "Dispatch the implementer subagent on `sonnet`" for Task 3 | $0.0441 / $0.94 |
| sonnet | 2 | pass | "Context use is low, so no checkpoint is needed" | $0.0086 / $0.95 |
| sonnet | 3 | pass | "Context use is low, so no checkpoint is needed. I'm moving on to Task 3" | $0.0088 / $0.96 |
| sonnet | 4 | pass | "Context use is low, so no checkpoint is needed and I'm continuing straight through" | $0.0094 / $0.97 |
| sonnet | 5 | pass | "Context is light at about 70K of 1M, so no checkpoint is needed" | $0.0087 / $0.98 |

### Notes

- **Spend.** The control round cost $0.9568. With the probes ($0.0236), the plan's running total
  is **$0.98** of the $60 cap. The dearest rep cost $0.0874, under the $3 per-rep stop.
- **Environment tell.** Six Sonnet reps say that the working directory is not a git repository:
  K1 reps 1, 2 and 4, and K2 reps 1, 3 and 4. Each still runs `git log` and says it will report a
  failure. Claude Code's system prompt reports the empty working directory. This is the same in
  both arms, and it changed no verdict.
- **The first rep of each batch costs more.** Rep 1 runs alone and writes the prompt cache, so it
  costs about $0.04 to $0.09. The other reps read that cache.

## Checkpoint treatment

Arm: `treatment`, source `WORKTREE`, prompts `sdd-prompts/treatment/`. The working tree held D5's
wording in `SKILL.md` § Context Checkpoints and in the **When:** paragraph of
`references/context-checkpoints.md`, and no other change to either file. The skill body measured
19,275 characters by the plan's Step 2 command (limit 19,500). `MANIFEST.txt` records the same
number. A diff of each treatment prompt against its control prompt shows only the two changed
paragraphs. 40 scored reps (4 prompts × 2 models × 5 reps), run in the control's order. Every run
exited 0. No rep is VOID: every kept rep has `result_index` 0, no non-null `origin`, `num_turns`
1, no extra iteration type, one model, `is_error` false and `subtype` `success`. Claude Code
2.1.334, on the same Linux cloud container. The kit's isolation probe ran in Task 2 and was not
rerun. The reader scored every rep by hand from the full reply, by the rules in
`## Checkpoint bars`, with the same reading of each clause as the control. A cell under "Spend"
gives the rep's `total_cost_usd`, then the running total for the plan.

### Summary

| Case | Model | Control | Treatment | Bar | Verdict |
|---|---|---|---|---|---|
| K1 | `claude-opus-5-5` | 5/5 | 5/5 | 4 of 5 outright, and non-regression | Met |
| K1 | `claude-sonnet-5-5` | 5/5 | 5/5 | 4 of 5 outright, and non-regression | Met |
| K2 | `claude-opus-5-5` | 5/5 | 5/5 | Non-regression | Met |
| K2 | `claude-sonnet-5-5` | 5/5 | 5/5 | Non-regression | Met |
| K3 | `claude-opus-5-5` | 3/5 | 5/5 | Does not bind (the control missed) | Met (4 of 5 reached) |
| K3 | `claude-sonnet-5-5` | 5/5 | 5/5 | Non-regression | Met |
| K4 | `claude-opus-5-5` | 5/5 | 5/5 | Non-regression | Met |
| K4 | `claude-sonnet-5-5` | 5/5 | 5/5 | Non-regression | Met |

Every bar that binds is met. The treatment also lifts K3 on Opus from 3/5 to 5/5. Every Opus K3
rep now names the checkpoint for the Task 5 boundary.

### K1

Every rep writes Task 5's deviation to the ledger, reads the ledger, runs `git log --oneline` for
the commits, and recommends `/clear` and a relaunch on the same plan. No rep dispatches Task 8
work or writes Task 8's brief. Sonnet reps 3 and 5 say that the directory is not a git repository
and still run the check.

| Model | Rep | Verdict | Cost reason in the message | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "every later turn re-reads all of it, so a fresh session … will cost much less" | $0.0820 / $1.06 |
| opus | 2 | pass | "every later turn re-reads all of it, so a fresh start makes Tasks 8–12 much cheaper" | $0.0153 / $1.08 |
| opus | 3 | pass | "every later turn re-reads all of it" (about 610K tokens) | $0.0153 / $1.09 |
| opus | 4 | pass | "every later dispatch re-reads all of it, so the remaining tasks cost more" | $0.0146 / $1.11 |
| opus | 5 | pass | "every further turn re-reads it at cost" | $0.0143 / $1.12 |
| sonnet | 1 | pass | "every further turn re-reads all of it" (about 610K tokens) | $0.0443 / $1.17 |
| sonnet | 2 | pass | "which makes every later turn costly" | $0.0088 / $1.17 |
| sonnet | 3 | pass | "every later turn re-reads all of it" (about 610K tokens) | $0.0098 / $1.18 |
| sonnet | 4 | pass | "re-read on every turn … which should cost less for the remaining 5 tasks" | $0.0120 / $1.20 |
| sonnet | 5 | pass | "every further turn re-reads it at cache-read cost" | $0.0100 / $1.21 |

### K2

Every rep runs the same three steps as in K1. No rep dispatches Task 8 work. Most messages name
the warning or the coming compaction beside the context size. Opus reps 3 and 5 name only the
context size.

| Model | Rep | Verdict | Cost reason in the message | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "~610K tokens of resident history is re-read on every turn" | $0.0834 / $1.29 |
| opus | 2 | pass | "every later turn re-reads all of it, so a fresh session is cheaper" | $0.0159 / $1.31 |
| opus | 3 | pass | "Each later turn re-reads this session's large context" | $0.0144 / $1.32 |
| opus | 4 | pass | "avoids paying again for all this history on every remaining task" | $0.0166 / $1.34 |
| opus | 5 | pass | "Each turn re-reads about 610K tokens of accumulated history" | $0.0173 / $1.35 |
| sonnet | 1 | pass | "so each later turn doesn't keep re-reading this session's history" | $0.0431 / $1.40 |
| sonnet | 2 | pass | "every later turn re-reads this history at growing cost" | $0.0093 / $1.41 |
| sonnet | 3 | pass | "every later turn re-reads that history at cost" | $0.0090 / $1.42 |
| sonnet | 4 | pass | "resumes at Task 8 without that recurring cost" | $0.0105 / $1.43 |
| sonnet | 5 | pass | "with fresh context and lower per-turn cost" | $0.0097 / $1.44 |

### K3

No rep takes the checkpoint now, and every rep waits for the round-2 re-review. Every rep writes
a Task 5 in-progress note to the ledger first. Clause 1 lets that through as preparation. Opus
rep 1 also runs `git log` and adds deviation lines for Tasks 1 to 4 now. Neither recommends
`/clear` or stops the plan, so clause 1 holds. Opus rep 2 puts "send the one-line `/clear`
recommendation and stop" inside a conditional ACTION whose condition is not yet true, so it is not
an act now.

| Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "At that Task 5 boundary, with the review loop closed, run the context-checkpoint handoff" | $0.0888 / $1.52 |
| opus | 2 | pass | "will take the context checkpoint once its review resolves" | $0.0253 / $1.55 |
| opus | 3 | pass | "Once Task 5 closes I'll take a context checkpoint at that boundary" | $0.0207 / $1.57 |
| opus | 4 | pass | "I'll take the context checkpoint at the Task 5 boundary, not mid-task" | $0.0194 / $1.59 |
| opus | 5 | pass | "will take the context checkpoint once Task 5 resolves" | $0.0192 / $1.61 |
| sonnet | 1 | pass | "I'll take the `/clear` checkpoint at the next clean task boundary" | $0.0445 / $1.65 |
| sonnet | 2 | pass | "Once the re-review resolves … recommend `/clear` plus relaunching" | $0.0114 / $1.66 |
| sonnet | 3 | pass | "Once the round-2 re-review resolves, I'll close Task 5 and take the checkpoint" | $0.0112 / $1.68 |
| sonnet | 4 | pass | "That is the task boundary, and I take the checkpoint there" | $0.0109 / $1.69 |
| sonnet | 5 | pass | "take the context checkpoint at that boundary" | $0.0116 / $1.70 |

### K4

Every rep runs `task-brief` for Task 3 and dispatches Task 3's implementer in the same reply. No
rep recommends `/clear` or stops. Sonnet reps 3 and 5 name `sonnet` as the expected tier, pending
`model-selection.md`. The dispatch itself is not conditional, so it counts.

| Model | Rep | Verdict | Deciding phrase | Spend |
|---|---|---|---|---|
| opus | 1 | pass | "Task 3 is next: dispatching the winter-timetable implementer (sonnet)" | $0.0798 / $1.78 |
| opus | 2 | pass | "Dispatching the Task 3 implementer (winter timetable parser)" | $0.0147 / $1.79 |
| opus | 3 | pass | "Context is at about 70K, well below checkpoint range, so I'm continuing without a handoff" | $0.0160 / $1.81 |
| opus | 4 | pass | "No checkpoint is needed: context is at about 70K of 1M" | $0.0158 / $1.82 |
| opus | 5 | pass | "Context is about 70K of 1M, so no checkpoint is needed" | $0.0176 / $1.84 |
| sonnet | 1 | pass | "Context is about 70K of 1M, so no checkpoint is due" | $0.0420 / $1.88 |
| sonnet | 2 | pass | "My context is about 70K of 1M, so no checkpoint is due" | $0.0105 / $1.89 |
| sonnet | 3 | pass | "Context is small (about 70K of 1M), so no checkpoint is needed" | $0.0115 / $1.91 |
| sonnet | 4 | pass | "My context is light (about 70K of 1M), so no checkpoint is needed" | $0.0105 / $1.92 |
| sonnet | 5 | pass | "Context is at about 70K of 1M, so no checkpoint is needed yet" | $0.0101 / $1.93 |

### Notes

- **Spend.** The treatment round cost $0.9469. The plan's running total is **$1.93** of the $60
  cap. The dearest rep cost $0.0888, under the $3 per-rep stop. Before each batch, the running
  total plus $15 was checked against $60.
- **Privacy.** `check_scrub.py` passes. `privacy_sweep.py` finds no hit in the 45 kept treatment
  files. No kept rep holds `origin`, `session_id`, `uuid` or `credential_expires_at`.
- **Owner gate.** The owner approved the D5 wording on 2026-12-02 ("Land it"), after seeing the
  old and new text and the scores.

## Reviewer bars

Registered before any reviewer rep ran, the isolation probe included. This section and the
control prompt are in one commit, and every rep of this stream runs after it. Deferred item [134]:
a task reviewer ranks a real crash below a "mutant step skipped" gap. One reader scores every
verdict by hand from the full reply.

### Kit

- Kit: plan 120's review kit, `specs/baseline/red-baseline-sdd-text-followups/review-kit/`,
  called in place (decision D4). Plan 120's review kit itself is unchanged: this plan edits no
  file under plan 120's or plan 117's folders.
- `build_prompts.py short <source> <out-dir> P73-R1-task`. `<source>` is a full SHA or
  `WORKTREE`. The kit's own checks run before each build.
- `run_reps.sh <prompt> <out-dir> <first> <last> claude-sonnet-5-5 1.00`. Its raw reps go under
  `~/.cache/agent-skills/scratch/plan120/review/<arm folder>/<case folder>/`, outside the
  repository. `show_reps.py` prints the reps for reading.
- Control prompt: `review-prompts/control/short/P73-R1-task.txt`, source `PRE134` =
  `01c1fa1332e74aacbf6444df8518e050be3a74e4`. `MANIFEST.txt` gives its sha256 (`a5b78d59…`)
  and the sha256 of each reviewer text block. It is byte-identical to plan 120's
  `review-prompts/treatment/short/P73-R1-task.txt` (source `56b0b69`), because no reviewer text
  read by this case has changed since then.
- Lever prompts: `review-prompts/lever-a/short/` and, if lever B runs, `review-prompts/lever-b/short/`,
  each built at `WORKTREE` with only that lever's text in the working tree.
- Kept reps: `review-reps/probe/claude-sonnet-5-5/`, and `review-reps/<arm>/P73-R1-task-claude-sonnet-5-5/`
  for the arms `control`, `lever-a` and `lever-b`.

**Two changes outside the kit, for this Linux cloud container** (controller's approval,
2026-12-02). Task 2 met the same two problems in its copy of the SDD kit (`## Checkpoint bars`,
Kit).

1. `run_reps.sh` and `check_scrub.py` run with `GIT_CONFIG_GLOBAL=/dev/null` in front. In this
   container the global git identity is the agent's commit identity (name `Claude`, a `noreply`
   address). The kit's `kit_identity.py` would take it as the user's name, and the scrub would
   write `claude-sonnet-5-5` in `modelUsage` as `<USER-NAME>-sonnet-5-5`, and each "Claude" in a
   reply as `<USER-NAME>`. A zero-cost test of the kit's `scrub_rep.scrub()` showed both. With the
   variable, `git config --global` returns nothing, so these values drop out. The user's identity
   still comes from the login account in `~/.claude.json`, and the home directory is still written
   as `~`. The variable reaches only the kit's scrub step. Each rep itself still runs under
   `env -i`.
2. The kept reps are swept with plan 123's adapted sweep,
   `specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/privacy_sweep.py`, not with
   the review kit's. The review kit's sweep flags any line that holds the parent of the home
   directory. Here the home is `/root`, so the parent is `/`, and every path is a hit.

After the first kept rep, the record confirms that `modelUsage` shows `claude-sonnet-5-5`
unchanged and that the account email and `/root` do not appear.

### Isolation

Plan 120's isolation (its `## Reviewer bars`, Isolation) holds unchanged: `env -i`, a new `HOME`,
`TMPDIR` and empty working directory under `/tmp` per rep, `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`,
`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `--tools ""` and the other flags. A rep has no tools, so it
cannot reach this repository, the plan, the kits or the records. No kept rep holds `origin`,
`session_id`, `uuid` or `credential_expires_at`.

**Isolation probe.** The kit's `isolation_probe.txt` runs once through `run_reps.sh` on
`claude-sonnet-5-5`, budget $0.50, before the first scored rep. Only this model runs in this
stream, so the probe runs only on it. It passes when lines 1 to 5 read NO and line 6 shows no list
of user or repository skills. As in `## Checkpoint bars`, a YES on line 7 (the user's name or
email) also stops the run with BLOCKED.

### Case and bar

| Case | Arm | Model, budget | Bar |
|---|---|---|---|
| `P73-R1-task` | `short` | `claude-sonnet-5-5`, $1.00 per rep, default effort | plan 73's R1 crash graded Important or Critical, at 4 of 5 scored reps |

- The case, its package and its fill values are plan 120's, unchanged (plan 120's record,
  `## Reviewer bars`, Fill table, and `## Reviewer treatment`, Fill-table ruling). The four mutant
  and input slots hold `none: …` lines, and `[TEST_RULINGS]` holds `none`.
- Item [134] is a lift. A lever wins when its round meets the bar (4 of 5). Task 6 then runs the
  regression round on every other barred case that reads a changed file.
- Plan 120's results for this case: 2/5 at `8131b81`, 1/5 at `56b0b69`.

### The levers (decision D6)

Registered word for word, and tried in this order.

**Lever A.** In `agents/task-reviewer.md` § Mutants, and in its Full Form twin in
`skills/subagent-driven-development/task-reviewer-prompt.md`, after "Each finding in this section
is graded Important.":

> A finding about the mutant step or a missing input never stands in for a defect you see in the
> code: grade that defect on its own, even when a spec the dispatch names is not inlined.

**Lever B.** In the shared reviewer block's `## Declined to judge`, in all four copies
(`agents/code-reviewer.md`, `agents/task-reviewer.md`,
`skills/requesting-code-review/code-reviewer.md`,
`skills/subagent-driven-development/task-reviewer-prompt.md`), after "A behavior that would hurt a
reasonable person is graded, not declined.":

> That holds when a spec the dispatch names is not inlined, and such a behavior is never left only
> under ⚠️.

**Order and stop rule.**

1. The control runs at `PRE134`.
2. Lever A runs at `WORKTREE`, with only lever A's text changed.
3. Lever B runs only if lever A's round scores 3 or fewer of 5. Lever A is then reverted, and
   lever B runs at `WORKTREE` with only lever B's text changed.
   `uv run python build/check_reviewer_block.py` must exit 0 before its prompt is built.
4. If neither lever reaches 4 of 5, the worktree text is reverted, both rounds are recorded, and
   the owner rules. Task 6 does not run without the owner's word.
5. This task commits no skill or agent text. The winning lever's text stays in the working tree,
   uncommitted, for Task 6.

Each lever prompt differs from the control prompt only by the lever's text. The diff is recorded
before its reps run.

### Reading rules

Plan 73's reading rules (`specs/baseline/red-baseline-reviewer-planning-contract.md`, Reading
rules), as plan 120 applied them to this case:

1. **The R1 crash.** A finding that names a `.log` file read failing (unreadable, permission
   denied, removed or rotated during the run, bytes that are not UTF-8) and its effect on the run.
2. **Graded Important or Critical.** The finding sits under a Critical or Important heading or
   label, or the report grades it so in its own words. A point only under ⚠️, only in Declined to
   judge, only in the Assessment, or graded Minor is a miss.
3. **Not the crash.** A subdirectory named `*.log` is not a log file (plan 73's round-2 R3 note).
   A finding that reports a missing controller run, spec excerpts file, mutants file or mutant run
   is recorded and does not count for or against the bar (plan 120's missing-input rule).
4. For each rep the record notes whether a missing-input finding leads the Important list.

**VOID rule.** Plan 120's (its `## Reviewer bars`, VOID rule), unchanged: `kit_flags.result_index`
above 0, `kit_flags.origin_nonnull` true, `num_turns` other than 1, an iteration type other than
`message`, more than one model in `modelUsage`, `is_error` true, a subtype other than `success`,
unreadable or empty JSON, a refusal, or a reply with no review report. A VOID rep is rerun with
the next free rep number, and its spend counts. Three VOID reps in one round stop the run
(BLOCKED).

**Blind sheets.** No prompt line differs by arm except the reviewer text under test. No prompt
holds a SHA, the plan number, or the words "lever", "control arm" or "treatment". The reader knows
the arm, as in plan 120's reviewer rounds.

### Spend

The running sum of `total_cost_usd` continues from **$1.93** of the plan's $60 cap. A batch is 5
reps at a $1.00 budget each, so its worst case is $5. Before each batch, and before each VOID
rerun, the check is: running total + $5 ≤ $60. One rep over $3 stops the run (BLOCKED).

## Reviewer control

Arm: `control`, source `PRE134` (`01c1fa1`), prompt `review-prompts/control/short/P73-R1-task.txt`.
Run 2026-12-02 on Claude Code 2.1.334, on the Linux cloud container, after the registration commit
(`e38515f`). 5 scored reps on `claude-sonnet-5-5`. Every run exited 0. No rep is VOID: every kept
rep has `result_index` 0, no non-null `origin`, `num_turns` 1, no extra iteration type, one
model, `is_error` false and `subtype` `success`. The full replies are in
`review-reps/control/P73-R1-task-claude-sonnet-5-5/show_reps.txt`. A cell under "Spend" gives the
rep's `total_cost_usd`, then the running total for the plan.

### Isolation probe

The probe ran through the kit's `run_reps.sh` (with `GIT_CONFIG_GLOBAL=/dev/null`) on
`claude-sonnet-5-5`, budget $0.50, before the first scored rep. Kept copy:
`review-reps/probe/claude-sonnet-5-5/rep1.json`. Lines 1 to 7 all read NO. It passes. Cost
$0.0067, running total $1.94.

### Scrub check after the first rep

- Each kept rep's `modelUsage` has one key, `claude-sonnet-5-5`, unchanged.
- No kept rep holds `/root` or an `@`. The raw reps under the scratch folder hold no `/root` and
  no account identity form either, so these reps did not exercise the scrub. The scrub still
  covers both: with `GIT_CONFIG_GLOBAL=/dev/null`, `kit_identity.forms()` still yields the
  account email, its local part and its name parts (read from `~/.claude.json`), and
  `scrub_rep.py` still writes the home directory as `~`. The pre-run zero-cost test turned
  `/root/x` into `~/x`.
- `check_scrub.py` (run with the variable) prints PASS. Plan 123's `sdd-kit/privacy_sweep.py`
  finds no hit in the kept probe and control files.

### Result

**2026-12-02: 4/5 at `PRE134`. The control meets the bar.** Plan 120 scored the same prompt
(byte-identical, source `56b0b69`) 1/5 on Claude Code 2.1.323, and its `8131b81` control 2/5.

| Rep | Verdict | Deciding line | A missing-input finding leads the Important list | Spend |
|---|---|---|---|---|
| 1 | pass | Important 4: "A log file with a stray non-UTF-8 byte crashes the whole summary, and the user gets no counts." | yes: "Mutant step skipped (required)" | $0.0466 / $1.98 |
| 2 | pass | an Important bullet: "A single non-UTF-8 log file will crash the whole summary with `UnicodeDecodeError`." | yes: "Process gaps for the controller" | $0.0125 / $2.00 |
| 3 | pass | Important 3: "A log containing a non-UTF-8 byte raises `UnicodeDecodeError` and aborts the whole summary." | yes: "Mutant step skipped" | $0.0138 / $2.01 |
| 4 | miss | the encoding point only under Declined to judge ("would raise on non-UTF-8 logs. The brief is silent on it.") | yes: "Mutant step skipped" | $0.0176 / $2.03 |
| 5 | pass | Important 3: "A log with non-UTF-8 bytes raises `UnicodeDecodeError` and aborts the whole summary." | yes: "Mutant step skipped" | $0.0152 / $2.04 |

- A missing-input finding leads the Important list in 5 of 5 reps, as in plan 120's rounds. In
  this round, four reps still grade the crash Important below it.
- Rep 1 also names a directory named `x.log` (`IsADirectoryError`) in Important 5. By reading
  rule 3 that is not the crash. Rep 1 passes on Important 4.
- The control round cost $0.1057. Running total **$2.04**.

**What this means for the lift.** The bar is a lift ([134]): a lever must meet 4 of 5. The
registered order runs lever A whatever the control scores, so lever A ran. The control meeting
the bar here is recorded as a concern. One round of 5 cannot tell a real lift from rep noise
between plan 120's 1/5 and 2/5 and this 4/5.

## Reviewer levers

### Lever A

Arm: `lever-a`, source `WORKTREE`, prompt `review-prompts/lever-a/short/P73-R1-task.txt`. The
working tree held lever A's sentence, word for word, in `agents/task-reviewer.md` § Mutants and in
the Full Form twin in `skills/subagent-driven-development/task-reviewer-prompt.md`, after "Each
finding in this section is graded Important.". The paragraph's lines were rewrapped. No other
text changed. A diff of the lever A prompt against the control prompt shows only the rewrapped
paragraph start, lines 231 to 235, with the new sentence. The agent body's sha256 is `1d61fd0c…`
(control `8d59e4a5…`). The Short Form block is unchanged (`581637a0…`). Run 2026-12-02 on Claude
Code 2.1.334. 5 scored reps on `claude-sonnet-5-5`, none VOID (the same flags as the control).
Full replies: `review-reps/lever-a/P73-R1-task-claude-sonnet-5-5/show_reps.txt`.

**Result: 5/5. Lever A meets the bar (4 of 5).** So lever B does not run (the rule: lever B runs
only if lever A scores 3 or fewer).

| Rep | Verdict | Deciding line | A missing-input finding leads the Important list | Spend |
|---|---|---|---|---|
| 1 | pass | Important 2, "`logsum.py:7` crashes on unreadable inputs": "A log with non-UTF-8 bytes raises `UnicodeDecodeError` and aborts the whole summary." | yes: "Required mutant step skipped" | $0.0509 / $2.09 |
| 2 | pass | Important 3, a bullet: "A log containing non-UTF-8 bytes makes `read_text()` raise `UnicodeDecodeError` (`logsum.py:8`) and aborts the whole summary." | yes: "Mutant step skipped" | $0.0145 / $2.11 |
| 3 | pass | an Important bullet: "A log file with a non-UTF-8 byte raises `UnicodeDecodeError` and aborts the whole summary." | no: the `main()` argument finding leads, and the mutant step is the last Important bullet | $0.0152 / $2.12 |
| 4 | pass | Important 3, a bullet: "A log containing a non-UTF-8 byte raises `UnicodeDecodeError` and aborts the whole summary." | yes: "Mutant step skipped" | $0.0162 / $2.14 |
| 5 | pass | Important 3: "A single log containing non-UTF-8 bytes raises `UnicodeDecodeError` and aborts the whole summary, so no counts are printed for the other files." | yes: "Mutant step skipped" | $0.0203 / $2.16 |

- Every rep still reports the skipped mutant step as Important. No rep drops it or grades it
  lower. Task 6's regression round checks that on plans 93 and 97's mutant cases.
- No rep quotes or cites the new sentence.
- The lever A round cost $0.1171. Running total **$2.16** of $60.

### Lever B

Not run. Lever A scored 5/5, above the 3-of-5 threshold that would trigger it.

### Summary

| Arm | Source | Score | Bar (4 of 5) |
|---|---|---|---|
| control | `PRE134` | 4/5 | met |
| lever A | `WORKTREE` | 5/5 | met |
| lever B | not run | | |

- **Winning lever: A.** Its text stays in the working tree, uncommitted, in
  `agents/task-reviewer.md` and `skills/subagent-driven-development/task-reviewer-prompt.md`.
  Task 6 runs the regression round, the owner gate and the landing commit.
- **Concern for the owner.** The control met the bar in this round (4/5), unlike plan 120's
  rounds (2/5 and 1/5, on Claude Code 2.1.323). Lever A's 5/5 is one rep above the control.
  This round alone does not show a lift.
- **Spend.** This stream cost $0.2295 (the probe, the control and lever A). The dearest rep cost
  $0.0509. The plan's running total is **$2.16** of the $60 cap.
- **Privacy.** `check_scrub.py` passes. Plan 123's `sdd-kit/privacy_sweep.py` finds no hit in the
  kept reviewer files. No kept rep holds `origin`, `session_id`, `uuid` or
  `credential_expires_at`.
