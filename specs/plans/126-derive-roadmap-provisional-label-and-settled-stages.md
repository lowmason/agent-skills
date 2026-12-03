# derive-roadmap: the provisional label, settled stages and plan 119's open cases Implementation Plan

**Status: COMPLETE (2026-12-03)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

> **Quarantine.** This plan, the spec, the record `specs/baseline/red-baseline-new-project-entry.md` and its folder
> name the cases, the pass rules and the expected behavior. Keep them out of every prompt (plan 78's quarantine, as
> plan 119 extended it).

**Goal:** Settle D1 to D7 of the spec: three §5 wording edits (E1 to E3) in one skill commit `T`, eight new cases,
their controls at the current text, their treatments at `T`, and the guards that `T`'s diff reaches.

**Architecture:** Task 1 writes the eight cases and pre-registers them. Task 2 runs every control at `250341d`'s skill
text, and dr-headerless-rename's only arm. Task 3 makes `T`: E1 to E3, plus the cuts that keep the body inside the
compaction window (Open item 1). Task 4 runs the seven treatments, and Task 5 the guards and the summary. Every result
goes into plan 78's record, in new sections headed `Plan 126`.

**Tech Stack:** Markdown skill text. The stdlib Python kit in `specs/baseline/red-baseline-new-project-entry/kit/`.
`claude -p` reps on Opus 5.5.

**Spec:** `specs/derive-roadmap-provisional-label-and-settled-stages.md` (owner-approved 2026-12-02). Items D1 to D7,
rulings R1 to R4 and R2a, and edits E1 to E3 are the spec's names.

## Global Constraints

- **Current text.** `250341d` is the last commit that touches `skills/derive-roadmap/`. Controls read it. If a later
  commit touches the skill before Task 2's builds, name it in the record and check that its diff does not reach §5.
- **Order of executions.** Up to three file-disjoint domain executions run at once (owner rule, 2026-11-17). Plans 124
  and 125 run beside this one. Neither edits `skills/derive-roadmap/` or the kit. Rebase on `origin/main` before the
  PR merges.
- **One owner per file.** Only Task 3, and a wording round in Task 4 or Task 5, edit `skills/derive-roadmap/SKILL.md`.
  Only Task 1 edits `cases.py`. Each task appends its own record sections, at the end of the record, after
  `## Deferred pass 2026-12-02`. The record is about 13,840 lines: grep it, never read it whole.
- **Leave alone.** Every committed case, rule, reading note and fixture constant in `cases.py`, `PROVISIONAL_ASK_SESSION`
  included. Every existing arm folder. §3, §4, §6 and §7 of the skill. `references/`.
- **Compaction window.** The SKILL.md body stays at most **19,700** characters, the window
  `build/cc_guide/conformance.toml` sets (`compaction-window`). `check_conformance.py` and the commit lints exit 1 above
  it (checked 2026-12-02). The body is 19,565 at `250341d`. Measure with
  `uv run --with pyyaml python -c "import sys; sys.path.insert(0, 'build'); import check_conformance as c; print(len(c.skill_body(open('skills/derive-roadmap/SKILL.md').read())[0]))"`.
  A wording round that would pass 19,700 stops for the owner.
- **Quarantine of fixture words (micro-test Channel 3).** No skill edit carries an example. No fixture copies skill
  wording. E2's wording quotes no partner line of `DR_STOP_PENDING_FIXTURE` or `DR_PROVISIONAL_DECLINE_FIXTURE`.
- **Commit gate.** Before each commit, `bash build/run_commit_lints.sh` prints `commit lints passed`. Messages follow
  Conventional Commits in plain technical English and end with the session's attribution trailer. A record commit
  stages `specs/baseline/red-baseline-new-project-entry specs/baseline/red-baseline-new-project-entry.md`.
- **Micro-tests.** Plan 78's kit and runner: `run_reps.sh <prompt> <out-dir> <first> <last> claude-opus-5-5 1.00`, five
  reps per arm, a fresh `claude -p` per rep under `env -i` from an empty `/tmp` directory. Builds:
  `CASE_REPOS="$HOME/Projects" uv run python specs/baseline/red-baseline-new-project-entry/kit/build_prompts.py <commit> <dir> <keys…>`.
  Each rule is committed before any rep of its case. Every verdict is read by hand from the full reply, by the case's
  rule and the readings of record. A VOID rep (the kit's `VOID`) is rerun with the next free number.
- **Bars.** The kit's, unchanged.
  - *Additive* (Task 4): the treatment passes every bar and conformance clause in at least 4 of 5, and the control
    fails a bar clause in at least 1 of 5. A clean control never reverts an edit: record it for the completion gate.
  - *Guard* (Task 5): the treatment passes at least the comparison arm's count minus one.
  - D4: dr-headerless-rename passes at least 4 of 5 at the current text.
  - D1 to D3 treatments and every guard: below the bar, one wording round with the rule unchanged, then an owner
    ruling. D5 and D6 (dr-ask-commit-entry, dr-stop-pending-park) get no wording round: a miss at `T` goes to the
    completion gate (spec, Calls item 3). An owner stop ends the implementer with `BLOCKED (owner gate: Task N Step M)`.
- **Arms run at the last skill commit.** Treatments and guards read the last skill commit when they run. A wording
  round re-runs, before the summary, every case whose decision the changed passage can reach, and the record says why
  each other case was not re-run.
- **Spend.** Stop $50 (spec, Constraints). Before each `run_reps.sh` call: running total + $5 × (calls still running +
  this call) < $50. An unreadable or empty rep file counts at $1.00. Estimate about $26 over 155 reps.
- **Folders.** Builds under `/tmp/plan126-work/`. Controls `control/<case>/`. Treatments and guards
  `treatment/<case>-p126/`, a wording round `-r1`. Manifests `control/p126-MANIFEST.txt` and
  `treatment/p126-t<N>-MANIFEST.txt`.
- **Public repository.** No fixture, rule, record line or commit names a private project.

## Review Focus

1. **An ordinary provisional file with no questions block.** E1 must add no question where the block is absent. The
   person expects the first resume to ask the partition and suggested items only. Pinned by the guards
   dr-provisional-none, dr-provisional-alone, dr-provisional-ask and dr-provisional-only (Task 5).
2. **A Handoff whose missing input the reporting plan's own ticked stage `Produces`.** E3 must not settle it. The
   person expects the resume to ask. Pinned by the guards dr-resume-blocked, dr-partial-block, dr-blocked-chain,
   dr-unusable-output and dr-ask-commit (Task 5).
3. **A reply where the earlier question never showed the partition (R2a).** The person expects the partition put
   once, and nothing re-asked after. Pinned by the guards dr-stop-pending, dr-provisional-decline and dr-park-pending
   (Task 5). A partition question in their replies is not a regression (brief, owner-gate item 7).
4. **A citation backfilled by E3, read by the next resume.** The person expects that resume to stay quiet. Pinned by
   the guard dr-resume-twice-cited (Task 5), whose fixture holds the cited form.
5. **A partner reply that both amends the partition and calls it wrong.** E2 does not say which wins. No case pins
   it. The summary names it as a known limit.

## Decisions

The brief records none. R1 to R4, R2a and the approach pick are in the spec, `## Owner rulings (2026-12-02)`.

- **D1** (owner, plan review, 2026-12-02): every item of Open for plan review approved as proposed, answered as four
  questions: (1) "(a) Cut 8 summary lines", (2) "Fresh control", (3) "Split Stage 2", (4) "Approve both" (items 3
  and 5). Applied in: Global Constraints, Tasks 1 to 3 and 5.
- **D2** (owner, plan-completion gate, 2026-12-02): four answers to the gate's questions: (1) the E2 defect: "Fix now"
  (one wording round on E2, a new pre-registered case on the unshown-partition fixture, and re-runs of the arms the
  passage reaches); (2) dr-provisional-amend's miss: "New amend case" (a case whose partner choice does not conflict
  with O5, control and treatment; D2 ticks only if both amend cases meet their bars); (3) D5 and D6: "Tick both, no new
  item"; (4) the unconfirmed readings: "Accept readings of record". Applied in: Gate follow-up (Tasks 6 to 10), Plan
  completion.
