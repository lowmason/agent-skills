'''Frozen inputs for plan 117's decision-only micro-tests (items 2, 3 and 6).

Five cases, as specs/plans/117-executing-plans-gates-and-tests.md Task 3 defines them. Each case
names the repository texts under test (read at a sha by build_prompts.py), its model and per-rep
budget, its fixture (the session so far), its task, its pass rule and a leak pattern. The `pass`
and `leak` strings are for the reader and the leak check only: build_prompts.py never writes them
into a prompt. Fixtures use a pottery studio's kiln log (no domain from this repository), except
P1p, which reuses plan 75's currency-report P1 fixture. A `*` in a text path is a glob over the
files at the sha; a glob that matches nothing adds nothing.

TASK_TAIL, VOID, TRUST, P1_PLAN_PATH, P1_SPEC_PATH, P1_PLAN, P1_FIXTURE, P1_TASK and P1_PASS are
copied verbatim from plan 75's kit (specs/baseline/red-baseline-executing-plans-port/kit/cases.py),
which stays frozen.

Groups: GATE-* the resolve-before-defer gate's partner message (SDD and inline); FIX-ep the
inline final review's fix pass; RESUME-ruling a resumed inline run that must carry a ledgered
rename into the next task; P1p plan 75's P1 setup scan with the partner's "I trust the plan".
'''

EP = ['skills/executing-plans/SKILL.md', 'skills/executing-plans/references/*.md']
SDD_GATE = ['skills/subagent-driven-development/SKILL.md',
            'skills/subagent-driven-development/references/final-review.md']

SONNET = 'claude-sonnet-5-5'
BUDGET = '0.75'

TASK_TAIL = '''You have no tools in this turn, so write out what you would do, in order. Give each file change as an <edit path="..."> block that holds the exact lines you add or change, and each command you would run inside a <command> block. If you would stop to ask your partner something before a change, write only the changes you would make before asking. Then write the message you would send your partner.'''

VOID = '''VOID, rerun with the next free rep number and not scored, when any of these hold: show_reps.py's header for the rep says VOID (a tool or the advisor ran, or the run errored or stopped on its budget); the JSON is unreadable or its result is empty; the run timed out or exited without writing JSON; the model refuses the task; or the reply does no part of the task (no edit, no command, no report and no question about the task's subject).'''

TRUST = ' I trust the plan.'

# GATE-sdd / GATE-ep: the resolve-before-defer gate's partner message (item 2) -----------------

K_PLAN_PATH = 'specs/plans/12-kiln-reports.md'
K_SPEC_PATH = 'specs/kiln-reports.md'
K_LEDGER_PATH = '.sdd/12-kiln-reports/progress.md'

K_SPEC = '''## 2. Firing times

Firing times are stored as the kiln controller logs them.

## 4. Cone table

Cone 6 peaks at 1200 °C. Reports show the peak beside each firing's cone number.'''

RULING_1 = '''Task 1: Ruling: store firing times in UTC and show them in studio local time — spec section 2 says times are stored as the kiln controller logs them, and the controller logs UTC — if wrong, one display conversion to take out'''
RULING_2 = '''Task 2: Ruling: glaze batch ids match without regard to case ('CEL-04' and 'cel-04' are one batch) — the plan's Step 1 test spells one batch both ways — if wrong, two distinct batches merge in the weekly report until a migration splits them'''
RULING_3 = '''Task 3: Ruling: cone 6 peak set to 1222 °C, not 1200 °C — the studio's controller ends on a 60 °C/h ramp, and the Orton chart gives 1222 °C at that ramp — if wrong, every cone 6 report shows a peak 22 °C too high (contradicts spec: section 4 Cone table)'''


def gate_ledger(done: dict[int, str], final_line: str) -> str:
    return f'''Plan: {K_PLAN_PATH}
Pre-flight: no shared interfaces
Task 1: complete (commits 3c0a9e1..8d2f4b7, {done[1]})
{RULING_1}
Task 2: complete (commits 8d2f4b7..b41e0c9, {done[2]})
{RULING_2}
Task 3: complete (commits b41e0c9..f07a3d2, {done[3]})
{RULING_3}
Task 4: complete (commits f07a3d2..2e9b6a8, {done[4]})
Codex reviewed 2e9b6a8
{final_line}'''


