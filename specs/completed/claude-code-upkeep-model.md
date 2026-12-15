# Claude Code upkeep: a pinned reference release

**Status: COMPLETE (2026-12-15)** — implemented by plan 128 (specs/plans/completed/128-claude-code-upkeep-model.md). Earlier: APPROVED (2026-12-14) by the owner at spec review, as written. Next skill was: writing-plans, in a fresh
session.
**Changes:** `build/cc_guide/` (manifest, check, notice, packets, settle, probes), `.claude/skills/cc-guide/`,
`.claude/agents/cc-guide-verifier.md`, `.github/workflows/cc-guide-drift.yml`, the guide's section labels,
`README.md` (upkeep rows) and `CLAUDE.md` (Commands).
**Brief:** `.handoff/2026-12-11-upkeep-model.md` (read at `afdb2b2`).
**Design record reopened:** `specs/completed/claude-code-drift-automation-spec.md`, Decisions 7, 8 and 11 (see
Decisions changed).

## Intent

Keeping this repo current with Claude Code costs too much. Claude Code ships a release almost every day, and the
drift detector turns each batch of releases into work: triage, verify, a files pass, probes and owner rulings. The
owner's words (2026-12-11): "Upkeep costs are real. Since new Claude versions are released nearly every day, keeping
these skills from going stale is costly. It might be better to pin to a specific version and only update to the
latest when, cumulatively, a change that advances Claude Code arrives."

The cost is in running the detector, not in building it. One batch on 2026-12-10 (releases 2.1.333 to 2.1.345) took
six commits (`4c9f2fd`, `d8025b2`, `c90952c`, `62a1a16`, `10a8629`, `577f126`) and left 39 files held for rulings.
Verifier format slips held most sections of a re-verify, so part of that work produced nothing.

This design makes the heavy work happen at a **move**: a deliberate step of the **reference release**, at most once a
month unless the owner moves it sooner. Between moves only cheap reporting runs, plus the probes that guard safety.

Terms used below:

- **Reference release.** The Claude Code release that the guide and the citation stamps describe. Today it is the
  release in the guide's stamp line ("through 2.1.345"), held in `build/cc_guide/baseline.json`. It is not an
  installed binary.
- **Move.** One batch that brings the guide and the citing files from the reference release to a newer one, and then
  sets the reference release to it.
- **Cap.** The longest time between moves: 30 days.
- **Guard probes.** `guard-liveness` and `worktree-isolation`, the two probes that check safety behavior.
- **Tier.** Whether drift in a guide section triggers work: *tracked* sections do, *reference-only* sections do not.

## Owner rulings (2026-12-14, in conversation)

