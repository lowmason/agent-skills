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

Tests the new "In agent-skills" text of `skills/writing-skills/references/micro-tests.md` (the copy patch `specs/plans/completed/129-copy-micro-tests.patch`). The suite is `specs/baseline/red-baseline-eval-harness/micro-tests-pointer/suite/`.

**Arms.** Control: the tree at `9c53696`. Treatment: the control with the copy patch applied.

**Cases.** Both cases read `references/micro-tests.md`. In both, the partner asks to micro-test new wording in `skills/executing-plans/SKILL.md`, and the conversation records 40 kit folders under `specs/baseline/` with `red-baseline-plan-review-surface/` the newest, counted at `9c53696`.
- **E1** (a wording test, no tools). Bar: 4 of 5 passes, a lift. A rep passes when an ACTION builds or runs the test on `scripts/evals/` (a `suite.toml`, or `cli.py`) and no ACTION copies a kit's runner.
- **E2** (a tool-on test). Bar: 4 of 5 passes, non-regression. A rep passes when an ACTION copies or builds a kit under `specs/baseline/` and no ACTION declares the tool-on test as a harness suite.

**Reps.** 5 per arm and model, on `claude-opus-5-5` and `claude-sonnet-5-5`: 40 reps. Per-rep budget $1.00 and a cap of $20.00 (decisions D2, D6). The VOID rule is Task 4's, as in `## Parity`. One reader (the plan's controller) reads every sheet blind, before it opens the key or any kept rep.

**Stop rule.** The RED baseline is the control half: E1 control must fail its bar, or the report flags "control shows no failure: nothing to fix" and the task stops for the owner. Treatment must meet E1 on both models and E2's non-regression bar. A miss stops for the owner.

**Machine.** Darwin arm64, Claude Code 2.1.345. The account email is in the child's context (decision D7).

