# Optional Codex checks for a Python project

Choose each example separately in the project you want to protect. This
library leaves them off. Installation copies none of them. Use a disposable
checkout to try the examples first.

## Choose guidance

* Merge selected lines from `python-project.md` into the project's root
  `AGENTS.md` after making clean-code and clean-coder available. Start fresh
  sessions at the root and in a child directory. Ask which instructions
  apply to a Python review in each. Project instructions follow the path
  from the root to the startup directory. Editing a file deeper in the tree
  does not trigger a new instruction lookup.
* For standing prose guidance across projects, make write-with-asd-ste100
  available and merge `user-prose.md` into your user instructions (normally
  `~/.codex/AGENTS.md`). Check the effective instructions in a fresh session.

## Try the checks

1. Review `checks.py` and copy it to the project's `.codex/checks.py`.
   Keep a real copy there because the resolved script path determines the
   project root. Check that python3 (3.10+) and uv are on the handler's PATH.
   For Stop, include Ruff in the project's development dependencies and
   sync the environment beforehand. From the project root, verify
   `uv run --offline --no-sync ruff --version` and run
   `uv run --offline --no-sync ruff check --no-fix --output-format=json .`.
2. From that root, try the following synthetic events. Expect a denial with
   a uv suggestion, then silence for a clean tree or a block with diagnostics
   for lint findings. Set the boolean to true and expect silence even with
   a finding.

   ```sh
   echo '{"hook_event_name":"PreToolUse","cwd":".","tool_name":"Bash","tool_input":{"command":"python example.py"}}' | python3 .codex/checks.py pre
   echo '{"hook_event_name":"Stop","cwd":".","stop_hook_active":false}' | python3 .codex/checks.py stop
   ```

3. Inspect existing user and project hooks, inline config and plugins for
   duplicates. Merge only the selected entries from `hooks.json` into the
   project's `.codex/hooks.json`. Replace each sample path with the absolute
   script path, shell-quoted as one argument. For unusual paths, use Python's
   `shlex.quote` then JSON-encode the whole command. Keep the mode outside
   the path quotes.
4. In the local CLI, review project trust and open `/hooks`. Inspect the
   source, matcher and exact command before trusting either handler. Repeat
   after edits, including a manual review of the script even if the command
   text stayed the same. Changed definitions can need renewed trust. In a
   fresh session, check event history for a harmless bare `python --version`
   attempt and a Stop with a known lint finding. If the model avoided the
   command, denial remains untested.

## Limits and removal

The Bash check uses a command-word heuristic. Quoted separators can cause
false matches, wrappers can hide commands and `pip install` matches even
inside quoted text. The literal `no-uv-guard` anywhere opts out. Treat
suggestions as untrusted text. Review them before use.

Stop checks the whole project once per turn and can request one continuation.
Run lint again yourself after a fix. A clean result requires exit 0 and an
empty JSON array on stdout. Any other output on exit 0 makes the check
unavailable. A block requires exit 1, a nonempty
JSON list of Ruff findings with locations, codes and messages on stdout,
and a successful version probe. Exit 1 with missing or malformed findings,
a failed probe, bad configuration or a missing executable means lint is
unavailable. A failed or skipped hook
can let work proceed. Keep independent Git and CI checks. Format explicitly.
These examples provide no dispatch or read-only guard, Claude tools, PR
approval, merge authority or settings changes.

To remove, disable the handlers in `/hooks`, remove just their entries,
then remove your script copy and any guidance lines you added. Restart and
check `/hooks` and the effective instructions again.
