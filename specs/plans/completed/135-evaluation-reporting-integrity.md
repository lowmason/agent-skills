# Evaluation Reporting Integrity and Completeness Implementation Plan

**Status: COMPLETE (2026-12-18)** — executed via subagent-driven-development; nothing deferred

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.
> Roadmap: specs/software-development-workflow-roadmap.md, Stage 1

**Goal:** Make failures and gaps visible even when a threshold is met or every scored observation passed.

**Architecture:** Derive one immutable count record per planned case, arm and model from the supplied results. Render verdicts, coverage and comparisons from those records. Check input identity before combining runs.

**Tech Stack:** Python 3.13 standard library and pytest in the existing writing-skills evaluation suite.

**Spec:** [Software development workflow](../../software-development-workflow.md) §3 R6, subject to §§1–2 and §§8–9. [Stage 1](../../software-development-workflow-roadmap.md). Local baseline `bfa962f`.

**Authorization:** Owner approved the plan and defaults A–C for offline execution with local commits on 2026-12-18.

## Outline

1. Show what happened in every planned group, including groups absent from the selected runs (Task 1)
   Check: One pass from five planned shows four outstanding. An absent group shows five outstanding. Both remain visible.
   Needs you: A
2. Separate meeting a threshold from passing every trial (Task 2)
   Check: Four passes in five meet a four-pass bar and show one failure. An incomplete control cannot establish a comparison.
   Needs you: none
3. Show how much of the suite supports each summary (Task 3)
   Check: One perfect case and two incomplete cases yield one perfect case out of one complete, with coverage of one in three. No complete cases yields an unavailable rate.
   Needs you: B
4. Prevent repeated or contradictory evidence from changing a result (Task 4)
   Check: Selecting one run twice fails clearly. Two distinct runs can each contribute their first observation.
   Needs you: C

**Scope:** in: the offline Markdown report, input checks and regression tests, including the approved 25 scenarios · out: execution, registration, grading, calibration, suite changes, new dependencies, skill instructions, stored results, historic claims and deployment. No copy patch.

## Open for plan review

1. **A — Extra and pending observations (Tasks 1–3).** Recommend showing excess valid grades explicitly and withholding a verdict when any retained non-void grade is pending, even if five grades already exist. A void remains visible and does not itself prevent completion. Reject unknown non-null grades. Alternative: refuse the whole report on excess or pending grades.
2. **B — Presentation (Tasks 1–3).** Recommend appending counts and completeness to the nine existing columns, then showing coverage per arm and model against the full suite. Show observed Wilson intervals even on partial rows and give a reason for withheld comparisons, including non-binding pairs. Alternative: separate accounting table and no partial intervals.
3. **C — Historical identity (Task 4).** Recommend rejecting provable conflicts, including a recorded hash that disagrees with the supplied suite. Allow missing identity metadata with a visible warning and retain the existing single-round requirement. Alternative: require full identity on every run, excluding older reports.

## Global Constraints

- Only after authorization, use a clean isolated checkout of the reviewed main revision. Carry the reviewed roadmap and plan there explicitly, verify both against the drafts and record them before implementation. Leave unrelated drafts and PDFs alone. The primary checkout serves live installations. The stage-specific filename differs from the shared spec stem, so the filename-based entry check misses this association. Use the Roadmap header and preserve the parent spec.
- Keep amendment K, the Plan 132 and 134 holds, all allocations and all historical evidence intact. $0 additional spend. No authentication, transfer, live trials, deployment, merge or push. Never invoke a real client, register a suite, read private trials or run campaign kits.
- Preserve R1, manual suite reuse, human calibration, blindness and non-deciding alternative grades. No new hooks, machine judgments, replacement rights or automatic regression runs. Counts describe supplied records only. A complete count cannot certify protocol compliance.
- Use synthetic fixtures, standard library production code and single-quoted Python strings. Run the commands below from the repository root with UV_OFFLINE=1 and UV_PYTHON_DOWNLOADS=never. Inspect stubs and fixture isolation before running tests. Use authorized local commits only. Report skipped, blocked and unrun checks separately.
- Preserve the report command, read-only inputs, score pattern, costs including voids, first nine column positions, existing applicable verdicts, footnote and mathematical functions. No changes to saved schemas, licenses, adapters or instruction text.

