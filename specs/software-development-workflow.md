# Software development workflow and related skill improvements

> For agentic workers: REQUIRED NEXT SKILL: derive-roadmap — do not plan
> this spec directly and do not split it into per-subsystem plans.

Design for review · 17 December 2026 · [Staged roadmap](software-development-workflow-roadmap.md)

**Rollout note.** Initial partitioning is recorded in the companion roadmap. On return, resume that file. This is the shared source for the stages, including those with a narrower design of their own. Keep it live through final conformance. No stage, plan 132 decision, paid run or external transfer is authorized by this draft.

## 1. Outcome and scope

A maintainer should be able to close a session after any approved boundary, reopen the project with a different executor and answer four questions from durable evidence.

- Which design, stage and plan were approved?
- Which revision was actually tested and reviewed?
- What can safely happen next, and what still needs a decision?
- Which work and private information must survive the transition?

The immediate risks are lost files, leaked text, invalid green checks and review of the wrong revision. Next come repeated work, dropped stage constraints and repeated methodology rounds. The last priorities are reducing reading cost, adding statistical capabilities and testing optional automation. Evaluate context savings only after correctness is measurable.

Retain two implementation modes, one completion protocol, one decision about how to finish a branch and one reconciliation of its actual outcome per visit. Keep external PR feedback usable independently. A small change may still take the existing short path. A plan, roadmap, extra review or context file is useful only if its entry conditions hold.

### Authority and exclusions

| Fact | Durable home | What a returning reader checks |
|---|---|---|
| Intent, constraints and a design decision | Approved spec and linked architecture decision record (ADR) | Scope, approval, current revision and supersession |
| Remaining dependencies | Source-bound roadmap, stage stamp and retired plan Handoff | Stage identity, delivered interface and integration into the named target |
| Approved work | Plan, Outline, open items, Decisions and exact copy patches | Revision and patch identities against the reviewed copy |
| Execution progress | Existing per-plan ledger and evidence it references | Task membership, worktree, tested tree, outstanding findings and corrections |
| Integration | Durable outcome tied to the plan and branch or PR | Actual Git state, PR identity, reviewed head and target |
| Residual private context | Access-controlled handoff when needed | Intended recipient, matching revision and applicability |
| Deferred work | `specs/deferred_items.md` through `/deferred` | Original trigger and completion evidence |

A brief, memory entry or generated status display cannot override a newer decision in its canonical home. Stop on material disagreement, show the discrepancy once and retain the original evidence. Separate the permission to change files, transfer data, spend, merge and delete. Preserve user work during any failure. Exclude auto-merge, unsupervised retries, broad hook installation, extra reviewer seats by default, a second progress database and retroactive rewriting of evidence. Preserve unrelated local files, old plans and private material.

## 2. Baseline and dependencies

