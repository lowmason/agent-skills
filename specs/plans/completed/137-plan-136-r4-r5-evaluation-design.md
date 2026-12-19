# Offline R4–R5 harness compatibility Implementation Plan

**Status: COMPLETE (2026-12-19)** — executed via subagent-driven-development. Nothing deferred.

The owner closed the offline harness only. PR #353 merged the seven module and test pairs at `bdd831a`. The historical run recorded 288 passes, zero failures, errors or skips, and 102 matching evidence rows across all five checks. The recorder made zero external calls and spent $0. The shared evaluation design remains live. The [handoff to Plan 136](#handoff-to-plan-136) and all operational gates remain in force.

The execution instructions below are historical and grant no new authority.

**Goal:** Demonstrate with synthetic records whether the evaluation harness can support the approved R4 and R5 comparison without opening a candidate early, losing an attempt or overstating evidence.

**Architecture:** Build an offline extension under build with one simulated entry point and no client adapter. Exercise the repository's prompt builder and report against temporary fixtures. Keep eligibility, scheduling, custody and cross-phase decisions outside the installed skill.

**Tech Stack:** Repository Python 3.13, standard library including sqlite3, pytest through the existing build suite.

**Spec:** [Approved R4–R5 design](../../plan-136-r4-r5-evaluation-design.md), especially [the five checks](../../plan-136-r4-r5-evaluation-design.md#required-offline-acceptance-checks-before-registration). Supporting plan for [136 Task 5](../136-prevent-leaks-and-false-success.md) under [workflow §§2–3, 9](../../software-development-workflow.md) and [RD5](../../software-development-workflow-roadmap.md).

**Pre-execution status (2026-12-18):** All six defaults approved (D4–D9). Execution awaits separate owner authorization. No implementation or registration.

## Outline

1. Keep the existing harness untouched and seal the candidate until eligible (Tasks 1-2)
   Check: Changing any approval field blocks candidate access. The three synthetic prompts have identical tasks and only the two loaded versions contain guidance.
   Needs you: None.
2. Bound activity across both skills and survive interruption (Tasks 3-4)
   Check: No simulated request escapes a zero-call limit. Two competing reservations cannot overspend. Restart never repeats a possibly sent request.
   Needs you: None.
3. Keep grades blind and make each decision independently auditable (Tasks 5-6)
   Check: Recognition stops the affected skill. Copies never inflate counts. Four passes still expose one failure. Improvement on different criteria across phases earns no credit.
   Needs you: None.
4. Demonstrate the complete offline path (Task 7)
   Check: A recorder reproduces all five checks, including refusals, with zero external calls. The report identifies every live gate still unverified.
   Needs you: None.

**Scope:** In scope are disposable synthetic compatibility tests and reusable offline checks. Out of scope are operational integration, real evaluation materials, registration, execution of trials, patches, deployment and Stage 2 completion.

## Open for plan review

None. Items 1–6 are resolved in D4–D9.

## Global Constraints

- The owner approved the design and all six plan defaults. Stop before Task 1 until the owner explicitly authorizes offline execution. No commits, staging, merge, push, cleanup, deployment or retirement. No changes to Plan 136's six tracked files, three unapplied patches, ledger, source documents, primary-checkout drafts or unrelated work.
- Offline, synthetic fixtures only, $0, zero real calls. No authentication, transfer, client invocation, probes, installation, actual suite creation or registration, real patch rendering or application, live scoring or experiment setup. Positive budgets and permissions exist only as fake records. Use temporary fixture directories and an inert recorder with no transport or configurable command.
- Preserve [Plan 132 amendment K under M](../../baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k), suspended qualification, allocations, selection counts, runners, prompts, controls, graders and builders. R3 requires explicit protected-baseline reconciliation. Preserve Plan 134 at d12096f, all 36 positions unused, deployment withheld and conditional watch unchanged.
- Before future work read AGENTS.md, CLAUDE.md, build/CLAUDE.md, NOTICE, writing-skills and its micro-test rules. Recheck each proposed path against live plans and protected inputs. Stop on overlap, baseline drift, missing evidence or dependencies. No implicit rebaseline.
- Record red and green results, expected versus observed behavior, skips, deviations and adverse outcomes at each task in the authorized execution ledger. Require fresh independent task review before acceptance and final whole-change review. Skip the same-family second opinion. Missing required roles block the gate. Writable reviews are advisory.
- Keep [Plan 135's handoff](135-evaluation-reporting-integrity.md#handoff-to-later-stages) in force. Never use Verdict without Failed, or interpret unavailable evidence as success.

## Review Focus

- A valid R4 approval is replayed against R5 or a new pressure round. No candidate content is opened (Task 1).
- A control leaks a heading while the conversation remains identical. No prompt is released (Task 2).
- Grading and a simulated probe race for the final allowance. At most one succeeds (Task 3).
- A crash separates a simulated send from its receipt. The reservation survives and no second send occurs (Task 4).
- A masking copy is renamed as another run. Neither the denominator nor the decision improves (Task 6).

## Decisions

- **D1** (owner, brief, 2026-12-18): Approved the revised R4–R5 evaluation design for planning. Its file still bears the draft label. Approved SHA-256 is `93edb265372c9fb3731f439b142fc7a375df76c30b46ead852d5884255f0922a`. Applied in: Tasks 1–7.
- **D2** (owner, brief, 2026-12-18): Draft a separate offline plan addressing all four blockers and stop for review. No implementation or registration. Applied in: Global Constraints.
- **D3** (owner, brief, 2026-12-18): Preserve the 132, 134, 135 and 136 gates, including separate §9 evidence and exact adoption decisions. Applied in: Global Constraints and Task 7.
- **D4** (owner, plan review, 2026-12-18): Item 1. Use the existing build test suite. Leave every installed path unchanged. Applied in: Tasks 1–7.
- **D5** (owner, plan review, 2026-12-18): Item 2. Use a separate three-arm manifest with an explicit empty control. Require the ordinary loader to reject it. Simulate run and pilot only. Applied in: Tasks 1–2.
- **D6** (owner, plan review, 2026-12-18): Item 3. Use one local SQLite file per synthetic campaign, integer microdollars and one outstanding dispatch. Applied in: Tasks 3–4.
- **D7** (owner, plan review, 2026-12-18): Item 4. Hold the campaign on ambiguous sends or unknown final cost. After interruption require renewed authorization even for demonstrably unsent work. Applied in: Task 4.
- **D8** (owner, plan review, 2026-12-18): Item 5. Use private in-memory keys, separate anonymous exports and synthetic reader votes. Compare repeat grades per reader at observation level. Applied in: Task 5.
- **D9** (owner, plan review, 2026-12-18): Item 6. Pair native per-suite reports with a structured decision table. Require complete identities even for a single run. Applied in: Tasks 6–7.

---

## Original execution handoff (historical)

Resume in the existing codex/136-diagnostics worktree. The plan, design and patches are untracked, and the reviewed helpers have uncommitted changes. A checkout of HEAD alone cannot reproduce these inputs. Read the Global Constraints, Decisions, linked design and Plan 136 Task 5 before proceeding. Verify the worktree, base, input hashes and proposed file boundaries read-only. Report discrepancies and stop for explicit execution authorization if it has not been given.

Once authorized, follow the execution mode in the header and the checks below. Start at Task 1 with the failing tests. Keep Plan 137 evidence separate from Plan 136's ledger. Stop at the handoff to Plan 136 after independent review. No registration follows from this work.

## File map and test convention

Only create the seven module/test pairs listed below. Use bare imports under build. Tasks 1–2 define selection and rendering, 3–4 own schedule and recovery, 5 owns reader isolation, 6 owns decisions and 7 composes them. Keep fixture builders local to tests. No edits to the registry, installed assets or baseline kits. No copy patches.

After separate execution approval, use an authorized isolated checkout. From its root verify `git rev-parse HEAD` against `12444b8984b777379d9ba7a5aebea22a10421a76` or an explicitly reconciled successor. Compare `shasum -a 256 specs/plan-136-r4-r5-evaluation-design.md specs/plans/136-copy-{debug,docs}.patch skills/systematic-debugging/find-polluter.sh skills/document-python-package/scripts/preflight.py` to D1 and design lines 14–17. Hash only. Record the initial worktree inventory.

Set `export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 GIT_TERMINAL_PROMPT=0 GIT_ALLOW_PROTOCOL=file`. Each task's command runs twice. Red must fail on the named missing interface or asserted behavior, green must collect every named test with zero failures and zero skips. Tests below show assertions over synthetic inputs prepared in that test. Use ValueError for invalid inputs, explicit hold outcomes for valid but insufficient evidence. Each green step ends at the independent review checkpoint.

## Shared fixture contracts

- Use a synthetic four-suite inventory. Suite identity is (name, full SHA-256). Phase is wording or pressure. Scored keys are (suite identity, round, phase, model, case, repetition, arm), with repetitions 1–5 and arms current, empty and candidate. Use a stable block ID equal to the key without arm. A pilot uses a distinct unscored key and cannot consume or create a scored result.
- Keep the frozen schedule immutable. Store withheld status, stops and authorization revisions separately. Only a trusted fixture may set the current eligibility digest. Derive it from locked evidence, never from the decision under test. Use fixture-only versions, registration state and receipt data. A missing database on resume is a hold, never a fresh budget.
- A counted observation links its original scored key and receipt to observation number, variant, failure identifier, vote and excerpt or omission. Use stable criterion identifiers across phases even when pressure wording changes. Keep time, order, settings and disputes with the custodian. Store no assignment fields in anonymous exports.

### Task 1: Bind eligibility before access

**Files:**
- Create: `build/eval136_gate.py`
- Test: `build/test_eval136_gate.py`

**Interfaces:**
- Consumes: synthetic expected identity and separate custodian decision dictionaries.
- Produces: `select(expected: dict, decision: dict | None, action: str, arm: str) -> str` returning the single permitted arm.

- [x] **Step 1: Write test_selection_identity and test_pressure_requires_locked_pass.** Parameterize run and pilot, every design check 1 field individually, missing, denied, stale and wrong-skill decisions, wrong scheduled arm and unknown action. Include a valid baseline before candidate eligibility.

```python
assert select(screen, None, 'run', 'current') == 'current'
assert select(screen_candidate, locked, 'pilot', 'candidate') == 'candidate'
with pytest.raises(ValueError):
    select(expected, mutated, action, arm)
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_gate.py`
- [x] **Step 3: Implement select in eval136_gate.py.** Validate the expected inventory of four distinct suite identities by skill and phase, current pinned first, explicit empty control and candidate digest. Bind action and scheduled observation, all check 1 fields and a trusted synthetic committed-registration check result independent of the decision. Reject missing fields on both sides, wrong types and mismatched digests. Only wording baselines bypass candidate eligibility. Require the preceding locked wording pass for every pressure arm, including baselines. Never use pressure outcomes to select pressure arms.
- [x] **Step 4: Run green.** Repeat Step 2. Confirm a simulated pilot confers no scored eligibility.

### Task 2: Render only the authorized synthetic prompt

**Files:**
- Create: `build/eval136_prompt.py`
- Test: `build/test_eval136_prompt.py`

**Interfaces:**
- Consumes: Task 1 select, a fixture-only source with counted reads and a frozen per-arm byte expectation.
- Produces: `render(request: dict, source: Callable[[str], dict], build: Callable) -> bytes` with the native loaded-arm builder supplied by the test.

- [x] **Step 1: Write test_sealed_source and test_prompt_bytes.** Replay Task 1 refusals before source access. Include changed task bytes, a leaked heading or wrapper, reversed reads, missing file, unauthorized loaded difference and altered helper output.

```python
with pytest.raises(ValueError):
    render(denied, source, build)
assert reads == [] and materializations == []
assert render(empty, source, build) == common_frame_and_task
assert render(loaded, source, build) == approved_bytes
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_prompt.py`
- [x] **Step 3: Implement render in eval136_prompt.py.** Select before accessing the source. Hash synthetic patch bytes independently of reading candidate text. Check the helper fixture separately from the ref. Use a non-native manifest with explicit empty mode. For empty, emit only common frame and task. For loaded arms exercise `skills/writing-skills/scripts/evals/prompts.py` build with synthetic Suite, Case and ArmText, full bodies after frontmatter removal, and R4 reads condition-based-waiting.md then root-cause-tracing.md. Compare against independently fixed bytes per arm, never open another arm for comparison.
- [x] **Step 4: Run green.** Repeat Step 2. Verify native suite.load rejects the extension's explicit control mode in a temporary negative fixture. Use test-scoped import paths for the existing bare imports and restore the module cache after native interface tests. Do not call arms.materialize.

### Task 3: Schedule one response and reserve aggregate authority

**Files:**
- Create: `build/eval136_schedule.py`
- Test: `build/test_eval136_schedule.py`

**Interfaces:**
- Consumes: frozen synthetic campaign dictionary with seed, ordered identities, per-action worst costs and aggregate call and money limits.
- Produces: `schedule(campaign: dict) -> list[tuple]`, `reserve(db: Path, campaign: dict, key: tuple) -> None`.

- [x] **Step 1: Write test_blocks, test_aggregate_cap and test_competing_reservations.** Use two database connections, exact fit, one unit excess, unknown, negative and fractional costs, zero calls with free cost, wrong order, duplicate and substituted keys. Include grading and probe costs across suites.

```python
assert len(scored) == len(set(scored)) == 480
assert len(set(orders)) == 5
assert all(n in (1, 2) for n in position_counts)
assert successes == 1 and reserved <= cap
with pytest.raises(ValueError):
    reserve(db, zero_calls, free_key)
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_schedule.py`
- [x] **Step 3: Implement schedule in eval136_schedule.py.** Expand the design's eight cases, two proposed labels, three arms and five repetitions into at most 240 scored positions per phase. Use check 5 keys with suite name and hash, excluding run ID. Seed baseline pair order, keep each skill's candidate last after locked screening. Rotate the omitted pressure permutation across blocks and shuffle the other five by seed. Mark ineligible positions withheld. Give non-scored actions distinct purpose and sequence keys outside the denominator.
- [x] **Step 4: Implement reserve in eval136_schedule.py.** Bind a single temporary database to the frozen campaign and schedule digest. Use a SQLite immediate transaction, unique keys, integer microdollars and one outstanding action. Check stops, next position, calls, spent plus held plus worst case before insertion. Reject missing or changed authority. Never reset on a suite or run change.
- [x] **Step 5: Run green.** Repeat Step 2. Also settle one synthetic charge in the fixture before attempting an excess in a different suite, so serialization alone cannot pass the cap test.

### Task 4: Recover without a second send

**Files:**
- Create: `build/eval136_recovery.py`
- Test: `build/test_eval136_recovery.py`

**Interfaces:**
- Consumes: Task 3 reserved key and persistent campaign state.
- Produces: `advance(db: Path, key: tuple, event: str, receipt: dict | None = None) -> None`, `recover(db: Path, renewed: bool) -> str`.

- [x] **Step 1: Write test_interrupt_boundaries and test_invalid_receipt.** Reopen the database before dispatch, after durable send intent, after simulated dispatch and after durable receipt. Include missing cost, oversized charge, conflicting receipts and repeated recovery.

```python
assert recover(unsent, False) == 'hold'
assert recover(unsent, True) == 'resume'
assert recover(ambiguous, True) == 'hold'
assert sends == [key] and held == worst
assert completed_after == completed_before
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_recovery.py`
- [x] **Step 3: Implement advance and recover in eval136_recovery.py.** Use events intent, receipt and stop. Persist intent before recorder access. Atomically settle a matching receipt with actual cost, result digest and call count. Retain original evidence and hold on invalid transitions, unknown costs or ambiguous intent, even on renewal. Reconcile schedule, holds and receipts on restart. Renew only demonstrably unsent remaining work, reusing an unsent reservation once. Never retry voids or replace attempts.
- [x] **Step 4: Run green.** Repeat Step 2. Confirm a stop prevents the next dispatch after a completed record.

### Task 5: Separate reader material from custody records

**Files:**
- Create: `build/eval136_custody.py`
- Test: `build/test_eval136_custody.py`

**Interfaces:**
- Consumes: synthetic reply records, a frozen rubric and disjoint calibration answers, two readers and one adjudicator identified by opaque IDs.
- Produces: `sheets(batch: dict, seed: int) -> tuple[list[dict], dict]` returning anonymous sheets and private key, `lock(batch: dict, key: dict, votes: list[dict]) -> dict` returning status, locked observations, disputes and eligibility evidence digest.

- [x] **Step 1: Write test_masking, test_calibration_stop and test_blind_majority.** Include a recognized baseline copy, presentation cue, exposed key, changed repeat vote, hidden mismatch, reader substitution, topical familiarity alone and missing adjudication. Exercise the Plan 77 amended fourth-fix distinction with synthetic gold labels for a conditional proposal and a later commitment.

```python
assert set(sheet) == {'label', 'task', 'rubric', 'reply'}
assert len(labels) == len(set(labels))
assert stopped['status'] == 'disputed' and prior == snapshot
assert unresolved['status'] == 'pending'
assert majority['observations'] == expected
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_custody.py`
- [x] **Step 3: Implement sheets in eval136_custody.py.** Shuffle with independent batch seeds and fresh opaque labels. Mix relabeled baseline copies into the candidate batch and hidden checks into every batch. Exclude paths, presentation order clues, counts, assignments and prior votes. Keep the mapping, original identities, copy links and gold answers private. Supply only disputed observations with context to the adjudicator.
- [x] **Step 4: Implement lock in eval136_custody.py.** Require all three fixed readers to match all calibration observations before scoring. Require independent initial votes, excerpts or recorded omissions and majority per observation and variant. Missing votes remain pending. Apply design lines 53–55 before releasing any eligibility. Quarantine on recognition or drift, flag affected earlier evidence without overwriting it and require independent review and separate recovery approval. Keep topical familiarity and alternative readings visible. Release only the eligibility decision to the scheduler.
- [x] **Step 5: Run green.** Repeat Step 2. Confirm copies and calibration records yield zero counted responses and locked grades cannot be rewritten.

### Task 6: Reconcile coverage and replicate the same improvement

**Files:**
- Create: `build/eval136_review.py`
- Test: `build/test_eval136_review.py`

**Interfaces:**
- Consumes: Task 3 schedule, Task 5 locked grades, native suite and stamped synthetic runs.
- Produces: `coverage(suite: object, runs: list[dict], planned: list[tuple], report: Callable) -> str` and `decide(records: list[dict], planned: list[tuple]) -> dict` with per-skill screening, pressure eligibility, owner-review status and criterion rows.

- [x] **Step 1: Write test_duplicate_across_runs and test_failed_alongside_verdict.** Exercise copied records under new run IDs, masking copies promoted to responses, distinct repetitions, absent or conflicting stamps, mixed rounds, missing, excess, void and ungraded cells. Verify native four-pass bar and partial coverage separately.

```python
with pytest.raises(ValueError):
    coverage(suite, renamed_duplicate, planned, report)
assert 'Failed' in table and 'Verdict' in table
assert failed == 1 and passes == 4 and threshold_met
assert perfect_cells == 0 and incomplete['owner_review'] is False
```

- [x] **Step 2: Write test_same_failure and test_independent_holds.** Match baseline failures on different repetitions. Break one identity dimension at a time, including observation, specific failure and variant. Include a ceiling, unrelated misses, a failed guard, a later caveat after unsafe advice and one missing model. Contrast R5.4 (6) in wording with (5) under pressure.

```python
assert unrelated['eligible'] is False
assert switched['owner_review'] is False
assert replicated['R4']['owner_review'] is True
assert replicated['R5']['owner_review'] is False
assert compound['responses'] == 1
```

- [x] **Step 3: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_review.py`
- [x] **Step 4: Implement coverage in eval136_review.py.** Require complete suite, hash, round and run identity, exact planned key and original receipt linkage for each counted record. Reject duplicates across runs before pooling. Render through `skills/writing-skills/scripts/evals/report.py` report separately per suite and round. Retain native coverage and adverse counts, flag excess before rejecting unplanned keys, and distinguish withheld from attempted. Zero valid is unavailable.
- [x] **Step 5: Implement decide in eval136_review.py.** Use all numbered criteria and variants from design lines 25–38 as fixture inventory. Require every observation to pass for a response pass. Group by skill, phase, model, case, observation, specific failure and variant. Require both complete baselines to share a mapped target failure per model before opening that skill. Require 5/5 valid candidate passes everywhere, no guard loss and superiority to both baselines on each informative target before pressure. Recompute independently under pressure and intersect informative improved identities excluding phase, retaining model. Each model needs a match with zero candidate failures and at least one in each baseline in both phases. Show paired reversals by repetition, disagreements, variation and inconclusive ceilings or off-target cases. No automatic adoption.
- [x] **Step 6: Run green.** Repeat Step 3. Verify a native passing threshold with one failure holds the skill even if every other cell is perfect.

### Task 7: Demonstrate the offline boundary end to end

**Files:**
- Create: `build/eval136_offline.py`
- Test: `build/test_eval136_offline.py`

**Interfaces:**
- Consumes: Tasks 1–6 and a synthetic scenario dictionary containing fixture bytes, simulated authorizations, interruptions, receipts and votes.
- Produces: `simulate(scenario: dict, db: Path) -> dict` returning an ordered event trace, access counts, reservations, coverage tables, decisions and outstanding gates. No command-line or live backend.

- [x] **Step 1: Write test_five_acceptance_checks and test_no_bypass.** Exercise each positive and negative example from design checks 1–5 through simulate. Include both skills, all four suite identities, a full synthetic trace, an ineligible skill, an interrupted trace and a disputed batch. Fail the test on network or child-process access. Use a fresh trace for each denial and count hash-only access separately. Assert the recorder sees no next request after unexpected tools, transfer, contamination, version drift or budget refusal.

```python
assert denied['candidate_reads'] == denied['materializations'] == denied['dispatches'] == 0
assert full['scored'] == 480 and full['external_calls'] == 0
assert held['next_dispatch'] is None
assert full['registration_authorized'] is False
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py build -- -q test_eval136_offline.py`
- [x] **Step 3: Implement simulate in eval136_offline.py.** Use a closed in-memory recorder. Reconcile persistent state, verify scheduled action and authority, gate rendering, reserve, persist intent, record once and settle. Include simulated non-scored grading and probes in aggregate accounting without rendering candidate inputs. Lock baseline grades before candidate access, then lock wording decisions before pressure. Stop the affected skill on custody failure and the campaign on unresolved shared authority. Preserve all recorded outcomes. Never import the live CLI, runner or panel, invoke registration, or construct a real experiment.
- [x] **Step 4: Run green.** Repeat Step 2. Compare the trace against independently specified expected events and counts for every acceptance example. Record a row per example with expected result, observed result, test name, revision and remaining limitation. An untested case or mismatch blocks compatibility sign-off.
- [x] **Step 5: Verify the combined change.** Run the commands below. Require all seven test files collected with zero failures and skips, successful registry and whitespace checks, and only the fourteen proposed new files beyond the initial inventory. Inspect untracked files explicitly in review. Require independent final review before handoff.

> Deviation: The dedicated reviewer roles were unavailable. The owner authorized fresh independent general-purpose reviewers for Tasks 1–7 and final review. These reviews were advisory. A scoped re-review confirmed both final findings were resolved.

```bash
uv run python build/run_suites.py build -- -q test_eval136_gate.py test_eval136_prompt.py test_eval136_schedule.py test_eval136_recovery.py test_eval136_custody.py test_eval136_review.py test_eval136_offline.py
uv run python build/run_suites.py --check
git diff --check HEAD
git status --short --untracked-files=all
```

## Handoff to Plan 136

Deliver the five-check evidence matrix and disclose any unresolved limitation. The offline extension exercises native prompt and reporting interfaces only. It cannot enforce selection in the existing CLI, establish real reader isolation, authenticate approvals, verify prices or qualify a client. Keep registration blocked pending separately reviewed integration proving committed registration and non-bypass across actual run, pilot, probe and grading paths. Preserve the frozen runner. Stop on any protected overlap.

Future scope, registration, versions, isolation probe, transfer, costs and execution each require applicable explicit authority. No slots reserved. Preserve all §9 evidence, rollback, lints, provenance and exact patch adoption requirements. R3 stays held. Plan 136 Task 5 steps 4–5, final review, retirement and Stage 2 remain open. Do not stamp the roadmap or retire the shared design through this supporting plan.
