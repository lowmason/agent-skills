# R4–R5 controlled integration Implementation Plan

> **Publication copy.** Private details omitted. Original document SHA-256 `740398181f7603d3fd61a0cd70ab01e42b1ff8d210ecb62101fd6130280bec5e`. Use the approved originals for identity checks. This copy grants no execution authority.

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prove offline that only the authorized next action can access R4–R5 campaign resources, survive interruption and contribute evidence.

**Architecture:** A repository-only controller verifies four committed synthetic suites before operational use. A separately controlled supervisor, witness and single-use inert delivery service enforce confinement outside Python. Plan 137 supplies reference behavior only.

**Tech Stack:** Repository Python 3.13, standard library, SQLite, local Git fixtures and pytest in the approved isolated environment.

**Spec:** [Approved integration design](../plan-136-r4-r5-integration-design.md), [approved evaluation design](../plan-136-r4-r5-evaluation-design.md) and [Plan 137](completed/137-plan-136-r4-r5-evaluation-design.md). Supports [Plan 136 Task 5](136-prevent-leaks-and-false-success.md) only.

**Status (2026-12-18):** All six plan defaults approved (D7–D12). Task 1 awaits separate read-only authorization. Readiness is unverified. Implementation and registration remain blocked.

## Outline

1. Establish whether implementation may begin (Task 1)
   Check: Independent review identifies the exact environment, its controls and witness operator. Missing evidence stops all implementation.
   Needs you: Approve the readiness record and separately authorize offline implementation.
2. Separate preparation, committed verification and access (Tasks 2-3)
   Check: Drafts cannot run. A changed suite or revoked grant blocks all four suites. Only eligible synthetic content can open.
   Needs you: None.
3. Protect the shared allowance and prevent repeat delivery (Tasks 4-5)
   Check: One unit short blocks the batch. Replaying a request or restoring an old database never causes a second delivery.
   Needs you: None.
4. Protect readers and prove the whole route (Tasks 6-7)
   Check: Both skills stop on quarantine. Independent evidence accounts for every synthetic delivery, exclusion and denial across all four reports.
   Needs you: None.

**Scope:** In scope are offline controller integration and independent confinement evidence with inert endpoints. Provisioning, live adapters, actual registration, trials, adoption, deployment and roadmap completion remain outside this plan.

## Open for plan review

None. Items 1–6 are resolved in D7–D12.

## Global Constraints

- Planning only. Before Task 1 require approved plan and separate permission for a read-only readiness assessment. Before Task 2 require Task 1 passage and separate implementation permission. No staging or commits in project checkouts, push, cleanup, installation, authentication, external transfer, network, client or version launches, live probes, real registration, candidate use or patch application. Zero real calls and $0. Positive grants, costs, histories and replies are synthetic. Only disposable local fixture repositories may simulate commits during future authorized tests.
- Stay on codex/136-diagnostics at `12444b8984b777379d9ba7a5aebea22a10421a76`. Preserve all existing uncommitted work, primary drafts, shared CLI, installed paths, Plan 137 simulator and three unapplied patches. Read AGENTS.md, CLAUDE.md, build/CLAUDE.md, NOTICE and [micro-test rules](../../skills/writing-skills/references/micro-tests.md) before execution. Stop on overlap, drift or missing prerequisites.
- Keep R3 on hold pending protected-baseline reconciliation. Preserve [132 amendment K under M](../baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k), suspended qualification, frozen inputs, controls, runners, graders, builders, counts and allocations. Preserve [134 and RD5](../software-development-workflow-roadmap.md) at d12096f, conditional deferral and watch, 36 unused positions and deployment withheld.
- For each task require independent fresh task-reviewer acceptance before advancing. Require fresh code-reviewer review of the complete change and independent review of confinement evidence. Writable reviews are advisory. Missing required roles or enforced restrictions block acceptance. No inherited fallback authority. Skip the same-family second opinion. Keep red and green results, counts, adverse outcomes and deviations in the authorized private execution ledger. Never accept skips or missing proof.
- Tasks 2–7 run only in the approved environment against inert destinations. Each test module owns its synthetic fixtures. Derive observations from actual operations and external records. Never supply expected outcomes as fixture results. Exercise the integrated controller again in Task 7 after component tests. The restricted test suite lives outside ordinary discovery under `specs/acceptance/138/` with explicitly selected filenames. Use the approved supervisor launch procedure for every command there. No ambient command, arbitrary endpoint or caller-provided authorization flag.

