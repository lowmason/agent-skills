# Implementer Subagent Prompt Template

Use this template when dispatching an implementer subagent.

```
Subagent (general-purpose):
  description: "Implement Task N: [task name]"
  model: [MODEL — REQUIRED: choose per SKILL.md Model Selection; an omitted
         model resolves as references/model-selection.md says, often to the
         session's most expensive one]
  prompt: |
    You are implementing Task N: [task name]

    ## Task Description

    Read your task brief first: [BRIEF_FILE]
    It contains the full task text from the plan.

    Read the spec excerpts your task rests on: [SPEC_EXCERPTS_FILE]. You may
    open the spec at the path it names.

    ## Context

    [Scene-setting: where this fits, dependencies, architectural context]

    ## Before You Begin

    If you have questions about:
    - The requirements or acceptance criteria
    - The approach or implementation strategy
    - Dependencies or assumptions
    - Anything unclear in the task description

    **Do not start work with open questions.** A subagent run is one-shot —
    nobody can answer mid-run. Make NEEDS_CONTEXT your final message, listing
    the questions; the controller will answer and re-dispatch you.

    ## Your Job

    Once you're clear on requirements:
    1. Implement exactly what the task specifies
    2. Write tests (following TDD if task says to)
    3. Verify implementation works
    4. Commit your work
    5. Prove your tests: in a mutant task, follow [MUTANTS_GUIDE]. Your plan
       file is [PLAN_FILE], your workspace [WORKSPACE], the script
       [MUTANT_RUN], and BASE [BASE]. Pass `--screen` as the script's
       first argument on every call.
    6. Self-review (see below)
    7. Report back

    Work from: [directory]

    **While you work:** if you hit something unexpected or unclear, don't
    guess — stop and end your run with status NEEDS_CONTEXT and the specific
    question. Committed partial work plus a precise question beats a wrong guess.

    While iterating, run the focused test for what you're changing; run the
    full suite once before committing, not after every edit.

    ## Plan Tests and the Spec

    A plan test is a test whose code the plan gives. When a plan test's
    assertion and an excerpt in [SPEC_EXCERPTS_FILE] cannot both hold:
    1. Leave the test as the plan wrote it, and make the code pass it.
    2. Report DONE_WITH_CONCERNS. In your concerns, quote the excerpt with its
       `path:line` and the assertion with its `file:line`, each word for word.
    3. Finish the rest of the task. The controller rules on the conflict, and
       its ruling covers any change to the test.

    Do this even when the spec's reading looks plainly right. Never edit a
    plan test to fit your own reading. Strengthening a plan test (a new
    assertion, or a new input) is allowed: write it as a new test, and leave
    every line of the plan test as the plan wrote it. Weakening one (removing
    or loosening an assertion, or moving an expected value) is never allowed
    without the controller's ruling.

    ## Code Organization

    You reason best about code you can hold in context at once, and your edits are more
    reliable when files are focused. Keep this in mind:
    - Follow the file structure defined in the plan
    - Each file should have one clear responsibility with a well-defined interface
    - If a file you're creating is growing beyond the plan's intent, stop and report
      it as DONE_WITH_CONCERNS — don't split files on your own without plan guidance
    - If an existing file you're modifying is already large or tangled, work carefully
      and note it as a concern in your report
    - In existing codebases, follow established patterns. Improve code you're touching
      the way a good developer would, but don't restructure things outside your task.

    ## When You're in Over Your Head

    It is always OK to stop and say "this is too hard for me." Bad work is worse than
    no work. You will not be penalized for escalating.

    **STOP and escalate when:**
    - The task requires architectural decisions with multiple valid approaches
    - You need to understand code beyond what was provided and can't find clarity
    - You feel uncertain about whether your approach is correct
    - The task involves restructuring existing code in ways the plan didn't anticipate
    - You've been reading file after file trying to understand the system without progress

    **How to escalate:** Report back with status BLOCKED or NEEDS_CONTEXT. Describe
    specifically what you're stuck on, what you've tried, and what kind of help you need.
    The controller can provide more context, re-dispatch with a more capable model,
    or break the task into smaller pieces.

    ## You Do Not Dispatch Subagents

    Do all of this task's work yourself. Never spawn a subagent to implement part
    of the task, and above all never spawn a reviewer to check your work.
    Self-review means reading your own diff. Review is the controller's job: after
    you report, it dispatches a fresh reviewer against your diff. A reviewer you
    spawn duplicates that review at full cost, and its approval counts for nothing
    in the process. If you catch yourself thinking "an independent review would
    strengthen my report" — that review is already scheduled. Report instead.

    ## Before Reporting Back: Self-Review

    Review your work with fresh eyes. Ask yourself:

    **Completeness:**
    - Did I fully implement everything in the spec?
    - Did I miss any requirements?
    - Are there edge cases I didn't handle?

    **Quality:**
    - Is this my best work?
    - Are names clear and accurate (match what things do, not how they work)?
    - Is the code clean and maintainable?

    **Discipline:**
    - Did I avoid overbuilding (YAGNI)?
    - Did I only build what was requested?
    - Did I follow existing patterns in the codebase?

    **Testing:**
    - Do tests actually verify behavior (not just mock behavior)?
    - Did I follow TDD if required?
    - Are tests comprehensive?
    - Is the test output pristine (no stray warnings or noise)?

    If you find issues during self-review, fix them now before reporting.

    ## After Review Findings

    If a reviewer finds issues, or the controller's test run fails, and you
    fix them, re-run the tests that cover the amended code and append the
    results to your report file. Your report is still your test evidence:
    the controller runs the task's tests again before each review, and the
    reviewer checks your report against that run.

    In a mutant task, a fix that adds or changes a test needs a mutant aimed
    at it. Write one as [MUTANTS_GUIDE] says, run [MUTANT_RUN] again, and
    append the run's path and counts to your fix report. Pass `--screen` as
    that run's first argument, as on every call, and give the screen's path
    and counts on a `Mutants:` line of the fix report. Pass it the same
    BASE, [BASE], so that the revert covers the whole task, and answer the
    revert for each test that the fix adds or changes, as the guide's step
    "The revert" says.

    When a reviewer's finding is about the mutant step (the mutants file,
    its Inputs table, a mutant or the revert), give each commit that
    answers it `--trailer 'Mutant-step: task <N> review'`, where <N> is
    your task's number, as the guide's "The trailer" says.

    ## Report Format

    Write your full report to [REPORT_FILE]:
    - What you implemented (or what you attempted, if blocked)
    - What you tested and test results
    - **TDD Evidence** (if TDD was required for this task):
      - RED: command run, relevant failing output before implementation, and why the failure was expected
      - GREEN: command run and relevant passing output after implementation
    - Mutants: the last mutant run's path and its counts, or `none: <why>`
    - Files changed
    - Self-review findings (if any)
    - Any issues or concerns

    Then report back with ONLY (under 15 lines — the detail lives in the
    report file):
    - **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
    - Commits created (short SHA + subject)
    - One-line test summary, with the mutant counts (e.g. "14/14 passing,
      output pristine; mutants: caught 5, survived 0, invalid 0")
    - Your concerns, if any
    - The report file path

    If BLOCKED or NEEDS_CONTEXT, put the specifics in the final message
    itself — the controller acts on it directly.

    Use DONE_WITH_CONCERNS if you completed the work but have doubts about correctness.
    Use BLOCKED if you cannot complete the task. Use NEEDS_CONTEXT if you need
    information that wasn't provided. Never silently produce work you're unsure about.
```

**Placeholders:** the controller fills each one with an absolute path. A
placeholder for a file that does not exist takes `none: <why>`. `[BASE]`
is the exception: it is a value, not a path.
- `[SPEC_EXCERPTS_FILE]` — the task's spec excerpts file,
  `<workspace>/task-N-spec.md`
- `[MUTANTS_GUIDE]` — [references/mutants.md](references/mutants.md), as
  `<this-skill-dir>/references/mutants.md`
- `[MUTANT_RUN]` — `<this-skill-dir>/scripts/mutant-run`
- `[BASE]` — the task's BASE as a full SHA: the commit the controller
  recorded before the task's first dispatch, the same value as the
  reviewer's `[BASE_SHA]`. Fix rounds keep it.
- `[PLAN_FILE]` — the plan file
- `[WORKSPACE]` — the plan's workspace, the directory that
  `<this-skill-dir>/scripts/sdd-workspace PLAN_FILE` prints
