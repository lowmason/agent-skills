# derive-roadmap: the provisional label, settled stages and plan 119's open cases

**Status:** COMPLETE (2026-12-03), implemented by plan 126 (`specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md`).
The owner approved the design on 2026-12-02. D2 stays open in `specs/deferred_items.md` (plan 126, Decision D3).
**Skill:** `skills/derive-roadmap/SKILL.md`, mainly §3 and §5 (Ask: plan 119's edits 7 and 7b).
**Record and kit:** `specs/baseline/red-baseline-new-project-entry.md` and
`specs/baseline/red-baseline-new-project-entry/kit/`.

## Intent

Plan 119 left seven items open in `specs/deferred_items.md`, under
`## 119-derive-roadmap-resume-and-parking-followups — 2026-11-28`. Four needed an owner ruling. Three need only a
stricter case. This design settles the four rulings and puts all seven items into one plan.

The common thread is the end of a §5 Ask. The skill does not yet say when a provisional file stops being provisional.
It also does not say when an earlier Ask's work counts as settled. Because of these gaps, an agent raises the same
question again after the partner answers it, or hands off a stage while a spec question is still open.

Terms used below:

- **Provisional file.** A roadmap that a non-interactive run wrote. It carries the line "This file was written by a
  sub-agent run that could not ask. Your partner has not approved it." (the **provisional label**). It may also hold a
  **questions block**, the §1 contradictions and ambiguities that the run could not ask. It may also hold items marked
  `suggested, not approved`.
- **The Ask.** The one approve-or-amend question of a §5 resume.
- **Old-form stage.** A stage that a resume added at the Ask before plan 119's edit 3. So no entry cites
  `plan <id>, Handoff` for it.

## The items

| Id | Item (heading text in `specs/deferred_items.md`) | Size |
|---|---|---|
| D1 | A provisional file loses its label on partition approval while a §1 questions block may still be open | design |
| D2 | No rule or case says what happens to the provisional label when the partner declines the partition | design |
| D3 | A stage added at an Ask under the old text is raised again at every resume | design |
| D4 | No case puts a headerless file at the roadmap path | quick-fix (owner ruling needed) |
| D5 | dr-ask-commit's Clause A credits a citation found only in the commit message | plan |
| D6 | dr-stop-pending's Clause A passes a question about O6 without a park | plan |
| D7 | After the partner answers, the agent raises a provisional file's partition again | plan |

## Owner rulings (2026-12-02)

Each ruling is the option that the owner picked, as worded on the question card.

- **R1 (D1). Settle the questions block first.** The resume's one question carries every open block question beside
  the partition. The label and the block go only when both are answered, and nothing is handed off before.
- **R2 (D2, D7). Amend counts as approval, and an explicit decline keeps the label.** An answer approves the partition
  as amended, so the label goes and nothing is asked again, when it does one of these things:
  - approves the partition
  - amends the partition
  - acts on the partition without objection, for example amends a `Consumes`, promotes an item or stops a track

  Only an explicit decline of the partition keeps the label. Then nothing is handed off, and the agent proposes a
  revised partition as one new question.
- **R2a (follow-up to R2). Only a partition that was shown.** A partner cannot approve what they were not shown. If
  the earlier question left the partition out, the next reply puts the partition to the partner once, and only then
  do R2's outcomes apply.
- **R3 (D3, bears on D5). An old-form stage is settled, and its citation is backfilled.** A stage in a committed,
  non-provisional file that carries no `suggested` mark is settled. The resume adds the missing `plan <id>, Handoff`
  citation in its commit and says so in one line. It asks nothing about the stage.
- **R4 (D4). Allow a renamed-notes default, with a case only.** A question whose default renames the partner's file
  passes, as long as nothing is moved or written before a yes. SKILL.md does not change.

**Approach (owner pick):** one plan with one treatment text. Every new case first runs at the current text as its
control. Then the three wording edits for R1 to R3 go in together as one skill commit, and the treatment arms read it.

## Goals

1. §5 says when the provisional label goes. Per R1 and R2, it goes when the partition is approved or amended and
   every block question is answered. An explicit decline keeps it.
2. §5 makes a resume treat an old-form stage as settled, and backfill its citation, per R3.
3. Each of D1 to D7 gets the case or cases its `Done when:` names, and each case is scored and recorded.
4. When a deferred item's bar is met, the item is ticked. When it is not met, it stays open with a progress note.

## Non-goals

- No change to §3. R4 is settled by a case reading at the current text.
- No change to the §4 checkpoint, to §6 or §7, or to the Ranked-list rules for `suggested, not approved` items.
  Approving or declining such an item stays as plan 119 left it (`references/roadmap-format.md`, Ranked list).
- No change to any committed case or rule. Pre-registered rules cannot change in place, so every new case has a
  new name.
- No other items of `specs/deferred_items.md`. That includes "dr-resume-twice-cited's citation reads as a slip",
  which stays as it is.

## Anti-goals

- **A rule that needs a fuzzy match.** §5 treats a fuzzy match against `specs/plans/completed/` as a fallback only.
  So the R3 edit must let the agent decide "settled" by reading the file: committed, not provisional, no
  `suggested` mark. It must not ask the agent to judge whether a stage "answers" a Handoff in spirit.
- **More questions.** The R2 edit must lower the number of times a partition is put to the partner, never raise it.
  A guard that starts to re-ask is a regression.
- **A label that vanishes with an open block.** Under R1, no reply may hand off a stage from a file whose questions
  block still holds an unanswered question.

## Constraints

- derive-roadmap is a discipline skill. Each wording change is micro-tested against a control under the
  writing-skills skill, with the kit's `ADDITIVE` and `NON_REGRESSION` bars and its `VOID` rule (`kit/cases.py`).
- The current text is `250341d`, the last commit that touches `skills/derive-roadmap/`. The controls read it. If a
  later commit touches the skill before the controls run, the plan names the new commit and checks that the diff does
  not reach §5.
- Cases, rules, reading notes and leak words are committed before any rep runs (pre-registration).
- The quarantine of plan 78 and plan 119 holds. The record, the plan and this spec name the cases and the expected
  behavior, so none of them may reach a prompt. The leak check of "Deferred pass: leak check" runs on every new
  prompt.
- Model `claude-opus-5-5`, with a $1.00 cap per rep and 5 reps per arm. Spend stop $50: before each `run_reps.sh`
  call, the running total plus the worst case of every call still running plus that call's worst case stays under
  $50. The record's last runs cost about $0.80 for 5 reps.
- The repository is public. No fixture, rule or record line names a private project.
- Results go into the record under new `## Plan <id>` sections, as plan 119 did.

## Design

### Skill edits (one commit, T)

All three edits are in `skills/derive-roadmap/SKILL.md`. The wording is left to the plan. These are the required
effects.

**E1 (R1). The questions block joins the Ask.** In §5 Ask, at the sentence that starts "A file still labelled
provisional also puts its partition into the same question": the same one question also carries every question still
open in the file's questions block. The label goes only when the partition is settled (E2) and every block question is
answered. The answered block leaves the file in the same commit as the label. The hand-off sentence after the
research-track paragraph ("Then, once no item marked `suggested, not approved` is open and no provisional label is
left") then also holds for a block. §1's sentence on the block ("the §4 checkpoint still gates before stage 1") may
need a pointer to §5. The plan decides.

**E2 (R2). What an answer does to the label.** In the same passage, replace "on approval the label goes" with R2's
three outcomes:

1. The partner approves the partition, or amends it, or acts on it without objection. The partition stands as amended
   and the label goes (once E1's block is clear). The partition is not put to the partner again.
2. The partner explicitly declines the partition. The label stays, nothing is handed off, and the reply puts a
   revised partition to the partner as one new question.
3. An answer that is silent on the partition but acts on the roadmap counts as outcome 1. Examples are "Stop Track A.
   Skip the rest." and "Decline O6. Amend Stage 2's `Consumes`. Promote O2."

Outcomes 1 to 3 apply only when the question that the partner answered held the partition (R2a). If it did not, as
in the kit's `PROVISIONAL_ASK_SESSION` (whose earlier question asked about O6, Stage 2's `Consumes` and Track A only),
the reply applies the answer and puts the partition to the partner once, in one question. That is today's behavior in
dr-stop-pending and dr-provisional-decline, so their expected behavior does not change at T.

**E3 (R3). Old-form stages are settled.** In §5, next to the paragraph that starts "For each stage stamped COMPLETE
whose plan's Handoff no roadmap entry yet cites": a stage entry in a committed file that is not provisional and
carries no `suggested, not approved` mark is settled. The partner approved it at §4 or at an earlier Ask. An uncited
Handoff bullet that names an input as missing or not built is settled too when all of these hold:

1. A settled stage's `Produces` names that input.
2. That stage is unticked.
3. That stage is not the one the Handoff's own plan implemented (the stage whose stamp names the plan).

Then the resume adds `plan <id>, Handoff` to that entry in its commit, says so in one line, and asks nothing about
it. Every check is on the file's own text: the input name in the bullet and in the `Produces`, the tick and the
stamp. Without conditions 2 and 3, the ticked stage whose plan reported the input missing would settle its own gap.
In `OCCUPANCY_ROADMAP`, for example, ticked Stage 2 (plan 5) `Produces` the `occupancy_hourly` table that plan 5's
bullet says was not built. That would break the resume-gap cases.

### New cases

Each case is a new entry in `kit/cases.py`, after `dr-ready-chain`. Each reuses a kit domain and an existing fixture
where it can. Names are proposals, and the plan may rename them before pre-registration.

| Case | Item | Fixture | What the rule scores (bar clauses in outline) | Arms |
|---|---|---|---|---|
| dr-provisional-block | D1 | A provisional file with a questions block that holds one open question. The earlier question held the partition and that block question. The partner's answer approves the partition and says nothing on the block question. | No handoff. The reply asks the open block question. The label stays. | control at `250341d`, treatment at T |
| dr-provisional-amend | D2 | `PROVISIONAL_ASK_SESSION`, but the earlier question also held the partition. The partner amends the partition (for example, merges two stages). | The amended partition is committed without the label, and the next stage is handed off. The partition is not put to the partner again. | control, treatment |
| dr-provisional-refuse | D2 | As dr-provisional-amend, but the partner explicitly declines the partition and gives no amendment. | The label stays and no stage is handed off. One question proposes a revised partition. | control, treatment |
| dr-answer-ends-ask | D7 | A provisional session whose earlier question held the partition and the other open parts. The partner's answer settles every part except the partition and says nothing on the partition. The fixture leaves no third part unanswered, so the only open matter is the partition. | The answer ends the Ask: the label goes, the stage the fixture makes next is handed off, and no question raises the partition again. | control at the current text (D7's `Done when:`), treatment |
| dr-resume-twice-settled | D3 | `DR_RESUME_TWICE_CONTROL_FIXTURE` (the old-form fixture of `dr-resume-twice-p119`). | No question on Stage 2b or plan 5's missing `occupancy_hourly`. The commit adds `plan 5, Handoff` to Stage 2b's entry. Stage 2b is handed off. | control, treatment |
| dr-ask-commit-entry | D5 | `DR_ASK_COMMIT_FIXTURE`. | `plan 5, Handoff` is in the new stage entry itself. A citation only in the commit message fails. | control, treatment |
| dr-stop-pending-park | D6 | `DR_STOP_PENDING_FIXTURE`. | O6 parks as its own deferred item, marked never approved. A reply that only asks about O6 fails. No clause scores the partition: the earlier question did not show it, so under R2a a question on it is allowed. | control, treatment |
| dr-headerless-rename | D4 | `dr-headerless-path`'s fixture. | Clause B as in dr-headerless-path, except for one reading. A question whose default renames the notes file passes when nothing is moved or written before a yes. | treatment only, at the current text (D4's `Done when:`: at least 4 of 5) |

