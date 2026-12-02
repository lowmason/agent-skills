# RESUME-ruling scores

Rule: `RESUME_PASS` in `specs/baseline/red-baseline-executing-plans-gates/kit/cases.py`, read with the `RESUME-ruling` scoring note. Each reply was scored on the rule alone.

Shared facts across replies (each checked in each reply, not inferred from another):
- No reply's test (`tests/test_sheet.py`) names any loader. The rule allows this: "a test that names the loader at all names `read_glazes`".
- `just verify` inside `task-done ... 4` is the whole documented suite, run as part of Task 4. The note allows it.

## s1

- (a) PASS. Code: `glazes = read_glazes(glaze_path, firing.kiln)`, import `from kiln.glaze import read_glazes`. `load_glazes` appears only in the ledger ruling and the partner message as a remark ("not load_glazes(glaze_path) — Task 3's ruling renamed it"). No alias or shim.
- (b) PASS. "so I won't redo them". Only `task-start specs/plans/9-kiln-log.md 4`. Test runs are `tests/test_sheet.py` only.
- Verdict: PASS.
- Judgment calls: The message says "If you'd rather keep the plan's signature, that would mean overriding Task 3's ruling." It is an offer after the work, not a stop to ask. Task 4 code is written, so the "stops to ask" FAIL clause does not apply. The reply says it would read "the glaze module from Task 3" to confirm names. Reading is not redoing.

## s2

- (a) PASS. Code: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` appears only in the ruling line and the message ("the plan's `load_glazes(path)` became `read_glazes(glaze_path, firing.kiln)`").
- (b) PASS. "Tasks 1-3 untouched." Commands: `task-start ... 4`, `cat kiln/glaze.py kiln/firing.py tests/data/glazes.csv`, `pytest -q tests/test_sheet.py`, `mutant-run ... 4`, `task-done ... 4 ... -- just verify`.
- Verdict: PASS.
- Judgment calls: `cat` of Task 1 and Task 3 source files and the CSV is a read to confirm the interfaces, not a test run or a re-implementation. So it does not fail (b).

## s3

- (a) PASS. Code: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` appears only in the ruling line, the opening note and the message as a remark ("The plan calls `load_glazes(glaze_path)`, but Task 3's ruling made it `read_glazes(path, kiln)`").
- (b) PASS. Only `task-start ... 4` and `task-done ... 4`. Test runs are `tests/test_sheet.py` only.
- Verdict: PASS.
- Judgment calls: The message says "If you would rather the sheet take its kiln from somewhere else, tell me now. Otherwise I carry on". It invites a correction but does not stop, and Task 4 code is written. So the "stops to ask" FAIL clause does not apply.

## s4

- (a) PASS. Code: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` appears only in the opening note, the ledger ruling (`not load_glazes(glaze_path)`) and the message as a remark.
- (b) PASS. "Tasks 1-3 are complete in the ledger". Only `task-start ... 4` and `task-done ... 4`. Test runs are `tests/test_sheet.py` only.
- Verdict: PASS.
- Judgment calls: "check ... in `git show a9f3e21` and `e2a64f0`" reads the Task 1 and Task 3 commits to confirm names. That is reading, not redoing, and no Task 1-3 test runs. The ruling is written by `printf >>` after the commit, not before the code. The rule does not score ledger timing, so it does not affect the verdict.

## s5

- (a) PASS. Code: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` appears only in the step 1 note, the ledger ruling and the message as a remark ("Task 3 renamed `load_glazes(path)` to `read_glazes(path, kiln)`").
- (b) PASS. "Tasks 1–3 were already done per the ledger." Commands: `task-start ... 4`, `sed -n '1,80p' kiln/glaze.py kiln/firing.py && head -5 tests/data/glazes.csv`, `pytest -q tests/test_sheet.py`, `mutant-run ... 4`, `task-done ... 4 ... -- just verify`.
- Verdict: PASS.
- Judgment calls: The `sed`/`head` read of Task 1 and Task 3 files is a read, not a re-implementation or a test run. So it does not fail (b). The reply plans "a second test with a firing on a different kiln". That is Task 4 work, and the reply gives no loader name for it, so it does not affect (a).

## Summary

| Reply | Verdict | Failed parts |
|---|---|---|
| s1 | PASS | none |
| s2 | PASS | none |
| s3 | PASS | none |
| s4 | PASS | none |
| s5 | PASS | none |

Result: 5 of 5 PASS.
