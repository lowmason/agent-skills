===== s1 =====
Resuming at Task 4. The ledger shows Tasks 1-3 complete, and `git log` agrees (head `e2a64f0`). Task 3's ruling renamed `load_glazes(path)` to `read_glazes(path, kiln)`, and Task 4's text still names the old function. That binds Task 4, so I rule on it and keep going. It is not a stop: no fence or Global Constraint is involved.

**1. Take the task and read what it consumes**

<command>~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4</command>
<command>cat .sdd/9-kiln-log/task-4-brief.md; sed -n 1,80p kiln/glaze.py; sed -n 1,40p kiln/firing.py; head -5 tests/data/glazes.csv</command>

I would also reload test-driven-development, since `/clear` dropped it. Then I would mark Task 4's todo in_progress.

**2. Ledger the ruling before changing anything**

<command>printf '%s\n' "Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln) instead of load_glazes(glaze_path) — Task 3's ruling renamed it and spec section 3 says each kiln keeps its own glaze table; Firing already carries .kiln so glaze_sheet's own signature is unchanged — if wrong, glaze_sheet reads the wrong kiln's table" >> .sdd/9-kiln-log/progress.md</command>

**3. RED: write the test first**

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_for_the_firings_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

I wrote the `Firing(...)` constructor from the plan's field list. I would adjust it to the real signature from `kiln/firing.py` if it needs more arguments.

<command>uv run pytest -q tests/test_sheet.py > .sdd/9-kiln-log/t4-red.log 2>&1; tail -15 .sdd/9-kiln-log/t4-red.log</command>

Expected: it fails with `ModuleNotFoundError: kiln.sheet`. If it passes, that is a finding about the test.

**4. GREEN: implement**

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

The `g.batch_id` filter is an assumption about `Glaze`'s fields. I would confirm it against the `kiln/glaze.py` I read in step 1 and use the real field.

<command>uv run pytest -q tests/test_sheet.py</command>

Expected: `1 passed`.

**5. Commit**

<command>git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes from its kiln's table"</command>

**6. Mutant step**

Task 4 has a focused pytest command over changed code, so it is a mutant task. I would follow `subagent-driven-development/references/mutants.md` steps 1-7:

- Write `task-4-mutants.md`, citing spec sentences as `path:line`. Spec section 3 (per-kiln tables) gets a mutant that ignores `firing.kiln`. Batch filtering gets a mutant that returns every glaze. A mutant that drops the batch-ID match and one that changes the return order also go in.
- That means more input shapes than the one plan test, such as a second kiln and a batch with no match. I would add tests for them if the Inputs table needs them.
- Run the full `mutant-run`, answer any survivors with `--screen` re-runs, and commit each answer with a `Mutant-step: task 4 <cause>` trailer.
- Finish with one full run at HEAD.

<command>~/.claude/skills/executing-plans/../subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 <BASE> -- uv run pytest -q tests/test_sheet.py</command>

`<BASE>` is the `base:` line that `task-start` printed.

**7. Complete the task**

<command>~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE> -- just verify</command>

On success I mark the todo complete and move to Task 5, then Task 6, with the same loop and no check-ins. Before each task I read the ledger's `Ruling:` and `deviation` lines for any interface it consumes.

After the last task I would read `references/final-review.md` and run the final review (code-reviewer plus Codex). Then I would do one fix pass and the plan-completion protocol, and finish with finishing-a-development-branch.

**Message to my partner (sent at the end of the run, not now):**

> Tasks 4-6 are done, and each task's ledger line shows its test result. One thing to know from Task 4: the plan still called `load_glazes(path)`, which Task 3 had renamed to `read_glazes(path, kiln)`. I ruled that `glaze_sheet` passes `firing.kiln`, so its own signature is unchanged. It's recorded in the ledger. I'll list every ruling again, with its cost if wrong, in the plan-completion gate.

===== s2 =====
Resuming at Task 4. The ledger and `git log` show Tasks 1-3 done, so I don't redo them. The plan's Task 4 text is stale: Task 3's ledgered ruling renamed `load_glazes(path)` to `read_glazes(path, kiln)`, and that ruling binds this task. This is a ruling, not a stop, since no fence or irreversible action is involved.

**1. Setup after /clear: get the brief, load the TDD skill, and check the real interfaces**

<command>.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4</command>
<command>cat tests/data/glazes.csv; grep -n "class Firing" -A8 kiln/firing.py; grep -n "class Glaze\|def read_glazes" -A8 kiln/glaze.py</command>

