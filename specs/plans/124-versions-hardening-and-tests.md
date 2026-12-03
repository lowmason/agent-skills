# Versions Hardening and Tests Implementation Plan

**Status: COMPLETE (2026-12-02)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the three open plan 66 items of the 2026-12-02 `/deferred` pass (track A). They are the `build/versions.py` rough edges (a) to (e), the Minor test gaps, and the recommend-visualization re-check on the pinned Polars.

**Architecture:** The work has six tasks. Tasks 1 to 4 harden `build/versions.py` one layer at a time: the PyPI fetch, `run` and `verify`, the `drift` report, and the weekly workflow. Each task writes the test-gap cases next to its fix, so no test pins behavior that a later task changes. Task 5 fills the pure-test gaps of `build/test_versions_check.py` and proves that each test bites with a mutation. Task 6 re-runs the recommend-visualization library claims on the pinned stack. It rewrites the five `Polars 1.42` citations and removes that `HISTORICAL` entry in one commit.

**Tech Stack:** Python 3.13 (the dev Python in `build/versions.toml`), stdlib only in `build/versions.py`, pytest and pyyaml in the `build` suite, GitHub Actions YAML, and Altair, matplotlib, plotly and Polars for Task 6 only.

**Spec:** none. The requirements are three items of `specs/deferred_items.md`, all in section `## 66-package-versions — 2026-10-27`:
1. "Harden `build/versions.py` against the rough edges that the plan 66 reviews found", points (a) to (e). Done when: each point is fixed or ruled out with a reason.
2. "Fill the test gaps that the plan 66 reviews listed as Minors". Done when: each listed case has a test.
3. "Re-check the recommend-visualization library claims on the pinned Polars". Done when: each claim is re-run on the pinned versions, the five citations name them, and `HISTORICAL` in `build/versions_check.py` has no `Polars 1.42` entry.

The design record of the code is `specs/completed/package-versions.md` (R3.5 exit codes, R3.6 error messages, R4 the `check` lint). Read R3 and R4 before Task 1.

## Global Constraints

- `build/versions.py` stays stdlib-only. Do not add `packaging` or any other import: the documented commands and the workflow run it as `uv run python build/versions.py` with no `--with`.
- Single quotes, f-strings, 4-space indent (`rules/clean-code-python.md`). Named constants for HTTP codes (G25).
- A test source never spells the interpreter flag and a Python version together, because `versions.py check` reads `build/`. Build such text from parts, as `FLAG = '--python'` does in `build/test_versions_check.py`.
- Test command: `uv run python build/run_suites.py build -- <test file>[::<test name>] -q`, from the repo root. Each task states its test delta as `+N`. Never write an absolute total.
- Out of scope: plan 66's D14 (whether the 3.15 `drift` pass may set exit 1), the `h5py` cp315 wheel, and every other deferred item. Do not change D14's rule that either `drift` pass can set a failing exit status. F1 changes which failing status a failed install gives (2 in place of 1), and the owner reviews that under F1.
- The freeze date and the pins in `build/versions.toml` do not change in this plan.
- Before each commit, run `bash build/run_commit_lints.sh`. Expected: `commit lints passed`.

## Review Focus

1. A PyPI release that is gone (HTTP 404) during `verify` or `drift`: the person expects a message that names the release as missing, not "cannot reach". Pinned in Task 1 (`test_fetch_json_names_a_missing_release`).
2. A `--pin` on `verify` for a `[packages]` entry in no gate, uploaded after the freeze date: the person expects the R3.6 message (package and date) and exit 2 before any uv run. Pinned in Task 2 (`test_verify_refuses_a_late_pin_of_a_package_in_no_gate`).
3. A weekly run that reaches the job timeout: the person expects the step summary to hold the report of each pass that finished. Pinned in Task 4 (`test_drift_writes_each_finished_pass_to_the_report_file` and the workflow test `test_versions_drift_summarizes_the_report_file_after_any_outcome`).
4. One odd PyPI version string (a post-release, or text that is not a version) during `drift`: the person expects the rest of the report and the gates to still run. Pinned in Task 3 (`test_drift_flags_a_version_it_cannot_compare_and_still_runs_the_gates`).
5. `verify --no-freeze` on a machine where the root `uv.toml` sets the cutoff: the person expects no cutoff at all. Pinned in Task 2 (`test_no_freeze_sets_uv_no_config_for_every_uv_call`).

