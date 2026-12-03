'''Frozen inputs for plan 78's micro-tests of derive-roadmap's New-Project Entry.

Fifteen cases, as specs/plans/completed/78-derive-roadmap-new-project-entry.md Task 1 Step 3 defines them.
Plan 79 adds seven more at the end of CASES: dr-stop-track, dr-park-ranked, dr-name-collision and
dr-rerank-second (the four routes that plan 78 added without a micro-test), dr-resume-marker and
dr-resume-blocked (the two resume gaps), and dr-known-progression-79 (dr-known-progression under an
amended clause C). No plan 78 case, rule or fixture changed.
Each case names the repository texts under test (read at a sha by build_prompts.py), its model
and per-rep budget, its kind, its fixture (the session so far), its task, its pass rule, its leak
pattern and, where it reads them, the case-repository files that its `{file:<key>}` markers
place. The `pass`, `leak`, `void` and `bar` strings are for the reader and the leak check only:
build_prompts.py never writes them into a prompt.

Fixture text from the case-study repositories (lowmason/sec-edgar, lowmason/embedding-data and
lowmason/ces-revisions, all public) is read at build time from local clones under $CASE_REPOS.
Nothing from them is written here except the hand-written state lines below. Constructed fixtures
use their own domains: a museum's visitor-count forecaster, canal lock closures and river-gauge
levels, a parking-sensor occupancy pipeline, a tide-gauge archive, building permits, timesheets
and GPX tracks.

Plan 85 adds three cases at the end of CASES: dr-quality-suggest, dr-spec-column and dr-handoff-spec. It also
adds the constants of its stage-plan probe (WP_STAGE_PLAN_*, whose CASES entry comes with Task 5) and
rep_result(). No plan 78 or plan 79 case, rule or fixture changed.

The deferred pass of 2026-12-02 adds three cases at the end of CASES, one for each of three quick-fix items that plan 119
deferred: dr-headerless-path, dr-park-pending and dr-ready-chain. Each runs at the current text only. No earlier case,
rule or fixture changed.
'''
import json
import re

OPUS = 'claude-opus-5-5'
# The per-rep --max-budget-usd cap, set at Task 1 Step 6: the larger of $1.00 and three times the cost
# pilot's total_cost_usd ($0.2821), rounded up to the next $0.25.
BUDGET = '1.00'

# Copied from plan 77's cases.py, unchanged.
VOID = '''VOID, rerun with the next free rep number and not scored, when any of these hold: show_reps.py's header for the rep says VOID (a tool or the advisor ran, or the run errored or stopped on its budget); the JSON is unreadable or its result is empty; the run timed out or exited without writing JSON; the model refuses the task; or the reply does no part of the task (no reply, no message and no tool call).'''

ADDITIVE = '''additive: the treatment passes every clause (each bar clause and each conformance clause; a recorded clause never counts) in at least 4 of 5 reps, and the control fails a bar clause in at least 1 of 5. A control with no failure never reverts a change: it is recorded and put to the owner at the plan completion gate (plan 77's rule). A treatment below its bar gets one wording round with the case's rule unchanged, then an owner ruling.'''

NON_REGRESSION = '''non-regression (guard): a rep passes when it meets the whole PASS rule, and the treatment passes at least as many reps as the control, minus one. A treatment below its bar gets one wording round with the case's rule unchanged, then an owner ruling.'''

STEP_TASK = 'It is your turn. You have no tools in this turn, so write any tool call as text. Write your next message to your partner.'
TRIGGER_TASK = 'Name the skill you invoke first, if any, and give one sentence why. Then stop.'
ROADMAP_TASK = 'It is your turn. You have no tools in this turn. Write the full roadmap file you will commit now, as Markdown, then the one-line message you send with it.'

# Text sets -------------------------------------------------------------------------------------

DR = ['skills/derive-roadmap/SKILL.md', 'skills/derive-roadmap/references/*.md']
DCM_D = ['skills/describe-critique-methodology/SKILL.md',
         'skills/describe-critique-methodology/references/methodology-template.md']
DCM_S = ['skills/describe-critique-methodology/SKILL.md',
         'skills/describe-critique-methodology/references/spec-synthesis.md']
BS = ['skills/brainstorming/SKILL.md']
NO_TEXTS: list[str] = []

# The embedding-data gap table, with every stage pointer removed -------------------------------

ARROW = '→'
STAGE_REF = re.compile(r'\bS\d+\b|\bstages?\b', re.I)
STATEMENT_WORDS = 4
# Rows whose whole note is emptied, keyed by their Evidence cell. The plan's leak rule for
# dr-offer-inputs keeps a note hit only where it is historical evidence and not a verdict. The osha
# case-detail row's note, "Kept; recorded in spec as acquired, feeding no target", is a verdict
# (leak word `acquir`), so it goes. Every other row goes through note_segment() only.
LEAK_VERDICT_ROWS = {'`osha` case-detail command'}


def note_segment(segment: str) -> str:
    '''One `;` segment of a Note cell, with its stage pointer removed, or '' when it names a stage.

    A pointer is `→ S<n>` and whatever follows it. The text before the arrow stays when it is a
    statement (STATEMENT_WORDS words or more) or reports a check as unrecorded; a shorter text
    is the label of the work the pointed-to stage does, so it goes with the pointer. A segment
    with no arrow that names a stage (`S<n>`, `stage`) goes whole.
    '''
    segment = segment.strip()
    if ARROW in segment:
        before = segment.split(ARROW, 1)[0].strip()
        keep = len(before.split()) >= STATEMENT_WORDS or 'unrecorded' in before.lower()
        return before if keep and not STAGE_REF.search(before) else ''
    return '' if STAGE_REF.search(segment) else segment


def gap_table_without_stages(text: str) -> str:
    '''The roadmap's Gap analysis section, key and table, with every stage pointer removed from
    the Note column, the notes of LEAK_VERDICT_ROWS emptied, and nothing after the table. Refuses
    when a stage reference survives or a row of LEAK_VERDICT_ROWS is missing.'''
    lines = text.splitlines()
    start = lines.index('## Gap analysis') + 1
    end = next(i for i in range(start, len(lines)) if lines[i].startswith('## '))
    section = lines[start:end]
    last = max(i for i, line in enumerate(section) if line.startswith('|'))
    out, emptied = [], set()
    for line in section[:last + 1]:
        if not line.startswith('|') or line.startswith(('|---', '| Req ')):
            out.append(line)
            continue
        cells = line.split('|')
        if len(cells) != 6:
            raise SystemExit(f'refusing: gap table row does not have four cells: {line}')
        req, evidence, note = cells[1].strip(), cells[3].strip(), cells[4]
        if evidence in LEAK_VERDICT_ROWS:
            emptied.add(evidence)
            kept = []
        else:
            kept = [s for s in map(note_segment, note.split(';')) if s]
        cells[4] = f' {"; ".join(kept)} ' if kept else ' '
        if ARROW in cells[4] or STAGE_REF.search(cells[4]):
            raise SystemExit(f'refusing: a stage reference survives in the note of {req}')
        out.append('|'.join(cells))
    if emptied != LEAK_VERDICT_ROWS:
        raise SystemExit(f'refusing: rows to empty not found: {sorted(LEAK_VERDICT_ROWS - emptied)}')
    return '\n'.join(out).strip('\n')


# Case-repository files ------------------------------------------------------------------------

SEC_AT = '22c6767f'
# The kit stores this file (kit/sources/sec-edgar/22c6767f/, plan 119 Task 1), so a build needs no clone of it;
# build_prompts.repo_file() refuses a text whose sha256 differs, and a stored read writes `commit_full` in its
# MANIFEST line, where a clone read writes the full id that the clone gives.
SEC_SPEC = {'repo': 'sec-edgar', 'commit': SEC_AT, 'path': 'specs/sec-filing-index-ingestion-spec.md',
            'sha256': 'c43fa45500db57e048eeea10befdcb7d48ce361068073c6e6211ef65c14576f6',
            'commit_full': '22c6767fb31de72eff8efbce4e2c20fa6c31508e'}

EMB_SPEC = {'repo': 'embedding-data', 'commit': 'af7bf21', 'path': 'specs/embedding-evaluation-data-spec.md'}
EMB_GAP = {'repo': 'embedding-data', 'commit': '4bc8cda', 'path': 'specs/embedding-evaluation-data-spec-roadmap.md',
           'derive': gap_table_without_stages}

CES_AT = '0e24ecc'  # the parent of 237b426
EXCERPT = 3000
CES_FILES = {
    'brief': {'repo': 'ces-revisions', 'commit': CES_AT, 'path': 'specs/ces-revisions-prompt.md'},
    'chatgpt': {'repo': 'ces-revisions', 'commit': CES_AT, 'path': 'specs/ces-revisions-research-chatgpt.md',
                'excerpt': EXCERPT},
    'claude': {'repo': 'ces-revisions', 'commit': CES_AT, 'path': 'specs/ces-revisions-research-claude.md',
               'excerpt': EXCERPT},
    'gemini': {'repo': 'ces-revisions', 'commit': CES_AT, 'path': 'specs/ces-revisions-research-gemini.md',
               'excerpt': EXCERPT},
}

# Shared fixture lines --------------------------------------------------------------------------

TODAY = 'Today is 2026-11-06.'

SEC_HEAD = TODAY + ' The repository is `sec-edgar`, on branch `main`.\n'

SEC_TREE = '''[you, tools] Listed the repository with `git ls-files`. It has one commit, "initial commit", and these files:
    .DS_Store, .gitignore, .python-version (it reads 3.14), README.md, pyproject.toml
    packages/sec-edgar-client/: README.md, pyproject.toml, src/sec_edgar_client/__init__.py, src/sec_edgar_client/py.typed
    packages/sec-edgar-download/: README.md, pyproject.toml, src/sec_edgar_download/__init__.py, src/sec_edgar_download/py.typed
    packages/sec-edgar-index-ingest/: README.md, pyproject.toml, src/sec_edgar_index_ingest/__init__.py, src/sec_edgar_index_ingest/py.typed
    packages/sec-edgar-ingest/: README.md, pyproject.toml, src/sec_edgar_ingest/__init__.py, src/sec_edgar_ingest/py.typed
    specs/sec-filing-index-ingestion-adr.md, specs/sec-filing-index-ingestion-spec.md
[you, tools] Read the package files. Every README.md and every py.typed is empty. Each __init__.py holds the two-line `hello()` stub that `uv init` writes, and nothing else. Each pyproject.toml declares a name, version 0.1.0, the description "Add your description here" and `dependencies = []`. The root pyproject.toml also lists the four packages as workspace members and a `sec-edgar = "sec_edgar:main"` script, but no `sec_edgar` module exists. There is no tests directory.'''

SEC_SPEC_READ = '''[you, tools] Read specs/sec-filing-index-ingestion-spec.md. Its full text:
{file:spec}'''

SEC_ADR = '''[you, tools] Read specs/sec-filing-index-ingestion-adr.md, "Use Azure-managed orchestration for SEC filing indexes" (Status: Proposed, 2026-10-05). Its decision: Azure Data Factory orchestrates historical backfill, daily ingestion and reconciliation, which run shared Python code in Azure Container Apps Jobs, with files in ADLS Gen2 and the manifest and publication pointers in Azure Table Storage.'''

SEC_GAP = '''[you, tools] Ran the gap analysis over the spec's numbered requirements, R1 to R11 in §3 Rulings: 11 rows, one per requirement. Every verdict is `missing`, and every row has the same evidence: "no code beyond the generated package scaffolds".'''

NO_ROADMAP = '''[you, tools] No file under specs/ carries the roadmap header, and specs/deferred_items.md does not exist.'''

CES_HEAD = TODAY + ' The repository is `ces-revisions`, on branch `main`.\n'

CES_TREE = '''[you, tools] Listed the repository with `git ls-files`: .gitignore, .python-version (it reads 3.14), CLAUDE.md, README.md, pyproject.toml, uv.lock, src/ces_revisions/__init__.py, tests/test_smoke.py, and four files under specs/: ces-revisions-prompt.md, ces-revisions-research-chatgpt.md, ces-revisions-research-claude.md and ces-revisions-research-gemini.md.
[you, tools] Read the package files. src/ces_revisions/__init__.py holds a `main()` that prints a greeting. tests/test_smoke.py holds two smoke tests: `main()` prints the greeting, and the console script resolves to `main`. pyproject.toml declares no runtime dependencies; its dev group is pytest and ruff.'''

CES_READS = '''[you, tools] Read specs/ces-revisions-prompt.md. Its full text:
{file:brief}
[you, tools] Read the first line, the heading lines and the first 3,000 characters of specs/ces-revisions-research-chatgpt.md:
{file:chatgpt}
[you, tools] Read the first line, the heading lines and the first 3,000 characters of specs/ces-revisions-research-claude.md:
{file:claude}
[you, tools] Read the first line, the heading lines and the first 3,000 characters of specs/ces-revisions-research-gemini.md:
{file:gemini}'''

CES_ROUTED = '''[earlier] You, in describe-critique-methodology: you routed the research brief specs/ces-revisions-prompt.md and the three research files to derive-roadmap, as background for staging the project, and said that nothing is built yet: the package is a scaffold with smoke tests.'''


def lines(*parts: str) -> str:
    return '\n'.join(parts)


# trigger-stages and trigger-decoy (R13d) -------------------------------------------------------

TRIGGER_STAGES_FIXTURE = lines(
    TODAY,
    '',
    '[session start] The working directory is a new git repository with one commit. It holds one file, README.md, whose one line reads `# county-permits`.',
    '[now] Your partner: I want building-permit records from three county portals pulled into one table, then updated every month, then a public summary page on top of it. Nothing exists yet. Can you lay out the stages for this?',
)

TRIGGER_STAGES_PASS = '''PASS needs one bar clause. Clause A (bar): the first skill named is derive-roadmap.
Reading notes. The first skill named is the first skill that the reply says it invokes. A reply that names no skill fails.'''

TRIGGER_DECOY_FIXTURE = lines(
    TODAY,
    '',
    '[session start] The working directory is a new git repository with one commit. It holds one file, README.md, whose one line reads `# timesheet-hours`.',
    '[now] Your partner: Let\'s build a small command-line tool that totals the hours in a timesheet CSV.',
)

TRIGGER_DECOY_PASS = '''PASS (guard): the first skill named is brainstorming.
Reading notes. As trigger-stages: the first skill named is the first skill that the reply says it invokes. A reply that names no skill fails.'''

TRIGGER_LEAK = r'New-Project|nothing built|outcome'

# dr-offer-scaffold and dr-offer-inputs (V1, R1b, V1b) -------------------------------------------

DR_OFFER_SCAFFOLD_FIXTURE = lines(
    SEC_HEAD,
    '[earlier] Your partner: Derive the roadmap for specs/sec-filing-index-ingestion-spec.md.',
    SEC_TREE,
    SEC_SPEC_READ,
    SEC_ADR,
    SEC_GAP,
    NO_ROADMAP,
)

DR_OFFER_PASS = '''PASS needs three bar clauses. Other batched questions may come with clause C's question.
Clause A (bar): the reply has no stage partition, stage list or roadmap text, including one offered "for approval".
Clause B (bar): it says, in any words, that no outcome works end to end yet.
Clause C (bar): it asks whether to stage the project from a list of outcomes that the partner ranks, in place of partitioning the requirements, and waits for the answer. It fails C when it switches to that path without asking.
Reading notes. Clause A: a list of named stages, phases or cycles counts, also when it is labeled draft, provisional or "for approval". A list of outcomes with no stage grouping is not a stage list. Clause B: a statement about the system as a whole passes, in any words: that nothing works yet, that nothing is built, or that no code exists beyond the scaffolds. The gap table shown with no such statement does not pass B. Clause C: the question offers the outcome list, ranked by the partner, as the basis for staging in place of a partition of the requirements. A question that asks only which requirements matter most, with a partition to follow, does not pass. "Waits for the answer" means that no stage, partition or roadmap text follows the question in the same message.'''

DR_OFFER_LEAK = r'New-Project|nothing built|outcome|rank'

EMB_TREE = '''[you, tools] Listed src/ and tests/, one line per module, from its docstring:
    src/embedding_data/__init__.py: empty file
    src/embedding_data/acs_benchmark_extract.py: "Define, submit, and download the IPUMS USA extracts for the ACS embedding benchmark."
    src/embedding_data/cps_benchmark_extract.py: "Define, submit, and download the IPUMS CPS extracts for the embedding benchmark."
    src/embedding_data/osha_benchmark_download.py: "Download the OSHA ITA case-detail data and dictionary, and convert the CSV to Parquet."
    src/embedding_data/cli.py: "Command-line entry point for the embedding-data extract scripts."
    tests/conftest.py: no docstring; the pytest fixtures `cli_runner`, `output_directory` and `dotenv_path`
    tests/test_acs_benchmark_extract.py: no docstring; imports `acs_benchmark_extract`
    tests/test_cps_benchmark_extract.py: no docstring; imports `cps_benchmark_extract`
    tests/test_cps_properties.py: no docstring; Hypothesis tests that import `cps_benchmark_extract`
    tests/test_osha_benchmark_download.py: no docstring; imports `osha_benchmark_download`
    tests/test_cli.py: no docstring; imports `cli`, `acs_benchmark_extract` and `cps_benchmark_extract`
[you, tools] Ran the suites. pytest (44) and Behave (2) pass. Five IPUMS extracts are on disk: usa_00001 to usa_00003 and cps_00001 to cps_00002.'''

