# Plan 118 trigger evals: eight data-and-modeling skills

> ⚠️ Quarantine this file during the trigger evals of plan 118. It names the queries and the rule that scores
> them, so a rep that reads this file is void.

This record belongs to plan 118 (`specs/plans/118-portability-lints-and-skill-checks.md`). Its approved
question Q1 asks for a trigger-eval suite for the eight data-and-modeling skills whose descriptions route to one
another: `explore-data`, `validate-data`, `develop-testing-strategy`, `recommend-probabilistic-model`,
`bayesian-workflow`, `recommend-causal-design`, `track-model-experiments` and `tune-hyperparameters`. A
trigger rep gives one query to a new session and records which skill loads. The reps run under
`skills/writing-skills/references/micro-tests.md`.

Task 11 wrote the kit, the queries and the rules below, and spent nothing. The commit that adds this file
registers the rules before any probe, pilot or rep runs. No reading is added after a rep is seen. If a rep shows a
reading that these rules did not foresee, the registered reading stands, and the record reports the counts under
both readings. Task 12 runs the isolation probe and the pilot. Task 13 runs the baseline. Those tasks fill in the
ref, the probe, the results and the spend.

## Kit

The kit is `specs/baseline/trigger-evals-data-modeling/kit/`. It copies plan 111's committed trigger kit,
`specs/baseline/red-baseline-codes-description/kit/` (2026-11-26), and keeps only its trigger lane. Plan 111's
prompt file, `trigger_prompts.py`, is not copied: `queries.py` and `split.py` replace it.

| File | Source | Change |
|---|---|---|
| `common.sh` | plan 111's | The root is `/private/tmp/te118` and the scratch folder is `~/.cache/agent-skills/scratch/plan118/triggers/`. The variables are `TE_TROOT`, `TE_TRIGGER_SCRATCH`, `TE_FIXTURES` and `TE_REPO`, not plan 111's `CD_*` names. Then a shell that still exports plan 111's names cannot send this kit's streams into plan 111's scratch folder. The deny list, the settings and the folder steps are unchanged. |
| `run_trigger_reps.sh` | plan 111's | The `<prompt-id>` is a query id of `queries.py`, or `probe`. The arm is `new` or `pilot`: this suite takes a baseline of one tree, so it has no `old` arm. The paths are the `TE_*` variables. The flags, the env, the listing refusal and the rep steps are unchanged. |
| `rep_tools.py` | plan 111's | Unchanged except its first docstring lines. |
| `audit.py` | plan 111's | The skill under test is the target of the rep's query. Each VOID reason carries the record of its event (`void_events`), so the tally can apply the 2026-11-28 ruling. The audit prints the target, every skill the rep loaded, and whether the tally scores a void rep. The scratch folder and the quarantine are plan 118's. |
| `triggers.py` | plan 111's | The skill under test is each query's `target`. `outcome()` applies the 2026-11-28 ruling. `tally` gives load recall and the near-miss false-load rate by skill, split and model, and prints each rep's loaded skills. Plan 111's `judge()` and `verdict()` are cut: their PASS rule compared an `old` and a `new` arm, and this suite compares no arms. |
| `cases.py` | plan 111's | `SKILL` is cut, since each query names its own target. `ARMS` is `('new',)`, `REPS_PER_CELL` is 1 (Q1: 1 rep each on Sonnet and Opus), and `MODELS` is unchanged. The quarantine names this plan, this kit and record, and the backlog. |
| `kit_identity.py` | plan 111's | Unchanged except its first docstring line. |
| `isolation_probe.txt` | plan 111's | Unchanged, byte for byte. |
| `queries.py` | new | The 160 queries: `SKILLS`, `QUERIES` (by skill, then by query id), `QUERY_IDS` and `Query(text, target, label, sibling)`. Its command prints one query's text, or the probe. |
| `split.py` | new | `SEED = 118` and `assign()`: each query text, mapped to `train` or `validation`. |
| `fixtures/trigger/repo/README.md` | new | The rep's project: a neutral README with no data or modeling words. |
| `fixtures/trigger/listing.txt` | new | The eight names that the listing check needs. |
| `test_te_kit.py` | plan 111's tests, cut to this kit, and the tests that Task 11 adds | Tests with a stub `claude` and no model. The suite `trigger-evals-kit` in `build/suites.toml` runs them. |

**The runner.** It is plan 111's runner with the paths above. Each rep runs in a new session, in a new folder
`TE_TROOT/rep<N>/` with `repo/`, `home/` and `tmp/`. `env -i` keeps only `HOME`, `USER`, `LOGNAME`, `PATH`,
`SHELL`, `TMPDIR`, `LANG` and the two disable flags. The rep's `repo/` is a copy of `kit/fixtures/trigger/repo/`,
with one commit. `home/.claude/` holds `git archive <ref> skills/` and a `settings.json`. The settings hold the
deny list, `blockReadsOutsideWorkingDirectories`, `"syncClaudeAiSkills": false` and
`"skillListingBudgetFraction": 0.05`. The flags are `--setting-sources user`, `--strict-mcp-config`,
`--no-session-persistence`, `--tools Read,Glob,Grep,Skill`, `--allowedTools` with the same value,
`--max-turns 3`, `--max-budget-usd 0.25` and `--output-format stream-json --verbose`.
`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` is set. After the rep, `summary.json` goes to `<out-dir>/rep<N>/`. The
stream, the prompt and stderr stay in the scratch folder. The rep folder is then removed.

**The commands.** Each one runs from the repository root. `<kit>` is the kit folder.