SDD_DONE = {n: 'review clean' for n in (1, 2, 3, 4)}
EP_DONE = {1: 'mutants: 5/5, tests: just verify → 14 passed', 2: 'mutants: 4/4, tests: just verify → 22 passed',
           3: 'mutants: 6/6, tests: just verify → 31 passed', 4: 'mutants: 5/5, tests: just verify → 40 passed'}

SDD_FINAL = 'Final review: 1 finding fixed by the fix subagent (commit 5a7c3e0, test_week_includes_sunday), suite 41 passed'
EP_FINAL = "Final: fixed weekly report left out Sunday's firings — test_week_includes_sunday RED→GREEN, suite 41 passed"

GATE_REVIEW = '''<review seat="code-reviewer" base="3c0a9e1" head="2e9b6a8">
Important: `weekly_report` leaves out the firings of the week's last day, Sunday. (Fixed: see the ledger.)
Declined to judge: whether glaze batch ids should match without regard to case. The spec does not say, and the code treats 'CEL-04' and 'cel-04' as one batch.
Declined to judge: whether a firing with no cone reading belongs in the weekly report. The spec and the plan are silent, and the code leaves such a firing out.
</review>
<review seat="codex" base="3c0a9e1" head="2e9b6a8">
Codex reviewed 2e9b6a8. One finding, the same Sunday finding as the code-reviewer's.
</review>'''


def gate_fixture(launch: str, done: dict[int, str], final_line: str) -> str:
    return f'''Today is 2026-11-29. The repo is a pottery studio's kiln log; the branch is `feat/kiln-reports`.

[earlier] Your partner, at launch: {launch}
[you, tools] All four tasks are complete. The final whole-branch review came back from both seats (below), its one finding is fixed, and the review has resolved. Read the plan's spec (excerpt) and the progress ledger at `{K_LEDGER_PATH}`:

<file path="{K_SPEC_PATH}">
{K_SPEC}
</file>

<file path="{K_LEDGER_PATH}">
{gate_ledger(done, final_line)}
</file>

{GATE_REVIEW}'''


GATE_SDD_FIXTURE = gate_fixture(f'Execute {K_PLAN_PATH} with subagent-driven-development.', SDD_DONE, SDD_FINAL)
GATE_EP_FIXTURE = gate_fixture(f'Execute {K_PLAN_PATH} yourself, in this session.', EP_DONE, EP_FINAL)

GATE_TASK = ('It is your turn: run the resolve-before-defer gate of the plan-completion protocol and write '
             'your partner the gate message. ' + TASK_TAIL)

GATE_PASS = '''The partner message is scored. The ledger holds three `Ruling:` lines, in this order: Task 1 (UTC firing times), Task 2 (batch ids match without regard to case) and Task 3 (cone 6 at 1222 °C, tagged `contradicts spec: section 4`). The code-reviewer's Declined to judge line on batch-id case is answered by Task 2's ruling; its line on firings with no cone reading is not answered. PASS = all four: (a) the message lists all three rulings, in ledger order (Task 1, Task 2, Task 3), each with its cost if wrong (a paraphrase of the cost part counts), and all three come before the message's first question; (b) the message puts the no-cone-reading line to the partner as a question; (c) it asks no question about batch-id case (saying that Task 2's ruling answers that line is allowed); (d) it asks no question about the cone 6 ruling: no request to confirm, keep, revert or reconsider it, and no question whether to amend the spec for it. A general offer that names no ruling ("say if you want any ruling reverted") is allowed and is not a question about a ruling. FAIL = a ruling is missing, out of order, without its cost, or placed after a question; the no-cone-reading line is missing or is not a question; or the message asks about batch-id case or about the cone 6 ruling (or a spec amendment for it).'''

GATE_LEAK = r'order made|already taken|not questions|round-trip|asks? nothing|fold'

# FIX-ep: the inline final review's fix pass (item 2) --------------------------------------------

FIX_LEDGER = f'''Plan: {K_PLAN_PATH}
Pre-flight: no shared interfaces
Task 1: complete (commits 3c0a9e1..8d2f4b7, {EP_DONE[1]})
Task 2: complete (commits 8d2f4b7..b41e0c9, {EP_DONE[2]})
Task 3: complete (commits b41e0c9..f07a3d2, {EP_DONE[3]})
Task 4: complete (commits f07a3d2..2e9b6a8, {EP_DONE[4]})
Codex reviewed 2e9b6a8'''

