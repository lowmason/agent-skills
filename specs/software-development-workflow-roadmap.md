> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

## Gap analysis

**Source** · [specs/software-development-workflow.md](software-development-workflow.md) · Partition approved 18 December 2026 (RD1–RD5). Each stage retains its own review and authorization.

Local `768b465` with fetched `6e1b551` checked for divergent work. Evidence paths are repository-relative. R1 and R2 are retained baselines. The other 28 requirements each have one stage. Apply source §§1–2 and §§8–9 throughout. The 132 boundary is defined in §2. Its plan and the approved upstream monitor have their own review paths and no duplicate stages here.

| Req | Verdict | Evidence (path:line, plan id, or "none found") | Note |
|---|---|---|---|
| R1 | implemented-as-specified | `specs/history.md:1312`, `:1331`, `:1341`, `:1360`, `:1375` | The review surface, upkeep, eval harness, usage scan and subagent flags shipped. Retain all five. |
| R2 | implemented-as-specified | `skills/bayesian-workflow/SKILL.md:30`, `:148`, `:150` · `d91c378` | All three direct references exist. |
| R3 | implemented-differently | `skills/tech-debt/scripts/scan.sh:181` | Matching source escapes into reports. Require location and category only, with separate remediation authority. |
| R4 | implemented-differently | `skills/systematic-debugging/find-polluter.sh:87` | A pytest exit of 5 yields an all-clear. Require inconclusive status and evidence-led escalation. |
| R5 | implemented-differently | `skills/document-python-package/scripts/preflight.py:115` | A marker passes without content. Require the right release and all five files. |
| R6 | implemented-differently | `skills/writing-skills/scripts/evals/report.py:235` | A passing threshold can mask failures and partial cells count as perfect. Separate the denominators. |
| R7 | implemented-differently | `skills/using-git-worktrees/SKILL.md:63` · `skills/finishing-a-development-branch/SKILL.md:352` | Isolation and clean status checks miss wrong bases and ignored work. Verify identity, ownership and inventory. |
| R8 | implemented-differently | `rules/pr-lifecycle.md:62` · `skills/prepare-handoff/SKILL.md:25`, `:87` | One rule demands a brief, another omits empty ones. Link the authoritative record and protect residual context. |
| R9 | implemented-differently | `skills/derive-roadmap/SKILL.md:150` · `skills/writing-plans/SKILL.md:247`, `:297` | Stage handling depends on a conditional line and other live plans. Require both receivers and protect active sources. |
| R10 | implemented-differently | `skills/writing-plans/scripts/plan_check.py:196` · `skills/subagent-driven-development/scripts/task-brief:78` | Readers disagree on fences and task identity. Require identical ordered tasks and approved inputs. |
| R11 | implemented-differently | `skills/executing-plans/scripts/task-done:275`, `:112` · `skills/subagent-driven-development/references/file-handoffs.md:73` | Ownership and exit status allow phantom or repeated closes. Require one verified close and portable corrections. |
| R12 | implemented-differently | `skills/verification-before-completion/SKILL.md:33` · `skills/dispatching-parallel-agents/SKILL.md:99` | Current checks lack a shared identity for evidence across edits and combined results. |
| R13 | implemented-differently | `skills/requesting-code-review/SKILL.md:89` · `skills/receiving-code-review/SKILL.md:49` · `skills/finishing-a-development-branch/SKILL.md:203` | Verdict, waiver and review reuse differ. Require one durable review record and delta review. |
| R14 | implemented-differently | `skills/finishing-a-development-branch/SKILL.md:289`, `:323` · `skills/subagent-driven-development/SKILL.md:198` | Push fallback exists. Require both executors to reconcile the exact prior outcome through integration. |
| R15 | missing | none found | Checked `commands/`, `build/` and executor helpers for a shared read-only next-action query. |
| R16 | missing | none found | Checked `install.py` and plan 132 Tasks 1–2. Selection verification alone cannot describe a complete workflow. |
| R17 | implemented-differently | `skills/creative-thinking/SKILL.md:113` · `skills/brainstorming/SKILL.md:178` · `skills/design-architecture/SKILL.md:106` | Separate decision points and ADRs exist. Return alternatives once and test consequential choices. |
| R18 | implemented-differently | `skills/develop-testing-strategy/SKILL.md:134`, `:159` · `skills/test-driven-development/SKILL.md:38` | Invalid dedup property and a blanket failing-first rule need scenario-specific tests. |
| R19 | implemented-differently | `skills/clean-code/SKILL.md:117` · `skills/clean-coder/SKILL.md:119` | Lint and scope guidance overreach. Require evidence of non-use and a bounded, possibly empty cleanup. |
| R20 | implemented-differently | `skills/describe-critique-methodology/SKILL.md:38`, `:116` · `skills/derive-roadmap/SKILL.md:283` | File presence drives repeated description. Require one completed scope and a matching critique through retirement. |
| R21 | implemented-differently | `skills/track-model-experiments/SKILL.md:75`, `:117` · `skills/describe-critique-methodology/references/spec-synthesis.md:61` | Comparisons exist. Add a predeclared two-row route and a disposition for empirical points. |
| R22 | missing | none found | Checked `agents/` and the critique prompt for a calibrated, isolated in-client alternative to Chat. |
| R23 | missing | none found | Checked `skills/writing-skills/references/micro-tests.md` and the cleanup pair for evaluated passage removal and a reversible entry-point trial. |
| R24 | missing | none found | Checked `CLAUDE.md` and `specs/baseline/` for a prospective storage comparison with retrieval proof. |
| R25 | implemented-differently | `skills/writing-plans/references/deferred-backlog.md:153`, `:283` | The existing protocol exempts watches from aging. Compare explicit intake and batch review with that baseline. |
| R26 | missing | none found | Checked `commands/`, `hooks/` and `build/` for a bounded fresh-session comparison against status alone. |
| R27 | implemented-differently | `skills/explore-data/SKILL.md:10` · `skills/validate-data/SKILL.md:42` | General checks still rely on program-specific examples. Require neutral data and intact domain guidance. |
| R28 | missing | none found | Checked `skills/explore-data/scripts/profile.py:304` and `skills/recommend-visualization/scripts/recommend.py:56` for a panel-aware seasonal diagnostic and chart handoff. |
| R29 | implemented-differently | `skills/bayesian-workflow/references/state-space.md:236` | Seasonal structure gets a mention. Require usable seasonal and calendar examples with comparable likelihoods. |
| R30 | missing | none found | Checked `skills/`, `README.md` and `NOTICE` for `recommend-llm-application` and its measurement contract. |

