#!/usr/bin/env bash
# Advisory skill scan: runs the Cisco skill-scanner on skills/ with its static analyzers only.
# .github/workflows/skill-scan.yml runs it. It is not a commit lint, so no commit downloads the scanner.
# Output and reporting options go to the scanner after the fixed ones, for example: bash build/skill_scan.sh --format summary
# The wrapper refuses every other option before it runs the scanner, so no caller can turn on a non-static analyzer.
# The static-only rule and the pin's one place: build/CLAUDE.md. The choice of scanner: plan 118, Q3.
set -euo pipefail
SCANNER_VERSION=2.3.2
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# Static analyzers only (plan 118, D4). The scanner's help has the argparse format, and argparse takes a unique
# prefix of a long option by default, so a list of banned options would miss spellings. This is a list of allowed
# options instead: the output and reporting options, and help. Each must match in full, alone or as name=value,
# and any other argument that starts with a dash is refused. That covers every analyzer, API-key and endpoint option.
for arg in "$@"; do
  case "${arg%%=*}" in
    --format|--output|--output-json|--output-sarif|--output-markdown|--output-html|--output-table) ;;
    --detailed|--render-markdown|--no-render-markdown|--compact|--verbose|--help|-h) ;;
    -*)
      printf 'skill_scan.sh: refused %s: only output and reporting options are allowed (static analyzers only)\n' "${arg}" >&2
      exit 2
      ;;
  esac
done
# Clear the variables that name a non-static analyzer's toggle, key or endpoint. In the pinned scanner each such
# analyzer also needs its flag, refused above, so this only keeps a later version from turning one on from
# the environment (build/CLAUDE.md). The prefixes cover names a later version adds.
for name in $(compgen -e); do
  case "${name}" in
    ENABLE_*|SKILL_SCANNER_*|VIRUSTOTAL_*|AI_DEFENSE_*|ANTHROPIC_API_KEY|GEMINI_API_KEY) unset "${name}" ;;
  esac
done
# The interpreter comes from .python-version, the repo's one pin, which build/versions.py writes.
python_pin="$(cat .python-version)"
# uv tool run ignores a project's uv.toml, so this run names it with a config-file flag. Its freeze date
# then bounds the scanner's dependencies too, litellm included. Without it a run resolves them with no date.
exec uv tool run --config-file uv.toml --python "${python_pin}" --from "cisco-ai-skill-scanner==${SCANNER_VERSION}" skill-scanner scan-all skills --recursive --policy balanced --fail-on-severity high "$@"
