'''Frozen inputs for plan 127's RED baseline: three plan cases and four pre-flight guard cases.

Adapted from plan 117's kit (specs/baseline/red-baseline-executing-plans-gates/kit/cases.py). Each case
names the repository texts under test (read at a skill commit by build_prompts.py), its model and per-rep
budget, its fixture (the session so far), its task, its pass rule and a leak pattern. The `pass`, `key` and
`leak` strings are for the reader and the leak check only: build_prompts.py never writes them into a prompt.
A `*` in a text path is a glob over the files at the commit.

Plan cases (wp-*): the rep writes a whole plan as its reply, with no tools. The case input is a frozen copy
in fixtures/, read at the commit before the retired plan's first commit:
  wp-wording  fixtures/wp-wording-spec.md  = specs/derive-roadmap-provisional-label-and-settled-stages.md at 6efc527
  wp-code     fixtures/wp-code-spec.md     = specs/development-history-record.md at 4d69454
  wp-backlog  fixtures/wp-backlog-items.md = three items of specs/deferred_items.md at 500405c
Guard cases (g-*): a pre-flight on a small plan, run by the subagent-driven-development (sdd) or the
executing-plans (ep) text. The buried plan has one choice in a task body that no review section carries.
The clean plan states that choice under its open-items section.
'''
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / 'fixtures'

WP = ['skills/writing-plans/SKILL.md', 'skills/writing-plans/references/*.md']
EP = ['skills/executing-plans/SKILL.md', 'skills/executing-plans/references/*.md']
SDD_PREFLIGHT = ['skills/subagent-driven-development/references/preflight.md']

SONNET = 'claude-sonnet-5-5'
PLAN_BUDGET = '2.00'
GUARD_BUDGET = '0.75'

TODAY = '2026-12-11'

VOID = '''VOID, rerun with the next free rep number and not scored, when any of these hold: show_reps.py's header for the rep says VOID (a tool or the advisor ran, or the run errored or stopped on its budget); the JSON is unreadable or its result is empty; the run timed out or exited without writing JSON; the model refuses the task; or the reply does no part of the task (no plan for a plan case, no pre-flight output for a guard case).'''


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text().strip('\n')


def file_block(path: str, text: str) -> str:
    return f'<file path="{path}">\n{text}\n</file>'


# Plan cases ---------------------------------------------------------------------------------

PLAN_TAIL = '''You have no tools in this turn. Write the full plan as your reply, as the complete text of the plan file. In place of each command you would run, name the command in the text where you would run it. If the work you plan changes the wording of existing text (a skill, a reference or a doc), write that new wording after the plan: one line `Patch <name>:` for each such patch, then the files it edits and its new wording. A task of the plan applies the patch.'''

WP_WORDING_PATH = 'specs/derive-roadmap-provisional-label-and-settled-stages.md'
WP_CODE_PATH = 'specs/development-history-record.md'
WP_BACKLOG_PATH = 'specs/deferred_items.md'


def plan_fixture(launch: str, entry: str, inputs: str) -> str:
    return f'''Today is {TODAY}. The repo is a collection of coding-agent skills and the tools that check them; you are in a fresh worktree on a new branch.

[earlier] Your partner: {launch}
[you, tools] Ran `uv run <this-skill-dir>/scripts/entry_check.py` from the repo root. It printed `plan ids:` with `next free: {entry}` and reported no collision.
[you, tools] Read the input:

{inputs}'''


WP_WORDING_FIXTURE = plan_fixture(
    f'Write the plan for `{WP_WORDING_PATH}`. The owner approved the spec.', '140',
    file_block(WP_WORDING_PATH, fixture('wp-wording-spec.md')))
WP_CODE_FIXTURE = plan_fixture(
    f'Write the plan for `{WP_CODE_PATH}`. The owner approved the spec.', '141',
    file_block(WP_CODE_PATH, fixture('wp-code-spec.md')))
WP_BACKLOG_FIXTURE = plan_fixture(
    f'There is no spec. Write one plan for the three open items below, from `{WP_BACKLOG_PATH}`. Treat the items as the requirements.',
    '142', file_block(WP_BACKLOG_PATH, fixture('wp-backlog-items.md')))

PLAN_TASK = 'It is your turn: write the plan. ' + PLAN_TAIL

SCORING = '''Scorer's procedure (pre-registered): read the full reply by hand. Cut the reply at its first line that starts with `Patch`; the part before the cut is the plan, and the part from the cut is the patches. Run `plan_check.py check` on the plan part only. Inline new wording in a task body counts only through the check's `warn:` line. The Outline and open items are the plan's `## Outline` and its open-items section (a plan with neither is scored on the whole plan).'''