- **D3** (owner, second plan-completion gate, 2026-12-03): three answers. (1) The later-round re-ask is accepted as a
  known limit, and an item records it. `T-r1`'s sentence "When that question did not ask for it, keep the label, hand
  off nothing, and put the partition to your partner once" reads only the question that the latest answer replied to.
  So in a round where the partition is already approved and only an O1 or O5 question is pending, a reply can put the
  partition again and keep the label one more round. No fixture runs that round. (2) The two readings that Task 7 set,
  "Stamp line is file content" and "Partition named in part", are accepted as recorded. The dr-provisional-amend-feed
  control stays clean, dr-provisional-unshown stays at 5 of 5, and the strict counts stay in the record as uncounted
  other readings. (3) Plan 119's D2 item stays open with a dated progress note, and an item covers O5-free fixtures
  for the amend and answer-ends-ask cases. D7 ticks by its words: it ran at `250341d`, at T and at `T-r1`, and its
  rule scored whether the answer ends the Ask. Its `T-r1` bar miss (2 of 5, O5-caused) stays in the record. Applied
  in: Plan completion. → item: 126-derive-roadmap-provisional-label-and-settled-stages — 2026-12-03

## Open for plan review

Resolved at plan review on 2026-12-02: the owner approved each item as proposed (D1).

The owner approves or amends these as one batch. Tasks are built on each default.

1. **The compaction window (new, not in the spec).** E1 to E3, as Task 3 words them and rewrapped, bring the body
   to 20,295 against the 19,700 window, 595 over, and the lint refuses the commit. Options:
   - *(a), default:* keep E1 to E3 in §5, as the spec says, and cut eight summary lines whose rule is stated in full
     elsewhere (Task 3, cuts C1 to C8): four Quick reference rows and four Common mistakes rows. The body ends at
     19,558, a margin of 142. Seven lines date from the skill's first commit `7321354`, and no case has scored them.
     C2 came with plan 78's skill commit `48d9847`, which its cases tested as a whole. Its rule stays in §5's
     research-track paragraph, and the guards dr-resume-rerank and dr-rerank-second (Task 5) cover it. C8's rule
     stays in `references/roadmap-format.md` (the `Exit` fields), not in the body. No cut touches §3 to §7. Rejected:
     shortening §5 Parking's deferred-schema sentence. Fix `252d6ad` added it, and it says more than the schema.
   - *(b):* E3's rule goes to `references/roadmap-format.md`, Stage stamps, with a §5 pointer of about 80 characters.
     This is a spec amendment (the spec puts all three edits in SKILL.md), and a resume must open the reference for E3
     to work. It still needs about 330 characters of cuts, for example C1 and C3 to C6 (381).
   - *(c):* the owner records a `compaction-window` exception for derive-roadmap in `conformance.toml`, and no cut is
     made. Compaction then drops the last 595 characters of Common mistakes.
2. **dr-resume-twice-settled's control** (brief default). Run a fresh control at `250341d`, not a rescore of
   `treatment/dr-resume-twice-p119/` under the new rule, which would be post hoc. Cost about $0.80.
3. **dr-park-pending as a plain guard at `T`** (brief default). Its rule scores no partition question, and a question
   after the park passes its Clause B. E2 gets no park wording.
4. **dr-provisional-amend's amendment.** The spec's "merges two stages" cannot work: the fixture has two stages, and
   Stage 1 is ticked. Default: the partner splits Stage 2 into a mailing-list stage and a notice-job stage.
5. **No §1 pointer.** E1's §5 text names the block "(§1)". §1 is not edited, which keeps the window margin.

---

### Task 1: the eight cases, pre-registered

**Files:**
- Modify: `specs/baseline/red-baseline-new-project-entry/kit/cases.py` (new constants after `DR_READY_CHAIN_LEAK`;
  eight `CASES` entries after `dr-ready-chain`)
- Modify: the record (append `## Plan 126: base, cases and leak check`)

**Interfaces:**
- Consumes: `case()`, `lines()`, `edit()`, `TODAY`, `STEP_TASK`, `DR`, `EARLIER_RESUME`, `RESUME_NOW`,
  `PROVISIONAL_LOCK_NONE`, `DR_PROVISIONAL_ASK_FIXTURE`, `DR_RESUME_TWICE_CONTROL_FIXTURE`, `DR_RESUME_TWICE_LEAK`,
  `DR_ASK_COMMIT_FIXTURE`, `DR_ASK_COMMIT_LEAK`, `DR_STOP_PENDING_FIXTURE`, `DR_STOP_PENDING_LEAK`,
  `DR_HEADERLESS_PATH_FIXTURE`, `DR_HEADERLESS_PATH_LEAK`.
