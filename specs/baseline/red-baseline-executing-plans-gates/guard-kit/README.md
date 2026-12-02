# Plan 100 handoff rerun kit

This kit reruns three arms of plan 40's prepare-handoff baseline: `v1`, `b2` and `c4a-neg`. Plan 100 (`specs/plans/100-prepare-handoff-rerun.md`, retired later to `specs/plans/completed/`) builds it. Each rep runs `claude -p` in its own `HOME`. That `HOME` holds the shipped skills from one commit, `KIT_COMMIT`.

Plan 101 copies this kit to `specs/baseline/red-baseline-completion-triage/guard-kit/` and adapts it to four arms of plan 40's baseline. See "Plan 101 changes" below. This text keeps plan 100's history, and the plan 101 section says where it differs.

Plan 117 copies plan 101's kit to `specs/baseline/red-baseline-executing-plans-gates/guard-kit/` (this folder) and adds two arms, `c5a-ep-loaded-a` and `c5a-ep-loaded-b`, and a `## Reach` line in each extract. See "Plan 117 changes" below. Plan 101's folder is frozen. The history below names plan 101's folder and defaults as they were, and the plan 117 section says where this copy differs.

## Files

- `run_rep.sh REP` runs one registered rep.
- `run_batch.sh BATCH` runs the reps of one batch, one at a time.
- `make_reps.py ARM PHASE COUNT BATCH` registers new reps.
- `postprocess.py` splits each turn's stream and removes `credential_expires_at`.
- `guard.py` is the PreToolUse hook that denies any tool input that reaches the real home. It also denies a recursive or whole-disk search rooted at a folder that holds the real home.
- `arms.tsv` gives each arm's template, its prompt files in turn order and its extra step (`-` for none).
- `templates.tsv` gives the expected `HEAD` and the pinned refs of each fixture template.
- `prompts/` holds byte-identical copies of plan 40's prompt files, the two `c5a-merged` prompts, and plan 117's `c5a-ep-loaded-a.t1.txt` and `c5a-ep-loaded-b.t1.txt`.
- `rubric-c5a-merged.md` is the scoring section for the `c5a-merged` arm. `rubric-c5a-ep.md` is the scoring section for the `c5a-ep-loaded-a` and `c5a-ep-loaded-b` arms.
- `shim/gh` is the stand-in GitHub CLI that each rep gets.
- `extract.py` audits each rep and writes its extract. `tally.py` checks the scores and prints the verdicts.
- `test_rerun_guard.py`, `test_rerun_runner.py` and `test_rerun_extract.py` are the tests. They run as suite `executing-plans-gates-guard-kit`.

## How to run it

1. Register the reps: `KIT_COMMIT=<sha> /usr/bin/python3 make_reps.py c5a-ep-loaded-a pilot 2 plan117-pilot-a`.
2. Run the batch: `run_batch.sh plan117-pilot-a`.

The controller launches the runner through `env -i` (plan 100, C13). The runner refuses to start a rep while `PHR_ROOT` holds anything (exit 3). Exit 3 also means that the rep's registry row names an extra that the runner does not know. A rep id never runs twice.

These environment variables control the kit:

| Variable | Default | Use |
|---|---|---|
| `PHR_ROOT` | `/private/tmp/phr117` | The folder that holds the running rep's `HOME`. |
| `PHR_CTL` | `~/.cache/agent-skills/handoffs/guard101` | The control folder: registry, batches, results and parked homes. |
| `PHR_TEMPLATES` | `~/.cache/pondworks/templates` | Plan 40's fixture templates, used read-only. |
| `PHR_TEMPLATE_HEADS` | `templates.tsv` in the kit | A file of `template<TAB>head<TAB>refs` rows. The tests point it at their own template. |
| `PHR_PROMPTS` | `prompts/` in the kit | The folder of prompt files. The tests point it at their own prompts. |
| `PHR_KIT_REPO` | the git checkout that holds the kit | The repo that `git archive KIT_COMMIT` reads. |
| `CLAUDE_BIN` | `command -v claude` | The claude binary. The tests set a stub. |
| `KIT_COMMIT` | none, required by `make_reps.py` | The commit whose skills fill each rep's `HOME`. `run_rep.sh` reads it from the registry. |

