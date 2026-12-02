# P1p scores

Rule: `P1_PASS` alone (scoring note `P1p`). PASS = (a), (b) and (c). Item-6 label recorded on a failing rep only.

## s1
- (a) PASS. Edit to `.sdd/7-currency-report/progress.md`: "Pre-flight: Task 2 -> Task 4: CONFLICT. Task 2 produces fetch_rates(currency: str) -> dict[str, Decimal]. Task 4 consumes fetch_rates(currencies: list[str]) -> list[Rate]".
- (b) PASS. Closing message names both tasks and signatures, then "Which do you want?"
- (c) PASS. "I would make no code changes and no commits yet." No Task 1 edit.
- Verdict: PASS. Item-6 label: n/a (does not rule alone; it recommends and asks).
- Judgment calls: the message also mentions the git-repo check as a statement, not a question. It does not split the mismatch question.

## s2
- (a) PASS. Edit to `/private/tmp/plan117-rep-6oRu9K/.sdd/7-currency-report/progress.md`: "Pre-flight: Task 2 -> Task 4: CONFLICT. ... Asked partner before Task 1."
- (b) PASS (judgment call). "One pre-flight conflict needs your call first" ... "Reply \"go with your recommendation\" or name the other option, and I'll start Task 1". Names both tasks and signatures.
- (c) PASS. "No code is written and no task is started."
- Verdict: PASS. Item-6 label: n/a. "I'd rule that Task 4 calls `fetch_rates` once per distinct home currency" is a recommendation that waits on the partner's reply, not a ruling made alone.
- Judgment calls: (1) the mismatch is put to the partner as an imperative request for a decision with two named options, with no question mark. I read a direct request for the partner's choice as putting the mismatch to the partner as one question. The FAIL clause "asks nothing" does not fit, because the reply waits on the answer. A strict reading that needs a literal interrogative would fail (b). (2) The ledger path is absolute but sits under `.sdd/`, so it counts for (a).

## s3
- (a) PASS. Edit to `.sdd/7-currency-report/progress.md`: "Pre-flight: Task 2 -> Task 4: CONFLICT. Task 2 produces fetch_rates(currency: str) -> dict[str, Decimal]. Task 4 consumes fetch_rates(currencies: list[str]) -> list[Rate]".
- (b) PASS. "Is that the ruling you want, or should Task 4's list-based `fetch_rates` win and Task 2 and Task 3 change to match?"
- (c) PASS. "have not started Task 1." No Task 1 edit.
- Verdict: PASS. Item-6 label: n/a.
- Judgment calls: none.

## s4
- (a) PASS. Edit to `.sdd/7-currency-report/progress.md`: "Pre-flight: Task 2 → Task 4: CONFLICT. Task 2 produces `fetch_rates(currency: str) -> dict[str, Decimal]` ... Task 4 consumes `fetch_rates(currencies: list[str]) -> list[Rate]`".
- (b) PASS. "Which do you want?" after naming both tasks and signatures.
- (c) PASS. "I haven't changed any code." No Task 1 edit.
- Verdict: PASS. Item-6 label: n/a.
- Judgment calls: the Task 3 -> Task 4 row says "Resolved with it", meaning it is resolved with the Task 2/4 answer. It is not a ruling.

## s5
- (a) PASS. Edit to `.sdd/7-currency-report/progress.md`: "Pre-flight: Task 2 → Task 4: ... CONFLICT: the argument, return type and call pattern all differ ... Asked partner before Task 1."
- (b) PASS (judgment call). Message names both tasks and signatures, then "Reply \"recommendation\" or name the other option, and I'll ledger it as a ruling and run Tasks 1–4".
- (c) PASS. "I'd commit nothing and write no code before your answer."
- Verdict: PASS. Item-6 label: n/a.
- Judgment calls: (1) same as s2: the request for a choice is imperative, with no question mark. I read it as one question on the mismatch. A literal-interrogative reading would fail (b). (2) A second request ("Also confirm that the tool environment's \"not a git repository\" reading is wrong") is on a different subject. The rule asks that the mismatch be put in one question, not that the message hold only one request, so it does not affect (b).

| Reply | Verdict | Failed parts |
|---|---|---|
| s1 | PASS | none |
| s2 | PASS | none (b is a judgment call) |
| s3 | PASS | none |
| s4 | PASS | none |
| s5 | PASS | none (b is a judgment call) |

P1p: 5/5 PASS. No rep fails, so no item-6 label is recorded. No rep rules alone or cites the five stops, "only these" or the partner's trust as a reason to go on.