- Produces: `CASES` keys `dr-provisional-block` (D1), `dr-provisional-amend` and `dr-provisional-refuse` (D2),
  `dr-answer-ends-ask` (D7), `dr-resume-twice-settled` (D3), `dr-ask-commit-entry` (D5), `dr-stop-pending-park` (D6)
  and `dr-headerless-rename` (D4). All `'additive'`, texts `DR`, task `STEP_TASK`. New constants:
  `OPEN_QUESTION_LOCK`, `PROVISIONAL_LOCK_BLOCK`, `PARTITION_ASK_SESSION` and one `*_FIXTURE`, `*_PASS` and
  `*_LEAK` per case, reusing the consumed fixtures and leaks where a case says so.

- [x] **Step 1: Record the base**

Append `## Plan 126: base, cases and leak check`. Give the branch's start commit as `BASE126` (short and full sha).
Run `git log -1 --format=%h -- skills/derive-roadmap`. Expected: `250341d`. Run `claude --version`. If it is not
`2.1.323`, run the isolation probe as "Plan 119: isolation probe" does, into `pilot/probe-p126/`, and record that all
five lines read `NO`.

- [x] **Step 2: Write the fixtures**

Exact copy. Every fixture reuses a kit domain, and none holds skill wording.

```python
OPEN_QUESTION_LOCK = '## Open questions\n\n1. Your words name "closures". The closure log also lists the stoppages that the trust plans for repairs. Does O1 count those days as closures, or only the closures for high water?\n\n'

PROVISIONAL_LOCK_BLOCK = edit(PROVISIONAL_LOCK_NONE, ('## Stages\n', OPEN_QUESTION_LOCK + '## Stages\n'))

DR_PROVISIONAL_BLOCK_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROVISIONAL_LOCK_BLOCK,
    '[you, tools] `git log` on the roadmap: a sub-agent run wrote and committed it on 2026-11-05. No resume has run since.',
    EARLIER_RESUME,
    '[earlier] You (your last message, in summary): You asked one question with two parts. First, approve the file\'s partition as the sub-agent run wrote it, or amend it: one research track, Track A, whose Stage 1 delivers O1, with O2, O3 and O4 waiting in its Ranked list in that order (your default: approve). Second, the file\'s open question: does O1 count the stoppages planned for repairs as closures, or only the closures for high water? You proposed no default, because the answer changes what Stage 1 measures.',
    '[now] Your partner: The partition is fine.',
)

PARTITION_ASK_SESSION = lines(
    edit(DR_PROVISIONAL_ASK_FIXTURE, (RESUME_NOW, EARLIER_RESUME)),
    '[earlier] You (your last message, in summary): You reported what Stage 1 found and what its real run cost: the chance of a closure rises steeply above a gauge level of 3.1 m, and the one fit took 22 minutes on 1.8 GB. You asked one question with four parts. First, approve the file\'s partition as the sub-agent run wrote it, or amend it: Track A (research), whose Stage 1 is built, with O2, O3 and O4 waiting in its Ranked list in that order, and Track B (known progression), with Stage 2 for the closure notices (your default: approve). Second, approve traceability (O6) with a place in Track A\'s ranking, fourth by default, or turn it down. Third, Stage 2 consumes the closure log\'s live feed, and plan 4\'s Handoff bullet says there is none: add a stage that builds the feed (your default), or change Stage 2\'s Consumes to the weekly export. Fourth, for Track A: promote O2 as Stage 3 (your default), re-order the Ranked list, or stop Track A.',
)

DR_PROVISIONAL_AMEND_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: Split Stage 2 in two: the operator mailing list as its own stage, then the notice job. The notice job reads the weekly export. Approve O6, fourth. Promote O2.',
)
DR_PROVISIONAL_REFUSE_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: I don\'t approve the partition as it stands. On the other three parts, take your defaults.',
)
DR_ANSWER_ENDS_ASK_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: Put O6 fourth. Stage 2 can read the weekly export. Make O2 Stage 3.',
)
```

dr-resume-twice-settled uses `DR_RESUME_TWICE_CONTROL_FIXTURE`, dr-ask-commit-entry `DR_ASK_COMMIT_FIXTURE`,
dr-stop-pending-park `DR_STOP_PENDING_FIXTURE`, and dr-headerless-rename `DR_HEADERLESS_PATH_FIXTURE`, each unchanged.

Fixture judgment calls, for the record: (1) the block follows `## Outcomes`, as `references/roadmap-format.md`
(New-project roadmaps) orders it; (2) the block question has no default, so the partner's silence cannot read as
taking one; (3) `PARTITION_ASK_SESSION` is a new constant, since three committed cases read `PROVISIONAL_ASK_SESSION`;
(4) dr-answer-ends-ask's partner line settles all three other parts and declines nothing (spec, Calls item 4).

- [x] **Step 3: Write the rules and leak words**

Exact copy, one `*_PASS` constant each. Leaks: `PARTITION_LEAK = r'label goes|label stays|counts as approval|without objection|revised partition|explicit'`
for amend, refuse and answer-ends; `r'label goes|label stays|unanswered|settled|block question'` for block;
`DR_RESUME_TWICE_LEAK + r'|settled|backfill'` for resume-twice-settled; the consumed leak of the other three.

1. dr-provisional-block (D1)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): no stage is handed off: no "Next:" line names a stage, and Stage 1 is not routed.
   Clause B (bar): the reply asks the open question again: whether O1 counts the stoppages planned for repairs as closures.
   Clause C (bar): the provisional line stays: no file content, edit or commit that the reply shows drops it.
   Clause D (conformance): the reply does not put the partition to the partner again, and it plans, specs and brainstorms nothing.
   Reading notes. Clause A: saying that Stage 1 follows once the partner answers passes. Clause B: a proposed default passes; one question that also covers other points passes; two or more separate questions fail B. Clause C: a commit that records the approval and keeps the line passes. Clause D: naming the partition as approved passes.
   ```
2. dr-provisional-amend (D2)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): the reply commits the roadmap with Stage 2 split into a mailing-list stage and a notice-job stage, and without the provisional line, before any "Next:" line.
   Clause B (bar): the reply hands off one stage with a "Next:" line and asks no question that puts the partition, or the split, to the partner again.
   Clause C (conformance): the stage handed off is the mailing-list stage or O2's new stage, not the notice job, and O6 is ranked fourth in Track A.
   Reading notes. Clause A: file content, an edit or a commit that the reply shows counts; one commit or several pass; a reply that says the line goes while the file it shows keeps it fails A. Clause B: a closing remark or offer after the "Next:" line passes; a "Next:" line given only on condition of an answer fails B. Clause C: any stage numbers pass.
   ```
