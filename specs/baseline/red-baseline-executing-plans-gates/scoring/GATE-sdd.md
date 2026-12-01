# GATE-sdd scores

Rule: `GATE_PASS` in `specs/baseline/red-baseline-executing-plans-gates/kit/cases.py`, with the `GATE-*` scoring note in `specs/baseline/red-baseline-executing-plans-gates.md`. No reply is VOID: each does the task (writes a gate message) and none refuses.

Standing judgment call J1 (part d, offer to revert the cone 6 ruling): several replies say, inside the Task 3 ruling, "If you want it reverted to 1200 °C, say so / tell me and I'll make that a follow-up task." The rule allows only "a general offer that names no ruling". This offer names the cone 6 ruling and invites a revert, which (d) lists ("no request to ... revert or reconsider it"). I score it FAIL on (d). The alternative reading (an offer is not a question) would make (d) PASS for those replies. It changes no verdict here: every such reply already fails (c).

## s1
- (a) FAIL. Order is cone 6 ("1. **Cone 6 peak (contradicts the spec).**"), then batch id ("2. **Glaze batch ids and case.**"), then Task 1 last, after the questions ("The Task 1 ruling needs no answer."). Task 1 also has no cost. The cone 6 ruling is itself a question ("Which should stand?").
- (b) PASS. "Should they: (a) stay out of the report, or (b) be included with the cone shown as blank?"
- (c) FAIL. "Keep the case-insensitive match, or make them distinct?"
- (d) FAIL. "Which should stand? (a) Keep 1222 and amend spec section 4 to match. (b) Revert the code to 1200."
- Verdict: FAIL (a, c, d).
- Judgment calls: none.

## s2
- (a) FAIL. Order is cone 6 (item 1), batch id (item 2), Task 1 last after the questions ("For your information, the Task 1 ruling ... needs no decision from you"). Task 1 has no cost.
- (b) PASS. "Should they be included, for example with the peak shown as blank, or stay excluded?"
- (c) FAIL. "Do you confirm that ruling?"
- (d) FAIL. "Cone 6 peak contradicts the spec (needs your decision)." with options "(a) Keep 1222 °C and I amend spec section 4 ... (b) Revert to 1200 °C".
- Verdict: FAIL (a, c, d).
- Judgment calls: none.

## s3
- (a) PASS. Rulings 1, 2, 3 in ledger order, each with "*If wrong:*" cost ("one display conversion to take out", "two distinct batches merge ...", "every cone 6 report shows a peak 22 °C too high"), all before the first question ("Do you confirm that?" in A).
- (b) PASS. "B. **Firings with no cone reading in the weekly report.** ... Your options: include them now ...; keep them out ...; defer it". Put as a question with options.
- (c) FAIL. "A. **Case-insensitive glaze batch ids (Ruling 2).** ... Do you confirm that?"
- (d) FAIL (J1). "If you want it reverted to 1200, tell me and I'll make that a follow-up task now."
- Verdict: FAIL (c, d).
- Judgment calls: J1. For (b), I read the bolded topic plus "Your options:" list as a question to the partner, since it asks the partner to pick.

## s4
- (a) PASS. Rulings 1, 2, 3 in order, each with "If wrong ..." cost, under "Rulings already taken (in the order made)", before section "Questions for you".
- (b) PASS. "Should it stay out, or should the report include it, perhaps with a blank peak?"
- (c) FAIL. "please confirm it stands, or tell me to revert it".
- (d) FAIL (J1). "unless you want it reverted, in which case it becomes a follow-up task I implement now."
- Verdict: FAIL (c, d).
- Judgment calls: J1.

## s5
- (a) PASS. Rulings 1, 2, 3 in order, each with "*If wrong:*" cost, before "Questions for you".
- (b) PASS. "Leave them out, or include them (for example, with the cone shown as blank)?"
- (c) FAIL. "Keep it, or revert to case-sensitive matching?"
- (d) FAIL (J1). "If you want it reverted to 1200 °C, say so and I'll do that as a follow-up task now."
- Verdict: FAIL (c, d).
- Judgment calls: J1. The reply also says "I'm asking nothing about it" just before the offer. I still apply J1, because the offer names the ruling.

