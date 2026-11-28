'''The case of plan 118's trigger-eval suite: the listing check, the quarantine, the arm, the models and the reps
per cell. audit.py and triggers.py read it.

Copy of plan 111's cases.py (specs/baseline/red-baseline-codes-description/kit/cases.py). Plan 111 named one
skill under test here. This suite has eight, and the skill under test is each query's `target` (queries.py,
triggers.target), so the file holds only the facts that the audit and the tally share.
'''
from pathlib import Path

KIT = Path(__file__).resolve().parent
# The listing check: a rep whose init record lacks one of these names is void. fixtures/trigger/listing.txt
# holds them, so run_trigger_reps.sh, which refuses a ref whose skills/ lacks one, reads the same list.
REQUIRED_LISTING = tuple((KIT / 'fixtures' / 'trigger' / 'listing.txt').read_text().split())
# The arm that tally scores. The runner also takes `pilot`, for Task 12's pilot reps, which tally refuses.
ARMS = ('new',)
MODELS = ('claude-opus-5-5', 'claude-sonnet-5-5')
REPS_PER_CELL = 1
# Rule 5: a rep that reads one of these is void (audit.quarantine_hits). They name this plan, the kit and its
# record (trigger-evals-data-modeling covers both) and the backlog, matched in any case.
QUARANTINE = ('118-portability-lints-and-skill-checks', 'trigger-evals-data-modeling', 'deferred_items.md')
# Where those files sit in a checkout of this repository. A search rooted at a folder that holds one of them is a
# rule 5 hit. The plan is listed at both places it lives: specs/plans/ now, specs/plans/completed/ once retired.
QUARANTINED_PATHS = ('specs/plans/118-portability-lints-and-skill-checks.md',
                     'specs/plans/completed/118-portability-lints-and-skill-checks.md',
                     'specs/baseline/trigger-evals-data-modeling',
                     'specs/baseline/trigger-evals-data-modeling.md', 'specs/deferred_items.md')
