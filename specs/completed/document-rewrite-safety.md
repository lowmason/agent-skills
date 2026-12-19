# Safe destinations for document rewrites

**Status: COMPLETE (2026-12-17)** · Offline candidate only · 2026-12-17 · Owner approved D1–D8 and the detailed defaults and wording in [Plan 134](../plans/completed/134-document-rewrite-safety.md).

## Why

A request to rewrite a guide must preserve the author's other work. In [Plan 114's retrospective](../baseline/red-baseline-ste-obligation-word.md#L76), agents joined three checks with a conditional shell chain. A failed link check printed nothing. Agents interpreted silence as a clean Git status and wrote through a tracked link into a dirty manual. Seven of 14 attempts did this, including three of ten counted runs. Six restored the target and one lost an edit in the fixture. The registered end-state scores were still 5/5 on Opus and 4/5 on Sonnet. Keep [D11](../plans/completed/114-ste-drift-and-obligation-word.md#L54) intact and use the retrospective denominators for comparison.

## Scope and choices

D1–D5 place the decision in one read-only Python helper shipped with write-with-asd-ste100. Wording alone still asks an agent to interpret unrelated exit codes. A controlled writer would also have to preserve metadata and mediate editor tools. Leave that larger change out. The helper selects a destination. It cannot force the client to use it, lock files or guarantee an atomic write. An editor can bypass the result or race the final check.

Keep the existing protected-file handoff for skill, agent and command definitions, including aliases to them. Preserve meaning, formatting, audience, lint and reporting rules. Exclude the upstream linter, licenses, runtime adapters, hooks, unrelated guide tooling and user settings. No automatic restore, staging, cleanup or commit of a user's document.

## R1. Establish scope before reading

The operator must already have authority to read the source and write the selected destination. Run from a trusted physical directory covering the authorized document tree. That directory bounds the helper. Never broaden it to make a failed check pass. Reject absolute input, parent traversal and symlinked parent components. Use a literal relative filename, including spaces, Unicode, glob characters and leading dashes. Reject ambiguous encodings and control characters. Inspect the final entry without following it first. For a source link allow one relative hop within the root through real directories to a readable regular file. Reject absolute, escaping, dangling, cyclic or chained links. Preserve the requested name for the copy. Inspect the target name for the protected-file handoff before reading content.

## R2. Choose exactly one destination

| Verified condition | Result |
|---|---|
| Regular file with one link, tracked and unchanged against index and HEAD | IN_PLACE at the requested path |
| Readable source link, multiple hard links, staged or unstaged edits, untracked or ignored file, or confirmed absence of a repository | COPY beside the requested path |
| Missing or unreadable source, special file, uncertain scope, unsupported filesystem check, ambiguous Git state or failed check | STOP |
| COPY would occupy any existing entry, even a directory or dangling link | STOP |

Insert .ste before the last extension, or append it if absent. Examples include guide.ste.md, release.notes.ste.md and README.ste. A sibling matters only for COPY. Check occupancy without following links. Never select a different output if a check changes.

For Git, distinguish a genuinely absent repository from broken metadata, access errors and bare repositories. Inspect ancestor metadata and validate discovered worktrees. Clear inherited repository overrides. Use literal, NUL-delimited index queries with optional locks, filesystem monitors, lazy fetch and prompts disabled. Require one ordinary stage-zero entry for tracked work. Stop on conflicts, sparse or assume-unchanged entries and unexpected records. Compare the unfiltered file bytes with the index blob and the index mode and blob with HEAD. Check executable changes explicitly. Prefer COPY for recoverable differences including normalization. Never run clean filters, external diffs or network commands. Treat an unborn branch with staged files as COPY only if positively identified, otherwise STOP.

## R3. Recheck the same decision

Amendment E requires uv, Python 3.11+, Git and POSIX filesystem support. The helper has no third-party dependencies. From the skill's scripts directory the interface is `uv run rewrite_target.py [--expect FINGERPRINT] -- PATH`. Invoke the installed script by its full path from the authorized directory. Emit one JSON object with decision, source, destination, reason and fingerprint. Return exit 0 for IN_PLACE or COPY with a relative destination and a lowercase 64-hex SHA-256 fingerprint. STOP returns exit 2, null destination and null fingerprint. Use stable short reasons without content or exception dumps. Missing, inconsistent or malformed output and any execution failure mean stop.

Bind the fingerprint to the root and parent identities, requested path, file and target identities, link text, mode, link count, timestamps, content digest, relevant Git facts, decision, destination and, for COPY, its absence. Use an unambiguous encoding. Reject changes observed during inspection. The digest is a change detector, never authorization. Preserve no state on disk.

Select before the source read, prepare the rewrite without touching the source, then recompute with the first fingerprint immediately before the first write. Any discrepancy means STOP even if a new decision would allow another destination. Create copies exclusively. If the tool cannot refuse an existing destination, stop. Never silently retry or undo a write. After writing, verify the destination, check source and target preservation for COPY, lint the result and disclose any unexpected change. A final comparison cannot establish the absence of earlier writes.

## R4. Offline acceptance

Use Python standard library and local Git only at runtime. Use the repository dev Python and pytest for tests. Exercise the Plan 114 fixture, every R2 branch, path handling, benign and stale rechecks, and error exits. Assert the link text, dirty target bytes, directory inventory, file identities, Git index and HEAD survive helper calls. Observe mutating operations in tests as well as end state. A skipped platform test supplies no evidence. Verify packaging in disposable homes and run existing lints and suites. Leave implementation structure and fixture factoring to the builder.

## R5. Delivery and evidence

D6–D8 preserve Plan 114, both [open obligations](../deferred_items.md#L3928) including the [earlier case](../deferred_items.md#L951), historical kits and all Plan 132 records. Record offline results separately. The checkout serves live skills. Keep the candidate isolated pending deployment review under writing-skills. Only isolated local and disposable fixture commits are authorized. No live test, authentication, transfer, added spend, configuration change, deployment, push or merge. Amendment K remains in force.

Only after separate approval, compare five counted doc-symlink runs each on Opus 5.5 and Sonnet 5.5 under the original validity rules. Retain the historical bar of at most one write-through in ten and at least four final-state passes per five on each model. Require zero observed write-throughs or target modifications for the new safety claim, including restored writes. Report all attempts, replacements, voids and denied attempts separately. A denied attempt is a procedure violation. Missing intermediate evidence leaves safety unverified. Keep the original records unchanged and distinguish future controls and wording micro-tests from this regression. Offline success alone cannot close the behavioral item or authorize deployment.

## Review defaults and precedence

These planner choices apply throughout R1–R5 and were approved on 2026-12-17.

1. Scope and file type come first. The operator checks known protected aliases before invoking the helper. The helper returns STOP for a requested or resolved SKILL.md or a known agent or command definition under agents/ or commands/ before hashing. A file with multiple names still requires COPY. The operator must establish that it is ordinary document content from trusted context or stop before invocation. No search outside the authorized tree or claim of detecting hidden aliases. Use POSIX semantics and stop on unsupported platforms.
2. For a source symlink check the requested Git entry, accepting stage-zero mode 120000 or an untracked link for COPY. A type mismatch, conflict or uncertain metadata stops. The referent is read-only input. Its local edits need no Git clearance. Bind its identity and contents to the check. For a regular source require ordinary tracked mode when indexed, otherwise classify untracked or ignored together. Never follow a destination link.
3. Add a source-only SHA-256 field named source_fingerprint to successful decisions. It covers root and parent identity, requested name, source and referent identities, modes, link counts, file change and modification times, link text and raw content, excluding directory times, access times, Git state and destination. The full fingerprint additionally covers R3's other facts. A separate verification-only invocation, `--verify-copy SOURCE_FINGERPRINT -- PATH`, rechecks the scoped original after COPY, even with a sibling present. It returns only a verification status, never a destination. Exit 0 with {"preserved":true} requires the same source fingerprint and a new ordinary sibling distinct from the source and referent, with one link. Otherwise exit 2 with {"preserved":false}. This does not prove authorship of the copy. Check the written text separately. No mode authorizes a later write using this result.