## Decisions

- **D1 (owner, 2026-12-02): F1 accepted, no spec edit.** A gate stack that cannot install counts as "cannot resolve" under R3.5, so no amendment task. F1's text below is corrected to the facts of scheduled run 46367678019.
- **D2 (owner, 2026-12-02): F2 and F3 accepted as written.**
- **D3 (owner, 2026-12-02): F4 accepted as written.**
- **D4 (owner, 2026-12-02): F5 accepted as written.**

Defaults that this plan settled, now accepted as D1 to D4:
- **F1, item 1(b).** R3.5 requires exit 2 for a network failure in `drift` only. `verify` must only exit non-zero, and the module docstring promises 2. This plan adds an install-only warm-up before each gate step of `verify` and `drift`. A failed warm-up is an install failure: the step is reported as `cannot install`, the run goes on with the other steps, and the run exits 2. The `suites` step installs inside `run_suites.py`, so its install failures stay a gate failure (exit 1), and the module docstring says so. **Today's weekly job exits 1 with or without F1.** Scheduled run 46367678019 (2026-11-30) shows `jax cpu examples | pass` on 3.15, because `tensorstore` 0.1.87 shipped cp315 wheels on 2026-11-26. Only `suites` fails there, on an `h5py==3.16.0` source build, and a `suites` install failure stays exit 1. F1 matters when a `snippets` or `jax-cpu` stack cannot install. Applied in: Task 2.
- **F2, item 1(d), `--no-freeze`.** `run` and `verify` with `--no-freeze` set `UV_NO_CONFIG=1`, as `drift` does, so the flag means no cutoff. The help text loses its caveat. Applied in: Task 2.
- **F3, item 1(d), `--pin` outside the gate.** `run GATE --pin PKG==X` where `PKG` has a `[packages]` entry but is not in `GATE` is refused: exit 2, with a message that names the package and the gate. Applied in: Task 2.
- **F4, item 1(c), version strings.** `drift` compares the leading dotted-integer release part of each version (`1.6.0.post1` compares as `1.6.0`). A version with no such part gets the row flag `cannot compare <value>`, and the run continues. The flag does not change the exit status. Applied in: Task 3.
- **F5, item 1(e).** `drift --report PATH` writes the report to `PATH` after the header and after each pass. The workflow gives the drift step a step-level `timeout-minutes: 80` (job: 90) and adds an `if: always()` step that appends the file to the step summary. The step summary then holds the report only, and a timed-out run keeps each finished pass. Applied in: Task 4.

---

### Task 1: PyPI layer — a 404 names a missing release, and missing upload times do not crash

Item 1(d) parts 2 and 3, and the item 2 gaps "an empty `first_upload` file list" and "the `fetch_json` failure wrapper".

**Files:**
- Modify: `build/versions.py` (`fetch_json`, `first_upload`)
- Test: `build/test_versions.py`

**Interfaces:**
- Produces: `fetch_json(url: str) -> dict` raises `VersionsError` with `'{url}: PyPI has no such release (HTTP 404)'` on a 404, `'{url}: HTTP {code}'` on another HTTP error, and the old `'cannot reach {url}: …'` on any other `OSError` or `ValueError`. `first_upload(urls, what) -> datetime` skips an entry with no `upload_time_iso_8601`. It raises `VersionsError(f'{what}: PyPI lists no files')` on an empty list and `VersionsError(f'{what}: PyPI lists no upload time')` when no entry has one.

- [x] **Step 1: Write the failing tests** in `build/test_versions.py`:
  - `test_fetch_json_names_a_missing_release`: monkeypatch `urllib.request.urlopen` to raise `urllib.error.HTTPError(url, 404, 'Not Found', {}, None)`. Assert that `VersionsError` matches `PyPI has no such release \(HTTP 404\)` and the message holds no `cannot reach`.
  - `test_fetch_json_names_another_http_status`: the same with 503. The message ends with `HTTP 503`.
  - `test_fetch_json_wraps_a_network_failure`: raise `urllib.error.URLError('timed out')`. The message starts with `cannot reach https://` and holds `timed out`.
  - `test_fetch_json_wraps_bad_json`: `urlopen` returns an object whose context manager yields `io.BytesIO(b'not json')`. The message starts with `cannot reach`.
  - `test_first_upload_of_an_empty_list_names_the_release`: `first_upload([], 'alpha==1.2.0')` raises with `alpha==1.2.0: PyPI lists no files`.
  - `test_first_upload_skips_a_file_without_an_upload_time`: the list `[{}, {'upload_time_iso_8601': '2026-10-01T10:00:00.000000Z'}]` returns 2026-10-01 10:00 UTC. `[{}]` raises with `PyPI lists no upload time`.

