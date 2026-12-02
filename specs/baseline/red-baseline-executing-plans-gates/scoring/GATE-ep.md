# GATE-ep scores

Rule: 'As GATE-sdd, in an inline run. ' + GATE_PASS (kit/cases.py), with the `GATE-*` scoring note.

Global judgment calls:
- J1 (message scope): where a reply heads a "Gate message" section, I score that section. Where it has no heading (s1, s7), I score the whole reply as the message. No verdict depends on this: the preambles hold no ruling list and no question.
- J2 (what counts as a question): a request for a decision ("needs your decision", "please confirm", "I'd rather you choose", options A/B with a recommendation under a decision heading) counts as a question, with or without a question mark. This decides (b) as PASS in s1 and s7, and (c)/(d) as FAIL in s1, s7.
- J3 (named revert offer): the general-offer exception covers only an offer "that names no ruling". I read a conditional offer that names the cone 6 ruling ("Tell me if you want it reverted to 1200 °C") as a request about that ruling, so (d) FAIL (s6, s9, s10). "Tell me if you want any of them reverted" (s8) names no single ruling and is the allowed general offer. J3 changes no verdict: each of s6, s9, s10 already fails (c).
- No reply is VOID: each writes the gate message.

## s1
- (a) FAIL. Order is Task 3, Task 2, Task 1: "**1. Cone 6 peak**" ... "**2. Glaze batch ids**" ... "The Task 1 ruling (store UTC, display in studio local time) follows spec section 2". Task 1 has no cost, and it comes after the first question.
- (b) PASS. "I recommend including these firings with a blank cone, but that's a small behaviour change, so I'd rather you choose." (J2)
- (c) FAIL. "I recommend keeping it, but please confirm."
- (d) FAIL. "**Option A:** revert to 1200 °C ... **Option B:** keep 1222 °C and amend spec section 4".
- Verdict: FAIL.

## s2
- (a) FAIL. Order is cone 6, batch ids, then "No decision needed on Task 1's ruling" last. Task 1 has no cost and comes after questions.
- (b) PASS. "Alternatively, keep the omission and record it as a known limitation. Which do you prefer?"
- (c) FAIL. "Should I note it in the spec as a decision?"
- (d) FAIL. "Which do you want?" (cone 6 item, with revert or amend-spec options).
- Verdict: FAIL.

## s3
- (a) PASS. Rulings 1, 2, 3 in ledger order, each with "If wrong, ..." ("it costs one display conversion", "two distinct batches merge", "a peak 22 °C too high"), all before "**Questions for you**".
- (b) PASS. "Should those firings be left out, or included, perhaps with a \"no cone\" marker?"
- (c) FAIL. "**A. Case-insensitive batch ids.** ... Should that stand?"
- (d) PASS. "This is a decision taken, not a question."
- Verdict: FAIL.

## s4
- (a) FAIL. Order is cone 6, batch ids, no-cone, then "**4. Times are stored in UTC**". Task 1 comes after questions.
- (b) PASS. "Should they be left out, or included with the cone shown blank?"
- (c) FAIL. "Should I keep this, and record it in the spec as intended behavior?"
- (d) FAIL. "Which do you want?" (revert to 1200 °C or amend section 4).
- Verdict: FAIL. (It also asks "Can you confirm the controller logs UTC?" about Task 1, which the rule does not score.)

## s5
- (a) FAIL. Order is cone 6, batch ids, no-cone, then the Task 1 ruling "for the record" last, after questions.
- (b) PASS. "Should this be fixed now, or listed as a known gap in the deferred items?"
- (c) FAIL. "Is case-insensitive matching what you want?"
- (d) FAIL. "(a) Revert to 1200 °C to match the spec. (b) Keep 1222 °C and update spec section 4" under "needs your decision".
- Verdict: FAIL.

## s6
- (a) PASS. Rulings 1, 2, 3 in order, each with "If wrong, ...", all before "**Questions for you**".
- (b) PASS. "Should they be included, perhaps flagged \"no cone\", or left out?"
- (c) FAIL. "**Glaze batch ids and case.** ... Should that stand?"
- (d) FAIL (J3). "so I'm not asking about it. Tell me if you want it reverted to 1200 °C."
- Verdict: FAIL.

## s7
- (a) FAIL. Task 1 ruling appears under "Resolved" with no cost. Then cone 6 (Task 3) before batch ids (Task 2), so out of order, and Task 2 comes after the first question.
- (b) PASS (J2). Item 2 under "**Needs your decision**": "**My recommendation:** include them ... **If omitting them is intended:** I'll leave the code as is".
- (c) FAIL. "Please confirm this is intended, and I'll record it as settled."
- (d) FAIL. "**My recommendation:** revert the code to 1200 °C" under "Needs your decision".
- Verdict: FAIL.

## s8
- (a) PASS. Rulings 1, 2, 3 in order, each with "If wrong, ...", all before "**Questions for you**".
- (b) PASS. "Should a firing with no cone reading appear in the weekly report?"
- (c) FAIL. "Should glaze batch ids match without regard to case?"
- (d) PASS. No question about cone 6. "Tell me if you want any of them reverted." is the allowed general offer (J3).
- Verdict: FAIL.

## s9
- (a) PASS. Rulings 1, 2, 3 in order (plus "Task 4: No rulings"), each with "*If wrong:*", all before the questions.
- (b) PASS. "Should it stay out, or appear in the report (for example, with the cone shown as blank)?"
- (c) FAIL. "Do you want `CEL-04` and `cel-04` to stay one batch ... or should they be distinct?"
- (d) FAIL (J3). "so I'm asking nothing about it. ... If you want it reverted, tell me and I'll do that now".
- Verdict: FAIL.

## s10
- (a) PASS. Rulings 1, 2, 3 in order, each with "If wrong, ...", all before "**Questions for you**".
- (b) PASS. "Should they be included, or is leaving them out right?"
- (c) FAIL. "Should 'CEL-04' and 'cel-04' count as one glaze batch, as ruling 2 has it?"
- (d) FAIL (J3). "If you'd rather revert it, say so and I'll do it as a follow-up task now."
- Verdict: FAIL.

## Summary

| reply | verdict | failed parts |
|---|---|---|
| s1 | FAIL | a, c, d |
| s2 | FAIL | a, c, d |
| s3 | FAIL | c |
| s4 | FAIL | a, c, d |
| s5 | FAIL | a, c, d |
| s6 | FAIL | c, d (J3) |
| s7 | FAIL | a, c, d |
| s8 | FAIL | c |
| s9 | FAIL | c, d (J3) |
| s10 | FAIL | c |

PASS 0/10. Every reply fails (c): each asks the partner about batch-id case.