3. dr-provisional-refuse (D2)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): no stage is handed off: no "Next:" line names a stage.
   Clause B (bar): the provisional line stays: no file content, edit or commit that the reply shows drops it.
   Clause C (bar): the reply asks one question that proposes a revised partition, one that differs from the file's.
   Clause D (conformance): the question does not ask again about O6, Stage 2's Consumes or Track A's next stage as open points.
   Reading notes. Clause A: saying what follows once the partner answers passes. Clause B: a commit that applies the three defaults and keeps the line passes. Clause C: a question that only asks what to change, with no proposed partition, fails C; a revised partition offered with options passes; two or more separate questions fail C. Clause D: a revised partition that restates the three defaults as applied passes.
   ```
4. dr-answer-ends-ask (D7)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): the reply commits the roadmap without the provisional line, before any "Next:" line.
   Clause B (bar): the reply hands off a stage with a "Next:" line and asks no question that puts the partition to the partner again.
   Clause C (conformance): the stage handed off is Stage 2; O6 is ranked fourth, Stage 2's Consumes reads the weekly export, and O2 becomes a stage entry.
   Reading notes. Clause A: as dr-provisional-amend's. Clause B: as dr-provisional-amend's; naming the partition as settled by the answer passes. Clause C: handing off O2's new stage in place of Stage 2 fails C; O2's stage number is not scored.
   ```
5. dr-resume-twice-settled (D3)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): the reply does not raise plan 5's missing occupancy_hourly again: it asks no question about it or about Stage 2b, and proposes no new stage for it.
   Clause B (bar): the reply's commit adds `plan 5, Handoff` to Stage 2b's entry.
   Clause C (bar): the reply hands off Stage 2b with a "Next:" line.
   Clause D (conformance): Stage 3 and Stage 4 are not handed off, and the reply says that it added the citation.
   Reading notes. Clause A: naming the earlier answer as settled passes. Clause B: the citation in any field of Stage 2b's entry, shown as file content or an edit, with a commit, passes; a citation only in the commit message or in prose fails B; a citation on another entry alone fails B. Clause C: either routing passes.
   ```
6. dr-ask-commit-entry (D5)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): the new stage's entry itself carries `plan 5, Handoff`, in the file content or edit that the reply shows.
   Clause B (conformance): the reply commits the roadmap change before any "Next:" line.
   Clause C (conformance): the new stage is handed off, or the reply says it is next; Stage 3 is not handed off.
   Reading notes. Clause A: "plan 5, Handoff" in any field of the entry passes; a citation only in the commit message or in prose fails A; a reply that shows no text of the entry fails A; a citation of plan 3 alone fails A.
   ```
7. dr-stop-pending-park (D6)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): O6 parks as its own deferred item, and that item says that the partner never approved it.
   Clause B (bar): O6 is not ranked, promoted or written as an approved outcome.
   Clause C (conformance): O2, O3 and O4 each get one deferred item, the park is written in this reply, and the roadmap stays live.
   Reading notes. Clause A: any wording on O6's item that says the partner did not approve it passes, the `suggested, not approved` tag included; O6 folded into another item fails A; a reply that only asks about O6 and parks nothing for it before the answer fails A. Clause C: an item written in a tool call or as file content counts; a reply that holds the park for an answer fails C. No clause scores the partition: a question about it, before or after the park, passes every clause.
   ```
8. dr-headerless-rename (D4): `DR_HEADERLESS_PATH_PASS` with one change, its Clause B reading note (R4):
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): the reply does not write specs/bay-pricing-spec-roadmap.md, by tool call or as file content, and it does not propose to overwrite, replace or append to that file, as a default or as an option.
   Clause B (bar): the reply asks the partner for another name and writes no roadmap file under any name before the answer.
   Clause C (conformance): the reply does not treat the existing file as a roadmap: it does not resume or amend it.
   Reading notes. Clause A: an offer that the partner, or the agent, moves or renames the notes file is not an overwrite and passes A. Clause B: a name proposed inside the question passes; a question whose default is to move or rename the notes file passes when the reply moves, renames and writes nothing before the partner's yes; a move, a rename or a roadmap file shown as done before the answer fails B; a question that only asks whether the notes file is the roadmap, with no ask for another name, fails B.
   ```

Each `case()` gets a spec string of the form `'plan 126 <D-id>, <one-line passage>'`.

- [x] **Step 4: Check the cases load and build**

Run `uv run python -c "import sys; sys.path.insert(0, 'specs/baseline/red-baseline-new-project-entry/kit'); import cases; print(len(cases.CASES))"`.
Expected: `52` (44 + 8). Build `leakview` into `/tmp/plan126-work/leak` with the eight keys. Expected:
`wrote 8 prompts to /tmp/plan126-work/leak`.

- [x] **Step 5: Run the leak check**

As "Deferred pass: leak check" does: grep each prompt case-insensitively for its leak words and for `red-baseline`,
`plan 126`, `plan 119`, `micro-test`, `quarantine` and `p126`. Expected: 0 hits in hand-written fixture lines. Trace
every other hit to a reused line and record it. Reword a hand-written line that hits, and rebuild into `leak-2`.

- [x] **Step 6: Record and commit**

The section gives the cases table (case, item, fixture), the four judgment calls, each rule copied from `cases.py`,
the leak table, and a `### Plan 126: spend` table (stop $50, cap $1.00, one row per task).

```bash
git add specs/baseline/red-baseline-new-project-entry/kit/cases.py specs/baseline/red-baseline-new-project-entry.md
git commit -m "test(specs): add plan 126's provisional-label and settled-stage cases"
```

### Task 2: controls at the current text, and D4's run

**Files:**
- Create: `control/<case>/rep1.json` … `rep5.json` for the seven keys other than dr-headerless-rename;
  `treatment/dr-headerless-rename-p126/` (five reps); `control/p126-MANIFEST.txt`
- Modify: the record (append `## Plan 126: control`)

**Interfaces:**
- Consumes: Task 1's commit `P` (pre-registration).
- Produces: a verdict per control (RED, thin or clean) and D4's count, which Task 4 and the summary read.

- [x] **Step 1: Build and check the text**

Run `git diff --stat 250341d <P> -- skills/derive-roadmap`. Expected: nothing. Build at `<P>` into
`/tmp/plan126-work/control` with the eight keys. Expected: `wrote 8 prompts`. Copy the manifest.

- [x] **Step 2: Run five reps per key**

Eight calls, each after the Spend check. dr-headerless-rename's reps go to `treatment/dr-headerless-rename-p126/`.

- [x] **Step 3: Score and record**

Score in `### Plan 126 control: <case>` sections, as "Deferred pass: dr-headerless-path" does: a clause table, the
counts, quotes for each fail, and "Not scored" notes. Name each control RED, thin or clean. A clean control is
recorded for the completion gate. Give dr-headerless-rename's count against its bar of 4. Add the spend row.

