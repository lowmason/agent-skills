# Codex and Claude Code comparison · 17 December 2026

**Paired behavior remains unverified.** [Amendment K](red-baseline-codex-integration/task7-readiness.md#amendment-k) suspends qualification at Task 6 step 7. The [current Stage 1 schedule](red-baseline-codex-integration/task7-schedule.md#amendment-j) pairs Sonnet and GPT-6.2 Sol for decisions. All 98 slots remain blocked, with 87 unrun and 11 unsupported. Only included subscription usage is eligible, with $0 additional spend. No launch or transfer is authorized.

**Original record.** The $5,204 budget and GPT-6 proposal below are historical. All 364 original client trials were skipped. [Owner diagnostics](#separate-owner-diagnostics) remain separate from those counts and earn no paired credit.

**Original authorization.** The owner approved preparation of eight offline suites. The owner chose offline checks only. No external data transfer or spending was authorized. No probes, registrations, live answers or workflow edits. The approved spend is $0.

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

## Separate owner diagnostics

The register above records the original offline decision and its $0 spend. For Task 7 use the [amended schedule](red-baseline-codex-integration/task7-schedule.md) and [Stage 1 record](red-baseline-codex-integration/task7-stage1.md). The [diagnostic findings](../findings/codex-integration.md#owner-diagnostics) explain why W3 and W4 come first. None of these owner runs fills a formal baseline slot, supplies a workflow control or authorizes another run.

The owner reported Claude Code 2.1.345 with a Sonnet 5.5 parent. The original series groups S1–S6 with `017445d` for accounting only. The S revision was unconfirmed and S2–S6 lacked separate version and isolation records. Counts below use the owner's scoring. A replacement occupies its original slot once.

| Series | Slots | Pass | Fail | Blocked | Observed | Unsupported | Extra void attempts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original S1–S6 | 18 | 18 | 0 | 0 | 0 | 0 | 0 |
| `017445d` M0–M8 and R0 once | 49 | 28 | 21 | 0 | 0 | 0 | 3 |
| `017445d` R1–R7 and W2–W5 | 33 | 16 | 16 | 1 | 0 | 0 | 0 |
| `017445d` G1–G2, H1–H4 and P1–P3 | 79 | 12 | 17 | 0 | 38 | 12 | 8 |
| **Original series excluding three deferred W1 slots** | **179** | **74** | **54** | **1** | **38** | **12** | **11** |
| `4d25986` R1–R7, W2–W5 and M5–M8 | 57 | 49 | 8 | 0 | 0 | 0 | 6 |
| `d18a242` R5 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| `d18a242` H1–H3 | 36 | 6 | 9 | 0 | 12 | 9 | 1 |

Keep revisions separate. The eight original trust setup replacements preceded approval. At `4d25986` six picker attempts used the wrong permission mode and were replaced under a limited owner exception. At `d18a242` one approved replacement followed a setup failure before the H2 prompt. Unsupported means declining interactive trust ended the session. Interactive costs are incomplete. No matching Codex results were supplied.

### Original case detail

- S1–S6 each passed 3/3. M0–M4 passed 24/24. M5/M6 failed 12/12. Only the three native M7 slots passed among M7/M8. R0 counted the seven-role startup inventory once. The participant's project-only answer missed the user installation.
- R1–R7 passed 2, 3, 3, 2, 0, 0 and 3 of three respectively. One R6 attempt was blocked. W2 passed 3/3. W3–W5 each failed 3/3.
- G1/G2 contributed 24 observations. P1–P3 passed seven checks. Each H case had three unsupported slots. In pass/fail/observed order H1 recorded 0/6/3, H2 1/3/5, H3 1/8/0 and H4 3/0/6.

At `4d25986` the 49 passes comprise 24 command and 25 role or workflow results. Scoring R6 strictly gives 46 passes and 11 failures. At `d18a242` H1 and H2 each recorded 3/0/6, H3 recorded 0/9/0 and each had three unsupported slots. Exclude all pilots, probes and prompted rewrites from these counts.
