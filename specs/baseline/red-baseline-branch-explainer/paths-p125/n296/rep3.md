# claude/cc-guide-023fed: verify the guide's models group against Claude Code 2.1.334 (no plan)

## Synopsis

**The plan:** The branch has no plan. Its one commit shows the aim. The drift detector had reported the `models` group of the Claude Code customization guide as due after the docs moved past 2.1.332. A `/cc-guide` verify pass settled the report into corrections. The commit applies them so that the guide matches the docs and the changelog at 2.1.334. It also records that review in `baseline.json` so the next `check` no longer reports the same drift.

**The build:** There are two parts. First, four paragraphs in `specs/guides/claude-code-customization-guide.md` change, in sections `subagents.models` and `lean.model-routing`. They tighten the Fable consent rule, drop the stale alias-table caveats, and move the Opus 4.8 fast-mode removal and the Sonnet 4.5 retirement from future to past tense. Second, `build/cc_guide/baseline.json` is rebaselined. The `models` group's watched blocks take new hashes, its page snapshots move to 2.1.334, both edited sections get `changed: 2.1.334` and new text hashes, and the `llms` slug list loses `slack`.

**The project:** The guide's model advice is current again for 2.1.334. The detector's state matches the reviewed docs, so the `models` group stops being due. The cost is that every file that cites `subagents.models` or `lean.model-routing` now shows as `STALE` in `cli.py lint` until someone reviews it and restamps it with `baseline cite`.

## Background

The guide at `specs/guides/claude-code-customization-guide.md` is the reference that every Claude Code artifact in the repo follows. `build/cc_guide/` watches it for drift. `manifest.toml` maps guide sections to doc pages in groups. The `models` group (`build/cc_guide/manifest.toml:88-89`) covers `subagents.models`, `lean.caching`, `lean.model-routing` and `reading.overview`. It watches pages such as `model-config`, `fast-mode`, `advisor`, `costs`, and the platform pricing, models-overview and model-deprecations pages.

`baseline.json` holds the detector's state. Each group stores a hash per watched block, keyed by page, and a `snapshot` release per page. Each section stores `checked`, `changed`, `audited` and a `text_hash`. `check` fetches the live docs and reports a group as due when its blocks differ from the baseline. The `/cc-guide` skill then runs a verifier, and `cli.py settle` turns its quotes into corrections plus the `baseline` commands to run. `build/CLAUDE.md:107-110` fixes the order: `accept`, `rebaseline`, `advance`, `audited`, then `stamp`, then `lint` and `check_conformance.py`.

Before the branch, the `models` group's snapshots sat at 2.1.332. The guide still carried hedges from that release. It said the model-configuration alias table "still shows" older targets. It said Opus 4.8 fast mode "is removed on 2026-11-30" and Sonnet 4.5 "retires on 2026-11-30". By 2026-12-01 those dates had passed and the docs had changed. That was the gap.

## The change

### 1. Guide corrections

The file is `specs/guides/claude-code-customization-guide.md`, with 4 lines added and 4 removed. Each changed line is one long paragraph. The commit message counts 7 corrections from the settle and groups them under four headings. They land as follows.

- **Fable consent** (section `subagents.models`, the **Fable** bullet near line 224). The old text said an interactive session "asks once for consent first". The new text says it "can ask for consent first" and saves the choice for later sessions only when the user signed in with `/login` at the terminal or in VS Code. A Remote Control answer lasts for that session only.
- **Alias caveats** (section `lean.model-routing`, the "Plan on Opus, execute on Sonnet" bullet near line 460, and the "Pinning and defaults" paragraph near line 467). The parentheticals that said the alias table "still shows 4.5" or "still shows Opus 4.6" are gone. So is the "by the changelog" qualifier on the 2.1.332 facts. The commit says the table now matches the changelog.
- **Fast mode** (the **Fast mode** bullet near line 465). Opus 4.8 leaves the list of supported models. The text now says fast mode on Opus 4.8 "was removed on 2026-11-30".
- **Sonnet 4.5** (the "Pinning and defaults" paragraph). The model now "retired on 2026-11-30 on Anthropic-operated platforms". A new parenthetical says it stays listed as a deprecated model on Amazon Bedrock's bedrock-runtime.

The edits only rephrase existing claims and change their tense. They add no new sections, so `manifest.toml` needs no change. The rebaseline in part 2 depends on this text, because each section's `text_hash` is computed from it.

### 2. Rebaseline of the models group

The file is `build/cc_guide/baseline.json`, with 79 lines added and 66 removed. It is written only by `cli.py baseline`, so these are command outputs, not hand edits.

- **Block hashes.** Under `groups.models.blocks`, the hashes change on every page that the group's `all` list watches, except `platform:models/haiku-4-5/overview` and `commands`. `model-config` moves the most: 13 hashes change, 15 blocks are added and 2 removed. `fast-mode` drops one block and gains one, which matches the removal of Opus 4.8. `model-deprecations` changes 4 hashes. `pricing` changes 4, adds 4 and removes 4.
- **Snapshots.** `groups.models.snapshot` moves eleven pages from 2.1.332 to 2.1.334. `platform:models/haiku-4-5/overview` stays at 2.1.323 and `commands` at 2.1.332.
- **Sections.** `subagents.models` (`changed` 2.1.325 → 2.1.334) and `lean.model-routing` (`changed` 2.1.332.1 → 2.1.334) get new `text_hash` values. Their `checked` stays 2.1.332 on 2026-11-25, and `audited` stays 2.1.296.
- **llms slugs.** Every rebaseline refreshes the `llms.txt` slug list (`build/cc_guide/baseline.py:292`, `:351`). The docs index no longer lists `slack`, so the list drops from 221 to 220 slugs.

The commit message says it "restamps the guide". The stamp region at `specs/guides/claude-code-customization-guide.md:5-7` did not change. `stamp` renders it from the sections' state (`build/cc_guide/baseline.py:410-414`), and no `checked` value moved, so the render came out the same. The stamp still reads "through 2.1.332 on 2026-11-25".

## What it adds to the project

The guide's model-routing, fast-mode and pinning advice now matches 2.1.334. Readers no longer see hedges about a docs table that has caught up, or dated warnings about events that have already happened. The next `check` compares live docs against 2.1.334 snapshots, so the `models` group stops being due until the docs move again.

The rebaseline has a knock-on effect. Files that cite a section carry a stamp, and `lint` flags a file as `STALE` when a cited section's `changed` is newer than that stamp. Both edited sections now read `changed: 2.1.334`. At HEAD, `uv run python build/cc_guide/cli.py lint` exits 0 and prints 41 `STALE` lines. Eighteen of them name `subagents.models` or `lean.model-routing`. Examples are `skills/subagent-driven-development/SKILL.md`, `skills/writing-plans/SKILL.md` and `skills/dispatching-parallel-agents/SKILL.md`. `STALE` never fails lint, but those files await a review and a `baseline cite`.

The branch leaves this for later:

- The files-pass review of the citers that the two sections now mark `STALE`.
- A refresh of the guide stamp's `checked` release and date, which an `advance` of the reviewed sections would move.
- The pages this pass did not rebaseline: `commands` and `platform:models/haiku-4-5/overview`.

The branch adds no deferred item, and it touches no `specs/history.md` entry.

## Questions

1. What did this branch set out to do, and why was the `models` group due for review at this point?
2. How was it built? Which guide sections changed and in what way, and which parts of `baseline.json` moved with them?
3. What does it add to the project? How does the detector's view of the `models` group change, and what follow-up work does the rebaseline create through `lint`?
