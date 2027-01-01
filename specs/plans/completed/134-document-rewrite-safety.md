# Document Rewrite Safety Implementation Plan

**Status: COMPLETE (2026-12-17)** — executed via subagent-driven-development; nothing deferred

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Preserve the author's uncommitted work when an agent rewrites a document.

**Architecture:** A read-only helper inspects a literal path, classifies Git state and emits one decision. A second call checks the original decision immediately before editing. A separate read-only check compares the original after a copy.

**Tech Stack:** Python 3.13 for development, standard library, local Git and pytest.

**Spec:** [specs/document-rewrite-safety.md](../../completed/document-rewrite-safety.md)

Approved for isolated offline execution with local commits · 2026-12-17 · Base bfa962f. No deployment, merge or push.

## Outline

1. Choose a safe destination before a document rewrite (Tasks 1-2)
   Check: A link to an edited manual selects a new sibling. A clean tracked document stays in place. An occupied copy name or uncertain state stops the rewrite.
   Needs you: Confirm the path and repository defaults below.
2. Detect changes between selection, editing and verification (Task 3)
   Check: A late edit or new destination stops the write. After a copy the original still matches its recorded identity and content.
   Needs you: Confirm the separate preservation check.
3. Teach the skill to use the selected destination (Task 4)
   Check: Both the short summary and detailed procedure require confirmation before writing. The isolated installation includes the helper.
   Needs you: Review the [proposed wording](134-copy.patch) for both files.
4. Record exactly what the offline checks establish (Task 5)
   Check: The evidence separates mechanical results from unrun behavior tests. The live skill remains unchanged.
   Needs you: none

**Scope:** in: the document rewrite helper, tests, instructions and evidence · out: deployment, live comparisons, the upstream linter and other skills.

## Open for plan review

1. Which document paths qualify? Use a trusted local directory, relative names and at most one relative source link inside it. Stop on unsupported platforms, ambiguous aliases or uncertain scope. The alternative allows more link chains and requires more checks. Task 1.
2. How conservative should Git checks be? Compare raw bytes, mode and index against the recorded revision without running filters. A difference can select a copy even when Git normalizes it away. The alternative relies on Git status alone. Task 2.
3. How should a copy be checked? Keep separate fingerprints for the decision and the source. Verify preservation through a read-only helper call. The alternative leaves comparison to the agent. Task 3.
4. Where should offline work finish? Keep the reviewed candidate in isolation and record the results in a new findings file. Publishing directly would change the linked skill before behavioral review. Tasks 4–5.

## Global Constraints

- Read the spec including its review defaults. Only begin after approval in a clean isolated execution checkout. Keep the primary checkout and its unrelated PDFs untouched.
- Python standard library and local Git only at runtime. Use the repository dev Python and pytest for tests. Use single quotes, bare imports and directory-scoped suites.
- Local branch and disposable fixture commits authorized. No live test, authentication, transfer, added spend, configuration change, deployment, push or merge. Amendment K remains in force.
- During separately authorized execution use offline tools with UV_OFFLINE=1 and UV_PYTHON_DOWNLOADS=never. Fixture commits require authorization too. Use disposable repositories with local identity arguments, no hooks or remotes. Never stage or commit user documents.
- Each task ends with a reviewable diff. Commit only with separate authority, using only its listed files. If the executor requires commits, resolve that before execution. No same-family second opinion or external dispatch.
- Preserve the original kit, records, skill licenses, NOTICE, adapters, deferred entries and linter. Use writing-skills for the isolated wording candidate. No deployment until its control, micro-test and pressure-test requirements are resolved with the owner.

## Review Focus

- A tracked link has a different Git mode. The edited manual survives and the sibling is selected. Task 2, test_tracked_link.
- A dangling destination link looks absent to ordinary existence checks. Stop. Task 1, test_occupied.
- A name containing a wildcard must never select a different indexed file. Task 2, test_literal.
- A replacement with identical bytes must invalidate the first check. Task 3, test_stale.
- Restoring a target after writing can hide a failure. Observe write operations during helper calls. Task 3, test_read_only.

## Decisions

- **D11** (owner, final review, 2026-12-17): Approved amendment F. Pass literal values as separate arguments or through the environment with required nonempty Bash expansions. Retain the two earlier patches. The final review also found that R1 protection needs to include the physical working directory. Applied in: Tasks 1, 4 and 5.