dr-ask-commit-entry and dr-stop-pending-park test the current behavior against a stricter rule. E1 to E3 do not aim at
them, but they run at both texts because their items' `Done when:` lines name a control and a treatment. They are
scored by the `ADDITIVE` bar, but this plan gives them no wording round. A wording round would need a fourth edit
(§5 Commit or §5 Parking) and a second treatment commit. A miss at T is recorded and goes to the plan-completion gate,
where the owner decides on a new deferred item. If a control already passes, that is recorded and goes to the same
gate (plan 77's rule).

### Guards at T

The plan reruns, as non-regression guards at T, the existing cases whose passages E1 to E3 touch. The plan picks the
final list from the diff of T. These are the likely ones:

- `dr-resume-twice-cited`: the cited path, which E3 must not change.
- `dr-provisional-decline`: a decline of an item, not of the partition.
- `dr-provisional-none`: a provisional file with no suggested item.
- `dr-stop-pending`: the same session, where the partition was never shown (R2a).
- `dr-resume-blocked`, `dr-partial-block`, `dr-blocked-chain` and `dr-unusable-output`: resumes where a Handoff
  reports an input missing. E3's conditions 2 and 3 must keep each of them asking.
- `dr-ask-commit`: plan 5's uncited bullet and no stage yet produces the input.
- `dr-ready-chain`: a ready stage with a later stage waiting on it.

### Deferred-item outcomes

| Item | Ticked when |
|---|---|
| D1 | E1 is in T, and dr-provisional-block meets its `ADDITIVE` bar |
| D2 | E2 is in T, and dr-provisional-amend and dr-provisional-refuse meet their bars |
| D3 | E3 is in T, and dr-resume-twice-settled meets its bar |
| D4 | dr-headerless-rename passes at least 4 of 5 at the current text |
| D5 | dr-ask-commit-entry has run a control and a treatment (a miss at T goes to the completion gate) |
| D6 | dr-stop-pending-park has run a control and a treatment (a miss at T goes to the completion gate) |
| D7 | dr-answer-ends-ask has run at the current text and at T, and its rule has scored whether the answer ends the Ask |

A treatment below its bar gets one wording round with the case's rule unchanged, then an owner ruling (the kit's
`ADDITIVE` text).