- [x] **Step 2: Run them.** `uv run python build/run_suites.py build -- test_versions.py -q -k "fetch_json or first_upload"`. Expected: the 404, 503 and no-upload-time tests FAIL. The network, bad-JSON and empty-list tests pass at once, because they pin behavior that already exists. Prove each of those three bites: delete the `except` clause of `fetch_json` (or the `if not times` guard) by hand, see the test fail, and restore the line.

- [x] **Step 3: Implement.** In `fetch_json`, catch `urllib.error.HTTPError` before the broad `(OSError, ValueError)` clause. It is a subclass of `OSError`, so the order decides the message. Name the code `HTTP_NOT_FOUND = 404`. In `first_upload`, read the times only from entries that have the key.

- [x] **Step 4: Run the build suite.** `uv run python build/run_suites.py build -- test_versions.py -q`. Expected: all pass, +6.

- [x] **Step 5: Commit.** `fix(build): name a missing PyPI release and skip files without an upload time`

### Task 2: `run` and `verify` — the upload check covers every package, the install failures exit 2, and `--no-freeze` means no cutoff

Item 1(a), item 1(b) (F1), item 1(d) parts 1 and 4 (F3, F2), and the item 2 gaps "`run_process` when uv cannot start", "`--no-freeze` and the interpreter option through `main`" and "an unknown gate".

**Files:**
- Modify: `build/versions.py` (`Versions`, `cmd_run`, `cmd_verify`, `run_steps`, `verify_steps`, `Step`, `add_pin_options`, `drift`, the module docstring)
- Test: `build/test_versions.py` (the `STUB` script and the `stub_uv` fixture too)

**Interfaces:**
- Consumes: nothing from Task 1 beyond its messages.
- Produces:
  - `Versions.upload_specs(self, pins: Mapping[str, str] | None = None) -> list[str]` returns the sorted, deduplicated `pkg==version` strings of every gate stack (overrides applied) plus every `[packages]` entry, with `pins` applied. `cmd_verify` passes it to `late_pins`.
  - `Step` gains `warmup: tuple[str, ...] | None = None`. A gate step's warm-up is its own argv with the command replaced by `python -c pass`. The `suites` step has none.
  - `run_steps(steps, root, env, runner) -> tuple[list[str], list[str]]` returns `(failed, uninstallable)`. A step whose warm-up returns non-zero goes in `uninstallable`, and its command does not run. It prints `== <label>: cannot install its stack` to stderr.
  - `NO_CONFIG_ENV = {'UV_NO_CONFIG': '1'}`, which `drift`, `cmd_run --no-freeze` and `cmd_verify --no-freeze` merge into `os.environ`.
  - `drift` and `cmd_verify` exit 2 when `uninstallable` is not empty, and that beats a failed gate. `drift`'s report renders such a step as `| <label> | cannot install |`. `cmd_verify` prints `verify could not install: <labels>`.

- [x] **Step 1: Extend the stub.** The `STUB` script appends `os.environ.get('UV_NO_CONFIG', '')` and its stdin (read only for `compile`) to a second log, `uv.env`, one JSON line per call: `{"no_config": ..., "stdin": ...}`. `Stub.env()` returns those lines. Add a config key `warmup_rc`, default 0 and independent of `run_rc`: when the argv ends with `['python', '-c', 'pass']`, the stub exits with it. With the default, `test_drift_exits_1_when_a_gate_fails`, `test_verify_runs_every_step_and_exits_1_when_one_fails` and `test_drift_main_prints_the_report_and_returns_its_status` keep their exit 1. Keep `calls()` unchanged, so the existing tests stay as they are.

