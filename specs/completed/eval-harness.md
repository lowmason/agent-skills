# writing-skills: one evaluation harness for skill tests

**Status:** COMPLETE (2026-12-15), implemented by plan 129 (specs/plans/completed/129-eval-harness.md). Approved 2026-12-15 by the owner at spec review.
**Skills changed:** `skills/writing-skills/` (`references/micro-tests.md`, a new `scripts/evals/` package).
**Brief:** `.handoff/2026-12-11-eval-harness.md` (read at `a62d5ad`, which contains `8d7e7b1`).

## Intent

Each plan that tests a skill builds its own kit under `specs/baseline/`. A kit is a runner, a prompt
builder, a reader, an isolation probe and often a scrub, a panel and blind sheets. The method the kits carry
is written once, in `skills/writing-skills/references/micro-tests.md`, but it is coded many times over.

The owner asked (2026-12-11): "What would you suggest we add to have one reusable evaluation harness that
encodes best practices?" Asked why now, he said (2026-12-15): "Cause harnesses are cool." He picked approach
A below (2026-12-15).

## Owner rulings (2026-12-15)

- **Approach A**: extract one harness from the kits.
- **Authority**: "Option 2: reruns only." The hand reading decides a wording change. A calibrated machine
  grader may decide a regression rerun. Rule 4 of the skill body ("automated counts alone overstate") is
  read as covering wording tests.

The reasons below are this design's reading of the record, not the owner's words:

- **Copies drift.** At `a62d5ad`, 825 tracked files sit in 46 kit folders, with about 65,000 lines of
  Python and shell and about 19,600 lines of kit tests. `run_reps.sh` has 35 copies, and no two are
  byte-identical. Committed kits are frozen, so a fix reaches only the next kit that copies it
  (`specs/deferred_items.md:5706`).
- **Drift goes backwards too.** Plan 123's runner (2026-12-02) uses `env -i`, a separate HOME for each rep,
  and a scrub. Plan 127's runner (2026-12-11), the newest, was adapted from plan 117's older one and has
  none of the three (`specs/baseline/red-baseline-plan-review-surface/kit/run_reps.sh:2`, `:29`–`:31`).
- **The method is enforced by hand, and the hand slips.** Registration is a sentence in each write-up. In
  one round the control half of a sheet was not blind (`specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md:110`).
- **The record has two authority rules for graders**, and they disagree on a real case (Design §7).

Terms:

- **Rep.** One `claude -p` run of one case under one arm on one model.
- **Arm.** One version of the skill text under test: control, treatment, or a removal arm.
- **Case.** One frozen scenario: frame, conversation, references shown as read, and its pass rule.
- **Suite.** The cases, arms, graders, models, reps and budget of one test, declared in one file.
- **Verdict.** PASS, FAIL or VOID for one rep under one rule.

## Goals

