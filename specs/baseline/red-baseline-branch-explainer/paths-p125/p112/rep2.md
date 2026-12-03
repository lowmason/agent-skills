# Branch `claude/superpowers-agent-license-travel-cc63d9`: plan 112, superpowers agent license travel

## Synopsis

**The plan:** Two agents, `code-reviewer` and `task-reviewer`, are adapted from superpowers. Each installs as a single file, so an installed copy lost the MIT notice that `LICENSE-superpowers` carries. Skills already solved this with bundled license copies (plan 53, R4). Plan 112 closes the same gap for agents. It follows the owner ruling of 2026-11-17: each agent carries a one-line pointer, and `install.py` installs the license beside it.

**The build:** First, a `# license:` YAML comment goes into both canonical agents' frontmatter. `build/sync_runtime_assets.py` copies it into the Codex and agy adapters, outside anything the model reads. Second, `build/check_provenance.py` gains an `AGENT_LICENSES` table and checks the pointer on all three surfaces of each agent. Third, `install.py` reads the pointers of the agents it installs and links or copies each named root license into the same agents directory. Last, NOTICE, README and CLAUDE.md record the rule.

**The project:** A full companion install now puts `LICENSE-superpowers` in `~/.claude/agents`, `~/.codex/agents` and `~/.gemini/config/agents`. An agent file copied alone still names its upstream, holder and license file. The provenance lint now covers agents as well as skills. One deferred item remains: a live check of agent loading after a default symlink install.

## Background

Plan 53 (`specs/completed/agent-skills-portability-spec.md`) made each skill directory carry byte-identical copies of the root license files that apply to it. `BUNDLED_LICENSES` in `build/check_provenance.py` lists them, and the lint enforces the copies. That spec put agents out of scope. An agent is one file, not a folder, so it has no place for a license copy.

Before this branch, `install.py` linked `agents/*.md` into `~/.claude/agents`, and the generated adapters under `runtimes/codex/agents/` and `runtimes/gemini/agents/` into the Codex and agy agent folders. No license file went with them. The two superpowers-derived agents thus installed without the notice that MIT requires. The deferred item "License travel for single-file agents" tracked this gap. The owner ruled on it on 2026-11-17.

Plan 112 has no spec (`Spec: none` in `specs/history.md`). The deferred item and its ruling give the requirement.

## The change

### 1. The pointer and its generator (Task 1)

`agents/code-reviewer.md` and `agents/task-reviewer.md` each gain one frontmatter line, directly above `# cc-guide:`:

`# license: MIT. Adapted from https://github.com/obra/superpowers, Copyright (c) 2025 Jesse Vincent. Full text: LICENSE-superpowers (repository root; install.py installs it beside this file).`

It is a YAML comment. Claude Code sends only the body to the model, so the model's input does not change. The plan's decisions D2 and F1 approved this wording and form.

`build/sync_runtime_assets.py` adds `LICENSE_POINTER_RE` and `license_pointers(path)`. The function returns the `# license:` lines of the canonical file's frontmatter only, in file order. `render_codex_agent` writes them right after the generated-file comment, as TOML comments outside `developer_instructions`. `render_gemini_agent` appends them to the YAML frontmatter, before the "Claude-only tools dropped" note. The four regenerated adapters each gain exactly that one line.

Everything after this depends on the pointer. The lint checks it, and the installer reads it.

### 2. The lint (Task 2)

`build/check_provenance.py` adds the `AGENT_LICENSES` table. It maps `LICENSE-superpowers` to `('code-reviewer', 'task-reviewer')`. This table is the one source of truth (decision F3).

`agent_license_violations(repo, table)` reports four kinds of error:

- a table entry that names a missing root license or an unknown agent
- a surface that lacks a pointer to a license that the table maps to its agent
- a pointer that names a license that the table does not map to that agent
- a pointer outside the frontmatter of a `.md` surface, where the model reads it

It checks three surfaces for every agent in `agents/`: `agents/<n>.md`, `runtimes/codex/agents/<n>.toml` and `runtimes/gemini/agents/<n>.md`. The five original agents are checked too. They must carry no pointer. `_pointer_split` decides what counts as frontmatter. In a TOML surface, every pointer line counts. `main` now calls the check. The module docstring and CLAUDE.md's provenance paragraph name it.

### 3. The installer (Task 3)

`install.py` stays stdlib-only and imports nothing from `build/`. It gets its own regexes. `pointed_licenses(source)` returns the distinct `LICENSE-…` names on the `# license:` lines of one agent file. `agent_license_items(agent_items, destination_dir)` collects one `InstallItem` per name, from the root file into the agents directory. A pointer to a license that is not a file at the repository root raises `InstallError`, which names the agent path relative to the repository.

`runtime_items` now keeps each runtime's `agent_dir` in a variable. In the `companions` branch, it appends the license items after the agent items. An install without companions installs no agents, so it installs no license. The usual link or `--copy` logic applies, so the root file stays canonical.

The installer derives the license from the pointer, while the lint holds the table. A test, `test_agent_licenses_match_the_provenance_table`, checks that the two agree. Other tests check that the installed license name matches no agent file pattern for any of the three runtimes (Review Focus 1).

### 4. Docs and retirement (Task 4 and completion)

NOTICE gets a new paragraph on the two agents and their pointers. It states that the five other agents are original MIT work (decision D1). Its runtimes paragraph says that an adapter carries its source's `# license:` line. Its superpowers "Changes from upstream" list records the added comment. README's License section gains one sentence. `specs/deferred_items.md` marks the plan 53 item done and adds one new item. The plan moves to `specs/plans/completed/`, and `specs/history.md` gets the plan 112 entry.

### Tests and deviations

The branch adds 32 test functions. `build/test_check_provenance.py` gains 10 and `build/test_runtime_support.py` gains 22. Some are parametrized over surfaces or runtimes. The history entry lists three deviations, one for each of Tasks 1 to 3. Each task ran as a mutant task and added tests beyond the plan's, for example for several pointers, a body `# license:` line, hyphenated names, `main` wiring, duplicate names, the refusal text and a name before a file suffix. No deviation changes behavior from the plan. The code matches the plan's design.

## What it adds to the project

- **Install flow.** `uv run python install.py all --companions` now links `LICENSE-superpowers` into each runtime's agents directory. A second run reports it unchanged.
- **Provenance lint.** `check_provenance.py` covers agents as well as skills. A missing, extra or misplaced pointer fails the commit lints. A future agent adapted from another upstream needs a row in `AGENT_LICENSES` and a pointer. The installer then picks the license up with no change.
- **Generator.** `sync_runtime_assets.py` carries any `# license:` frontmatter line into both adapters. The adapters thus show the license they inherit.
- **Standalone copies.** An agent file taken alone still names its upstream, its copyright holder and its license file.
- **Closed item.** "License travel for single-file agents", deferred by plan 53, is done.
- **Left for later.** One deferred item, a quick fix. The owner's D5 check on 2026-11-27 placed a plain copy of `LICENSE-superpowers` beside agents that had no pointer yet. It passed with codex-cli 0.172.0 and agy 1.5.18. It did not cover a default symlink install, adapters that carry the comment, or Claude Code meeting the file in `~/.claude/agents/`. The item asks for `agy agents`, Codex `/agents` and Claude Code `/agents` to list the same agents as before, with no license entry and no warning.

## Questions

1. What gap did plan 112 set out to close, and why did the skills' approach not already cover these two agents?
2. How do the pointer, the generator, the provenance lint and the installer fit together, and which one holds the list of agents and their licenses?
3. What does a full companion install now do that it did not do before, and what does the deferred item still need to confirm?