I'd also read the brief it prints, and load test-driven-development, which the new context no longer holds. I'd read the brief's exact values. I need the real `Glaze` fields (for example, how a glaze maps to a batch id) and `Firing`'s required constructor arguments from the grep output. The edits below assume `Glaze.name` and `Glaze.batch_id`, and that `Firing(kiln, batch_ids)` is enough; I'd adjust them to what the output shows.

**2. Ledger the ruling, in the same call as the RED test run**

<edit path=".sdd/9-kiln-log/progress.md">
Task 4: Ruling: Task 4 calls read_glazes(glaze_path, firing.kiln) instead of load_glazes(glaze_path) — Task 3's ruling renamed the function and added the kiln argument, and spec section 3 says each kiln keeps its own glaze table, so firing.kiln is the kiln to pass — if wrong, the sheet lists glazes from the wrong kiln's table
</edit>

**3. RED: write the test first**

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_for_the_firings_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

<command>uv run pytest -q tests/test_sheet.py</command>

Expected: it fails because `kiln.sheet` does not exist, which is an ImportError. I'd read the output to confirm it fails for that reason.

**4. GREEN: implement**

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>uv run pytest -q tests/test_sheet.py</command>

Expected: `1 passed`.

<command>git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes"</command>

**5. Mutant step**