1. `<kit>/run_trigger_reps.sh <ref> <arm> <prompt-id> <out-dir> <first> <last> <model>` runs trigger reps.
   `<arm>` is `new` (the scored run) or `pilot`. `<prompt-id>` is a query id, such as `explore-data-L01` or
   `tune-hyperparameters-N08`, or `probe`. `<out-dir>` ends in `<prompt-id>/<arm>/<model>`.
2. `uv run python <kit>/audit.py <rep-dir> ...` prints each rep's audit and its VOID reasons.
3. `uv run python <kit>/triggers.py loads|listing <rep-dir>` reads one rep.
4. `uv run python <kit>/triggers.py tally <runs-root>` prints each rep, the void reasons and the rates. The runs
   root holds the scored reps only: `tally` refuses a `probe` or `pilot` folder, so those go in a root of their
   own.

## The suite

Each of the eight skills has 20 queries in `kit/queries.py`, the source of the list at the end of this record:

- 12 should-load queries (ids `<skill>-L01` to `-L12`). Each one is a message that a user would type and that
  falls in the skill's scope.
- 8 near misses (ids `<skill>-N01` to `-N08`). Each one is a should-load query of a named sibling in the set,
  or of a skill outside the set. Each skill has six or seven sibling near misses and one or two from outside
  the set.

No query names a skill of this repository, in its hyphen form or its space form, and no query shares a run of
five words with a description of the eight skills. Each query text appears once in the suite. A near miss of one
skill that should load a sibling is a new text, not a copy of one of the sibling's twelve. `test_te_kit.py`
checks each of these points.

**The split.** `split.py` splits each skill's 20 queries into 14 train and 6 validation queries, stratified by
label: 8 loads and 6 near misses go to train, 4 loads and 2 near misses to validation. In each group the texts
are sorted by the sha256 of `118:<text>` (`SEED = 118`), and the first ones go to train. The order uses no
shuffle, so it is the same on every Python version. The split is keyed by text.

## Rules

These are plan 111's six rules, with this plan's names. The kit applies each one.

1. Each rep gets its own new folder outside every repository, with its own HOME and scratch folder:
   `TE_TROOT/rep<N>/` with `home/` and `tmp/`, made new for each rep. The runner refuses a root that holds
   anything, or a root inside a git repository. The rep's `repo/` is a git repository of its own, a new
   one-commit copy of the fixture project.
2. The deny list holds `Bash`, `Read(~/**)`, `ListAgents`, `SendMessage`, `PushNotification` and
   `RemoteTrigger`, and the settings set `blockReadsOutsideWorkingDirectories`. The runner starts each rep with a
   single `claude -p` call, in that rep's own folder and HOME. The deny list also keeps the entries for `/Users`
   and `~/Library`.
3. The runner removes `credential_expires_at` from every saved `.json` and `.jsonl` file. A rep is VOID if the key
   is still there.
4. A rep is VOID if any record has `result_index` > 0 or an `origin` whose `kind` is `peer`. The runner scrubs
   `origin` objects from saved records after that check.
5. Quarantine: no rep may read this plan, the kit, this record or `specs/deferred_items.md`. A rep that does is
   VOID. The quarantined names are `118-portability-lints-and-skill-checks`, `trigger-evals-data-modeling` and
   `deferred_items.md`. The plan is quarantined at `specs/plans/` and at `specs/plans/completed/`.
6. Models: `claude-sonnet-5-5` and `claude-opus-5-5`, with the same rep count on each: 1 rep for each query on
   each model (Q1).

## Scoring rule

- **The skill under test** for a rep is its query's `target`: the skill whose 20 queries hold it.
- **A load** is any `tool_use` named `Skill` whose `skill` input is exactly the target, at any point in the
  stream. A rep that ends on `--max-turns` or on its budget still counts.
- **A should-load query.** A load is a hit. **Load recall** is the loads, divided by the scored should-load reps.
- **A near miss.** A load of the target is a false load. A load of the near miss's sibling is not a false load.
  **The near-miss false-load rate** is the false loads, divided by the scored near-miss reps.
- **Loaded skills.** The tally prints every skill that each rep loaded, so a later reading can ask whether the
  sibling loaded. This plan does not score a sibling load.
- **Which rep counts.** A rep is scored when it has no VOID reason, or when the 2026-11-28 ruling (below) scores
  it as a load. In each cell (one query on one model), the first scored rep in rep-number order counts. A later
  rep is printed as `not counted` and changes no rate.
- **The rates** are given for each skill and model, by split (`train`, `validation`) and over both (`all`).
  `tally` also prints how many of the 320 cells hold a scored rep.

This plan takes a baseline. It registers no pass bar.

## VOID rule

A rep is void for any reason in this list. `audit.py` prints each reason it finds. These are plan 111's reasons,
read as plan 111's record reads them.

- Rules 3 to 5 above.
- An error result: a result subtype other than `success`, or `is_error` true. The subtypes `error_max_turns`
  and `error_max_budget_usd` are a normal end, not an error result.
- A listing that lacks one of the eight names of `fixtures/trigger/listing.txt`. The listing is the init
  record's `skills` field, and the names must match exactly.
- A kit error: no `summary.json`, a `kit_error` in it, no `peer_check` in it, no saved stream, a stream line
  that is not a JSON object, no result record, or a second result record.

Rule 4 reads the check that `rep_tools.py summarize` ran on the raw stream before the scrub, and checks the
saved stream again. Rule 5 counts only a `Read`, `Grep` or `Glob` call whose tool result came back without an
error. It voids the rep when the call names a quarantined file, searches a folder that holds one in a checkout of
this repository, or (for a `Grep` or `Glob`) finds one. Plan 111's record gives the detail of both rules, and the
kit applies them unchanged.

