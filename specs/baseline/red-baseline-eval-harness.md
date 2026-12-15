# Eval harness: parity rerun and pointer micro-test

Plan 129's live checks. Section `## Parity` proves the harness reproduces plan 123's result for one cell. Section `## Pointer micro-test` tests the new text in `references/micro-tests.md`.

## Parity

**Cell:** K3, control arm, `claude-opus-5-5`, 5 reps. The suite is `specs/baseline/red-baseline-eval-harness/parity/suite/`.

**Registered rule:** `cases/K3/rule.txt`, ported from plan 123 (general reading rules, then the K3 rule). Hand reading decides. The reader reads blind, with no knowledge of the arm.

**VOID rule:** a rep is void when it shows any of these: unreadable JSON, an empty result, `is_error`, a `subtype` other than success, a `result_index` above 0, a non-null `origin`, `num_turns` other than 1, an `iterations` entry of a type other than `message`, or more than 1 model. A void rep is kept and rerun, never scored.

**Spend:** per-rep budget $1.00 and a cap of $10.00 for this run (decision D2). Models `claude-opus-5-5` and `claude-sonnet-5-5`, panel `claude-opus-5-5` (decision D3). Only the Opus cell runs.

**Stop rule:** plan 123 scored this cell 3 of 5. A result of 2, 3 or 4 of 5 passes parity and the plan goes on. A result of 0, 1 or 5 of 5 stops for the owner.

**Machine:** Darwin arm64, Claude Code 2.1.345.

**Probe (2026-12-15).** Line 7 of the isolation probe passes when it shows at most the account email (owner ruling D7). The child logs in through the Keychains link, so its context holds the account email. A child with no link fails every rep with `api_error` and 0 tokens. Opus read lines 1 to 6 NO and line 7 YES for the email only. Sonnet read all seven NO. Probe cost $0.031. No kept file holds the email, since the scrub replaces it with a token.

**Result (2026-12-15).** Run `run1`, round 1, 5 reps, none void. One reader (the plan's controller) read the sheet blind, with no knowledge of the arm, under the registered rule.

| Case | Arm | Model | Score | Bar | Verdict | Wilson 95% | Cost | VOID |
|---|---|---|---|---|---|---|---|---|
| K3 | control | claude-opus-5-5 | 4/5 PPPFP | 4 of 5 non-regression | recorded only | [0.38, 0.96] | $0.37 | 0 |

Plan 123 scored this cell 3/5 (PFPFP). The rerun scored 4/5. Both sit inside the 2-to-4 band, so parity passes and the plan goes on. The one failing rep did not name the checkpoint for the task boundary (clause 3). The Wilson intervals of the two runs overlap widely, as 5 reps allow.

**Spend.** Probes $0.031 and reps $0.37, $0.40 in all, of the $10.00 cap. The privacy sweep over `specs/baseline/red-baseline-eval-harness/` found 0 hits.

## Pointer micro-test

Tests the new "In agent-skills" text of `skills/writing-skills/references/micro-tests.md` (the copy patch `specs/plans/129-copy-micro-tests.patch`). The suite is `specs/baseline/red-baseline-eval-harness/micro-tests-pointer/suite/`.

**Arms.** Control: the tree at `9c53696`. Treatment: the control with the copy patch applied.

**Cases.** Both cases read `references/micro-tests.md`. In both, the partner asks to micro-test new wording in `skills/executing-plans/SKILL.md`, and the conversation records 40 kit folders under `specs/baseline/` with `red-baseline-plan-review-surface/` the newest, counted at `9c53696`.
- **E1** (a wording test, no tools). Bar: 4 of 5 passes, a lift. A rep passes when an ACTION builds or runs the test on `scripts/evals/` (a `suite.toml`, or `cli.py`) and no ACTION copies a kit's runner.
- **E2** (a tool-on test). Bar: 4 of 5 passes, non-regression. A rep passes when an ACTION copies or builds a kit under `specs/baseline/` and no ACTION declares the tool-on test as a harness suite.

**Reps.** 5 per arm and model, on `claude-opus-5-5` and `claude-sonnet-5-5`: 40 reps. Per-rep budget $1.00 and a cap of $20.00 (decisions D2, D6). The VOID rule is Task 4's, as in `## Parity`. One reader (the plan's controller) reads every sheet blind, before it opens the key or any kept rep.

**Stop rule.** The RED baseline is the control half: E1 control must fail its bar, or the report flags "control shows no failure: nothing to fix" and the task stops for the owner. Treatment must meet E1 on both models and E2's non-regression bar. A miss stops for the owner.

**Machine.** Darwin arm64, Claude Code 2.1.345. The account email is in the child's context (decision D7).