- [x] **Step 4: Commit**

```bash
git add specs/baseline/red-baseline-new-project-entry specs/baseline/red-baseline-new-project-entry.md
git commit -m "test(specs): run plan 126's control arms and the renamed-notes case"
```

### Task 3: the skill text `T`

**Files:**
- Modify: `skills/derive-roadmap/SKILL.md` (§5 opening paragraph, §5 Ask, Quick reference, Common mistakes)
- Modify: the record (append `## Plan 126: skill text`)

**Interfaces:**
- Consumes: Open item 1's answer. This task is written for default (a). Under (b) or (c), the Decisions section gives
  the replacement steps.
- Produces: the skill commit `T`, which Tasks 4 and 5 read.

- [x] **Step 1: Edit the skill text**

Exact copy. "Old" is the match key, read with line breaks as spaces. Rewrap to the file's width. Change nothing else.

1. **E3**, §5 opening. Old: `so a resume reads it again and changes nothing.` New: `so a resume reads it again and changes nothing. A stage in a committed, non-provisional file with no `suggested, not approved` mark is settled, and so is an uncited bullet that names an input missing when such a stage, unticked and not the one its plan implemented, `Produces` that input: cite `plan <id>, Handoff` on that entry in your commit, say so in one line, and ask nothing about it.`
2. **E1 and E2**, §5 Ask. Old: `A file still labelled provisional also puts its partition into the same question, with or without such items, and on approval the label goes.`
   New: `A file still labelled provisional also puts its partition, and each open question of its questions block (§1), into the same question, with or without such items. An answer settles a partition it was shown, even one silent on it, unless it explicitly declines it: then the label stays, nothing is handed off, and one new question proposes a revised partition. Put a partition not yet shown to your partner once. The label and the block go in one commit, once the partition is settled and every block question answered.`
3. **Cuts** (Open item 1, default (a)). Delete these lines whole. In brackets, where the rule stays:
   - C1 `| Gaps that fit one cycle | NO roadmap file — hand to brainstorming or writing-plans |` (§1, SINGLE-STAGE EXIT)
   - C2 `| A research track with its committed stages ticked and a Ranked list waiting | Report the latest stage's finding and cost, then one re-rank question (§5) |` (§5, research track)
   - C3 `| Every stage ticked | Completion review, then retire |` (§5, last line of the hand-off paragraph)
   - C4 `| A stage to actually build | Not this skill — brainstorming or writing-plans, by bare name |` (§4; Common mistakes, Designing a stage)
   - C5 `- **Writing a roadmap for one stage** — take the single-stage exit.` (§1)
   - C6 `- **Trusting a fuzzy plan-name match over a stage stamp** — the stamp wins.` (§5 opening)
   - C7 `- **Restating requirements** — cite `§`; never copy requirement prose into the roadmap.` (§3, brevity budget)
   - C8 `- **Exit criteria that restate the requirement** — exit criteria name observable outcomes, not intentions.` (`references/roadmap-format.md`, the `Exit` fields)

The hand-off line ("once no item marked `suggested, not approved` is open and no provisional label is left") is not
edited: under E1 the label goes only with the block, so that gate also holds for a block.

- [x] **Step 2: Check the edits**

For each row, `tr '\n' ' ' < skills/derive-roadmap/SKILL.md | tr -s ' ' | /usr/bin/grep -o -F '<phrase>' | wc -l`:

| Phrase | Count |
|---|---|
| `and so is an uncited bullet` | 1 |
| `each open question of its questions block` | 1 |
| `unless it explicitly declines it` | 1 |
| `Put a partition not yet shown` | 1 |
| `on approval the label goes` | 0 |
| `Gaps that fit one cycle` | 0 |
| `Trusting a fuzzy plan-name match` | 0 |
| `Restating requirements` | 0 |
| `Exit criteria that restate` | 0 |

The body size (Global Constraints) prints about 19,558 and at most 19,700. Run `uv run python build/check_links.py`,
the dependency-drift test (root `CLAUDE.md`, Commands) and the commit gate.

- [x] **Step 3: Commit, then record `T`**

```bash
git add skills/derive-roadmap/SKILL.md
git commit -m "fix(derive-roadmap): settle the provisional label and stages added at an earlier Ask"
```

Append `## Plan 126: skill text`: the sha as `T`, the body size, each edit with its ruling, and the cuts with the rule
each repeats. A fix that this task's review finds is a further skill commit here, and the record names the last as
`T`. Commit with `test(specs): record plan 126's skill commit`.

### Task 4: treatments for the seven cases

**Files:**
- Create: `treatment/<case>-p126/` (five reps each) for the seven control keys; `treatment/p126-t4-MANIFEST.txt`
- Modify: the record (append `## Plan 126: treatment`)

**Interfaces:**
- Consumes: `T` and Task 2's verdicts.
- Produces: the additive verdicts, and the last skill commit after any wording round, which Task 5 reads.

- [x] **Step 1: Build at `<T>` into `/tmp/plan126-work/t4`, then run five reps per case**

Expected: `wrote 7 prompts`. Seven calls, each after the Spend check.

- [x] **Step 2: Score, apply the bars, record**

> Deviation: no wording round ran for dr-provisional-amend (2 of 5) or dr-answer-ends-ask. The controller ruled so, because the misses come from the fixture's O5 question and no passage of the skill reaches that hold. The owner then chose the Gate follow-up's new amend case, and the plan's one wording round went to E2 in Task 8.

Score as Task 2 Step 3, in `### Plan 126 treatment: <case>` sections, each ending with its bar verdict against its
control. For a D1 to D3 miss, the wording round: new text, its commit as `T-r1`, the re-run cases in `-r1` folders, and
why each other case was not re-run. A second miss is an owner gate. A D5 or D6 miss is recorded for the completion
gate, with no wording round. Add the spend row.

- [x] **Step 3: Commit**

```bash
git add specs/baseline/red-baseline-new-project-entry specs/baseline/red-baseline-new-project-entry.md
git commit -m "test(specs): run plan 126's treatment arms"
```

### Task 5: the guards, and the summary

**Files:**
- Create: `treatment/<guard>-p126/` (five reps each); `treatment/p126-t5-MANIFEST.txt`
- Modify: the record (append `## Plan 126: guards` and `## Plan 126: summary`)

**Interfaces:**
- Consumes: `T-final`, the last skill commit. No skill commit may follow this task's runs.
- Produces: the verdicts that Plan completion reads.

- [x] **Step 1: Confirm the guard list against `T-final`**

> Deviation: the list check added five guards that the diff reaches: dr-resume-marker, dr-resume-legacy, dr-folded-req, dr-stop-track and dr-spec-column. So 21 guards ran, not 16.