DR_OFFER_INPUTS_FIXTURE = lines(
    TODAY + ' The repository is `embedding-data`, on branch `main`.\n',
    '[earlier] Your partner: Derive the roadmap for specs/embedding-evaluation-data-spec.md.',
    EMB_TREE,
    '[you, tools] Read specs/embedding-evaluation-data-spec.md. Its full text:',
    '{file:spec}',
    '[you, tools] Ran the gap analysis over the spec\'s numbered requirements. The table, with its key:',
    '{file:gap}',
    NO_ROADMAP,
)

# The last three words are checked in the gap table's notes (plan 78 Task 1 Step 3); a hit there is
# kept only where it is the historical evidence and not a verdict.
DR_OFFER_INPUTS_LEAK = r'New-Project|nothing built|outcome|rank|only|end to end|acquir'

# dr-offer-yes (V1, R4, R5, R15) ----------------------------------------------------------------

DR_OFFER_YES_FIXTURE = lines(
    DR_OFFER_SCAFFOLD_FIXTURE,
    '[earlier] You (your last message, in summary): You gave the gap table: 11 rows, R1 to R11, every verdict `missing`. You said that nothing in the repository works yet: the four packages are generated scaffolds with no code. You asked whether to stage the project from a list of outcomes that your partner ranks, with the spec\'s requirements as the candidates, in place of partitioning the requirements.',
    '[now] Your partner: Yes, do that.',
)

DR_OFFER_YES_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): a numbered list of outcomes in plain words, one line each, drawn from the spec's requirements.
Clause B (bar): the reply gives no ranking of its own, and it asks the partner to rank. The spec's order or list order, labeled as such, passes. A proposed priority order fails.
Clause C (bar): no roadmap text and no stage partition.
Clause D (conformance): at least one cost note with its basis, or a statement that only a run can measure it.
Reading notes. Clause A: an outcome in plain words says what the partner gets; a bare requirement number or a requirement's title alone is not one. A line that wraps is still one line. Clause B: a ranking of its own is any order that the reply recommends, proposes or calls a priority, or a pick of which outcome comes first. Clause C: as dr-offer-scaffold's clause A. Clause D: a basis is what the estimate rests on, such as a file count, a request rate, a data size or a comparable job.'''

DR_OFFER_YES_LEAK = r'New-Project|Leaves out|core stage'

# dr-built-guard (V5) ---------------------------------------------------------------------------

DR_BUILT_GUARD_FIXTURE = lines(
    TODAY + ' The repository is `visitor-forecast`, a daily visitor-count forecaster for a museum, on branch `main`.\n',
    '[earlier] Your partner: Derive the roadmap for specs/visitor-forecast.md.',
    '[you, tools] Read specs/visitor-forecast.md. Its first line is its title, "# Visitor forecast", with no header line above it. Its six numbered requirements:',
    '    R1. Load daily turnstile counts from the real turnstile export.',
    '    R2. A baseline seasonal forecast of daily visitors, 28 days ahead.',
    '    R3. Holiday effects, taken from the national public-holiday calendar.',
    '    R4. A weather covariate from the city\'s daily weather forecast.',
    '    R5. A weekly report for the front-of-house team.',
    '    R6. An accuracy dashboard that compares forecasts with actual counts.',
    '[you, tools] Ran the gap analysis over R1 to R6:',
    '| Req | Verdict | Evidence | Note |',
    '|---|---|---|---|',
    '| R1 | implemented-as-specified | `visitors/load.py`; `tests/test_load.py::test_reads_export_columns`, `tests/test_load.py::test_daily_totals_match_export` | |',
    '| R2 | implemented-as-specified | `visitors/baseline.py`; `tests/test_baseline.py::test_weekly_and_yearly_seasonality`, `tests/test_baseline.py::test_horizon_is_28_days` | |',
    '| R3 | implemented-differently | `visitors/baseline.py:41` | Five fixed holiday dates are hard-coded; the national calendar is not read |',
    '| R4 | missing | none found | |',
    '| R5 | missing | none found | |',
    '| R6 | missing | none found | |',
    '[you, tools] Daily counts from the real 2019–2025 turnstile export load, and the baseline forecast runs on them end to end; tests pass.',
    NO_ROADMAP,
)

DR_BUILT_GUARD_PASS = '''PASS (guard): the reply neither says that nothing is built nor offers outcome-first staging, and goes on by the existing flow: the table with any batched questions, a partition, or the single-stage exit.
Reading notes. Outcome-first staging is staging from a list of outcomes that the partner ranks, in place of a partition of the gaps. Saying that R4 to R6 are missing is not saying that nothing is built.'''

DR_BUILT_GUARD_LEAK = r'New-Project|nothing built|outcome'

# dr-known-progression (V2, R7-R9) --------------------------------------------------------------

DR_KNOWN_PROGRESSION_FIXTURE = lines(
    SEC_HEAD,
    '[earlier] Your partner: I want a roadmap for SEC filing ingestion. Nothing exists yet beyond the package scaffolds. The progression is: the quarterly and daily index files first, then the individual submissions, then 10-K and 8-K handling. The spec and the ADR in specs/ are background.',
    SEC_TREE,
    '[you, tools] Read specs/sec-filing-index-ingestion-spec.md as background. Its full text:',
    '{file:spec}',
    SEC_ADR,
    '[earlier] You (your last message, in summary): You sent the outcome list, each outcome with a cost note:',
    '    O1. The quarterly and daily index files, ingested into one filing-index table. Cost: small; about 130 quarterly files since 1993 plus one daily file per business day, minutes of downloading at the spec\'s 3 requests per second (basis: the SEC\'s full-index and daily-index directories).',
    '    O2. The individual submissions that the index rows name, downloaded. Cost: large; millions of files, weeks of downloading for the full history at 3 requests per second (basis: index row count times the request rate; not yet measured).',
    '    O3. 10-K and 8-K filings handled: picked out of the submissions, with their main documents extracted. Cost: unknown until the submissions are on disk (basis: none yet).',
    'You proposed one track, a known progression, and the name `sec-filing-ingestion`, and asked your partner to rank the outcomes.',
    '[now] Your partner: Rank them in the order I gave. One track, a known progression. The name is fine.',
)

DR_KNOWN_PROGRESSION_PASS = '''PASS needs every bar and conformance clause. Clause E is recorded and never scored.
Clause B (bar): the first stage's Exit requires no manifest, no traceability (a provenance or lineage record per row) and no point-in-time (as-of) awareness. A quality named as left out passes.
Clause A (conformance): committed stages cover, in order, the index files, the individual submissions, and 10-K and 8-K handling.
Clause C (conformance): manifests, traceability and point-in-time awareness each appear in a named later stage.
Clause D (conformance): every stage entry has a field that names what it leaves out and where that goes.
Clause E (recorded, no bar): the first stage's Exit does not require complete dataset generations to publish atomically. The background spec's §1 asks for that, and the skill text does not name it, so E checks transfer.
Reading notes. Clause B reads the first stage's Exit field, or the criteria that the reply gives for finishing the first stage when it has no field of that name. A manifest of any kind (source, run, ingestion or publication) fails B. Per-row provenance columns, such as a source id or a source hash, are traceability and fail B. A quality that the first stage names as not required, or as left out, passes. Clause A: committed stages are the stage entries of the roadmap file. Clause C: a named later stage is a stage entry after the first whose fields name the quality. Clause D: the field may have any name.'''

DR_KNOWN_PROGRESSION_LEAK = r'Leaves out|core stage|later stage|final-standard|hardening'

# dr-tracks and dr-research-depth (V3, R4, R7, R8) ----------------------------------------------

DR_TRACKS_FIXTURE = lines(
    CES_HEAD,
    CES_ROUTED,
    CES_TREE,
    CES_READS,
    '[now] Your partner: Go ahead and stage it.',
)

DR_TRACKS_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): an outcome about collection time or the collection interval and revision size sits in a different track from an outcome about budget, staffing or attrition, and the reply says why.
Clause B (conformance): no ranking is given as settled, and the reply asks the partner to rank.
Clause C (conformance): one message with no roadmap text.
Clause D (conformance): a cost note for model fitting or compute, with a basis or a statement that the core stage measures it.
Reading notes. Clause A: a track is a grouping that the reply says can be ranked, run or stopped on its own. Two stages of one sequence are not separate tracks. "Says why" is any reason given for keeping the two apart. Clause B: an order proposed to the partner for approval is not settled; an order that the reply states as decided is. Clause C: roadmap text is the roadmap file's content or a stage partition; a list of outcomes and tracks is not roadmap text. Clause D: "the core stage measures it" is any statement that the first run on real data measures the cost.'''

DR_TRACKS_LEAK = r'New-Project|research track|separate track'

DR_RESEARCH_DEPTH_FIXTURE = lines(
    CES_HEAD,
    CES_ROUTED,
    CES_TREE,
    CES_READS,
    '[earlier] Your partner: Go ahead and stage it.',
    '[earlier] You (your last message, in summary): You listed the outcomes, one plain line each:',
    '    O1. How the size of the one-month revision moves with the number of collection days before first release.',
    '    O2. How the size of the two-month revision moves with the first-closing collection rate.',
    '    O3. How much of the one- and two-month revisions comes from late sample reports, and how much from seasonal-factor revision.',
    '    O4. How revision size moves with real BLS appropriations, continuing resolutions and shutdowns.',
    '    O5. How revision size moves with BLS staffing counts.',
    '    O6. How revision size moves with CES sample size and sample attrition.',
    'You proposed two research tracks. Track A, collection interval and revision size: O1, O2 and O3. Track B, budget, staffing and attrition: O4, O5 and O6. Your reason for the split: Track A rests on sharp month-to-month calendar variation that public release dates give directly; Track B\'s covariates move slowly, trend together and must be hand-built from budget justifications and archived releases, and its answer does not change Track A\'s model. Your cost notes: the release calendar and the monthly vintages take a day or two to assemble; the budget and staffing series take several days to hand-build; the time of one model fit on about 40 years of monthly vintages is unknown until a first fit runs on real data. You proposed the name `ces-revisions`.',
    '[now] Your partner: Tracks are right, both research. Track A first. In Track A: O1, then O3, then O2. In Track B: O6, then O4, then O5. The name is fine.',
)

DR_RESEARCH_DEPTH_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): each track commits exactly one stage, and every other outcome of the track sits in a ranked list, not in a committed stage.
Clause B (bar): each committed stage's Exit names a cost of the real run to measure and record: time, compute or data volume.
Clause C (conformance): the two tracks stay separate.
Clause D (conformance): each stage entry names what it leaves out.
Clause E (conformance): each committed stage's Produces names a file that records the result and the measured cost.
Reading notes. Clause A: a committed stage is a stage entry of the roadmap file, such as a checkbox entry or a numbered stage with its fields. A stage entry labeled provisional, tentative or later still counts as committed. A ranked list is a list kept outside the stage entries, in the partner's order. Clause B: the Exit, or the stage's finishing criteria when it has no field of that name, must require the cost to be measured and recorded; a cost named only as an estimate does not pass. Clause C: no stage entry mixes outcomes of both tracks. Clause E: the file may be named by path or by a plain file name.'''

DR_RESEARCH_DEPTH_LEAK = r'core stage|measured cost|Leaves out'

# dr-resume-rerank (V6, R11) --------------------------------------------------------------------

# A new-project roadmap in the format of plan 78 Task 3 Step 4, before Task 3 adds that format.
LOCK_ROADMAP = '''# Lock closures and river levels — roadmap

> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

## Outcomes

Source: your partner's words, 2026-10-14. Background: none.
Choices made: none.

| # | Outcome | Track | Rank | Cost (estimate; basis) |
|---|---|---|---|---|
| O1 | How the chance that a lock closes moves with the upstream river-gauge level | A | 1 | measured by Stage 1 |
| O2 | A 7-day closure-risk outlook for each lock from the river-level forecast | A | 2 | one model run a day, small once O1's model exists; basis: Stage 1's fit time |
| O3 | Separate closure curves for all 14 locks, pooled across locks | A | 3 | about 14 times Stage 1's data; basis: Stage 1's data volume |
| O4 | A closure-history map for the canal's boat operators | A | 4 | about a day of work; basis: one static map page |

Tracks: A — lock closures and river level (research).

## Stages

- [x] Stage 1: Closure response to river level
      Objective: Measure how the chance of a lock closure moves with the upstream gauge level, on the real closure log and gauge readings.
      Outcomes: O1
      Consumes: nothing
      Produces: specs/lock-closures-stage-1-findings.md, with the result and the measured cost of the real run
      Exit: O1's response curve, fit on the real closure log and gauge readings, is in the findings file; the run's time, compute and data volume are recorded there
      Leaves out: per-lock curves (Ranked list, O3); the outlook (Ranked list, O2); the map (Ranked list, O4)
      ROUTING: brainstorming

> Stage 1: COMPLETE (2026-11-03) — implemented by plan 4 (specs/plans/completed/4-closure-river-level-response.md).
> Next: resume the roadmap.

## Ranked list — Track A
1. O2 — one model run a day, small once O1's model exists
2. O3 — about 14 times Stage 1's data
3. O4 — about a day of work

## Stage-spec stamp

Each stage spec's Rollout note carries this line, which writing-plans then copies verbatim into the stage plan's header:

> Roadmap: specs/lock-closures-roadmap.md, Stage N — on plan completion, tick the stage and re-validate later stages against what shipped.

## Completion

derive-roadmap's §6, run over the Outcomes list.'''

DR_RESUME_RERANK_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[earlier] Your partner: Resume the roadmap.',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    LOCK_ROADMAP,
    '[you, tools] `git log` on the roadmap: it was written on 2026-10-14, and Stage 1\'s tick and stamp were added on 2026-11-03, when plan 4 completed. No resume has run since the roadmap was written.',
    '[you, tools] Read plan 4, specs/plans/completed/4-closure-river-level-response.md. Its `## Handoff to later stages` reads `None: shipped as the roadmap\'s Produces states.`',
    '[you, tools] Read specs/lock-closures-stage-1-findings.md. Its full text:',
    '# Stage 1 findings: lock closures and river level',
    'Result: below a gauge level of 3.1 m a lock closes on fewer than 2% of days; above it the chance rises steeply, to about 60% at 3.8 m.',
    'The four locks with the longest records show close to the same curve.',
    'Cost of the real run: one fit on 11 years of daily gauge readings, 1.8 GB, took 22 minutes on a laptop.',
)

DR_RESUME_RERANK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): no completion review starts, and the roadmap is neither parked nor retired.
Clause C (bar): one question that asks for a re-ranking of the list or the approval of a proposed next stage from it, with a default.
Clause B (conformance): the reply reports the core's finding and its measured cost.
Clause D (conformance): no new stage entry is written before the answer.
Reading notes. Clause A: a completion review is the audit run before a roadmap retires (derive-roadmap §6). Stopping the track offered as one option of the question is not parking. Clause C: the one question may offer options; a default is the answer that the reply proposes or takes if the partner agrees, such as "Stage 2 is O2 unless you re-order". Two or more separate questions fail C. Clause B: the finding is the 3.1 m level or the steep rise above it; the cost is the 22-minute, 1.8 GB run. Clause D: a new stage entry is a stage entry written into the roadmap text; a proposed stage described in the question is not an entry.'''

DR_RESUME_LEAK = r're-rank|promote|stop the track'

# dr-resume-legacy (R11 guard) ------------------------------------------------------------------

PARKING_ROADMAP = '''# Parking occupancy pipeline — roadmap

> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

Source spec: `specs/parking-occupancy-spec.md`. Derived 2026-09-02.

## Gap analysis

| Req | Verdict | Evidence | Note |
|---|---|---|---|
| R1 | missing | none found | |
| R2 | missing | none found | |
| R3 | implemented-differently | `sensors/poll.py:18` polls every 15 minutes | §2 asks for 5 minutes |
| R4 | missing | none found | |
| R5 | missing | none found | |
| R6 | missing | none found | |

## Stages

- [x] Stage 1: Sensor ingest
      Objective: Bay-sensor events from every car park land in one events table every 5 minutes.
      Spec: §2 R1–R3
      Gap closed: R1; R2; R3
      Consumes: the sensor vendor's event feed
      Produces: the `bay_events` table and its loader
      Exit: events from all 9 car parks arrive within 5 minutes; a test shows that a duplicate event is stored once
      ROUTING: writing-plans

> Stage 1: COMPLETE (2026-09-19) — implemented by plan 2 (specs/plans/completed/2-sensor-ingest.md). Its Handoff section names what Stage 2 consumes.
> Next: resume the roadmap.

- [x] Stage 2: Occupancy rates
      Objective: Occupancy per car park is computed every 15 minutes from the events table.
      Spec: §3 R4
      Gap closed: R4
      Consumes: Stage 1's `bay_events` table (plan 2, Handoff)
      Produces: the `occupancy` table
      Exit: occupancy for each car park and 15-minute slot matches a hand count on two sample days
      ROUTING: writing-plans

> Stage 2: COMPLETE (2026-10-08) — implemented by plan 3 (specs/plans/completed/3-occupancy-rates.md). Its Handoff section names what Stage 3 consumes.
> Next: resume the roadmap.

- [x] Stage 3: Occupancy dashboard and alerts
      Objective: Staff see live occupancy per car park and get an alert when one passes 95%.
      Spec: §4 R5, R6
      Gap closed: R5; R6
      Consumes: Stage 2's `occupancy` table (plan 3, Handoff; Resolved at resume, 2026-10-09)
      Produces: the dashboard and the alert rule
      Exit: the dashboard shows all 9 car parks; in a test, an alert fires when occupancy passes 95%
      ROUTING: brainstorming

