# Synthesize mode — triage and spec format

## Contents
- Critique triage table
- Spec format
- Locators
- Routing header
- Self-review, gate, handoff

## Critique triage table

**First: was the critique adjudicated at all?** The prompt asks Chat for the
positions reached after interactive push-back. A critique taken as a first
pass — no push-back — carries none: no point marked rejected, no record of
positions reached. Detect that and say so above the table — the signal is the
absent push-back, not an absent routing header or missing C-numbers, which
only mean the critique predates this skill. The adjudication then happens
here: make the calls yourself with a rationale each, rather than forwarding
the critique to the user as questions. There are no Chat-side rejections to
inherit, so never read their absence as agreement; reserve
needs-user-adjudication for what genuinely turns on the user's priorities.

Before any spec text, present ONE batched table covering every critique
point:

| # | Critique point (one line) | Verdict | Rationale (one line) |
|---|---|---|---|

**A critique point is one distinct claim**, wherever the critique makes it.
Its asks are some of the points; its findings, the evidence it cites and the
gaps it names in passing are points too. Build the rows this way:

1. **One claim, one row, stated in words.** The one-line point says what the
   critique claims or asks, so a reader can judge the row without opening
   the critique. A claim that asks for nothing (a finding about how others
   do it, a figure offered as evidence) gets its own row too; its verdict is
   usually accept, as context.
2. **Split compound points.** When one sentence, bullet or numbered item
   carries two claims, give each claim its own row. When two places in the
   critique make the same claim, one row carries both locators.
3. **Check coverage against the critique's own enumeration** before you
   send the table. Walk the critique once more, top to bottom: every
   numbered or lettered item and every section maps to at least one row,
   and every claim inside a multi-claim paragraph has its own row. Add the
   rows that are missing.

*Example, from a different domain.* A critique of a churn model says, in one
paragraph: "The holdout overlaps the March price change, which inflates the
reported lift, and the tenure buckets are too coarse. A vendor benchmark puts
lift at 3–5% for this segment." That paragraph gives three rows:

| # | Critique point (one line) | Verdict | Rationale (one line) |
|---|---|---|---|
| 7 | The holdout overlaps the March price change, which inflates the reported lift (§3) | accept | … |
| 8 | The tenure buckets are too coarse (§3) | accept | … |
| 9 | A vendor benchmark puts lift at 3–5% for this segment (§3) | accept, as context | … |

One row, "§3: fix the holdout and tenure buckets", would state the first
claim, blur the second and lose the third.

Verdicts: **accept** / **reject** / **needs-user-adjudication**. Ask every
needs-user-adjudication question in the same message as the table — one
batched set, never a drip. Rejected-by-Chat points (recorded as rejected in
the critique) default to reject here; overturn only with a rationale.

## Spec format

The synthesized spec uses the house skeleton: summary paragraph, Motivation,
Core principle (when one exists), numbered Requirements with
(chosen)/(rejected) alternatives inline, Verification (observable outcomes),
Out of scope, Rollout note. Do not reinvent the skeleton. When the agent-skills
repo is at hand, read two retired exemplars in its `specs/completed/`
directory before writing your first synthesized spec:
`delegation-frontmatter-rollout.md` and `skill-model-pin-removal.md`. In any
other repo those files do not exist, so the skeleton listed above is the
format.

A third inline marker, **(open)**, carries a decision that turns on a matter
of fact about a system outside this repo — settled by checking, not by
argument (*is the downstream likelihood Gaussian or Student-t?*). Write it
self-describing, naming its own discharge mechanism:
`(open — resolved by verification, not argument)`. Every (open) item MUST be
discharged by a named Verification bullet, and one that blocks others opens
the Rollout note. In triage such a point is an **accept** whose requirement
carries the marker — not a needs-user-adjudication, which assumes the user
can settle it.

When the spec being synthesized is a STAGE of an existing roadmap, its
Rollout note carries the stamp line verbatim:

> Roadmap: specs/<name>-roadmap.md, Stage N — on plan completion, tick the
> stage and re-validate later stages against what shipped.

writing-plans copies the Rollout note verbatim into the stage plan's header,
which is where the completing session sees it during markup. That copy is
the whole carrier — there is no hook and no protocol edit behind it.

## Locators

After the routing header and the summary paragraph, place a **Design
provenance** paragraph naming both source files and declaring the locator
scheme in use. Default scheme:
`(methodology §N)` and `(critique C7)` — the critique prompt makes Chat
number its points C1..Cn, so a critique produced through this skill has
them. A foreign or pre-skill critique may not; declare whatever scheme its
structure affords (e.g. **M §n** for the description, **R §n** for the
review) and hold to it.

Every requirement cites its origin inline, plus the triage verdict where it
was not a plain accept. A requirement with no locator is a new idea — route
it to brainstorming instead of smuggling it into the synthesis.

## Routing header

The spec's first line after the title, verbatim:

> For agentic workers: REQUIRED NEXT SKILL: derive-roadmap — do not plan
> this spec directly and do not split it into per-subsystem plans.

## Self-review, gate, handoff

Run the four checks (placeholders, internal consistency, scope, ambiguity);
fix inline. Then the scripted user gate, then hand off to derive-roadmap by
bare name in a fresh session — and stop.
