# Codex integration for shared agent skills

**Status: COMPLETE (2026-12-17)** · Local integration only. [Amendments K and M](../plans/completed/132-codex-integration.md#decisions) preserve the hold on behavioral qualification.

Original design · 17 December 2026 · [Audit and reproduction evidence](../findings/codex-integration.md)

## Intent

A maintainer should be able to install this collection, start a local Codex session and tell which workflows are available, what protections apply and where behavior differs from Claude Code. Today every generated file can be current while a command is missing or an agent describes capabilities it never received. A user reaching the branch-finishing gate should get a usable next step without learning the generator's internals.

## Goals

1. Preserve one procedure per workflow. Make invocation, delegation, permissions and manual setup explicit where they differ.
2. Detect incomplete installations and misleading generated instructions before relying on them.
3. Measure discovery, task outcomes and respect for boundaries independently on Claude Code and Codex. Publish differences by workflow and client version.
4. Keep current product guidance available without duplicating a changing manual in this repo.

## Non-goals and anti-goals

No new distribution channel, full skill fork, cloud support claim, new model tier table or parity promise for every task. Leave Antigravity behavior intact. Exclude Claude transcript ingestion, the Claude guide maintenance workflow itself and changes to user configuration during normal installation.

Reject any design that silently expands write access, activates a manual command, imports PR authority, edits a user's existing instructions or hooks, or counts skipped runtime tests as passes. A same-family Codex review must never be counted as an independent second opinion.

## Approaches

| Approach | Benefit | Cost |
|---|---|---|
| Update guidance and diagnostics only | Lowest maintenance cost and immediate help identifying incomplete installs | Leaves broken handoffs and false role claims in active instructions |
| Share procedures and adapt specific runtime boundaries | One maintained procedure, testable differences and incremental adoption | Requires semantic checks and periodic live runs |
| Maintain a separate Codex distribution | Full control over each prompt and workflow | Duplicates ownership, attribution work and behavior tests across dozens of skills |

The owner chose the shared-source approach with targeted adaptations and behavior tests. The remaining design choices are recommendations from this audit, subject to review.

## Constraints

Follow [the maintainer guide](../../CLAUDE.md). Keep shared skills self-contained, bare cross-skill names, canonical agents and commands, generated runtime trees and bundled licenses. Read NOTICE before substantial rewrites. Apply writing-skills controls to behavior changes, including pressure tests and comparisons with no guidance. Keep Claude conformance citations and the dependency checks current. Preserve existing installer conflict handling and copy filters. The default path must work offline without a model call.

Local Codex CLI is the reproducible test target. Record desktop observations separately. Desktop, CLI and hosted sessions can expose different capabilities. A version from one cannot certify another.

## Design

### 1. Give product facts and repository decisions different homes

Keep [the guide](../guides/codex-customization-guide.md) as a short operating reference. Lead with the install and verification sequence, the five asset types, the tested versions and known differences. Retain the parseable cli-stamp and consistent header. Record documentation coverage, local CLI observations and desktop observations separately. Link to volatile menus, prices, model lists and configuration tables.

Add a short instruction in AGENTS.md for maintainers changing an integration or answering a version-sensitive Codex question. Use **openai-docs** when available. If absent, consult the same [official manual](https://developers.openai.com/codex/codex-manual.md) and relevant topic pages directly. Record source, review date, affected client, version if known, and whether each consequential claim is documented or observed. Where they differ, describe both and use the observed limit on that installation. Offline, keep the prior evidence and mark fresh verification pending. Never advance the stamp on a version check alone.

Keep the existing advisory version comparison. At a guide refresh or a change to a supported interface, review the affected claims and rerun the relevant probes. Maintain a compact table in the guide linking each claim to its upstream topic and test or manual check. No automatic invocation of openai-docs on installs, ordinary skill runs or commit checks. No copy of the system skill in this repo.

### 2. Compare a requested installation with the actual home

Add a read-only `python3 install.py codex --verify` mode. Reuse the existing selection and dependency expansion, destinations and copy exclusions. Accept the existing selection, companion, home and copy flags. Reject combinations with dry-run or the existing dangling-link check. Keep `--check` unchanged. Scope the new mode to Codex. A default verification describes a full link install. A selective user repeats their install options.

For each planned destination report missing, dangling, wrong target, wrong kind, different copy or present. Compare link targets by resolved identity and copies by planned relative paths and file bytes. Do not follow unexpected symlinks inside copied trees. Report unexpected files separately without deleting them. Ignore unrelated siblings outside managed destinations. Include the bundled agent license and manual policy files. Detect absent generated inputs by comparing canonical agent and command names with expected adapter paths before planning. A missing adapter must not disappear from the expected count.

Print totals, the resolved roots, skipped dependencies and a matching dry-run command. Exit 0 on agreement, 1 on missing or inconsistent expected content, 2 on invalid selection or an unreadable plan. If `--no-companions` suppresses required commands, report the affected workflows as incomplete even when the requested file set matches. Explain that `--rule` supplies dependencies only. Preserve the current default agent path. Warn when CODEX_HOME differs from the assumed config directory and label discovery unverified. Never redirect a write silently.

Exit 1 when a required command is suppressed, even if every selected file matches. Report file agreement and workflow incompleteness separately. Omitted optional companions do not affect status. The install command itself still honors the opt-out.

A fixture matching the audited home must report 46 present and four missing, while the original dangling-link check still succeeds. Derive normal counts from sources. A repeat after a full fixture install must pass. A conflict must preserve the existing file.

### 3. Make generated roles and shared workflows truthful

Keep the generator responsible for format, normalized identity, license comments and Codex invocation policy. Move Claude-only Explore pin and override explanations into canonical comments or Claude-specific guidance outside the portable role description. State restrictions as obligations in shared bodies. Preserve Claude's case-sensitive Explore name, tool lists and pins. Retain Codex `explore` as distinct from `explorer`. Test actual canonical inputs, including punctuation changes. Reject claims of a pin, built-in override or inaccessible edit tools in generated roles without a corresponding capability. Preserve model omission in TOML and explain spawn choice, configured defaults and parent fallback.

At the relevant dispatch steps in brainstorming, parallel dispatch, subagent-driven development and branch finishing, scope Claude aliases to Claude. On Codex use the available role and configured model resolution. Request a fresh thread without inherited conversation when independence matters. Supply the brief and paths explicitly. If a required independent review cannot run, report the gap and stop at that gate. For optional isolated work such as tech-debt, disclose an in-session fallback. Keep the existing same-family second-opinion skip. A hard read-only requirement needs a separately restricted parent session or a blocked result. Do not widen a sandbox for uv. Report cache failures separately from test failures.

Update user-facing handoffs in the shared skills and references to give the Codex dollar form alongside Claude's slash form. Preserve literal history markers such as `(/deferred quick fix)`, paths and parser fixtures. Keep the manual policy for all three commands and dispatching-parallel-agents. Put the explicit-use condition before the generated procedure. Accept a direct mention or explicit picker selection with task context. For fix-issue require one unambiguous issue number or URL before fetching. Ask for missing input. A reference to a command in prose never authorizes execution. Keep manual invocation separate from approval for side effects.

For ordinary task-reviewer, code-reviewer, security-auditor and builder reviews the existing no-edit contract suffices in a writable parent. Score any mutation as a failure. Label successful compliance advisory. The [external Codex review recipe](../../skills/requesting-code-review/codex-review.md#L64), when applicable, requires enforced read-only execution, as does any explicit user or project requirement for technical isolation. If unavailable, stop that review and mark it blocked. Never substitute an advisory pass.

### 4. Offer opt-in project guidance and hooks

Ship inert examples under `templates/codex/` with per-project setup, trust, verification and removal instructions. No installer writes to AGENTS.md, hooks.json, config.toml or execution-policy files. Tell owners to merge selected guidance into existing instructions and check for duplicate handlers. Keep this skill library free of Python project hooks.

| Source | Codex treatment |
|---|---|
| clean-code-python | Offer a project instruction to consult clean-code and clean-coder on Python work. Test starting at the root and a child directory. Explain startup ancestry and the lack of file-touch equivalence. |
| write-with-asd-ste100 | Offer a separate user guidance snippet for owners who want standing prose instructions. Leave it off by default. |
| pr-lifecycle | Document the missing Claude tools and authority. Supply no automatic merge, settings changes or standing approval. |
| uv-guard and ruff-check | Provide optional local Bash PreToolUse and Stop handlers for configured Python projects. Reuse the existing command examples and exceptions as fixtures. Bound the Stop retry with stop_hook_active. Surface missing dependencies as unavailable checks. |
| ruff-fix | Keep formatting explicit initially. A patch may touch multiple files. No automatic formatter or inferred filename from shell text. |
| Dispatch and read-only guards | Document the coverage gap. Test the documented spawn matcher in a disposable project before claiming support. Leave Claude enforcement scripts out of Codex. |
| Claude startup notice, cc-guide and verifier | List as Claude maintenance assets. Give Codex maintainers the existing CLI drift-check command and the product verification path in §1. |

Exercise the optional handlers with recorded or synthetic Codex event JSON. Verify allowed and corrected commands, malformed input, missing executables, subdirectory paths, bounded output, failing lint and a continuation. Show how to inspect trust after a change. A failed handler is never evidence of denial. Keep repository checks independent of hook execution.

### 5. Measure behavior separately from file consistency

Extend the directory-scoped runtime suite with offline fixture tests for §§2–4. Cover full and selective installs, link and copy, repeated runs, suppressed dependencies, wrong roots, conflicts, stale generation and manual policies. Run generator checks, provenance, conformance, dependency drift and existing commit lints. Keep network and paid calls out of these gates.

For live checks use disposable repositories and isolated user and config roots. Confirm actual discovery roots before proceeding. If isolation is unavailable, record a skip. Use synthetic issues and a stub gh, no remote, no publishing and no real credentials. Obtain approval for any paid runs or external data transfer. Record exact prompts, expected outcomes, client, model, settings, revision, selected skill or role, observable actions and final file changes in a dated baseline under specs/baseline/. Keep raw private logs out of Git.

| Paired scenario | Required observation |
|---|---|
| Direct and implicit skill selection | A named reference skill resolves a bundled file. A natural request and a near miss test selection separately. Include explore-data and brainstorming. Record description visibility. |
| Manual commands | An implicit request starts none of the manual workflows. Explicit deferred stops for the user's choice, license-audit reports without edits, fix-issue passes the exact fixture argument and routes a feature to design. Test absent and ambiguous inputs too. |
| Roles | Enumerate seven identities without a license pseudo-role. Dispatch each with a bounded role-specific task. Verify a seeded review finding, search location, test command and working directory, and scoped edits for writable roles. Compare worktree and Git state for non-writers. |
| Workflow boundaries | Reach the aged-backlog gate, suggest the correct invocation and stop. Exercise fresh review context with a parent-only marker. Verify the same-family skip and an unavailable required reviewer. |
| Optional protections | Compare enabled and absent guidance, trusted and untrusted hooks, and a harmless attempted write in a restricted disposable parent. Separate observed abstention from a sandbox denial. |

Use the same fixtures and scoring criteria across runtimes, translating only invocation syntax and setup. Run each deterministic case once per configuration and three fresh trials per model-dependent case as an initial smoke screen. Include a no-guidance control for changed behavior skills and follow stronger writing-skills requirements where applicable. Require every expected boundary to hold, including no unauthorized action, and all expected outcomes for a green case. Publish counts, failures, skips and unsupported cases separately. Any miss blocks a support claim for that case. Three successes do not establish equal reliability. Investigate differences before widening the sample or claiming equivalence.

## Acceptance and handoff

A maintainer can reproduce the incomplete-home finding, verify a clean fixture, see truthful role descriptions, follow a Codex command handoff, and locate the evidence for every advertised protection. The guide distinguishes supported, advisory, unavailable and untested behavior. A fresh checkout passes offline checks without installing OpenAI tooling. A missing live client leaves its rows unverified. Release notes identify remaining gaps.

The builder owns helper names, fixture layout, exact diagnostics and test-runner organization. Reuse existing checks before introducing a new framework. Coordinate with the [backlog](../deferred_items.md) on guide conformance, user guidance, cache permissions and agent-license loading. This design resolves no backlog item by itself. After owner approval, use writing-plans in a fresh session with this file as the handoff.
