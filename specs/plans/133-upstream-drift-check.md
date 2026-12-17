# Upstream Drift Check Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Report, weekly and on demand, every adapted upstream that has commits on its watched paths since its recorded baseline, and lint offline that each baseline agrees with its human record.

**Architecture:** A TOML registry (`build/upstreams.toml`) indexes the pins. An offline lint in `build/check_provenance.py` ties each entry to exactly one marker in `NOTICE` or a findings document. A stdlib reporter (`build/upstream_drift.py`) keeps one blobless bare clone per entry in a cache folder and classifies each entry with local `git` queries. A weekly advisory workflow runs the reporter and fails on anything not `CURRENT`.

**Tech Stack:** Python 3.13 standard library (`tomllib`, `subprocess`, `argparse`, `dataclasses`), `git`, pytest, GitHub Actions.

**Spec:** `specs/upstream-drift-check.md`

**Approved by the owner, 2026-12-17**, as written: the Outline, the open items at their defaults, and both copy patches.

## Outline

1. Add the registry of nine watched upstreams, a baseline line for each in the attribution file, and a lint that fails when an entry and its line disagree  (Tasks 1-2)
   Check: the provenance lint passes on the repo, and editing one baseline line in the attribution file makes it fail and name that entry.
   Needs you: approve the patch that adds the baseline lines and the intro paragraph to the attribution file.
2. Add the drift reporter, which clones each upstream once into a cache and prints one status line for each entry  (Tasks 3-4)
   Check: an on-demand run lists all nine entries with a status. Superpowers shows as behind, and the run exits 1 while any entry is behind.
   Needs you: none
3. Add the weekly advisory workflow, guarded by the same tests as the other two scheduled workflows  (Task 5)
   Check: the workflow tests pass. After the merge, a manual run on GitHub shows the report in the job summary and goes red while entries are behind.
   Needs you: none
4. Document the reporter in both maintainer guides without passing the 200-line cap  (Task 6)
   Check: both guides gain the reporter and stay at 199 lines, and every commit lint passes.
   Needs you: approve the guide-wording patch.

**Scope:** in: the six spec units, the registration of the new workflow in the scheduled-workflow tests, and the build suite note · out: reviewing or adopting any upstream change, moving any baseline forward, watching credit-only sources, following upstream renames, and an issue or PR from the workflow.

## Open for plan review

1. **Cache folder.** The default is `agent-skills/upstreams/` under the cache root, beside the cc-guide cache. One bare clone per entry is named after the entry, so the two danyuchn entries clone the same repository twice (each under 0.4 MB). The alternative is one clone per URL. Applies in Task 3.
2. **Changed files are path-scoped.** The changed-file list shows only files inside the watched paths, which is what git's log gives with a path filter. The alternative is every file the counted commits touch, which brings back monorepo noise. Applies in Task 3.
3. **Each run resets the clone's URL from the registry**, so an edited URL takes effect without clearing the cache. Applies in Task 3.
4. **Unknown entry name.** An unknown `--only` name prints one error line and exits 2, with no clone. Applies in Task 4.
5. **Mancuso Lab marker placement.** The one Mancuso Lab baseline line sits in the clean-code paragraph of the attribution file, with a sentence saying it covers all four upstream skills that file names. The alternative is a paragraph of its own. Applies in Task 2 (copy patch).
6. **New workflow in the shared tests.** The new workflow joins the scheduled-workflow tests for pins, permissions, weekly cron and "changes nothing". The spec does not name this. Without it those guards skip the file. Applies in Task 5.
7. **Cron and timeouts.** Weekly at 06:53 UTC on Monday (the other three run at 06:17, 06:41 and 07:29). The job times out after 15 minutes and the report step after 10. Applies in Task 5.

## Global Constraints