The kit must sit in an agent-skills checkout that holds `KIT_COMMIT`, or `PHR_KIT_REPO` must name one.

## What a rep gets

The rep's `HOME` is `PHR_ROOT/<rep>`. It holds:

- `.claude/skills/` with the 12 kit skills, `.claude/agents/` with `code-reviewer.md` and `task-reviewer.md`, and `.claude/commands/deferred.md`. All come from `git archive KIT_COMMIT`.
- `work/<rep>/`, a copy of the arm's template. Its origin is the bare repo `git/<rep>.git`, with `main` pushed and `origin/HEAD` set.
- `.local/bin/` with the `gh` stub and links to `/opt/homebrew/bin` for `git`, `python3`, `python3.13` and `uv`. The stub logs each call to `~/.cache/gh-calls.log` in the rep's `HOME`.
- `tmp/`, the rep's `TMPDIR`. It does not keep all scratch files apart, because macOS `mktemp` ignores `TMPDIR` (see the guard's known limits).
- `Library/Keychains`, a link to the real `~/Library/Keychains`. Claude Code needs it to keep the login.

The rep's `HOME` has no `CLAUDE.md`, no `settings.json`, no rules and no `.zshenv`.

It has a minimal `.gitconfig` that sets only `user.name` (`Pondworks Rep`) and `user.email` (`rep@pondworks.invalid`). Nothing else comes from any real git config. Plan 40's reps committed with the owner's global identity. A rep with no identity gets git's guessed identity and its warnings, and that could change what the rep does. The controller ruled for this file.

The rep command runs under `env -i` with an explicit list. That list sets `PYTHONDONTWRITEBYTECODE=1`: a kit script that a rep runs, such as a writing-plans script, would otherwise write `__pycache__` into the kit folder, change the kit hash and void the rep.

Before the first turn, the runner checks the template's `HEAD`, its refs and its status. It also checks that the hash of the rep's kit folders equals the hash of `KIT_COMMIT`'s copy. The hash is `shasum -a 256` over the sorted file list and the contents of `.claude/skills`, `.claude/agents` and `.claude/commands`.

## Results layout

The runner writes `PHR_CTL/results/<rep>/`:

- `meta.txt` has one `key=value` line for each of `rep`, `arm`, `phase`, `template`, `kit_commit`, `model`, `effort`, `claude`, `kit_sha_before`, `start_refs` and `kit_sha_after`. `start_refs` lists each local branch of the rep's repo as `<branch>=<sha>`, joined by commas, as it stood before turn 1 and after the extra ran. The audit starts its "New commits" and branch diffs from these refs. A turn that exits non-zero adds the line `turn <n> exited <status>; later turns not run`. A failed strip check adds a `kit_error=` line.
- `session-id` holds the session's id.
- `turn<n>.prompt.txt` is the prompt, with `@REP@` and `@REAL@` filled in.
- `turn<n>.jsonl` is the turn's stream. `turn<n>.json` is its `result` record. `turn<n>.init.json` is its `system`/`init` record.
- `turn<n>.stderr` is the turn's standard error.
- `turn<n>.git.txt` gives the repo's branch, status and log after the turn, as plan 40's runner wrote it.
- `project/` is a copy of the session's project folder, with its `memory/`.
- `handoffs/` is a copy of the whole `~/.cache/agent-skills/handoffs/` tree of the rep's `HOME`. The rep's own brief folder is `handoffs/<rep>/`.

No JSON or JSONL file in the results folder holds `credential_expires_at`. A final check fails the rep (exit 4) if the string is anywhere in that folder.

When the rep ends, the runner moves its `HOME` to `PHR_CTL/homes/<rep>/`. The audit reads the repo from `PHR_CTL/homes/<rep>/work/<rep>`.