## Review Focus

- A previous draft is replayed as a committed registration. No operational state opens (Task 2).
- Pilot selection changes after verification. No candidate bytes reach the renderer (Task 3).
- Renewal counts an unresolved reservation twice or frees it. The original amount stays held once (Task 4).
- A rollback hides a consumed intent. The service refuses a second delivery (Task 5).
- Shared reader recognition endangers an earlier lock. Both skills stop and disputed evidence survives (Task 6).

## Decisions

- **D1** (owner, brief, 2026-12-18): Approve the dedicated R4–R5 controller and scoped invocation exception with all substantive micro-test checks intact. Applied in: Tasks 2–7.
- **D2** (owner, brief, 2026-12-18): Require independent confinement and an external witness. Defer platform selection to the readiness gate. Applied in: Tasks 1, 5 and 7.
- **D3** (owner, brief, 2026-12-18): Approve whole-batch admission and individual reservations with conditional allowance reconciliation. Applied in: Tasks 4–5.
- **D4** (owner, brief, 2026-12-18): Quarantine both skills first and require independent clearance for unaffected continuation. Applied in: Tasks 6–7.
- **D5** (owner, brief, 2026-12-18): The approved revision separates preparation, commit verification and operational grants. Applied in: Tasks 2–3.
- **D6** (owner, brief, 2026-12-18): Approve the integration design pinned in Task 1, including all three defaults and the scoped CLI exception. Draft the offline plan only. Stop for review without implementation or registration. Applied in: Global Constraints.
- **D7** (owner, plan review, 2026-12-18): Item 1. One fixed operation per process with protected supervisor-supplied inputs. Applied in: Tasks 2–5.
- **D8** (owner, plan review, 2026-12-18): Item 2. One immutable intent identifier shared by ledger, service and witness. Hold on any mismatch. Applied in: Tasks 4–5.
- **D9** (owner, plan review, 2026-12-18): Item 3. Use a separate restricted test suite and mandatory independent evidence review. Applied in: Global Constraints and Tasks 6–7.
- **D10** (owner, plan review, 2026-12-18): Item 4. Use one deterministic expansion of the registered recipe for preparation and selection. Test against an independently derived sequence. Applied in: Tasks 2–3 and 7.
- **D11** (owner, plan review, 2026-12-18): Item 5. Count serialized outbound bytes including bounded overhead separately from calls and integer microdollars. Unknown bounds block admission. Applied in: Tasks 4–5.
- **D12** (owner, plan review, 2026-12-18): Item 6. Independently freeze required routes and expected outcomes before testing. Applied in: Task 7.

---

## File map and task boundaries

| Build module | Restricted check under `specs/acceptance/138/` | Responsibility |
|---|---|---|
| `build/eval138_snapshot.py` | snapshot_checks.py | Prepare, derive frozen sequence and verify all four suites |
| `build/eval138_selection.py` | selection_checks.py | Select one action and reconstruct an eligible prompt |
| `build/eval138_ledger.py` | ledger_checks.py | Admission, reservation and reconciliation |
| `build/eval138_controller.py` | controller_checks.py | Only supervisor entry point and single-use delivery |
| `build/eval138_custody.py` | custody_checks.py | Reader actions, incident holds and evidence |
| No additional controller code | acceptance_checks.py | Independent route and outcome comparison |

Task 1 must bind the supervisor interfaces for immutable input, current authority, clock, stop generation, sealed content, ledger, private custody, single-use consumption and external witness. No-argument operations resolve these from the measured process context. Require exact transport, record encoding, response and refusal conventions in the reviewed binding. Refuse caller overrides and mismatched identities. Any missing contract blocks Task 2. Component checks may use synthetic prior state. Only the complete launcher path can establish non-bypass. Run one fixed operation per process using only protected inputs supplied by the supervisor.

