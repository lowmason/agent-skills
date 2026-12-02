# claude/superpowers-agent-license-travel-cc63d9: plan 112, superpowers agent license travel

## Synopsis

**The plan:** Two agents, `agents/code-reviewer.md` and `agents/task-reviewer.md`, are adapted from superpowers. An agent installs as a single file, so these two reached a user's agents directory without the MIT notice that `LICENSE-superpowers` holds. Skills had closed this gap through bundled license copies. Agents had not. Plan 112 carries out the owner's 2026-11-17 ruling: each derived agent carries a one-line pointer to `LICENSE-superpowers`, and `install.py` installs that file beside the agents.

**The build:** First, a `# license:` YAML comment went into the frontmatter of both agents. `build/sync_runtime_assets.py` copies it into the Codex TOML and agy Markdown adapters. Second, `build/check_provenance.py` gained an `AGENT_LICENSES` table and checks the pointer on all three surfaces of each agent. Third, `install.py` reads the pointers of the agents it installs and links or copies each named root license into the same agents directory. Last, NOTICE, README and CLAUDE.md record the rule.

**The project:** A companion install now puts `LICENSE-superpowers` in `~/.claude/agents`, `~/.codex/agents` and `~/.gemini/config/agents`. A single agent file copied by hand still names its upstream, holder and license file. The provenance lint now covers agents as well as skills. The model's input does not change. The branch closes a deferred item from plan 53 and adds one deferred item: a live check of agent loading after a default install.

## Background

Plan 53 (R4) made each skill directory carry byte-identical copies of the root license files that apply to it. `BUNDLED_LICENSES` in `build/check_provenance.py` enforces those copies. Plan 53's spec put agents out of scope. Agents install as single files from `agents/*.md`, `runtimes/codex/agents/*.toml` and `runtimes/gemini/agents/*.md`, so no license travelled with them. The deferred item "License travel for single-file agents" recorded the gap. The owner ruled on it on 2026-11-17.

Of the seven agents, NOTICE names only `code-reviewer` and `task-reviewer` as superpowers-derived. The other five are original.

The history entry reads `Spec: none`. The plan takes its requirement from the deferred item and the owner ruling.

## The change

### 1. The pointer in the canonical agents

Both agents gain one frontmatter line, directly above the `# cc-guide:` line, which stays last:

`# license: MIT. Adapted from https://github.com/obra/superpowers, Copyright (c) 2025 Jesse Vincent. Full text: LICENSE-superpowers (repository root; install.py installs it beside this file).`

It is a YAML comment, so no parsed field changes and the body is untouched. Claude Code sends only the body to the model. The plan therefore skipped a wording micro-test. Every later part reads this line by its `# license: ` prefix.

### 2. The pointer in the generated adapters

`license_pointers` in `build/sync_runtime_assets.py:87` returns the `# license:` lines of a canonical file's frontmatter, in file order. A matching line in the body does not count. `render_codex_agent` (line 121) emits each pointer right after the generated-file comment, outside `developer_instructions`. `render_gemini_agent` (line 135) appends each pointer after the dumped YAML keys and before the "Claude-only tools dropped" note. Regeneration changed the four adapters of the two agents by one added line each. The lint in part 3 checks these adapters, and `install.py` reads them when it installs Codex or agy.

### 3. The lint: `AGENT_LICENSES`

`build/check_provenance.py:43` adds `AGENT_LICENSES = {'LICENSE-superpowers': ('code-reviewer', 'task-reviewer')}`. `agent_license_violations` (line 104) reports:

- a table entry that names no root license file, or no agent in `agents/`
- a surface with no pointer to a license that the table maps to its agent
- a pointer that names a license the table does not map to the agent
- a pointer outside the frontmatter of a `.md` surface, where the model reads it

`_pointer_split` (line 89) separates frontmatter pointers from body pointers. In a `.toml` surface every pointer line is a comment. License names are the `LICENSE-[A-Za-z0-9]+(?:-...)*` matches, so hyphenated names work. `main` calls the check at line 192. The table is the single source of truth. A test checks it against NOTICE, and part 4 is tested against it.

### 4. The installer

`install.py:196` adds `pointed_licenses`, which reads the license names from an agent's pointer lines, in order and without repeats. `agent_license_items` (line 205) builds one `InstallItem` for each named license, from the root file into the runtime's agents directory. If the pointer names a file missing at the root, it raises `InstallError` and the install writes nothing. `runtime_items` now keeps `agent_dir` for each runtime. It adds the license items only in the `companions` branch (line 268), so an install without companions installs no license. The item links by default and copies with `--copy`, like the agents, so the root file stays canonical. Per the plan's constraint, `install.py` still imports nothing from `build/`. It parses the pointer itself, so no second table exists.

### 5. Docs

NOTICE gains a paragraph that names the two derived agents and the pointer, and states that the other agents are original. It also gains a line for the adapters and a dated "Changes from upstream" entry. README's License section and CLAUDE.md's provenance paragraph each gain one sentence. The CLAUDE.md sentence extends an existing line, so the file gains no line.

### Tests

The branch adds 108 lines to `build/test_check_provenance.py` and 272 to `build/test_runtime_support.py`: 10 and 22 new test functions. The history entry records three deviations, one for each code task. Each was a mutant task under subagent-driven development, and each added tests beyond the plan's list. Task 1 added several pointers, a body `# license:` line and the dropped-tools order. Task 2 added per-surface, hyphenated-name, `main` wiring and wrong-license tests. Task 3 added `pointed_licenses` inputs, duplicates, the refusal text, installed destination names and a name before a file suffix. None of these deviations changes behavior from the plan. The commit log shows the Task 1 body-license test was later fixed to count pointer lines, not substrings.

## What it adds to the project

- `install.py all --companions` now installs `LICENSE-superpowers` beside the agents in each runtime. A second run reports the link as unchanged.
- An agent file read on its own names its upstream, its copyright holder and the license file.
- `check_provenance.py` now guards agents, so a new superpowers-derived agent needs an `AGENT_LICENSES` entry and a pointer, or the commit lints fail.
- The generator carries any `# license:` line through, so a future adapted agent needs no generator change.
- What the model reads does not change. A test pins this.

Plan decision D5 required a live check that Codex and agy do not load the license file as an agent. The owner ran it before execution and it passed, with codex-cli 0.172.0 and agy 1.5.18. That check used a copied file beside agents that had no pointer yet. The branch defers the remaining check to `specs/deferred_items.md` under "112-superpowers-agent-license-travel": after a default symlink install, confirm that `agy agents`, Codex `/agents` and Claude Code `/agents` list the same agents, with no `LICENSE-superpowers` entry and no startup warning.

## Questions

1. What gap did plan 112 set out to close for the two superpowers-derived agents, and which owner ruling did it carry out?
2. How does the `# license:` line travel from the canonical agent to the adapters, the lint and the installer, and which part depends on which?
3. What does a companion install now put in each runtime's agents directory, what does the lint now enforce, and what live check is still open?
