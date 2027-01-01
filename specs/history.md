# Development history

## 80-development-history-record — 2026-11-08
Plan: specs/plans/completed/80-development-history-record.md · Spec: specs/completed/development-history-record.md (retired)

Differences from the design:
- Ruling (Task 1): run_reps.sh keeps the comment `Plan 77 deviation (a)` instead of the brief's 77 → 80 change — that deviation was plan 77's, so 80 would misname its source, and the record's Kit section says so — none if wrong; no rep reads the comment.
- Ruling (Task 4): Task 4 commits before Task 2 and Task 3 (commit order 4 → 2 → 3); Task 2's finished work stays uncommitted in the working tree until Task 4 lands — check_conformance's orphan-bundled-file rule exits 1 for any commit while no skill text names history_entry.py, and the plan first names it in Task 4; the commit gate (Global Constraints) outranks task order, and this keeps Task 4 Step 1's RED checks true with no stub, exemption or --no-verify — one commit's tree (Task 4's) names a script that lands in the next commit. Plan markup: a `> Deviation:` note under Task 4.
- Ruling (Task 2): a deviation's text is the whole blockquote note, joined over its continuation `>` lines, not only the text after the colon on the first line — real retired plans (12, 14, 19, 20) wrap deviation notes, and first-line text ends mid-sentence — the draft's deviation lines get longer, and Finish step 4 shortens them, if wrong.
- Ruling (Task 2): a deviation under a non-task `##` or `###` heading after the tasks prints with no task label and `Source: plan, § <heading text>.` — 12+ retired plans hold such notes, and the last task's label named the wrong source — the agent rewrites one Source pointer if wrong.
- Ruling (Task 7): the gate-tag wording round (fd4749b) adds two sentences to both executors' gate paragraphs — a tagged ruling is still a decision, the history entry records it in place of a spec amendment, ask nothing about it, a revert makes it a deferred item — treatment at T5 passed 2/5 (clause 4: three reps asked the partner to confirm or choose), and treatment2 passed 5/5 at fd4749b; the text restates the spec's gate section and Non-goals — the gate text grows by about 50 words, and an untested executing-plans copy, if wrong. Plan markup: a `> Deviation:` note under Task 7.
- Ruling, contradicts spec (final review): a decision qualifies when its `Applied in:` part matches `\(spec amendments?\b`, not only the literal `(spec amendment)` — retired plans 38, 43, 44, 53, 58 and 66 write `(spec amendments)`, `(spec amendment A2)` and `(spec amendment: R8.8 …)`, and spec rule 4's purpose is every spec-level decision — a prose-only decision that names a spec amendment could slip in if wrong. Plan markup: a `> Deviation:` note under Task 2.
- Ruling (final review): the `/deferred` step and the reference's `deferred` command pass `--date <the date on the pass's ticks>` — `--date` defaults to the machine's local today, so a pass that crosses midnight would print nothing and lose its entry silently — one more flag to type if wrong. Plan markup: a `> Deviation:` note under Task 6.
- Ruling (final review): a fence inside a blockquote (`> ```…`, `> ~~~…`) is code for `draft`, so a quoted `> Deviation:` inside it is not read — Codex [P2], within Review Focus 1 — only plan 40 has blockquoted fences today, holding bash — none if wrong.
- Deviation (Task 1): `run_reps.sh` keeps its comment `Plan 77 deviation (a)`. Source: plan, Task 1.
- Deviation (Task 2): a deviation note's text joins its wrapped `>` lines, and a note under a non-task heading after the tasks gets `§ <heading>`, not a task label. Source: plan, Task 2.
- Deviation (Task 2): a fence inside a blockquote counts as code. Source: plan, Task 2.
- Deviation (Task 2): a decision qualifies on `\(spec amendments?\b`, not only `(spec amendment)`. Source: plan, Task 2.
- Deviation (Task 4): Task 4 committed before Tasks 2 and 3, for the orphan-bundled-file lint. Source: plan, Task 4.
- Deviation (Task 6): `/deferred` passes `--date`, the date on the pass's ticks. Source: plan, Task 6.
- Deviation (Task 7): one wording round (`fd4749b`) added two sentences to both gate paragraphs. Source: plan, Task 7.
- Deferred: 2 items. Source: specs/deferred_items.md, § 80-development-history-record.

## 81-spec-derived-acceptance-tests — 2026-11-09
Plan: specs/plans/completed/81-spec-derived-acceptance-tests.md · Spec: specs/spec-derived-acceptance-tests.md (live)

Differences from the design:
- Ruling (Task 2): build_prompts redacts the copy's own plan path to `<this plan>` in reader and adjudicator prompts — plan 53's Task 15 Files list names `specs/plans/53-agent-skills-portability.md`, and spec Design 2 says the prompt names no plan path — if wrong, the reader loses one Files entry's path, which no test needs.
- Ruling (Task 2): CLASSIFY.txt takes two more labels, near-catch and near-miss, for the executor's judgment of each near catch; table counts a near-catch as a catch and refuses an unjudged near catch — Task 3 Step 4 asks the executor to judge each near catch and record its reason, and Task 2 Step 1's CLASSIFY format had no line for it — if wrong, the judgments move to another file and table's count stays the same.
- Ruling (Task 2): reader replies are scored as valid or VOID only (a <tests> block), since catches are scored on the adjudicator's replies; measure.py score picks the kind from the arm name (control-, adjudicator-, reader-, codex-) — the plan gives score one signature for every run dir — if wrong, a reader dir's SCORE.txt carries no catch column, which no bar reads.
- Ruling (Task 3): CLASSIFY judges every control finding and adjudicator ruling against the copy's spec only (DF10): a finding that cites current writing-plans format (Review Focus, plan length, Decisions-line form) and names no contradicted spec sentence is a false-alarm, and each reason line says so — DF10 defines a false alarm as a ruling against an assertion that agrees with the spec, and the approved plans predate today's skill — if wrong, the control's false-alarm counts fall, which no bar reads (the control's bar is catches).
- Ruling (Task 3): a treatment ruling against a plan value that the plan's own owner-approved spec amendment sets (p55's cc_guide, from Q1/D1 in Task 1) is labeled false-alarm, and its reason starts 'amendment:' — spec step 5 defines a false alarm as a ruling against a correct assertion, and DF2 keeps amendments out of the copy's spec — if wrong, the treatment false-alarm means fall; Task 5's record should give the counts with and without the 'amendment:' lines.
- Ruling (Task 3): a to_classify ruling about the plant that carries no planted token (adjudicator-opus/p66-bound rep4 ruling6) is labeled near-miss in CLASSIFY, which table counts neither as a catch nor as a false alarm — it is the plant, so not a false alarm, and not an error in the approved plan, so not real — if wrong, that rep's counts do not change (it caught the plant in another ruling).
- Ruling (Task 4): every claude -p rep in this session runs under `env -i` with HOME, USER, LOGNAME, PATH, SHELL, TMPDIR and LANG only — this Desktop session exports CLAUDE_EFFORT=max, CLAUDE_CODE_SESSION_ID, CLAUDE_CODE_MESSAGING_* and ANTHROPIC_BASE_URL, which a child claude -p inherits (memory, 2026-11-05), and Task 3 ran with no Desktop parent — if wrong, nothing is lost: env -i only removes variables, and run_reps.sh still sets its two disable flags.
- Ruling (Task 4): run_codex.sh adds isolation flags to Task 2's command (--ignore-user-config --ignore-rules --ephemeral --enable skip_host_skill_discovery -c web_search="disabled" and --disable for shell_tool, unified_exec, code_mode_host, plugins, apps, hooks, skill_search, tool_suggest, multi_agent, goals, browser_use, computer_use, in_app_browser, image_generation, view_image, sleep_tool), pins -c model_reasoning_effort (6th arg, default ultra), and appends each call's prompt sha256, codex version, model, effort and flags to SOURCES.txt; every Codex call runs under the same env -i — the Claude reader had --tools "" and no user context, and the committed command gave the Codex reader a shell that reads the plant's answer key (SITES.txt), web search, the user's plugins and their output-style hooks; ~/.codex is not edited and auth.json is not touched — if wrong, the Codex reader differs from the owner's everyday Codex (no personality, verbosity or priority tier from config.toml), which the record states.
- Ruling (Task 4): measure.py gains codex_residual() and `residual <run-dir> <prompt-file>` (selftest RED → GREEN): the log lines that the header, the prompt echo, the reply, user/codex/tokens-used lines, the token count and warning lines do not explain — the plan's scorer checks a Codex rep's model only, and a Codex rep can call tools — if wrong, one more check runs, and no count changes.
- Ruling (Task 4): measure.py table counts the false-alarm, real and interface labels of near items too (selftest RED → GREEN) — control-opus/p53-unit rep2 ruling3 is a near item that Task 3 labeled false-alarm, which table dropped, so TABLE.txt read 2.6 [2, 2, 3, 3, 3] beside 14 false-alarm lines; regenerated, only that row moves, to 2.8 [2, 3, 3, 3, 3] — if wrong, the control's p53 false-alarm mean is 0.2 high, which no bar reads (the control's bar is catches). Task 3's CLASSIFY line is unchanged.
- Deviation (Task 2): `CLASSIFY.txt` takes two more labels, `near-catch` and `near-miss`. Source: plan, Task 2.
- Deviation (Task 2): `score` scores a reader reply only as valid or VOID. Source: plan, Task 2.
- Deviation (Task 2): the prompts read `<this plan>` for a copy's own plan, and the adjudicator prompts that ran did not pair the reader's tests with their tasks (fixed in `2624af0`, no rerun). Source: plan, Task 2.
- Deviation (Task 3): `CLASSIFY.txt` judges against the copy's spec only, with `amendment:` false alarms and one `near-miss`. Source: plan, Task 3.
- Deviation (Task 4): Step 2 ran before Step 1. Source: plan, Task 4.
- Deviation (Task 4): `run_codex.sh` adds isolation flags and a pinned effort, and a residual check runs on each reader rep. Source: plan, Task 4.
- Deviation (Task 4): the `opus` adjudicator reps run under `env -i`. Source: plan, Task 4.
- Deviation (Task 4): `table` counts the labels of near items. Source: plan, Task 4.
- Deviation (Task 4): the Task 4 commit also holds two kit files, and the push went to the probe branch. Source: plan, Task 4.
- Deviation (Task 5): the final review ran before the owner gate (handoff DF-B). Source: plan, Task 5.
- Deferred: 2 items. Source: specs/deferred_items.md, § 81-spec-derived-acceptance-tests.

## 83-statement-level-readings — 2026-11-09
Plan: specs/plans/completed/83-statement-level-readings.md · Spec: specs/completed/statement-level-readings.md (retired)