The comparison uses local `main` at `768b465` and the fetched `origin/main` at `6e1b551`. They share `b620193`. Local has three unique commits and the remote-tracking ref has five. The December 17 local one-Describe item and plan 132 are absent from the latter. The HumanLayer credit (#344) and approved upstream drift design (#345) are absent from the former. Recheck both sides before implementation. Retain both sets of decisions, avoid a reset and do not assume an approved design has shipped.

### R1. Keep the delivered infrastructure

Preserve the plan 127 review surface, plan 128 upkeep rules, plan 129 evaluation runner, plan 130 transcript scan and plan 131 subagent flags. See `specs/history.md` at 1312, 1331, 1341, 1360 and 1375 and the corresponding completed plans. The scan and subagent amendment supersede the earlier pending status. One human review covers the vertical Outline, open items, Decisions and copy patches. Keep the current review cap and existing approval path for changes. Keep actual usage private. A load count can suggest a trigger investigation and cannot by itself justify pruning a skill. No new logging hook.

### R2. Preserve direct Bayesian references

The reference-depth work landed in `d91c378`. Keep the direct links to state space, Gaussian processes and publications in `skills/bayesian-workflow/SKILL.md` at 30, 148 and 150. The separate subagent mutation reference was excluded. Evaluate it under R23 only if a discriminating test warrants the text.

### Plan 132 owns local Codex integration

Plan 132 (`specs/plans/completed/132-codex-integration.md`) and its design (`specs/completed/codex-integration.md`) record completed local integration. Amendment K still suspends qualification under amendment M. The four copy patches passed `git apply --check` on the local base. Applying just the workflow patch in a disposable clone and running `build/check_conformance.py` produced three findings against the 19,700-character post-frontmatter limit in `build/cc_guide/conformance.toml:286`.

| Candidate body | Before | Proposed | Excess |
|---|---:|---:|---:|
| brainstorming | 19,385 | 19,733 | 33 |
| finishing-a-development-branch | 19,550 | 19,720 | 20 |
| subagent-driven-development | 19,613 | 20,201 | 501 |

The final subagent completion and roadmap instructions fall beyond the reattachment boundary. **Resolve this in 132 before freezing candidates or spending on comparisons.** Recut the affected patch against the execution base, keep reachable instructions, obtain the applicable copy approval and rerun the size check and controls on the exact revision. Protect the current controls and grader until the change is deliberate. This document leaves the plan and patches untouched.

| Boundary | Coordination rule |
|---|---|
| Tasks 1–5 | Reuse verification of links and copies, canonical role generation, interaction rules and inert opt-in examples. Derive inventory from sources. Preserve the original four missing-artifact fixture. |
| Tasks 6–8 | Freeze fixtures, graders, runtime inputs and candidate text for paired trials. Protect brainstorming, dispatching-parallel-agents, executing-plans, finishing-a-development-branch, requesting-code-review, subagent-driven-development, tech-debt and writing-plans, including prompts, references and builders. Avoid changes that alter the runner or selection counts mid-comparison. |
| Task 9 | Read the published support matrix and limits. Revalidate affected scenarios on the integrated revision. An unavailable client, declined trial, unsupported feature and failed claim are distinct outcomes. |
| If 132 changes or stops | Record its actual disposition and new baseline. Reconcile the affected prerequisites and tests before touching a shared surface. Independent fixture and helper work can proceed outside the frozen experiment. |

In the roadmap **132 boundary** means this coordination check is satisfied for the exact files involved, by integrated results or an explicit rebaseline after a change of scope. It does not require running 132 for unrelated work. Do not mistake a role description for enforced permissions or infer hosted authority from local tests.

### Separate commitments

- **One Describe.** Local commit `768b465` adds a requirement at `specs/deferred_items.md:6669`. R20 owns the remaining implementation and retirement change.
- **Upstream drift.** `6e1b551:specs/upstream-drift-check.md` is approved. Neither checked tree has the proposed `build/upstreams.toml` or an implementation plan for that design. Resume it independently with writing-plans once its source is present. The introduction reports six repositories, while the table at lines 75–83 lists seven distinct repository URLs across nine entries. Reconcile that count when planning. Preserve path-scoped local Git queries, offline marker check and weekly advisory job. A behind result fails that job. It never edits a pin or gates a local commit on a network call. Retain #344 credit in the plan layout. The human Superpowers assessment at deferred line 4967 remains separate.
- **Private work.** No machine-local settings, private decision text or user data belong in the public plan, evidence or registration. An external owner action can be reported as unavailable without naming private details.

### How to read the requirements

R1 and R2 are regression baselines. R3–R21 and R27–R30 describe target behavior for review. R22–R26 require a written decision based on evidence. Keeping the current approach is a valid outcome of those investigations. An approved partition establishes scope and order. Each open design still gets its own decision before implementation.

## 3. Safety and evidence

### R3. Default to a report

Every `tech-debt` scan backend, including the fallback and incidental TODO sections, reports only safe location, category and count. Exclude matched lines and sensitive filenames or paths where needed. Inspect stdout, stderr and saved output with a synthetic secret in multiple categories. A never-tracked notebook survives unchanged. Conversion, execution, remediation and deletion each require appropriate scope and authority. A gitignored file is still user work.

### R4. Make diagnostic failures explicit

`systematic-debugging` distinguishes a reproduced failure, a valid clean result and an inconclusive run. No collected tests, invalid arguments, interrupted or unavailable runners and broken setup cannot yield an all-clear. Preserve the failing invocation and test order in safe form. Check a known polluter, a healthy suite and an empty file. Three misses trigger a review of assumptions, evidence and architecture. Remove categorical diagnosis and unmeasured performance claims.

### R5. Verify the documentation toolchain

`document-python-package` names Great Docs at discovery. Validate all five required skill files, their release and provenance on cache hits. A marker alone, stale version, partial directory or failed repair must block readiness. Repair only from the reviewed pin within existing permissions. Run fast affected examples after a package change, including changed dependencies behind frozen renderings. Preserve unaffected caches. Keep the wider all-frozen-example gate separate.

### R6. Make evaluated claims auditable

Use the existing `writing-skills` runner. For each arm report planned, observed, valid and missing counts, threshold met, observed failures and complete perfection separately. Four out of five passes can meet a four-pass bar with one failure. One out of five observed passes is incomplete and contributes to no all-pass denominator. Zero valid cells is unavailable. Show missingness even when complete cells pass. Retain human calibration before relying on a machine grader. Reuse registered suites manually while whole-suite regression is gated.

### R7. Protect the checkout throughout its lifetime

Have `using-git-worktrees` record intended local base, actual head, target, branch, worktree identity and creator. Verify them after native or Git creation. Use a portable variable other than `path` in zsh, quote paths and check every directory change. Refuse to work in place if isolation is required. Preserve unpushed commits, detached or launcher-owned work and dirty primary checkouts.

Before removal, inspect tracked, staged, untracked and ignored paths, nested repositories, other worktrees and branch movement. Preserve on error, uncertain ownership or unclassified content. Remove only proven disposable owned scratch within authority. Recheck immediately before deletion. Exercise an ignored-only file with clean ordinary status, a moved tip, a wrong base, a dirty main tree and a changed directory name in disposable repositories. Repeating cleanup must preserve all new work.

## 4. Design, handoff and execution

### R8. Send a launch instruction and only necessary context

Use `prepare-handoff` as a sorting step at both design-to-plan and plan-to-execution boundaries. Keep decisions in their approved homes. With no residual facts, link the approved artifact and give the receiver, revision, stage if any, worktree, first check and next stop. If review is pending the receiver stops there. The execution launch names the chosen executor, intended base and reviewed plan and patch identities. A missing choice does not authorize a switch to subagents. A real brief holds only residual decisions with provenance, exclusions, unresolved gates and destination. Check sources and scope risk. No extra reviewer for an empty transition.

Reconcile `rules/pr-lifecycle.md`, the two executors, the delivery rule and storage together. See §9 for the proposed storage ruling. Until resolved, keep the current private behavior. Never expand contents into a command, log, commit, PR, history, unapproved memory or unauthorized reviewer context. A private choice with public consequences needs a separately approved public formulation. A fresh reader checks revision, expiry and conflict against the current artifact before use. A stale or missing private reference cannot grant permission. Test zero residuals, one synthetic confidential decision and an obsolete brief on a second worktree. Do not migrate existing briefs automatically.

### R9. Keep a stage in scope through retirement

Bind every roadmap to its source and reviewed revision. Carry `Roadmap: specs/<name>-roadmap.md, Stage N`, included IDs, exclusions and global invariants through a direct plan or through the brainstorming Rollout note into the plan. Check stage existence, inputs and exclusions before work. Limit self-review to this scope. Preserve ordinary plans. Use the original source together with any stage spec. An active roadmap protects its source even when future plans do not exist.

Run a three-stage fixture through both routes with fresh sessions. Include a missing marker, Stage 999, an unapproved scope expansion, a changed interface, a settled amendment and a blocked answer. Require the plan Handoff, tick, dated stamp and history once. Reconcile against the integrated target. Keep a provisional partition distinct from a settled one and an unresolved research choice. A no-change replay writes nothing. Retire only after whole-system conformance.

### R10. Give every plan reader the same task boundaries

Make validation, brief extraction, execution, completion and history agree on one ordered task set, allowed heading depth, fence character, length and indentation, section order, references and approved patches. Share a reader where installation permits, otherwise one conformance corpus. Reject zero tasks, duplicates, phantom tasks, ambiguous nested headings, misplaced open items, invalid stage scope and changed approved inputs before any edit. Keep fenced examples literal through the last verification step, including tilde, long and indented fences. Test existing archived formats as compatibility inputs without editing them. Reopen only the changed decisions and affected patches. Batch all required plan questions once in either executor.

### R11. Resume from one ledger

Keep `executing-plans` for coupled work and `subagent-driven-development` for independently reviewed tasks. Bind ledger ownership to the approved plan revision, task identity, base ancestry, worktree, executor and test evidence. Verify the tested revision and clean relevant tree before and after the command. Record a completion only after success for a real task. A no-change outcome needs an explicit reason, authorization and evidence. Reject dirty README-only success, an unknown task, test-time mutation and a repeated or racing close. An identical retry may report the existing result without appending.

Read both `Ruling:` and `Deviation:` on either path, including interface changes, prior facts, unresolved questions and late fixes. Preserve history and flag conflicting legacy entries for resolution. Test inline → subagent and the reverse after interruption before and after recording. An authorized mode change keeps the same plan owner. A conflicting ledger owner blocks a takeover. Only one controller writes progress. Keep worker test order consistent with the controller and independent per-task review specific to the subagent path.

### R12. Bind verification to what changed

`verification-before-completion` associates each claim with revision or tree, relevant inputs and environment, command, exit, collected count where applicable and evidence location. Distinguish current verification, historical evidence and unverified claims. A replay without change may reuse valid evidence. A new input, rebase or late fix invalidates affected evidence. Explain nonrepeatable checks. Treat incremental mutation screens as provisional wherever full evidence is required.

`dispatching-parallel-agents` remains explicit. Name a single integrator, assignments and shared contracts before dispatch. Independently passing changes that conflict on one interface must fail the combined-tree check. The integrator owns reruns and resolution. Keep guards and disclosure boundaries intact.

### R13. Use one review record through the last change

`requesting-code-review` and `receiving-code-review` share a record of base, head, covered inputs, reviewer identity and independence, severity, evidence, disposition, fix revision and verification. Use the saved pre-task base for authorized direct-on-base work. Preserve the empty-range guard. Include behavior-bearing patches under `specs/`. Exempt only identified mechanical bookkeeping after checking its content. A blocking Important or Critical finding prevents a ready verdict until resolved according to the approved policy.

Check each finding technically. An unclear API request blocks dependent edits while an unrelated typo can proceed. Keep a reasoned rejection, an accepted fix and an unresolved question distinct. Both executors request final review once for covered work, then route late changes, including those triggered by completion, through verification and appropriate delta review. Save minimal evidence before deleting scratch. Use identical second-opinion rules at finish, including explicit external-transfer authority, same-family exclusion and distinct declined, waived, unavailable and failed states. A required check cannot silently become optional.

### R14. Finish once and reconcile the result

Keep the `Plan Completion Protocol` heading in `writing-plans`. Its detailed steps may move to a reachable reference with tested pointers. After the final fix and review, complete the record, stage Handoff, status, history and retirement exactly once. Retain shared sources under R9. Both executors then invoke `finishing-a-development-branch` once. Preserve the deferred gate. A resumed run reads the durable outcome and current state before offering any choice.

| Observed state | Permitted continuation |
|---|---|
| Verified local integration | Verify target and owned worktree, then offer reconciliation if staged. |
| PR open or updated | Inspect that PR. Preserve worktree. Invalidate uncovered work on head change. |
| Pushed only | Report comparison URL and missing PR. Never claim creation. |
| Kept, closed without merge or discarded | No roadmap advance. Preserve work unless a specific discard was authorized. |
| PR merged | Verify PR identity, accepted head and target integration, including squash and rebase. Recheck tips and ownership before any cleanup. |
| Ambiguous or conflicting evidence | Hold. Report the smallest missing fact. An absent API response proves no disposition. |

Prove idempotence by repeating every outcome, including after the branch name has been reused. No duplicate reviews, PRs, commits, ticks, deletions or automatic moves to another stage.

### R15. Expose the next safe action

Provide a read-only status operation with matching human and structured output. Derive state from §1. Return source, scope, approved revision, active task and mode, evidence currency, missing capabilities, blockers and the single permitted next action, or a clear refusal. Resolve by explicit identity. Never select the newest filename as a substitute. Reconcile private context only with the intended reader. No progress file, side effects, auto-advance or credential disclosure.

| Example | Expected answer |
|---|---|
| Approved stage with an open design | Brainstorm the cited stage and carry its marker. |
| Approved plan, matching ledger, interruption after Task 2 | Validate evidence and locate the first incomplete task. |
| Ledger owner differs or plan changed after review | Explain the mismatch and withhold execution. |
| Completed work and open PR | Inspect the existing PR. Do not rerun finishing. |
| Integrated stage and unseen Handoff | Resume the identified roadmap for reconciliation. |

Use the state and dependency ideas from OpenSpec and the prerequisite checks in Spec Kit only where they reduce uncertainty. Register any borrowed material and verify its revision and license before adoption. A read-only report must work in a clean clone with no optional client. Repeat with offline, ambiguous and stale inputs and compare files, index and refs before and after.

### R16. Check workflow availability before editing

Offer an opt-in workflow selection or preflight above 132's installation verification. Distinguish mandatory, alternate, optional and unavailable routes. Require one viable executor and its required commands. Do not install both executors by implication or convert bare-name handoffs to hard dependencies. A missing required command must be visible before editing. Preserve selected subsets, existing dependency checks, licenses and offline use. Cover complete and selective Claude, Codex and agy layouts, links and copies. Distinguish static layout evidence from live behavior. Use the actual 132 matrix and avoid expanding the frozen client guide or claiming untested parity.

### R17. Ask for each choice once

`creative-thinking` returns actionably different alternatives to its caller when invoked by `brainstorming`. A direct request can select its own next step. Distinguish an open research goal from a named feature. Respect delegated technical choices. Apply the Questions → Research → Structure → Plan → Implement sequence selectively. Resolve factual uncertainties in the repository, then use the existing vertical Outline and one plan review. Add a research artifact only when it preserves independently consequential evidence.

`design-architecture` adds verification and a revisit condition to the ADR template, example and scaffolder. Link the decision from the spec. A computational backend change should have a parity fixture and a stated failure that would reopen the choice. Test a delegated decision, a contested assumption and a direct request without duplicate selection.

### R18. Match the test to the claim

Preserve the distinction between `develop-testing-strategy` and `test-driven-development`. Locate an existing strategy before creating one. New behavior and regression fixes require the intended failing observation before implementation. Existing behavior or a refactor can start with a passing characterization and must finish with parity. Preserve inherited changes. Do not erase a user's work to manufacture a failing test.

Two inputs containing the same key disprove the current concatenation claim. Test deduplication idempotence, key uniqueness, survivor and order separately. Label quantiles 0.03 and 0.97 as an equal-tailed interval. A fixed-truth check is a smoke test. Use analytic or deterministic checks for inexpensive correctness and repeated prior-predictive rank checks for calibration. Keep layout tests separate from sampler fits. Classify tiers by measured cost and state numerical tolerances and environment.

### R19. Correct cleanup semantics before testing consolidation

`clean-code` treats F401, F811 and F841 as evidence about imports, redefinitions and local assignments. A callback or public export requires separate evidence. Group related modules along the dimension that localizes likely changes. A third similar file prompts a cohesion and API review. It alone cannot justify a move. Align `clean-coder` with a single scope rule. Include only edits necessary to the named task, separate tidy and behavior changes, respect prior refusals and permit zero changes without fabricated citations. Test an untouched adjacent function, a public callback, a clean diff and a review-only request.

## 5. Methodology after implementation

### R20. Describe a completed scope once

`describe-critique-methodology` owns readiness and pairing. The December 17 owner direction supersedes the earlier suggestion to retain another Describe round. Require all code for the declared target to be implemented, with a completion record and working outcome. One working slice is insufficient. An unfinished system cannot be renamed as a module to bypass readiness. No working outcome routes to the existing new-project entry. Partial implementation returns to the current development path.

Maintain an external provenance record with scope ID, completion evidence, source revision, description digest and critique identity. Keep identifiers out of the mathematical description. Reuse a current description. Wait for a critique or synthesize only its matching return. A filename containing “review” is insufficient. Settle ambiguous legacy pairs once. A commit alone never resets the limit. On material drift, identify affected assumptions, version the corrected slots, preserve the old pair and adjudicate applicability before synthesis. Refuse a duplicate Describe for the same scope, including at roadmap retirement. A genuinely new scope needs explicit identification.

Retain focused module and whole-method questions. Preserve claim locators, staleness checks, approval and the accumulated conformance audit. A bounded result that fits one cycle can leave by the existing single-stage exit. Record routing as fulfilled. Any earlier shortcut must preserve backlog and scope checks and change both sender and receiver together. Test the fifth attempted pass, a wrong sibling review, an unrelated commit, material drift and retirement.

### R21. Route empirical questions to a comparison

For a single variant versus an implemented baseline, use `track-model-experiments` directly without forcing a methodological essay. A soundness question stays on the argument and literature path. Proposed triage disposition `test` requires an unresolved empirical claim, claim ID, named criterion, comparable data, budget, decision rule and stop condition before fitting. Record the ID and rule in the hypothesis with a parent baseline. Use existing score or pointwise likelihood conventions. No extra column or disposable spike.

If the baseline cannot be reconstructed or the metric, split, vintage or uncertainty is incomparable, stop or record inconclusive. Preserve losses. A result can inform acceptance or rejection with a ledger citation. Building a winner still requires normal implementation and review. Test a win, loss, unresolved result and a near miss involving tuning or a single model. Keep genuine unresolved points visible.

### R22. Evaluate a blinded in-client critic

Produce a finding before introducing a new role. Compare existing interactive Chat with a description-only web critic and, where supported, isolated research. Require isolation from the repository, tools that read it, inherited context and prior verdicts. A tool list alone is insufficient. Retain Chat and adjudication. A one-pass return is input to triage. Agree on the reference pair, blinded scoring, authorized materials, budget and acceptance rule before any live run.

Report accepted points recovered, valid novel points, false or unverifiable citations, owner effort and cost. A failed isolation test disqualifies the candidate. If no authorized comparison is possible, document the dry-run evidence and retain Chat with efficacy explicitly unknown. Never publish the private pair. A new role or saved workflow requires a separate adoption decision and applicable runtime checks.

## 6. Reduce overhead with evidence

### R23. Test removal and a single cleanup entry point

Use a passage-removal arm alongside the current wording and the no-guidance control. Freeze targeted and neighboring cases. Verify a case can distinguish the guidance before crediting a deletion. Compare per-case bars, trigger precision and recall, rule compliance, failures and loaded context. Insufficient or uncovered cases yield no deletion. Examine a soft reserve below 19,700 characters, especially in planning, finishing and roadmap work. Measure reading a moved reference and the excluded `mutants.md` pointer. No blanket cuts to meet a proposed reserve.

Pilot one discoverable cleanup entry with a manual compatibility alias against two entries. Keep all 23 capabilities. Require no unauthorized edits, preserved public imports, successful alias and selective installs and no material loss on preregistered cases. Otherwise retain the pair. Recheck rules, references, inventory, provenance and generated adapters before any later migration. Preserve separate design, review, testing, executor and methodology roles. A finding can reject the change. No deletion follows from this draft.

### R24. Decide where future evaluation evidence lives

At the local snapshot 11,163 of 12,891 tracked files belong to `specs/baseline/`. Compare continued in-tree storage and a prospective external store with durable retrieval, access, checksums, retention, cost and a recovery drill on synthetic evidence. Keep registrations, kits, findings, provenance and stable locators in the tree. Keep old history intact. Inability to recover evidence favors the current layout. No unsolicited upload or migration.

### R25. Evaluate intake and watch review

Replay the current rules and a proposed rule requiring observed impact for speculative process changes on a sample of real backlog dispositions. Preserve immediate intake for defects with concrete evidence, safety issues and owner requests. Compare lost defects, recurring maintenance and reviewer burden. Consider a dated batch for dormant watches. Only an owner decision changes policy. Preserve `/deferred` as the sole promotion and carry-clearing route and preserve the existing gate throughout.

### R26. Evaluate a bounded fresh-session runner

Use a written comparison of current manual practice, status only and a fresh launch supplied with the same bounded task. Borrow the bounded fresh-process pattern from snarktank Ralph. The Ralph Wiggum same-session Stop-hook pattern cannot test context isolation. Keep the existing plan and ledger as the only execution state. Consult R15 before every proposed start. Cap tasks, attempts, time and cost. Stop at any unresolved approval, uncertain base, repeated failure, no progress, invalid evidence or exhausted cap. Exercise interruption, restart and duplicate dispatch in a sandbox. No authority to push, merge, discard, transfer, spend or override a stop.

Compare matched tasks across repositories and runtimes. Record successful completion, repeated steps, missed findings, owner interventions, time, context and cost. Compare outcomes by stratum and report missing cells. Without clear benefit or permission, retain manual status. A dry run can establish a no-launch finding but cannot establish effectiveness. No installed loop, new progress file or runtime hook is part of the experiment.

## 7. Statistical practice

These are additional projects. Each has its own scope and verification. They share the development safeguards and can move independently of the automation pilot. Preserve the exclusion of entity resolution, estimation or calibration for nonprobability samples, and a dedicated missing-data or disclosure review. Keep specialized federal-statistics and classification skills specialized. Avoid opportunistic rewrites of their examples elsewhere.

### R27. Make exploration and validation general

Remove the unsupported provider comparison promise. Keep the six validation sections, vintage and as-of checks and non-graphical exploration. Design a neutral synthetic panel with keys, differing release dates, revisions, sentinel ambiguity, entry, exit and imbalance. Test that a later vintage cannot change an earlier result. Retain valuable domain facts through the existing specialist where genuinely absent, with consistent pointers and README. Distinguish a legitimate “N” in a yes/no column from a domain-specific suppression code using explicit marker selection. Preserve the existing profile JSON keys.

Evaluate the seven supplied sources for diagnostics, cross-file consistency, recomputation and comparisons with reference distributions. Record a source-to-decision table, version, attribution and review of permissible reuse before adapting text. Separate diagnostics from treatment. Use original wording and synthetic examples. Leave source files outside version control, in place and out of evidence bundles. Validate touched Polars blocks against the repository pin and check existing notebook and figure routes. Re-register changed prompts or descriptions, including the provider query. Preserve the old trigger kit and compare near misses with domain-specific requests. Check the plan 132 discovery fixture before any trigger change.

### R28. Add time diagnostics and chart routing

Extend exploration for one series and panels. Candidate inputs are time, value, entity and season length. Consider lag-one and seasonal autocorrelation for levels and first differences, plus within-season summaries. Decide how to handle duplicate dates, irregular cadence, missing periods, short and constant series. Never cross an entity boundary or silently treat a gap as a one-step lag. Compare against hand-checkable series, including a panel with opposite patterns. Reconcile definitions with neighboring scripts. Keep new JSON fields additive and old consumers working.

Keep graphical choices and rendering in `recommend-visualization`. Test an autocorrelation or seasonality request through to a usable chart and a general multivariate request. Consider lag, seasonal subseries, quantile and dependence views as the use cases warrant. Check source quality independently of the data-practice readings. No default model fit or destructive transformation.

### R29. Extend the existing Bayesian reference

Add seasonal and calendar choices to the state-space reference. Evaluate dummy and trigonometric seasonality, trading-day, holiday, leap-year and period-length effects with identifiable constraints and advice for preadjusted input. Test neutral examples for Kalman and scan paths with finite, comparable per-observation likelihoods. Verify imports, execution and likelihood alignment under the repository's snippet tiers. Preserve the workflow, visualization reference and existing discovery links. No new seasonal skill.

### R30. Recommend LLM applications as measurement designs

Design `recommend-llm-application` for structured extraction, labeling, classification, retrieval and similar analysis. Require a task definition, output schema, verifiable quotes, independent hand labels, error estimates with denominators and uncertainty by prompt and model version, monitoring, revalidation and cost. Use an invented example including an invented quote that must fail. Compare a simple baseline with retrieval, fixed workflows and agents only when justified. A recommendation memo is the proposed endpoint. Exclude framework APIs, model training, general model evaluation and skill authoring.

Test positive and near-miss routing under pressure. Verify method sources and any borrowed material before release. Register an original skill with its license, metadata, attribution, inventory and applicable notices, docs and runtime checks. Rerun inventory-sensitive 132 tests. No disclosure of private examples or new capability claims without evidence.

## 8. Reconciliation register

The December 11 inputs are historical leads. The following record replaces stale execution cues for this design. Keep the original private briefs intact. A reference below identifies a topic and decision number without reproducing transcript text.

| Input | Verified disposition at the two snapshots | Remaining home |
|---|---|---|
| Methodology loop, defaults 1, 9, 10 | Module scope, staleness checks and single-stage exit exist. One-time readiness, identity pairing and maintained slots remain open. The December 17 direction supersedes repeated description. | R9, R20 |
| Methodology, 2–5 and 6–8 | No calibrated isolated critic or prespecified triage-to-ledger route. Interactive critique and comparison primitives already exist. | R22 and R21 respectively |
| Missing practices, 1, 2, 4, 5 | Reference links, harness and transcript scan including subagent flags shipped. No new scan or hook. Recompute old counts. | R1, R2. Separate pointer trial in R23. |
| Missing practices, 3, 6, 7 | Removal and reserve, evidence location and intake policy remain open choices. | R23, R24, R25 |
| Statistical practice, D1–D5 and defaults 1–11 | Generalization, numerical time checks and the graphical route remain open. Existing profile and chart scripts are starting points. | R27, R28 |
| Statistical practice, D6 and default 12 | Reference link shipped. Seasonal and calendar guidance still thin. | R2, R29 |
| Statistical practice, D7–D8 and defaults 13–17 | Named skill absent. Preserve the measurement remit and exclusions. | R30 and §7 |
| Earlier projects mentioned by the briefs | Plan review, Claude upkeep and the evaluation harness are retired plans. Pending cues in old notes do not reopen them. | R1 and their own deferred entries |

### All open deferred entries

Snapshot of `specs/deferred_items.md` at `768b465`. The stats helper reports 133 open, 608 ever closed, 99 watching or held and one older than 45 days. The groups below are disjoint. Numbers are original first-line locators, never durable IDs. On resume resolve the section heading and first words at the pinned commit against current entries. A missing or changed item needs a history check. A stage association does not tick, promote or alter a trigger.

| Group | Count | First lines in the pinned file | Handling |
|---|---:|---|---|
| Related installation and runtime checks | 15 | 4, 123, 130, 194, 2166, 2172, 4185, 4391, 5114, 5881, 5882, 6216, 6331, 6390, 6417 | R8, R12, R16. Respect soft handoffs, current runtime scope and owner-home evidence. |
| Plan, stage and handoff contracts | 16 | 809, 1016, 3441, 4636, 4697, 5836, 6300, 6325, 6525, 6538, 6546, 6594, 6601, 6604, 6607, 6610 | R8–R11, R17. Include directly relevant failures. Recheck exact triggers on wording, citations, ownership and history. |
| Reviews, evidence and integration | 14 | 4224, 4407, 5332, 5381, 5398, 5408, 5761, 5774, 5785, 5796, 5806, 6430, 6507, 6514 | R7, R11–R14. Preserve separate gate, explainer, mutation and cost evidence. |
| Diagnostics, documentation and testing | 13 | 727, 1897, 2433, 2443, 2449, 2452, 2462, 2468, 2473, 2476, 4368, 4437, 6093 | R4, R5, R18. Preserve separate framework/version and runner triggers. |
| Evaluation and authoring | 19 | 4044, 5703, 5712, 5715, 5721, 5727, 5927, 5944, 5950, 5982, 5996, 6015, 6629, 6633, 6638, 6643, 6648, 6653, 6661 | R6, R22–R24. Preserve isolation and calibration. No removal from usage counts. |
| Methods, data and statistical skills | 13 | 71, 82, 113, 258, 369, 3203, 3407, 3455, 3588, 3596, 6381, 6386, 6669 | R20–R22, R27–R30. Keep target-specific evidence and original evaluation boundaries. |
| Backlog policy and existing gate | 4 | 3556, 4261, 4270, 4279 | R25. L3556 remains a distinct carry decision. |
| External upkeep and hooks | 8 | 2560, 2980, 2983, 2986, 3630, 4967, 6363, 6455 | Separate channel, deployment, drift and tool decisions. R26 must not depend on the Stop hook. |
| Other maintenance | 31 | 285, 340, 493, 500, 507, 576, 942, 1717, 2176, 2179, 2181, 2250, 2276, 2282, 2287, 4335, 5008, 5026, 5038, 5052, 5435, 5566, 5748, 6233, 6242, 6521, 6522, 6559, 6616, 6620, 6624 | Leave with existing owners. Includes guide tooling, writing style, classification updates, CI, wiki, causal design and version work. |

### Conditions that matter during execution

| Original lines | Decision or test to preserve |
|---|---|
| 4, 194, 2172, 4391, 5114, 6216, 6390 | Preflight is separate from conformance, standing rules, cache access, launcher parity, real owner-home license loading and aliased install roots. No implicit installation. |
| 258, 369, 3588, 3596, 6381, 6386 | Verify domain fit and targeted staleness. Preserve independent scoring versus leakage checks and actual chart rendering. Block cross-split paraphrase leakage. Repeat or qualify one-repetition cells. |
| 3556 | Model lifecycle V2 has used its carry. Keep the real noise-rule discriminator as its condition. Surface through `/deferred` before merge or PR. This roadmap does not renew or clear it. |
| 4261, 4270, 4279, 4636, 4697 | Keep marker discrimination, genuine lost items, merged retirements, no-change replays and cleared-session history evidence separate. |
| 4368, 5881, 5882, 6093 | A zero-collection bug is distinct from wrapper behavior or registry detection. A redacted scanner does not establish live fork permissions. Preserve the worktree wording watch. |
| 4967, 6455 | The #345 table records v7.1.0. Confirm that release against the original trigger, probe claims and update the assessment, citations and notices together. Respect both STE review triggers. |
| 5332, 5761, 5774–5806 | Require evidence from an actual two-suite task for the revert item. Count qualifying code plans with confirmed Codex final review, separate code and test catches and compare marginal cost with the prior 0.56 behavior findings per task. Disclose insufficient samples. A screen cannot stand in for a required full run. |
| 5398, 5408, 6507, 6514 | Preserve the branch-explainer hold. Correct adjudicator inputs before any separately authorized rerun. |
| 5703–5727, 5927–6015 | Maintain reviewer isolation. Void contaminated trials. Require a discriminating file-only guard and stronger controls before moving instructions, renaming or compressing. |
| 5836, 6669 | Resolve both storage questions in §9 before amending the earlier decision. Apply the newer single-Describe requirement in R20. |
| 6300, 6325, 6525, 6538, 6546 | Keep approval vs blocked-answer, unseen partition, mixed amendment, later re-ask and O5-free control cases. Preserve the owner decision if the control is clean. Recheck a citation only when reusing its arm. |
| 6417, 6430, 6594–6610 | Recheck omitted-model guidance after 132. Preserve prior post-fix and ruling passes. Address the inline gate's 3/5 prohibited-revert result. Compare Outline recall with identical scoring. Test the three parser cases and one question batch. |
| 6629–6661 | A regress command waits for the first 20 hand-read replies and valid calibration. Retain the pointer misses, malformed-input, hash, pin and ledger watches. Zero cells and task-brief attribution limit usage inferences. |

## 9. Decision points and rollout

**Proposed storage ruling, pending confirmation.** Use a Git-ignored `specs/handoff-briefs/` for necessary transient briefs, with an access-controlled external fallback across checkouts. Verify ignore behavior and refuse tracked destinations. Ignore rules alone do not ensure confidentiality. For sensitive material prefer a private external location and minimal authorized disclosure. Specs, plans and the ledger remain authoritative. Do not archive brief contents on completion. This would amend Decision 5 in `specs/completed/handoff-briefs.md`. Alternatives are retaining the private cache and ignored fallback or committing public pointers only. Adopt no change until both privacy and authority are settled.

**Proposed partition.** Keep the statistical projects in this roadmap as separable stages. Their concrete design choices remain open. Keep approved upstream monitoring under its own source and the local Describe decision in R20. The drift tracker and the single-Describe change are distinct. Verify any additional TODO identity privately before expanding scope.

**Verification and stopping rules.** Apply repository provenance, licensing, conformance, body limits, bare cross-skill references, dependency checks, targeted suites and commit lints. Edit canonical assets and regenerate adapters. Exercise wording changes against registered baselines, pressure cases and appropriate controls before adoption. Keep original kits intact. Separate discovery, compliance given loading and cross-session performance. Freeze versions, paired inputs, budgets and stopping criteria. Blind grading where appropriate, record adverse results and use fresh readers who have not seen the scoring key. Test rollback by restoring the prior behavior in a disposable copy. Never spend or transfer without the applicable authorization.

For findings, a defensible retain-current decision is a useful exit. Unavailable evidence is neither a pass nor a reason to make a change. Report its limit and the event that would reopen the question. For implementation stages, lack of evidence keeps the gap open. Every new plan scopes its review to the cited requirements and shared constraints, records intentional deviations and gives later stages a concrete Handoff. Re-run all 30 requirements before retiring this source.