## Reconciliation · 18 December 2026

The gap table records the original assessment. The owner settled the following decisions against local main at `bfa962f`. The cached remote-tracking tip was an ancestor. No fetch was performed. The earlier local branch has separate history. Its single-Describe direction survives in `e227264`.

- **RD1.** Keep the 25 stages in order. R1 and R2 remain baselines. No stage has a completion stamp. Stage 1 is first and uses the shared reporter outside the frozen campaigns. Stages 20 and 23 have independent inputs. Preserve all other dependencies.
- **RD2.** Keep the private handoff policy and canonical authority in source §1. Stage 4 decides storage at design review. The §9 storage proposal has no effect before that decision.
- **RD3.** Stage 10 owns the single-Describe change. The separate approved Plan 133 now covers nine upstream entries across seven repository URLs. Its implementation remains outstanding. This updates the planning status in the historical §2 comparison.
- **RD4.** Keep the statistical and measurement work in Stages 21–24, including the Stage 21 profile contract before Stage 22 diagnostics.
- **RD5.** Plan 132 is retired after local integration. Amendment K remains in force under M. Preserve its allocation and verify the evidence for each affected surface, especially Stages 13 and 21. Require explicit rebaselining where evidence is unavailable. Plan 134 closed separately on `codex/134-document-rewrite-safety` at `d12096f`. Its implementation stays isolated, its 36 positions unused and its deployment withheld. Neither closure qualifies model behavior or completes a stage.

## Stages

This order follows the source’s safety-first priorities with one exception. Stage 1 comes first because unreliable scoring can invalidate later decisions. Stages 2–9 protect work and execution. Stages 10–12 cover methodology. Stages 13–14 make the workflow discoverable and resumable. Stages 15–20 improve guidance and evaluate maintenance choices. Stages 21–24 cover the statistical projects. Stage 25 tests optional automation last, after a cheaper status-only baseline exists.

