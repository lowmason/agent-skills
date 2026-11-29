# Plan 120 micro-tests: subagent-driven-development text follow-ups

This record holds plan 120's SDD stream: the bars, the control round at `8131b81` and, later, the
treatment round. The plan is `specs/plans/120-sdd-and-reviewer-text-followups.md`.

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