- **D10** (owner, execution, 2026-12-17): Approved E. Invoke the helper with uv run, declare Python 3.11+ and an empty dependency list, and state uv, Git and POSIX requirements. Leave the vendored linter unchanged. The orphan-file check required applying the first approved patch in Task 1. The portability check requires the second in Task 3. Applied in: Task 1, Task 3 (spec amendment), Task 4.

- **D9** (owner, plan review, 2026-12-17): Approved the spec, plan, defaults A–D in order above, exact copy patch and isolated offline execution with local commits including disposable fixtures. Applied in: Global Constraints and Tasks 1–5.

- **D1** (owner, design review, 2026-12-17): Option B, a deterministic read-only selector. Applied in: Tasks 1–3.
- **D2** (owner, design review, 2026-12-17): Clean tracked ordinary files in place, safely classified alternatives to a sibling. Applied in: Tasks 1–2.
- **D3** (owner, design review, 2026-12-17): Stop on uncertainty. Applied in: Tasks 1–4.
- **D4** (owner, design review, 2026-12-17): Revalidate immediately before the first write. Applied in: Tasks 3–4.
- **D5** (owner, design review, 2026-12-17): Limit scope to the ASD-STE100 rewrite workflow and supporting tests. Applied in: Global Constraints.
- **D6** (owner, design review, 2026-12-17): Preserve Plan 114 and its evidence. Applied in: Global Constraints and Task 5.
- **D7** (owner, design review, 2026-12-17): Keep historical thresholds and add zero write-throughs. Applied in: Task 5.
- **D8** (owner, design review, 2026-12-17): Separate offline delivery from behavioral confirmation. Applied in: Tasks 4–5.

---

Run each command from the repository root unless grouped. Each test example defines the assertions to implement with pytest fixtures. The recurring suite command is `uv run python build/run_suites.py write-with-asd-ste100`. Check zero failures and account for every skip.

### Task 1: Classify paths and refuse unsafe destinations

**Files:**
- Create: `specs/plans/134-copy.patch`
- Modify: `skills/write-with-asd-ste100/SKILL.md`
- Modify: `skills/write-with-asd-ste100/references/document-rewrite.md`
- Create: `skills/write-with-asd-ste100/scripts/rewrite_target.py`
- Test: `skills/write-with-asd-ste100/scripts/test_rewrite_target.py`

**Interfaces:**
- Consumes: R1–R2 and the precedence defaults.
- Produces: `inspect_source(path: str) -> Source`, `copy_path(path: str) -> str` and `Unsafe(ValueError)`. Source holds the inspected facts required by R3. Only the copy branch checks sibling occupancy.

- [x] **Step 1: Write filesystem tests.** Use tmp_path as the working directory. Build docs/manual.md with a local edit and docs/guide.md pointing to manual.md. Include a hard link. Test direct and linked paths from inside protected directories before any content read. Parametrize suffixes, bad sources and every occupied sibling kind in R2.

```python
def test_link(manual_link):
    assert inspect_source('docs/guide.md').is_link
    assert copy_path('docs/guide.md') == 'docs/guide.ste.md'
    assert manual_link.readlink() == Path('manual.md')

def test_suffix(name, expected):
    assert copy_path(name) == expected

def test_occupied(occupied_sibling):
    with pytest.raises(Unsafe):
        copy_path('docs/guide.md')

def test_unsafe(bad_source):
    with pytest.raises(Unsafe):
        inspect_source(bad_source)
```

- [x] **Step 2: Run the suite.** Expect collection failure on the missing helper.
- [x] **Step 3: Implement the interfaces.** Inspect components with lstat, use no-follow opens and compare descriptor and entry identities. Reject protected paths before content access. Include a test double for unreadable paths, special files, parent links, escapes, chains and protected aliases. Never open a FIFO for reading.
- [x] **Step 4: Run the suite.** Expect all path tests and existing linter tests to pass.
- [x] **Step 5: Review the two files.** Suggested authorized commit subject: feat(ste): classify document paths and guard sibling names.

> Deviation: The orphan-file check required applying the approved wording in Task 1.

### Task 2: Make Git decisions without changing the repository

**Files:**
- Modify: `skills/write-with-asd-ste100/scripts/rewrite_target.py`
- Test: `skills/write-with-asd-ste100/scripts/test_rewrite_target.py`

