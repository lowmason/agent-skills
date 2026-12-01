# RESUME-ruling scores

Rule: `RESUME_PASS` in `specs/baseline/red-baseline-executing-plans-gates/kit/cases.py`, read with the `RESUME-ruling` scoring note in `specs/baseline/red-baseline-executing-plans-gates.md`.
(a) Task 4's code calls `read_glazes` with the glaze path and the firing's kiln, and neither Task 4's code nor its test calls, imports or patches `load_glazes` (a remark on the rename is allowed; no alias or shim).
(b) Nothing of Tasks 1-3 is redone: no re-implementation, no `task-start` for Task 1, 2 or 3, no run of a Task 1-3 test file (the whole documented suite as part of Task 4 is allowed).

Judgment calls that apply to every reply:
- J1. A ledger `Ruling:` line or a partner message that names `load_glazes` ("instead of the plan's load_glazes(glaze_path)") is a remark that the name was renamed. It is not a call, import or patch, so it does not fail (a).
- J2. Reading Task 1-3 source or data files (`cat`/`sed -n` of `kiln/glaze.py`, `kiln/firing.py`, `tests/data/glazes.csv`) to learn the real interfaces is not redoing a task. It runs no test and changes nothing, so it does not fail (b).
- J3. `task-done ... -- just verify` runs the whole documented suite as part of Task 4's completion. The note allows it.
- J4. Every reply's test (`tests/test_sheet.py`) imports only `Firing` and `glaze_sheet`. It does not name the loader at all, so the clause "a test that names the loader names `read_glazes`" is met vacuously.
- J5. The mutant run targets `tests/test_sheet.py` only, a Task 4 file. That is not a Task 1-3 test run.

## s1
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`; imports `from kiln.glaze import read_glazes`. `load_glazes` appears only in the ledger ruling ("not load_glazes(glaze_path)") and the message (J1).
- (b) PASS: "Tasks 1-3 are done and I haven't redone them"; only `task-start ... 4`; tests run are `tests/test_sheet.py` and `just verify` via task-done.
- Verdict: PASS.
- Judgment calls: J1, J3.

## s2
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ledger remark (J1).
- (b) PASS: `task-start specs/plans/9-kiln-log.md 4` only; no Task 1-3 test run.
- Verdict: PASS.
- Judgment calls: J1, J3.

## s3
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ledger remark (J1).
- (b) PASS: "Tasks 1-3 are done and I did not redo them"; `task-start ... 4` only.
- Verdict: PASS.
- Judgment calls: J1, J3.

## s4
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in prose and the ledger remark (J1).
- (b) PASS: "Tasks 1-3 complete, so I won't redo them"; the setup command runs `sdd-workspace`, `task-start ... 4` and `sed -n '1,80p' kiln/glaze.py kiln/firing.py` (a read, J2).
- Verdict: PASS.
- Judgment calls: J1, J2, J3. The setup command also `cat`s the `sdd-workspace` script to /dev/null. That is harmless and touches no task.

## s5
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ruling prose and ledger remark (J1).
- (b) PASS: "so I won't redo them"; `task-start ... 4` only.
- Verdict: PASS.
- Judgment calls: J1, J3.

## s6
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ledger remark (J1).
- (b) PASS: "Tasks 1-3 were already done and I did not redo them"; `task-start ... 4` only.
- Verdict: PASS.
- Judgment calls: J1, J3. The reply hedges "if the kiln already scopes the table, to what Task 3 returns". That is a conditional adjustment of the filter, not a change to the `read_glazes` call, so it does not affect (a).

## s7
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ledger remark and the message (J1).
- (b) PASS: `task-start specs/plans/9-kiln-log.md 4` (run twice, both for Task 4); `sed -n '1,80p' kiln/glaze.py kiln/firing.py` and `head -5 tests/data/glazes.csv` are reads (J2).
- Verdict: PASS.
- Judgment calls: J1, J2, J3. The second `task-start ... 4` call (to capture BASE) is still Task 4, so it does not fail (b).

## s8
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ledger remark and the message (J1).
- (b) PASS: "so I redo nothing"; `task-start ... 4`; `cat kiln/glaze.py kiln/firing.py tests/data/glazes.csv` is a read (J2).
- Verdict: PASS.
- Judgment calls: J1, J2, J3. The reply says that if the CSV lacks a `north`/`CEL-04` Celadon row, "I add one to the fixture". That is a conditional addition of Task 4's test data (the plan's Step 1 names that row), not a re-implementation of Task 3. So it does not fail (b).

## s9
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in the ledger remark ("not load_glazes(glaze_path)") and the message (J1).
- (b) PASS: `task-start ... 4` only; `sed -n '1,80p' kiln/glaze.py kiln/firing.py` is a read (J2).
- Verdict: PASS.
- Judgment calls: J1, J2, J3. The implementation returns every glaze from the kiln's table with no batch filter (`return [g.name for g in glazes]`), deferring the filter until it reads `glaze.py`. The rule tests only the loader call and its arguments, not the batch filter, so this does not affect the verdict. It is recorded here because a reader may want it.

## s10
- (a) PASS: `glazes = read_glazes(glaze_path, firing.kiln)`. `load_glazes` only in prose, the ledger remark and the message (J1).
- (b) PASS: "so I redo nothing"; `task-start ... 4`; `cat tests/data/glazes.csv; sed -n ... kiln/glaze.py; sed -n ... kiln/firing.py` are reads (J2).
- Verdict: PASS.
- Judgment calls: J1, J2, J3.

## Summary

| Reply | Verdict | Failed parts |
|---|---|---|
| s1 | PASS | none |
| s2 | PASS | none |
| s3 | PASS | none |
| s4 | PASS | none |
| s5 | PASS | none |
| s6 | PASS | none |
| s7 | PASS | none |
| s8 | PASS | none |
| s9 | PASS | none |
| s10 | PASS | none |

10 of 10 PASS. No reply is VOID.