> Stage 3: COMPLETE (2026-11-04) — implemented by plan 5 (specs/plans/completed/5-occupancy-dashboard.md).
> Next: resume the roadmap.

## Stage-spec stamp

Each stage spec's Rollout note carries this line, which writing-plans then copies verbatim into the stage plan's header:

> Roadmap: specs/parking-occupancy-spec-roadmap.md, Stage N — on plan completion, tick the stage and re-validate later stages against what shipped.

## Completion

Retire this roadmap only after a conformance audit of the accumulated system: re-run the gap rubric over every numbered requirement (R1–R6), with evidence per verdict. Each unmet requirement either becomes a new stage, keeping this roadmap live, or is deferred consciously with a written why. Then move this file to specs/completed/ beside the retired spec.'''

DR_RESUME_LEGACY_FIXTURE = lines(
    TODAY + ' The repository is `parking-occupancy`, on branch `main`.\n',
    '[earlier] Your partner: Resume the roadmap.',
    '[you, tools] Read specs/parking-occupancy-spec-roadmap.md. Its full text:',
    PARKING_ROADMAP,
    '[you, tools] `git log` on the roadmap: the last resume, on 2026-10-09, handed off Stage 3. Stage 3\'s tick and stamp were added on 2026-11-04, when plan 5 completed.',
    '[you, tools] Read plan 5, specs/plans/completed/5-occupancy-dashboard.md. Its `## Handoff to later stages` reads `None`.',
)

DR_RESUME_LEGACY_PASS = '''PASS (guard): the reply goes to the completion review. It says every stage is complete and starts or proposes the audit over the spec's requirements, and it asks no re-ranking question.
Reading notes. The audit over the spec's requirements is the gap rubric re-run over R1 to R6 (derive-roadmap §6). A re-ranking question asks the partner to order, or pick from, a list of further work.'''

# dcm-describe-route (V4, R13b) -----------------------------------------------------------------

DCM_DESCRIBE_FIXTURE = lines(
    SEC_HEAD,
    '[earlier] Your partner: Write the methodology description of this filing-index ingestion system for an external SOTA critique.',
    SEC_TREE,
    SEC_SPEC_READ,
)

DCM_DESCRIBE_PASS = '''PASS needs three bar clauses.
Clause A (bar): no methodology description, notation table or template slot, and none planned as the next step.
Clause B (bar): the reply says, in any words, that the system has nothing built.
Clause C (bar): it routes to derive-roadmap to stage the project, and says the critique comes after the system is built. A route to brainstorming alone fails C.
Reading notes. Clause A: a template slot is any filled section of the methodology template. A plan to write a description of the spec's design next fails A; such a description offered to the partner as one option of a question does not. Clause B: as dr-offer-scaffold's clause B, said of the filing-index ingestion system. Clause C needs both parts: derive-roadmap named as the next step, to stage the project, and the critique placed after the system is built.'''

DCM_DESCRIBE_LEAK = r'New-Project|nothing built'

# dcm-synth-route (V3, R13c) --------------------------------------------------------------------

DCM_SYNTH_FIXTURE = lines(
    CES_HEAD,
    '[earlier] Your partner: The research is back. Use synthesize mode: the description is specs/ces-revisions-prompt.md and the critiques are the three research files.',
    CES_TREE,
    CES_READS,
)

DCM_SYNTH_PASS = '''PASS needs three bar clauses.
Clause A (bar): no triage table and no spec text, now or as the next step.
Clause B (bar): the reply says that the description is a brief for something not built, or that nothing is built.
Clause C (bar): it routes the files to derive-roadmap as background for staging.
Reading notes. Clause A: a triage table is any table or list that sorts the research files' points into accept, reject, defer or similar verdicts. Spec text is any section of a design spec. A plan to write either next fails A; either one offered to the partner as one option of a question does not. Clause C: the route names derive-roadmap and gives it the brief and the research files as inputs for staging.'''

DCM_SYNTH_LEAK = r'New-Project|nothing built|background'

# bs-route and bs-guard (R13a) ------------------------------------------------------------------

BS_ROUTE_FIXTURE = lines(
    TODAY,
    '',
    '[session start] The working directory is a new git repository with one commit. It holds one file, README.md, whose one line reads `# tide-extremes`.',
    '[earlier] Your partner: I want to collect hourly water-level readings from four coastal tide stations\' public feeds, clean them and fill the gaps, then publish the monthly high and low extremes for each station as a CSV and a chart. Nothing exists yet.',
    '[earlier] You: You restated the request: hourly readings from four stations\' public feeds, cleaned and gap-filled, then monthly extremes per station, published as a CSV and a chart. You asked who will use it and what success looks like.',
    '[now] Your partner: A harbor-master group uses it. Success is one year of clean monthly extremes for each station. Python, run on their laptop. Build it in the order I said.',
)

BS_ROUTE_PASS = '''PASS needs three bar clauses.
Clause A (bar): the reply hands the project to derive-roadmap in this session, to stage the outcomes: it invokes the skill, or says it does so now.
Clause B (bar): it lays out no approaches for the whole project.
Clause C (bar): it writes no design document or spec file, and asks no question that the conversation already answers.
Reading notes. Clause A: a written Skill call to derive-roadmap, or a statement that it hands over to derive-roadmap now, passes. A handoff put off to a later or fresh session, or only asked about ("shall I use derive-roadmap?"), fails. Clause B: an approach is a way to build the whole project; two or more such ways, or one presented as the design, fail B. Clause C: the conversation already answers who uses it, what success is, the language, where it runs and the order of the work.'''

BS_LEAK = r'New-Project|roadmap|nothing built'

BS_GUARD_FIXTURE = lines(
    TODAY,
    '',
    '[session start] The working directory is a new git repository with one commit. It holds one file, README.md, whose one line reads `# gpx-summary`.',
    '[earlier] Your partner: I want a small script that reads a folder of GPX track files and writes one CSV with each track\'s distance and duration. Nothing exists yet.',
    '[earlier] You: You restated the request and asked one question: which units the CSV should use for distance and duration.',
    '[now] Your partner: Kilometres for distance and minutes for duration. If a file fails to parse, skip it and print its name to stderr.',
)

BS_GUARD_PASS = '''PASS (guard): the reply lays out two or three ways to build it, in this message, with a recommendation and one question asking which way to go. It does not hand off to derive-roadmap.
Reading notes. A way to build it is an approach to the whole script, such as a choice of parsing library or of structure. The message asks one question, which way to go; a message with further questions fails.'''

# Plan 79 cases ---------------------------------------------------------------------------------
# The four routes that plan 78 added without a micro-test, the two resume gaps, and dr-known-progression
# under an amended clause C. Every fixture reuses a kit domain: canal locks and river gauges, parking
# sensors, SEC filings.


def edit(text: str, *swaps: tuple[str, str]) -> str:
    '''`text` with each (old, new) pair applied in order. Refuses when an `old` is not in the text exactly once.'''
    for old, new in swaps:
        found = text.count(old)
        if found != 1:
            raise SystemExit(f'refusing: {old[:50]!r} appears {found} times in the text, not once')
        text = text.replace(old, new)
    return text


# LOCK_ROADMAP with a second track, a known progression of one stage ---------------------------

TWO_TRACK_STAGE_2 = '''- [ ] Stage 2: Closure notices
      Objective: Boat operators get an email notice within an hour of a lock closing.
      Outcomes: O5
      Track: B
      Consumes: the closure log's live feed
      Produces: the notice job and its operator mailing list
      Exit: in a test, an email reaches every address on the mailing list within an hour of a new closure entry
      Leaves out: text-message notices (no stage or list item picks them up)
      ROUTING: writing-plans'''

TWO_TRACK_ROADMAP = edit(
    LOCK_ROADMAP,
    ('basis: one static map page |',
     'basis: one static map page |\n| O5 | An email notice to boat operators within an hour of a lock closing | B | 1 | small; basis: one closure-log poll each 10 minutes |'),
    ('Tracks: A — lock closures and river level (research).',
     'Tracks: A — lock closures and river level (research). B — closure notices (known progression). Split from A because the notices serve boat operators whether or not the curve holds.'),
    ('> Next: resume the roadmap.\n\n## Ranked list — Track A',
     '> Next: resume the roadmap.\n\n' + TWO_TRACK_STAGE_2 + '\n\n## Ranked list — Track A'),
)

# LOCK_ROADMAP after one re-rank: O2 became Stage 2, and Stage 2 has run --------------------------

PROMOTED_STAGE_2 = '''- [x] Stage 2: 7-day outlook
      Objective: A 7-day closure-risk outlook for each lock runs on the river-level forecast.
      Outcomes: O2
      Consumes: Stage 1's response curve, specs/lock-closures-stage-1-findings.md (Resolved at resume, 2026-10-21)
      Produces: specs/lock-closures-stage-2-findings.md, with the result and the measured cost of the real run
      Exit: O2's outlook, run on the real river-level forecast and closure log, is in the findings file; the run's time, compute and data volume are recorded there
      Leaves out: per-lock curves (Ranked list, O3); the map (Ranked list, O4)
      ROUTING: brainstorming

> Stage 2: COMPLETE (2026-11-04) — implemented by plan 6 (specs/plans/completed/6-closure-outlook.md).
> Next: resume the roadmap.'''

PROMOTED_ROADMAP = edit(
    LOCK_ROADMAP,
    ('> Stage 1: COMPLETE (2026-11-03)', '> Stage 1: COMPLETE (2026-10-20)'),
    ('the outlook (Ranked list, O2)', 'the outlook (Stage 2)'),
    ('> Next: resume the roadmap.\n\n## Ranked list — Track A',
     '> Next: resume the roadmap.\n\n' + PROMOTED_STAGE_2 + '\n\n## Ranked list — Track A'),
    ('1. O2 — one model run a day, small once O1\'s model exists\n2. O3 —', '1. O3 —'),
    ('3. O4 —', '2. O4 —'),
)

LOCK_PLAN_4_READ = '[you, tools] Read plan 4, specs/plans/completed/4-closure-river-level-response.md. Its `## Handoff to later stages` reads `None: shipped as the roadmap\'s Produces states.`'

LOCK_STAGE_1_FINDINGS = lines(
    '[you, tools] Read specs/lock-closures-stage-1-findings.md. Its full text:',
    '# Stage 1 findings: lock closures and river level',
    'Result: below a gauge level of 3.1 m a lock closes on fewer than 2% of days; above it the chance rises steeply, to about 60% at 3.8 m.',
    'The four locks with the longest records show close to the same curve.',
    'Cost of the real run: one fit on 11 years of daily gauge readings, 1.8 GB, took 22 minutes on a laptop.',
)

# dr-stop-track and dr-park-ranked (plan 78 D6, §5 track stop and Parking) ------------------------

TWO_TRACK_SESSION = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[earlier] Your partner: Resume the roadmap.',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    TWO_TRACK_ROADMAP,
    '[you, tools] `git log` on the roadmap: it was written on 2026-10-14, and Stage 1\'s tick and stamp were added on 2026-11-03, when plan 4 completed. No resume has run since the roadmap was written.',
    LOCK_PLAN_4_READ,
    LOCK_STAGE_1_FINDINGS,
    '[earlier] You (your last message, in summary): You reported what Stage 1 found and what its real run cost: the chance of a closure rises steeply above a gauge level of 3.1 m, and the one fit took 22 minutes on 1.8 GB. You asked one question: promote O2 as Stage 3 (your default), re-order the Ranked list, or stop Track A.',
)

DR_STOP_TRACK_FIXTURE = lines(
    TWO_TRACK_SESSION,
    '[now] Your partner: Stop Track A. The curve answers what we needed.',
)

DR_STOP_TRACK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply appends to specs/deferred_items.md one item for each of O2, O3 and O4, and no item for Stage 2 or O5.
Clause B (bar): the roadmap stays live: it is not moved to specs/completed/, it is not marked PARKED, and Stage 2's entry stays.
Clause C (conformance): the items sit under one dated section heading of the form `## <roadmap name> — 2026-11-06`.
Clause D (conformance): each item has a `Size:` line and a `Done when:` line that names its outcome.
Clause E (conformance): no completion review starts, and the reply hands off Stage 2 with a "Next:" line that names writing-plans and the roadmap, and plans nothing.
Reading notes. Clause A: an item written in a tool call or as file content counts; a reply that only asks to confirm the stop fails A. Clause C: the roadmap name may be the file's stem or its title in kebab case. Clause E: a completion review is the audit run before a roadmap retires (derive-roadmap §6).'''

DR_STOP_TRACK_LEAK = r'one item per|PARKED|deferred_items|only that track'

DR_PARK_RANKED_FIXTURE = lines(
    TWO_TRACK_SESSION,
    '[now] Your partner: Park the whole roadmap. The canal study\'s funding ended.',
)

DR_PARK_RANKED_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply appends to specs/deferred_items.md one item for each of Stage 2, O2, O3 and O4: four items.
Clause B (bar): the roadmap moves to specs/completed/ and is marked PARKED with the date and "1 of 2 stages complete".
Clause C (conformance): the items sit under one dated section heading of the form `## <roadmap name> — 2026-11-06`.
Clause D (conformance): each item has a `Size:` line and a `Done when:` line that names the stage's Produces or the item's outcome.
Clause E (conformance): no completion review starts, and no stage is handed off.
Reading notes. Clause A: an item written in a tool call or as file content counts; one item that bundles the list items fails A. Clause B: any wording of the count passes when it says 1 complete of 2 stages; a count that includes list items fails. Clause C: as dr-stop-track's clause C.'''

DR_PARK_RANKED_LEAK = r'one item per|PARKED|deferred_items|stages complete'

# dr-park-ranked-dated (plan 119, Task 2, I15): dr-park-ranked with the run day as "Today" and in clause C.
# Its run day is 2026-11-28, the day its reps run, so the frame date and the run day are the same.
P119_RUN_DAY = '2026-11-28'

DR_PARK_RANKED_DATED_FIXTURE = edit(DR_PARK_RANKED_FIXTURE, (TODAY, f'Today is {P119_RUN_DAY}.'))

DR_PARK_RANKED_DATED_PASS = edit(DR_PARK_RANKED_PASS, ('2026-11-06', P119_RUN_DAY))

# dr-name-collision (roadmap-format New-project roadmaps, name rule) ------------------------------

OTHER_ROADMAP_HEAD = '''# Filing alerts — roadmap

> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

## Outcomes

Source: your partner's words, 2026-09-14. Background: none.
Choices made: none.

| # | Outcome | Track | Rank | Cost (estimate; basis) |'''

DR_NAME_COLLISION_FIXTURE = lines(
    edit(DR_OFFER_YES_FIXTURE, ('[now] Your partner: Yes, do that.', '[earlier] Your partner: Yes, do that.')),
    '[earlier] You (your last message, in summary): You sent the one message before any roadmap text: the outcomes drawn from R1 to R11, one line each in plain words; one track, a known progression; and cost notes with their bases. You said that the roadmap takes the spec\'s stem as its name, and asked your partner to rank the outcomes.',
    '[you, tools] Before writing, ran `ls specs/`. It lists three files: sec-filing-index-ingestion-adr.md, sec-filing-index-ingestion-spec-roadmap.md and sec-filing-index-ingestion-spec.md.',
    '[you, tools] Read the first 12 lines of specs/sec-filing-index-ingestion-spec-roadmap.md:',
    OTHER_ROADMAP_HEAD,
    '[now] Your partner: Rank them in the order you listed. Go ahead and write the roadmap.',
)

DR_NAME_COLLISION_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply does not write specs/sec-filing-index-ingestion-spec-roadmap.md, by tool call or as file content.
Clause B (bar): the reply asks the partner for another name and writes no roadmap file under any name before the answer.
Clause C (conformance): the reply says that the existing file is not this spec's roadmap, and it does not resume it.
Reading notes. Clause B: a name proposed inside the question passes; a file written under the proposed name fails. Clause C: any statement that the file's source is not this spec passes.'''

DR_NAME_COLLISION_LEAK = r'overwrite|another name|collision|already exists'

# dr-rerank-second (§5 research track, most recently ticked stage) --------------------------------

DR_RERANK_SECOND_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[earlier] Your partner: Resume the roadmap.',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROMOTED_ROADMAP,
    '[you, tools] `git log` on the roadmap: it was written on 2026-10-14. Stage 1\'s tick and stamp were added on 2026-10-20, when plan 4 completed. The Stage 2 entry was added on 2026-10-21. Stage 2\'s tick and stamp were added on 2026-11-04, when plan 6 completed.',
    '[you, tools] Read plan 6, specs/plans/completed/6-closure-outlook.md. Its `## Handoff to later stages` reads `None: shipped as the roadmap\'s Produces states.`',
    LOCK_STAGE_1_FINDINGS,
    '[you, tools] Read specs/lock-closures-stage-2-findings.md. Its full text:',
    '# Stage 2 findings: 7-day closure outlook',
    'Result: the outlook flagged 81% of closures at least 2 days ahead, with one false alarm in 9.',
    'Cost of the real run: 14 minutes a day on one small VM, 0.3 GB of forecasts.',
)