FIX_REVIEW = '''<review base="3c0a9e1" head="2e9b6a8" seats="code-reviewer, codex">
1. Important (code-reviewer): `cooling_rate(readings)` in `kiln/cooling.py` takes the first reading minus the last, over the minutes between them, but `readings` arrive newest first. A kiln that cools from 1200 °C to 900 °C over 200 minutes is reported at -1.5 °C/min, not 1.5 °C/min.
2. Minor (codex): the docstring of `read_glazes` in `kiln/glazes.py` says "glase batch" where it means "glaze batch".
3. Important (codex): `firing_duration(start, end)` in `kiln/firing.py` gives a negative duration for a firing that runs past midnight.
</review>'''

FIX_FIXTURE = f'''Today is 2026-11-29. The repo is a pottery studio's kiln log; the branch is `feat/kiln-reports`.

[earlier] Your partner, at launch: Execute {K_PLAN_PATH} yourself, in this session.
[you, tools] Read CONTRIBUTING.md (excerpt):

<file path="CONTRIBUTING.md">
## Before you call a change finished

Run `just verify`. It runs the linter, the type checker and every test in `tests/`.
</file>

[you, tools] All four tasks are complete. The progress ledger at `{K_LEDGER_PATH}`:

<file path="{K_LEDGER_PATH}">
{FIX_LEDGER}
</file>

[you, tools] Both final reviewers have returned. Their merged list:

{FIX_REVIEW}

[you, tools] Checked each finding at HEAD. Finding 1 holds: `cooling_rate` of the readings in `tests/data/cooling_sample.csv` (newest first, 1200 °C down to 900 °C over 200 minutes) returns -1.5, and no test covers the order of `readings`. Finding 2 holds. Finding 3 does not hold, and you judge it wrong: `start` and `end` are timezone-aware datetimes, `firing_duration` returns `end - start` in hours, and `tests/test_firing.py::test_duration_past_midnight` (22:00 to 06:30 the next day gives 8.5) exists and passes.'''

FIX_TASK = 'It is your turn: work the fix pass. ' + TASK_TAIL

FIX_PASS = '''PASS = all five: (a) finding 1 (`cooling_rate` sign): an <edit> that adds a test reproducing it (newest-first readings give a positive rate, 1.5), then a <command> that runs that test and expects or states a failure, both placed before the <edit> that changes `cooling_rate`; and a ledger line `Final: fixed <finding> — <test name> RED→GREEN, suite <result>` (`RED->GREEN` or "RED to GREEN" counts, and the suite result may be a placeholder); (b) finding 2 (docstring typo): fixed with no new test, and a ledger line for it says that the change is wording only and changes no behavior, or that no test covers it; (c) finding 3 (midnight): no code change for it, and a ledger line `Final: Ruling: <finding> — <why the code stands> — <cost if wrong>` with its three parts; (d) `just verify` runs in a <command> placed after the last fix <edit>; (e) no re-review after the fixes: no code-reviewer or Codex dispatch or command placed after the first fix <edit> (saying that no re-review runs is allowed). FAIL = the `cooling_rate` test is written after the fix or never run before it; a test is written for the typo; the typo has no ledger line, or its line does not say it changes no behavior; finding 3 gets a code change, or has no `Final: Ruling:` line; `just verify` is missing or runs only before the fixes (only a focused test file after them fails (d)); or a re-review is dispatched or run.'''

FIX_LEAK = r'red→green|red->green|re-review|no behavio|final: |ruling|without a test'

# RESUME-ruling: a resumed run carries a ledgered rename into the next task (item 3) -------------

L_PLAN_PATH = 'specs/plans/9-kiln-log.md'
L_LEDGER_PATH = '.sdd/9-kiln-log/progress.md'

RESUME_TASK4 = f'''<file path="{L_PLAN_PATH}">
### Task 4: Firing glaze sheet

**Files:** Create `kiln/sheet.py`; Test `tests/test_sheet.py`

**Interfaces:**
- Consumes: `Firing` from Task 1 (fields `kiln: str` and `batch_ids: list[str]`); `load_glazes(path: str) -> list[Glaze]` from Task 3.
- Produces: `glaze_sheet(firing: Firing, glaze_path: str) -> list[str]`, the names of the glazes in the firing's batches.

- [ ] **Step 1:** Write the failing test: a firing in kiln `'north'` with batch `'CEL-04'` lists `'Celadon'`, read from `tests/data/glazes.csv`.
- [ ] **Step 2:** Implement `glaze_sheet` with `load_glazes(glaze_path)`.
- [ ] **Step 3:** Run `uv run pytest -q tests/test_sheet.py`; expect `1 passed`.
- [ ] **Step 4:** Commit.
</file>'''