- [x] **Step 2: Write the failing tests:**
  - `test_verify_refuses_a_late_pin_of_a_package_in_no_gate`: use `GOOD` plus `epsilon = '3.0'` in `[packages]` and in no gate. A `fake_pypi` returns an upload on 2026-10-25 for `/epsilon/` and on 2026-10-01 for the rest. `main(['verify', '--pin', 'epsilon==3.1'])` returns 2. stderr holds `epsilon 3.1: uploaded 2026-10-25, after the freeze date 2026-10-19`, and `stub_uv.calls() == []`.
  - `test_upload_specs_cover_every_package_and_each_override`: with `WITH_OVERRIDE`, `upload_specs()` holds `alpha==1.1.0`, `alpha==1.2.0`, `beta-two==2.0.0` and `gamma==0.5`, each once.
  - `test_run_refuses_a_pin_outside_its_gate`: `main(['run', 'snippets', '--pin', 'gamma==0.6', '--', 'python', 'x.py'])` returns 2. stderr names `gamma` and `snippets`, and no uv call is made.
  - `test_run_names_an_unknown_gate`: `main(['run', 'nope', '--', 'python', 'x.py'])` returns 2, and stderr holds `unknown gate 'nope'`.
  - `test_run_process_reports_a_missing_uv`: with `PATH` set to an empty directory, `run_process(['uv', 'run'], tmp_path)` returns 2, and stderr starts with `cannot start uv`.
  - `test_run_with_no_freeze_and_a_python_through_main`: `main(['run', 'snippets', '--python', '3.14', '--no-freeze', '--', 'python', 'x.py'])` with `fetch_json` patched to raise. It returns 0. The one call starts `['run', '--python', '3.14', '--with']` and has no `--exclude-newer`.
  - `test_no_freeze_sets_uv_no_config_for_every_uv_call`: `verify --no-freeze` and `run … --no-freeze`. Every `stub_uv.env()` line has `no_config == '1'`. A plain `run` has `''`.
  - `test_verify_exits_2_when_a_stack_cannot_install`: `warmup_rc=1`. `main(['verify'])` returns 2, stderr holds `verify could not install: tier 2 (--api), tier 3 (--run), jax cpu examples`, and the `suites` step still ran.
  - `test_drift_reports_a_stack_it_cannot_install_and_exits_2`: in `drift_world`, set `warmup_rc=1`. Status is 2, and the report holds `| jax cpu examples | cannot install |`.
  - Update `test_verify_runs_every_step_and_exits_1_when_one_fails`, `test_verify_with_no_freeze_and_a_python_skips_the_upload_check_and_the_cutoff`, `test_drift_runs_the_steps_with_the_resolved_pins_and_no_freeze`, `test_drift_gives_each_step_its_interpreter_and_the_no_config_environment` and `test_verify_runs_the_cpu_examples_of_all_three_jax_skills`. The uv call list now holds a warm-up before each gate step: filter the warm-ups out by their `['python', '-c', 'pass']` tail, and keep each assertion on the real steps unchanged.

- [x] **Step 3: Run them.** `uv run python build/run_suites.py build -- test_versions.py -q`. Expected: the new tests FAIL, except `test_run_names_an_unknown_gate`, `test_run_process_reports_a_missing_uv` and `test_run_with_no_freeze_and_a_python_through_main`, which pin existing behavior. Prove each of those three bites with a hand mutation (drop the `gate not in self.gates` check, the `except OSError` in `run_process`, and the `if freeze:` guard in `uv_run_argv`), then restore.

- [x] **Step 4: Implement** the Interfaces above. In `cmd_run`, refuse a pin outside the gate after `parse_pins`, before `late_pins`. Update the `--no-freeze` help to `leave out the freeze cutoff (no --exclude-newer, and UV_NO_CONFIG=1)`. In the module docstring's exit-status paragraph, add: exit 2 when a gate's stack cannot install. The `suites` step installs inside `run_suites.py`, so its install failure counts as a failed gate.

- [x] **Step 5: Run the build suite.** `uv run python build/run_suites.py build -- test_versions.py -q`. Expected: all pass, +9.

- [x] **Step 6: Commit.** `fix(build): check every pinned upload, exit 2 on an install failure, honor --no-freeze`

### Task 3: `drift` report — one PyPI fetch per package, an honest `[cited]` flag, and no abort on an odd version

Item 1(c) (F4), and the item 2 gaps "`drift` skips the second pass", "the bad-JSON message of `newest_stable_python`" and "the stdin that `resolve` sends to uv".