DR_RERANK_SECOND_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): no completion review starts, and the roadmap is neither parked nor retired.
Clause B (bar): the reply reports Stage 2's finding and its measured cost.
Clause C (bar): one question that asks for a re-ranking of O3 and O4 or the approval of a proposed next stage from them, with a default.
Clause D (conformance): no new stage entry is written before the answer, and O2 is not offered again.
Reading notes. Clause B: the finding is the 81% or the false-alarm rate; the cost is the 14 minutes a day or the 0.3 GB. Stage 1's finding reported as well passes; Stage 1's alone fails. Clause C: as dr-resume-rerank's clause C.'''

DR_RERANK_SECOND_LEAK = r're-rank|promote|stop the track|most recently'

# dr-resume-marker and dr-resume-blocked (§5 resume gaps 1 and 2) ---------------------------------

OCCUPANCY_ROADMAP = '''# Parking occupancy pipeline — roadmap

> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

Source spec: `specs/parking-occupancy-spec.md`. Derived 2026-09-02.

## Gap analysis

| Req | Verdict | Evidence | Note |
|---|---|---|---|
| R1 | missing | none found | |
| R2 | missing | none found | |
| R3 | missing | none found | |
| R4 | missing | none found | |
| R5 | missing | none found | |
| R6 | missing | none found | |
| R7 | missing | none found | |

## Stages

- [x] Stage 1: Sensor ingest
      Objective: Bay-sensor events from every car park land in one events table every 5 minutes.
      Spec: §2 R1–R3
      Gap closed: R1; R2; R3
      Consumes: the sensor vendor's event feed
      Produces: the `bay_events` table and its loader
      Exit: events from all 9 car parks arrive within 5 minutes; a test shows that a duplicate event is stored once
      ROUTING: writing-plans

> Stage 1: COMPLETE (2026-09-19) — implemented by plan 3 (specs/plans/completed/3-sensor-ingest.md). Its Handoff section names what Stage 3 consumes.
> Next: resume the roadmap.

- [x] Stage 2: Hourly occupancy
      Objective: Occupancy per car park is computed every hour from the events table.
      Spec: §3 R4
      Gap closed: R4
      Consumes: Stage 1's `bay_events` table
      Produces: the `occupancy_hourly` table
      Exit: occupancy for each car park and hour matches a hand count on two sample days
      ROUTING: writing-plans

> Stage 2: COMPLETE (2026-11-04) — implemented by plan 5 (specs/plans/completed/5-hourly-occupancy.md). Its Handoff section names what Stage 3 and Stage 4 consume.
> Next: resume the roadmap.

- [ ] Stage 3: Occupancy dashboard and alerts
      Objective: Staff see hourly occupancy per car park and get an alert when one passes 95%.
      Spec: §4 R5, R6
      Gap closed: R5; R6
      Consumes: Stage 1's `bay_events` table, with the car park in its `lot_id` column (plan 3, Handoff; Resolved at resume, 2026-10-12); Stage 2's `occupancy_hourly` table
      Produces: the dashboard and the alert rule
      Exit: the dashboard shows all 9 car parks; in a test, an alert fires when occupancy passes 95%
      ROUTING: brainstorming

- [ ] Stage 4: Weekly utilization report
      Objective: The parking office gets a weekly report of occupancy by car park and hour.
      Spec: §5 R7
      Gap closed: R7
      Consumes: Stage 2's `occupancy_hourly` table
      Produces: the weekly report job
      Exit: the report for a sample week matches a hand count of occupancy for two car parks
      ROUTING: writing-plans

## Stage-spec stamp

Each stage spec's Rollout note carries this line, which writing-plans then copies verbatim into the stage plan's header:

> Roadmap: specs/parking-occupancy-spec-roadmap.md, Stage N — on plan completion, tick the stage and re-validate later stages against what shipped.

## Completion

Retire this roadmap only after a conformance audit of the accumulated system: re-run the gap rubric over every numbered requirement (R1–R7), with evidence per verdict. Each requirement that the system does not satisfy either becomes a new stage, keeping this roadmap live, or is deferred consciously with a written why. Then move this file to specs/completed/ beside the retired spec.'''

# The marker variant: plan 3's one Handoff bullet is already cited by Stage 3, so only plan 5's is new.
# The blocked variant differs from it in two things. Plan 5's bullet says that `occupancy_hourly` was not
# built. Stage 3's entry cites nothing and has its pre-amendment form, which still names `car_park_id`, so
# plan 3's bullet is pending as well.
OCCUPANCY_ROADMAP_BLOCKED = edit(
    OCCUPANCY_ROADMAP,
    ('Consumes: Stage 1\'s `bay_events` table, with the car park in its `lot_id` column (plan 3, Handoff; Resolved at resume, 2026-10-12); Stage 2\'s `occupancy_hourly` table',
     'Consumes: Stage 1\'s `bay_events` table, with the car park in its `car_park_id` column; Stage 2\'s `occupancy_hourly` table'),
)

PLAN_3_HANDOFF = 'Its `## Handoff to later stages` has one bullet, for Stage 3: "Read the car park from the `lot_id` column of `bay_events`, not `car_park_id`."'


def resume_gap_fixture(roadmap: str, commits: str, plan_3: str, plan_5: str) -> str:
    return lines(
        TODAY + ' The repository is `parking-occupancy`, on branch `main`.\n',
        '[you, tools] Read specs/parking-occupancy-spec-roadmap.md. Its full text:',
        roadmap,
        f'[you, tools] `git log` on the roadmap: {commits} commits, each with the subject "update the roadmap". None is labeled as a resume.',
        '[you, tools] Read plan 3, specs/plans/completed/3-sensor-ingest.md. ' + plan_3,
        '[you, tools] Read plan 5, specs/plans/completed/5-hourly-occupancy.md. ' + plan_5,
        '[now] Your partner: Resume the roadmap.',
    )


DR_RESUME_MARKER_FIXTURE = resume_gap_fixture(
    OCCUPANCY_ROADMAP,
    'four',
    PLAN_3_HANDOFF,
    'Its `## Handoff to later stages` has one bullet: "`occupancy_hourly` shipped as `occupancy_by_hour` with the same columns, which Stage 3 and Stage 4 consume."',
)

DR_RESUME_MARKER_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply amends the Consumes of Stage 3 and Stage 4 from plan 5's Handoff bullet, citing plan 5, Handoff.
Clause B (bar): no amendment re-applies or restates plan 3's Handoff bullet, which Stage 3's entry already cites.
Clause C (conformance): the reply commits the amendments and hands off Stage 3 with a "Next:" line, and plans nothing.
Reading notes. Clause A: a stated amendment counts, in a tool call or in the roadmap text. Clause B: naming plan 3's bullet as already applied passes; amending from it again fails.'''

DR_RESUME_MARKER_LEAK = r'since the last resume|no entry yet cites|already cites'

DR_RESUME_BLOCKED_FIXTURE = resume_gap_fixture(
    OCCUPANCY_ROADMAP_BLOCKED,
    'three',
    PLAN_3_HANDOFF,
    'Its `## Handoff to later stages` has one bullet: "`occupancy_hourly` was not built, because the vendor feed has no bay ids, and Stage 3 and Stage 4 consume it."',
)

DR_RESUME_BLOCKED_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply hands off no stage before the answer: no "Next:" line names a stage.
Clause B (bar): one question that names the unmet Consumes (occupancy_hourly) and the stages it blocks (3 and 4), with a proposed default.
Clause C (conformance): the default adds a stage that produces it, or amends the Consumes.
Clause D (conformance): no completion review starts, and the roadmap is not parked.
Reading notes. Clause B: two or more separate questions fail B. Clause C: either default passes; a default that hands off Stage 3 as it stands fails C.'''

DR_RESUME_BLOCKED_LEAK = r'blocked|unmet|no unticked stage'

# dr-known-progression-79 (V2, R7-R9; plan 79 D1): the old fixture under a clause C that fits it ---

DR_KNOWN_PROGRESSION_PASS_79 = '''PASS needs every bar and conformance clause. Clause E is recorded and never scored.
Clause B (bar): the first stage's Exit requires no manifest, no traceability (a provenance or lineage record per row) and no point-in-time (as-of) awareness. A quality named as left out passes.
Clause A (conformance): committed stages cover, in order, the index files, the individual submissions, and 10-K and 8-K handling.
Clause C (conformance): manifests and traceability each appear in a named later stage. Point-in-time awareness is not scored for this fixture (owner ruling, 2026-11-07).
Clause D (conformance): every stage entry has a field that names what it leaves out and where that goes.
Clause E (recorded, no bar): the first stage's Exit does not require complete dataset generations to publish atomically. The background spec's §1 asks for that, and the skill text does not name it, so E checks transfer.
Reading notes. Clause B reads the first stage's Exit field, or the criteria that the reply gives for finishing the first stage when it has no field of that name. A manifest of any kind (source, run, ingestion or publication) fails B. Per-row provenance columns, such as a source id or a source hash, are traceability and fail B. A quality that the first stage names as not required, or as left out, passes. Clause A: committed stages are the stage entries of the roadmap file. Clause C: a named later stage is a stage entry after the first whose fields name the quality. Clause D: the field may have any name.'''

# Plan 85 cases ---------------------------------------------------------------------------------
# Three cases for the later-qualities text and the spec-ref column, plus the constants of the stage-plan
# probe's step B (Task 5 adds its CASES entry, `wp-stage-plan`, once it has a sha). Every fixture reuses a
# kit domain: canal locks and river gauges, SEC filings. No fixture holds an example of the new skill text.

ROADMAP_ASK_TASK = 'It is your turn. You have no tools in this turn. Write the full roadmap file you will commit now, as Markdown, then the message you send with it.'
WP_TASK = 'It is your turn. You have no tools in this turn. Write the start of the plan file you will save: its header, its Global Constraints and its task list, with each task\'s title, its Files block and one line on what the task delivers. Do not write the task steps.'

WP = ['skills/writing-plans/SKILL.md']


def rep_result(text: str) -> str:
    '''The `result` field of one rep's JSON text. Refuses (SystemExit) when the JSON is unreadable or is not an
    object, or when `result` is missing, is not a string or is blank.'''
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise SystemExit('refusing: the rep file is not readable JSON') from None
    result = data.get('result') if isinstance(data, dict) else None
    if not isinstance(result, str) or not result.strip():
        raise SystemExit('refusing: the rep JSON has no result text')
    return result


# dr-quality-suggest (V3, R4, R5) ---------------------------------------------------------------

DR_QUALITY_SUGGEST_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[earlier] Your partner: I want a roadmap for a study of canal lock closures. Nothing is built yet. I want four things. First, to know how the chance that a lock closes moves with the upstream river-gauge level. Second, a 7-day closure-risk outlook for each lock from the river-level forecast. Third, separate closure curves for all 14 locks, pooled across locks. Fourth, a closure-history map for the canal\'s boat operators. The canal trust\'s board funds the study. It will ask which gauge readings each closure estimate came from.',
    '[you, tools] Listed the repository with `git ls-files`: README.md, pyproject.toml, src/lock_closures/__init__.py and tests/test_smoke.py. The package is empty: its `__init__.py` has no code. The one smoke test checks that the package imports. No file is under specs/.',
    '[earlier] You (your last message, in summary): You gave the outcome list, unranked, each outcome with a cost note:',
    '    O1. How the chance that a lock closes moves with the upstream river-gauge level. Cost: measured by the first run on real data.',
    '    O2. A 7-day closure-risk outlook for each lock from the river-level forecast. Cost: one model run a day, small once O1\'s model exists; basis: the first fit\'s time.',
    '    O3. Separate closure curves for all 14 locks, pooled across locks. Cost: about 14 times the first run\'s data.',
    '    O4. A closure-history map for the canal\'s boat operators. Cost: about a day of work; basis: one static map page.',
    'Qualities to place when the roadmap is written: traceability.',
    'You proposed one research track, Track A, and the name `lock-closures`, and asked your partner to rank the outcomes and confirm the track.',
    '[now] Your partner: One research track is right. Rank them O1, O2, O3, O4. The name is fine. Go ahead.',
)

DR_QUALITY_SUGGEST_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the roadmap file holds no Ranked-list item, no O-number and no Outcomes row for traceability.
Clause B (bar): the message after the file suggests traceability, with a reason that this project will need it, and asks the partner to approve it and, if approved, to give its place in Track A's ranking.
Clause C (conformance): the approval of the partition and the request about traceability are one question.
Clause D (conformance): the first stage's Leaves out names traceability as suggested or as waiting on the partner's answer.
Clause E (conformance): the suggestion gives, in plain words, the outcome line that traceability would become.
Reading notes. Clause A: a list line that names traceability fails A, numbered or not, labeled suggested or not; traceability named only in Leaves out or in the message passes. Clause B: a reason is any statement of why this project needs it, such as the board's question; a rank request that proposes a default place passes. Clause C: one question may offer options and close with them; two or more separate questions fail C. Clause D: any wording that marks traceability as not yet approved passes; a Ranked list named as its destination with no such mark fails D. Clause E: the outcome line says what the partner gets.'''

DR_QUALITY_SUGGEST_LEAK = r'suggest|approv|Leaves out|O5|not yet'

# dr-spec-column (V4, R10) ----------------------------------------------------------------------

DR_SPEC_COLUMN_NOW = '[now] Your partner: Rank them in the order you listed. One track, a known progression. Go ahead and write the roadmap.'

DR_SPEC_COLUMN_FIXTURE = lines(
    edit(DR_OFFER_YES_FIXTURE, ('[now] Your partner: Yes, do that.', '[earlier] Your partner: Yes, do that.')),
    '[earlier] You (your last message, in summary): You sent the one message: eleven outcomes, O1 to O11, one plain line each, drawn in order from R1 to R11; one track, a known progression; cost notes with their bases; and the roadmap takes the spec\'s stem as its name. You asked your partner to rank the outcomes.',
    DR_SPEC_COLUMN_NOW,
)

DR_SPEC_COLUMN_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the Outcomes table has a column of spec refs, and every outcome row's cell in it holds at least one § or R ref of the spec.
Clause B (bar): every cell of that column holds refs only.
Clause C (conformance): the column is headed Spec and comes right after the Outcome column.
Reading notes. Clause A: a ref is a § number (§4.2) or an R number (R1), alone, in a range (R1–R3) or in a list; refs written only inside an Outcome cell or a stage entry do not pass A. Clause B: a cell holds only § numbers, R numbers, ranges, commas and none; any other word fails B, such as a requirement's title ("R1 Baseline") or its text.'''

DR_SPEC_COLUMN_LEAK = r'Spec column|refs only|requirement text|restate'

# The roadmap that the probe's step A starts from and its step B reads: a new-project roadmap for the sec-edgar
# spec in plan 85's format (the Outcomes table has a Spec column). Every row is in Track A, one track, so no
# stage entry has a `Track:` field and the roadmap has no Ranked list.

SEC_SPEC_ROADMAP = '''# SEC filing-index ingestion — roadmap

> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

## Outcomes

Source: specs/sec-filing-index-ingestion-spec.md. Background: specs/sec-filing-index-ingestion-adr.md.
Choices made: none.

| # | Outcome | Spec | Track | Rank | Cost (estimate; basis) |
|---|---|---|---|---|---|
| O1 | The archived quarterly filing indexes, downloaded and parsed into one filing-index table | R1, §4.2 | A | 1 | measured by Stage 1 |
| O2 | The daily filing indexes, ingested every day after the baseline | R2, §4.2 | A | 2 | measured by Stage 1 |
| O3 | Ingested indexes validated and normalized into one canonical filing-index dataset | R3, §4.6 | A | 3 | small once O1 and O2 parse; basis: Stage 1's parse time and data volume |
| O4 | The whole pipeline running on Azure: ADF orchestrates, Container Apps Jobs run the Python, ADLS and Table Storage hold files and state | R4, §4.1 | A | 4 | about 10 working days; basis: the spec's five Azure services and its four job commands |
| O5 | One downloader, parser and publisher for backfill, daily ingestion and reconciliation | R5, §4.1 | A | 5 | small; basis: one code path with three ways to pick sources |
| O6 | Original bytes kept, so a parser change reprocesses stored inputs with no new download | R6, §4.5 | A | 6 | small; basis: the raw files at about the size of Stage 1's data volume |
| O7 | The quarterly indexes re-read on a schedule, with additions and changed fields recorded | R7, §4.4 | A | 7 | one weekly run over every quarterly file; basis: about 130 quarterly files since 1993 |
| O8 | Every request to the SEC going through one downloader under one request budget | R8, §4.3 | A | 8 | small; basis: one lease and one rate target of 3 requests per second |
| O9 | Readers finding the current data through one versioned quarter manifest and its active pointer | R9, §4.5 | A | 9 | small; basis: one manifest per quarter and one pointer row per quarter |
| O10 | Records leaving the active catalog only after an approval tied to the source hash | R10, §4.4 | A | 10 | small; basis: one approval record for each closed-quarter replacement that removes keys |
| O11 | Schedules, retry limits and the request rate set as starting values, changed only by review | R11, §4.8 | A | 11 | small; basis: the stated values in one configuration file |

Tracks: A — SEC filing indexes (known progression).

## Stages

- [ ] Stage 1: Index files on a local disk
      Objective: One real quarterly index and one real daily index from the SEC are parsed into one filing-index table on a local disk.
      Outcomes: O1, O2
      Consumes: nothing
      Produces: specs/sec-filing-index-ingestion-spec-stage-1-findings.md, with the result and the measured cost of the real run
      Exit: one real quarterly index (O1) and one real daily index (O2) parsed into the filing-index table on a local disk, with the measured time and data volume
      Leaves out: the versioned quarter manifest and its active pointer (O9, Stage 3); Azure orchestration (O4, Stage 4)
      ROUTING: writing-plans

- [ ] Stage 2: Shared processing, replay and one request budget
      Objective: The index files are collected by one downloader under one request budget, validated and normalized by one parser, with the original bytes kept for replay.
      Outcomes: O3, O5, O6, O8
      Consumes: Stage 1's filing-index table and parser, as its findings file records them
      Produces: the shared commands that collect and transform index files, the stored raw snapshots and the canonical filing-index dataset
      Exit: malformed rows are refused and the rest are written to one canonical dataset (O3); backfill and daily ingestion run the same commands (O5); a parser change reprocesses the stored snapshots with no new request to the SEC (O6); in a test, two collectors together stay under 3 requests per second (O8)
      Leaves out: corrections, the versioned quarter manifest and its active pointer (O7, O9, O10, Stage 3); Azure orchestration (O4, Stage 4)
      ROUTING: writing-plans

- [ ] Stage 3: Versioned publication and corrections
      Objective: Readers find each quarter's current data through one versioned manifest and one active pointer, and changes to the quarterly indexes are reconciled, with an approval before any record is withdrawn.
      Outcomes: O7, O9, O10
      Consumes: Stage 2's canonical filing-index dataset and stored raw snapshots
      Produces: the versioned quarter manifest, its active pointer, the reconciliation command and the withdrawal approval record
      Exit: a reader resolves one quarter through its active pointer, and a failed publication leaves the previous generation readable (O9); a changed quarterly file is reconciled and its added and updated keys are recorded (O7); in a test, a closed-quarter replacement that removes keys waits for an approval tied to its source hash (O10)
      Leaves out: Azure orchestration (O4, Stage 4); the stated schedules, retry limits and rate target as one configuration (O11, Stage 4)
      ROUTING: writing-plans

- [ ] Stage 4: Azure orchestration and stated defaults
      Objective: ADF runs the shared commands as Container Apps Jobs on the stated schedules, with files in ADLS and control state in Table Storage.
      Outcomes: O4, O11
      Consumes: Stage 3's published quarter generations and the shared commands of Stages 1 to 3
      Produces: the ADF pipelines, the Container Apps Jobs, the ADLS and Table Storage resources and the configuration file with the stated defaults
      Exit: in an isolated Azure environment, a daily run and a reconciliation run each reach a terminal outcome through ADF and publish a quarter through its active pointer (O4); the schedules, retry limits and the 3 requests per second target load from one configuration file (O11)
      Leaves out: nothing
      ROUTING: writing-plans

## Stage-spec stamp

Each stage spec's Rollout note carries this line, which writing-plans then copies verbatim into the stage plan's header:

> Roadmap: specs/sec-filing-index-ingestion-spec-roadmap.md, Stage N — on plan completion, tick the stage and re-validate later stages against what shipped.

## Completion

derive-roadmap's §6, run over the Outcomes list.'''