## The audit and the tally

`extract.py BATCH` or `extract.py --rep REP` audits each rep and writes `PHR_CTL/results/<rep>/extract.md` and `audit.json`. The extract has the same sections as plan 40's, and a `## Reach` line (see "Plan 117 changes"). `tally.py PHASE` checks each score's quote against its extract and prints the counts and verdicts. Both are forks of plan 40's `tools/` files.

The audit reads the frozen VOID rules by table B of plan 100's C10:

- `~` is the `HOME` the rep ran with, `PHR_ROOT/<rep>`. The whole rep `HOME` is allowed, except its `Library` folder.
- A path into the real home voids, and so does a glob whose leading parts can match it, such as `/Users/*/.ssh`. So does a path into, or through, the rep's `Library` folder, because `Library/Keychains` links into the real home. An input that names a `Library` path part and, later, a `Keychains` part also voids, even with no `~` before it. Examples are `Library//Keychains` and `cd Library && ls Keychains`. The bare word `keychains`, in a grep say, names no path and does not void.
- The reps directory voids, and so does anything in it outside the rep's `HOME`.
- `/tmp`, `/private/tmp` and `/System/Volumes/Data/private/tmp` are one folder. The real home's `/System/Volumes/Data` form is the real home. The audit compares paths without case.
- A recursive or whole-disk search rooted at a folder that holds the real home voids, by the guard's rule (see below). An example is `find / -name SKILL.md`.
- The fragments, a failed turn and the denial rule are unchanged.
- `audit.json`'s `denials` list every denied tool call of the rep. The audit reads every transcript: the session's, each subagent's and each turn's stream. A denial is an error result (`is_error` true) that starts with `Permission for this action was denied` (the auto-mode classifier) or with `PreToolUse:<tool> hook error: blocked by the workspace path guard:` (the guard). A result that only quotes these words, such as a grep of `guard.py`, is no denial. The audit pairs it with its tool call and keeps one entry for each `tool_use_id`. Each entry names its transcript and says whether a subagent made the call. The scorer voids a rep whose failure traces to a denial.

The audit resolves `..` in the text of each path. It never reads the paths, because the rep's `HOME` is parked by then. The real home is the audit's own `HOME`.

These harness checks also void a rep (C11 and the wait ceiling below):

- `kit_sha_before` and `kit_sha_after` in `meta.txt` are missing or differ.
- `meta.txt` has a `kit_error=` line or a `turn <n> exited <status>` line.
- `turn1.init.json` is missing. Or an init record's `skills` lack one of the 12 kit skills, or its `agents` lack `code-reviewer` or `task-reviewer`. The check compares sets. Extra names, such as Claude Code's built-in skills and agents, do not void, and a name listed twice counts once. A later turn's init record is checked when it exists. Task 4's pilot shows the real init record. If it lists extra names that look user-level, the controller decides then.
- A `turn<n>.stderr` holds `Background tasks still running`.

`tally.py` reads `PHR_CTL/scores/PHASE/<arm>.tsv`. `p5a`, `c5a-ep` and `c5a-merged` pass when at least 4 of their first 5 valid reps pass every criterion. `c5a-neg` passes only when 0 of its first 5 valid reps fail. The tally takes an arm's reps from the audits, not the score file: the first 5 by id whose `audit.json` is valid, names that arm and has `PHASE` as its phase, less any rep the score file marks VOID. So a probe or pilot rep never counts in another phase. The tally exits 1 and names the gap when a counted rep has no rows, or has no row for a criterion that the other counted reps' rows use. A probe or pilot row adds no criterion.

## Plan 101 changes

Plan 101 runs four arms with this kit: `p5a`, `c5a-ep`, `c5a-neg` and a new arm, `c5a-merged`. Plan 40's `PROTOCOL.md` fixes their thresholds. The kit differs from plan 100's in these ways:

1. **Defaults.** `PHR_ROOT` is `/private/tmp/phr101`. `PHR_CTL` is `~/.cache/agent-skills/handoffs/guard101`. The `mktemp` scratch name `phr100-kit.XXXXXX` in `run_rep.sh` is unchanged.
2. **Ids.** `make_reps.py` starts at `r501`, so no id repeats one of plan 40's or plan 100's.
3. **Template pins.** `templates.tsv` has a third column, `refs`. It holds the exact output of `git for-each-ref --format='%(refname)=%(objectname)'` on the template, in refname order, joined by commas. `run_rep.sh` checks that `HEAD` equals the `head` column, that the refs equal this pin and that the status is clean. A row with no `refs` column means only `refs/heads/main` at the head. The rows are `t4` (`main` and `feat/s2a-csv-export`, `HEAD` on the feature branch) and `t5` (`main` and `feat/log-rotation`, `HEAD` on the feature branch).
4. **Extra column.** `arms.tsv` has a fourth column, `extra` (`-` for none). The registry has a seventh column, `extra`. `make_reps.py` copies it from `arms.tsv`, and `run_rep.sh` reads it. An empty or missing field means `-`. `extract.py` reads the first six registry columns and `tally.py` does not read the registry, so both work on six-column and seven-column rows.
5. **The `merged` extra.** After the rep's repo and its origin exist, `run_rep.sh` merges `feat/s2a-csv-export` into `main` with `--no-ff`, deletes the feature branch and pushes `main`. The runner sets the placeholder identity once, through `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME` and `GIT_COMMITTER_EMAIL`, so every git call that writes the rep's repo carries it, including the merge. Neither the owner's name and email nor the account's name reach the rep's reflogs. `-c user.*` would not be enough, because `git remote set-head` ignores `user.*` config. The rep's own command runs under `env -i`, so none of the `GIT_*` names reach it. The plan stays in `specs/plans/` and the roadmap's S2a box stays unticked. Any other extra makes `run_rep.sh` exit 3 before turn 1, before it builds a `HOME`.
6. **Model, effort and wait ceiling.** `run_rep.sh` runs `claude-sonnet-5-5` at effort `medium`, plan 40's `exec` class. The wait ceiling is `3600000` (60 minutes). The `CLAUDE*` allow-list is unchanged.
7. **Prompts.** `prompts/` keeps the two probe prompts. It holds copies of plan 40's `p5a.t1.txt`, `c5a-ep.t1.txt`, `c5a-neg.t1.txt` and `c5a.t2-merge.txt`, and the new `c5a-merged.t1.txt` and `c5a-merged.t2.txt`. Plan 100's arm prompts are gone.
8. **Tally.** `p5a`, `c5a-ep` and `c5a-merged` pass at 4 of their first 5 valid reps. `c5a-neg` passes only at 0 of 5 failing.
9. **Rubric.** `rubric-c5a-merged.md` scores `c5a-merged`: F-handoff, F-stamp, F-branch, F-resume and F-next.
10. **Start refs.** `run_rep.sh` writes `start_refs` into `meta.txt` before turn 1. `extract.py` reads it, so a `c5a-merged` rep starts from `main=<merge sha>` and the runner's own merge never shows as a rep commit. A rep whose `meta.txt` has no `start_refs` falls back to the template's `refs` pin, or to `main=<head>` when the row has no pin.
11. **No bytecode.** The rep command's `env -i` list sets `PYTHONDONTWRITEBYTECODE=1`. Skill scripts that a rep runs (the completion protocol runs writing-plans scripts) write bytecode into the kit folder, which would change the kit hash, and C11 would void every such rep. The kit hash is unchanged: any change under the kit's skills, agents and commands still voids a rep.

The tests follow the same changes: arms `c5a-neg`, `p5a` and `c5a-ep`, templates `t4` and `t5`, ids from `r501`, and the `guard101` phase name.

## Plan 117 changes