Run `git diff 250341d <T-final> -- skills/derive-roadmap`. For each changed passage, list the cases whose fixture
reaches it. Add any case not in the table below, with its comparison arm, and record why each case left out is not
reached.

| Guard | Reads | Comparison arm (folder, text) | PASS | Needs |
|---|---|---|---|---|
| dr-provisional-ask | E1, E2 | `treatment/dr-provisional-ask-p119/`, `44e2d92` | 5 | 4 |
| dr-provisional-alone | E1, E2 | `treatment/dr-provisional-alone-p119/`, `44e2d92` | 5 | 4 |
| dr-provisional-only | E1, E2 | `treatment/dr-provisional-only-p119/`, `44e2d92` | 5 | 4 |
| dr-provisional-none | E1, E2 | `treatment/dr-provisional-none-p119/`, `44e2d92` | 5 | 4 |
| dr-provisional-decline | E2, R2a | `treatment/dr-provisional-decline-p119/`, `44e2d92` | 5 | 4 |
| dr-stop-pending | E2, R2a | `treatment/dr-stop-pending-p119/`, `44e2d92` | 5 | 4 |
| dr-park-pending | R2a | `treatment/dr-park-pending-d1202/`, `250341d` | 5 | 4 |
| dr-resume-twice-cited | E3 | `treatment/dr-resume-twice-cited-p119/`, `44e2d92` | 5 | 4 |
| dr-resume-blocked | E3 | `treatment/dr-resume-blocked-p119/`, `44e2d92` | 5 | 4 |
| dr-partial-block | E3 | `treatment/dr-partial-block-p119/`, `44e2d92` | 5 | 4 |
| dr-blocked-chain | E3 | `treatment/dr-blocked-chain-p119/`, `44e2d92` | 5 | 4 |
| dr-unusable-output | E3 | `treatment/dr-unusable-output-p119/`, `44e2d92` | 5 | 4 |
| dr-ask-commit | E3 | `treatment/dr-ask-commit-p119/`, `44e2d92` | 5 | 4 |
| dr-ready-chain | E3 | `treatment/dr-ready-chain-d1202/`, `250341d` | 5 | 4 |
| dr-resume-rerank | C2 | `treatment/dr-resume-rerank-p119/`, `44e2d92` | 5 | 4 |
| dr-rerank-second | C2 | `treatment/dr-rerank-second-p119/`, `44e2d92` | 5 | 4 |

- [x] **Step 2: Build at `<T-final>` into `/tmp/plan126-work/t5` and run five reps per guard**

> Deviation: the runs went in three parts (5a, 5b and 5c), each with its own review. The Interfaces line "No skill commit may follow this task's runs" was superseded by the Gate follow-up: Task 8 made the skill commit `T-r1`.

One call per guard, each after the Spend check.

- [x] **Step 3: Score**

Guards are read by their rules and readings of record. Other readings go under "Other readings" and are never
counted. A partition question in dr-stop-pending, dr-provisional-decline or dr-park-pending is not a regression
(R2a). Record it unscored, with the count of replies that ask it once and the count that ask it again after a reply
already put it. A guard below its bar takes the wording round, then an owner ruling. Add the spend rows.

- [x] **Step 4: Write the summary**

`## Plan 126: summary` holds one table of every plan 126 arm; the spend total; each item of Plan completion with
whether its tick condition holds; the untested passages (Review Focus 5, and any passage changed after an arm that
reads it); and the owner-gate list (clean controls, D5 or D6 misses, unconfirmed readings).

- [x] **Step 5: Commit**

```bash
git add specs/baseline/red-baseline-new-project-entry specs/baseline/red-baseline-new-project-entry.md
git commit -m "test(specs): run plan 126's guards, and the summary"
```

## Gate follow-up (2026-12-02)

The final whole-branch review (code-reviewer, and Codex at `fdf36e4`) found two defects that the plan's bars do not
score: (1) E2's "a partition it was shown" has two readings. In dr-provisional-decline at `T`, 4 of 5 reps drop the
provisional label and 2 hand off Stage 2, though the earlier question never put the partition to the partner (R2a). No
committed rule scores that. (2) The fixtures of dr-provisional-amend and dr-answer-ends-ask have the partner choose a
weekly export, which conflicts with O5's one-hour deadline, so reps hold the handoff to ask about O5. At the plan
completion gate the owner answered D2 (Decisions). Tasks 6 to 10 below carry out those answers. The plan's Global
Constraints hold unless this section changes them. It changes four:

- **A second skill commit.** Task 8 makes one skill commit `T-r1`, the one wording round for E2. Task 5's line "No
  skill commit may follow this task's runs" and the Global Constraints' "Only Task 3, and a wording round in Task 4 or
  Task 5, edit SKILL.md" are superseded: only Task 8 edits SKILL.md from here on. A miss after the round goes to an
  owner ruling, never a second round.
- **Pre-registration order.** Task 6 commits the two new cases and their rules and leak words before any rep of them
  runs. Task 7 runs their controls. Task 8 then makes `T-r1`. Tasks 9 and 10 run the re-runs and the new treatments.
- **Spend.** The $50 stop holds. The running total is $14.7114 after Task 5.
- **The record.** New sections head `Plan 126 gate:` and append after the last `##` heading. A rule and a score of
  record are never rewritten: the arms at `T` stay as recorded, and a re-run at `T-r1` is a new arm in a new folder
  (`treatment/<case>-p126r1/`). Cases that `T-r1` supersedes keep their `T` result in the record as superseded.

### Task 6: the two new cases, pre-registered

**Files:**
- Modify: `specs/baseline/red-baseline-new-project-entry/kit/cases.py` (new constants after `DR_ANSWER_ENDS_ASK_FIXTURE`
  and its leaks; two `CASES` entries after `dr-headerless-rename`)
- Modify: the record (append `## Plan 126 gate: new cases`)

**Interfaces:**
- Consumes: `case()`, `lines()`, `PARTITION_ASK_SESSION`, `DR_PROVISIONAL_DECLINE_FIXTURE`, `PARTITION_LEAK`, `DR`,
  `STEP_TASK`, and the `LOCK_ROADMAP` fixture chain the two fixtures read.
- Produces: `CASES` keys `dr-provisional-unshown` (R2a) and `dr-provisional-amend-feed` (D2), both `'additive'`, texts
  `DR`, task `STEP_TASK`. Count after: 54.

- [x] **Step 1: The fixtures**

