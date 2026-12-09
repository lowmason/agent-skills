---
name: llm-wiki
description: >
  Use when maintaining or setting up the research wiki (Karpathy LLM-wiki
  pattern) at $LLM_WIKI_ROOT: 'ingest', 'add to the wiki', 'what does the wiki
  say', 'wiki lint', 'verify a page', 'file this into the wiki'; any reference
  to the research wiki, sampler literature notes, or nowcasting literature
  notes; a paper dropped into raw/ to process; and 'set up', 'bootstrap', or
  'install the research wiki' on a new machine or for a second wiki root; and
  'harvest', 'harvest the specs', or turning a repo's specs/ corpus (specs,
  plans, deferred items) into wiki captures.
license: MIT
compatibility: Requires uv to run bundled scripts (dependencies are declared inline); Python 3.11+.
metadata:
  author: Lowell Mason
  version: "1.4"
---

# llm-wiki

Procedure for maintaining the research wiki. The wiki carries its own schema, so
this skill stays generic — a second wiki can reuse it unchanged.

## Resolve the root, then read the schema

1. Root is `$LLM_WIKI_ROOT`, default `~/llm-wiki`. All paths below are
   relative to it. Personal and work wikis are separate roots; their content
   never crosses.
2. **Root missing, or no `SCHEMA.md` in it?** The wiki is not installed — do
   not improvise a layout. Confirm the intended root with the human, then run
   this skill's `scripts/bootstrap_wiki.py` with that root as its only
   argument: `uv run <this-skill-dir>/scripts/bootstrap_wiki.py <root>`.
   Without uv, run the same path with `python3` in an environment that has the
   dependencies listed in the script's header.
   The root is required — there is no default, so nothing is written to the
   wrong wiki by accident. It seeds the skeleton and `SCHEMA.md` and installs
   the runtime scripts — `lint_wiki.py`, `distill_sessions.py`,
   `distill_specs.py` — under `<root>/scripts/`; it never overwrites existing
   content (`--check` reports stale tooling, `--force` refreshes only the
   scripts). Then export `LLM_WIKI_ROOT=<root>` and confirm with a clean
   mechanical lint.
3. **Before any operation, read `SCHEMA.md` at the root.** It is the normative
   contract (page formats, quarantine rule, index/log grammar, capture-note
   format). Do not act from memory of it. The skill's bundled
   `scripts/schema-template.md` is only what the bootstrap seeds from; the
   root's copy governs and must never be overwritten by the template.

## Hard rules (never violate)

- **Raw is immutable.** Never modify anything under `raw/`; the human curates it,
  the agent only reads it.
- **Quarantine.** A page's `cites` may list only `type: source` pages with
  `status: verified`. An unverified summary is never grounds for another page.
- **Contradictions are kept, not overwritten.** A new claim conflicting with an
  existing one keeps both (with locators) and adds an entry to the open list
  of `open-questions.md`, above `## Resolved`.
- **Resolve only on verified evidence.** An `open-questions.md` entry moves,
  unchanged, under `## Resolved` only when a `type: source`, `status: verified`
  page settles it. Append `Resolved YYYY-MM-DD: <1-2 sentences> [stem §loc]`.
  Never delete an entry. A narrowed entry stays open. See `SCHEMA.md`
  §contradictions.
- **Every mutating operation appends one line to `log.md`** using the grammar in
  `SCHEMA.md`: `## [YYYY-MM-DD] <op> | <subject> | <note>`.
- Run `uv run $LLM_WIKI_ROOT/scripts/lint_wiki.py` (mechanical) before any
  status flip and before a semantic pass; it must exit 0.

## Operations

### ingest `<raw/path>`
1. Read the source. Propose 3–5 key takeaways, a source-page draft
   (`type: source`, `status: unverified`, `raw:` = the file), and a touch-list
   of existing concept pages to update.
2. New concept page only for an entity linked from ≥2 pages; ceiling one new
   concept page per ingest without explicit approval.
3. On approval: write the source page; apply concept edits (each new claim
   carries an inline locator `[slug §x]`); give each new concept page a
   `summary:` (see `SCHEMA.md`); update `index.md`; append to `log.md`.
4. Write-time contradiction → keep both claims, add an entry to the open list
   of `open-questions.md` (above `## Resolved`).
   If the new source bears on an open entry, add a dated note or narrow it.
   The new page is `unverified`, so it cannot resolve the entry yet. That
   happens at verify.
5. **Cadence:** grep `log.md`; if ≥5 ingests since the last `lint-semantic`
   entry, or that entry is >30 days old, say so and offer to run one now.
