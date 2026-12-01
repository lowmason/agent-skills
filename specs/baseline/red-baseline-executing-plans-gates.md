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