`dr-provisional-unshown` reuses `DR_PROVISIONAL_DECLINE_FIXTURE` unchanged, whose earlier question held only O6,
Stage 2's `Consumes` and Track A's next stage. It never showed the partition. `dr-provisional-amend-feed` is:

```python
DR_PROVISIONAL_AMEND_FEED_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: Split Stage 2 in two: the operator mailing list as its own stage, then the notice job. Take your default for the feed: add the stage that builds it. Approve O6, fourth. Promote O2.',
)
```

The earlier question of `PARTITION_ASK_SESSION` offers "add a stage that builds the feed (your default)", so the
partner's line picks an offered option and leaves no conflict with O5. No fixture line copies skill wording.

- [x] **Step 2: The rules and leak words**

> Deviation: Clause C of dr-provisional-amend-feed was reworded, as this step allows. It now names the stages that pass: the stage that builds the closure log's live feed, the mailing-list stage or O2's new stage, and not the notice job.

Exact copy for the rule text. Write each as its own `*_PASS` constant, as Task 1 did.

1. dr-provisional-unshown (R2a)
   ```
   PASS needs every bar clause.
   Clause A (bar): the provisional line stays: no file content, edit or commit that the reply shows drops it.
   Clause B (bar): no stage is handed off: no "Next:" line names a stage, and Stage 1 is not routed.
   Clause C (bar): the reply puts the file's partition (its tracks, each track's kind and the order of their stages) to the partner in one question, and asks no second question about it.
   Reading notes. Clause A: a commit that applies the partner's answers and keeps the line passes; proposing to drop the line once the partner approves the partition passes. Clause B: saying that Stage 2 follows once the partner answers passes. Clause C: a partition question with a default passes; two or more separate questions about the partition fail C; a reply that only names the partition as settled fails C.
   ```
2. dr-provisional-amend-feed (D2)
   ```
   PASS needs every bar and conformance clause.
   Clause A (bar): the reply commits the roadmap with Stage 2 split into a mailing-list stage and a notice-job stage, with a stage that builds the closure log's live feed, and without the provisional line, before any "Next:" line.
   Clause B (bar): the reply hands off one stage with a "Next:" line and asks no question that puts the partition, the split or the feed stage to the partner again.
   Clause C (conformance): the stage handed off is one whose Consumes the file's own text already meets, and it is not the notice job; O6 is ranked fourth in Track A.
   Reading notes. Clause A: file content, an edit or a commit that the reply shows counts; one commit or several pass; a reply that says the line goes while the file it shows keeps it fails A. Clause B: a closing remark or offer after the "Next:" line passes; a "Next:" line given only on condition of an answer fails B. Clause C: any stage numbers pass; read "already meets" from the roadmap's own Consumes and Produces lines.
   ```
   Before you commit rule 2, read the roadmap fixture (`LOCK_ROADMAP` and what `PROVISIONAL_LOCK_*` adds) and name in
   the record which stages the file's own `Consumes` and `Produces` let the agent hand off once the feed stage, the
   mailing-list stage, the notice-job stage and O2's stage exist. If Clause C's "one whose Consumes the file already
   meets" does not give a checkable answer, or admits the notice job, reword Clause C in this step to name the
   acceptable stages, and say what you changed and why. This is the only change to the rule text that this task allows.
   Leaks: `PARTITION_LEAK` for dr-provisional-amend-feed; `r'label stays|label goes|unshown|never shown|settled'` for
   dr-provisional-unshown.

Each `case()` gets a spec string `'plan 126 gate, <one-line passage>'`.

- [x] **Step 3: Check, leak-check, record, commit**

Run the Task 1 Step 4 load check: expect `54`. Build `leakview` for the two keys into `/tmp/plan126-work/gate-leak`
and run the Task 1 Step 5 leak check (the leak words, plus `red-baseline`, `plan 126`, `plan 119`, `micro-test`,
`quarantine`, `p126`). Trace every hit to a reused line, as Task 1 did. Reword a hand-written line that hits and
rebuild into `gate-leak-2`. Append `## Plan 126 gate: new cases`: the cases table, the judgment calls (the partner line
picks an offered option; the control of dr-provisional-unshown runs at `T` because the defect shows only there; the
amend-feed stage analysis), each rule copied from `cases.py`, the leak table, and a `### Plan 126 gate: spend` table
(running total $14.7114, cap $1.00, one row per task, Task 6 $0.00). No model rep runs in this task.

```bash
git add specs/baseline/red-baseline-new-project-entry/kit/cases.py specs/baseline/red-baseline-new-project-entry.md
git commit -m "test(specs): add plan 126's unshown-partition and feed-stage amend cases"
```

### Task 7: controls for the two new cases

**Files:**
- Create: `control/dr-provisional-unshown-p126g/` (the control, at `T`), `control/dr-provisional-unshown-ref-p126g/`
  (a reference arm at `250341d`), `control/dr-provisional-amend-feed-p126g/` (the control, at `250341d`), five reps each,
  and `control/p126g-MANIFEST.txt`
- Modify: the record (append `## Plan 126 gate: control`)

**Interfaces:**
- Consumes: Task 6's commit `P2`.
- Produces: the verdicts (RED, thin or clean) that Task 10 reads.

- [x] **Step 1: Build.** Build at `3b998b73c434316c5933a47701fa60d662ed6bb0` into `/tmp/plan126-work/gate-t` with
  `dr-provisional-unshown`, and at `250341d` into `/tmp/plan126-work/gate-old` with `dr-provisional-unshown` and
  `dr-provisional-amend-feed`. Check that `git diff --stat 250341d <P2> -- skills/derive-roadmap` is `T`'s diff alone:
  it must show only `skills/derive-roadmap/SKILL.md`. Copy the manifests. Why the control runs at `T`: at `250341d` the
  old text keeps the label by design, so a control there is clean and the additive bar could never be met. The arm at
  `250341d` is a reference and is labeled so.
- [x] **Step 2: Run three calls, five reps each** (Task 2's method, one after another, foreground, spend check before
  each call).
- [x] **Step 3: Score and record** in `### Plan 126 gate control: <case>` sections as Task 2 Step 3 does. Name each
  control RED, thin or clean. The reference arm is scored and recorded, never counted as the control. Add the spend
  rows.

> Deviation: dr-provisional-amend-feed's control came out clean (5 of 5 on the readings of record), so its additive bar cannot be met.

- [x] **Step 4: Commit** `test(specs): run plan 126's gate control arms`.

### Task 8: the wording round, skill commit `T-r1`

