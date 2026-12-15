# Draft: trim plugins and skills for each project

Status: owner-reviewed, revised 2026-12-15. The `@synced` layout below works in terminal sessions only. See "Revision: the desktop app ignores `@synced` keys". The other project files are not applied.

## Revision: the desktop app ignores `@synced` keys

A desktop Code session in a Group A repo still loaded the `pr-review-toolkit`, `plugin-dev` and `hookify` agents. Its transcript's agent listing shows them. In the same folder, `claude plugin list` showed them disabled, and a headless `claude -p` session loaded none of them. The desktop app supplies account plugins to each session itself, so `enabledPlugins` does not reach them. It does honor `@claude-plugins-official` keys.

The layout that works in both places:

1. The owner removes the seldom-used plugins from the claude.ai account. This is the only switch that stops them in the desktop app.
2. `plugin-dev`, `hookify`, `skill-creator` and `claude-code-setup` come from the `claude-plugins-official` marketplace instead. They are installed at user scope and set `false` in user settings.
3. agent-skills' `.claude/settings.json` turns those 4 on with `@claude-plugins-official` keys.
4. The `@synced` entries in user settings are removed once the CLI's local copy of the synced list drops those plugins. On 2026-12-15 that copy was a week old and still listed all 16, so the entries stay until it refreshes.

`obsidian-notes` and `obsidian-sync` are not in `claude-plugins-official`. The owner removed them from the account with the others (2026-12-15).

Outcome, 2026-12-15: the owner removed the 12 plugins from the claude.ai account. A fresh desktop session in a Group A repo then listed no plugin agents. Its skill listing still held `cowork-plugin-management`, which syncs from a different catalog (`knowledge-work-plugins`), and a `typesafe-ai` skill of unknown source.

## What loads today

Two sources add entries that you seldom use.

1. **Plugins synced from claude.ai.** They load from `~/.claude/plugins/synced/` in every session. Your user `enabledPlugins` map does not stop them, because it names the `@claude-plugins-official` copies. `claude plugin list` shows them under "Synced from claude.ai" with the key form `<name>@synced`.
2. **Personal skills** in `~/.claude/skills/`, which this repo supplies. All 40 of them list in every project.

| Synced plugin | Adds | Useful where |
|---|---|---|
| `plugin-dev` | 3 agents, 7 skills, 1 command | agent-skills only |
| `agent-sdk-dev` | 2 agents, 1 command | nowhere today |
| `pr-review-toolkit` | 6 agents, 1 command | overlaps your own `code-reviewer` |
| `hookify` | 1 agent, 1 skill, 4 commands | agent-skills only |
| `code-simplifier` | 1 agent | overlaps built-in `/simplify` |
| `ai` | 9 skills (Pydantic AI migrations) | nowhere today |
| `cowork-plugin-management` | 2 skills | nowhere (Cowork only) |
| `claude-code-setup` | 1 skill | agent-skills only |
| `skill-creator` | 1 skill | agent-skills only (overlaps `writing-skills`) |
| `claude-md-management` | 1 skill, 1 command | any repo, seldom |
| `obsidian-notes`, `obsidian-sync` | 1 skill each (+1 command) | research-wiki |
| `project-artifact` | 1 skill | off (owner decision) |
| `pdf-viewer` | 1 skill, 4 commands, MCP server | research repos |
| `code-review`, `pyright-lsp` | 1 command / LSP only | keep |

## Recommended layout: off by default, on where used

Turn the seldom-used plugins off once at user level. Then turn the few you need back on in the project that needs them. That is 1 user edit and 1 project edit, not 15 project edits.

### 1. User settings (`~/.claude/settings.json`), add to `enabledPlugins`

```json
{
  "enabledPlugins": {
    "plugin-dev@synced": false,
    "agent-sdk-dev@synced": false,
    "pr-review-toolkit@synced": false,
    "hookify@synced": false,
    "code-simplifier@synced": false,
    "ai@synced": false,
    "cowork-plugin-management@synced": false,
    "claude-code-setup@synced": false,
    "skill-creator@synced": false,
    "obsidian-notes@synced": false,
    "obsidian-sync@synced": false,
    "project-artifact@synced": false
  }
}
```

Owner decisions, 2026-12-15: `claude-md-management` stays on. `project-artifact` goes off.

### 2. agent-skills (`.claude/settings.json`), turn the plugin-authoring set back on

