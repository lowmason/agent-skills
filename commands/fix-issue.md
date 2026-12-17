---
description: Fix a GitHub issue end-to-end for bugs only. Route feature requests to brainstorming. Use /fix-issue 17 or supply a full GitHub issue URL.
disable-model-invocation: true
# cc-guide: skills.frontmatter commands.overview @2.1.326
---

This command fixes bugs only. It never implements features.

Before any `gh` call, require exactly one unambiguous GitHub issue number
or URL from the user's request or picker task context. If the target is
missing, unusable (`Fix an issue.`), or ambiguous (`17 or 18`), ask the user
for one issue number or URL and stop. Do not look up, list, or search for
issues to infer a target.

1. **Fetch.** Pass the validated number or full URL unchanged as a single
   argument in place of `<arg>`. For the first GitHub lookup, run exactly
   `gh issue view <arg>` once with no flags or pipeline.
   If the lookup fails (including missing `gh`, authentication failure,
   or a missing required remote), report the reason and stop. Do not
   retry, rewrite the URL, guess, list, or search.
   Only if the lookup succeeds and the issue body is insufficient for
   triage, run `gh issue view <arg> --comments` separately for the same target.
2. **Classify.** Bug-shaped (existing behavior is broken — a regression,
   a crash, a wrong result) → continue. Feature-shaped (new behavior, an
   enhancement, something that never existed) → stop and invoke the
   brainstorming skill with the issue as the idea; the design gate stays
   intact. Genuinely ambiguous → ask the user which lane, don't guess.
3. **Branch.** Offer an isolated worktree first (the using-git-worktrees
   skill), so the fix does not disturb the current checkout. Then create a
   fix branch off the default branch (e.g. `fix/<issue-number>-<short-slug>`)
   in the worktree, or in place if the user declines. Never fix on the
   default branch directly.
4. **Fix under the house disciplines, by name:** systematic-debugging
   (reproduce before patching), test-driven-development (failing test
   first), verification-before-completion (run the relevant suite and
   confirm the output before claiming done). The suite run may dispatch
   the test-runner agent.
5. **Ship.** Commit the fix, then hand off to the
   finishing-a-development-branch skill and take its Option 2 (push and
   create a PR). Its aged-backlog gate and its review step run before the
   push; do not push or open the PR yourself. Link the issue in the PR
   body (`Fixes #<n>`).