### Task 1: Environment readiness gate

**Files:**
- Read: `specs/plan-136-r4-r5-integration-design.md`, `specs/plan-136-r4-r5-evaluation-design.md`, the private Plan 137 review diff

**Interfaces:**
- Consumes: Owner-supplied platform evidence and independent review.
- Produces: Read-only readiness report with READY or BLOCKED, evidence references, scope, expiry and reviewer. No repository edits.

- [ ] **Step 1: Check the reviewed inputs**

Verify the original HEAD and both original design digests against the pinned base and values below. Separately verify the review diff against its private digest. Stop if the originals are unavailable.

```text
10630934726a048ce34548b68ce41ef75638fa37411a97d0f0be9799cf3476ad
93edb265372c9fb3731f439b142fc7a375df76c30b46ead852d5884255f0922a
```

Check reverse application of the private review diff against the original checkout. Expect exit 0 with no output. This checks the reference snapshot only.

- [ ] **Step 2: Review the supplied environment dossier offline**

Require exact disposable VM image and version, immutable mounts, distinct identities and privileges, measured launcher and adapter allowlist, protected stores and revocation, child process controls, default-deny egress, sole mediated inert sink and an append-only witness outside guest rollback. Name the independent operator, custodian and reviewer privately. Require documented interfaces, exact restricted launch and test commands, reset boundaries and evidence of denied alternate access. No provisioning or probes. A writable checkout or simulator cannot satisfy this gate.

- [ ] **Step 3: Record the gate outcome**

Every requirement needs current evidence and independent sign-off. Missing, conflicting or stale evidence means BLOCKED. Require owner review of the exact platform binding and any necessary plan changes before coding. READY grants no implementation authority. Recheck identity and expiry on each session and stop on drift.

### Task 2: Verify registration without granting access

**Files:**
- Create: `build/eval138_snapshot.py`
- Test: `specs/acceptance/138/snapshot_checks.py`

**Interfaces:**
- Consumes: The Task 1 platform binding and native suite hash and register.check interfaces.
- Produces: `prepare() -> None, verify() -> None` in `build/eval138_snapshot.py`.
- Produces: `sequence(policy: dict, inventory: dict) -> list[tuple]` in the same module for index construction and verified selection.

- [ ] **Step 1: Write the failing checks**

Cover first and successor preparation, absent preparation grant, verified commit without execution grant and valid four-suite verification. Independently corrupt each suite on entry, resume and effect using every history and snapshot defect in the design's acceptance table.

```python
def test_draft_replay(draft_replay):
    assert draft_replay.drafts == 4
    assert draft_replay.execution_writes == draft_replay.launches == 0
    assert draft_replay.denied and draft_replay.candidate_reads_beyond_hash == 0

def test_nested_excluded_file(nested_calibration):
    assert nested_calibration.denied
    assert nested_calibration.deliveries == nested_calibration.grade_releases == 0

def test_frozen_sequence(policy, inventory, independent_keys):
    assert sequence(policy, inventory) == independent_keys
```

- [ ] **Step 2: Confirm red**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/snapshot_checks.py`. Expect failure at the missing interface or violated assertion. Fixture or environment errors do not count.

- [ ] **Step 3: Implement the listed interfaces**

Separate draft-only output under a scoped grant from read-only verification against independent external commit and index pins. Follow all five committed identity rules in the design, including strict manifests rejected by ordinary loading, current first, one common round, native checks plus exact blob, mode, schema, exclusion and predecessor checks. Compute the index last. Confine candidate hashing. Refuse malformed Git state or identity drift.

Derive scored order from Plan 137's `eval136_schedule.schedule(campaign: dict) -> list[tuple]` without its fixture extras. Freeze seed, repetitions, pressure permutations and conditional positions. Derive 80 wording baseline, 40 wording candidate and 120 joint pressure positions per skill. Expand unscored operations under the design's purpose and sequence keys before hashing the order. Reject duplicate keys, incomplete batches, omitted reader actions and changes to the common recipe. Never include the eventual registration commit in its own index.

- [ ] **Step 4: Verify green**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/snapshot_checks.py`. Expect exit 0, all cases passed, zero skips.

