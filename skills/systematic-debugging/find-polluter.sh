#!/usr/bin/env bash
# Sequential search to find which test creates unwanted files/state
# Usage: ./find-polluter.sh <file_or_dir_to_check> <test_pattern>
# Example: ./find-polluter.sh 'packages/core/.git' '*/test_*.py'
#
# Test runner: defaults to `pytest`. Override with the TEST_CMD env var for
# another stack — the matched test file is appended as the final argument:
#   TEST_CMD=pytest        ./find-polluter.sh 'packages/core/.git' '*/test_*.py'   # default
#   TEST_CMD='npm test'    ./find-polluter.sh 'packages/core/.git' 'src/**/*.test.ts'
#   TEST_CMD='go test'     ./find-polluter.sh 'packages/core/.git' '*_test.go'
#
# The pattern is matched with find -path from the current directory, with or
# without a leading ./. Each '**/' may also match no directory, but with
# several only the all-or-none variants are tried: run mixed ones separately.
#
# Custom runners must return nonzero for empty, invalid or failed runs.
# Exit 0 for all clean, 1 for a new marker after a successful run,
# 2 for usage or inconclusive results, 3 for a marker before a run.

set -o pipefail
# Shell diagnostics (including signals and launch failures) can include paths.
exec 2>/dev/null

if [ "$#" -ne 2 ] || [ -z "$1" ] || [ -z "$2" ]; then
  echo "Usage: find-polluter.sh <marker> <test_pattern>"
  exit 2
fi

POLLUTION_CHECK="$1"
TEST_PATTERN="$2"
TEST_CMD="${TEST_CMD:-pytest}"
# Simple whitespace-separated words, without shell evaluation or globbing.
if [[ "$TEST_CMD" == *$'\n'* ]] || ! read -r -a RUNNER <<< "$TEST_CMD" || [ "${#RUNNER[@]}" -eq 0 ]; then
  echo "Invalid test command"
  exit 2
fi
LABEL=custom
if [ "$TEST_CMD" = pytest ]; then LABEL=pytest; fi
for ARG in "${RUNNER[@]:1}"; do LABEL="$LABEL [redacted]"; done

# Get list of test files (find . emits ./-prefixed paths, so accept the
# pattern written with or without a leading ./)
TEST_PATTERN="${TEST_PATTERN#./}"
# find -path can't match '**/' against zero directory levels, so a pattern
# like src/**/*.test.ts would skip src/top.test.ts; also try the pattern
# with '**/' collapsed to cover files directly under the base directory.
# The bare pattern, as this script matched it before, stays a third
# alternative: a leading '*' still takes the '.', so '*/test_*.py' keeps
# finding a top-level ./test_x.py, which the ./ prefix alone would drop.
# An empty NUL record certifies that both discovery stages succeeded.
# Buffer every name before invoking a runner, even if find failed late.
TEST_FILES=()
COMPLETE=false
while IFS= read -r -d '' TEST_FILE; do
  if [ -z "$TEST_FILE" ]; then
    COMPLETE=true
    break
  fi
  TEST_FILES+=("$TEST_FILE")
done < <(
  find . \( -path "./$TEST_PATTERN" -o -path "./${TEST_PATTERN//\*\*\//}" -o -path "$TEST_PATTERN" \) -print0 |
    LC_ALL=C sort -z && printf '\0'
)
if [ "$COMPLETE" != true ]; then
  echo "Test discovery failed"
  exit 2
fi

TOTAL=${#TEST_FILES[@]}
echo "Found $TOTAL test files"
if [ "$TOTAL" -eq 0 ]; then
  echo "No test files match that pattern, so no test ran."
  exit 2
fi

marker_present() {
  [ -e "$POLLUTION_CHECK" ] || [ -L "$POLLUTION_CHECK" ]
}

COUNT=0
for TEST_FILE in "${TEST_FILES[@]}"; do
  COUNT=$((COUNT + 1))
  if marker_present; then
    if [ "$COUNT" -eq 1 ]; then
      echo "Marker already exists. Confirm it is leftover pollution before you remove it."
    else
      echo "Marker appeared between tests before test #$COUNT."
    fi
    exit 3
  fi

  # Isolate even a shell builtin from the diagnostic's state and streams.
  ( "${RUNNER[@]}" "$TEST_FILE" ) </dev/null >/dev/null
  STATUS=$?
  MARKER=absent
  if marker_present; then MARKER=present; fi
  echo "[$COUNT/$TOTAL] $LABEL test #$COUNT marker $MARKER exit $STATUS"
  if [ "$STATUS" -ne 0 ]; then
    if [ "$STATUS" -eq 126 ] || [ "$STATUS" -eq 127 ]; then
      echo "The test command could not start or returned a launch error."
    fi
    echo "Inconclusive run"
    exit 2
  fi
  if [ "$MARKER" = present ]; then
    echo "FOUND POLLUTER: test #$COUNT"
    exit 1
  fi
done

echo "No polluter found - all tests clean!"
