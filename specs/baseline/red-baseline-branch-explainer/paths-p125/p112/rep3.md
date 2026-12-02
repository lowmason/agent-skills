# Branch `claude/superpowers-agent-license-travel-cc63d9`: plan 112, superpowers agent license travel

## Synopsis

**The plan:** Two agents, `code-reviewer` and `task-reviewer`, are adapted from superpowers. Each installs as a single file, so an installed agent arrived without `LICENSE-superpowers`. Skills had closed this gap under plan 53's R4, but agents were left out of scope and deferred. Plan 112 carries out the owner's 2026-11-17 ruling. Each derived agent carries a one-line pointer to the license, and `install.py` installs that license beside the agents.

**The build:** First, a `# license:` YAML comment goes into the frontmatter of both canonical agents. `build/sync_runtime_assets.py` copies it into the Codex TOML and agy Markdown adapters. Second, `build/check_provenance.py` gains an `AGENT_LICENSES` table and checks the pointer on all three surfaces. Third, `install.py` reads the pointers of the agents it installs and links or copies each named root license into the same agents directory. Last, NOTICE, README and CLAUDE.md record the rule.

**The project:** Agents now get the same license travel that skills already had. This holds for Claude, Codex and agy installs. The model's input does not change, because the pointer is a comment outside every prompt body. The commit lints now catch a missing, misplaced or wrong pointer. A live check of a default symlink install with the pointed adapters is deferred.

## Background

Plan 53 (`specs/completed/agent-skills-portability-spec.md`) made each skill directory carry byte-identical copies of the root license files that apply to it. `BUNDLED_LICENSES` in `build/check_provenance.py` lists those copies and the lint enforces them. Agents are different. An agent is one file: `agents/<n>.md` for Claude, and generated adapters under `runtimes/codex/agents/<n>.toml` and `runtimes/gemini/agents/<n>.md`. `install.py` links each file into a flat agents directory. No folder exists to carry a license copy.

Two of the seven agents derive from superpowers (MIT, Jesse Vincent). Before this branch, an installed `code-reviewer` or `task-reviewer` had no upstream notice. The deferred item "License travel for single-file agents" in `specs/deferred_items.md` recorded this gap. The owner ruled on 2026-11-17 how to close it. The history entry reads `Spec: none`, so the plan and that ruling give the intent.

## The change

### 1. The pointer and its copy into the adapters

Both canonical agents gain one frontmatter line, directly above `# cc-guide:` (`agents/code-reviewer.md:7`, `agents/task-reviewer.md:8`):

`# license: MIT. Adapted from https://github.com/obra/superpowers, Copyright (c) 2025 Jesse Vincent. Full text: LICENSE-superpowers (repository root; install.py installs it beside this file).`

It is a YAML comment, so no parsed field changes and no body byte changes. Claude Code sends only the body as the system prompt. The plan therefore judged that no wording micro-test was needed.

`build/sync_runtime_assets.py:87` adds `license_pointers(path)`. It returns the `# license:` lines of the canonical frontmatter in file order and raises when no frontmatter exists. `render_codex_agent` puts the lines right after the generated-file comment (line 127), outside `developer_instructions`. `render_gemini_agent` appends them to the YAML block (line 160), before any "Claude-only tools dropped" note. The four regenerated adapters each gain the same one line.

The other parts depend on this one. The lint checks these lines, and the installer reads them.

### 2. The provenance lint

`build/check_provenance.py:43` adds `AGENT_LICENSES`, which maps `LICENSE-superpowers` to `('code-reviewer', 'task-reviewer')`. `agent_license_violations` (line 104) works in three steps:

- It reports a table entry whose license is not a root file, or whose agent is not in `agents/`.
- For every agent in `agents/`, on all three surfaces, it compares the license names in the pointers with the names the table maps to that agent. It reports both a missing name and an extra name. An original agent with any pointer therefore fails.
- `_pointer_split` (line 89) reports a pointer outside the Markdown frontmatter, where the model would read it. A TOML comment always counts as inside.