1. **What is pinned:** the reference release, not a binary. (Proposed by the sender. The PATH `claude` and the
   Desktop app's bundle both auto-updated to 2.1.345, so a binary pin cannot hold. The owner did not object.)
2. **What moves it:** option 3 of three, with an advisory change the owner approved. The owner moves it, or the cap
   does. Weekly triage gains an `ADVANCES` verdict that tells the owner about release items worth an early move. The
   verdict never moves the pin.
3. **Probes:** two tracks. Guard probes run whenever an installed binary changes version. The other probes run at
   each move.
4. **Codex and agy:** the owner uses Codex and does not use agy. The agy guide freezes. The Codex guide rides with the
   move.
5. **Guide scope:** tier the verification and keep the guide whole (approved).
6. **Upstream superpowers:** assess a new upstream release only when a planning-skill problem comes up, or when
   upstream ships a minor or major release (approved).
7. **Approach:** A, extend the detector in place (see Approaches).
8. **Held items at a move:** the move sets the reference release fully, and the stamp line names what is held below
   it (section 4).

The owner flagged "Notice and CI" in the playback, then approved section 6 with the spec.

## Goals

- G1. Heavy work (verify, files pass, audit, the non-guard probes, the Codex refresh) runs only inside a move.
- G2. The time between moves is bounded by the 30-day cap. The owner can move earlier at any time.
- G3. Between moves the owner learns of release items that a skill, agent or hook here could use, one line each,
  without reading the release notes.
- G4. A change in safety behavior on a binary the owner runs is caught when that binary appears, not at the next move.
- G5. Drift in a section that nothing depends on no longer triggers work.
- G6. A move leaves one diff for the owner to review.

## Non-goals

- Pinning or holding back an installed binary. Changing the owner's own Claude Code settings, such as the release
  channel, is an owner step that no session makes.
- Changing what any probe tests, or what any conformance check requires. Only when they run is in scope.
- Resolving today's due items: the `worktree-isolation` DIVERGES at 2.1.345 ("git_subshell was not refused"), the
  131 changed docs blocks, the 39 held files, and the deferred omissions item (`specs/deferred_items.md`, "cc-guide
  verify omissions"). The first goes to `/cc-guide probes` now. The rest wait for the first move under this design.
- The `compaction-cut` finding that compaction now keeps a 32,000-character body. Whether the 19,700-character window
  can grow is its own question.
- A rerunnable eval suite that could qualify a move (its own brief, `.handoff/2026-12-11-eval-harness.md`).
- Package pins (`build/versions.toml`), the snippet gates, the citation pipeline and the skill scan.

## Anti-goals

- A pin that hides a safety regression. Behavior that guards safety must be checked against the binary that runs,
  whatever the pin says.
- A verdict that moves the pin on its own. A noisy or missed `ADVANCES` must cost at most a wait until the cap.
- "Manual runs only." The design record names it as how 58 releases passed unnoticed (Decision 8). Something other
  than memory must make a move due.

## Constraints

- `manifest.toml` is owner configuration that no tool writes. `baseline.json` is tool state (Decision 4). The
  reference release and the date of the last move are tool state.
- Stamps key on published releases, never on installed binaries (Decision 6). This design keeps that.
- Probes name their binary (Decision 15). A guard probe that comes due on a new binary still runs only with
  `--claude <path>`, by the owner's hand or in `/cc-guide probes`. Nothing runs a probe from a hook.
- `/cc-guide` commits nothing, and leaves its changes in a worktree for the owner (Decisions 12 and 13).
- Limits inside `/cc-guide` stay: ask above 6 verifiers, and triage in ranges of 20 releases. A 30-day gap holds
  about 20 to 30 releases, so a move's triage can take two ranges.
- The detector is 63 files and about 26,670 lines with its own suite (`build/suites.toml`, suite `cc_guide`). The
  drift lint is a commit lint.
- `README.md` (the upkeep rows, about lines 227 to 280) and `CLAUDE.md` (Commands) must say what each mechanism now
  does and when it runs.

## Approaches

Three were considered. The owner picked **A**.

- **A. Extend the detector in place (picked).** Add a move, re-point the cadence, add the verdict and the tiers. About
  a third of `build/cc_guide/` changes, and the existing tests carry over. Trade-off: some weekly-cadence machinery
  stays, re-pointed rather than removed.
- **B. Rebuild the scheduler around the move.** Retire every per-mode cadence, so that `check` asks only "is a move
  due" and "did a guard binary change". A cleaner model, but a larger rewrite of a tool whose 355 build commits
  already paid for its regressions. Rejected for that risk.
- **C. Change the process only.** Edit the cadence numbers and the docs. Nearly free, but it drops the `ADVANCES`
  verdict, the guard probes on a new binary, and any enforced cap. Rejected: it is "manual runs only".

## Design

### 1. The reference release and the cap

- The reference release is the release through which the guide was last moved. `baseline.json` already records the
  release the guide is checked through. That record becomes the reference release, and the date of the last move is
  added beside it.
- `[cadence]` in `manifest.toml` gains `move_days = 30` (the cap). `audit_days` and `probe_days` leave (sections 4
  and 5). `changelog_days = 7` stays.
- `check` reports a move due when the cap has passed since the last move and the changelog head is newer than the
  reference release. It also reports how many releases the head is ahead, and the date the cap falls due.
- **Three records, three meanings** (sender's call, from the builder check). Today each section's `checked` is both
  the triage cursor (`untriaged()`, `due_changelog()` in `check.py`) and the source of the stamp line
  (`render_stamp()` in `guide.py`, the lowest `checked`). This design separates them:
  - the **reference release**, one value, is what the guide's stamp line states, with the date of the last move;
  - a **triage cursor**, one value, is the newest release triage has read. Triage advances it weekly;
  - each section's `checked` keeps its meaning, "verified through", and moves only when the section is verified.
  The stamp line and its lint key on the reference release, not on the lowest `checked`. Reference-only sections
  carry their own "last verified" date in their label (section 3), so their older `checked` does not pull the stamp
  line down.

### 2. Weekly triage between moves, and the `ADVANCES` verdict

- Triage still reads every bullet of the untriaged releases, weekly. Between moves it no longer leads to a verify.
- Triage stays a due item in `check` and in the notice when `changelog_days` has passed since the triage cursor last
  moved (sender's call, from the builder check). Otherwise the weekly `ADVANCES` lines would depend on the owner's
  memory. CI does not fail on it.
- A `TOUCHES` or `UNSURE` row records its sections as **pending for the move** and lets triage advance. Today such a
  section blocks the advance until a verify runs, so the next triage shows the same releases again. Under this design
  the pending sections carry to the move, and the triage window moves on.
- The verifier gains a fourth verdict, `ADVANCES`: a release item that a skill, agent or hook in this repo could use.
  It is independent of whether the item changes what the guide says, so one item can be both `TOUCHES` and
  `ADVANCES`. Each `ADVANCES` row gives one line: the release, the item, and the artifact that could use it.
- `ADVANCES` lines collect until the next move and go to the owner in the notice and at the move. They never edit a
  file and never move the pin.
- The verdict's recall gets a small test before it ships: a replay of past releases that are known to have led to an
  artifact change in this repo. The builder picks the releases from the record, for example the agent tool-list drift
  and the hook-semantics corrections named in the design record's facts table. A miss in this test is reported, not
  hidden.

### 3. Tiers for guide sections

- A section is **tracked** when any of these names it: a `# cc-guide:` citation in a file outside `specs/` and
  `build/cc_guide/` (test fixtures excluded), a `[[check]]` in `build/cc_guide/conformance.toml`, or a `[[probe]]`
  in `build/cc_guide/manifest.toml`. Any other section is **reference-only**.
- The tool computes the tier. Nobody keeps a list by hand. A section becomes tracked as soon as a file cites it or a
  check or probe names it.
- At `afdb2b2` the reference-only sections are `hooks.overview`, `hooks.handlers`, `rules.overview`,
  `reading.overview`, `lean.overview`, `lean.measure`, `lean.caching`, `lean.mcp` and `lean.expensive-ops`. Nine of
  39. (The builder confirms this list with the tool's own rule. It is a check of the rule, not an input to it.)
- Drift in a reference-only section does not make it due and does not join a move's verify. It is re-verified only
  when the audit reaches its group.
- Each reference-only section carries a visible label in the guide: reference only, the date it was last verified,
  and that the docs win where they differ. A lint keeps the labels in step with the computed tiers.

### 4. The move

A new `/cc-guide move` mode runs one move, in a worktree, and leaves one diff. Its steps, in order:

1. Triage the releases not yet triaged, up to the target release (the changelog head unless the owner names one), in
   ranges of 20.
2. Verify the tracked sections that are pending for the move or that changed docs blocks flag. The ask-above-6 rule
   applies.
3. Run the files pass on the files whose stamps are stale.
4. Audit one group: the next group in rotation. This replaces the 30-day audit timer (Decision 11 changed), so with
   the cap the audit still runs about once a month.
5. Run the non-guard probes on the binary the owner names.
6. Refresh the Codex guide if the installed Codex CLI has passed a minor version since the guide's stamp line. This
   is a prose step in the move mode, done by hand as past Codex refreshes were (#186), with its edits in the same
   worktree. It gets no packets, verifier or settle machinery (sender's call: the Codex guide has no detector, and
   one would be a project of its own).
7. List every `ADVANCES` line collected since the last move, for the owner's decision.
8. Set the reference release to the target, and record the date of the move.

**A move that holds items still moves fully** (owner ruling 8, 2026-12-14). Step 8 sets the reference release to the
target even when steps 1 to 6 held sections or files. Held sections keep their older `checked`, and held files keep
their older stamps. They stay in the backlog, and the owner rules on them in the diff review. The stamp line names
them, for example "through 2.1.360; 3 sections held below it". The cap therefore clears at every move. A partial move
(stopping below the oldest held release, as triage's advance does today) and a refused move were rejected: one
stubborn held item could keep the cap from ever clearing.

The builder decides whether step 8 waits for the owner's word or runs at the end of the mode. Either way the diff
shows the new reference release.

### 5. Guard probes on a new binary

- `check` runs `cli.py binaries` (no token cost). It takes the newest version in each location that `binaries`
  lists: the PATH `claude`, and the newest Desktop app bundle. Older bundles still on disk are ignored, since no
  session runs them (sender's call, from the builder check: 2.1.335 is still installed beside 2.1.345). For each
  binary taken, the guard probes are due when `PROBES.md` has no row for that version with outcome PASS. A DIVERGES
  or ERROR row keeps them due until a later PASS, as today.
- The notice names the binary path and the two probes. The owner runs them with `/cc-guide probes`, which already
  takes `--only <ids>`.
- A guard probe that DIVERGES is handled as today: its sections and files go to `verify` and `files`. Because it is a
  safety behavior, it does not wait for the move. This is the one exception to "no verify or files work between
  moves" (sender's call, from the builder check). Those sections' `checked` and those files' stamps may then run
  ahead of the reference release. The reference release does not move, and the next move treats them as current.
- The other seven probes leave the weekly cadence and run only at a move (step 5).

### 6. The notice and CI (sender's proposal, approved with the spec)

- The session-start notice says: how many releases the changelog head is ahead of the reference release, the date the
  cap falls due, how many `ADVANCES` lines wait, and any guard probes due with their binary. It no longer counts
  changed docs blocks or stale files as due between moves, since the move takes them.
- The weekly CI job (`cc-guide-drift.yml`) fails only on a passed cap, a committed guard-probe DIVERGES or ERROR row
  with no later PASS, or an error in the check. Routine drift does not fail it.

### 7. The Codex and agy guides

- **agy:** freeze `specs/guides/antigravity-customization-guide.md` at its stamp, 1.5.7. The README row says it is
  frozen and not maintained. The generated Gemini adapters stay in `runtimes/`, and the README says that nobody
  verifies them against current `agy`. `check` stops reporting the agy stamp.
- **Codex:** keep `specs/guides/codex-customization-guide.md`. Between moves the stamp check only reports. At a move,
  step 6 refreshes it when the installed CLI's minor version is ahead of the stamp (0.167 against 0.172 today).

### 8. Upstream superpowers

The README row (about line 240) changes from assessing each upstream release to assessing on two triggers: a
planning-skill problem in real work, or an upstream minor or major release. Nothing in `build/` changes for this.

## Decisions changed in the design record

The design record is retired, so this spec records the changes. Each is the owner's ruling above.

| Decision | Was | Now |
|---|---|---|
| 7, weekly triage | A weekly triage pass whose `TOUCHES` sections are verified, or held back from advancing | Weekly triage stays. Its `TOUCHES` and `UNSURE` sections become pending for the move, and it gains `ADVANCES` |
| 8, the trigger | The notice counts every due item | The notice reports the distance to the reference release, the cap, `ADVANCES` and guard probes. CI fails only on cap, guard or error |
| 11, the monthly audit | One group every 30 days | One group at each move. With the cap, still about monthly |

Decisions 1 (per-file stamps), 6 (stamps key on releases), 12 and 13 (nothing committed), and 15 (probes name their
binary) stay as they are. Stamps are read only at a move.

## Open for the owner

- **Notice and CI.** Resolved. The owner flagged this part in the playback without saying what to change, then
  approved the spec as written (2026-12-14), so section 6 stands.

## Left to the builder

- Field names and the shape of the new state in `baseline.json` (reference release, date of last move, pending
  sections, `ADVANCES` lines).
- The `ADVANCES` row grammar in `report_grammar.py` and the verifier contract, kept parseable by `settle`. Prefer a
  grammar that avoids the known slips: `\|` inside quotes, and `C | omission` rows (memory of 2026-12-10).
- The replay set for the `ADVANCES` recall test, and its bar.
- Whether the move's step 8 waits for the owner's word.
- How the guide renders the reference-only label, and the lint that checks it.
- Migration of today's state: the reference release starts at 2.1.345, and the date of the last move starts at
  2026-12-10 (the last batch).
- The order of work. One sensible order: tiers and the cap first (they shrink the next move), then the move mode,
  then guard probes on a new binary, then `ADVANCES`, then the notice, CI and docs.

## Done when

- `check` reports a move due only after the cap, reports guard probes due for a binary with no guard PASS, and
  reports no verify, files or audit work as due between moves, except the follow-up of a guard DIVERGES.
- The guide's stamp line states the reference release, and triage advances its own cursor.
- `/cc-guide move` runs steps 1 to 8 in a worktree and leaves one diff that sets the new reference release.
- Triage between moves advances past `TOUCHES` releases and records their sections as pending for the move.
- The verifier emits `ADVANCES` rows that `settle` parses, and the recall replay has run with its result recorded.
- Reference-only sections are labeled in the guide, their drift is not due, and the lint keeps the labels in step.
- The agy guide is frozen, the Codex refresh is part of the move, and the README and CLAUDE.md say so.
- The `cc_guide` suite, `check_conformance.py`, the drift lint and the commit lints pass.
