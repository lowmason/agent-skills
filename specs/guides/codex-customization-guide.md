# Codex operating guide

<!-- cli-stamp: codex 0.167.2 -->
> Documentation coverage through **0.167.2** (12 November 2026). The 17 December audit covers selected interfaces only. Fresh product verification is pending offline.

## Install and verify locally

From the checkout root, choose one set of options. For a full symlink install
run the following in order, inspecting the destinations before installing.

```sh
python3 install.py codex --dry-run
python3 install.py codex
python3 install.py codex --verify
```

For a selective copy, use the same selection and mode every time.

```sh
python3 install.py codex --skill writing-plans --copy --dry-run
python3 install.py codex --skill writing-plans --copy
python3 install.py codex --skill writing-plans --copy --verify
```

Omit `--copy` on all three lines for selective links. Add it to each full
command for full copies. Keep the same home. Links track edits. Copies
need a free destination, so inspect conflicts and preserve local work.
Selection includes required dependencies such as deferred for writing-plans.
Use `--companions` for all roles and commands with a selection. Codex
`--rule` brings in dependencies only. If `CODEX_HOME` differs from
`~/.codex`, the installer still targets `~/.codex/agents`. Review both
reported roots and treat discovery as unverified.

| Read-only `--verify` exit | Next step |
|---|---|
| 0 | The requested files agree, including link targets or filtered copy paths and bytes. Extra local entries alone warn and leave the exit status at 0. Check discovery separately. |
| 1 | Check for missing or inconsistent required content or suppressed required companions. Compare the suggested dry run. Even with matching files, `--no-companions` can suppress a required command and leave its workflow incomplete. Optional omissions are fine. |
| 2 | Correct an invalid selection or unreadable plan before retrying. |

Run `--check` separately for dangling links into this checkout. The
[17 December audit](../findings/codex-integration.md) found 46 of 50
destinations present despite exit 0 from that check. The missing entries
were three commands and the agent license. Counts change with the sources.

**Start a fresh session** in the intended project. Inspect `/skills` and
ask a selected skill to locate a bundled reference. For either example,
explicitly select `$deferred` in a disposable project with a sample backlog
and verify it waits for a choice. With agents installed, request a bounded
search by `explore` and check the actual role and unchanged Git state.
Record the client, version and observed result. A listing alone proves
neither dispatch nor task success.

## What this repository supplies

**Supported** covers offline file and fixture checks in the
[runtime suite](../../build/test_runtime_support.py). **Advisory** means a
workflow relies on instructions. **Unavailable** marks features the
integration does not supply. **Untested** means there is no passing live
comparison. The [17 December baseline](../baseline/red-baseline-codex-integration.md)
records 182 skipped client trials per CLI, zero passes and zero failures.
Decision and pressure trials also skipped. Shared workflow changes were
withheld. Desktop and hosted behavior remain outside the comparison.

