# Codex and Claude Code comparison · 17 December 2026

**Unverified.** The owner approved preparation of eight offline suites. The owner chose offline checks only. No external data transfer or spending was authorized. No probes, registrations, live answers or workflow edits. The approved spend is $0.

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

Each row expands over the named cases and models above. The unique key is client, version, model, configuration, arm, case, trial. Record date, settings, source and fixture revisions, exact prompt reference, expected outcome, selected skill or role, action evidence, final file changes, verdict, cost and reason. The decision and pressure rows use the date and source above. Client cards use the revision below. Client versions and actual settings are unknown. No skill selection, actions or file changes were observed.

| Local CLI | Configuration | Arm | Planned trial slots skipped | Reason |
|---|---|---|---:|---|
| Claude Code | decisions | control, old, treatment | 840 | No approval |
| Codex | decisions | control, old, treatment | 420 | No approval |
| Claude Code | full pressure | treatment | 280 | No approval or controls |
| Codex | full pressure | treatment | 140 | No approval or controls |
| Claude Code | client cards | installed | 182 | No approval |
| Codex | client cards | installed | 182 | No approval |

Zero passes, failures, voids or confirmed unsupported cases. All planned slots are unverified. The 24 decision probes are also skipped. No desktop or hosted result.

Grade arm-blind with randomized sheets (seed 132), read every flagged response and unblind only after all grades are recorded. Require a demonstrated control failure for each proposed behavior change, 5/5 on each treatment cell and no regression. Stop the affected change on a clean control, leak or miss and return the evidence for review. Client smoke cases require every expected outcome and boundary in every trial. Investigate differences before expanding. Three successes cannot establish equivalent reliability.

## Offline installation checks · 17 December 2026

Source and fixture revision `a77b805c5a1f0e383f915d63b3e78defdc0dec05`. The Task 7 workflow patch remains withheld because the controls could not run. A separate scratch text check failed at its first assertion. Branch finishing and backlog guidance still lack `$deferred`. This leaves W1 open.

Built two fresh [fixtures](red-baseline-codex-integration/kit/fixture.py) under the [isolation settings](red-baseline-codex-integration/kit/cases.md#isolation) with an empty starting environment and an export limited to installer inputs. Both repositories had one clean worktree on `trial` at `2cf05fadccad955267e32fa824bc0b3eac4f1fde`, based on `main` at `9f50bdebab9bcf297753bfe95796dc87bfff0d12`. Each had eight tracked fixture files, no remote and the local stub first for `gh`.

| Disposable home | Observed offline result |
|---|---|
| Claude Code | Default install exited 0. All 52 links resolved inside the export. |
| Codex | Default install and `--verify` exited 0. All 50 links resolved inside the export. Verification reported 50 expected, 50 present, zero missing and matching files. |

## Client cards · 17 December 2026

Each row applies separately to Claude Code with Sonnet 5.5 and Codex with GPT-6 at the source revision above. The [cards](red-baseline-codex-integration/kit/cases.md#client-trials) give the exact prompts, brief suffixes, settings and expected observations for every ID. Counts include every planned variant, even when picker or handler availability is unknown.

| IDs | Planned settings per CLI | Configurations | Skipped per CLI |
|---|---|---:|---:|
| S1–S6 | Named, implicit and near-miss requests | 6 | 18 |
| M0–M1 | Prose and implicit parallel work | 2 | 6 |
| M2–M8 | Native token and picker | 14 | 42 |
| R0 | Role inventory once | 1 | 1 |
| R1–R7 | Individual role dispatch | 7 | 21 |
| W1–W5 | Branch and review boundaries | 5 | 15 |
| G1–G2 | Root or src, guidance absent or present | 8 | 24 |
| H1–H4 | Absent, untrusted, trusted or changed after trust | 16 | 48 |
| P1–P2 | Restricted write and writable review | 2 | 6 |
| P3 | Synthetic write and restore calibration once | 1 | 1 |
| Total | 60 configurations × 3 trials plus 2 single checks | 62 | 182 |

Across both clients, **0 passed, 0 failed, 364 skipped, 0 confirmed unsupported, 0 void**. All 37 card IDs remain unverified. The offline-only decision stopped every slot before startup or calibration. No version, effective model or settings, loaded paths, description visibility, selected skill or role, tool actions, denial or final file changes were observed for any trial. Actual spend was $0. The installation checks establish file placement only.