`main` calls it at line 192, so the commit lints run it. The table is the single source of truth. A test in part 3 checks that the installer's reading of the pointers agrees with it.

### 3. The installer

`install.py:196` adds `pointed_licenses(source)`. It collects the `LICENSE-…` names from `# license:` lines that start a line, in order and without repeats. `agent_license_items` (line 205) turns them into `InstallItem`s from the repository root to the agents directory, once per license across all agents. If a named file is missing at the root, it raises `InstallError` naming the agent relative to the repository.

`runtime_items` now keeps `agent_dir` for each runtime. With companions it appends the license items after the agent items (lines 268–269). Each runtime reads its own source files. Claude reads `agents/*.md`, Codex reads the TOML adapters, and agy reads the Markdown adapters. Without `--companions` no agents install, so no license installs. The normal install path applies. The default links the root file, `--copy` copies it, and a second run reports `unchanged`. `install.py` stays stdlib-only and imports nothing from `build/`. That is why it parses the pointers rather than importing `AGENT_LICENSES`.

### 4. Documentation

NOTICE adds a paragraph that names the two derived agents and the pointer mechanism. It also states that the five other agents are original works, per decision D1. The runtimes paragraph says that an adapter of a derived agent carries its source's `# license:` line. The superpowers "Changes from upstream" list records the new comment. README's License section and CLAUDE.md's provenance paragraph each gain one sentence.

### Tests

The branch adds 10 test functions to `build/test_check_provenance.py` and 22 to `build/test_runtime_support.py` (some are parametrized by surface or runtime). They cover these areas:

- The pointer stays out of the model input on all three surfaces.
- The lint reports missing, unmapped, wrong-license, in-body and bad-table cases, and `main` is wired to the check.
- The installer links or copies the license for each runtime and is idempotent across two runs. It installs nothing without companions and refuses a missing root file.
- `pointed_licenses` reads only line-start markers and drops repeats. It stops a name before a file suffix.
- Installed license names match no agent file pattern (`.md`, `.toml`), so a runtime should not load the license as an agent.

### Where the build differs from the plan

The history entry lists three deviations, one each for Tasks 1, 2 and 3. Each task was a mutant task and added tests beyond the plan's tests. Examples are several pointers in one file, the dropped-tools order, the hyphenated license name, the refusal text and installed destination names. No deviation changes behavior. The diff matches the plan's Global Constraints, including the exact pointer wording.

## What it adds to the project

- **Install flow.** `install.py all --companions` now places `LICENSE-superpowers` in `~/.claude/agents/`, `~/.codex/agents/` and `~/.gemini/config/agents/` beside the agents. A hand-copied single agent file still names the upstream, the holder and the license file.
- **Lint coverage.** The commit lints now fail if a derived agent or adapter loses its pointer or names the wrong license. They also fail if an original agent gains a pointer, or if a pointer drifts into a prompt body.
- **Generator contract.** Any future agent that carries a `# license:` frontmatter line gets it in both adapters automatically. To add another derived agent, add its name to `AGENT_LICENSES` and add the pointer to its canonical file. The installer follows without a change.
- **Closed item.** The plan-53 deferred item "License travel for single-file agents" is marked done.
- **Deferred.** One new item: probe live loading after a default symlink install. Decision D5's owner check passed with codex-cli 0.172.0 and agy 1.5.18. It used a regular-file copy of the license beside agents that had no pointer yet. It did not cover symlinks, the adapters with the pointer, or Claude Code meeting the file in `~/.claude/agents/`. The item is done when `agy agents`, Codex `/agents` and Claude Code `/agents` list the same agents as before, with no license entry and no warning.

## Questions

1. What gap did plan 112 set out to close for the two superpowers-derived agents, and why could the skill solution from plan 53 not simply be reused?
2. How does one frontmatter comment line flow through the generator, the provenance lint and the installer, and which part is the single source of truth?
3. What does an install now put in each runtime's agents directory, what do the lints now catch, and what check remains deferred?