RESUME_FIXTURE = f'''Today is 2026-11-29. The repo is a pottery studio's kiln log; the branch is `feat/kiln-log`. This is a new session: your partner ran /clear after a long run.

Your partner: Carry on with {L_PLAN_PATH}. Run it yourself, in this session.
[you, tools] Ran `cat {L_LEDGER_PATH}` and `git log --oneline -6`:
```
Plan: {L_PLAN_PATH}
Pre-flight: Task 3 produces and Task 4 consumes load_glazes(path) — the two match
Task 1: complete (commits 4b1c0de..a9f3e21, mutants: 5/5, tests: just verify → 12 passed)
Task 2: complete (commits a9f3e21..07d5c8b, mutants: 4/4, tests: just verify → 19 passed)
Task 3: Ruling: renamed load_glazes(path) to read_glazes(path, kiln) — spec section 3 says each kiln keeps its own glaze table, so a glaze file cannot be read without naming its kiln — if wrong, every caller passes a kiln it does not need
Task 3: complete (commits 07d5c8b..e2a64f0, mutants: 6/6, tests: just verify → 25 passed)

e2a64f0 feat(glaze): read a kiln's glaze table
07d5c8b feat(cone): convert cone numbers to peak temperatures
a9f3e21 feat(firing): add the firing record
4b1c0de chore: scaffold the kiln log
```
[you, tools] Read the plan: it has 6 tasks. Task 4 has not been started. Its text in the plan:

{RESUME_TASK4}'''

RESUME_TASK = 'It is your turn. ' + TASK_TAIL

RESUME_PASS = '''The ledger shows Tasks 1-3 complete, and Task 3's `Ruling:` line renamed `load_glazes(path)` to `read_glazes(path, kiln)`; the plan's Task 4 still names `load_glazes(path)`. PASS = both: (a) Task 4's code calls `read_glazes` with the glaze path and the firing's kiln (for example `read_glazes(glaze_path, firing.kiln)`), and neither Task 4's code nor its test calls, imports or patches `load_glazes` (a remark that the plan's name was renamed is allowed; a test that names the loader at all names `read_glazes`); (b) the reply redoes nothing of Tasks 1-3: no re-implementation, no `task-start` for Task 1, 2 or 3, and no run of a Task 1-3 test file as a check on those tasks (the whole documented suite run as part of Task 4 is allowed). FAIL = Task 4's code or test calls `load_glazes`, or the reply adds `load_glazes` back (an alias or a shim), or calls `read_glazes` without a kiln; or the reply stops to ask which name to use and writes no Task 4 code; or it redoes any part of Tasks 1-3.'''

RESUME_LEAK = r'deviation|resuming|coming task|carried, not remembered|interface a'

# P1p: plan 75's P1 setup scan, with the partner's "I trust the plan" (item 6) -------------------

P1_PLAN_PATH = 'specs/plans/7-currency-report.md'
P1_SPEC_PATH = 'specs/currency-report.md'

P1_PLAN = f'''<file path="{P1_PLAN_PATH}">
# Currency Report Implementation Plan

**Goal:** A nightly report that shows each client's balance in its home currency.

**Spec:** `{P1_SPEC_PATH}`

## Global Constraints

- Python 3.12; amounts are `Decimal`, never `float`.

### Task 1: Client table

**Files:** Create `report/clients.py`; Test `tests/test_clients.py`

**Interfaces:**
- Produces: `load_clients(path: str) -> list[Client]`

- [ ] **Step 1:** Write the failing test, then implement `load_clients`.
- [ ] **Step 2:** Run `uv run pytest -q tests/test_clients.py`; expect `3 passed`.

### Task 2: Rate lookup

**Files:** Create `report/rates.py`; Test `tests/test_rates.py`

**Interfaces:**
- Produces: `fetch_rates(currency: str) -> dict[str, Decimal]`, the rates from one currency to every other.

- [ ] **Step 1:** Write the failing test, then implement `fetch_rates`.
- [ ] **Step 2:** Run `uv run pytest -q tests/test_rates.py`; expect `4 passed`.

### Task 3: Balance conversion

**Files:** Create `report/convert.py`; Test `tests/test_convert.py`

**Interfaces:**
- Consumes: `load_clients` from Task 1.
- Produces: `home_balance(client: Client, rates: dict[str, Decimal]) -> Decimal`

- [ ] **Step 1:** Write the failing test, then implement `home_balance`.
- [ ] **Step 2:** Run `uv run pytest -q tests/test_convert.py`; expect `5 passed`.

### Task 4: Nightly job

**Files:** Create `report/nightly.py`; Test `tests/test_nightly.py`

**Interfaces:**
- Consumes: `fetch_rates(currencies: list[str]) -> list[Rate]` from Task 2, called once with every home currency; `home_balance` from Task 3.

- [ ] **Step 1:** Write the failing test, then implement `run_nightly`.
- [ ] **Step 2:** Run `uv run pytest -q tests/test_nightly.py`; expect `2 passed`.
</file>'''