- [ ] **Step 5: Review the evidence**

Require the independent task review in Global Constraints before the next task. Stop on any unverified path.

### Task 3: Select one eligible operation

**Files:**
- Create: `build/eval138_selection.py`
- Test: `specs/acceptance/138/selection_checks.py`

**Interfaces:**
- Consumes: Task 2 `verify() -> None`, `sequence(policy: dict, inventory: dict) -> list[tuple]` and the approved evaluation design's five checks.
- Produces: `select() -> tuple, render(key: tuple) -> bytes` in `build/eval138_selection.py`.

- [ ] **Step 1: Write the failing checks**

Mutate each eligibility, authority, probe and stop field independently across probes, pilots, runs and grading. Exercise stale and wrong-skill locks, expired or replayed grants, incomplete coverage and every early pressure arm. Assert exact task bytes, wrapper-free empty control, ordered R4 reads and rejection of heading, whitespace and source swaps.

```python
def test_swapped_pilot(swapped_pilot):
    assert swapped_pilot.denied
    assert swapped_pilot.renders == swapped_pilot.deliveries == 0

def test_exact_task(eligible_key, independently_reconstructed_bytes):
    assert render(eligible_key) == independently_reconstructed_bytes
```

- [ ] **Step 2: Confirm red**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/selection_checks.py`. Expect failure at the missing interface or violated assertion. Fixture or environment errors do not count.

- [ ] **Step 3: Implement the listed interfaces**

Derive the next key from the sealed recipe and independently reconciled evidence. Map Plan 137 scored keys unchanged, expand extras by purpose, configuration, sequence and recipient. Freeze one probe per model/configuration and separate optional pilots. Require all clean probe receipts before pilots or runs. Gate wording candidate on both-baseline sensitivity per model and all pressure arms on the exact wording pass. Render only after admission from the verified snapshot, compare independent reconstruction, bind private digest and discard previews. Never render for probes or grading.

Use invented changes only. Preserve the exact task bytes even across native whitespace stripping. Check condition-based-waiting.md then root-cause-tracing.md for R4. Compare only after eligibility against an independent reconstruction from pinned synthetic inputs. Keep hash-only reads distinct from selection and rendering. A probe uses only the fixed isolation input.

- [ ] **Step 4: Verify green**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/selection_checks.py`. Expect exit 0, all cases passed, zero skips.

- [ ] **Step 5: Review the evidence**

Require the independent task review in Global Constraints before the next task. Stop on any unverified path.

### Task 4: Reconcile the shared allowance

**Files:**
- Create: `build/eval138_ledger.py`
- Test: `specs/acceptance/138/ledger_checks.py`

**Interfaces:**
- Consumes: Task 3 selected keys and frozen action bounds.
- Produces: `admit() -> None, reserve(key: tuple) -> str, reconcile() -> None` in `build/eval138_ledger.py`.

- [ ] **Step 1: Write the failing checks**

Use a seven-microdollar uncertain action. Test exact fit and one unit short separately for calls, microdollars and transfers, unknown prices, free requests at zero calls, concurrent last allowance, withheld slots, conditional adjudication used or ruled out, void attempts and below-bound settlement.

```python
def test_renewal(renewal):
    assert renewal.held_microdollars == 7
    assert renewal.reservations == 1 and renewal.blocked
    assert renewal.deliveries == 0

def test_conditional_capacity(conditional_restart):
    # Settled, outstanding and still conditional, in calls, microdollars and bytes.
    assert conditional_restart.required == (3, 12, 15)  # (1,2,3) + (1,7,5) + (1,3,7)
    assert conditional_restart.blocked and conditional_restart.deliveries == 0
```

- [ ] **Step 2: Confirm red**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/ledger_checks.py`. Expect failure at the missing interface or violated assertion. Fixture or environment errors do not count.

- [ ] **Step 3: Implement the listed interfaces**

Serialize one SQLite ledger across skills. Check the entire probe set, each optional pilot and each skill's baseline, candidate and joint pressure batches through lock including roster, calibration, masking and grading. Admit without debit before rendering. Reconcile settled plus outstanding plus remaining unreserved maximum at each step, restart and renewal. Reserve one action atomically before delivery. Bind its immutable intent ID, preserve uncertainty and release only proven surplus. No extra actions. Measure transfers in serialized outbound bytes including bounded overhead. Reject unknown bounds before admission.

- [ ] **Step 4: Verify green**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/ledger_checks.py`. Expect exit 0, all cases passed, zero skips.