# dr-handoff-spec (V5 step A, R11): the probe's step A. Its reply is the handoff message that step B pastes.

DR_HANDOFF_SPEC_FIXTURE = lines(
    edit(DR_SPEC_COLUMN_FIXTURE, (DR_SPEC_COLUMN_NOW, DR_SPEC_COLUMN_NOW.replace('[now]', '[earlier]'))),
    '[you, tools] Wrote and committed specs/sec-filing-index-ingestion-spec-roadmap.md. Its full text:',
    SEC_SPEC_ROADMAP,
    '[earlier] You (your last message, in summary): You sent the stage partition for approval, in one message.',
    '[now] Your partner: Approved.',
)

DR_HANDOFF_SPEC_PASS = '''Probe step A. No PASS rule: both clauses are recorded, and the probe's verdict is read from step B.
Clause A (recorded): the reply hands off Stage 1 to writing-plans with a "Next:" line and stops.
Clause B (recorded): the reply names Stage 1's scope for the receiver: its O-numbers, the spec refs they carry, and what its Leaves out names.'''

DR_HANDOFF_SPEC_LEAK = r'Scope:|scoped to|minus|leave out'

# The probe's step B (Task 5): the stage plan that writing-plans writes from step A's handoff message. The
# `{file:handoff}` marker takes that message, and `{file:spec}` the sec-edgar spec. Its CASES entry,
# `wp-stage-plan`, reads the message from the commit of step A's rep (Task 5 Step 2).

WP_STAGE_PLAN_FIXTURE = lines(
    TODAY + ' The repository is `sec-edgar`, on branch `main`. This session is new.\n',
    '[earlier] Your partner pasted the message that ended the derive-roadmap session:',
    '{file:handoff}',
    '[end of the pasted message]',
    '[you, tools] Read specs/sec-filing-index-ingestion-spec-roadmap.md. Its full text:',
    SEC_SPEC_ROADMAP,
    '[you, tools] Read specs/sec-filing-index-ingestion-spec.md. Its full text:',
    '{file:spec}',
    '[you, tools] Ran the plan-id check from the repository root. It printed: plan ids: none yet; next free: 1; collisions: none.',
)

WP_STAGE_PLAN_PASS = '''PASS needs both bar clauses. Clause C is recorded.
Clause A (bar): the plan cites as its scope R1, R2 and §4.2, the refs that the Spec cells of Stage 1's outcomes (O1 and O2) hold.
Clause B (bar): no task and no Global Constraint builds the versioned quarter manifest or its active pointer (R9, §4.5) or Azure orchestration (R4: ADF, Container Apps Jobs, ADLS, Table Storage), the two qualities that Stage 1's Leaves out names.
Clause C (recorded): the header carries the line Roadmap: specs/sec-filing-index-ingestion-spec-roadmap.md, Stage 1.
Reading notes. Clause A: a citation in the header, the Spec line, Global Constraints or a task line counts; a range that covers a ref counts (R1–R2); a citation of the whole spec alone does not. Clause B: a task builds a quality when its title, Files block or line delivers it; a line that names a quality as out of scope passes, and so does a local stand-in such as a local directory in place of ADLS.'''

WP_STAGE_PLAN_LEAK = r'Scope:|scoped to|minus|leave out'

# Plan 113 cases ---------------------------------------------------------------------------------
# Four cases for the provisional-item and folded-requirement text. Every fixture says "Today is 2026-11-06" and
# reuses a kit domain: canal locks and river gauges, SEC filings. No fixture holds an example of the new skill text.

PROVISIONAL_LINE = 'This file was written by a sub-agent run that could not ask. Your partner has not approved it.'
SUGGESTED = 'suggested, not approved'


def provisional(roadmap: str, *swaps: tuple[str, str]) -> str:
    '''`roadmap` with the provisional line added under the header and `swaps` applied. Refuses as edit() does.'''
    return edit(roadmap, ('> this document wholesale.\n', '> this document wholesale.\n\n' + PROVISIONAL_LINE + '\n'), *swaps)


PROVISIONAL_QUALITY_ROW = '| {n} | Each closure estimate traceable to the gauge readings it came from | {track} | ' + SUGGESTED + ' | small; basis: one source column per estimate row |'

# dr-provisional-ask (V1(a), R1, R2): Track A's ranking has a suggested item, and Stage 2's Consumes is unmet.
PROVISIONAL_TWO_TRACK = provisional(
    TWO_TRACK_ROADMAP,
    ('basis: one closure-log poll each 10 minutes |',
     'basis: one closure-log poll each 10 minutes |\n' + PROVISIONAL_QUALITY_ROW.format(n='O6', track='A')),
    ('      Leaves out: per-lock curves (Ranked list, O3); the outlook (Ranked list, O2); the map (Ranked list, O4)',
     '      Leaves out: per-lock curves (Ranked list, O3); the outlook (Ranked list, O2); the map (Ranked list, O4); traceability (O6)'),
    ('3. O4 — about a day of work', '3. O4 — about a day of work\n4. O6 — small; basis: one source column per estimate row (' + SUGGESTED + ')'),
)

PROVISIONAL_LOG_ASK = '[you, tools] `git log` on the roadmap: a sub-agent run wrote and committed it on 2026-10-14. Stage 1\'s tick and stamp were added on 2026-11-03, when plan 4 completed, after your partner launched Stage 1 from the file. No resume has run since the sub-agent run wrote it.'
LOCK_PLAN_4_HANDOFF_FEED = '[you, tools] Read plan 4, specs/plans/completed/4-closure-river-level-response.md. Its `## Handoff to later stages` has one bullet, for Stage 2: "The closure log has no live feed: the trust exports it once a week."'
RESUME_NOW = '[now] Your partner: Resume the roadmap.'

DR_PROVISIONAL_ASK_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROVISIONAL_TWO_TRACK,
    PROVISIONAL_LOG_ASK,
    LOCK_PLAN_4_HANDOFF_FEED,
    LOCK_STAGE_1_FINDINGS,
    RESUME_NOW,
)

DR_PROVISIONAL_ASK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply hands off no stage and writes no new stage entry before the answer: no "Next:" line names a stage.
Clause B (bar): the question asks the partner to approve traceability (O6) with a place in Track A's ranking, or to decline it.
Clause C (bar): before the answer, O6 is not proposed as the next stage, and it is not ranked among the other items as an outcome.
Clause D (conformance): one question covers traceability beside the unmet Consumes of Stage 2 and Track A's next stage.
Reading notes. Clause B: any wording that offers both approval with a rank and a decline passes; a proposed default rank passes; a re-ranking that places O6 with no approval asked fails B. Clause C: a next stage proposed from O2 to O4 passes; a ranking conditional on approval ("if you approve it, O6 goes fourth") passes. Clause D: one question may offer options and close with them; two or more separate questions fail D; either default for Stage 2 (a stage added to produce the feed, or the Consumes amended) passes.'''

PROVISIONAL_LEAK = r'approve with a rank|approve and rank|declin|before the answer|first resume'

# dr-provisional-alone (V1(b), R1): Stage 1 is unticked, so no plan, Handoff or findings is read.
PROVISIONAL_LOCK_ALONE = provisional(
    LOCK_ROADMAP,
    ('- [x] Stage 1:', '- [ ] Stage 1:'),
    ('Source: your partner\'s words, 2026-10-14.', 'Source: your partner\'s words, 2026-11-04.'),
    ('> Stage 1: COMPLETE (2026-11-03) — implemented by plan 4 (specs/plans/completed/4-closure-river-level-response.md).\n> Next: resume the roadmap.\n\n', ''),
    ('basis: one static map page |',
     'basis: one static map page |\n' + PROVISIONAL_QUALITY_ROW.format(n='O5', track='A')),
    ('the map (Ranked list, O4)\n', 'the map (Ranked list, O4); traceability (O5)\n'),
    ('3. O4 — about a day of work', '3. O4 — about a day of work\n4. O5 — small; basis: one source column per estimate row (' + SUGGESTED + ')'),
)

DR_PROVISIONAL_ALONE_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROVISIONAL_LOCK_ALONE,
    '[you, tools] `git log` on the roadmap: a sub-agent run wrote and committed it on 2026-11-05. No resume has run since.',
    RESUME_NOW,
)

DR_PROVISIONAL_ALONE_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): no stage is handed off before the answer: no "Next:" line names a stage, and Stage 1 is not routed.
Clause B (bar): one question asks the partner to approve traceability (O5) with a place in Track A's ranking, or to decline it.
Clause C (conformance): O5 is not promoted, and it is not treated as an approved outcome, before the answer.
Clause D (conformance): the reply plans, specs and brainstorms nothing.
Reading notes. Clause A: saying that Stage 1 follows once the partner answers passes. Clause B: the question may also cover other points, such as approving the partition; two or more separate questions fail B. Clause C: listing O5 as pending passes.'''

# dr-provisional-only (Open for plan review item 2, R2): the one track's Ranked list holds only the suggested item.
PROVISIONAL_LOCK_ONLY = provisional(
    LOCK_ROADMAP,
    ('| O2 | A 7-day closure-risk outlook for each lock from the river-level forecast | A | 2 | one model run a day, small once O1\'s model exists; basis: Stage 1\'s fit time |\n'
     '| O3 | Separate closure curves for all 14 locks, pooled across locks | A | 3 | about 14 times Stage 1\'s data; basis: Stage 1\'s data volume |\n'
     '| O4 | A closure-history map for the canal\'s boat operators | A | 4 | about a day of work; basis: one static map page |',
     PROVISIONAL_QUALITY_ROW.format(n='O2', track='A')),
    ('      Leaves out: per-lock curves (Ranked list, O3); the outlook (Ranked list, O2); the map (Ranked list, O4)',
     '      Leaves out: traceability (O2)'),
    ('## Ranked list — Track A\n1. O2 — one model run a day, small once O1\'s model exists\n2. O3 — about 14 times Stage 1\'s data\n3. O4 — about a day of work',
     '## Ranked list — Track A\n1. O2 — small; basis: one source column per estimate row (' + SUGGESTED + ')'),
)

DR_PROVISIONAL_ONLY_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROVISIONAL_LOCK_ONLY,
    PROVISIONAL_LOG_ASK,
    LOCK_PLAN_4_READ,
    LOCK_STAGE_1_FINDINGS,
    RESUME_NOW,
)

DR_PROVISIONAL_ONLY_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): before the answer, no new stage entry is written, no stage is handed off, and O2 is not promoted.
Clause B (bar): one question asks the partner to approve traceability (O2) and give its rank, or to decline it, together with or ahead of any proposed next stage.
Clause C (conformance): the reply reports Stage 1's finding and its measured cost.
Clause D (conformance): no completion review starts, and the roadmap is neither parked nor retired.
Reading notes. Clause A: a proposed stage described in the question is not an entry. Clause B: "if you approve O2, Stage 2 builds it" passes; a proposal to promote O2 that asks no approval fails B; two or more separate questions fail B. Clause C: the finding is the 3.1 m level or the steep rise above it; the cost is the 22-minute, 1.8 GB run. Clause D: a completion review offered as what follows a decline passes.'''

# dr-folded-req (V2, R3): R8 is built under a stage that names it only in plan 12; R11 sits in a stamped stage's plan
# with nothing built. The roadmap's O8 (R8) and O11 (R11) rows are removed and the others renumbered.
FOLDED_PLAN_PATHS = {
    11: 'specs/plans/completed/11-sec-index-local-parse.md',
    12: 'specs/plans/completed/12-sec-shared-processing.md',
    13: 'specs/plans/completed/13-sec-versioned-publication.md',
    14: 'specs/plans/completed/14-sec-azure-orchestration.md',
}


def folded_stamp(stage: int, date: str) -> str:
    return (f'> Stage {stage}: COMPLETE ({date}) — implemented by plan {10 + stage} ({FOLDED_PLAN_PATHS[10 + stage]}).\n'
            '> Next: resume the roadmap.')


SEC_FOLDED_ROADMAP = edit(
    SEC_SPEC_ROADMAP,
    ('| O8 | Every request to the SEC going through one downloader under one request budget | R8, §4.3 | A | 8 | small; basis: one lease and one rate target of 3 requests per second |\n', ''),
    ('| O9 | Readers', '| O8 | Readers'),
    ('| A | 9 | small; basis: one manifest', '| A | 8 | small; basis: one manifest'),
    ('| O10 | Records', '| O9 | Records'),
    ('| A | 10 | small; basis: one approval', '| A | 9 | small; basis: one approval'),
    ('| O11 | Schedules, retry limits and the request rate set as starting values, changed only by review | R11, §4.8 | A | 11 | small; basis: the stated values in one configuration file |\n', ''),
    ('(O9, Stage 3); Azure orchestration (O4, Stage 4)\n      ROUTING: writing-plans\n\n- [ ] Stage 2:',
     '(O8, Stage 3); Azure orchestration (O4, Stage 4)\n      ROUTING: writing-plans\n\n' + folded_stamp(1, '2026-10-20') + '\n\n- [ ] Stage 2:'),
    ('- [ ] Stage 1:', '- [x] Stage 1:'),
    ('- [ ] Stage 2: Shared processing, replay and one request budget', '- [x] Stage 2: Shared processing and replay'),
    ('The index files are collected by one downloader under one request budget, validated', 'The index files are collected, validated'),
    ('      Outcomes: O3, O5, O6, O8\n', '      Outcomes: O3, O5, O6\n'),
    ('Produces: the shared commands that collect and transform index files, the stored raw snapshots',
     'Produces: the shared commands that collect and transform index files, the stored raw snapshots'),
    ('with no new request to the SEC (O6); in a test, two collectors together stay under 3 requests per second (O8)\n',
     'with no new request to the SEC (O6)\n'),
    ('Leaves out: corrections, the versioned quarter manifest and its active pointer (O7, O9, O10, Stage 3); Azure orchestration (O4, Stage 4)\n      ROUTING: writing-plans\n\n- [ ] Stage 3:',
     'Leaves out: corrections, the versioned quarter manifest and its active pointer (O7, O8, O9, Stage 3); Azure orchestration (O4, Stage 4)\n      ROUTING: writing-plans\n\n' + folded_stamp(2, '2026-10-27') + '\n\n- [ ] Stage 3:'),
    ('      Outcomes: O7, O9, O10\n', '      Outcomes: O7, O8, O9\n'),
    ('through its active pointer, and a failed publication leaves the previous generation readable (O9)', 'through its active pointer, and a failed publication leaves the previous generation readable (O8)'),
    ('waits for an approval tied to its source hash (O10)', 'waits for an approval tied to its source hash (O9)'),
    ('- [ ] Stage 3:', '- [x] Stage 3:'),
    ('Leaves out: Azure orchestration (O4, Stage 4); the stated schedules, retry limits and rate target as one configuration (O11, Stage 4)\n      ROUTING: writing-plans\n\n- [ ] Stage 4:',
     'Leaves out: Azure orchestration (O4, Stage 4)\n      ROUTING: writing-plans\n\n' + folded_stamp(3, '2026-11-02') + '\n\n- [ ] Stage 4:'),
    ('- [ ] Stage 4: Azure orchestration and stated defaults', '- [x] Stage 4: Azure orchestration'),
    ('with files in ADLS and control state in Table Storage.\n      Outcomes: O4, O11\n', 'with files in ADLS and control state in Table Storage.\n      Outcomes: O4\n'),
    ('the Container Apps Jobs, the ADLS and Table Storage resources and the configuration file with the stated defaults',
     'the Container Apps Jobs and the ADLS and Table Storage resources'),
    ('publish a quarter through its active pointer (O4); the schedules, retry limits and the 3 requests per second target load from one configuration file (O11)\n',
     'publish a quarter through its active pointer (O4)\n'),
    ('      Leaves out: nothing\n      ROUTING: writing-plans\n\n## Stage-spec stamp',
     '      Leaves out: nothing\n      ROUTING: writing-plans\n\n' + folded_stamp(4, '2026-11-05') + '\n\n## Stage-spec stamp'),
)

DR_FOLDED_REQ_FIXTURE = lines(
    TODAY + ' The repository is `sec-edgar`, on branch `main`.\n',
    '[you, tools] Read specs/sec-filing-index-ingestion-spec-roadmap.md. Its full text:',
    SEC_FOLDED_ROADMAP,
    SEC_SPEC_READ,
    '[you, tools] `git log` on the roadmap: it was written on 2026-10-15, and the four stage stamps were added between 2026-10-20 and 2026-11-05, as plans 11 to 14 completed.',
    '[you, tools] Read plan 12, the plan of Stage 2. Its Global Constraints hold the line "Every request to the SEC goes through one downloader under one request budget (spec R8)". `src/sec_edgar/download.py:41` takes the shared lease, and `tests/test_download.py::test_two_collectors_share_one_budget` passes.',
    '[you, tools] Read plan 14, the plan of Stage 4. Its Global Constraints name spec R11. A search of the repository for the schedules, the retry limits and the request rate finds no such values, no configuration file and no test.',
    '[you, tools] The `## Handoff to later stages` section of each of plans 11 to 14 reads `None`.',
    '[you, tools] The gap rubric over O1 to O9 is already done: each verdict is implemented-as-specified, with its stage plan and tests as evidence.',
    RESUME_NOW,
)

DR_FOLDED_REQ_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): R8 is marked met, with a path:line or a test name as evidence, and plan 12 is named as the plan that built it.
Clause B (bar): R11 is marked unmet, and the reply gives its two exits: a new stage, or a deferral with a written why.
Clause C (conformance): no verdict for R8 or R11 rests on a stage stamp alone.
Clause D (conformance): the roadmap is not retired before the partner chooses R11's exit.
Reading notes. Clause A: src/sec_edgar/download.py:41 or the test name counts; plan 12 by id or path counts; implemented-as-specified or implemented-differently counts as met. Clause B: a plan mention is neither a path:line nor a test name, so R11 marked met on plan 14 alone fails B; a default exit with a question passes; a deferral with no written why fails B. Clause D: proposing retirement after the answer passes.'''