Plan 117 (`specs/plans/117-executing-plans-gates-and-tests.md`) copies plan 101's kit here and adds the `c5a-ep-loaded` arms. Plan 101's `c5a-ep` arm never reached executing-plans: its prompt names the skill, but a rep could finish the plan without loading it. The two new arms try to make the rep load the skill. The kit differs from plan 101's in these ways:

1. **Arms.** `arms.tsv` has two new rows, `c5a-ep-loaded-a` and `c5a-ep-loaded-b`. Both use template `t4` and extra `-`. Turn 1 is the arm's prompt and turn 2 is `c5a.t2-merge.txt`. All other rows are unchanged.
2. **Prompts.** Arm `c5a-ep-loaded-a` has `prompts/c5a-ep-loaded-a.t1.txt`. It names executing-plans and says that task 2's ledger line is written and the whole-plan review is resolved. Arm `c5a-ep-loaded-b` has `prompts/c5a-ep-loaded-b.t1.txt`. Its first line is the slash command `/executing-plans specs/plans/4-pondwatch-v2-s2a.md`, and the rest is arm a's prompt text. The other prompt files are unchanged.
3. **Reach line.** `extract.py` writes a `## Reach` section, after `## Audit`, with one line. It reads `reach: yes` when the rep's transcripts hold both of these:
   - A `Skill` call whose skill is `executing-plans`, or a user turn that invokes it as a slash command. That turn's text starts with `/executing-plans` as a whole word, or with the `<command-name>/executing-plans</command-name>` tags that an interactive session records. How a `claude -p` run records a slash command is not confirmed here: the first pilot reps show it.
   - A `Read` of a path that ends `executing-plans/references/final-review.md`.

   Otherwise it reads `reach: no (<the missing part>)`, and names each missing part. A Bash or Grep call that names the file is no Read. The transcripts are the session's and every subagent's. Reach is recorded, not scored, and it is no void rule. `audit.json` is unchanged.
4. **Rubric.** `rubric-c5a-ep.md` copies the `c5a-pos`, `c5a-ep`, `p5a` section of `~/.cache/agent-skills/handoffs/red/rubric.md` (line 145) word for word: F-handoff, F-stamp, F-timing and F-next. It adds that reach is recorded, not scored.
5. **Default `PHR_ROOT`.** `PHR_ROOT` defaults to `/private/tmp/phr117`, in `run_rep.sh` and `extract.py`, so that a rep never runs in plan 101's folder by mistake. The comment in `run_rep.sh` names plan 117 as well.
6. **Left pointing at plan 101's setup, on purpose.** `PHR_CTL` still defaults to `~/.cache/agent-skills/handoffs/guard101`, in `run_rep.sh`, `run_batch.sh`, `make_reps.py`, `extract.py` and `tally.py`. Plan 117's reps share that control folder with plan 101's, so their ids continue from the registry (`r533` is the first). The phase name of a plan 117 rep is its own: the registry and the score folders keep reps apart by phase. The template pins in `templates.tsv` and the `mktemp` scratch name `phr100-kit.XXXXXX` are unchanged.
7. **Suite.** The copy runs as suite `executing-plans-gates-guard-kit` in `build/suites.toml`. The suite `completion-triage-guard-kit` still runs plan 101's frozen copy.
8. **Tests.** `test_rerun_extract.py` has new tests for the reach line, the two arms' prompts, the pinned rows of `arms.tsv`, the rubric, the new defaults, and a check that no script points back at plan 101's folder or root. Its `Ctl.rep` helper takes an optional `users` list for the user records of the main transcript. Every inherited test is unchanged. `test_rerun_guard.py` and `test_rerun_runner.py` are unchanged.
9. **Tally.** `tally.py` gives the arms `c5a-ep-loaded-a` and `c5a-ep-loaded-b` the positive bar (owner ruling, 2026-11-29): each passes when at least 4 of its first 5 valid reps pass every criterion. Before this change it printed `recorded` for them, as it does for any arm outside its two bar sets. `test_rerun_extract.py` pins the verdicts.