Revised: the keys below are the `@claude-plugins-official` ones now in the file. The first version used `@synced` keys.

```json
{
  "enabledPlugins": {
    "plugin-dev@claude-plugins-official": true,
    "hookify@claude-plugins-official": true,
    "claude-code-setup@claude-plugins-official": true,
    "skill-creator@claude-plugins-official": true
  }
}
```

### 3. research-wiki (`.claude/settings.json`)

Dropped 2026-12-15: the Obsidian plugins left the account, so the `enabledPlugins` part of this block no longer applies. The `skillOverrides` part still does.

```json
{
  "enabledPlugins": {
    "obsidian-notes@synced": true,
    "obsidian-sync@synced": true
  },
  "skillOverrides": {
    "bayesian-workflow": "off",
    "deep-learning": "off",
    "evaluate-deep-learning": "off",
    "optimize-jax": "off",
    "tune-hyperparameters": "off",
    "track-model-experiments": "off",
    "recommend-visualization": "name-only",
    "document-python-package": "off",
    "writing-skills": "off"
  }
}
```

## Skill overrides for each project group

These go in each project's `.claude/settings.json`, merged with what is there now. Some of these repos already hold a `permissions` or `hooks` block. Keep those.

`"name-only"` keeps the skill in the listing as a name with no description. Use it for a skill you might still need. `"off"` hides it fully.

### Group A: Bayesian and BLS work

Projects: the owner's Bayesian nowcast, BLS-revision and causal repos (8 in all).

```json
{
  "skillOverrides": {
    "deep-learning": "off",
    "evaluate-deep-learning": "off",
    "optimize-jax": "name-only",
    "llm-wiki": "off",
    "writing-skills": "off",
    "document-python-package": "name-only"
  }
}
```

### Group B: embeddings and neural work

Projects: the owner's embedding and neural repos (4 in all).

```json
{
  "skillOverrides": {
    "bayesian-workflow": "off",
    "recommend-causal-design": "off",
    "recommend-probabilistic-model": "name-only",
    "bls-data-context": "name-only",
    "geographic-codes": "name-only",
    "llm-wiki": "off",
    "writing-skills": "off"
  }
}
```

`classification-codes` stays on: the embedding repos work with NAICS and SOC codes.

### Group C: other repos

Projects: the owner's docs-site repo and scraping repo.

```json
{
  "skillOverrides": {
    "bayesian-workflow": "off",
    "deep-learning": "off",
    "evaluate-deep-learning": "off",
    "optimize-jax": "off",
    "recommend-causal-design": "off",
    "recommend-probabilistic-model": "off",
    "tune-hyperparameters": "off",
    "track-model-experiments": "off",
    "bls-data-context": "name-only",
    "llm-wiki": "off",
    "writing-skills": "off"
  }
}
```

The agent-skills repo gets no skill overrides. It edits all of its skills.

## Not proposed

- **Hiding your own 7 agents.** They cost about 2.3 KB in total, and most of them serve the development workflow. A `permissions.deny` rule of the form `Agent(<name>)` blocks a call. The docs do not say whether it also removes the agent from the listing.
- **A plugin manifest for this repo.** See the earlier answer: namespacing breaks bare skill names, and `skillOverrides` does not reach plugin skills.

## What is verified and what is not

| Claim | Evidence |
|---|---|
| Synced plugins use the key `<name>@synced` | `claude plugin list` output on this Mac. Plugin loading docs, "Control which synced plugins load" |
| A project file can turn a synced plugin off | Same docs page |
| `skillOverrides` reaches personal `~/.claude/skills/` | Your user settings set the `aws-*` personal skills to `off`, and they are absent from this session's listing |
| A project `true` re-enables a plugin that user settings set `false` | Verified 2026-12-15 with `claude plugin list`: `plugin-dev@synced` shows loaded in agent-skills and disabled in a Group A repo |
| The desktop app honors these keys the same way as the CLI | **False** for `@synced` keys (2026-12-15, see the revision above). True for `@claude-plugins-official` keys |

## Suggested rollout

1. Apply the user edit and the agent-skills edit.
2. Start a new desktop session in agent-skills. Check that `plugin-dev` agents are listed.
3. Start a new session in one Group A repo. Check that `plugin-dev` agents and `deep-learning` are gone.
4. If both checks pass, apply the other project files.
5. Run `/context` before and after in one repo to measure the saving.
