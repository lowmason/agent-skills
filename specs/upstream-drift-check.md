# Upstream drift check

Approved by the owner · 17 December 2026 · Next: writing-plans

## Intent

This repo adapts or credits skills from six outside repositories. When an upstream changes, the skill adapted from it can fall out of date and nobody notices. Today only superpowers has a drift record, and it is a findings document that a person updates by hand. Nothing tells the owner that an upstream has moved since its last review.

This design adds an advisory check. For each watched upstream, it reports either "current" or "N commits since <baseline>", with the changed paths. It runs weekly on GitHub and on demand on any machine. It never blocks a commit.

The owner cares about attribution and provenance. The check supports that care. It does not replace a review: a person still reads the upstream change, decides what to take, and records the result in `NOTICE` or the findings document.

## Goals

1. Name every watched upstream that has commits on its watched paths since its recorded baseline, with the count, the commit subjects and the changed paths.
2. Say so clearly when a baseline cannot be trusted: the commit is gone, upstream rewrote its history, or a watched path no longer exists.
3. Keep each baseline in one machine-readable place that cannot disagree with the human record in `NOTICE` or the findings document.
4. Run with Python's standard library and `git` only, on any operating system.

## Non-goals

- Reviewing or merging upstream changes. The check only reports.
- Watching sources that `NOTICE` credits by idea or link only, with no adapted content and no pin: marimo-pair, pymc-labs/python-analytics-skills and Orchestra AI-Research-SKILLs. A later entry can add one.
- Following renames upstream. The check flags a path that is gone, and a person updates the entry.
- Tracking non-repository sources, such as blog posts, books or papers.

## Anti-goals

- A commit lint or a required check that needs the network. The network part runs only on demand and in the weekly workflow.
- Noise. If a report counts commits that do not touch the adapted files, people learn to ignore it. Example: the humanlayer monorepo has 138 commits since `d8197ba`, and none of them touches `create-structure-outline`.
- A second source of truth. The TOML file is an index of the human record and must agree with it.

## Constraints

- Portable: no OS-specific tooling. The cache folder comes from `XDG_CACHE_HOME`, falling back to `~/.cache`.
- `CLAUDE.md` and `build/CLAUDE.md` both have 199 lines, and `check_conformance.py` holds each CLAUDE.md under 200 (`claude-md-size`, limit 200). Any lines added there need an equal trim.
- Python style: single quotes, the dev Python in `build/versions.toml`, and tests in the existing directory-scoped `build` suite.
- The HumanLayer pin (`d8197ba`) is in `NOTICE` on `main` since PR #344 (`5016a68`).
- The table's short SHAs are for reading. The registry holds full SHAs, copied from `NOTICE`, the findings document or the upstream repository.

## Approaches

The owner chose these in conversation on 2026-12-17.

**Which upstreams.** Every source with a pinned commit is watched: superpowers, HumanLayer, everyday-causal-skills, both baygent-skills skills, and both STE repositories, with the copied linter as its own entry. baygent's bayesian-workflow and mancusolab/coding-skills have no commit pin today. This work pins each at the upstream commit current at adoption, not today's head, because nobody has reviewed them since (owner, 2026-12-17). Rejected: only the six already pinned, which leaves two adapted sources unwatched. Also rejected: only superpowers and HumanLayer.

**Where baselines live.** One TOML file, `build/upstreams.toml`, with an offline lint that checks each baseline against the human record. Rejected: parsing `NOTICE` directly. `NOTICE` prose has no fixed format: short and full SHAs, "after v1.5", and a findings document for superpowers.

**Scope of the count.** Only commits that touch the watched paths are counted. An entry with no `paths` counts the whole repository, which suits a repository that holds one skill. Rejected: repo-wide counts, which are noise in a monorepo.

**When it runs.** A weekly advisory GitHub workflow, modeled on `versions-drift.yml`, plus on-demand local runs of the same script. Rejected: on demand only.

**How it reads upstream history.** A blobless partial clone of each upstream in a cache folder (`git clone --bare --filter=blob:none`), then local `git` queries. Rejected: the GitHub REST API through `gh api`. A path-scoped count there needs several calls and paging for each path. It also needs `gh` to be signed in, works only on GitHub, and its tests can check only the parsing of recorded JSON. A third option, `git ls-remote` alone, cannot count or filter by path. Measured on 2026-12-17: every blobless clone is 3.1 MB or smaller (humanlayer 3.1 MB, superpowers 2.1 MB, the others under 0.4 MB), and each took under a second.