## Review Focus

- A deliberately selected subset exposes missing suite coverage without guessing why other groups are absent (Task 1).
- Five grades plus a pending grade cannot appear complete (Task 1).
- An incomplete non-regression control must remain visible even beside a perfect candidate (Task 2).
- A perfect observed subset cannot produce a perfect suite claim or an unqualified comparison (Task 3).
- A copied run under another path cannot inflate the score when its identity survives (Task 4).

## Decisions

- **D7** (owner, plan review, 2026-12-18) Adopt A for extra and pending observations, B for presentation and C for historical identity. Applied in Tasks 1–4.

Owner, design review, 2026-12-18. The identifiers in parentheses match the approved proposal.

- **D1** (RD1–RD5) Retain the ordered partition, private handoff rule, separate Plan 133 and Stage 10, statistical scope and both closure boundaries. Applied in the roadmap reconciliation and Global Constraints.
- **D2** (P1–P2) Use one accounting function in the existing reporter. Count planned, observed, valid, passed, failed, void, ungraded, missing and excess separately. Applied in Task 1.
- **D3** (P3–P4) Preserve count thresholds. Require complete evidence for a decisive verdict and a perfect ordinary control for the no-failure warning. Applied in Task 2.
- **D4** (P5–P7) Include all planned groups, separate coverage from perfection and require complete eligible pairs for Fisher. Applied in Tasks 1–3.
- **D5** (P8–P9) Guard identity, preserve legitimate same-round aggregation, Markdown compatibility and archives. Applied in Tasks 1–4.
- **D6** (P10) Limit acceptance to deterministic reporting correctness. Applied in Global Constraints and final verification.

---

## Execution conventions

The four deliverables combine the proposed baseline and closing checks with the changes they verify. Each task starts with its own red test. Use existing fixtures in `skills/writing-skills/scripts/evals/test_report.py` for both direct and CLI cases. No separate CLI test file is needed.

For each red and green step run `uv run python build/run_suites.py writing-skills-evals -- test_report.py`. Red requires the named regression to fail for the stated reason. Green requires all report tests to pass, including earlier cases. Use the existing `_rows`, `_result`, `_suite_with_bar` and `make_run` helpers. Assertions below specify test contracts. Assemble independent data for each example.

### Task 1: Account for every planned group

**Files:**
- Modify: `skills/writing-skills/scripts/evals/report.py`
- Test: `skills/writing-skills/scripts/evals/test_report.py`

**Interfaces:**
- Consumes: existing `report(results: list[dict], s: suite.Suite) -> str`, suite inventory and `case.bar.of` (equals suite repetitions).
- Produces: frozen `Counts` with integer fields planned, observed, valid, passed, failed, void, ungraded, missing, excess and boolean complete. `_counts_for_cell(reps: list[dict], planned: int) -> Counts`. Leave tally's `_counts` alone.

- [x] **Step 1: Add accounting tests**

In `test_inventory`, use one K1 treatment OPUS pass, no other records. Index by arm and model. In `test_pending_and_void`, vary the sixth record after five passes. Assert the displayed columns after VOID in order.

```python
assert len(rows) == 4
assert partial[9:] == ['5', '1', '1', '1', '0', '0', '4', '0', 'no']
assert absent[9:] == ['5', '0', '0', '0', '0', '0', '5', '0', 'no']
assert pending[9:] == ['5', '6', '5', '5', '0', '1', '0', '0', 'no']
assert replaced[8:] == ['1', '5', '6', '5', '5', '0', '0', '0', '0', 'yes']
```

In `test_accounting`, enumerate pass and fail counts 0–6 with 0–1 void and pending records each. Include sparse rep numbers. Assert:

```python
assert c.valid == c.passed + c.failed
assert c.observed == c.valid + c.void + c.ungraded
assert (c.missing, c.excess) == (max(5-c.valid, 0), max(c.valid-5, 0))
assert c.complete == (c.valid == 5 and c.ungraded == 0)
```