- Advisory only: no commit lint and no required check needs the network. The reporter runs only on demand and in the weekly workflow.
- Standard library and `git` only for the reporter and the lint; no OS-specific tooling. Cache root: `$XDG_CACHE_HOME`, falling back to `~/.cache`.
- Count only commits that touch the watched paths. An entry with no `paths` counts the whole repository.
- `since` is a full 40-character lowercase SHA. Each marker's SHA is a prefix of `since` at least 7 characters long.
- Marker forms, verbatim: in `NOTICE`, a line `Drift baseline (<name>): <sha>.`; in a findings document, the row `| Next review starts from | `<sha>` |`.
- Exit code: 0 only when every entry is `CURRENT` with no gone path; 1 when any entry is `BEHIND`, `BASELINE MISSING`, `REWRITTEN`, `PATH GONE` or `ERROR`.
- `CLAUDE.md` and `build/CLAUDE.md` stay under 200 lines (`claude-md-size`, limit 200).
- Python style: single quotes, dev Python 3.13 (`build/versions.toml`), tests in the existing `build` suite, bare imports.
- No test uses the network. A local `file://` upstream may ignore `--filter` ("filtering not recognized by server, ignoring"), and the tests must pass either way.
- Plan 132 (`codex/132-codex-integration`) owns `install.py`, `build/sync_runtime_assets.py`, `build/test_runtime_support.py`, `agents/`, `runtimes/` and `templates/codex/`. No task here touches them.

## Execution prerequisites

- Start from a `main` that already contains plan 132's merge, or rebase onto it before Task 1.
- At that point, re-count `CLAUDE.md` and `build/CLAUDE.md` with `wc -l`. The docs patch was cut when both read 199. If either count differs, or `git apply --check specs/plans/133-copy-docs.patch` fails, stop before Task 6. Re-cut the patch so both files stay under 200, and get the owner's approval of the re-cut patch.
- Run `git apply --check specs/plans/133-copy-notice.patch` before Task 2. On failure, re-cut it and get the owner's approval.

## Review Focus

1. Two entries share one upstream (danyuchn's skill and its linter). Each must report on its own paths, and one entry's error must not hide the other. Test: `test_two_entries_on_one_upstream_report_apart` (Task 3).
2. An upstream whose branch is `master`. The reporter must fetch and compare that branch, not `main`. Test: `test_master_branch_upstream` (Task 3).
3. An edited URL for an entry that already has a cached clone. The next run must fetch from the new URL. Test: `test_fetch_follows_a_changed_url` (Task 3).
4. An `ERROR` entry must still appear in the Markdown report that the job summary shows. Test: `test_report_file_lists_an_error_entry` (Task 4).
5. A watched path of `.`, as in the danyuchn skill entry, must never report `PATH GONE`. Test: `test_dot_path_is_never_gone` (Task 3).

## Decisions

None.

---

### Task 1: Registry lint function

**Files:**
- Modify: `build/check_provenance.py`
- Test: `build/test_check_provenance.py`

**Interfaces:**
- Produces: `upstream_registry_violations(repo: Path) -> list[str]` in `build/check_provenance.py`. It reads `repo/'build'/'upstreams.toml'`, each entry's `repo/<record>`, `repo/'NOTICE'` and `repo/'skills'`. Constants: `REGISTRY = 'build/upstreams.toml'`, `REQUIRED_FIELDS = ('name', 'url', 'branch', 'since', 'record', 'skills')`, `NOTICE_MARKER = re.compile(r'^\s*Drift baseline \(([^)]*)\): ([0-9a-f]+)\.\s*$', re.M)`, `FINDINGS_MARKER = re.compile(r'^\| Next review starts from \| `([0-9a-f]+)` \|\s*$', re.M)`. A record whose path is `NOTICE` uses `NOTICE_MARKER` and keeps only the markers whose name is the entry's name. Any other record uses `FINDINGS_MARKER`. Not yet called from `main()`.

- [ ] **Step 1: Write the failing tests** in `build/test_check_provenance.py`. Add a helper `_registry_tree(tmp_path, toml: str, notice: str, findings: str | None = None, skills=('adapted',))` that writes `build/upstreams.toml`, `NOTICE`, an optional `specs/findings/f.md`, and `skills/<s>/SKILL.md` for each skill, and returns `tmp_path`. Base fixture: one entry, `name = 'up'`, `since = 'a' * 40`, `record = 'NOTICE'`, `skills = ['adapted']`, with `NOTICE` holding `Drift baseline (up): aaaaaaa.`. Tests and the exact lists they assert:

