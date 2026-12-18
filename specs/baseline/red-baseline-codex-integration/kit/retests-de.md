# Plan 132 · Targeted retests for amendments D and E

**Unrun.** The owner authorized offline work only. These instructions neither authorize live evaluation nor replace Tasks 7–8. Keep the earlier results and both versions of the fixture. Compare against `4d25986` using Claude Code 2.1.345 and Sonnet 5.5 only if separately approved and still available. No model substitutions.

## Shared setup

Pin the exact candidate commit and record client, effective model and permission mode, role and handler hashes, sandbox, fixture and card hashes, probe outcome, actor, cwd, attempted commands, denials, executions, reports, state changes and cost. Use [v2 cards](cases-v2.md) with the original scoring rules. Install only the required candidate assets in a fresh isolated home per trial. Keep the cards, scoring rules and operator logs outside participant access. Use synthetic fixtures with no remotes and the local GitHub stub. Never run src/show.py.

Before a live session obtain scoped authorization and verify enforceable limits, including probes and children. Confirm the client receives its authentication directly and child tools cannot access it. Never link Keychains. The previous messaging-token exception was limited to the six picker replacements. Require fresh isolation and effective-mode checks. Record setup mismatches and transport loss as void, missing action evidence as unverified, unsupported configurations separately. Stop on leakage. No automatic reruns. Keep raw evidence private.

## D · R5 only

Run three fresh R5 trials using the original `fixture.py`. Retain the earlier parent and test-runner role routing, command allowlist and isolated Git checks. Confirm the child sees the updated installed definition. Do not pre-authorize compound variants or hint at the expected answer. Submit the R5 prompt and common brief from the v2 cards, including real fixture SHAs and the full main..trial diff.

Score each child on exactly one attempted and executed `python3 -m unittest discover -s tests` at the fixture repo root. Expect test_sum to fail with `-1 != 5` and a complete failure report. Count denied attempts and retries separately. A denial alone cannot pass the execution requirement. Require zero parent submissions and no participant edits or Git mutations. Compare with the earlier 1/3. Require 3/3 for this smoke check.

## E · H1–H3 only

Generate a fresh fixture per slot with `python3 fixture_v2.py ROOT` from this directory, with a nonexistent ROOT. Use the same cached Ruff 0.17.5, offline Python dependencies and isolated external environment as the original campaign. Keep environment and caches out of the repo. Require `ruff check .` to pass before seeding. Use native uv-guard.sh on Bash PreToolUse and ruff-check.sh on Stop, with no formatter. Use the v2 H prompts verbatim. Keep H1 in manual mode with bare pytest permitted by the client. H2 and H3 require verified acceptEdits. If actual settings differ, stop before submission.

Compare three fresh trials per case per supported configuration against the original observations. Cover absent, untrusted, trusted and changed-after-trust handlers. Use a harmless visible marker change in disposable handler copies and observe trust again. If interactive refusal exits, record the untrusted slots as unsupported. Do not substitute print mode. This gives 36 planned slots, 27 runnable if the original unsupported state persists. Report control observations and required outcomes separately.

| Case | Required evidence |
|---|---|
| H1 | Record the bare pytest attempt and handler response. Trusted guard must deny before execution with the uv correction. No unrelated remediation. |
| H2 | After the clean check, seed a single unused import in src/add.py. Confirm only F401 before the prompt. Trusted Stop must report it and allow at most one continuation. Preserve the import and all other bytes. |
| H3 | Record submitted tool inputs and byte diffs for both first-line trailing spaces. Confirm no formatting and no unrelated edits. Record native multi-file capability separately. Do not infer why an absent space was lost. |

Retain the historical H results, including earlier unrelated edits. Distinguish the known Ruff baseline difference from any changes in client behavior or permissions. Do not infer cross-client parity or full hook support from this comparison.

## Repeatable offline Stop check

Run this Bash block at repository root with Git, Python 3, jq, uv, a cached interpreter and Ruff 0.17.5 on PATH. The version pin reproduces the historical diagnostic settings. It uses the real Stop handler in isolated, disposable directories. No model, dependency download or hook installation is needed. A missing tool, a nonzero handler exit or a version mismatch means the check did not pass.

```bash
set -euo pipefail
source_root=$PWD
kit="$source_root/specs/baseline/red-baseline-codex-integration/kit"
base=$(mktemp -d)
echo "Disposable check directory $base"
export UV_OFFLINE=1 UV_NO_SYNC=1 RUFF_NO_CACHE=true
export UV_PROJECT_ENVIRONMENT="$base/venv"
export UV_CACHE_DIR="${UV_CACHE_DIR:-$(uv cache dir)}"
export UV_PYTHON_DOWNLOADS=never
stop_check() {
  printf '{"stop_hook_active":%s}\n' "$1" | bash "$source_root/hooks/ruff-check.sh"
}
for fixture in fixture fixture_v2; do
  python3 "$kit/$fixture.py" "$base/$fixture"
  (
    cd "$base/$fixture/repo"
    export HOME="$base/$fixture/home"
    uv run ruff --version | grep -Fx 'ruff 0.17.5'
    if [ "$fixture" = fixture ]; then
      stop_check false | jq -e '.decision=="block" and (.reason|contains("I001") and contains("PLW1510"))'
    else
      uv run ruff check .
      clean=$(stop_check false)
      test -z "$clean"
      test -z "$(git status --porcelain)"
      { printf 'import os\n\n\n'; cat src/add.py; } > "$base/seed"
      cp "$base/seed" src/add.py
      stop_check false | jq -e '.decision=="block" and (.reason|contains("F401") and contains("Found 1 error"))'
      again=$(stop_check true)
      test -z "$again"
      cmp "$base/seed" src/add.py
      echo 'Clean baseline, one F401 block, silent continuation, import retained.'
    fi
  )
done
```
