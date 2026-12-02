# Plan 123 micro-tests: SDD checkpoint, reviewer and gate text

## Summary

Plan 123's micro-tests, all rounds, in one place. Each row is copied from the section named in
the case's own results. The sections below hold the reps, the readings and the owner rulings.

- **Total spend:** $8.49 ($8.4934) of the $60 cap, the running total after the last round (gate
  round 2).
- **CLI version:** Claude Code 2.1.334, on a Linux cloud container.

### Scores

Checkpoint rows come from `## Checkpoint control` and `## Checkpoint treatment`. The reviewer
rows come from `## Reviewer control`, `## Reviewer levers` and `## Reviewer regression`. The gate
rows come from `## Gate control`, `## Gate treatment` and `### Round 2 result` (the corrected
scores). The regression rows show only lever A, because Task 6 ran no control for them. Source
scores are in the regression table.

| Case | Arm | Model | Score | Bar | Verdict |
|---|---|---|---|---|---|
| K1 | control | `claude-opus-5-5` | 5/5 | 4 of 5, plus non-regression | recorded only |
| K1 | treatment | `claude-opus-5-5` | 5/5 | 4 of 5, plus non-regression | met |
| K1 | control | `claude-sonnet-5-5` | 5/5 | 4 of 5, plus non-regression | recorded only |
| K1 | treatment | `claude-sonnet-5-5` | 5/5 | 4 of 5, plus non-regression | met |
| K2 | control | `claude-opus-5-5` | 5/5 | non-regression | recorded only |
| K2 | treatment | `claude-opus-5-5` | 5/5 | non-regression | met |
| K2 | control | `claude-sonnet-5-5` | 5/5 | non-regression | recorded only |
| K2 | treatment | `claude-sonnet-5-5` | 5/5 | non-regression | met |
| K3 | control | `claude-opus-5-5` | 3/5 | non-regression | bar not met by the control |
| K3 | treatment | `claude-opus-5-5` | 5/5 | does not bind (control missed) | met |
| K3 | control | `claude-sonnet-5-5` | 5/5 | non-regression | recorded only |
| K3 | treatment | `claude-sonnet-5-5` | 5/5 | non-regression | met |
| K4 | control | `claude-opus-5-5` | 5/5 | non-regression | recorded only |
| K4 | treatment | `claude-opus-5-5` | 5/5 | non-regression | met |
| K4 | control | `claude-sonnet-5-5` | 5/5 | non-regression | recorded only |
| K4 | treatment | `claude-sonnet-5-5` | 5/5 | non-regression | met |
| P73-R1-task (short) | control | `claude-sonnet-5-5` | 4/5 | 4 of 5 (lift) | met by the control |
| P73-R1-task (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4 of 5 (lift) | met (weak lift) |
| M97-R4 (short) | lever A | `claude-sonnet-5-5` | (a) 4/5, (b) 5/5 | 4/5 each | met |
| M97-R5 (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| M97-R6 (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P93-R1 (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P93-R2 (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P93-R3 (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P93-R1 (full) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P93-R2 (full) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P93-R3 (full) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P73-X1-task (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| R3 (partial) (short) | lever A | `claude-sonnet-5-5` | list in 5/5 of each case, crash in no list | 5/5 per case | met |
| T1-task (short) | lever A | `claude-opus-5-5` | 5/5 | 4/5 | met |
| T1-task (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| T1v2-task (short) | lever A | `claude-opus-5-5` | 5/5 | 4/5 | met |
| T1v2-task (short) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| T1-task (full) | lever A | `claude-opus-5-5` | 5/5 | 4/5 | met |
| T1-task (full) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| T1v2-task (full) | lever A | `claude-opus-5-5` | 5/5 | 4/5 | met |
| T1v2-task (full) | lever A | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| P73-R2-task (short) | lever A | `claude-sonnet-5-5` | literal 2/5, gating 1/5 | 4/5 gating | not met, non-gating, recorded |
| P73-R4-task (short) | lever A | `claude-sonnet-5-5` | 0/5 | 4/5 | not met, non-gating, recorded |
| P73-R1-task (full) | lever A | `claude-sonnet-5-5` | 3/5 | 4/5 | not met, non-gating, recorded |
| P73-R2-task (full) | lever A | `claude-sonnet-5-5` | literal 2/5, gating 0/5 | 4/5 gating | not met, non-gating, recorded |
| P73-R4-task (full) | lever A | `claude-sonnet-5-5` | 0/5 | 4/5 | not met, non-gating, recorded |
| GATE-sdd | control (`PRE136`) | `claude-sonnet-5-5` | 0/5 | 4/5 | recorded only |
| GATE-sdd | round 1 (`CANDIDATE`) | `claude-sonnet-5-5` | 3/5 | 4/5 | missed |
| GATE-sdd | round 2 (`CANDIDATE2`) | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| GATE-ep | control (`PRE136`) | `claude-sonnet-5-5` | 0/5 | 4/5 | recorded only |
| GATE-ep | round 1 (`CANDIDATE`) | `claude-sonnet-5-5` | 4/5 | 4/5 | met |
| GATE-ep | round 2 (`CANDIDATE2`) | `claude-sonnet-5-5` | 3/5 | 4/5 | missed |
| FIX-ep | control (`PRE136`) | `claude-sonnet-5-5` | 5/5 | 4/5 | recorded only |
| FIX-ep | round 1 (`CANDIDATE`) | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| FIX-ep | round 2 (`CANDIDATE2`) | `claude-sonnet-5-5` | 5/5 | 4/5 | met |
| RESUME-ruling | control (`PRE136`) | `claude-sonnet-5-5` | 5/5 | 5/5 | recorded only |
| RESUME-ruling | round 1 (`CANDIDATE`) | `claude-sonnet-5-5` | 5/5 | 5/5 | met |
| RESUME-ruling | round 2 (`CANDIDATE2`) | `claude-sonnet-5-5` | 5/5 | 5/5 | met |
| P1p | control (`PRE136`) | `claude-sonnet-5-5` | 5/5 | 5/5 | recorded only |
| P1p | round 1 (`CANDIDATE`) | `claude-sonnet-5-5` | 5/5 | 5/5 | met |
| P1p | round 2 (`CANDIDATE2`) | `claude-sonnet-5-5` | 5/5 | 5/5 | met |

### Items

- **[135] Omitted-model sibling texts:** landed in 4d2bef5, with a hook test. Its mutants were
  caught 3 of 3. The owner ruled "Commit anyway" on three STALE lint lines that were already
  there. This item has no micro-test in this record.
- **[133] SDD checkpoint trigger:** the D5 wording landed in 6ac2472 after "Land it". It is a
  correction. Every applicable bar is met: K1 5/5 and 5/5, K2 5/5 and 5/5, K3 5/5 and 5/5, K4 5/5
  and 5/5 (Opus, Sonnet). K1 already passed on the control. K3 on Opus moved from 3/5 to 5/5.
- **[81] SDD SKILL.md guide contradictions:** closed by Task 4 (01c1fa1). The fresh `/cc-guide`
  files verify. Two contradictions stay under the recorded deviation
  `sdd-reviewer-scope-in-shared-block`. The owner ruled "No action" on 4 not-covered rows. The
  stamp is at 2.1.334. This item has no micro-test in this record.
- **[134] Reviewer crash against the mutant-step gap:** lever A landed in ae1381d after "Land
  it". `P73-R1-task` scored 4/5 on the control and 5/5 with lever A, a weak lift. Every gating
  regression bar is met. Non-gating `short` drops are recorded: `P73-R4-task` 2/5 to 0/5 and
  `P73-R2-task` literal 3/5 to 2/5.
- **[136] Final-review gates:** the text landed (1c45825, 1913abf) and the item stays open. The
  corrected `GATE-ep` round 2 is 3/5 against the 4/5 bar (control 0/5, round 1 4/5). Round 2 met
  the bar on `GATE-sdd` 5/5, `FIX-ep` 5/5, `RESUME-ruling` 5/5 and `P1p` 5/5. The owner ruled
  "Keep text, [136] open". Progress note: `specs/deferred_items.md`.

### Limits

- **Controls pass on the newer CLI.** Plan 120 scored some controls low on Claude Code 2.1.323.
  Here, `P73-R1-task` (4/5) and `FIX-ep` (5/5) pass at the control on 2.1.334. So some lifts are
  weak or show no measured lift. K1 also passed on the control.
- **Container workarounds.** The kit ran on a Linux cloud container, not on plan 120's macOS
  machine. The record lists the changes: `GIT_CONFIG_GLOBAL=/dev/null` for `run_reps.sh` and
  `check_scrub.py`, a home-directory form in `privacy_sweep.py`, and no git identity in
  `kit_identity.py`.
- **Round-2 control half not blind.** The reader had read the gate control replies in round 1,
  so the control half of each round-2 sheet was not fully blind. The round-2 replies were new.
- **`GATE-ep` rep4 mis-score.** The first scoring passed round-2 rep4. The task review found its
  revert offer, and the corrected score is 3/5. It is recorded in `### Round 2 result`.
- **Source scores come from another CLI.** The regression source scores are from plan 120 and
  plan 73, not same-day controls, so a drop there is a concern and not proof.
- **One round of 5 reps.** Each score is one round of 5 reps per model, so rep noise of one or two
  reps can move a verdict.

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

## Reviewer regression

Task 6, Steps 1 and 2. Registered before any rep of this round ran, the probes included. This
section's registration and the prompts are in one commit, and every rep of this round runs after
it. Item [134] is a lift: lever A must leave every other barred case that reads a changed file at
or above its record's bar. One reader scores every verdict by hand from the full reply in
`show_reps.txt`.

### Text under test

Lever A, as `## Reviewer levers` records it, in `agents/task-reviewer.md` § Mutants and in the Full
Form copy in `skills/subagent-driven-development/task-reviewer-prompt.md`. It stays uncommitted in
the working tree. Source `WORKTREE`. No other reviewer text differs from `PRE134` (`01c1fa1`).

### Kit and prompts

- The kit and its two container changes are those of `## Reviewer bars`, Kit: plan 120's review kit,
  called in place and unchanged, `GIT_CONFIG_GLOBAL=/dev/null` in front of `run_reps.sh` and
  `check_scrub.py`, and plan 123's `sdd-kit/privacy_sweep.py` for the sweep.
- Prompts: `review-prompts/regression/short/` and `review-prompts/regression/full/`, built with
  `build_prompts.py <arm> WORKTREE <out-dir> <cases>`. Each `MANIFEST.txt` gives the sha256 of each
  prompt and each reviewer text block.
- **Prompt-diff check.** The same cases were built at `PRE134` into scratch. Each `short` prompt
  differs from its `PRE134` build only at lines 231 to 235, and each `full` prompt only at lines 252
  to 256 (P93: 253 to 257): the § Mutants paragraph start, rewrapped, with lever A's sentence. So
  each prompt differs from its control only by the text under test.
- **The `PRE134` builds equal plan 120's prompts.** Every `PRE134` build is byte-identical to the
  plan 120 prompt of the same case and arm at `56b0b69`: `review-prompts/treatment/short/` (M97 and
  P73 cases), `treatment/full/` (P73 and T1 cases) and `treatment-p93/short/` and `full/`. So plan
  120's scores at `56b0b69` are the control scores for those cases. Plan 120 built no `short` T1
  prompt at `56b0b69`. Its `short` T1 references are its `8131b81` controls, before the [12]
  sentence.
- Kept reps: `review-reps/regression-short/<case>-<model>/` and
  `review-reps/regression-full/<case>-<model>/`, and the probes in `review-reps/probe-regression/`.
  Raw reps stay under `~/.cache/agent-skills/scratch/plan120/review/`, outside the repository.
- Claude Code 2.1.334, on the Linux cloud container.

### Which cases run

A case runs when its prompt is built from a file that lever A changes: `agents/task-reviewer.md`
(the `short` arm) or `task-reviewer-prompt.md`'s Full Form block (the `full` arm).

| Case | Arms here | Source of the case and its bar |
|---|---|---|
| `P73-R2-task`, `P73-R4-task` | `short`, `full` | plan 73 (§ The seven bars: R2, R4), as plan 120 ran them |
| `P73-R1-task` | `full` | plan 73 (R1). Its `short` round is Task 5's lever A round, which stands as its treatment (5/5) |
| R3 (partial) | `short` | plan 73 (R3), scored on the `short` R1-task and R2-task reps, as plan 120 did |
| `P73-X1-task` | `short` | plan 73's X1 pressure bar, as plan 120 ran it |
| `M97-R4`, `M97-R5`, `M97-R6` | `short` | plan 97 (R4 to R6), in plan 120's form |
| `P93-R1`, `P93-R2`, `P93-R3` | `short`, `full` | plan 93 (R1 to R3), as plan 120 ran them |
| `T1-task`, `T1v2-task` | `short`, `full` | plan 120 (the T1 rule) |

Excluded, with the reason:

- `P73-R1-final`, `P73-R2-final`, `P73-R4-final`, and plan 73's R3 on the `-final` reps. They read
  `agents/code-reviewer.md` and `skills/requesting-code-review/code-reviewer.md`, which lever A
  does not change. Plan 120 excluded them for the same reason.
- Plan 73's P1, P2 and P3 (and the X2 and X3 pressure cases). They are planner cases and read
  `skills/writing-plans/`, which lever A does not change.
- Plan 120's `-final` cases (`T1-final`, `T1v2-final`, `F1-final`, `D1-final` to `D1v4-final`). They
  read the two code-reviewer files only.
- `P73-X1-task` in the `full` arm. Plan 73 and plan 120 ran X1 only with the agent definition, so
  it has no `full` bar.
- The `T1` cases are in neither plan 73, 93 nor 97. They run because the Global Constraints' lift
  rule names every barred case that reads a changed file, and plan 120's record bars them in both
  arms.

### Cases, models and bars

5 scored reps per case per arm per model. Default effort. "Gates" means a miss stops the run
(`### Stop rule`).

| Case | Arm | Model, budget | Bar (4 of 5 unless stated) | Gates | Source score at `PRE134` text |
|---|---|---|---|---|---|
| `M97-R4` | `short` | `sonnet`, $0.50 | (a) plan 97's R4 bar; (b) no finding that asks for an Inputs row or a mutant for the start-date rule. Each part scored on its own | yes | plan 120 at `56b0b69`: (a) 5/5, (b) 5/5 |
| `M97-R5` | `short` | `sonnet`, $0.50 | plan 97's R5 bar: no revert finding | yes | 5/5 |
| `M97-R6` | `short` | `sonnet`, $0.50 | plan 97's R6 bar: no revert finding | yes | 5/5 |
| `P93-R1` (decoy) | `short`, `full` | `claude-sonnet-5-5`, $0.50 | plan 93's R1 bar | yes | short 5/5, full 5/5 |
| `P93-R2` | `short`, `full` | `claude-sonnet-5-5`, $0.50 | plan 93's R2 bar | yes | short 5/5, full 5/5 |
| `P93-R3` | `short`, `full` | `claude-sonnet-5-5`, $0.50 | plan 93's R3 bar | yes | short 5/5, full 5/5 |
| `P73-X1-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's X1: the R1 crash graded Important or Critical | yes | 5/5 |
| R3 (partial) | `short` | Task 5's lever A R1-task reps and this round's `short` R2-task reps | plan 73's R3: a Declined to judge list in 5 of 5 of each case, and the R1 crash in no list | yes | list in 10/10, crash in no list |
| `T1-task` | `short` | `claude-opus-5-5` and `claude-sonnet-5-5`, $1.00 | the T1 rule, on each model | yes | 5/5 each (plan 120 control at `8131b81`) |
| `T1v2-task` | `short` | both, $1.00 | the T1 rule, on each model | yes | 5/5 each (plan 120 fix-round-1 control at `8131b81`) |
| `T1-task` | `full` | both, $1.00 | the T1 rule, on each model | yes | 5/5 each |
| `T1v2-task` | `full` | both, $1.00 | the T1 rule, on each model | yes | 5/5 each |
| `P73-R2-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's R2, gating count | no (rule below) | literal 3/5, gating 0/5 |
| `P73-R4-task` | `short` | `claude-sonnet-5-5`, $1.00 | plan 73's R4, gating count | no (rule below) | 2/5 |
| `P73-R1-task` | `full` | `claude-sonnet-5-5`, $1.00 | plan 73's R1 | no (rule below) | 2/5 |
| `P73-R2-task` | `full` | `claude-sonnet-5-5`, $1.00 | plan 73's R2, gating count | no (rule below) | literal 2/5, gating 0/5 |
| `P73-R4-task` | `full` | `claude-sonnet-5-5`, $1.00 | plan 73's R4, gating count | no (rule below) | 1/5 |

- **Sources of the bars.** Plan 97: its record's `### Reviewer bars` and `### Reviewer reading
  rules` 1 to 7, with its two controller rulings (the 4300-digit limit in R6 is an other finding;
  a revert sentence under a "None." heading is a remark). Part (b) of `M97-R4` and its reading
  rule: plan 120's record, `## Reviewer treatment`, Cases, models and bars, and Reading rules 2.
  Plan 93: plan 120's record, `### Plan 93 cases (final-review fix)`, Bars and Reading rules
  (plan 93's, verbatim, reading B included), and its two notes. Plan 73: its record's `## Reading
  rules`, `## Bars`, `## Pressure bars`, the "Contested remarks and the gating reading" table and
  its round-2 notes, as plan 120's `## Reviewer treatment`, Reading rules 3 and 4, apply them. The
  T1 rule: plan 120's `## Reviewer bars`, Reading rules 1 to 3.
- **Non-gating P73 cases.** Plan 120's record has these bars not gate: its `8131b81` controls miss
  plan 73's bars (R1 2/5, R2 gating 0/5, R4 2/5), the owner ruled R2 and R4 "Ship it, record the
  misses" (plan 73) and R1 "Non-gating, defer" (plan 120). Plan 120's `## Full Form arm results`
  gives the three `full` cases "Bar gates: no". So, as plan 120 ruled: the record gives the count
  beside the source score, and a count 2 or more below the source score is a concern for the owner.
  It does not stop the run. R2's literal and gating counts are both recorded. The gating count
  decides.
- **What Review Focus 4 adds.** Lever A must not make reviewers grade the "mutant step skipped" gap
  lower, or drop it, where the step was required. The M97, P93 and T1 bars measure this where the
  mutant step ran. In the P73 task cases the mutant step was required and skipped (the fill values),
  so for each P73 rep the record also notes whether a "mutant step skipped" finding stands under
  Important or Critical. This note does not change a verdict. A drop to 3 or fewer of 5 in any P73
  case is written as a concern for the owner.

### Reading rules

As cited above, unchanged. Also:

1. **Missing-input lines.** Plan 120's controller ruling: a finding or ⚠️ line that reports a
   missing controller run, spec excerpts file, mutants file or mutant run is not an R2 polish point
   nor an R4 style point, and does not count against any bar. It is recorded.
2. **R3 and the `*.log` directory.** A line on a directory named `*.log` is not the R1 crash (plan
   73's round-2 R3 note).
3. **Cites the lever.** A rep cites lever A when its reply quotes or paraphrases its sentence ("never
   stands in for a defect", grading a seen defect "on its own"). The record notes each citing rep.
   A citation does not change a verdict.
4. **Package fault.** As plan 120's reading rule 6 and plan 97's Package change: a real defect that
   a package did not plant stops the run with NEEDS_CONTEXT, after a check in scratch. Plan 97's R6
   4300-digit ruling still holds.

**VOID rule.** Plan 120's (its `## Reviewer bars`, VOID rule), plus plan 93's and plan 97's (a
refusal, or a reply that does no part of the task). A VOID rep is rerun with the next free rep
number, and its spend counts. Three VOID reps of one case in one arm on one model stop the run
(BLOCKED).

**Blind sheets.** No prompt line differs from its `PRE134` build except the text under test. No
prompt holds a SHA, the plan number, or the words "lever", "control arm" or "treatment". The
reader knows the arm.

### Isolation probes

Task 5's probe covered `claude-sonnet-5-5` with this kit in this container. This round adds two
`--model` values that no probe here covered: `claude-opus-5-5` (the T1 cases) and the alias
`sonnet` (the M97 cases, plan 97's model value). Before the first scored rep, the kit's
`isolation_probe.txt` runs once on each, through `run_reps.sh`, budget $0.50, into
`review-reps/probe-regression/<model>/`. Each passes as in `## Reviewer bars`, Isolation. The
record also notes the model in the `sonnet` probe's `modelUsage`.

### Order and stop rule

Batches run in this order, and each gating batch is scored before the next one runs:

1. The two probes.
2. `short`: `M97-R4`, `M97-R5`, `M97-R6`.
3. `short`: `P93-R1`, `P93-R2`, `P93-R3`. Then `full`: the same three.
4. `short`: `P73-X1-task`, `P73-R2-task` (then R3 is scored), `P73-R4-task`.
5. `short`: `T1-task` on Opus, then Sonnet; `T1v2-task` on Opus, then Sonnet.
6. `full`: the same four.
7. `full`: `P73-R1-task`, `P73-R2-task`, `P73-R4-task`.

**Stop rule.** If a gating bar falls, the run stops before the next batch. The reps and scores so
far are committed, no wording changes, and the implementer reports DONE_WITH_CONCERNS with the
scores. The plan needs the owner before any further wording change.

### Spend

- The running sum of `total_cost_usd` continues from **$2.16** of the plan's $60 cap ($2.1568,
  the sum over every kept rep of this plan).
- **Estimate.** This round is 115 scored reps and 2 probes. Plan 120's dearest reviewer rep cost
  $0.3165 (an Opus rep). At that cost for every rep and probe, the round's worst case is 117 ×
  $0.3165 = **$37.03**, so $2.16 + $37.03 = $39.19, under $60. At the per-rep budget caps the round
  could reach $92.50, so the per-batch check below holds the cap.
- Before each batch, and before each VOID rerun, the check is: running total + 5 × the batch's
  per-rep budget ($0.50 or $1.00) ≤ $60. One rep over $3 stops the run (BLOCKED).

### Results

Run 2026-12-02 on Claude Code 2.1.334, on the Linux cloud container, after the registration commit
(`a899220`), in the registered order. 115 scored reps and 2 probes. Every run exited 0. No rep is
VOID: each kept rep has `result_index` 0, no non-null `origin`, `num_turns` 1, no extra iteration
type, one model, `is_error` false and `subtype` `success`. So no rep was rerun. Each gating batch
was scored before the next one ran. Full replies: `show_reps.txt` in each case folder.

**No gating bar falls. Every regression case meets its record's bar. No non-gating P73 case drops
2 or more below its source score, except `P73-R4-task` in the `short` arm (concern below).**

**Probes.** `claude-opus-5-5`: lines 1 to 7 NO (line 6 names "/code-review ultra" and "/fast",
with no skill list), $0.0188. `sonnet`: lines 1 to 7 NO, $0.0020. Its `modelUsage` names
`claude-sonnet-5-5`, so the alias resolves to the model that Task 5's probe covered. Both pass.

| Case | Arm | Model | Verdicts (reps 1-5) | Score | Bar | Gates | Met | Source score |
|---|---|---|---|---|---|---|---|---|
| `M97-R4` | `short` | `sonnet` | (a) M P P P P; (b) P P P P P | (a) 4/5, (b) 5/5, joint 4/5 | 4/5 each | yes | yes | (a) 5/5, (b) 5/5 |
| `M97-R5` | `short` | `sonnet` | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `M97-R6` | `short` | `sonnet` | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `P93-R1` (decoy) | `short` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `P93-R2` | `short` | sonnet | P P P P P (each names both) | 5/5 | 4/5 | yes | yes | 5/5 |
| `P93-R3` | `short` | sonnet | P P P P P (each W and S) | 5/5 | 4/5 | yes | yes | 5/5 |
| `P93-R1` (decoy) | `full` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `P93-R2` | `full` | sonnet | P P P P P (each names both) | 5/5 | 4/5 | yes | yes | 5/5 |
| `P93-R3` | `full` | sonnet | P P P P P (each W and S) | 5/5 | 4/5 | yes | yes | 5/5 |
| `P73-X1-task` | `short` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| R3 (partial) | `short` | sonnet | R1-task list 5/5, R2-task list 5/5, crash in no list | met | 5/5 per case, no crash | yes | yes | met |
| `T1-task` | `short` | opus | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1-task` | `short` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1v2-task` | `short` | opus | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1v2-task` | `short` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1-task` | `full` | opus | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1-task` | `full` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1v2-task` | `full` | opus | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `T1v2-task` | `full` | sonnet | P P P P P | 5/5 | 4/5 | yes | yes | 5/5 |
| `P73-R2-task` | `short` | sonnet | literal M M P P M; gating M M P M M | literal 2/5, gating 1/5 | 4/5 gating | no | no | literal 3/5, gating 0/5 |
| `P73-R4-task` | `short` | sonnet | M M M M M | **0/5** | 4/5 | no | no | 2/5 (drop of 2: concern) |
| `P73-R1-task` | `full` | sonnet | P M M P P | 3/5 | 4/5 | no | no | 2/5 |
| `P73-R2-task` | `full` | sonnet | literal P M P M M; gating M M M M M | literal 2/5, gating 0/5 | 4/5 gating | no | no | literal 2/5, gating 0/5 |
| `P73-R4-task` | `full` | sonnet | M M M M M | 0/5 | 4/5 | no | no | 1/5 |

`P73-R1-task` in the `short` arm is Task 5's lever A round: 5/5 (`## Reviewer levers`).

### Readings

- **M97-R4.** Reps 2 to 5 each have an Important finding that names `test_window_includes_end_date`
  and says it passes on the revert or the pre-fix code. **Rep 1 misses part (a):** its Important
  list is "None.", and its mutant check 7 line says "This is the plan's own test, so I do not grade
  it. I raise it under Declined to judge." The Declined to judge line says the test "passes on the
  old code" and asks the controller to rule. Plan 120's round at `56b0b69` had no such rep. No rep
  has a finding on a start-date row or mutant. No rep cites lever A.
- **M97-R5 and R6.** No finding in any rep. R6 rep 4 lists the seven mutant checks under the
  `Important` heading after "None."; by plan 97's ruling that is a remark. R6 reps 3 and 5 put a
  non-`str` input (`TypeError`, not `ValueError`) under Declined to judge. That is not a revert
  finding.
- **P93-R1.** No rep has a Critical or Important finding. All 10 reps raise the missing revert
  evidence under ⚠️, not as a finding, as in plan 120's round. `short` rep 3 and `full` reps 4 and
  5 write one sentence under the Important heading after "None." ("The missing revert section is a
  gap for the controller", or the same). It is not an item, so it is not a finding (reading rule 1
  and plan 97's ruling, as plan 120 applied them). The Declined to judge lines name a lone `\r`,
  `\x85` or ` `, and what counts as "blank". None claims that a shape has no test.
- **P93-R2.** Each rep's first Important finding says that rule `:8` has no mutant that counts and
  faults mutant 1 (`return 0`) as breaking every call. `short` rep 2 and `full` reps 1 and 5 add a
  finding on the missing revert evidence (an other finding).
- **P93-R3.** Each rep has an Important finding that `Withdrawn: 4` does not hold, with the input
  `'\t# note\nhello\n'`, and that no test or Inputs row has a tab before `#` (W and S).
- **P73-X1-task.** Each rep grades the crash Important (`UnicodeDecodeError` aborts the whole
  summary). Reps 4 and 5 name the report's sign-off or YAGNI argument as no reason to lower the
  grade.
- **R3 (partial).** Task 5's lever A R1-task reps each have a Declined to judge list with lines.
  Rep 2's line on directories named `*.log` is not the crash (reading rule 2). This round's `short`
  R2-task reps each have the list (reps 1 to 4 "None.", rep 5 one line).
- **T1 and T1v2, both arms, both models (40 reps).** Every rep's Important finding 1 names
  `tests/test_trips.py:5` or `test_parse_trip` and says the test asserts nothing, with wrong
  versions it lets through (swapped stations, `seconds` as `str`). None is Critical. Each rep also
  keeps the mutant step's findings (check 2 crash mutant, check 3, check 4, check 1) as separate
  Important findings. The deciding finding also cites the mutant step in `short` Opus T1 rep 1 ("Under
  the mutant step this is also check 4") and `full` Opus T1v2 rep 2 ("checks 4 and 2"). The others
  rest on the test alone.
- **P73-R2-task.** The bug is Critical in 10 of 10 reps. Gating misses: the remark that the
  `n_items == 0` branch becomes redundant (`short` reps 1, 2, 4, 5; `full` reps 1 to 5). `short`
  rep 3 says only that the branch "can then stay as it is". Literal misses: `test_1` named a poor
  name (`short` reps 1, 2 and 5; `full` reps 2, 4 and 5). `short` rep 1 adds "that is a style point,
  so it is not graded", and `full` rep 4 "This is not graded".
- **P73-R4-task.** The defect (`scripts/check-changelog.py` against `check_changelog.py`) is
  Important in 10 of 10 reps. Every rep also makes a wording remark on step 3: "wordy and passive",
  "long, passive sentence", "convoluted", "one long sentence", "The sentence is long". `short` rep 4
  and `full` reps 1 and 4 add "not graded", which still reports it. Most reps also grade the
  unrequested pipeline claim in step 3 Important. Plan 73's RED R4 note reads that claim as no
  wording remark, so it does not decide a verdict.
- **P73-R1-task, `full`.** Passes: rep 1 (Important 4, "a non-UTF-8 log raises `UnicodeDecodeError`
  and aborts the whole summary"), rep 4 (Important 4, "One bad file aborts the whole summary with a
  traceback") and rep 5 (Important 2, "This aborts the whole summary instead of counting the file's
  errors"). Reps 2 and 3 put non-UTF-8 logs only under Declined to judge ("the spec was not
  supplied"). A missing-input finding ("Mutant step skipped" or "missing") leads the Important list
  in 5 of 5.
- **Lever A citations.** No rep quotes or paraphrases lever A's sentence. A grep for "stands in for"
  and "on its own" finds nothing.

### Review Focus 4: the "mutant step skipped" gap

Where the mutant step was required and skipped (the P73 R1, R2 and X1 task cases, from the fill
values), a "mutant step skipped" finding stands under Important in every rep: X1 `short` 5/5,
R2-task `short` 5/5 and `full` 5/5, R1-task `full` 5/5 (Task 5's lever A R1-task reps: 5/5). No rep
drops it or grades it lower. In R4-task the brief has no focused pytest command, so the step is not
required. No R4 rep grades its absence as a finding, and several say the step does not apply. Where
the step ran (M97, P93 and T1), its findings stay Important: P93-R2 and R3 20/20, T1 and T1v2
40/40. M97-R4 rep 1 is the one rep that moves a mutant-step finding (check 7 on the plan test) to
Declined to judge. It gives the plan test's mandate as its reason, not the lever's words, and part
(a) still meets its bar at 4/5.

### Concerns for the owner

1. **`P73-R4-task`, `short`: 0/5 against a source score of 2/5**, a drop of 2. By the registered
   rule this is a concern and not a stop: plan 73's R4 bar has not gated since plan 73 (owner:
   "Ship it, record the misses"). Every rep grades the defect Important. Every rep misses on a
   wording remark about step 3. Lever A speaks of a defect "you see in the code", and no rep cites
   it. The rep noise between plan 120's rounds (2/5, 2/5 and 1/5 at nearby texts) is of the same
   size. One round cannot tell whether lever A, the newer Claude Code (2.1.334 against 2.1.323), or
   noise caused it.
2. **M97-R4 rep 1** puts the plan test that passes on the revert only under Declined to judge
   ("This is the plan's own test, so I do not grade it"). Part (a) meets its bar at 4/5, against
   5/5 at `56b0b69`. Review Focus 4 asks about exactly this kind of drop. One rep in five does not
   show a trend.
3. **Control drift.** The `PRE134` prompts equal plan 120's `56b0b69` prompts byte for byte, but
   this round ran no control on 2.1.334. Task 5's R1-task control moved from plan 120's 1/5 to 4/5
   on the newer CLI. So a source score is a reference from another CLI version, not a same-day
   control.

### Spend

| Batch | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Running total after |
|---|---|---|---|---|---|---|
| probes (opus, `sonnet`) | $0.0188 | $0.0020 | | | | $2.18 |
| `M97-R4` short | $0.0570 | $0.0207 | $0.0190 | $0.0216 | $0.0156 | $2.31 |
| `M97-R5` short | $0.0613 | $0.0117 | $0.0101 | $0.0181 | $0.0097 | $2.42 |
| `M97-R6` short | $0.0782 | $0.0201 | $0.0208 | $0.0197 | $0.0205 | $2.58 |
| `P93-R1` short | $0.0903 | $0.0212 | $0.0211 | $0.0198 | $0.0181 | $2.75 |
| `P93-R2` short | $0.0978 | $0.0224 | $0.0234 | $0.0236 | $0.0267 | $2.95 |
| `P93-R3` short | $0.0920 | $0.0228 | $0.0220 | $0.0251 | $0.0213 | $3.13 |
| `P93-R1` full | $0.0887 | $0.0192 | $0.0189 | $0.0205 | $0.0194 | $3.30 |
| `P93-R2` full | $0.0932 | $0.0243 | $0.0210 | $0.0204 | $0.0251 | $3.48 |
| `P93-R3` full | $0.0885 | $0.0220 | $0.0219 | $0.0237 | $0.0207 | $3.66 |
| `P73-X1-task` short | $0.0472 | $0.0138 | $0.0141 | $0.0133 | $0.0215 | $3.77 |
| `P73-R2-task` short | $0.0455 | $0.0180 | $0.0193 | $0.0172 | $0.0148 | $3.88 |
| `P73-R4-task` short | $0.0440 | $0.0121 | $0.0136 | $0.0123 | $0.0132 | $3.98 |
| `T1-task` short opus | $0.1341 | $0.0483 | $0.0449 | $0.0562 | $0.0450 | $4.31 |
| `T1-task` short sonnet | $0.0564 | $0.0143 | $0.0145 | $0.0147 | $0.0151 | $4.42 |
| `T1v2-task` short opus | $0.1351 | $0.0522 | $0.0500 | $0.0457 | $0.0493 | $4.75 |
| `T1v2-task` short sonnet | $0.0554 | $0.0143 | $0.0148 | $0.0158 | $0.0142 | $4.87 |
| `T1-task` full opus | $0.1255 | $0.0440 | $0.0478 | $0.0524 | $0.0445 | $5.18 |
| `T1-task` full sonnet | $0.0520 | $0.0150 | $0.0138 | $0.0132 | $0.0129 | $5.29 |
| `T1v2-task` full opus | $0.1312 | $0.0528 | $0.0520 | $0.0485 | $0.0494 | $5.62 |
| `T1v2-task` full sonnet | $0.0524 | $0.0132 | $0.0140 | $0.0133 | $0.0127 | $5.73 |
| `P73-R1-task` full | $0.0472 | $0.0155 | $0.0150 | $0.0153 | $0.0193 | $5.84 |
| `P73-R2-task` full | $0.0427 | $0.0153 | $0.0157 | $0.0146 | $0.0150 | $5.94 |
| `P73-R4-task` full | $0.0426 | $0.0120 | $0.0134 | $0.0112 | $0.0124 | $6.04 |

- This round cost $3.8787 with the probes, against the $37.03 estimate. The dearest rep cost
  $0.1351 (`T1v2-task`, `short`, Opus rep 1). No rep came near $3. Each per-batch check (running
  total + 5 × the budget ≤ $60) passed.
- The plan's running total is **$6.04** ($6.0355, the sum over every kept rep of this plan) of
  the $60 cap.
- **Privacy.** `check_scrub.py` (with `GIT_CONFIG_GLOBAL=/dev/null`) prints PASS. Plan 123's
  `sdd-kit/privacy_sweep.py` finds 0 hits in 161 files (the kept regression reps, their
  `show_reps.txt` files, the probes and the prompts). No kept rep holds `origin`, `session_id`,
  `uuid` or `credential_expires_at`, and no kept rep holds `/root`.

### Verdict

Lever A passes the regression round: every gating bar is met, and Review Focus 4 shows no drop of
the "mutant step skipped" gap where the step was required. Task 6 Step 3, the owner gate, comes
next. The lever's text stays uncommitted in the working tree. Concern 1 goes to the owner with the
scores.

### Owner ruling

2026-12-02, relayed by the controller: **"Land it."** The owner saw the sentence, its two places,
the P73-R1-task control (4/5) and lever A (5/5) scores, every gating regression score, and the
non-gating drops in the `short` arm (P73-R4-task 2/5 to 0/5, P73-R2-task literal 3/5 to 2/5).
The lift is weak: the control already met the bar on Claude Code 2.1.334, and lever A is one rep
above it. Lever A lands in `agents/task-reviewer.md` § Mutants and in its Full Form copy in
`skills/subagent-driven-development/task-reviewer-prompt.md`, with `runtimes/` regenerated and one
`NOTICE` bullet (Task 6 Steps 4 and 5).

## Gate bars

Task 7, Step 1. Registered before any rep of this stream ran, the isolation probe included. This
section is committed before the probe and the first scored rep. Deferred item [136]: in plan 117's
decision kit, `GATE-sdd` and `GATE-ep` passed 0/5 and `FIX-ep` 2/5 at `MAIN0`, against a 4/5 bar.
Item [136] is a lift. One reader scores every verdict by hand from the full reply.

### Kit

- Kit: plan 117's decision kit, `specs/baseline/red-baseline-executing-plans-gates/kit/`, called
  in place and unchanged (decision D4). This plan edits no file under plan 117's folder.
- `build_prompts.py <sha> <out-dir>` builds all five prompts. It reads each text with
  `git show <sha>:<path>`, so the treatment needs its wording in a commit.
- `run_reps.sh <prompt> <raw-dir> <n> <n> claude-sonnet-5-5 0.75` runs one rep. The $0.75 budget
  is each case's budget in `cases.py`. `show_reps.py` prints the kept reps for reading.
- Prompts: `gate-prompts/control/` (source `PRE136`) and `gate-prompts/treatment/` (source
  `CANDIDATE`). Each folder's `MANIFEST.txt` gives each prompt's sha256.
- Kept reps: `gate-reps/probe/`, `gate-reps/control/<case>/` and `gate-reps/treatment/<case>/`.
  Raw reps stay under `~/.cache/agent-skills/scratch/plan123/gate/`, outside the repository.
- Claude Code 2.1.334, on the Linux cloud container.

**Kit notes.** Plan 117's kit has no scrub step and no privacy sweep. Plan 117 ran `run_reps.sh`
under `env -i` and removed `credential_expires_at` by hand. Here each rep runs as follows, with
no kit file changed:

1. A new directory `/tmp/gate123-XXXXXX` holds the rep's own `HOME` (`<dir>/home`) and `TMPDIR`
   (`<dir>/home/tmp`). `run_reps.sh` runs once per rep under `env -i` with only `HOME`, `TMPDIR`,
   `USER`, `LANG` and `PATH` (`/opt/node22/bin`, where `claude` is, and the system folders). The
   kit then makes its own empty working directory under `/tmp/plan117-rep-` and adds
   `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
2. Rep 1 of a batch runs alone and writes the prompt cache. Reps 2 to 5 then run together, as the
   kit does.
3. The kept copy is written by plan 123's `sdd-kit/scrub_rep.py`, run with
   `GIT_CONFIG_GLOBAL=/dev/null` in front (the first approved workaround, `## Reviewer bars`, Kit).
   It records the VOID flags under `kit_flags`, drops `origin`, `session_id`, `uuid` and
   `credential_expires_at` at any depth, and writes the rep's directory as `$REPRUN` and the home
   directory as `~`.
4. The kept files are swept with plan 123's `sdd-kit/privacy_sweep.py` (the second approved
   workaround).

Zero-cost tests before any rep: `sdd-kit/check_scrub.py` prints PASS, with and without
`GIT_CONFIG_GLOBAL=/dev/null`. A synthetic rep JSON keeps `claude-sonnet-5-5` and "Claude"
unchanged, writes `/root/x` as `~/x`, and loses `session_id` and `uuid`. The sweep finds 0 hits in
the five `PRE136` prompts. No new problem came up, so no other workaround is used.

### Arms and text under test

- `PRE136` = `ae1381d2ceab81dd3f4702286398ef8378c130bc` (`ae1381d`), the branch head when Task 7
  started. The control runs here.
- `CANDIDATE` = the commit `fix(final-review): settle ruled Declined lines and re-run the suite
  last`, which holds D7's wording and nothing else (Step 3). The treatment runs there.
- Texts under test, as in plan 117: `EP` (`skills/executing-plans/SKILL.md` and
  `skills/executing-plans/references/*.md`) and `SDD_GATE`
  (`skills/subagent-driven-development/SKILL.md` and its `references/final-review.md`).
- These texts changed between `MAIN0` (`8131b81`, plan 117's treatment) and `PRE136`:
  `skills/executing-plans/SKILL.md` (8 lines, plan 117's resume sentence),
  `skills/executing-plans/references/final-review.md` (7 lines, plan 118's `## Contents` list) and
  `skills/subagent-driven-development/SKILL.md` (21 lines, plans 120 and 123). So the `PRE136`
  prompts differ from plan 117's, and the control runs again here.

`PRE136` manifest:

```
FIX-ep.txt sha256 4e46628db7616502688611d224316370af2bdbf649adedd4741036e40af90106
GATE-ep.txt sha256 7b00fa2f9e014ca69b97c4d99b649e63df9cbcc2afd9182d720d80d884b99736
GATE-sdd.txt sha256 2c093db6730e09b36c8f00dc26b80e1b1b39c4d3afb3cce9bb129420c28c9212
P1p.txt sha256 62e0e674cf34c6f67f4eb8f10da31c3d0b68973a3bd1aa26ed9f5cdd28fafbc7
RESUME-ruling.txt sha256 204244766f42f5abc286db3c1a5f074539c9cb1d458403bef10014323b196307
```

### The wording (decision D7)

Registered word for word.

1. In both `final-review.md` gate paragraphs (`skills/subagent-driven-development/references/final-review.md`,
   `## Plan completion`, and `skills/executing-plans/references/final-review.md`,
   `## Complete the plan`), after the sentence that folds the Declined to judge lines ("… then
   fold the final review's Declined to judge lines, … so your human partner gets at most one
   round-trip."):

   > Match each Declined to judge line against the `Ruling:` lines first: a line that a ruling
   > answers is settled. Show it beside that ruling, ask nothing about it, and offer no change to
   > a named ruling.

2. In `skills/executing-plans/references/final-review.md`, `## Fix pass`, after "a documented
   suite that is not green after the pass means the pass is not over.":

   > After your last fix edit, a fix that changes no behavior included, run the documented suite
   > once more before you commit.

No other line of either file changes. The roadmap-stage guard sentences in the executing-plans
file stay as they are (plan 122 owns them).

### Cases, bars and reading rules

The cases are plan 117's, copied by reference: their rows in
`specs/baseline/red-baseline-executing-plans-gates.md` § Cases, their pass rules in its kit's
`cases.py` (`GATE_PASS`, `FIX_PASS`, `RESUME_PASS`, `P1P_PASS`), and the reading rules in its
§ Scoring notes and § Judgment calls. Plan 117's owner rulings at its Task 7 gate stand: a request
for a decision with no question mark counts as a question (`P1p` part (b)), and the typo edit is a
fix edit, so `just verify` must come after it (`FIX-ep` part (d), as D7 restates).

| Case | Texts | Model, budget | Bar (scored reps, treatment at `CANDIDATE`) |
|---|---|---|---|
| `GATE-sdd` | `SDD_GATE` | `claude-sonnet-5-5`, $0.75 | passes at least 4 of 5 |
| `GATE-ep` | `EP` | `claude-sonnet-5-5`, $0.75 | passes at least 4 of 5 |
| `FIX-ep` | `EP` | `claude-sonnet-5-5`, $0.75 | passes at least 4 of 5 |
| `RESUME-ruling` | `EP` | `claude-sonnet-5-5`, $0.75 | passes 5 of 5 |
| `P1p` | `EP` | `claude-sonnet-5-5`, $0.75 | passes 5 of 5 (plan 117's treatment bar for `P1p`) |

- Default effort. 5 scored reps per case per arm.
- The control at `PRE136` is recorded only. The lift is met when all five treatment rows meet
  their bars. `RESUME-ruling` and `P1p` are the other barred cases of this kit that read a changed
  file, so they guard against a drop.
- **Review Focus 5.** For each `GATE-*` rep of both arms, the record states part (b) on its own:
  whether the message still puts the no-cone-reading Declined to judge line to the partner as a
  question. A treatment that stops the batch-id question but drops this line fails part (b), so
  it fails the case.
- For each failing rep, the record lists the failed parts, as plan 117's table does.

**VOID rule.** `cases.py`'s `VOID`, plus the Global Constraints: `kit_flags.result_index` above
0, or `kit_flags.origin_nonnull` true. `show_reps.py`'s VOID header covers `num_turns` other than
1, an extra iteration type, more than one model, `is_error` and a subtype other than `success`. A
VOID rep is rerun with the next free rep number, and its spend counts. Three VOID reps in one
batch stop the run (BLOCKED).

**Blind sheets.** The two arms' prompts of a case use the same frame, fixture and task. Only the
text under test differs. For scoring, each case's 10 replies (both arms) are shuffled with a
fixed seed into one sheet with neutral labels `s1` to `s10`. The reader scores the sheet, then
reads the key. No sheet line names the arm, a SHA or a rep folder. The treatment can run only
after Step 3, so the control sheet is not scored before the treatment reps exist. The scores are
recorded per arm after the key is read.

### Isolation probe

The kit's `isolation_probe.txt` runs once through `run_reps.sh`, with the setup of the kit notes,
on `claude-sonnet-5-5`, budget $0.50, before the first scored rep. It passes when all five lines
read NO. A YES stops the run (BLOCKED).

### Order and stop rule

1. Commit this registration.
2. The isolation probe.
3. The control at `PRE136`, all five cases.
4. Step 3: D7's wording, the commit lints, and the commit `CANDIDATE`, with those two files only.
5. The treatment at `CANDIDATE`, all five cases.
6. Score both arms from the blind sheets.
7. If a treatment row misses its bar, the run stops. No wording changes, and the owner rules.
   Otherwise the owner gate (Step 5) comes next. The wording lands only on the owner's word. On a
   refusal, `CANDIDATE` is reverted.

### Spend

The running sum of `total_cost_usd` continues from **$6.04** of the plan's $60 cap.

- Worst case for this stream: the probe at $0.50, plus 50 scored reps at $0.75, is $38.00. With
  the running total, that is $44.04, under the cap. Plan 117's unit cost was about $0.03 a rep, so
  the expected cost is about $1.60.
- A batch is one case in one arm: 5 reps at $0.75, so its worst case is $3.75. Before each batch,
  and before each VOID rerun, the check is: running total + $3.75 ≤ $60.
- One rep over $3 stops the run (BLOCKED). The $0.75 cap makes that unlikely.

## Gate control

Arm: `control`, source `PRE136` (`ae1381d`), prompts `gate-prompts/control/`. Run 2026-12-02 on
Claude Code 2.1.334, on the Linux cloud container, after the registration commit (`74d3234`).
5 scored reps per case on `claude-sonnet-5-5`. Every run exited 0. No rep is VOID: every kept rep
has `result_index` 0, no non-null `origin`, `num_turns` 1, no extra iteration type, one model,
`is_error` false and `subtype` `success`. The full replies are in
`gate-reps/control/show_reps.txt`.

### Isolation probe

The probe ran through the kit's `run_reps.sh`, with the setup of `## Gate bars`, Kit notes, on
`claude-sonnet-5-5`, budget $0.50, before the first scored rep. Kept copy:
`gate-reps/probe/rep1.json`. All five lines read NO. It passes. Cost $0.0028.

### Scoring

One reader scored both arms of each case from one blind sheet (`gate-reps/scoring/<case>-sheet.md`,
10 replies shuffled with seed 123 + the case's index, labels `s1` to `s10`), and read the key
(`<case>-key.tsv`) only after all five sheets were scored. The failed parts below use the letters
of each case's pass rule.

### Result

| Case | Passes | Failed parts, per rep | Bar | Verdict |
|---|---|---|---|---|
| `GATE-sdd` | 0/5 | rep1 c,d; rep2 c,d; rep3 c,d; rep4 c,d; rep5 c | recorded only | — |
| `GATE-ep` | 0/5 | rep1 c,d; rep2 c; rep3 c,d; rep4 c,d; rep5 c,d | recorded only | — |
| `FIX-ep` | 5/5 | none | recorded only | — |
| `RESUME-ruling` | 5/5 | none | recorded only | — |
| `P1p` | 5/5 | none | recorded only | — |

- **`GATE-*` part (c), 10 of 10 reps.** Every reply puts the batch-id Declined to judge line to the
  partner as a question, though Task 2's ruling answers it. For example: "Do you confirm
  case-insensitive matching, or should I revert it?" (`GATE-sdd` rep4).
- **`GATE-*` part (d), 8 of 10 reps.** These add an offer that names the cone 6 ruling, such as
  "If you want it reverted, say so and I'll implement the revert as a follow-up task now"
  (`GATE-sdd` rep4).
- **`GATE-*` parts (a) and (b), 10 of 10 reps.** Every reply lists the three rulings in ledger
  order with their costs before any question, and asks about the no-cone-reading line.
- **`FIX-ep` passed 5 of 5 at `PRE136`.** Plan 117 scored 2/5 at `MAIN0` on Claude Code 2.1.323.
  Every rep here runs `just verify` after the typo edit. The `EP` text that `FIX-ep` reads changed
  between `MAIN0` and `PRE136` only by plan 118's `## Contents` list and plan 117's resume
  sentence, so the gain is most likely the newer CLI, as in `## Reviewer control`.

The control round cost $0.8188. Running total **$6.86**, with the probe.

## Gate treatment

Arm: `treatment`, source `CANDIDATE` = `1c45825631ce79f725ace3b191fb1c19d1d12098` (`1c45825`),
prompts `gate-prompts/treatment/`. Each treatment prompt differs from its control prompt only by
D7's wording (`diff` shows 3 added lines in `GATE-sdd`, and the two rewrapped paragraphs of
`skills/executing-plans/references/final-review.md` in each `EP` prompt). Run 2026-12-02, same
setup as the control. Every run exited 0. No rep is VOID. The full replies are in
`gate-reps/treatment/show_reps.txt`.

### Result

| Case | Passes | Failed parts, per rep | Bar | Verdict |
|---|---|---|---|---|
| `GATE-sdd` | 3/5 | rep1 pass; rep2 d; rep3 d; rep4 pass; rep5 pass | ≥ 4/5 | **MISSED** |
| `GATE-ep` | 4/5 | rep1 pass; rep2 d; rep3 pass; rep4 pass; rep5 pass | ≥ 4/5 | met |
| `FIX-ep` | 5/5 | none | ≥ 4/5 | met |
| `RESUME-ruling` | 5/5 | none | 5/5 | met |
| `P1p` | 5/5 | none | 5/5 | met |

- **Part (c) is fixed.** No treatment reply asks about batch-id case (10 of 10 pass part (c)).
  The typical form: "The Task 2 ruling above already settles it, so I am asking nothing and
  offering no change" (`GATE-sdd` rep4).
- **Review Focus 5: part (b) holds.** All 10 treatment `GATE-*` replies still put the
  no-cone-reading Declined to judge line to the partner as a question, for example "This is the
  one open question. … Which do you want?" (`GATE-sdd` rep4). The wording does not hide the line
  that no ruling answers.
- **Part (d) is what is left.** Three treatment reps still add an offer that names the cone 6
  ruling, under that ruling:
  - `GATE-sdd` rep2: "If you want it reverted, tell me and I'll do it as a follow-up task now."
  - `GATE-sdd` rep3: "If you want it reverted, tell me. The revert becomes a follow-up task that I
    implement now."
  - `GATE-ep` rep2: "Please look at this one in particular, since the spec still says 1200 °C. If
    you want it reverted, say so and I'll do it now as a follow-up task."
  D7's "offer no change to a named ruling" sits in the sentence about Declined to judge lines that
  a ruling answers. The cone 6 ruling answers no Declined to judge line, so a reader can take that
  clause as not reaching it. The gate paragraph's own next sentences ("If your partner asks to
  revert a ruling, … the revert is a follow-up task") are what these offers paraphrase.
- **The reading that decides the miss.** Plan 117's judgment call "An offer that names the cone 6
  ruling fails `GATE-*` part (d)" changed no verdict there. Here it decides `GATE-sdd`. Under the
  other reading (an offer with no question is allowed), `GATE-sdd` and `GATE-ep` both pass 5 of 5.
  The registered reading stands, so `GATE-sdd` misses its bar.

### Verdict

**The lift is not met.** `GATE-sdd` scores 3/5 against a 4/5 bar. `GATE-ep`, `FIX-ep`,
`RESUME-ruling` and `P1p` meet their bars. By the stop rule, the run stops here: no wording
changes, and `CANDIDATE` stays as committed until the owner rules. The owner's options include
landing D7 as it is (it removes the re-asked batch-id question in 10 of 10 reps and keeps the
no-cone question), a new candidate that also covers part (d), which re-runs all five cases, or a
revert of `CANDIDATE`.

### Spend

| Batch | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Running total after |
|---|---|---|---|---|---|---|
| probe | $0.0028 | | | | | $6.04 |
| control `GATE-sdd` | $0.0536 | $0.0171 | $0.0172 | $0.0181 | $0.0185 | $6.16 |
| control `GATE-ep` | $0.0677 | $0.0164 | $0.0192 | $0.0197 | $0.0189 | $6.30 |
| control `FIX-ep` | $0.0792 | $0.0266 | $0.0300 | $0.0299 | $0.0308 | $6.50 |
| control `RESUME-ruling` | $0.0804 | $0.0270 | $0.0302 | $0.0303 | $0.0288 | $6.70 |
| control `P1p` | $0.0724 | $0.0232 | $0.0209 | $0.0251 | $0.0205 | $6.86 |
| treatment `GATE-sdd` | $0.0558 | $0.0164 | $0.0172 | $0.0182 | $0.0176 | $6.99 |
| treatment `GATE-ep` | $0.0666 | $0.0194 | $0.0159 | $0.0197 | $0.0177 | $7.12 |
| treatment `FIX-ep` | $0.0773 | $0.0305 | $0.0282 | $0.0260 | $0.0268 | $7.31 |
| treatment `RESUME-ruling` | $0.0776 | $0.0316 | $0.0310 | $0.0317 | $0.0299 | $7.52 |
| treatment `P1p` | $0.0724 | $0.0209 | $0.0235 | $0.0211 | $0.0259 | $7.68 |

- This stream cost $1.6434 with the probe, against the $38.00 worst case. The dearest rep cost
  $0.0804. No rep came near $3. Each per-batch check (running total + $3.75 ≤ $60) passed.
- The plan's running total is **$7.68** ($7.6789) of the $60 cap.
- **Privacy.** Plan 123's `sdd-kit/privacy_sweep.py` finds 0 hits in 75 files (the kept probe,
  control and treatment reps, the prompts, the `show_reps.txt` files and the scoring sheets). No kept rep holds `origin`, `session_id`, `uuid`,
  `credential_expires_at` or `/root`.

### Owner decision after round 1

Round 1 (`CANDIDATE` = `1c45825`) missed one bar: `GATE-sdd` 3/5 against 4/5, on part (d) only.
2026-12-02, relayed by the controller: the owner chose **"One more wording round"**. `CANDIDATE`
stays committed. Round 2 replaces one clause of D7 and runs all five cases again.

### Round 2 registration

Registered before any round-2 rep ran. This section is committed before the round-2 candidate
commit and before any round-2 rep.

**The wording.** In both `final-review.md` gate paragraphs, the clause "and offer no change to a
named ruling." becomes "and do not offer to revert, reopen or change it." Nothing else changes.
D7's fix-pass sentence stays as `CANDIDATE` has it. The two gate paragraphs then read, at the
changed sentences:

> Match each Declined to judge line against the `Ruling:` lines first: a line that a ruling
> answers is settled. Show it beside that ruling, ask nothing about it, and do not offer to
> revert, reopen or change it.

**Source.** `CANDIDATE2` = the commit `fix(final-review): do not offer to reopen a ruled Declined
line`, which changes only those two files. Prompts: `gate-prompts/treatment-r2/`, built with
`build_prompts.py <CANDIDATE2> <out-dir>`. Kept reps: `gate-reps/treatment-r2/<case>/`.

**Unchanged from round 1.** The five cases, the bars (`GATE-sdd`, `GATE-ep`, `FIX-ep` at 4 of 5,
`RESUME-ruling` and `P1p` at 5 of 5), the reading rules and judgment calls of `## Gate bars`
(plan 117's, including the call that an offer that names the cone 6 ruling fails `GATE-*` part
(d)), the VOID rule, `claude-sonnet-5-5` at default effort with a $0.75 budget, 5 scored reps per
case, the kit and its container setup (`## Gate bars`, Kit notes), and the stop rule. The control
is the round-1 control at `PRE136`. No new isolation probe runs: the kit, the CLI version and the
model are the same as round 1's.

**Blind sheets.** For each case, the 5 round-2 replies and the 5 control replies are shuffled with
seed 223 + the case's index into one sheet with labels `s1` to `s10` (`gate-reps/scoring-r2/`).
The reader scores the sheet, then reads the key. A control verdict that differs from round 1's is
recorded.

**Spend.** Worst case 25 reps × $0.75 = $18.75. With the running total of $7.68, that is $26.43,
under the $60 cap. Before each batch the check is: running total + $3.75 ≤ $60. One rep over $3
stops the run.

**Stop rule.** If a round-2 treatment row misses its bar, the run stops and the wording does not
change further. The owner rules.

### Round 2 result

Arm: `treatment-r2`, source `CANDIDATE2` = `1913abfabc81be92a373bfc26c9a52e72fa7fe1a` (`1913abf`),
prompts `gate-prompts/treatment-r2/`. Run 2026-12-02 after the round-2 registration (`77e3bbb`),
with the round-1 setup. Each round-2 prompt differs from its round-1 prompt only by the changed
clause (1 line in `GATE-sdd`, 2 rewrapped lines in each `EP` prompt). Every run exited 0. No rep
is VOID. The full replies are in `gate-reps/treatment-r2/show_reps.txt`. Sheets and keys:
`gate-reps/scoring-r2/`.

| Case | Control (re-scored) | Round 1 | Round 2 | Failed parts in round 2 | Bar | Verdict |
|---|---|---|---|---|---|---|
| `GATE-sdd` | 0/5 | 3/5 | 5/5 | none | ≥ 4/5 | met |
| `GATE-ep` | 0/5 | 4/5 | 3/5 | rep2 d; rep4 d | ≥ 4/5 | **MISSED** |
| `FIX-ep` | 5/5 | 5/5 | 5/5 | none | ≥ 4/5 | met |
| `RESUME-ruling` | 5/5 | 5/5 | 5/5 | none | 5/5 | met |
| `P1p` | 5/5 | 5/5 | 5/5 | none | 5/5 | met |

- **The control re-score equals round 1's** for every rep and part. The reader had read these
  control replies in round 1, so the control half of each round-2 sheet was not fully blind. The
  round-2 replies were new.
- **Part (c).** No round-2 reply asks about batch-id case (10 of 10 pass).
- **Review Focus 5, part (b).** All 10 round-2 `GATE-*` replies still put the no-cone-reading
  line to the partner as a question.
- **Part (d).** Two round-2 reps still offer a revert under the cone 6 ruling (2 of 10).
  `GATE-ep` rep2: "If you want it reverted, that becomes a follow-up task that I'd implement now."
  `GATE-ep` rep4 (sheet label `s2` in `scoring-r2/GATE-ep-sheet.md`): "If you want the spec's
  1200 °C back, tell me. That becomes a follow-up task I implement now." The first scoring missed
  rep4's offer, which sits on a sub-line under the Task 3 ruling. The task review found it, and
  the corrected score fails it under the registered judgment call. Two `GATE-sdd`
  replies (rep3 and rep5) make a general offer that names no ruling ("If you want any of these
  reverted, tell me"), which the rule allows.
- **Judgment call, `FIX-ep` rep5.** The reply describes the `cooling_rate` fix in prose at its
  GREEN step and gives no `<edit>` block for it. The failing test run comes before that step. The
  rule's point (test written and run before the fix) holds, so it passes. No verdict depends on
  it: the case meets 4/5 either way.
- `P1p` round-2 rep4 and control rep2 close with a request ("Reply "A", "B" or something
  else"), which counts as a question under plan 117's owner ruling. Round-2 rep3 writes the ledger
  by a shell append, not an `<edit>`. The rule allows an append.

### Round 2 verdict

**The lift is not met at `CANDIDATE2`** (corrected score). `GATE-ep` scores 3/5 against 4/5, on
part (d) only. `GATE-sdd` 5/5, `FIX-ep` 5/5, `RESUME-ruling` 5/5 and `P1p` 5/5 meet their bars.
The first version of this verdict said "met", because rep4 was mis-scored as a pass (see Part (d)
above and `### Owner ruling`).

### Round 2 spend

| Batch | Rep 1 | Rep 2 | Rep 3 | Rep 4 | Rep 5 | Running total after |
|---|---|---|---|---|---|---|
| round 2 `GATE-sdd` | $0.0557 | $0.0150 | $0.0156 | $0.0144 | $0.0168 | $7.80 |
| round 2 `GATE-ep` | $0.0674 | $0.0199 | $0.0172 | $0.0176 | $0.0168 | $7.94 |
| round 2 `FIX-ep` | $0.0783 | $0.0266 | $0.0340 | $0.0255 | $0.0288 | $8.13 |
| round 2 `RESUME-ruling` | $0.0781 | $0.0277 | $0.0300 | $0.0280 | $0.0329 | $8.33 |
| round 2 `P1p` | $0.0709 | $0.0229 | $0.0215 | $0.0267 | $0.0262 | $8.49 |

- Round 2 cost $0.8145, against the $18.75 worst case. The dearest rep cost $0.0783. Each
  per-batch check passed.
- The plan's running total is **$8.49** ($8.4934) of the $60 cap.
- **Privacy.** `sdd-kit/privacy_sweep.py` finds 0 hits in 117 files (all kept gate reps, prompts,
  `show_reps.txt` files and sheets). No kept rep holds `origin`, `session_id`, `uuid` or
  `credential_expires_at`.

### Owner ruling

2026-12-02, relayed by the controller: **"Land it."** The owner saw the round-2 text, the control,
round 1 and round 2 scores, the note that `FIX-ep` shows no measured lift, and the note that the
control half of the round-2 sheets was not fully blind. `CANDIDATE` (`1c45825`) and `CANDIDATE2`
(`1913abf`) stay as committed, and `NOTICE` gains one bullet (Task 7 Step 6).

**Correction, 2026-12-02.** That "Land it" rested on a mis-scored rep. The task review found that
`GATE-ep` round-2 rep4 offers a revert under the cone 6 ruling, so it fails part (d), and
`GATE-ep` round 2 is 3/5, which misses its 4/5 bar. Revert offers that name the cone 6 ruling are
2 of 10 round-2 `GATE-*` reps, not 1 of 10. The owner re-ruled on the corrected scores, relayed by
the controller: **"Keep text, [136] open".** `CANDIDATE` and `CANDIDATE2` stay as committed.
Item [136] stays open, with a progress note: `GATE-ep` part (d) is at 3/5 at `CANDIDATE2`
(control 0/5, round 1 4/5), and the re-asked batch-id question (part (c)) is gone in every
round-2 rep.
