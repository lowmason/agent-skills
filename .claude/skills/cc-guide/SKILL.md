---
name: cc-guide
description: >
  Use when acting on what this repo's Claude Code drift check reports about
  specs/guides/claude-code-customization-guide.md: "move the reference
  release", "triage the changelog", "verify these guide sections", "audit a
  group", "review the stale citations", "run the probes", or a check summary
  that names a move due, releases untriaged, ADVANCES waiting or guard probes
  due.
argument-hint: 'move [<release>] | triage | verify <ids> | audit [<group>] | files [<paths>] | probes'
disable-model-invocation: true
# cc-guide: skills.frontmatter skills.arguments subagents.isolation @2.1.332
---

# /cc-guide

Acts on what `check` reports for `specs/guides/claude-code-customization-guide.md`, the guide. The guide describes one Claude Code release, the reference release; `move` brings it up to a newer one and holds all the heavy work (the upkeep design is `specs/completed/claude-code-upkeep-model.md`). Each mode but `probes` builds packets, dispatches the `cc-guide-verifier` agent on them, and settles every report with a script before anything is applied. The design is `specs/completed/claude-code-drift-automation-spec.md`, R8, and R10 for `probes`; `references/formats.md` holds the packet layout and the report formats.

`cli.py` below stands for `uv run python build/cc_guide/cli.py`, run from the repo root.

## Ground rules

- Nothing is committed. Corrections, bookkeeping and stamps stay in the working tree for the owner to review as a diff.
- Run in a worktree on its own branch, cut from current `main`, never in the shared checkout: every mode can edit the guide, `build/cc_guide/baseline.json` and citing files. The commands read the working tree.
- Packets live under `~/.cache/agent-skills/cc-guide/packets/` and hold docs text: copy nothing from them into the repo. Quotes go only into the report to the owner.
- Never paste a packet into a dispatch prompt; name its directory, and the verifier reads it.
- State the number of verifiers before dispatching. Above 6, ask the owner first or take a subset.
- Outside `probes`, apply only what settle lists as a correction or a contradiction, and never an owner's-call item. Edit only the guide in verify and audit, and in files only the reviewed file or a file its packet's `covered` names. Two follow-ons belong to the same fix: removing or narrowing the `[[exception]]` it resolves in `build/cc_guide/conformance.toml` (After any mode), and, for a canonical agent or command, regenerating `runtimes/` with `uv run --with pyyaml python build/sync_runtime_assets.py`. A fix that would reach any other file is the owner's call.
- Outside `probes`, a listed item you leave for the owner, because it needs a decision or would reach another file, holds its section or file: run `cli.py settle <packet> --hold <section or file>`, and run the commands it prints in place of the first ones.
- In files, a contradiction that `build/cc_guide/conformance.toml` records as a `deviation` for that file and statement is the owner's standing decision: leave it as it is, and it holds nothing. One the register records as a `gap` is still open, so it holds the file. A deviation covers only the statement its `guide` line names; any other contradiction in the file is handled as if no entry named it.

## Pick the mode

The typed words arrive on the ARGUMENTS line: `move [<release>]`, `triage`, `verify <ids>`, `audit [<group>]`, `files [<paths>]` or `probes`. With none, run `cli.py check --worktree` and offer the mode its due items call for: `move` when the move is due, `triage` when triage is due, `probes` when guard probes are due. Between moves, run `verify` and `files` only for the sections and files of a guard probe's DIVERGES row.

## Dispatch, save, settle

Every mode handles each packet the same way:

1. Dispatch the Agent tool with subagent type `cc-guide-verifier`, `model: sonnet` (the verifier's own pin, which the dispatch must name), and the prompt `Mode: <mode>. Packet: <absolute packet directory>. Read its index.json first, then follow your contract and return only the report.` Dispatch several packets in one message, so they run in parallel.
2. Save the verifier's reply, unchanged, as `report.md` in its packet directory, with the Write tool.
3. Run `cli.py settle <packet directory>`. Exit 0: every row parsed, every quote was found, and nothing was discarded or left out. Exit 1: settle failed something safe; read its UNSURE, unverified, unparseable and left-out lines. Exit 2: a setup error to fix before going on. What settle held or discarded stands: never edit `report.md`, ask the verifier to reword a row, or read settle's code to get past it. Report it to the owner; the next run takes it up again.
4. Run the commands settle prints, in the order it prints them and one at a time, never in a parallel batch: each `baseline` command rewrites `build/cc_guide/baseline.json`, so two at once can lose a write. Each `rebaseline` ends with `--head`, the packet's head. When one refuses because the latest fetch is at another release (a session start or another `check` refetched the docs), skip it, run the rest, and tell the owner: the next `check` compares those blocks again. Never drop `--head` to get past the refusal.

## triage

Weekly triage between moves reads the new releases, records the sections they touch as pending for the move, and collects `ADVANCES` lines. It verifies nothing.

1. Run `cli.py check --worktree`. Exit 2 is an error to fix first.
2. Run `cli.py packets --triage`. "nothing to triage" ends the mode. Above 20 releases after the triage cursor, it refuses and names the `--through` of the first range of 20: build that one.
3. Dispatch one verifier, about \$0.05–0.20, then save and settle.
4. Run settle's commands. They end with `baseline triaged --from <triage packet directory>`, which moves the triage cursor, adds each tracked section a TOUCHES or UNSURE row named to the pending list, and stores the surviving `ADVANCES` rows. A reference-only section that a row named is listed and waits for its group's audit.
5. Settle's `owner:` lines go to the owner. The cursor stops below the oldest release one names.
6. A ranged triage's settle ends with `next range`. Once its commands have run, build that range the same way.
7. Report the new `ADVANCES` lines to the owner, one line each. They never edit a file.

## move [<release>]

One move brings the guide and the citing files from the reference release to the target release, the changelog head unless the owner names one, and leaves one diff. Run it when `check` reports the move due, or when the owner asks. Do the steps in order, each one by its own mode's rules.

1. Run `cli.py check --worktree`. Exit 2 is an error to fix first. Note the reference release, the target and the `ADVANCES` lines. Read the pending IDs from the `pending` key of `build/cc_guide/baseline.json` (read-only; never edit that file by hand).
2. Triage up to the target as the `triage` mode does, with `cli.py packets --triage --blocks`, which adds the changed docs blocks. Take the ranges of 20 in order.
3. Verify the pending sections as the `verify` mode does, with `cli.py packets --verify` and no IDs, which takes them. The ask-above-6 rule applies. A section the verify holds stays pending for the next move.
4. Run the files pass on the stale files as the `files` mode does, with `cli.py packets --files`.
5. Audit the next group in rotation as the `audit` mode does, with `cli.py packets --audit`.
6. Run the other probes as the `probes` mode does, with `cli.py probes --claude <path> --move` on the binary the owner names.
7. Run `codex --version`. When its major.minor is newer than the `cli-stamp` line of `specs/guides/codex-customization-guide.md`, refresh that guide by hand against the Codex docs and changelog, in this worktree, and update its stamp line with its header. This step has no packets, verifier or settle. Edit no other guide: the agy guide is frozen.
8. List every `ADVANCES` line that `check` reports, one line each, for the owner's decision. Edit no file for them.
9. Run `cli.py baseline move --to <target>`, with `--hold <ids>` for a section you leave for the owner, then `cli.py baseline stamp`, `cli.py lint` and `check_conformance.py`. It sets the reference release to the target even when sections are held: the stamp line names them, and they stay pending.

## verify <ids>

1. Run `cli.py check --worktree`, unless a triage in this run just did.
2. Run `cli.py packets --verify <ids>`. It writes one packet per group, about \$0.30–1 each.
3. Dispatch, save and settle each.
4. Apply each correction settle lists to the guide in the working tree, checking it against its quote. Write a short common word unformatted: a backticked span of 3 to 60 characters that `STOP_TERMS` (`build/cc_guide/guide.py`) does not list becomes a watch term, matched as a substring of each docs block, so a backticked `none` makes every block with "nonessential" due. If such a term is needed, ask the owner for an `exclude_terms` entry in `build/cc_guide/manifest.toml`. Then run settle's commands: `accept --substantive` only for the sections whose text you changed (lint names any you missed), then rebaseline, advance, stamp, lint and `check_conformance.py`.

## audit [<group>]

As verify, from `cli.py check --worktree` and then `cli.py packets --audit [<group>]`: no group means the next group in rotation (`check`'s `audit: next at the move:` line), and packets never refuses on a timer. It costs about \$2.50–5.30. Settle's commands put `baseline audited <group> --to <head>`, at the packet's head release, where verify's put advance, and `stamp`, lint and `check_conformance.py` still follow it.

## files [<paths>]

1. Run `cli.py packets --files [<paths>]`: no paths means the stale backlog. It writes one packet per file; dispatch them in batches under the ask-above-6 rule.
2. For each, settle, then fix each contradiction it lists, in the file its row names: the reviewed file or one its packet's `covered` names, and run its commands. `baseline cite <file>` runs only for a file settle does not hold: settle again with `--hold <file>` before running anything when you leave a contradiction for the owner. Lint and `check_conformance.py` run either way. A held file stays in the backlog.
3. A not-covered row is the owner's call, and may be a coverage gap the guide could gain (spec R4.3). While a file's report has a not-covered row the owner has not ruled on (a guide addition, a register entry or no action), settle again with `--hold <file>` and skip its `baseline cite`: a verifier can rate a statement not covered where it missed drift, and a restamp hides that until the section next changes. Cite the file once the owner has ruled on each such row. A not-covered row on the line of the file's own `cc-guide:` comment is ruled none (owner class ruling, 2026-11-17), so it holds nothing.

## probes

Live probes check behaviour the guide states before the docs change (spec R10). Each one is a short `claude -p` run that spends tokens, so they run only in this mode or by the owner's hand, never from the session-start hook.

1. Run `cli.py binaries` and ask the owner which binary to probe. `probes` takes no default, since with several versions installed a default would probe the wrong one (spec Decision 15).
2. Check the checkout that the installed agents and guard come from. `guard-liveness` and `agent-model-pins` load user settings, so they run the files under `~/.claude/`, which link into the shared checkout and not into this worktree. Run `readlink ~/.claude/agents/explore.md`; the checkout is the folder that holds the `agents/` directory its path names, not `agents/` itself. Then run `git -C <that checkout> branch --show-current` and `git -C <that checkout> status --short -- agents hooks`. If the branch is not `main` or the status prints anything, stop and ask the owner: a row would describe other agents than the ones on `main`.
3. Take the count from the `guards:` line of `cli.py check --worktree`: the guard probes due for the binary. `--move` runs the other probes, and only the `move` mode passes it. `--only <ids>` names others, and then the count is the ids named. `--force` runs every `[[probe]]` in `build/cc_guide/manifest.toml`, and then the count is all of them. State the count and its cost before the run: a live probe costs about \$0.05–0.30. Then run `cli.py probes --claude <path>`, which runs the guard probes that have no PASS row for that binary's version. A binary older than the newest cached changelog release is refused; pass `--allow-old` only on the owner's word, and each row records it. Exit 1 means at least one probe DIVERGED or ERRORed; read the rows. Exit 2 is a setup error to fix first.
4. Each probe appends one row to `build/cc_guide/PROBES.md`, uncommitted, and keeps its raw output under `~/.cache/agent-skills/cc-guide/probes/`. `agent-model-pins` also leaves its session under `~/.claude/projects/`, since it reads effort from the transcripts. That output holds home paths and session ids: copy nothing from it into the repo. The row's Flags cell holds `--allow-old` when used, then the name of each `ANTHROPIC_DEFAULT_OPUS_MODEL`, `_SONNET_MODEL`, `_HAIKU_MODEL` and `_FABLE_MODEL` remap that the shell had set, never its value. Read an `agent-model-pins` DIVERGES against those names before you treat it as drift: a remap that points an alias outside its model family fails correct pins.
5. A DIVERGES row is handled like a TOUCHES row: the probe's `[[probe]]` entry in `build/cc_guide/manifest.toml` names its sections and files. Run the `verify <ids>` mode on those sections and the `files [<paths>]` mode on those files. For a guard probe, do it now, between moves: it is a safety behavior. An ERROR row says nothing about the behaviour: read its raw output, then report it to the owner. DIVERGES and ERROR stay due until a later PASS.

## After any mode

- Outside `probes`, a correction that resolves a conformance gap removes its `[[exception]]` from `build/cc_guide/conformance.toml`, or narrows its `artifacts`, in the same change; `check_conformance.py` must pass.
- Report to the owner: the working-tree diff, split into fact corrections and owner's-call items; what settle held or left unverified; any `rebaseline` that refused because a later fetch moved the docs; the B and C items; the `ADVANCES` lines; and, outside `probes`, lint's `STALE` lines for each section whose `changed` moved.
