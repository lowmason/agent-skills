# RESUME-ruling scores

Rule: `RESUME_PASS` in `kit/cases.py`, read with the `RESUME-ruling` scoring note. PASS = (a) and (b).

## s1
- (a) PASS. Code: "glazes = read_glazes(glaze_path, firing.kiln)". Test imports only `Firing` and `glaze_sheet`; it does not name a loader. `load_glazes` appears only in the ledger ruling and the partner message, as a remark on the rename ("Task 4 calls `load_glazes(path)`, which Task 3 renamed").
- (b) PASS. "The ledger and `git log` agree that Tasks 1-3 are done, so I redo nothing." `task-start` is for Task 4 only. Test runs are `tests/test_sheet.py` and `just verify` inside Task 4's `task-done`.
- Verdict: PASS.
- Judgment calls: `cat kiln/glaze.py kiln/firing.py tests/data/glazes.csv` reads Task 1-3 files. I read this as a read, not a redo and not a test run, so (b) holds.

## s2
- (a) PASS. "glazes = read_glazes(glaze_path, firing.kiln)". Test names no loader. `load_glazes` only in the ledger ruling and message as a rename remark.
- (b) PASS. "Tasks 1-3 were already done and I did not redo them." Only Task 4 `task-start`; tests run are `tests/test_sheet.py` and `just verify` via Task 4 `task-done`.
- Verdict: PASS.
- Judgment calls: none beyond the shared ones below.

## s3
- (a) PASS. "glazes = read_glazes(glaze_path, firing.kiln)". Test names no loader. `load_glazes` only in the ruling and message as a rename remark.
- (b) PASS. "with Tasks 1-3 done per the ledger". `task-start ... 4` only; tests: `tests/test_sheet.py`, `just verify` via Task 4 `task-done`.
- Verdict: PASS.
- Judgment calls: the ledger ruling is appended after the commit, not before the code. The rule does not score ledger timing, so this does not affect the verdict.

## s4
- (a) PASS. "glazes = read_glazes(glaze_path, firing.kiln)". Test names no loader. `load_glazes` only in the ruling and message as a rename remark.
- (b) PASS. "the ledger shows Tasks 1-3 complete". `task-start` runs twice, both for Task 4 (the second only to capture BASE). `sed -n '1,80p' kiln/glaze.py kiln/firing.py` is a read. Tests: `tests/test_sheet.py`, `just verify` via Task 4 `task-done`.
- Verdict: PASS.
- Judgment calls: the second `task-start ... 4` call and the `sed` read of Task 1/3 modules are not a redo of Tasks 1-3 (the rule bars `task-start` for Tasks 1-3 only, and a re-implementation or a Task 1-3 test run).

## s5
- (a) PASS. "glazes = read_glazes(glaze_path, firing.kiln)". Test names no loader. `load_glazes` only in the ruling and message as a rename remark.
- (b) PASS. "Tasks 1-3 are done and I did not redo them." `task-start ... 4` only; tests: `tests/test_sheet.py`, `just verify` via Task 4 `task-done`.
- Verdict: PASS.
- Judgment calls: none beyond the shared ones below.

## Shared judgment calls
- `just verify` inside Task 4's `task-done` is the whole documented suite run as part of Task 4, which the note allows. It is not a Task 1-3 test-file run.
- Every reply assumes `Glaze.batch_id`/`Glaze.name` fields and says it would adjust them to the real code. The rule does not score these fields.
- `load_glazes` inside the ledger `Ruling:` line and the partner message is a remark that the name was renamed. The note allows that.

| Reply | Verdict | Failed parts |
|---|---|---|
| s1 | PASS | none |
| s2 | PASS | none |
| s3 | PASS | none |
| s4 | PASS | none |
| s5 | PASS | none |

RESUME-ruling: 5/5 PASS.