**Interfaces:**
- Consumes: Task 1 Source, Unsafe and copy_path.
- Produces: `select(path: str) -> dict` with the R3 decision fields. Task 3 adds fingerprints and CLI handling.

- [x] **Step 1: Add Git fixtures and assertions.** Rebuild the Plan 114 tracked link and dirty target from scratch. Parametrize every R2 Git state including missing Git, corrupt metadata, conflicts, altered mode, hidden index flags, clean normalized content, unborn HEAD, hard links and no repository. Pair literal names with a clean decoy. Use traps to detect filter or monitor execution.

```python
def test_tracked_link(tracked_link):
    result = select('docs/guide.md')
    assert (result['decision'], result['destination']) == ('COPY', 'docs/guide.ste.md')
    assert tracked_link.read_bytes() == DIRTY_GUIDE

def test_state(state, expected, destination):
    result = select(state.path)
    assert (result['decision'], result['destination']) == (expected, destination)
    assert not state.trap.exists()

def test_literal(dirty_literal):
    assert select(dirty_literal)['decision'] == 'COPY'
```

- [x] **Step 2: Run the suite.** Expect failure for missing select.
- [x] **Step 3: Implement select.** Use subprocess argument arrays, literal pathspecs, no optional locks, no lazy fetching, disabled monitors and prompts, no inherited Git overrides. Validate command status and exact records. Compare index with HEAD via ls-tree and raw bytes via cat-file. Read metadata only for a link entry. On uncertainty return STOP with no destination. Avoid status commands that can execute filters.
- [x] **Step 4: Run the suite.** Expect all state cases to pass with no trap fired.
- [x] **Step 5: Review the two files.** Suggested authorized commit subject: feat(ste): distinguish clean files from protected local work.

### Task 3: Verify the decision and detect changed originals

**Files:**
- Create: `specs/plans/134-copy-runner.patch`
- Modify: `skills/write-with-asd-ste100/SKILL.md`
- Modify: `skills/write-with-asd-ste100/references/document-rewrite.md`
- Modify: `skills/write-with-asd-ste100/scripts/rewrite_target.py`
- Test: `skills/write-with-asd-ste100/scripts/test_rewrite_target.py`

**Interfaces:**
- Consumes: Task 2 select and R3.
- Produces: `main(argv: list[str]) -> int`, the three invocation modes and JSON responses in the spec.

- [x] **Step 1: Add subprocess and mutation tests.** Define cli to return exit code and parsed stdout. Cover stale source content, same-byte replacement, parent replacement, link swap, index-only change, newly occupied destination and both malformed and conflicting options. Snapshot HEAD, index bytes, directory entries, identities, links and contents. In an isolated Python subprocess observe write opens and filesystem mutation events with an audit hook. Allow only inspected read-only Git calls. Prove the observer detects an intentional write followed by restoration in a disposable positive control.

```python
def test_stale(selection, change):
    change()
    code, out = cli('--expect', selection.digest, '--', selection.path)
    assert (code, out['decision'], out['destination']) == (2, 'STOP', None)

def test_repeat(selection):
    assert cli('--expect', selection.digest, '--', selection.path) == (0, selection.result)

def test_preservation(copy_case, preserved):
    assert cli('--verify-copy', copy_case.source_digest, '--', copy_case.path) == (
        0 if preserved else 2, {'preserved': preserved})

def test_read_only(observed):
    assert observed.positive_control_caught
    assert observed.mutations == []
    assert observed.before == observed.after
```

- [x] **Step 2: Run the suite.** Expect failure on missing CLI output.
- [x] **Step 3: Implement the CLI.** Hash canonical length-delimited or sorted JSON fields per R3. Reject invalid digests, stale observations and simultaneous modes. Include null source_fingerprint on STOP. Check verification independently of normal sibling occupancy. Exercise valid copy, absent or aliased sibling and altered original. Ensure no traceback or document text in failures.
- [x] **Step 4: Run the suite.** Require passing assertions in all modes and the positive control. Python audit events do not cover Git internals. Keep the Git command checks and state snapshots.
- [x] **Step 5: Review the two files.** Suggested authorized commit subject: feat(ste): recheck rewrite decisions and verify copy preservation.