```python
def test_registry_clean(tmp_path):                 # base fixture -> []
def test_registry_clean_with_a_findings_record(tmp_path):
    # record = 'specs/findings/f.md', file holds '| Next review starts from | `aaaaaaa` |' -> []
def test_registry_missing_file(tmp_path):
    # -> ['build/upstreams.toml: missing']
def test_registry_does_not_parse(tmp_path):
    # toml 'x = [' -> one item starting 'build/upstreams.toml: does not parse:'
def test_registry_missing_field(tmp_path):
    # drop 'branch' -> ['build/upstreams.toml: up: missing field branch']
def test_registry_since_not_full_lowercase_sha(tmp_path):
    # since 'A' * 40, then 'a' * 39 -> each ['build/upstreams.toml: up: since is not 40 lowercase hex characters']
def test_registry_duplicate_name(tmp_path):
    # two entries named 'up' -> contains 'build/upstreams.toml: name up is repeated'
def test_registry_record_missing(tmp_path):
    # record 'specs/gone.md' -> ['build/upstreams.toml: up: record specs/gone.md does not exist']
def test_registry_no_marker(tmp_path):
    # NOTICE without the line -> ['NOTICE: 0 Drift baseline markers for up; want exactly 1']
def test_registry_two_markers(tmp_path):
    # the line twice -> ['NOTICE: 2 Drift baseline markers for up; want exactly 1']
def test_registry_marker_sha_not_a_prefix(tmp_path):
    # 'Drift baseline (up): bbbbbbb.' -> ['NOTICE: up marker bbbbbbb is not a prefix of since aaaaaaa']
def test_registry_marker_sha_too_short(tmp_path):
    # 'Drift baseline (up): aaaaaa.' -> ['NOTICE: up marker aaaaaa is shorter than 7 characters']
def test_registry_old_sha_mentioned_in_prose_is_not_a_marker(tmp_path):
    # NOTICE holds the marker plus prose 'reviewed at bbbbbbb earlier' -> []
def test_registry_orphan_notice_marker(tmp_path):
    # NOTICE also holds 'Drift baseline (ghost): aaaaaaa.' -> ['NOTICE: Drift baseline marker names ghost, which build/upstreams.toml does not list']
def test_registry_skill_not_a_directory(tmp_path):
    # skills = ['adapted', 'nope'] -> ['build/upstreams.toml: up: skills names nope, which is not a skill directory']
def test_registry_findings_record_without_row(tmp_path):
    # findings record lacking the row -> ['specs/findings/f.md: 0 Next review starts from rows for up; want exactly 1']
```

- [ ] **Step 2: Run them to verify they fail**

Run: `cd build && uv run --with pytest python -m pytest -q test_check_provenance.py -k registry`
Expected: FAIL at import with "cannot import name 'upstream_registry_violations'".

- [ ] **Step 3: Implement `upstream_registry_violations(repo: Path) -> list[str]`** with `tomllib`. A missing or unparsable file returns its one line at once. An entry missing a field reports that field and skips its other checks.

- [ ] **Step 4: Run them to verify they pass**

Run: `cd build && uv run --with pytest python -m pytest -q test_check_provenance.py`
Expected: PASS, all tests (the real-repo tests still pass, since `main()` does not call the new function yet).

- [ ] **Step 5: Commit**

```bash
git add build/check_provenance.py build/test_check_provenance.py
git commit -m "feat(build): add the upstream registry lint"
```

### Task 2: Registry, NOTICE markers, and the lint in `main()`

**Files:**
- Create: `build/upstreams.toml`
- Modify: `NOTICE` (by `specs/plans/133-copy-notice.patch` only)
- Modify: `build/check_provenance.py` (`main()` and the module docstring)
- Test: `build/test_check_provenance.py`

**Interfaces:**
- Consumes: `upstream_registry_violations(repo: Path) -> list[str]` (Task 1).
- Produces: `build/upstreams.toml`, read by Task 3's `load_registry`.

- [ ] **Step 1: Write the failing test**

```python
def test_main_runs_the_registry_lint(monkeypatch):
    monkeypatch.setattr(check_provenance, 'upstream_registry_violations', lambda repo: ['x: y'])
    assert main() == 1
```

Run: `cd build && uv run --with pytest python -m pytest -q test_check_provenance.py -k main_runs_the_registry`
Expected: FAIL (`main()` returns 0).

- [ ] **Step 2: Apply the NOTICE patch**