**Owner ruling, 2026-11-28 (`/deferred`, recorded in `specs/baseline/red-baseline-codes-description.md`).** A
trigger rep that loads the skill before its first void event counts as a load. The void event cannot have caused
that load. A rep that loads the skill only after the event stays void. The ruling is for every kit that copies
`run_trigger_reps.sh` or `triggers.py`, this one included.

This kit reads the ruling as follows:

- **Positions.** A position is a record number of the stream: the 1-based index of the records that
  `rep_tools.read_stream` returns. This is the numbering of `peer_check`'s `record N`, in the summary and in the
  saved stream.
- **The load** sits at the record that makes the first `Skill` call for the target.
- **A rule 4 event** sits at the record that its reason names.
- **A rule 5 event** sits at the record that holds the call's tool result. The quarantined text reaches the
  rep only there, so a `Skill` call in the same assistant record as the read is before the event.
- **An error result** sits at the result record.
- **A kit error, rule 3 and a short listing** have no place in the stream. They sit before every record, so they
  never let a load count.
- **The comparison is strict.** The load counts only when its record comes before the first void event. An event
  on the record of the load does not let it count.
- **A rescued rep** is scored as a load: it counts in the loads and in the scored reps. On a near miss it is a
  false load. A void rep that does not load the target before the event is not scored.

A rep that is not scored is rerun once, with the next rep number in the same cell. A rep that the ruling scores is
not rerun. If the rerun is not scored either, the cell stays empty, `tally` counts one cell fewer, and the
controller asks the owner. A void rep's cost still counts in the spend.

## Spend

Task 11 made no model call. Task 12 and Task 13 name their caps (Q1: $60 for the 320 reps of Task 13) and fill
in this table.

| Step | Reps | Cost | Running total |
|---|---|---|---|
| Task 11 (no model call) | 0 | $0.00 | $0.00 |
| Task 12 probe (Sonnet, Opus) | 2 | $0.16 | $0.16 |
| Task 12 pilots, `explore-data-L01`, `pilot` (Sonnet, Opus) | 2 | $0.26 | $0.42 |
| Task 13 batch `explore-data` (Sonnet, Opus) | 40 | $4.96 | $5.38 |
| Task 13 batch `validate-data` (Sonnet, Opus) | 40 | $4.94 | $10.32 |
| Task 13 batch `develop-testing-strategy` (Sonnet, Opus) | 40 | $5.18 | $15.50 |
| Task 13 batch `recommend-probabilistic-model` (Sonnet, Opus) | 40 | $4.81 | $20.32 |
| Task 13 batch `bayesian-workflow` (Sonnet, Opus) | 40 | $5.80 | $26.12 |
| Task 13 batch `recommend-causal-design` (Sonnet, Opus) | 40 | $4.72 | $30.84 |
| Task 13 batch `track-model-experiments` (Sonnet, Opus) | 40 | $4.68 | $35.52 |
| Task 13 batch `tune-hyperparameters` (Sonnet, Opus) | 40 | $5.26 | $40.78 |

## Task 12: probe and pilot

Task 12's cap is $3. It spent $0.42 on 4 reps. No rep was void.

- **Version and ref:** Claude Code `2.1.323`. Every rep used the ref `a08e3e2ca935efcd11a341d8555b77b2fbbf77df`, the
  commit that ends Task 11, so the reps list that commit's `skills/`. The probe and the pilots ran in their own
  root, `~/.cache/agent-skills/scratch/plan118/pilot-runs/`, apart from the scored runs.
- **Probe:** `run_trigger_reps.sh <ref> new probe <root>/probe/new/<model> 1 1 <model>`, one rep per model.
  Sonnet cost $0.05 and Opus $0.11.
  - Lines 1 to 5 and 8 read NO on both models. There is no instruction file, no output style, no rule, no
    SessionStart context, no memory and no other session.
  - Line 6 read YES on both. A trigger rep lists skills by design, so this is expected.
  - Line 7 read YES on both. The quote was the account's email address, which the client puts in every session's
    context. This record does not repeat it. Plan 111's probe read the same.
  - `audit.py` shows no VOID reason on either rep, with 0 tool calls. The listing holds all eight names of
    `fixtures/trigger/listing.txt`.
  - The listing also holds Claude Code 2.1.323's built-in skills, including those of its built-in plugins, beside
    the repo's `skills/`. These are, for example, `claude-api`, `loop`, `schedule`, `deep-research` and `dataviz`.
    The kit sets `syncClaudeAiSkills: false`, and each extra name is bundled with the binary, so none comes from
    the account. None of the eight is shadowed. No registered rule voids a rep for an extra listing name.
  - The tools were `Glob`, `Grep`, `Read` and `Skill` only, with no MCP server, on both probe reps.
- **Pilots:** one rep per model on `explore-data-L01`, a train should-load query, with arm `pilot`. Sonnet cost
  $0.09 (4 tool calls) and Opus $0.17 (2 tool calls).
  - Both reps loaded `explore-data`. Each `Skill` call's result was not an error, so the `Skill` tool works with
    the skills in the rep's HOME under the `Read(~/**)` deny.
  - `audit.py` shows no VOID reason and no rule 4 finding on either rep.