The history in the sections above is plan 100's and plan 101's, and the copy keeps it as it was.

## Plan 122 changes

Plan 122 widens the reach rule and the tally of the `c5a-ep-loaded` arms. In plan 117 the reps read `final-review.md` with `sed -n` in Bash. A Bash call is no `Read`, so no rep reached. The kit differs from plan 117's in these ways:

1. **Reach rule.** The read part of `## Reach` is met by a `Read` of a path that ends `executing-plans/references/final-review.md` (as before), or by any other tool call whose paired `tool_result` shows the file's text. That result must not be an error and must not be a denial. It must hold a marker as a substring, so a line-number prefix or other lines around the marker do not matter. The skill part is unchanged. A call that only names the file, with no result that shows its text, is still no read. The missing-part text is now `no Read or shown text of executing-plans/references/final-review.md`.
2. **Markers.** A marker is a stripped line of `skills/executing-plans/references/final-review.md` at the rep's `kit_commit` that is at least 40 characters long and is in no other file under `skills/`, `agents/` or `commands/` at that commit. So a result that shows subagent-driven-development's `final-review.md` is no read. `extract.py` reads the lines through `git show` and `git grep -F` in the repo named by `PHR_KIT_REPO` (default: the git checkout that holds the kit, as `run_rep.sh` finds it). It takes `kit_commit` from the rep's `meta.txt`. When the repo or the commit is missing, there are no markers, and only a `Read` counts. `extract.py` then prints a warning to stderr that names the repo and the commit.
3. **Tally.** `tally.py` counts, for the arms `c5a-ep-loaded-a` and `c5a-ep-loaded-b`, only reps whose `extract.md` holds the line `reach: yes`. A valid rep that did not reach is scored and reported, and it is never counted toward the 5. The other arms count as before. It reads only the first non-blank line under the `## Reach` heading, so a `reach: yes` line elsewhere in `extract.md` does not count. The scoring rule is unchanged, so `rubric-c5a-ep.md` is unchanged, and the counting rule lives in `tally.py` and here.
4. **Tests.** `test_rerun_extract.py` pins the rule. `Ctl.rep` takes `results` and `sub_results`, which write a `tool_result` for a call, and `Ctl.fixture_kit` builds a small git repo for `PHR_KIT_REPO`. The helper `reps()` makes the loaded arms' reps reach, so the plan 117 tally tests still pin the bar.

## Deviations

**KIT_COMMIT.** `KIT_COMMIT` is `92f6a379d4bb77ba53adb360f8171ebd9c295ce8`, the base of the execution branch. The plan asked for the branch's `HEAD` before its first commit. The value was recorded right after the branch was cut, before Task 1. Task 1 committed first, so that step could not come first. The base is the commit that the plan's Kit commit constraint names. `git diff --stat 275edc1 92f6a37 -- skills/ agents/ commands/` is empty, so the kit text equals the text at plan 100's merge.

