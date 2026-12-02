<!-- cc-guide: subagents.frontmatter rules.settings hooks.events hooks.exit-codes hooks.configuration hooks.patterns hooks.pitfalls @2.1.326 -->
# Hooks

Two categories live here, and they install differently. Read the category before
copying anything.

| category | scripts | install |
|---|---|---|
| **Project tooling hooks** | `ruff-fix.sh`, `ruff-check.sh`, `uv-guard.sh` | per work-repo `cp`, **never** global |
| **Agent contract hooks** | `readonly-agent-guard.py`, `dispatch-model-guard.py` | one global install in `~/.claude` |

`dispatch-model-guard.py` runs on `PreToolUse` for `Agent`. It denies a dispatch with no `model`
to an agent type that pins none. Model-pinned agents, built-in agents that pin their own model,
and `fork` pass. Install it globally, like the read-only guard.

# Project tooling hooks

Reusable Claude Code hook scripts for **your real Python/uv work repos** — `payroll-stats`,
`jobs-model`, `industry-embedder` (each has a `pyproject.toml` + ruff dev-dep). They
convert advisory CLAUDE.md prose ("always run ruff", "use uv, not
pip") into deterministic gates that fire every time for ~0 tokens.

> **These three are templates, not wired into this repo.** This repo (`agent-skills`)
> is a skills library: no root `pyproject.toml`, and its bundled scripts run via
> `uv run --with` inline deps. A `uv run ruff check` hook here would have no config to
> run against, and the uv-guard would fight the intended inline-deps invocation. So do
> **not** add these to this repo's settings, and do **not** install them as a global
> `~/.claude` hook (a global hook fires in *every* project — including this one and any
> non-Python repo). Install them per work-repo instead.
>
> This warning is scoped to this category. The agent contract hook below is
> deliberately global, and safe globally for a reason spelled out there.

## The scripts

| script | event | what it does |
|---|---|---|
| `ruff-fix.sh` | `PostToolUse` (`Write`/`Edit`) | `uv run ruff check --fix` + `ruff format` on the edited `*.py`. Best-effort (PostToolUse can't undo the edit). |
| `ruff-check.sh` | `Stop` | `uv run ruff check .`. A JSON block decision on stdout, with exit 0, feeds unfixable lint back to Claude. Guarded by `stop_hook_active` against loops. When ruff cannot run, it exits 1 with "ruff unavailable" and does not block. |
| `uv-guard.sh` | `PreToolUse` (`Bash`) | Blocks `pip install`, bare `python`/`pytest`; injects the `uv …` form. Escape hatch: `no-uv-guard` in the command. |

All three parse the hook JSON payload from stdin with `jq` (already on your machine).

## Install into a work repo

A repo with marimo notebooks needs one step first. marimo is a Python notebook tool. Add the ruff ignore from [the marimo-repo kit](../templates/marimo-repo/README.md#the-ruff-ignore) before you install `ruff-check.sh`. Without it, the Stop hook blocks every turn while a notebook has a display line. A display line is the last expression of a cell, and ruff reports it as B018 (a useless expression). Under single-quote rules, the same happens with marimo's own double-quoted lines, which ruff reports as Q000 (a quote-style error).

From the target repo (e.g. `~/Projects/payroll-stats`):

```bash
mkdir -p .claude/hooks
cp ~/Projects/agent-skills/hooks/{ruff-fix,ruff-check,uv-guard}.sh .claude/hooks/
chmod +x .claude/hooks/*.sh
```

Then add to that repo's `.claude/settings.json` (merge if it exists):

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [
        { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/uv-guard.sh" } ] }
    ],
    "PostToolUse": [
      { "matcher": "Write|Edit", "hooks": [
        { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/ruff-fix.sh" } ] }
    ],
    "Stop": [
      { "hooks": [
        { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/ruff-check.sh" } ] }
    ]
  }
}
```

Then trigger each blocking hook once to confirm it is wired: a hook command that does
not resolve fails open, so a typo in the path above disables the gate. The only sign is
the error's first stderr line in the transcript. Ask Claude to run `python -c 'print(1)'`
(uv-guard should block it) and to end a turn with a lint error in a `.py` file
(ruff-check should block the stop). If the transcript shows "ruff unavailable" instead,
ruff could not run in that repo. The exit status in that line names the cause:

- 127: `uv` is not on the hook's `PATH`.
- 1: the project does not sync.
- 2: ruff is not one of the project's dev dependencies, or its ruff config is bad.

Run this check from the `claude` CLI. In the CLI, the transcript shows the first stderr
line of a hook that exits 1 (`hooks.exit-codes`). The Desktop app does not show it. On
Claude Code 2.1.321 its transcript showed nothing after a Stop hook exited 1, but the
session log recorded the line (checked 2026-11-12). So in a Desktop session, look in the
logs: `grep -l 'ruff unavailable' ~/.claude/projects/*/*.jsonl` lists each session where
ruff-check could not run.

Optionally pair with a permission allowlist in the same file so the `uv` forms don't
prompt. The `uv run` rule holds in manual permission mode only: auto mode sets aside
broad allow rules for script runners such as `uv run`, so there that rule has no effect:

```json
{ "permissions": { "allow": ["Bash(uv run:*)", "Bash(uv add:*)", "Bash(uv sync:*)"] } }
```

Prefer `cp` over symlinking so a hook change can't silently alter every repo at once;
re-copy when you update a template here.

## Tests

`test_project_hooks.py` runs each template as Claude Code does: through its shebang,
with a hook payload on stdin. A stub `uv` stands in for uv and ruff, so the tests need
no network and no Python project. Each test runs twice: with the `bash` on the test's
`PATH`, and with `/bin/bash`, which is bash 3.2 on macOS. So the templates must stay
bash 3.2 compatible. Every test skips where `jq` is not installed. The tests that call
the stub `uv` also skip where `/usr/bin` or `/bin` holds a real `uv`. The `/bin/bash`
runs skip where there is no `/bin/bash`. Run the tests with the two commands under the
guard's **Tests** below, which run every test in this directory.

## Limitations (by design — tune per repo)

- **`uv-guard.sh` is a heuristic, not a shell parser.** It splits on `&& || ; | &`,
  but the `&` of a redirect (`2>&1`, `0<&3`, `&> log`) does not split. Then it checks
  each subcommand's command word. That is its first token after any of the shell
  keywords `then`, `do`, `else` and `elif`, any leading `VAR=value` assignments and the
  prefix words `time`, `env` and `command`. A word counts by its last path part with
  its backslashes removed, so `.venv/bin/python` and `\python` are `python`, and
  `/usr/bin/env` is `env`. A version suffix (`python3.13`, `python3.13t`) still
  matches. So `uv run python x.py`, `echo python`, `which python` and
  `command -v python` pass, while `python x.py`, `FOO=1 python x.py`, `time pytest -q`,
  `cat x | python -` and `for f in *; do pytest $f; done` are blocked. These can still
  slip through, which is acceptable for a guardrail:
  - an option of a prefix word: `env -i python x.py`, `time -p pytest`
  - another prefix command: `exec`, `nohup`, `nice`, `sudo`, `xargs`
  - a command after another shell keyword: `if python x.py; then …`, `while`, `until`, `!`
  - a quoted command word: `"python" x.py`
  - an assignment whose quoted value holds a space: `FOO="a b" python x.py`
  - a subshell, `$(…)` or backticks: `(python x.py)`
  - a `python` inside a quoted string: `bash -c "python x.py"`

  `DOCUMENTED_GAPS` in `test_project_hooks.py` pins this list. Drop the `pytest` branch
  if you run pytest outside uv anywhere.

  The split does not read quotes. So a separator inside a quoted string starts a new
  subcommand, and `echo "a; python x.py"` is blocked although it runs no Python. Add
  `no-uv-guard` to such a command to let it through. `DOCUMENTED_FALSE_POSITIVES` in
  `test_project_hooks.py` pins this case.
- **`ruff-fix.sh` is best-effort.** PostToolUse runs *after* the write and cannot undo
  it; if `uv run ruff` errors (e.g. the file isn't in a uv project) it silently no-ops.
  `ruff-check.sh` (Stop) is the backstop for anything `--fix` can't resolve.
- **Exit codes matter:** a hook blocks either by exiting 2, which feeds stderr to
  Claude, or by printing a JSON `permissionDecision: "deny"` (as `readonly-agent-guard.py`
  below does); any other non-zero exit, such as 1, just logs and lets the call through,
  unless the hook sets `"onFailure": "block"` (2.1.295+), which makes it act as exit 2
  does on that event, though not on `Stop`. A shell-form `PreToolUse` or
  `PermissionRequest` command hook on Windows without Git Bash (2.1.299+) also blocks
  when it fails, whether or not it sets `shell` to powershell (2.1.309+), while an
  exec-form hook still fails open. An exit
  other than 0 or 2 that prints schema-valid JSON is decided by that JSON instead,
  except on a hook whose failure blocks (`onFailure: "block"` or that Windows case): there
  any exit other than 0 or 2 is a failure even with JSON that allows the action, so
  return JSON decisions with exit 0. `uv-guard.sh` blocks with exit 2. `ruff-check.sh`
  prints a JSON block decision with exit 0, because exit 2 with stderr that says a file
  is missing is a non-blocking error, and ruff's output can say that.
  `ruff-fix.sh` never blocks. When ruff cannot run, `ruff-check.sh` exits 1, so it reports
  the failure and does not block.

# Agent contract hooks

## `readonly-agent-guard.py`

`PreToolUse` (`Bash`). Five agents declare a read-only contract — `code-reviewer`,
`task-reviewer`, `security-auditor`, `Explore`, `test-runner`. Half of it is already
mechanical: their `tools:` frontmatter has no `Write` or `Edit`. The other half was
enforced by nothing, and `git checkout`, `git stash`, `git reset`, and `sed -i` are
all reachable through the `Bash` tool they legitimately need. The damage lands on the
*caller's* uncommitted work — a reviewer that runs `git checkout <base>` to compare
destroys state the controller was mid-way through building. This hook closes that
half.

Design and rationale: `specs/completed/readonly-agent-guard.md`.

**Install — globally, and by symlink.** Both are deliberate departures from the rules
in the category above:

```bash
mkdir -p ~/.claude/hooks
ln -s ~/Projects/agent-skills/hooks/readonly-agent-guard.py \
      ~/.claude/hooks/readonly-agent-guard.py
```

then in `~/.claude/settings.json`:

```json
{ "hooks": { "PreToolUse": [ { "matcher": "Bash", "hooks": [
  { "type": "command", "command": "\"$HOME\"/.claude/hooks/readonly-agent-guard.py" } ] } ] } }
```

Then trigger it once: run `./hooks/probe-readonly-guard.sh` (Gate B under **Tests**
below), which dispatches a guarded agent against the installed hook. A wrong path or a
missing execute bit fails open, so without this step a broken install looks like a
working one.

Global is safe here in a way the ruff/uv hooks are not: the guard's first act is to
check the payload's `agent_type`, and it exits 0 immediately unless that names one of
the five. It never fires in the main session, in a non-Python repo, or for `debugger`,
`docs-writer`, or any built-in agent. `$CLAUDE_PROJECT_DIR` is unusable — it resolves
per-project, and this hook has one install. Symlinked rather than copied because the
guard must not drift from the agent files it enforces, which are themselves symlinked
from this repo.

Python rather than bash, against this directory's convention: it tokenizes quoted
commands properly, reading words exactly as `shlex`'s posix mode does while keeping the
quoting `shlex` drops (narrowing the "heuristic, not a shell parser" gap below), it
drops the `jq` dependency for a hook that now runs in every project, and the tests can
import the classifier directly. It runs under whatever `python3` is first on the `PATH`
Claude Code hands its hooks, which need not be your shell's: an app launched from the
Dock can inherit launchd's `/usr/bin:/bin:/usr/sbin:/sbin`, where `python3` is macOS's
system Python 3.9. So the source stays 3.9-compatible.

**Tests.** Gate A is `test_readonly_agent_guard.py`, run both ways:

```bash
cd hooks && uv run --with pytest python -m pytest -q \
  && uv run --python /usr/bin/python3 --with pytest python -m pytest -q
```

The 3.9 floor is checked on purpose, not by `PATH` order. Under `uv run` the shebang
resolves to uv's pinned interpreter, so a plain shebang run never reliably reached 3.9.
Instead each contract test runs twice through the script's own shebang: once on the
test's `PATH`, once on launchd's. The launchd run skips where that `python3` is missing
or is not 3.9 (`pytest -rs` prints the reason). It catches 3.10-only *syntax* anywhere
in the guard, but a 3.10-only *runtime* API (`zip(strict=)`, `isinstance(x, A | B)`)
only on a classifier branch some contract payload reaches. The second command runs the
whole suite, unit tests included, under `/usr/bin/python3`, so that API fails there on
any branch.

Gate B is `probe-readonly-guard.sh`, a live check against the installed binary — Gate A
can pass perfectly against a hook Claude Code never invokes. Three things that probe
learned the hard way, all now baked into the script:

- **Assert on the raw `--output-format stream-json` events, not the agent's final
  message.** A denied agent relays the constraint to its controller **in its own
  words**, paraphrasing the marker away.
- **Do not probe with a real mutator.** A guarded agent refuses `git stash` on its own
  prose contract before Bash is ever invoked, so the hook never fires and the probe
  measures nothing. (That the prose already stops the blatant cases is the point: the
  hook's value is the *non-obvious* ones, like a reviewer running `git checkout <base>`
  to compare.) Both deny probes use commands an agent has no contract reason to refuse.
- **"Read-only command passed" is not a liveness check.** Marker-absent also holds when
  the hook never ran at all. Check 2 (`git fetch`, denied by design under D7 and
  violating no clause of the prose contract) is the assertion that proves the hook is
  live.

## Limitations (by design)

**This is a guardrail against an agent drifting off contract, not a sandbox.** The real
containment is the `tools:` frontmatter denying `Write`/`Edit` outright, plus the
permission system. Each subcommand is classified by its command word, taken by its
basename (`/bin/rm` is `rm`) and found past redirections, assignments (`X=1`), leading
keywords (`!`, `if`, `then`, `do`, `coproc`, `noglob`, zsh's `-` modifier, …) and the
prefix utilities `env`, `command`, `exec`, `time`, `nohup` and `nice` with their
options, read as getopt reads them: short options clustered or apart, a value attached
or in the next word, and GNU long options by any unambiguous prefix (`--ch /tmp` is
`--chdir /tmp`). env's `-S`/`--split-string` fails closed in every spelling: env
re-splits its value into its own arguments in a syntax of its own, which the guard does
not read. Some words may lead the command or be the command, and the guard reads each
such word both ways. A denial either way stands. These words are a leading `{`, a
leading `[[ … ]]` test, a word that contains `=` (an assignment that the guard does not
recognise, or an operand of `env`), and a word that begins with `=` (zsh's `=cmd` path
expansion). The guard also reads a group glued to a word, such as `git(.)`, both as the
group and as that word. Subshells, brace groups, `$(…)` and `<(…)` are classified as commands of
their own. A quoted or escaped word is a word, never syntax: `git branch ')' -D feature`
deletes a branch. A redirection leaves with its target and with the file descriptor zsh
reads for it: one unquoted digit touching the operator (`2>&1`), or a `{name}` before it
(`exec {fd}>f`). Any other word before a redirection is an argument: `git branch 5 >f`
creates branch `5`. A `{name}` descriptor is an ASCII identifier only, as zsh reads it
in the C locale the Bash tool runs under. A process substitution `<(…)` / `>(…)` is one
word, a path, never a redirection, so a digit or `{name}` touching it is part of that
word (`2<(true)` is one argument). A numeric glob `<1-5>` is one word too, and an
operator glued to one ends before it, since zsh has no `><` or `<<<<`: in `git ><1-1>
stash` the glob is the target of `>`, and `stash` is the verb. zsh takes `<<<` and `<<`
from a run of `<` first, so only a `<` left alone opens a glob (`<<<1-1>` is a
herestring of `1-1`), and a glob ends at its first `>`, so `<1->>><1->` is two globs
around a `>>`. An unquoted `$(…)`, a glob group `(…)` or a numeric glob where git or
`sed` takes a value or a verb, which zsh can split or expand into any number of words,
fails closed; quoting keeps a substitution one word (`git -C "$(pwd)" log`). Other globs
(`*`, `?`, `[…]`) are read as the literal word.

The guard checks git configuration and the environment that git reads against
allowlists. Each list is a constant in the guard. For the forms below, it denies a key or
a name that no list holds. It also denies a listed one with a value that its list does
not allow. The reason names the key or the variable and points to this file. Add an
entry only from evidence that an agent ran a read-only command that needs it.

- **`-c` and `--config-env` keys**, in the two-word form and in the `=` form.
  `GIT_CONFIG_KEYS` holds the keys allowed with any value. `GIT_CONFIG_PROGRAM_VALUES`
  holds the keys whose value names a program, such as `core.pager`, each with the only
  values allowed (`core.pager=cat`). A program-taking key with no `=` means boolean
  true, and it matches no listed value. Section and name match in any case, as git reads
  them. A subsection keeps its case. `--config-env` takes its value from an environment
  variable. The guard cannot see that value, so it always denies a program-taking key
  there.
- **`--exec-path=<dir>`** sets the directory that git starts its helper programs from,
  so the guard denies it. Bare `--exec-path` only prints that directory, and stays
  allowed.
- **Assignments before git**, plain or as the operands of `env`. `GIT_ENV_NAMES` holds
  the names allowed with any value. `GIT_ENV_PROGRAM_VALUES` holds the names that name a
  program or point git at config, such as `GIT_PAGER`, each with the only values allowed
  (`GIT_PAGER=cat`). `GIT_ENV_NAMES` also holds `TZ` and the locale names (`LANG`,
  `LANGUAGE`, `LC_ALL` and the POSIX `LC_*` categories). The owner allowed the locale
  names without a sighting, because they change only the language and the character
  handling of git's output. A `+=` never matches a listed value. The guard denies any other
  name, `GIT_EXEC_PATH` among them, even a harmless one that no list holds.
- **Lasting assignments.** The guard checks these whether or not git follows. They are a
  standalone assignment, an `env` operand with no command, and an assignment among the
  arguments of `export`, `typeset`, `declare`, `local`, `readonly` or `integer`
  (`DECLARATION_COMMANDS`). A standalone or declared assignment can set the variable for
  every later git command in the call. The guard checks one only when its name starts
  with `GIT_` or is in `GIT_READ_NAMES` (`PAGER`, `EDITOR`, `VISUAL`, `HOME` and
  `XDG_CONFIG_HOME`). It uses the same two lists as for assignments before git. It does
  not read other names.

Not caught:

- A command run by any other utility: `xargs rm`, `find . -exec rm {} \;`, and
  `find . -delete`, or read from what a command prints: `source <(echo rm x)`, and
  zsh's `source =(echo rm x)`.
- Mutators inside a quoted string, which is one word: `"$(git commit)"`, `eval '…'`,
  `sh -c "..."`, `python -c "..."`, `perl -e`. (A quoted word made only
  of punctuation is also read as the syntax it spells, the way `eval` hands it back to
  the shell, so `eval echo \; rm x` is denied.)
- Command substitution in backticks. The tokenizer, like `shlex`, takes a backtick for
  an ordinary character, so `` echo `rm x` `` reads as the words `echo`, `` `rm `` and
  `` x` ``, and none of them is a denied command. `$(…)` is read as a command.
- A command word the shell produces by expansion (`c=rm; $c x`, `$(which rm) x`) or by
  gluing to a brace (zsh runs `{rm x;}`).
- A line that needs the flat reading for one construct and the nested reading for
  another. Each of the eight readings below applies to the whole line, so no single
  reading catches both. A brace group or a `[[ … ]]` test that leads a subcommand does
  not hide the command after it, because the guard also reads past it (see above).
- A program named by configuration that a repository or a file holds: `.git/config`, the
  global and system config files, and `.gitattributes`. A read-only git verb reads them,
  and the guard does not. The guard also allows the options and variables that point git
  at another repository, whose config git then reads: `-C`, `--git-dir`, `--work-tree`,
  `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and `GIT_COMMON_DIR`.
- Anything reached through an alias, a function defined elsewhere, or a wrapper script.
- marimo-pair's `bash …/execute-code.sh`. marimo-pair lets an agent drive a live marimo
  notebook, and this script can create, edit and run its cells. The guard accepts this
  gap, because no read-only agent has a reason to drive a live notebook. It adds no rule
  for it.

Known false positives, accepted rather than widened:

- **Multi-line commands are read across lines only where the quoting is certain.**
  A quoted string may span lines, so a multi-line `python -c "..."` is classified
  by its leading token. A misread quote would join a later command into a word and
  hide it, so three rules deny instead of guessing:
  - A command containing `$(`, a backtick, `$'`, `${`, `$[`, `((`, `<<`, or a
    backslash-newline is split at every newline, as before multi-line support. The
    first seven carry nested quoting that the tokenizer, like `shlex`, cannot follow,
    and the shell joins continued lines in and out of quotes. So a quote spanning
    lines there fails closed, and so does every backslash-continued command (the line
    ending in `\` does not tokenize), and heredoc bodies are read as shell, line by
    line.
  - Comments are tokenized, never stripped. Where a `#` starts one depends on the
    shell and the context (zsh glob qualifiers, arithmetic, `${…}`), and a wrong
    guess either hides live code or lets a comment's apostrophe open a quote. So a
    quote spanning lines after an unquoted `#` on the same line fails closed, and a
    `# what's changed` line above a multi-line command is denied.
  - Every physical line is also classified alone, the pre-multi-line way. That is
    the backstop against a misread the first two rules miss, and its cost is a
    line inside a quoted script that begins with a denied word (`rm = 5`).

- **A heredoc line that starts with `git` or `sed` glued to a parenthesis can be
  denied.** The guard reads such a line as shell. It denies the line when the words after
  the group form a denied git command or an in-place `sed`, as in `git(.) stash`. The
  guard reads the glued word as the command too (see the next bullet). The flat reading
  already denies such a line for every other denied command, so a Python line that calls
  `rm(path)` is not new.

- **Every command is read eight ways, each reading applied to the whole line, and a
  denial in any of them stands.** Three things take a parser to tell apart, so each is
  read both ways. (Because a reading spans the whole line, a line that mixes a construct
  needing one reading with a construct needing another is caught by none — see the
  mixed-reading gap under "Not caught".)
  - Parentheses nest, or end the command. Nested, a group is a command of its own and
    the command around it continues after it (`$(…)`, `<(…)`, zsh's `*(.)`); flat, a
    parenthesis ends the command, as a case pattern or `f()` does before the command
    that follows it. So a parenthesized word that is not a command is classified as
    one: a case pattern `(rm)`, an array `(rm mv)`, or a comment's `# (rm x)`. A word
    glued to a group is part of one word, as zsh reads it, so a `<(…)` process
    substitution is a single path and a heredoc line such as `print(git(x))` is not
    split into a `git` command. The guard also reads the word glued before a group as the
    command, with the words after the group. zsh makes `git(.)` the word `git` when
    `BARE_GLOB_QUAL` is on and a file named `git` is present. So `git(.) stash` is
    denied. `print(git(x))` still passes, because `git` alone only prints usage. A group
    where git expects its verb fails closed, since zsh globs `git (stash)` into
    `git stash` when a file named `stash` exists.
  - `{` and `]]` end the command, as where a command could start (`{ rm x; }`,
    `if [[ -n a ]] rm x`), or are words, as among arguments (`git branch {`). So the
    word after one is classified as a command: `echo { rm x` is denied.
  - Quoting is kept, or ignored. Kept, a quoted word is only a word, as zsh reads it,
    and a `!` glued after `>` or `&` joins the operator as zsh lexes it: `>!` and `>>!`
    clobber, `&!` disowns. The `!` joins from a partly quoted word too (`&!"rm" x` runs
    `rm`), and so from a wholly quoted one, which zsh leaves a word: `&"!rm" x` is
    denied. A quoted `!` alone stays a word, since zsh takes it as the target (`>"!" rm
    x` runs `rm`). Ignored, a quoted word made only of punctuation is the syntax it
    spells, as `eval` reads it and as every command was read before quoting was kept,
    and that `!` stays a word, as bash reads it. So `echo ';' rm x` is denied, and so is
    `git --namespace '>' log`, where `'>'` reads as a redirection that takes `log` with
    it, and so is `>! rm x`, which zsh runs as `x` with its output in a file `rm`.

- **`time -p rm x` is denied**, though zsh's `time` is a reserved word that takes no
  options: it runs a command named `-p` and never reaches `rm`. Options after `time` are
  skipped as they are after `env` and `nice`, since `/usr/bin/time -p` and bash's
  `time -p` do run the command.
- **A word at the start of a command that contains `=`, begins with `=`, or is `{` or
  `[[` is read both as a prefix and as the command.** So the word after it is classified
  too, even where zsh runs the first word as the command, or where the line is heredoc
  text: an AsciiDoc heading `== rm and mv ==` in a heredoc is denied.
- **A subcommand with more than 64 places where its command may start is denied.** Each
  such place is a word that the guard reads both ways (see above). A long run of them
  would make the walk slow, and a hook that times out lets the call go on. No subcommand
  in the 150,024 commands that this was checked against had more than 13.
- **`env -S` is denied in every spelling**, even when the command it runs is read-only.
  env re-splits that value in a syntax of its own (quotes, `#` comments, `\c`,
  `${VAR}`), so its value can be the command, part of it, or nothing at all; reading it
  either way let a command past in review.
- **An unquoted `$(…)`, glob group or numeric glob is denied where git takes a
  global-option value or a flag verb's argument, or anywhere in a `sed` command, even
  when it is read-only** (`git -C $(pwd) log`, `git branch --format $(cmd) x`, `sed -n
  $(cmd) f`), because zsh can split or expand it into several words and the guard
  cannot see which lands in the verb or value slot. Quoting keeps a substitution one
  word and is allowed: `git -C "$(pwd)" log`; and an unquoted substitution that only
  supplies a positional to a read-only verb still passes (`git log $(git merge-base a
  b)..b`).
- **Read-only git verbs missing from the allowlist are denied wherever they appear**, and
  with subshells, `$(…)`, `if` and assignments no longer hiding a command, that now
  includes the likes of `B=$(git symbolic-ref --short HEAD)`. Among them:
  `symbolic-ref`, `merge-tree`, `hash-object`, `diff-index`, `diff-files`, `show-ref`,
  `cherry`, `range-diff`, `show-branch`, `patch-id`, `check-ref-format`, and
  `filter-repo --version`. The allowlist fails closed on whatever it does not list.
  Widening it is a line per verb, but several of these also have forms that write
  (`symbolic-ref` with two arguments, `hash-object -w`).

- **`git config --global --list` is denied.** The allowlist carries exactly the five
  read-mode flags from the spec (`--get --get-all --get-regexp --list -l`); a scope
  flag is not one of them. Widening is a one-line change if it ever bites — in which
  case replace Gate B's check 3, which rides on this case. Gate B's *liveness* proof
  is check 2 (`git fetch`), which is independent of it.
- **`git fetch` and `git pull` are denied *deliberately*, not by fall-through.**
  `fetch` mutates no clause of the quoted contract, but a fetch part-way through a
  review silently changes what a later `git diff origin/main...` shows — the artifact
  moves while it is being reviewed. In both review paths the controller prepares the
  diff before dispatching, so the reviewer seat has no occasion to fetch. Do not "fix"
  this as an oversight; if a real case appears, flipping it is one line.
- **An unlisted `-c` key or assignment before git is denied**, even when the command is
  read-only: `git -c foo.bar=1 log` and `FOO=1 git log`. So is a program-taking key or
  name with a value that its list does not allow. When agents run a read-only command
  that needs the entry, add it to the list in the guard.
- **A lasting assignment of a name git reads is checked whether or not git follows.**
  The guard classifies each subcommand on its own, so it cannot tell whether a git
  command comes later in the call. A heredoc line, read as shell, can hold
  `export GIT_…=…`. The guard denies it when its name is in no list or its list does
  not allow the value. So is `export HOME=…` in test setup, unless the lists hold that
  value. `export PATH=…` is not read.

Consciously **not** blocked, because the heuristic cannot separate a `/tmp` write from
a repo write without real path analysis: `>` and `>>` redirection, `tee`, `mkdir`,
`touch`, `chmod`, `cp`, `dd`, `ln`. Each has ordinary read-only-workflow uses
(paginating output to a temp file, creating a scratch directory).

**No escape hatch.** `uv-guard.sh` honours a `no-uv-guard` string because the party it
constrains is you. Here the constrained party is the agent being denied, and a
documented bypass string in the denial message would teach it the way through — making
the guard advisory, which is the state it exists to leave.

**Roster drift is a lint failure, not a silent gap.** `build/check_frontmatter.py`
imports `READONLY_AGENTS` from the guard and asserts it bidirectionally against the
`## Read-only contract` heading in `agents/*.md` — a sixth read-only agent cannot ship
unguarded, and a roster entry cannot outlive the agent it names. That heading is a
load-bearing marker, not a label; `debugger.md` and `docs-writer.md` keep a plain
`## Contract` because theirs are not read-only contracts.

## `dispatch-model-guard.py`

`PreToolUse` (`Agent`). The hook denies an agent dispatch that does not name a model,
because subagent-driven-development's Model Selection treats an omitted model as no tier
choice. An omitted model resolves in this order: the dispatch's `model`, the agent's pin,
`CLAUDE_CODE_SUBAGENT_MODEL`, then the session's model (usually the most expensive one).
`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` applies the variable over all of them.
A call with a non-empty `model` passes. A call with no `model` (or an empty one) passes
only when its `subagent_type` is one of these:

- an agent in `PINNED_AGENTS`, the seven agents in `agents/` that set `model:`:
  `code-reviewer`, `debugger`, `docs-writer`, `Explore`, `security-auditor`,
  `task-reviewer` and `test-runner`;
- a built-in agent in `BUILTIN_PINNED` that pins its own model: `claude-code-guide`
  (plan 63's probe on Claude Code 2.1.304 saw it run on Haiku with no model passed);
- `fork`, which ignores `model`.

Every other type is denied, with a reason that starts with the `dispatch-model-guard:`
marker. That covers `general-purpose`, `Plan` and `statusline-setup` (all three ran on
the session model in the probe), a missing type (the guard reads it as
`general-purpose`), and plugin agents. The guard cannot tell when a pinned reviewer
needed escalating to a stronger model: that choice stays with the controller. Any
other tool, and a payload it cannot read (including a `tool_input` that is not an
object), passes untouched. A `subagent_type` that is not a string counts as missing.

**Limitation:** the exemption matches the agent type name only. A project-level agent
that shares a name with a pinned agent (for example `debugger`) but sets no `model:` is
exempted too, because a project agent outranks a user-level one.

**Install — globally, and by symlink**, for the reasons given for the read-only guard above:

```bash
ln -s ~/Projects/agent-skills/hooks/dispatch-model-guard.py \
      ~/.claude/hooks/dispatch-model-guard.py
```

then add to `~/.claude/settings.json`'s `hooks.PreToolUse` array:

```json
{ "matcher": "Agent", "hooks": [
  { "type": "command", "command": "\"$HOME\"/.claude/hooks/dispatch-model-guard.py" } ] }
```

Then trigger it once: from an empty directory, ask `claude -p` to dispatch a
`general-purpose` subagent without a model, and check the stream for the
`dispatch-model-guard:` marker. A wrong path or a missing execute bit fails open.

**Roster drift is a lint failure.** `build/check_frontmatter.py` imports
`PINNED_AGENTS` and asserts it in both directions against the frontmatter `name` of
every `agents/*.md` that sets `model:`. `BUILTIN_PINNED` is kept apart because no agent
file backs it. The drift tool's `agent-payload` probe rechecks it (see **Probe log** below).

**Tests.** `test_dispatch_model_guard.py` drives the script as a subprocess.
Every allow-path test asserts the return code, because a crashed `PreToolUse` hook
exits 1 and fails open. The two commands under the read-only guard's **Tests** run it
under the dev Python and under `/usr/bin/python3` (3.9), since the hook keeps the same 3.9 floor.

## Probe log

`readonly-agent-guard.py` depends on Claude Code putting the dispatched agent's
name in the `PreToolUse` payload. `dispatch-model-guard.py` depends on the payload of
an agent dispatch and on the model each built-in agent runs on. These are
version-sensitive API surface, so they are probed rather than assumed — re-run the
probes after a binary update.

| date | Claude Code | finding |
|---|---|---|
| 2026-09-03 | 2.1.259 | `agent_type` arrives **top-level** on `PreToolUse(Bash)` payloads and is **absent** for main-session calls. Confirmed on the production path (an Agent-tool dispatch of `Explore`), which additionally carries a per-dispatch `agent_id`. The `claude -p --agent <name>` route populates `agent_type` too, without `agent_id` — so Gate B can use it. |
| 2026-10-21 | 2.1.304 | An agent dispatch reaches `PreToolUse` with `tool_name` `Agent`. Its type is at `tool_input.subagent_type` and its model at `tool_input.model`. An unset model is **absent**, not empty. A call made inside a subagent also carries `agent_id` and `agent_type`. With no model passed, the built-in `claude-code-guide` ran on Haiku (`claude-haiku-5-5`), and `general-purpose`, `Plan` and `statusline-setup` ran on the session model. Plan 63 Task 6 recorded this with a logging hook on `claude -p`. |

Two mechanics worth keeping with the row:

- `--allowedTools <tools...>` is **variadic**, so it swallows the positional
  prompt. Put the prompt first: `claude '<prompt>' -p --allowedTools "Bash"`.
- `claude -p` waits on stdin when it is a pipe; redirect `< /dev/null` in scripts.

The recorded payloads are frozen as `RECORDED_PAYLOAD` and
`RECORDED_MAIN_SESSION_PAYLOAD` in `test_readonly_agent_guard.py`;
`probe-readonly-guard.sh` re-checks the live behaviour end to end. The drift
tool's `guard-liveness` probe runs that script (`build/cc_guide/cli.py probes`)
and logs each run in `build/cc_guide/PROBES.md`; this table keeps the payload
findings.

The `agent-payload` probe re-checks the 2026-10-21 row. Two logging `PreToolUse`
hooks record each dispatch's payload: one matches every tool, and one matches
`Agent` as the install above does. In the same run, the probe also dispatches
`general-purpose` with `model: haiku`. It compares the model that `claude-code-guide`
is served with the model that this control is served. It fails when the tool's
name, the matcher, the model field or a pin in `BUILTIN_PINNED` changes.