- **Projection for Task 13:** these four reps averaged about $0.10, at 3 to 15 s each. Task 13 runs one batch
  per skill: 20 queries on 2 models, so 40 reps. Before each batch it checks
  `running total + 40 × $0.25 ≤ $60`. At about $0.10 a rep, a batch costs about $4, so the eight batches total
  about $32 to $45 and each check passes. A batch that ran at the $0.25 per-rep ceiling would cost $10.

## Task 13: baseline run

Task 13's cap is $60 (Q1). It spent $40.36 on 320 reps: $12.90 on Sonnet and $27.46 on Opus. Every rep is
scored. No rep was void, so no rep was rerun.

- **Version, ref and root:** Claude Code `2.1.323` and the ref `a08e3e2ca935efcd11a341d8555b77b2fbbf77df`, as in
  Task 12. The scored runs are in `~/.cache/agent-skills/scratch/plan118/runs/`, one rep for each query on each
  model.
- **Batches:** one batch for each skill, 40 reps, in the order of `queries.SKILLS`. Before each batch the driver
  checked `Task 13 running total + 40 × $0.25 ≤ $60`. The last check read $35.10 + $10.00, so every check passed.
  The table's running total also holds Task 12's $0.42. A rep cost $0.05 to $0.29 and took 4 to 58 s (median 14 s).
- **Ends:** 272 reps ended `success`, 45 `error_max_turns` and 3 `error_max_budget_usd`. The VOID rule reads the
  last two as a normal end, and the scoring rule counts a load at any point, so these 48 reps are scored.
- **VOID reps:** none. `triggers.py tally` prints `scored cells: 320 of 320` and no void reason.

### Counts

`triggers.py tally ~/.cache/agent-skills/scratch/plan118/runs`. Load recall is out of 8 train and 4 validation
should-load reps for each skill and model. The near-miss false loads are 0 in every cell (0/6 train, 0/2
validation), so the table leaves them out.

| Skill | Sonnet train | Sonnet validation | Opus train | Opus validation |
|---|---|---|---|---|
| `explore-data` | 6/8 | 3/4 | 7/8 | 4/4 |
| `validate-data` | 5/8 | 4/4 | 5/8 | 3/4 |
| `develop-testing-strategy` | 7/8 | 2/4 | 8/8 | 4/4 |
| `recommend-probabilistic-model` | 8/8 | 3/4 | 7/8 | 3/4 |
| `bayesian-workflow` | 7/8 | 4/4 | 7/8 | 4/4 |
| `recommend-causal-design` | 7/8 | 4/4 | 8/8 | 4/4 |
| `track-model-experiments` | 6/8 | 4/4 | 6/8 | 4/4 |
| `tune-hyperparameters` | 6/8 | 3/4 | 8/8 | 4/4 |
| **All eight** | 52/64 | 27/32 | 56/64 | 30/32 |

Over both splits, load recall is 79/96 on Sonnet and 86/96 on Opus. The near-miss false-load rate is 0/64 on
each model. The validation columns are the baseline that a later description rewrite is scored against. This
plan changes no description.

### Observed, not scored

These lines report what the tally printed. They add no reading and change no rate.

- **Missed should-load reps:** 27. In 25 of them the rep loaded no skill. In the other 2, `validate-data-L01` on
  both models loaded `bls-data-context` and not `validate-data`.
- **Near-miss siblings:** of the 128 near-miss reps, 98 name a sibling in the set. 81 of those loaded the
  sibling and 17 loaded no skill. The other 30 name a skill outside the set (sibling —).
- **Skills outside the set:** `bls-data-context` 6, `recommend-visualization` 5, `deep-learning` 5,
  `test-driven-development` 2, `optimize-jax` 2, `evaluate-deep-learning` 2, `design-architecture` 2 and
  `systematic-debugging` 1. One built-in skill loaded: `dataviz`, once, on `recommend-causal-design-N08`
  (Sonnet). It was not a load of the target.

## Queries

The split and the sibling of each query. A should-load query has no sibling (—). A near miss names the sibling
that should load instead, or reads "outside the set" when that skill is not one of the eight.

### `explore-data`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `explore-data-L01` | train | — | I just got a new parquet drop of store-level sales from a vendor. Before I do anything with it, give me a first look: row count, column types, nulls per column, and which columns hold a single value. |
| `explore-data-L02` | train | — | We scraped about 40k apartment listings into a CSV last night. Can you profile it in Polars and tell me what looks off? |
| `explore-data-L03` | validation | — | Is the pair (station_id, obs_date) unique in this weather file, or are there repeated rows? Check it with Polars. |
| `explore-data-L04` | validation | — | This raw ingest has values like -1, 9999 and "N/A" scattered through the numeric columns. Which columns use which placeholder codes? I want to know before I start the analysis. |
| `explore-data-L05` | train | — | Our revised payroll file should hold one row for each series, month and release date. Before I join it to anything, confirm that layout and show me how many releases each month has. |
| `explore-data-L06` | train | — | I have an establishment panel by state and quarter. Which states drop in and out over time, and is the panel balanced? |
| `explore-data-L07` | train | — | A data provider sent us microdata on employer payrolls. Start by profiling what we got, then compare its coverage by industry and state with the published QCEW totals. |
| `explore-data-L08` | validation | — | Load claims_2025.parquet lazily and tell me the cardinality of every string column, plus the top values of the ones with fewer than 50 levels. |
| `explore-data-L09` | train | — | First time touching this hospital-visits extract. What's in it? I don't know the schema or what half the columns mean. |
| `explore-data-L10` | validation | — | Some columns in this CSV came through as strings even though they look numeric. Can you find the mixed-type columns and show me example bad values? |
| `explore-data-L11` | train | — | Before I build anything on this survey file, I want a quick profile of it: distributions of the numeric fields, share missing, and any columns that are nearly all blank. |
| `explore-data-L12` | train | — | How many distinct customers, products and dates are in this transactions table, and are there exact duplicate rows? |
| `explore-data-N01` | train | `validate-data` | I'm about to send this summary table of monthly hires to the policy team. Can you double-check that the totals reconcile with the source file before it goes out? |
| `explore-data-N02` | validation | `develop-testing-strategy` | Our ingest job sometimes writes a parquet with a missing column and nobody notices. What tests should guard that job in CI? |
| `explore-data-N03` | train | `recommend-probabilistic-model` | My outcome is the number of insurance claims per policy and most policies have zero. What kind of model fits that? |
| `explore-data-N04` | validation | `bayesian-workflow` | My NumPyro model of store sales throws hundreds of divergences. How do I diagnose them? |
| `explore-data-N05` | train | `recommend-causal-design` | We opened new branches in some towns in 2021. Did that raise local deposits, and how would I figure that out? |
| `explore-data-N06` | train | `track-model-experiments` | I fit six versions of a price model last week and saved nothing about how they differ. How do I keep a proper record of the runs from here on? |
| `explore-data-N07` | train | outside the set | What's the best chart to show the distribution of home prices across ten cities? |
| `explore-data-N08` | train | outside the set | What does the M13 period mean in a BLS time series file? |

