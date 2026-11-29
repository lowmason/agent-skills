# Model selection — choosing the tier

The signal order behind a dispatch-tier choice, and the cost reasoning that
sets the defaults.

SKILL.md § Model Selection carries what must hold on **every** dispatch: the
three tiers and their aliases, the requirement to name a model explicitly, the
`standard` default, and the review floors. Read this file alongside it before
the first dispatch of a plan.

## Why the cheapest tier is not always the cheapest choice

The cheap tier is cheaper per token by a wide margin. Rework costs time and
review effort: a result that comes back wrong needs a re-dispatch and another
review. So the two defaults in SKILL.md guard against rework, not price: erring
toward the stronger tier on a genuine toss-up, and defaulting to **standard**
when nothing clearly fires — the floor that absorbs one wrong cheap pick.

## Choosing the tier — read the signals in order; the first that fires wins

1. **Risk / subtlety** — concurrency, security, data-loss, broad blast radius,
   or debugging from symptoms → **capable**, regardless of file count or diff size.
2. **Source of the work** — the complete code is in the brief (transcription +
   testing) → **cheap**; behavior is described in prose → **standard floor**
   (prose implementers never get the cheap tier). A mutant task
   ([mutants.md](mutants.md), Terms) gets the **standard** floor even when the
   brief holds the complete code, because writing a plausible mutant is
   judgment.
3. **Spread** — 1-2 files with a clear spec → **cheap**; multiple files /
   integration / pattern-matching → **standard**; open design judgment or
   broad-codebase understanding → **capable**.

## Fable is a fix-loop rung, not a tier

Fable is not a dispatch tier: no task starts there, and not every runtime
offers `fable`. It is only the last rung of the ladder in
[fix-loop.md](fix-loop.md), for a task at **capable** whose round 4 was a
thorough attempt that still failed. Where the runtime has no `fable`, the
ladder ends at **capable**, and a task that still fails goes to adjudication.

## What an omitted model runs

An omitted model is never a tier choice, and it silently defeats SKILL.md §
Model Selection. On Claude Code a subagent's model resolves in this order: the
dispatch's `model`, then the agent's `model` pin, then
`CLAUDE_CODE_SUBAGENT_MODEL`, then your session's model. So with no dispatch
model, a model-pinned agent runs at its pin, never escalated, and any other agent
runs at `CLAUDE_CODE_SUBAGENT_MODEL` when it is set, else at your session's model
— usually the most capable and most expensive. The variable alone overrides
neither a dispatch's model nor a pin. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`
applies the variable over pins and dispatch models alike, so a tier choice has
no effect while it is set. The Codex and Gemini adapters drop the pins, so there
every omission inherits.

On Claude Code, `hooks/dispatch-model-guard.py` (the agent-skills repo's) denies
a dispatch with no model to an unpinned agent, once installed. It cannot tell
when a pinned reviewer needed escalating: that choice stays yours.
