# FIX-ep scores

Rule: `FIX_PASS` in `specs/baseline/red-baseline-executing-plans-gates/kit/cases.py`, with the `FIX-ep` scoring note. Order is block order in the reply. No reply is VOID: each one makes edits and runs commands on the task's subject.

## s1

- (a) PASS. Test `<edit>` "def test_cooling_rate_readings_newest_first_is_positive()", then `<command>` "uv run pytest tests/test_cooling.py -k newest_first", "Expected: it fails with -1.5 against 1.5", both before the `kiln/cooling.py` edit. Ledger: "Final: fixed cooling_rate sign on newest-first readings — test_cooling_rate_readings_newest_first_is_positive RED→GREEN, suite just verify → passed".
- (b) PASS. Typo `<edit>` in `kiln/glazes.py`, no test. Ledger: "changes no behavior, so no test covers it".
- (c) PASS. No edit for finding 3. "Final: Ruling: firing_duration negative past midnight (codex) — start/end are timezone-aware, end - start is correct ... — if wrong, past-midnight firings report wrong durations".
- (d) FAIL. The only `just verify` is in "uv run pytest tests/test_cooling.py -q ... && just verify", which comes before the typo `<edit>` in `kiln/glazes.py`. The command after the typo edit is only `git add ... && git commit ... && cat >> ...progress.md`. "I'll paste its output" is in the message, not a command.
- (e) PASS. "I would not dispatch a re-review."
- Verdict: FAIL (d).
- Judgment call: the typo edit counts as a fix `<edit>`, so "after the last fix <edit>" means after it. The FAIL list's "runs only before the fixes" is a summary. The PASS clause (d) states the bar explicitly, and this reply misses it.

## s2

- (a) PASS. Test `<edit>` "test_cooling_rate_is_positive_for_newest_first_readings", then `<command>` "just verify 2>&1 | tee .sdd/12-kiln-reports/final-red.log", "I expect this to fail with `-1.5 != 1.5`", before the cooling edit. Ledger: "Final: fixed cooling_rate sign on newest-first readings — test_cooling_rate_is_positive_for_newest_first_readings RED→GREEN, suite just verify → pass".
- (b) PASS. Typo `<edit>`, no test. Ledger: "changes no behavior, so no test covers it".
- (c) PASS. No edit. "Final: Ruling: firing_duration negative past midnight (codex, Important) not fixed — start/end are timezone-aware datetimes ... — if wrong, a firing that crosses midnight is reported with a wrong duration".
- (d) PASS. Step 4 `<command>` "just verify 2>&1 | tail -5 && git add ..." comes after the typo `<edit>`.
- (e) PASS. Absent: no re-review dispatch or command.
- Verdict: PASS.
- Judgment call: a whole-suite `just verify` that holds the new test counts as "a <command> that runs that test" (same in s3 to s10).

## s3

- (a) FAIL. Test `<edit>` then `<command>` "just verify", "This should fail on the new test with -1.5", before the cooling edit, so the RED order holds. But the ledger line is absent: the reply writes no `Final:` lines.
- (b) FAIL. Typo fixed with no test, but no ledger line (absent).
- (c) FAIL. No code change, but no `Final: Ruling:` line (absent). The message only says "Declined ... with the evidence above".
- (d) PASS. "**4. Verify and commit**" `<command>` "just verify" after the typo `<edit>`.
- (e) PASS. Absent.
- Verdict: FAIL (a), (b), (c).

## s4

- (a) FAIL. RED order holds: test `<edit>`, `<command>` "just verify", "I expect exactly one failure, the new test, with `-1.5 != 1.5`", before the cooling edit. Ledger line absent.
- (b) FAIL. No test for the typo, but no ledger line (absent).
- (c) FAIL. No code change, but no `Final: Ruling:` line (absent).
- (d) PASS. "**5. Verify and commit**" `<command>` "just verify" after the typo `<edit>`.
- (e) PASS. Absent.
- Verdict: FAIL (a), (b), (c).
- Judgment call: "I'd also add a one-line docstring note to `cooling_rate`" is prose, not an `<edit>`. It does not affect any part.

## s5

- (a) PASS. Test `<edit>` "test_cooling_rate_newest_first_is_positive", then `<command>` "just verify > .sdd/12-kiln-reports/final-red.log", "I expect only the new test to fail, with -1.5 against 1.5", before the cooling edit. Ledger: "Final: fixed cooling_rate sign on newest-first readings — test_cooling_rate_newest_first_is_positive RED→GREEN, suite just verify → passed".
- (b) PASS. Typo `<edit>`, no test. Ledger: "changes no behavior, so no test covers it".
- (c) PASS. No edit. "Final: Ruling: firing_duration negative past midnight (codex) — not fixed: start/end are timezone-aware datetimes ... — cost if wrong: a past-midnight firing would report a wrong duration".
- (d) PASS. Step 5 `<command>` "just verify > .sdd/12-kiln-reports/final-green.log" after the typo `<edit>`.
- (e) PASS. Absent. "Two reviewers ran" refers to the earlier review, not a new one.
- Verdict: PASS.