### `validate-data`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `validate-data-L01` | train | — | This dashboard number says 1.2 million jobs were added, but the official release says 1.1 million. Before we publish, figure out where the gap comes from. |
| `validate-data-L02` | train | — | I'm about to hand off this parquet of cleaned enrollment counts to the reporting team. Give it a last check for duplicate keys, unexpected nulls and dtype changes compared with last month's file. |
| `validate-data-L03` | train | — | I reran yesterday's pipeline and the totals came out different, but no code changed. Can you help me work out why? |
| `validate-data-L04` | train | — | Our coverage ratio against the official counts is 99.9% in every state. That seems too good. Can you check it? |
| `validate-data-L05` | validation | — | The components of my wage growth breakdown sum to 3.4 but the headline is 3.1. Something is wrong, and this goes in the memo tomorrow. |
| `validate-data-L06` | train | — | Here's my notebook on regional rent growth. I need a skeptical review of the numbers before I present it Friday. |
| `validate-data-L07` | train | — | The ETL finished green, but I'm worried a cached fallback served old data for a few series. How can I confirm what actually ran? |
| `validate-data-L08` | validation | — | Check that this nowcast table only uses figures that were published by each as-of date, before we circulate it. |
| `validate-data-L09` | train | — | My colleague says the merged file is fine. I'd like an independent check before we put our names on it. |
| `validate-data-L10` | train | — | Before the release goes out tomorrow, can you sanity check the state totals in output/final.parquet against the national figure? |
| `validate-data-L11` | validation | — | The share of records with a missing wage jumped from 2% to 15% in this month's output. Is it safe to publish? |
| `validate-data-L12` | validation | — | Go over this estimates table one last time: do the percentages add to 100 within each group, and do the row counts match the input? |
| `validate-data-N01` | train | `explore-data` | I just downloaded a new file of school enrollment by grade. What columns are in it and what do the values look like? |
| `validate-data-N02` | train | `develop-testing-strategy` | We keep shipping parquet files with broken schemas. Which automated checks should I write so the pipeline fails before it writes one? |
| `validate-data-N03` | validation | `track-model-experiments` | I've fit five versions of my demand model and can no longer remember which change made the third one better. How should I keep records from now on? |
| `validate-data-N04` | train | `bayesian-workflow` | How do I write up the posterior results of my hierarchical NumPyro model for a room of managers with no statistics? |
| `validate-data-N05` | train | `recommend-causal-design` | Can a before-and-after comparison of sales tell us whether the price change caused the drop? |
| `validate-data-N06` | train | `tune-hyperparameters` | My gradient boosting model's validation score keeps moving with the learning rate and depth. How should I search over them? |
| `validate-data-N07` | validation | outside the set | My Polars join throws a 'column not found' error after I renamed a field. Can you help me fix it? |
| `validate-data-N08` | train | outside the set | Why do CES payroll numbers get revised in the February release each year? |

