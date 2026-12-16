# Skill usage scan

Status: COMPLETE (2026-12-16), implemented by plan 130 (specs/plans/completed/130-skill-usage-scan.md). Approved by the owner, 2026-12-15. Origin: the missing-practices review (2026-12-11), default 5, "Usage measurement".

Amended 2026-12-16 by specs/completed/skill-usage-subagent-flags.md: the flag rule now counts a subagent load that its dispatch prompt did not name.

## Intent

Measure which personal skills load in real project work, so that two decisions rest on data:

1. **Where tuning effort goes.** A removal-arm or micro-test run costs a full suite run per skill. Usage ranks the skills that earn that cost.
2. **Which skills fail to trigger.** A skill that fits a work repo's domain but seldom loads there points to a description problem. This is the most valuable finding.

Owner's choices: this purpose (2026-12-15), and the transcript-scan approach over a logging hook (2026-12-15).

## Goals

- One command reports, for each work repo and each personal skill, how often the skill was used and when it was last used.
- The report flags each skill that the owner expects in a repo but that the repo seldom or never uses.
- The report reads the history that already exists (886 work-repo transcripts on 2026-12-15, kept 10 years by `cleanupPeriodDays: 3650`).

## Non-goals

- Pruning skills. The owner's 2026-07-30 ruling stands: personal skills are not turned off on counter evidence. The report states no "remove" advice.
- A logging hook. The transcripts already hold the data.
- An LLM judge that reads sessions to find a missed skill. Revisit only if the expected map proves too coarse.
- Plugin skills. The purpose is tuning this repo's skills. Plugin and built-in skill names are dropped from the report.
- Any change to skill text. No skill points to the tool in this spec. A pointer in `writing-skills` would be discipline text and would need its own micro-test.

## Anti-goals

- **Private data in the public repo.** The report and the expected map name work repos and session paths. Both live outside every repo. The repo holds only the script, its tests and synthetic fixtures with invented repo names. The trim spec (`specs/completed/plugin-and-skill-trim.md`) already keeps repo names out of the tree, and so does this one.
- **Test traffic counted as use.** Micro-test reps and scratch sessions inflate the counts if the scan includes them.
- **A zero read as "unused" when the skill was off.** A skill that a repo's `skillOverrides` sets to `off` cannot load there. A `name-only` skill has no description in the listing, so it seldom auto-triggers.

## Constraints

- Public repo (`.handoff/2026-12-11-missing-practices.md`, "Constraints and traps"): no usage log, transcript text or repo list in the tree.
- Python style from `CLAUDE.md`: Polars over pandas if a frame is needed, single quotes, the dev Python of `build/versions.toml`. The stdlib may be enough.
- Tests: directory-scoped, bare imports, registered in `build/suites.toml`. Write the failing test first.
- Portable repo, no OS-specific tooling (owner veto, memory `portable-repo-no-os-specific`). Use `Path.home()`, not `/Users/...`.
- The transcript format is Claude Code's, and it can change. The scan must fail loudly on a shape it does not know, not count zero.

## Approaches

| Approach | Gains | Costs |
|---|---|---|
| **A. Transcript scan (picked by the owner)** | Uses the full history at once. No hook. Sees direct file reads, which the `skillUsage` counter misses. | Depends on Claude Code's transcript format. The expected map is the owner's judgment and needs upkeep. |
| B. Logging hook | A record format the owner controls. | Starts from zero, so weeks pass before the counts mean anything. Logs what the transcripts already hold. A new owner gate and one more artifact to maintain. |
| C. Built-in reports only (`/skill-doctor`, `/usage`) | Nothing to build. | One global count, with no split by project and no direct reads. Cannot answer the triggering question. |

C stays useful as a cross-check on A's totals.

## Design

### Units

1. **Locate** (`find_sessions`): list transcript files under `~/.claude/projects/` and map each to a work repo.
2. **Extract** (`extract_events`): read one transcript and yield usage events.
3. **Expect** (`load_expectations`, `listing_state`): read the owner's expected map, and read each session's own skill listing.
4. **Report** (`render_report`): aggregate the events and write the Markdown report.

