#!/usr/bin/env bash
# Advisory skill scan: runs the Cisco skill-scanner on skills/ with its static analyzers only.
# .github/workflows/skill-scan.yml runs it. It is not a commit lint, so no commit downloads the scanner.
# Arguments go to the scanner after the fixed ones, for example: bash build/skill_scan.sh --format summary
# The static-only rule and the pin's one place: build/CLAUDE.md. The choice of scanner: plan 118, Q3.
set -euo pipefail
SCANNER_VERSION=2.3.2
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# The interpreter comes from .python-version, the repo's one pin, which build/versions.py writes.
python_pin="$(cat .python-version)"
# uv tool run ignores a project's uv.toml, so this run names it with a config-file flag. Its freeze date
# then bounds the scanner's dependencies too, litellm included. Without it a run resolves them with no date.
exec uv tool run --config-file uv.toml --python "${python_pin}" --from "cisco-ai-skill-scanner==${SCANNER_VERSION}" skill-scanner scan-all skills --recursive --policy balanced --fail-on-severity high "$@"