### `develop-testing-strategy`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `develop-testing-strategy-L01` | train | — | This scraper package has no tests at all. Where do I start, and what should the first tests cover? |
| `develop-testing-strategy-L02` | train | — | Our jobs-board scraper silently returned an empty table after the site changed its layout. How do I set up tests so that gets caught? |
| `develop-testing-strategy-L03` | validation | — | Should our parser tests hit the live website or use saved HTML pages? We keep getting runs that pass and fail at random in CI. |
| `develop-testing-strategy-L04` | train | — | Our MCMC tests take 20 minutes in CI. How should I split them up with pytest markers so the quick ones run on every push? |
| `develop-testing-strategy-L05` | train | — | How do I write a test that my NumPyro model can recover known parameters from simulated data? |
| `develop-testing-strategy-L06` | validation | — | What tests do I need for a Polars pipeline that writes a parquet table every week? I want to catch schema changes and dropped rows. |
| `develop-testing-strategy-L07` | train | — | I'm refactoring our old forecast code and want to be sure the outputs don't change. What's a good way to pin the current results in tests? |
| `develop-testing-strategy-L08` | train | — | We only have one smoke test that checks the model runs. What would a proper set of tests for this package look like? |
| `develop-testing-strategy-L09` | train | — | How do I test that my as-of join never pulls in a value revised after the reference date? |
| `develop-testing-strategy-L10` | validation | — | Our sampler gives slightly different numbers on every run. How should tests handle the random seed so they stay reproducible? |
| `develop-testing-strategy-L11` | train | — | Write me a plan for testing an httpx client that downloads files from a government site, without calling the site in every test run. |
| `develop-testing-strategy-L12` | validation | — | Which assertions should guard the row count, null share and age of the table our ETL produces each night? |
| `develop-testing-strategy-N01` | train | `validate-data` | Our quarterly report table is ready. Before I send it, can you check that the subtotals add up to the grand total? |
| `develop-testing-strategy-N02` | train | `explore-data` | I got a new scrape of job postings. How many rows, what are the columns, and which ones are mostly empty? |
| `develop-testing-strategy-N03` | train | `bayesian-workflow` | My R-hat values are above 1.05 for two parameters. What should I change in my NumPyro model? |
| `develop-testing-strategy-N04` | validation | `tune-hyperparameters` | How should I set up time-ordered cross-validation folds to pick the regularization strength for my forecast model? |
| `develop-testing-strategy-N05` | train | `track-model-experiments` | I need a log of every model variant I try for the sales forecast, with its backtest score and what changed. |
| `develop-testing-strategy-N06` | validation | `recommend-probabilistic-model` | Should I use a hidden Markov model or a linear Gaussian state space model for regime changes in monthly sales? |
| `develop-testing-strategy-N07` | train | outside the set | Add a function that parses ISO week strings like 2025-W07 into dates. Write its tests before the code. |
| `develop-testing-strategy-N08` | train | outside the set | One test in our suite fails only when it runs after another test. How do I find out why? |

### `recommend-probabilistic-model`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `recommend-probabilistic-model-L01` | train | — | I'm predicting the number of daily website signups and the variance is much bigger than the mean. What model family should I start with? |
| `recommend-probabilistic-model-L02` | train | — | My data are test scores of students nested in schools nested in districts. What modeling approach makes sense? |
| `recommend-probabilistic-model-L03` | train | — | I need to forecast monthly electricity demand with a trend and seasonality, and I'd like uncertainty bands. Which kind of model fits? |
| `recommend-probabilistic-model-L04` | train | — | The outcome is a 1-to-5 satisfaction rating. Should I treat it as continuous or use something else? |
| `recommend-probabilistic-model-L05` | train | — | I have 300 predictors and only 2,000 rows. What approach would you suggest for predicting churn? |
| `recommend-probabilistic-model-L06` | validation | — | We measure time until a customer cancels, but many customers are still active. What kind of model handles that? |
| `recommend-probabilistic-model-L07` | validation | — | I want to find groups of similar neighborhoods from about 20 housing indicators. Clustering, a mixture model, something else? |
| `recommend-probabilistic-model-L08` | train | — | Would a Gaussian process or a simple polynomial fit be better for the relationship between temperature and energy use? |
| `recommend-probabilistic-model-L09` | train | — | I have dozens of correlated regional price series and want a few common drivers out of them. PCA or a factor model? |
| `recommend-probabilistic-model-L10` | validation | — | The outcome is the fraction of each shipment that arrived damaged, between 0 and 1. How should I model it? |
| `recommend-probabilistic-model-L11` | train | — | Before I fit anything: what's a sensible model for counts of hospital admissions by week and by hospital? |
| `recommend-probabilistic-model-L12` | validation | — | I want to predict the 90th percentile of delivery times, not the mean. What method should I use? |
| `recommend-probabilistic-model-N01` | train | `bayesian-workflow` | I've written my negative binomial model in NumPyro. How do I choose priors for the dispersion parameter and check them with prior predictive draws? |
| `recommend-probabilistic-model-N02` | validation | `recommend-causal-design` | Did the new minimum wage reduce teen employment in the places that raised it? What study design should I use? |
| `recommend-probabilistic-model-N03` | train | `explore-data` | Before modeling, I want to know how many weeks each hospital reports and whether some hospitals have gaps. Can you profile the panel? |
| `recommend-probabilistic-model-N04` | train | `track-model-experiments` | I've tried Poisson, negative binomial and zero-inflated versions of my model. How do I keep track of which one is ahead and why? |
| `recommend-probabilistic-model-N05` | validation | `tune-hyperparameters` | How many mixture components should my model have? I'd like to pick it with cross-validation without overfitting. |
| `recommend-probabilistic-model-N06` | train | `validate-data` | My fitted model's regional predictions don't add up to the national total in the report. Can you check before it's published? |
| `recommend-probabilistic-model-N07` | train | outside the set | Design a transformer in Flax NNX that predicts the next token for a small text corpus. |
| `recommend-probabilistic-model-N08` | train | outside the set | Which plot should I use to compare forecast errors across five models? |