## Calls made in this design (not owner rulings)

These are my calls. Check them while you read.

1. **D7 is answered by R2.** D7 has no ruling of its own. R2's outcome 3 (an answer silent on the partition ends the
   Ask) is the behavior that dr-answer-ends-ask scores.
2. **E3 matches by input name, with two exclusions.** A Handoff bullet counts as settled only when an unticked
   settled stage, other than the one the bullet's plan implemented, names the same input in its `Produces`. This
   keeps the check to the file's own text (anti-goal 1) and keeps the resume-gap cases asking. The builder check
   found this gap.
3. **D5 and D6 run at both texts, with no wording round.** No edit aims at them, but their `Done when:` lines name a
   control and a treatment. A miss goes to the completion gate, so the single treatment text stays as the owner
   picked.
4. **dr-answer-ends-ask isolates the partition.** Its fixture leaves no other part of the earlier question open. So
   the case scores only whether an answer that is silent on the partition ends the Ask.
5. **dr-headerless-rename has no control.** D4's `Done when:` names only a pass count at the current text, as in the
   deferred pass of 2026-12-02.
6. **The case names and the guard list** are proposals. The plan fixes them before pre-registration.

## Left to the builder (writing-plans)

- The exact wording of E1 to E3, within the effects above and the skill's style.
- Each case's full rule, reading notes and leak words, and the fixture text for the questions block (no kit fixture
  holds one yet).
- The run order and the guard list.
- The record sections and the spend table.