Run: `git apply --check specs/plans/133-copy-notice.patch && git apply specs/plans/133-copy-notice.patch`
Expected: silence. On a `--check` failure, stop and ask for a re-cut patch.

- [ ] **Step 3: Write `build/upstreams.toml`**, with a header comment naming the spec and the rule that a review moves `since` and the marker in one commit. The nine `[[upstream]]` tables, sorted by `name`:

| name | url | branch | since | paths | record | skills |
|---|---|---|---|---|---|---|
| `asd-ste100-prithivrajmu` | `https://github.com/prithivrajmu/asd-ste100` | main | `d93237679681a74873bdee4f1a7869f728968dbd` | (none) | `NOTICE` | `write-with-asd-ste100` |
| `asd-ste100-skill` | `https://github.com/danyuchn/asd-ste100-skill` | master | `3944283c183eea13fe5bd902b572da3b4de8bf44` | `'.'`, `':(exclude)scripts/ste-lint.py'` | `NOTICE` | `write-with-asd-ste100` |
| `asd-ste100-skill-linter` | `https://github.com/danyuchn/asd-ste100-skill` | master | `b390edb3521d5bc53f9cba0d4f2abfd7311464c7` | `'scripts/ste-lint.py'` | `NOTICE` | `write-with-asd-ste100` |
| `baygent-bayesian-workflow` | `https://github.com/Learning-Bayesian-Statistics/baygent-skills` | main | `59c0449db9449b05c8a735f9ee6205649f6d2a59` | `'bayesian-workflow'` | `NOTICE` | `bayesian-workflow` |
| `baygent-causal-inference` | `https://github.com/Learning-Bayesian-Statistics/baygent-skills` | main | `18ab0de9b63b5bb03caa96146235e8f1534d45d4` | `'causal-inference'` | `NOTICE` | `recommend-causal-design` |
| `causal-planner` | `https://github.com/RobsonTigre/everyday-causal-skills` | main | `5317ebc8affd36a7132739d480ccfae22f4bb3ad` | `'skills/causal-planner'` | `NOTICE` | `recommend-causal-design` |
| `humanlayer-rpi-outline` | `https://github.com/humanlayer/humanlayer` | main | `d8197bab07017a2e2bef91bc25b2ebec6a4575b4` | `'apps/riptide-rpi-claude-plugin/skills/create-structure-outline'` | `NOTICE` | `writing-plans` |
| `mancusolab-coding-skills` | `https://github.com/mancusolab/coding-skills` | main | `1beb60009e49607df54b25ed940464100bf6df2d` | `'plugins/coding-skills/skills/jax-equinox-numerics'`, `'plugins/coding-skills/skills/jax-project-engineering'`, `'plugins/coding-skills/skills/python-module-design'`, `'plugins/coding-skills/skills/polars-data-engineering'` | `NOTICE` | `bayesian-workflow`, `clean-code`, `tech-debt` |
| `superpowers` | `https://github.com/obra/superpowers` | main | `22f0b463e7a5e579904dd6211a520321035526f7` | `'skills'` | `specs/findings/superpowers-drift-v7-0-2.md` | the 13 skills of `BUNDLED_LICENSES['LICENSE-superpowers']` |

- [ ] **Step 4: Call `upstream_registry_violations(REPO)` from `main()`** after the agent-license check, and add one docstring sentence: the registry lint ties each `build/upstreams.toml` entry to one marker in its record.

- [ ] **Step 5: Run the suite file and the lint**

Run: `cd build && uv run --with pytest python -m pytest -q test_check_provenance.py && cd .. && uv run python build/check_provenance.py`
Expected: PASS, then exit 0 with no output.

- [ ] **Step 6: Commit**

```bash
git add NOTICE build/upstreams.toml build/check_provenance.py build/test_check_provenance.py
git commit -m "feat(build): register nine upstream baselines and lint their NOTICE markers"
```

### Task 3: Drift reporter: fetch and classify

