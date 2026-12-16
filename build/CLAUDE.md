# Build tooling (`build/`)

This directory holds the repo's lints and commit gates (each `check_*.py`
documents itself in its docstring), the cross-runtime adapter generator, the
Claude Code guide's drift detector (`cc_guide/`), and a citation-verification
pipeline. The root `CLAUDE.md` lists their commands.

The pipeline keeps `recommend-probabilistic-model`'s PML §-refs and pyprobml
notebook links honest, through two gates:

- **Gate A (mechanical)** — `verify_citations.py` checks that every `PML1 §10.4` section number and `notebooks/book1/*.ipynb` path actually resolves against ground truth in `build/.scratch/`.
- **Gate B (adversarial)** — a human/agent reads the cited section to confirm it supports the claim; not automated.

`extract_structure.py` regenerates the ground truth in `build/.scratch/` from **local PDFs** (`~/Library/Mobile Documents/com~apple~CloudDocs/PDFs/Books/Machine Learning/`) via `pdftotext -layout`, plus the pyprobml file tree via `gh`. Its contents page ranges fit one build of each book; it stops with an error when a chapter or a title is missing, or when the page after a range still holds contents entries, which is how a new build that moved the pages shows up. **`build/.scratch/` is gitignored and must never be committed** — it contains own-use extraction of CC-BY-NC-ND material.

`sync_runtime_assets.py` and `test_runtime_support.py` generate and verify
Codex/Gemini adapters and the cross-runtime installer. Their canonical inputs
are `../agents/*.md` and `../commands/*.md`; never edit `../runtimes/` by hand.
`test_runtime_support.py` also scans the agent-facing text of `../skills/**`
(not READMEs or install guides) against `../install.py`'s `DEPENDENCIES`, so a
skill edit can fail it.

`run_commit_lints.sh` runs the commit lints that the root `CLAUDE.md` lists and fails closed. `githooks/pre-commit` runs it as a git hook, failing
open only when uv cannot run, and `../.github/workflows/lints.yml` runs it in
CI. `test_commit_lints.py` drives the runner and hook through throwaway
clones and checks the triggers and pins of that workflow, of the two
weekly drift workflows and of the skill-scan workflow.