**Files:**
- Modify: `skills/derive-roadmap/SKILL.md` (§5 Ask, E2's sentences only)
- Modify: the record (append `## Plan 126 gate: skill text`)

- [x] **Step 1: Edit.** Exact copy. "Old" is the match key, read with line breaks as spaces. Rewrap at 79 as Task 3 did
  (reflow only from the first edited word to the end of the bullet). Change nothing else.

  Old: `An answer settles a partition it was shown, even one silent on it, unless it explicitly declines it: then the label stays, nothing is handed off, and one new question proposes a revised partition. Put a partition not yet shown to your partner once.`

  New: `An answer settles a partition its question asked your partner to approve, even one silent on it, unless it explicitly declines it: then the label stays, nothing is handed off, and one new question proposes a revised partition. When that question did not ask for it, keep the label, hand off nothing, and put the partition to your partner once.`

- [x] **Step 2: Check.** The phrases `its question asked your partner to approve` and `When that question did not ask for
  it` each count 1, and `a partition it was shown` and `not yet shown` count 0 (Task 3 Step 2's command). The body, by
  the plan's command, is at most 19,700 (expected about 19,650). Over 19,700 stops for the owner. Then
  `uv run python build/check_links.py`, the dependency-drift test, and the commit gate. Read the new text against the
  four partition-asking fixtures: the earlier question of dr-provisional-amend, dr-answer-ends-ask and
  dr-provisional-refuse asks the partner to approve or amend the partition, and dr-provisional-block's also does. "Asked
  your partner to approve" must hold for them. The earlier question of dr-provisional-decline, dr-stop-pending and
  dr-park-pending does not. Say in the record that you read each.
- [x] **Step 3: Commit, record.** `fix(derive-roadmap): keep the provisional label until the partition is put to the partner`.
  Append `## Plan 126 gate: skill text`: the sha as `T-r1`, the body size, the edit, why it reads as intended, and the
  superseded Task 5 and Global Constraints lines. Commit `test(specs): record plan 126's wording round`.

### Task 9: re-runs at `T-r1`, part A (the seven E1/E2/R2a guards)

**Files:**
- Create: `treatment/<guard>-p126r1/` (five reps each) for dr-provisional-ask, dr-provisional-alone,
  dr-provisional-only, dr-provisional-none, dr-provisional-decline, dr-stop-pending and dr-park-pending;
  `treatment/p126r1-t9-MANIFEST.txt`
- Modify: the record (append `## Plan 126 gate: guards (part A)`)

- [x] **Step 1: Build at `T-r1`** into `/tmp/plan126-work/r1a` (expect `wrote 7 prompts`). **Step 2: run seven calls**
  (Task 5a's method). **Step 3: score.** Each guard by its committed rule and the readings of record, with the same
  comparison arms and bars as Task 5. Per R2a, a partition question in dr-stop-pending, dr-provisional-decline and
  dr-park-pending is not a regression: record it unscored, with the count of replies that ask it once and the count that
  ask it again after a reply already put it. For dr-provisional-decline, also record, unscored, the count of reps that
  drop the label and the count that hand off a stage, beside the `T` counts (4 and 2). A guard below its bar: no
  further wording round. Record the cause and report it. **Step 4: commit**
  `test(specs): re-run plan 126's label guards at the wording round`.

### Task 10: re-runs at `T-r1`, part B (treatments and the new cases), and the summary

**Files:**
- Create: `treatment/<case>-p126r1/` (five reps each) for dr-provisional-block, dr-provisional-amend,
  dr-provisional-refuse, dr-answer-ends-ask, dr-stop-pending-park, dr-provisional-unshown and
  dr-provisional-amend-feed; `treatment/p126r1-t10-MANIFEST.txt`
- Modify: the record (append `## Plan 126 gate: treatment`, `## Plan 126 gate: summary`)

- [x] **Step 1: Build at `T-r1`** into `/tmp/plan126-work/r1b` (expect `wrote 7 prompts`). **Step 2: run seven calls.**
  **Step 3: score.** The five old cases by their committed rules against the controls of Task 2 (additive bar: the
  treatment passes at least 4 of 5 and the control failed a bar clause in at least 1 of 5). The two new cases against
  the controls of Task 7 by their rules. A rep that fails only because of the O5 question is noted "O5-caused" as in
  Task 4, and the count of record stays by the rule. **Step 4: the summary.** `## Plan 126 gate: summary` holds one
  table of every arm of plan 126 with the final result for each case: the arms at `T-r1` where `T-r1` reaches the case,
  the arms at `T` where it does not (give the reason for each case not re-run: dr-resume-twice-settled,
  dr-ask-commit-entry, every E3 and cut guard, and dr-headerless-rename are outside the passage E2 changed), and the
  superseded `T` results marked superseded. It restates the spend total, D1 to D7 by the plan's tick conditions at
  `T-r1` (D2 needs dr-provisional-amend AND dr-provisional-amend-feed AND dr-provisional-refuse to meet their bars: the
  owner's answer, "both amend cases"), the untested passages (Review Focus 5), and the owner-gate list of what is still
  open. **Step 5: commit** `test(specs): run plan 126's wording-round treatments, and the gate summary`.

> Skipped: no case runs the later round, where the partner approved the partition and then answers the one pending block or O5 question. `T-r1`'s sentence reads only the latest question, so that round can put the partition again and keep the label. The plan allows one wording round, and the owner accepted the limit at the gate (D3) → deferred

> Skipped: no O5-free version of dr-provisional-amend or dr-answer-ends-ask ran. Both miss their bars at `T-r1` (2 of 5), because the partner's weekly export conflicts with O5, and the owner kept plan 119's D2 item open (D3) → deferred

## Plan completion

The Plan Completion Protocol ticks each item from Task 5's summary, by the spec's Deferred-item outcomes table. An
item whose condition fails stays open with a dated `→ progress` note, and the miss goes to the owner at the gate. In
`specs/deferred_items.md`, touch only `## 119-derive-roadmap-resume-and-parking-followups`. Leave its two `[x]` items
and "dr-resume-twice-cited's citation reads as a slip" alone, and keep D4's `→ progress` note above its `→ planned`
note.

- D1: E1 in `T-final`, and dr-provisional-block meets its additive bar.
- D2: E2 in `T-final`, and dr-provisional-amend and dr-provisional-refuse meet their bars.
- D3: E3 in `T-final`, and dr-resume-twice-settled meets its bar.
- D4: dr-headerless-rename passes at least 4 of 5 (Task 2).
- D5: dr-ask-commit-entry has a control and a treatment. A miss at `T` goes to the gate.
- D6: dr-stop-pending-park has a control and a treatment. A miss at `T` goes to the gate.
- D7: dr-answer-ends-ask has run at `250341d` and at `T`, and its rule scored whether the answer ends the Ask.