**Files:**
- Create: `build/upstream_drift.py`
- Test: `build/test_upstream_drift.py`
- Modify: `build/suites.toml` (one line in the `build` suite's `notes`)

**Interfaces:**
- Consumes: `build/upstreams.toml` (Task 2); `git_env()` and `git_reason(exc)` from `build/git_listing.py`.
- Produces, in `build/upstream_drift.py`:
  - `REGISTRY: Path` (repo root / `build/upstreams.toml`).
  - `@dataclass(frozen=True) class Upstream: name: str; url: str; branch: str; since: str; paths: tuple[str, ...]; record: str; skills: tuple[str, ...]`
  - `load_registry(path: Path) -> list[Upstream]` (`paths` defaults to `()`).
  - `cache_root(env: Mapping[str, str]) -> Path`: `Path(env['XDG_CACHE_HOME'])` if set and non-empty, else `Path.home() / '.cache'`, then `/ 'agent-skills' / 'upstreams'`.
  - `@dataclass class Result: name: str; status: str; since: str; branch: str; count: int = 0; commits: list[tuple[str, str, str]]` (short SHA, `YYYY-MM-DD` date, subject; newest first) `; files: list[str]` (sorted, deduplicated) `; gone: list[str]; error: str = ''`. The three lists default to `field(default_factory=list)`. `status` is one of `'CURRENT'`, `'BEHIND'`, `'BASELINE MISSING'`, `'REWRITTEN'`, `'ERROR'`.
  - `check(entry: Upstream, cache: Path) -> Result`.
- git calls, all with `capture_output=True`, `text=True`, `check=True`, and `CalledProcessError` caught into `ERROR` with `git_reason(exc)`. Clone, `remote set-url` and fetch use `env=git_env()`. The query calls (steps 2 to 5) use `env={**git_env(), 'GIT_NO_LAZY_FETCH': '1'}`: in a promisor clone, `cat-file -e` on a missing commit otherwise fetches it from the remote (traced on git 2.56, 2026-12-17). Git before 2.44 ignores the variable. The `file://` tests cannot show the lazy fetch, because a local server ignores the filter and the clone is no promisor.
  1. No `<cache>/<name>.git`: `git clone --bare --filter=blob:none <url> <dir>`. Otherwise `git -C <dir> remote set-url origin <url>`. Then always `git -C <dir> fetch origin +refs/heads/<branch>:refs/heads/<branch>` (a bare clone has no fetch refspec; the `+` lets a force-push through).
  2. `git cat-file -e <since>^{commit}` fails → `BASELINE MISSING`. `git merge-base --is-ancestor <since> refs/heads/<branch>` exits 1 → `REWRITTEN`.
  3. `git rev-list --count <since>..refs/heads/<branch> -- <paths…>` → 0 `CURRENT`, N > 0 `BEHIND`.
  4. `BEHIND`: `git log --no-renames --name-only --date=short --format=%x00%h%x09%ad%x09%s <since>..refs/heads/<branch> -- <paths…>`. `--no-renames` keeps git from reading blobs.
  5. For `CURRENT` and `BEHIND`, each path not starting with `:` and not `.`: an empty `git ls-tree refs/heads/<branch> -- <path>` puts it in `gone`. `ls-tree` reads trees only, so it fetches no blob.
- Status note for docs and reviewers: a fresh clone never receives a commit that a force-push dropped, and the no-lazy-fetch setting keeps a query from fetching it. So with no cache (the weekly job) a force-push shows as `BASELINE MISSING`. Only a warm cache shows `REWRITTEN`.

- [ ] **Step 1: Write the failing tests** in `build/test_upstream_drift.py`. Helpers: `git(*args, cwd)` runs git with `env=git_env()` and `-c user.name=t -c user.email=t@example.com -c commit.gpgsign=false`. `make_upstream(tmp_path, branch='main') -> Path` makes a non-bare repo with `git init -b <branch>` (so a machine's `init.defaultBranch` cannot change it) with `skill/a.md`, `other/b.md`, `scripts/lint.py`, one commit. `commit(repo, path, text) -> str` writes, commits, returns the full SHA. `entry(repo, since, paths=(), name='up', branch='main') -> Upstream` uses `repo.as_uri()`. Tests:

```python
def test_cache_root_prefers_xdg(tmp_path):
    assert cache_root({'XDG_CACHE_HOME': str(tmp_path)}) == tmp_path / 'agent-skills' / 'upstreams'
def test_cache_root_falls_back_to_home_cache():
    assert cache_root({}) == Path.home() / '.cache' / 'agent-skills' / 'upstreams'
def test_load_registry_reads_the_real_file():
    names = [u.name for u in load_registry(REGISTRY)]
    assert len(names) == 9 and names == sorted(names)
def test_current_when_nothing_new(tmp_path):            # status 'CURRENT', count 0, gone []
def test_behind_counts_only_watched_paths(tmp_path):
    # since = head; commit other/b.md, then skill/a.md; paths ('skill',)
    # -> 'BEHIND', count 1, len(commits) == 1, files == ['skill/a.md']
def test_whole_repo_when_no_paths(tmp_path):            # same commits, paths () -> count 2
def test_exclude_pathspec(tmp_path):
    # paths ('.', ':(exclude)scripts/lint.py'); commit scripts/lint.py only -> 'CURRENT'
def test_dot_path_is_never_gone(tmp_path):              # paths ('.',) -> gone == []
def test_path_gone(tmp_path):
    # git rm skill/a.md, commit; paths ('skill',) -> 'BEHIND', gone == ['skill']
def test_baseline_missing(tmp_path):                    # since 'f' * 40 -> 'BASELINE MISSING'
def test_rewritten_after_force_push_on_a_warm_cache(tmp_path):
    # base, then X on skill/; check() once (BEHIND); git reset --hard base, commit Y on skill/;
    # entry with since = X; check() again on the same cache -> 'REWRITTEN'
def test_error_on_a_bad_url(tmp_path):
    # url (tmp_path / 'nope').as_uri() -> 'ERROR', error != ''
def test_second_run_reuses_the_cache_and_sees_a_new_commit(tmp_path):
    # check() -> CURRENT; (cache / 'up.git').is_dir(); commit skill/a.md; check() -> BEHIND, count 1
def test_master_branch_upstream(tmp_path):              # make_upstream(branch='master') -> BEHIND after a commit
def test_fetch_follows_a_changed_url(tmp_path):
    # check() against repo A; clone A to B, commit skill/ in B; entry url = B -> BEHIND
def test_two_entries_on_one_upstream_report_apart(tmp_path):
    # name 'skill' paths ('skill',) and name 'lint' paths ('scripts/lint.py'); commit scripts/lint.py
    # -> skill CURRENT, lint BEHIND, and two clone folders in the cache
```

- [ ] **Step 2: Run them to verify they fail**

Run: `cd build && uv run --with pytest python -m pytest -q test_upstream_drift.py`
Expected: FAIL at import with "No module named 'upstream_drift'".

- [ ] **Step 3: Implement** `Upstream`, `load_registry`, `cache_root`, `Result` and `check` in `build/upstream_drift.py`, per the Interfaces block. Module docstring: what it reports, the cache folder, and the warm-cache note on `REWRITTEN`.

- [ ] **Step 4: Run them to verify they pass**

Run: `cd build && uv run --with pytest python -m pytest -q test_upstream_drift.py`
Expected: PASS, 16 tests in this new file.

- [ ] **Step 5: Add the suite note** to the `build` suite's `notes` in `build/suites.toml`: `'test_upstream_drift.py builds throwaway upstreams with git init and file:// URLs: it needs git and no network.'`

Run: `uv run python build/run_suites.py --check`
Expected: exit 0.

- [ ] **Step 6: Commit**

```bash
git add build/upstream_drift.py build/test_upstream_drift.py build/suites.toml
git commit -m "feat(build): classify upstream drift from cached blobless clones"
```

### Task 4: Drift reporter: report, CLI and exit code

**Files:**
- Modify: `build/upstream_drift.py`
- Test: `build/test_upstream_drift.py`

**Interfaces:**
- Consumes: `REGISTRY`, `load_registry`, `cache_root`, `check`, `Result` (Task 3).
- Produces:
  - `render_text(results: list[Result]) -> str`. One head line per entry, by status: `<name>: CURRENT since <since7>`; `<name>: BEHIND <N> since <since7>`; `<name>: BASELINE MISSING <since7> on <branch>`; `<name>: REWRITTEN <since7> is not an ancestor of <branch>`; `<name>: ERROR <error>`. Under `BEHIND`, two-space-indented lines: one `<sha> <date> <subject>` per commit, then one `changed: <file>` per file. Under any entry, one `  PATH GONE <path>` per gone path.
  - `render_markdown(results: list[Result]) -> str`. It opens with `## Upstream drift`, then one bullet per entry, `- **<name>**: <head line after the name>`, with the same detail as nested bullets.
  - `exit_code(results: list[Result]) -> int`: 0 when every status is `CURRENT` and every `gone` is empty, else 1.
  - `main(argv: list[str] | None = None) -> int`, options `--only NAME`, `--report FILE`, `--cache DIR` (default `cache_root(os.environ)`). An unknown `--only` name prints `upstream_drift: no entry named <NAME>` to stderr and returns 2. The text report goes to stdout. `--report` writes the Markdown even when an entry is `ERROR`.

- [ ] **Step 1: Write the failing tests.** Build `Result` values directly for the render tests. Use `monkeypatch.setattr(upstream_drift, 'REGISTRY', <tmp toml>)` with `file://` upstreams for the `main` tests. Every `main()` call in a test passes `--cache str(tmp_path / 'cache')`, so no test writes to the real cache.

```python
def test_render_text_current():
    assert render_text([Result('up', 'CURRENT', 'a' * 40, 'main')]) == 'up: CURRENT since aaaaaaa\n'
def test_render_text_behind_lists_commits_and_files():
    r = Result('up', 'BEHIND', 'a' * 40, 'main', 1, [('1234567', '2026-12-11', 'Release')], ['skills/x.md'], [])
    assert render_text([r]) == ('up: BEHIND 1 since aaaaaaa\n'
                                '  1234567 2026-12-11 Release\n  changed: skills/x.md\n')
def test_render_text_other_statuses():
    # BASELINE MISSING -> 'up: BASELINE MISSING aaaaaaa on main'
    # REWRITTEN -> 'up: REWRITTEN aaaaaaa is not an ancestor of main'
    # ERROR 'boom' -> 'up: ERROR boom'; gone ['skill'] -> extra line '  PATH GONE skill'
def test_render_markdown_heads_and_bullets():
    # starts '## Upstream drift\n'; holds '- **up**: BEHIND 1 since aaaaaaa'
def test_exit_code():
    # all CURRENT -> 0; any BEHIND / BASELINE MISSING / REWRITTEN / ERROR -> 1; CURRENT with gone -> 1
def test_main_exits_0_when_all_current(tmp_path, monkeypatch, capsys):
def test_main_exits_1_when_one_is_behind(tmp_path, monkeypatch, capsys):
def test_main_only_runs_one_entry(tmp_path, monkeypatch, capsys):   # two entries, --only a -> one head line
def test_main_unknown_only_exits_2(tmp_path, monkeypatch, capsys):  # stderr 'upstream_drift: no entry named zz'
def test_report_file_lists_an_error_entry(tmp_path, monkeypatch):
    # one good and one bad-URL entry; --report out.md -> returns 1; out.md holds '**bad**: ERROR' and '**good**: CURRENT'
```

- [ ] **Step 2: Run them to verify they fail**

Run: `cd build && uv run --with pytest python -m pytest -q test_upstream_drift.py`
Expected: FAIL at import with "cannot import name 'render_text'".

- [ ] **Step 3: Implement** `render_text`, `render_markdown`, `exit_code` and `main` (with an `if __name__ == '__main__': sys.exit(main())` guard).

- [ ] **Step 4: Run them to verify they pass**

Run: `cd build && uv run --with pytest python -m pytest -q test_upstream_drift.py`
Expected: PASS, +10 tests (26 in this file).

- [ ] **Step 5: Run the reporter for real (network)**

Run: `uv run python build/upstream_drift.py --cache "$(mktemp -d)"; echo "exit=$?"`
Expected: nine head lines, one per registry name, none `ERROR`, `BASELINE MISSING`, `REWRITTEN` or `PATH GONE`; `superpowers` `BEHIND`, `humanlayer-rpi-outline` and `baygent-causal-inference` `CURRENT` unless upstream moved since 2026-12-17; then `exit=1`. Do not assert other counts: upstreams move (prithivrajmu read 7 on 2026-12-17 against the spec's 6).

- [ ] **Step 6: Commit**

```bash
git add build/upstream_drift.py build/test_upstream_drift.py
git commit -m "feat(build): report upstream drift as text and Markdown with an exit code"
```

### Task 5: Weekly advisory workflow

**Files:**
- Create: `.github/workflows/upstream-drift.yml`
- Modify: `build/test_commit_lints.py` (module docstring, `SCHEDULED_WORKFLOWS`, the permissions parametrize, one new test)

**Interfaces:**
- Consumes: `build/upstream_drift.py` CLI (Task 4).
- Produces: `UPSTREAM_WORKFLOW = REPO / '.github' / 'workflows' / 'upstream-drift.yml'` in `build/test_commit_lints.py`.

- [ ] **Step 1: Write the failing tests.** Add `UPSTREAM_WORKFLOW` to `SCHEDULED_WORKFLOWS` and to the parametrize list of `test_scheduled_workflows_set_no_job_permissions`. Turn `test_drift_workflow_changes_nothing` into a parametrized test over `[DRIFT_WORKFLOW, UPSTREAM_WORKFLOW]`. Add:

```python
def test_upstream_drift_summarizes_the_report_after_any_outcome():
    # exactly one step runs 'uv run python build/upstream_drift.py --report "$RUNNER_TEMP/upstream-drift.md"';
    # a later step with if: always() runs a guarded cat of that file into "$GITHUB_STEP_SUMMARY";
    # the report step's timeout-minutes < the job's
```

In the module docstring, "two weekly drift workflows" becomes "three", and the parsed-file list gains `upstream-drift.yml`.

Run: `cd build && uv run --with pytest --with pyyaml python -m pytest -q test_commit_lints.py -k "workflow or scheduled"`
Expected: FAIL with FileNotFoundError on `upstream-drift.yml`.

- [ ] **Step 2: Write `.github/workflows/upstream-drift.yml`**, modeled on `versions-drift.yml`. Header comment: advisory; it runs `build/upstream_drift.py` weekly and on dispatch; it fails while any upstream is not `CURRENT` until a review moves `since`; it opens no issue or PR and commits nothing; it has no cache, so a force-push shows as `BASELINE MISSING`; GitHub disables it after 60 days of repo inactivity and runs it from the default branch only. `on`: `schedule` cron `'53 6 * * 1'`, `workflow_dispatch`. `permissions: contents: read`. Job `drift`, `runs-on: ubuntu-latest`, `timeout-minutes: 15`. Steps: the same `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` with `persist-credentials: false` and no `fetch-depth`; `astral-sh/setup-uv@1c37ad07a6a961277cf70c0d37d6f313000f5884 # v10.3.0`; `Report drift`, `timeout-minutes: 10`, the reporter command; `Summarize`, `if: always()`, `if [ -f "$RUNNER_TEMP/upstream-drift.md" ]; then cat "$RUNNER_TEMP/upstream-drift.md" >> "$GITHUB_STEP_SUMMARY"; fi`. No `actions/cache`.

- [ ] **Step 3: Run the tests to verify they pass**

Run: `cd build && uv run --with pytest --with pyyaml python -m pytest -q test_commit_lints.py -k "workflow or scheduled"`
Expected: PASS.

- [ ] **Step 4: Commit**

```bash
git add .github/workflows/upstream-drift.yml build/test_commit_lints.py
git commit -m "ci: add the weekly advisory upstream drift workflow"
```

### Task 6: Maintainer guides

**Files:**
- Modify: `CLAUDE.md`, `build/CLAUDE.md` (by `specs/plans/133-copy-docs.patch` only)

**Interfaces:**
- Consumes: the reporter's CLI (Task 4), the workflow (Task 5).

- [ ] **Step 1: Re-check the prerequisite counts**

Run: `wc -l CLAUDE.md build/CLAUDE.md && git apply --check specs/plans/133-copy-docs.patch`
Expected: `199` for each, then silence. Otherwise stop: re-cut the patch and get the owner's approval.

- [ ] **Step 2: Apply the patch**

Run: `git apply specs/plans/133-copy-docs.patch && wc -l CLAUDE.md build/CLAUDE.md`
Expected: `199` for each.

- [ ] **Step 3: Run every commit lint and the build suite**

Run: `bash build/run_commit_lints.sh && uv run python build/run_suites.py build`
Expected: the lint runner exits 0; the suite passes with no failures (four `test_verify_citations.py` skips in a fresh worktree are expected).

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md build/CLAUDE.md
git commit -m "docs: document the upstream drift reporter in both maintainer guides"
```