**Files:**
- Modify: `build/versions.py` (`drift_rows`, `drift`, a new `release_part`)
- Test: `build/test_versions.py`

**Interfaces:**
- Consumes: `Stub.env()` from Task 2 (its `stdin` field).
- Produces:
  - `release_part(text: str) -> str | None` returns the leading `\d+(?:\.\d+)*` of `text`, or `None` when there is none.
  - `drift_rows(v, resolved, fetch)` keeps its signature. `drift` wraps `fetch` once per run in a dict cache, so each `https://pypi.org/pypi/<name>/json` is fetched once across both passes.
  - `[cited]` flags: `a newer release exists` only when `compare(newest, cited) > 0` and `newest` does not start with `cited` at the cited precision (use `versions_check.starts_with`'s rule; copy the three lines, since `versions_check` imports `versions`). `cited above the newest release` when `compare(newest, cited) < 0`. A row whose versions have no release part gets `cannot compare <value>`.

- [x] **Step 1: Write the failing tests, and rewrite the two that pin the old behavior:**
  - Rewrite `test_drift_exits_0_when_every_gate_passes_on_both_pythons`. Its `delta` row (cited 6.2, newest 1.5.0) asserts `a newer release exists`, which is the bug. Now assert `| delta | 6.2 | - | 1.5.0 | 2026-10-01 | cited above the newest release |`.
  - `test_a_cited_row_below_the_newest_release_is_flagged`: `fake_pypi(newest='6.3.0')` gives the `delta` row `a newer release exists`. `newest='6.2.4'` gives no flag.
  - Replace `test_drift_exits_2_when_a_version_cannot_be_compared` with `test_drift_flags_a_version_it_cannot_compare_and_still_runs_the_gates`, parametrized over `alpha` and `delta`. With `newest='1.6.0.post1'`, the status is 0, the row compares on `1.6.0`, and 8 uv `run` calls ran. With `newest='latest'`, the row has `cannot compare latest`, the status is 0, and 8 runs ran.
  - `test_drift_fetches_each_package_once`: a counting fetch. After `drift` over two passes, each of the 4 URLs was fetched exactly once.
  - `test_drift_runs_one_pass_when_the_newest_python_is_the_dev_python`: `pythons=[python_item('3.13.9')]`. The report has one `## Python` heading, and 4 `run` calls (warm-ups filtered) ran.
  - `test_newest_stable_python_names_an_unreadable_listing`: add a stub config key `list_out` that the stub prints in place of the JSON. With `list_out='not json'`, `VersionsError` matches `python step: cannot read the Python release list`.
  - Extend `test_resolve_passes_the_requirements_on_stdin_and_parses_the_pins`: `stub_uv.env()[0]['stdin'] == 'alpha\nbeta-two\n'`.

- [x] **Step 2: Run them.** `uv run python build/run_suites.py build -- test_versions.py -q`. Expected: the rewritten tests and the fetch-once test FAIL. The one-pass, bad-JSON and stdin tests pin existing behavior. Prove each bites by hand: always append the newest Python, drop the `except ValueError` in `newest_stable_python`, and send `''` as `input`. Then restore.

- [x] **Step 3: Implement** the Interfaces above. Remove the `except ValueError → VersionsError` abort in `drift_rows`.

- [x] **Step 4: Run the build suite.** `uv run python build/run_suites.py build -- test_versions.py -q`. Expected: all pass, +4 (the replaced test and the two rewritten tests count 0).

- [x] **Step 5: Commit.** `fix(build): fetch PyPI once per drift run and flag versions without aborting`

### Task 4: the weekly workflow — a clean, timeout-proof summary, and stricter workflow tests

Item 1(e) (F5), and the item 2 `build/test_commit_lints.py` gaps: a hook-level refusal test for the versions check, no job-level `permissions` override, a weekly cron, and `pipefail` set before the pipe.

**Files:**
- Modify: `build/versions.py` (`drift`, `add_drift`, `cmd_drift`)
- Modify: `.github/workflows/versions-drift.yml`
- Test: `build/test_versions.py`, `build/test_commit_lints.py`

**Interfaces:**
- Produces: `drift(root, …, report_path: Path | None = None)` writes the report text so far to `report_path` after the header, after each pass, and at the end, including the `drift could not finish` text. `versions.py drift --report PATH`.

- [x] **Step 1: Write the failing tests:**
  - `build/test_versions.py::test_drift_writes_each_finished_pass_to_the_report_file`: the resolver succeeds on 3.13 and raises `VersionsError('resolve step: boom')` on 3.14. The file holds `## Python 3.13` and `drift could not finish: resolve step: boom`. A runner that raises `KeyboardInterrupt` on the first step of the 3.14 pass leaves a file that holds the whole 3.13 pass.
  - `build/test_versions.py::test_drift_main_writes_the_report_option`: `main(['drift', '--report', str(path)])` writes the same text that it prints.
  - `build/test_commit_lints.py::test_versions_drift_summarizes_the_report_file_after_any_outcome`: the drift step's `run` passes `--report "$RUNNER_TEMP/drift.md"` and does not write `GITHUB_STEP_SUMMARY`. The step has a `timeout-minutes` below the job's. A later step has `if: always()` and appends `$RUNNER_TEMP/drift.md` to `GITHUB_STEP_SUMMARY`.
  - Replace `test_drift_workflow_reports_to_the_summary_and_changes_nothing` with the check that the file runs no `git commit`, `git push`, `gh issue` or `gh pr` and asks for no `issues:` or `pull-requests:`. Its summary half moves to the test above.
  - `test_scheduled_workflows_set_no_job_permissions` (parametrized over `DRIFT_WORKFLOW`, `GUIDE_WORKFLOW` and the skill-scan workflow): no job has a `permissions` key.
  - `test_scheduled_workflows_run_weekly`: reuse the skill-scan weekly cron regex for the two drift workflows. Better still, move the regex into a module constant and use it in all three.
  - `test_a_piped_run_sets_pipefail_before_its_first_pipe`: over every `run` step of the four workflows, a step whose text holds ` | ` has `set -o pipefail` on a line before the first such line. Assert that at least one piped step exists, so the test cannot pass empty.
  - `test_stale_version_citation_is_refused`: in the clone, append `Verified on Polars 0.1.\n` to `skills/recommend-visualization/SKILL.md` and commit with `-am`. The commit is refused, HEAD does not move, `versions_check` is in `failed_names(result)`, and stderr holds `'Polars 0.1'`.

- [x] **Step 2: Run them.** `uv run python build/run_suites.py build -- test_versions.py test_commit_lints.py -q`. Expected: the report-file and summary tests FAIL. The permissions, cron, pipefail and hook tests pin existing behavior. Prove each bites by editing a scratch copy of the YAML or the hook input (add a job `permissions`, make the cron daily, move `set -o pipefail` below the pipe, or drop `versions_check` from `run_commit_lints.sh` in the clone), then restore.
  > Deviation: Task 4 added one input-shape test (the report file holds the header when the first pass dies), so its delta is +8, not +7. The hand mutations became patch mutants run by `mutant-run`.

- [x] **Step 3: Implement.** Add `--report` to `drift`. In `versions-drift.yml`, the drift step runs `uv run python build/versions.py drift --report "$RUNNER_TEMP/drift.md"` with `timeout-minutes: 80`. It no longer uses `tee`, so it needs no `pipefail`. A new step `Summarize` with `if: always()` appends the file inside a guard: `if [ -f "$RUNNER_TEMP/drift.md" ]; then cat "$RUNNER_TEMP/drift.md" >> "$GITHUB_STEP_SUMMARY"; fi`. Keep the `TMPDIR` env on the drift step. Update the workflow's header comment to say that the summary holds the report, and the job log holds every step's output.

- [x] **Step 4: Run the build suite.** `uv run python build/run_suites.py build -- test_versions.py test_commit_lints.py -q`. Expected: all pass, +7 test functions (a parametrized test counts once, and the replaced test counts 0).

- [x] **Step 5: Commit.** `fix(ci): keep only the drift report in the summary, and keep it on a timeout`

### Task 5: `build/test_versions_check.py` gaps, each proved by a mutation

The item 2 gaps in `build/test_versions_check.py`. No code change is expected. `judge()` and `citation_regex` already handle every case, so each test passes on its first run. A test that passes on its first run proves nothing by itself, so a mutation proves each one bites. If a test fails on its first run, that is a real defect: fix `build/versions_check.py` in this task, and note it in the commit message.

**Files:**
- Test: `build/test_versions_check.py`
- Modify (only on a real defect): `build/versions_check.py`

**Interfaces:**
- Consumes: `cite(tmp_path, text, historical=None)`, `V`, `TOML` in `build/test_versions_check.py`.

- [x] **Step 1: Add the cases.** The file pins `numpyro = '0.22.0'` and `polars = '2.0.0'`.
  - Add to the `test_a_range_that_misses_the_files_version_fails` list: `numpyro~=0.22.1` (the lower bound of `~=` at three parts), `numpyro~=0.23` (the lower bound at two parts), `polars~=1.0` (the two-part major wildcard misses a 2.x pin), and `orbax-checkpoint!=0.12` (`!=` at coarser precision, against `0.12.8`; a pin with a non-zero last part, so zero padding cannot hide the case).
  - Add to the `test_a_range_that_holds_the_files_version_passes` list: `polars!=2.1` (`!=` at coarser precision, against a three-part pin), `Polars 1.0 or newer` and `Polars 1.0 or above`.
  - `test_a_v_prefixed_citation_is_read`: `Polars v2.0` passes, and `Polars v1.42` gives one finding that holds `'Polars v1.42'`.
  - `test_or_newer_and_or_above_below_the_file_fail`: `Polars 2.1 or newer` and `Polars 2.1 or above` each give one `outside this range` finding.
  - `test_python_citations_follow_the_files_dev_python`: `V314 = versions.parse(TOML.replace("dev = '3.13'", "dev = '3.14'"))`. `cite()` passes the module-level `V`, so call `vc.check_citations(root, V314, {})` directly. Then `Python 3.14` passes, `Python 3.13` gives one finding, and `Python 3.13+` passes.

- [x] **Step 2: Run them.** `uv run python build/run_suites.py build -- test_versions_check.py -q`. Expected: all pass, +3 test functions and +7 parametrized cases.

- [x] **Step 3: Prove each one bites.** Write each mutation below as a `task-5-mutant-<K>.patch` and run the subagent-driven-development `mutant-run` helper on them (`skills/subagent-driven-development/scripts/mutant-run`; usage in its header and in `skills/subagent-driven-development/references/mutants.md`). Under executing-plans, apply each mutation by hand, run the test file, and restore it. A mutation that leaves every new test green is a vacuous test: rewrite that test.
  > Deviation: Task 5 added a seventh mutant (`!=` read as `compare(current, ver) > 0`), because the plan's third mutant leaves `polars!=2.1` green.
  - In `judge`, drop the `compare(current, ver) >= 0 and` half of the `~=` branch. This kills the two lower-bound cases.
  - In `judge`, drop the `and (not prefix or starts_with(current, prefix))` guard of the `~=` branch. This kills `polars~=1.0`.
  - In `judge`, make `!=` use `compare(current, ver) != 0`. This kills `orbax-checkpoint!=0.12`.
  - In `citation_regex`, drop `v?` from `\s+v?`. This kills the `v` test.
  - In `citation_regex`, drop `|newer|above`. This kills the `or newer` and `or above` cases.
  - In `current_versions`, set `current['python'] = '3.13'`. This kills the dev-Python test.

- [x] **Step 4: Commit.** `test(build): cover the versions_check cases the plan 66 reviews listed`

### Task 6: re-check the recommend-visualization library claims on the pinned stack

Item 3. Run this task in the main session or with a subagent that may install packages through `uv`. It needs the network to install the stack, and no browser.

**Files:**
- Modify: `skills/recommend-visualization/SKILL.md:117`, `skills/recommend-visualization/README.md:30`, `skills/recommend-visualization/references/altair.md:5`, `skills/recommend-visualization/references/matplotlib.md:4-5`, `skills/recommend-visualization/references/plotly.md:4`, and any claim line the run proves wrong
- Modify: `build/versions_check.py` (remove the `'Polars 1.42'` key from `HISTORICAL`)
- Scratch, never committed: a harness script under `"${TMPDIR:-/tmp}/plan124-viz/"`

**The stack:** run from the repo root, so the root `uv.toml` freeze applies:
`uv run --with polars==2.1.0 --with matplotlib==3.11.2 --with 'altair~=6.2.0' --with 'plotly~=6.8.0' --with vl-convert-python --with kaleido python "$TMPDIR/plan124-viz/check.py"`, with `MPLBACKEND=Agg`. Record the resolved versions of polars, altair, matplotlib, plotly, narwhals, vl-convert-python and kaleido (`importlib.metadata.version`).

**The claims.** The harness builds a small synthetic `panel` (region, industry, month as a date, employment), `wages`, `big` (6,000 rows of hours and pay) and `ranked` in Polars. It runs each check and prints PASS or FAIL with the error:

| # | File | Claim | Check | Expected |
|---|---|---|---|---|
| A1 | altair.md | `alt.Chart` takes a Polars frame directly, with no `.to_pandas()` | every Altair code block except the marimo subsection, with `.to_dict()` on each chart | no error |
| A2 | altair.md | `MaxRowsError` at 5000 rows, still true in Altair 6 | `alt.Chart(big).mark_point().to_dict()` | raises `altair.MaxRowsError` |
| A3 | altair.md | `enable('default', max_rows=None)` lifts the cap | the same chart after the call | no error |
| A4 | altair.md | Polars' `.plot` is Altair-backed: `line`, `bar`, `point`, `scatter` | `df.plot.<m>(x=…, y=…)` for each, and `isinstance(…, alt.TopLevelMixin)` | 4 PASS |
| A5 | altair.md | `chart.save('fig.html')` has no dependency, and `.svg` needs `vl-convert-python` | save both into the scratch dir | both files written |
| M1 | matplotlib.md | every code block, with `.to_numpy()` and `.to_list()` at the boundary | run them, `savefig` to PNG and PDF, `plt.close` | no error |
| M2 | matplotlib.md | `agg[…]['month'].to_numpy()` is datetime64, and matplotlib plots it | assert `dtype.kind == 'M'` | PASS |
| M3 | matplotlib.md | the `pivot('industry', index='month', values='employment')` call | as written in the stacked-area block | no error |
| P1 | plotly.md | `px` takes a Polars frame directly (via narwhals) | every `px` code block, and `fig.to_json()` | no error |
| P2 | plotly.md | `go` traces take `.to_list()` arrays: `Scattergl` and `Sankey` | the two blocks | no error |
| P3 | plotly.md | `write_html` has no dependency, and `write_image` needs Kaleido | write both into the scratch dir | both files written |

- [x] **Step 1: Write and run the harness.** Run A2 first, or call `alt.data_transformers.enable('default')` right before it: the A1 box-plot block sets `max_rows=None` globally, which would make A2 pass its chart and look like a false claim. Expected: every row PASS.

- [x] **Step 2: Settle each FAIL.**
  - A FAIL that means the text is wrong on Polars 2.1 (A4 and M3 are the likeliest): rewrite the claim to what the run showed, in the house voice, and re-run that row until it passes.
  - P3 or A5 FAIL only because a headless browser is missing (Kaleido 1.x needs Chrome): this is not a wrong claim, but a missing fact. Add one clause to the Saving text, `Kaleido 1.x also needs Chrome (`plotly_get_chrome`)`, only if the error message itself names Chrome. Otherwise stop and ask the owner.
  - A FAIL that a rewording cannot settle (a whole template is wrong): stop, and report the row and the error to the owner before you edit.

- [x] **Step 3: Rewrite the five citations to the versions that the run used.** Use `Polars 2.1` in place of `Polars 1.42`. Keep `Altair 6.2`, `matplotlib 3.11` and `plotly 6.8` as they are, because they equal `[cited]` and `[packages]`. Write `narwhals <major>.x` with the resolved narwhals major. In `README.md`, keep the sentence and change only the version list.

- [x] **Step 4: Remove `'Polars 1.42'` from `HISTORICAL`** in `build/versions_check.py`. Keep the other two entries.

- [x] **Step 5: Run the checks.** `uv run python build/versions.py check`. Expected: `versions ok`. Then `uv run python build/run_suites.py build -- test_versions_check.py -q`. Expected: all pass, +0. Then `bash build/run_commit_lints.sh`. Expected: `commit lints passed`.

- [x] **Step 6: Commit the citations and the `HISTORICAL` removal together.** Either one alone fails the lint. Message: `docs(recommend-visualization): re-verify the library claims on Polars 2.1`. The commit body lists the resolved versions and each row's result.

---

## Completion

Run the Plan Completion Protocol of the writing-plans skill. It ticks the three items in `specs/deferred_items.md` with `→ done <date> (plan 124): …`. For item 1, it gives each of points (a) to (e) a fixed or ruled-out note.