## Design

### Unit 1: the registry, `build/upstreams.toml`

There is one `[[upstream]]` table for each watched source, sorted by `name`.

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | A unique slug, used in reports and in `--only`. |
| `url` | yes | The clone URL. |
| `branch` | yes | The branch to compare against. It is not always `main`: danyuchn uses `master`. |
| `since` | yes | The full 40-character SHA where the next review starts. This is the last commit someone reviewed, or the adopted commit if nobody has reviewed since. |
| `paths` | no | Git pathspecs, relative to the upstream root and passed to git unchanged, so `:(exclude)…` works. If absent, the whole repository counts. |
| `record` | yes | The repo-relative file that holds the human record of this pin: `NOTICE` or the findings document. |
| `skills` | yes | The local skills that adapt this source. They give the report context. |

Initial entries. The counts were measured on 2026-12-17.

| name | url (github.com/…) | branch | since | paths | record | today |
|---|---|---|---|---|---|---|
| `superpowers` | obra/superpowers | main | `22f0b463…` | `skills` | `specs/findings/superpowers-drift-v7-0-2.md` | 1 commit (v7.1.0, 2026-12-11) |
| `humanlayer-rpi-outline` | humanlayer/humanlayer | main | `d8197bab…` | `apps/riptide-rpi-claude-plugin/skills/create-structure-outline` | `NOTICE` | current |
| `causal-planner` | RobsonTigre/everyday-causal-skills | main | `5317ebc8…` | `skills/causal-planner` | `NOTICE` | 3 commits |
| `baygent-causal-inference` | Learning-Bayesian-Statistics/baygent-skills | main | `18ab0de9…` | `causal-inference` | `NOTICE` | current |
| `baygent-bayesian-workflow` | Learning-Bayesian-Statistics/baygent-skills | main | `59c0449d…` | `bayesian-workflow` | `NOTICE` | 1 commit |
| `asd-ste100-skill` | danyuchn/asd-ste100-skill | master | `3944283c…` | `.`, `:(exclude)scripts/ste-lint.py` | `NOTICE` | 23 commits |
| `asd-ste100-skill-linter` | danyuchn/asd-ste100-skill | master | `b390edb3…` | `scripts/ste-lint.py` | `NOTICE` | 1 commit |
| `asd-ste100-prithivrajmu` | prithivrajmu/asd-ste100 | main | `d9323767…` | (whole repo) | `NOTICE` | 6 commits |
| `mancusolab-coding-skills` | mancusolab/coding-skills | main | `1beb6000…` | the four skills under `plugins/coding-skills/skills/` that `NOTICE` names: `jax-equinox-numerics`, `jax-project-engineering`, `python-module-design`, `polars-data-engineering` | `NOTICE` | 5 commits |

The `asd-ste100-skill` count is high because the 2026-10 to 2026-12 reviews that `NOTICE` lists re-pinned only the linter. They recorded no reviewed-through commit for the skill text. The first real report shows that history, and the next STE review sets `since` forward.

### Unit 2: the registry lint, offline, in `build/check_provenance.py`

The lint extends the existing provenance commit lint, so the list of commit lints in `CLAUDE.md` does not change. It fails when any of these holds:

- The file does not parse, or a required field is missing.
- `since` is not 40 lowercase hex characters.
- A `name` is repeated.
- `record` does not exist.
- `record` does not hold exactly one marker for the entry, or the marker's SHA is not a prefix of `since` at least 7 characters long. There are two marker forms:
  - In `NOTICE`, a line `Drift baseline (<name>): <sha>.` placed in the entry's own paragraph.
  - In a findings document, the table row `| Next review starts from | `<sha>` |`, which already exists.
- A `Drift baseline (…)` marker in `NOTICE` names no registry entry.
- `skills` names a directory that is not under `skills/`.

A plain "the record mentions the SHA" check is not enough. Old SHAs stay in a record as history, so a review that moved the record forward and left the TOML behind would pass (owner, 2026-12-17). When a review moves a pin, the reviewer edits the marker and `since` in the same commit. When a superpowers review writes a new findings document, the reviewer also points `record` at it. A retired document makes the lint fail until they do. This check needs no network.

### Unit 3: the drift reporter, `build/upstream_drift.py`