Each unit is a pure function over paths or records, so each is testable with fixtures alone. A thin CLI joins them.

### 1. Locate

- The repo comes from the `cwd` field of the transcript's records. Some transcripts carry no `cwd` (three in the first 400 checked on 2026-12-15). For those, the scan decodes the folder name, which encodes the working directory (`-Users-<user>-Projects-<repo>`). A folder name cannot tell a hyphen in a repo name from a path separator, so the decode matches against the directories that exist under the projects root.
- A worktree folder (`...-<repo>--claude-worktrees-<name>`) maps to its parent repo.
- **Included:** folders whose working directory is under the projects root (default `~/Projects`, overridable by `--projects-root`).
- **Excluded:** agent-skills itself (maintenance, not real project work), every folder whose path is under `~/.cache`, `/tmp`, `/private`, `/var` or the desktop app's scratch workspaces, and any repo the map lists under `exclude`.
- Subagent transcripts (`<session>/subagents/*.jsonl`) count, under their parent session's repo.
- **Repos gone from disk or renamed.** About 11 of some 30 repo names in work-repo transcripts no longer exist under the projects root (builder check, 2026-12-15). They stay in the report under their recorded name. The map may carry an `[aliases]` table (`old-name = 'new-name'`) that merges an old name into its successor. A transcript with no `cwd` whose folder matches no existing directory takes the remainder of the folder name after the projects-root prefix as its repo name. (Author's call.)
- The repo is the first path part under the projects root, except under `archive/`, where it is the second.

### 2. Extract

An event is `(repo, session_id, timestamp, skill, kind, in_subagent)`. The three kinds:

| Kind | What the transcript shows |
|---|---|
| `dispatch` | An assistant `tool_use` named `Skill`, `input.skill` = the skill name. |
| `slash` | A user turn whose text holds `<command-name>/<name></command-name>`, where `<name>` is a personal skill. Built-ins (`/clear`, `/model`) and this repo's commands (`/deferred`) are not skills and are dropped. |
| `read` | A `Read` tool call whose `file_path` lies inside a personal skill's directory (`SKILL.md`, a reference, a prompt file). |

- Count each tool call once. The same `Skill` call can appear on two lines of one transcript, so de-duplicate on the tool-use id.
- A skill name with a namespace (`plugin:skill`) or a name absent from the repo's `skills/` is dropped.
- A skill's directory is recognised under any install path (`~/.claude/skills/`, `~/.agents/skills/`, `~/.gemini/config/skills/`) and under any checkout's `skills/`, worktrees included.
- A line that is not valid JSON, or a `tool_use` without the fields above, raises an error that names the file and line. The scan never counts it as zero. A `--lenient` flag may skip and count such lines in the report footer.
- Unknown record types and attachment subtypes are ignored, not errors: about 40 of each exist, and new ones arrive with Claude Code releases.
- **Canary for a silent rename.** A renamed tool or field would count zero without any error. Some transcripts carry an `invoked_skills` attachment (239 of the 886 work-repo transcripts on 2026-12-15), so the canary covers only those sessions. If a session's attachment names a skill and the scan found no event for that skill in the session, the scan fails (or, under `--lenient`, reports the session in the footer). (Author's call.)

### 3. Expect

- **The expected map** is a TOML file outside every repo. Default path: `~/.config/agent-skills/skill-usage.toml`, overridable by `--map`. Its shape:

  ```toml
  exclude = ['some-scratch-repo']

  [groups.bayes-bls]
  repos = ['repo-one', 'repo-two']
  expect = ['bayesian-workflow', 'bls-data-context', 'recommend-probabilistic-model']
  ```

  Groups let the owner reuse the trim spec's project groups. A skill expected in a group is expected in each repo of the group.