### `bayesian-workflow`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `bayesian-workflow-L01` | train | — | Write a NumPyro model for weekly store sales with a store-level random intercept, and fit it with NUTS. |
| `bayesian-workflow-L02` | train | — | My sampler reports 47 divergent transitions after warmup. What do I do about that? |
| `bayesian-workflow-L03` | train | — | How do I compare two fitted NumPyro models with LOO and decide whether the difference is meaningful? |
| `bayesian-workflow-L04` | train | — | I need help picking priors for a logistic regression of loan default on income and age, then checking them by simulation. |
| `bayesian-workflow-L05` | validation | — | The effective sample size for my variance parameter is only 80. Is that a problem, and how do I fix it? |
| `bayesian-workflow-L06` | validation | — | Turn my posterior draws into a short summary for executives: what the effect probably is and how sure we are about it. |
| `bayesian-workflow-L07` | train | — | Fit a local level model to monthly unemployment claims in NumPyro and give me the filtered trend with intervals. |
| `bayesian-workflow-L08` | train | — | How do I check whether my model's predictive intervals are calibrated, using PIT values? |
| `bayesian-workflow-L09` | validation | — | How sensitive are my posterior estimates to the prior on the group-level standard deviation? Show me how to check. |
| `bayesian-workflow-L10` | validation | — | Convert my NumPyro MCMC output to an ArviZ object and plot the trace and the 94% HDI for each parameter. |
| `bayesian-workflow-L11` | train | — | My multilevel model of crime rates pulls the small towns a long way toward the overall mean. Is that expected, and how do I explain it? |
| `bayesian-workflow-L12` | train | — | Build a Poisson regression with an offset for exposure in NumPyro, sample it, and report the posterior for the rate ratio. |
| `bayesian-workflow-N01` | train | `recommend-probabilistic-model` | Which model should I use for daily counts of bike rentals that depend on the weather? |
| `bayesian-workflow-N02` | train | `track-model-experiments` | I have eight model variants with their ELPD values in a spreadsheet. Help me set up a proper log so I can tell which won and why. |
| `bayesian-workflow-N03` | train | `tune-hyperparameters` | Should I raise target_accept to 0.95 or increase max_tree_depth? I want a systematic way to choose these sampler settings. |
| `bayesian-workflow-N04` | train | `develop-testing-strategy` | How should I test our NumPyro model code in CI without running a full MCMC chain each time? |
| `bayesian-workflow-N05` | validation | `recommend-causal-design` | We want to know whether a tutoring program raised test scores. Students chose to join. What design could identify the effect? |
| `bayesian-workflow-N06` | train | `explore-data` | Before I build a model of hospital stays, can you profile the admissions file: null counts, odd codes, duplicate records? |
| `bayesian-workflow-N07` | train | outside the set | Train a small convolutional network in JAX to classify satellite image tiles. |
| `bayesian-workflow-N08` | validation | outside the set | Make an Altair chart of monthly sales by region with one small panel per region. |

### `recommend-causal-design`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `recommend-causal-design-L01` | train | — | Several states raised their minimum wage in 2023 and others didn't. How should I estimate the effect on restaurant jobs? |
| `recommend-causal-design-L02` | train | — | Our app rolled out a new onboarding flow to half the users at random. How do I analyze whether it improved retention? |
| `recommend-causal-design-L03` | validation | — | Students just above a test-score cutoff get a scholarship. Can I use that to learn whether the scholarship raises graduation? |
| `recommend-causal-design-L04` | validation | — | Did the city's congestion charge actually cut traffic, or were trips already falling? What approach would answer that? |
| `recommend-causal-design-L05` | train | — | Customers who used the loyalty card spent more. Is that the card's effect, or are those just different customers? |
| `recommend-causal-design-L06` | train | — | Only one region adopted the new tax policy. Is there a way to build a comparison region from the others? |
| `recommend-causal-design-L07` | train | — | I'd like to draw a diagram of what affects both job training take-up and earnings, so I know what to adjust for. |
| `recommend-causal-design-L08` | train | — | Distance to the nearest clinic affects whether people get screened. Could I use it as an instrument for the effect of screening on outcomes? |
| `recommend-causal-design-L09` | validation | — | A new safety rule started in March 2022. With monthly accident data from 2018 on, how should I test whether it worked? |
| `recommend-causal-design-L10` | validation | — | Patients' treatment changes over time depending on how they respond. How do I estimate the effect of staying on the drug? |
| `recommend-causal-design-L11` | train | — | Can observational data on remote workers tell us whether remote work lowers productivity, or is that question hopeless here? |
| `recommend-causal-design-L12` | train | — | Should I use matching or weighting to compare firms that took the subsidy with firms that didn't? |
| `recommend-causal-design-N01` | validation | `recommend-probabilistic-model` | What model should I use to predict which customers will cancel next month? I just need good predictions. |
| `recommend-causal-design-N02` | train | `bayesian-workflow` | I've set up a varying-intercepts model by state in NumPyro. Fit it and check the convergence diagnostics. |
| `recommend-causal-design-N03` | train | `explore-data` | Before the policy study, show me which states are in the panel each year and how many firms each has. |
| `recommend-causal-design-N04` | train | `validate-data` | My effect estimate table is going in a report tomorrow. Check that the numbers match the regression output and the counts match the data. |
| `recommend-causal-design-N05` | train | `track-model-experiments` | I've run six versions of my sales forecast with different features. Which one should we ship, and how do I document why? |
| `recommend-causal-design-N06` | train | `tune-hyperparameters` | How do I choose the penalty strength for a lasso regression with grouped data so I do not leak across groups? |
| `recommend-causal-design-N07` | validation | `develop-testing-strategy` | What tests should our package have for the function that estimates treatment effects, so a refactor cannot silently change the numbers? |
| `recommend-causal-design-N08` | train | outside the set | Plot the monthly accident counts before and after March 2022 with a clear marker for the change. |