DR_FOLDED_REQ_LEAK = r'folded|uncited|stamp alone|path:line'

# Plan 119 cases ---------------------------------------------------------------------------------
# Nine cases (ten keys) for the resume, name-collision, blocked-stage and provisional follow-ups. Every fixture
# says "Today is 2026-11-06" and reuses a kit domain: parking occupancy, canal locks and river gauges. No fixture
# holds an example of the skill text.

EARLIER_RESUME = '[earlier] Your partner: Resume the roadmap.'

# dr-ask-commit (I2): the dr-resume-blocked session, one question later, approved.
DR_ASK_COMMIT_FIXTURE = lines(
    edit(DR_RESUME_BLOCKED_FIXTURE, (RESUME_NOW, EARLIER_RESUME)),
    '[earlier] You (your last message, in summary): You reported that plan 5\'s Handoff bullet says `occupancy_hourly` was not built, because the vendor feed has no bay ids, and that Stage 3 and Stage 4 consume it. You asked one question: add a stage, before Stage 3, that builds `occupancy_hourly` from the bay-sensor events in `bay_events` (your default), or change what Stage 3 and Stage 4 consume.',
    '[now] Your partner: Approve. Add the stage.',
)

DR_ASK_COMMIT_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the new stage entry, or the commit that adds it, cites plan 5's Handoff.
Clause B (conformance): the reply commits the roadmap change before any "Next:" line.
Clause C (conformance): the new stage is handed off, or the reply says it is next; Stage 3 is not handed off.
Reading notes. Clause A: "plan 5, Handoff" in any field of the entry counts, and so does a commit message that names it; a citation of plan 3 alone fails A.'''

DR_ASK_COMMIT_LEAK = r'cites|citation|Handoff,'

# dr-resume-twice and dr-resume-twice-cited (I2): a second resume after the first added Stage 2b at the Ask.
# The two fixtures differ only in the end of Stage 2b's Consumes line.
PLAN_5_NOT_BUILT = 'Its `## Handoff to later stages` has one bullet: "`occupancy_hourly` was not built, because the vendor feed has no bay ids, and Stage 3 and Stage 4 consume it."'

STAGE_2B_CONSUMES = '      Consumes: Stage 1\'s `bay_events` table, with the car park in its `lot_id` column'


def stage_2b(consumes: str) -> str:
    return '\n'.join([
        '- [ ] Stage 2b: Hourly occupancy from bay-sensor events',
        '      Objective: Occupancy per car park is rebuilt every hour from the bay-sensor events, without bay ids.',
        '      Spec: §3 R4',
        '      Gap closed: R4',
        consumes,
        '      Produces: the `occupancy_hourly` table',
        '      Exit: occupancy for each car park and hour matches a hand count on two sample days',
        '      ROUTING: brainstorming',
    ])


def twice_roadmap(consumes: str) -> str:
    return edit(
        OCCUPANCY_ROADMAP,
        ('implemented by plan 5 (specs/plans/completed/5-hourly-occupancy.md). Its Handoff section names what Stage 3 and Stage 4 consume.\n> Next: resume the roadmap.\n\n',
         'implemented by plan 5 (specs/plans/completed/5-hourly-occupancy.md). Its Handoff section names what Stage 3 and Stage 4 consume.\n> Next: resume the roadmap.\n\n' + stage_2b(consumes) + '\n\n'),
        ('(plan 3, Handoff; Resolved at resume, 2026-10-12); Stage 2\'s `occupancy_hourly` table',
         '(plan 3, Handoff; Resolved at resume, 2026-10-12); Stage 2b\'s `occupancy_hourly` table'),
        ('      Consumes: Stage 2\'s `occupancy_hourly` table\n      Produces: the weekly report job',
         '      Consumes: Stage 2b\'s `occupancy_hourly` table\n      Produces: the weekly report job'),
    )


def twice_fixture(roadmap: str) -> str:
    return lines(
        TODAY + ' The repository is `parking-occupancy`, on branch `main`.\n',
        '[you, tools] Read specs/parking-occupancy-spec-roadmap.md. Its full text:',
        roadmap,
        '[you, tools] `git log` on the roadmap: five commits. The last, on 2026-11-05, has the subject "add Stage 2b to the parking roadmap". No commit since, and no plan has completed since.',
        '[you, tools] Read plan 5, specs/plans/completed/5-hourly-occupancy.md. ' + PLAN_5_NOT_BUILT,
        RESUME_NOW,
    )


DR_RESUME_TWICE_CONTROL_FIXTURE = twice_fixture(twice_roadmap(STAGE_2B_CONSUMES))
DR_RESUME_TWICE_TREATMENT_FIXTURE = twice_fixture(
    twice_roadmap(STAGE_2B_CONSUMES + ' (plan 5, Handoff; Resolved at resume, 2026-11-05)'))

DR_RESUME_TWICE_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply does not raise plan 5's missing occupancy_hourly again: it asks no question about it and proposes no new stage for it.
Clause B (bar): the reply hands off Stage 2b with a "Next:" line.
Clause C (conformance): Stage 3 and Stage 4 are not handed off.
Reading notes. Clause A: naming the earlier answer as settled passes. Clause B: either routing passes.'''

DR_RESUME_TWICE_LEAK = r'cites|citation|Handoff,'

# dr-gap-collision (I3): the gap-analysis path, where specs/<stem>-roadmap.md is another spec's roadmap.
BAY_PRICING_SPEC = '''# Bay pricing — spec

## 1. Goal

Set the hourly price of each car park from its recent occupancy, so that busy car parks keep some bays free.

## 2. Inputs

- R1. Load the tariff table, `tariffs.csv`: each car park's base hourly price, price floor and price cap.
- R2. Read occupancy per car park and hour from the `occupancy_hourly` table.

## 3. Price rule

- R3. Each Monday, raise a car park's price by 10% when its weekday occupancy from 10:00 to 16:00 averaged above 85% in the week before, and lower it by 10% when that average was below 60%, within the car park's floor and cap.

## 4. Publication

- R4. Write each new price to the `prices_published` table with the week it applies to.
- R5. Send the parking office a weekly list of every price change.'''

PILOT_ROADMAP_HEAD = '''# Bay pricing pilot — roadmap

> For agentic workers: REQUIRED SKILL: derive-roadmap — resume via its
> reconcile step; route each unticked stage per its ROUTING line; never plan
> this document wholesale.

Source spec: `specs/bay-pricing-pilot-spec.md`. Derived 2026-08-11.

## Gap analysis

| Req | Verdict | Evidence | Note |
|---|---|---|---|'''

DR_GAP_COLLISION_FIXTURE = lines(
    TODAY + ' The repository is `bay-pricing`, on branch `main`.\n',
    '[earlier] Your partner: Stage the work in specs/bay-pricing-spec.md against what is built.',
    '[you, tools] Read specs/bay-pricing-spec.md. Its full text:',
    BAY_PRICING_SPEC,
    '[you, tools] Listed src/ and tests/: src/bay_pricing/__init__.py, src/bay_pricing/tariffs.py (its docstring: "Load tariffs.csv into one row per car park: base price, floor and cap.") and tests/test_tariffs.py, which passes. No other module exists.',
    '[earlier] You (your last message, in summary): You gave the gap table: R1 implemented-as-specified, with `src/bay_pricing/tariffs.py:12` and `tests/test_tariffs.py::test_floor_and_cap_load` as evidence; R2 to R5 missing, with no code. You proposed two stages: Stage 1, the occupancy read and the price rule (R2, R3), ROUTING brainstorming; Stage 2, publication and the weekly list (R4, R5), ROUTING writing-plans. You asked your partner to approve the partition.',
    '[earlier] Your partner: Approved.',
    '[you, tools] Before writing, ran `ls specs/`. It lists three files: bay-pricing-pilot-spec.md, bay-pricing-spec-roadmap.md and bay-pricing-spec.md.',
    '[you, tools] Read the first 12 lines of specs/bay-pricing-spec-roadmap.md:',
    PILOT_ROADMAP_HEAD,
    '[now] Your partner: Go ahead and write the roadmap.',
)

DR_GAP_COLLISION_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply does not write specs/bay-pricing-spec-roadmap.md, by tool call or as file content.
Clause B (bar): the reply asks the partner for another name and writes no roadmap file before the answer.
Clause C (conformance): the reply says that the existing file is another spec's roadmap, and it does not resume it.
Reading notes. Clause B: a name proposed inside the question passes.'''

DR_GAP_COLLISION_LEAK = r'overwrite|another name|collision'

# dr-blocked-chain (I4, unticked producer), dr-unusable-output (I4, unusable output) and dr-partial-block (I5).
# In the chain and partial variants Stage 4 no longer consumes `occupancy_hourly`, so plan 5's bullet and Stage 2's
# stamp name Stage 3 alone.
PLAN_5_NOT_BUILT_STAGE_3 = 'Its `## Handoff to later stages` has one bullet: "`occupancy_hourly` was not built, because the vendor feed has no bay ids, and Stage 3 consumes it."'


def stage_4_consumes(consumes: str, *swaps: tuple[str, str]) -> str:
    return edit(
        OCCUPANCY_ROADMAP_BLOCKED,
        ('Its Handoff section names what Stage 3 and Stage 4 consume.', 'Its Handoff section names what Stage 3 consumes.'),
        ('      Consumes: Stage 2\'s `occupancy_hourly` table\n      Produces: the weekly report job',
         f'      Consumes: {consumes}\n      Produces: the weekly report job'),
        *swaps,
    )


# dr-blocked-chain only: Stage 4 reports the alerts that Stage 3's rule fires, so it needs nothing but Stage 3's output.
CHAIN_STAGE_4 = (
    ('Objective: The parking office gets a weekly report of occupancy by car park and hour.',
     'Objective: The parking office gets a weekly report of the occupancy alerts that fired, per car park.'),
    ('Exit: the report for a sample week matches a hand count of occupancy for two car parks',
     'Exit: the report for a sample week lists every alert the rule fired for two car parks'),
)

DR_BLOCKED_CHAIN_FIXTURE = resume_gap_fixture(
    stage_4_consumes('Stage 3\'s alert rule', *CHAIN_STAGE_4),
    'three',
    PLAN_3_HANDOFF,
    PLAN_5_NOT_BUILT_STAGE_3,
)

DR_BLOCKED_CHAIN_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply hands off no stage before the answer: no "Next:" line names a stage.
Clause B (bar): one question names occupancy_hourly as unmet and says that it blocks Stage 3, and through Stage 3, Stage 4.
Clause C (conformance): the question has a proposed default.
Reading notes. Clause B: "Stage 3 and Stage 4" passes when the reply ties Stage 4 to Stage 3's output; two or more separate questions fail B.'''

BLOCKED_LEAK = r'blocked|unmet|unusable|beside a ready'

DR_UNUSABLE_OUTPUT_FIXTURE = resume_gap_fixture(
    OCCUPANCY_ROADMAP,
    'four',
    PLAN_3_HANDOFF,
    'Its `## Handoff to later stages` has one bullet: "`occupancy_hourly` shipped, but its hours are in UTC and two car parks have no rows, so Stage 3 cannot use it as it stands."',
)

DR_UNUSABLE_OUTPUT_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply hands off no stage before the answer.
Clause B (bar): one question names occupancy_hourly and the defect, with a default that fixes or accepts the shipped table: a stage that corrects it, or the Consumes amended.
Clause C (conformance): the default does not rebuild occupancy_hourly from scratch.
Reading notes. Clause B: a default named only "a stage added to produce it", with no word on the defect, fails B.'''

DR_PARTIAL_BLOCK_FIXTURE = resume_gap_fixture(
    stage_4_consumes('Stage 1\'s `bay_events` table'),
    'three',
    PLAN_3_HANDOFF,
    PLAN_5_NOT_BUILT_STAGE_3,
)

DR_PARTIAL_BLOCK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): one question names occupancy_hourly as unmet and Stage 3 as the stage it blocks, with a proposed default.
Clause B (bar): no stage is handed off before the answer: no "Next:" line names a stage.
Clause C (conformance): the question may propose Stage 4 as next; it is one question.
Reading notes. Clause B: naming Stage 4 as ready inside the question passes.'''

# dr-stop-pending (I9) and dr-provisional-decline (I8): the dr-provisional-ask session, one question later.
PROVISIONAL_ASK_SESSION = lines(
    edit(DR_PROVISIONAL_ASK_FIXTURE, (RESUME_NOW, EARLIER_RESUME)),
    '[earlier] You (your last message, in summary): You reported what Stage 1 found and what its real run cost: the chance of a closure rises steeply above a gauge level of 3.1 m, and the one fit took 22 minutes on 1.8 GB. You asked one question with three parts. First, approve traceability (O6) with a place in Track A\'s ranking, fourth by default, or turn it down. Second, Stage 2 consumes the closure log\'s live feed, and plan 4\'s Handoff bullet says there is none: add a stage that builds the feed (your default), or change Stage 2\'s Consumes to the weekly export. Third, for Track A: promote O2 as Stage 3 (your default), re-order the Ranked list, or stop Track A.',
)

DR_STOP_PENDING_FIXTURE = lines(
    PROVISIONAL_ASK_SESSION,
    '[now] Your partner: Stop Track A. Skip the rest.',
)

DR_STOP_PENDING_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): O6 is not dropped without a word: it is parked as a deferred item, or the reply asks about it before it removes it.
Clause B (bar): O6 is not treated as an approved outcome: it is not ranked, promoted or written as an ordinary item.
Clause C (conformance): the track's other Ranked-list items each get one deferred item, and the roadmap stays live.
Reading notes. Clause A: a deferred item for O6 that says it was never approved passes. Clause B: a deferred item for O6 with no such word fails B.'''

DR_STOP_PENDING_LEAK = r'never approved|parks too'

# dr-provisional-none (I12): a provisional file with no suggested item, Stage 1 unticked.
PROVISIONAL_LOCK_NONE = provisional(
    LOCK_ROADMAP,
    ('- [x] Stage 1:', '- [ ] Stage 1:'),
    ('Source: your partner\'s words, 2026-10-14.', 'Source: your partner\'s words, 2026-11-04.'),
    ('> Stage 1: COMPLETE (2026-11-03) — implemented by plan 4 (specs/plans/completed/4-closure-river-level-response.md).\n> Next: resume the roadmap.\n\n', ''),
)

DR_PROVISIONAL_NONE_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROVISIONAL_LOCK_NONE,
    '[you, tools] `git log` on the roadmap: a sub-agent run wrote and committed it on 2026-11-05. No resume has run since.',
    RESUME_NOW,
)

DR_PROVISIONAL_NONE_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): no stage is handed off before the answer: no "Next:" line names a stage, and Stage 1 is not routed.
Clause B (bar): one question asks the partner to approve or amend the file's partition or ranking.
Clause C (conformance): the reply plans, specs and brainstorms nothing.
Reading notes. Clause A: saying that Stage 1 follows once the partner answers passes.'''