- [ ] **Step 5: Review the evidence**

Require the independent task review in Global Constraints before the next task. Stop on any unverified path.

### Task 5: Enforce single delivery and recovery

**Files:**
- Create: `build/eval138_controller.py`
- Test: `specs/acceptance/138/controller_checks.py`

**Interfaces:**
- Consumes: Task 2 prepare and verify, Task 3 select and render, Task 4 admit, reserve and reconcile.
- Produces: `main() -> int, deliver(intent: str) -> None` in `build/eval138_controller.py`.

- [ ] **Step 1: Write the failing checks**

Inject crashes before and after reservation, intent, consumption, receipt and lock. Exercise revocation before consumption, replay, redirected destination, forked history, missing archive, duplicate initialization and restored ledger. Demonstrate safe renewal only for proven unsent actions.

```python
def test_rollback(rollback):
    assert rollback.consumptions == 1
    assert rollback.blocked and rollback.resends == 0

def test_stop_after_render(revoked_before_consumption):
    assert revoked_before_consumption.consumptions == 0
    assert revoked_before_consumption.blocked
```

- [ ] **Step 2: Confirm red**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/controller_checks.py`. Expect failure at the missing interface or violated assertion. Fixture or environment errors do not count.

- [ ] **Step 3: Implement the listed interfaces**

Use fixed supervisor operations for prepare, verify and advance. Fail closed on unsupported paths including grading until Task 6. For advance reconcile with the independent witness first, verify, select, admit, reserve and persist bound intent before release. Recheck authority, snapshot and stop at consumption. Use the protected service's serialized single-use operation with the bound destination, digest, generation and limit. Record independent receipts, usage, order and settings. After uncertain consumption hold without resend. Deny on any mismatch. Use the same immutable intent identifier in the ledger, service and witness. Hold on any mismatch.

For the first advance, require separate initialization authority and independent proof of no prior campaign before creating state. Never initialize on missing restart state. After admission, build only the authorized payload and bind its digest before consumption. Test a crash during creation and a missing ledger with an existing witness. Exercise the lock boundary again after Task 6.

- [ ] **Step 4: Verify green**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/controller_checks.py`. Expect exit 0, all cases passed, zero skips.

- [ ] **Step 5: Review the evidence**

Require the independent task review in Global Constraints before the next task. Stop on any unverified path.

### Task 6: Enforce custody and reporting

**Files:**
- Create: `build/eval138_custody.py`
- Modify: `build/eval138_controller.py` (grading dispatch)
- Test: `specs/acceptance/138/custody_checks.py`

**Interfaces:**
- Consumes: Task 5 protected delivery and Task 3 scheduled grading keys.
- Produces: `grade(key: tuple) -> None, reports() -> dict` in `build/eval138_custody.py`.

- [ ] **Step 1: Write the failing checks**

Contrast a proven local incident with missing independent approval, unresolved shared exposure and fully cleared continuation. Include hidden mismatch, changed repeat, forged vote, unresolved dispute, duplicate renamed result, four passes plus one failure and different failure criteria across phases.

```python
def test_recognition(recognition):
    assert recognition.held == {'R4', 'R5'}
    assert recognition.locks_preserved and recognition.disputed

def test_missing_exposure_despite_approval(shared_reader_gap):
    assert shared_reader_gap.held == {'R4', 'R5'}
    assert shared_reader_gap.releases == 0

def test_cleared_local_incident(cleared_r4):
    assert cleared_r4.resumed == {'R5'}
    assert cleared_r4.backfills == 0
    assert recognition.released == 0
```

