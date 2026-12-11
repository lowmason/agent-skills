---
name: derive-roadmap
description: >
  Use when a spec opens with a header naming derive-roadmap as the required
  next skill, when resuming staged work ("resume the roadmap", a
  specs/*-roadmap.md file), when comparing a spec against the current
  implementation to stage what remains, or when a project with nothing built
  yet needs its stages laid out ("lay out the stages", "roadmap this new
  project", outcomes or a progression to rank and stage). Partitions gaps or
  outcomes into staged spec-to-plan cycles. Never plans or brainstorms a stage
  itself.
license: MIT
metadata:
  author: Lowell Mason
  version: "1.0"
# cc-guide: lean.session-hygiene @2.1.345
---

# derive-roadmap

## Overview

Takes a Design Spec and the system it describes, and partitions the distance
between them into stages. Each stage is one spec→plan→implementation cycle
producing working, testable software — or, for a stage that answers a
question rather than builds, a written finding (§2).

**Core principle:** the roadmap routes; it never designs. Every stage exits
to brainstorming or writing-plans by bare name. This skill does not plan a
stage, and does not brainstorm one. Listing, splitting, ranking and costing
a new project's outcomes is partitioning, not design.

**Entry, in this order** — a spec's filename can echo a roadmap's without
being one, so resolve by header, not by name:

1. The document carries the roadmap header ("REQUIRED SKILL: derive-roadmap
   — resume via its reconcile step", `references/roadmap-format.md`) → §5,
   Resume. Resume reconciles an artifact that already exists, against stage
   stamps that are authoritative; fresh entry re-derives the partition from
   scratch. When a document could be read either way, resuming first is the
   safe direction — routing a live roadmap into fresh entry discards the
   reconciliation §5 exists to do.
2. Your partner says the project has nothing built (below) and asks for a
   roadmap, or gives its outcomes or its stages in their own words, with or
   without a spec → §7, New-Project Entry. A request that only names a spec
   is not this case: §1 runs the gap analysis and makes the offer.
3. The document carries the Synthesize-mode routing header ("REQUIRED NEXT
   SKILL: derive-roadmap", describe-critique-methodology's
   `spec-synthesis.md`) → §1, Gap analysis.
4. An explicit request to compare a spec against the implementation, with no
   roadmap header present → §1, Gap analysis.

A filename ending in `_roadmap`, or merely resembling `specs/*-roadmap.md`,
does not make a document a roadmap — only the header does.

**Nothing built** means that no outcome of the system the spec or request
describes works end to end on real data yet. Judge that system, not the whole
repository, and do not count code that only acquires inputs, such as
downloads, as a working outcome.

## 1. Gap analysis — ONCE, at entry

Classify EVERY numbered spec requirement into one of five verdicts using
`references/gap-rubric.md`:

- implemented-as-specified
- implemented-differently
- missing
- in-code-but-not-in-spec
- out-of-repo

Read `specs/deferred_items.md` if it exists — its unticked entries are
pre-existing stage candidates. The /deferred command owns promotion logic;
read it, never duplicate it.

Surface contradictions and ambiguities as ONE batched question set before
writing any roadmap text. When the session cannot ask (a non-interactive or
sub-agent run), put the questions in a clearly marked block at the top of
the artifact and label the artifact provisional; the §4 checkpoint still
gates before stage 1.

**NOTHING BUILT.** When the table shows nothing built (Overview), do not
partition. Add one item to the batched question set: what you found (which
rows are implemented, and why none of them is a working outcome), and an
offer to stage the project through the New-Project Entry (§7), with the
spec's requirements as outcome candidates. The offer names no stage, core or
later: stages come only after your partner ranks the outcomes. Then wait for
the answer: never switch on your own. On a yes, go to §7. On a no, partition
as below. When the session cannot ask, the offer goes in the questions block
and the provisional file partitions as below. The table is the whole test: no
other check decides that a repository is only a scaffold.

**SINGLE-STAGE EXIT.** If the gaps fit one spec→plan cycle, write NO roadmap
file. Say so, hand directly to brainstorming (open design space) or
writing-plans (spec-determined), and record the decision in the spec's
Rollout note. A roadmap for one stage is overhead with a filename.

## 2. Stage partition

One stage = one spec→plan→implementation cycle producing working, testable
software — writing-plans' Scope Check transposed up a level. An
investigation stage is the one exception: its exit artifact is a written
finding rather than software, but it is still a genuine spec→plan cycle,
staged and routed like any other.

Sequence by **dependency and information order**, not by spec section order
and not by the critique's priority tiers. A cheap question whose answer
changes a later stage's parameters goes first, even when it ranks low on
value — this is the case an investigation stage exists for. Say plainly
whether your order follows or diverges from the spec's own ranking, and
why — agreement is itself the most useful signal about the partition, and
saying nothing reads as if no comparison happened at all.

## 3. The roadmap artifact

`<name>` is the spec's own filename stem (drop the path and `.md`) — used
whole, never stripped, even when the stem already ends in `roadmap`.

Before writing, scan `specs/` for any file carrying the roadmap header
(condition 1 above) that names this spec as its source. If one exists,
STOP — do not write — and surface it: the right move is Resume (§5),
whatever its filename. A user calling a headerless document "the roadmap"
is the same case: say the header is missing and confirm before treating
this as fresh entry.

If `specs/<name>-roadmap.md` exists, ask for another name: never overwrite it.
Write `specs/<name>-roadmap.md` in the target repo per
`references/roadmap-format.md`. Hard brevity budget: cite spec §-refs, never
restate requirement text — writing-plans copies constraints verbatim later, and
a roadmap that restates them is a second source of truth that will drift.

## 4. Human checkpoint, then stop

Present the stage partition for approval before stage 1. In a new-project
roadmap, ask for the approval as ONE question. A later quality that a
research-track stage's `Leaves out` sends to the Ranked list is suggested
inside it: its name, one line on why this project will need it, and the
outcome line it would become. The same question asks your partner to approve
the quality and, if they do, to give its place in the track's ranking. Record
the answer per `references/roadmap-format.md` (Ranked list). On approval,
**commit** the roadmap file, with the recorded answer, on the current branch
before the handoff, so the fresh session reads it. Then hand off the first
stage per its ROUTING line, by bare skill name, in a fresh session — then
STOP.

Between stages, the completed stage's execution session recommends resuming
the roadmap, and your human partner decides by launching the resume. Never
volunteer a stage outside a resume.

**Handing off a stage**, after §4's approval or §5's reconcile:

- The next stage is the first unticked one whose `Consumes` are all met.
- End with "Next: /clear (or a fresh session), then <ROUTING skill> on Stage N
  of `specs/<name>-roadmap.md`", and quote the line the receiver carries,
  `Roadmap: specs/<name>-roadmap.md, Stage N`:
  - ROUTING brainstorming: the new stage spec's Rollout note carries the
    `Roadmap:` line.
  - ROUTING writing-plans: the plan header carries it, and the plan is scoped
    to the stage entry's `Spec` refs, or, in a new-project roadmap, to its
    `Outcomes` (with a spec, to the Scope line below). This covers a stage
    with no stage spec.
- In a new-project roadmap with a spec, put one more line under the "Next:"
  line, for the receiver to carry with it: `Scope: <the stage's O-numbers> —
  spec <the refs their Spec cells hold>; leave out <each quality the stage's
  Leaves out names>.` The stage plan, or the stage spec's inputs under
  brainstorming, cover that scope and no more.
- Then stop. Launching that session is your human partner's go/no-go. A
  go-ahead, or a request to keep going, approves that fresh session and
  nothing more: never plan, spec or brainstorm the stage in a resume session.
  Repeat the "Next:" line and stop.

## 5. Resume (reconcile)

On re-entry, for each stage: the stage stamp under its roadmap entry
("Stage N: COMPLETE (date) — implemented by plan <id> (path)") is
authoritative. A fuzzy match against `specs/plans/completed/` is FALLBACK
only — never let it overrule a stamp.

For each stage stamped COMPLETE whose plan's Handoff no roadmap entry yet cites
(an amendment cites `plan <id>, Handoff`), read the stamp and that Handoff. A
Handoff that reads `None` is never cited, so a resume reads it again and
changes nothing. A stage in a committed, non-provisional file with no
`suggested, not approved` mark is settled, and so is an uncited bullet that
names an input missing when such a stage, unticked and not the one its plan
implemented, `Produces` that input: cite `plan <id>, Handoff` on that entry in
your commit, say so in one line, and ask nothing about it. Re-validate every
unticked stage against what actually shipped:

- **Amend.** When a Handoff bullet changes a later stage's `Spec` (or
  `Outcomes`), `Consumes`, `Produces`, `Exit` or `Leaves out`, amend that
  entry: cite `plan <id>, Handoff`, mark each settled point
  `(Resolved at resume, YYYY-MM-DD)`, and never restate.
  Amend only from Handoff bullets: a section reading `None`, or a plan with
  none, changes no later entry; a shipped difference no bullet names goes to
  the Ask.
- **Ask.** A stage added, split, dropped or reordered is not an amendment. Put
  every such change to your human partner as ONE question, not a numbered
  list of questions (numbered points inside one approve-or-amend request are
  one question): state the changes with your proposed default and ask for a
  single approve-or-amend. When a Handoff or stamp shows a stage's `Consumes`
  input missing or not built, even beside a ready stage, or when unticked
  stages remain and none has all its `Consumes` met, the same question names
  each unmet `Consumes` and the stages it blocks, with your proposed default: a
  stage added to produce it, or the `Consumes` amended. Hand off nothing before
  the answer. Name no stage's routing in it; route only after the answer. A
  `Consumes` is unmet when a Handoff or stamp shows its input missing or not
  built, or when the stage that is to produce it is unticked. Otherwise it
  counts as met, and the receiving session checks it. Each item marked
  `suggested, not approved` (a provisional file,
  `references/roadmap-format.md`, Ranked list) joins the same question, to
  approve with a rank or to decline. When nothing else is open, these items
  open the Ask by themselves. A file still labelled provisional also puts its
  partition, and each open question of its questions block (§1), into the same
  question, with or without such items. An answer settles a partition its
  question asked your partner to approve, even one silent on it, unless it
  explicitly declines it: then the label stays, nothing is handed off, and one
  new question proposes a revised partition. When that question did not ask for
  it, keep the label, hand off nothing, and put the partition to your partner
  once. The label and the block go in one commit, once the partition is settled
  and every block question answered. A stage already ticked stays as built.
- **Commit** the amendments, and whatever your partner approved or declined at
  the Ask, on the current branch before the handoff, so the fresh session reads
  them. A change approved at the Ask for a Handoff bullet cites
  `plan <id>, Handoff`, as an amendment does. Context for a later stage that
  cannot be committed goes to prepare-handoff.

**A research track waiting on its Ranked list** (a new-project roadmap). When
every committed stage of a research track is ticked and its Ranked list is
not empty, do not go to §6 for that track. Read the findings file that the
`Produces` of the track's most recently ticked stage names, and report what
that stage found and its measured cost. Then, inside the ONE question of the
Ask, put a re-ranking of the list and your proposed next stage (one item to
promote), or stopping the track. A promoted item becomes a stage entry only
after the answer. An item marked `suggested, not approved` is not yet an
outcome, and a list that holds only such items is still waiting. Before the
answer such an item is never promoted or counted, and the re-ranking leaves it
out. Any rank you propose for it goes only beside the ask to approve or
decline it. The question asks your partner to approve and rank each one, or
decline it, and only then proposes the next stage, so one answer settles both.
When your partner stops the track, only that track's remaining items park,
one deferred item each, under the Parking rule below. The roadmap stays live:
it moves only through §6, or when your partner parks the whole roadmap.

Then, once no item marked `suggested, not approved` is open and no provisional
label is left, hand off the next stage (§4). With every stage ticked and no
Ranked list waiting, go to §6.

**Parking is a first-class exit.** When your partner parks the roadmap, its
remaining unticked stages and the items of every Ranked list append to
`specs/deferred_items.md`, one item per stage or list item, under a dated
`## <name>-roadmap — <YYYY-MM-DD>` section (its heading uses the roadmap file's
stem). When your partner stops a research track, only the items of that track's
Ranked list append, one item per list item, under a dated
`## <name>-roadmap — <YYYY-MM-DD>` section, and the roadmap stays live. An item
still marked `suggested, not approved` parks too, and its item says that your
partner never approved it. Each item follows the Deferred-item schema in the
writing-plans skill's deferred-backlog reference (self-contained, with `Size:`
and a `Done when:` naming the stage's Produces or the item's outcome), so the
item ages and reaches the aged-tail gate. A parked roadmap moves to
`specs/completed/` marked `PARKED (date) — N of M stages complete`. The
methodology and critique files retire alongside the synthesized spec — they are
its inputs.

## 6. Roadmap-completion review

Retirement is gated behind a conformance audit of the ACCUMULATED system:
re-run the gap rubric over every numbered requirement, with evidence per
verdict (implementing stage/plan, Deviation notes, deferred_items entries).
In a new-project roadmap, run it over the Outcomes list in place of spec
requirements. When its `Source` is a spec, also run the rubric over each
numbered spec requirement that no outcome's `Spec` cell cites. It is met only
on the rubric's own evidence, a path:line or a test name, and the verdict names
the stage plan that built it. A stage stamp names no requirement, so a stamp
alone is not evidence. With no evidence, the requirement is unmet. Ranked-list
items your partner never promoted have parked (§5).

Unmet requirements exit exactly two ways: a new stage (roadmap stays live),
or conscious deferral with a written why.

This is NOT a whole-roadmap code-diff review — stages merged separately and
code quality was reviewed per stage.

Optional independent check: re-run describe-critique-methodology's Describe
mode on the refactored system and diff the fresh description against the
spec. That is a re-derivation, not a self-assessment, and it is the natural
input to the next critique round.

When improvement directions are diffuse, route to creative-thinking.

## 7. New-Project Entry

For a project with nothing built (Overview). Read
`references/new-project-entry.md` before your first message: it holds the
inputs, the checks you may run, and each rule below in full.

1. **Outcomes.** Write the outcomes as a numbered list (O1, O2, …), one line
   each, in plain words: what your partner gets, not how it is built. They
   come from your partner's words, or from a spec's requirements as
   candidates. Background files give facts, options and costs, and never add
   an outcome on their own.
2. **Tracks.** Group the outcomes into tracks. Outcomes that answer unrelated
   questions, or serve different uses, go in separate tracks, and you say why
   you split them. Two questions are unrelated when either answer stands
   without the other, even when both explain the same result. Catching a
   bundled request is your job, not your partner's. Each track is a known
   progression (your partner can name its stages from first to last) or
   research (the method or the answer is open).
3. **Cost.** Each outcome whose cost is material gets a rough estimate and its
   basis. When only running the work can tell, say so.
4. **One message.** Before any roadmap text, check the project against the
   later qualities (`references/new-project-entry.md`, Later qualities). Then
   send one message: the outcome list, unranked, with the cost notes, the
   tracks and their kinds, and, with no spec, a proposed roadmap name. When
   the check finds a quality the project will need, one line follows the
   outcome list, in exactly this form, names only:
   `Qualities to place when the roadmap is written: <names>.` The message
   names no stage, core or later: stages come only after your partner ranks.
   It makes one request: rank the outcomes within each track and the tracks
   among themselves, and confirm the tracks.
   Do not rank for your partner unless they ask.
5. **Stages.** Each track's first stage is its core stage: it works on real
   data at the smallest standard that gives a usable result, and its Exit
   names the measured cost of the real run. A known-progression track commits
   every stage, first to last, its later hardening stages included. A research
   track commits its core stage only, and its other outcomes wait in its
   Ranked list until the core has run on real data. Now check the project
   against the later qualities, and place every one it will need. In a known
   progression it goes to a named later stage. In a research track it is
   suggested at the approval (§4), and it joins the Ranked list only once your
   partner approves and ranks it. None goes into a core stage's Exit.
6. **Write, then §4.** Write the roadmap per `references/roadmap-format.md`
   (New-project roadmaps), then present the partition for approval (§4).

## Quick reference

| You have | Do |
|---|---|
| A spec carrying the Synthesize-mode header (`REQUIRED NEXT SKILL`) | Gap analysis → partition → roadmap, or single-stage exit |
| Your partner's outcomes or stages for a project with nothing built | §7: outcomes, tracks, cost notes, one message, then stages |
| A gap table that shows nothing built | Offer §7 in the batched questions, then wait for the answer |
| A document carrying the roadmap header (`REQUIRED SKILL … resume via its reconcile step`) | Reconcile via stamps and Handoff sections, amend and commit, then hand off the next stage |

## Common mistakes

- **Planning the spec wholesale** — one plan for everything is the failure
  this skill exists to prevent. Partition first.
- **Designing a stage** — writing its tasks, its tests, or its approach.
  Route to writing-plans; stop there.
- **Sequencing by the spec's own priority ranking** — value order is the
  right way to rank recommendations and the wrong way to sequence work.
  Dependencies and cheap information-gathering come first.
- **Switching to §7 on your own** — when the table shows nothing built,
  offer it and wait for a yes.
- **Ranking outcomes for your partner** — show the list unranked; the ranking
  is their judgment of value.
- **A final-standard quality in a core stage's Exit** — manifests,
  traceability and the like go to a named later stage, or to a Ranked-list
  item once your partner approves it, recorded in `Leaves out`.