`skill_scan.sh` runs the Cisco AI Defense `skill-scanner` (PyPI `cisco-ai-skill-scanner`, Apache-2.0) on `../skills/`. `../.github/workflows/skill-scan.yml` runs it weekly and on dispatch.
It has no `pull_request` trigger. The two accepted high-severity findings would fail the check on
every PR that touches `skills/` (plan 118, D5 and D6). It is an advisory job: it fails on a
high-severity finding, it is not a required check, and it commits and uploads nothing. The wrapper
has one pin, `SCANNER_VERSION`, and takes its interpreter from `../.python-version`. A `uv tool run`
ignores a project's `uv.toml`, so the wrapper passes `--config-file uv.toml`: the repo's freeze date
then bounds the scanner's dependencies, litellm included, and the wrapper spells no date. Owner
approval covers that package at that version, run through `uv tool run` with the static analyzers
only (plan 118, D4). The static-only rule means that the wrapper never turns on the LLM, VirusTotal,
AI Defense, meta, OSV or adjudicate analyzer: each one calls an LLM or an outside service. The
wrapper spells none of their six flags, and `test_commit_lints.py` fails if it does. Before the run, it
clears the environment variables that give an analyzer its toggle, key or endpoint (`ENABLE_*`,
`SKILL_SCANNER_*`, `VIRUSTOTAL_*`, `AI_DEFENSE_*`, `ANTHROPIC_API_KEY` and `GEMINI_API_KEY`). In the 2.3.2
source these variables alone turn on no analyzer (each also needs its flag, and the scanner finds no config
file), so the clear guards a later version only. The wrapper also refuses every other dash argument except the
output and reporting options and `--help`, with one stderr line, exit status 2 and no scanner run. It is an
allowed list because argparse takes a unique prefix of a long option. `SCAN_ALLOWED_FLAGS` in the test repeats
the list. The scanner is not a commit lint, so no commit and no test clone downloads
it. It is not in `versions.toml` either: `versions.py bump` re-pins every `[packages]` entry by one
joint resolve, and the scanner's tree would join the JAX and NumPyro resolve. So the weekly version
drift does not watch it, and the owner bumps `SCANNER_VERSION` by hand. A scanner release newer
than the `exclude-newer` freeze date in `../uv.toml` does not resolve through `--config-file uv.toml`,
so for such a bump, first move the freeze date with `versions.py bump`. Its static rules alone catch
only a small part of malicious skills (the project's own figure is about 8% of a held-out set), so a
clean run is not a safety proof.

`skill_usage.py` counts each personal skill's use per work repo from `~/.claude/projects/` transcripts and flags an expected skill that seldom loads (plan 130). It reads the owner's home directory, so it is no commit lint and no CI job. The expected map (`~/.config/agent-skills/skill-usage.toml`) and the report (`~/.local/state/agent-skills/skill-usage/`) name work repos, so both stay outside every repo. Its tests use invented transcripts under `tmp_path` and `fixtures/skill_usage/`. A zero count is not a signal to remove a skill.

`check_links.py` is a commit lint: it fails on a relative Markdown link under
`../skills/` whose target is missing, resolving each link from its own file's
directory, so a move into `references/` cannot leave a stale link behind.
`check_reviewer_block.py` is the eleventh commit lint: it takes the shared
reviewer block, from `## Review scope` through the `## Declined to judge`
section, out of the two reviewer agents and the two dispatch templates,
removes the template indentation, and fails when a copy differs from
`../agents/code-reviewer.md`'s.
`../skills/writing-plans/scripts/deferral_scan.py lint` is the twelfth
commit lint: it reads each Markdown file under `../specs/completed/` and
`../specs/plans/completed/` that `deferral_baseline.txt` does not list, and
fails on a deferral sentence with no `→ item:` or `→ dropped:` marker in its
paragraph. The baseline is frozen, so never add a file to it.
`run_commit_lints.sh` runs the lint, and `deferral_scan.py scan <file>…` is
the advisory form.
`check_helper_paths.py` is the thirteenth commit lint: it fails when a
Markdown file under `../skills/` names one of the six subagent-driven-development
and executing-plans helpers (`sdd-workspace`, `task-brief`, `review-package`,
`task-start`, `task-done`, `mutant-run`) by a `scripts/` path without the
`<this-skill-dir>/` anchor. It also fails when it finds no such mention, since
its pattern is then stale.
`check_reference_tocs.py` is the fourteenth commit lint: a Markdown file
under `../skills/*/references/` that is over 100 lines and has 2 or more
`## ` headings must start its headings with a `## Contents` list. The list's
bullets must equal the other `## ` headings, in order and word for word.
`--write` writes or refreshes each failing list, and a second run changes
nothing.
`../skills/writing-plans/scripts/plan_check.py lint --above 127` is the fifteenth commit lint. It checks each live
plan above id 127 for an Outline of at most 400 words, every task in a slice, and no patch that outlives its plan.

`versions.toml` is the one file where a person sets the dev Python, the freeze date, each pinned
package version and each cited-only version (design: `specs/completed/package-versions.md`). `versions.py` reads
it: `sync` writes `.python-version`, `uv.toml` and `skills/uv.toml`, `run` and `verify` install a
gate's pinned stack, `bump` re-pins by one joint resolve, `drift` resolves with no freeze date, and
`check` is the tenth commit lint. `versions_check.py` holds the lint's four rules and its
`HISTORICAL` allowlist. A test source must not spell a flag and a Python version together, because
`check` reads this directory too: build the seeded text from parts.
`.github/workflows/versions-drift.yml` runs `drift` weekly as an advisory job.

`suites.toml` registers every directory-scoped pytest suite, and
`run_suites.py` lists, runs and checks them; its docstring gives the options.
`run_suites.py --check` is a commit lint: it fails when a directory that holds
pytest files outside `../archive/` is not registered, so a new suite adds its `[[suite]]` entry in
the same change.
`git_listing.py` holds the stdlib-only git helpers (`git_env`, `git_reason`, the kept-files listing) that `run_suites.py`, `check_conformance.py` and `versions_check.py` share; `install.py` keeps its own copy, since it runs standalone.

`cc_guide/` holds two tools for `specs/guides/claude-code-customization-guide.md`.
`conformance.toml` is the register `check_conformance.py` reads. The rest is
the drift detector (`specs/completed/claude-code-drift-automation-spec.md`,
as `specs/completed/claude-code-upkeep-model.md` amends it): `manifest.toml`
is the owner's configuration, `baseline.json` its state, written only by
`cli.py baseline`, and `cli.py --help` lists the subcommands. The state holds
the reference release (the guide's stamp line, with the date of the last
move), the triage cursor, the sections pending for the move and the waiting
`ADVANCES` lines. Heavy work runs only inside a move (`/cc-guide move`),
which `baseline move` closes; a section that no file, `[[check]]`,
`[[exception]]` or `[[probe]]` names is reference-only, and its drift waits
for its group's audit. `check` fetches the docs into
`~/.cache/agent-skills/cc-guide/`, never into the repo, and reads `main`'s
commit unless given `--ref` or `--worktree`. After reviewing what it reports,
record the review in this order: `baseline accept`, `baseline rebaseline`,
`baseline triaged`, `baseline advance`, `baseline audited` for an audited
group, `baseline move` to close a move, then `baseline stamp`; then run
`cli.py lint` and `check_conformance.py`. A listed `rebaseline` refuses while an unlisted
baselined block on the same page has also changed or gone: list it too, or
rebaseline the whole page. `settle` prints each `rebaseline` with `--head`
and the packet's head, which refuses once a later `check` (a session start's
`refresh` included) has refetched the docs. A missing page needs a
`manifest.toml` edit first. A section created after `baseline init` enters
through `baseline add <id>`, once the guide anchors it and `manifest.toml`
lists it in a group. A removed section leaves through `baseline drop <id>`,
then `baseline stamp`. `baseline init --force` resets every section's state.
When a merge brings in a `baseline.json` that the parser before the spec's
R3.2 MDX rewrite wrote, take that file and run `baseline rehash`.
A correction that resolves a conformance gap removes its `[[exception]]`, or
narrows its `artifacts`, in the same change. Files whose correctness rests
on a Claude Code fact carry a citation comment naming the guide sections
they rely on (the spec's R4.1 gives its form and place); `cli.py lint` prints
`STALE` for a file reviewed before a cited section last changed, or against
text whose hash differs now. `cli.py baseline cite <file>` restamps it and
records each cited section's `text_hash`. The `/cc-guide` skill in
`../.claude/skills/` acts on what `check` reports: `cli.py packets` writes the
packets its verifier agent reads, under the cache, and `cli.py settle`
re-greps the verifier's quotes (`cli.py quotes` checks single rows), applies
the spec's fail-safe and discard rules, and prints the corrections and the
`baseline` commands that follow.
`notice.sh` is the session-start pair that `../.claude/settings.json` wires on
the `startup` matcher. `show` prints the notice `check --hook` last wrote, or
one of `refresh`'s own two error notices, once a day per notice. The terminal
shows the notice line, its `systemMessage`. The Desktop app displays nothing,
but the same object's `hookSpecificOutput.additionalContext`, the line and a
note asking the first reply to quote it, reaches Claude in both, and `show`
marks a notice shown when it prints. The async `refresh` runs `check --hook`
once the last good check is a day old, so while checks keep failing it retries
at every session start. It leaves an error notice when the check exits 2,
crashes, cannot find `uv`, or fails to finish three runs in a row. `notice.py`
writes the notice, and its docstring lists the cache files the shell and Python
share. The notice reads `main`, so it keeps naming resolved work until that
work is committed on `main` and the next daily check runs. The `startup`
matcher also fires under `claude -p` (checked on 2.1.304, 2026-10-20), so a
`claude -p` run that loads this repo's project settings should run `show` and
`refresh` too.
`../.github/workflows/cc-guide-drift.yml` runs `check --worktree` weekly on
GitHub as an advisory job, so the owner hears of drift on any OS and in any
client: the job fails only when the 30-day move cap has passed, when a guard
probe's committed DIVERGES or ERROR row has no later PASS, on a lint violation
or on an error, and GitHub sends its failed-run notice. Routine drift waits for
the next move. A runner's detached checkout has no local `main`, hence
`--worktree`. The step summary holds the report's unindented lines, and the
job log the whole report.
`cli_versions.py` compares the Codex guide with the Codex CLI installed here
(owner design, 2026-11-12). The agy guide is frozen at its 1.5.7 stamp (upkeep
spec, section 7), so `check` no longer reads it. The guide has a
`<!-- cli-stamp: <cli> <X.Y.Z> -->` line above its header, naming the newest
release it covers. After the drift check, `check` prints one line for it. The
line never changes the exit and adds nothing to the notice: the move refreshes
the guide when the CLI has a newer major.minor. The stamp is read from `main`.
A missing stamp, a CLI not on PATH (launchd's bare PATH included) and a failed
`--version` call are skips that the manual report names. A guide refresh
updates its stamp line with its header, and `test_cli_versions.py` checks that
the two agree.

`cli.py probes --claude <path>` runs the live probes that `manifest.toml`
registers (spec R10) and commits nothing for you. With no option it runs the
guard probes (`guard = true`) that have no PASS row for that binary's version;
`--move` runs the other probes, at a move. A probe is a short `claude -p` run
that checks behaviour the guide states, from its own scratch directory under
the system temp directory. `cli.py binaries` lists the binaries to choose
from. A probe keeps its raw
output under `~/.cache/agent-skills/cc-guide/probes/` and appends one row to
`cc_guide/PROBES.md`; a DIVERGES or ERROR row stays due until a later PASS.
`agent-model-pins` also leaves its session under `~/.claude/projects/`, since
it reads effort from the subagents' transcripts. `probe_checks.py` holds the
assertions, which read the raw stream-json.
`probe_process.py` holds process control (environment, process groups,
signals, command line). `probe_worktrees.py` is the `worktree-isolation`
runner, whose collect step reduces the four streams to a sightings file that
is its fixture. `probe_streams/` holds recorded runs that `test_probe_replay.py`
replays (R12.6); re-record them only through `probes.save_fixtures`, since a
raw stream holds home paths and session ids.

`cd build && pytest` collects this suite too, so module and test basenames
stay unique across `build/`.