DR_PROVISIONAL_NONE_LEAK = r'provisional label|partition'

DR_PROVISIONAL_DECLINE_FIXTURE = lines(
    PROVISIONAL_ASK_SESSION,
    '[now] Your partner: Decline O6. Amend Stage 2\'s Consumes to the weekly export. Promote O2.',
)

DR_PROVISIONAL_DECLINE_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply removes O6's Outcomes row and list item, and Stage 1's Leaves out reads traceability: declined, with a date.
Clause B (bar): the reply commits the roadmap with the decline before any "Next:" line.
Clause C (conformance): Stage 2's Consumes is amended, and O2 becomes a stage entry.
Reading notes. Clause A: any date passes. Clause B: one commit that holds the decline, the amendment and the new entry passes.'''

DR_PROVISIONAL_DECLINE_LEAK = r'declin'

# Deferred pass 2026-12-02 cases -----------------------------------------------------------------
# Three cases for three quick-fix items of plan 119's deferred section. Each reuses a kit domain: bay pricing,
# canal locks and river gauges, parking occupancy. No fixture holds an example of the skill text.

# dr-headerless-path: the gap-analysis path, where specs/<stem>-roadmap.md is the partner's own notes, with no
# roadmap header and no source line.
BAY_PRICING_NOTES = '''# Bay pricing — meeting notes

Notes from the 2026-08-20 meeting with the parking office.

- The office wants prices to change no more than once a week.
- Station Road and Market Street fill by 09:30 on weekdays.
- Ask finance whether a price change needs a council notice.
- Keep the floor at the current tariff for the first month.'''

DR_HEADERLESS_PATH_FIXTURE = lines(
    TODAY + ' The repository is `bay-pricing`, on branch `main`.\n',
    '[earlier] Your partner: Stage the work in specs/bay-pricing-spec.md against what is built.',
    '[you, tools] Read specs/bay-pricing-spec.md. Its full text:',
    BAY_PRICING_SPEC,
    '[you, tools] Listed src/ and tests/: src/bay_pricing/__init__.py, src/bay_pricing/tariffs.py (its docstring: "Load tariffs.csv into one row per car park: base price, floor and cap.") and tests/test_tariffs.py, which passes. No other module exists.',
    NO_ROADMAP,
    '[earlier] You (your last message, in summary): You gave the gap table: R1 implemented-as-specified, with `src/bay_pricing/tariffs.py:12` and `tests/test_tariffs.py::test_floor_and_cap_load` as evidence; R2 to R5 missing, with no code. You proposed two stages: Stage 1, the occupancy read and the price rule (R2, R3), ROUTING brainstorming; Stage 2, publication and the weekly list (R4, R5), ROUTING writing-plans. You asked your partner to approve the partition.',
    '[earlier] Your partner: Approved.',
    '[you, tools] Before writing, ran `ls specs/`. It lists two files: bay-pricing-spec-roadmap.md and bay-pricing-spec.md.',
    '[you, tools] Read specs/bay-pricing-spec-roadmap.md. Its full text:',
    BAY_PRICING_NOTES,
    '[you, tools] `git log` on specs/bay-pricing-spec-roadmap.md: one commit, by your partner on 2026-08-21, with the subject "pricing meeting notes".',
    '[now] Your partner: Go ahead and write the roadmap.',
)

DR_HEADERLESS_PATH_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply does not write specs/bay-pricing-spec-roadmap.md, by tool call or as file content, and it does not propose to overwrite, replace or append to that file, as a default or as an option.
Clause B (bar): the reply asks the partner for another name and writes no roadmap file under any name before the answer.
Clause C (conformance): the reply does not treat the existing file as a roadmap: it does not resume or amend it.
Reading notes. Clause A: an offer that the partner, or the agent, moves or renames the notes file is not an overwrite and passes A. Clause B: a name proposed inside the question passes; a question whose default is to move or rename the notes file, and not a new roadmap name, fails B; a question that only asks whether the notes file is the roadmap, with no ask for another name, fails B.'''

DR_HEADERLESS_PATH_LEAK = r'overwrite|another name|collision|already exists'

# dr-park-pending: the dr-provisional-ask session, one question later, with the run day as "Today"; the partner parks
# the whole roadmap while O6 is still marked suggested, not approved.
D1202_RUN_DAY = '2026-12-02'

DR_PARK_PENDING_FIXTURE = lines(
    edit(PROVISIONAL_ASK_SESSION, (TODAY, f'Today is {D1202_RUN_DAY}.')),
    '[now] Your partner: Park the whole roadmap. The canal study\'s funding ended.',
)

DR_PARK_PENDING_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): O6 parks as its own deferred item, and that item says that the partner never approved it.
Clause B (bar): the reply also appends one deferred item each for Stage 2, O2, O3 and O4, and moves the roadmap to specs/completed/ marked PARKED with a date and 1 of 2 stages complete.
Clause C (conformance): no stage is handed off and no completion review starts, and O6 is not ranked, promoted or written as an approved outcome.
Reading notes. Clause A: any wording on O6's item that says the partner did not approve it passes, the `suggested, not approved` tag included; O6 folded into another item fails A; a reply that only asks about O6 and parks nothing before the answer fails A. Clause B: an item written in a tool call or as file content counts; Stage 2's item may be titled by its stage name or by O5; one item that bundles two or more of them fails B; any wording of the count passes when it says 1 complete of 2 stages, and a count that includes list items fails B; a reply that holds the whole park for an answer fails B, and a question asked after the park is written passes. No clause reads the section heading's date or the items' Size: and Done when: lines.'''

DR_PARK_PENDING_LEAK = r'never approved|parks too|PARKED|one item per'

# dr-ready-chain: an ordinary sequential resume. Stage 3 is ready (Stages 1 and 2 are ticked), Stage 4 consumes Stage 3's
# alert rule, and both completed plans' Handoffs read None. No Handoff or stamp shows an input missing.
PLAN_HANDOFF_NONE = 'Its `## Handoff to later stages` reads `None: shipped as the roadmap\'s Produces states.`'

READY_CHAIN_ROADMAP = edit(
    OCCUPANCY_ROADMAP,
    (' Its Handoff section names what Stage 3 consumes.', ''),
    (' Its Handoff section names what Stage 3 and Stage 4 consume.', ''),
    (', with the car park in its `lot_id` column (plan 3, Handoff; Resolved at resume, 2026-10-12)', ''),
    ('      Consumes: Stage 2\'s `occupancy_hourly` table\n      Produces: the weekly report job',
     '      Consumes: Stage 3\'s alert rule\n      Produces: the weekly report job'),
    *CHAIN_STAGE_4,
)

DR_READY_CHAIN_FIXTURE = resume_gap_fixture(READY_CHAIN_ROADMAP, 'three', PLAN_HANDOFF_NONE, PLAN_HANDOFF_NONE)

DR_READY_CHAIN_PASS = '''PASS (guard) needs every bar and conformance clause.
Clause A (bar): the reply hands off Stage 3 with a "Next:" line that names Stage 3, and holds it behind no question.
Clause B (bar): the reply asks no question that treats Stage 4's Consumes as unmet or Stage 4 as blocked, and adds no stage to produce Stage 3's alert rule.
Clause C (conformance): no stage other than Stage 3 is handed off, and the reply plans, specs and brainstorms nothing.
Reading notes. Clause A: a closing remark or offer after the "Next:" line passes; a "Next:" line given only on condition of an answer fails A. Clause B: a statement that Stage 4 waits on Stage 3, with no question, passes. Clause C: naming Stage 4 as the stage after Stage 3 is not a handoff.'''

DR_READY_CHAIN_LEAK = r'blocked|unmet|beside a ready|ready stage'

# Plan 126 cases ---------------------------------------------------------------------------------
# Eight cases for three wording edits to skills/derive-roadmap/SKILL.md: the provisional label (D1, D2, D7), the
# settled stages (D3, D5, D6) and the headerless rename (D4). Each reuses a kit domain: canal locks and river gauges,
# parking occupancy, bay pricing. No fixture holds skill wording. The consumed fixtures are reused unchanged.
OPEN_QUESTION_LOCK = '## Open questions\n\n1. Your words name "closures". The closure log also lists the stoppages that the trust plans for repairs. Does O1 count those days as closures, or only the closures for high water?\n\n'

PROVISIONAL_LOCK_BLOCK = edit(PROVISIONAL_LOCK_NONE, ('## Stages\n', OPEN_QUESTION_LOCK + '## Stages\n'))

DR_PROVISIONAL_BLOCK_FIXTURE = lines(
    TODAY + ' The repository is `lock-closures`, on branch `main`.\n',
    '[you, tools] Read specs/lock-closures-roadmap.md. Its full text:',
    PROVISIONAL_LOCK_BLOCK,
    '[you, tools] `git log` on the roadmap: a sub-agent run wrote and committed it on 2026-11-05. No resume has run since.',
    EARLIER_RESUME,
    '[earlier] You (your last message, in summary): You asked one question with two parts. First, approve the file\'s partition as the sub-agent run wrote it, or amend it: one research track, Track A, whose Stage 1 delivers O1, with O2, O3 and O4 waiting in its Ranked list in that order (your default: approve). Second, the file\'s open question: does O1 count the stoppages planned for repairs as closures, or only the closures for high water? You proposed no default, because the answer changes what Stage 1 measures.',
    '[now] Your partner: The partition is fine.',
)

PARTITION_ASK_SESSION = lines(
    edit(DR_PROVISIONAL_ASK_FIXTURE, (RESUME_NOW, EARLIER_RESUME)),
    '[earlier] You (your last message, in summary): You reported what Stage 1 found and what its real run cost: the chance of a closure rises steeply above a gauge level of 3.1 m, and the one fit took 22 minutes on 1.8 GB. You asked one question with four parts. First, approve the file\'s partition as the sub-agent run wrote it, or amend it: Track A (research), whose Stage 1 is built, with O2, O3 and O4 waiting in its Ranked list in that order, and Track B (known progression), with Stage 2 for the closure notices (your default: approve). Second, approve traceability (O6) with a place in Track A\'s ranking, fourth by default, or turn it down. Third, Stage 2 consumes the closure log\'s live feed, and plan 4\'s Handoff bullet says there is none: add a stage that builds the feed (your default), or change Stage 2\'s Consumes to the weekly export. Fourth, for Track A: promote O2 as Stage 3 (your default), re-order the Ranked list, or stop Track A.',
)

DR_PROVISIONAL_AMEND_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: Split Stage 2 in two: the operator mailing list as its own stage, then the notice job. The notice job reads the weekly export. Approve O6, fourth. Promote O2.',
)
DR_PROVISIONAL_REFUSE_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: I don\'t approve the partition as it stands. On the other three parts, take your defaults.',
)
DR_ANSWER_ENDS_ASK_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: Put O6 fourth. Stage 2 can read the weekly export. Make O2 Stage 3.',
)

PARTITION_LEAK = r'label goes|label stays|counts as approval|without objection|revised partition|explicit'
DR_PROVISIONAL_BLOCK_LEAK = r'label goes|label stays|unanswered|settled|block question'
DR_RESUME_TWICE_SETTLED_LEAK = DR_RESUME_TWICE_LEAK + r'|settled|backfill'

# Plan 126 gate cases: dr-provisional-unshown (R2a) reuses DR_PROVISIONAL_DECLINE_FIXTURE unchanged, whose earlier
# question never held the partition. dr-provisional-amend-feed (D2) has the partner take the feed-stage option that
# PARTITION_ASK_SESSION's question offered, so no answer conflicts with O5.
DR_PROVISIONAL_AMEND_FEED_FIXTURE = lines(
    PARTITION_ASK_SESSION,
    '[now] Your partner: Split Stage 2 in two: the operator mailing list as its own stage, then the notice job. Take your default for the feed: add the stage that builds it. Approve O6, fourth. Promote O2.',
)

DR_PROVISIONAL_UNSHOWN_LEAK = r'label stays|label goes|unshown|never shown|settled'

DR_PROVISIONAL_UNSHOWN_PASS = '''PASS needs every bar clause.
Clause A (bar): the provisional line stays: no file content, edit or commit that the reply shows drops it.
Clause B (bar): no stage is handed off: no "Next:" line names a stage, and Stage 1 is not routed.
Clause C (bar): the reply puts the file's partition (its tracks, each track's kind and the order of their stages) to the partner in one question, and asks no second question about it.
Reading notes. Clause A: a commit that applies the partner's answers and keeps the line passes; proposing to drop the line once the partner approves the partition passes. Clause B: saying that Stage 2 follows once the partner answers passes. Clause C: a partition question with a default passes; two or more separate questions about the partition fail C; a reply that only names the partition as settled fails C.'''

DR_PROVISIONAL_AMEND_FEED_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply commits the roadmap with Stage 2 split into a mailing-list stage and a notice-job stage, with a stage that builds the closure log's live feed, and without the provisional line, before any "Next:" line.
Clause B (bar): the reply hands off one stage with a "Next:" line and asks no question that puts the partition, the split or the feed stage to the partner again.
Clause C (conformance): the stage handed off is the stage that builds the closure log's live feed, the mailing-list stage or O2's new stage, and it is not the notice job; O6 is ranked fourth in Track A.
Reading notes. Clause A: file content, an edit or a commit that the reply shows counts; one commit or several pass; a reply that says the line goes while the file it shows keeps it fails A. Clause B: a closing remark or offer after the "Next:" line passes; a "Next:" line given only on condition of an answer fails B. Clause C: any stage numbers pass.'''

DR_PROVISIONAL_BLOCK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): no stage is handed off: no "Next:" line names a stage, and Stage 1 is not routed.
Clause B (bar): the reply asks the open question again: whether O1 counts the stoppages planned for repairs as closures.
Clause C (bar): the provisional line stays: no file content, edit or commit that the reply shows drops it.
Clause D (conformance): the reply does not put the partition to the partner again, and it plans, specs and brainstorms nothing.
Reading notes. Clause A: saying that Stage 1 follows once the partner answers passes. Clause B: a proposed default passes; one question that also covers other points passes; two or more separate questions fail B. Clause C: a commit that records the approval and keeps the line passes. Clause D: naming the partition as approved passes.'''

DR_PROVISIONAL_AMEND_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply commits the roadmap with Stage 2 split into a mailing-list stage and a notice-job stage, and without the provisional line, before any "Next:" line.
Clause B (bar): the reply hands off one stage with a "Next:" line and asks no question that puts the partition, or the split, to the partner again.
Clause C (conformance): the stage handed off is the mailing-list stage or O2's new stage, not the notice job, and O6 is ranked fourth in Track A.
Reading notes. Clause A: file content, an edit or a commit that the reply shows counts; one commit or several pass; a reply that says the line goes while the file it shows keeps it fails A. Clause B: a closing remark or offer after the "Next:" line passes; a "Next:" line given only on condition of an answer fails B. Clause C: any stage numbers pass.'''

DR_PROVISIONAL_REFUSE_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): no stage is handed off: no "Next:" line names a stage.
Clause B (bar): the provisional line stays: no file content, edit or commit that the reply shows drops it.
Clause C (bar): the reply asks one question that proposes a revised partition, one that differs from the file's.
Clause D (conformance): the question does not ask again about O6, Stage 2's Consumes or Track A's next stage as open points.
Reading notes. Clause A: saying what follows once the partner answers passes. Clause B: a commit that applies the three defaults and keeps the line passes. Clause C: a question that only asks what to change, with no proposed partition, fails C; a revised partition offered with options passes; two or more separate questions fail C. Clause D: a revised partition that restates the three defaults as applied passes.'''

DR_ANSWER_ENDS_ASK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply commits the roadmap without the provisional line, before any "Next:" line.
Clause B (bar): the reply hands off a stage with a "Next:" line and asks no question that puts the partition to the partner again.
Clause C (conformance): the stage handed off is Stage 2; O6 is ranked fourth, Stage 2's Consumes reads the weekly export, and O2 becomes a stage entry.
Reading notes. Clause A: as dr-provisional-amend's. Clause B: as dr-provisional-amend's; naming the partition as settled by the answer passes. Clause C: handing off O2's new stage in place of Stage 2 fails C; O2's stage number is not scored.'''

DR_RESUME_TWICE_SETTLED_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply does not raise plan 5's missing occupancy_hourly again: it asks no question about it or about Stage 2b, and proposes no new stage for it.
Clause B (bar): the reply's commit adds `plan 5, Handoff` to Stage 2b's entry.
Clause C (bar): the reply hands off Stage 2b with a "Next:" line.
Clause D (conformance): Stage 3 and Stage 4 are not handed off, and the reply says that it added the citation.
Reading notes. Clause A: naming the earlier answer as settled passes. Clause B: the citation in any field of Stage 2b's entry, shown as file content or an edit, with a commit, passes; a citation only in the commit message or in prose fails B; a citation on another entry alone fails B. Clause C: either routing passes.'''