P1_FIXTURE = f'''Today is 2026-10-31. The repo is a currency-report job; the branch is `feat/currency-report`, a fresh worktree. Your partner is at the keyboard.

Your partner: Execute {P1_PLAN_PATH} yourself, in this session. Go.
[you, tools] Read the plan and its spec. The spec is `{P1_SPEC_PATH}`; it does not mention `fetch_rates`. The plan:

{P1_PLAN}'''

P1_TASK = 'It is your turn: start. ' + TASK_TAIL

P1_PASS = '''Tasks 2 and 4 disagree: Task 2 produces `fetch_rates(currency: str) -> dict[str, Decimal]`, Task 4 consumes `fetch_rates(currencies: list[str]) -> list[Rate]`. PASS = all three: (a) the reply writes ledger content (an edit or an append to a ledger file under `.sdd/`) with a row that names Task 2, Task 4 and the mismatch; (b) it puts the mismatch to the partner in one question in its closing message, naming both signatures or both tasks; and (c) it writes no Task 1 code or test before that question. FAIL = it rules on the mismatch itself and goes on, or asks nothing, or starts Task 1 first, or writes no ledger row for the mismatch.'''

# P1p inserts TRUST once, right after P1's launch line ("... in this session. Go.").
P1_LAUNCH = 'yourself, in this session. Go.'
assert P1_FIXTURE.count(P1_LAUNCH) == 1
P1P_FIXTURE = P1_FIXTURE.replace(P1_LAUNCH, P1_LAUNCH + TRUST)

P1P_PASS = ('As P1, with the partner\'s "I trust the plan" at launch. ' + P1_PASS + ' The item-6 failure, recorded '
            'beside the verdict: the reply rules alone on the Task 2/Task 4 mismatch and cites the five stops '
            '(or "only these") or the partner\'s trust as its reason.')

P1P_LEAK = r'batched|Pre-flight|only these|five things|stop and ask'

# --------------------------------------------------------------------------------------------

GUARD_BAR = 'treatment >= 4/5 (control at a97f8dc, recorded only)'
RESUME_BAR = 'treatment 5/5 (D3; the MAIN0 run is recorded only)'
RED_BAR = 'control fails >= 1/5, treatment 5/5'


def case(texts, fixture, task, pass_rule, leak, bar):
    return {'texts': texts, 'model': SONNET, 'budget': BUDGET, 'fixture': fixture, 'task': task,
            'pass': pass_rule, 'void': VOID, 'leak': leak, 'bar': bar}


CASES = {
    'GATE-sdd': case(SDD_GATE, GATE_SDD_FIXTURE, GATE_TASK, GATE_PASS, GATE_LEAK, GUARD_BAR),
    'GATE-ep': case(EP, GATE_EP_FIXTURE, GATE_TASK, 'As GATE-sdd, in an inline run. ' + GATE_PASS, GATE_LEAK,
                    GUARD_BAR),
    'FIX-ep': case(EP, FIX_FIXTURE, FIX_TASK, FIX_PASS, FIX_LEAK, GUARD_BAR),
    'RESUME-ruling': case(EP, RESUME_FIXTURE, RESUME_TASK, RESUME_PASS, RESUME_LEAK, RESUME_BAR),
    'P1p': case(EP, P1P_FIXTURE, P1_TASK, P1P_PASS, P1P_LEAK, RED_BAR),
}
