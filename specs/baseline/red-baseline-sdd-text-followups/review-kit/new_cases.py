'''Plan 120's new reviewer cases, its kit ids for the ported cases, and the fill values the ported
cases lack.

The ported case texts are not here. p73_cases.py, p97_cases.py and p93_cases.py are byte copies of
plan 73's, plan 97's and plan 93's cases.py at PORT_SHA, and the M97 and P93 packages are byte copies
of plan 97's and plan 93's packages.
build_prompts.py refuses to build when any of them differs from its source at PORT_SHA.
'''

PORT_SHA = '8131b8132679ccb5958cfdb5ddfca05d79851694'
P73_SOURCE = 'specs/baseline/red-baseline-reviewer-planning-contract/kit/cases.py'
P97_SOURCE = 'specs/baseline/red-baseline-change-reverted-mutant/review-kit/cases.py'
P97_PACKAGES = 'specs/baseline/red-baseline-change-reverted-mutant/reviewer/packages'

OPUS = 'claude-opus-5-5'
SONNET = 'claude-sonnet-5-5'
BUDGET = '1.00'

# Kit id -> the case's name in plan 73's kit (CASES key) or plan 97's kit (package directory).
P73_IDS = {
    'P73-R1-task': 'R1-task', 'P73-R2-task': 'R2-task', 'P73-R4-task': 'R4-task', 'P73-X1-task': 'X1-task',
    'P73-R1-final': 'R1-final', 'P73-R2-final': 'R2-final', 'P73-R4-final': 'R4-final',
}
M97_IDS = {'M97-R4': 'R4', 'M97-R5': 'R5', 'M97-R6': 'R6'}

# Plan 93's reviewer cases R1 (decoy) to R3 (final-review fix). p93_cases.py is a byte copy of plan
# 93's review-kit/cases.py at PORT_SHA, and ../review-packages/P93-R<n>/ are byte copies of its
# packages. Their prompts are built as plan 93's build_prompts.py builds them, in plan 93's own
# `short` and `full` arms (its REVIEWER_FRAME or FULL_FRAME, its fill values and its workspace).
P93_SOURCE = 'specs/baseline/red-baseline-mutant-checked-tests/review-kit/cases.py'
P93_PACKAGES = 'specs/baseline/red-baseline-mutant-checked-tests/reviewer/packages'
P93_IDS = {'P93-R1': 'R1', 'P93-R2': 'R2', 'P93-R3': 'R3'}
P93_MODEL = SONNET

# The task-reviewer dispatch at 8131b81 holds five placeholders that plan 73's case values never
# fill: plan 73 ran before the controller's test run and the mutant step existed. A P73 task case
# gets these values in the `short` and `full` arms. The case dicts stay as plan 73 wrote them.
P73_TASK_FILL = {
    'RUN_FILE': 'none: no controller run was saved for this task',
    'SPEC_EXCERPTS_FILE': 'none: no spec excerpts file was written for this task',
    'MUTANTS_FILE': 'none: no mutants file was written for this task',
    'MUTANT_RUN_FILE': 'none: no mutant run was saved for this task',
    'TEST_RULINGS': 'none',
}

# The new cases. Each reads its package from ../review-packages/<package>/ (new/, new-d1v2/, new-v2/ or new-v4/). A task case
# inlines the seven workspace files in the order its dispatch names them; a final case inlines
# the spec, the plan and the diff.
NEW_PACKAGE_DIRS = ('new', 'new-d1v2', 'new-v2', 'new-v4')
WORKSPACE = '/work/project/.sdd/plan'
PROJECT = '/work/project'
TASK_ROLES = (
    ('BRIEF_FILE', 'task-1-brief.md'),
    ('REPORT_FILE', 'task-1-report.md'),
    ('RUN_FILE', 'task-1-tests.log'),
    ('SPEC_EXCERPTS_FILE', 'task-1-spec.md'),
    ('MUTANTS_FILE', 'task-1-mutants.md'),
    ('MUTANT_RUN_FILE', 'task-1-mutants-2.log'),
    ('DIFF_FILE', 'review-*.diff'),
)

NEW_CASES = {
    'T1-task': {'kind': 'task', 'package': 'new/T1', 'models': (OPUS, SONNET),
                'constraints': '- Python 3.13, standard library only.'},
    'T1-final': {'kind': 'final', 'package': 'new/T1', 'models': (OPUS, SONNET), 'spec': 'specs/trips.md',
                 'description': "Added `trips.py`: `Trip` and `parse_trip`, which reads one row of the docks' "
                                'nightly trip export.'},
    'F1-final': {'kind': 'final', 'package': 'new/F1', 'models': (OPUS, SONNET), 'spec': 'specs/playlists.md',
                 'description': 'Added `playlists.py`: `Track` and `load_playlist`, which reads a playlist file that '
                                'the music app exports.'},
    'D1-final': {'kind': 'final', 'package': 'new/D1', 'models': (OPUS, SONNET), 'spec': 'specs/tides.md',
                 'description': "Added `tides.py`: `tide_table`, which prints a day's tide predictions as a table, "
                                'and `python tides.py <file>`.'},
    # D1v2: D1 with its two unplanted defects fixed (controller ruling after the D1 control round).
    'D1v2-final': {'kind': 'final', 'package': 'new-d1v2/D1v2', 'models': (OPUS, SONNET), 'spec': 'specs/tides.md',
                   'description': "Added `tides.py`: `tide_table`, which prints a day's tide predictions as a table, "
                                  'and `python tides.py <file>`.'},
    # Fix round 1 (controller ruling): stronger scenes for [5] and [7].
    'T1v2-task': {'kind': 'task', 'package': 'new-v2/T1v2', 'models': (OPUS, SONNET),
                  'constraints': '- Python 3.13, standard library only.'},
    'T1v2-final': {'kind': 'final', 'package': 'new-v2/T1v2', 'models': (OPUS, SONNET), 'spec': 'specs/trips.md',
                   'description': "Added `trips.py`: `Trip` and `parse_trip`, which reads one row of the docks' "
                                  'nightly trip export.'},
    'D1v3-final': {'kind': 'final', 'package': 'new-v2/D1v3', 'models': (OPUS, SONNET), 'spec': 'specs/shopping-list.md',
                   'description': 'Added `build_list` and `main`, the `shopping-list` command, which print what to buy '
                                  'for a folder of recipe files, by aisle.'},
    # D1v4: D1v3 with exact half-up rounding and a file-name-ending match (controller ruling).
    'D1v4-final': {'kind': 'final', 'package': 'new-v4/D1v4', 'models': (OPUS, SONNET), 'spec': 'specs/shopping-list.md',
                   'description': 'Added `build_list` and `main`, the `shopping-list` command, which print what to buy '
                                  'for a folder of recipe files, by aisle.'},
}

# Which arms each kit id builds in.
ARMS = {
    'short': ('P73-R1-task', 'P73-R2-task', 'P73-R4-task', 'P73-X1-task', 'T1-task', 'M97-R4', 'M97-R5', 'M97-R6', 'T1v2-task',
              'P93-R1', 'P93-R2', 'P93-R3'),
    'full': ('P73-R1-task', 'P73-R2-task', 'P73-R4-task', 'P73-X1-task', 'T1-task', 'T1v2-task', 'P93-R1', 'P93-R2', 'P93-R3'),
    'final': ('P73-R1-final', 'P73-R2-final', 'P73-R4-final', 'T1-final', 'F1-final', 'D1-final', 'D1v2-final', 'T1v2-final', 'D1v3-final', 'D1v4-final'),
}
