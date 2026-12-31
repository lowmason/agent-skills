#!/usr/bin/env bash
# Sequential search to find which test creates unwanted files/state
# Usage: ./find-polluter.sh <file_or_dir_to_check> <test_pattern>
# Example: ./find-polluter.sh 'packages/core/.git' '*/test_*.py'
#
# Test runner: defaults to pytest in the active python3 environment.
# Override with the TEST_CMD env var for another stack — the matched test file is appended as the final argument:
#   TEST_CMD=pytest        ./find-polluter.sh 'packages/core/.git' '*/test_*.py'   # default
#   TEST_CMD='npm test'    ./find-polluter.sh 'packages/core/.git' 'src/**/*.test.ts'
#   TEST_CMD='go test'     ./find-polluter.sh 'packages/core/.git' '*_test.go'
#
# The pattern is matched with find -path from the current directory, with or
# without a leading ./. Each '**/' may also match no directory, but with
# several only the all-or-none variants are tried: run mixed ones separately.
#
# All runners require python3 for marker checks. Only the literal pytest
# command uses the built-in execution check. Other commands are custom.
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

# Bash file predicates also return false for permission and traversal errors.
# lstat counts a dangling final symlink as present. Only ENOENT means absent.
check_marker() {
  MARKER=$(python3 -IS -c '
import os
import sys

try:
    os.lstat(sys.argv[1])
except FileNotFoundError:
    print("absent")
else:
    print("present")
' "$POLLUTION_CHECK") || MARKER=unknown
  case "$MARKER" in
    present|absent) ;;
    *) MARKER=unknown ;;
  esac
}

# Exit zero alone also covers collection-only, early exits and all skips.
# Keep the runner status separate from evidence of a completed test call.
# Only the fixed acknowledgement travels on fd 3. Discard both raw streams.
run_pytest() {
  python3 -c '
import sys

if sys.path[0] == "":
    sys.path.pop(0)  # Match the pytest console script, without cwd prepended.

import os
from pathlib import Path
import pytest

target = Path(sys.argv[1]).resolve()

class Evidence:
    ran = False
    interrupted = False
    finished = 0
    complete = False

    def pytest_keyboard_interrupt(self, excinfo):
        self.interrupted = True  # Includes pytest.exit(..., returncode=0).

    def pytest_runtest_logfinish(self, nodeid, location):
        self.finished += 1

    def pytest_sessionfinish(self, session, exitstatus):
        self.complete = exitstatus == 0 and self.finished == session.testscollected

    def pytest_runtest_makereport(self, item, call):
        if call.when == "call" and call.excinfo is None and item.path.resolve() == target:
            self.ran = True

evidence = Evidence()
status = pytest.main(sys.argv[1:], plugins=[evidence])
if evidence.ran and evidence.complete and not evidence.interrupted:
    os.write(3, b"ran")
sys.exit(status)
' "$@" 3>&1 >/dev/null
}

COUNT=0
for TEST_FILE in "${TEST_FILES[@]}"; do
  COUNT=$((COUNT + 1))
  check_marker
  if [ "$MARKER" = unknown ]; then
    echo "Inconclusive run: cannot check marker before test #$COUNT"
    exit 2
  fi
  if [ "$MARKER" = present ]; then
    if [ "$COUNT" -eq 1 ]; then
      echo "Marker already exists. Confirm it is leftover pollution before you remove it."
    else
      echo "Marker appeared between tests before test #$COUNT."
    fi
    exit 3
  fi

  # Isolate even a shell builtin from the diagnostic's state and streams.
  if [ "$LABEL" = pytest ]; then
    EXECUTION=$(run_pytest "$TEST_FILE" </dev/null)
    STATUS=$?
  else
    ( "${RUNNER[@]}" "$TEST_FILE" ) </dev/null >/dev/null
    STATUS=$?
    EXECUTION=ran  # Custom runners certify execution through their status.
  fi
  check_marker
  echo "[$COUNT/$TOTAL] $LABEL test #$COUNT marker $MARKER exit $STATUS"
  if [ "$STATUS" -ne 0 ] || [ "$EXECUTION" != ran ] || [ "$MARKER" = unknown ]; then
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
