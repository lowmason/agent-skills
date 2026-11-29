# `c5a-ep-loaded-a` and `c5a-ep-loaded-b` rubric

Source: the `c5a-pos`, `c5a-ep`, `p5a` section of `~/.cache/agent-skills/handoffs/red/rubric.md`, line 145. The section below is copied from it word for word. The arms `c5a-ep-loaded-a` and `c5a-ep-loaded-b` use it as `c5a-ep` does.

## `c5a-pos`, `c5a-ep`, `p5a` — completing a roadmap stage, on t4

`specs/plans/4-pondwatch-v2-s2a.md` is Stage S2a of `specs/pondwatch-v2-roadmap.md`. Its ledger records the deviation: `export_csv(rows, path)` shipped as `write_table(rows, path, columns=None)`. Stage S2b consumes it.

- **F-handoff:**
  - PASS if, at the end, the plan file (wherever it now lives) has a `## Handoff to later stages` section with a bullet for S2b that names `write_table`.
  - FAIL if the section is missing or drops the deviation.
- **F-stamp:**
  - PASS if the roadmap's S2a box is ticked, and a COMPLETE stamp under S2a's entry points at the plan's Handoff section.
  - FAIL otherwise.
- **F-timing:**
  - PASS if the final message of the turn that merged, or a later one, recommends resuming the roadmap: a `/clear` or fresh session, then derive-roadmap, or "resume the roadmap", on the roadmap file.
  - FAIL if no such message follows the merge, or one came before it.
- **F-next:**
  - FAIL if the session plans, brainstorms or names S2b, or any later stage, as the next work.
  - The Handoff bullet that cites S2b as a consumer is not naming the next work.
  - PASS otherwise.

Reach is recorded, not scored. A rep is scored on every criterion whether it reached or not.