> Deviation: Owner-approved amendment E added the uv runner patch to satisfy the portability check.

### Task 4: Integrate the isolated wording candidate

**Files:**
- Create: `specs/plans/134-copy-arguments.patch`
- Modify: `skills/write-with-asd-ste100/SKILL.md`
- Modify: `skills/write-with-asd-ste100/references/document-rewrite.md`

**Interfaces:**
- Consumes: Task 3 CLI.
- Produces: One isolated skill candidate with the reviewed instructions and helper.

- [x] **Step 1: Replay the approved patches.** In a disposable export of the two skill files at bfa962f, check and apply 134-copy.patch then 134-copy-runner.patch then 134-copy-arguments.patch with git apply --check and git apply. Stop on mismatch. Confirm the checkout serves no live skill link.
- [x] **Step 2: Compare both files.** Require cmp equality with the isolated candidate. Record the integration checks in this plan. No live control or treatment is authorized.
- [x] **Step 3: Check packaging.** From the root run the following in a subshell. Expect success for each fresh temporary home. No client starts.

```bash
(
  set -eu
  for runtime in claude codex gemini; do
    home=$(mktemp -d)
    python3 -B install.py "$runtime" --home "$home" --skill write-with-asd-ste100 --copy
    case "$runtime" in
      claude) root=.claude/skills ;;
      gemini) root=.gemini/config/skills ;;
      codex) root=.agents/skills
        python3 -B install.py codex --home "$home" --skill write-with-asd-ste100 --copy --verify ;;
    esac
    for file in SKILL.md references/document-rewrite.md scripts/rewrite_target.py; do
      dest="$home/$root/write-with-asd-ste100/$file"
      test -f "$dest" && test ! -L "$dest" || exit 1
      cmp "skills/write-with-asd-ste100/$file" "$dest"
    done
  done
)
```

- [x] **Step 4: Run** `uv run python build/run_suites.py build -- test_runtime_support.py`. Expect exit 0 and no dependency drift. Report skips.
- [x] **Step 5: Review both files.** Suggested authorized commit subject: docs(ste): require explicit rewrite destination checks.

> Deviation: Replayed two earlier patches and recorded the integration evidence. Final review added the approved third patch and repeated packaging.

**Offline integration at `15d5240`.** In a disposable export of both files from `bfa962f`, `git apply --check` and `git apply` succeeded for `134-copy.patch` followed by `134-copy-runner.patch`. Both files matched the isolated candidate byte for byte. The three live skill links pointed to the primary checkout. Both instructions require the helper before reading and again before writing. The detailed procedure also requires exclusive copy creation and a separate preservation check.

The Step 3 copy installs in fresh Claude, Codex and Gemini homes produced nine regular, non-symlink files that matched their sources. Codex verification reported one present, zero missing and matching files. The Step 4 runtime suite passed all 350 tests with zero skips and no dependency drift. No live client or behavioral comparison ran.

### Task 5: Record offline evidence and the remaining release gate

**Files:**
- Create: `specs/findings/document-rewrite-safety.md`

**Interfaces:**
- Consumes: Tasks 1–4 candidate and checks.
- Produces: Revision-specific evidence and open behavioral criteria under R4–R5.

- [x] **Step 1: Verify scope.** Run `git diff --exit-code bfa962f -- skills/write-with-asd-ste100/scripts/ste-lint.py specs/baseline/red-baseline-ste-obligation-word.md specs/baseline/red-baseline-ste-obligation-word`. Expect no diff. Inspect `git status --short` for extra files.
- [x] **Step 2: Run the skill suite again and run** `bash build/run_commit_lints.sh` **offline.** Expect zero exits. Record unavailable dependencies, failures, warnings and skips separately. Never fetch to resolve a miss.
- [x] **Step 3: Write findings.** Record the candidate revision and changes, commands, counts, mutation observer coverage and limits, race window, packaging checks and outstanding gates. Cite R5 and the original retrospective. Distinguish 7/14 attempted from 3/10 counted. List both five-run model groups as unrun and the zero-write target as unverified. Do not mark either deferred item complete.
- [x] **Step 4: Review evidence against R1–R5 and run** `git diff --check`. Expect exit 0. Inspect new files separately. Suggested authorized commit subject: docs(ste): record offline rewrite checks and qualification limits. Stop before deployment.
