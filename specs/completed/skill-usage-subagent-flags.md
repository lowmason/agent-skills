# Skill usage scan: count subagent loads that the description drove

Status: COMPLETE (2026-12-16), implemented by plan 131 (specs/plans/completed/131-skill-usage-subagent-flags.md). Approved by the owner, 2026-12-16. Amends the flag rule of `specs/completed/skill-usage-scan.md` (Section 1, "Decided by the owner", third bullet). Next: writing-plans.

## Intent

The scan's flag asks one question: did the skill's description make an agent load it? The first rule answered that with the main session only. That rule now favors old work over new work.

Newer repos run under `subagent-driven-development`. In them, subagents write the code and the main session writes none. A skill that a subagent loads on its own still never counts. So a repo that adopts the workflow can no longer clear a flag, and the same description looks healthy on old sessions and broken on new ones.

The fix keeps the flag's meaning: **the description did not make an agent load the skill.** A subagent's load counts when the description could have driven it. It does not count when the controller's dispatch prompt named the skill, because then the prompt chose it.

Owner's choices, 2026-12-16: the flag keeps its meaning (reading 1 of two offered), the prompt is read from the subagent's own file (approach 1 of three), and the scan reads workflow agent files as subagents everywhere in the report.

## Evidence

On 2026-12-16 the owner's real history showed the bias:
- In one repo of 137 sessions, the main session wrote no code that uses the skill's library, and subagents wrote it in 9 sessions. The skill was loaded in subagents in 4 of them. The old rule counted none.
- Across five repos, 19 sessions wrote code that uses the library, and the skill loaded in 8. Only counting the main session hid all but a few of them.
- About half of the sampled subagent files carry their own `skill_listing`. For the rest, the scan cannot show that the subagent saw the description.

## Goals

- A subagent's `dispatch` or `read` of a skill counts toward the flag when the subagent's dispatch prompt does not name that skill.
- The report keeps what the prompt-named loads show. A reader sees both counts next to each flag row.
- The report says how much of the subagent evidence is weak: subagent files with no readable prompt, and subagent files with no `skill_listing`.
- The scan reads the agent files that workflow runs write under `<session>/subagents/workflows/`, as subagent files. The first spec says subagent transcripts count, and its locate step missed this path. The effort ranking, the matrix and the footer's zero-use count then include them, so their numbers rise. Their rules do not change.

## Non-goals

- A denominator of sessions where relevant work happened. That is a per-skill signal in the expected map, a larger change with noisy signals. It stays a later option. It is not part of this change.
- A slash start counts as before: it does not count toward a flag, and a session that holds one is skipped for that skill.
- Judging whether a prompt-named load was a good brief. The scan reports the count only.
- Any change to skill text, to a subagent prompt template or to `subagent-driven-development`. A briefing fix is a different decision.

## Anti-goals

- **A flag that blames the description for a briefing choice.** A prompt-named load must never count as description-driven.
- **Credit for a load the scan cannot read.** An event whose prompt the scan cannot find must not count. Silent credit would hide a real gap.
- **Private data in the public repo.** The spec, tests and fixtures use invented repo, skill and path names. The report and the expected map stay outside every repo.

## Constraints

- Python and test rules from the repo `CLAUDE.md` and `build/CLAUDE.md` hold. The module stays stdlib only.
- The loud-failure rule of the first spec holds. A subagent file with no readable first user message raises `ScanError` that names `<path>:<line>`, unless `--lenient` is set. Under `--lenient` its events are counted as unreadable, not as credit, and the footer counts them.
- `build/CLAUDE.md` stays under 200 lines.

## Approaches

| Approach | What it does | Cost |
|---|---|---|
| **1. Read the prompt from the subagent file (picked)** | A subagent file begins with its dispatch prompt as the first user message. A load counts when that message does not name the skill. | About 30 lines. One new field on `Event`. No join between files. A subagent that never saw the description may get credit for a load it chose, and the footer counts how many files have no listing. |
| 2. Count only subagents that show a listing | A load counts only when the subagent's own `skill_listing` shows the skill as described. | Tests "saw the description" directly. About half of the subagent loads drop out, so a repo can stay flagged for a reason that is not the description. |
| 3. Join the parent's `Agent` call by `agentId` | Read the prompt from the parent's tool result. Also covers an agent that a later message continued with new instructions. | A join across two files and more failure paths. Nothing found so far shows that continued prompts matter. |