- A missing map is not an error. The report then shows counts only and says that no map was found.
- **Listing state, per session (owner's decision, 2026-12-15).** Settings change over time: 15 work repos changed `off` or `name-only` overrides recently, while the counts span all history. So the scan does not read today's settings files. Each transcript carries a `skill_listing` attachment whose `content` holds the listing the session saw, one `- <name>: <description>` line per skill. For each session and personal skill, the state is one of:
  - `described`: listed with its description;
  - `name-only`: listed with no description;
  - `absent`: not in the listing (turned off, or dropped by the listing budget);
  - `unknown`: the session has no `skill_listing` attachment.
  A session with several listing attachments (one at start, more after a change) takes the state from the first one; the builder confirms this against `isInitial`.
- **Last description change.** For each personal skill, the date of the last commit that changed its `description` frontmatter, from `git log` on this repo's `skills/<name>/SKILL.md`.

### 4. Report

- The report goes to `~/.local/state/agent-skills/skill-usage/<YYYY-MM-DD>.md` by default, overridable by `--out`. The default is outside every repo.
- `--since YYYY-MM-DD` limits the window. The default is all history. The header states the window, the number of repos and sessions scanned, and the path of the map read, and the number of sessions with no `skill_listing`.
- **Section 1, flags** (first, as the most valuable finding). A flag tests the description, so only uses that come from the description count toward it (owner's decision, 2026-12-15):
  - **Counts:** a `dispatch` or a `read` in the main session (not in a subagent), in a session where the skill's state was `described`.
  - **Does not count:** a `slash` start, which the owner chose, and any subagent event, which a dispatch prompt chose. Both still appear in Section 2. Tracing why a main-session dispatch happened (for example, another skill's hand-off named it) is out of scope.
  - **Denominator:** sessions in the repo where the skill's state was `described`.
  - Each expected skill whose counted sessions in a repo fall at or below the threshold is flagged. The default threshold is zero. The row gives repo, skill, counted sessions, `described` sessions, last counted use, and the same two counts since the skill's last description change.
  - An expected skill that was never `described` in the repo is not flagged as a trigger failure. It goes in a separate list, "expected but never listed with a description here", with its most common state.
- **Section 2, effort ranking.** Personal skills ranked by the number of work-repo sessions that used them, with columns for dispatch, slash, read, subagent share, last use, and the last description change. The unit is sessions, so one session that reads 20 reference files does not outrank 20 sessions.
- **Section 3, matrix.** Repo by skill, session counts.
- **Footer.** Skills with zero use in every repo, stated as counts only, with the reminder that zero is not a prune signal. Skipped lines, if `--lenient` ran.

### Where the code lives

`build/skill_usage.py`, with `build/test_skill_usage.py` and fixtures under `build/fixtures/skill_usage/`. It runs in the existing `build` suite. `build/CLAUDE.md` gets one entry, and the root `CLAUDE.md` Commands block gets one command line:

```bash
uv run python build/skill_usage.py [--since YYYY-MM-DD] [--map PATH] [--out PATH]
```

It is not a commit lint and not a CI job. It reads the owner's home directory, which CI does not have.

## Decided by the owner

- Purpose: tuning effort and trigger failures, not pruning.
- Approach: transcript scan.
- A flag counts only main-session dispatches and reads, in sessions where the skill was listed with its description.
- Listing state comes from each session's own `skill_listing`, not from today's settings. The report shows use since each skill's last description change.

## The author's calls (owner can correct)

- Personal skills only. Plugin and built-in skills are dropped.
- agent-skills sessions are excluded, as maintenance work.
- The expected map and the report live outside every repo, at the default paths above.
- The unit of ranking is sessions, not events.
- The default flag threshold is zero sessions.

## Left to the builder

- Fixtures copied in shape (not content) from real transcripts, with invented repo names and text.
- Whether the stdlib suffices or Polars earns its place.
- The report's table layout.

## Done when

- `uv run python build/skill_usage.py` runs over the owner's real transcripts and writes a report outside the repo.
- The `build` suite passes, with tests that cover each event kind, de-duplication, the exclusion rules, an unknown transcript shape, a missing map, each listing state, the flag's counted and not-counted kinds, and the canary.
- The owner reads the first report and writes the expected map. The first run with the map is the first real result.
