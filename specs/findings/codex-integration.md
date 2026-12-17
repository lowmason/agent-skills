# Codex integration audit

17 December 2026 · [GitHub main at b620193](https://github.com/lowmason/agent-skills/tree/b62019307974fb554d94b2a3f3de68767672c264) matched local HEAD. [Proposed design](../codex-integration.md)

**Verdict.** The repository distributes portable procedures and native Codex manifests successfully. It does not deliver equivalent behavior across all five asset types. The biggest immediate issue on this machine is an incomplete installation. The biggest design issue is that a successful conversion can preserve a false promise about routing or permissions. No matched evaluation establishes equal task quality.

## Evidence by layer

| Asset | Working | Gap and consequence |
|---|---|---|
| Shared skills | All 39 shared skills linked to the checkout. This desktop session listed 38 by name and path. The exception, dispatching-parallel-agents, has an explicit-only [policy](../../skills/dispatching-parallel-agents/agents/openai.yaml). | The listing is consistent with that policy. It does not test explicit invocation. [tech-debt](../../skills/tech-debt/SKILL.md#L15) requests Claude's fork behavior. A copied header provides no Codex isolation guarantee. |
| Agents | All seven TOML roles were linked and appeared as available roles. [Generation](../../build/sync_runtime_assets.py#L137) preserves license comments, normalizes names and serializes the role body. | Five roles limit Claude tools to Read and Bash. Codex receives no equivalent allowlist, model pin or effort setting. The required companion license was absent locally. |
| Commands | Three generated skills have Codex invocation policy, MIT metadata and explicit argument guidance. The [renderer](../../build/sync_runtime_assets.py#L202) rejects commands missing the manual flag. | None of the three was installed here. Even after installation, [branch finishing](../../skills/finishing-a-development-branch/SKILL.md#L95) tells the user to run `/deferred` where Codex expects `$deferred`. A picker selection may lack literal dollar text for parsing. |
| Hooks | The [hook inventory](../../hooks/README.md) correctly separates three Python project templates from two global Claude guards. Git commit checks work independently of runtime. | No Codex hook configuration or payload adapters ship. Claude's startup notice in [.claude/settings.json](../../.claude/settings.json) and its local cc-guide skill and verifier are outside the two generator inputs. |
| Rules | [AGENTS.md](../../AGENTS.md) directs maintainers to the shared guide. A selective `--rule` can bring along named skills. | The Python path rule and global writing and PR rules do not activate in Codex. The [installer message](../../install.py#L654) saying Codex has no rules confuses Claude Markdown guidance with Codex execution policy. |

### A clean check on an incomplete home

The [installer](../../install.py#L250) places ordinary skills and generated commands together under `~/.agents/skills`, with agents and their license in `~/.codex/agents`. Its full plan here had 50 entries. A read-only comparison produced the following results.

| Check | Observation |
|---|---|
| `python3 -B install.py codex --check` | Exit 0. No broken link into this repo. Missing destinations are outside [its contract](../../install.py#L457). |
| `python3 -B install.py codex --dry-run` | 46 unchanged. Would add `LICENSE-superpowers`, `deferred`, `fix-issue`, `license-audit`. |
| `uv run --with pyyaml python build/sync_runtime_assets.py --check` | Exit 0. Generated files agree with today's renderer. |
| From build, `uv run --with pytest --with pyyaml python -m pytest -q test_runtime_support.py` | 158 passed. Includes temporary homes, copy safety, dependencies, policy and stale output. The sandbox initially denied uv's cache lock. Both uv checks ran with approved cache access. |

For this home, reviewing the dry run and running `python3 install.py codex` would add the four missing links. Start a fresh session and test explicit invocation. No personal files were installed or repaired during this audit. Selective installs intentionally differ. [Dependencies](../../install.py#L54) bring the deferred command into a writing-plans selection unless companions are explicitly suppressed. A named handoff alone does not guarantee the target is present. The installer assumes a default config home even if CODEX_HOME points elsewhere.

### Where the instructions diverge

* [Explore](../../agents/explore.md#L10) ends its description with “built-in Explore.” The [cleanup pattern](../../build/sync_runtime_assets.py#L113) expects “built-in Explore agent.” The [actual output](../../runtimes/codex/agents/explore.toml#L3) and the live role list still promise a Haiku override. Codex's built-in role is `explorer`. The separate `explore` role also claims it lacks edit tools. An instruction against editing remains useful, but the parent sets permissions.
* [Brainstorming](../../skills/brainstorming/SKILL.md#L321) requests Opus. [Subagent-driven development](../../skills/subagent-driven-development/SKILL.md#L159) and [parallel dispatch](../../skills/dispatching-parallel-agents/SKILL.md#L79) rely on Claude tiers. This session offered no Claude model aliases. [Plan 125's probe](../baseline/red-baseline-branch-explainer.md#L656) succeeded once with no model supplied. It never validated the alias. The [review recipe](../../skills/requesting-code-review/codex-review.md#L19) already correctly skips a same-family second opinion in Codex.
* The [Ruff formatter](../../hooks/ruff-fix.sh#L14) expects one file path. Codex patches can cover multiple files and arrive as command text. The [dispatch guard](../../hooks/dispatch-model-guard.py#L51) depends on Claude's agent payload. Codex documents an Agent matcher alias for spawn_agent. That does not identify the acting role on every subsequent shell or patch call. No evidence supports porting the read-only guard verbatim.
* [PR lifecycle](../../rules/pr-lifecycle.md#L7) grants standing authority for auto-merge and repository settings and names Claude tooling. Transferring this wholesale would change authority. Neither a skill installation nor a Codex command-prefix rule is a substitute for explicit scope.

## Guide review

The [guide](../guides/codex-customization-guide.md) is a useful dated reference, incomplete as an operating guide. Its November 12 header distinguishes CLI 0.163.0 checks from documentation through 0.167.2. Installed CLI 0.172.0 reported hooks enabled and omit_skill_descriptions false. The [version comparison](../../build/cc_guide/cli_versions.py) is advisory, compares major and minor only and cannot detect a changed documentation claim.

| Guide area | Assessment against official sources on the audit date |
|---|---|
| §§1–3, especially lines 18, 130 and 141 | Correct personal and project paths, symlinks, explicit invocation, policy and budget numbers. Description-driven routing is version-sensitive. [Build skills](https://learn.chatgpt.com/docs/build-skills) documents names and locations by default starting with CLI 0.176.0. Descriptions remain required and useful in the picker. The feature switch can restore them. This desktop catalog also lacked descriptions. That observation does not establish the CLI default here. |
| §§4–5 and repository application | Correct distinction between built-in commands and skills. [CLI commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli) makes the agent command center a session interface. Test role availability by dispatch. [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) supports the three required fields and permission inheritance. Line 658 oversimplifies model resolution. An explicit selection or agent defaults can precede the parent model as §5 already explains. |
| §6 | [Instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md) supports the startup ancestry and combined budget description. Keep the global-file boundary qualified given [the existing observation](../deferred_items.md#L5416). [Execution rules](https://learn.chatgpt.com/docs/agent-configuration/rules) govern commands. Supply a concrete mapping for each Markdown rule. |
| §7 | [Hooks](https://learn.chatgpt.com/docs/hooks) supports the trust, event and patch cautions. Add dispatch coverage, uncovered paths, project-specific setup and failure tests. A trusted handler can fail while the tool proceeds. |
| §8 and repository application | Separate dated pricing, model lists and client menus from durable repo guidance. Explain selective installs, missing links, role limitations and the project-only Claude assets. Link to current product references. |

The audit focused on local integration. It did not recertify every price, cloud feature, command or example, exercise writes through a reviewer, run a paid comparison, or test third-party projects. Local observations cover this session and the named CLI. The upstream manual covers newer releases too. See the [design](../codex-integration.md) for acceptance tests that distinguish these claims.
