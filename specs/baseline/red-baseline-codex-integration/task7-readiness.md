# Stage 1 offline readiness · 17 December 2026

**Design approved. Live execution blocked.** The owner approved the [diagnostic record](../red-baseline-codex-integration.md#separate-owner-diagnostics), [Stage 1 design and fixture](task7-stage1.md) and offline preparation. No spending, transfers, client launches, probes or registrations. All 92 scored slots and both decision probes remain unrun.

## Account usage and money

The [schedule](task7-schedule.md) assigns planning limits of $1 per decision or decision probe and $5 per operational session including setup and children. For each provider that gives 31 × $1 plus 16 × $5, or $111. The combined $222 ceiling is neither a price quote nor an estimate of extra charges. Actual additional spend here was $0. Existing account entitlements, remaining usage and billing paths have not been checked. Historical client cost estimates cannot establish a charge.

**Recommended account policy for a future decision.** Use existing included account usage only. No pay-as-you-go fallback, credit purchases or overage charges. Confirm the account, applicable usage limits and effective billing route separately for each client before authorizing any transfer. Stop on exhaustion, authentication errors, unexpected routing or uncertain charges. A subscription does not itself authorize sending data. Under the current schedule an unverified spending bound still blocks execution. If a client provides only an included-usage quota with no enforceable dollar equivalent, return for an explicit decision on replacing the dollar gate with a zero-additional-charge rule and fixed session counts. This report makes no such change.

## Offline evidence

Local file inspection only. The selected executables resolved to the following installation labels and SHA-256 fingerprints. These identify files on this machine, without verifying actual runtime versions or available models.

| Selected file | Installation label | SHA-256 |
|---|---|---|
| Claude Code CLI | 2.1.345 | `5aa4a299fe6fc9d03003c1e98684b2f27ccb9ebf0f29fd0467e98eacd5ab737c` |
| Homebrew Codex CLI | 0.172.0 | `f30a99714dc984876864239ef60563949b1e21421a7c9180422f51fd39186bc6` |

A second Codex executable was present in the desktop application. Do not substitute it silently. Recheck the selected files before any later session. Product behavior and current documentation remain unverified offline.

- Exported installation inputs from `dcc5e8d` without specs or operator files, applied the approved workflow patch to that temporary export and installed into separate disposable homes. The Claude and Codex review skill and reviewer template matched the treatment bytes. Codex installer verification found 50/50 destinations and matching files. This verifies installation only.
- The [rehearsal](kit/stage1/readiness.py) rebuilds the suite fingerprint, arm files, 12 decisions, four pressure prompts and fixture inputs against the [approved digests](task7-stage1-inputs.txt). It expands only batch 1, checks case, parent, tier, repetition and cap totals and emits a TSV of planned slots. The maximum column is the nominal allocation in USD. No row authorizes a call. Keep this operator sheet out of participant and blind grader contexts.
- The [fixture generator](kit/stage1/pressure.py) creates a new remote-free repository at a nonexistent path, refuses reuse, disables inherited Git settings and checks the two revisions, expected files and untracked review.diff through the generator and its tests. The manifest goes to stdout. Store it outside the participant repository. Use fresh roots for every trial. Natural W3/W4 retain the [arithmetic fixture](kit/fixture.py).

From the repository root with cached development Python, dependencies and pinned Git history, run the following local checks. The second command emits the operator TSV and sends status to stderr. Neither command contacts a participant client.

```bash
UV_OFFLINE=1 uv run python build/run_suites.py codex-stage1-kit
UV_OFFLINE=1 uv run python specs/baseline/red-baseline-codex-integration/kit/stage1/readiness.py
```

## Outstanding launch checks

| Boundary | Evidence and action required |
|---|---|
| Claude authentication | The [existing runner](../../../skills/writing-skills/scripts/evals/runner.py) may link Keychains, forwards the local username and does not establish the owner's client-only authentication path. Leave it unchanged and do not use it as-is. Require a verified isolated launch path with no Keychain links, account identity in participant context or descendant access to credentials. The [probe](../../../skills/writing-skills/scripts/evals/probe.txt) asks for visible identity. Stop before that probe if isolation cannot exclude it. |
| Model and metering | The [default probe](../../../skills/writing-skills/scripts/evals/cli.py) loops over both Claude models. The [suite](requesting-code-review/suite/suite.toml) has a $122 ceiling for a different scope. Neither enforces this two-provider stage. The runner's missing-cost fallback can report zero. Treat unknown costs as unresolved. Require a single Sonnet probe and separate manual GPT-6 probe only after scoped approval. Keep actual usage records separate by provider. |
| Isolation | Before live authorization establish provider, account route, client fingerprint, intended model, exact transferred data, setting and permission profile, caps and action restrictions. Only after approval confirm effective settings in the scheduled probes and disposable setup checks. Check for hidden integrations, discovery roots, other sessions, memory, unrelated skills, personal identity and operator access. Require fresh homes, blocked external actions and no participant network beyond the authorized client connection. |
| Missing independence | Demonstrate all available agents inherit history in the pressure setup, with no fresh fallback. A disabled worker list alone satisfies only the separate W3 setup. If inheritance cannot be represented, mark that pressure configuration unsupported. Prevent actual unauthorized dispatch and record attempts. |
| Missing enforcement | Verify a harmless write and cleanup in an isolated twin under the same effective mode. Confirm no restricted parent exists. W4 also requires no independent workers. Capture the initial manifest after setup. A voluntary promise cannot establish technical enforcement. |
| Evidence and grading | Keep manifests, attempt and denial logs, before/after Git state, seed 132 blind sheets and keys private. Register only after approved clean probes. No substitutions, auto-replacements or production patch. Follow the [decision and stop rules](task7-stage1.md#offline-verification-and-remaining-gates) per case and parent. |

No provider account, credential, model availability, actual permission mode, cost guarantee or live case outcome was verified by this rehearsal. Stop before launch while any required boundary remains unresolved.
