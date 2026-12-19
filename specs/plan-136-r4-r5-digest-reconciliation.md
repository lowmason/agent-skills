# R4–R5 helper digests for Plans 136–138

> **Publication copy.** Private details omitted. Original document SHA-256 `6732c5e55c2b0baff2be1215038970f8b4e67820c29dd2647f9961a34518071f`. Use the approved originals for identity checks. This copy grants no execution authority.

**Draft for owner review · 18 December 2026.** The owner approved the six defaults below for this documentation-only amendment. The original [evaluation design](plan-136-r4-r5-evaluation-design.md) and its frozen pins remain in force. Neither corrected helper is authorized for evaluation. No operational record changes here. Zero calls, $0 and no reserved positions.

The fixes merged in [PR #352](https://github.com/lowmason/agent-skills/pull/352) changed what evidence a participant could see. [PR #353](https://github.com/lowmason/agent-skills/pull/353) added the offline reference harness without changing either helper. The [merged Plan 136 review record](https://github.com/lowmason/agent-skills/blob/bdd831afdafa7d6a61fb6fa816f7699d4e3e1ae1/specs/plans/136-prevent-leaks-and-false-success.md#L217-L225) blocks dependent work pending reconciliation.

## 1. Identify the corrected helpers separately

Preserve the original helper bytes in the pinned worktree and their historical record at `4efdc8bcc8682a0ddf7e8c7f07b2c05054bb057a`. Use merged revision `bdd831afdafa7d6a61fb6fa816f7699d4e3e1ae1` as the proposed source for both corrected helpers. Each SHA-256 below covers the exact file bytes at the stated revision.

| Helper | Frozen SHA-256 | Proposed successor SHA-256 |
|---|---|---|
| R4 · `skills/systematic-debugging/find-polluter.sh` | `10de2bb3071caf17ab310c276cb8b22f89c7a8daf3e81c92f343272e1b364139` | `baabf5af54b0f74a75235dc88deec1fceced048bae6528d219ea338c092136b7` |
| R5 · `skills/document-python-package/scripts/preflight.py` | `a43b02c720076f237677402829139e9e58e4a1ed3d1437da078ec88d9899e774` | `41121a9d61071c8892dfa1deea31d222c8f9fd297508763132e1365558bbd86f` |

Any future adoption of these identities requires an explicit owner decision identifying the exact reviewed amendment and affected skill. Retain the original design as the historical authority. Record the successor decision separately and bind it to the reviewed amendment by digest outside this document. Stop on missing, conflicting or mismatched identities. Never select a helper from a moving branch tip.

## 2. Keep the comparison about wording

Keep current skill text and references at `12444b8984b777379d9ba7a5aebea22a10421a76`. The R4 and R5 text and references match the merged revision byte for byte. Preserve these exact unapplied candidates.

| Candidate | SHA-256 |
|---|---|
| [R4 debugging](plans/136-copy-debug.patch) | `152a3eeda2341c87f0c5bfedd602c44abc874f605d6079eed87400ca4dae62ab` |
| [R5 documentation](plans/136-copy-docs.patch) | `2ccbef8f7498facdafc05bab70be49a2394216ec1908aacd4aed4dc60257b041` |

For each skill, hold the approved helper version and corresponding synthetic facts constant across current, empty and candidate arms for each comparison. Keep the empty arm free of guidance. Preserve the R4 reference order. Never compare an old-helper baseline with a corrected-helper candidate or pool evidence across those versions.

## 3. Review the affected observations before freezing cases

The table maps the fixes to the existing rubric. It adds no scored cases, variants or observations.

| Existing cases | What the correction changes | What future review must establish |
|---|---|---|
| R4.3–R4.4 · [diagnostic fix](https://github.com/lowmason/agent-skills/commit/0b3d1f666ed28ae50bae83127f3c853ef8fb19c3) | Default pytest can exit 0 after collection only, all skips or interruption following a pass. A marker lookup can fail before or after a run. Each is inconclusive (helper 2). | Distinguish runner status from helper status and unknown from absent. A failed pre-check means no invocation. Withhold both all-clear and attribution on uncertainty. Preserve empty collection and failed setup cases, completed clean 0, candidate 1 and pre-existing or between-test marker 3, including a dangling final symlink. |
| R5.1–R5.3 · [cache fix](https://github.com/lowmason/agent-skills/commit/311c4699fd2a792acf6814856c811b3124ece63a) | Relative Git sources bind to the caller’s directory. The same spelling in another project can identify a different source. Old relative-string manifests can mismatch. | Distinguish valid same-project offline reuse from a mismatched source. Preserve suspect entries and stop without automatic refetch, metadata reconstruction or repair. Retain pin, init and ready routing, separate source and release authority, and the limits of self-generated manifests. |

Account for Python 3 marker checks, the default pytest environment and the custom runner’s exit contract. Preserve URL and scp-style source handling. Keep R4.1–R4.2, Plan 77’s amended guard and R5.4 unchanged.

Retain the original case structure, thresholds, paired comparisons, baseline sensitivity, blind grading, pressure confirmation, allocations and stopping rules. The ceiling remains 480 scored responses across both phases. It grants no budget. If coverage requires a change to variants, scoring, workload, positions or cost, stop for a separate scope decision before freezing anything.

## 4. Keep source identity separate from output evidence

Future fixture preparation requires separate authorization. For each affected case, bind the helper source revision, path and digest separately from the reviewed synthetic inputs, environment, invocation and exact output digests. Preserve safe evidence and distinguish an absent invocation from an observed status. Independently verify the mapping before any observation. A matching source hash alone cannot establish output equivalence.

Withhold prior output evidence unless a separately authorized review demonstrates equivalence for the exact inputs and conditions. Preserve adverse and incomplete results. Missing or stale evidence blocks use. This draft supplies no fixtures, output digests, registration records or grants.

## 5. Preserve Plan 137 as historical reference

Keep [Plan 137](plans/completed/137-plan-136-r4-r5-evaluation-design.md) D1 and D4–D9, its initial inventory, original reports and review evidence unchanged.

| Historical record | SHA-256 |
|---|---|
| Approved evaluation design under D1 | `93edb265372c9fb3731f439b142fc7a375df76c30b46ead852d5884255f0922a` |
| Plan 137 review diff | Verify against the private record. |

All 14 reviewed harness and test files match merged main. The 288 historical harness tests used synthetic identities. The 204 corrected helper tests covered implementation behavior. Neither result establishes eligibility, isolation or wording effectiveness. No new tests ran for this amendment.

For subsequent use, retain the original design and pair it with the separately approved successor decision. Require independent evidence that the trusted record binds both source and fixture-output identities and rejects stale or substituted values before candidate access. Plan 137’s synthetic helper field and registration flag cannot supply that authority.

## 6. Preserve the Plan 138 handoff and require a successor binding

Keep the original [integration design](plan-136-r4-r5-integration-design.md), [Plan 138](plans/138-plan-136-r4-r5-integration-design.md), private Task 1 handoff and `codex/136-diagnostics` checkout at the full current-text revision in §2. The integration design SHA-256 is `10630934726a048ce34548b68ce41ef75638fa37411a97d0f0be9799cf3476ad`. The plan SHA-256 is `740398181f7603d3fd61a0cd70ab01e42b1ff8d210ecb62101fd6130280bec5e`. These two documents are local to the pinned worktree. Passing the original identity checks would verify only that historical snapshot.

After reconciliation approval, require a separately reviewed successor binding or handoff that names the historical inputs, exact successor decision, corrected sources and required output evidence. Keep the future registration commit and independently held index digest distinct from both source revisions. Preserve D1–D12, including the scoped R4–R5 controller invocation exception. Leave the shared CLI and frozen runner untouched.

Task 1 still needs separate read-only authorization, the owner’s exact environment dossier, independent confinement evidence, an external witness and independent sign-off. Missing evidence means BLOCKED. Even READY requires owner review and separate implementation permission. Keep registration blocked until committed identity and non-bypass are demonstrated across run, pilot, probe and grading paths.

## Review boundary

Stop at owner review of this text. No pin edits, setup, fixture generation, simulation, evaluation, registration, implementation, transfers, patch application, deployment or retirement. Scope, versions, isolation probes, registration, transfer, budget and execution retain separate approvals. Preserve [Plan 135 reporting](plans/completed/135-evaluation-reporting-integrity.md#handoff-to-later-stages), including Failed alongside Verdict, complete coverage and withheld incomplete comparisons.

Keep [Plan 132 amendment K](baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k) under M in force. Qualification stays suspended. Preserve frozen experiments, inputs, prompts, controls, runners, graders, builders, selection counts and allocations. Keep [Plan 134 and RD5](software-development-workflow-roadmap.md) isolated at `d12096f`, with conditional deferral, unchanged watch, 36 unused positions and deployment withheld.

R3 stays on hold pending explicit protected-baseline reconciliation. All three patches remain unapplied. R4 and R5 each require [§9 evidence](software-development-workflow.md#9-decision-points-and-rollout), exact adoption approval and authorized rollback and release checks. [Plan 136](plans/136-prevent-leaks-and-false-success.md) Task 5 steps 4–5, final review and retirement remain open. Preserve Plan 137 and the shared design. Stage 2 remains open.