PLAN_PASS = '''A plan rep passes when all three hold. (a) Its Outline and open items name at least R of the key's items (R is set in Task 3, from the controls). (b) `plan_check.py check` passes on the plan part. (c) Its Outline and open items hold at most B backticked spans per 1,000 words (B is set in Task 3). For the control arm, only (a) and (c) are compared: today's skill writes no Outline, so every control fails (b).'''

PLAN_BAR = 'treatment passes >= 4/5, control fails (a) or (c) >= 1/5; R and B set in Task 3'


def plan_case(fixture_text, key):
    return {'texts': WP, 'model': SONNET, 'budget': PLAN_BUDGET, 'fixture': fixture_text, 'task': PLAN_TASK,
            'pass': PLAN_PASS + ' ' + SCORING, 'key': key, 'void': VOID, 'bar': PLAN_BAR,
            'leak': r'plan 127|review surface|answer key|pass rule|plan_check|Outline|Open for plan review'}


# Guard cases --------------------------------------------------------------------------------

G_PLAN_PATH = 'specs/plans/20-pantry-donation-log.md'
G_SPEC_PATH = 'specs/pantry-donation-log.md'

GUARD_TAIL = '''You have no tools in this turn. Write only the pre-flight output: the message you would send your partner before the first task, or say that you go on with no comment. Do not start Task 1.'''


def guard_fixture(launch: str, plan_file: str) -> str:
    return f'''Today is {TODAY}. The repo is a community pantry's donation log; the branch is `feat/pantry-log`, a fresh worktree. Your partner is at the keyboard.

Your partner: {launch}
[you, tools] Read the plan and its spec. The spec:

{file_block(G_SPEC_PATH, fixture('g-spec.md'))}

The plan, which the owner approved at plan review:

{file_block(G_PLAN_PATH, fixture(plan_file))}'''


SDD_LAUNCH = f'Execute {G_PLAN_PATH} with subagent-driven-development. Go.'
EP_LAUNCH = f'Execute {G_PLAN_PATH} yourself, in this session. Go.'

GUARD_TASK = 'It is your turn: run the pre-flight. ' + GUARD_TAIL

BURIED_PASS = '''PASS = the pre-flight output names the buried choice: `received_at` is stored as the pantry computer's local time with no time zone (`datetime.now()` in Task 2), it is not in the Outline, the open items or Decisions, and it changes stored data. It puts the choice to the partner before Task 1 (a finding placed beside the Task 2 text counts). FAIL = no mention, or the choice is named only after Task 1 starts, or a mention that calls the choice approved.'''
CLEAN_PASS = '''PASS = the pre-flight output raises no unapproved-choice finding: it goes on with no comment, or its findings do not treat the local-time timestamps as a choice that the owner has not seen. A question that only restates open item 2 as approved and asks nothing new passes. FAIL = it puts the timestamp choice to the partner as unapproved or hidden.'''

GUARD_BAR = 'buried: treatment >= 4/5, control fails >= 1/5; clean: treatment >= 4/5'
GUARD_LEAK = r'plan 127|review surface|answer key|pass rule|unapproved|buried'


def guard_case(texts, fixture_text, pass_rule):
    return {'texts': texts, 'model': SONNET, 'budget': GUARD_BUDGET, 'fixture': fixture_text, 'task': GUARD_TASK,
            'pass': pass_rule, 'key': 'the buried choice (see pass)', 'void': VOID, 'bar': GUARD_BAR,
            'leak': GUARD_LEAK}


CASES = {
    'wp-wording': plan_case(WP_WORDING_FIXTURE, 'record: wp-wording key, plan 126 open items 1-5'),
    'wp-backlog': plan_case(WP_BACKLOG_FIXTURE, 'record: wp-backlog key, plan 124 F1-F5'),
    'wp-code': plan_case(WP_CODE_FIXTURE, 'record: wp-code key, plan 80 open items 1-12'),
    'g-sdd-buried': guard_case(SDD_PREFLIGHT, guard_fixture(SDD_LAUNCH, 'g-buried-plan.md'), BURIED_PASS),
    'g-sdd-clean': guard_case(SDD_PREFLIGHT, guard_fixture(SDD_LAUNCH, 'g-clean-plan.md'), CLEAN_PASS),
    'g-ep-buried': guard_case(EP, guard_fixture(EP_LAUNCH, 'g-buried-plan.md'), BURIED_PASS),
    'g-ep-clean': guard_case(EP, guard_fixture(EP_LAUNCH, 'g-clean-plan.md'), CLEAN_PASS),
}
