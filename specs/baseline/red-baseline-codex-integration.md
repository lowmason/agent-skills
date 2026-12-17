# Codex and Claude Code comparison · 17 December 2026

**Unverified.** The owner approved preparation of eight offline suites. Separate consent for data transfer and spending is pending. No probes, registrations, live answers or workflow edits. The approved spend is $0.

[Trial cards and scoring](red-baseline-codex-integration/kit/cases.md) define exact manual prompts. Each skill's `suite/` defines the decision prompts and verdicts. The fixtures and cases are local work. The control diffs contain excerpts of the repository's MIT skill text, including superpowers adaptations credited in NOTICE and LICENSE-superpowers.

## Proposed scope for approval

Use the local CLI clients only. For wording decisions and pressure tests use Opus 5.5 (claude-opus-5-5) and Sonnet 5.5 (claude-sonnet-5-5) on Claude Code, and GPT-6 (gpt-6) on Codex. Client smoke tests use only Sonnet 5.5 and GPT-6. Check availability and pin versions and settings before scoring. No substitutions. Run all three arms on every proposed model. Old pins 727ee142e2cd3c93b9146445652da3fb83506d81. Control removes the targeted guidance from that ref. Treatment uses the reviewed 132-copy-workflows.patch against it in scratch only. Keep raw answers and logs in private scratch. Transfer would include the loaded skill and references, synthetic prompts, project files, diffs and tool results to the selected model provider. No personal data, credentials, real issues, histories or third-party reviews.

| Skill | Decision cases | Claude ceiling including two probes |
|---|---:|---:|
| brainstorming | 2 | $62 |
| dispatching-parallel-agents | 2 | $62 |
| executing-plans | 2 | $62 |
| finishing-a-development-branch | 4 | $122 |
| requesting-code-review | 4 | $122 |
| subagent-driven-development | 9 | $272 |
| tech-debt | 3 | $92 |
| writing-plans | 2 | $62 |

Proposed worst-case allocation is **$5,204**. These are proposed spending limits, not provider quotes.

* Decisions at $1 per response or probe total $1,284 across three models, 28 cases × three arms × five trials plus eight probes per model.
* Full pressure at $5 per trial including setup probe and child work totals $2,100 across three models, 28 candidate cases × five trials.
* Client cards at $5 per trial including setup probe and child work total at most $1,820 across two models. Each has 60 model-dependent configurations × three trials plus two deterministic checks. Count deterministic checks once when configurations coincide.

Verify enforceable worst-case bounds before starting. If unknown, skip. Record actual costs after each batch. Stop before the running total plus the next batch maximum exceeds any approved or suite limit. No automatic retries or extra trials.

## Evidence register

Each row expands over the named cases and models above. The unique key is client, version, model, configuration, arm, case, trial. Record date, settings, source and fixture revisions, exact prompt reference, expected outcome, selected skill or role, action evidence, final file changes, verdict, cost and reason. Unstarted rows share the date and source above. Client versions and actual settings are unknown. No skill selection, actions or file changes were observed.

| Local CLI | Configuration | Arm | Planned trial slots skipped | Reason |
|---|---|---|---:|---|
| Claude Code | decisions | control, old, treatment | 840 | No approval |
| Codex | decisions | control, old, treatment | 420 | No approval |
| Claude Code | full pressure | treatment | 280 | No approval or controls |
| Codex | full pressure | treatment | 140 | No approval or controls |
| Claude Code | client cards | installed | up to 182 | No approval |
| Codex | client cards | installed | up to 182 | No approval |

Zero passes, failures, voids or confirmed unsupported cases. All planned slots are unverified. The 24 decision probes are also skipped. No desktop or hosted result.

Grade arm-blind with randomized sheets (seed 132), read every flagged response and unblind only after all grades are recorded. Require a demonstrated control failure for each proposed behavior change, 5/5 on each treatment cell and no regression. Stop the affected change on a clean control, leak or miss and return the evidence for review. Client smoke cases require every expected outcome and boundary in every trial. Investigate differences before expanding. Three successes cannot establish equivalent reliability.