1. One harness, in one place, runs decision-only reps with the isolation recipe of the newest complete
   runner (plan 123's), so a fix to the recipe reaches every later suite.
2. A suite is declared, not coded: one TOML file and sibling text files, with no hand-written port check.
3. The harness enforces the seven rules of `micro-tests.md`. It refuses a scored run before registration,
   shows the arm on no sheet or panel input, and stops at the spend cap.
4. One authority rule says which verdict decides, and a machine grader counts only once it is calibrated.
5. Every run is stamped (model ids, CLI version, skill commit, suite hash), so a later rerun can be compared
   with it.
6. The harness reproduces a recorded result before any new case uses it.

## Non-goals

- Tool-on reps (fixture repo, end-state checks), trigger reps and Codex reps in the first version. The
  interface leaves room for them (Design §2). They stay hand-built kits until a later spec.
- Changing the method's rules: reps per arm, the no-guidance control, blind scoring, two models.
- Porting or changing the 46 existing kits, their write-ups or their scores.
- Running on `claude plugin eval`, or shipping this repo as a plugin (`specs/deferred_items.md:2560`).
- A removal arm's policy, a size budget, usage measurement, where records live, and backlog intake
  (`.handoff/2026-12-11-missing-practices.md`).
- The live probes in `build/cc_guide/`. They test Claude Code, not the skills.

## Anti-goals

- **A harness that makes results incomparable with the record.** A silent change in isolation moves
  scores. Design §11 guards this.
- **Suite text that ships with the installed skill.** That breaks quarantine: a rep could read its own
  pass rule.
- **A machine grader that quietly decides wording.** The record shows a panel and a hand score that flip
  the same test (§7).
- **A framework.** Version 1 serves the 35 decision-only runners. Anything a decision-only suite does not
  need waits.

## Constraints

- **The method.** `micro-tests.md` rules: isolate (`:16`), probe first (`:22`), quarantine (`:28`),
  register (`:33`), score blind (`:39`), run each model (`:44`), cap the spend (`:50`). The skill body adds
  five more (`skills/writing-skills/SKILL.md:338`–`:342`). The harness enforces them and does not change
  them.
- **Provenance.** writing-skills is superpowers-derived (`LICENSE-superpowers`). The new scripts are
  originals, and `NOTICE` must list them as Lowell's own work, as it does for writing-plans' scripts.
- **Body room.** The `SKILL.md` body is 20,538 characters and nearly full. The pointer to the harness goes
  in `references/micro-tests.md`.
- **Claude Code facts.** The runner's flags are Claude Code facts that can change with a release. The file
  that holds them carries a citation comment (`README.md:248`–`:250`). One runner is one file to recheck.
- **Privacy.** The repo is public. Kept reps are scrubbed of identity forms, and raw output never enters the
  tree.
- **Registry.** The harness tests register as one suite in `build/suites.toml`. The registry check is a
  commit lint.
- **Portability.** No OS-specific tooling beyond what the runner already needs (the macOS Keychain link is
  conditional, as on plan 123's Linux container run).

## Approaches

| | Approach | Trade-off |
|---|---|---|
| **A** | **Extract one harness from the kits.** One runner, one VOID-and-scrub step, one reader, the panel and the sheets, driven by a TOML suite file. Build decision-only reps first. | The most work up front. It enforces the method instead of describing it. |
| B | Run on `claude plugin eval` (present in 2.1.345). | Needs a plugin manifest. Loads no settings or rules. Its arms are "plugin on" and "plugin off", not old text against new. The kits put skill text in the prompt and need no install. |
| C | A thin shared library: isolation flags, the VOID rule and the scrub in one module that kits import. | Cheap, and stops drift in the runner. Enforces no registration, blindness or cap, and each plan still builds a kit. |

**Picked: A, by the owner, 2026-12-15.** B is kept as a later target: the suite layout borrows its case
and grader names (Design §3), so cases can move if the repo ever ships as a plugin. C is the fallback if A's
first slice proves too big.

## Design

### 1. Units

Code lives in `skills/writing-skills/scripts/evals/`. Each unit has one job and is tested on its own.

| Unit | Does | Depends on |
|---|---|---|
| `suite.py` | Loads and validates a suite file. Computes the suite hash. | TOML, the sibling text files |
| `arms.py` | Materializes an arm's skill text from a git ref or a patch. | `git` |
| `prompts.py` | Builds one prompt per case and arm from the frame, the conversation, the arm's skill text and the READS. | `suite`, `arms` |
| `runner.py` | Runs one rep under the isolation recipe. Writes raw JSON outside the repo. | `claude` on PATH |
| `scrub.py` | Applies the VOID rule, then scrubs the kept copy. | — |
| `register.py` | Writes and checks the registration record. | `suite`, `git` |
| `graders/` | Scripted checks, the blind panel and blind sheets. | `runner` (the panel's voters) |
| `report.py` | Writes the results file and the write-up table. | the kept reps, the verdicts |
| `cli.py` | The commands of §4. Holds the spend ledger. | all of the above |

The runner's Claude Code flags live in `runner.py` only, under one citation comment.

### 2. Rep shapes

A suite declares `shape`. Version 1 builds `decision`: no tools, one turn, reply text only. The loader
accepts only `decision`, and names `tools`, `trigger` and `codex` as reserved values in its refusal, so a
later spec can add them without changing the file format. The runner takes the shape's flags from one table,
so a new shape adds a row and its own checks.

### 3. The suite file

A suite is a directory outside the installed skill, normally `specs/baseline/<topic>/suite/`:

```
suite.toml
frame.txt                 ({body}, {conversation} and {reads} placeholders)
reads.txt                 (the "already read" intro and the per-file wrapper, with {path} and {text})
cases/<case-id>/conversation.txt
cases/<case-id>/rule.txt
arms/<arm>.patch          (when an arm is a patch)
```

`suite.toml` (field names follow `claude plugin eval` where it has one):

```toml
name = 'sdd-checkpoints'
skill = 'subagent-driven-development'
shape = 'decision'
models = ['claude-opus-5-5', 'claude-sonnet-5-5']
reps = 5
budget = { per_rep_usd = 3.00, cap_usd = 60.00 }
stop = 'cap'                          # stop when spent + next batch's worst case > cap

[[arm]]
name = 'control'
ref = 'a62d5ad'                       # a git ref, or
[[arm]]
name = 'treatment'
patch = 'arms/treatment.patch'        # a patch applied to the control ref

[[case]]
id = 'K1'
reads = ['references/context-checkpoints.md']
bar = { pass = 4, of = 5, non_regression = true }
graders = ['hand']                    # 'hand', 'script:<name>', 'panel'
```

Long text stays in sibling files, as 7 kits already do with `scene.txt` and `role.txt`. A case may override
`frame` with its own file (plan 123's `FRAME_NEUTRAL` for M1 is that case). The "already read" wording is
suite text in `reads.txt`, not a harness constant, because the kits word it differently. The loader
refuses an unknown key, a missing file, a model list shorter than two, a scored suite with fewer than 5
reps, and a case with no grader.

### 4. Commands

`uv run skills/writing-skills/scripts/evals/cli.py <command> <suite-dir>`:

1. `probe`: run the isolation probe on each model. Prints what the rep says it can see. Writes nothing that
   counts.
2. `pilot`: unscored reps for shaping a case. Their output goes to scratch, is marked unscored, and cannot
   feed `tally`.
3. `register`: appends a record to `registration.json` with the suite hash (cases, rules, bars, graders,
   arms, frame and reads text), the CLI version and the date. The file is a history: a later round (a new
   arm, a rewritten treatment, a corrected rule) appends a new record with a round number. Earlier records
   stay. The owner commits it.
4. `run`: scored reps. Refuses unless the newest record in `registration.json` is committed at `HEAD` with
   a hash equal to the suite's current hash. Each run gets a run id under its round, and rep numbers count
   within the run. Refuses a rep number that already exists. Checks the spend ledger before each batch.
5. `read`: prints reps for hand reading, as `show_reps.py` does: status, cost, VOID reasons, aids, reply.
6. `sheets`: writes blind sheets (§6).
7. `panel`: runs the blind panel (§6).
8. `tally`: unblinds and scores against the bars. Refuses while a sheet is ungraded.
9. `report`: writes the results file and table (§9).
10. `calibrate`: compares a machine grader's verdicts with the hand verdicts on the same reps of this suite
    and writes `calibration.json` (§8).

The harness does not commit. The owner commits each step, as now.

**A rule corrected after reading.** `micro-tests.md:35`–`:37` keeps the registered verdict and reports the
counts under both readings. `tally` takes a second rule file as a named alternate reading. `results.json`
holds both counts, and the registered reading decides.

**The spend ledger** is one file for each suite, in scratch. Every command that calls `claude` counts
against `cap_usd`: `probe`, `pilot`, `run`, `panel`, and later `regress`. A plan that runs several suites
sets each suite's cap. The plan's total is the owner's spend gate.

### 5. Isolation, VOID and scrub

The runner holds plan 123's recipe (`specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/run_reps.sh:9`–`:23`):
a new `/tmp` directory per rep with its own HOME, TMPDIR and empty work directory, a refusal when that is
inside a git repository, `env -i` with the listed variables, and the listed flags. The first rep runs alone
to write the prompt cache, then the rest run together.

The VOID rule is one function, ported from plan 123's `show_reps.py:5`–`:8` and plan 103's raw-JSON checks.
A void rep is kept with its reasons, and its number is not reused. The scrub step drops origin, session_id,
uuid and credential_expires_at at any depth and writes home, run and identity forms as tokens. The privacy
sweep (`privacy_sweep.py`, 10 kits) and the scrub check (`check_scrub.py`, 11 kits) become one step that
`run` performs on each kept rep. A rep that fails it is not written into the tree.

Raw output goes to `~/.cache/agent-skills/scratch/evals/<suite>/<run-id>/`, outside the repo.

### 6. Blindness

- **Sheets.** `sheets` writes one file per case. Replies carry seeded labels (as the plan 106 panel does,
  `panel.py:11`), shuffled across arms, with no path, rep number or count that shows the arm. The label key
  goes to scratch and is read only by `tally`.
- **Panel.** Three `claude -p` voters, each under the runner's isolation, see the rule, the request and the
  replies in a shuffled order. They never see the arm, the rep number or any skill text.
- **A reader who saw replies in an earlier round** is recorded on the sheet's grade file. `tally` flags those
  verdicts as not blind (the plan 123 round-2 slip, made visible).

### 6a. The five rules of the skill body

How the harness meets `skills/writing-skills/SKILL.md:338`–`:342`:

1. **Fresh context.** The runner's isolation (§5).
2. **The control must fail.** `report` flags each case whose bar asks for a lift and whose control already
   meets the bar: "control shows no failure: nothing to fix." It is a flag, not a refusal. A
   `non_regression` bar is exempt, because its control passes by design (plan 123's K2).
3. **5+ reps.** The loader refuses a scored suite with `reps` below 5.
4. **Read every flagged match.** A scripted check never decides alone. It flags replies for `read` and
   `sheets`. Under §7's ruling, the panel decides only regression reruns, once calibrated.
5. **Variance.** `report` prints each cell's pass pattern (`PPFPP`), and `read` groups replies by their
   ACTION lines, so divergent shapes show. Judging variance stays with the reader.

### 7. Graders and authority

Three tiers, each from code that exists:

1. **Scripted checks**: the VOID rule, and regex aids that flag replies for the reader. A scripted check may
   be a grader only once it is calibrated (§8).
2. **Blind panel**: from plan 106's `panel.py`.
3. **Hand reading on blind sheets**: from plan 105's `sheets.py`.

**Authority rule (owner ruling, 2026-12-15):** the hand reading decides a wording change. A calibrated
machine grader decides a regression rerun (§10). `tally` uses the hand verdict whenever a case lists
`hand`. A panel verdict decides only under `regress`, and only with a valid `calibration.json`. Today the record holds both rules. Plan 123 read every verdict by
hand. Plan 106 registered the panel's test and kept the hand score as context. On plan 106's T7, the panel
passes 13 of 25 for arm B and the hand score passes 22 of 25. That flips the test: Fisher 0.611 by panel,
0.025 by hand (`specs/baseline/red-baseline-brainstorming-improvements.md:184`–`:187`).

The ruling reads the skill body's rule 4 ("automated counts alone overstate") as covering wording tests.
The calibration bar of §8 is what keeps a machine verdict honest on reruns.

### 8. Calibration

A machine grader counts as a verdict for a rule only after it is scored against hand verdicts on the same
replies. The agreement (n, agreements, and the disagreements as hand/machine pairs) is stored beside the rule
as `calibration.json`. The harness refuses `graders = ['panel']` as a deciding grader with no
`calibration.json`.

**Proposed threshold (owner call):** at least 20 replies with both verdicts, and at most 1 disagreement. A
larger gap means the rule is not specific enough: fix the rule, then calibrate again. Plan 106's T7 (11
disagreements in 50, all hand P and unanimous panel F) would fail.

Calibration uses only reps of a suite that runs on the harness, read by hand under its registered rule. The
9 `hand-scores.json` files in `specs/baseline/` are not migrated: their cases sit in frozen kits.

A `calibration.json` records the grader's model, the rule's hash and the CLI version. A change of the model
or of the rule voids it, and the harness refuses it as deciding. A CLI move only warns, and the next
regression rerun records the new version.

### 9. Report

Each `run` writes `results.json` beside the kept reps. It holds the stamp (model ids, `claude --version`,
the skill commit for each arm, the suite hash, date), each rep's verdict and VOID reasons, cost and tokens.
`report` prints the table that write-ups already use
(`specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md:20`): Case, Arm, Model, Score, Bar, Verdict.
It adds three columns:

- a Wilson 95% interval beside each count (the `wilson` helper, `panel.py:60`)
- the all-pass rate (cases where every rep passed)
- cost and VOID count

Where a bar compares two arms, `report` also prints `fisher_one_sided` (`panel.py:47`). **Bars stay counts.**
The interval is context: on 5 reps it is wide, and the table says so in a footnote. Whether a bar becomes a
probability is the owner's call, and this design does not make it.

### 10. Regression set

A case is promoted to `specs/baseline/regression.toml` (a list of suite paths and case ids) when it has met
its bar and its deciding machine grader is calibrated. No case qualifies until a harness suite has been hand
read and calibrated, so the set starts empty. Version 1 defines the file and the stamp. The `regress`
command is a later slice of the same plan, built once a first case qualifies, or a later plan. `regress`
reruns the set with the machine grader. It is run by hand, on three triggers:

- a change of the models in the suite
- a Claude Code move (`/cc-guide move` can name it as a next step)
- an edit to the case's skill

Each rerun compares against the stamped result. A case that drops below its bar is reported, not failed:
scores move for reasons outside the text (`specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md:103`–`:109`).
Keep the set small. A case at 5 of 5 in both arms says nothing about wording and is not promoted.

### 11. Proof of the extraction (parity)

Before any new suite uses the harness:

1. Port plan 123's `K1`–`K4` from `sdd-kit/cases.py` into a suite file, with the control and treatment arms
   as refs.
2. Show that `prompts.py` writes the same prompt bytes as plan 123's `build_prompts.py` for every case and
   arm. This is the hard check, and it costs nothing.
3. Rerun one cell that can fail, on its recorded model and rep count, and score it by hand under its
   registered rule. Use a cell not at 5 of 5 or 0 of 5, for example K3 control on `claude-opus-5-5` (3 of
   5), because a 5 of 5 cell's interval passes almost any rerun. Record the CLI version and the machine:
   the recorded run used 2.1.334 on a Linux container. 3 of 5's Wilson 95% interval is 0.23 to 0.88, so a
   rerun of 2, 3 or 4 of 5 passes. A rerun of 0, 1 or 5 stops the plan for the owner, since it may be the
   CLI and not the harness. This step is weak evidence. Step 2 is the real check.

### 12. The old kits and the method text

The 46 kits stay frozen, and their 13 suites keep running. `micro-tests.md`'s "In agent-skills" section
changes to point at `scripts/evals/` and the `probe` command, in place of "the newest committed kit". That
is a change to writing-skills' text, so the writing-skills gate applies (Owner gates).

## Testing

- Unit tests per module with a stub `claude` on PATH and no model, as the kit suites do. One suite entry in
  `build/suites.toml` (`writing-skills-evals`).
- The runner's isolation: a stub that dumps its environment and argv proves `env -i`, the flags, the HOME,
  and the refusal inside a git repository.
- Registration: `run` refuses with no record, with an uncommitted record, and after a rule edit.
- Blindness: no sheet or panel input contains an arm name, a path or a rep number. A property test shuffles
  arms and checks it.
- The parity check of §11 step 2 as a test, against plan 123's frozen `build_prompts.py`.
- The privacy step: a seeded rep holding a home path, a user name and a session id comes out scrubbed or
  refused.

## Owner gates

1. Spec approval (brainstorming's hand-off).
2. **Spend caps**: for the parity run of §11 step 3, and for calibration. Set before the first rep.
3. ~~Authority rule~~: ruled 2026-12-15 (§7).
4. **Models**: the two models that run reps and the panel's voting model.
5. The calibration threshold of §8.
6. writing-skills' RED baseline and micro-test for the `micro-tests.md` change (`CLAUDE.md:47`).

## Calls made in this design (not owner rulings)

Each came from the brief's defaults, which the owner has not ruled on. Correct any at review.

- Base on the kits, not `claude plugin eval` (brief default 1). Confirmed by the owner's pick of A.
- Build decision-only first. Other shapes are reserved names (default 2).
- TOML suite files, arms as refs or patches (default 3).
- Registration enforced in code, with unscored `probe` and `pilot` modes (default 4).
- Three grader tiers (default 5). The authority rule is the owner's ruling, not a call.
- Calibration before a machine verdict counts. The 20/1 threshold is this design's proposal (default 6).
- A small regression set, run by hand on three triggers, reported but never failing (default 7).
- Count bars, with Wilson, Fisher, all-pass rate and cost beside them (default 8).
- Code in `skills/writing-skills/scripts/evals/`, suites in the repo under test (default 9). The alternative
  was `build/evals/` with a project-local skill.
- Raw output outside the repo. Scrub and privacy sweep as one run step. Old kits frozen (default 10).
- Parity by byte-identical prompts first, then one rerun (default 11).

Settled in this design after the builder check (calls, not owner rulings):

- Registration is a history of rounds. A rule corrected after reading is an alternate reading, and the
  registered one decides.
- The spend ledger is per suite, and every command that calls `claude` counts.
- The "already read" wording and frame variants are suite text.
- The skill body's five rules map to the checks in §6a. Rule 2 is a flag, not a refusal.
- Calibration uses harness suites only, and a model or rule change voids it.
- The regression set starts empty, and `regress` comes in a later slice.
- The parity rerun uses a cell that can fail.

## Left to the builder (writing-plans)

- Module boundaries inside each unit, and the exact CLI flag names.
- The schema of `registration.json`, `calibration.json` and `results.json`.
- Which cell the parity rerun uses, within §11 step 3's condition.
- Whether `sheets.py` and `panel.py` are ported whole or rewritten against the new runner.
