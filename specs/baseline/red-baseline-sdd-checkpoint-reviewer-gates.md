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
