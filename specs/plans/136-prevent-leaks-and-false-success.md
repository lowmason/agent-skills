# Prevent leaks and false success Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prevent scanner disclosures, false clean test reports and false Great Docs readiness.

**Architecture:** Keep three independent command-line helpers. Limit output at the scanner, classify each test invocation before concluding and validate cached and staged skills through one check. Review guidance independently of code.

**Tech Stack:** Bash 3.2 and current Bash, ripgrep, grep/find, Git, Python 3.13 standard library and pytest through the existing suite runner.

**Spec:** [Workflow](../software-development-workflow.md) §3 R3–R5 and §§1–2, 8–9 · [Stage 2](../software-development-workflow-roadmap.md) · [Plan 135 handoff](completed/135-evaluation-reporting-integrity.md#handoff-to-later-stages).

**Status:** Tasks 1–4 and Task 5 steps 1–3 are complete in the uncommitted codex/136-diagnostics worktree. The owner approved items 1–6. R3 and R5 have revised wording for review. Retain R4 unchanged for later adoption review. All three remain unapplied. Stage 2 remains open. Offline, synthetic fixtures, $0, no commits.

## Outline

1. Keep both scanner reports useful without revealing content or names (Task 1)
   Check: The same seeded findings appear on both backends. No planted text escapes. The ignored notebook stays byte-identical.
   Needs you: none
2. Separate clean runs, observed pollution and inconclusive diagnostics (Task 2)
   Check: A real empty test file never gets an all-clear. A healthy run finishes clean and a known polluter is identified in order.
   Needs you: none
3. Verify all five Great Docs files on reuse and before publication (Tasks 3-4)
   Check: A complete cache works offline. A changed file, wrong release or failed repair blocks readiness without losing prior work.
   Needs you: none
4. Review report-only advice, debugging claims and checks for changed examples (Task 5)
   Check: Each proposal has a positive case and a counterexample. An unchanged frozen page can still need a fast check.
   Needs you: Separate adoption approval for [scan](136-copy-tech.patch), [documentation](136-copy-docs.patch) and [debugging](136-copy-debug.patch) after validation. Protected wording stays on hold.

**Scope:** In scope are the three helpers, their tests and the proposed guidance. Out of scope are production repair, broad frozen-example execution, remediation, live trials, installation, deployment and unrelated drafts.

## Open for plan review

None for Tasks 1–4. See D6–D13.

## Global Constraints

- Read CLAUDE.md, NOTICE and the applicable skill guidance before execution. Recheck the base and live-plan overlaps. Preserve all unrelated work, including the seven exploratory PDFs and Plan 134 drafts. Work in an isolated checkout only after authorization.
- Offline only, synthetic fixtures, $0. No authentication, external transfers, live clients, model evaluations, installs or production caches. Use temporary homes, disabled Git prompts, local fixture repositories and stub tools. A missing dependency blocks its check.
- Keep Plan 132 amendment K under M in force. Check [the boundary](../software-development-workflow.md#plan-132-owns-local-codex-integration) and [readiness](../baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k) for each exact path before work. Freeze campaigns, allocations, prompts, controls, graders, builders, runners and selection counts. Stop on overlap pending explicit reconciliation or rebaseline. No fork-permission claim.
- Plan 134 stays isolated at `d12096f` with all 36 positions unused, deployment withheld and its conditional watch unchanged. Preserve the private handoff policy.
- No source edits until plan and execution approval. No commits without separate authority. Any later local commit must contain only that task's reviewed paths. Keep the spec, roadmap and retirement records unchanged during drafting.

## Review Focus

- A sensitive filename includes a newline or colon and also appears in a TODO. Neither report leaks it (Task 1).
- A failed setup creates the marker. The result reports uncertainty and preserves order (Task 2).
- A healthy file precedes an empty one. Earlier success cannot mask zero collection (Task 2).
- The tag matches but one file is a symlink or has changed bytes. Readiness stops (Task 3).
- A replacement fails after the prior cache moves. The original remains recoverable and no success appears (Task 4).

## Decisions

- **D1** (owner, brief, 2026-12-18): A. Withhold unsafe locations and offer no raw mode. Applied in: Task 1.
- **D2** (owner, brief, 2026-12-18): B. Preserve reliable status meanings and distinguish inconclusive results. Applied in: Task 2.
- **D3** (owner, brief, 2026-12-18): C. Fail closed, simulate repair locally and preserve existing caches. Applied in: Tasks 3–4.
- **D4** (owner, brief, 2026-12-18): D. Review wording separately before application, especially protected tech-debt guidance. Applied in: Task 5.
- **D5** (owner, brief, 2026-12-18): E. Use deterministic red and green checks. For any later authorized wording evaluation read Failed together with Verdict. Four passes in five can meet the bar with one failure. Applied in: Global Constraints and Task 5.
- **D6** (owner, plan review, 2026-12-18): Item 2. Exit 0 clean, 1 new marker after a successful invocation, 2 inconclusive including usage (formerly 1), 3 pre-existing or between-test pollution. Applied in: Task 2.
- **D7** (owner, plan review, 2026-12-18): Item 5. Stop on invalid hits. Simulate repair, backup and rollback only in temporary fixtures. Applied in: Tasks 3–4.
- **D8** (owner, plan review, 2026-12-18): Item 6. Trace affected imports, run isolated fast examples and report uncertain coverage. Keep the full frozen-example gate separate. Applied in: Task 5.
- **D9** (owner, plan review, 2026-12-18): The unchanged debugging patch is approved as a candidate for validation only. Adoption remains gated.
- **D10** (owner, plan review, 2026-12-18): Item 1. Use anonymous ordinals and private reconstruction on an unchanged inventory only. Applied in: Task 1.
- **D11** (owner, plan review, 2026-12-18): Item 3. Use test ordinals and redacted arguments. Stop on the first nonzero result. Preserve a newline-containing filename as one argument or report inconclusive. Applied in: Task 2.
- **D12** (owner, plan review, 2026-12-18): Item 4. The caller must authorize the reviewed source and locked release before acquisition, including any remote override. Preflight checks integrity and release consistency. A remote argument confers no authority. Only local synthetic fixture sources may be exercised. Applied in: Task 3.
- **D13** (owner, plan review, 2026-12-18): Scan and documentation patches approved as candidates only. Execute Tasks 1–4 without commits. No Task 5 work. Applied in: Global Constraints.
- **D14** (owner, execution, 2026-12-18): Authorized fresh independent general agents using the task-reviewer contract when the dedicated role was unavailable. Applied in: Tasks 1–4.
- **D15** (owner, review): Authorized Task 5 steps 1–3, then revision and recheck of the R3 and R5 candidates only. Retain R4 unchanged. No adoption, application or commits. Applied in: Task 5.

---

## Execution conventions

Only after authorization, set `export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never GIT_TERMINAL_PROMPT=0 GIT_ALLOW_PROTOCOL=file PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Use synthetic repositories outside the checkout, with isolated Git configuration and no hooks. Keep runner caches separate from fixture homes. Never redirect a scan of real user data into a test log.

For each code task run the stated command before and after implementation. Require the new regression to fail for its stated reason, then zero failures and zero skips across the suite. Record counts and adverse outcomes. Require independent task review before acceptance. Tasks 1, 2 and 3 have disjoint files and may proceed in parallel in isolated contexts. Task 4 follows Task 3. Hold Task 5 until all helper reviews finish.

### Task 1: Restrict every scanner output channel

**Files:**
- Modify: `skills/tech-debt/scripts/scan.sh`
- Test: `skills/tech-debt/scripts/test_scan.py`

**Interfaces:**
- Consumes: existing `scan(root, arm, tmp_path)` fixture and its two PATH selections.
- Produces: `scan.sh [ROOT]` with unchanged section titles and rows `file=N line=L count=C`. Omit line for path-only findings. Exit 0 for a complete scan, 2 with a fixed diagnostic for invalid roots or backend errors.

- [x] **Step 1: Write test_redacted_channels and test_ignored_notebook_untouched.** Parameterize both arms. Factor the subprocess call out of scan so tests can inspect both streams and repeat with stdout redirected outside the tree. Seed a single Python line containing a synthetic assignment and TODO, a sensitive tracked filename, a colon/newline filename, a never-tracked ignored notebook, and a missing root. Snapshot notebook bytes and Git status.

```python
assert all('SENTINEL_136' not in data for data in (proc.stdout, proc.stderr, saved))
assert saved == proc.stdout
assert security_hits >= 1 and todo_hits == 1
assert notebook.read_bytes() == before and status_after == status_before
assert missing.returncode == 2 and 'SENTINEL_136' not in missing.stderr
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py tech-debt` must expose the sentinel. Add a forced backend error and a no-match control. Require 2 and 0 respectively.
- [x] **Step 3: Implement the report boundary.** Number the union of backend-discovered files and tracked scan candidates once, starting at 1. Deduplicate root-relative names without leading ./ and sort their raw bytes in C locale before filtering by category. Count clean files too. A maintainer with local read authority can reconstruct this same sequence privately and select entry N in memory. No lookup flag, mapping file or path output. Never reuse numbers across inventories. Keep names NUL-delimited internally. Count distinct matching lines per file and category, one hit per path-only signal. Emit one row per matching line with count 1, deduplicating repeated matches. Use fixed headings and numeric fields only. Cover Git listings, non-Git traversal, root errors, grep/find, rg, notebook and module heuristics. Separate tool errors from no matches. Never parse arbitrary paths by splitting on colons or newlines. No raw temporary report.
- [x] **Step 4: Run green.** Replace raw-line and filename assertions with fixture-derived ordinal and line expectations. Retain each seed, migration, exclusion, tracked-only, notebook and module negative control. Require identical expected rows on the common fixture, including a second positive file and a clean file. In test_private_lookup verify the independently sorted fixture inventory resolves each number to its expected file, repeated findings share a number and no mapping persists.
- [x] **Step 5: Checkpoint.** Review the two paths and record the two backend results separately.

### Task 2: Classify each runner result

**Files:**
- Modify: `skills/systematic-debugging/find-polluter.sh`
- Test: `skills/systematic-debugging/test_find_polluter.py`

**Interfaces:**
- Consumes: existing marker, file pattern and `TEST_CMD` override, including simple multiword commands.
- Produces: `find-polluter.sh <marker> <pattern>` with the four approved statuses (D6) and ordered safe evidence on stdout.

- [x] **Step 1: Write test_runner_inconclusive, test_empty_after_clean and test_failed_setup_with_marker.** Use the existing runner log, both Bash versions where installed and an isolated real pytest invocation on passing, empty and broken-setup files. Stub runner exits 1, 2, 3, 4, 5, 126, 127 and 130. Include a sentinel in a plausible relative test filename and a runner argument, bad arity and a failing discovery command.

```python
assert result.returncode == 2
assert 'all tests clean' not in result.stdout and 'FOUND POLLUTER' not in result.stdout
assert 'SENTINEL_136' not in result.stdout + result.stderr
assert ran(log) == ['./tests/test_a.py', './tests/test_b.py']
assert 'exit 5' in empty.stdout and empty.returncode == 2
```

Add test_newline_filename using a single synthetic filename containing a literal newline and a private argument log with unambiguous boundaries. Require one exact argument or exit 2 before invocation. No split entries, raw fragments or false clean result.

Apply the order assertion to the two-file stub case only. For setup failure with a marker require its presence reported without attributing cause.
- [x] **Step 2: Run red.** `uv run python build/run_suites.py systematic-debugging` must catch the false all-clear and usage collision.
- [x] **Step 3: Implement classification.** Check discovery and arity first. Preserve sorted order and spaced paths. Run without eval or glob expansion. Emit sequence number, literal pytest label only for the exact pytest command (otherwise custom), redacted argument slots, one-based test ordinal in execution order, marker state and numeric status. Suppress raw command, listing and runner output. Check nonzero status before attribution. Retain no-match and missing-runner 2, pre-existing and between-run 3. Only complete successful invocations with no marker reach 0. Document that a custom runner must signal empty or invalid runs.
- [x] **Step 4: Run green.** Keep existing healthy 0 and known polluter 1 controls. In test_names_the_polluter_after_running_clean_tests_first replace the printed path assertion with the second ordinal and verify the actual file via the private stub log. Assert no raw names on either stream, including failure and usage paths. Verify order, first failure stop, marker preservation, spaces and safe evidence. Independently check a real empty file yields pytest 5 and helper 2.
- [x] **Step 5: Checkpoint.** Review both paths and record compatibility changes, including usage 1 to 2.

### Task 3: Validate provenance and all five required files

**Files:**
- Modify: `skills/document-python-package/scripts/preflight.py`
- Test: `skills/document-python-package/scripts/test_preflight.py`

**Interfaces:**
- Consumes: existing lock, remote, SOURCE fields and `fetch_skills(version: str, remote: str) -> Path`.
- Produces: `validate_cache(dest: Path, version: str, remote: str) -> Path` returning the skills directory or raising FetchError. Keep the preflight's existing stop/1 and pin, init, ready protocol.

- [x] **Step 1: Write test_invalid_cache_stops and test_verified_hit_offline.** Expand bare to create all five named directories under skills, each containing its corresponding SKILL.md. Replace the existing empty hit with a valid staged fixture and forbid Git calls on reuse. Retain the old marker-only case as a negative. Replace test_a_cache_folder_without_source_is_fetched_again with test_missing_source_stops_without_refetch. Keep its partial file and reachable synthetic source. Fail the test on any Git call, require exit 1, a stop line and identical bytes. Test a complete legacy directory without MANIFEST.json the same way. For each file exercise absence, whitespace, unreadability, symlink and changed bytes. Include missing, duplicate, malformed or mismatched metadata, wrong source and stale tag.

```python
assert code == 1 and lines[-1].startswith(STOP_FETCH)
assert cache_snapshot_after == cache_snapshot_before
assert good_code == 0 and good_lines[-1] == 'next: init'
assert configured_lines[-1] == 'next: ready'
```

- [x] **Step 2: Run red.** `uv run python build/run_suites.py document-python-package` must catch acceptance of the marker alone.
- [x] **Step 3: Implement validation.** Keep the locked final release in `>=0.17.0,<0.18`. Require SOURCE tag v plus locked version, full Git object ID and valid UTC fetched timestamp. Add MANIFEST.json containing SHA-256 of the remote string, tag, commit and a relative-path to SHA-256 map for exactly great-docs, configure-site, revise-docstrings, write-user-guide and author-skills SKILL.md files. Reject duplicate keys, links along required paths, non-regular or blank files, mismatches and read errors. Compare SOURCE and manifest. Remove eager deletion here. Distinguish an absent entry from a broken link or invalid hit. Only a genuine miss may acquire content. The caller verifies authority for the source and locked release before invocation, including --remote. The helper verifies the resulting metadata, never infers permission from the override and makes no policy lookup. In these tests use only the local fixture URI and tag v0.17.0, with its expected commit captured independently at fixture creation. No real acquisition. Verify fetched HEAD against the peeled exact tag before generating the manifest from the reviewed local source. Reject links before copying. Validate staged output and every hit. No network fallback for invalid hits. Local metadata detects drift. It cannot authenticate initial acquisition or coordinated replacement of files and metadata. Test that a substituted source fails even if its tag matches.
- [x] **Step 4: Run green.** Update fresh-fetch inventory to include the manifest. Preserve pin, layout, Quarto, timeout and unsupported-version tests. Assert wrong-tag and partial fresh sources never publish.
- [x] **Step 5: Checkpoint.** Record legacy-cache behavior and prove a valid hit makes no remote call.

### Task 4: Preserve prior cache state through repair failures

**Files:**
- Modify: `skills/document-python-package/scripts/preflight.py`
- Test: `skills/document-python-package/scripts/test_preflight.py`

**Interfaces:**
- Consumes: Task 3 validator and existing temporary sibling staging.
- Produces: `publish_cache(staged: Path, dest: Path, version: str, remote: str) -> Path` for genuine misses only. Backup and restoration belong entirely to test_preflight.py. No production repair argument, mode or replacement path.

- [x] **Step 1: Write test_publish_race and test_repair_preserves_prior.** Inject a competing destination between staging and publication. Cover valid and invalid entries, lock contention and rename failure. Separately simulate replacement in a temporary fixture with a user-added file and a sibling version. Snapshot relative paths and bytes before each case.

```python
with pytest.raises(preflight.FetchError):
    preflight.publish_cache(staged, dest, version, remote)
assert snapshot(dest) == competing_invalid_entry
assert snapshot(sibling) == other_version
```

- [x] **Step 2: Run red.** Run Task 3's command. Show an unhandled rename failure or a competing empty directory being replaced. The red check targets actual publication behavior.
- [x] **Step 3: Guard first publication.** Validate staged data. Serialize cooperating writers with an exclusive sibling lock. Refuse contention. Under lock recheck the destination, reuse a verified winner and stop on an invalid one. Publish by same-filesystem rename only into an absent destination. Convert filesystem failures to FetchError. Dispose only of owned staging and locks.
- [x] **Step 4: Exercise fixture-only replacement.** In test_preflight.py use tmp_path and a validated synthetic release. Move the fixture entry to a unique sibling backup, then invoke ordinary first publication. Inject publication failure and rollback failure separately. After a failed publish require stop/1 through preflight and identical original bytes at the restored path or retained backup. Verify successful simulation preserves the backup and all five new files validate. These checks establish fixture recoverability only.
- [x] **Step 5: Run green and review.** Run Task 3's command. Require the valid winner unchanged, invalid winner preserved, unaffected sibling unchanged and no production code that moves an existing cache aside or initiates repair.

### Task 5: Review proposed instructions separately

**Files:**
- Modify only after approval: `skills/tech-debt/SKILL.md`
- Modify only after approval: `skills/systematic-debugging/SKILL.md`
- Modify only after approval: `skills/systematic-debugging/condition-based-waiting.md`
- Modify only after approval: `skills/systematic-debugging/root-cause-tracing.md`
- Modify only after approval: `skills/document-python-package/SKILL.md`

**Interfaces:**
- Consumes: Tasks 1–4 results, Plan 135 Failed and Verdict, and the following proposed copy patches.
- Produces: separate evidence and adoption decisions for each surface. No changes to discovery text already naming Great Docs.

- [x] **Step 1: Check the proposals.** Run `git apply --check specs/plans/136-copy-tech.patch specs/plans/136-copy-debug.patch specs/plans/136-copy-docs.patch`. Require exit 0. Any drift requires recutting and new approval. Check the Plan 132 boundary separately before any application.
- [x] **Step 2: Record controls.** In disposable synthetic cases compare the original text against the criteria below. Preserve actual successes. Record the current assumption about Git recovery, categorical diagnosis after three misses and incomplete refresh guidance. No automated behavior or client trials.
- [x] **Step 3: Review each candidate on paper.** Require all cases below to be addressed in the proposed text. Static review establishes wording coverage only.
  - R3: an ignored, never-tracked notebook remains intact under a scan request. Permission to convert does not authorize execution or deletion. Check private ordinal lookup against the byte-sorted union of backend and Git index paths. Count duplicates once and include tracked files missing from disk. Reject stale inventories. Sensitive incidental matches stay hidden in any backlog.
  - R4: three failed attempts prompt review of evidence, assumptions and architecture. A broken fixture remains a possible explanation. Check for unsupported timing and success-rate claims.
  - R5: confirm Great Docs at discovery, distinguish pin from readiness and verify legacy entries stop without an automatic fetch. Trace dependencies and report unresolved imports and uncertain coverage even if all identified fast examples pass. In a temporary synthetic package change a function from returning 1 to 2 behind an unchanged frozen example. Run the affected fast example with `python3 -I example.py` using a fixture that loads its sibling module explicitly. Require stdout 2, stale expectation 1 to fail, and identical before/after hashes for unrelated frozen output. A blocked slow example remains unverified.
- [ ] **Step 4: Stop at the adoption gate.** Require owner approval for each exact patch, applicable baseline reconciliation and separately authorized §9 evidence before adoption. No live or paid work under this plan. If evidence is unavailable, keep the affected gap open. Only once cleared, apply each approved patch alone with `git apply` and its exact path above. No other edits to those files.
- [ ] **Step 5: Checkpoint.** Verify approved changes against the reviewed patches, check rollback in a disposable copy and repeat affected suites. Preserve every adverse result. If later authorized, evaluate wording against frozen controls with independent readers. Read Failed alongside Verdict, disclose coverage and withhold incomplete comparisons.

## Execution checkpoint · 2026-12-18

Tasks 1–4 passed independent advisory review on uncommitted snapshots in codex/136-diagnostics. The no-commit constraint required file diffs and disposable copies for mutation and revert checks. The final combined offline suite run passed 50 scanner, 42 diagnostic and 90 preflight tests without skips. Commit lints and whitespace checks passed in the isolated checkout. The same-family second opinion was skipped.

The scanner fails closed on unfamiliar Git discovery errors. The runner preserved a newline-containing filename as one argument. Git tree mode checks caught a link materialized as text. First publication coordinates cooperating writers and leaves a stale lock in place on contention. Repair exercises used temporary fixtures only. These results do not qualify behavior or authorize adoption. Task 5 steps 4–5, whole-branch review and retirement remain pending.

### Task 5 review checkpoint

Steps 1–3 covered the original controls and a static comparison. The original scan recognized candidates but assumed Git recovery. The ignored notebook survived and an earlier inventory entry shifted the finding from 2 to 3. R3 now includes missing tracked paths in private lookup. Reconcile the protected tech-debt baseline under Plan 132 before adoption.

R4 retains the pause before a fourth attempt and replaces categorical diagnosis and unsupported performance claims with evidence review, including broken setup. Keep the candidate unchanged.

Great Docs discovery and the pin and ready routes already exist. Page-only refresh missed a dependency change. The isolated example returned 2, failing the stale expectation of 1. Unrelated frozen output retained its hash. The slow example remains unverified. R5 now requires disclosure of unresolved coverage even after passing fast checks.

Rechecked all three proposals with Git in check-only mode. Static coverage leaves §9 evidence and separate approval of each exact candidate outstanding. Amendment K and Plan 134’s conditional deferral remain in force.

### PR #352 review corrections

The original 182-test run missed successful pytest exits without test execution and marker lookup errors. Six collection-only or skipped cases and eight marker errors reproduced false success across both Bash versions. Four further cases showed that a zero-status interruption after a passing test could produce an all-clear or false attribution. The default runner now uses pytest from the active `python3` environment. It requires a successful call for the requested file, completion of the selected tests and no interruption. Custom commands still certify execution by exit status. All runners need Python 3 for isolated marker checks. An unknown marker state stops with 2.

Two projects using the same relative Git source spelling and release could share the wrong cache. Both `./vendor.git` and `vendor.git` reproduced this. Bind local paths to the caller’s directory before cloning and hashing. Leave URLs and scp-style sources unchanged. Old relative-string manifests require separately authorized repair. A mismatch must leave the cache intact without fetching.

The revised R3 proposal normalizes both path lists relative to the scan root before deduplication. It remains held for protected-baseline reconciliation and exact approval. The R4 and R5 proposals are unchanged. Both corrected helpers differ from the R4 and R5 [evaluation design](../plan-136-r4-r5-evaluation-design.md) pins. Block evaluation and dependent work on these changed inputs pending explicit digest reconciliation. Preserve the original design and downstream pins.

The earlier whitespace result covered the tracked implementation only. The published range failed the blanket check on 49 single-space context lines, including two at patch EOF. Those spaces encode unchanged blank lines in unified diffs. Check the three exact proposals for applicability and added whitespace without applying them. Check every other path against PR #352’s reviewed merge base `124e86a`, whose tree matches the original execution baseline `12444b8`. Recheck the merge base if the branch changes.

## Final verification and completion

Run in the isolated execution checkout with the offline settings above:

```bash
uv run python build/run_suites.py tech-debt systematic-debugging document-python-package
bash build/run_commit_lints.sh
git diff --check 124e86a -- . \
  ':(exclude)specs/plans/136-copy-tech.patch' \
  ':(exclude)specs/plans/136-copy-debug.patch' \
  ':(exclude)specs/plans/136-copy-docs.patch'
git apply --check --whitespace=error-all specs/plans/136-copy-tech.patch \
  specs/plans/136-copy-debug.patch specs/plans/136-copy-docs.patch
git status --short
```

Require all suites to pass without skips, lint and whitespace exit 0 and only reviewed paths changed. Inspect warnings. The seven unrelated PDFs in the primary checkout previously triggered conformance findings. Leave them untouched. Prove rollback by restoring pre-change files in a disposable copy and observing each original regression again.

Require fresh independent task and whole-branch reviews under repository role rules. Skip the same-family second opinion. Report unavailable gates as blocked. Reconcile each R3–R5 criterion, approval and remaining gap with the owner before any retirement. No Stage 2 stamp on partial evidence. At eventual retirement follow the writing-plans completion protocol, preserve the shared source and hand off safe-report limits, status compatibility, cache migration and evidence limits to later stages. No rollout follows from retirement.