The owner picked approach 1 on 2026-12-16. The author's reason: it keeps the flag's meaning, it needs no join, and the weak evidence is visible in the footer. Approach 3 stays a later option if continued agents turn out to matter.

## Design

### The rule

An event is a `dispatch` or a `read` of a personal skill. For the flag it counts when one of these holds:
- It happened in the main session, as today.
- It happened in a subagent, and the subagent's dispatch prompt does not name the skill.

The unit stays the session. A session counts toward a repo and skill when it has at least one counting event, and the skill's state in that session is `described`. A session with a `slash` start for the skill is skipped, as today.

### What "names the skill" means

The dispatch prompt is the first user message of the subagent's own file (`<session>/subagents/*.jsonl`). The prompt names the skill when the skill's whole name appears in it. A match is bounded by a character that is not a letter, a digit, an underscore or a hyphen, so `bayes` does not match `bayesian-workflow`, and `bayesian-workflow-notes` does not match either. A case difference does not matter.

A prompt that points to the skill in other words, such as "the Bayesian skill", does not match. That is the cost of the rule and the builder does not widen it. A skill that only a task brief names is not seen either. Under `subagent-driven-development` the first message points to a brief file, so a load that the brief chose can look unprompted and clear a flag. The owner accepted this cost on 2026-12-16, and widening the match to read the brief is a deferred item.

### Where the files come from

`find_sessions` also finds the agent files under `<session>/subagents/workflows/<run>/`, which are named `agent-*.jsonl`. They are subagent files of the session that holds the `subagents` folder. The `journal.jsonl` files beside them are not transcripts, and the scan skips them by name. Today's real history holds about 3,900 workflow agent files, 243 `journal.jsonl` files, and 7,111 direct subagent files. A workflow agent's first user message has the same shape as a direct subagent's, so the same rule applies.

### Where the events come from

`extract_events` marks an event as in a subagent when its file is a subagent file or its record has `isSidechain` set. A record with `isSidechain` set inside a main file has no prompt of its own. Its events do not count for the flag. The footer counts them as unreadable.

For a subagent file, the module reads the first user message once and keeps which personal skills it names. A first user record that is metadata only (the `isMeta` flag) is skipped, and the next user message is the prompt. Each subagent event then carries `prompt_named`: true, false, or unreadable.

### The report

- Each flag row keeps its columns and gains two:
  - `subagent-driven sessions`: counted sessions whose counting events were all in subagents.
  - `prompt-named sessions`: sessions where the skill's only loads were subagent loads that the prompt named. These do not count toward the flag. The column uses the same filters as `counted sessions` (state `described`, no `slash` start), so the two columns never overlap.
- The numbers `counted sessions` and the two since-change columns use the new rule.
- The report footer gains two counts: subagent files with no readable prompt or events with no prompt, and subagent files with no `skill_listing`. Each prints a count only.
- The header and the effort ranking are unchanged.

### Where it lives

`build/skill_usage.py` (`extract_events`, `flag_rows`, `render_report`) and `build/test_skill_usage.py`, with fixtures under `build/fixtures/skill_usage/`. The retired spec gets one pointer line at its top that names this spec. `build/CLAUDE.md` is edited only if its entry for the scan states the old rule.

## The author's calls (owner can correct)

- The `prompt-named sessions` column counts sessions whose only loads of the skill were prompt-named subagent loads, with the filters of `counted sessions`. A session cannot be in both columns.
- A first user record with the `isMeta` flag is skipped when the prompt is read.
- The footer's unreadable count is two numbers, one for subagent files with no readable prompt and one for sidechain events inside main files.
- A workflow agent's file is treated exactly like a direct subagent file. Nothing separates a workflow run's agents from one another.

## Left to the builder

- The exact column names and order.
- How the module stores the prompt-named set for a subagent file.
- Whether the first user message can be a list of blocks as well as a string, and how to read each.
- Fixtures copied in shape from real subagent files, with invented names and text.

## Done when

- `uv run python build/skill_usage.py` runs over the owner's real transcripts and writes a report outside the repo.
- The `build` suite passes, with tests for each of: a main-session load, a subagent load with an unnamed prompt, a subagent load with a named prompt, a name that only contains the skill's name, a case difference, a subagent file with no readable first message (strict and `--lenient`), a sidechain record inside a main file, a workflow agent file (read and counted) and a `journal.jsonl` beside it (skipped), and a first record with the `isMeta` flag.
- Every rule above has a mutant that the tests catch.
- The owner reads the new report. A repo whose code subagents write, and whose subagents load the skill without being told, no longer shows a flag for it.