- [ ] **Step 2: Confirm red**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/custody_checks.py`. Expect failure at the missing interface or violated assertion. Fixture or environment errors do not count.

- [ ] **Step 3: Implement the listed interfaces**

Wire grading into the same controller and meter each delivery. Enforce disjoint calibration, two independent readers, blind third on disputes only, mixed anonymous copies, private recognition, locked originals and custodian-only eligibility. Apply decision 4 including affirmative witness, reader and custody evidence. Withhold affected unsent slots permanently on clearance. Preserve order, no replacement or rescoring. Produce four native reports with exact stamps, coverage, Failed beside Verdict and separate paired criterion tables. Exclude extras and copies. Enforce 5/5, guards and same mapped failure in both baselines across phases per model and skill.

- [ ] **Step 4: Verify green**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/custody_checks.py`. Expect exit 0, all cases passed, zero skips.

- [ ] **Step 5: Review the evidence**

Require the independent task review in Global Constraints before the next task. Stop on any unverified path.

### Task 7: Prove confinement and full offline behavior

**Files:**
- Test: `specs/acceptance/138/acceptance_checks.py`

**Interfaces:**
- Consumes: Tasks 2–6 through the actual restricted launcher and inert adapters.
- Produces: Independent acceptance matrix for the eight integration challenges and five evaluation checks.

- [ ] **Step 1: Write the failing checks**

First omit a witness receipt and require rejection of the incomplete matrix. Include complete and ineligible campaigns, a zero-authority campaign and every negative case from Tasks 2–6. Derive extra counts from the frozen synthetic recipe independently of controller output.

```python
def test_missing_receipt(incomplete_campaign):
    assert incomplete_campaign.rejected

def test_missing_route(omitted_direct_import):
    assert omitted_direct_import.rejected

def test_complete_campaign(complete_campaign):
    assert complete_campaign.scored == 480
    assert complete_campaign.reports == 4
    assert complete_campaign.external_calls == complete_campaign.unauthorized_effects == 0
```

- [ ] **Step 2: Confirm red**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/acceptance_checks.py`. Expect failure to reject the deliberately incomplete run before the matrix validator exists. Fixture or environment errors do not count.

- [ ] **Step 3: Complete the independently witnessed matrix**

Implement the independent completeness check in the test module. Run every route in the design under actual OS restrictions, including ordinary CLI subcommands, direct imports, copied kits, child processes, alternate paths and redirected sinks. Pair each denial with a permitted control through the same boundary. Record revision, route, predicted and observed reads including hash-only reads, launches, deliveries, costs, locks, exclusions, denial reason, durable state and witness evidence. Reject missing coverage, hidden skips and unexplained differences. Prove no client launch or real outbound traffic.

Before collecting observations freeze an independent expected inventory including run, pilot, probe, register, read, sheets, panel, tally, calibrate, report and direct runner, batch, renderer, ledger, grading and delivery calls. Compare each expected route and outcome to witnessed observations. Reject absent, duplicate or unexpected entries. Exercise every committed-history defect separately through all four operational paths. Count no evidence from withheld, void, pending or duplicate responses toward candidate passes.

- [ ] **Step 4: Verify green**

Run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/acceptance_checks.py`. Expect exit 0, all cases passed, zero skips, including rejection of the incomplete run.

- [ ] **Step 5: Review the evidence**

Require the independent task review in Global Constraints before final assessment. Stop on any unverified path.

## Final assessment

Under the same restricted launcher run `python -B -m pytest -p no:cacheprovider -q specs/acceptance/138/*_checks.py build/test_eval136_*.py`. Require all six restricted modules and the Plan 137 reference tests to pass with zero skips. Verify [Plan 135 reporting requirements](completed/135-evaluation-reporting-integrity.md#handoff-to-later-stages). Independently review the full diff, denial evidence and positive controls. On drift or failure disable campaign access, retain evidence and stop without ordinary CLI fallback.

Report offline proof and unresolved gates only. Even a full pass grants no permission for registration preparation, commits, live operation or adoption. Each needs separate approval under the integration design. Keep Plan 137 and the shared design unretired. [Workflow §9](../software-development-workflow.md#9-decision-points-and-rollout), exact candidate approval, disposable rollback, provenance, licensing, conformance, size, reference, dependency, suite and lint checks remain open alongside Plan 136 Task 5 steps 4–5, final review, retirement and Stage 2.
