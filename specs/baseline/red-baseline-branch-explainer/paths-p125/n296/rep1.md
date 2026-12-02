# claude/cc-guide-023fed: a verify pass of the guide's models group against 2.1.334 (no plan)

## Synopsis

**The plan:** The branch has no plan. Its one commit, a4a54517, runs the cc-guide verify mode on the `models` group. The docs had moved to Claude Code 2.1.334, and the guide's model text had drifted from them. The work set out to apply the corrections that settle listed and to bring the group's baseline up to 2.1.334.

**The build:** Two files change. First, four paragraphs in `specs/guides/claude-code-customization-guide.md` take the corrections: Fable consent, the alias-table caveats, fast mode on Opus 4.8, and the retirement of Sonnet 4.5. Second, `build/cc_guide/baseline.json` records the result. The two edited sections get a new `changed` and `text_hash`. The `models` group's watched docs blocks get new hashes, and 11 of its 13 pages move to snapshot 2.1.334. The `llms` list loses `slack`.

**The project:** The model-routing advice now matches the docs at 2.1.334. The next `check` compares the `models` group against 2.1.334 blocks, so these changes do not come back as drift. The commit message says it restamps the guide. At HEAD the stamp region and the sections' `checked` values are still at 2.1.332.

## Background

The guide is `specs/guides/claude-code-customization-guide.md`. Its drift tooling lives in `build/cc_guide/`. `build/cc_guide/manifest.toml:88` defines the `models` group. It has four sections (`subagents.models`, `lean.caching`, `lean.model-routing`, `reading.overview`) and watches 13 docs pages. Seven pages are watched in full and six by terms.

`build/cc_guide/baseline.json` is the state. For each section it keeps `checked`, `changed`, `audited` and a `text_hash`. For each group it keeps a hash per docs block (`blocks`) and the release of each page's snapshot (`snapshot`). It also keeps the `llms` page list. `build/cc_guide/baseline.py` is the only writer of this file and of the guide's stamp region.

The verify mode in `.claude/skills/cc-guide/SKILL.md` builds packets and dispatches the `cc-guide-verifier` agent. It then runs `cli.py settle` on the reports. Only corrections that settle lists go into the guide. Then come `accept --substantive`, rebaseline, advance, stamp, lint and `check_conformance.py`. Nothing is committed by the skill. The owner commits the working tree.

Before the branch, the guide still had text from 2.1.332. It said the model-configuration alias table "still shows" Sonnet 4.5 and Opus 4.6 on some providers. It said fast mode on Opus 4.8 "is removed on 2026-11-30" and that Sonnet 4.5 "retires on 2026-11-30". It said an interactive session "asks once" for Fable consent. The 2.1.334 docs no longer matched this text.

## The change

### 1. Guide corrections

`git diff --numstat` gives 4 lines added and 4 removed in the guide. Each line is a whole paragraph or bullet. The commit message counts 7 corrections and names four topics. The edits are:

- **Fable consent** (line 224, section `subagents.models`). "Asks once for consent" becomes "can ask for consent first". The choice is saved for later sessions only when the user is signed in with /login at the terminal or in VS Code. A Remote Control answer lasts for that session only.
- **Alias caveats, "Plan on Opus" bullet** (line 460, section `lean.model-routing`). The "by the changelog" qualifier is gone. The parenthesis that said the model-configuration table still shows 4.5 and Opus 4.6 is gone too. Only "on Foundry `opus` is Opus 5.5 since 2.1.332" stays.
- **Fast mode bullet** (line 465). Opus 4.8 leaves the list of models that support fast mode. The text now says fast mode on Opus 4.8 "was removed on 2026-11-30".
- **"Pinning and defaults" paragraph** (line 467). Two "by the changelog" qualifiers and the table caveat are gone. "Retires on 2026-11-30" becomes "retired on 2026-11-30". A new parenthesis says Sonnet 4.5 stays listed as a deprecated model on Amazon Bedrock's bedrock-runtime.

The `⚠` markers stay where they were. No other guide section changes. The four lines are in two sections, so these two sections are the only ones whose baseline entries change. Everything in part 2 depends on this text.

### 2. Section bookkeeping in baseline.json

Two section entries change: `subagents.models` (near line 172) and `lean.model-routing` (near line 413). Each gets a new `text_hash` for its edited text. Each gets `changed: "2.1.334"`. Before, `subagents.models` read `2.1.325` and `lean.model-routing` read `2.1.332.1`. The four-part form came from the R2.4 rule in `next_changed` (`build/cc_guide/baseline.py:25`). That rule adds a fourth component when the newest release does not exceed a citer's review stamp. Here 2.1.334 is newer, so the plain release applies. This is the `accept --substantive` step of verify.

The `checked` field of both sections stays at 2.1.332, dated 2026-11-25. `audited` stays at 2.1.296.

### 3. Group rebaseline

The `models` group's `blocks` map takes the 2.1.334 docs. A count over the old and new maps gives 22 added block keys, 8 removed and 42 changed values. `model-config` moves the most: 15 added, 2 removed, 13 changed. This matches the alias-table and Fable-consent corrections. `fast-mode` has 1 added, 1 removed and 6 changed. `model-deprecations` has 4 changed. `pricing` has 4 added, 4 removed and 4 changed. The other pages change less.

The `snapshot` map moves 11 of 13 pages to 2.1.334. `platform:models/haiku-4-5/overview` stays at 2.1.323 and `commands` stays at 2.1.332. Both are terms pages. The rebaseline also refreshed the top-level `llms` list. It drops `slack`, so the list goes from 221 pages to 220. No other group's blocks change.

### 4. The stamp

The commit message says "restamp the guide". The stamp region at `specs/guides/claude-code-customization-guide.md:5-7` is unchanged. It still reads "through 2.1.332 on 2026-11-25". No section's `checked` moved, so the advance step left no trace in the diff. Either the stamp and advance steps did not run, or they ran and produced no change. The diff alone cannot tell which.

## What it adds to the project

The guide's model-routing advice now matches 2.1.334. Readers no longer see warnings about an alias table that has since been fixed. They also no longer see an Opus 4.8 fast-mode option or a Sonnet 4.5 retirement in the future tense. The Fable consent rule is now narrower and correct for Remote Control sessions.

For the drift tooling, the next `cli.py check` compares the `models` group against 2.1.334 blocks. The model-config, fast-mode and deprecation changes do not come back as drift. The removal of `slack` from `llms` stops that page from being reported as new or missing.

No code, test or manifest changes. No other part of the project depends on the branch beyond the guide and its baseline. The branch adds no `specs/history.md` entry and no deferred items.

Two loose ends remain for the owner. First, the guide stamp and the `checked` fields still say 2.1.332. An `advance` and `stamp` run would move them if the owner wants the stamp to reflect this pass. Second, the commit counts 7 corrections, but the diff does not split them one by one. Read the four paragraph diffs to check that count.

## Questions

1. What did this branch set out to do, with no plan behind it, and what triggered the work?
2. Which two files changed, what changed in each, and in what order does the baseline update depend on the guide edits?
3. What does the next `check` see differently for the `models` group, and what is still at 2.1.332 even though the commit message says the guide was restamped?