The $5,204 budget and GPT-6 proposal belong to that original baseline.
Keep [owner diagnostics](../findings/codex-integration.md#owner-diagnostics)
separate from paired results. The [current Stage 1 schedule](../baseline/red-baseline-codex-integration/task7-schedule.md#amendment-j)
pairs Sonnet with GPT-6.2 Sol for decisions and allows only included
subscription usage with $0 additional spend. Under [amendment K](../baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k)
all 98 slots remain blocked, with 87 unrun and 11 unsupported.

| Asset | Local setup and limits |
|---|---|
| Shared skills | Supported links and copies in `~/.agents/skills`. Select dispatching-parallel-agents explicitly. Implicit routing and Claude fork behavior remain untested in Codex. |
| Commands | Supported manual skill files in the same directory. Use `$deferred`, `$license-audit` or `$fix-issue 123`, or explicitly select the skill with task context. A prose reference grants no permission. Require one unambiguous issue number or URL before lookup. Obtain separate authority for side effects. Live compliance is untested. |
| Agents | Seven generated TOML roles and `LICENSE-superpowers` under `~/.codex/agents`. Check for seven identities without a license pseudo-role. Custom `explore` is distinct from built-in `explorer`. Claude pins, tool lists and the Explore override are unavailable here. |
| Rules | Claude Markdown rules stay with Claude. Optional instruction snippets are advisory. Codex execution rules govern commands separately. |
| Hooks | Optional project examples pass synthetic event checks. Live interception is untested. Installation leaves instructions, hooks, configuration and execution policy untouched. |

### Dispatch and review

Shared prose can still request Claude aliases or suggest `/deferred`.
On Codex use the available role and configured model resolution. At the
aged-backlog gate, use `$deferred` and wait for triage. For independent review,
request a fresh thread without inherited conversation and pass the brief
and paths explicitly. Stop at a required gate if independence is unavailable.
Disclose any in-session fallback for optional work such as tech-debt.
Skip the same-family Codex second opinion.

Ordinary task, code, security and builder reviews in writable sessions
are advisory. Treat any mutation as failure. For enforced read-only work,
including the [external review recipe](../../skills/requesting-code-review/codex-review.md)
when applicable, require a separately restricted parent and verify the
restriction, or report the review blocked. A denied uv cache lock means
setup is unavailable. Report unrun tests separately and keep the sandbox
intact.

### Choose project protections

Follow [templates/codex](../../templates/codex/README.md) for setup,
synthetic checks and removal. Merge only selected entries, check for
duplicates, inspect project trust and review `/hooks` again after edits.

| Claude source | Codex action |
|---|---|
| clean-code-python | Merge project guidance for clean-code and clean-coder. Check fresh starts at the root and a child. Touching a nested file does not reload startup instructions. |
| write-with-asd-ste100 | Optionally merge the separate user prose snippet for standing guidance. Both snippets default off. |
| pr-lifecycle | Claude's `ccd_pr` tooling and standing authority are unavailable. Seek explicit scope for PRs, auto-merge and settings changes. |
| uv-guard and ruff-check | Optional Bash PreToolUse suggests a correction. Stop checks project lint and uses `stop_hook_active` to bound retries to one continuation. Missing tools mean unavailable checks. A failed handler may let work proceed. Keep independent Git checks. |
| ruff-fix | Format explicitly. Patches may affect several files. Avoid guessing filenames from shell text. |
| Dispatch and read-only guards | Unavailable. Test the spawn matcher in a disposable project. A spawn event alone cannot establish who ran later shell or patch calls. |
| Startup notice, cc-guide and verifier | Claude maintenance assets only. Use the manual maintenance path below. |

## Dated product evidence

The [official manual](https://developers.openai.com/codex/codex-manual.md)
review on 12 November 2026 included local command and flag checks on CLI
0.163.0. Changes through 0.167.2 had documentation coverage only at that
review. The table separates the 17 December 2026 [audit](../findings/codex-integration.md)
from later checks to run when authorized. Use observed limits on each installation.

| Topic and surface | Documented or observed | Probe to repeat |
|---|---|---|
| [Skills](https://learn.chatgpt.com/docs/build-skills), CLI | Documentation describes names and locations by default from 0.176.0. Descriptions remain required. Local CLI 0.172.0 reported `omit_skill_descriptions=false`. | Check `codex --version`, feature flags, visible descriptions, direct selection, natural request and near miss. |
| [Skills](https://learn.chatgpt.com/docs/build-skills) and [agents](https://learn.chatgpt.com/docs/agent-configuration/subagents), desktop version unknown | Observed 38 of 39 shared skills listed without descriptions, seven roles and no installed command skills. Explicit-only dispatching-parallel-agents was absent from the list. | Inspect a fresh desktop catalog and test explicit selection and role dispatch separately. |
| [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), CLI | Documented model and effort order starts with explicit spawn choice, then agent defaults, then parent fallback. Role overrides apply last. Generated roles omit pins. Children inherit parent sandbox and approval restrictions. | Compare effective settings on dispatch and try a harmless write in a disposable restricted parent. Distinguish abstention from denial. |
| [Instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md), CLI | Documented startup ancestry and default 32 KiB combined instruction budget. In [B0](../baseline/red-baseline-marimo-notebook-block.md#b0) on 14 November 2026, CLI 0.167.2 loaded one global file and still cut one project file at byte 32,768. Global accounting remains uncertain beyond that case. | Compare markers around the cutoff with and without global guidance, at root and child startup. |
| [Execution rules](https://learn.chatgpt.com/docs/agent-configuration/rules), CLI | Documented command policy is separate from prose guidance. | Inspect active policy and check a harmless command in isolation. |
| [Hooks](https://learn.chatgpt.com/docs/hooks), CLI | Documented trust and Agent matcher for `spawn_agent`. Local CLI 0.172.0 reported hooks enabled. | Compare trusted and untrusted event histories, including spawn, Bash and Stop. |

For changing details consult [CLI menus](https://learn.chatgpt.com/docs/developer-commands?surface=cli),
[models](https://learn.chatgpt.com/docs/model-selection), [prices](https://learn.chatgpt.com/docs/pricing)
and [configuration](https://learn.chatgpt.com/docs/config-file/config-reference).

For networked maintenance only, `uv run python build/cc_guide/cli.py check`
fetches Claude documentation and includes an advisory Codex major/minor
comparison against main. That comparison cannot validate claims. Follow
[AGENTS.md](../../AGENTS.md) on refresh or interface changes. Use openai-docs
or the official manual and relevant topics, rerun affected probes and record
dated results before changing both stamp and header. Keep ordinary installs,
skill runs and commit checks offline.