Use the first unticked stage with satisfied inputs. A later independent stage can be ready while another input is unavailable. Reconcile changed dependencies and material changes with the owner before handoff. A finding authorizes no rollout. Do not treat private notes, open deferrals or tentative choices as approval.

- [x] Stage 1: Report evaluation results faithfully
      Objective: Repair the measurement used by later behavior trials.
      Spec: §3 (R6)
      Gap closed: R6
      Consumes: R1 and a runner outside any frozen 132 trial.
      Produces: Tested counts and verdicts.
      Exit: 4/5 shows a failure and incomplete 1/5 adds no perfect case.
      ROUTING: writing-plans

> Stage 1: COMPLETE (2026-12-18) — implemented by plan 135 (specs/plans/completed/135-evaluation-reporting-integrity.md). Its Handoff section names what Stages 2–4, 6, 10, 12, 15–19, 21 and 24–25 consume.
> Next: resume the roadmap.

- [ ] Stage 2: Prevent leaks and false success
      Objective: Correct the three diagnostic helpers with synthetic fixtures.
      Spec: §3 (R3, R4, R5)
      Gap closed: R3, R4, R5
      Consumes: Stage 1 for wording evidence and the 132 boundary for shared text.
      Produces: Redacted reports and reliable diagnostic status.
      Exit: R3 sentinel absent on both backends. R4 zero tests inconclusive. R5 incomplete cache rejected.
      ROUTING: writing-plans

- [ ] Stage 3: Protect local work
      Objective: Verify checkout identity at creation and removal.
      Spec: §3 (R7)
      Gap closed: R7
      Consumes: Stage 1 and the 132 boundary for finishing.
      Produces: A tested ownership and preservation policy.
      Exit: Wrong base stops and ignored-only, moved and launcher-owned work survive cleanup.
      ROUTING: brainstorming

- [ ] Stage 4: Make handoffs safe and minimal
      Objective: Agree on storage and unify delivery across session boundaries.
      Spec: §4 (R8), §9 storage proposal
      Gap closed: R8
      Consumes: Stage 1, the existing private policy and the 132 boundary for shared text.
      Produces: A portable launch instruction and a private residual path.
      Exit: An empty transition creates no brief and a confidential sentinel reaches only its authorized reader.
      ROUTING: brainstorming

- [ ] Stage 5: Preserve scope through both stage routes
      Objective: Carry an approved stage through retirement and reconciliation.
      Spec: §4 (R9)
      Gap closed: R9
      Consumes: Stages 3–4 and the 132 boundary for both receivers.
      Produces: Validated stage identity, scope and active-source protection.
      Exit: Both routes pass a three-stage replay with two future plans absent and no duplicated stamps.
      ROUTING: brainstorming

- [ ] Stage 6: Unify plan readers
      Objective: Make approved task identity and text stable across consumers.
      Spec: §4 (R10)
      Gap closed: R10
      Consumes: Stages 1 and 5, plan 127 and the 132 boundary for executor instructions.
      Produces: An executable cross-reader fixture set and consistent task extraction.
      Exit: Readers agree through final verification and reject malformed, changed or out-of-scope inputs.
      ROUTING: writing-plans

- [ ] Stage 7: Make task completion repeatable
      Objective: Reconcile interrupted execution without double recording.
      Spec: §4 (R11)
      Gap closed: R11
      Consumes: Stages 3, 4 and 6 plus the 132 boundary for both executors.
      Produces: One ledger contract for both modes.
      Exit: Mode switches preserve corrections and dirty, phantom, stale and duplicate closes add no entries.
      ROUTING: brainstorming

- [ ] Stage 8: Verify and review one integrated revision
      Objective: Keep evidence current through combination and the final fix.
      Spec: §4 (R12, R13)
      Gap closed: R12, R13
      Consumes: Stage 7 and the 132 boundary for reviews and dispatch.
      Produces: A durable review record and an evidence invalidation rule.
      Exit: R12 combined incompatibility fails. R13 direct-on-base and late-patch cases review the right delta and block unresolved findings.
      ROUTING: brainstorming