It uses the standard library and `git` through `subprocess`. It reads the registry, then does this for each entry, or for one entry with `--only NAME`:

1. **Fetch.** If no clone exists, it runs `git clone --bare --filter=blob:none <url> <cache>/<name>.git`. Otherwise it fetches `branch` into the clone.
2. **Check the baseline.** `git cat-file -e <since>^{commit}` fails → `BASELINE MISSING`. `git merge-base --is-ancestor <since> <branch head>` fails → `REWRITTEN`.
3. **Count.** `git rev-list --count <since>..<head> -- <paths>` gives 0 → `CURRENT`, or N > 0 → `BEHIND N`.
4. **List.** For `BEHIND`, it lists each commit (short SHA, date, subject) and the deduplicated changed files, from `git log --name-only`.
5. **Check the paths.** Any listed path, not counting `:(exclude)` pathspecs, that no longer exists at the head adds `PATH GONE <path>`.
6. **Report errors.** A clone or fetch failure → `ERROR <message>`. It does not stop the other entries.

It prints the report to stdout as one line per entry, with indented detail. `--report FILE` also writes a Markdown version for the job summary. `--cache DIR` overrides the cache folder.

**Exit code:** 0 only when every entry is `CURRENT`. 1 when any entry is `BEHIND`, `BASELINE MISSING`, `REWRITTEN`, `PATH GONE` or `ERROR`. GitHub emails the owner only for a failed run, so a `BEHIND` that exits 0 would go unseen. The job stays red until someone reviews the change and moves `since` forward (owner, 2026-12-17).

### Unit 4: tests, `build/test_upstream_drift.py`

The tests are in the existing `build` suite, so `build/suites.toml` only gains a line in that suite's notes. Fixtures build throwaway upstream repos with `git init` in `tmp_path` and pass them as `file://` URLs. They cover:

- `CURRENT`, `BEHIND` with path scoping (an out-of-scope commit is not counted), and an `:(exclude)` pathspec.
- `BASELINE MISSING`, `REWRITTEN` (a force-pushed branch), `PATH GONE`, and `ERROR` (a bad URL) next to a good entry.
- A second run that reuses the cache and picks up a new commit.
- The exit codes.
- The registry lint cases in `test_check_provenance.py`.

No test uses the network. A local `file://` server may ignore `--filter`, or need `uploadpack.allowFilter`. Either way the tests must still pass.

### Unit 5: the weekly workflow, `.github/workflows/upstream-drift.yml`

The workflow copies `versions-drift.yml`:

- Triggers: a weekly `schedule` and `workflow_dispatch`.
- Permissions: `contents: read`.
- Steps: the same pinned `actions/checkout` and `astral-sh/setup-uv` SHAs, then `uv run python build/upstream_drift.py --report "$RUNNER_TEMP/upstream-drift.md"`, then a summary step that appends the report to `$GITHUB_STEP_SUMMARY`.
- The cron minute differs from the other two jobs.
- It has no `actions/cache`, because the clones total under 7 MB.
- Its header comment says it is advisory, opens no issue or PR, commits nothing, and stops after 60 days of repo inactivity.

### Unit 6: docs

- `CLAUDE.md` Commands block: one comment line and one command line for the reporter. The registry lint is part of `check_provenance.py`, which the commit-lint comment already names.
- `build/CLAUDE.md`: a short entry for `upstream_drift.py` and `upstreams.toml`.
- `NOTICE`: a sentence near the top saying that `build/upstreams.toml` indexes the pins and that each `Drift baseline` line must match it. Also one `Drift baseline (<name>): <sha>.` line in the paragraph of each entry whose record is `NOTICE`. For baygent bayesian-workflow and mancusolab, that line is the new pin, with a short note that nobody has reviewed past it.
- Every file must stay under 200 lines. The builder picks the trim.

## Owner decisions (2026-12-17)

1. The unpinned sources are pinned at adoption: baygent bayesian-workflow at `59c0449` (upstream head on the 2026-06-20 import day) and mancusolab at `1beb600` (upstream head at the 2026-08 adoption).
2. `BEHIND` fails the weekly job.
3. The registry lint checks one marker in each record, not a plain mention of the SHA.

## Left to the builder

- Function and module layout inside `upstream_drift.py`.
- The exact report wording, as long as it carries the status, count, `since` short SHA, commit list and changed paths.
- The cron minute and the timeout.
- The `CLAUDE.md` and `build/CLAUDE.md` trims.