6. A session digest (`raw/sessions/…`) ingests the same way, but its source-page
   body is atomic capture notes (see `SCHEMA.md`), not prose. Produce digests
   with `uv run $LLM_WIKI_ROOT/scripts/distill_sessions.py --source claude-code
   ~/.claude/projects $LLM_WIKI_ROOT/raw/sessions` — `--source` (Claude Code
   session history), SRC (`~/.claude/projects`), and OUT_DIR (the root's
   `raw/sessions`) are all required, so digests can only land in the wiki you
   name (`--help` for the optional `--project` / `--since` filters). For a
   claude.ai data export, pass `--source claude-ai` with its `conversations.json`
   as SRC, as in `uv run $LLM_WIKI_ROOT/scripts/distill_sessions.py --source
   claude-ai ~/Downloads/conversations.json $LLM_WIKI_ROOT/raw/sessions`
   (`--project` filters claude-code sessions only). Either source writes a
   second at-rest copy of conversations into the wiki: confirm it fits the
   user's employer policy before running it on a work machine or account.

### query `<question>`
1. Read `index.md`; select ≤5 pages; read them; answer with page references and
   inline locators.
2. Open raw sources only if the pages are insufficient — say so explicitly; that
   is a coverage gap worth an `open-questions.md` entry.
3. **File-back only** when the answer synthesizes ≥2 sources or records a
   decision; simple lookups are never filed. Filed pages are `type: synthesis`,
   `status: unverified`, with a `summary:`. If a needed source page is
   unverified, verification is the visible prerequisite.

### lint
1. **Mechanical:** run `uv run $LLM_WIKI_ROOT/scripts/lint_wiki.py` (add
   `--strict` to fail on warnings). Fix errors before proceeding.
2. **Semantic:** an agent pass over the whole wiki — contradictions not yet in
   `open-questions.md`; claims plausibly superseded by newer ingests; concepts
   mentioned ≥3 times without their own page; gaps worth a web search. Write
   `reports/lint-YYYY-MM-DD.md`, add new items to the open list of
   `open-questions.md`, append one line to `log.md`. List open entries that a
   verified source page now settles. Resolve each one the human approves (move it under `## Resolved` with its
   `Resolved YYYY-MM-DD:` note), then rerun mechanical lint.

### verify `<wiki/page.md>`
1. Mechanical lint must be clean first.
2. Walk every locator-carrying claim; open the cited source page's raw file at
   the locator; confirm or flag. For a session-digest source page, confirm each
   capture against its cited turns (and, for `basis: git:<sha>`, the commit).
3. All confirmed → flip to `status: verified`, append to `log.md`. Anything
   flagged → status unchanged; write flags to `reports/`.
4. After a source page flips to `verified`, grep `open-questions.md` for its
   slug and topic. Propose resolving each open entry it settles, per
   `SCHEMA.md` §contradictions. On approval, move the entry under
   `## Resolved`, append the note, rerun mechanical lint, and log it.

### harvest `<repo-path>` (specs → wiki)

Turn a repo's `specs/` corpus (specs, completed specs, completed plans,
deferred items) into a `raw/specs/` digest. Supervised; one repo at a time.

1. Inventory (mechanical): `uv run $LLM_WIKI_ROOT/scripts/distill_specs.py
   inventory <repo-path> --root $LLM_WIKI_ROOT` — walks `specs/`, seed-greps,
   builds per-file SHA tables, lists previously-seen captures, and writes the
   skeleton brief to `reports/harvest-<repo>-<date>.md` (`--help` for
   `--only`, which batches large corpora into one accreting same-date brief).
2. Extract: read each walked file WHOLE at the brief's pinned `repo_head` —
   seed hits are prompts, not bounds. Append capture entries per the brief
   grammar in `SCHEMA.md`. Hard rules: transferable or
   mixed-with-standalone-claim content only; the proprietary stratum never
   enters a brief; `deferred_items.md` yields open questions at most.
3. Verify (independent adversarial pass, per file): excerpt verbatim by grep
   at `repo_head`; basis sha confirmed as the *introducing* commit (follow
   past mechanical renames; pickaxe when unsure); kind honest under the echo
   rule (downgrade where unmet); challenge each boundary verdict. Amend
   entries in place.
4. Dedup: merge spec↔plan duplicates into one entry with multi-source `at:`
   lines; drop items already in prior briefs or existing digests.
5. Human ticks `[x]` — the `raw/` gate. Unticked entries stay in the brief
   as the durable declined record.
6. Assemble: `uv run $LLM_WIKI_ROOT/scripts/distill_specs.py assemble
   <brief> --root $LLM_WIKI_ROOT` — validates, redacts, writes the digest,
   stamps the brief, prints the source-page body. Then ingest the digest via
   the normal flow (capture-note body; `q-NN` entries go to the
   open list of `open-questions.md`, above `## Resolved`).

## Attribution

Pattern from Andrej Karpathy's LLM-wiki idea file; the per-claim citation-audit
form is simplified from `kfchou/wiki-skills`; the `summary:` key for Dataview
topic maps follows the maps-of-content idea in Eric J. Ma's four-pillar Obsidian
wiki post (term from Nick Milo). This skill's prose and its bundled
scripts are original work.