- [ ] Stage 9: Reconcile a branch outcome
      Objective: Join completion, finishing and later integration checks.
      Spec: §4 (R14)
      Gap closed: R14
      Consumes: Stages 3, 5 and 8 plus the 132 boundary for finishing.
      Produces: A durable outcome shared by both executors.
      Exit: Every §4 outcome replays without duplicate actions or advancement of unmerged work.
      ROUTING: brainstorming

- [ ] Stage 10: Enforce one Describe per completed scope
      Objective: Reconcile readiness, critique pairing and roadmap retirement.
      Spec: §5 (R20)
      Gap closed: R20
      Consumes: Stages 1 and 5 and the December 17 owner direction.
      Produces: A paired, versioned methodology record and bounded exit.
      Exit: Partial, stale, mismatched and repeated requests cannot start a duplicate pass. Final conformance still runs.
      ROUTING: brainstorming

- [ ] Stage 11: Test one empirical variant
      Objective: Connect direct comparisons and empirical critique points to the ledger.
      Spec: §5 (R21)
      Gap closed: R21
      Consumes: Stage 10 and the existing experiment ledger.
      Produces: A registered comparison and traceable verdict.
      Exit: Win, loss and inconclusive fixtures follow the declared rule and an unpaired result cannot be promoted.
      ROUTING: brainstorming

- [ ] Stage 12: Assess an isolated critic
      Objective: Determine whether a second critique route is justified.
      Spec: §5 (R22)
      Gap closed: R22
      Consumes: Stages 1 and 10 plus the 132 boundary if testing an adapter.
      Produces: A written isolation, quality and cost finding under `specs/findings/`.
      Exit: The finding reports isolation and measured coverage or a dry-run refusal that keeps Chat and labels quality unknown.
      ROUTING: brainstorming

- [ ] Stage 13: Check a complete workflow installation
      Objective: Resolve missing capabilities before implementation.
      Spec: §4 (R16)
      Gap closed: R16
      Consumes: Stages 4 and 9 and actual 132 install and support evidence or explicit rebaseline.
      Produces: A tested route and capability inventory.
      Exit: A partial install reports the required missing command while a viable alternative remains usable.
      ROUTING: brainstorming

- [ ] Stage 14: Show the next safe action
      Objective: Make progress inspectable without changing the project.
      Spec: §4 (R15)
      Gap closed: R15
      Consumes: Stages 5, 7, 9 and 13.
      Produces: A human and machine-readable status result.
      Exit: Repeated queries agree for blocked, interrupted and integrated cases and leave files, refs and index unchanged.
      ROUTING: brainstorming

- [ ] Stage 15: Clarify design decisions
      Objective: Align alternative selection and architecture verification.
      Spec: §4 (R17)
      Gap closed: R17
      Consumes: Stages 1 and 5 and the 132 boundary for brainstorming.
      Produces: One choice and a testable decision record.
      Exit: Delegation avoids duplicate selection and a generated ADR includes a parity check and revisit condition.
      ROUTING: writing-plans

- [ ] Stage 16: Correct test guidance
      Objective: Use evidence appropriate to each change and statistical claim.
      Spec: §4 (R18)
      Gap closed: R18
      Consumes: Stage 1 and existing test examples.
      Produces: Runnable examples and explicit test paths.
      Exit: A duplicate key refutes the old rule. Recovery, calibration, regression and characterization fixtures take the intended paths.
      ROUTING: writing-plans

- [ ] Stage 17: Bound cleanup scope
      Objective: Correct the two cleanup skills before comparing their interfaces.
      Spec: §4 (R19)
      Gap closed: R19
      Consumes: Stage 1 and existing cleanup rules.
      Produces: A correct two-entry baseline.
      Exit: An exported callback survives and an already clean or review-only task makes no edit.
      ROUTING: writing-plans

- [ ] Stage 18: Measure removal and consolidation
      Objective: Determine whether either reduction preserves behavior.
      Spec: §6 (R23)
      Gap closed: R23
      Consumes: Stages 1, 13 and 17, with independent case coverage.
      Produces: A removal and compatibility finding under `specs/findings/`.
      Exit: The finding records per-case losses, load cost, alias behavior and an explicit keep or adopt decision.
      ROUTING: brainstorming