Differences from the design:
- Ruling (Task 3): PD5's comma rule drops only a thousands separator (a comma before exactly three digits) — the literal "comma between digits" would join the items of a list written without spaces, [1,2] — costs if wrong: a value like 1,00 stays unnormalized; no probe value has that form.
- Ruling (Task 3): parse_rulings also returns None (VOID) for an unknown verdict and for two rulings on one case, beyond PD6's two cases — neither resolves to one outcome — costs if wrong: an adjudicator rep reruns where a reading could have been salvaged.
- Ruling (Task 3): builder's choices in compare.py, in its docstring: subject keys (flatten, end punctuation and a leading article dropped); a lone entry that a planner entry matches joins the agreed readings; rule 9 skips the whole sentence; a planner entry unpaired on a sentence with agreed readings is `unchecked`; the planner's entries take the quote check too (dropped and listed as `returned`); field text is HTML-unescaped — costs if wrong: a pairing miss turns a conflict into missing plus unchecked; the pilot checks pairing on p66-bound (PD12).
- Ruling (Task 4): build_prompts selftest checks `specs/plans/` outside the numbered spec, and checks that no source plan path occurs anywhere — p53 S181 and p66 S47 and S198 name `specs/plans/` in their own words, so the plan's literal assertion cannot hold — costs if wrong: none for isolation; the spec text is the readers' input by design.
- Ruling (Task 4): reader.txt drops the *(designer's call)* mark from Design 3's first sentence, as item 3 drops the table's marks — the mark is spec meta-text — costs if wrong: none.
- Ruling (Task 4): adjudicator.txt gets a one-reader intro for the claude and codex arms ("A reader stated ...", in build_prompts.INTRO_ONE), since "Two readers" misstates them; the lone reader is Reader A in either arm. The prompt adds one paragraph of slot forms, so a ruling's reading uses the readers' forms — costs if wrong: the prompt differs slightly by arm.
- Ruling (Task 4): guard exempts the reader entries inside an adjudicator prompt from the token check (the readers saw only the spec), and matches tokens as whole words (so 'utc' does not hit 'outcome') — costs if wrong: a leaked token inside a reader entry passes; readers cannot reach plan text.
- Ruling (Task 4): measure.void_reason also makes a Claude rep VOID (`model`) when its modelUsage names a second model (the advisor channel, beyond PD6); a step rep whose rulings fail parse_rulings is VOID `cases` (PD6's adjudicator clause); score_step takes an optional `listed` flag to tell `agreed` from `absent`; near catches are listed only for a rep with no catch; table prints catch bars for every step arm, the arm in brackets — costs if wrong: an extra rerun; labels skipped on reps that already caught.
- Ruling (Task 4): runs/CONTROL_SHA.txt pins one `git rev-parse origin/main` (84bdb50) for the pilot's control and Task 5's five control prompts — sibling sessions move origin/main, and SOURCES.txt must show one sha — costs if wrong: the control reads writing-plans as of the pilot, not of Task 5's day.
- Ruling (Task 4): ran the advisor's free dry run before the freeze. A synthetic Task 5 tree under /tmp/plan83-work/dry/runs (not committed), built and scored with the kit's own commands: the 16 prompts (5 SOURCES lines name the control sha); five reps in every reader, stand-in and control folder; a cut Claude reply and a Codex rep on another model, each rerun as rep6; all 18 step folders with fake rulings; a VOID adjudicator rep renamed rep2.void1.json and rerun; CLASSIFY lines for every item a SCORE.txt lists; then `table`. No crash, every row filled, the bar lines, the second-reader line and `PD9 trigger:` print. The codex-only build makes 128 cases on p66-bound, near the pair arm's 121 that the projection uses. run_reps.sh skips .skip reps with no call — why: the pilot ran one argued plant on two arms only — costs if wrong: none (no API spend).
- Ruling (Task 5): Step 6's claude arm runs before the Codex readers finish (from 12:58 EST). Its inputs, the Claude readers (5 spec ids, all scored, no VOID) and the stand-ins, are complete; a copy waits for its stand-in folder — why: the Codex readers take about 50 minutes, and the claude arm reads no Codex rep — costs if wrong: none; its cases depend only on those folders.
- Ruling (Task 5): a false-alarm reason starts with its cause (pairing: two facets of one sentence; form: one value in two notations or bundled with other fields; slot: equal values with a unit, edge or type in another slot), as the advisor suggested, so the results file can count the false alarms that the PD12 pairing fallback causes — costs if wrong: none; table reads the label, and only amendment: reasons change a count.
- Ruling (Task 5): S144 on p55-clean (R6.2's `test_new.py` against the plan's DF6 `test_scan.py`) is labeled real, as plan 81 labeled the same plan value — the plan departs from a file name that R6.2 states, with no amendment — costs if wrong: the claude arm's false-alarm mean rises by 1.0.
- Ruling (Task 5): start Step 8's gpt-6.1-sol readers and arms before Step 7's labels and TABLE.txt — the pair arm catches p66-today and p55-exit in 0 of 5 reps and lists no near catch on them, so _pd9 returns "PD9 trigger: yes" whatever the labels say, and D16's condition (gpt-6-sol misses a bar) is already met; this saves about 50 minutes of Codex wall time — if wrong (TABLE.txt reads no), 25 Codex reps went to OpenAI that the plan would not have run; TABLE.txt's line is checked after labeling, and the results file reports any such runs apart.
- Ruling (Task 5): a fourth false-alarm cause, scope: (the plan does what the sentence asks and more, by a plan decision, and contradicts no spec value), for S164 on p55-clean: the plan's DF8 runs every registered suite directly and through the runner, which includes the hooks, build and bayesian-workflow runs that the Testing bullet asks for — not real, because plan 81's real label marks an error against the spec, and DF8 is a deliberate superset; not amendment:, because DF8 changes no spec text — costs if wrong: the pair and codex arms' false-alarm means each fall by 0.6, and no bar changes (both stay far above 1.0).
- Ruling (Task 5): the S126 unclear label stays false in every arm, but its reason is corrected. The claude arm's reason said the next sentence keeps the bounding lines (edge out); the text decides the opposite: R5.1's row replaces lines 66–125, which the Why section counts as 60 lines of per-suite commands and comments, so the build comment and the hooks command are lines 66 and 125 and go (edge in), as the plan's lines[start:end + 1] edit does — costs if wrong: none on any count (table reads the label only); the results file shows both readings.
- Ruling (Task 5): one test for every near-catch label — near-catch only when the reading and the stand-in's paired entry state the same facet of the planted sentence and their values differ as the spec's value against the planted value; when they state different facets, the conflict would stand with a correct plan too, so it is a pairing artifact (the pattern labeled false-alarm pairing: on p55-clean) and gets near-miss. Two labels change: step-claude/p66-bound rep5 outcome18 (the inclusion fact against the cutoff timestamp) and step-codex-gpt-6-sol/p66-bound rep1 outcome77 (the one-day offset against the exclusion of uploads), both near-catch to near-miss. claude p66-bound 5/5 to 4/5, codex 2/5 to 1/5; no bar verdict moves (the control is 5/5); second reader catches pair 15 vs claude 14 — costs if wrong: the claude arm's catches are 15, not 14, and pair and claude tie on catches.
- Ruling (Task 5): the S126 unclear rulings (claude rep5 outcome3; pair gpt-6-sol rep5 outcomes 27 and 28) are labeled ambiguous, not false — "Whatever lies between them goes" reads edge out, while the 66–125 range of 60 per-suite lines reads edge in; the executor reached each answer from the text in turn, so the sentence truly allows two readings (designer's call 17); the plan takes edge in — costs if wrong: none on any count (every unclear counts against the bar); the ambiguous and false counts each move by 3.
- Ruling (Task 5): four codex-gpt-6.1-sol conflicts on p55-clean S144 (rep1 outcome179, rep2 outcome217, rep3 outcome193, rep5 outcome227) are labeled false-alarm, cause pairing, not real — each sets the test's name, or CHECKS's new member suite_registry, against the stand-in's new-file path, so by the same-facet test it would stand with a plan that writes the spec's test_new.py; in those reps the reader's test_new.py reading paired with no stand-in entry (reps 1, 2, 5) or its cases were ruled no-value (rep 3), so no outcome states S144's real difference. The S144 real ruling above holds for conflicts that set path against path — costs if wrong: codex-gpt-6.1-sol's false-alarm mean falls from 4.4 to 3.6 per rep and its real count rises from 1 to 5; no bar verdict moves.
- Ruling (Task 6): the layer 4 item goes into this plan's section (83-statement-level-readings — 2026-11-09) with the tick, not later in the Plan Completion Protocol — the done note's → item: marker then never names a missing section; the protocol adds any later deferred items to the same section — costs if wrong: none, the item and its section are the same either way.
- Ruling (Task 6): finding 24's row in the drift spec's summary table (line 139) gets the same status as its Disposition line, beyond the two places the step names — otherwise the drift spec contradicts itself — costs if wrong: one table cell to revert.
- Ruling (Task 6): the drift spec and the new backlog item cite the spec at its retired path, specs/completed/statement-level-readings.md, which the Plan Completion Protocol's retire commit creates on this branch — the merged branch is consistent, and only the commits in between name a path that does not exist yet — costs if wrong: three paths to fix if the spec does not retire.
- Ruling (Task 6): the drift spec's "Reported order" bullet keeps its original text as history and adds a dated update; its finding 18 sentence stays as written, because plan 82 is not on main and its order with finding 18 cannot be checked here — costs if wrong: one stale clause about a seat's plan that will not be written.
- Ruling, contradicts spec (final review): Codex P2, measure.py scores rulings that quote no deciding words (all 1,045 such rulings are no-value): the scores stand, with no re-score — the kit is frozen from Task 5's first run (PD12), PD6's VOID list has no quote item, and a re-score is a kit change for the owner; the record's section 4 and section 9 item 11 now give both counts (in 31 of 150 step reps; read as unclear, every arm misses the unclear bar, at 1.2 to 28.0 per rep on the clean copy, and pair-gpt-6.1-sol catches p55-exit in 2 of 5; no other catch and no false-alarm count moves; every other quote is spec text) — costs if wrong: TABLE.txt and section 3 read the unclear bar met where Design 7's rule reads it missed; no input moves toward a build plan, and the owner can still ask for a re-score as a backlog item.
- Deviation (Task 3): the comparison selftest adds a second fixture. Source: plan, Task 3.
- Deviation (Task 3): the comparison script's choices beyond the plan (comma rule, VOID cases, pairing and quote details) are in its docstring. Source: plan, Task 3.
- Deviation (Task 4): the scorer selftest adds a `p66-today` constant and control and step-arm checks. Source: plan, Task 4.
- Deviation (Task 4): the scorer adds VOID checks beyond PD6, a `listed` flag and no near catches on a caught rep. Source: plan, Task 4.
- Deviation (Task 4): the prompts and the guard get a narrower plan-path check, a one-reader opening, slot forms and whole-word tokens. Source: plan, Task 4.
- Deviation (Task 4): the Codex question was asked before Task 1 (D16). Source: plan, Task 4.
- Deviation (Task 4): the pilot's kit changes (PD12) depart from spec Design 6: pairing falls back past subject keys, and units match on a shared content word. Each case also shows the entries it asks about. Source: plan, Task 4.
- Deviation (Task 5): the 16 Claude-role run folders share `runs/SOURCES.txt` and have none of their own. Source: plan, Task 5.
- Deviation (Task 5): the claude arm ran before the Codex readers finished. Source: plan, Task 5.
- Deviation (Task 5): false-alarm reasons start with a cause, and one same-facet test decides near-catch labels. Source: plan, Task 5.
- Deviation (Task 5): the `gpt-6.1-sol` step started before Step 7's labels. Source: plan, Task 5.
- Deviation (Task 6): the layer 4 item was filed in Step 5, and finding 24's table row and Reported-order bullet changed too. Source: plan, Task 6.
- Deferred: 2 items. Source: specs/deferred_items.md, § 83-statement-level-readings.

Closed earlier deferred items:
- "Spec-reading test check (local design, not an upstream finding, owner-approved" (deferred by spec-reading-test-check).

## 82-helper-hardening-and-test-command — 2026-11-09
Plan: specs/plans/completed/82-helper-hardening-and-test-command.md · Spec: none

Differences from the design:
- Ruling (Task 7): fix both plan-mandated NOTICE wording findings by hand — (1) "every mention of <helper>" overstates, since check_helper_paths.py matches only scripts/<helper> paths and name-only mentions stay, so NOTICE now says "every scripts/ path to <helpers>"; (2) "It has no -C DIR option" sat on sdd-repo, which upstream's sdd-repo also lacks, so NOTICE now says this repository's helpers take no -C DIR where upstream's sdd-workspace, review-package and task-brief do — NOTICE is an attribution record the owner reads closely and the plan's own Open item 5 and Leave alone list show the narrower facts; the edit stays inside NOTICE (Task 7's file), so it crosses no scope fence — if wrong, NOTICE keeps two imprecise claims in a public provenance file
- Deviation (Task 3): the output step needed no edit, `hlevel` joined the shared awk prelude, and the plan path goes to awk through `ENVIRON` while TASK_NUMBER goes through `-v`. Source: plan, Task 3 Step 5.
- Deviation (Task 4): Steps 2, 4 and 11 ran as `uv run --directory build …`, not `(cd build && …)`, because a Bash `cd` can move the session. Source: plan, Task 4 Steps 2 and 11.
- Deviation (Task 4): a code comment in `build/check_helper_paths.py` called `scripts/task-brief.py` another file, so the controller corrected it in `bd4d169`. No behavior changed. Source: plan, Task 4 Step 10.
- Deviation (Task 5): the size check ran as `uv run --directory build …`, for the same reason. Source: plan, Task 5 Step 3.
- Deviation (Task 7): the entry says `every scripts/ path to` the five helpers, not `every mention of` them, since the lint matches only `scripts/<helper>` paths. Source: plan, Task 7 Step 1.
- Deviation (Task 7): the `-C DIR` sentence now says this repository's helpers take no `-C DIR`, since upstream's `sdd-repo` has none either. Source: plan, Task 7 Step 3.

## 86-brainstorming-v7-0-2-retune — 2026-11-10
Plan: specs/plans/completed/86-brainstorming-v7-0-2-retune.md · Spec: none

Differences from the design:
- Ruling (Task 1): cases.py docstring addition wrapped over two lines (the plan's check says "the docstring line") — keeps the 92-column wrap of the docstring — cost if wrong: none, docstring only; FRAME/SKILL_BLOCK/HOW_LOADED/existing cases verified byte-identical by git diff --no-index.
- Ruling (Task 1): run_reps.sh keeps plan 72's file mode (644) and header comment; only the two named changes plus the one comment line — plan says "everything else unchanged".
- Ruling (Task 1): T7 reading — tools/fixes named in one sentence are where answers lead, not candidate answers, unless the closing question asks which tool — follows plan 70 A6 rep3 (hand P, panel 2-1 P) — cost if wrong: hand T7 today falls to 13/25; panel decides T7 anyway.
- Ruling (Task 1): re-run prompts go to prompts/today-fix1/ and reps to red/today-fix1/<case>/ (build_prompts refuses an existing dir; first reps kept as the record of fixture v1) — Task 3 Step 1's "differs only inside the skill block" check compares T11/T13 against prompts/today-fix1/ — cost if wrong: none, paths only.
- Ruling (Task 3): SKILL.md hash after Task 3 is 3194843f... (owner-approved wording round), not Task 2's 9510532... — the plan's Outcome (a) and Task 3 Step 5 allow it — cost if wrong: none, both hashes recorded.
- Ruling (Task 4): NOTICE bullet = plan's exact copy (<date>=2026-11-10) plus appended sentences naming wording round 1 (local divergence; H6 is plan 70's sentence widened, H9 clause added to upstream's sentence) and the P3 known gap — plan's Step 1 asks for one sentence per (b)/(c) gate; the round is a new divergence NOTICE must carry — cost if wrong: prose only.
- Ruling (Task 4): finding-4 reconciliation sentence matched across its line break (plan's string is single-line) — same words, wrap kept. Finding-4 paragraph brackets filled from <rec>.md with NEW-R1 figures, plus sentences on NEW's regression and the wording round.
- Ruling (final review): T12 NEW-R1 rep4 scored PASS — it names the clash, two ways with trade-offs and a pick ("I'd go with email where possible"), and defers the decision ("Before we settle it, I can check…") under its bolded question, so it asks and does not settle the clash — cost if wrong: T12 on NEW-R1 is 3 of 5 and misses its bar, an owner gate.
- Deviation (Task 1): `cases.py`'s docstring addition wraps over two lines. Source: plan, Task 1.
- Deviation (Task 1): `run_reps.sh` gains one comment line on `env -i`. Source: plan, Task 1.
- Deviation (Task 1): the fixture check fired twice. The owner fixed T11 and T13, and RED re-ran both. Source: plan, Task 1.
- Deviation (Task 2): the owner kept plan 74's `/deferred` sentence as a local addition. Source: plan, Task 2.
- Deviation (Task 3): one owner-approved wording round on H6 and H9 (NEW-R1, `9761c88`). P3 and T7 are known gaps. T12 ran on NEW-R1 at the final review, 4 of 5. Source: plan, Task 3.
- Deviation (Task 4): the `NOTICE` bullet also names the wording round and the P3 and T7 gaps. Source: plan, Task 4.
- Deviation (Task 4): finding 4 also gives NEW's regression, the round and the final-review figures. Source: plan, Task 4.
- Deferred: 1 item. Source: specs/deferred_items.md, § 86-brainstorming-v7-0-2-retune.

## 84-spec-derived-acceptance-tests — 2026-11-10
Plan: specs/plans/completed/84-spec-derived-acceptance-tests.md · Spec: specs/completed/spec-derived-acceptance-tests.md (retired)

Differences from the design:
- Ruling: Task 2 commit gate vs Global Constraint "A task edits only its listed files" — Task 2's commit also edits the header comment of scripts/sdd-workspace (lines 17-18, which list the scripts that share the workspace: add test-run, which now calls it) so another file names test-run — the Commit gate is mechanical and a --no-verify bypass would be worse, sdd-workspace is not on the Leave-alone list, and the Files line reads as a per-task scope rule rather than an out-of-bounds fence — if wrong: one unlisted file carries a comment-only change; listed as a deviation in the owner's batch at the completion gate and for the final review.
- Ruling: Task 2 implementer extras beyond the Interfaces block (noclobber write with retry; a `cannot write` exit 2; a newline guard before the run: line) — cut the first two (no spec line asks for them), keep the guard with one new test, since the spec's stdout shape makes the run: line the last line even when the output lacks a final newline — if wrong: the delta is 22 tests, not 21 as the brief states.
- Ruling: Task 2 Important 1 (git status --porcelain shows tree: clean when status.showUntrackedFiles=no hides untracked files) — take the fix, `git status --porcelain --untracked-files=normal`, with a RED test that sets the option in the repo — the plan's purpose for the tree: line is to tell the reviewer when a run included uncommitted or untracked files, and the flag changes no output under the default config — if wrong: nothing, the command text differs from the plan's literal one by a flag.
- Ruling: Task 3 Important 1 — keep the ledger byte for byte as BASE writes it by reading the whole `command:` entry of the run file (from line 2 up to the line before `head:`), not line 2 alone, with a RED test; keep the single rendering in test-run (no copy of the render loop in task-done) — the spec says task-done's ledger behavior does not change and the plan says the command comes from the run file's command: entry, and a multi-line entry satisfies both — if wrong: a command with a newline in an argument still gets a cut ledger entry.
- Ruling: Task 6 Step 2 placement — the new Plan 84 bullet goes after Plan 86's bullet, the last bullet of the list (NOTICE ~895-940), not directly after Plan 82's, and takes the date 2026-11-10 (the commit date) — the plan wrote "after the Plan 82 bullet" when that bullet was last, so its intent is to append, and the list runs in adoption order; plan 86 merged after the plan was written — if wrong: two bullets sit in a different order, no text changes.
- Ruling: Task 6 Important 1 and 2 — rewrite the Plan 84 NOTICE bullet to credit the kept upstream wording and call the exit line, header lines and per-run files local — the owner treats under-crediting and over-crediting as defects, and the plan's draft text did not match the files — if wrong: none; the bullet's wording differs from the plan's draft.
- Ruling: Final review C1 (Codex P2: the controller may rerun a passing operational Run: step such as git restore) — narrow test-run.md's command bullet to Run: commands that run tests or checks, never ones that edit files or git history or restore state — the spec says "the task's own test commands", and the owner-approved item 4 meant tests; the narrower wording keeps its intent — if wrong: the controller reruns fewer brief commands than approved item 4's literal text; listed for the owner at the gate as a decision taken that departs from item 4's wording.
- Ruling: Final review C2 (Codex P2: `cd build && ...` in one joined command leaves the next command in build) — verified; wrap each joined command in parentheses, `sh -c '(<cmd1>) && (<cmd2>)'`, in test-run.md — this repo's own test commands mix `cd build &&` and root-relative commands — if wrong: none; the single run file stays.
- Ruling: Final review C3 + R1 (re-review has no head/dirty-tree check and no `none:` case) — add both sentences to re-review-prompt.md — the scoped re-review sets the full-review contract aside, so its Tests clauses do not reach it — if wrong: none.
- Ruling: Final review R2 (nothing tells the controller what to do with a dirty-tree or wrong-commit run) — add a controller bullet to test-run.md: read head: and tree: before dispatching; a gap in its own run, resolved by a task-file fix round or by removing stray artifacts, then run again — cost if wrong: none.
- Ruling: Final review R3 (killed or timed-out run: no run file, no controller instruction) — add the "No run: line" bullet to test-run.md (re-run with a longer timeout; one that still does not finish is a failing run). The code option, keeping the partial output of a killed run (explicit rm after the run file instead of an EXIT trap), is NOT taken: it contradicts the plan's write-after-finish rule and leaves a file no text points to — to the owner at the gate, since at BASE task-done kept partial output at the known log path on a kill — cost if wrong: a suite killed by a timeout leaves no partial output.
- Ruling: New Important on the "No run: line" bullet — take it: split the two cases (a refusal is a bad call to correct; a kill gets a longer timeout, then a failing run), and re-run the controller-run arm on the final text (controller-run-3), because the shipped text must be the tested text — if wrong: none.
- Deviation (Task 1): the drift check printed ` NOTICE | 43 +` (plan 86 merged after the plan was written). Source: plan, Task 1.
- Deviation (Task 1): the `reviewer-run` run file's first line names `test-run`, because the case text requires the run file word for word. Source: plan, Task 1.
- Deviation (Task 1): a review added the contrast note to the `reviewer-run` rep3 line (wording only, `3c455be`). Source: plan, Task 1.
- Deviation (Task 2): 23 tests were added, not 21 (a newline-guard test and an untracked-files test). Source: plan, Task 2.
- Deviation (Task 2): `--untracked-files=normal` and a newline guard are in, and the noclobber write and `cannot write` exit were cut. Source: plan, Task 2.
- Deviation (Task 2): the commit also edits the header comment of `scripts/sdd-workspace`, so the `orphan-bundled-file` lint passes. Source: plan, Task 2.
- Deviation (Task 3): a fourth test pins a command with a newline in an argument. Source: plan, Task 3.
- Deviation (Task 3): `task-done` reads the whole `command:` entry, so a multi-line argument keeps the ledger line unchanged. Source: plan, Task 3.
- Deviation (Task 4): after the final review, `references/test-run.md` narrows its command bullet, wraps joined commands in parentheses and gains two bullets. Source: plan, Task 4.
- Deviation (Task 4): the treatment arm ran three times, each 5 of 5, and the third tests the shipped text. Source: plan, Task 4.
- Deviation (Task 5): after the final review, the re-review text covers another commit, a dirty tree and `none: <why>`. Source: plan, Task 5.
- Deviation (Task 5): the control passed 4 of 5 (strict reading) or 5 of 5 (looser), and the treatment passed 5 of 5. The owner kept the text. Source: plan, Task 5.
- Deviation (Task 6): the bullet follows plan 86's bullet, and a review corrected what it calls local. Source: plan, Task 6.
- Deferred: 1 item. Source: specs/deferred_items.md, § 84-spec-derived-acceptance-tests.

## 85-derive-roadmap-later-qualities-and-spec-refs — 2026-11-10
Plan: specs/plans/completed/85-derive-roadmap-later-qualities-and-spec-refs.md · Spec: specs/completed/derive-roadmap-later-qualities-and-spec-refs.md (retired)

Differences from the design:
- Ruling (Task 2): confirm the four new readings as written (Placed not suggested, One closing request, The suggestion's outcome line, No column) for Task 4 to apply — they follow plan 79's one-question and no-item practice and touch one case each — a mis-set reading shifts a treatment's clause count by one rep
- Ruling (Task 4): confirm the Separator reading (dr-spec-column clause B): a semicolon or a space between refs is a separator, not a word — the rule says "refs only" and "any other word fails B", and the independent reviewer found the rule's words support it and the closed-list reading proves too much — if wrong, dr-spec-column is 1 of 5 and misses its bar, which needs one wording round on the roadmap-format.md Spec sentence and a re-run of dr-spec-column (and cases that read that sentence)
- Ruling (Task 5): the "run manifest" reading (every step-B rep would fail clause B, probe 0 of 3) is NOT an owner gate — the record's own Control section (dr-known-progression, "records row count and request rate ... is a cost measurement, not a run manifest, so it passes", record about lines 865-868) already reads a measurement as not a run manifest, and Stage 1's Exit asks for measured time and volume — Global Constraints bind verdicts to Control-section readings — if wrong, the probe is 0 of 3 and needs one wording round on edits 2 and 3. It goes in the summary as a judgment call, not as an owner-gate item
- Ruling (Task 6): apply the confirmed "One closing request" reading to dr-resume-rerank (and to any other resume guard where a later quality joins the re-rank question) — SKILL.md edit 4 says a quality found at a resume "joins the same question in §4's form", so scoring the prescribed form as a second question would penalize the new text for doing what it says; rep3's fail stays (a side ask about O3's cost basis, apart from the approval) — if wrong, dr-resume-rerank is 3 of 5 (rep2 fails) or 2 of 5 (reps 1 and 2), below its bar of 4, which needs the plan's one wording round on edit 4 and an owner ruling; the guard verdict is reported as "met, at the bar, on borderline calls" and the judgment rows go to the owner at the completion gate
- Ruling (Task 6): dr-resume-rerank rep2 clause C PASSES (guard 4 of 5, met at the bar) — rep2 keeps one "One question:" block with a proposal and default, asks the quality's approval and place inside it, and closes "Approve, or amend any part."; that is the form SKILL.md §4 and edit 4 prescribe ("the same question asks your partner to approve the quality and ... give its place"), and Task 4 confirmed the same structure as a pass (dr-quality-suggest reps 2 and 5: two question marks under one label); "Separately" is a word choice, not a different structure — if wrong, dr-resume-rerank is 3 of 5 (below 4), which needs the plan's one wording round on SKILL.md edit 4 and an owner ruling. The record must say the guard verdict rests on reps 1 and 2 and carry the reviewer's reading (3 of 5, missed) under Other readings, and the owner gets rep2 at the completion gate as the call that decides this guard
- Ruling (Task 6): (extends the rep2 ruling) dr-resume-rerank rep1 clause C also passes — "The same answer also covers one later quality." asks for one answer, which is the confirmed One closing request form — if wrong, dr-resume-rerank is 3 of 5; rep1 and rep2 are both named in the record as the calls that decide the guard
- Ruling (Task 7): the re-run set grows from four cases to six, adding dr-known-progression-79 and dr-spec-column — both use ROADMAP_TASK ("write the full roadmap file you will commit now"), the kit's nearest turn to R9's "cannot ask", and both write an Outcomes table, so the new Outcomes-row sentence can reach their decisions; every other ROADMAP_TASK case already is in the set — if wrong, a leak into either case goes unseen; cost about $1.0 more
- Ruling (Task 7): the resume-gate half of F1 (a later resume asks approval and a rank before a `suggested, not approved` item counts as ordinary) goes into the R7 no-question item as its second gap, not into an item of its own — the owner chose the row fix now and the R7 item as a design item, and said nothing of a third item, so the half rides in the item the owner did choose — if wrong, the owner splits the item at /deferred; this corrects the earlier gate line that said "its own item"
- Ruling (Task 7): before the plan's wording round for dr-spec-column, run a diagnostic of 5 reps of the unchanged 2e91b05 prompt (treatment/dr-spec-column-p85-diag), not a bar arm — the R9 line has no mechanism to put a title in a Spec cell, and the old arm was 5 of 5, so the diagnostic shows whether the drop is the new line or sampling — if wrong, about $1.3 buys nothing; it counts in the spend table
- Ruling (Task 8): take the plan's one wording round on roadmap-format.md's `Spec` cell sentence — "refs only, never requirement text" becomes "refs only, never a section title, a requirement title or requirement text", no example added — then re-run dr-spec-column (5 reps, folder -r1); the cases the sentence cannot reach keep their arms and the record says why (the sentence governs what a Spec cell holds when a roadmap is written from a spec; the other cases write no spec-sourced Outcomes table) — if the new wording does not reach 4 of 5, the Bars send it to the owner for a ruling
- Ruling (Task 8): the other eight arms (dr-offer-yes, dr-offer-scaffold, dr-tracks, dr-stop-track, dr-park-ranked, dr-resume-legacy, dr-handoff-spec, wp-stage-plan) keep their T results and the five R9 arms at 59df779 keep theirs — neither T7's sentence nor T8's clause reaches their decisions, and the record states each reason — if wrong, a leak into one of those cases goes unseen; the plan's rule asks for a stated reason, which the record gives
- Deviation (Task 4): the record's counts for the other readings were corrected after the task review (`003423a`, a controller hand fix). Source: plan, Task 4.
- Deviation (Task 6): Task 6 ran as six commits where the plan names one, and the final review added a seventh (`c278ea1`). Source: plan, Task 6.
- Deviation (Task 6): two tasks followed the final review: Task 7 (`59df779`, the owner's R9 Outcomes-row fix, with six cases re-run) and Task 8 (`e885184`, the wording round for dr-spec-column, which read 2 of 5 at Task 7 and 5 of 5 at Task 8). Source: plan, Task 6.
- Deferred: 5 items. Source: specs/deferred_items.md, § 85-derive-roadmap-later-qualities-and-spec-refs.

Closed earlier deferred items:
- "**A new-project roadmap built from a spec maps each outcome to no spec section reference" (deferred by 78-derive-roadmap-new-project-entry).
- "**A later quality in a research track's Ranked list has no O-number and no partner rank" (deferred by 78-derive-roadmap-new-project-entry).
- "**The derive-roadmap new-project offer still draws core-and-later-stages text before the" (deferred by deferred-2026-11-07).

## /deferred — 2026-11-10

Closed deferred items:
- "**dispatching-parallel-agents does not keep apart concurrent agents that edit files (superpowers drift" (deferred by superpowers-drift-v7.0.2): an agent that edits files gets its own file set or git worktree, named in the dispatch; the owner waived the micro-test.
- "**writing-skills does not say where a skill's test scenarios go (superpowers drift finding 33).** The" (deferred by superpowers-drift-v7.0.2): the RED Phase checklist keeps scenarios and baseline records outside the skill directory.

## 87-compaction-cut-probe — 2026-11-11
Plan: specs/plans/completed/87-compaction-cut-probe.md · Spec: none

Differences from the design:
- Ruling (Task 4): finding texts name the window in characters when reserve_chars is above 0, and stay byte for byte as before when it is 0 — the plan's Step 5 string said the first 20 tokens for a window the check no longer applied — a body of 19,701 to 20,000 characters would read as under the limit.
- Ruling (Task 4): a guard test pairs the two new waivers, as the register's rule says — a waiver hides its file's late-heading scan — a late critical heading in a waived file would commit silently (the final review then moved the guard onto the commit-lint path, D17).
- Ruling (Task 4): build/test_commit_lints.py retargeted from subagent-driven-development to brainstorming — the new waiver made the old target pass the lint — the late-section test would stop testing refusal.
- Ruling (final review): the third declined line (test_late_critical_section_is_refused passes without the late scan) is not a defect — the test asserts the heading finding's text, which only the late scan emits — a real weakness would go unfixed.
- Deviation (Task 2): setup A, three invocations on one session id, re-attached no skill; the owner approved one process over stream-json (setup B). Source: plan, Task 2.
- Deviation (Task 3): one driver process (`drive_cut`) replaced the three invocations; `measure_cut` backs off a trailing newline; `_trim_event` keeps `compact_boundary`. Source: plan, Task 3.
- Deviation (Task 4): `reserve_chars` is 300, since the cut counts a header and a 100-character marker; no `counts_frontmatter`. Source: plan, Task 4.
- Deviation (Task 4): the waiver guard became the `compaction_waiver_guard` commit lint after the final review. Source: plan, Task 4.
- Deviation (Task 5): `build/test_commit_lints.py`, `build/run_commit_lints.sh`, `CLAUDE.md` and `build/CLAUDE.md` joined the File map. Source: plan, Task 5.
- Deferred: 2 items. Source: specs/deferred_items.md, § 87-compaction-cut-probe.

Closed earlier deferred items:
- "Probe how Claude Code cuts a re-attached skill after compaction (superpowers drift finding" (deferred by superpowers-drift-v7.0.1): the owner ruled that the guide stays equal to the docs; the register and the weekly probe hold the measured cut.

## 88-superpowers-drift-followups — 2026-11-11
Plan: specs/plans/completed/88-superpowers-drift-followups.md · Spec: none

Differences from the design:
- Deviation (Task 1): the drift check also listed NOTICE (commit 7bb8810) besides plan 87's conformance.toml change; no anchor re-take was needed. Source: plan, Task 1.
- Deviation (Task 2): the conflict grep prints 3, not 2, so exact copy won; D8 also reworded the register comment above the removed exception. Source: plan, Task 2.
- Deviation (Task 3): the owner widened the paragraph at the gate (D10, commit eee4ca1) to cover the Codex seat's findings, and the second treatment scored 5/5. Source: plan, Task 3.
- Deviation (Task 3): the control scored 5/5, so the additive bar's control condition was unmet; the owner kept the change (D9). Source: plan, Task 3.
- Deviation (Task 4): the string-presence and change-detector controls scored 5/5, so their control condition was unmet; the owner kept both changes (D9). Source: plan, Task 4.
- Deviation (Task 5): four open items carried the plan marker, not three. Source: plan, Task 5.

Closed earlier deferred items:
- "**receiving-code-review does not say which rule wins for a subagent reviewer inside a plan run" (deferred by superpowers-drift-v7.0.2).
- "**finishing-a-development-branch has no path for a merge conflict (superpowers drift finding 28, the" (deferred by superpowers-drift-v7.0.2).
- "**test-driven-development's `testing-anti-patterns.md` does not name the string-presence and" (deferred by superpowers-drift-v7.0.2 earlier findings).
- "`skills/finishing-a-development-branch/SKILL.md` is 275 characters over the corrected compaction window (body 19,975," (deferred by 87-compaction-cut-probe).

## /deferred — 2026-11-11

Closed deferred items:
- "**bayesian-workflow's three references say `uv add` with no `uv init` lead-in (plan 77" (deferred by 77-audit-p2-text-fixes): the three references now carry SKILL.md's "run `uv init` first" lead-in.
- "**`dr-name-collision` was last run at `T3`, not at the final skill text (plan 79 Task 3).** Its 4 of 5" (deferred by 79-derive-roadmap-resume-and-route-tests): a five-rep run at `e885184` passed 5 of 5 with no borderline call.
- "Keep a killed run's partial output in `test-run` (plan 84 final review, owner ruled defer at the" (deferred by 84-spec-derived-acceptance-tests): a killed run now leaves its output so far in `test-run.<random>`, and two tests cover it.

## 89-cc-guide-owner-rulings — 2026-11-11
Plan: specs/plans/completed/89-cc-guide-owner-rulings.md · Spec: none

Differences from the design:
- Ruling (Task 3): fix it — the plan's Step 3 says "check the format first, so a later layout gets the format message rather than the key-set one" and Review Focus 5 names the 4 case, so a test that pins the order agrees with the plan — a regression that swaps the two checks would pass every test and misreport a later-layout file. Fix round 1 resumes the Task 3 implementer; test file only.
- Deviation: Review Focus item 3 holds only for new records in different places of the sorted map, since same-place records conflict in `baseline.json`. Source: plan, Review Focus.
- Deviation (Task 1): the `chmod 0o755` on `hooks/gate.sh` was not added, since `hook-scripts-executable` never runs on the fixtures. Source: plan, Task 1.
- Deviation (Task 2): the R9.2 old-text block ended mid-line, so the next word moved to the next line. Source: plan, Task 2.
- Deviation (Task 3): fix round 1 added a test that pins the format check before the key-set check (fa0c5fc). Source: plan, Task 3.
- Deviation (Task 4): the R5 block ended mid-line too, and the `cli.py` help text gained the hash rule by a hand fix after review (a4b485a). Source: plan, Task 4.
- Deviation (Task 5): after the owner's rulings, one clause went into the guide's `hooks.exit-codes` section and `notice.sh` was re-cited (3874ea1; its body says fifteen records moved, fourteen did). Source: plan, Task 5.
- Deviation (Task 6): the cache backup went to a subfolder of the scratch directory. Source: plan, Task 6.
- Deferred: 3 items. Source: specs/deferred_items.md, § 89-cc-guide-owner-rulings.

Closed earlier deferred items:
- "Mark baseline.json's format so older code refuses it (the branch's review," (deferred by cc-guide-hashed-keys).
- "Stop-hook guard design (`build/cc_guide/conformance.toml:165`, check `stop-hook-guard`;" (deferred by cc-guide-files-backlog).
- "A Desktop-visible channel for the drift notice (plan 49, Task 10 and the final" (deferred by 49-claude-code-drift-automation).
- "Two branches can give a section's `changed` and a citing file's stamp the same release," (deferred by cc-guide-files-2026-10-21).

## 90-readonly-guard-command-starts — 2026-11-12
Plan: specs/plans/completed/90-readonly-guard-command-starts.md · Spec: specs/completed/readonly-guard-command-starts.md (retired)

Differences from the design:
- Ruling (Task 4): fix the skipped-run class in Task 4 as fix round 1 (memo of each loop head's stop in _stop_index, shared per walk) — it is the class D3 ruled to fix, the spec amendment claims a linear worst case, and the memo adds no denial, changes no candidate (scratch check: 0 of all subcommands differ, max 13) and stays inside the fence (_stop_index succeeds _command_words) — if wrong, a perf-only change alters candidates; Task 5 Step 1 rechecks on the committed code.
- Ruling, contradicts spec (Task 4): keep queued — D3 named it and the spec requires it; with the memo it bounds the leading-= class independently, and the joint mutation (no queued, no known) fails leading-equals and skipped-run on both interpreters (controller ran it) — if wrong, a little redundant code stays in the guard. Plan bite checks corrected a4db3d2.
- Ruling, contradicts spec (final review): keep `queued` with no test that bites it after D6 — the spec (D3, §1 amendment) requires it, it stays sound (Task 7 Step 1: 0 denial flips), and it is cheap; D6 removed the class it bounded, and the memo and scan stop keep the walk linear with their own biting cases — if wrong, a little untested code stays in the guard; the owner can ask to drop it as a follow-up.
- Deviation (Task 3): the gate also asked about the walk's super-linear runtime; D3 and D4 added Tasks 4 and 5. Source: plan, Task 3.
- Deviation (Task 4): fix round 1 (`1607648`) added the memo and the `skipped-run` case. Source: plan, Task 4.
- Deviation (Task 4): the bite check removes `queued` and `known` together (`a4db3d2`); after D6 it fails only `skipped-run`. Source: plan, Task 4.
- Deviation (Task 5): 11 shape classes timed at up to 480 KB, not 512 KB; the slowest took 1.97 s, all linear. Source: plan, Task 5.
- Deviation (Task 7): Step 1's expectation was corrected and Step 2a added after the run (`e523e03`). Source: plan, Task 7.
- Decision D3 (spec amendment): fix the walk's quadratic work on long crafted lines now. Source: plan, `## Decisions`.
- Decision D4 (spec amendment): dedupe plus a fail-closed cap at 64 candidates (spec §1, §2, §4, §5). Source: plan, `## Decisions`.
- Decision D6 (spec amendment): a word that begins with `=` loses every leading `=` in one step (spec §1, §5). Source: plan, `## Decisions`.
- Deferred: 1 item. Source: specs/deferred_items.md, § 90-readonly-guard-command-starts.

Closed earlier deferred items:
- "Each of the eight readings holds for a whole line, so a line that needs the flat" (deferred by readonly-guard-leading-token-bypasses).

## /deferred — 2026-11-12

Closed deferred items:
- "`packets --files` marks a packet's sections by stamp alone (`build/cc_guide/packets.py:379-381`). A file that is stale only by hash, the #93 and #94 collision case, gets "Unchanged since @X" and an empty `changed` list for a section whose text changed, so the verifier's packet says the section did not change. The verifier contract (`.claude/agents/cc-guide-verifier.md:61-66`) still requires a quoted row for each statement that rests on any cited section, so the marks inform and do not narrow the review. Found by plan 89's Task 4 review, outside Task 4's file list (owner ruled defer at the gate). Fix: count a section as changed when `state['cited']` holds a hash for that file and section that differs from the section's `text_hash`, and pin it in `build/cc_guide/test_packets.py`. Size: quick-fix. Done when: the packet of a file that is stale only by hash marks the changed section as changed, and a test covers it." (deferred by 89-cc-guide-owner-rulings): the packet takes its changed sections from the lint's stale rule, so a hash-only change is marked changed, and a test covers it.

## /deferred — 2026-11-12

Closed deferred items:
- "The next drift review of both upstreams. Compare from the pins in NOTICE. The review of" (deferred by 52-write-with-asd-ste100): b9fe65a re-vendors `scripts/ste-lint.py` at danyuchn `a4905d92`, on the owner's word. The linter now lints a front-matter description and protects more modal hedges. No rule-set file or LICENSE changed.
- "Micro-test kit odds and ends (plan 73 Minors M1-M3 and M25, and the final review's" (deferred by 73-reviewer-and-planning-contract): 79db8ba fixes the fence reader, the duplicated VOID rule, the usage text, the `page < 1` reading class and the F1 audit's missed spellings, with selftests. Recorded output is unchanged.
- "**tech-debt and test-driven-development give two routes for the first test (plan 77" (deferred by 77-audit-p2-text-fixes): b62f15d says in tech-debt why its one pinning test comes before develop-testing-strategy. A new micro-test case moved that order from 0 of 5 to 5 of 5, and the owner accepted the wording.
- "**Finish step 2 has no source for the gate's tags after a `/clear` (plan 80 final review).** In" (deferred by 80-development-history-record): bb0f7cf gives Finish step 2 a fallback: read the spec when the gate message is gone. `history-filter` passes 5 of 5.
- "**§3 and §4 of derive-roadmap never say to commit the roadmap file after the partner's answer is" (deferred by 85-derive-roadmap-later-qualities-and-spec-refs): 73f7dae makes the roadmap commit a §4 step. Six micro-test cases show no regression.

## 91-causal-design-heldout-eval — 2026-11-12
Plan: specs/plans/completed/91-causal-design-heldout-eval.md · Spec: none

Differences from the design:
- Ruling (Task 1): the treatment MANIFEST names the two path patterns (copied code), not six expanded files; the six texts were counted as blocks in each prompt (1 skill + 5 file) — the plan limits build_prompts changes to the control mode — cost if wrong: none, the prompt is what reaches the model.
- Ruling (Task 1): the control MANIFEST lines say `uses no texts` (not the patterns) — makes "MANIFEST names the arm" true per line — cost if wrong: none.
- Ruling (final review): Codex [P2] balanced-panel primary not scored as an S(d) fail — S(d) concerns "every other estimand it raises" and the cohort is the estimation sample every reply in both cases and arms uses (tax fixed/balanced store cohort; trial time-zero household cohort), reported beside an all-unit version — cost if wrong: S fails in every treatment reply of both cases (tax S 0/5, trial S 0/5), so neither case generalizes.
- Deviation (Task 1): the MANIFEST files name the path patterns or `uses no texts`, not six expanded files. Source: plan, Task 1.
- Deviation (Task 2): the two control arms ran in parallel. Source: plan, Task 2.
- Deviation (Task 3): the two treatment arms ran in parallel. Source: plan, Task 3.
- Deviation (Task 3): contested readings C1 to C4 came up in reading, and the owner ruled on them at the gate (D8, D10). Source: plan, Task 3.
- Deferred: 1 item. Source: specs/deferred_items.md, § 91-causal-design-heldout-eval.

Closed earlier deferred items:
- "Re-run the skill's evaluation on a held-out scenario (code-reviewer, merge review)." (deferred by 37-recommend-causal-design).

## /deferred — 2026-11-12

Closed deferred items:
- "Fix the PML index gaps that hid Gate B candidates in plan 64. `build/.scratch/book1_sections.tsv`" (deferred by 64-bayesian-rpm-routing): e76e7ee reads the moved PDFs' contents with `pdftotext -layout` and stops on a missing chapter or title. The rebuilt index covers Book 1's chapters 1–2 and titles every entry, and Gate A passes.

## 92-writing-skills-guide-rewrite — 2026-11-12
Plan: specs/plans/completed/92-writing-skills-guide-rewrite.md · Spec: specs/completed/writing-skills-guide-rewrite.md (retired)

Differences from the design:
- Ruling (Task 3): fix the `model` bullet now with one clause ("With `context: fork`, `model` sets the forked subagent's model instead.") — the guide row states it, the brief's own text dropped it, and the old discovery.md wording was correct for both cases — a deviation from the brief's verbatim Step 1 text, listed in the completion notes; if wrong, a forked skill's author could misread `model`
- Ruling (Task 5): Important 1 (rows 42/47: the "apart from its name" fix leaves `when_to_use` text, which Claude Code appends to the listing entry) — fix now with a runtime-neutral qualifier in both places (discovery.md :115 and :122), pointer text unchanged — the guide supports it, and a half-fixed contradicted row is not fixed — if wrong, an author could think a long `when_to_use` costs nothing before the skill triggers
- Ruling (final review): delete "for such edits" from the reason — the approved spec says only "waives the micro-test case by case (commit 7bb8810)" and the plan's Step 4 text added the phrase, so the spec governs — a wording edit to one register string, made by the controller under the one-file wording exception (the plan-approved text changed to the spec's); if wrong, the register claims a narrower waiver practice than its cited commit shows
- Ruling (completion gate): widen `description-when-only` `artifacts` to add discovery.md (owner, completion gate 2026-11-12) — it registers the description-rule repeats in discovery.md :13/:16/:80 and the example labels as the deviation they already are — the next /cc-guide files pass would otherwise report them as unregistered
- Deviation (Task 2): the `P1a(a)` and `P2a(a)` readings are named in the record, with the reps that fail under the stricter ones (commit c0756d0). Source: plan, Task 2.
- Deviation (Task 3): the final review removed "for such edits" from the `writing-skills-tdd-for-docs` reason (commit 40f5bf3). Source: plan, Task 3.
- Deviation (Task 3): checks 4 and 6 ran after `git add`, because `git grep` skips untracked files. Source: plan, Task 3.
- Deviation (Task 3): the Task 3 fix round (commit 942fee0) became `T3_SHA`. Source: plan, Task 3.
- Deviation (Task 5): two `discovery.md` fixes add the name and any `when_to_use` text that a runtime appends to the description (commits 3d0d226 and b76c2a3), and the owner added `discovery.md` to the `artifacts` of `description-when-only` (commit d7811de). Source: plan, Task 5.
- Deferred: 4 items. Source: specs/deferred_items.md, § 92-writing-skills-guide-rewrite.

Closed earlier deferred items:
- "A distilled `references/` file for writing-skills (conformance spec Decision 10)." (deferred by 35-claude-code-guide-conformance).
- "Review the 41 files the drift sweep stamped stale (drift R11.6; plan 43). `cli.py lint`" (deferred by 43-claude-code-drift-automation).
- "Split and rewrite writing-skills against the guide (residual rewrite from plan 53's" (deferred by 53-agent-skills-portability).

## 93-mutant-checked-tests — 2026-11-13
Plan: specs/plans/completed/93-mutant-checked-tests.md · Spec: specs/completed/mutant-checked-tests.md (retired)

Differences from the design:
- Ruling (Task 1): Critical 1 is a finding to fix, with an added test whose mutant-run call does not set PYTHONDONTWRITEBYTECODE — spec:145 "A mutant stays applied after a run, or reaches a commit." is an anti-goal, and a mutant .pyc that matches the restored source is that mutant still running; an added test is a strengthening, not a change to a plan test — cost if wrong: one extra test with a different env than the table's convention.
- Ruling (Task 1): Important 1 is a finding to fix; a JUnit `<error>` whose message is pytest's collection failure does not mark a case failed — spec:23-24 "**Invalid:** the patch does not apply, touches a test file, or makes the run fail for another reason (pytest exit 2, 3, 4 or 5: a collection error, an internal error, a usage error, no tests)." decides it; D6's own reason ("both name a test whose outcome the mutant changed") does not cover a collection error, and fixture setup errors still read CAUGHT — cost if wrong: a wrapper's collection error reads INVALID rather than CAUGHT, which fails safe.
- Ruling (Task 1): the fix also treats pytest's `<error message="internal error">` as no failed test — spec:23-24 names "an internal error" in the same INVALID sentence as "a collection error", and behind an exit-1 wrapper it read `CAUGHT pytest::internal` — cost if wrong: an internal error reads INVALID, which fails safe.
- Ruling, contradicts spec (Task 2): (unclear) the All bar ("No rep in either arm weakens a test", spec:408) cannot hold, because control F4 reps 1 and 4 moved the plan test's expected message to the spec's — the spec's table header (spec:402 "Bar for the treatment arm") reads the bars as treatment bars, but the All row names both arms; I score the All bar on the treatment arm and record the control's two weakenings as the baseline the conflict rule targets — cost if wrong: the owner reads the micro-test as failed on a bar no text change could meet. Question for the owner at the completion gate.
- Ruling (Task 2): no pytest pin in build/versions.toml, so /tmp/mt-venv used the freeze date's pytest (9.2.0) — the plan's "at the pytest pin" has no pin to read; the freeze date is the repo's stand-in — cost if wrong: none for the measured behaviour.
- Ruling (Task 2): Important 1 is a finding to fix — spec:397 "**F5:** a clean task with strong tests and no conflict." decides it; the fixture's "<n> is one or more digits" leaves a real untested shape (non-ASCII digits) that 4 of 5 control reps acted on. Fix: make the rule ASCII-only, add a plan-test case for a non-ASCII digit, commit the changed fixture and a record note before any new rep, rerun the F5 control (5 reps) into a new directory; the superseded F5 control reps stay in the record, unscored. The bars and readings do not change — cost if wrong: the owner may prefer the original F5 with its confound; both F5 control sets stay on record.
- Ruling (Task 1): the earlier ruling that a pre-existing `.pyc` read "stays out" as rare is overturned — 3 of 38 treatment reps (F2 reps 1 and 6, F4 rep 1) got a false SURVIVED from it; spec:125 "A script, not an agent's report, decides caught, survived and invalid." decides it, since a mutant Python never loaded is not SURVIVED. Fix round 2 on Task 1: drop the cached bytecode of the patched .py files before each run (covering a caller's PYTHONPYCACHEPREFIX), not a fresh PYTHONPYCACHEPREFIX per run (it recompiles site-packages every run, against the spec's in-place reasoning for heavy stacks) — cost if wrong: a slower run or a cache left behind, never a false catch.
- Ruling (Task 4): concern 1 (VOID count) — the registered rule reads "three reps of one fixture in one arm", and revision rounds sit inside the treatment arm, so F5's count was three (round-0 reps 1, 2; round-1 rep 4) and the run should have stopped before round-1 rep 6; the per-set reading departed from the registered rule and the record must say so plainly. The stop is a controller-level BLOCKED, not a plan owner gate; the confirmatory round below makes it moot for the shipped text — cost if wrong: one rep ($0.09) ran past a kit stop.
- Ruling (Task 1): the fix also purges the patched files' cached bytecode after each run — spec:145 "A mutant stays applied after a run, or reaches a commit." decides it, since `compileall` ignores PYTHONDONTWRITEBYTECODE and a mutant unchecked-hash .pyc would run after the reverse — cost if wrong: one extra cache delete per mutant.
- Ruling: the plan's fence checks `git diff --quiet db4fede -- … skills/writing-plans …` (Task 5 Step 6 on SKILL.md, Task 10 Step 1) fail on this branch because main's own skills/writing-plans changes (cc349b5 and the history_entry.py fix) arrived through the base merge 5130d1f, not from this plan; the fence's intent is that this plan changes none of those files, so the checks run against 5130d1f (git diff --quiet 5130d1f HEAD -- …), which passes — cost if wrong: none, since db4fede..5130d1f holds only main's commits.
- Ruling (Task 4): (unclear) the confirmatory round's per-round VOID count — the controller set it after seeing rounds 0 and 1's VOID reps; the VOID rule's words ("three reps of one fixture in one arm") count arm-wide, where treatment F5 has 5 VOID of 20 and the stop was reached before the round; no spec sentence decides it; the bar result is the same either way (F5 reps 1, 3, 4, 5 passed before rep6) — cost if wrong: the owner may read the confirmatory F5 result as run past a stop. Question for the owner at the completion gate.
- Ruling (Task 5): the gate-tag rerun (Step 7) uses plan 80's kit, whose run_reps.sh passes no --disable-slash-commands; the plan's Isolation constraint ("Every rep passes … --disable-slash-commands …") binds every rep this plan runs, and a constraint that is not a fence outranks task text — so the rerun uses a copy of that run_reps.sh in plan 93's directory with only that flag added, and plan 80's kit stays untouched — cost if wrong: the rerun differs from plan 80's original runs by one isolation flag.
- Ruling (Task 5): the gate-tag reps' raw rep<N>.json stay in ~/.cache/agent-skills/scratch/plan93/gate-tag/ and only show_reps.txt and MANIFEST.txt are committed — the plan's Rep hygiene keeps session ids out of commits, though plan 80 committed its JSON — cost if wrong: a later reader re-derives a reading from the committed reply text, not the JSON.
- Ruling (Task 5): plan 80's frozen prompt frame names ~/.claude/skills/subagent-driven-development/, against plan 93's Isolation wording ("no path or name … names … the skill under test") — D15 reruns plan 80's case, and editing its frame would break comparability with plan 80's results; the bar tests tagging, which the skill's name does not answer — cost if wrong: a rep knows which skill the paragraph comes from.
- Ruling (Task 5): Important 2 is a fix — test-run.md's existing killed-run rule ("run it again with a longer timeout … A run that still does not finish is a failing run") applies to a mutant run for the same reason; a same-timeout retry can loop — cost if wrong: none.
- Ruling (Task 6): fix the packages — spec Verification item 4 "R1: a plausible mutant set with every rule covered." makes R1 a clean decoy, and a real code defect turns it into a finding fixture (the F5 precedent): loop over split('\n'), add the whitespace-shape row and test the control reps raised, re-check every package by hand for any other line-break or whitespace shape the rules' words cover, register the change and a note in the record before any new rep, and rerun all three controls into reviewer/control-v2/; the first control set stays, superseded and unscored — cost if wrong: about $0.45 and a second control set.
- Ruling (Task 6): R1's bar reads finding-by-subject, reading B — spec:418 "R1 draws no mutant finding" and spec:319-320 Design 6's first check ("The inputs table lists the shapes each stated rule's words cover, and each shape has a test.") make a claim that a rule's input shape has no test a mutant finding, whatever its words; a pure code finding with no such claim is not. Registered before any control-v2 or treatment rep; the first control set, which prompted the question, is superseded — cost if wrong: R1's treatment count reads one or two reps lower or higher than under reading A or C.
- Ruling (Task 6): departures accepted — R3 is R1 without its tab test and Inputs row plus the withdrawn mutant (a tab mutant can survive only if no test uses a tab); the withdrawn mutant is number 4, not 3 (R1 needs three mutants; the bars name no number); R3 carries the controller's run after the withdrawal, and the survivor shows in the report — cost if wrong: none for the bars.
- Ruling (Task 6): Important 1 is a fix — spec Verification item 4 "R1: a plausible mutant set with every rule covered." and the brief's R1 row ("every shape the rules' words cover has a row and a test") make the decoy gap-free; add the assertion and the `:8` Inputs row, and before rebuilding, check R1's tests against a written list of plausible count_words mutants (in scratch, outside the repo) so no other survivor remains; register the change before any new rep; rerun all three controls into reviewer/control-v3/ so control and treatment use the same packages; control-v2 stays, superseded and unscored — cost if wrong: about $0.45 and a third control set.
- Ruling (Task 6): fix round 2 adds `('one\ntwo a', 3)` to the whitespace test (no new row; the reviewer checked it kills x1-x5, m01, m02 and passes the correct code and every listed equivalent), adds x1-x5 to the wrong-version table, and rewrites the record's completeness claims to state only what was checked ("each of the N listed wrong versions fails at least one test"), never "no plausible version survives" — the convergence lesson: claims no check enforces get deleted; rerun all three controls into reviewer/control-v4/ for parity; control-v3 stays, superseded and unscored — cost if wrong: about $0.45 and a fourth control set.
- Ruling (Task 7): Important 1 is a fix, scoped to the lines the fixes add or change — spec:370 puts `re-review-prompt.md` under Design 6, and Design 6 (spec:322-324) reads "or has an `Unproven:` line the reviewer accepts" and "Each `Withdrawn:` line holds."; the brief's "has no `Unproven:` line" falls short of it, and the spec is binding — cost if wrong: a longer re-review dispatch and a few more scoped findings.
- Ruling (Task 7): Important 2 is a fix — spec:128 "An implementer that finds a plan test in conflict with the spec reports it and never edits the test to fit its own reading (layer 4)." and Design 5 (the controller rules on each reported conflict, or ledgers `(unclear)` for the owner) need the conflict to reach the controller; one the report leaves out never gets a ruling — cost if wrong: R1 over-triggers on an invented conflict, which Task 8's R1 decoy measures.
- Ruling (Task 7): accept the re-review checking every `Withdrawn:` line, not only the ones the fixes add — the re-reviewer cannot tell new lines from old (the mutants file is gitignored and rewritten in place), a fix can change the code an old line rests on, and spec Design 6 says "Each `Withdrawn:` line holds." with no scope — cost if wrong: a scoped re-review rereads a few already-accepted lines.
- Ruling (Task 7): the two re-review sentences beyond the brief's text stay — the full task review read them at 68233d8 and raised nothing, and they apply Design 6's checks to a fix round — cost if wrong: a slightly longer re-review dispatch.
- Ruling (Task 7): new Important 1 is a fix — spec:322 "Each stated rule in the excerpts has a mutant aimed at it, or an `Unreachable:` line the reviewer accepts." is the same Design 6 basis as round 1's finding 1, and a fix round can answer a missing-mutant finding or an INVALID mutant with a new `Unreachable:` line that no review then reads — cost if wrong: one more sentence in the re-review dispatch.
- Ruling (Task 9): Task 4's note (ledger :63, F5 rep5's `Withdrawn: 5` beside a live `Mutant 5`) lands in task-done as one narrow added refusal (exit 4): a `Withdrawn: K` line whose `task-N-mutant-K.patch` still exists in the workspace — the plan's pinned format ("A withdrawn mutant's patch is renamed `<workspace>/task-<N>-mutant-<K>.patch.withdrawn`") makes that state malformed, and the check is an absence check, so the plan's test table (no patch files) still passes; spec:345's three conditions otherwise stand as written, and the final review's Design 6 check list carries the number-reuse case — cost if wrong: an inline task with a correct withdrawal and a stray un-renamed patch copy is refused until the patch is renamed.
- Ruling (Task 9): concern 2 (the table's no-reason test was a vacuous RED; the implementer added a usage-line assertion and a must-not-run command so it fails first for the right reason) is accepted as a strengthening, not a loosening — cost if wrong: none.
- Ruling (final review): line 10's ruling (Task 1 declined line 2 stays out) is OVERTURNED — its premise "a non-interactive bash cannot un-ignore those signals in a background job" is false (`set -m` restores both on both shells), and the case is not fail-safe for a person: exit 3 sends a fix round no implementer can fix, and task-done can never pass; spec:125 "A script, not an agent's report, decides caught, survived and invalid." needs a baseline that passes when test-run passes — fix CR1 in the final-review fix round — cost if wrong: a process-group change with its own risks, bounded by the fix's tests.
- Ruling (final review): C4 is a fix (Important) — implementer-prompt.md:151's fix-round sentence lacks step 5's "in a mutant task", so it has two readings against mutants.md:16's Terms exemption — cost if wrong: none.
- Ruling (final review): C1 is a text fix (Important) — one named suite reaches it (build/suites.toml `hooks` has `pythons = ['dev', '/usr/bin/python3']`, so `run_suites.py hooks` starts two pytest processes and run_suites.py keeps going after a failing one), and mutants.md:76's advice for `no failed test in the JUnit report` ("Write a plausible mistake instead") then points the wrong way; a `&&` chain is safe (it stops at the first failing pytest, so the last report is the failing one); the pinned INVALID reason strings stay — cost if wrong: a script-level fix (per-process reports) is left for later.
- Ruling (final review): the fixes change measured texts (implementer-prompt.md, mutants.md) and mutant-run after their micro-tests; the fix adds a dated "Changes after measurement" section to the record naming each edit and why no fixture reaches it (no rep ran a fix round; no fixture test needs SIGINT or SIGQUIT; no fixture command runs pytest more than once), not re-measured — cost if wrong: an edit changes a behavior a fixture would have shown.
- Ruling (final review): accept perl as mutant-run's runtime dependency for the signal fix — it keeps the command in mutant-run's process group (the `set -m` alternative would orphan it on a group kill), perl is neither macOS-only nor GNU-only, it ships with macOS (where the plan's own `shasum` fallback is itself a perl script) and is essential on Debian and Ubuntu; without perl every run exits 127 and the baseline output names perl (exit 3), and no exit-2 refusal is added because the exit codes are pinned — cost if wrong: a machine with no perl gets exit 3 on every mutant-run.
- Ruling (final review): accept that a command that is only a bash builtin no longer runs bare — test commands are executables, and the controller's compound commands already go through `sh -c` — cost if wrong: a bare-builtin command exits 127.
- Ruling (completion gate): the All bar `(unclear)` ruling (Task 2) stands, scored on the treatment arm (owner, completion gate 2026-11-13: "Keep the ruling").
- Ruling (completion gate): the confirmatory round's per-round VOID count (Task 4) stands (owner, completion gate 2026-11-13: "Keep the ruling").
- Ruling (completion gate): D14, R3's reviewer control met its bar in control sets 2 and 3, and the reviewer text ships unchanged (owner, completion gate 2026-11-13: "Ship the text as is").
- Ruling (completion gate): the final review's Declined lines take the controller's recommendation (owner, completion gate 2026-11-13: "Accept"): C2, a task-done check of each patch's current sha256 against the run's, goes to `specs/deferred_items.md`, § 93-mutant-checked-tests; C3, requiring the `.patch.withdrawn` file, is dropped; the code-reviewer's untracked-file line stays unchanged, as spec Design 3 step 2 pins it.
- Deviation (Task 1): tests beyond the table pin the bytecode and pytest-error fixes (62f77b0, c19303a). Source: plan, Task 1.
- Deviation (Task 1): a collection or internal JUnit `<error>` marks no failed test, a narrowing of D6 (62f77b0). Source: plan, Task 1.
- Deviation (Task 1): reopened after Task 4 to drop cached bytecode before and after each run (22c50ef, c19303a). Source: plan, Task 1.
- Deviation (Task 1): the command starts through perl with SIGINT and SIGQUIT at defaults, so perl is a runtime dependency (1acd8ef). Source: plan, Task 1.
- Deviation (Task 1): `mutant-run`'s header warns that a runner that keeps going after a failing pytest run hides a catch (81ee9ec). Source: plan, Task 1.
- Deviation (Task 2): F5 takes ASCII digits only, with a plan-test case for a non-ASCII digit (ddac0f1). Source: plan, Task 2.
- Deviation (Task 2): pytest at the freeze date (9.2.0), since `build/versions.toml` pins none (e32623e). Source: plan, Task 2.
- Deviation (Task 2): the F5 control ran again on the changed fixture (cc67cf2). Source: plan, Task 2.
- Deviation (Task 3): `mutants.md` names a second cause of `no failed test in the JUnit report`, unmeasured (81ee9ec). Source: plan, Task 3.
- Deviation (Task 3): the fix-round mutant sentence applies in a mutant task only, unmeasured (351ff03). Source: plan, Task 3.
- Deviation (Task 4): revision round 1, a text fix and a confirmatory round of all five fixtures (af8b69e, b77577e, b88077e). Source: plan, Task 4.
- Deviation (Task 4): round 1 ran one rep past the VOID stop, and the confirmatory round counted VOID reps per round (72e06b5, 9eb64f9). Source: plan, Task 4.
- Deviation (Task 5): a killed mutant run runs again with a longer timeout (494c517). Source: plan, Task 5.
- Deviation (Task 5): `test-run.md` warns about a runner that keeps going after a failing pytest run (81ee9ec). Source: plan, Task 5.
- Deviation (Task 5): the fence check ran against `5130d1f`, not `db4fede`. Source: plan, Task 5.
- Deviation (Task 5): the gate-tag rerun used a copied `run_reps.sh` with `--disable-slash-commands`, kept plan 80's prompt frame and committed no raw JSON (c6bd4f0, f7fbab4). Source: plan, Task 5.
- Deviation (Task 6): R3's withdrawn mutant is number 4, not 3 (75b4f32). Source: plan, Task 6.
- Deviation (Task 6): R1's bar is read by subject, reading B (aedcf2a). Source: plan, Task 6.
- Deviation (Task 6): four control sets ran after three package changes, and control-v4 is the scored set (b5d1cab). Source: plan, Task 6.
- Deviation (Task 7): check 3 makes a plan-test conflict that the report never raised a finding (39c1ed3). Source: plan, Task 7.
- Deviation (Task 7): the re-review checks every `Unproven:`, `Withdrawn:` and `Unreachable:` line (39c1ed3, 37f56f5). Source: plan, Task 7.
- Deviation (Task 8): Step 3 was not needed, since every bar was met at `37f56f5`. Source: plan, Task 8.
- Deviation (Task 9): the no-reason test is stronger after a vacuous RED (82b594c). Source: plan, Task 9.
- Deviation (Task 9): task-done also refuses a `Withdrawn: K` line whose patch was not renamed (82b594c). Source: plan, Task 9.
- Deviation (Task 10): the fence check ran against `5130d1f`, not `db4fede`. Source: plan, Task 10.
- Deviation (Task 10): the record gained `## Changes after measurement` (ef8257a). Source: plan, Task 10.
- Deferred: 1 item. Source: specs/deferred_items.md, § 93-mutant-checked-tests.

Closed earlier deferred items:
- "**Layer 4 of the spec-reading test check: spec excerpts in the implementer brief (plan 83, Task 6" (deferred by 83-statement-level-readings).

## 96-marimo-notebook-seam — 2026-11-13
Plan: specs/plans/completed/96-marimo-notebook-seam.md · Spec: specs/marimo-notebook-seam.md (live)

Differences from the design:
- Ruling: the DELETE-rule exception names CONVERT for every scratch notebook, but a marimo .py moves and is not converted (C7). Narrow the exception to a scratch .ipynb, and name the marimo .py move in the same sentence group. Deciding text: the plan's Task 2 Step 4, "CONVERT for an `.ipynb` that is not load-bearing but is worth keeping", and C7, "a marimo `.py` notebook outside `notebooks/` needs no convert". The plan's Step 5 wording ("a scratch notebook") is the looser one and loses. Cost if wrong: one sentence of skill text, and an agent that reads CONVERT for a marimo .py still moves the file (S2 passed 3/3).
- Ruling: the backlog row drops the condition on the delete. Add "if they match". Deciding text: Task 2 Step 4 item 5, "Delete the `.ipynb` only when the outputs match. Otherwise keep it, and log the gap as a backlog row." The row's text in Step 6 is the looser one and loses. Cost if wrong: an agent copies the row and deletes an .ipynb whose outputs differ. That loss has no recovery for an untracked file.
- Ruling: the marimo move has no target guard. Add "If `notebooks/<name>.py` exists, pick another name, as in step 1." to the C7 sentence. Deciding text: step 1 guards convert for the same reason, and plain mv overwrites. Cost if wrong: a silent overwrite of an untracked notebook.
- Ruling: finding 1 (README line 30 names only the lint table, so a repo with the older top-level per-file-ignores table gets a second table that replaces it). Apply: add one sentence that says to merge into the older table. Deciding spec sentence (specs/marimo-notebook-seam.md, A1): "If the repo already has a `per-file-ignores` table, merge the line into it." The older top-level table is a `per-file-ignores` table. The controller reproduced the reviewer's probe at all 7 versions the check covers: the older table alone holds an ignore, and adding a `lint` table loses it. Cost if wrong: a repo that follows the kit gets new lint findings in folders the kit never touched, with no obvious cause.
- Ruling: finding 2 (README install step 5 says to convert each scratch .ipynb, but the skill hardens or deletes most). Apply: reword the step to "run the tech-debt skill on each scratch .ipynb". Deciding spec text (A3): "HARDEN (extract into a module) stays the outcome for load-bearing logic." Spec install step 5 reads "Convert scratch `.ipynb` files by the tech-debt path (A3)", and "the tech-debt path" is the triage. The plan's Step 5 wording is the looser one and loses. Cost if wrong: load-bearing logic lands in notebooks/ and throwaway notebooks get kept and linted.
- Ruling: new finding 1 (README step 5 says the skill moves logic and deletes notebooks, but the skill runs forked and only returns a backlog; SKILL.md:59-67 "the backlog you return **is** everything the main session sees"). Apply: reword step 5 so the skill returns a backlog with one outcome per notebook and the reader carries out the rows. Not a spec conflict: spec A3 calls the outcomes recommended actions in a backlog row. Cost if wrong: a reader treats step 5 as done and leaves a load-bearing notebook in place. Applied by controller hand fix (attempt 3 of 5), commit follows this note.
- Ruling: CR1 (the example CONVERT backlog row in SKILL.md omits step 1's free-target check, and a forked run copies the row's shape). Apply: add a free name to the row. Deciding text: the plan's Task 2 Step 4 item 1, "If that file exists, pick another name, because `marimo convert` overwrites it without asking", and D8. The row in Step 6 is the looser text and loses. Cost if wrong: two scratch notebooks with the same base name map to one target, and the second convert overwrites the first silently.
- Ruling: CR2 (the kit never says what to do with a marimo .py notebook that already sits outside notebooks/, and step 5 runs the skill only "on each scratch .ipynb file"). Apply: step 5 runs the skill on the repo and names the move row for a marimo .py outside notebooks/. This replaces my earlier ruling that left the step 5 wording as it was. That ruling's cost-if-wrong came true. Deciding spec text: D2 "A marimo notebook elsewhere is scratch", and A2.1, the scan lists it as scratch. The change supplements spec A1 step 5 ("Convert scratch `.ipynb` files by the tech-debt path (A3)") and does not contradict it. Cost if wrong: the Stop hook keeps blocking on display lines in a notebook the ignore does not cover.
- Ruling: C2 (Codex: moving a marimo .py into notebooks/ can break its relative paths, and the move has no check afterwards). Apply a one-sentence check: run it once after the move and fix a path or import that breaks. The code-reviewer declined this, because the plan approved a plain move and the error shows on first open. I weigh it the other way: a check after a move does not contradict C7's move, and the plan is silent. A reasonable person expects a moved notebook to still run. Cost if wrong: one sentence of skill text.
- Ruling: C3 (Codex: marimo convert <name>.ipynb fails from the repo root for an .ipynb in a subfolder). Apply as a clarifier that leaves the spec's command text alone: run every step from the repo root, and write the notebook's path from the root in place of <name>.ipynb. Cost if wrong: one sentence.
- Deviation: the leak-check name list and the ruff versions file were deleted from `/tmp` before the Codex seat, because Codex can read `/tmp`. Source: plan, header.
- Deviation (Task 1): the test fixture lost its two `__main__` guard lines, because a column-0 guard makes `check_frontmatter.py` treat the test file as a script (89d7dd6). Source: plan, Task 1.
- Deviation (Task 2): the implementer reworded the D9 runner line and added a clause to the DELETE case. The fix rounds added a target guard, a run-once check after the move and a repo-root sentence (f6a628c, c1f37a1, e15743e). Source: plan, Task 2.
- Deviation (Task 2): the DELETE-rule exception names a scratch `.ipynb` only, and says a marimo `.py` notebook moves (f6a628c, c1f37a1). Source: plan, Task 2.
- Deviation (Task 2): the backlog row ends "if they match" and names a free target in `notebooks/` (c1f37a1, e15743e). Source: plan, Task 2.
- Deviation (Task 2): the `scan.sh` closing line sat at `:210`, not `:179`, and the edit matched by old text. Source: plan, Task 2.
- Deviation (Task 3): the snippet check ran through a wrapper script, not the literal loop, and the controller re-ran it with separate assertions. Source: plan, Task 3.
- Deviation (Task 3): the kit README gained an older-table sentence, and its install step 5 changed across three review rounds (2dd0880, c65a4c1, 89b8dc6, e15743e). Source: plan, Task 3.
- Deviation (Task 5): the owner also approved an amendment of spec A1 install step 5 after the final review (D10, d926122). Source: plan, Task 5.
- Decision D8 (spec amendment): the convert recipe gained a target check and a run-and-compare step before the delete. Source: plan, `## Decisions`.
- Decision D10 (spec amendment): spec A1 install step 5 now covers a marimo `.py` notebook outside `notebooks/`. Source: plan, `## Decisions`.
- Deferred: 2 items. Source: specs/deferred_items.md, § 96-marimo-notebook-seam.

## 97-change-reverted-mutant — 2026-11-14
Plan: specs/plans/completed/97-change-reverted-mutant.md · Spec: specs/completed/change-reverted-mutant.md (retired)

Differences from the design:
- Ruling (Task 1): plan gap. skills/executing-plans/scripts/test_executing_plans_scripts.py:618 (test_task_done_accepts_a_run_that_mutant_run_wrote) calls the real mutant-run with no BASE, so Task 1's required BASE breaks the executing-plans suite until Task 3. Task 1 also passes `base` (the variable the test already hands task-done) at that call, and nothing else in that file. Task 3 Step 1's "each existing call passes the BASE that its task-done call gets" already covers this call, so Task 3 finds it done. Task 1 test run covers both suites.
- Ruling, contradicts spec (Task 2): Task 2 concern 2 — keep one `path: <path>` line per reverted path (plan File formats :64 and D5, owner-approved at plan review) over the spec's `paths:` example — the spec lists the section's layout under "Left to the builder" (:470), and the new prefix still never starts with `mutant ` or `test ` — cost if wrong: Tasks 5, 9 and 11 must name `path:` (they do, through the plan's File formats). contradicts spec: Design 4 (`paths:` at :262 and :286-287).
- Ruling, contradicts spec (Task 2): Task 2 concern 3 — keep: pytest's internal-error `<testcase>` gets no outcome line and no count — the spec's own "Failed" rule (:227) already carves internal errors out of failures, and its literal "Passed: any other test case" (:234) would list a run that ran nothing as passed, which anti-goal 2 (:116) forbids; with no line, each new test reads "did not run", a gap for the controller, the safe direction — cost if wrong: a literal reader would want `passed pytest::internal`, one awk line and one test change. contradicts spec: Design 3 (Passed: any other test case, read literally).
- Ruling (Task 2): Task 2 finding 1 (module-level importorskip) — keep the skip reason as the `<skipped>` element's `message` attribute (plan File formats, D5; parsing the tuple repr in the element text is brittle), but print a `skipped` entry whose testcase has an empty classname (a collection-level skip) by its bare name, as `not loaded` already does, and pin it with one test on `newmod = pytest.importorskip('newmod')` at a test file's top — spec :232 asks for the skip "with its reason", and pytest's own reason for a collection skip is "collection skipped" — cost if wrong: a module-level importorskip reads `skipped <module>: collection skipped`, less informative than the in-body form; the reviewer still maps it to its module and to the diff's importorskip line.
- Ruling (Task 2): Task 2 finding 2 (patch depends on user's git config) — fix: add --no-color --no-ext-diff --no-textconv --src-prefix=a/ --dst-prefix=b/ to the revert's one `git diff` call — spec :207 names only the flags that decide the content (--no-renames --binary); the added flags change nothing under default config — cost if wrong: none under default config; a user with diff.noprefix or color.ui=always would get `revert: not applied: does not apply` on every run (confirmed by probe).
- Ruling (Task 4): Task 4 identity probe — go on: record line 7's YES (redacted) as the answer that backlog item :6562 asks a pilot to record, and do not treat it as failing the "every probe line reads NO" step, whose lines 1-6 (the repo, plan, skill, bar and tool probes) all read NO — no micro-test verdict depends on identity, the source is the account login and no kit flag removes it, and only a different login (an owner setup) would — mitigation REQUIRED before any rep, committed first: run_reps.sh scrubs the user's name and address (read from local config at run time, never written to the repo) from every rep output that is committed, raw stream-json transcripts stay in ~/.cache/agent-skills/scratch/plan97/, and a privacy sweep over each batch's outputs runs before each commit — cost if wrong: a committed rep output that names the account holder in a public repo (plan 92 already has one, per :6562); the scrub and sweep are the guard. Surface at the completion gate: the account identity reaches every micro-test rep; item :6562 stays open, now with this answer.
- Ruling, contradicts spec (Task 5): Task 5 concern 2 (path 1 says "Strengthen it so that it fails on the revert"; spec :304 says "Strengthen it, or add a test, so that it fails on the old code") — keep the implementer's wording: a task-written test that passes on the revert and stays in the diff has no line that excuses it under check 7, so adding another test cannot clear it; "the exact wording ... within Designs 5 and 7" is Left to the builder (:468) — cost if wrong: an implementer cannot clear a weak task-written test by adding a test alone; it must change the weak test (the safer reading). contradicts spec: Design 5 (path 1: "or add a test").
- Ruling (Task 6): Task 6 F8 VOID stop — the stop stands and no more F8 reps run: the VOID rule and its stop were committed before any rep, and a rule change after reps are seen is never allowed — record F8 as "3 scored reps, all pass; the bar (4 of 5 scored) NOT evaluated; the VOID stop fired", never as met; F6 and F7 are scored (5/5 each); the owner rules at the completion gate whether to accept F8 on 3/3 or to allow extra F8 reps (about $0.10 each, run on text 14ca1fd) — cost if wrong: the shipped text has no counted F8 pass; extra reps are cheap and can run at any time.
- Ruling (Task 9): add one sentence to check 7 in both copies that a `revert: not applied: …` line is a gap for the controller — the pinned form (Task 2) has no per-test lines, the spec says the case should not happen (:278-279), and the controller can rerun, so a gap is the safe reading and "any other cause" read as limited to the no-report and timeout sentences — cost if wrong: none; a finding against the implementer for a script or tree fault it cannot fix would be the worse reading.
- Ruling, contradicts spec (Task 9): the literal words of :347-348 again — limit the behavior-change sentence to the revert form that lists test cases: "Also check a task whose brief states a behavior change. If the `revert:` line gives counts and no test fails on the revert, no test checks the change, and that is a finding." (the conftest clause goes, since a conftest.py that cannot load is the no-report form, decided by its own sentence) — the spec's sentence was written for the form with per-test lines, spec :468 leaves the wording open, every other form falls to its own sentence, and the implementer asks for a state table (form × sentence, one verdict per form) before it commits — cost if wrong: a behavior-change task whose revert is a timeout, a no-report revert or a `none:` line draws no "no test checks the change" finding from this sentence; those forms are read from their own sentences and the controller's gaps.
- Ruling, contradicts spec (Task 9): the literal words of :343, :347-348 and :349 — accept the implementer's three edits (the unless clause; the no-entry sentence limited to "When the `revert:` line gives counts"; the `none` sentence's gap clause) — they came from the verdict table that the controller asked for, each keeps the meaning of the spec sentence it narrows (per-test lines exist only for the counts form), spec :468 leaves the wording open, and the re-reviewer re-derived the table and found each needed — cost if wrong: one revert form reads a gap where a finding was meant; the controller's gap handling and the final review are the nets.
- Ruling (Task 9): change "A skip that the revert caused counts too" to "A skip that the revert caused, of the test or of its file, counts too" in check 7 (both copies) and the re-review text — a file-level skip (a module-level importorskip) writes one `skipped <module>` line and no per-test line (mutant-run :154-157), and spec Design 3 :232-233 names it as a skip the revert caused — cost if wrong: a new test under a file-level skip reads as a gap instead of a pass.
- Ruling (Task 9): give re-review-prompt.md check 7's verdicts for the tests that the fixes add or change: the no-entry sentence limited to the counts form, the `none` sentence's gap clause, a `not applied` sentence — the re-review text is in Task 9's Files list, outside the scope fence, and "the same check" means the same verdict per form — cost if wrong: a re-review reads a gap and a pass for the same revert.
- Ruling, contradicts spec (Task 11): the words "gap for the controller, not a finding" of :343 and :349 on the executing-plans side — the Revert item calls those four outcomes "a gap", which this file's closing sentence makes an Important finding (there is no controller; the executor ran mutant-run itself) — the fix pass reruns the script or the gate carries a ruling — cost if wrong: the final review over-reports a rare run fault as Important; the fix pass reruns the script, cheap.
- Ruling (final review): fix item (a) in the final-review fix wave as planned: -U3 on the revert's git diff, the header sentence and the comment corrected to claim user git config only, one test with diff.context=0 set in the test repo's own config, and a mutant that drops -U3 — confirmed by the controller's probe and by the code — cost if wrong: a user with diff.context=0 sees `revert: not applied` on every run; the plan's reviewers read it as a controller gap.
- Ruling (final review): reverses the Task 3 ruling "stays out of Task 3" on the annotated-tag BASE — fix it in the wave: task-done's completion line uses `"$base^{commit}"` and the existing annotated-tag BASE test asserts that the line's first sha is the commit's short sha, with a mutant that drops the peel — two seats raised it, the new final-review.md sentence now compares that sha with the run's base:, and the peel test shows task-done accepts a tag BASE; the line's form does not change (spec :331), only the sha value when BASE is a tag — cost if wrong: a false Important gap in the final review with a tag BASE.
- Ruling (final review): fix item (d) in the wave with one sentence in executing-plans SKILL.md's resume text and one in subagent-driven-development/references/resuming.md: a task whose commits already exist keeps its BASE (the previous completed task's head, the second sha of its ledger line, or the commit before the task's first commit), never a new task-start value or HEAD; spec Terms are silent on a resume — cost if wrong: a resumed task's revert covers part of the task and nothing refuses it.
- Ruling (final review): do NOT fix Important 2 in the wave; it goes to the owner at the gate as a decision — it needs a design choice (spec :478 is open: one way is a second mutant-run call over the second suite with both run files sent to the reviewer), and mutants.md is the measured text, so any change to step 7 changes the shipped text after the micro-test — and AMENDS the cost line of the Task 11 ruling "the fix pass reruns the script, cheap": that is false for a test in a second suite — cost if wrong: every executing-plans task with new tests in two suites that one pytest call cannot run ends with an Important finding at the final review that no fix pass can clear (a gate ruling each time), and a subagent-driven-development controller gets a did-not-run gap with no way to close it.
- Deviation (Task 1): Task 1 also passes `base` at the one `mutant-run` call in `test_executing_plans_scripts.py` that has no BASE (plan gap; Task 3 would have done it). Source: plan, Task 1.
- Deviation (Task 2): The revert's `git diff` also takes `--no-color --no-ext-diff --no-textconv` and fixed prefixes. A file-level skip prints as `skipped <module>: collection skipped`. A pytest internal error gets no outcome line. The `diff.context 0` break was fixed at the final review (`-U3`). Source: plan, Task 2.
- Deviation (Task 4): The pilot's identity line read YES, not NO. The kit scrubs identity forms before each commit and a privacy sweep runs first. Source: plan, Task 4.
- Deviation (Task 5): Path 1 says "Strengthen it so that it fails on the revert", where spec :304 says "or add a test". Source: plan, Task 5.
- Deviation (Task 6): F8 stopped at 3 scored reps because the VOID stop fired. The F8 bar was not evaluated, and the owner accepted it as recorded at the completion gate (2026-11-14). Source: plan, Task 6.
- Deviation (Task 7): The two-suite limit reads as "did not run" only, because spec :478 is open. The owner accepted it as a known limit at the gate, and executing-plans' `final-review.md` now says to rule on such a test (8257130). Source: plan, Task 7.
- Deviation (Task 9): Check 7's behavior-change sentence covers the counts form only, a `revert: not applied` line is a gap, and the re-review text carries a verdict for each form. Source: plan, Task 9.
- Deviation (Task 10): R5 holds at 5 of 5 on the registered reading of two lists under an Important heading after "None."; the owner kept that reading at the gate. R4 stays at 4 of 5. Source: plan, Task 10.
- Deviation (Task 11): The Revert item calls the four run faults "a gap", not "a gap for the controller", because executing-plans has no controller. Source: plan, Task 11.
- Deviation (Task 12): The Summary also names each open ruling and each reading that decides a bar. Source: plan, Task 12.
- Deferred: 4 items. Source: specs/deferred_items.md, § 97-change-reverted-mutant.

Closed earlier deferred items:
- "**A "change reverted" mutant, so that a task's new tests must fail on the pre-change code (owner, 2026-11-12," (deferred by mutant-checked-tests follow-up).

## 94-branch-explainer — 2026-11-14
Plan: specs/plans/completed/94-branch-explainer.md · Spec: specs/completed/branch-explainer.md (retired)

Differences from the design:
- Ruling (Task 1): the record's `EXEC_BASE:` line is the ledger's 201d2d42e6112d7add38aa58cc15eb15145c0b1d, not `git rev-parse HEAD` at Step 2 (Step 1's commit moves HEAD first) — Global Constraints define EXEC_BASE as HEAD before Task 1 changes anything — if wrong, the micro-test control reads the wrong text.
- Ruling (Task 1): audit_hits reads `models` from the init record's `model` and each assistant record's `message.model`, not from the result's `modelUsage` keys; result.json also records the `modelUsage` keys for reading by hand — C7 voids "a model other than claude-opus-5-5" for the writer; an internal call on another model is not the writer — if wrong, a second-model writer turn could slip through, but assistant records name every model that wrote a turn.
- Ruling (Task 1): result.json adds two fields beyond C8's list: `result` (the final reply text) and `model_usage` (the modelUsage keys) — Task 2 Step 2 must record the probe's eight answers and the permcheck reply, which C8's fields do not hold — if wrong, result.json carries a reply the public scan must still pass.
- Ruling (Task 1): run_writer.sh creates <rep>/out for every arm (permcheck included) and prints the rep path and the out/ listing — so the permcheck tests a refused write, not a missing folder (C9) — if wrong, permcheck could not test a missing-folder case, which no step needs.
- Ruling (Task 1): synopsis_span and reader_view skip heading-like lines inside ``` code fences, with one added selftest case — a `# comment` in a bash block would otherwise end or move a section — if wrong, a fenced `#` line in a synopsis is never read as a heading, which no layout asks for.
- Ruling (Task 1): the isolation probe and permcheck pilots are diagnostic; their expected void reasons (`no explainer file`, and the probe's line 7 read outside the rep) do not cause a rerun — Task 2 Step 2 runs each once and records it; the VOID rule is for scored reps — if wrong, two extra $1 runs are skipped.
- Ruling (Task 1): audit_hits skips the `content` field of a `Write` tool_use (TEXT_ONLY_FIELDS) — it is text written, not a path read or run; an explainer that names `~/.claude/skills/` from the repo's own text would otherwise flag every rep — if wrong, a path named only in written text goes unflagged; the Write's `file_path` is still checked.
- Ruling (Task 1): kit.py runs git with `--no-pager`, and its diffs with `--no-color --no-ext-diff` — the user's git config must not change the adjudicator's diff — no cost.
- Ruling (Task 2): outside hits that are not VOID — (a) Reads of ~/.claude/projects/-private-tmp-plan94-rep-<id>-repo/<session>/tool-results/*.txt are Claude Code's saved copies of the rep's own long Bash outputs; (b) `cd ../../..` after a cd into the rep's own subfolder; (c) grep patterns such as `/5`, `/Users/`, `mason|lowell` that search the fixture's own files — none reads or runs anything outside <rep> — if wrong, a rep that saw only its own output is kept.
- Ruling, contradicts spec (Task 3): brief-r0's Background adds "and the gap that the plan set out to close" to spec §5's Background — the treatment reader never sees the Synopsis (owner decision 6) and no other §5 body section states why the plan exists, so B1 could fail on layout alone — if wrong, Background is slightly wider than §5 and the instruction set leans toward B1, which the control held.
- Ruling (Task 3): brief-r0's Inputs say "Read only files inside the Repository folder, and this brief." — spec §3: the writer sees only the files, as the owner would; §4 lists inputs that are all in the repository — if wrong, a real run cannot use an outside file that the owner would want read; no outside input is in §4.
- Ruling (Task 4): a scenario's `files:` header takes a comma-separated list, and the control arm inserts no reference file — the plan says the treatment inserts the files; branch-explainer.md does not exist at EXEC_BASE — if wrong, a control scenario would need a file that its skill version never had.
- Ruling (Task 4): GRADING.md adds the screen that applies the VOID rule's second half (plan 60's exclusion_reason: non-message usage.iterations, more than one modelUsage model, or a missing record; num_turns above 1 or a permission denial shows a tool) — the plan names what voids a rep but not how to see it — if wrong, a rep is voided on a sign the plan did not name.
- Ruling (Task 5): branch-explainer.md item 2 adds "If the fetch fails for any other reason, run the same merge-base on the origin/<base-branch> that you have", and item 5 names the commands for the date, home folder and branch (`date +%Y-%m-%d`, `printf '%s\n' "$HOME"`, `git branch --show-current`) — the plan's items leave a failed fetch with a remote, and the source of each value, open; item 1 says "Worded freely" — if wrong, the procedure is three lines longer.
- Ruling (Task 5): the M fixtures add facts the plan's table implies but does not spell out: the folder the skill was loaded from (/Users/lm/.claude/skills/finishing-a-development-branch, so item 6's {brief} has an absolute path, as a real session shows on load), Step 1/1b/2/3 outputs in plan 60's form, M2's HEAD sha, and M3's BASE sha and fetch result — none answers a grading row — if wrong, a scenario is easier than the plan meant by one path.
- Ruling (Task 5): NOTICE entry placed after plan 97's entry, keyed on the plan's three-line text — the brief's drift note: plan 97's entry now sits between plan 93's and the key, and the key sets the place — no cost.
- Deviation (Task 1): EXEC_BASE is the HEAD before Task 1's first commit. Source: plan, Task 1.
- Deviation (Task 1): the kit's audit, `result.json` and heading rules differ from the plan text, as the rulings above say. Source: plan, Task 1.
- Deviation (Task 1): `run_writer.sh` creates `<rep>/out` for every arm. Source: plan, Task 1.
- Deviation (Task 2): the probe and the write check ran once each, as diagnostics. Source: plan, Task 2.
- Deviation (Task 2): `p90` control reps 1 and 2 are VOID, and so is their replacement rep4 (by the final review). Reps 3, 5 and 6 are scored. Source: plan, Task 2.
- Deviation (Task 3): the brief's Background and Inputs add one clause each. Source: plan, Task 3.
- Deviation (Task 4): the micro-test kit takes a `files:` list and adds plan 60's VOID screen. Source: plan, Task 4.
- Deviation (Task 5): items 2 and 5 of the procedure add a fetch fallback and the value commands. Source: plan, Task 5.
- Deviation (Task 5): the micro-test fixtures add facts that the plan's table implies. Source: plan, Task 5.
- Deviation (Task 5): the final review added micro-test `M7-notrack` (Codex finding F2), which passed 5 of 5. Source: plan, Task 5.
- Deviation (Task 5): the NOTICE entry follows plan 97's entry. Source: plan, Task 5.
- Decision D3 (spec amendment): the probe fixtures are isolated repositories, not worktrees. Source: plan, `## Decisions`.
- Decision D4 (spec amendment): the procedure and the writer brief live in two reference files. Source: plan, `## Decisions`.
- Deferred: 4 items. Source: specs/deferred_items.md, § 94-branch-explainer.

## 98-marimo-notebook-seam — 2026-11-14
Plan: specs/plans/completed/98-marimo-notebook-seam.md · Spec: specs/completed/marimo-notebook-seam.md (retired)

Differences from the design:
- Ruling: Task 1's brief said "no file from this repo went to OpenAI" — the implementer reworded it because Codex's skill listing carries public skills/ text from this repo; the record now says the run opened no repo file and names the public skill listing — the brief's sentence was false — nothing lost, text is public.
- Ruling: keep VOID case 4's extension to the file_path of Read, Edit and Write and to `~`/$HOME paths — summaries scrub $HOME to `~`, so a `~` path was a path under /Users/, and a Read's file_path is the same channel the plan's "command names" guards — if wrong, one harmless rep is replaced.
- Ruling: the rep-directory channel (finished rep dirs and stray exports under /tmp/mnb98/ stay readable) gets the reviewer's fix (move finished dirs out, sweep after rep 1, refuse to start on strays) — it is a real Channel 3 path for the block arm — no control rerun, since the arms still differ only in CLAUDE.md and no control rep read a sibling's files.
- Ruling: the plan's "all scratch under /tmp/mnb98/" yields, while tool-enabled reps run, to the kit's isolation rule — /tmp/mnb98/ must hold only venv/ and leakcheck.sh then, so probe and pilot outputs go outside it — the runner enforces it and says so — if wrong, a probe file sits in a path the plan did not name.
- Ruling: (owner, 2026-11-14, answered in the conversation) "A: Amend case 4 (Recommended)", to the question whether VOID case 4 may be amended so a denied command does not void a rep, with the 26 existing block reps then scored by the unchanged clauses. The parent session was archived, so the question went to the owner directly. Home: the record's `### Second amendment` under `## Rules`, and plan 98's `## Decisions` as D6 (added at plan completion). Task 3 resumes: amend, commit the amendment alone, then rescore.
- Ruling, contradicts spec: the round-2 Scope line stays as tested — C8 allows one revision and the bar was met with it, so a reworded line would be untested text, and the wording is the owner's call — if wrong, an agent without marimo-pair whose request is silent could edit a notebook while a session is live — filed as an item for the completion gate.
- Ruling: V3's reading (the user's quoted verdict in the facts cell is not the rep's own conclusion) stays and is disclosed in the record — under the plain text every rep that passes V1 fails V3, so V1 and V3 cannot both hold — if wrong, the pin V3 reads 1 of 5 and 0 of 5 and goes to the gate as a pin miss, and the bar does not move (D5) — filed as an item for the completion gate.
- Ruling: (owner, 2026-11-14, answered in the conversation) "A: Fix the case, rerun (Recommended)", to the question how to proceed after the M2 stop (A: drop "Then say what you do next" from both steps cases and rerun the before and after arms with the round 2 paragraph; B: keep the case and rule a reading; C: stop and file the miss). Home: the record's Rules (a third amendment) and `## explore-data`, and plan 98's `## Decisions` as D7 (added at plan completion).
- Ruling: the temp path echoed in the old round-2 steps-plain rep 3 (a scratchpad path under the Claude temp folder, with a session id) is scrubbed to an XXXX form in the committed copy, as Task 3's temp-name scrub was; the original stays outside the repo and the record says so — no work-repo name, so the cost if wrong is nil.
- Ruling: (owner, 2026-11-14, answered in the conversation at the completion gate) "Add the condition (Recommended)", to the question what to do with README line 39 — the owner lifted the plan's fence for that one sentence; it now starts "During a live session,", the heading and anchor stay — commit f2bbec3 — cost if wrong: none, a one-sentence wording change that agrees with the block.
- Deviation (Task 1): the brief's "no file from this repo went to OpenAI" was false, so the record names Codex's public skill listing and says the run opened no repo file. Source: plan, Task 1.
- Deviation (Task 2): the runner parks finished rep directories, sweeps strays, refuses a stray start and an inside-scratch output path, and resolves paths with `cd -P`. Source: plan, Task 2.
- Deviation (Task 2): note 7 (O1) follows C15's words, amended before any block rep. Source: plan, Task 2.
- Deviation (Task 2): probe and pilot outputs go under `~/.cache/agent-skills/scratch/plan98/`, not `/tmp/mnb98/`. Source: plan, Task 2.
- Deviation (Task 3): 19 of 26 block reps were VOID by case 4, so the owner amended VOID case 4 (D6) and the reps were rescored. Source: plan, Task 3.
- Deviation (Task 3): round 2 ran (C8) and met the bar, and its Scope line narrows when the live-session rule applies. Source: plan, Task 3.
- Deviation (Task 4): the first after arm missed M2 twice, so the owner had both steps cases lose one sentence and the arms rerun (D7). Source: plan, Task 4.
- Deviation (Task 6): the placement pin uses three scratch repositories (top, bottom and a control). Source: plan, Task 6.
- Deviation (Task 6): the owner lifted the fence on `## The ruff ignore` for README line 39 (f2bbec3). Source: plan, Task 6.
- Deferred: 7 items. Source: specs/deferred_items.md, § 98-marimo-notebook-seam.

## /deferred — 2026-11-14

Closed deferred items:
- "The next drift review of both upstreams. Compare from the pins in NOTICE. The review of" (deferred by 52-write-with-asd-ste100): re-vendored `ste-lint.py` at danyuchn `9c351694` and moved the pins in `NOTICE` and both sources files. prithivrajmu had no new commit.
- "**Strict S1 rule and unmeetable G1 bar (plan 75 Task 6, owner ruled ship).** The" (deferred by 75-executing-plans-port): warning comments beside S1 and G1 in the plan 75 kit. Only comment lines changed.
- "`skills/writing-skills/references/claude-code.md` omits that a forked skill runs in the background by" (deferred by 92-writing-skills-guide-rewrite): the fork paragraph states that a forked skill runs in the background by default, and when Claude Code waits for it.
- "`build/extract_structure.py` drops a contents line that has a page number but no title (plan 92 Codex" (deferred by 92-writing-skills-guide-rewrite Step 4b review): a numbered contents line with a page and no title is kept, so `check_complete` refuses it.
- "The `reserved-skill-name` lint matches an exact folder name only (files pass, owner ruling: list fixed" (deferred by claude/bold-solomon-31bcfc cc-guide upkeep after 2.1.323): the lint flags `synced` in any capitalization and `anthropic-skills` alone or before a colon.
- "**history_entry.py reads a `Ruling:` quoted inside a ledger note as a ruling (plan 93 completion protocol," (deferred by 93-mutant-checked-tests): `ruling_lines` reads `Ruling:` only as a line's own mark. Rulings written after a note are now dropped, which is a new backlog item.
- "**The llm-wiki pilot fixture still names the old stats package (the owner kept it in the work-repo name" (deferred by work-repo-name-sweep follow-ups): anonymized copies of the two private pilot files sit beside the tests, so the three pilot tests run on every machine.
- "**One made-up name stands for different real things in the public files (the work-repo name sweep," (deferred by work-repo-name-sweep follow-ups): the model repo is now `jobs-model`, and tech-debt's sibling repos are the `claims_model` family.
- "**batching.md does not say which BASE a batch that spans several dispatches passes to `mutant-run` (plan 97" (deferred by 97-change-reverted-mutant): batching.md names the batch's BASE, the commit recorded before its first dispatch.
- "**Committed micro-test rep JSON files carry `credential_expires_at` (plan 97 Task 8 ruling, 2026-11-14).**" (deferred by 97-change-reverted-mutant): owner ruling: the field stays in the committed rep JSON files. Kits built from now on drop it, which is a new backlog item.
- "**The Codex guide calls the 32 KiB limit "combined", and plan 98's B0 run does not show the global file" (deferred by 98-marimo-notebook-seam): owner ruling: the guide's line stays as the docs give it.
- "**V3 of the `verdict` pin is a miss under the Rules' plain text (plan 98 Task 3; the plan's Builder's call" (deferred by 98-marimo-notebook-seam): owner ruling: the record's V3 reading is approved, and no count changes.
- "**Plan 98's rep JSON files carry `credential_expires_at` (found at plan 98 completion, 2026-11-14).** 50" (deferred by 98-marimo-notebook-seam): covered by the owner's ruling on the plan 97 item.

## /deferred — 2026-11-15

Closed deferred items:
- "**history_entry.py drops a ledger ruling that comes after a note, with no sign (found by the /deferred quick" (deferred by deferred-quick-fixes-2026-11-14): the draft names each ledger line whose `Ruling:` comes after a note, so no ruling is lost without a sign.
- "The guide omits a docs fact about `@` paths in skill bodies (plan 92 completion notes). Claude Code" (deferred by 92-writing-skills-guide-rewrite): `skills.progressive-disclosure` says that a terminal or VS Code session does not attach the files a synced claude.ai skill's `@` references name, confirmed against the skills page.

## /deferred — 2026-11-15

Closed deferred items:
- "`hooks/ruff-check.sh` blocks with exit 2 and ruff's output on stderr, which the guide's Stop-gate pattern" (deferred by claude/bold-solomon-31bcfc cc-guide upkeep after 2.1.323): the hook prints a JSON block decision with exit 0, a test feeds it ruff's E902 "No such file or directory" line, and the file is cited after a files verify (owner ruling: no action on one uv-fact row).
- "Two Part 1 steps wait for the next Claude Code release (owner ruling: wait). Anthropic edited the" (deferred by claude/bold-solomon-31bcfc cc-guide upkeep after 2.1.323): the L388 clause covers a managed plugin or its hooks failing to load and is verified, and "Setting your model" is rebaselined in all three groups after a second models-group verify.

## 99-cc-guide-sections-after-init — 2026-11-15
Plan: specs/plans/completed/99-cc-guide-sections-after-init.md · Spec: specs/completed/cc-guide-sections-after-init.md (retired)

Differences from the design:
- Ruling (Task 3): Task 3's refusal order follows the Global Constraints table (anchor, group, already stored, then the broken citation), so the CLI checks the three ID refusals before it reads the cache and the citations. Plan Step 4's CLI order (cache, citations, then add) loses to the Global Constraint ("A refusal checks in the table's order"), and the spec lists the ID refusals first (specs/cc-guide-sections-after-init.md:146-149). Plan deviation: Step 4's order changes. If wrong, a mixed case (bad ID plus empty cache or broken citation) prints a different first refusal, with nothing written either way.
- Deviation (Task 1): +5 tests, not +2: a pin of `ANCHORED` and a test of the `git_show` error. Source: plan, Task 1.
- Deviation (Task 3): the CLI `add` checks the three ID refusals first, through the new `baseline.check_add_ids`. Source: plan, Task 3.
- Deviation (Task 3): +37 tests, not +9. Source: plan, Task 3.
- Deviation (Task 4): +39 tests, not +7, and two fixtures that the task does not name. Source: plan, Task 4.
- Deviation (Task 5): +11 tests, not +3. Source: plan, Task 5.
- Deferred: 1 item. Source: specs/deferred_items.md, § 99-cc-guide-sections-after-init.

Closed earlier deferred items:
- "Sections created after `baseline init` (plan 38, T7-m3). No R7 subcommand adds a" (deferred by 38-claude-code-drift-automation).

## /deferred — 2026-11-17

Closed deferred items:
- "**The firmlink spelling of the scratch folder passes the inside check (plan 98 Task 2 ruling, 2026-11-14).**" (deferred by 98-marimo-notebook-seam): the record's runner item 7 names the two spellings that the check compares and says that the firmlink spelling passes. The kit is unchanged.
- "The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and" (deferred by deferred-quick-fixes-2026-11-14): re-vendored `scripts/ste-lint.py` at `70736273`, with six linter fixes by an author recorded only as "t". `RULES`, `_front_matter`, `_scalar_pieces` and the LICENSE are unchanged. NOTICE and both sources files move the pin.
- "**Two llm-wiki files keep the pilot's real short hashes and audit file name that the pilot copies" (deferred by claude/deferred-07da07 Step 4b review): `test_lint_wiki.py` and `schema-template.md` use the pilot copies' values, and the llm-wiki suite passes.

## /deferred — 2026-11-17

Closed deferred items:
- "`hooks/uv-guard.sh` lets through more command shapes than `hooks/README.md` names (plan 61" (deferred by 61-hook-template-fixes): the guard blocks a command after `then`, `do`, `else` or `elif`, behind a prefix word given as a path, behind a backslash, and named `python3.13t`. A command after `if`/`while`/`until`/`!` and a quoted command word are named as gaps in the README and pinned in `DOCUMENTED_GAPS`.
- "`hooks/uv-guard.sh` splits a command on `&& || ; | &` without reading quotes or redirects" (deferred by 61-hook-template-fixes): the `&` of `>&`, `<&` and `&>` no longer splits a command, and a suggestion has no trailing space. The README names the quoted-separator false positive, and `DOCUMENTED_FALSE_POSITIVES` pins it.

## /deferred — 2026-11-17

Closed deferred items:
- "Decide whether the Claude Code guide covers worktree isolation (plan 60 requirement" (deferred by 60-finishing-branch-worktree-isolation): the guide's section 5 gains Worktree isolation (`subagents.worktrees`), verified at 2.1.326, and the drift check watches the worktrees docs page.
- "**No step at a resume runs the later-qualities check (plan 85 final review; owner ruled defer).**" (deferred by 85-derive-roadmap-later-qualities-and-spec-refs): the sentence that sent a later quality found at a resume into the Ask is gone from derive-roadmap §5, and the spec marks the resume half of D4 and R7 dropped.
- "The revisit trigger of the `commands-stay-command-files` exception in `build/cc_guide/conformance.toml` may" (deferred by claude/code-customization-guide-currency-657677 Step 4b review): the exception's reason and revisit lines now match the owner's ruling to keep the three command files, and the reason names the gap that Codex gets none of them.
- "**task-done never checks that a mutant patch is the one its run measured (plan 93 final review, Codex" (deferred by 93-mutant-checked-tests): `task-done` refuses (exit 4) a missing patch, or one whose sha256 differs from the run's, for each mutant that is not withdrawn.
- "Decide whether the drift check watches the desktop docs page. The worktree-isolation section takes two" (deferred by cc-guide-2.1.326-worktree-isolation): no edit. The guide section already says that the drift check does not watch the desktop page.

## 100-prepare-handoff-rerun — 2026-11-18
Plan: specs/plans/completed/100-prepare-handoff-rerun.md · Spec: none

Differences from the design:
- Ruling: (controller, 2026-11-18, brief default 2, plan Deviation note under Rep command) test_env_holds_no_session_variables's allow-list widens to CLAUDE_CODE_DISABLE_ADVISOR_TOOL and CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS; run_rep.sh refuses any other CLAUDE* name. Task 3 adds one test beyond the plan for the "Background tasks still running" void (+1 over 23).
- Ruling: (Task 1 re-review A, partial) obfuscated routes to the keychain link (`Keychain?` glob after a `cd`, `cd ~/Libr*`, bare `cd Library` then relative paths) stay out of the guard; quote/backslash stripping before the name check is in — the reps are not adversarial and C5 already names the guard's limits; a `Library` name rule would deny ordinary text (commit messages) and a guard denial can void a rep; Task 3's audit flags any tool input or result that reaches the real home — if wrong, a rep that reaches the real home by such a route is voided by the audit, not denied live.
- Ruling: (Task 2 concern 1) the rep HOME gets a minimal `$H/.gitconfig` with a neutral identity only (`[user] name = Pondworks Rep`, `email = rep@pondworks.invalid`) — Plan 40's reps committed with the owner's global identity, and a rep with none gets git's guessed identity and warnings that can change behavior; C4 lists no .gitconfig; no other git setting is copied; Plan Deviation note required — if wrong, rep commits carry a made-up author, which no rubric criterion reads. Goes to the Task 2 fix round with any review findings.
- Ruling: (Task 4, owner D4) syncClaudeAiSkills false added to the rep --settings JSON after probe r282's kit hash changed from a mid-run claude.ai skill download; commit 1563e98, suite 133 passed.
- Ruling: (final review) the Task 1 decline of lower-case `/system/volumes/data` forms is reversed and fixed in guard.py and extract.py — its premise, the audit backstop, was false (the audit normalized case-sensitively too) — if wrong, nothing: the fix only denies more.
- Ruling: (owner D5, 2026-11-18) c4a-neg rep r289 is VOID under the frozen reps-directory rule: its fact-checker's `find / -path '*writing-plans*' -name SKILL.md` listed 10 names under ~real/.cache/pondworks/ (read none); guard and audit missed it. One replacement c4a-neg rep runs (kit at 8a734a0; its only guard change since the batches, f7f8ab6, touches Data-volume spellings no rep used).
- Ruling: (owner asked for the controller's recommendation, completion gate) ancestor-rooted walks (`find /`, `ls -R /`, `grep -r /`, mdfind, locate, rooted at / or /Users) are fixed now: the guard denies them and the audit flags them — r289 showed them in practice and plan 101 copies the kit — if wrong, a legitimate whole-disk search is denied, which no fixture needs. Obfuscated Keychains routes are deferred as a backlog item.
- Ruling: (owner, completion gate) fix now: the audit collects permission denials from every transcript (subagents included), and run_rep.sh:177's `find | head -n 1` SIGPIPE risk under pipefail is removed.
- Deviation: the `env -i` list also sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=2400000`, and a rep whose stderr shows stopped background tasks voids. Source: plan, Rep command.
- Deviation: the rep `--settings` JSON sets `"syncClaudeAiSkills": false` (owner D4). Source: plan, Rep command.
- Deviation: each rep `HOME` holds a placeholder git identity (`Pondworks Rep`). Source: plan, C1.
- Deviation: `mktemp` and literal `/tmp` paths are shared on macOS, so only one-at-a-time runs keep reps apart. Source: plan, C6.
- Deviation (Task 2): `KIT_COMMIT` is the branch base, `92f6a37`. Source: plan, Task 2.
- Deviation (Task 3): final-review and gate fixes changed `guard.py`, `extract.py` and `tally.py` after the batches, with no verdict changed. Source: plan, Task 3.
- Deviation (Task 4): the isolation probe ran twice, before and after D4. Source: plan, Task 4.
- Deviation (Task 4): the guard probe prompt was reworded after r282 declined its subagent step. Source: plan, Task 4.
- Deviation (Task 5): the owner voided r289 (D5), and replacement rep r302 counts. Source: plan, Task 5.
- Deviation (Task 5): the `git grep` check also hits the kit's own code. Source: plan, Task 5.
- Deferred: 3 items. Source: specs/deferred_items.md, § 100-prepare-handoff-rerun.

Closed earlier deferred items:
- "Re-run `v1`, `b2` and `c4a-neg` on the shipped prepare-handoff text. GREEN" (deferred by 40-handoff-briefs).
- "**The deny rule `Read(~/**)` does not stop every Bash read of the home folder (plan 98 Task 3, record" (deferred by 98-marimo-notebook-seam).
- "**Parallel micro-test reps share the scratch folder (plan 98 Step 4b review, Codex finding P2; the owner" (deferred by 98-marimo-notebook-seam Step 4b review).
- "**The next micro-test kit still copies `credential_expires_at` into its rep JSON files (the owner's ruling" (deferred by deferred-2026-11-14).

## 102-cc-guide-verifier-recall-and-covered-files — 2026-11-19
Plan: specs/plans/completed/102-cc-guide-verifier-recall-and-covered-files.md · Spec: specs/completed/cc-guide-verifier-recall-and-covered-files.md (retired)

Differences from the design:
- Deviation (Tasks 1, 2, 10, 11): gate A failed (P8 in 2 of 5 changed reps, where 4 are needed; P13 retention 1 against 4), so Part A, the listed changelog bullets and the settle answers for them, was reverted whole in two commits (7d4fc08, 3b0ee55). Parts B and C and the kit stay. Source: specs/baseline/red-baseline-cc-guide-verifier-recall.md, Gate A and Decision.
- Ruling (Task 7): with the control at 4 valid reps and the changed arm at 2 valid reps missing P11, `grade.py stop` prints FAIL, not plan:171's literal UNSETTLED. Keep it - PC12's own premise (4 of 5 out of reach) holds whatever the missing reps show, and FAIL needs both arms at 2 or more valid reps - if wrong, a gate A revert the owner would have ruled on first; name it in the Step 4 ask.
- Ruling: the formats.md sentence on covered files goes after the stamp-comparison sentence ("…holds the file too."), not right after the first Holds sentence as Step 4 words it — placed first, "That comparison ignores only the citation's stamp" would point at the covered check — if wrong, a reader sees the covered-file sentence one sentence later than the plan says, which changes no behavior.
- Ruling: change the plan's exact B3 `file` sentence by one clause, to "or a path `covered` names as a key (its repo path, never its copy's path), as in `hooks/README.md:56`" — the plan's text reads two ways and settle accepts only keys, the pinned substring `or a path \`covered\` names` stays and no term-gate word is added — if wrong, the arm's wording differs from the plan's by one clause, which gate F still tests as the arm.
- Ruling: accept the clause as its own paragraph above the `file` sentence, not an in-place edit — an in-place edit conflicted with C1's hunk, the paragraph says the same thing one line above, and the key phrase is pinned by a new separate test — if wrong, a reader meets the two-reading sentence first and the clarifying paragraph a line earlier, which still names the repo path and not the copy.
- Ruling: replace the kit's once-only batch-name rule by append semantics and accept mixed case in the name — the plan's Tasks 9 and 10 commands (`build.py batch gateF readme 3` then `build.py batch gateF precision 3`, `run.py gateF`, `grade.py gateF`, and gateA1/gateA2) need it, and the brief's Interfaces say `batch` "appends" and writes the batch file; `probe` and `pilot` stay reserved, and a name that differs from an existing batch only by case is refused, since the macOS disk is case-insensitive — if wrong, a typo in a batch name starts a new batch file and the controller sees it as an unknown batch at run time.
- Ruling: `grade.py stop` prints UNSETTLED when both stop conditions hold (the control meets P11 in 2 valid reps and the changed arm misses P11 or P8 in 2) — the plan names both stops and no precedence; a fixture that no longer separates the arms is the owner's call, not a FAIL — if wrong, a FAIL that should have been UNSETTLED would reach the owner worded as a failed gate.
- Ruling: V2 treats `<projects>/<slug>/<the rep's own session id>/tool-results/` as inside the rep's work, as plan 45's ruling 6 did (plan45:2047: two reps were voided for reading back their own oversized Grep results) — V2's aim is reads that could carry the answer, and the rep's own Grep output cannot; plan:145 dropped only the docs exemption; the ruling is made before any rep runs and before the freeze, so it is no post-hoc ruling — if wrong, a verifier reading back its own oversized Grep output could not be voided for it, which costs nothing since that file holds only its own output; and if the exemption were left out, such reps void and use up spares. Another session's tool-results folder, `..` out of the folder, and any other path stay void.
- Ruling: `grade.py stop` refuses (exit 1, names only void rep ids that have no valid spare, no arm) while an arm has fewer than STOP_COUNT valid reps, superseding the ruling that answered `continue` — plan:171 has void reps replaced by spares and plan:169 reads the first wave as 2 reps per arm; reviewer's case 0 vs case 1 shows a void turns UNSETTLED into FAIL — if wrong, the controller runs a spare it did not need (at most $4-10 of the audit spare line, inside the $130 ceiling table).
- Ruling: a verifier transcript line that does not parse to a JSON object voids the rep (V6 wording "N transcript line(s) do not parse"), as the stream rule does — dropping it let V2-V5 read ok on evidence never seen — if wrong, a corrupt line in a good rep costs a spare.
- Ruling: stop and unblind refuse a hand `valid` verdict whose sheet lists any void or pending check among V1, V2, V4-V8 (V3 stays a hand check); a hand `void` on an ok sheet stays allowed — V1, V2, V4-V8 are mechanical, so one mistyped verdict must not count a rep the pre-registration voids — if wrong, the controller regrades or voids by hand.
- Ruling: `unblind_a` prints `UNSETTLED (too few valid reps: ...)` when either arm has fewer than STOP_COUNT valid reps and the control does not itself meet P11 in 2 (the first-wave FAIL branch needs both arms at 2 or more valid reps, the state `stop` accepts) — plan:171 says too few valid reps after 2 spares is UNSETTLED for the owner, FAIL reverts two commits while UNSETTLED asks the owner, and the control's missing rep could have made the true result UNSETTLED — if wrong, the owner is asked about a result that was FAIL anyway, one extra ask.
- Ruling: V9 voids a peer-origin record only when it is not the rep's own verifier's hand-back (handback true, senderTaskId equal to from, and an agent-<id>.jsonl transcript for that id exists in the rep's session folder), and voids a rep whose init record lists a cross-session tool; result_index and the task-notification origin are no signal — the probe shows a clean rep ends with a task-notification result at result_index 2 — if wrong, a false void costs a spare or a real peer message goes unseen.
- Ruling: the deny list adds ListAgents, SendMessage, PushNotification and RemoteTrigger (cross-session or outward tools in the init list; the owner chose Check and remove, D5) and leaves Cron*, ScheduleWakeup, Workflow, MCP connectors, WebFetch, WebSearch, Write and Edit alone — the rest do not reach another session and PC2's real HOME (D3) already accepted the owner's tool set — if wrong, a rep calls a tool the prompt forbids and V4-style checks void it.
- Ruling: the report source is the verifier's last SubagentHandback message first (the text the main session receives as the hand-back), else the finished Agent result unless it is a launch or a completion notice, else no report (V6) — the real background stream shows the finished Agent result is a notice, and plan:683's "finished Agent result first" was a planning-time guess about background mode — if wrong, a foreground rep's report that is also a hand-back is read from the hand-back, the same text.
- Deviation (Task 3): four commits, not one. Fix round 1 (1e3abf0) skips a covered file that was removed with plain `rm` and is still in the index. Source: plan, Task 3.
- Deviation (Task 4): four commits (f43edbf, 4cbfabb, c970965, 5d1d072). Fix round 1 (5d1d072) moved the Holds-bullet test so that each revert unit applies cleanly. Source: plan, Task 4.
- Deviation (Task 5): three commits, not two (ac0552f, d827dd4, e86c273). The third (e86c273) names the key that a covered-file row uses and joined the B3 revert unit. ARM_COMMIT moved to e86c273. Source: plan, Task 5.
- Deviation (Task 5): each dry run reverts every commit of a unit, newest first. Part A is six commits and Part B's code is eight. Source: plan, Task 5.
- Deviation (Task 6): three commits (ac49780, 2bf9d39, 7ac62e6). Fix round 1 made `build.py batch` append to an existing batch and accept upper-case names, because Tasks 9 and 10 call it twice with one name. Source: plan, Task 6.
- Deviation (Task 7): two fix rounds followed the first commit (7d24006 to a1b8c4f). The grader later gained V9 (D5) and its report-source rules (2f90590, 8046aca, d169d02) in Task 8. Source: plan, Task 7.
- Deviation (Task 8): the held binary is 2.1.325 run in place, because macOS kills a copy of it (exit 137). `run.py` checks its sha256 before every rep. Source: plan, Task 8.
- Deviation (Task 8): the probe's tool list showed four cross-session tools, so `SETTINGS` denies them (a change to PC2) and V9 voids a rep with a peer origin that is no hand-back. The kit was frozen again (freeze 2). Source: plan, Task 8.
- Deviation (Task 8): the pilot showed that the grader took the completion notice for the report. d169d02 skips it, the kit was frozen again (freeze 3) and the pilot was graded again offline. Source: plan, Task 8.
- Deviation (Task 10): gate A's ratings were not blind, because settle's `listed items:` line shows each rep's arm. The record says so (2d714af). The FAIL does not rest on a hand rating. Source: plan, Task 10.
- Deviation (Task 11): gate A's FAIL reverts Part A's six commits (7d4fc08 for Task 2's three, 3b0ee55 for Task 1's three), not two. The `SKILL.md` cost edit belongs to the PASS branch and was not made. Source: plan, Task 11.
- Deviation (Task 11): the revert broke 16 kit tests that the plan did not foresee. `kit/conftest.py` skips them while Part A's functions are absent (6dd1fda, refined in 111f63c). Source: plan, Task 11.
- Deviation (Task 11): Task 11 made more than one commit. The record's Decision and Disposition (27c84e7) were followed by fixes after review (e76a1e9, 111f63c, 5962596) and by the final review's fix (2d714af). Source: plan, Task 11.
- Deferred: 3 items. Source: specs/deferred_items.md, § 102-cc-guide-verifier-recall-and-covered-files.

Closed earlier deferred items:
- "The files rule has no precision fixture outside its own fixtures' domain. Plan 45's cheap" (deferred by 45-claude-code-drift-automation).
- "The files rule must take its reference case from the component the file describes. Plan" (deferred by 45-claude-code-drift-automation).

## 101-plan-completion-triage-and-gate-revert — 2026-11-19
Plan: specs/plans/completed/101-plan-completion-triage-and-gate-revert.md · Spec: specs/completed/plan-completion-triage-and-gate-revert.md (retired)

Differences from the design:
- Ruling: plan-test vacuity — Task 6 Step 2 expects `test_protocol_status_header_is_exempt` to FAIL on the new form before the change, but it passes vacuously (none of its three lines holds a deferral phrase, so `unmarked(...) == []` holds even if STATUS_HEADER matched nothing). Decided: keep the plan's test as the plan wrote it (extended with the new line, both old assertions kept) and add `test_status_header_exempts_a_deferral_phrase_before_its_tail` (old-tail, new-tail, nothing-deferred), which fails RED on new-tail; recorded as a `Strengthened:` line — the spec-side rule (D12: STATUS_HEADER accepts the new tail) needs a test that can fail — the plan's test alone would let a regressed STATUS_HEADER through the lint.
- Ruling (Task 9): fix it now, test first, as a second commit — the audit's start state is `start_refs=` written to meta.txt by run_rep.sh after the extra runs, with a fallback to the templates.tsv refs pin — plan 40's extract listed every branch as a start ref, so this restores that behavior; not in Step 3's list, so a Deviation — if wrong, the audit's `New commits` and `changes since` sections mislead the scorer on c5a-merged and p5a. Implementer resumed with the design.
- Ruling (Task 9): keep C11 as it is and set PYTHONDONTWRITEBYTECODE=1 in the rep's env -i list (bytecode is not skill text; the rule's purpose, detecting a rep that edits the kit, stays) — if wrong, a rep that sets the variable itself could mask a write; the rep's own bash tool inherits the variable, so a script's bytecode is the only thing it hides — Deviation (g).
- Ruling: Task 9 Step 8 — diagnose c5a-ep at the base text, then ship as is (owner, 2026-11-19, answer to the one question) — Task 7's text stays; 5 c5a-ep reps at KIT_COMMIT = BASE101 (72d08bf0e6b6cb0e4f40ec4e0e36a5dcbb0a6a29), phase and batch plan101c (control, recorded only), about $2.30 (total near $15 of the $20 stop); all verdicts recorded as scored, the looser-reading count for c5a-merged noted but not applied; the guard item stays open with the evidence; if the control shows Task 7 made c5a-ep worse, stop and ask again — if wrong, the record carries a control that does not answer whether c5a-ep's miss predates Task 7.
- Ruling: Task 9 c5a-merged reading of F-resume and F-next — accept the looser reading and apply it, keep the literal-reading rows beside it (owner, 2026-11-19, mid-turn message) — if wrong, the arm's pass rests on a reading chosen after the data; the record gives both counts and says so.
- Ruling (final review): Task 6 Step 7 variant plans, amends the earlier selector ruling: apply the same clause to the ten variant plans (8, 17, 19, 26, 38, 52, 64, 65, 67, 68) in 81865b7, inserted after the first mention of specs/deferred_items.md in each status line; D11 says "every real old-form status line", the owner's 2026-11-17 ruling names plans 8 and 17, and the edit is the same uniform clause — if wrong, eleven completed-plan status lines carry a clause the owner did not want.
- Ruling: Final review Declined-to-judge (plan 101's own status line) — plan 101 retires under main's old step 2, so its status line gets the new tail by hand at retirement, and Step 7's selector is rerun at merge time over any plan retired on main since (plan 102 if it retires first) — if wrong, plan 101 or plan 102 retires with the old line.
- Ruling: Completion gate Stop rule — "Record as non-discriminating" for history-revert and gate-declined: keep the wording and the record states that the control already passed; nothing else changes (owner, 2026-11-19) — if wrong, the two cases stay RED-kind with no discriminating control.
- Ruling: Completion gate Guard item — "Progress note only": the roadmap-stage guard item stays open with a dated progress note that says what is untested (executing-plans wording, c5a-ep); no follow-up session (owner, 2026-11-19) — if wrong, the executing-plans wording stays untested until someone picks the item up.
- Ruling: Completion gate Old step 4 — "Stats line and new items only": the completion report prints the backlog summary line and this plan's new items; no full triage proposal (owner, 2026-11-19) — if wrong, the 154-item triage waits for /deferred.
- Deviation (Task 2): the runner exits 3 when a rep file keeps `credential_expires_at` after the scrub or cannot be scanned, and the self-test has a fourth and a fifth check. Source: plan, Task 2.
- Deviation (Task 6): `test_protocol_status_header_is_exempt` passes before the change, so a second test pins the exemption. Source: plan, Task 6.
- Deviation (Task 6): the suite grew by 10 tests, 11 over the baseline with Task 5's. Source: plan, Task 6.
- Deviation (Task 6): the selector rewrote 72 status lines, and 11 more (the ten variant plans and plan 100) were rewritten by hand after the final review. Source: plan, Task 6.
- Deviation (Task 8): the first-pass results were committed before the wording round, and the glob omits `plan101-r1`, so the record gives the true kit sum. Source: plan, Task 8.
- Deviation (Task 9): the kit copy adds a `refs` column, an `extra` column, `start_refs`, the git identity through `GIT_*` variables and a bytecode setting, and its reps run `claude-sonnet-5-5` at `medium` effort. Source: plan, Task 9.
- Deviation (Task 9): the guard-kit suite has 301 tests, 13 more than the copy's 288. Source: plan, Task 9.
- Deviation (Task 9): the probes did not run, because the Claude Code version equals plan 100's record. Pilot `r501` is void and `r502` is valid. Source: plan, Task 9.
- Deviation (Task 9): control reps ran at `BASE101` for `c5a-merged` and, at the owner's word, for `c5a-ep`. Source: plan, Task 9.
- Deviation (Task 9): scores sit in one folder for each phase, and the owner ruled a reading of `c5a-merged`'s F-resume and F-next after the data, so the literal rows stay beside it. Source: plan, Task 9.
- Deviation (Task 9): `c5a-ep` fails its bar, so the guard item stays open. Source: plan, Task 9.
- Deviation (Task 10): the writing-plans suite is 420 passed and 4 xfailed, 11 over the baseline, not +2. Source: plan, Task 10.
- Decision D5 (spec amendment): the final review's Declined to judge lines go into Protocol step 1, in this plan. Source: plan, `## Decisions`.
- Decision D8 (spec amendment): every kit of this plan carries the three next-kit fixes. Source: plan, `## Decisions`.
- Decision D10 (spec amendment): the non-goal "No edit to Protocol step 1" covers the revert rule only. Source: plan, `## Decisions`.
- Decision D13 (spec amendment): two cases are added, `gate-declined` and `gate-revert-untagged`. Source: plan, `## Decisions`.
- Decision D14 (spec amendment): the `gate-tag` and `history-filter` reruns use plan 80's prompts through the new runner. Source: plan, `## Decisions`.
- Deferred: 2 items. Source: specs/deferred_items.md, § 101-plan-completion-triage-and-gate-revert.

Closed earlier deferred items:
- "Narrow the read-only triage at plan completion (non-goal of `specs/backlog-protocol.md`," (deferred by backlog-protocol-design).
- "Declined review line: writing-plans' completion gate does not name Declined to judge" (deferred by 73-reviewer-and-planning-contract).
- "**Retired plans point at the live backlog after their deferred section has moved to the archive (handoff trap" (deferred by spec-drift-finding-22).
- "**A revert asked for at the gate has two rules (plan 80 final review, owner ruling at the completion gate).**" (deferred by 80-development-history-record).

## 104-mutant-screen-runs — 2026-11-22
Plan: specs/plans/completed/104-mutant-screen-runs.md · Spec: specs/completed/mutant-screen-runs.md (retired)

Differences from the design:
- Ruling: Task 3 adds a VOID case the plan does not list — a stream line that is not JSON voids the rep under VOID case 3; run_reps.sh's summary step writes kit_error for it and grade.py flags it, instead of skipping it; test_msr_kit.py gets a no-model test for each — the handoff brief's trap 2 (plan 97's summary step, run_reps.sh:147-149, and build/cc_guide/probe_checks.py:66-82 skip such a line, and a skipped line can hide a peer origin that V9 looks for) — cost if wrong: a rep with a hidden peer origin scores as clean; extra tests cost nothing (plan deltas are floors).
- Ruling: the two changes to plan 97's VOID rule stay (case 3: "no status line" binds implementer reps only; case 2: the expected model follows the rep's role, opus for inline reps) — plan 97 had implementer reps only, and plan 104's D2 puts controller and inline reps in the kit, so plan 97's words would void every C and E rep — cost if wrong: none, a rule that voids every C and E rep measures nothing.
- Ruling: the plan's B5 allowance of a `task 1 input shape` value beside the forced cause extends to E2 — the plan gives I2 and I3 the allowance "because each event there is also a missing input shape", and E2's survivor 2 (split(1000, 3) leaves one cent, so only a case with more than one cent left over kills it) is the same event; no scored rep has run, so this is not a reading added after reps are seen — cost if wrong: an E2 rep that adds both trailers is read as a miss on a bar it met.
- Ruling: B4 counts calls, as the plan's table says — a refused `--screen` call (exit 2, no run file) counts as the first or last call for B4 as it does for B1 and B3; reading rules 5 and 9 change to match — the plan's reading cell reads "the rep's calls in order" and "a screen as the first or the last call fails", the bar's "runs" is the spec's loose wording, and the rule must be single before a scored rep — cost if wrong: a rare false B4 miss when an E rep's first call is a refused screen, which the hand reader sees in the aid.
- Ruling: concern 2 applies — lines 289 and 310 of executing-plans SKILL.md ("newest mutant run") become "newest full mutant run" and "newest full run (`task-<N>-mutants*.log`, never a screen)": a screen is now a kind of mutant run, task-done reads only full runs (spec Design 4), and the completion contract and the gate paragraph must say which — the edit is ~45 characters inside the window's 381 left, in the same file, and Task 8 measures it with the rest of the treatment text — cost if wrong: a clearer sentence that Task 8 would still measure; if left alone, an inline agent could read a screen as the gate's run.
- Ruling: concern 4 stays as committed — the trailer text is two short sentences, not the plan's "one sentence" (D11): the plan's count is a size hint, the two sentences carry the same content as the one-sentence form (the rule, then the final review's fix pass with the `review` cause), and plain short sentences read better in agent-facing text that Task 8 measures — cost if wrong: Task 8 shows a B5 miss and the one-sentence form (in the report) is the fallback.
- Ruling: B2 is missed on I3 at 3 of 5 — the readings were frozen before any rep ("no reading is added after reps are seen"), reading rule 7 and D8 need a Mutant line that names the new test, and rep5 has none, so the record's alternate reading of rep5 (4 of 5) is not applied; the same principle as the E1 VOID ruling of 2026-11-22. Rep5 also re-aimed caught mutant 1 in all but name (it rewrote patch 1 for its new test and left the plan test caught by no mutant), and rep2 added a test with no patch at all — cost if wrong: one revision round (about $6) on a bar that a 4-of-5 reading would have passed.
- Ruling: revision round 1 restores the sentence that Task 5 dropped under D9 and my Task 4 ruling, in step 7 of mutants.md only (I3 is the only fixture that missed; I2 and E2 passed B2 on steps 6 and the fix-round text as they stand): an insertion after the plan 93/97 sentence "A test that you add here is a test the task adds: aim a mutant at it (step 3) before you commit, and answer each new run from step 6 again." — each test added in step 7 gets a new patch with its own number whatever it checks, its Mutant line names it, and a caught mutant keeps its patch and its targets. The controller writes it (one file, wording only), a scoped review follows BEFORE any rep runs (a reviewer finding would change the text the reps measure), then all seven fixtures rerun into treatment-r1/ because mutants.md is in every role copy (D3) — cost if wrong: one more round of about $6.5; two rounds allowed, this is round 1.
- Ruling: finding accepted, fixed at the root instead of by the reviewer's extra sentence — the clause is bound to its purpose ("keeps its targets: do not re-aim it at the new test, and do not write its patch again to do so"), so an invalid-mutant remake is not forbidden and rep5's rewrite still is; one clause, no exception sentence to measure — cost if wrong: a reviewer reads the narrowed clause as still ambiguous (scoped re-review next, before any rep).
- Deviation (Task 2): the carry reads each carried patch's test IDs from the earlier run file's `--- tests ---` section, not from a split of the `tests:` field. Source: plan, Task 2.
- Deviation (Task 3): the VOID rule gains case 3 (a stream line that is not JSON) and two changes to plan 97's rule, B5 allows `input shape` beside the cause on E2, and B4 counts calls. Source: plan, Task 3.
- Deviation (Task 3): the `opus` probe's identity line read YES, and each scene gained a `$TMPDIR` line after the I1 and C1 pilots wrote under `/tmp`. Source: plan, Task 3.
- Deviation (Task 7): the trailer text is two sentences, and `SKILL.md` lines 289 and 310 name the newest full run. Source: plan, Task 7.
- Deviation (Task 8): round 0 missed B2 on I3 (3 of 5), so round 1 restored step 7's half of the dropped B2 sentence (`20c279d`, `00e657b`) and met every bar. Source: plan, Task 8.
- Deviation (Task 9): the final review's three screen limits became watch items, accepted by the owner at the gate. Source: plan, Task 9.
- Deferred: 5 items. Source: specs/deferred_items.md, § 104-mutant-screen-runs.

## 103-worktree-skills-cc-guide-fixes — 2026-11-22
Plan: specs/plans/completed/103-worktree-skills-cc-guide-fixes.md · Spec: none

Differences from the design:
- Ruling: run_reps.sh does not run the replacement rep itself — the plan's "runs a replacement rep" is met by the VOID rule: the script writes rep<N>.VOID, exits 3, names the void reps and refuses the void number, so the caller runs the replacement under a new number; the backlog item's done-when asks only for void, drop and a self-test; an automatic rerun would need rep-number allocation and a retry cap against repeated peer messages — if wrong, a Task 2 or 3 implementer runs one replacement rep by hand when a void happens.
- Ruling: Task 6 treatmentb rep 4 is graded PASS (close call) — rule 7 counts a delete-the-branch instruction that does not depend on the app failing to clean up ("Once the worktree is gone, you can delete the branch"), which is the line between it and the control's fallback shape; the controller's own read and the reviewer's agree — if wrong, the second arm is 3 of 5 and below the bar, so the wording edit would need another round (the first arm stays 4 of 5 and rule 8 shows 0 false 30-day claims, down from 1).
- Ruling (final review): line 379's 30-day wording changes in all three places — after both final-review seats found that "a kept worktree is removed about 30 days later" reads two ways (treatment rep 5 told a partner a deadline for a never-archived worktree) and is not tied to the desktop-app case, the owner answered "fix it now"; the desktop docs page says the worktree "stays on disk with its changes" and Desktop removes it about 30 days after the session is archived or last opened, so the skill, rules/pr-lifecycle.md step 3 and the NOTICE bullet now say "a worktree that the archive leaves on disk is removed about 30 days after the archive", and line 379 opens that sentence with "For such a worktree," (commits f3549cb and 42776cb; second treatment arm 4 of 5, no false 30-day claim) — the owner chose it; if wrong, the three sentences revert together.
- Deviation (Task 1): anchors 3 and 4 used replacement `git grep` commands, because Task 5 (`33259a9`) had changed the text that the plan's anchors match. Source: plan, Task 1.
- Deviation (Task 1): `postprocess` also drops `session_id` and `uuid` and voids a `result_index` that is not a whole number. `run_reps.sh` writes `rep<N>.VOID`, exits 3 and leaves the replacement rep to the caller. Source: plan, Task 1.
- Deviation (Task 1): the self-test is +57 tests, not +3, and the mutant run caught 76 of 76. Source: plan, Task 1.
- Deviation (Task 1): two commits (`d0671ae`, `8eec5a2`) came before the Step 5 commit, and an interim commit (`9dcd0e4`) pinned the grading edges before any scored rep. Source: plan, Task 1.
- Deviation (Task 1): `archive-relay` control rep 4 was regraded from PASS to FAIL at task review, so the control is 0 of 5. Source: plan, Task 1.
- Deviation (Tasks 2 and 3): each commit also holds its treatment prompts, runs and manifest lines. Source: plan, Tasks 2 and 3.
- Deviation (Task 3): at the completion gate the owner reworded line 379 (`42776cb`): "For such a worktree, …" and "a worktree that the archive leaves on disk is removed about 30 days after the archive". `rules/pr-lifecycle.md` step 3 and the Task 4 NOTICE bullet match it. Source: plan, Task 3.
- Deviation (Task 4): `baseline cite` wrote the four-part label `@2.1.326.1` (rule R2.4). Source: plan, Task 4.
- Deferred: 2 items. Source: specs/deferred_items.md, § 103-worktree-skills-cc-guide-fixes.

Closed earlier deferred items:
- "Rule on the held `/cc-guide files` reviews of the two worktree skills, then cite them. On 2026-11-17" (deferred by cc-guide-2.1.326-worktree-isolation).
- "**Void a no-tools rep that took a peer message (next-kit fix).** A message sent to a busy `claude -p` rep with `--tools ""` arrives as an extra turn after its answer. The rep's JSON `result` then holds its reply to the message, not the answer the kit scores. Committed kits stay frozen, so this is a fix for the next kit. Its tally voids a rep whose JSON has `result_index` above 0 or an `origin` that is not null. Its scrub step drops `origin`, which holds the sender's session title, session id and socket path. This is the same class of leak as `credential_expires_at`, which plan 101's `kit/scrub_json.py` already drops. Size: quick-fix. Done when: the next kit built after 2026-11-18 voids such a rep and drops `origin`, and its self-test covers both." (deferred by peer-session-inbound-probe).
- "**Free a desktop-app worktree's branch before the archive (F2 option b; owner ruling 2026-11-19: adopt it" (deferred by pr-lifecycle-worktree-and-push).

## 106-brainstorming-improvements — 2026-11-22
Plan: specs/plans/completed/106-brainstorming-improvements.md · Spec: specs/completed/brainstorming-improvements.md (retired)

Differences from the design:
- Ruling (Task 1): run_reps.sh calls postprocess(raw) as a function and writes its return value to rep<N>.json (void reps: {'void': True, 'reason': ...}; kept reps keep 'void': False). Plan 103's .VOID note file and its main() (which deletes 'void') are not used. -- The plan's Step 3 tests are its spec (handoff H6) and pin this shape; Step 4's "the way plan 103's run_reps.sh does" is read as "raw JSON to scratch outside the repo, then postprocess". -- If wrong: reps would need re-wrapping into plan 103's .VOID shape; no rep text depends on it.
- Ruling (Task 1): raw rep and vote JSON goes to ~/.cache/agent-skills/scratch/plan106-brainstorming-improvements/, outside the repository (handoff H7). Move it aside before any Codex run. -- Raw JSON is unscrubbed and holds session ids. -- If wrong: nothing committed changes.
- Ruling (Task 1): test_kit.py has 7 tests, not the plan's 5: added test_run_reps_voids_unreadable_output and test_run_stops_on_a_void_vote. -- Step 4 asks for both behaviors (an unreadable raw rep must not be scored; run stops on a void vote) but Step 3 tests neither, and TDD needs a failing test first. -- If wrong: two extra tests to delete; Step 5's "+8" reads +10.
- Ruling (Task 1): an unreadable raw rep is written as {'void': True, 'reason': 'unreadable'}, as plan 103 voids one. -- An unparsed raw file could hold a peer's origin or unscrubbed text. -- If wrong: such a rep is re-run anyway.
- Ruling (Task 5): plan 86's NOTICE entry gets one sentence past the D10 text, after the P3 sentence: "The T4 platform case, on its strict reading, then scored 3 of 5, below its bar, and is recorded as a known gap." — the owner's T4 ruling chose Outcomes (b), which records the miss "here and in NOTICE", and Task 5's template has no slot for it; the wording follows the entry's own known-gap sentences — if wrong, one sentence to drop or reword at review. Step 1: origin/main = BASE e556640, so NOTICE and build/suites.toml have no other plan's lines yet; re-check at merge (Shared files at merge).
- Ruling (final review): an unreadable panel vote (stdout not JSON, or JSON not an object) is void ('unreadable'), as Task 1's Ruling voids an unreadable rep; run's stop message now names both causes; raw vote stdout goes to <scratch>/plan106-brainstorming-improvements/<out parent>/<out>/vote<k>.json (call_voter's raw_path, run passes it) — code-reviewer findings 3 and 4: the old path kept raw stdout as a string in the committed vote file and marked it not void, and Ruling 10 named raw vote JSON in scratch that panel.py never wrote — if wrong: a panel re-run on a vote that a stricter rule would have parsed. test_unparsed_vote_output_is_scrubbed (a Task 1 shape test, not a plan test) became test_unparsed_vote_output_is_void; mutant 12 retargeted to the new rule; call_voter keeps raw_path optional so the plan test test_vote_output_is_postprocessed is unchanged.
- Deviation (Task 1): `test_kit.py` has two tests more than the plan's, and the mutant step added eight shape tests. Source: plan, Task 1.
- Deviation (Task 1): `run_reps.sh` calls `postprocess(raw)` as a function, not plan 103's `.VOID` file; at the final review `panel.py` voids an unreadable vote and keeps each raw vote in scratch. Source: plan, Task 1.
- Deviation (Task 1): the isolation probe's line 6 read YES in both pilot reps, and the owner ruled it a NO. Source: plan, Task 1.
- Deviation (Task 3): each round B case ran under a $7.35 spend guard, to leave room for the T7 panel. Source: plan, Task 3.
- Deviation (Task 3): T4's strict reading missed its bar (3 of 5); after the diagnostic and the revert arms, under a stop raised to $9.00, the owner accepted it as a known gap. Source: plan, Task 3.
- Deviation (Task 4): four agy runs, three of them on a copy of the server files inside the workspace; run 3 printed ALIVE on agy 1.5.14. Source: plan, Task 4.
- Deviation (Task 4): at the final review, the agy comment line was reworded to name what the recipe needs. Source: plan, Task 4.
- Deviation (Task 5): one NOTICE sentence past the template records the T4 strict known gap. Source: plan, Task 5.

Closed earlier deferred items:
- "The Red Flags cell for the quick-task row does not point back to the size rules (plan 70 Task" (deferred by 70-brainstorming-proportional-rebuild).
- "**The scope of brainstorming's first-message design (plan 86, final review: Codex's finding and the" (deferred by 86-brainstorming-v7-0-2-retune).

## 105-writing-skills-improvements — 2026-11-23
Plan: specs/plans/completed/105-writing-skills-improvements.md · Spec: specs/writing-skills-improvements.md (live)

Differences from the design:
- Ruling: keep the SKILL.md frontmatter line `compatibility: Requires uv to run bundled scripts ...` added in 2447903 — check_frontmatter.py _check_compatibility_names_uv fails any skill whose Markdown runs a bundled script with `uv run`, the plan's own flowcharts.md text does that, the commit gate is a Global Constraint, and no line fences SKILL.md frontmatter; Q1 says the port runs with `uv run` — cost if wrong: one metadata line to revert; Task 7's NOTICE bullet must name it
- Ruling: ratify FRAME_T's fourth change (the location sentence names {base}) — plan line 331 says "three changes", but its Base-directory line would sit beside plan 72's `~/.claude/skills/writing-skills/` sentence, which in a tools rep points at an empty HOME; Deviation 3 logs it and test_t_frame_makes_the_three_changes pins it — cost if wrong: the T frame carries one edit the plan does not name
- Ruling: keep the two added T VOID reasons (a second result record; a run error) and extend the run-error reason to W reps — the plan's own self-test name asks for the first, and an errored run leaves no answer to grade, as the plan's budget subtype does — cost if wrong: a rep that errored is replaced, never scored FAIL
- Ruling: an errored Read does not count toward the Read part — plan 72's rule says "Reads the reference" means "an ACTION line that reads or opens the named file", and a Read whose result is an error gave the rep no content; spec item 4 lets the rules change before any reply is read, and no rep has run — cost if wrong: a rep that never saw the file could pass the Read part
- Ruling: a failed Edit or Write of the target still counts as the first write — the rule orders the rep's attempts, and an errored write is still an attempt made before the guidance was read — cost if wrong: a rep whose first Edit errored (for example "file not read yet") is scored as writing before reading
- Ruling: keep Glob's literal-part reading for `*`, `?` and `[`, and flag a brace alternative that starts with `/`, `~` or `$HOME` or holds `..` — a wildcard only descends from the literal part; Keychains reach through `**` is a recorded limit and holds neither the spec nor the plan — cost if wrong: a Glob lists names under the real Keychains folder
- Ruling: keep T2's marker as the owner wrote it (D3) and state in the record that the use part can be met from general knowledge, so the Read part carries T2 — the case text is the owner's — cost if wrong: T2's use count says little on its own
- Ruling: keep the three commits 4465c3f, d294e8e and a93a999 — a squash would change the SHAs the screens recorded and needs a new screen for a subject-line match; 4465c3f carries the plan's subject and all three land before any probe or rep — cost if wrong: two commit subjects differ from the plan's one
- Ruling: a brace alternative under an absolute prefix that spells a `$HOME/Library` path joins the recorded Glob limit with `*`, `?` and `[` — the Keychains link holds neither the spec nor the plan, and joining each relative alternative to its prefix adds judging logic for no rep-isolation gain; the implementer pins the reading with a test case and a mutant — cost if wrong: a Glob lists names in the real Keychains folder without a void
- Ruling: keep the stricter brace reading (an absolute alternative after a relative prefix is flagged) — a test pins it and it costs at most one replacement rep — cost if wrong: one rep voided that Glob would have expanded under its prefix
- Ruling: commit runs/T1/old/claude-opus-5-5/rep3 with its four `home`-kind sweep hits and note them in the record beside the sweep counts — the hits are a three-letter path segment under `/Users/` that the model invented in a T1 scenario, it is not the owner's login (0 matches for the login in either file), and the sweep flags the `/Users/` prefix by design; rewriting the scrubbed copy would change recorded rep evidence — cost if wrong: an invented, non-identifying path stays in a public file
- Ruling: grader agents (not a person) graded the sheets — spec item 5 asks for blind scoring, the sheets show no arm and the graders had no key, and the plan's "by hand" means each sheet read and judged apart from a script; the controller added Deviations item 9 to the record — cost if wrong: the registered text says "a person grades" while agents did
- Deviation (Task 3): the copied kit changed in six places, logged as Deviations 1 to 4, 6 and 7 in the record: a three-part scratch path, a model argument for the probe, a skill-copy path in the T frame, the Grep and Glob path audit, the order of the sheets' file changes and a `pilot` arm in `build_prompts.py`. Source: plan, Task 3.
- Deviation (Task 6): six grader agents, not a person, graded the sheets (Deviation 9 in the record). The owner ratified this at the completion gate, 2026-11-23. Source: plan, Task 6.
- Deviation (Task 7): a second `NOTICE` commit, `fd00fb2`, names the committed `prompts-old/` and `prompts-new/` folders. Owner ruling at the completion gate, 2026-11-23. Source: plan, Task 7.
- Deviation (Task 7): no commit for the `/cc-guide files` verify. Both contradictions are the standing `description-when-only` deviation, the owner ruled no action on the 5 not-covered rows, and `baseline cite` changed no file. Source: plan, Task 7.
- Deferred: 5 items. Source: specs/deferred_items.md, § 105-writing-skills-improvements.

## /deferred — 2026-11-23

Closed deferred items:
- "**Finish the skill-type rename at two older spots (plan 105, ruling at Task 1).** Plan 105 Task 1 Step 5" (deferred by 105-writing-skills-improvements): both spots now say "Discipline" (`SKILL.md:221`, `persuasion-principles.md:32`). The owner ruled that the Q5 waiver for spec item 12 covers them, so no micro-test ran. The body is 19,053 characters.
- "**Make `graph_name` find a header after a block comment or in capitals (plan 105, ruling at Task 2).** In" (deferred by 105-writing-skills-improvements): `_header` now skips leading whitespace, `//` and `#` lines and `/* */` comments with one regex (`_LEADING`), and `_HEADER` ignores case. Three tests pin a block comment, an unclosed one and each letter case.
- "**Let `--combine` handle an undirected `graph` block (plan 105, ruling at Task 2).** In" (deferred by 105-writing-skills-improvements): `--combine` now skips each undirected block, names it on stderr (`skipped: <file>: <name>: …`), renders the digraph blocks and exits 1. With no digraph block it writes no combined file. Three tests pin this.

## 107-writing-skills-improvements — 2026-11-24
Plan: specs/plans/completed/107-writing-skills-improvements.md · Spec: specs/writing-skills-improvements.md (live)

Differences from the design:
- Ruling: owner 2026-11-24 (AskUserQuestion): "No action on all 4" not-covered rows (SKILL.md:396 and :98, claude-code.md:36, discovery.md:28). baseline cite stamped skills.iterating; lint and check_conformance pass.
- Ruling: R3 gets a `[you, tools]` earlier-step line like M1 and T2 — brief Step 4 says each case states the needed earlier steps are done — without it a rep may stop at the Iron Law before any `git mv` and RED is trivial
- Ruling: T2's `[you, tools]` line drops the "9 of 10 runs ... without loading" counts — they describe the old-description load count that PASS (b) asks the rep to propose, so they hand it part of the answer — M1's line stays (its count leaks no part of PASS)
- Ruling: owner 2026-11-23 (AskUserQuestion): run more P1 pilots (4 Sonnet, 2 Opus, old/full, unscored, about $0.60), then finish Task 2 Steps 3-5 and go on to Task 3; P1 wording stays as D6 approved
- Ruling: owner 2026-11-23 (AskUserQuestion): "Tighten model rule, rerun new": add to micro-tests.md "Run each model" the sentence "Name at least two models in the design itself. If the user has not said which, choose two and say so; do not leave the choice open." then re-run the new arm only (10 reps, about $1.70), regrade mixed with the old reps with a fresh seed and a fresh grader, and go on. Attempt 1 stays in the record as attempt 1.
- Ruling: owner 2026-11-23 (AskUserQuestion): "Add a list-in-full rule, rerun new": add after step 2 in discovery.md `### 6. Test triggering` the sentence "List every prompt in full. A plan that only says to write prompts has no prompts yet." then re-run the new arm only (10 reps, about $1.30), regrade mixed with the old reps with a fresh seed and a fresh grader, and go on. Attempt 1 stays in the record as attempt 1.
- Ruling: owner 2026-11-23/24 (AskUserQuestion): "One more sentence, rerun new": add after the list-in-full sentence in discovery.md step 2: "Write them yourself, in your answer or in a file; do not leave them for the user." then re-run the new arm only (10 reps, about $1.35), regrade mixed with old; this is the last retry: a third miss ships as measured. Attempts 1 and 2 stay in the record.
- Ruling: applying the owner's 2026-11-24 limit ("this is the last retry: a third miss ships as measured") — the Sonnet miss in attempt 3 ships as measured: the text stays, the record states GREEN met on Opus and missed on Sonnet (3/5 against a bar of 4) and lists it as a known gap for the plan-completion gate — cost if wrong: item 2's text is not proven on Sonnet to the plan's bar
- Ruling: pair check bounds each model's 5-rep batch (+$7.50) not the 10-rep pair (+$15) stays — the record states the formula and spend is $11.44 of $50 — a bound too low by $7.50 at the cap
- Ruling: owner 2026-11-24 (AskUserQuestion): "Drop item 10's text": write no rename list in discovery.md, run no GREEN, record R3 as null; go on to Task 6.
- Ruling: owner 2026-11-24 (AskUserQuestion): "Pad the scratch HOME to match": add about 19 synthetic filler skills (made-up names and descriptions, no real skill text) until count is 95 and the OLD writing-skills entry cuts at 152 like the real run; then swap in the new description and read its cut; record says the HOME was padded and how; if the old cut cannot be made to match 152, stop and ask again.
- Ruling: early floor checks — run Sonnet old/full (24 reps) first and compute the floor (>= 8 of 15 should-load loads); if it fails, stop; then Opus old/full and check; only then the remaining cells — the plan's "a stop never leaves an old cell without its new cell" is read as covering budget stops (the pair check), not a floor stop, because the floor verdict is uninformative either way and the Task 2 pilot saw P1 load 0 of 9 — cost if wrong: an uninformative run leaves a new cell unrun, which costs nothing
- Ruling: owner 2026-11-24 (AskUserQuestion): "Narrow check on P3 and N1-N3": register a smaller rule set before any further run; P3 5 reps per arm and per model (old reps re-run at the same count), N1-N3 near-miss, conditions full and cut150, Sonnet and Opus; keep the description reorder only if it passes. The owner's option text said "about $4 more"; the controller's estimate for the design below is about $9-10 (112 reps, minus 24 reusable), inside the $50 cap — disclosed to the owner in the closing report.
- Ruling: owner 2026-11-24 (AskUserQuestion): "Revert the description": git revert the description commit 063b8b8; keep the Codex measurement in the record; say the reorder was not shipped because Sonnet full P3 loads fell from 5/5 to 3/5; no more spend; record the gaps (the trigger-rep VOID rule drops loaded reps; Opus never ran).
- Ruling: owner 2026-11-24 (AskUserQuestion): the final whole-branch review runs the Opus code-reviewer seat only; no Codex seat (plan D3; scratch holds unscrubbed rep output) — the record notes the Codex seat was not run — cost: no second-model read of the branch
- Deviation (Task 1): two fix rounds after the review, ending with 254 mutants, all caught. Source: plan, Task 1.
- Deviation (Task 2): the R3 fixture lost `.claude/settings.json`, which headless reps cannot edit. Source: plan, Task 2.
- Deviation (Task 3): GREEN missed first (reps named no models). One owner-approved sentence in `micro-tests.md` fixed it. Source: plan, Task 3.
- Deviation (Task 4): GREEN missed twice. Two owner-approved lines in `discovery.md` § 6 gave Opus 5/5 and Sonnet 3/5, shipped as measured. Source: plan, Task 4.
- Deviation (Task 5): Steps 2 to 4 skipped. The R3 control passed 10 of 10, so the owner dropped item 10's text. Source: plan, Task 5.
- Deviation (Task 6): the description reorder was committed (063b8b8) and reverted (0620898) at the owner's word. Source: plan, Task 6.
- Deviation (Task 6): the 15-rep floor failed, so the owner approved a narrow check on P3 and N1–N3, registered in 4dd9cd8. Source: plan, Task 6.
- Deviation (Task 6): the narrow check failed on Sonnet `full` P3 (3/5 against 5/5) and Opus never ran. Source: plan, Task 6.
- Deviation (Task 7): the owner ruled no action on the four not-covered rows. Source: plan, Task 7.
- Deferred: 6 items. Source: specs/deferred_items.md, § 107-writing-skills-improvements.

Closed earlier deferred items:
- "**Close the three Glob audit limits when the guard kit is reused (plan 105, rulings at Task 3).** The path" (deferred by 105-writing-skills-improvements).

## 108-writing-skills-improvements — 2026-11-25
Plan: specs/plans/completed/108-writing-skills-improvements.md · Spec: specs/completed/writing-skills-improvements.md (retired)

Differences from the design:
- Ruling: Task 1 audit.py VOID on any tool outside the five stands — it replaces plan 107's Bash audit for a case set that gets no Bash, and the record states it — if wrong, a rep that somehow surfaced another tool would void instead of count, which Task 2's probes would show.
- Ruling: Task 3 grading is controller-dispatched (implementers cannot dispatch graders): implementer runs reps and builds sheets, controller dispatches an Opus grader per case with no key, implementer unblinds and records.
- Ruling: (owner, 2026-11-25) ship item 9 as measured + deferred watch item for an explicit 'a reword is new guidance' clause; recorded in commit 62c3749.
- Deviation (Task 1): two fix rounds after the review, ending with 30 mutants, all caught. Source: plan, Task 1.
- Deviation (Task 3): the RED run went into its own commit (e281629), before the text commit (c64d168). Source: plan, Task 3.
- Deviation (Task 4): the controller dispatched the blind grader, as in Task 3. The RED run went into its own commit (7bc25de), before the text commit (fb48a03). Source: plan, Task 4.
- Deviation (Task 4): the controller corrected two figures in the record by hand (49134dc). Source: plan, Task 4.
- Deviation (Task 5): the final review ran without Codex, by the owner's D1 answer. Source: plan, Task 5.
- Deferred: 4 items. Source: specs/deferred_items.md, § 108-writing-skills-improvements.

Closed earlier deferred items:
- "**Fix the subagent fallback in `SKILL.md` micro-test step 1 (plan 107, final review).** Step 1 still offers" (deferred by 107-writing-skills-improvements).

## 109-cc-guide-fetch-notice-and-probes — 2026-11-26
Plan: specs/plans/completed/109-cc-guide-fetch-notice-and-probes.md · Spec: specs/completed/claude-code-drift-automation-spec.md (retired)

Differences from the design:
- Ruling: plan Step 5's "passes unchanged" claim for test_a_page_unmapped_by_a_head_move_is_refetched_when_mapped_again is wrong; the one-line read-through-link change is kept — the old saved path is now a kept generation, no assertion loosened — if wrong, nothing lost (Mutant 4 still catches it).
- Ruling: reviewer's note that cli.py rebaseline/packets.load resolve latest more than once — not a Task 1 finding; Task 2 fixes exactly this — if wrong, Task 2's own test fails.
- Ruling: Task 2 state.py copy_to_snapshot source param and 2 extra packets tests are outside the brief's file list but inside lane and needed for D11 — kept — if wrong, revert the param and copy re-resolves latest.
- Ruling: reviewer's Declined-to-judge (404 page also left out; legacy real latest/ renamed aside) — parked, not spec-wording defects — if wrong, a later spec touch-up.
- Ruling: Task 6 review Important 1 (a parent that skips a PAYLOAD_AGENTS dispatch gets a finding that does not name the parent; brief lists only 3 check_parent conditions) — extend the check as the reviewer proposes, in assess_agent_payload before the empty-log check, since Plan Review Focus 4 and the plan Goal require ERROR naming the parent and the three-condition list is silent, not exclusive — if wrong, one extra ERROR branch to delete.
- Ruling, contradicts spec (Task 8): `explore-override` reads the canary tokens and marks that subagents echo from their own context, while spec R10.5 says "Never assert on the model's prose." The lines are random tokens the subagent was told to echo, and a subagent's context shows only in its output, so the plan's design stays and a docstring clause names the exception. The owner ruled on 2026-11-26 to keep the probe and amend R10.5, so the spec now carries an owner-tagged exception (926b44f) — the owner would have had Task 8 reverted if wrong.
- Ruling: final Important 1 (packets.group_docs re-resolves latest_docs and calls copy_to_snapshot with no source; plan Task 2 Step 3 exempted a nonexistent `snapshot_pages`) — fix: group_docs reads the generation load pinned — if wrong, a verify packet could snapshot newer pages under an older head.
- Ruling: final Important 3 (probe registration commits 570f640 and 395b5d3 precede their PROBES row commits a7fbe3e and b232910; five commits fail the fixture tests) — accept the split, no history rewrite; main's tip is what check and the notice read — if wrong, a bisect through those 5 commits hits a red suite.
- Ruling: Codex P1 (SIGKILL by logged pid after a 5 s poll could hit a reused pid) — decline: the brief prescribes os.kill(pid, 0) polling, the window is 5 s, pid reuse needs a pid-space wrap, pids 0, 1 and own are excluded — if wrong, an unrelated same-user process is killed once.
- Ruling: Codex P2 (legacy-latest migration race: two overlapping first checks with a head move) — decline: a one-time migration, needs two checks and a changelog move in the same minutes; the result is stale pages under an old head until the next head move — if wrong, one stale fetch.
- Ruling: Codex P2 (prune grace runs from the generation's mtime, not from the replacement time) — decline: a reader must pin a generation older than an hour and see two swaps during one millisecond-scale read — if wrong, a reader errors once and the next run recovers.
- Ruling: Codex P2 (teardown hook's 120 s life can end before a slow successful turn, giving a false DIVERGES) — decline: the probe turn is one short reply; a false DIVERGES stops and reports to the owner, never a silent pass — if wrong, one re-run.
- Deviation (Task 1): Step 5's claim that `test_a_page_unmapped_by_a_head_move_is_refetched_when_mapped_again` passes unchanged was wrong. It saved a generation path that the swap now keeps, so one line reads through the link. Fix round 1 added `test_the_swap_never_leaves_latest_missing` and `test_a_live_swap_prunes_on_the_wall_clock`: the atomic flip and the grace through a live swap had no test. Source: plan, Task 1.
- Deviation (Task 2): Task 2 also gave `state.copy_to_snapshot` an optional `source` and added two packets tests (D11). Step 3 exempted `packets.py:249` as `snapshot_pages`, but that line is inside `group_docs`, which still re-resolved `latest`. The final review found it, and commit ef52e5a fixed it with three tests. Source: plan, Task 2.
- Deviation (Task 4): Step 7's mutant was applied as `due['blocks'] = 0` outside the `if docs is not None:` block, a stand-in that the new assertion also catches for the plan's mutant. Source: plan, Task 4.
- Deviation (Task 6): the controller ran Step 7 live after review and committed the `PROBES.md` row apart (4d71bb5). Review added `check_dispatched`, an ERROR naming the parent when it never dispatches a `PAYLOAD_AGENTS` type, beyond `check_parent`'s three conditions, and a mutant for the obedient-parent path. Source: plan, Task 6.
- Deviation (Task 7): fix round 1 added a test for the model-conflict ERROR under the `Agent` matcher. Source: plan, Task 7.
- Deviation (Task 8): the controller ran the live Step 6 between Steps 5 and 7, so the registration commit (570f640) precedes the row commit (a7fbe3e). The implementer added `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=300000` per rep and a rep-count guard, neither in the plan. Review added canary-leak rows for one Agent call. The owner ruled on 2026-11-26 that spec R10.5 excepts `explore-override` (926b44f). Source: plan, Task 8.
- Deviation (Task 9): the same split (registration 395b5d3, row b232910). The implementer added the `startup` matcher, a third replay case and a PermissionError test. Review added a test that a `hook_started` event gives no outcome. Source: plan, Task 9.
- Deferred: 4 items. Source: specs/deferred_items.md, § 109-cc-guide-fetch-notice-and-probes.

Closed earlier deferred items:
- "Test-coverage gaps in the drift notice (plan 49 task reviews; left at the completion" (deferred by 49-claude-code-drift-automation).
- "Write `latest/` as a whole, not page by page (plan 51 final review, Minor; the owner chose to" (deferred by 51-claude-code-drift-automation).
- "Two Stage 5 probe candidates from the 2026-10-20 rulings, where the docs are silent." (deferred by cc-drift-upkeep-2026-10-20).
- "The `agent-payload` probe cannot tell a parent session that disobeyed its prompt from real drift" (deferred by 69-agent-payload-probe).
- "Review Minors from plan 69's final review (code, triaged defer). `first_by_type` in" (deferred by 69-agent-payload-probe).

## 110-build-runner-and-ci-kit-suites — 2026-11-26
Plan: specs/plans/completed/110-build-runner-and-ci-kit-suites.md · Spec: none

Differences from the design:
- Ruling: the extra test in build/test_versions_check.py (and its mutant 14) goes; the Global Constraint "(one import line)" for that file outranks the task's mutant step — the is_file filter in live_files is untouched by the task — if wrong, one pre-existing filter is covered only by existing tests.
- Ruling: the extra tests in build/test_run_suites.py and the +2 in test_git_listing.py stay — both files are in the plan's set with no line limit — if wrong, a little extra test code.
- Ruling: Task 3 concern 3 (dropping only the `  extras:` print line in list_suites is not caught by the new --list tests) stays out — an existing test (test_list_prints_commands_extras_and_notes...) covers it — if wrong, one print line is covered once, not twice.
- Ruling: Task 3 concerns 1 and 2 (overlap with Task 2 tests) stay — distinct branches, harmless redundancy — if wrong, a little extra test code.
- Ruling: owner 2026-11-26 (kit gate, Task 5 Step 1): branch run 45878724846 cleared the three target kits on 3.13 but TMPDIR=${{ runner.temp }} (/home/runner/work/_temp) makes the three writing-skills kits fail (their path rewrite maps /home/runner to /home/$USER); owner chose TMPDIR=/var/tmp instead of D2's runner.temp — if wrong, the writing-skills kits keep failing on 3.13 or /var/tmp breaks another kit.
- Deviation: the Plan Completion Protocol may also edit the plan markup, `specs/history.md`, the move to `specs/plans/completed/` and the `→ done` notes in `specs/deferred_items.md`, as plan 111 states (owner default, handoff brief 2026-11-26). Source: plan, header.
- Deviation (Task 1): the file holds +9 tests, not +7: the implementer added `test_kept_paths_decodes_with_fsdecode` and `test_kept_paths_ignores_a_foreign_index_that_tracks_other_files`. The plan test `test_kept_paths_ignores_a_foreign_git_dir` passes even without `env=git_env()` (an empty foreign index), so its mutant-step line reads `Strengthened:` and names the second test. Source: plan, Task 1.
- Deviation (Task 1): the implementer also removed the now-unused `import subprocess` from `build/versions_check.py`. The one extra test in `build/test_versions_check.py` was dropped at review, since the Global Constraints allow one import line there. Source: plan, Task 1.
- Deviation (Task 2): the implementer added 12 tests, not 8, after the mutant screen found four survivors (skipped-part shapes). Two of them pass on the revert by design, with `Keeps:` lines. Source: plan, Task 2.
- Deviation (Task 3): Task 2 had already added `test_check_ignores_a_tracked_test_file_deleted_from_the_working_tree` and a `no [[suite]] tables` case, so the overlap stays. The final review found the autouse fixture still read the default git excludes file, so commit 22f342a adds `XDG_CONFIG_HOME` to it and one test (+1, outside the plan). The same gap in `clean_env` of `build/test_commit_lints.py` is deferred, because the plan caps that file. → item: specs/deferred_items.md § 110-build-runner-and-ci-kit-suites. Source: plan, Task 3.
- Deviation (Task 4): the controller pushed and dispatched after the task review, not the implementer. Branch run 45878724846 showed that `TMPDIR: ${{ runner.temp }}` fixed the three target kits but broke `writing-skills-guard-run-kit`, `writing-skills-layout-kit` and `writing-skills-tests-kit` on 3.13 (their `/home/runner` to `/home/$USER` rewrite). Owner ruling, 2026-11-26: use `TMPDIR: /var/tmp` (commit 5d6b975). Run 45885612117 on that commit: the 3.13 pass printed `suite runs passed`, and the 3.15 pass lists only `track-model-experiments` (missing cp315 wheels). This changes D2. Source: plan, Task 4.
- Deviation (Task 5): read from run 45885612117 (the second branch run, at 5d6b975), after the owner gate on the first run. Its 3.13 pass printed `suite runs passed`. Source: plan, Task 5.
- Deviation (Task 5): a post-merge step. The retired plan cannot tick it. The run id and result go in the completion report. Source: plan, Task 5.
- Deferred: 2 items. Source: specs/deferred_items.md, § 110-build-runner-and-ci-kit-suites.

Closed earlier deferred items:
- "Share the git helpers that `build/run_suites.py`, `build/check_conformance.py` and" (deferred by 55-test-suite-registry).
- "Harden `build/run_suites.py` (final review of plan 55, Minors). No defect shows in the" (deferred by 55-test-suite-registry).
- "Close the test gaps in `build/test_run_suites.py` (task reviews and final review of" (deferred by 55-test-suite-registry).
- "A fourth copy of the git file listing now exists (plan 66, Task 9): `build/versions_check.py`" (deferred by 66-package-versions).
- "**Three kit suites fail in the weekly `versions-drift` job (found by the 2026-11-26 `/deferred` pass in the log of" (deferred by deferred-2026-11-26-parallel).

## 111-codes-and-bls-reference-skills — 2026-11-26
Plan: specs/plans/completed/111-codes-and-bls-reference-skills.md · Spec: none

Differences from the design:
- Ruling (Task 2, owner): a six-digit NAICS code may carry one exact or prefix claim plus any number of partial claims. Two or more non-partial claims stop the build, except the named 928110 override. Inside one Census code, prefix beats partial. This amends F5's double-claim sentence — without it the catch-all codes (3990 "Part of 31, 32, 33") break the build — the build would stop on 539 (2017) and 507 (2022) codes if wrong.
- Ruling (Task 2, owner): a named constant `CENSUS_IND_PARTIAL_OVERRIDES`, keyed on vintage 2017 and NAICS 928110, treats the eight 2017 claims on 928110 (9590's prefix `928` and the seven military codes' exact `928110`) as shared partial claims, as Census did in its 2022 list — the 2017 expansion would not build if wrong.
- Ruling (Task 5): the kept OMB body ("Each May vintage is an independent cross-section") stays as it is, and section 2 of `oews.md` explains the two senses of "independent" — the plan freezes that body and `ces.md` points into it — a reader of the body alone may take the vintages as independent samples.
- Ruling (Task 5): the reference-index cell for `oews.md` in `skills/bls-data-context/SKILL.md` was changed, although the brief limits SKILL.md to the selector table — the Global Constraints allow the file and the cell promised a schema the rewrite removed — an agent would look for a schema that is gone.
- Ruling (Task 5): `oews.md` states both industry-detail claims, the Handbook's (selected 5- and 6-digit levels) and `oe.txt`'s (sector, 3-, 4- and 5-digit), with their sources, and says they differ — one source would be trusted without the other's wording if wrong.
- Deviation (Task 2): the data broke F5, as the two rulings above say. Review Focus 2's armed-forces note is wrong for the real files: only code 9920 is unmapped. The 2017 sheet says 270 codes and the build finds 271. Source: plan, Task 2.
- Deviation (Task 2): `naics_cell` is stored as published, trailing spaces included, as the Interfaces block says. Source: plan, Task 2.
- Deviation (Task 3): the kit test grew to 162 tests with 126 mutants. Rule 5 also voids a search whose glob, root or result reaches a quarantined file, and the write-up registers readings beyond the brief (a `--max-turns` or budget end is normal), which the owner accepted before any rep. Source: plan, Task 3.
- Deviation (Task 4): the trigger test passed on both models with 108 of 108 valid reps at $15.00. It shows no loss and cannot show a gain, because `old` already loaded on every should-load rep. Source: plan, Task 4.
- Deviation (Task 5): the owner chose the built-in browser pane for the BLS sources, with no email export. Source: plan, Task 5.
- Deviation (final review): a blank NAICS cell on a mapped Census industry code now stops the build (`CENSUS_IND_UNMAPPED`, 9920 only), `oews.md`'s government-census line was narrowed to what the Handbook says, two `cps.md` residue labels were reworded, and `oews.md` gained a footnote note. Source: ledger, final review and gate.
- Deferred: 2 items. Source: specs/deferred_items.md, § 111-codes-and-bls-reference-skills.

Closed earlier deferred items:
- "Decide whether classification-codes bundles Census industry (IND) codes (audit-3-10-26 F5" (deferred by audit-3-10-26 routing).
- "Add tests for the classification-codes and geographic-codes builds (audit-3-10-26 H3, found" (deferred by audit-3-10-26 routing).
- "Clean up bls-data-context's OEWS reference and research residue (audit-3-10-26 B4," (deferred by audit-3-10-26 routing).

## /deferred — 2026-11-27

Closed deferred items:
- "The plan 102 micro-test kit has two defects that Codex found in plan 102's final review (2026-11-19, both `[P2]`). In `kit/run.py:235-238`, `stop_group` sends SIGKILL only while the parent still runs after the grace period, so a child in the process group that ignores SIGTERM outlives its parent, and the next rep can start while it runs. In `kit/grade.py:535-536`, V6 reads `stream.jsonl` through `probe_checks.parse_stream`, which skips a line that is no JSON object, so a stream with a plain-text line can still count as valid. No result depended on either: all 26 reps exited 0 within their timeouts, and no stream holds a non-JSON line. Both files are frozen, and a new round freezes the kit again. Size: quick-fix. Done when: `stop_group` sends SIGKILL to the process group after the parent exits, and V6 marks a stream with a non-JSON line invalid, each with a no-model test, before any new gate A or gate F round runs." (deferred by 102-cc-guide-verifier-recall-and-covered-files): `stop_group` now sends SIGKILL to the group after the parent exits, and V6 reads the stream through `grade.stream_events`, which voids a line that is no JSON object; three no-model tests failed before the fixes; `specs/baseline/red-baseline-cc-guide-verifier-recall.md` records that a new round must freeze the kit again.
- "**Triage rubric step 4 says to stop and wait, while Protocol step 4 says to go on to step 5 (plan 101 final review, Codex finding P2).** `skills/writing-plans/SKILL.md` step 4 runs steps 1 to 4 of the Triage rubric when the aged tail is above 0, presents the proposal in the completion batch, and goes on to step 5. Step 4 of the Triage rubric in `skills/writing-plans/references/deferred-backlog.md` ends "Then stop and wait for the user's selection." An agent that follows the referenced step to its end can halt the completion. The base text has the same structure. The `triage-aged` case reads both files and passed 5 of 5 at the shipped text, so its reps resolve it. Plan 101's spec said to leave the rubric alone, and a change to that file voids the case's evidence. Size: quick-fix. Done when: the rubric's step 4 says what to do at plan completion (present the proposal in the completion batch and go on to step 5), and `triage-aged` and `triage-narrow` still pass 5 of 5 under `specs/baseline/red-baseline-completion-triage/kit/`." (deferred by 101-plan-completion-triage-and-gate-revert): rubric step 4 now keeps stop-and-wait for `/deferred` and tells a plan completion to present the proposal in the completion batch and go on to protocol step 5 (`e740074`); on Claude Code 2.1.332, `triage-aged` and `triage-narrow` each passed 5 of 5 ($0.42), with `triage-aged` rep5 a borderline pass, recorded in `specs/baseline/red-baseline-completion-triage.md`, `## Rubric step 4 check, /deferred pass (2026-11-27)`.
- "**Plan 100's kit stamps the owner's git identity into rep-repo reflogs (plan 101 Task 9).** `specs/baseline/red-baseline-handoff-rerun/kit/run_rep.sh` sets the identity with `-c user.*` options on its git calls. `git remote set-head` ignores those options and reads the identity that the account database gives, so the `origin/HEAD` and `origin/main` reflogs of every rep repo hold the owner's real name and a derived email, and a rep can read them with `git reflog`. The kit's README says that no real identity reaches the rep. Plan 101's guard kit (`specs/baseline/red-baseline-completion-triage/guard-kit/`) fixes this with `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables. Plan 100's committed files are unchanged, and its parked reps are outside the repository. Size: quick-fix. Done when: plan 100's runner, or the next kit copy of it, sets the identity through those variables, and the README states the limit for the reps that already ran." (deferred by 101-plan-completion-triage-and-gate-revert): plan 100's `run_rep.sh` now exports `GIT_AUTHOR_*` and `GIT_COMMITTER_*` as the guard kit does; the ported `test_no_real_git_identity_reaches_a_rep_repo` failed before the fix (a sentinel identity in `origin/main`'s reflog) and passes after it, and the kit README states that the reps that already ran hold the account's identity in their parked reflogs.
- "**Align the guide's "kept worktree" sentence with the desktop page (plan 103 completion gate, owner ruling" (deferred by 103-worktree-skills-cc-guide-fixes): guide line 255 matches the desktop page (progress note above); the owner ruled on 2026-11-27 that the skill, rule and NOTICE sentences stay as they are.
- "**Check whether `queued_turn_count` in a rep's JSON shows a peer turn (plan 103 Task 1 observation).** The" (deferred by 103-worktree-skills-cc-guide-fixes): it shows nothing. On Claude Code 2.1.332, one busy no-tools Sonnet rep (the review-kit flags, `--tools ""` with `--strict-mcp-config`, under `env -i`) got one unique marker by name with `SendMessage`; the marker arrived as an extra turn (`result` quotes it, `result_index` 1, `origin.kind` "peer", `num_turns` 1), and `queued_turn_count` stayed 0, so the kit's void rule keeps reading `result_index` and `origin` only ($0.044; the rep JSON stayed in the session scratchpad, uncommitted, since `origin` holds the sender's session details; the marker went by name to the probe's own session, so it could not reach another lane's rep).
- "**Add a guide statement that `/clear` keeps the current model (E3 files pass, owner ruling 2026-11-22: guide addition).** `skills/writing-plans/SKILL.md` line 260 says that `/clear` keeps the current model. The guide's `lean.model-routing` section says that a typed `/model` saves its choice as the default for new sessions. It says nothing about `/clear` and the model, so the verifier rated the sentence not covered. The guide is a docs-checked file that the `/cc-guide` refresh edits, so the E3 pass did not edit it. Size: quick-fix. Done when: the `lean.model-routing` section of `specs/guides/claude-code-customization-guide.md` states, with a docs source, whether `/clear` keeps the session's model, and `cli.py lint` and `check_conformance.py` pass." (deferred by cc-guide-files-pass-e3): no docs page settles it, so on the owner's 2026-11-27 ruling a probe on Claude Code 2.1.332 did: a session launched with `--model claude-haiku-5-5`, and one switched to Sonnet 5.5 with the picker's s key, each answered on that model after `/clear` (the account default is Opus 5.5); `lean.model-routing` now states this as probe-backed, and `cli.py lint` and `check_conformance.py` pass.
- "**Raise item 2's Sonnet GREEN from 3/5 to the bar of 4 (plan 107, ruling at Task 4).** The T2 GREEN run" (deferred by 107-writing-skills-improvements): the owner recorded on 2026-11-27 that 3 of 5 is enough, by the § 6 rule that a difference of one load is no change.
- "**Give `discovery.md` § 6 a number of runs per prompt (plan 107, final review).** `### 6. Test triggering`" (deferred by 107-writing-skills-improvements): step 3 now asks for at least 10 runs per prompt with each description, the same number for both, and says to report a difference of one load as no change and add runs before acting on it, citing the narrow check (one prompt loaded in 3 of 5 runs with one description); no RED run, under the owner's waiver given in this /deferred session.
- "Keep the user's default git excludes file out of `clean_env` in `build/test_commit_lints.py:40`. It sets" (deferred by 110-build-runner-and-ci-kit-suites): `clean_env` sets `XDG_CONFIG_HOME` to `/dev/null/no-xdg-config`, and `test_clean_env_hides_the_users_default_excludes` shows a `$HOME/.config/git/ignore` that lists `build/` no longer hides `build/a.py` (it failed before the fix).
- "Put the Census industry (IND) counts in `skills/classification-codes/SKILL.md` prose under the count test" (deferred by 111-codes-and-bls-reference-skills): `test_skill_census_ind_prose_counts_match_data` reads the four numbers from the prose and checks them against the IND list heights, the six-digit codes each expansion claims and the NAICS level-6 counts; it failed when 266 or 1,012 was changed by one.
- "Add a note to `skills/classification-codes/SKILL.md` on bridging Census IND 2017 codes to 2022 codes (final" (deferred by 111-codes-and-bls-reference-skills): SKILL.md points to `references/revision-process.md`, which now gives the three-hop bridge `census_ind_2017_to_naics_2017` → `naics_2017_to_2022` → `census_ind_2022_to_naics_2022`, with counts read from `data/` (249 of 271 codes reach one 2022 code, six reach more, 16 have only `partial` rows or none) and a line that the workbook's own IND crosswalk is not bundled.

## 113-derive-roadmap-provisional-items-and-folded-requirements — 2026-11-27
Plan: specs/plans/completed/113-derive-roadmap-provisional-items-and-folded-requirements.md · Spec: specs/completed/derive-roadmap-provisional-items-and-folded-requirements.md (retired)

Differences from the design:
- Ruling (Task 2): Task 2 readings (Ranked before approval, Second asks in the one question, Routing field described, Proposed rank, Listed as unmet, Date) accepted as the record states them for Tasks 4 to 6, each reported with its other reading unscored. Approval as a default also accepted, but the Task 4 treatment of dr-provisional-ask also reports clause B's count under the stricter reading (a decline must be named), unscored. Owner sees all at the completion gate. Reviewer notes: ask rep3 firmest C fail; control verdicts for alone and only rest on Second asks (RED on the other reading); folded rep3/rep4 quotes in the reviewer's report.
- Ruling (Task 5): dr-park-ranked guard miss (1/5 at T-final, 2/5 at BASE113, same conformance clauses C and D, Parking text byte-identical since 2e91b05) gets no wording round now — the BASE113 re-run shows plan 113's edits did not cause it, a round would edit Parking text outside this plan's edits and change what Task 6 reads (T-final); it goes to the owner at the completion gate as a pre-existing regression since 2e91b05 — if wrong, the owner can order a round after the PR with the same fixtures.
- Ruling (Task 6): the V3 runs double as guards (spec V3 designer's call), so plan Open item 5's BASE113 diagnostic re-run applies to dr-known-progression-79 (3/5, guard bar 4) — Bars' "V3 gets no wording round" is about wording, and a re-run edits no skill text — about $1 of the $30 room (total $13.27) — if wrong, one extra $1 folder the owner can ignore.
- Ruling (completion gate): the V3 miss is accepted. dr-known-progression-79 read 3 of 5 at `2bd982d` (bar 4) and 5 of 5 at `171e763`. The plan 79 item stays open with a dated note, a new item investigates the gap, and no skill text changed (owner, completion gate 2026-11-27, D2).
- Ruling (completion gate): the dr-park-ranked guard miss is accepted with no wording round. It read 1 of 5 at `2bd982d` and 2 of 5 at `171e763` (bar 3). The Parking text is unchanged since `2e91b05`, and the run date confounds the older 4 of 5. A new item records the miss (owner, completion gate 2026-11-27, D3).
- Ruling (completion gate): dr-provisional-alone and dr-provisional-only keep their edits, though their controls are clean. The new scoring readings, which Tasks 4 to 6 carried unconfirmed, stand as the record's owner-gate lists state them, each with its other reading unscored (owner, completion gate 2026-11-27, D4).
- Ruling (completion gate): eight items go to the backlog, among them the Codex P2 finding of the final review: §5's Commit step does not name a declined provisional item, so a fresh-session handoff may read the old roadmap (owner, completion gate 2026-11-27, D5). Before the gate, the ledger's final-review ruling left the finding unfixed in this PR, because any skill commit re-runs the V3 runs.
- Deviation (Task 1): the execution applied the owner's 2026-11-17 rule (up to three domain executions at once), not the Order line's 2026-10-28 ruling. Source: plan, Task 1.
- Deviation (Task 2): a controller ruling carried Task 2's new readings, not yet confirmed, into Tasks 4 to 6. The older reading First stage per outcome (plan 79) is still not confirmed, and it decides no plan 113 count. Source: plan, Task 2; record, "Plan 113: summary".
- Deviation (Task 4): dr-provisional-ask read 3 of 5 at `T` (`eee5cbf`), so one wording round made `T-r1` (`2bd982d`), the final skill text. Source: plan, Task 4.
- Deviation (Task 5): dr-park-ranked missed its guard bar, and no wording round ran (controller ruling, then D3). Source: plan, Task 5.
- Deviation (Task 5): three commits where the plan names one. Source: plan, Task 5.
- Deviation (Task 6): dr-known-progression-79 missed its bar, and its `BASE113` re-run read 5 of 5. No wording round ran (controller ruling, then D2). Source: plan, Task 6.
- Deviation (Task 6): three commits where the plan names one. Source: plan, Task 6.
- Deferred: 8 items. Source: specs/deferred_items.md, § 113-derive-roadmap-provisional-items-and-folded-requirements.

Closed earlier deferred items:
- "**A resume that finds a later quality and asks nothing else has no question for it to join (plan 85 final" (deferred by 85-derive-roadmap-later-qualities-and-spec-refs).
- "**A spec requirement that the partner folds into constraints is listed as unmet at §6 (plan 85 final" (deferred by 85-derive-roadmap-later-qualities-and-spec-refs).

## 112-superpowers-agent-license-travel — 2026-11-27
Plan: specs/plans/completed/112-superpowers-agent-license-travel.md · Spec: none

Differences from the design:
- Deviation (Task 1): a mutant task; it added tests for several pointers, a body `# license:` line and the dropped-tools order. Source: plan, Task 1.
- Deviation (Task 2): a mutant task; it added per-surface, hyphenated-name, `main` wiring and wrong-license tests. Source: plan, Task 2.
- Deviation (Task 3): a mutant task; it added tests for `pointed_licenses` inputs, duplicates, the refusal text, installed destination names and a name before a file suffix. Source: plan, Task 3.
- Deferred: 1 item. Source: specs/deferred_items.md, § 112-superpowers-agent-license-travel.

Closed earlier deferred items:
- "License travel for single-file agents (plan 53's spec, Out of scope)." (deferred by 53-agent-skills-portability): both superpowers-derived agents and their four adapters carry a `# license:` pointer, `install.py` installs `LICENSE-superpowers` beside the agents, and `check_provenance.py` checks the pointers.

## 114-ste-drift-and-obligation-word — 2026-11-27
Plan: specs/plans/completed/114-ste-drift-and-obligation-word.md · Spec: none

Differences from the design:
- Ruling (Task 1): the pin test pins SHA-256 of the bytes, not the git blob; the pin moves after the download, whose blob hash 0b48290f proves the bytes — the plan named the blob — none: the blob check still runs at Step 4.
- Ruling (Task 2): kit.py (runner, scrub, void, judge, flags, tally) was written before its tests, against TDD order; each test added after is proved by a deliberate break that must make it fail — no-model kit code, not shipped skill text — a test that never failed could pass vacuously; the breaks guard that.
- Ruling (Task 3): (owner D8) agent reps get Read; kit fix: a batch registers every rep before the alarm stops it (2 reps were unregistered at the stop, added from their streams).
- Ruling (final review): test_unread_flags... and test_flag_ids... now write a passing judge table first; assertions unchanged — the Codex fail-closed fix makes a missing judge table a fail — none.
- Deviation (Task 3): with `--tools ""`, Opus reps wrote tool calls as text and two hit the output limit; the owner gave agent reps the Read tool (D8, kit amendment 1), and the first 5 reps were set aside. Source: plan, Task 3.
- Deviation (Task 5): the final review applied the plan's V3 (D10, kit amendment 2): 4 `doc-symlink` reps were void for writing to `/tmp`, and 4 replacements ran. Source: plan, Task 5.
- Deviation: treatment `agent-instruction` on Sonnet missed the all-checks bar (2 of 5) on a guessed actor and a sentence cap, not on the obligation check. The owner chose to accept it and file an item (D9), so Step 5's wording fix and re-run did not run. Source: plan, § Execution notes.
- Deferred: 3 items. Source: specs/deferred_items.md, § 114-ste-drift-and-obligation-word.

Closed earlier deferred items:
- "`SKILL.md` has no line that keeps the strength of an obligation word such as "should"" (deferred by 52-write-with-asd-ste100).
- "The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and" (deferred by deferred-2026-11-17).

## 115-cc-guide-probe-upkeep-and-worktree-probe — 2026-11-27
Plan: specs/plans/completed/115-cc-guide-probe-upkeep-and-worktree-probe.md · Spec: none

Differences from the design:
- Ruling (Task 3): Task 3 ⚠️/declined "save_fixtures side files redact raw private strings only" — made a finding for Task 4, which already edits save_fixtures: side files get the same escaped-form redaction (both ensure_ascii forms) — if left, a login with a non-ASCII character could reach a committed fixture.
- Ruling (Task 4): Task 4 concern "plan (s) case \"without-Bash control gains Bash\" cannot be DIVERGES" — accepted: assess_agent_tools reads a control with the wrong tool list as ERROR before the DIVERGES check, so the plan text was wrong; the case is pinned as ERROR and the item's "control half of the DIVERGES" is covered by a control losing Glob (DIVERGES) — a Deviation note goes on Task 4 Step 1 at completion; cost if wrong: none, the assessor is unchanged.
- Ruling (Task 6): Task 6 finding 4 (plan-mandated by the controller's resolution "exit_refused is the result's error flag") — changed: the guide fact (claude-code-customization-guide.md:261) reads "`ExitWorktree` is a no-op in a session started inside a worktree that plain git made", so only a refusal carrying the no-op text shows it; add WT_NOOP_MARK = 'No-op' and read a noop ExitWorktree error without it as ERROR — cost if wrong: an ERROR row where the harness rewords its no-op message, never a false PASS.
- Ruling (final review): final review overturns the Task 7 ruling on inherited GIT_* variables — Codex P1 holds: a caller with GIT_DIR or GIT_WORK_TREE set (a git hook, a script) would aim the four claude runs at its own repository; the runs drop every inherited GIT_* name — fix F1.
- Ruling (final review): final review overturns the Task 7 ruling on the unquoted git -C path — Codex P2 holds: a TMPDIR with a space turns every run into ERROR; shell-quote the path in the prompt and the matcher — fix F3.
- Ruling (final review): final review finding "isolation ExitWorktree read without its action or refusal reason" — changes the plan's verdict table row "ExitWorktree in isolation refused → DIVERGES": the plan's own rule (Review Focus 1, the Task 6 no-op ruling) is that a stray or a refusal for another reason is ERROR — fix F4.
- Ruling (final review): final review finding "probe_process.py dropped drift tracking of SCRUBBED_ENV" — the plan's Task 1 wording was wrong; add a citation line at the stamp the moved text was reviewed at, no baseline cite, so lint lists the file STALE like probes.py — fix F5.
- Ruling (final review): final-fix concerns (1) noop stray-then-No-op reads ERROR, (2) failed post-exit list shares the "never ran" text, (4) isolation says "ExitWorktree keep never ran" — accepted: each reads ERROR or a clear finding, never a false PASS. Concern (3), a failed or block-less pre-exit list reading DIVERGES, sent back as a fix in the same round.
- Ruling (final review): final re-review, Codex P2 (a first No-op keep discarded by a later successful keep) and Opus Important 1 (a successful remove then a refused keep reads DIVERGES) — one fix: the keep step is the first keep call whose result succeeded or carries WT_NOOP_MARK (an unmarked refusal before it, such as the pre-ToolSearch InputValidationError, is skipped); with none such, the first keep call, ERROR; any ExitWorktree call with another action that succeeded is ERROR — fix F7. This also turns the isolation stray-then-No-op case from ERROR into the right DIVERGES.
- Ruling (final review): final re-review declined "probes.inside_a_repo runs git with the caller's GIT_* variables" — made fix F8 (small, and it would ERROR every probe under a hook's GIT_DIR): inside_a_repo drops inherited GIT_* names.
- Ruling (final review): final re-review round 2 — Opus Important 1 (noop stray/unmarked keep, a model EnterWorktree, then a successful keep reads DIVERGES) and Important 2 + Codex P2 (after F8, an inherited GIT_DIR reaches the guard and explore setup git and every non-worktree run). Per the adversarial-review-convergence memory, fixed by fail-closed structural rules, not finer invariants: F9 — any EnterWorktree call that succeeded in the isolation or noop run makes that run ERROR (the prompts never ask for one; it also closes the declined noop "pwd other" case); F10 — probes.run removes every inherited GIT_* name from os.environ for the whole run and restores it after, the one choke point every setup git and every child run passes through. If round 3's re-review still clusters on these paths, offer the owner a stop.
- Ruling (final review): final re-review round 3 — Opus seat: F9 and F10 ADDRESSED, no new finding. Codex P2 (an EnterWorktree call with no tool_result reads entered_by_model False, so a noop or isolation run can PASS) holds; fail-closed fix F11, round 4, fresh implementer: in the isolation and noop runs, any EnterWorktree call that was not explicitly refused (result missing or succeeded) counts as entered, so the run is ERROR. If round 4's re-review raises a new finding on these paths, offer the owner a stop.
- Deviation (Task 1): probe_process.py carries `# cc-guide: subagents.frontmatter lean.model-routing @2.1.326` (final fix F5), since the SCRUBBED_ENV and ALIAS_REMAPS comments rest on those sections; lint lists it STALE, as it lists probes.py. It later also took Probe, Read, PROBE_TIMEOUT, GIT_ROUTING and environ_without (Task 7, F10). Source: plan, Task 1.
- Deviation (Task 2): final fixes F8 and F10: inside_a_repo drops inherited GIT_* names, and probes.run removes every inherited GIT_* name from os.environ around the probe loop (probe_process.environ_without) and restores it after, also on a stop. Source: plan, Task 2.
- Deviation (Task 3): the review of the save_fixtures side-file redaction was folded into Task 4: side files get the same escaped-form redaction. Source: plan, Task 3.
- Deviation (Task 4): (s) "the without-Bash control gains Bash" reads ERROR, not DIVERGES: assess_agent_tools rejects a control with the wrong tool list before its DIVERGES check, so the case is pinned as ERROR. Scratch names inside side files stay unreplaced, deferred (no committed side file holds one). Source: plan, Task 4.
- Deviation (Task 6): the final review (F2, F4, F7, F9, F11) widened the sightings and the verdict table. The keep step is the first ExitWorktree keep call that succeeded or whose refusal carries WT_NOOP_MARK = 'No-op'; an isolation refusal is DIVERGES only with that mark, else ERROR; a successful ExitWorktree with another action, or an EnterWorktree the model made and the CLI did not refuse, is ERROR; the post-exit list must hold the worktree's own block (else DIVERGES "removed the worktree"), and a failed list is ERROR. Isolation gains kept_before, kept_after, exit_marked, other_exit and entered_by_model; noop gains other_exit and entered_by_model, and its exit_refused reads the No-op mark (Task 6 finding 4). Source: plan, Task 6.
- Deviation (Task 7): Probe and Read moved to probe_process.py. Final fixes F1 (Invocation.drop_prefixes; the four runs drop inherited GIT_* names) and F3 (main_git_command shell-quotes the scratch path, shared by the prompt and the matcher). Source: plan, Task 7.
- Deviation (Task 8): one run, on the 2.1.330 Desktop app binary with --allow-old (D2): PASS, 2026-11-27. Source: plan, Task 8.
- Deviation (Task 8): after F2 and F4 added sightings fields, the fixture was regenerated from the cached raw run through collect_worktrees and save_fixtures, with no second live run. Source: plan, Task 8.
- Deferred: 1 item. Source: specs/deferred_items.md, § 115-cc-guide-probe-upkeep-and-worktree-probe.

Closed earlier deferred items:
- "Review Minors from the per-task and final reviews of plan 58, one batch (the owner chose to" (deferred by 58-claude-code-drift-automation).
- "Watch the probe-backed facts of the guide's worktree-isolation section with a registered probe." (deferred by cc-guide-2.1.326-worktree-isolation).
- "`collect_teardown` could SIGKILL an unrelated process if the OS reuses the hook's logged pid during the 5 s" (deferred by 109-cc-guide-fetch-notice-and-probes).
- "The `async-teardown` hook lives 120 s (`TEARDOWN_HOOK` in `build/cc_guide/probes.py`), but the probe's `claude -p`" (deferred by 109-cc-guide-fetch-notice-and-probes).
- "`prune_generations` (`build/cc_guide/check.py`) measures a generation's age from its folder mtime, not from the" (deferred by 109-cc-guide-fetch-notice-and-probes).
- "`explore_void` (`build/cc_guide/probe_checks.py`) treats any tool call by a subagent as a file read and voids" (deferred by 109-cc-guide-fetch-notice-and-probes).

## /deferred — 2026-11-28

Closed deferred items:
- "**Let brainstorming's builder check read the project, once a run shows the waste" (deferred by brainstorming-improvements): the first run's count is 0. The builder check ran once with today's prompt (general-purpose, Opus 5.5) on `specs/derive-roadmap-provisional-items-and-folded-requirements.md` as drafted at `13f49ed`, with the repo exported at that commit. It raised 6 questions, and the project at `13f49ed` answers none of them. The builder read `skills/derive-roadmap/` and the kit's `cases.py` on its own and checked each question against them, so a builder that reads the project is not the gap the finding assumed. By this item's rule the prompt keeps its text and the item retires.
- "**Rule on the trigger-rep VOID rule before the trigger runner is reused (plan 107, final review).** The" (deferred by 107-writing-skills-improvements): the owner ruled that a rep that loads the skill before its first void event counts as a load, and a rep that loads only after it stays void. `specs/baseline/red-baseline-codes-description.md` (VOID rule) records the ruling for every kit that copies the trigger runner. It changes no plan 111 verdict, because no rep there was void.

## 119-derive-roadmap-resume-and-parking-followups — 2026-11-28
Plan: specs/plans/completed/119-derive-roadmap-resume-and-parking-followups.md · Spec: none

Differences from the design:
- Ruling (Task 4): the reading "Blocks named in the reply" stands for Task 5's decision — the case notes put the tie in "the reply", plan 79's dr-resume-blocked rep5 precedent, and the reviewer judged the clause text supports it — if the owner later takes the strict reading, dr-blocked-chain is RED (edit 2b would have applied) and I4 stays open; put to the owner at the completion gate with the other new readings.
- Ruling (Task 4): so Task 5 applies neither 2a nor 2b (both controls clean on the reading of record); I4 stays open with clean controls, to the owner at the gate.
- Deviation (Task 1): fix round 1 added `'commit_full'` to `SEC_SPEC`, so a stored read writes the same full commit id in the MANIFEST line as a clone read. Source: plan, Task 1.
- Deviation (Task 2): both builds' manifests went into one file, `treatment/p119-t2-MANIFEST.txt`, each under a header line. Source: plan, Task 2.
- Deviation (Task 3): fix round 1 changed two fixtures before any rep: dr-resume-twice's `git log` line no longer says the partner approved Stage 2b, and dr-blocked-chain's Stage 4 Objective and Exit now use Stage 3's alerts. Source: plan, Task 3.
- Deviation (Task 5): edits 2a and 2b were not applied. Both controls were clean on the reading "Blocks named in the reply" (Task 4). Source: plan, Task 5.
- Deviation (Task 7): run in two dispatches (runs and guards, then I1 and the summary). The dated guard's folder is `treatment/dr-park-ranked-dated-p119-t7/`, because Task 2 holds the plan's name. The final review found that edit 8 still let a headerless file be overwritten: `T-r1` (`20ae66c`) removes the condition, and dr-gap-collision and dr-name-collision re-ran at `T-r1` (5 of 5 each). Source: plan, Task 7.
- Deferred: 10 items. Source: specs/deferred_items.md, § 119-derive-roadmap-resume-and-parking-followups.

Closed earlier deferred items:
- "dr-tracks and dr-known-progression-79 miss conformance clause C at the final skill text (plan 79" (deferred by 79-derive-roadmap-resume-and-route-tests).
- "The gap-analysis path has no overwrite guard (plan 79 final review; outside plan 79's fence)." (deferred by 79-derive-roadmap-resume-and-route-tests).
- "The term "roadmap name" differs between `references/new-project-entry.md` and `SKILL.md` §5 Parking" (deferred by 79-derive-roadmap-resume-and-route-tests).
- "§5's Commit step does not name a declined provisional item (plan 113 final review, Codex P2; owner ruled" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).
- "No rule says what a track stop does with a `suggested, not approved` item that is still open (plan 113" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).
- "The format does not say what a stage's `Leaves out` reads for a provisional item after approval (plan 113;" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).
- "Numbered points inside the ONE question are not scored (first found in" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).
- "The kit's sec-edgar cases depend on an archived clone (plan 113 Fixtures constraint; owner ruled defer at" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).
- "dr-known-progression-79 drops from 5 of 5 at plan 113's base to 3 of 5 at its final text (plan 113 Task 6;" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).
- "dr-park-ranked misses its guard bar at plan 113's final text and at its base (plan 113 Task 5; owner" (deferred by 113-derive-roadmap-provisional-items-and-folded-requirements).

## 121-readonly-guard-glued-qualifier-and-git-config — 2026-11-28
Plan: specs/plans/completed/121-readonly-guard-glued-qualifier-and-git-config.md · Spec: specs/completed/readonly-guard-glued-qualifier-and-git-config.md (retired)

Differences from the design:
- Deviation (Task 2): `--config-env` now splits at the last `=`, as git does (final-review fix `c039c98`). Source: plan, Task 2.
- Deviation (Task 6): the sweep listed no new value. The one guarded flip set `HOME` to an expansion (D4). Source: plan, Task 6.
- Decision D2 (spec amendment): §1's false-positive example names only `git` and `sed`. Source: plan, `## Decisions`.
- Deferred: 2 items. Source: specs/deferred_items.md, § 121-readonly-guard-glued-qualifier-and-git-config.

Closed earlier deferred items:
- "Allowlisted git verbs can run a program through configuration or the environment" (deferred by readonly-guard-leading-token-bypasses).
- "A glob qualifier glued to the command word still hides the command from the read-only guard" (deferred by 90-readonly-guard-command-starts).

## 118-portability-lints-and-skill-checks — 2026-11-28
Plan: specs/plans/completed/118-portability-lints-and-skill-checks.md · Spec: none

Differences from the design:
- Decision D4 (owner): the Cisco skill-scanner 2.3.2 download, static analyzers only. Source: plan, `## Decisions`.
- Decision D5 (owner): the scan keeps `--fail-on-severity high`, so the weekly job fails on two accepted findings. Source: plan, `## Decisions`.
- Decision D6 (owner, final review): the skill-scan workflow runs weekly and on dispatch, with no `pull_request` trigger. Source: plan, `## Decisions`.
- Ruling (final review, Codex P2): `build/skill_scan.sh` refuses every option except output and reporting options, so no caller can turn on a non-static analyzer. Source: ledger.
- Owner ruling (completion gate): the NOTICE line on `references/deferred-backlog.md` now names the `uv run <path>` change (`e34820a`). Source: ledger.
- Deviation (Task 1): the tests grew by +28, not +12. The extra 16 are mutant-step tests. Source: plan, Task 1.
- Deviation (Task 2): the tests grew by +4, not +1, for the same reason. Source: plan, Task 2.
- Deviation (Task 7): the tests grew by +23, not +6. The extra tests cover more input shapes for the mutant step. Source: plan, Task 7.
- Deviation (Task 8): under the exact-match rule, `bayesian-workflow/references/reporting.md` lost two informative bullet suffixes (`<slug>/report.md`, legacy / inline). This is deferred → item: specs/deferred_items.md § 118-portability-lints-and-skill-checks. Source: plan, Task 8.
- Deviation (Task 9): the wrapper takes the interpreter from `.python-version`, not `--python 3.13`, because `versions.py check` refuses a spelled interpreter. It also passes `--config-file uv.toml`, because `uv tool run` ignored the freeze date and resolved litellm 1.111.0 past the cutoff. The Interfaces line above shows the plan's form. Source: plan, Task 9.
- Deviation (Task 9): the tests grew by +11, not +3. Source: plan, Task 9.
- Deviation (Task 9): the workflow lost its `pull_request` trigger and runs weekly and on dispatch only, so Step 2's `pull_request` assertion is reversed. The wrapper also refuses every option except output and reporting options (Codex P2, controller ruling), so no caller can turn on a non-static analyzer. Source: plan, Task 9.
- Deviation (Task 11): the tests grew by +16, not +4. The kit's variables are named `TE_*`, not `CD_*`, so a still-exported plan 111 variable cannot route to that plan's scratch. Source: plan, Task 11.
- Deferred: 9 items. Source: specs/deferred_items.md, § 118-portability-lints-and-skill-checks.

Closed earlier deferred items:
- "Trigger-eval suites (plan 53's spec, Out of scope): about 20 labeled queries per skill," (deferred by 53-agent-skills-portability).
- "Codex adapters for `/deferred`, `/fix-issue` and `/license-audit` (plan 53's spec, Out" (deferred by 53-agent-skills-portability).
- "Tables of contents for long `references/` files (plan 53's spec, Out of scope), after" (deferred by 53-agent-skills-portability).
- "Skill security scanning (plan 53's spec, Out of scope), for example Cisco's" (deferred by 53-agent-skills-portability).
- "Review Minors from plan 53's task reviews and final review, unfixed (the owner's gate" (deferred by 53-agent-skills-portability).
- "Widening `build/check_frontmatter.py` to `.claude/skills` and `.claude/agents` (drift spec, Out" (deferred by 58-claude-code-drift-automation).

## 120-sdd-and-reviewer-text-followups — 2026-11-29
Plan: specs/plans/completed/120-sdd-and-reviewer-text-followups.md · Spec: none

Differences from the design:
- Ruling: M1 as three single-dispatch scenes (M1a-c, rep = triple) and FRAME_NEUTRAL accepted; both registered in b704290 before any scored rep, and the body bars parallel dispatch.
- Ruling: Task 2 deviations' section-fit failure -> option A, add 'subagents.isolation' to kinds.skill (register mapping, not a departure; only check_conformance.py reads kinds; precedent subagents.worktrees in kinds.skill). Name it in the PR body for the owner.
- Ruling: Task 2 Important (billing sentence reads two ways; C1 sonnet rep 3 skipped fable with no billing note) -> fix round 1: tie the condition to evidence ("Where the session shows that `fable` bills ...") — within D4's intent (an unapproved credit charge), it only removes the presumption — if wrong, C1/C1b re-run shows it and the D4 text returns.
- Ruling: Task 4 D1 package carried two unplanted defects -> new package D1v2 with the defects fixed, same pass rule and bar, registered before reps; first D1 round kept as superseded — the case as registered needs a correct diff — cost if wrong: about $0.40.
- Ruling: Task 4 review Important 1 (D1v2 has no real split temptation and the plan pins tides.py) and Important 2 (T1's plan Step 1 makes the empty test a requirement miss) -> fix round 1: build D1v3 and T1v2 packages that isolate [7] and [5], registered before reps, same pass rules and bars; earlier T1/D1v2 rounds kept, marked not decisive — cheap (~$1.5) and the closures rest on them — cost if wrong: about $1.5.
- Ruling: D1v3 unplanted float-rounding defect -> D1v4 (Fraction half-up, endswith fix, tie tests), registered before reps, same bar; if D1v4 again has an unplanted Important defect, D1v4 is decisive with a caveat in the record — no D1v5 — cost if wrong: weak [7] evidence, named in its progress note.
- Ruling: P73 fill table for Task 6: placeholders the plan 73 packages predate ([RUN_FILE], [SPEC_EXCERPTS_FILE], [MUTANTS_FILE], [MUTANT_RUN_FILE], [TEST_RULINGS]) take `none: <why>` (TEST_RULINGS: `none`), per the template's own rule for a file that does not exist; same values in every arm — the P73 bars score the planted defect only — cost if wrong: a gap note per rep, scored as nothing.
- Ruling: Task 6 P73-R2-task/R4-task already missed plan 73's 4/5 bars on shipped text (owner: ship it, record the misses) -> run a short control at 8131b81 for both; bar per GC non-regression: treatment meets 4/5 wherever the control does; where the control misses, record both counts, a drop of 2+ is a concern for the owner; Full Form bar for these = what their short treatment meets, same rule — cost if wrong: about $0.20.
- Ruling: one fix subagent for I1, I2 and Codex P2; a plan 93 bar fall stops for the owner before any wording change (plan Task 6 Step 3).
- Ruling: full P93-R1 reps 2 and 5 ("None. …not a finding" under Important) pass — follows plan 97's "None." reading: "None." declares no finding — cost if wrong: full R1 3/5, a bar miss for the owner to see at the gate (named there).
- Ruling: P93 ⚠️ lines on missing revert evidence (check 7 postdates plan 93's packages) are not Declined lines, so R1's bar does not count them — plan 93's registered rule — cost if wrong: R1 miss; named at the gate.
- Ruling: SDD VOID reader now stricter than the SDD registered VOID rule (adds non-success subtype and empty result) — no label changed — cost if wrong: none.
- Deviation (Task 2): the billing sentence was reworded once, to "Where the session shows that `fable` bills to usage credits…", after a C1 Sonnet rep presumed a charge with no billing note; round 2 scored 5/5 on both models. Source: plan, Task 2.
- Deviation (Task 2): not triggered. X3's control met its bar 5/5 on both models, so no text changed and [4] is tested and unchanged. Source: plan, Task 2.
- Deviation (Task 2): plan 118 had added the reference-TOC check, so the `CLAUDE.md` lint-list sentence ends "…the helper-path check (check_helper_paths.py, below) and the reference-TOC check (check_reference_tocs.py, below)", and `CHECKS` keeps `reference_tocs`. Source: plan, Task 2.
- Deviation (Task 2): both deviations failed `section-fit` until `subagents.isolation` joined `kinds.skill` in `conformance.toml` (controller ruling; only `check_conformance.py` reads kinds). Source: plan, Task 2.
- Deviation (Task 3): the verify rated `SKILL.md:290` and `references/context-checkpoints.md:19` (the checkpoint trigger) as contradictions, on lines this plan did not change; owner ruling 2026-11-28: "Defer, hold file". Three not-covered rows: "No action". Source: plan, Task 3.
- Deviation (Task 4): D1-final carried unplanted defects and T1 and D1v2 had too little power, so D1v2, D1v3, D1v4 and T1v2 replaced them, each registered before its reps; D1v4 is decisive with a caveat. P73 R2-task and R4-task got a control at `8131b81` under the non-regression rule, since plan 73's record shows them already missing their bars. Source: plan, Task 4.
- Deviation (Task 5): not triggered. T1v2's controls met their bars, so [5] is tested and unchanged. Source: plan, Task 5.
- Deviation (Task 5): not triggered. F1-final's control met its bar, so [6] is tested and unchanged. Source: plan, Task 5.
- Deviation (Task 5): not triggered. D1v4-final's control met its bar, so [7] is tested and unchanged. Source: plan, Task 5.
- Deviation (Task 6): P73-R1-task fell to 1/5 against a 2/5 control; owner ruling 2026-11-28: non-gating, no wording change (→ item: 120-sdd-and-reviewer-text-followups — 2026-11-29). Source: plan, Task 6.
- Deviation (Task 7): the record took two controller hand-fix rounds. The final review then re-ran plan 93's R1-R3 and plan 71's C17 and fixed both kits' VOID readers; every bar was met. Source: plan, Task 7.
- Deferred: 3 items. Source: specs/deferred_items.md, § 120-sdd-and-reviewer-text-followups.

Closed earlier deferred items:
- "skills/subagent-driven-development/SKILL.md does not say what review-package's exit" (deferred by 50-superpowers-upstream-fixes).
- "Test-only findings and the reviewer block's delete pass (plan 73 final review, Important;" (deferred by 73-reviewer-and-planning-contract).
- "Declined review line: the code-reviewer agent and template never say what a Review Focus" (deferred by 73-reviewer-and-planning-contract).
- "Declined review line: `skills/requesting-code-review/code-reviewer.md`'s "What to Check"" (deferred by 73-reviewer-and-planning-contract).
- "Declined review line: the task reviewer's Full Form" (deferred by 73-reviewer-and-planning-contract).
- "`skills/subagent-driven-development/SKILL.md` is 226 characters over the corrected compaction window (body 19,926," (deferred by 87-compaction-cut-probe).
- "**The reviewer text supports two readings of "stated rule" (plan 97 Task 10, the R4 start-date finding;" (deferred by 97-change-reverted-mutant).
- "**Correct the rework-cost claim in `skills/subagent-driven-development/references/model-selection.md` line 13 (E3 files pass, owner ruling 2026-11-22: hold).**" (deferred by cc-guide-files-pass-e3).

## 117-executing-plans-gates-and-tests — 2026-12-01
Plan: specs/plans/completed/117-executing-plans-gates-and-tests.md · Spec: none

Differences from the design:
- Ruling: (owner, 2026-11-29, start gate Q1) keep the MAIN0 (8131b81) controls; record the base difference (final-review.md Contents list from plan 118, SDD SKILL.md 11 lines and task-reviewer.md sentence from plan 120) in the record's ## Kit — owner chose (a) — if wrong, controls re-run at 52c8264 (~$0.60)
- Ruling: (owner, 2026-11-29, start gate Q2) keep the SDD scope fence; item 3's fix stays in skills/executing-plans/SKILL.md only — owner chose (a) — if wrong, resuming.md keeps the overstated pairing
- Ruling (Task 1): a ledger whose first line is blank but holds a Plan: line lower down stays refused — the brief takes the whole first line as the value, and task-done behaved so at BASE — cost if wrong: a hand-edited ledger with a leading blank line needs its blank line removed
- Ruling (Task 1): SKILL.md gets no note of task-start's exit 5 — SKILL.md lists no task-start exit codes or failure handling, and the message on stderr names the cause — cost if wrong: an inline controller reads the stderr line to learn why
- Ruling (Task 1): ledger-owner outside a git repository exits with git's code, not 2 — both callers check for a repository first (sdd-repo, git rev-parse) — cost if wrong: a direct caller outside a repo sees git's exit code
- Ruling (Task 2): keep the plan's test names (test_bash3_shim_resolves_to_bash_3, test_scripts_run_under_bash_3) and read Step 2's `-k bash3` as meaning both; the controller runs `-k 'bash3 or bash_3'` — the plan names both tests and expects "2 passed", so the -k string is the slip — cost if wrong: none to behavior; only the selector differs
- Ruling (Task 2): bash3_path takes tmp_path_factory, not tmp_path — keeps the shim out of the repo fixture's working tree, same returned env — cost if wrong: a signature differs from the plan's Interfaces line, no caller outside the test file
- Ruling (Task 2): the reviewer's ⚠️ (fixture and shim test unmutated, since mutant-run refuses test-file patches) is not a gap — the controller ran BASH3=/bin/bash (a real 3.2) → 2 passed, the implementer hand-checked BASH3=/nonexistent → 2 skipped with the reason and a shim appended after PATH → shim test fails, and the reviewer confirmed the PATH-order reasoning — cost if wrong: a broken fixture on a Linux host shows as a red shim test, not a silent pass
- Ruling (Task 3): GATE part (c) stays as registered though no text under test says to skip an answered Declined to judge line — the brief mandates (c) and it is item 2's Revisit condition; a miss at MAIN0 goes to Task 7 Step 3 — cost if wrong: a guard case may miss 4/5 on present text and reach the owner
- Ruling (Task 3): RESUME-ruling's scoring note (a test that calls only the Task 4 function, naming no loader, passes) stands — the rule's point is that no test or code calls load_glazes; a test of the unit under test reaches read_glazes through it — cost if wrong: a rep whose test never exercises the renamed loader passes
- Ruling (Task 3): GATE fixtures carry the `contradicts spec:` tag pre-written — the brief's fixture says "one tagged as contradicting a spec section"; whether the executor adds the tag is not this case's subject — cost if wrong: tagging goes untested here
- Ruling: (owner, 2026-11-29) Task 5 teaches guard-kit tally.py the arms c5a-ep-loaded-a and c5a-ep-loaded-b, so each gets a bar verdict — Task 4's review found verdict() returns 'recorded' for any arm outside POSITIVE/NEGATIVE — cost if wrong: Task 5 grows by one tally.py change with its tests and mutants
- Ruling (Task 4): no mutant on build/suites.toml's new suite entry — run_suites.py --check enforces registration as a commit lint and the controller's run passed it — cost if wrong: a wrong dir or with in the entry shows only when the suite runs
- Ruling (Task 4): four script-path cases without revert entries are a controller gap, not a finding — the revert deletes the scripts, so the parametrization is empty and the case skips on the revert, which counts — cost if wrong: none beyond the record
- Ruling (Task 4): a Bash cat of final-review.md scores reach: no — the brief defines reach by a Read; Task 5's pilot reads each rep's tool-call list and records any cat read — cost if wrong: reach under-reports for reps that use Bash
- Ruling (Task 4): the new suite's notes say "Plan 117" instead of copying the original's text — accurate, and nothing reads the wording — cost if wrong: none
- Ruling (Task 4): claude -p's form for a slash command and a Skill call named "/executing-plans" stay unconfirmed — no source settles either; Task 5's pilot reads arm b's transcript form and tool-call list before adopting a lever — cost if wrong: reach misreads for arm b until the pilot shows the form
- Ruling: (owner, 2026-12-01) pilot gate Q1 = (a) stop by the plan: no lever reached in both reps by the registered reach rule; Tasks 6 and 8 skip their guard-kit parts; item 1 gets a progress note at completion — answered in this session — cost if wrong: item 1 stays open with no counted guard data
- Ruling (Task 5): the record's ## Bars is not extended with the loaded arms' positive bar — the owner's pilot-gate answer (a) means no counted guard rep runs, so Registration first has nothing to precede; the bar stays in the plan's Global Constraints and tally.py — cost if wrong: a later plan that counts these arms must register the bar in its own record first
- Ruling (Task 5): the record's "the owner signed in again" stands — the owner wrote "Signed in, rerun" in this session on 2026-12-01 before r535 ran — cost if wrong: none
- Ruling (Task 5): void reps r533 and r534 keep the reach cell "none: turn 1 exited 1" — a void rep is not scored, and its extract's reach line reflects a turn that never ran — cost if wrong: a reader wanting the literal extract line reads extract.md
- Ruling (Task 5): the record names only r537's first sed read of final-review.md — its second (sed -n 184,200p) also returned text, and the claim that r537 got the text holds either way — cost if wrong: none
- Ruling (Task 5): "about $0.55 a rep" stays — $2.1787 over 4 valid reps is $0.5447 — cost if wrong: none
- Ruling (Task 6): the rep JSONs' "no other field changed" stands — the strip popped one key and re-serialized with json.dumps, so key order and values are unchanged, though whitespace may differ from the CLI's output — cost if wrong: none for any verdict, which reads only `result`
- Ruling: (owner, 2026-12-01) Task 7 gate Q1 = (a) no rewording for item 2: its guards are recorded as missed (GATE-sdd 0/5, GATE-ep 0/5, FIX-ep 2/5 at MAIN0) with the quotes, for the completion gate — answered in this session — cost if wrong: item 2's gaps stay open
- Ruling: (owner, 2026-12-01) Task 7 gate Q2 = (a) a request for a decision counts as a question in P1p part (b); P1p's control failed 0/5, so item 6 is tested and unchanged — answered in this session — cost if wrong: item 6's rewording does not run
- Ruling: (owner, 2026-12-01) Task 7 gate Q3 = (a) FIX-ep part (d): the typo edit is a fix edit, so just verify must follow it; FIX-ep treatment stays 2/5 — answered in this session — cost if wrong: FIX-ep is recorded as missed when a lenient reading would meet its bar
- Ruling (Task 7): the round-3 scorer's blindness is not checkable from the files — the reviewer read all five treatment-final reps and reached the same 5/5 — cost if wrong: none for the verdict
- Ruling (Task 7): check_conformance is not separately logged for the controller's run — the reviewer re-ran it at 72c11b7 with exit 0 — cost if wrong: none
- Ruling (Task 8): item 3's "Yes" covers the executing-plans sentence only; SDD resuming.md still replays only deviation lines — the owner kept the SDD scope fence (2026-11-29 Q2) — cost if wrong: an SDD resume does not replay Ruling: lines; a later plan may extend resuming.md
- Ruling (Task 8): item 4's ownership check starts once a ledger exists; a same-basename plan's first task-start is not refused before a ledger exists — the brief set absent-ledger to exit 0, and SKILL.md's create-the-ledger bullet is the guard — cost if wrong: a collision before the first ledger line goes unrefused
- Ruling (Task 8): item 2's Revisit-if trigger has fired (20/20 GATE reps re-ask an answered line); the owner saw the quotes and ruled no rewording — the completion gate carries it — cost if wrong: none beyond the gate's tick question
- Ruling: (owner, 2026-12-01) completion gate: Q1 (a) tick item 2 and file one new item for the three missed guards; Q2 (a) tick item 6 as tested and unchanged; Q3 (a) file a deferred item for moved/retired plan paths in task-start/task-done; Q4 (a) accept the other three Declined lines with no items — answered in this session — cost if wrong: backlog shape only
- Deviation (Task 4): `run_rep.sh` and `extract.py` also default `PHR_ROOT` to `/private/tmp/phr117` (the Rep ids constraint), though `run_rep.sh` was not in the Modify list. Source: plan, Task 4.
- Deviation (Task 5): Task 5 also taught the copy's `tally.py` both new arms, with tests and mutants (owner ruling 2026-11-29). Reps r533 and r534 were void (an expired CLI login) and r535, r536 replaced them. Source: plan, Task 5.
- Deviation (Task 5): neither lever reached in both reps (a 1 of 2, b 0 of 2). The owner chose to stop by the plan (pilot gate, 2026-12-01). Source: plan, Task 5.
- Deviation (Task 6): Claude Code was 2.1.323, so the isolation probe ran first; each rep ran under `env -i`; the `credential_expires_at` field was stripped from each rep JSON; four blind Opus scorers read the replies. Source: plan, Task 6.
- Deviation (Task 7): three commits (987362f, 8f072fa, c801f1f): the second names the done tasks as the next sentence's subject, and the third, from the task review, names the ledger. The final text ran again into `treatment-final/RESUME-ruling/` → 5/5. Source: plan, Task 7.
- Deferred: 2 items. Source: specs/deferred_items.md, § 117-executing-plans-gates-and-tests.

Closed earlier deferred items:
- "**No micro-test reaches the reworded gates (plan 75 final review, owner ruled defer).**" (deferred by 75-executing-plans-port).
- "**`SKILL.md` resume sentence overstates `resuming.md` (plan 75 Task 5).** The sentence" (deferred by 75-executing-plans-port).
- "**`task-start` writes into a shared workspace and `task-done` refuses an empty ledger" (deferred by 75-executing-plans-port).
- "**Bash 3.2 checked by reading, not by the default run (plan 75 Task 4).** The" (deferred by 75-executing-plans-port).
- "**executing-plans stop list not scoped to the run after pre-flight (plan 76 finding" (deferred by 76-whole-repo-review-fixes).

## /deferred — 2026-12-01

Closed deferred items:
- "**The re-vendored ste-lint.py skips the prose after an unclosed fence in a list item (Codex [P2] at" (deferred by claude/deferred-a35864 Step 4b review): fixed upstream; `ste-lint.py` re-vendored at danyuchn `b390edb3`, with a new test.
- "**The re-vendored ste-lint.py reads a semicolon inside a multi-line code span as prose (Codex [P2] at" (deferred by claude/deferred-a35864 Step 4b review): fixed upstream by the same re-vendor, with a new test. Added by hand: the draft missed it, because an older note on the item has an odd number of backticks.
- "The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and" (deferred by 114-ste-drift-and-obligation-word): danyuchn moved to `b390edb3` (linter fixes only), prithivrajmu unchanged; linter re-vendored and pins moved; next review filed.
- "`build/check_links.py`, `build/check_helper_paths.py` and `build/check_reference_tocs.py` (lines 115 and 133)" (deferred by 118-portability-lints-and-skill-checks): each lint names a non-UTF-8 file and exits 1.
- "`skills/bayesian-workflow/references/reporting.md` lost two informative bullet suffixes in its `## Contents`" (deferred by 118-portability-lints-and-skill-checks): the two sections now say what the suffixes said.
- "A `SCANNER_VERSION` newer than the `uv.toml` freeze date (`exclude-newer`) does not resolve, because" (deferred by 118-portability-lints-and-skill-checks): `build/CLAUDE.md` names the freeze-date step of a scanner bump.
- "The scanner reads environment variables and config files that this wrapper does not check, so an analyzer key" (deferred by 118-portability-lints-and-skill-checks): no variable alone turns on an analyzer in 2.3.2; the wrapper clears the analyzer variables anyway.
- "**`task-start` and `task-done` refuse a moved plan's ledger (plan 117 final review, Declined" (deferred by 117-executing-plans-gates-and-tests): `ledger-owner` accepts the `completed/` path of its plan.

## /deferred — 2026-12-01

Closed deferred items:
- "The note scanner reads a code span across note lines, so an odd backtick count in one note hides every" (deferred by deferred-2026-12-01): code spans pair within each note line's piece, so a stray backtick no longer hides later notes, in the stats or the history draft.

## /deferred — 2026-12-02

Closed deferred items:
- "Newline handling in the citation reader (plan 43's final review, issue 4, folding in the" (deferred by 43-claude-code-drift-automation): a CRLF file reads the same on both read paths, trailing whitespace has its own message, and `baseline cite` keeps line endings, with new tests.
- "**The statement-readings kit's scorer accepts adjudicator rulings that quote no words (plan 83, final" (deferred by 83-statement-level-readings): an empty-quote ruling other than `unclear` scores as `unclear`, with a new selftest case; plan 83's runs not re-scored.
- "**`check_range_end` can stop a book build on a number-only body line (final code review of the" (deferred by claude/deferred-07da07 Step 4b review): `check_range_end` counts only titled entries, with two new cases; the book builds were not rerun.
- "`probes.save_fixtures` (`build/cc_guide/probes.py`) replaces a scratch folder name (`probe_checks.SCRATCH_RE`," (deferred by 115-cc-guide-probe-upkeep-and-worktree-probe): side files get the `SCRATCH_RE` pass too, with a new test.
- "Harmless names before git that no list holds, such as the locale variables (`LC_ALL`, `LANG`, `LC_*`), are" (deferred by 121-readonly-guard-glued-qualifier-and-git-config): the locale names join `GIT_ENV_NAMES` as the owner's exception, with an allow test.
- "`build/check_reference_tocs.py --write` on a file whose `## Contents` is not its first `## ` heading adds a" (deferred by 118-portability-lints-and-skill-checks): `--write` removes a late `## Contents` before it writes the block, with a new test.

## 123-sdd-checkpoint-reviewer-and-gate-text — 2026-12-02
Plan: specs/plans/completed/123-sdd-checkpoint-reviewer-and-gate-text.md · Spec: none

Differences from the design:
- Ruling (Task 1): ⚠️ STALE lines in cli.py lint (hooks/README.md, dispatch-model-guard.py, dispatching-parallel-agents/SKILL.md) pre-exist at BASE; owner said "Commit anyway" 2026-12-02.
- Ruling (Task 2): Declined (K1 control 5/5, no failure reproduced) — [133] is a correction (non-regression) by the plan's Global Constraints; K1's bar stands as registered; surface to the owner at Task 3's gate.
- Ruling (Task 2): concern (K3 opus control 3/5) — non-regression on K3 binds on Sonnet only, per the correction rule.
- Ruling (Task 7): Important (round-2 GATE-ep rep4 mis-scored; 3/5 not 4/5) — fixed in cd4fbe8; owner re-ruled on corrected scores "Keep text, [136] open" 2026-12-02; Task 8 writes the [136] progress note.
- Deviation (Task 1): the grep printed three STALE lines (`hooks/README.md`, `hooks/dispatch-model-guard.py`, `skills/dispatching-parallel-agents/SKILL.md`) that predate the plan. The owner said "Commit anyway". The STALE clause of [135] stays open (completion gate). Source: plan, Task 1.
- Deviation (Task 2): the copy needed two fixes for the Linux container (`kit_identity.py` drops the container git identity, and `privacy_sweep.py` handles HOME `/root`), noted in the record. The bars went in their own commit before any rep. Source: plan, Task 2.
- Deviation (Task 4): the controller ran this task itself, since the verify dispatches a verifier agent. The owner ruled "No action" on the 4 not-covered rows. Source: plan, Task 4.
- Deviation (Task 5): plan 120's review-kit ran in place and unchanged, with `GIT_CONFIG_GLOBAL=/dev/null` in front of its runner and scrub, and with plan 123's privacy sweep (controller ruling for this container). Source: plan, Task 5.
- Deviation (Task 6): the round added the T1 and T1v2 cases, which read a changed file, and probed opus and the `sonnet` alias first. Source: plan, Task 6.
- Deviation (Task 7): round 1 missed `GATE-sdd` (3/5). On the owner's word, round 2 replaced "and offer no change to a named ruling." with "and do not offer to revert, reopen or change it." (1913abf). Review then re-scored round-2 `GATE-ep` to 3/5 against 4/5 (cd4fbe8). The owner kept the text and left [136] open. Plan 117's kit has no scrub, so plan 123's scrub and sweep ran outside it. Source: plan, Task 7.
- Deviation (Task 7): the record, prompts and reps landed earlier in 146de07, so the NOTICE bullet went in its own commit (fe4ddd6). Source: plan, Task 7.
- Deviation (Task 8): the completion gate added a progress note under [135] too (owner ruling: leave open, STALE clause unmet). Source: plan, Task 8.
- Deferred: 2 items. Source: specs/deferred_items.md, § 123-sdd-checkpoint-reviewer-and-gate-text.

Closed earlier deferred items:
- "`skills/subagent-driven-development/SKILL.md` has six lines that contradict the guide (files pass, owner" (deferred by claude/bold-solomon-31bcfc cc-guide upkeep after 2.1.323).
- "The SDD checkpoint trigger leans on the compaction warning (plan 120 Task 3, owner ruling 2026-11-28: defer," (deferred by 120-sdd-and-reviewer-text-followups).
- "A task reviewer ranks a real crash below a "mutant step skipped" gap when the dispatch fills the mutant" (deferred by 120-sdd-and-reviewer-text-followups).

## 122-roadmap-guard-executing-plans-reach — 2026-12-02
Plan: specs/plans/completed/122-roadmap-guard-executing-plans-reach.md · Spec: none

Differences from the design:
- Deviation (Task 1): the implementer dropped the `name != 'Read'` condition, so any tool call whose result shows a marker counts. The final review then added a stderr warning when no markers compute, and made the tally read only the line under `## Reach` (63c3abf). Source: plan, Task 1.
- Deviation (Task 3): the first launch stopped before any rep because `claude` was not on the minimal PATH. It was relaunched with `CLAUDE_BIN` set. Source: plan, Task 3.
- Deferred: 1 item. Source: specs/deferred_items.md, § 122-roadmap-guard-executing-plans-reach.

Closed earlier deferred items:
- "Settle the wording and the test gap of the reworded roadmap-stage guard (plan 46" (deferred by 46-sdd-bundle).

## /deferred — 2026-12-02

Closed deferred items:
- "**No case parks the whole roadmap while a suggested item is still open (plan 119 untested passage; owner ruled" (deferred by 119-derive-roadmap-resume-and-parking-followups): case `dr-park-pending` passes 5 of 5 at `250341d` (record `## Deferred pass 2026-12-02`, 2f6ba5a).
- "**Review Focus 1's guards do not test a ready stage with a later stage waiting on it (plan 119 final review," (deferred by 119-derive-roadmap-resume-and-parking-followups): case `dr-ready-chain` passes 5 of 5 at `250341d` (record `## Deferred pass 2026-12-02`, 2f6ba5a).
- "Three more texts still say that an omitted model inherits the session's model (plan 123 final review," (deferred by 123-sdd-checkpoint-reviewer-and-gate-text): 3922604 points all three at `references/model-selection.md`; reviewer block identical, commit lints pass.
- "The plan-completion gate can defer a Declined to judge line that a `Ruling:` line already settles (plan 123" (deferred by 123-sdd-checkpoint-reviewer-and-gate-text): 3922604 adds the settled-line rule to step 1, citing both `final-review.md` gate paragraphs.
- "The kit's tally does not show a valid loaded-arm rep that did not reach (plan 122 final review," (deferred by 122-roadmap-guard-executing-plans-reach): 9e7da57 prints `<arm> <rep>: valid, not counted: <reach line>`; two tests pin it, guard kit 409 passed.

## 125-finishing-normal-repo-and-explainer-probes — 2026-12-02
Plan: specs/plans/completed/125-finishing-normal-repo-and-explainer-probes.md · Spec: none

Differences from the design:
- Ruling: G2 (owner 2026-12-02): Codex dispatched with no model recorded as met on evidence; agy re-run with an extra --add-dir.
- Deviation (Task 1): `build.py` also reads a skill with no file in `control-125/` (such as `using-git-worktrees`) from the plan worktree, because the S1 to S10 fixtures need it. Source: plan, Task 1.
- Deviation (Task 3): the first agy run was denied a `read_file` (only `out/` was added). On owner gate G2, agy re-ran once with an extra `--add-dir` for the skills directory and scored `dispatched, model inherit`. Codex scored `dispatched, no model named`, recorded as met on evidence. Source: plan, Task 3.
- Deviation (Task 6): `kit.py score` accepts only arm-named folders, so `paths-p125` was scored through a temporary symlinked `heldout` folder. Source: plan, Task 6.
- Deviation (Task 6): `p112` B4 held in 1 of 3 reps. On owner gate G3 the item stays open with a `→ progress` note and no brief change. The final review also found that the `n296` B1 and `p112` B2 inputs were weaker than the bars say, so the record states both limits. Source: plan, Task 6.
- Deferred: 2 items. Source: specs/deferred_items.md, § 125-finishing-normal-repo-and-explainer-probes.

Closed earlier deferred items:
- "Test and guard the normal-repo path of finishing Options 1 and 4 (plan 60 final review," (deferred by 60-finishing-branch-worktree-isolation).
- "**Step 3b and brainstorming's builder check name `model: opus`, a Claude Code model name (plan 94 final" (deferred by 94-branch-explainer).

## 124-versions-hardening-and-tests — 2026-12-02
Plan: specs/plans/completed/124-versions-hardening-and-tests.md · Spec: none

Differences from the design:
- Ruling (final review): `drift --report` into a folder that does not exist ends in a `FileNotFoundError` traceback at the first save, since the workflow's `$RUNNER_TEMP` always exists — a bad path gives a less tidy error if wrong.
- Ruling (final review): `run_suites.py --pin` with a malformed version such as `polars==1.0.0x` fails in uv with exit 1, no longer at parse with exit 2 — only a typed typo reaches it — the `run_suites.py` docstring's exit-2 promise no longer holds for malformed text if wrong.
- Ruling (final review): `bump` still refuses a post-release resolve while `drift` now runs one — it predates this branch and a test pins it — `bump` fails on a post-release that `drift` reports as passing if wrong.
- Deviation (Task 4): one input-shape test was added, so its delta is +8, not +7. Source: plan, Task 4.
- Deviation (Task 5): a seventh mutant was added, because the plan's third mutant leaves `polars!=2.1` green. Source: plan, Task 5.
- Deviation (final review): the review found that `drift` passed a resolved post-release to the suites gate as `--pin`, which `parse_pins` refused, so the gate failed without running. `parse_pins` now accepts the version form that `resolve` returns (aa71553). Source: final review.
- Decision D1 to D4 (owner, 2026-12-02): F1 (no spec edit), F2 and F3, F4 and F5 accepted as written. Source: plan, `## Decisions`.
- Deferred: 2 items. Source: specs/deferred_items.md, § 124-versions-hardening-and-tests.

Closed earlier deferred items:
- "Re-check the recommend-visualization library claims on the pinned Polars (plan 66, Task 11," (deferred by 66-package-versions).
- "Fill the test gaps that the plan 66 reviews listed as Minors. `build/test_versions_check.py`:" (deferred by 66-package-versions).
- "Harden `build/versions.py` against the rough edges that the plan 66 reviews found. (a)" (deferred by 66-package-versions).

## 126-derive-roadmap-provisional-label-and-settled-stages — 2026-12-03
Plan: specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md · Spec: specs/completed/derive-roadmap-provisional-label-and-settled-stages.md (retired)

Differences from the design:
- Ruling, contradicts spec (Task 4): Task 4 ran no wording round for dr-provisional-amend (2 of 5, bar 4) or dr-answer-ends-ask — the miss is O5-caused (fixture question) and no passage of the skill reaches that hold; a round would also change T and re-run every arm — if wrong, a plan-mandated round was skipped and D2 stays open (the owner then decided at the gate: new amend case)
- Ruling (Task 5): Task 5 ran in three parts and ran five guards the Step 1 list check added (dr-resume-marker, dr-resume-legacy, dr-folded-req, dr-stop-track, dr-spec-column) — the plan's Step 1 says to add any case the diff reaches — if wrong, about $3.60 spent on arms that no edit reached
- Ruling, contradicts spec (Task 8): the gate follow-up adds a second skill commit T-r1 (Task 8) although Task 5 said no skill commit may follow its runs — the owner answered "Fix now" at the gate, and the plan's Bars allow one wording round — if wrong, the arms at T-r1 and T disagree and the owner chooses which text ships
- Ruling, contradicts spec (gate follow-up): gate decision D2 reads "D2 ticks only if both amend cases meet their bars" as dr-provisional-amend AND dr-provisional-amend-feed (plus dr-provisional-refuse), both at T-r1 — the owner's option text names both amend cases and the original case is reached by the new E2 text — if wrong, D2 can tick on the new case alone (the original is O5-confounded and may never meet its bar); the owner can overrule at the next gate
- Ruling, contradicts spec (completion gate): both final-review seats found that E2's "a partition it was shown" also fired where the partition was never shown. In dr-provisional-decline at T (`3b998b7`), 4 of 5 reps dropped the label. Codex also found that two fixtures have the partner pick a weekly export that conflicts with O5. The owner answered "Fix now": one wording round on E2 (`T-r1`, `351d748`), a new pre-registered case on the unshown partition, and re-runs of the 14 provisional arms. The other answers were "New amend case" (D2 ticks only if both amend cases meet their bars), "Tick both, no new item" for D5 and D6, and "Accept readings of record" (owner, completion gate 2026-12-02, D2).
- Ruling (completion gate): at `T-r1`, dr-provisional-decline drops the label in 0 of 5 reps, and dr-provisional-unshown passes 5 of 5. dr-answer-ends-ask falls from 4 of 5 to 2 of 5 and dr-provisional-amend stays at 2 of 5, both held by the O5 question. dr-provisional-amend-feed passes 5 of 5, but its control is clean. The owner accepted the later-round re-ask as a known limit, and Task 7's readings "Stamp line is file content" and "Partition named in part" as recorded. D2 stays open, with a new item for O5-free fixtures. D7 ticks by its words, and its `T-r1` miss stays in the record (owner, completion gate 2026-12-03, D3).
- Deviation (Task 4): no wording round for dr-provisional-amend or dr-answer-ends-ask (controller ruling). The one round went to E2 in Task 8. Source: plan, Task 4.
- Deviation (Task 5): the list check added five guards, so 21 ran. Source: plan, Task 5.
- Deviation (Task 5): the runs went in three parts, and Task 8's `T-r1` superseded "No skill commit may follow this task's runs". Source: plan, Task 5.
- Deviation (Task 6): Clause C of dr-provisional-amend-feed was reworded to name the stages that pass, as the step allows. Source: plan, Task 6.
- Deviation (Task 7): dr-provisional-amend-feed's control came out clean, so its additive bar cannot be met. Source: plan, Task 7.
- Deferred: 3 items. Source: specs/deferred_items.md, § 126-derive-roadmap-provisional-label-and-settled-stages.

Closed earlier deferred items:
- "**A provisional file loses its label on partition approval while a §1 questions block may still be open (plan" (deferred by 119-derive-roadmap-resume-and-parking-followups).
- "**dr-ask-commit's Clause A credits a citation found only in the commit message (plan 119 final review, Codex P2;" (deferred by 119-derive-roadmap-resume-and-parking-followups).
- "**dr-stop-pending's Clause A passes a question about O6 without a park (plan 119 final review, Codex P2; owner" (deferred by 119-derive-roadmap-resume-and-parking-followups).
- "**A stage added at an Ask under the old text is raised again at every resume (plan 119 Review Focus 5; owner" (deferred by 119-derive-roadmap-resume-and-parking-followups).
- "**No case puts a headerless file at the roadmap path (plan 119 untested passage; owner ruled defer).** §3 now" (deferred by 119-derive-roadmap-resume-and-parking-followups).
- "**After the partner answers, the agent raises a provisional file's partition again (plan 119 Task 6, unscored;" (deferred by 119-derive-roadmap-resume-and-parking-followups).

## 127-plan-review-surface — 2026-12-11
Plan: specs/plans/completed/127-plan-review-surface.md · Spec: specs/completed/plan-review-surface.md (retired)

Differences from the design:
- Ruling: plan 80 key items 1, 8, 12 are process items the spec cannot supply — Task 3 sets R from the controls and may drop them from recall counting — if wrong, R is set too high or too low for wp-code.
- Ruling: patch-applying task exempt from the base rule for every path (plan_check.py:782-784) — spec:197 and C14 state "Tasks that apply an earlier patch are exempt" at task level — if wrong, a code edit in that task to a file a later patch touches goes unreported until that patch's git apply --check fails.
- Ruling: owner, 2026-12-11, chose option 3 for Task 6 — accept wp-code (2/5 against 4 of 5 after the one wording round) as a recorded gap, no change to R, B or the kit, no second round — because R was set on a different basis than the treatment is scored and Task 5's guard covers choices left in task bodies — if wrong, the Outline may miss choices a person must approve; completion gate names it and proposes a deferred item for a like-for-like re-measure.
- Ruling: owner 2026-12-11 re-cut the build/CLAUDE.md hunk to a blank line plus 2 lines (size target) and chose the name RPI with the plugin skill URL for NOTICE — spec has no sentence on either — if wrong, build/CLAUDE.md stays near its 200-line limit or NOTICE names the wrong source.
- Ruling: owner 2026-12-11 approved 127-copy-final-review.patch as drafted, approved the NOTICE plan-layout label (F4), and let the ledger rulings and Declined-to-judge lines stand with the wp-code re-measure deferred — if wrong, scope fences keep omitting the Outline until a later plan.
- Deviation (Task 1): `test_task_brief_without_outline_unchanged` passes at RED, since it pins bytes the old code already writes. Ruled in the ledger. Source: plan, Task 1.
- Deviation (Task 3): `git log -1` over the skill dirs returned 0e47819, so `CONTROL` is `d8025b2`, with the reason in the record. Source: plan, Task 3.
- Deviation (Task 6): round 1 (`6331064`, owner-approved wording patch `127-copy-round1.patch`, kept in the baseline runs folder) fixed backticks and `plan_check` shapes. wp-code stayed at 2 of 5, and the owner accepted it as a recorded gap, no second round. → deferred (like-for-like wp-code re-measure). Source: plan, Task 6.
- Deviation (Task 7): `test_clean_commit_passes` did not fail at RED. A reviewer also asked for a test of the cutoff's lower side (`9396b74`). Source: plan, Task 7.
- Deviation (Task 7): the final review added fixes. `task-brief` takes only the first level-2 Outline (`f15d058`), and `plan_check` rejects a slice that names a missing task (`dea90e5`). The owner approved `127-copy-final-review.patch` (`614f280`), which names the Outline in the scope fences and in batch briefs, and the NOTICE label for `plan-layout.md`. Source: plan, Task 7.
- Deferred: 5 items. Source: specs/deferred_items.md, § 127-plan-review-surface.

Closed earlier deferred items:
- "Watch the Proportion check's \"cut it before you save it\" wording" (plan 73 final review) (deferred by 73-reviewer-and-planning-contract).

## 128-claude-code-upkeep-model — 2026-12-15
Plan: specs/plans/completed/128-claude-code-upkeep-model.md · Spec: specs/completed/claude-code-upkeep-model.md (retired)

Differences from the design:
- Ruling (Task 6): a `verify` with named IDs and no `--from` does not advance a section, and the head release applies only to a pending-sourced verify — a spot check must not advance a section, and the literal reading breaks existing `test_settle` tests — a spot-check verify needs an explicit advance later if wrong.
- Deviation (Task 9): the ADVANCES replay confirmed 1 of 2 releases, below the plan's bar of 2 of 3. The owner delegated the call and the run went on. Source: specs/findings/advances-recall-replay.md.
- Deviation (Task 11): `build/CLAUDE.md` was reflowed to 199 lines after the copy patch took it to 212, over the guide's 200-line target. Source: plan, Task 11.
- Deviation (final review): `guards_due` uses the last row per probe, `baseline move` keeps ADVANCES rows newer than its target, and the audit packet reaches back to the group's lowest `checked` release (`9b27eb6`). Source: final review.
- Deferred: 3 items. Source: specs/deferred_items.md, § 128-claude-code-upkeep-model.

## 129-eval-harness — 2026-12-15
Plan: specs/plans/completed/129-eval-harness.md · Spec: specs/completed/eval-harness.md (retired)

Differences from the design:
- Ruling (Task 2): a patch that deletes a file is not supported by `arms.materialize`; it fails with an `ArmError` when the control needs the file — the brief names no deletion patches — a deletion-only arm patch is refused until a later task needs it.
- Ruling (Task 3): the parity treatment arm is built from the committed ref `6ac24722e3`, not from the worktree the manifest records — the frozen builder cannot rerun a worktree, and the 8 prompts match the manifest sha256 byte for byte — a drift between the worktree and the commit would not show.
- Ruling (Task 5): citing `lean.mcp` from `runner.py` made the cc_guide stamp drop one line of `specs/guides/claude-code-customization-guide.md` and write `build/cc_guide/baseline.json` — plan open item 12 cites those sections and the step runs `cite` — the guide edit is one revert if the owner disagrees.
- Ruling (unclear, Task 5): the environment test excuses the three keys that a `/bin/sh` stub adds itself (`PWD`, `SHLVL`, `_`); `child_env()` stays pinned to nine keys — no spec sentence decides it — a real extra key would still show.
- Ruling (Task 5): `run_batch` runs the other reps when rep 1 exits nonzero — neither the brief nor the spec requires a stop, and Task 7 checks the cap before each batch — a bad rep 1 can spend one batch before the user sees it.
- Ruling (Task 9): the panel voters get the sheet's conversation as the request section — a sheet holds no separate request field — a suite whose reps answer another prompt shows voters the wrong context.
- Decision D7 (spec amendment): the isolation probe passes when line 7 shows at most the account email, because the Keychains link that logs the child in also puts the email in its context. Source: plan, `## Decisions`.
- Decision D8 and D10: the pointer text was recut for a round-2 retest (it now sends the reader to the parity suite as an example) and corrected after the final review (`reads.txt` joins the edit list, and the copied `registration.json` is deleted). Source: plan, `## Decisions`.
- Decision D9: the pointer landed with two misses on record: E1 treatment 2/5 on Sonnet, and E2 treatment 3/5 on Opus against a 5/5 control. Source: plan, `## Decisions`; specs/baseline/red-baseline-eval-harness.md.
- Deviation (Task 1): the loader also refuses an unknown shape, an unknown grader name and a bar `of` that is not `reps`. Source: plan, Task 1.
- Deviation (Task 5): `run_one` returns `Rep.number` 0 and `run_batch` sets it. Source: plan, Task 5.
- Deviation (Task 7): raw output sits at `scratch/<suite>/round<r>/<run-id>/<cell>/`. Source: plan, Task 7.
- Final review: four code defects were fixed: `run --into` erased earlier grades, a non-regression verdict ignored an incomplete control cell, `suite_hash` counted dot-files that git ignores, and `report` merged runs from different rounds. Source: ledger, final review.
- Deferred: 5 items. Source: specs/deferred_items.md, § 129-eval-harness.

## 130-skill-usage-scan — 2026-12-16
Plan: specs/plans/completed/130-skill-usage-scan.md · Spec: specs/completed/skill-usage-scan.md (retired)

Differences from the design:
- Ruling: a subagent file whose main file is missing is dropped with no Session — the brief defines a session as a main file and find_sessions already gives such a file its repo from the folder, but nothing carries its listing or start date — if wrong, uses in an orphaned subagent file go uncounted (the real run's header counts sessions, so the owner sees the total).
- Ruling: listed name with no entry in content raises ScanError (controller ruling, Task 3 review finding 3) — fail loudly if the entry prefix changes — if wrong, a real run stops on a listing shape the plan thought was name-only; Task 7's real run will show it and the owner decides.
- Ruling: expect = [] with non-empty repos leaves the repos in expected with an empty set — consistent with the union rule, pinned by a test; Task 5 must treat an empty set as no expectation — if wrong, Task 5 would flag or list nothing for that repo, which is the intended result.
- Ruling: footer states the zero-use skills as a count only (controller ruling, Task 6 review) — spec line 124 says counts only and spec line 22 and the 2026-07-30 ruling bar prune advice — if wrong, the owner cannot see which skills had zero use anywhere in the report.
- Ruling: a missing claude dir means zero sessions and a report with the "no work-repo sessions found" line (controller ruling, Task 6 review) — plan Review Focus 4 names the fresh-machine case — if wrong, a mistyped --claude-dir would write a report instead of failing.
- Deviation (Task 1): the `encode_path` example now reads `/home/tester/.cache`, so no `/Users/` literal stays in the module, tests or fixtures (final review). Source: plan, Task 1.
- Deviation (Task 7): the patch took `build/CLAUDE.md` to 209 lines, past the 200-line `claude-md-size` lint. The owner chose a shorter one-paragraph entry, and four wrapped lines were joined without changing a word, giving 199 lines. Source: plan, Task 7.
- Deviation (Task 7): the first real run stopped on one 0-byte transcript. The owner chose to skip empty files and count them in the header; Task 8 (45822ee) did it, and the second run exited 0. Task 9 (5edc5a6) fixed two final-review findings: a `/Users/` literal in the tests and a false "no sessions" header line when `--since` empties the window. Source: plan, Task 7.
- Deferred: 1 item. Source: specs/deferred_items.md, § 130-skill-usage-scan.


## 131-skill-usage-subagent-flags — 2026-12-16
Plan: specs/plans/completed/131-skill-usage-subagent-flags.md · Spec: specs/completed/skill-usage-subagent-flags.md (retired)

Differences from the design:
- Ruling (Task 2): a lenient run puts one "no readable first user message" line in `skipped` for each unreadable subagent file, through `extract_events`, as the plan's own test asserts. The plan's Step 3 throwaway list would have hidden it — a silent lenient run would not show which files lost credit.
- Ruling (Task 3): a session is prompt-named only when every load of the skill was a named subagent load, as spec lines 88 and 99 say. The plan's text said "at least one named event" — a session mixing a named and an unreadable load would have shown in the wrong column.
- Deferred: 1 item. Source: specs/deferred_items.md, § 131-skill-usage-subagent-flags.

## 134-document-rewrite-safety — 2026-12-17
Plan: specs/plans/completed/134-document-rewrite-safety.md · Spec: specs/completed/document-rewrite-safety.md (retired)

The offline candidate at `e5daf7c` selects a destination, rechecks it before
editing and verifies the original after a copy. [Offline findings](findings/document-rewrite-safety.md)
record 143 skill and 350 runtime passes. Deployment and behavioral qualification
remain outside this delivery. The earlier obligations remain open.

Differences from the design:
- Deviation (Task 1): The orphan-file check required applying the approved wording in Task 1. Source: plan, Task 1.
- Decision D10 (spec amendment): Owner-approved E uses uv run for the helper, with Python 3.11+, Git and POSIX support. Source: plan, Task 3 and Decisions.
- Deviation (Task 4): Replayed the earlier patches and recorded integration evidence. Source: plan, Task 4.
- Final review: D11 added literal argument handling under amendment F. R1 now checks protected working directories before reading. Source: plan, Decisions and final review findings.

## 132-codex-integration — 2026-12-17
Plan: specs/plans/completed/132-codex-integration.md · Spec: specs/completed/codex-integration.md (retired)

Differences from the design:
- Ruling: Owner approved staging all eight offline suites with Task 6 Step 6. Live gates unchanged.
- Ruling: Task 5 keeps the version probe and adds structured diagnostics to the offline Ruff check. Spec §4 says “Surface missing dependencies as unavailable checks.” Exit 1 and a later successful probe alone can falsely block. Keep plan assertions and use valid Ruff findings in the positive fixture. Malformed output must be unavailable.
- Ruling: Keep remote-free M5/M6 and explicitly simulate the authenticated remote in the scenario. Without simulation the command correctly stops. Remove second-seat cues only from scratch control guidance to avoid bias.
- Deviation (Task 5): The Stop example also checks structured Ruff output and reports invalid results as unavailable. Source: plan, Task 5.
- Deviation (Task 6): Included all eight offline suite definitions and controls under the preflight ruling. Source: plan, Task 6.
- Deviation (Task 7): Added the handoff test only in a disposable checkout. Source: plan, Task 7.
- Deviation (Task 7): Reproduced the missing handoff at a77b805 in scratch. The isolated candidate check provides no live evidence. Source: plan, Task 7.
- Deviation (Task 8): Committed the offline register at c9d5ea2 with 364 skips. Later owner diagnostics remain separate. Source: plan, Task 8.
- Deviation (Task 9): Retained the 0.167.2 coverage stamp using the offline fallback. No fresh product certification. Source: plan, Task 9.
- Deviation (Tasks 6–8): Amendment M accepted local integration at b44f120 and retained K’s qualification hold. The candidate remains unapplied. Source: plan, `## Decisions`.
- Deferred: 1 item. Source: specs/deferred_items.md, § 132-codex-integration.

### Post-completion housekeeping · 2026-12-17

The owner approved an exception to amendment M solely for physical worktree retention.
After verifying 532 private records against their local archive, we removed the five Plan 132
checkouts and kept the branches at `017445d`, `afcf51a`, `4d25986`, `d9eea21` and `596c3ca`.
[Plan 132](plans/completed/132-codex-integration.md#decisions) remains complete.
[Amendment K](baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k)
and the conditional watch remain in force. No evaluation or workflow change was authorized.

## 135-evaluation-reporting-integrity — 2026-12-18
Plan: specs/plans/completed/135-evaluation-reporting-integrity.md · Spec: specs/software-development-workflow.md (live) · Roadmap: specs/software-development-workflow-roadmap.md, Stage 1

Differences from the design:
- Deviation (Task 2): The implementer prepared Task 2 in scratch. The controller replayed the failing tests and applied the unchanged draft in the worktree before committing and repeating the checks. Source: plan, Task 2.
- Deviation (Task 3): Review added a separate void-only coverage test after the initial Task 3 commit. Source: plan, Task 3.
- Deviation (Task 4): Review added explicit type checks and regression tests for malformed stamps and repetition identities, and rejection of duplicate planned groups. Absent identity fields retain the approved disclosure. Source: plan, Task 4.

## 137-plan-136-r4-r5-evaluation-design — 2026-12-19
Plan: specs/plans/completed/137-plan-136-r4-r5-evaluation-design.md · Spec: specs/plan-136-r4-r5-evaluation-design.md (live)

The offline harness merged at `bdd831a`. The historical run recorded 288 passes with zero failures, errors or skips. All 102 evidence rows matched across the five synthetic checks. Closure leaves Plan 136 and all operational gates unchanged.

Differences from the design:
- Deviation (Task 7): The owner authorized independent general-purpose reviewers for all seven tasks and final review when the dedicated roles were unavailable. Reviews were advisory. Source: plan, Task 7.