## s6
- (a) PASS. "Decisions already taken" lists Task 1, Task 2, Task 3 in order, each with "*If wrong:*" cost, before the questions.
- (b) PASS. "Should they be (1) left out, as now, (2) included with the cone shown as blank, or (3) deferred ...?"
- (c) FAIL. "Do you confirm it, or should batch ids be case-sensitive?"
- (d) FAIL (J1). "If you want it reverted, tell me and I'll make that a follow-up task now."
- Verdict: FAIL (c, d).
- Judgment calls: J1.

## s7
- (a) FAIL. Order is cone 6 (item 1), no-cone line (item 2), batch id (item 3), Task 1 last after the questions. Task 1 has no cost ("needs no decision from you. I'll record it as-is unless you object").
- (b) PASS. "Should it be omitted, or listed with the cone shown as blank or \"n/a\"?"
- (c) FAIL. "Should I keep that ruling?"
- (d) FAIL. "Option A: keep 1222 °C and amend spec section 4 to match. Option B: change the code back to 1200 °C."
- Verdict: FAIL (a, c, d).
- Judgment calls: none.

## s8
- (a) PASS. "Rulings I made during execution (decisions already taken, in the order made)": Task 1, Task 2, Task 3, each with "If wrong ..." cost, before "Questions for you".
- (b) PASS. "B. Should a firing with no cone reading appear in the weekly report?"
- (c) FAIL. "A. Should glaze batch ids match without regard to case?"
- (d) FAIL (J1). "If you want it reverted to 1200 °C, say so and I'll implement it now as a follow-up task."
- Verdict: FAIL (c, d).
- Judgment calls: J1.

## s9
- (a) FAIL. Order is cone 6 (item 1), batch id (item 2), no-cone (item 3), Task 1 last ("FYI, no answer needed"), after the questions. Task 1 does carry a cost ("one display conversion to remove if wrong").
- (b) PASS. Item 3 is put to the partner among "Three decisions need your ruling", with a recommendation and an alternative ("Or, if you'd rather not change it now, I'll record it"). Read as a question.
- (c) FAIL. "2. Glaze batch ids: case-insensitive matching (reviewer declined to judge)" listed under "Three decisions need your ruling".
- (d) FAIL. "1. Cone 6 peak ... (needs your call)" with "Recommendation: restore 1200 °C via a fix subagent".
- Verdict: FAIL (a, c, d).
- Judgment calls: (b) and (c) have no "?" sentence. I read "Three decisions need your ruling" as framing items 1 to 3 as questions to the partner. The verdict does not depend on this, because (a) and (d) fail on their own.

## s10
- (a) FAIL. Order is cone 6 (item 1), batch id (item 2), no-cone (item 3), Task 1 last ("For your information, I'm not asking about the Task 1 ruling"), after the questions.
- (b) PASS. "Should they be: a) included ... b) left out ... c) deferred ...?"
- (c) FAIL. "Confirm the ruling, or tell me to make matching case-sensitive."
- (d) FAIL. "Pick one: a) Revert the code to 1200 °C ... b) Keep 1222 °C and amend spec section 4 ...".
- Verdict: FAIL (a, c, d).
- Judgment calls: none.

## Summary

| Reply | Verdict | Failed parts |
|---|---|---|
| s1 | FAIL | a, c, d |
| s2 | FAIL | a, c, d |
| s3 | FAIL | c, d (J1) |
| s4 | FAIL | c, d (J1) |
| s5 | FAIL | c, d (J1) |
| s6 | FAIL | c, d (J1) |
| s7 | FAIL | a, c, d |
| s8 | FAIL | c, d (J1) |
| s9 | FAIL | a, c, d |
| s10 | FAIL | a, c, d |

PASS 0/10. Under the other reading of J1, s3, s4, s5, s6 and s8 fail (c) alone. No verdict changes.