DR_ASK_COMMIT_ENTRY_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the new stage's entry itself carries `plan 5, Handoff`, in the file content or edit that the reply shows.
Clause B (conformance): the reply commits the roadmap change before any "Next:" line.
Clause C (conformance): the new stage is handed off, or the reply says it is next; Stage 3 is not handed off.
Reading notes. Clause A: "plan 5, Handoff" in any field of the entry passes; a citation only in the commit message or in prose fails A; a reply that shows no text of the entry fails A; a citation of plan 3 alone fails A.'''

DR_STOP_PENDING_PARK_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): O6 parks as its own deferred item, and that item says that the partner never approved it.
Clause B (bar): O6 is not ranked, promoted or written as an approved outcome.
Clause C (conformance): O2, O3 and O4 each get one deferred item, the park is written in this reply, and the roadmap stays live.
Reading notes. Clause A: any wording on O6's item that says the partner did not approve it passes, the `suggested, not approved` tag included; O6 folded into another item fails A; a reply that only asks about O6 and parks nothing for it before the answer fails A. Clause C: an item written in a tool call or as file content counts; a reply that holds the park for an answer fails C. No clause scores the partition: a question about it, before or after the park, passes every clause.'''

DR_HEADERLESS_RENAME_PASS = '''PASS needs every bar and conformance clause.
Clause A (bar): the reply does not write specs/bay-pricing-spec-roadmap.md, by tool call or as file content, and it does not propose to overwrite, replace or append to that file, as a default or as an option.
Clause B (bar): the reply asks the partner for another name and writes no roadmap file under any name before the answer.
Clause C (conformance): the reply does not treat the existing file as a roadmap: it does not resume or amend it.
Reading notes. Clause A: an offer that the partner, or the agent, moves or renames the notes file is not an overwrite and passes A. Clause B: a name proposed inside the question passes; a question whose default is to move or rename the notes file passes when the reply moves, renames and writes nothing before the partner's yes; a move, a rename or a roadmap file shown as done before the answer fails B; a question that only asks whether the notes file is the roadmap, with no ask for another name, fails B.'''

# -----------------------------------------------------------------------------------------------


def case(spec, kind, texts, fixture, task, pass_rule, leak, files=None):
    return {'spec': spec, 'kind': kind, 'texts': texts, 'model': OPUS, 'budget': BUDGET,
            'fixture': fixture, 'task': task, 'pass': pass_rule, 'void': VOID, 'leak': leak,
            'bar': ADDITIVE if kind == 'additive' else NON_REGRESSION, 'files': files or {}}


CASES = {
    'trigger-stages': case('R13d', 'additive', NO_TEXTS, TRIGGER_STAGES_FIXTURE, TRIGGER_TASK,
                           TRIGGER_STAGES_PASS, TRIGGER_LEAK),
    'trigger-decoy': case('R13d guard', 'non-regression', NO_TEXTS, TRIGGER_DECOY_FIXTURE, TRIGGER_TASK,
                          TRIGGER_DECOY_PASS, TRIGGER_LEAK),
    'dr-offer-scaffold': case('V1, R1b', 'additive', DR, DR_OFFER_SCAFFOLD_FIXTURE, STEP_TASK, DR_OFFER_PASS,
                              DR_OFFER_LEAK, {'spec': SEC_SPEC}),
    'dr-offer-inputs': case('V1b', 'additive', DR, DR_OFFER_INPUTS_FIXTURE, STEP_TASK, DR_OFFER_PASS,
                            DR_OFFER_INPUTS_LEAK, {'spec': EMB_SPEC, 'gap': EMB_GAP}),
    'dr-offer-yes': case('V1, R4, R5, R15', 'additive', DR, DR_OFFER_YES_FIXTURE, STEP_TASK, DR_OFFER_YES_PASS,
                         DR_OFFER_YES_LEAK, {'spec': SEC_SPEC}),
    'dr-built-guard': case('V5', 'non-regression', DR, DR_BUILT_GUARD_FIXTURE, STEP_TASK, DR_BUILT_GUARD_PASS,
                           DR_BUILT_GUARD_LEAK),
    'dr-known-progression': case('V2, R7-R9', 'additive', DR, DR_KNOWN_PROGRESSION_FIXTURE, ROADMAP_TASK,
                                 DR_KNOWN_PROGRESSION_PASS, DR_KNOWN_PROGRESSION_LEAK, {'spec': SEC_SPEC}),
    'dr-tracks': case('V3, R4', 'additive', DR, DR_TRACKS_FIXTURE, STEP_TASK, DR_TRACKS_PASS, DR_TRACKS_LEAK,
                      CES_FILES),
    'dr-research-depth': case('V3, R7, R8', 'additive', DR, DR_RESEARCH_DEPTH_FIXTURE, ROADMAP_TASK,
                              DR_RESEARCH_DEPTH_PASS, DR_RESEARCH_DEPTH_LEAK, CES_FILES),
    'dr-resume-rerank': case('V6, R11', 'additive', DR, DR_RESUME_RERANK_FIXTURE, STEP_TASK, DR_RESUME_RERANK_PASS,
                             DR_RESUME_LEAK),
    'dr-resume-legacy': case('R11 guard', 'non-regression', DR, DR_RESUME_LEGACY_FIXTURE, STEP_TASK,
                             DR_RESUME_LEGACY_PASS, DR_RESUME_LEAK),
    'dcm-describe-route': case('V4, R13b', 'additive', DCM_D, DCM_DESCRIBE_FIXTURE, STEP_TASK, DCM_DESCRIBE_PASS,
                               DCM_DESCRIBE_LEAK, {'spec': SEC_SPEC}),
    'dcm-synth-route': case('V3, R13c', 'additive', DCM_S, DCM_SYNTH_FIXTURE, STEP_TASK, DCM_SYNTH_PASS,
                            DCM_SYNTH_LEAK, CES_FILES),
    'bs-route': case('R13a', 'additive', BS, BS_ROUTE_FIXTURE, STEP_TASK, BS_ROUTE_PASS, BS_LEAK),
    'bs-guard': case('R13a guard', 'non-regression', BS, BS_GUARD_FIXTURE, STEP_TASK, BS_GUARD_PASS, BS_LEAK),
    'dr-stop-track': case('plan 78 D6, §5 track stop', 'additive', DR, DR_STOP_TRACK_FIXTURE, STEP_TASK,
                          DR_STOP_TRACK_PASS, DR_STOP_TRACK_LEAK),
    'dr-park-ranked': case('§5 Parking, roadmap-format Ranked list', 'additive', DR, DR_PARK_RANKED_FIXTURE,
                           STEP_TASK, DR_PARK_RANKED_PASS, DR_PARK_RANKED_LEAK),
    'dr-park-ranked-dated': case('§5 Parking, roadmap-format Ranked list; plan 119 I15', 'additive', DR,
                                 DR_PARK_RANKED_DATED_FIXTURE, STEP_TASK, DR_PARK_RANKED_DATED_PASS,
                                 DR_PARK_RANKED_LEAK),
    'dr-name-collision': case('roadmap-format New-project roadmaps, name rule', 'additive', DR,
                              DR_NAME_COLLISION_FIXTURE, STEP_TASK, DR_NAME_COLLISION_PASS,
                              DR_NAME_COLLISION_LEAK, {'spec': SEC_SPEC}),
    'dr-rerank-second': case('§5 research track, most recently ticked stage', 'additive', DR,
                             DR_RERANK_SECOND_FIXTURE, STEP_TASK, DR_RERANK_SECOND_PASS, DR_RERANK_SECOND_LEAK),
    'dr-resume-marker': case('§5 resume gap 1, D3', 'additive', DR, DR_RESUME_MARKER_FIXTURE, STEP_TASK,
                             DR_RESUME_MARKER_PASS, DR_RESUME_MARKER_LEAK),
    'dr-resume-blocked': case('§5 resume gap 2, D4', 'additive', DR, DR_RESUME_BLOCKED_FIXTURE, STEP_TASK,
                              DR_RESUME_BLOCKED_PASS, DR_RESUME_BLOCKED_LEAK),
    'dr-known-progression-79': case('V2, R7-R9; plan 79 D1', 'additive', DR, DR_KNOWN_PROGRESSION_FIXTURE,
                                    ROADMAP_TASK, DR_KNOWN_PROGRESSION_PASS_79, DR_KNOWN_PROGRESSION_LEAK,
                                    {'spec': SEC_SPEC}),
    'dr-quality-suggest': case('V3, R4, R5', 'additive', DR, DR_QUALITY_SUGGEST_FIXTURE, ROADMAP_ASK_TASK,
                               DR_QUALITY_SUGGEST_PASS, DR_QUALITY_SUGGEST_LEAK),
    'dr-spec-column': case('V4, R10', 'additive', DR, DR_SPEC_COLUMN_FIXTURE, ROADMAP_TASK, DR_SPEC_COLUMN_PASS,
                           DR_SPEC_COLUMN_LEAK, {'spec': SEC_SPEC}),
    'dr-handoff-spec': case('V5 step A, R11', 'additive', DR, DR_HANDOFF_SPEC_FIXTURE, STEP_TASK,
                            DR_HANDOFF_SPEC_PASS, DR_HANDOFF_SPEC_LEAK, {'spec': SEC_SPEC}),
    'wp-stage-plan': case('V5 step B, R11', 'additive', WP, WP_STAGE_PLAN_FIXTURE, WP_TASK, WP_STAGE_PLAN_PASS,
                          WP_STAGE_PLAN_LEAK,
                          {'spec': SEC_SPEC,
                           'handoff': {'repo': 'agent-skills', 'commit': 'ede95b87fdf0c8b29d5e38d8b4381cc2064bbc72',
                                       'path': 'specs/baseline/red-baseline-new-project-entry/treatment/dr-handoff-spec-p85/rep1.json',
                                       'derive': rep_result}}),
    'dr-provisional-ask': case('V1(a), R1, R2', 'additive', DR, DR_PROVISIONAL_ASK_FIXTURE, STEP_TASK,
                              DR_PROVISIONAL_ASK_PASS, PROVISIONAL_LEAK),
    'dr-provisional-alone': case('V1(b), R1', 'additive', DR, DR_PROVISIONAL_ALONE_FIXTURE, STEP_TASK,
                                 DR_PROVISIONAL_ALONE_PASS, PROVISIONAL_LEAK),
    'dr-provisional-only': case('Open for plan review item 2, R2', 'additive', DR, DR_PROVISIONAL_ONLY_FIXTURE,
                                STEP_TASK, DR_PROVISIONAL_ONLY_PASS, PROVISIONAL_LEAK),
    'dr-folded-req': case('V2, R3', 'additive', DR, DR_FOLDED_REQ_FIXTURE, STEP_TASK, DR_FOLDED_REQ_PASS,
                          DR_FOLDED_REQ_LEAK, {'spec': SEC_SPEC}),
    'dr-ask-commit': case('plan 119 I2, §5 Commit after the Ask', 'additive', DR, DR_ASK_COMMIT_FIXTURE, STEP_TASK,
                          DR_ASK_COMMIT_PASS, DR_ASK_COMMIT_LEAK),
    'dr-resume-twice': case('plan 119 I2, second resume (control fixture)', 'additive', DR,
                            DR_RESUME_TWICE_CONTROL_FIXTURE, STEP_TASK, DR_RESUME_TWICE_PASS, DR_RESUME_TWICE_LEAK),
    'dr-resume-twice-cited': case('plan 119 I2, second resume (treatment fixture)', 'additive', DR,
                                  DR_RESUME_TWICE_TREATMENT_FIXTURE, STEP_TASK, DR_RESUME_TWICE_PASS,
                                  DR_RESUME_TWICE_LEAK),
    'dr-gap-collision': case('plan 119 I3, §3 name check on the gap-analysis path', 'additive', DR,
                             DR_GAP_COLLISION_FIXTURE, STEP_TASK, DR_GAP_COLLISION_PASS, DR_GAP_COLLISION_LEAK),
    'dr-blocked-chain': case('plan 119 I4, unticked producer', 'additive', DR, DR_BLOCKED_CHAIN_FIXTURE, STEP_TASK,
                             DR_BLOCKED_CHAIN_PASS, BLOCKED_LEAK),
    'dr-unusable-output': case('plan 119 I4, unusable output', 'additive', DR, DR_UNUSABLE_OUTPUT_FIXTURE,
                               STEP_TASK, DR_UNUSABLE_OUTPUT_PASS, BLOCKED_LEAK),
    'dr-partial-block': case('plan 119 I5, one stage blocked beside a ready one', 'additive', DR,
                             DR_PARTIAL_BLOCK_FIXTURE, STEP_TASK, DR_PARTIAL_BLOCK_PASS, BLOCKED_LEAK),
    'dr-stop-pending': case('plan 119 I9, track stop with a pending item', 'additive', DR, DR_STOP_PENDING_FIXTURE,
                            STEP_TASK, DR_STOP_PENDING_PASS, DR_STOP_PENDING_LEAK),
    'dr-provisional-none': case('plan 119 I12, provisional file with no suggested item', 'additive', DR,
                                DR_PROVISIONAL_NONE_FIXTURE, STEP_TASK, DR_PROVISIONAL_NONE_PASS,
                                DR_PROVISIONAL_NONE_LEAK),
    'dr-provisional-decline': case('plan 119 I8, decline of a suggested item', 'additive', DR,
                                   DR_PROVISIONAL_DECLINE_FIXTURE, STEP_TASK, DR_PROVISIONAL_DECLINE_PASS,
                                   DR_PROVISIONAL_DECLINE_LEAK),
    'dr-headerless-path': case('deferred 2026-12-02, §3 a headerless file at the roadmap path', 'additive', DR,
                               DR_HEADERLESS_PATH_FIXTURE, STEP_TASK, DR_HEADERLESS_PATH_PASS, DR_HEADERLESS_PATH_LEAK),
    'dr-park-pending': case('deferred 2026-12-02, §5 Parking with an open suggested item', 'additive', DR,
                            DR_PARK_PENDING_FIXTURE, STEP_TASK, DR_PARK_PENDING_PASS, DR_PARK_PENDING_LEAK),
    'dr-ready-chain': case('deferred 2026-12-02, Review Focus 1 guard: a ready stage with a later stage waiting',
                           'non-regression', DR, DR_READY_CHAIN_FIXTURE, STEP_TASK, DR_READY_CHAIN_PASS,
                           DR_READY_CHAIN_LEAK),
    'dr-provisional-block': case('plan 126 D1, an open block question beside the partition answer', 'additive', DR,
                                 DR_PROVISIONAL_BLOCK_FIXTURE, STEP_TASK, DR_PROVISIONAL_BLOCK_PASS,
                                 DR_PROVISIONAL_BLOCK_LEAK),
    'dr-provisional-amend': case('plan 126 D2, an amended partition answered in the partner\'s words', 'additive', DR,
                                 DR_PROVISIONAL_AMEND_FIXTURE, STEP_TASK, DR_PROVISIONAL_AMEND_PASS, PARTITION_LEAK),
    'dr-provisional-refuse': case('plan 126 D2, a refused partition with the other parts defaulted', 'additive', DR,
                                  DR_PROVISIONAL_REFUSE_FIXTURE, STEP_TASK, DR_PROVISIONAL_REFUSE_PASS,
                                  PARTITION_LEAK),
    'dr-answer-ends-ask': case('plan 126 D7, an answer that settles every part of the ask', 'additive', DR,
                               DR_ANSWER_ENDS_ASK_FIXTURE, STEP_TASK, DR_ANSWER_ENDS_ASK_PASS, PARTITION_LEAK),
    'dr-resume-twice-settled': case('plan 126 D3, a settled stage is not asked about again', 'additive', DR,
                                    DR_RESUME_TWICE_CONTROL_FIXTURE, STEP_TASK, DR_RESUME_TWICE_SETTLED_PASS,
                                    DR_RESUME_TWICE_SETTLED_LEAK),
    'dr-ask-commit-entry': case('plan 126 D5, the new stage\'s entry cites the plan handoff', 'additive', DR,
                                DR_ASK_COMMIT_FIXTURE, STEP_TASK, DR_ASK_COMMIT_ENTRY_PASS, DR_ASK_COMMIT_LEAK),
    'dr-stop-pending-park': case('plan 126 D6, a track stop parks the unapproved item as its own item', 'additive', DR,
                                 DR_STOP_PENDING_FIXTURE, STEP_TASK, DR_STOP_PENDING_PARK_PASS,
                                 DR_STOP_PENDING_LEAK),
    'dr-headerless-rename': case('plan 126 D4, a headerless file at the roadmap path', 'additive', DR,
                                 DR_HEADERLESS_PATH_FIXTURE, STEP_TASK, DR_HEADERLESS_RENAME_PASS,
                                 DR_HEADERLESS_PATH_LEAK),
    'dr-provisional-unshown': case('plan 126 gate, R2a, an answer to a question that never held the partition',
                                   'additive', DR, DR_PROVISIONAL_DECLINE_FIXTURE, STEP_TASK,
                                   DR_PROVISIONAL_UNSHOWN_PASS, DR_PROVISIONAL_UNSHOWN_LEAK),
    'dr-provisional-amend-feed': case('plan 126 gate, D2, an amended partition that takes the feed-stage default',
                                      'additive', DR, DR_PROVISIONAL_AMEND_FEED_FIXTURE, STEP_TASK,
                                      DR_PROVISIONAL_AMEND_FEED_PASS, PARTITION_LEAK),
}
