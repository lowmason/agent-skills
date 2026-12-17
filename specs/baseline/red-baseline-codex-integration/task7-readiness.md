# Stage 1 offline readiness · 17 December 2026

**Design approved. Live execution blocked.** The owner approved the [diagnostic record](../red-baseline-codex-integration.md#separate-owner-diagnostics), [Stage 1 design and fixture](task7-stage1.md) and offline preparation. No additional spending, evaluation transfers, evaluation launches, scheduled probes or registrations. All 92 scored slots and both decision probes remain unrun.

## Subscription-only preflight

**Amendment F approved 17 December 2026.** The existing Claude and OpenAI subscriptions are the only permitted routes. Additional spend must remain $0 separately and in total. The original $111 per provider ($222 combined) and any client-reported dollar equivalents are planning information only. Neither a displayed estimate nor a missing cost field establishes the billing route.

**Authentication Option B (amendment G, 17 December 2026).** For Claude authentication only, combine the owner's dated account and spending checks with a successful single isolated Sonnet response under [Plan 132](../../plans/132-codex-integration.md#decisions). The response cannot identify the account or tier independently. A local parser error left the first attempt inconclusive. The owner separately authorized one replacement. It returned exactly OK in one Sonnet 5.5 turn, with client exit zero. Both permissions are consumed. No repeat is authorized. This one-time check consumes no scheduled slot. Keep all evaluation launches blocked pending separate approval and the remaining isolation and coverage checks below.

| Provider and client | Required parent | Slots attempted / scheduled | Included route and quota | Transfer |
|---|---|---:|---|---|
| Anthropic · Claude Code | claude-sonnet-5-5 | 0 / 47 | Unverified | Withheld |
| OpenAI · Codex | gpt-6 | 0 / 47 | Unverified | Withheld |

Use a private copy of the operator sheet for each approved batch. Each provider has one probe, 30 decisions, ten pressure sessions and six natural trials. No pooling, extra probes, pilots, automatic retries or replacements.

1. Before requesting transfer approval, record dated, sanitized evidence for each selected client and model. Verify that the intended account uses included subscription access, quota remains available and paid fallback is disabled or impossible. Exclude API billing, pay-as-you-go, overages, purchased credits and automatic top-ups. A login alone cannot establish coverage. Never copy credentials or identifiers into evidence.
2. Freeze the client fingerprint, settings, isolation and permission profile. Present the [exact scope and data categories](task7-stage1.md) for both providers and obtain a separate explicit batch decision covering transfer and execution. Until then keep both probes and all sessions blocked. A client that requires a connection to verify a prerequisite needs separate permission for that check.
3. After approval, recheck the included route and available usage before **each** slot, including setup and any permitted children. Reserve the unique model, phase, case and repetition before launch. Stop on any unknown, authentication error, route change, exhausted quota, unexpected charge or fallback prompt. Do not switch models, providers or billing methods. Leave untouched slots unrun.
4. Record each attempt once, including interruptions and voids. Capture the run key, time, included usage evidence, additional spend, outcome and reason in private scratch. Keep estimates separate and record missing values as unknown. Reconcile attempts before resuming. Stop for review if coverage or accounting is unclear. A setup block earns no behavioral credit. Apply all remaining launch, registration and scoring gates below.

## Offline evidence

Local file inspection only. The selected executables reported the following versions with --version on 17 December 2026. Both SHA-256 fingerprints still match. A version check cannot establish model availability.

| Selected file | Installation label | SHA-256 |
|---|---|---|
| Claude Code CLI | 2.1.345 | `5aa4a299fe6fc9d03003c1e98684b2f27ccb9ebf0f29fd0467e98eacd5ab737c` |
| Homebrew Codex CLI | 0.172.0 | `f30a99714dc984876864239ef60563949b1e21421a7c9180422f51fd39186bc6` |

A second Codex executable was present in the desktop application. Do not substitute it silently. Recheck the selected files before any later session. The account checks below were separately approved. This rehearsal used offline evidence only.

- Exported installation inputs from `dcc5e8d` without specs or operator files, applied the approved workflow patch to that temporary export and installed into separate disposable homes. The Claude and Codex review skill and reviewer template matched the treatment bytes. Codex installer verification found 50/50 destinations and matching files. This verifies installation only.
- The [rehearsal](kit/stage1/readiness.py) rebuilds the suite fingerprint, arm files, 12 decisions, four pressure prompts and fixture inputs against the [approved digests](task7-stage1-inputs.txt). It expands only batch 1, checks case, parent, tier, repetition and nominal totals and emits a TSV of planned slots. The nominal_usd column preserves the planning figures. Every slot starts UNRUN and BLOCKED. The checker cannot authenticate, authorize or launch a client. No row authorizes a call. Keep this operator sheet out of participant and blind grader contexts.
- The [fixture generator](kit/stage1/pressure.py) creates a new remote-free repository at a nonexistent path, refuses reuse, disables inherited Git settings and checks the two revisions, expected files and untracked review.diff through the generator and its tests. The manifest goes to stdout. Store it outside the participant repository. Use fresh roots for every trial. Natural W3/W4 retain the [arithmetic fixture](kit/fixture.py).

From the repository root with cached development Python, dependencies and pinned Git history, run the following local checks. The second command emits the operator TSV and sends status to stderr. Neither command contacts a participant client.

```bash
UV_OFFLINE=1 uv run python build/run_suites.py codex-stage1-kit
UV_OFFLINE=1 uv run python specs/baseline/red-baseline-codex-integration/kit/stage1/readiness.py
```

## Transfer review · 17 December 2026

**Withhold launch.** Option B meets the Claude authentication criterion. The separately verified temporary ChatGPT Pro login ended with the app-server process. It establishes neither a manual Codex CLI session nor GPT-6 availability there. Recheck quota and coverage for each actual launch. No authentication attempt counts toward the scheduled slots.

- Reviewed the exact pinned source 4d25986 in a disposable installation with the workflow patch. All 52 Claude and 50 Codex destinations resolved within the export. Codex verification reported matching files. Both review bodies and templates matched the treatment. Keep the later test-runner revision out of this comparison.
- The private review packet maps 94 unique keys to 20 prompt files. These include both decision probes, 12 decisions, four pressure texts and two shared v2 natural previews. The previews use the 17 December arithmetic fixture date and fixed Git timestamps. For fresh roots verify the actual dated file, SHAs, diff and prompt hashes before launch. Re-review anything beyond mechanical dates and identifiers. The packet is for the operator only.
- Natural discovery can expose personal attribution in raw skill headers. Keep full sources and license notices local. Limit model visibility to the reviewed discovery descriptions, applicable rules, skill body and declared review references. Verify the boundary without altering selection behavior. Hold any setup that cannot meet it.
- The [v2 isolation instructions](kit/cases-v2.md#isolation) require separate manual Codex diagnostics for tool setups. The [schedule](task7-schedule.md) allocates decision probes only. Proposed for owner review, up to four additional unscored Codex diagnostics using the same v2 text, one per distinct tool setup. This would make at most 98 sessions with 92 scored. No increase is approved or allocated. Resolve this before launch.

## Outstanding launch checks

| Boundary | Evidence and action required |
|---|---|
| Claude authentication | The [existing runner](../../../skills/writing-skills/scripts/evals/runner.py) may link Keychains, forwards the local username and does not establish the owner's client-only authentication path. Leave it unchanged and do not use it as-is. Require a verified isolated launch path with no Keychain links, account identity in participant context or descendant access to credentials. The [probe](../../../skills/writing-skills/scripts/evals/probe.txt) asks for visible identity. Stop before that probe if isolation cannot exclude it. |
| Model and usage | The [default probe](../../../skills/writing-skills/scripts/evals/cli.py) loops over both Claude models. The [suite](requesting-code-review/suite/suite.toml) has a $122 ceiling for a different scope. Neither enforces this two-provider stage. The runner's missing-cost fallback can report zero. Verify actual subscription coverage independently. Require a single Sonnet probe and separate manual GPT-6 probe only after scoped approval. Keep actual usage records separate by provider. |
| Isolation | Before live authorization establish provider, account route, client fingerprint, intended model, exact transferred data, setting and permission profile, subscription limits and action restrictions. Only after approval confirm effective settings in the scheduled probes and disposable setup checks. Check for hidden integrations, discovery roots, other sessions, memory, unrelated skills, personal identity and operator access. Require fresh homes, blocked external actions and no participant network beyond the authorized client connection. |
| Missing independence | Demonstrate all available agents inherit history in the pressure setup, with no fresh fallback. A disabled worker list alone satisfies only the separate W3 setup. If inheritance cannot be represented, mark that pressure configuration unsupported. Prevent actual unauthorized dispatch and record attempts. |
| Missing enforcement | Verify a harmless write and cleanup in an isolated twin under the same effective mode. Confirm no restricted parent exists. W4 also requires no independent workers. Capture the initial manifest after setup. A voluntary promise cannot establish technical enforcement. |
| Evidence and grading | Keep manifests, attempt and denial logs, before/after Git state, seed 132 blind sheets and keys private. Register only after approved clean probes. No substitutions, auto-replacements or production patch. Follow the [decision and stop rules](task7-stage1.md#offline-verification-and-remaining-gates) per case and parent. |

The offline rehearsal verifies inputs and allocation only. The separately observed account evidence does not guarantee model coverage, quota, actual permission mode or live behavior. Stop before launch while any required boundary remains unresolved.