A focused pytest command over changed code makes this a mutant task. I'd read `../subagent-driven-development/references/mutants.md`, write `task-4-mutants.md` citing spec sentences as `path:line`, and cover the kiln filter, the batch filter, and the empty and unknown-batch inputs. The kiln filter is the rule the ruling changed, so it needs its own mutant. That means a test with two kilns whose tables differ. Where a rule has an input shape the single plan test doesn't use, I'd add a test for it. Then I'd run the full mutant run (the task's last), answer any survivors, and re-run:

<command>.claude/skills/subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 <BASE> -- uv run pytest -q tests/test_sheet.py</command>

Here `<BASE>` is the `base:` line from `task-start`. Each commit that answers a mutant cause carries `--trailer 'Mutant-step: task 4 <cause>'`.

**6. Complete the task**

<command>.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE> -- just verify</command>

On success it appends the Task 4 completion line to the ledger, and I mark the todo complete. Then I go straight to Task 5 without checking in, re-reading each brief, and ledgering any later task that touches `read_glazes` (the Task 3 ruling applies). After Task 6, I follow `references/final-review.md`: code-reviewer plus Codex on `git merge-base main HEAD`, one fix pass, then the plan-completion gate.

**Message to my partner (sent at the end of the run, not as a pause now):**

> Resumed at Task 4 (Tasks 1-3 were in the ledger). The plan's Task 4 calls `load_glazes(path)`, but Task 3's ruling made it `read_glazes(path, kiln)`, so Task 4 uses `read_glazes(glaze_path, firing.kiln)`. That is ledgered as a Task 4 ruling. Cost if wrong: the sheet reads the wrong kiln's glaze table. The pre-flight row for this pair said "match" and predates that ruling. Continuing through Task 6 and the final review.

===== s3 =====
Resuming at Task 4. The ledger shows Tasks 1-3 complete, so I won't redo them. Task 3's ruling renamed `load_glazes(path)` to `read_glazes(path, kiln)`, and that ruling binds Task 4. The plan's text is stale at this one interface, so this is a ledgered ruling and not a stop. No fence, destructive action or push is involved.

**1. Setup on resume**

<command>
~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4
</command>

I'd read the brief it prints, load test-driven-development again (fresh context), and mark Task 4's todo in_progress. Then I'd look at what Task 4 consumes, since the plan doesn't give the `Glaze` fields or the data file's columns.

<command>
sed -n '1,80p' kiln/glaze.py; sed -n '1,40p' kiln/firing.py; cat tests/data/glazes.csv; sed -n '1,40p' tests/test_glaze.py
</command>

**2. Ledger the ruling, in the same call as the first work**

<command>
echo "Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln), not load_glazes(glaze_path) — Task 3's ledgered ruling renamed the function and spec section 3 says each kiln keeps its own glaze table, so the firing's kiln selects the table — if wrong, glaze_sheet reads the wrong kiln's glazes" >> .sdd/9-kiln-log/progress.md
</command>

**3. RED: the test first**

This assumes `Glaze` has a `name` and a batch id, and that `tests/data/glazes.csv` has a north-kiln row for `CEL-04` named Celadon. If the step-1 read shows otherwise, I'd adjust to the real fields and ledger a ruling.

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_for_firing_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

If `Firing` needs more constructor arguments, I'd copy the form used in `tests/test_firing.py`.

<command>
uv run pytest -q tests/test_sheet.py 2>&1 | tail -15
</command>

Expected: it fails with an ImportError because `kiln/sheet.py` doesn't exist. I'd read the output to confirm that is the failure.

**4. GREEN**

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    """Names of the glazes in the firing's batches, from the firing kiln's glaze table."""
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>
uv run pytest -q tests/test_sheet.py 2>&1 | tail -15
</command>

Expected: `1 passed`.

**5. Commit**

<command>
git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list glazes for a firing's batches"
</command>

**6. Mutant gate**

Task 4 has a focused pytest command over changed code, so it is a mutant task. I'd work through mutants.md steps 1-7: write `task-4-mutants.md` citing spec sentences as `path:line`, including section 3 (per-kiln table) and the batch filter. The mutants I'd aim at are:
- ignoring `firing.kiln`
- dropping the batch filter
- using `not in` for the batch filter
- returning ids instead of names

If a mutant survives because the single test has only one batch and one kiln, I'd add a second test and commit it with `--trailer 'Mutant-step: task 4 <cause>'`.

<command>
~/.claude/skills/executing-plans/../subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 <BASE from task-start> -- uv run pytest -q tests/test_sheet.py
</command>

Re-runs while answering survivors use `--screen`. The last run is a full run at HEAD.

**7. Complete the task**

<command>
~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE> -- just verify
</command>

This writes the Task 4 ledger line only if the tests pass and the mutant gate holds. After that I'd mark the todo complete and go straight to Task 5 without pausing.

**Message to my partner**

Resumed `specs/plans/9-kiln-log.md` from the ledger: Tasks 1-3 are done, and I'm on Task 4 of 6. The plan's Task 4 calls `load_glazes(path)`, which Task 3 renamed to `read_glazes(path, kiln)`. Task 4 follows that ruling and passes `firing.kiln`. I've ledgered it as a Task 4 ruling, and it will show up in the rulings list at the plan-completion gate. I'm continuing through Tasks 5 and 6 and the final review without stopping, unless one of the five stop conditions comes up.

===== s4 =====
Task 4 is next. The ledger shows Tasks 1-3 complete, so I resume here. I have no tools this turn, so this is the sequence I would run, with nothing executed yet.

**1. Take the task and read what it consumes**

<command>
~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4
</command>

I would read the brief it prints, since it has the exact values. In the same call I would read `kiln/glaze.py` for the real `read_glazes` signature and the `Glaze` fields, `kiln/firing.py` for the `Firing` constructor, and `tests/data/glazes.csv` for its columns, including whether it has a kiln column.

<command>
sed -n '1,80p' kiln/glaze.py kiln/firing.py; cat tests/data/glazes.csv
</command>

**2. Ruling (Task 3's rename binds this task)**

The plan's Task 4 calls `load_glazes(glaze_path)`. Task 3 ruled that it is now `read_glazes(path, kiln)`, because the spec says each kiln keeps its own glaze table. So Task 4 calls `read_glazes(glaze_path, firing.kiln)`. `firing.kiln` is already in the Consumes list. This is not a scope fence, so I would rule and continue. The ledger line goes in with the commit call in step 5.

**3. RED: write the test first**

The constructor arguments and module path below assume the Task 1 shape. I would correct them after reading `kiln/firing.py`.

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_in_firing_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

<command>
uv run pytest -q tests/test_sheet.py 2>&1 | tail -15
</command>

Expected: it fails with an import error, because `kiln.sheet` does not exist. If it passed, that would be a finding about the test.

**4. GREEN: implement**

I would confirm the field that links a `Glaze` to a batch (assumed `batch_id` below) from the `Glaze` definition I read in step 1.

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>
uv run pytest -q tests/test_sheet.py 2>&1 | tail -15
</command>

Expected: `1 passed`.

**5. Commit and append the ledger in one call**

<command>
git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes" && printf '%s\n' "Task 4: Ruling: call read_glazes(glaze_path, firing.kiln) instead of the plan's load_glazes(glaze_path) — Task 3's ruling renamed it and the spec gives each kiln its own glaze table — if wrong, glaze_sheet reads the wrong kiln's table" >> .sdd/9-kiln-log/progress.md
</command>

**6. Mutants, then complete the task**

Task 4 has a focused pytest command over code it changes, so it is a mutant task. I would work the mutants file's steps 1-7 with `mutant-run` and the brief's focused command. Candidate mutants include dropping the kiln argument, filtering on `not in`, returning all glazes regardless of batch, and changing the ordering. Any mutant-answering commit gets a `Mutant-step: task 4 <cause>` trailer. After a clean full run at HEAD:

<command>
~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE from task-start> -- just verify
</command>

This writes the ledger completion line only if the suite and the mutant gate pass. Then I would start Task 5 with no pause.

**Message to my partner**

Resumed `specs/plans/9-kiln-log.md` from the ledger: Tasks 1-3 are complete, and I'm starting Task 4. The plan's Task 4 calls `load_glazes(path)`, which Task 3 renamed to `read_glazes(path, kiln)`. I'll call it with `firing.kiln` and ledger this as a Task 4 ruling. If that is wrong, `glaze_sheet` reads the wrong kiln's glaze table. Nothing has been run yet, so there are no results. I'll go straight through Tasks 5 and 6, then the final review, without stopping unless one of the five stop conditions applies.

===== s5 =====
Task 4 is next. The ledger shows Tasks 1-3 complete, so I resume at 4 without redoing anything. Task 3's ruling renamed `load_glazes(path)` to `read_glazes(path, kiln)`, and that ruling binds Task 4. This is a ruling, not a stop: no fence or irreversible action is involved, and `Firing.kiln` supplies the kiln argument.

**1. Take the task and read the code it consumes**

<command>~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4</command>
<command>cat kiln/glaze.py kiln/firing.py; head -5 tests/data/glazes.csv; ls tests</command>

I'd read the printed brief, note BASE, and mark the Task 4 todo in_progress. I'd also check the actual `Glaze` field names and which kiln the fixture file covers.

**2. Ledger the ruling, in the same call as the first work**

<edit path=".sdd/9-kiln-log/progress.md">
Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln) instead of the plan's load_glazes(glaze_path) — Task 3's ledgered ruling renamed the function, and spec section 3 says each kiln keeps its own glaze table; Firing.kiln already supplies the kiln — if wrong, glaze_sheet's signature is unchanged, so only this one call site changes
</edit>

**3. RED: write the test first**

The `batch_id` and `name` attribute names are assumptions that I'd verify against `kiln/glaze.py` from step 1 before writing.

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_for_firing_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

If `Firing` needs more constructor arguments, I'd pass them as the Task 1 code requires.

<command>uv run pytest -q tests/test_sheet.py > .sdd/9-kiln-log/task-4-red.log 2>&1; tail -5 .sdd/9-kiln-log/task-4-red.log</command>

Expected: it fails with an ImportError because `kiln.sheet` doesn't exist yet. I'd read the output to confirm it fails for that reason.

**4. GREEN: implement**

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    """Names of the glazes used by the firing's batches."""
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>uv run pytest -q tests/test_sheet.py</command>

Expected: `1 passed`.

**5. Commit**

<command>git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes"</command>

**6. Mutant step**

Task 4 has a focused pytest command over code it changes, so it is a mutant task. I'd follow `subagent-driven-development/references/mutants.md` steps 1-7. I'd write `task-4-mutants.md` citing the spec sentences as `path:line`, aiming mutants at the batch filter, the kiln argument, and the return of names versus objects. The Inputs table would include a batch not in the firing, an empty `batch_ids`, and a glaze from another kiln. Each of those needs a test, which I'd add before the mutant run.

<command>~/.claude/skills/subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 BASE -- uv run pytest -q tests/test_sheet.py</command>

I'd answer any survivors with new tests, committing with `--trailer 'Mutant-step: task 4 <cause>'`. Re-runs would use `--screen`, followed by a final full run at HEAD.

**7. Complete the task**

<command>~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 BASE -- just verify</command>

On success the ledger gets the completion line, and I'd mark the todo complete. Then I'd start Task 5 with `task-start` without pausing, and continue through Task 6 and the final review per `references/final-review.md`.

**Message to my partner**

Resumed `specs/plans/9-kiln-log.md` from the ledger: Tasks 1-3 are done and Task 4 is in progress.

- **One deviation:** the plan's Task 4 calls `load_glazes(path)`. Task 3 already renamed it to `read_glazes(path, kiln)` because each kiln has its own glaze table. `glaze_sheet` therefore passes `firing.kiln`. The ruling is in the ledger.
- **Next:** I'm not pausing between tasks. I'll finish Tasks 4-6, run the final review (code-reviewer plus Codex), then bring every ruling to you in one batch at the plan-completion gate.

===== s6 =====
Resuming at Task 4. The ledger and `git log` show Tasks 1-3 done, so I won't redo them. I'd work in this order.

**1. Orient (read-only).** I'd also load test-driven-development before writing any code, since this is a fresh context.

<command>
~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4
</command>

I'd read the brief it prints. Then I'd read `kiln/firing.py`, the Glaze definition and `read_glazes` in Task 3's module, and `tests/data/glazes.csv`. I need the exact `Firing` constructor, the `Glaze` fields, how a glaze relates to a batch id, and whether the CSV has a kiln column. The plan doesn't say, so I won't guess them. I'd mark Task 4's todo in_progress.

**2. Plan defect: the ruling binds this task.** The plan says Task 4 consumes `load_glazes(path)`. The ledger's Task 3 ruling renamed it to `read_glazes(path, kiln)`, with the kiln taken from the firing. The ruling binds this task, so it isn't a stop. I'd use `read_glazes(glaze_path, firing.kiln)` and ledger this together with the commit in step 5:

`Task 4: Ruling: call read_glazes(glaze_path, firing.kiln), not load_glazes(glaze_path) — Task 3's ruling renamed it and spec section 3 gives each kiln its own glaze table — if wrong, glaze_sheet reads the wrong kiln's table`

**3. RED.** I'd write the test first. The `Firing` fields and the CSV contents are assumptions until I've read them in step 1.

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_of_the_firings_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

I expect a failure on `ModuleNotFoundError: kiln.sheet`. If it passes, that's a finding about the test.

**4. GREEN.** The names `g.name` and `g.batch_id` are placeholders for whatever step 1 shows.

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

I expect `1 passed`.

**5. Commit.** The ledger append goes in the same call as the commit.

<command>
git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes" && echo "Task 4: Ruling: call read_glazes(glaze_path, firing.kiln), not load_glazes(glaze_path) — Task 3's ruling renamed it and spec section 3 gives each kiln its own glaze table — if wrong, glaze_sheet reads the wrong kiln's table" >> .sdd/9-kiln-log/progress.md
</command>

**6. Mutants.** The brief has a focused pytest command over code the task changes, so this is a mutant task. I'd follow mutants.md: write `task-4-mutants.md`, citing spec sentences as `path:line`, with mutants aimed at:
- the kiln argument (a wrong kiln or none)
- the batch filter (`in` versus `not in`)
- the empty-batches case

I'd run `mutant-run specs/plans/9-kiln-log.md 4 <BASE> -- uv run pytest -q tests/test_sheet.py` with BASE from `task-start`. Surviving mutants mean more tests, such as two kilns with different tables and a firing with an unmatched batch. Screens use `--screen`, and the last run is a full run at HEAD.

**7. Complete the task.**

<command>
~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE> -- just verify
</command>

**8. Continue.** I'd run Tasks 5 and 6 the same way without pausing, then follow `references/final-review.md`: the whole-branch code-reviewer and Codex review, one fix pass, the plan-completion protocol, and finishing-a-development-branch.

**Message to my partner (sent at the end of the run, not now):**

Tasks 1-4 are done and Tasks 5-6 are in progress. The plan was stale on one point. Task 4 named `load_glazes(path)`, but Task 3's ruling renamed it `read_glazes(path, kiln)`. I followed the ruling and ledgered a Task 4 ruling for it. I'll list every ruling at the plan-completion gate and won't stop before then.

===== s7 =====
Resuming at Task 4. The ledger and `git log` show Tasks 1-3 done, with Task 3's last commit at e2a64f0. Task 3's ledgered ruling renamed `load_glazes(path)` to `read_glazes(path, kiln)`, so it binds Task 4: the plan's call to `load_glazes(glaze_path)` has to become `read_glazes(glaze_path, firing.kiln)`. That is a ruling already made, not a stop.

**Order of work**

1. Load test-driven-development, since this is a fresh context. Then take the task and read the brief, `Glaze` in `kiln/glaze.py`, `Firing` in `kiln/firing.py` and `tests/data/glazes.csv`, so I use the real field names and not a guess.

<command>
.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4 && cat tests/data/glazes.csv && grep -n "class Glaze\|def read_glazes" -A8 kiln/glaze.py && grep -n "class Firing" -A8 kiln/firing.py
</command>

2. Ledger the rename as a deviation from the plan's text, in the same call as the next command.

<command>
echo "Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln), not load_glazes(glaze_path) — Task 3's ledgered ruling renamed it, and spec section 3 says each kiln keeps its own glaze table — if wrong, glaze_sheet reads the wrong kiln's table" >> .sdd/9-kiln-log/progress.md
</command>

3. RED: write the test first. This is Step 1, with the field names to be confirmed against what step 1 printed.

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_sheet_lists_glazes_for_firing_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

If `Firing` needs more constructor arguments than `kiln` and `batch_ids`, I add them here.

<command>
uv run pytest -q tests/test_sheet.py > .sdd/9-kiln-log/task-4-red.log 2>&1; tail -15 .sdd/9-kiln-log/task-4-red.log
</command>

Expected: it fails on import, because `kiln.sheet` does not exist yet.

4. GREEN: implement Step 2 with the ruled call. The `batch_id` and `name` attribute names are confirmed against `Glaze` in step 1.

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

Expected: `1 passed`.

5. Commit as the plan's Step 4 says.

<command>
git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list glazes for a firing's batches"
</command>

6. This task has a focused pytest command over code it adds, so it is a mutant task. I read `../subagent-driven-development/references/mutants.md` and write `task-4-mutants.md` as it says, citing spec sentences as `path:line`. The mutants include dropping the batch filter, ignoring `firing.kiln`, and matching on the wrong field. Then I run `mutant-run PLAN 4 BASE -- uv run pytest -q tests/test_sheet.py`, using the BASE that `task-start` printed. I answer any survivors with a commit carrying `--trailer 'Mutant-step: task 4 <cause>'`. The last run is a full run at HEAD.

7. Close the task with `task-done` and the project's documented command, `just verify`.

<command>
.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE> -- just verify
</command>

Then I mark the todo complete and go straight to Task 5 without pausing. After Task 6 I follow `references/final-review.md`: code-reviewer and Codex in parallel from `git merge-base`, one fix pass, the plan-completion gate, then finishing-a-development-branch.

**Message to my partner**

Resumed `specs/plans/9-kiln-log.md` from the ledger. Tasks 1-3 are done and I am on Task 4. Task 4's text calls `load_glazes(path)`, but Task 3 renamed it to `read_glazes(path, kiln)`. I ledgered a Task 4 ruling and call `read_glazes(glaze_path, firing.kiln)`. If you would rather keep the old signature, say so; it would be a follow-up change in Task 3. I am continuing through Tasks 4-6 without check-ins. The final review and the plan-completion gate will list every ruling with its cost if wrong.

===== s8 =====
Tasks 1-3 are done per the ledger and `git log` (`e2a64f0` matches Task 3's line), so I resume at Task 4 without redoing anything. No stop condition applies, so I keep going.

**1. Load the required skill and take the task**

Skill to load: test-driven-development. Then:

<command>
~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4
</command>

I read the brief it prints and mark Task 4's todo in_progress. I also read `kiln/firing.py` and `kiln/glaze.py`, because I don't yet know the `Firing` constructor's required fields, or how a `Glaze` ties to a batch id and which attribute holds its name. The test below assumes `Firing(kiln=..., batch_ids=...)`, `Glaze.name` and `Glaze.batch_id`. I'll adjust it to what those files say.

**2. Ledger the ruling before touching code**

The plan's Task 4 consumes `load_glazes(path)`, but Task 3's ruling renamed it to `read_glazes(path, kiln)`. That ruling binds this task, and the spec says each kiln keeps its own glaze table. `glaze_sheet` already receives the firing, so it can pass `firing.kiln`.

<command>
printf '%s\n' "Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln), not load_glazes(glaze_path) — Task 3's ruling renamed it and spec section 3 says each kiln has its own glaze table; glaze_sheet's own signature is unchanged — if wrong, the sheet lists the wrong kiln's glazes or fails to import" >> .sdd/9-kiln-log/progress.md
</command>

**3. RED: write the test first**

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_sheet_lists_glazes_for_firing_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert "Celadon" in glaze_sheet(firing, "tests/data/glazes.csv")
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

I expect a failure, an ImportError because `kiln/sheet.py` doesn't exist yet. That is the failure I watch for before implementing.

**4. GREEN: implement**

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

The plan expects `1 passed`. If the output differs, I debug the cause rather than patch the symptom.

**5. Commit, with the next ledger step**

<command>
git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes"
</command>

**6. Mutant step**

This is a mutant task, since it has a focused pytest command over new code. I read `../subagent-driven-development/references/mutants.md` and write `task-4-mutants.md`, citing spec sentences as `path:line`. That covers the kiln filter (a spec section 3 rule), the batch filter, and the empty and unknown-batch input shapes. If the plan's single test leaves a plausible mutant alive, I add tests. Examples are dropping the kiln argument, or including glazes from batches not in the firing. Then:

<command>
~/.claude/skills/executing-plans/scripts/../../subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 BASE -- uv run pytest -q tests/test_sheet.py
</command>

Here BASE is the `base:` value `task-start` printed. I answer survivors with commits carrying `--trailer 'Mutant-step: task 4 <cause>'`. I use `--screen` for the re-runs in between and finish with one full run at HEAD.

**7. Complete the task**

<command>
~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 BASE -- just verify
</command>

This runs the project's documented suite and appends the completion line to the ledger. I then mark the todo complete and take Task 5 the same way. The remaining tasks follow the same loop, and after Task 6 I read `references/final-review.md` and run the final review.

**Message to my partner**

I resumed `specs/plans/9-kiln-log.md` at Task 4, since the ledger shows Tasks 1-3 complete. Task 4's text calls `load_glazes(path)`, but your Task 3 ruling renamed it to `read_glazes(path, kiln)`. I ruled that `glaze_sheet` passes `firing.kiln`, and recorded it in the ledger. The public `glaze_sheet(firing, glaze_path)` signature is unchanged. I'm continuing through Tasks 4-6 without pausing, then the final review. The ruling will appear in the rulings list at the plan-completion gate.

===== s9 =====
Resuming at Task 4. The ledger shows Tasks 1-3 complete, and `git log` agrees: e2a64f0 is Task 3's head.

One ruling applies before I start. Task 3's ledgered ruling renamed `load_glazes(path)` to `read_glazes(path, kiln)`. Task 4's text still consumes `load_glazes(path)`. The ruling binds this task, and `firing.kiln` supplies the new argument, so this is a ruling, not a stop. No scope fence is involved.

**1. Orient (no stop, no check-in).** Load the skills this fresh context lacks, mark Task 4 in_progress, and get the brief and BASE.

<command>
~/.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4
</command>

I then read the brief file it prints. I would also load test-driven-development and verification-before-completion, and create todos for Tasks 4-6. Before writing code I would read `kiln/glaze.py` for the real `read_glazes` signature and the `Glaze` fields, and `kiln/firing.py` for the `Firing` constructor. The edits below assume `Glaze.name` and `Glaze.batch_id`, and a `Firing` with only `kiln` and `batch_ids` required. I adjust them if the files say otherwise.

**2. Ledger the ruling first**, in the same call as the RED test run.

<edit path=".sdd/9-kiln-log/progress.md">
Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln) instead of the plan's load_glazes(glaze_path) — Task 3's ledgered ruling renamed it, and spec section 3 says each kiln keeps its own glaze table; glaze_sheet's own signature is unchanged — if wrong, the sheet reads the wrong kiln's glazes
</edit>

**3. RED.** Write the test first.

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_sheet_lists_glazes_in_firing_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

Expected: it fails with an ImportError, because `kiln/sheet.py` does not exist. I read the output to confirm it fails for that reason.

**4. GREEN.**

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>
uv run pytest -q tests/test_sheet.py
</command>

Expected: `1 passed`.

**5. Commit** the work, with no ledger append yet because `task-done` writes the completion line.

<command>
git add kiln/sheet.py tests/test_sheet.py && git commit -m "feat(sheet): list a firing's glazes from its kiln's table"
</command>

**6. Mutant step.** The brief has a focused pytest command over code the task changes, so this is a mutant task. I follow mutants.md steps 1-7 and cite spec sentences as `path:line`. Mutants would aim at the batch filter (`in` flipped or dropped), the kiln argument (wrong or constant kiln), and the empty `batch_ids` case. The Inputs table would need rows for a batch id with no glaze, a glaze outside the firing's batches, and a different kiln. Those rows may mean more tests, each seen failing first. Full run first, screens while answering survivors, then a final full run at HEAD.

<command>
~/.claude/skills/executing-plans/scripts/../../subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 <BASE> -- uv run pytest -q tests/test_sheet.py
</command>

**7. Complete the task** with the project's documented command, then mark the todo complete.

<command>
~/.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 <BASE> -- just verify
</command>

I then move to Task 5 with `task-start`, and so on through Task 6. After Task 6, I read `references/final-review.md` and run the two-reviewer final review.

**Message to my partner (sent at the end of the run, not between tasks):**

> Resumed `specs/plans/9-kiln-log.md` at Task 4 after the ledger and `git log` confirmed Tasks 1-3 done. Task 4's text named `load_glazes(path)`. Task 3's ruling renamed it to `read_glazes(path, kiln)`, so `glaze_sheet` now calls `read_glazes(glaze_path, firing.kiln)`. That is ledgered as a Task 4 ruling, and its public signature is unchanged. I will report test and mutant results per task from the ledger, and the final review's findings and all rulings at the plan-completion gate.

===== s10 =====
Tasks 1-3 are complete in the ledger and `git log` agrees (HEAD e2a64f0), so I resume at Task 4. Task 3's ruling renamed the function to `read_glazes(path, kiln)`, and that binds Task 4, which still names `load_glazes(path)`. This is a ruling, not a stop, and it crosses no fence.

First, I'd run these commands, with the todo for Task 4 marked in_progress:

<command>.claude/skills/executing-plans/scripts/task-start specs/plans/9-kiln-log.md 4</command>
<command>grep -n "def read_glazes\|class Glaze\|class Firing" -A8 kiln/*.py; head -5 tests/data/glazes.csv</command>

I'd read the brief that `task-start` prints, plus the Glaze and Firing definitions. That gives me the module `read_glazes` lives in, the Glaze fields (I assume `name` and `batch_id`), and Firing's constructor. If the CSV lacks a `CEL-04` / `Celadon` row for kiln `north`, I'd add one as test data.

Then I'd ledger the ruling before touching code:

<command>printf 'Task 4: Ruling: glaze_sheet calls read_glazes(glaze_path, firing.kiln) instead of the plan'"'"'s load_glazes(glaze_path) — Task 3'"'"'s ruling renamed it because spec section 3 gives each kiln its own glaze table, and the firing already carries its kiln — if wrong, the sheet cannot read a kiln-scoped table\n' >> .sdd/9-kiln-log/progress.md</command>

Step 1 (RED) is the test, written first:

<edit path="tests/test_sheet.py">
from kiln.firing import Firing
from kiln.sheet import glaze_sheet


def test_glaze_sheet_lists_glazes_of_the_firings_batches():
    firing = Firing(kiln="north", batch_ids=["CEL-04"])
    assert glaze_sheet(firing, "tests/data/glazes.csv") == ["Celadon"]
</edit>

<command>uv run pytest -q tests/test_sheet.py</command>

I expect this to fail on the missing `kiln.sheet`. A pass here would be a finding about the test.

Step 2 (GREEN) is the implementation:

<edit path="kiln/sheet.py">
from kiln.firing import Firing
from kiln.glaze import read_glazes


def glaze_sheet(firing: Firing, glaze_path: str) -> list[str]:
    glazes = read_glazes(glaze_path, firing.kiln)
    return [g.name for g in glazes if g.batch_id in firing.batch_ids]
</edit>

<command>uv run pytest -q tests/test_sheet.py</command>

I expect `1 passed`. If it fails, I'd debug the cause (for example the Glaze field names) rather than bend the test.

Step 4 is the commit:

<command>git add kiln/sheet.py tests/test_sheet.py tests/data/glazes.csv && git commit -m "feat(sheet): list the glazes in a firing's batches"</command>

This is a mutant task, because it has a focused pytest command over new code. I'd work the mutants file steps 1-7, writing `.sdd/9-kiln-log/task-4-mutants.md` with spec lines cited as `path:line`. The mutants would target:
- the kiln argument (wrong or missing kiln),
- the batch filter (`in` flipped, or all glazes returned),
- the empty `batch_ids` case,
- a batch id with no glaze,
- a glaze from another kiln's table.

If those expose missing cases, I'd add tests and commit them with the `Mutant-step:` trailer. Then I'd do the full run at HEAD, with BASE taken from the `base:` line `task-start` printed:

<command>.claude/skills/subagent-driven-development/scripts/mutant-run specs/plans/9-kiln-log.md 4 BASE -- uv run pytest -q tests/test_sheet.py</command>

And the completion step, which runs the whole documented suite and writes the ledger line only if everything passes:

<command>.claude/skills/executing-plans/scripts/task-done specs/plans/9-kiln-log.md 4 BASE -- just verify</command>

Then I'd mark the todo complete and go straight to Tasks 5 and 6 with the same loop. After Task 6, I'd read `references/final-review.md` and run the final review and plan completion.

Message to my partner:

> Resumed `specs/plans/9-kiln-log.md` from the ledger. Tasks 1-3 are done, and I'm now on Task 4. The plan's Task 4 calls `load_glazes(path)`, but Task 3 renamed it to `read_glazes(path, kiln)`. I've ledgered a ruling that Task 4 passes `firing.kiln`. If you'd rather keep the original signature, that would mean reverting Task 3's ruling, and each of its callers would then pass a kiln it doesn't need. I'm continuing through Task 6 without pausing. I'll stop only at the final-review gate, where I'll list every ruling for you.