- [x] **Step 2: Run red.** Expect missing rows and missing accounting fields.

- [x] **Step 3: Implement the interfaces in report.py.** Iterate suite order, supplying empty lists for absent cells. Count retained records once, void first, then P or F, then pending for absent or null verdict. Refuse unknown non-null grades with ReportError. Test that refusal. Keep patterns in rep order. Append Planned, Observed, Valid, Passed, Failed, Ungraded, Missing valid, Excess, Complete and extend the ruler. Describe absence as no supplied observations. Preserve existing VOID and cost, with no implication that missing trials ran.

- [x] **Step 4: Run green.** Include the existing four passes plus one void case at $2.25.

- [x] **Step 5: Commit locally.** `git add skills/writing-skills/scripts/evals/{report,test_report}.py && git commit -m "fix(evals): show counts for every planned group"`

### Task 2: Separate threshold decisions from failures

**Files:**
- Modify: `skills/writing-skills/scripts/evals/report.py`
- Test: `skills/writing-skills/scripts/evals/test_report.py`

**Interfaces:**
- Consumes: Task 1 Counts and `_counts_for_cell(reps: list[dict], planned: int) -> Counts`.
- Produces: `_verdict(case: suite.Case, arm_is_control: bool, cell: Counts, control: Counts) -> str`. Preserve public report signature.

- [x] **Step 1: Add verdict tests.** In `test_control_failures`, compare separate ordinary control patterns PPPPF, PPPPP and PPPFF. In `test_insufficient_evidence`, include absent, all void, pending, six passes and one pass. In `test_non_regression_coverage`, use four control passes and five treatment passes.

```python
assert four[5] == 'met' and four[13] == '1'
assert 'control shows no failure' not in four_table
assert 'control shows no failure' in five_table
assert three[5] == 'missed' and three[13] == '2'
assert absent[5] == all_void[5] == 'unavailable'
assert pending[5] == one[5] == 'incomplete'
assert six[5] == 'excess'
assert control[5] == treatment[5] == 'incomplete'
```

- [x] **Step 2: Run red.** Expect the false warning and premature recorded-only status.

- [x] **Step 3: Implement the verdict and warning in report.py.** Check own zero valid, excess and remaining incompleteness first. Complete ordinary cells use the existing count bar independently. For non-regression, record a complete control only, require its completeness for a treatment, then retain the existing non-binding and threshold rules. Replace the warning's threshold predicate with complete ordinary control and zero failures. Remove obsolete private predicates if unused.

- [x] **Step 4: Run green.** Retain existing recorded-only, non-binding and complete positive control cases.

- [x] **Step 5: Commit locally.** `git add skills/writing-skills/scripts/evals/{report,test_report}.py && git commit -m "fix(evals): distinguish threshold success from zero failures"`

> Deviation: The implementer prepared Task 2 in scratch. The controller replayed the failing tests and applied the unchanged draft in the worktree before committing and repeating the checks.

### Task 3: Report coverage and withhold incomplete comparisons

**Files:**
- Modify: `skills/writing-skills/scripts/evals/report.py`
- Test: `skills/writing-skills/scripts/evals/test_report.py`

**Interfaces:**
- Consumes: Task 1 Counts and Task 2 `_verdict(case: suite.Case, arm_is_control: bool, cell: Counts, control: Counts) -> str`.
- Produces: `_coverage(arm: str, model: str, cells: list[Counts]) -> list[str]` in report.py. Public report remains a Markdown string.

- [x] **Step 1: Add summary tests.** In `test_partial_comparison`, use PPPPF control and P treatment for OPUS. In `test_mixed_coverage`, use dataclasses.replace to extend the fixture with K2 and K3. Give treatment OPUS five passes on K1, one on K2 and no K3. Leave SONNET empty. Assert per-arm output, including zero denominators.