- [ ] Stage 19: Decide future evidence storage
      Objective: Test recovery before changing where records go.
      Spec: §6 (R24)
      Gap closed: R24
      Consumes: R1 and Stage 1.
      Produces: A retrieval and retention finding under `specs/findings/`.
      Exit: A synthetic recovery drill records integrity, accessibility, costs and a recommended policy without moving history.
      ROUTING: brainstorming

- [ ] Stage 20: Review backlog intake
      Objective: Compare intake rules before changing watch treatment.
      Spec: §6 (R25), §8 intake conditions
      Gap closed: R25
      Consumes: The pinned backlog and current `/deferred` policy.
      Produces: A disposition replay under `specs/findings/`.
      Exit: The replay quantifies missed items and workload and leaves existing watches and carry authority intact.
      ROUTING: brainstorming

- [ ] Stage 21: Generalize exploration and validation
      Objective: Remove domain coupling while preserving statistical checks.
      Spec: §7 (R27)
      Gap closed: R27
      Consumes: Stage 1, reviewed source access and the 132 discovery baseline or explicit rebaseline.
      Produces: A neutral panel fixture and compatible profile.
      Exit: A later release cannot affect earlier inputs, domain markers remain available and the original JSON consumer passes.
      ROUTING: brainstorming

- [ ] Stage 22: Diagnose temporal patterns
      Objective: Link series and panel diagnostics to actual chart delivery.
      Spec: §7 (R28)
      Gap closed: R28
      Consumes: Stage 21 panel and profile plus the existing visualization router.
      Produces: Tested numerical diagnostics and graphical routes.
      Exit: Hand calculations match within entities, gaps are explicit and a chart reaches the requester.
      ROUTING: brainstorming

- [ ] Stage 23: Add seasonal and calendar examples
      Objective: Extend the existing state-space coverage.
      Spec: §7 (R29)
      Gap closed: R29
      Consumes: R2 and the existing runnable snippet tiers.
      Produces: Verified Bayesian examples.
      Exit: Both computation paths emit aligned likelihoods and address already adjusted input.
      ROUTING: brainstorming

- [ ] Stage 24: Design LLM measurement advice
      Objective: Build and test the scoped recommendation skill.
      Spec: §7 (R30)
      Gap closed: R30
      Consumes: Stages 1 and 13 with inventory checks.
      Produces: A registered, attributed recommendation skill.
      Exit: A fabricated quote fails, a labeled example reports version-specific errors and costs and near misses stay out.
      ROUTING: brainstorming

- [ ] Stage 25: Compare bounded fresh sessions
      Objective: Decide whether launching a fresh worker adds value beyond status.
      Spec: §6 (R26)
      Gap closed: R26
      Consumes: Stages 1, 8, 9 and 14 with an approved experiment scope for any live run.
      Produces: A launch and stopping-rule finding under `specs/findings/`.
      Exit: A sandbox replay stops on every blocker and a comparison or explicit no-launch finding records the decision.
      ROUTING: brainstorming

## Stage-spec stamp

Copy this line into each stage spec's Rollout note and the corresponding plan header, substituting its stage number. A directly routed plan carries the line itself.

> Roadmap: specs/software-development-workflow-roadmap.md, Stage N — on plan completion, tick the
> stage and re-validate later stages against what shipped.

On completion place this stamp under the stage. Use the retired plan path. Drop the Handoff sentence when the section is absent or reads `None`.

> Stage N: COMPLETE (YYYY-MM-DD) — implemented by plan <id> (path). Its Handoff section names what <stages> consume.
> Next: resume the roadmap.

## Completion

Read each authoritative stamp and its plan's `## Handoff to later stages`. Reconcile against the integrated target. When amending an entry, cite `plan <id>, Handoff` and date the resolution. Bring unrecorded differences, material scope changes and unmet dependencies to the owner together. Preserve settled decisions and provisional status until their gates are met.

Record the approved reconciliation in Git before the first execution handoff, once the owner authorizes commits.

Before retiring either file, run the rubric again across R1–R30 on the accumulated system. Give the implementing plan or baseline, test or path and line, deviations, finding and related deferred disposition for every verdict. A stamp alone is insufficient. Resolve each unmet row with a new stage or a conscious written deferral. Preserve shared sources until then. Do not start another Describe round.
