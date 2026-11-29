#!/bin/bash
# Run decision-only reps for plan 120's reviewer micro-tests (and the kit's isolation probe).
# Usage: run_reps.sh <prompt-file> <out-dir> <first-rep> <last-rep> <model> [<budget>]
# <budget> is the per-rep --max-budget-usd cap, 1.00 when omitted.
#
# A copy of plan 120's SDD kit runner (../sdd-kit/run_reps.sh), which has plan 97's isolation and
# plan 100's per-rep HOME and meets plan 120's Global Constraints (D3). Only three things differ:
# the default budget, the /tmp prefix (review120-rep-) and the scratch root (plan120/review).
# - Each rep gets its own new directory under /tmp: <run>/home is its HOME, <run>/home/tmp its
#   TMPDIR, and <run>/work, empty, its working directory. The script refuses when <run>/work is
#   inside a git repository. The rep's HOME holds only a link to ~/Library/Keychains, which the
#   login needs (plan 100's pattern). A per-rep HOME also keeps the rep off the peer-session list.
# - `env -i` passes only HOME, USER, LOGNAME, PATH (system dirs only), SHELL, TMPDIR and LANG,
#   plus CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1 and CLAUDE_CODE_DISABLE_AUTO_MEMORY=1.
# - Flags: --tools "" --strict-mcp-config --setting-sources "" --disable-slash-commands
#   --no-session-persistence --output-format json --max-budget-usd, and
#   --settings '{"syncClaudeAiSkills": false}' (a redirected HOME otherwise downloads the
#   account's claude.ai skills mid-run).
# - The raw JSON goes to ~/.cache/agent-skills/scratch/plan120/review/<out-dir's parent>/<out-dir>/,
#   outside the repository. scrub_rep.py writes the kept copy into <out-dir>: it records the
#   VOID flags, then drops origin, session_id, uuid and credential_expires_at at any depth and
#   writes the home, run and identity forms as tokens. The run directory is deleted afterwards.
# The first rep runs alone and writes the prompt cache; the others then run together.
set -u
FLAGS=()
CLAUDE_BIN="$(command -v claude)" || { echo "refusing: no claude on PATH"; exit 2; }
[ "$#" -ge 5 ] && [ "$#" -le 6 ] || { echo "usage: run_reps.sh <prompt-file> <out-dir> <first-rep> <last-rep> <model> [<budget>]"; exit 2; }
KIT="$(cd "$(dirname "$0")" && pwd)" || exit 2
[ -f "$1" ] || { echo "refusing: no prompt file $1"; exit 2; }
PROMPT="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")" || exit 2
OUT="$(mkdir -p "$2" && cd "$2" && pwd)" || exit 2
FIRST="$3"
LAST="$4"
MODEL="$5"
BUDGET="${6:-1.00}"
REAL_HOME="$HOME"
SCRATCH="$REAL_HOME/.cache/agent-skills/scratch/plan120/review/$(basename "$(dirname "$OUT")")/$(basename "$OUT")"
for n in "$FIRST" "$LAST"; do
  case "$n" in
    '' | *[!0-9]*) echo "refusing: first-rep and last-rep must be positive integers"; exit 2 ;;
  esac
done
[ "$FIRST" -ge 1 ] && [ "$FIRST" -le "$LAST" ] || { echo "refusing: need 1 <= first-rep <= last-rep"; exit 2; }
mkdir -p "$SCRATCH" || exit 2
i="$FIRST"
while [ "$i" -le "$LAST" ]; do
  [ -e "$OUT/rep$i.json" ] && { echo "refusing: $OUT/rep$i.json exists"; exit 2; }
  [ -e "$SCRATCH/rep$i.json" ] && { echo "refusing: $SCRATCH/rep$i.json exists"; exit 2; }
  i=$((i + 1))
done
# rep returns the status of its `claude` run, or 2 for a kit error.
rep() {
  local run status
  run="$(mktemp -d /tmp/review120-rep-XXXXXX)" || return 2
  run="$(cd "$run" && pwd -P)" || return 2
  mkdir -p "$run/home/tmp" "$run/home/Library" "$run/work" || return 2
  ln -s "$REAL_HOME/Library/Keychains" "$run/home/Library/Keychains" || return 2
  (
    cd "$run/work" || exit 2
    git rev-parse --show-toplevel > /dev/null 2>&1 && { echo "refusing: $run/work is inside a git repository"; exit 2; }
    env -i HOME="$run/home" USER="${USER:-$(id -un)}" LOGNAME="${LOGNAME:-$(id -un)}" \
      PATH=/usr/bin:/bin:/usr/sbin:/sbin SHELL=/bin/zsh TMPDIR="$run/home/tmp" LANG="${LANG:-en_US.UTF-8}" \
      CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1 CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 \
      "$CLAUDE_BIN" -p --model "$MODEL" --tools "" --strict-mcp-config --setting-sources "" --disable-slash-commands \
      --no-session-persistence --output-format json --max-budget-usd "$BUDGET" \
      --settings '{"syncClaudeAiSkills": false}' \
      ${FLAGS[@]+"${FLAGS[@]}"} < "$PROMPT" > "$SCRATCH/rep$1.json" 2> "$SCRATCH/rep$1.err"
  )
  status=$?
  [ -s "$SCRATCH/rep$1.err" ] || rm -f "$SCRATCH/rep$1.err"
  (cd "$KIT" && uv run --no-project -q python scrub_rep.py "$SCRATCH/rep$1.json" "$OUT/rep$1.json" "$run") \
    || { echo "rep$1 kit error: the scrub step failed"; return 2; }
  rm -rf "$run"
  echo "rep$1 exit=$status"
  return "$status"
}
rep "$FIRST" || { echo "rep$FIRST failed, so the other reps did not run"; exit 1; }
pids=()
i=$((FIRST + 1))
while [ "$i" -le "$LAST" ]; do
  rep "$i" &
  pids+=("$!")
  i=$((i + 1))
done
failed=0
for pid in ${pids[@]+"${pids[@]}"}; do
  wait "$pid" || failed=$((failed + 1))
done
[ "$failed" -eq 0 ] || { echo "$failed rep(s) failed"; exit 1; }
