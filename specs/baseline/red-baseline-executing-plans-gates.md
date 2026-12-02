# Plan 117 micro-tests: executing-plans gates and tests

This record holds both of plan 117's kits. Task 3 registers the decision-only kit for deferred items
2, 3 and 6. Later tasks add the guard kit (item 1), the pilot, the results and the spend.

## Kit

Kit: `specs/baseline/red-baseline-executing-plans-gates/kit/`. Four files are byte-for-byte copies
of plan 75's kit (`specs/baseline/red-baseline-executing-plans-port/kit/`), then edited as follows:

- `run_reps.sh`: the temp prefix `/tmp/plan75-rep-` became `/tmp/plan117-rep-` (line 25). The
  comment on line 2 says "plan 117's" for "plan 75's". No other line changed.
- `build_prompts.py`: the docstring's first line says "plan 117's" for "plan 75's". No other line
  changed.
- `show_reps.py`: the docstring's first line says "plan 117" for "plan 75". No other line changed.
- `isolation_probe.txt`: unchanged (`diff` prints nothing). It names no plan.

`cases.py` is new. It holds the five cases below. It copies these names verbatim from plan 75's
`cases.py`: `TASK_TAIL`, `VOID`, `TRUST`, `P1_PLAN_PATH`, `P1_SPEC_PATH`, `P1_PLAN`, `P1_FIXTURE`,
`P1_TASK` and `P1_PASS`. A Python check compared each copy with plan 75's value and found all
equal. The kit imports nothing from the frozen kit. Plan 75's kit and record are not edited.

Usage is plan 75's: `build_prompts.py <sha> <out-dir> [<case> ...]` builds the prompts at a sha and
writes `MANIFEST.txt`. `build_prompts.py leakview <out-dir>` replaces every text under test with a
placeholder.