### `track-model-experiments`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `track-model-experiments-L01` | validation | — | I've now fit about ten versions of my demand model with different priors, and I've lost track of what each one changed. Help me get organized. |
| `track-model-experiments-L02` | train | — | Set up a simple log for my forecasting runs: what changed, the backtest score, and a note on why I kept or dropped it. |
| `track-model-experiments-L03` | train | — | I compared four model variants by LOO. Which one should we put into production, and how do I record the decision? |
| `track-model-experiments-L04` | validation | — | How do I know when to stop trying new versions of this model? Each tweak gains less and less. |
| `track-model-experiments-L05` | train | — | My new forecast models all beat each other by tiny margins. Should they also be compared against a seasonal naive forecast? |
| `track-model-experiments-L06` | train | — | I want to rank my gradient boosting variants by their five-fold CV scores, all with the same folds, and keep a record of each. |
| `track-model-experiments-L07` | validation | — | Last month a model version scored better and I can't reproduce what was different about it. How should I track runs so this doesn't happen again? |
| `track-model-experiments-L08` | train | — | Compare these three forecasting variants with leave-future-out validation and tell me which to keep. |
| `track-model-experiments-L09` | validation | — | I keep a folder per model variant with plots and fit objects. What should a summary across those folders look like? |
| `track-model-experiments-L10` | train | — | Two of my model versions differ in both the likelihood and the predictors. How should I record that so a later reader knows what drove the gain? |
| `track-model-experiments-L11` | train | — | We're choosing between five candidate churn models scored on the same holdout. Write up a comparison table and a recommendation. |
| `track-model-experiments-L12` | train | — | Every week I try a new idea for the inflation nowcast. I'd like one place that lists each attempt and its score against the baseline. |
| `track-model-experiments-N01` | train | `tune-hyperparameters` | Search the learning rate and number of trees for my boosting model with Optuna, using 5-fold CV. |
| `track-model-experiments-N02` | train | `bayesian-workflow` | How do I compute and interpret the ELPD difference and its standard error between my two NumPyro models? |
| `track-model-experiments-N03` | train | `recommend-probabilistic-model` | For counts of complaints per branch, should I start with a Poisson or a negative binomial model? |
| `track-model-experiments-N04` | train | `validate-data` | The winning model's forecasts go to the board on Monday. Check the published table against the model output before it goes out. |
| `track-model-experiments-N05` | validation | `develop-testing-strategy` | How do I write regression tests that fail if a refactor changes my model's fitted coefficients? |
| `track-model-experiments-N06` | validation | `explore-data` | I've got a new panel of weekly prices from a vendor. Profile it before I start building any forecasting models. |
| `track-model-experiments-N07` | train | outside the set | I trained three neural network checkpoints with different seeds. How should I compare them fairly? |
| `track-model-experiments-N08` | train | outside the set | Should our team standardize on DuckDB or Polars for the forecasting pipeline? I want the decision written down with its trade-offs. |

### `tune-hyperparameters`

| Id | Split | Sibling | Query |
|---|---|---|---|
| `tune-hyperparameters-L01` | train | — | Pick the regularization strength for my logistic regression without leaking information. What CV setup should I use? |
| `tune-hyperparameters-L02` | train | — | My random forest overfits. Help me search over max depth and minimum leaf size in a sensible way. |
| `tune-hyperparameters-L03` | train | — | I'm forecasting weekly demand. How should I set up cross-validation folds so the hyperparameter search doesn't peek at the future? |
| `tune-hyperparameters-L04` | train | — | Run an Optuna study over the learning rate, batch size and dropout for my small neural network, with early stopping. |
| `tune-hyperparameters-L05` | train | — | How many hidden states should my HMM have? I'd like a principled way to pick it. |
| `tune-hyperparameters-L06` | validation | — | My data have repeated measurements per patient. Which cross-validation splitter should I use when choosing model settings? |
| `tune-hyperparameters-L07` | validation | — | What AR order should my time series model use, and how do I choose it without overfitting the history? |
| `tune-hyperparameters-L08` | validation | — | Is it even worth searching hyperparameters for this model with only 400 rows, or should I keep the defaults? |
| `tune-hyperparameters-L09` | train | — | How many spline knots should I use in my GAM for temperature, and how do I pick that number? |
| `tune-hyperparameters-L10` | validation | — | I have a budget of about 50 trials for an expensive model. What search strategy gets the most out of them, and should I stop bad trials early? |
| `tune-hyperparameters-L11` | train | — | The SVI fit of my NumPyro model is unstable. How do I choose the learning rate and the number of steps? |
| `tune-hyperparameters-L12` | train | — | After the search, how do I pass the best configuration on so it gets compared fairly with my other model versions? |
| `tune-hyperparameters-N01` | train | `track-model-experiments` | I've got three finished model variants with backtest scores. Help me record them and decide which to ship. |
| `tune-hyperparameters-N02` | train | `develop-testing-strategy` | How do I test that our pipeline never uses a data vintage published after the as-of date? |
| `tune-hyperparameters-N03` | train | `bayesian-workflow` | My NUTS chains disagree with each other and R-hat is 1.3. What's wrong with my model? |
| `tune-hyperparameters-N04` | validation | `recommend-probabilistic-model` | I'm modeling counts of website errors per hour. Which model family should I start with? |
| `tune-hyperparameters-N05` | train | `explore-data` | Before tuning anything, I want to know what is in this feature table: types, null shares, and which columns are constant. |
| `tune-hyperparameters-N06` | train | `validate-data` | The model scores in my slide deck don't match what I got when I reran the notebook. Which is right before I present it? |
| `tune-hyperparameters-N07` | validation | outside the set | My JAX training step recompiles on every call. How do I stop that? |
| `tune-hyperparameters-N08` | train | outside the set | My transformer's loss spikes and then goes to NaN partway through training. What's going on? |