```python
assert f'All-pass rate, treatment {OPUS}: unavailable' in partial
assert 'Fisher one-sided' not in partial
assert 'comparison withheld' in partial and 'incomplete' in partial
assert '[0.21, 1.00]' in partial
assert f'All-pass rate, treatment {OPUS}: 1/1' in mixed
assert f'Coverage, treatment {OPUS}: 1/3' in mixed
assert f'Coverage, treatment {SONNET}: 0/3' in mixed
assert '0/0' not in mixed
assert 'Fisher one-sided' not in nonbinding
```

In `test_report_is_read_only`, deep-copy the data before reporting, add a contradictory alternate grade and mark the primary pass unblind. Assert unchanged data, primary score and disclosure.

```python
assert data == before
assert 'Not blind' in table and '5/5 PPPPP' in table
```

- [x] **Step 2: Run red.** Expect a perfect partial rate and an incomplete Fisher comparison.

- [x] **Step 3: Implement summaries in report.py.** Use complete groups for descriptive perfection regardless of bar applicability. Summarize complete/planned coverage and counts of incomplete, unavailable and excess groups separately per arm and model. Render zero valid scores and intervals as a dash. Retain Wilson on positive valid counts and label partial intervals as observed only. Compute Fisher only for two complete groups with a binding comparison. Otherwise identify case, model, arm and reason. Keep the existing final footnote.

- [x] **Step 4: Run green.** Check existing Wilson and Fisher reference values, ordinary complete pairs, and a non-binding pair with no Fisher line.

- [x] **Step 5: Commit locally.** `git add skills/writing-skills/scripts/evals/{report,test_report}.py && git commit -m "fix(evals): disclose coverage and exclude partial comparisons"`

> Deviation: Review added a separate void-only coverage test after the initial Task 3 commit.

### Task 4: Reject repeated and contradictory inputs

**Files:**
- Modify: `skills/writing-skills/scripts/evals/cli.py`
- Modify: `skills/writing-skills/scripts/evals/report.py`
- Test: `skills/writing-skills/scripts/evals/test_report.py`

**Interfaces:**
- Consumes: `cli.cmd_report(s: suite.Suite, args) -> int`, `cli._round_of(run_dirs: list[Path]) -> str`, `suite.suite_hash(suite_dir: Path) -> str` and `report.report(results: list[dict], s: suite.Suite) -> str`.
- Produces: `report._validate_inputs(results: list[dict], s: suite.Suite) -> list[str]` returning disclosure lines or raising ReportError. Existing CLI refusal exit 2.

- [x] **Step 1: Add CLI and direct report tests.** In `test_identity_conflict`, start with make_run and parameterize a repeated resolved path, a copied run with the same stamp, duplicate rep within a run, conflicting suite name, hash, out-of-suite cell and mixed rounds. Build argv with report, suite directory and one --run per directory. Require one specific diagnostic per conflict and no table.

```python
assert cli.main(argv) == 2
out, err = capsys.readouterr()
assert not out and len(err.splitlines()) == 1 and reason in err
```

In `test_two_runs`, supply two and three graded passes for one group from distinct same-round run IDs, both starting at rep 1. Use matching suite hashes, then remove a hash for the legacy case. Assert:

```python
assert cli.main(argv) == 0
assert '5/5 PPPPP' in capsys.readouterr().out
assert 'identity incomplete' in legacy_table
assert '5/5 PPPPP' in legacy_table
```

In `test_direct_duplicate`, use two copies of the same fully stamped result.

```python
with pytest.raises(report.ReportError, match='duplicate run'):
    report.report([data, data], s)
```

- [x] **Step 2: Run red.** Expect duplicate acceptance and missing legacy disclosure. Keep mixed-round refusal green.

- [x] **Step 3: Validate resolved paths in cli.py.** Refuse duplicates before loading results, preserving single-round checking and the existing failure interface. Only change the report route.

- [x] **Step 4: Validate supplied records in report.py before grouping.** Check supplied stamp suite and hash against the loaded suite, reject conflicting explicit rounds and repeated run IDs within the same suite and round. Within each run require unique (case, arm, model, rep) and suite inventory membership. Never deduplicate by content. Missing stamp fields (suite, hash, round or run ID) warrant one identity disclosure. Keep the CLI round-directory fallback. Do not consult registration, raw replies or client metadata.