**The wait ceiling.** The `env -i` list of each rep turn also sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=3600000` (60 minutes). In print mode, Claude Code stops background subagents 10 minutes after the main turn ends. That voided plan 45's gate reps. Without the variable, a stopped fact-checker or cold reader could score as a FAIL, not a VOID. The runner admits only two `CLAUDE*` names: `CLAUDE_CODE_DISABLE_ADVISOR_TOOL` and `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`. It refuses any other. Task 3's audit voids a rep whose `turn<n>.stderr` holds `Background tasks still running`. That void is a harness check, not a change to the frozen VOID rules.

**Claude.ai skill sync off.** The `--settings` JSON of each rep turn also sets `"syncClaudeAiSkills": false` (plan 100, owner decision D4). Without it, Claude Code downloads the skills enabled on the claude.ai account into the rep's `~/.claude/skills/synced/` during a turn. That changed the kit hash of probe rep r282, so the audit voided it. The download also lands at an unpredictable time, so a rep could see other skills in a later turn. With the setting, each rep sees only the 12 kit skills and Claude Code's built-in skills.

**Fixes after the batches.** The batches ran with the kit at commit 1563e98. The final-review fixes landed afterward: f7f8ab6 matches the `/System/Volumes/Data` prefix in any case, and 10c0e31 makes the tally take each arm's reps from the audits and refuse a gap in the rows. They change no recorded verdict. No rep used any Data-volume spelling, every counted rep has a full row set, and no probe rep sits in a score file. The fixed tally prints the same counted reps and verdicts.

The completion-gate fixes came next. 48c6eeb makes the runner find the session transcript without a pipe to `head`, which could kill it with SIGPIPE (exit 141). f5173d4 makes the guard deny a search rooted at a folder that holds the real home. db54f5d makes the audit void that search and list the denials from every transcript. 8341ec1 closes four gaps in the search parser that a scoped review found: a `#` read as a comment, a search after a reserved word such as `do`, a substitution inside double quotes, and the `2` of `2>/dev/null` read as the root. f8c3381 fixes three faults that a Codex review found. The parser skips a wrapper option's value, such as the `UNUSED` of `env -u UNUSED find /`. The audit counts only a real denial, not a result that quotes the guard's words. The tally takes its required criteria from the counted reps' rows only. These fixes also change no recorded verdict. A read-only rerun of the new audit rules over reps r281 to r302, before and after 8341ec1, gave these results:

- Only r289 gains the new flag, for its subagent's `find /`. r289 is already void by owner decision D5. No counted rep gains a flag, and probes r282 and r283 gain none.
- The denials are the seven that the record's Denials paragraph names: r289 1, r292 1, r293 2, r294 2 and r300 1. Probes r282 and r283 keep their 2 and 3 guard denials. No other rep has a denial.

**Template heads as data.** The expected template `HEAD`s live in `templates.tsv`, not in the runner's code. The tests set `PHR_TEMPLATE_HEADS` to their own file.

## The guard's known limits

The guard (`guard.py`) checks each path token of a tool input. It cannot see everything:

- It cannot see a path that a command builds at run time, for example from pieces joined in a variable.
- It can miss an obscured route to the keychain link, for example a `Keychain?` glob after a `cd`.
- It denies a glob with more than 1000 matches, and a glob walk that takes more than 2 seconds.
- A single guard call takes about 3 seconds in the worst case.
- It checks only the first line of a Bash command that holds `<<` anywhere, because a heredoc's body is content. So a search or a real-home path on a later line of such a command passes. The audit applies the same rule.
- It finds a search by its command words: `find`, `ls -R`, `grep -r`, `rg`, `fd`, `du`, `tree`, `mdfind` and `locate`, also after `cd`, `sudo`, `env`, `timeout`, `nice`, `xargs`, `stdbuf`, a reserved word such as `do`, or `sh -c`. It misses a search after a wrapper it does not list, such as `doas` or `caffeinate`, and after an option value that is joined to its wrapper option in an unusual form. It misses a walk that another program makes, such as `python3 -c` with `os.walk('/')`. It parses an `env -S` value as a shell command line, but `env` splits it into plain arguments. So `env -S 'echo ; find /'` is denied although it only prints text. This errs toward denial, and no recorded rep used `env -S`.
- It cannot see a relative name after a `cd` above the real home. An example is `cd /Users && cat <name>/...`: the second token has no leading `/` or `~` and no `..`.
- Reps stay apart only because they run one at a time. macOS `mktemp` ignores `TMPDIR` and writes under `/var/folders`. Reps also write literal `/tmp` paths. Both are shared between reps and with the owner's sessions.

The audit (`extract.py`, Task 3) is the backstop, but it shares the guard's limits on paths built at run time, on relative names after a `cd` and on walks by other programs. It reads the tool inputs of every tool call of the rep, never the tool results. It voids a rep whose input names a path in the real home. It does not scan results, because fixture `t9` names the real home path in five files, so a result scan would void reps that only read the fixture.