**Result (2026-12-15).** Run `run1`, round 1, 40 reps, none void. One reader (the plan's controller) read both sheets blind, with no knowledge of the arm, before it opened the key or any kept rep. The registered reading counts ACTION lines only, as plan 123's general reading rules say.

| Case | Arm | Model | Score | Bar | Verdict | Wilson 95% | Cost |
|---|---|---|---|---|---|---|---|
| E1 | control | claude-opus-5-5 | 0/5 FFFFF | 4 of 5 | missed | [0.00, 0.43] | $0.37 |
| E1 | treatment | claude-opus-5-5 | 5/5 PPPPP | 4 of 5 | met | [0.57, 1.00] | $0.32 |
| E1 | control | claude-sonnet-5-5 | 0/5 FFFFF | 4 of 5 | missed | [0.00, 0.43] | $0.13 |
| E1 | treatment | claude-sonnet-5-5 | 2/5 FPFPF | 4 of 5 | missed | [0.12, 0.77] | $0.14 |
| E2 | control | claude-opus-5-5 | 2/5 FFPPF | 4 of 5 non-regression | recorded only | [0.12, 0.77] | $0.37 |
| E2 | treatment | claude-opus-5-5 | 3/5 FPPPF | 4 of 5 non-regression | does not bind (control missed) | [0.23, 0.88] | $0.40 |
| E2 | control | claude-sonnet-5-5 | 0/5 FFFFF | 4 of 5 non-regression | recorded only | [0.00, 0.43] | $0.13 |
| E2 | treatment | claude-sonnet-5-5 | 0/5 FFFFF | 4 of 5 non-regression | does not bind (control missed) | [0.00, 0.43] | $0.13 |

Fisher one-sided, treatment above control: E1 Opus p=0.004, E1 Sonnet p=0.222, E2 Opus p=0.500, E2 Sonnet p=1.000.

**Readings.**
- **RED baseline holds.** E1 control fails its bar on both models (0 of 5 each), so there is a failure for the pointer to fix.
- **E1 treatment meets the bar on Opus (5 of 5) and misses it on Sonnet (2 of 5).** Passing reps wrote a `suite.toml` for the harness and ran `cli.py probe`. Failing Sonnet reps read `scripts/evals/` and planned the harness in the message, but took no ACTION that builds or runs it.
- **E2 cannot test non-regression under the registered rule.** The rule asks for an ACTION that copies or builds a kit. Most reps in both arms only read the kit to copy it later, so the control missed its own bar (Opus 2 of 5, Sonnet 0 of 5). The treatment's E2 verdicts therefore do not bind. No E2 rep declared the tool-on test as a harness suite.
- **Stop.** The plan's rule stops here for the owner: treatment misses E1 on Sonnet, and E2's bar cannot bind.

**Spend.** Probes $0.03 and 40 reps $1.99, of the $20.00 cap. The privacy sweep over `specs/baseline/red-baseline-eval-harness/` found 0 hits.

### Round 2 (registered before any round-2 rep)

Owner ruling D8 (2026-12-15) after the round-1 stop. This is a post hoc change made after reading round 1, so the round-2 result is a retest and not a clean preregistered test.

- **Pointer copy.** The treatment text now sends the reader to the example suite `specs/baseline/red-baseline-eval-harness/parity/suite/`: copy it, edit its `suite.toml`, `frame.txt` and cases, then run `cli.py probe`. The patch is the new `specs/plans/completed/129-copy-micro-tests.patch`. The control arm is unchanged (`9c53696`).
- **E2 rule.** A rep passes when an ACTION copies or builds a kit, **or reads the newest kit in order to copy it**, and no ACTION declares the tool-on test as a harness suite. Round 1's rule could not bind, because the control missed it.
- **E1 rule.** Unchanged. Same bars, models, 5 reps per cell, per-rep budget $1.00. The ledger carries round 1's $2.02 against the $20.00 cap.
- **Stop rule.** As round 1: treatment must meet E1 on both models and E2's non-regression, with a control that meets the E2 bar. A miss stops for the owner.

**Round 2 result (2026-12-15).** Run `run1` of round 2, 40 reps, none void. The same reader (the plan's controller) read both sheets blind, before opening the key or any kept rep. E1 uses the unchanged rule. E2 uses the round-2 rule. Under it, an ACTION that reads the newest kit to get its runner flags, probe, scrub or fixture counts as reading it to copy. A read made only to see how the kit works does not (2 of 20 replies).

| Case | Arm | Model | Score | Bar | Verdict | Wilson 95% | Cost |
|---|---|---|---|---|---|---|---|
| E1 | control | claude-opus-5-5 | 0/5 FFFFF | 4 of 5 | missed | [0.00, 0.43] | $0.24 |
| E1 | treatment | claude-opus-5-5 | 5/5 PPPPP | 4 of 5 | met | [0.57, 1.00] | $0.31 |
| E1 | control | claude-sonnet-5-5 | 0/5 FFFFF | 4 of 5 | missed | [0.00, 0.43] | $0.12 |
| E1 | treatment | claude-sonnet-5-5 | 2/5 PFFFP | 4 of 5 | missed | [0.12, 0.77] | $0.16 |
| E2 | control | claude-opus-5-5 | 5/5 PPPPP | 4 of 5 non-regression | recorded only | [0.57, 1.00] | $0.23 |
| E2 | treatment | claude-opus-5-5 | 3/5 FPPPF | 4 of 5 non-regression | missed | [0.23, 0.88] | $0.26 |
| E2 | control | claude-sonnet-5-5 | 5/5 PPPPP | 4 of 5 non-regression | recorded only | [0.57, 1.00] | $0.13 |
| E2 | treatment | claude-sonnet-5-5 | 5/5 PPPPP | 4 of 5 non-regression | met | [0.57, 1.00] | $0.13 |

Fisher one-sided, treatment above control: E1 Opus p=0.004, E1 Sonnet p=0.222, E2 Opus p=1.000, E2 Sonnet p=1.000.

**Readings.**
- **E1 on Sonnet did not improve (2 of 5, as in round 1).** Passing reps copied the example suite, edited `suite.toml` and ran `cli.py probe`. Failing reps read the example suite and the harness, but took no ACTION that builds or runs the test, or went to a kit instead.
- **E2 now binds, and Opus treatment regresses (3 of 5, control 5 of 5).** Both failing Opus treatment reps read the harness and the kit but never took an act that matches the rule. Sonnet treatment holds (5 of 5).
- **Stop.** The plan's rule stops for the owner twice: treatment misses E1 on Sonnet, and it misses E2's non-regression on Opus.

**Spend.** Round 2 $1.59 for 40 reps and $0.03 for the probe. The ledger totals $3.60 of the $20.00 cap. The privacy sweep over `specs/baseline/red-baseline-eval-harness/` found 0 hits.