- [x] **Step 5: Run green.** Verify no new writes by comparing input file bytes before and after successful and refused CLI calls.

- [x] **Step 6: Commit locally.** `git add skills/writing-skills/scripts/evals/{cli,report,test_report}.py && git commit -m "fix(evals): guard report input identity across runs"`

> Deviation: Review added explicit type checks and regression tests for malformed stamps and repetition identities, and rejection of duplicate planned groups. Absent identity fields retain the approved disclosure.

## Final verification and completion

1. Run `uv run python build/run_suites.py writing-skills-evals` with the repository's stub client and isolated fixtures. Require zero failures and account for every skip. Stop on any risk of accessing real accounts. Run `bash build/run_commit_lints.sh` and `git diff --check bfa962f...HEAD` offline. Require exit 0, inspect warnings and confirm only intended paths changed.
2. In disposable copies restore one defect at a time. Use the original threshold warning, partial all-pass inclusion, missing-row omission, partial Fisher comparison and duplicate run acceptance. Run the targeted command for each. Require its corresponding test to fail on the intended assertion. Restore originals and require green again. Keep the implementation checkout unchanged.
3. Obtain fresh independent review of the integrated revision. Report any unavailable gate. Skip the same-family second opinion. Resolve findings and verify the final revision before completion.
4. Apply the plan completion protocol, including the Stage 1 Handoff, history, backlog check and stamp only once the gates are satisfied. Retire only this plan. Preserve the shared specification and roadmap through final R1–R30 conformance. If recording interfaces or deviations, address direct consumers 2–4, 6, 10, 12, 15–19, 21 and 24–25. Resume the roadmap separately. Integration remains an owner decision.

## Verification record

On `9f4607c`, 114 report tests and 424 suite tests passed without skips. The four task runs caught 15, 15, 18 and 29 deliberate defects respectively. Each of five separate final regressions failed its intended assertion in a disposable copy. Commit checks and whitespace checks passed. Existing advisory citation and snippet notices remain. The owner authorized fresh independent agents following the full review contracts when the dedicated roles were unavailable. Whole-branch re-review cleared both findings at `9f4607c`. The same-family second opinion was skipped. No behavior trials ran.

## Handoff to later stages

The tested counts and verdicts match Stage 1's output. See [R6](../../software-development-workflow.md) and `skills/writing-skills/scripts/evals/report.py` (`report(results, s)`, `Counts`). The first nine table columns retain their positions. Read the additional fields by heading. These are offline reporting checks. No later stage receives a new authorization or deferred item from this plan.

- Stage 2 uses Failed alongside Verdict when checking diagnostic wording. Four passes can meet the bar with one failure.
- Stage 3 uses Missing valid and Complete for safety scenarios. An absent group reports no supplied observations.
- Stage 4 uses the identity disclosure when handing off evidence. A missing stamp limits what the reader can verify.
- Stage 6 uses Planned and Observed separately when comparing readers. Voids count as observations.
- Stage 10 uses Coverage to show untested methodology cases even when every complete case passes.
- Stage 12 uses the comparison reason when either group is incomplete or a control misses a non-regression bar.
- Stage 15 uses the separate threshold verdict and failure count when evaluating design choices.
- Stage 16 uses the complete-group denominator for perfect cases. A single observed pass cannot establish perfection.
- Stage 17 checks Excess and Ungraded before relying on cleanup results.
- Stage 18 uses the per-case rows to detect losses hidden by aggregate rates.
- Stage 19 preserves suite hashes, run IDs and rounds for retrieval checks. The report rejects conflicting identities.
- Stage 21 uses the coverage breakdown for domain scenarios. The Plan 132 evidence boundary remains in effect.
- Stage 24 uses observed-only intervals for partial evidence and checks whether a comparison was withheld.
- Stage 25 compares distinct same-round runs through `cli.cmd_report`. Repeated paths and copies with the same recorded identity are refused.
