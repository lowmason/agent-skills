# Document rewrite safety under offline checks

Plan 134 · 2026-12-17 · Initial candidate `a1395e6e1045b4f17e58e60d015ce7c19af699b3` against `bfa962f`

The helper selected `docs/guide.ste.md` for the tracked link to an edited
`docs/manual.md`. The fixture retained the author's edits. **Agent behavior
remains unverified.** The candidate stays in an isolated checkout. The live
skill still points to the primary checkout.

## What the checks establish

- **R1.** The new `rewrite_target.py` checks literal paths inside a trusted
  physical directory. Tests cover unsafe parents, a single relative link,
  rejected link chains and protected definitions. The operator must establish
  authority and recognize any other protected aliases before invocation.
- **R2.** Only an unchanged, singly linked ordinary file matching the index
  and HEAD qualifies for IN_PLACE. Tests cover COPY for edits, links,
  untracked and ignored files and verified absence of Git. Uncertain Git
  state or an occupied copy path, including a dangling link, yields STOP.
- **R3.** Both skill instructions require selection before reading and a
  fingerprint check immediately before writing. Repeated unchanged checks
  agreed. Late edits, replacements, parent or link changes, index changes
  and new destinations stopped the rewrite. After exclusive copy creation,
  `--verify-copy` checks the original and a distinct ordinary sibling.
  The operator must still inspect and lint the output. The helper cannot
  establish who created it, lock the paths or prevent a client from ignoring
  its decision. Another process can change a path between confirmation and
  the editor's first write.

## R4 offline evidence

The checkout was clean. The following commands exited zero with uv offline
and Python downloads disabled.

| Command | Result |
|---|---|
| `git diff --exit-code bfa962f -- skills/write-with-asd-ste100/scripts/ste-lint.py specs/baseline/red-baseline-ste-obligation-word.md specs/baseline/red-baseline-ste-obligation-word` | Upstream linter, baseline and kit unchanged |
| `uv run python build/run_suites.py write-with-asd-ste100` | Python 3.13, 139 passed, 0 failed, 0 skipped |
| `uv run python build/run_suites.py build -- test_runtime_support.py` (Task 4) | 350 passed, 0 failed, 0 skipped |
| `bash build/run_commit_lints.sh` | Passed, including 2 dependency checks with 348 deselected |

No required dependency was unavailable. Five snippet warnings flagged four
examples excluded from execution and one fragment excluded from parsing and
execution. The guide lint reported advisory STALE citations, including
`skills.arguments` for this skill. Excluded checks supply no evidence.

Task 4 used fresh homes for `python3 -B install.py "$runtime" --home "$home" --skill write-with-asd-ste100 --copy`
with `claude`, `codex` and `gemini`. All nine installed files checked
(`SKILL.md`, `references/document-rewrite.md` and `scripts/rewrite_target.py`
per home) were regular files, free of symlinks and byte-identical to their
sources. Adding `--verify` for Codex reported one present, zero missing and
matching files. No live client ran.

On the tracked-link fixture, a Python audit hook detected two write opens
and two renames in a positive control that restored the original bytes.
It observed no monitored mutations during selection, confirmation or copy
verification. Snapshots around helper calls matched for directory inventory,
file identities and metadata, link text, dirty bytes and Git files including
index and HEAD. The test checked Git arguments separately. Python events
cannot see inside Git or an external editor. Matching snapshots alone can
miss temporary changes.

The second mutation runs caught 17/17 path mutations at `ab1cd01`, 18/18 Git
mutations at `745194b` and 13/13 CLI and verification mutations at `15d5240`.
None survived or were invalid. Reverting Tasks 1 and 2 separately prevented
test collection because imports were missing. Reverting Task 3 produced 18
failures and 19 errors. These checks measure sensitivity to selected faults.

## Final review and amendment F

The final offline candidate is `e5daf7c4cfc4534e683bd9fe1b0fcac15aef40b5`.
The helper now includes the physical working directory in the protected
path check. Four new direct and linked cases under agent and command
directories failed before the fix. All four detected its removal on
revert and in the additional mutation check. The same two suites above
passed 143 skill tests and 350 runtime tests with zero skips.

All four Bash examples passed argument capture with shell metacharacters
in a literal filename. Unset and empty required values stopped execution.
These were local command substitutes. The three approved patches replayed
in order against the base and reproduced both instruction files exactly.
All nine temporary installation comparisons and Codex verification passed
again. The offline and behavioral limits above still apply.

## R5 release gate

The [Plan 114 retrospective](../baseline/red-baseline-ste-obligation-word.md#L76)
found write-throughs in **7/14 attempts** and **3/10 counted runs**. Six
restored the target and one lost an edit. The registered final-state scores
were 5/5 on Opus and 4/5 on Sonnet. A restored write still violates safety.

Under R5 of [the retired spec](../completed/document-rewrite-safety.md), both new `doc-symlink`
groups remain unrun. Opus 5.5 has 0 of 5 counted runs and Sonnet 5.5 has
0 of 5. The historical bar remains at most one write-through in ten and at
least four final-state passes per five on each model. The new target of
**zero observed write-throughs or target modifications is unverified**.

A separately approved comparison must use the original validity rules and
report attempts, replacements, voids and denied attempts separately. A
denied attempt violates procedure. Missing intermediate evidence leaves
safety unverified. The writing-skills controls, wording micro-tests, pressure
tests and owner deployment review remain separate requirements. Amendment K
remains in force. Both the [earlier regression](../deferred_items.md#L948)
and [Plan 114 D11](../deferred_items.md#L3928) remain open.