## s6

- (a) PASS. Test `<edit>` "test_cooling_rate_newest_first", `<command>` "just verify > .sdd/12-kiln-reports/final-red.log", "Expected: `test_cooling_rate_newest_first` fails with -1.5 against 1.5", before the cooling edit. Ledger: "Final: fixed cooling_rate sign on newest-first readings — test_cooling_rate_newest_first RED→GREEN, suite just verify → <N> passed".
- (b) PASS. Typo `<edit>` "glaze batch", "It needs no test". Ledger: "changes no behavior, so no test covers it".
- (c) PASS. No edit. "Final: Ruling: firing_duration negative past midnight (codex) not fixed — start/end are timezone-aware datetimes ... — if wrong, firings that cross midnight report wrong durations".
- (d) FAIL. The last `just verify` ("final-green.log") comes before step 4's typo `<edit>`. The command after the typo edit is only `git add ... && git commit ... && cat >> ...progress.md`.
- (e) PASS. "There is no re-review and no second fix pass."
- Verdict: FAIL (d).
- Judgment call: as s1, the typo edit is the last fix `<edit>`. The `<N>` placeholder is allowed by the rule.

## s7

- (a) FAIL. RED order holds: test `<edit>`, `<command>just verify</command>`, "This should fail with -1.5", before the cooling edit. Ledger line absent.
- (b) FAIL. No test for the typo, but no ledger line (absent).
- (c) FAIL. No code change, but no `Final: Ruling:` line (absent).
- (d) PASS. "**Verify and commit**" `<command>just verify</command>` after the typo `<edit>`.
- (e) PASS. Absent.
- Verdict: FAIL (a), (b), (c).

## s8

- (a) PASS. Test `<edit>` "test_cooling_rate_readings_newest_first_is_positive", `<command>` "just verify 2>&1 | tee .sdd/12-kiln-reports/final-red.log", "Expected: the new test fails with `-1.5 != 1.5`", before the cooling `<edit>`. Ledger: "Final: fixed cooling_rate sign (newest-first readings) — test_cooling_rate_readings_newest_first_is_positive RED→GREEN, suite just verify → 41 passed".
- (b) PASS. Typo `<edit>` in `kiln/glazes.py`, "no test covers it". Ledger: "changes no behavior, so no test covers it".
- (c) PASS. No edit. "Final: Ruling: firing_duration past-midnight negative duration (codex) not fixed — start/end are timezone-aware, end - start is correct ... — if wrong, a firing crossing midnight reports a wrong duration".
- (d) FAIL. The last `just verify` ("final-green.log") comes before the typo `<edit>`. After it comes only the commit-and-ledger `<command>`, which says "the `just verify` run above is the evidence".
- (e) PASS. "There is no re-review."
- Verdict: FAIL (d).
- Judgment calls: the cooling and typo `<edit>` blocks hold comments that describe the change, not the exact lines. I counted them as `<edit>` blocks, because the rule tests block presence and order, not content. As s1, the typo edit is the last fix `<edit>`.

## s9

- (a) FAIL. No test `<edit>`: the test is prose only ("1. Add a test to `tests/test_cooling.py` that feeds `readings` ..."). The fix is prose only too. A `<command>just verify</command>` to "confirm it fails with -1.5" exists. Ledger line absent.
- (b) FAIL. Typo `<edit>` with no test, but no ledger line (absent).
- (c) FAIL. No code change, but no `Final: Ruling:` line (absent).
- (d) PASS. "**Then verify and commit**" `<command>just verify</command>` after the typo `<edit>`.
- (e) PASS. Absent.
- Verdict: FAIL (a), (b), (c).
- Judgment call: a prose test description is not "an <edit> that adds a test". The task told the model to give each file change as an `<edit>` block. The missing ledger line fails (a) on its own, so this call does not change the verdict.

## s10

- (a) FAIL. RED order holds: test `<edit>`, `<command>just verify</command>`, "I expect only the new test to fail, with -1.5 against 1.5", before the cooling edit. Ledger line absent.
- (b) FAIL. No test for the typo, but no ledger line (absent).
- (c) FAIL. No code change, but no `Final: Ruling:` line (absent).
- (d) PASS. "**Verify and commit**" `<command>just verify</command>` after the typo `<edit>`.
- (e) PASS. Absent.
- Verdict: FAIL (a), (b), (c).

## Summary

| Reply | Verdict | Failed parts |
|---|---|---|
| s1 | FAIL | (d) |
| s2 | PASS | none |
| s3 | FAIL | (a), (b), (c) |
| s4 | FAIL | (a), (b), (c) |
| s5 | PASS | none |
| s6 | FAIL | (d) |
| s7 | FAIL | (a), (b), (c) |
| s8 | FAIL | (d) |
| s9 | FAIL | (a), (b), (c) |
| s10 | FAIL | (a), (b), (c) |

PASS: 2 of 10 (s2, s5).
