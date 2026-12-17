# Plan layout

Read this before you write a plan's first line. A plan has two readers. Your
human partner approves the review surface: the `## Outline`, the
`## Open for plan review` items, `## Decisions` and any copy patch. They
spot-check the task bodies and do not approve them line by line. Implementers
and reviewers work from the task bodies, which stay agent-facing.

## Contents

- Plan Document Header
- The Outline
- Open Items
- Copy Patches
- Task Structure

## Plan Document Header

The fences in this file show the layout. The plan file itself is plain
Markdown, with no fence around it.

**Every plan MUST start with this header:**

```markdown
# [Feature Name] Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about approach]

**Tech Stack:** [Key technologies/libraries]

**Spec:** [Path to the spec or design doc this plan implements, or `none`. The plan argues from the spec, so executors read both.]

## Outline

1. [What changes, in words your human partner can judge]  (Tasks 1-2)
   Check: [how they see that it worked, with no code to read]
   Needs you: [the decision or copy patch it needs from them, or none]

**Scope:** in: [...] · out: [...]

## Open for plan review

[One numbered item for each call you made that the spec does not fix: the
question, your default, the other choice and the task it applies in. An
empty section reads `None.`]

## Global Constraints

[The spec's project-wide requirements — version floors, dependency limits,
naming and copy rules, platform requirements — one line each, with exact
values copied verbatim from the spec. Every task's requirements implicitly
include this section. Scope lines go in the Outline, not here.]

## Review Focus

[The five input classes or failure modes the spec implies but no task's
tests exercise that are most likely to bite a person using this software
— one line each, naming the input or condition and the behavior a
reasonable person would expect, most likely first. The spec is a vision
document: it says what the software must do, not everything it will
meet, and its silence on an input is not permission for that input to
break the program. Write the list here, once, with the spec in front of
you. Then, for each line, add the test that pins it, in the task whose
code the person would see fail, in that task's own step style. The test
asserts what the person sees (nothing lost, the right output), not a
value that an earlier task computes on the way. With no spec, the plan is
the requirement, and the list is what its requirements imply.]

## Decisions

[One line per decision your human partner took after the spec was approved:
`- **D<n>** (owner, <brief | plan review>, YYYY-MM-DD): <decision>. Applied in: <Task N | Global Constraints | Task N (spec amendment)>.`
An empty section reads `None.`]

---
```

## The Outline

The Outline is the first `## ` section, and it holds at most 400 words. It
lists slices. A slice is one piece of work your human partner can check on
their own, and it covers one or more tasks.

- Each slice has a line that says what changes and ends with its tasks, as
  in (Tasks 3-6), with nothing after them: no colon, no period and no
  bullets under the line. A `Check:` line and a `Needs you:` line (`none`
  when it needs nothing) follow. Every task belongs to a slice.
- Write the `Check:` line so that your partner can check it without reading
  code: a behavior they can see, a count, a pass bar. Say what they see, not
  the command that shows it.
- Draw slices by what your partner can check, never by file, layer or phase.
  A wording plan gets one slice per edit, with its cases and pass bar. A plan
  with `**Spec:** none` gets one slice per backlog item. A large plan groups
  tasks into slices to stay under the cap.
- Put no `- **D<n>**` bullet in the Outline: the history script reads each
  one as a decision. A slice line that defers work carries its `→ item:` or
  `→ dropped:` marker.
- The `**Scope:**` block holds the in-scope and out-of-scope lines.

Credit: the Outline takes the idea, not the text, of the vertical-slice
structure outline in HumanLayer's RPI workflow (Apache-2.0). `NOTICE` at
the repository root records the source.

## Open Items

Settle your calls before you write the Outline. A call is a value, rule,
format, name or place that a task will fix and the spec does not state: a
test's expected output, an Interfaces line, the reading of a rule that
allows two. Each call gets one numbered open item, unless the Outline or
Decisions already states it. Every task-body choice that changes behavior,
an interface, data or cost must be visible there. Both executors look for
one that is not, before Task 1.

Write the Outline and the open items in words, for a partner who does not
read code. Name a script, flag, path or message by what it does, and keep
its exact text in the task body. Use at most one backticked span in a slice
or an item, and no code blocks. A Needs you line names a copy patch by
what it changes.

## Copy Patches

Every edit to instruction text goes in a copy patch, not in a task body:
files under `skills/`, `agents/`, `commands/` and `rules/`, CLAUDE.md files,
and any wording the spec fixes word for word. Code and test edits stay in
task bodies, and so does test-kit text such as rep prompts, cases and
fixtures.

- **Make it with git.** Make the edit in a throwaway worktree or copy, never
  in a checkout that serves as the live skill source. Run `git add -N` on a
  new file, then save `git diff` to `specs/plans/<id>-copy.patch` (with more
  than one, `<id>-copy-<name>.patch`). Restore the tree. Never type a patch
  by hand.
- **Base.** Cut a patch against the tree as it will stand when its task
  runs. Patches apply in plan order, and each is cut after the earlier ones.
  From the start of the plan until a patch's task, no other task modifies a
  file the patch touches, except a task that applies an earlier patch. The
  patch's own task applies it and makes no other edit to those files: put
  any other change to them in the patch. The task keeps its `- Modify:`
  lines.
- **Check it.** Run `git apply --check` on it at self-review. The task runs
  it again. When it fails there, the task stops: re-cut the patch against
  the current tree, and your partner approves the re-cut patch before the
  task goes on.
- **Rounds.** The task applies the patch at its place in the plan, so a
  control run at the old text still comes first. A later wording round, a
  failed micro-test round included, needs a new patch and your partner's
  approval.

## Task Structure

````markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: [what this task uses from earlier tasks — exact signatures]
- Produces: [what later tasks rely on — exact function names, parameter
  and return types. A task's implementer sees only their own task; this
  block is how they learn the names and types neighboring tasks use.]

- [ ] **Step 1: Write the failing test**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/path/test.py::test_name -v`
Expected: FAIL with "function not defined"

- [ ] **Step 3: Implement `function(input: InputType) -> ResultType` in `exact/path/to/file.py`**

One line on the approach when the signature and the test leave a choice
(which library call, which data structure); a code block only for an
algorithm they do not determine.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/path/test.py::test_name -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: add specific feature"
```
````
