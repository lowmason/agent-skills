# claude/cc-guide-023fed: the models group verified against Claude Code 2.1.334 (no plan)

## Synopsis

**The plan:** The branch has no plan. Its one commit, `a4a54517`, shows the intent. A cc-guide verify settle listed corrections for the guide's models group, and the branch applies them. The docs and changelog had moved: Sonnet 4.5 and fast mode on Opus 4.8 both ended on 2026-11-30, the model-configuration alias table caught up with the changelog, and the Fable consent rule gained a condition.

**The build:** First, four lines of `specs/guides/claude-code-customization-guide.md` change, in the sections `subagents.models` and `lean.model-routing`. Then `build/cc_guide/baseline.json` records the new state. The two sections get `changed: 2.1.334` and new text hashes. The models group's block hashes and page snapshot versions move to 2.1.334. The commit message says it restamps the guide, but the guide's stamp line is not in the diff.

**The project:** The guide's model-routing advice now matches the docs at 2.1.334. It no longer states two retirements as future events, and it drops caveats about a docs table that has since been fixed. The drift detector now treats the models group as reviewed at 2.1.334. So `cli.py check` stops reporting these page changes as due, and the next check compares against the new baseline.

## Background

`specs/guides/claude-code-customization-guide.md` is the Claude Code guide. The drift detector in `build/cc_guide/` watches it. `manifest.toml` defines groups of guide sections and the doc pages that each group depends on. `[groups.models]` (`manifest.toml:88`) covers `subagents.models`, `lean.caching`, `lean.model-routing` and `reading.overview`. Its pages include `model-config`, `fast-mode`, `costs`, `env-vars`, `settings-reference` and the platform pricing, models and deprecations pages.

`baseline.json` holds the detector's state. `cli.py baseline` is its only writer (`build/cc_guide/baseline.py:1`). For each section it keeps `checked`, `changed`, `audited` and a `text_hash`. For each group it keeps block hashes and the release at which each page snapshot was taken. `cli.py check` fetches the docs and reports pages whose blocks differ from the baseline. `/cc-guide` acts on that report, and `settle` prints the baseline commands to run after a review (`build/CLAUDE.md:100`).

Before the branch, the models group's snapshots sat at 2.1.332. The docs had since changed, so a check reported the group as due. The guide also had four stale points:

- It said an interactive session asks once for Fable consent, with no condition on saving the answer.
- It hedged the Agent Platform and Foundry alias claims with "by the changelog" and said that the model-configuration alias table still showed the older models.
- It said fast mode on Opus 4.8 "is removed on 2026-11-30".
- It said Sonnet 4.5 "retires on 2026-11-30".

## The change

### 1. Guide text

The diff changes four lines in the guide (`git diff --numstat`: 4 added, 4 removed).

- **Fable consent** (`subagents.models`, the `### Route models by role` list near line 224). The session "can ask for consent first". It saves the choice for later sessions "only when signed in with /login at the terminal or in VS Code". A Remote Control answer lasts for that session only. A `-p` run still bills without asking.
- **Plan on Opus, execute on Sonnet** (`lean.model-routing`, `### Model routing`, line 460). The text drops "by the changelog" and the note that the alias table still showed 4.5 and Opus 4.6. The provider facts stay the same: Sonnet 5.5 on Agent Platform and Foundry since 2.1.332, and `opus` as Opus 5.5 on Foundry.
- **Fast mode** (line 467). The supported list on the Anthropic API is now Fable 5.2, Opus 5.5 and Opus 5. The line adds "since fast mode on Opus 4.8 was removed on 2026-11-30".
- **Pinning and defaults** (line 469). The text drops the same two changelog caveats. Sonnet 4.5 now "retired on 2026-11-30 on Anthropic-operated platforms". A new parenthesis says that it stays listed as a deprecated model on Amazon Bedrock's bedrock-runtime.

The commit message says that it applies "7 corrections" but lists four bullets. The diff shows the four lines above. Some lines hold more than one edit, so the count of 7 may count edits within lines. I did not confirm that count.

### 2. Section entries in `baseline.json`

This part depends on part 1, because each entry hashes the section text. `subagents.models` and `lean.model-routing` both move from an earlier `changed` (`2.1.325` and `2.1.332.1`) to `changed: 2.1.334`. Each gets a new `text_hash`. Their `checked` stays at 2.1.332 on 2026-11-25, and `audited` stays at 2.1.296. The other two sections of the group, `lean.caching` and `reading.overview`, have no text change and no entry change.

### 3. Models group block hashes and snapshot versions

This part records the docs as reviewed. Most of the 79 added and 66 removed lines of `baseline.json` are block-hash pairs in the hash map. Some values change, some keys are new, and some keys are replaced. The group's snapshot map moves eleven pages from 2.1.332 to 2.1.334: `prompt-caching`, `model-config`, `fast-mode`, `advisor`, the four platform pages (pricing, models overview, model deprecations, prompt caching), `costs`, `env-vars` and `settings-reference`. `platform:models/haiku-4-5/overview` stays at 2.1.323, and `commands` stays at 2.1.332.

The `llms` page index also drops `slack`, which matches the docs index no longer listing that page.

### 4. Guide stamp

The commit message says "restamp the guide". At `HEAD` the stamp region (`specs/guides/claude-code-customization-guide.md:5-7`) still reads "through 2.1.332 on 2026-11-25". The diff does not touch it, and `checked` in both section entries also stays at 2.1.332. So the restamp left the stamp text unchanged, or did not happen. The owner may want to check which of the two applies.

## What it adds to the project

- **Guide accuracy.** Readers who route models get current facts. Opus 4.8 is not a fast-mode target, and Sonnet 4.5 is gone on Anthropic-operated platforms. Fable consent is saved only under `/login` sign-in. The alias statements for Agent Platform and Foundry no longer depend on the changelog alone.
- **Drift state.** The models group's baseline is now at 2.1.334. `cli.py check`, the SessionStart notice hook and the weekly `cc-guide-drift.yml` job compare against it. They should stop reporting the models group as due until the docs change again.
- **Dependents.** Files that cite these sections compare their citation stamps with the sections' `changed`. Through `next_changed` in `baseline.py`, a `changed` of 2.1.334 sits above a citer stamp such as `README.md:1`, which cites `subagents.models` at 2.1.326.1. A citer of `subagents.models` may now show as stale in `cli.py lint`. Lint reports STALE lines but does not fail on them. A later review can advance those citations.
- **Left for later.** The branch adds no deferred items. Two loose ends stay open: the guide stamp still reads 2.1.332, and the sections' `checked` field was not advanced.

## Questions

1. What did this branch set out to do, and what in the docs made it necessary?
2. How was it built: what changed in the guide, and what did the baseline record in response?
3. What does the branch change for readers of the guide and for the drift detector, and what does it leave open?