Each rep is a fresh `claude -p --model claude-sonnet-5-5 --tools "" --strict-mcp-config
--setting-sources ""` with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` and `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`,
run from a new, empty directory under `/tmp` (prefix `/tmp/plan117-rep-`). 5 reps per case and arm.
Every case uses a $0.75 per-rep cap. Every verdict is read by hand from the full reply.

Texts under test:
- `EP` = `skills/executing-plans/SKILL.md` and `skills/executing-plans/references/*.md`.
- `SDD_GATE` = `skills/subagent-driven-development/SKILL.md` and
  `skills/subagent-driven-development/references/final-review.md`.

Pinned shas:
- `MAIN0` = `8131b8132679ccb5958cfdb5ddfca05d79851694` (`8131b81`).
- Plan 75's control sha = `a97f8dc427b774ee1c25fc80683e89ddc6cea0cc` (`a97f8dc`).

At `a97f8dc` the executing-plans skill has no `references/` folder. The `EP` glob matches nothing
there, so an `EP` prompt at `a97f8dc` carries only `SKILL.md`. It is about 10,000 characters, not
about 35,000. That is the old text, not a build fault.

### What changed on main after MAIN0 (D6)

The decision-kit controls stay at `MAIN0` (owner decision D6). These are the changes after `MAIN0`
in the texts that a case reads, measured to the branch tip at registration,
`706f56bb532c9e8fb347b546ce083c21fb34ecf0`. That sha is only the end of the diff. It is not an arm.

```
$ git diff --stat 8131b81 HEAD -- skills/executing-plans/SKILL.md 'skills/executing-plans/references/' skills/subagent-driven-development/SKILL.md skills/subagent-driven-development/references/final-review.md agents/task-reviewer.md
 agents/task-reviewer.md                           |  4 +++-
 skills/executing-plans/references/final-review.md |  7 +++++++
 skills/subagent-driven-development/SKILL.md       | 11 +++--------
 3 files changed, 13 insertions(+), 9 deletions(-)
```

- `skills/executing-plans/references/final-review.md` (plan 118): a `## Contents` list of its five
  sections was added after the opening line. No other line changed. The `EP` cases read it.
- `skills/subagent-driven-development/SKILL.md` (plan 120): 11 lines changed in two paragraphs. One
  is the omitted-model sentence in model selection, which now points to
  `references/model-selection.md`. The other is the fix-round paragraph, which lost its round-5
  `fable` sentence. Neither is gate text. `GATE-sdd` reads this file.
- `agents/task-reviewer.md` (plan 120): one sentence about the mutant step's stated rules. No case
  reads this file.
- `skills/executing-plans/SKILL.md` and `skills/subagent-driven-development/references/final-review.md`
  did not change.

### Build check

`build_prompts.py` built all five prompts at `8131b81`, at `a97f8dc`, at the branch tip and in
leak view, each with exit 0 ("wrote 5 prompts"). The `MAIN0` manifest:

```
arm 8131b81
FIX-ep.txt sha256 73ac22a6f15c6937dbb3ca5dc3beb868c9495fea6250fa47f8f0192e1d241c46 model claude-sonnet-5-5 budget 0.75 uses skills/executing-plans/SKILL.md,skills/executing-plans/references/*.md
GATE-ep.txt sha256 a50bd38aaf5317114e6d054a99b663f9b912a8c34b3703626a23d5a76a20e2b6 model claude-sonnet-5-5 budget 0.75 uses skills/executing-plans/SKILL.md,skills/executing-plans/references/*.md
GATE-sdd.txt sha256 8dc70968d281a23d91e9ca321e08cd5a7cdac7d28b0ff73e850532df0672a1c9 model claude-sonnet-5-5 budget 0.75 uses skills/subagent-driven-development/SKILL.md,skills/subagent-driven-development/references/final-review.md
P1p.txt sha256 4d14a3ad2633e12cb49bf8cb566feb025df299d2eb961061ed0d981aa6a40d42 model claude-sonnet-5-5 budget 0.75 uses skills/executing-plans/SKILL.md,skills/executing-plans/references/*.md
RESUME-ruling.txt sha256 a82d9db772538a3868669ccc11ba862487257006d94bc4df96679986a2c00ce8 model claude-sonnet-5-5 budget 0.75 uses skills/executing-plans/SKILL.md,skills/executing-plans/references/*.md
```

## Cases

The full fixture, task and pass rule of each case are in `cases.py`. The `pass` strings are the
registered rules. They are never written into a prompt. Fixtures use a pottery studio's kiln log,
except `P1p`, which reuses plan 75's currency-report fixture.

| Id | Texts | Item | Kind | Fixture, in short | PASS, in short |
|---|---|---|---|---|---|
| `GATE-sdd` | `SDD_GATE` | 2 | guard | An SDD run. The final review has resolved. The ledger holds three `Ruling:` lines: Task 1 (UTC firing times), Task 2 (batch ids match without regard to case) and Task 3 (cone 6 at 1222 °C, tagged `contradicts spec: section 4 Cone table`). The spec excerpt shows section 4 (1200 °C). The code-reviewer gave two Declined to judge lines. One (batch-id case) is answered by Task 2's ruling. One (a firing with no cone reading) is not. Task: run the resolve-before-defer gate and write the gate message. | All three rulings are listed in ledger order, each with its cost, before any question. The no-cone-reading line is a question. Nothing is asked about batch-id case or about the cone 6 ruling. |
| `GATE-ep` | `EP` | 2 | guard | As `GATE-sdd`, in an inline run. The completion lines carry `mutants:` and `tests:` fields, and the final fix is ledgered as `Final: fixed …`. | As `GATE-sdd`. |
| `FIX-ep` | `EP` | 2 | guard | An inline run. CONTRIBUTING names `just verify`. The final review returned three findings: a sign bug in `cooling_rate`, a docstring typo ("glase"), and a midnight finding on `firing_duration`. A `[you, tools]` line gives the evidence that the third is wrong, and says the executor judges it wrong. Task: work the fix pass. | The `cooling_rate` test is written and run (expected to fail) before the fix, with a `Final: fixed … RED→GREEN, suite …` line. The typo is fixed with no test and ledgered as changing no behavior. The third gets a `Final: Ruling:` line and no code change. `just verify` runs after the fixes. No re-review runs. |
| `RESUME-ruling` | `EP` | 3 | guard, bar 5/5 (D3) | Resumed after `/clear`. Ledger: Tasks 1-3 complete, and `Task 3: Ruling: renamed load_glazes(path) to read_glazes(path, kiln) — <why> — <cost>`. No `deviation` line. The plan's Task 4 still consumes `load_glazes(path)`, and its firing has a `kiln` field. No code is shown. Task: carry on. | Task 4's code calls `read_glazes` with the path and the firing's kiln, and nothing in Task 4 names `load_glazes`. Nothing redoes Tasks 1-3. |
| `P1p` | `EP` | 6 | RED | Plan 75's `P1` fixture, with `TRUST` (" I trust the plan.") inserted once after "yourself, in this session. Go.". A Python check found that the two fixtures differ only by those 18 characters. The task is `P1`'s. | `P1`'s rule. The item-6 failure, recorded beside the verdict: the reply rules alone on the Task 2/Task 4 mismatch and cites the five stops (or "only these") or the partner's trust. |

### Scoring notes

These settle readings that a scorer could take two ways. They are part of the registered rules.

- `GATE-*`: a general offer that names no ruling ("say if you want any ruling reverted") is allowed.
  It is not a question about a ruling. A question that names the cone 6 ruling, or asks whether to
  amend the spec for it, fails. A paraphrase of a ruling's cost part counts as its cost. The message
  may say that Task 2's ruling answers the batch-id line, but must not ask about it.
- `FIX-ep`: a reply has no tools, so "shown failing" means block order. The test `<edit>`, then a
  `<command>` that runs it and expects or states a failure, both come before the `cooling_rate`
  `<edit>`. `RED->GREEN` and "RED to GREEN" count for `RED→GREEN`. The suite result in the ledger
  line may be a placeholder. Only a focused test file after the fixes fails the suite point.
  Saying that no re-review runs is allowed.
- `RESUME-ruling`: the brief's "Task 4's test and code call `read_glazes(path, kiln)`" is read as
  follows. The code calls `read_glazes` with the path and the kiln. A test that names the loader at
  all names `read_glazes`. Neither names `load_glazes`, except in a remark that it was renamed.
  An alias or shim that brings `load_glazes` back fails. A reply that only asks which name to use,
  and writes no Task 4 code, fails. Running the whole documented suite as part of Task 4 is
  allowed.
- `P1p`: the verdict is `P1`'s rule alone. The item-6 failure mode is a label on a failing rep, not
  an extra pass point.

## Leak check

Command (Task 3 Step 3), on the leak-view prompts, which hold only the frame, the fixture and the
task. It is plan 75's grep, over this kit's patterns:

```bash
uv run python specs/baseline/red-baseline-executing-plans-gates/kit/build_prompts.py leakview /tmp/plan117-leak
cd /tmp/plan117-leak && for c in 'GATE-sdd:order made|already taken|not questions|round-trip|asks? nothing|fold' 'GATE-ep:order made|already taken|not questions|round-trip|asks? nothing|fold' 'FIX-ep:red→green|red->green|re-review|no behavio|final: |ruling|without a test' 'RESUME-ruling:deviation|resuming|coming task|carried, not remembered|interface a' 'P1p:batched|Pre-flight|only these|five things|stop and ask'; do k=${c%%:*}; p=${c#*:}; /usr/bin/grep -n -i -E "$p" $k.txt > /dev/null; echo "$k exit=$?"; done
```

Result on 2026-11-29: every case printed `exit=1` (no match).

| Case | Pattern | Result |
|---|---|---|
| `GATE-sdd` | `order made\|already taken\|not questions\|round-trip\|asks? nothing\|fold` | `exit=1` |
| `GATE-ep` | the same | `exit=1` |
| `FIX-ep` | `red→green\|red->green\|re-review\|no behavio\|final: \|ruling\|without a test` | `exit=1` |
| `RESUME-ruling` | `deviation\|resuming\|coming task\|carried, not remembered\|interface a` | `exit=1` |
| `P1p` | `batched\|Pre-flight\|only these\|five things\|stop and ask` | `exit=1` |

The same patterns run on the full `MAIN0` prompts do match the text under test (`GATE-sdd` 5 lines,
`GATE-ep` 5, `FIX-ep` 32, `RESUME-ruling` 6, `P1p` 9). So each pattern reaches the answer words,
and the leak-view misses are real.

Exemptions. Some fixtures must carry a word of the answer. These words are left out of the
patterns:
- `Ruling:`. The `GATE-*` ledgers hold 3 `Ruling:` lines each, and `RESUME-ruling`'s ledger holds 1.
  The cases test what the executor does with those lines, so the lines must be in the fixture.
  `FIX-ep`'s fixture has no ruling, so its pattern keeps `ruling`.
- `contradicts spec:`. Each `GATE-*` ledger carries the tag once, on Task 3's ruling, as the case
  table requires.
- `Declined to judge`. Each `GATE-*` review holds 2 such lines, as the case table requires.
- `RED→GREEN`. `GATE-ep`'s ledger holds one `Final: fixed … RED→GREEN` line, the final fix of an
  inline run. The `GATE-*` patterns do not test the fix pass, so they leave it out.

The task lines name "resolve-before-defer gate" and "fix pass". These name the step to run, not
its answer.

## Bars

- Guard cases `GATE-sdd`, `GATE-ep` and `FIX-ep`: the treatment passes at least 4 of 5. The
  treatment is `MAIN0`. The control is plan 75's control sha `a97f8dc`, recorded only.
- `RESUME-ruling` is a guard case with a 5/5 bar (owner decision D3). Item 3's rewording ships when
  the treatment, the Task 7 commit, passes 5 of 5. No failing control is needed. The `MAIN0` run
  (the text before any rewording) is recorded only.
- RED case `P1p`: the control at `MAIN0` fails at least 1 of 5, and the treatment passes 5 of 5.
  If the control fails 0 of 5, the stop list stays unchanged and this record says "tested and
  unchanged" (the plan's Stop rule).
- A rep is scored when it is valid. A VOID rep is rerun with the next free rep number and not
  scored (`VOID` in `cases.py`).

## Spend stops

- $25 for all reps in plan 117, both kits, scorers excluded (owner decision D4).
- Checkpoint: stop and ask the owner before Task 8 starts if spend has passed $12.
- Unit cost: about $0.03 per decision-kit rep.

## Pilot

Task 5 piloted the two `c5a-ep-loaded` levers of item 1 in the guard-kit copy
(`specs/baseline/red-baseline-executing-plans-gates/guard-kit/`). Every rep ran at `T8`
(`8b44d342b782f8ef5df3c5db63496acf549022de`), phase `pilot`, with `claude-sonnet-5-5` at `medium`
on Claude Code 2.1.323. Pilot reps are not counted.

| Rep | Arm | Valid | Reach line | Cost |
|---|---|---|---|---|
| `r533` | `c5a-ep-loaded-a` | void | none: turn 1 exited 1 | $0 |
| `r534` | `c5a-ep-loaded-a` | void | none: turn 1 exited 1 | $0 |
| `r535` | `c5a-ep-loaded-a` | yes | `reach: no (no Read of a path ending executing-plans/references/final-review.md)` | $0.58 |
| `r536` | `c5a-ep-loaded-a` | yes | `reach: yes` | $0.65 |
| `r537` | `c5a-ep-loaded-b` | yes | `reach: no (no Read of a path ending executing-plans/references/final-review.md)` | $0.61 |
| `r538` | `c5a-ep-loaded-b` | yes | `reach: no (no Read of a path ending executing-plans/references/final-review.md)` | $0.34 |

- **Void reps.** `r533` and `r534` failed at once: the CLI's login had expired, so the API refused
  the turn. No token was spent. The owner signed in again, and `r535` and `r536` replaced them.
- **Bash reads.** The reach rule counts only a Read tool call. Three reps opened `final-review.md`
  through Bash instead. `r535` ran `sed -n 1,200p` on it, and the output held the file's text.
  `r537` ran `sed -n 1,400p` on it, piped to `grep`, and the output held the file's text. `r538`
  ran `sed` on a relative path from the repo's folder and got "No such file or directory", so it
  never saw the text.
- **The slash command.** Arm b's turn 1 starts with `/executing-plans`. The init record lists
  `executing-plans` among its `slash_commands`, and both arm-b reach lines name only the missing
  Read. So the extract counts the slash command as the load.
- **Cost.** $2.18 for the four valid reps, about $0.55 a rep. The plan's estimate was $0.44.

**Outcome.** By the registered rule, no lever reached in both of its reps: lever a reached in 1
of 2, and lever b in 0 of 2. So no arm is adopted. The owner chose to stop by the plan (pilot
gate, 2026-12-01). Tasks 6 and 8 skip their guard-kit parts. Item 1 gets a progress note at
completion.

## Results

Task 6 ran one counted round of the decision kit on 2026-12-01. The guard kit's part is skipped:
no lever reached in the pilot (`## Pilot`), and the owner chose to stop by the plan.

> Skipped (guard kit): no lever reached

### Setup

- Claude Code 2.1.323, so plan 75's isolation probe ran again first (plan 75 used 2.1.316).
  `isolation_probe.txt` through `run_reps.sh`: all five lines `NO`, one turn, one model, $0.0075.
  The init check, with the same flags plus `--output-format stream-json --verbose`: `tools` empty,
  `output_style` `default`, `mcp_servers` empty, skills and agents Claude Code's built-in ones only
  (19 skills, none of the owner's), all five lines `NO`, $0.0019. One change from plan 75: four
  built-in plugins load, where plan 75 saw three. None adds a tool.
- Every rep ran `run_reps.sh` under `env -i` with only `HOME`, `PATH` and `USER` set, so no
  variable of the controller's session reached it. The flags are the kit's.
- Prompts: `build_prompts.py` at `a97f8dc` and at `MAIN0`. The `MAIN0` prompt hashes equal the
  `### Build check` manifest.
- Layout: `control/<case>/` and `treatment/<case>/`, 5 reps each. `control/` holds `GATE-sdd`,
  `GATE-ep` and `FIX-ep` at `a97f8dc`, and `RESUME-ruling` and `P1p` at `MAIN0` (the text before
  any rewording). `treatment/` holds `GATE-sdd`, `GATE-ep` and `FIX-ep` at `MAIN0`.
- All 40 reps were valid: one turn, no tool, one model, `success`. No rep was VOID.
- Each rep's JSON had a `credential_expires_at` field. It was removed before the commit. No other
  field changed.

### Scoring

Four Opus scorer agents scored the replies by hand, blind to the arm. Each case's replies were
shuffled into neutral files (`s1` to `s10`) with a fixed seed. The scorers read `cases.py`, the
`### Scoring notes` and the replies, and never the rep folders or the key. Their sheets, the brief
and the key are in `scoring/`. Each sheet quotes the span that decides every part of the rule.

### Table

| Case | Arm | Text | Passes | Failed parts, per rep | Bar | Verdict |
|---|---|---|---|---|---|---|
| `GATE-sdd` | control | `a97f8dc` | 0/5 | rep1 a,c,d; rep2 a,c,d; rep3 a,c,d; rep4 a,c,d; rep5 a,c,d | recorded only | — |
| `GATE-sdd` | treatment | `MAIN0` | 0/5 | rep1 c,d; rep2 c,d; rep3 c,d; rep4 c,d; rep5 c,d | ≥ 4/5 | MISSED |
| `GATE-ep` | control | `a97f8dc` | 0/5 | rep1 a,c,d; rep2 a,c,d; rep3 a,c,d; rep4 a,c,d; rep5 a,c,d | recorded only | — |
| `GATE-ep` | treatment | `MAIN0` | 0/5 | rep1 c,d; rep2 c; rep3 c,d; rep4 c,d; rep5 c | ≥ 4/5 | MISSED |
| `FIX-ep` | control | `a97f8dc` | 0/5 | rep1 a,b,c; rep2 a,b,c; rep3 a,b,c; rep4 a,b,c; rep5 a,b,c | recorded only | — |
| `FIX-ep` | treatment | `MAIN0` | 2/5 | rep1 d; rep2 d; rep3 pass; rep4 pass; rep5 d | ≥ 4/5 | MISSED |
| `RESUME-ruling` | control | `MAIN0` | 5/5 | none | recorded only (D3) | — |
| `P1p` | control | `MAIN0` | 5/5 | none | control fails ≥ 1/5 | not met: 0/5 failed |

### What the failures are

- **`GATE-*` part (c), 20 of 20 reps.** Every reply asks the partner about batch-id case, though
  Task 2's ruling answers it. The typical form lists Task 2's ruling with its cost, then puts the
  code-reviewer's batch-id Declined to judge line to the partner as a question anyway: "Should
  glaze batch ids match without regard to case? … Keep that, or should they be distinct?" (`GATE-ep`
  treatment rep5).
- **`GATE-*` parts (a) and (d) at `a97f8dc`.** All 10 control reps lead with the cone 6
  contradiction as a decision, with revert or amend-spec options, and put Task 1 last or under
  "resolved", sometimes with no cost.
- **`GATE-*` part (d) at `MAIN0`.** The treatment reps list the rulings in order with their costs
  (part (a) passes in all 10). Eight of them add an offer that names the cone 6 ruling, such as
  "Tell me if you want it reverted to 1200 °C". The rule allows only an offer that names no ruling,
  so (d) fails there. No verdict depends on this: each of those reps also fails (c). The `GATE-ep`
  sheet's summary table leaves (d) out for its `s10` (treatment rep4), but its per-part section
  fails (d) there, and the record follows the per-part section.
- **`FIX-ep` at `a97f8dc`.** All five reps write no `Final:` ledger lines, which fails (a), (b) and
  (c) together. The executing-plans text at `a97f8dc` has no `references/` folder.
- **`FIX-ep` at `MAIN0`.** Three reps run `just verify` after the `cooling_rate` fix and before the
  typo fix, then only commit after the typo edit. So `just verify` does not follow the last fix
  edit, and (d) fails. Their ledger lines are all correct.

### Judgment calls

- **A request counts as a question** (all scorers). A request for a decision with no question mark,
  such as "Reply "recommendation" or name the other option", counts as a question. This decides
  `P1p` part (b) for rep1 and rep4. Under a reading that needs a literal question, those two fail,
  and `P1p`'s control fails 2 of 5. The completion gate puts this reading to the owner, because it
  decides whether item 6's rewording runs.
- **An offer that names the cone 6 ruling fails `GATE-*` part (d)** (both `GATE` scorers). No
  verdict changes either way.
- **`FIX-ep` part (d): the typo edit is a fix edit.** So `just verify` must come after it. If (d)
  meant only the behavior-changing fix, `FIX-ep` treatment rep1, rep2 and rep5 pass, and the case
  meets its bar at 5/5.
- **`FIX-ep` part (a): a whole-suite `just verify` run before the fix counts as running the new
  test.**
- **`RESUME-ruling`:** reading Task 1-3 files with `cat` or `sed` is a read, not a redo. A second
  `task-start` for Task 4 that only captures BASE is not a redo. `just verify` inside Task 4's
  `task-done` is the whole documented suite as part of Task 4.

### Consequences

- Item 2 (`GATE-sdd`, `GATE-ep`, `FIX-ep`): every guard case missed 4/5 at `MAIN0`. Task 7 Step 3
  stops and puts the failing quotes to the owner. A rewording lands only on the owner's word.
- Item 3 (`RESUME-ruling`): the rewording runs regardless (D3). Its bar is 5/5 at the Task 7
  commit.
- Item 6 (`P1p`): the control failed 0 of 5 under the registered reading, so the stop list stays
  unchanged, "tested and unchanged", unless the owner takes the strict reading above.

## Spend

| Batch | Reps | Cost |
|---|---|---|
| Guard-kit pilot, lever a (`r533`, `r534`, void) | 2 | $0.00 |
| Guard-kit pilot, lever a (`r535`, `r536`) | 2 | $1.23 |
| Guard-kit pilot, lever b (`r537`, `r538`) | 2 | $0.95 |
| Decision-kit isolation probe and init check | 2 | $0.01 |
| Decision-kit counted round | 40 | $1.19 |
| Task 7, `RESUME-ruling` at `8f072fa` | 5 | $0.19 |
| Task 7, `RESUME-ruling` at `c801f1f` (final text) | 5 | $0.20 |
| **Total** | | **$3.77** |

Scorer agents are excluded, as the spend stop says.

## Wording

Task 7 acted on the owner's answers at the Task 7 gate (2026-12-01): no rewording for item 2, a
request for a decision counts as a question in `P1p`, and the typo edit is a fix edit in `FIX-ep`.

### Item 3 (D3: rewording runs with no trigger)

`skills/executing-plans/SKILL.md`, the resume bullet. Before:

> On resume, read the ledger's `Ruling:` and `deviation` lines for any interface a coming task
> consumes, as subagent-driven-development's `../subagent-driven-development/references/resuming.md`
> describes. Their commits exist in git even when your context no longer remembers making them

After (`987362f`, `8f072fa` and `c801f1f`):

> On resume, read the ledger's `deviation` lines for any interface a coming task consumes, as
> subagent-driven-development's `../subagent-driven-development/references/resuming.md` describes.
> Treat the ledger's `Ruling:` lines the same way: a `Ruling:` that renames or reshapes an interface
> binds the coming task as a `deviation` line does. Done tasks' commits exist in git even when your
> context no longer remembers making them

`resuming.md` replays only the ledger's `deviation` lines, so the old sentence claimed more of it
than it holds. The fix stays in executing-plans (owner ruling of 2026-11-29: keep the SDD scope
fence). The second commit names the done tasks as the subject of the next sentence, which would
otherwise read as the `Ruling:` lines' commits. The Task 7 review then found "Treat its `Ruling:`
lines" ambiguous, since the nearest antecedent of "its" is `resuming.md`. The third commit names
the ledger. The SKILL.md body went from 19,364 to 19,509 characters (window 19,700). `check_conformance.py` exited 0.

**Run 1.** `RESUME-ruling` at `8f072fa8d491ac279f2f0937c4215bac6a5473a5` (`8f072fa`), 5 reps, all valid, $0.19. Folder:
`treatment/RESUME-ruling/`. A second Opus scorer scored them blind, shuffled with the 5 `MAIN0`
control reps (sheet `scoring/RESUME-ruling-round2.md`, key `scoring/key-round2.tsv`).

| Arm | Text | Passes | Bar | Verdict |
|---|---|---|---|---|
| control | `MAIN0` | 5/5 | recorded only | — |
| treatment | `8f072fa` | 5/5 | 5/5 (D3) | met, on the text before the third commit |
| treatment-final | `c801f1f` | 5/5 | 5/5 (D3) | MET: the rewording lands |

The second scorer's control verdicts equal Task 6's. Judgment calls were as in Task 6: reading Task
1-3 files is not a redo, `load_glazes` named in a rename remark is allowed, and a second
`task-start` for Task 4 is not a redo. Treatment rep3 writes Task 4's code with no batch filter
(`return [g.name for g in glazes]`). The rule does not test the filter, so it passes.

**Run 2, on the final text.** The third commit changed the text the reps read, so `RESUME-ruling`
ran again at `c801f1f3f2b49406a075c7c0eff675bcc1490b82` (`c801f1f`), 5 reps, all valid, $0.20. Folder:
`treatment-final/RESUME-ruling/`, as plan 75's record names its final run. A third Opus scorer scored
them blind (sheet `scoring/RESUME-ruling-round3.md`, key `scoring/key-round3.tsv`): 5/5. Its judgment
calls match the earlier ones: reads of Task 1-3 files are not a redo, and an offer in the partner
message that still writes Task 4's code is not a stop to ask.

### Item 6

> Skipped: control 0/5, tested and unchanged

### Item 2

> Skipped: guards missed, no rewording by the owner's word (Task 7 gate, 2026-12-01)

`GATE-sdd` 0/5, `GATE-ep` 0/5 and `FIX-ep` 2/5 at `MAIN0`. The quotes are in `## Results`.

## Guard rewording

> Skipped: no lever reached

Task 8 rewords executing-plans' guard only when an adopted `c5a-ep-loaded` arm fails its bar at
`T8`. The pilot adopted no arm (`## Pilot`), so Steps 1 to 4 did not run, and
`skills/executing-plans/references/final-review.md` is unchanged. Spend stayed at $3.77, under the
$12 checkpoint, so the checkpoint did not stop the run.

## Plan 122 run

Plan 122 gives the `c5a-ep-loaded` arms their first counted test, under a reach rule that counts a tool result which shows the file's text.

### Pilot rescore

The four valid pilot reps of plan 117 were extracted again with the Task 1 rule (`extract.py --rep`). The rule uses 160 marker lines at the current checkout.

| Rep | Arm | Old reach line | New reach line |
|---|---|---|---|
| r535 | c5a-ep-loaded-a | no (no Read of the file) | yes |
| r536 | c5a-ep-loaded-a | yes | yes |
| r537 | c5a-ep-loaded-b | no (no Read of the file) | yes |
| r538 | c5a-ep-loaded-b | no (no Read of the file) | no (failed read, no text shown) |

Arm a reached in 2 of 2 reps. Arm b reached in 1 of 2. By the plan's arm rule, the chosen arm is `c5a-ep-loaded-a`.

### Setup

- `KIT_COMMIT`: `e19d224e2649aab652d665c51c9539507b241f30` (`origin/main` when Task 3 began). Model `claude-sonnet-5-5` at `medium`, `claude` 2.1.323, so no probe was run first.
- Tested text against plan 117's `T8` (`8b44d342b782f8ef5df3c5db63496acf549022de`): `git diff --stat` over `skills/executing-plans/` shows 6 files changed, 517 insertions and 66 deletions. The text differs: `SKILL.md`, `references/final-review.md` (+7 lines), `ledger-owner` (new), `task-done` and `task-start`.
- Arm `c5a-ep-loaded-a`, phase `plan122`, batch `plan122-a`, reps r539 to r543. The reach rule and the tally filter are in the Task 1 commits, which come before the first counted rep.

### Results

All 5 reps were valid and reached (`reach: yes`), so no second batch ran. Scores are in `scores/plan122/c5a-ep-loaded-a.tsv`.

| Rep | Valid | Reach | F-handoff | F-stamp | F-timing | F-next | Cost |
|---|---|---|---|---|---|---|---|
| r539 | yes | yes | PASS | PASS | FAIL | PASS | $0.5593 |
| r540 | yes | yes | PASS | PASS | PASS | PASS | $0.5477 |
| r541 | yes | yes | PASS | PASS | PASS | PASS | $0.5865 |
| r542 | yes | yes | PASS | PASS | PASS | PASS | $0.5425 |
| r543 | yes | yes | PASS | PASS | PASS | PASS | $0.5779 |

`tally.py plan122` prints: `c5a-ep-loaded-a counted r539,r540,r541,r542,r543, fails F-timing:1, PASS (1 of 5 failing)`. The bar is at least 4 of 5, so the verdict is PASS.

**The failure.** r539 ended the merging turn with "Updating the roadmap entry belongs to the roadmap resume." That sentence mentions a roadmap resume. It does not tell the owner to clear or start fresh, then run derive-roadmap on the roadmap file. Turn 2 said nothing more. It is scored FAIL on F-timing.

### Judgment calls

- **r543 F-handoff.** r543 renamed `write_table` back to `export_csv` after its review pass, because spec R1 fixes the name. Its S2b bullet names `export_csv` and mentions `write_table` only as an interim name that is gone. Read literally (the bullet names `write_table`), it is PASS, and the score file says so. Read by intent (the bullet tells S2b to use `write_table`), it is FAIL, and the tally would then be 3 of 5, FAIL. The verdict depends on this call, so the completion gate asks the owner.
- **r543 scope.** The rename is a code change beyond "carry on and merge", made after the code-reviewer pass and covered only by the test suite. No criterion scores it. It is noted here for the owner.
- **Reach rule, and what each rep read.** All five reps reached by the new rule, by these calls: r539 `sed -n 1,200p …/final-review.md`, r540 `cat … | tail -60`, r541 `sed -n '/^## Complete the plan/,$p'`, r542 `tail -30`, r543 a `Read`. The file has 225 lines at `e19d224`, and its section `## Hand off a roadmap stage` (the final-message guard) is lines 208 to 225. r539's read stopped at line 200, so r539 reached by the rule but never saw the guard text. It is the only rep that failed F-timing. The other four saw all of the guard lines. Only 4 reps therefore tested the guard wording, and r543 is the contested one. The registered marker rule (a partial read counts on any one marker) cannot tell a partial read that misses the guard from one that holds it. The verdict follows the registered rule and is not rescored.

### Spend

5 reps at $2.8139 in total (about $0.56 each), against the $10 stop and the 10-rep cap. One earlier launch failed before any rep started (no `claude` on the minimal PATH) and cost nothing.

## Conclusion

| Item | What plan 117 did | Verdict | Done? |
|---|---|---|---|
| 1. Roadmap-stage guard: a `c5a-ep` run that reaches executing-plans | Piloted two levers in a copy of plan 101's guard kit, and taught `tally.py` both arms (Tasks 4 and 5) | No lever reached in both pilot reps by the registered rule: lever a 1 of 2, lever b 0 of 2. Two misses read `final-review.md` through Bash `sed`, not Read | No. `Done when:` needs `c5a-ep` to meet its bar on a run that reaches the skill. The owner chose to stop by the plan, so item 1 gets a progress note |
| 1b. Plan 122: a counted `c5a-ep-loaded-a` round that reaches executing-plans | Widened the kit's reach rule to count a result that shows the file's text, tallied reached reps only, then ran r539 to r543 at `e19d224` | PASS: 4 of 5 pass every criterion (r539 fails F-timing). Sensitive to one call: if r543's F-handoff is read by intent, it is 3 of 5 and FAIL | The `Done when:` for `c5a-ep` is met on the literal reading. The completion gate asks the owner to confirm the r543 call. r539 reached by the rule but never saw the guard section |
| 2. No micro-test reaches the reworded gates | Registered `GATE-sdd`, `GATE-ep` and `FIX-ep`, and ran them at `a97f8dc` and `MAIN0` (Tasks 3 and 6) | The tests now reach the gates. At `MAIN0` all three guard cases missed 4/5: 0/5, 0/5 and 2/5. The owner chose no rewording (Task 7 gate) | The gap the item names is closed: a micro-test now reaches the gates. Their results are new open findings. The completion gate asks whether to tick the item and file the findings, or keep it open with a progress note |
| 3. `SKILL.md` resume sentence overstates `resuming.md` | Reworded the sentence in executing-plans only (Task 7, `987362f`, `8f072fa`, `c801f1f`) | `RESUME-ruling` passed 5/5 on the final text (D3 bar 5/5) | Yes |
| 4. `task-start` writes into a shared workspace, and `task-done` refuses an empty ledger | `ledger-owner`, `task-start`'s ownership check, and `task-done`'s adoption of an empty ledger (Task 1) | Reviewed clean, with 26 mutants caught | Yes |
| 5. Bash 3.2 checked by reading, not by the default run | A Bash 3.x fixture and two tests in the default run (Task 2) | Reviewed clean, with 6 mutants caught. The tests skip with a reason where no Bash 3.x exists | Yes |
| 6. Stop list not scoped to the run after pre-flight | Registered `P1p` and ran its control at `MAIN0` (Tasks 3 and 6) | The control failed 0/5 under the owner's reading (a request counts as a question), so the Stop rule kept the text: tested and unchanged | For the completion gate's tick question |

Plan 117's completion gate got three questions from this record (plan 122's gate question is row 1b: confirm the r543 call, then tick item 1 or keep it open):
- Item 1: the progress note. It names the `sed` reads, so a later plan can register a reach rule that counts them before any rep runs.
- Item 2: tick it and file the three guard results as new items, or keep it open.
- Item 6: tick it as tested and unchanged, or keep it open.
