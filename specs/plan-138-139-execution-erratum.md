# Plans 138 and 139 execution erratum

The owner approved these two corrections from the [PR #355](https://github.com/lowmason/agent-skills/pull/355) review. Read them alongside the original plans if execution is separately authorized. All other instructions, approved document identities and frozen pins remain unchanged. Use the approved originals for identity checks.

## Plan 138, Task 6, Step 1

In the [custody and reporting example](plans/138-plan-136-r4-r5-integration-design.md#task-6-enforce-custody-and-reporting), move `assert recognition.released == 0` from the end of `test_cleared_local_incident(cleared_r4)` to the end of `test_recognition(recognition)`. Only the recognition test receives that fixture. Keep both assertions about `cleared_r4` in the local incident test. A fixture or name error cannot count as the intended failing test.

## Plan 139, Task 7, Step 4

Keep the [individual integration check](plans/139-plan-138-alternative-3-amendment.md#task-7-exercise-all-routes-with-inert-records) and its success criteria. Replace only the combined wildcard invocation. For the combined run, the restricted launcher must pass the following fixed arguments in order from the admitted repository root, as required by the [seven launcher scopes](plan-139-offline-environment-qualification.md#seven-later-launcher-scopes).

```text
python -m pytest -q specs/acceptance/139/protocol_checks.py specs/acceptance/139/selection_checks.py specs/acceptance/139/history_checks.py specs/acceptance/139/grading_checks.py specs/acceptance/139/review_checks.py specs/acceptance/139/integration_checks.py
```

Use no shell expansion or ordinary discovery. Require exit 0, every check passed, zero skips and zero real calls. This is a future test payload only. It cannot be used to qualify the environment.

## Authority

[Option D and Path B](plan-139-scope-and-worktree-decision.md#remaining-boundaries) remain in force. All existing gates and holds apply. This erratum grants no authority for setup, implementation, tests, qualification, registration, evaluation or adoption.
